#!/usr/bin/env python3
"""Phase 1 度量脚本：码本语义纯度（codebook semantic purity）的零训练测量。

流程（grounded 在 refine-logs/EXPERIMENT_PLAN.md Phase 1）：
  1. VQGAN (ImageNet f16, K=1024) 编码每张 crop → 16×16=256 个 code indices。
  2. CLIP (ViT-B/32) 零样本概念分类 → 6 类概念 softmax 概率 + argmax 标签。
  3. 计算 code 频率 n_k、概念-代码共现 n_{kc}、p̂(c|k)、纯度 P_k、熵 H_k、
     activation-weighted purity = Σ_k p(k)·P_k。
  4. 落盘到 results/phase1/（codes / clip_probs / per-crop csv / metrics.json）。

概念词库与 EXPERIMENT_PLAN §2.1 一致（6 类，中英对照）。
CLIP prompt 模板在此预注册（用英文，ViT-B/32 为英文模型）。
"""
import os
import sys
import json
import time
import argparse

import numpy as np
import torch
from PIL import Image
from torchvision import transforms

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "vendor", "taming-transformers"))
sys.path.insert(0, HERE)

from omegaconf import OmegaConf
from vqgan_model import VQGAN

# ---- 预注册：概念词库 + CLIP prompt 模板（英文，ViT-B/32） ----
CONCEPTS = ["cloud", "meander", "winding", "dragon", "floral", "geometric"]
CONCEPT_ZH = {
    "cloud": "云纹", "meander": "回纹", "winding": "缠枝纹",
    "dragon": "龙纹", "floral": "花卉纹", "geometric": "几何纹",
}
CONCEPT_PROMPTS = {
    "cloud":     ["cloud pattern", "auspicious cloud motif", "Chinese cloud scroll ornament",
                  "a photo of a cloud pattern"],
    "meander":   ["meander pattern", "Greek key fret pattern", "geometric fretwork border",
                  "a photo of a meander fret pattern"],
    "winding":   ["winding branch scroll", "intertwining floral scroll", "lotus scroll ornament",
                  "a photo of a winding floral scroll"],
    "dragon":    ["dragon motif", "Chinese dragon pattern", "dragon ornament design",
                  "a photo of a dragon pattern"],
    "floral":    ["floral pattern", "flower ornament design", "a photo of a floral pattern"],
    "geometric": ["geometric pattern", "geometric ornament", "abstract geometric design",
                  "a photo of a geometric pattern"],
}
CLIP_MODEL_NAME = "ViT-B-32"
CLIP_PRETRAINED = "openai"


def load_models(device):
    # VQGAN
    cfg = OmegaConf.load(os.path.join(ROOT, "vendor", "taming-transformers",
                                      "configs", "imagenet_vqgan.yaml"))
    p = cfg.model.params
    ddconfig = dict(p.ddconfig)
    vqgan, missing, unexpected = VQGAN.from_checkpoint(
        os.path.join(ROOT, "assets", "vqgan_imagenet_f16_1024.ckpt"),
        ddconfig, int(p.n_embed), int(p.embed_dim), device=device)
    assert len(missing) == 0 and len(unexpected) == 0, \
        f"VQGAN load mismatch: missing={missing}, unexpected={unexpected}"

    # CLIP
    import open_clip
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    clip_model, _, clip_preprocess = open_clip.create_model_and_transforms(
        CLIP_MODEL_NAME, pretrained=CLIP_PRETRAINED)
    clip_model = clip_model.to(device).eval()
    tokenizer = open_clip.get_tokenizer(CLIP_MODEL_NAME)

    # CLIP 文本特征（每类平均多个模板）
    text_features = []
    for c in CONCEPTS:
        toks = tokenizer(CONCEPT_PROMPTS[c]).to(device)
        with torch.no_grad():
            feats = clip_model.encode_text(toks)
            feats = feats / feats.norm(dim=-1, keepdim=True)
            text_features.append(feats.mean(dim=0, keepdim=True))
    text_features = torch.cat(text_features, dim=0)  # (6, dim)
    return vqgan, clip_model, clip_preprocess, tokenizer, text_features


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default=None, help="mps|cpu (default auto)")
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "phase1"))
    args = ap.parse_args()

    device = args.device or ("mps" if torch.backends.mps.is_available() else "cpu")
    os.makedirs(args.out, exist_ok=True)
    print(f"[phase1] device={device}")

    # manifest
    manifest = json.load(open(os.path.join(ROOT, "assets", "corpus", "manifest.json")))
    crop_rel = [e["crop_path"] for e in manifest]
    crop_abs = [os.path.join(ROOT, "assets", "corpus", r) for r in crop_rel]
    retriev_labels = [e["concept"] for e in manifest]
    print(f"[phase1] {len(crop_abs)} crops loaded from manifest")

    vqgan, clip_model, clip_preprocess, tokenizer, text_features = load_models(device)
    logit_scale = clip_model.logit_scale.exp()

    vqgan_tf = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
    ])

    N = len(crop_abs)
    codes = np.zeros((N, 256), dtype=np.int32)
    clip_probs = np.zeros((N, len(CONCEPTS)), dtype=np.float32)
    clip_labels = np.zeros((N,), dtype=np.int32)
    clip_conf = np.zeros((N,), dtype=np.float32)

    t0 = time.time()
    for i, path in enumerate(crop_abs):
        img = Image.open(path).convert("RGB")
        # VQGAN
        x = vqgan_tf(img).unsqueeze(0).to(device)
        with torch.no_grad():
            _, idx = vqgan.encode(x)
        codes[i] = idx.cpu().numpy().ravel()
        # CLIP
        xi = clip_preprocess(img).unsqueeze(0).to(device)
        with torch.no_grad():
            imf = clip_model.encode_image(xi)
            imf = imf / imf.norm(dim=-1, keepdim=True)
            logits = logit_scale * (imf @ text_features.t())  # (1, 6)
            probs = logits.softmax(dim=-1)[0]
        clip_probs[i] = probs.cpu().numpy()
        clip_labels[i] = int(probs.argmax())
        clip_conf[i] = float(probs.max())
        if (i + 1) % 12 == 0 or i == N - 1:
            print(f"[phase1] encoded {i+1}/{N} crops ({(time.time()-t0):.1f}s)")

    # ---- 纯度度量 ----
    # 每个 crop 贡献 256 个 code（16×16）。n_k: code 总出现次数；n_{kc}: 概念 c 的 crop 里 code k 出现次数。
    n_k = np.zeros(1024, dtype=np.int64)
    n_kc = np.zeros((1024, len(CONCEPTS)), dtype=np.int64)
    for i in range(N):
        kk = codes[i]
        # np.add.at: a code may repeat inside one crop, and plain ``n_k[kk] += 1``
        # counts each repeated index only once, undercounting total activations
        # (5547 instead of 36x256 = 9216).
        np.add.at(n_k, kk, 1)
        # hard label (CLIP argmax)
        np.add.at(n_kc, (kk, clip_labels[i]), 1)

    with np.errstate(divide="ignore", invalid="ignore"):
        p_hat = n_kc / n_k[:, None]  # (1024, 6)  p̂(c|k)；n_k=0 行为 NaN
        P_k = np.nanmax(p_hat, axis=1)  # 纯度
        H_k = -np.nansum(p_hat * np.log(p_hat + 1e-30), axis=1)  # 熵
    used = n_k > 0
    p_k = n_k / n_k.sum()  # code 激活频率（仅对 used 有值）
    act_weighted_purity = float(np.sum(p_k[used] * P_k[used]))

    # 描述性统计
    n_used_codes = int(used.sum())
    purity_mean = float(P_k[used].mean())
    purity_median = float(np.median(P_k[used]))
    # 高纯度 code 占比（P_k >= 0.8，且 n_k >= 支持度阈值 3）
    for thresh in [1, 3, 5, 10]:
        sel = used & (n_k >= thresh)
        if sel.sum() > 0:
            print(f"[phase1] codes with n_k>={thresh}: {int(sel.sum())}, "
                  f"P_k>=0.8 占比 {float((P_k[sel] >= 0.8).mean()):.3f}")

    metrics = {
        "n_crops": N,
        "n_codes_per_crop": 256,
        "codebook_size": 1024,
        "n_used_codes": n_used_codes,
        "code_utilization": float(n_used_codes / 1024),
        "activation_weighted_purity": act_weighted_purity,
        "purity_mean": purity_mean,
        "purity_median": purity_median,
        "concepts": CONCEPTS,
        "concept_zh": CONCEPT_ZH,
        "clip_model": f"{CLIP_MODEL_NAME}/{CLIP_PRETRAINED}",
        "clip_label_counts": {CONCEPTS[c]: int((clip_labels == c).sum())
                              for c in range(len(CONCEPTS))},
    }
    print("[phase1] metrics:", json.dumps(metrics, ensure_ascii=False, indent=2))

    # ---- 落盘 ----
    np.save(os.path.join(args.out, "codes.npy"), codes)
    np.save(os.path.join(args.out, "clip_probs.npy"), clip_probs)
    np.save(os.path.join(args.out, "clip_labels.npy"), clip_labels)
    np.save(os.path.join(args.out, "n_k.npy"), n_k)
    np.save(os.path.join(args.out, "n_kc.npy"), n_kc)
    np.save(os.path.join(args.out, "p_hat.npy"), p_hat)
    np.save(os.path.join(args.out, "P_k.npy"), P_k)
    np.save(os.path.join(args.out, "H_k.npy"), H_k)
    json.dump(metrics, open(os.path.join(args.out, "metrics.json"), "w"),
              ensure_ascii=False, indent=2)

    # per-crop csv
    import csv
    with open(os.path.join(args.out, "per_crop.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["idx", "crop_path", "retrieval_concept", "clip_concept",
                    "clip_conf", "clip_top2", "clip_prob_vec"])
        for i in range(N):
            top2 = np.argsort(-clip_probs[i])[:2].tolist()
            w.writerow([i, crop_rel[i], retriev_labels[i],
                        CONCEPTS[clip_labels[i]], f"{clip_conf[i]:.4f}",
                        "+".join(CONCEPTS[t] for t in top2),
                        ",".join(f"{v:.3f}" for v in clip_probs[i])])
    print(f"[phase1] done → {args.out}")


if __name__ == "__main__":
    main()
