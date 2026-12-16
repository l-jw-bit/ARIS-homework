#!/usr/bin/env python3
"""Phase 1 中文 CLIP oracle：用多语 XLM-RoBERTa-ViT-B/32 重新做概念赋值。

动机：英文 ViT-B/32 在本任务上坍缩到 winding/meander 两类（见 results/phase1/
per_crop.csv），不适合作为「中文纹样概念」的语义 oracle。改用支持中文的
xlm-roberta-base-ViT-B-32（laion5b_s13b_b90k），用中文概念词做零样本分类。

复用已算好的 VQGAN codes（codes.npy，冻结 VQGAN 确定性），仅重算 CLIP 标签 + 纯度。
输出（前缀 zh_）到 results/phase1/：zh_clip_probs.npy / zh_clip_labels.npy /
zh_metrics.json / zh_per_crop.csv，并重跑 null 得 zh_null.json。
"""
import os
import sys
import json
import time
import csv
import argparse

import numpy as np
import torch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

CONCEPTS = ["cloud", "meander", "winding", "dragon", "floral", "geometric"]
CONCEPT_ZH = {
    "cloud": "云纹", "meander": "回纹", "winding": "缠枝纹",
    "dragon": "龙纹", "floral": "花卉纹", "geometric": "几何纹",
}
CONCEPT_PROMPTS_ZH = {
    "cloud":     ["云纹", "如意云纹", "祥云纹样", "云气纹图案"],
    "meander":   ["回纹", "回字纹", "方回纹图案", "拐子纹"],
    "winding":   ["缠枝纹", "缠枝莲纹", "缠枝花卉纹", "卷草纹"],
    "dragon":    ["龙纹", "云龙纹", "团龙纹", "龙纹图案"],
    "floral":    ["花卉纹", "缠枝花卉", "牡丹纹", "花卉纹样"],
    "geometric": ["几何纹", "几何纹样", "方格纹", "菱形纹"],
}
CLIP_MODEL = "xlm-roberta-base-ViT-B-32"
CLIP_PRETRAINED = "laion5b_s13b_b90k"


def compute_metrics(codes, labels, n_classes):
    n_k = np.zeros(1024, dtype=np.int64)
    n_kc = np.zeros((1024, n_classes), dtype=np.int64)
    for i in range(len(codes)):
        # np.add.at: repeated codes inside one crop must each count as an activation.
        np.add.at(n_k, codes[i], 1)
        np.add.at(n_kc, (codes[i], labels[i]), 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        p_hat = n_kc / n_k[:, None]
        P_k = np.nanmax(p_hat, axis=1)
    used = n_k > 0
    p_k = n_k / n_k.sum()
    act = float(np.sum(p_k[used] * P_k[used]))
    return n_k, n_kc, P_k, act, float(P_k[used].mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "phase1"))
    args = ap.parse_args()
    device = args.device or ("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"[zh] device={device}")

    manifest = json.load(open(os.path.join(ROOT, "assets", "corpus", "manifest.json")))
    crop_rel = [e["crop_path"] for e in manifest]
    crop_abs = [os.path.join(ROOT, "assets", "corpus", r) for r in crop_rel]
    retriev = [e["concept"] for e in manifest]
    codes = np.load(os.path.join(args.out, "codes.npy"))
    N = len(codes)

    import open_clip
    model, _, preprocess = open_clip.create_model_and_transforms(
        CLIP_MODEL, pretrained=CLIP_PRETRAINED)
    model = model.to(device).eval()
    tok = open_clip.get_tokenizer(CLIP_MODEL)
    logit_scale = model.logit_scale.exp()

    text_features = []
    with torch.no_grad():
        for c in CONCEPTS:
            t = tok(CONCEPT_PROMPTS_ZH[c]).to(device)
            f = model.encode_text(t)
            f = f / f.norm(dim=-1, keepdim=True)
            text_features.append(f.mean(0, keepdim=True))
    text_features = torch.cat(text_features, dim=0)

    probs = np.zeros((N, len(CONCEPTS)), dtype=np.float32)
    labels = np.zeros((N,), dtype=np.int32)
    conf = np.zeros((N,), dtype=np.float32)
    t0 = time.time()
    for i, path in enumerate(crop_abs):
        img = Image.open(path).convert("RGB")
        xi = preprocess(img).unsqueeze(0).to(device)
        with torch.no_grad():
            imf = model.encode_image(xi)
            imf = imf / imf.norm(dim=-1, keepdim=True)
            logits = logit_scale * (imf @ text_features.t())[0]
            p = logits.softmax(dim=-1)
        probs[i] = p.cpu().numpy()
        labels[i] = int(p.argmax())
        conf[i] = float(p.max())
        if (i + 1) % 12 == 0 or i == N - 1:
            print(f"[zh] classified {i+1}/{N} ({(time.time()-t0):.1f}s)")

    n_k, n_kc, P_k, act, mean_pk = compute_metrics(codes, labels, len(CONCEPTS))
    metrics = {
        "clip_model": f"{CLIP_MODEL}/{CLIP_PRETRAINED}",
        "n_crops": N,
        "activation_weighted_purity": act,
        "purity_mean": mean_pk,
        "clip_label_counts": {CONCEPTS[c]: int((labels == c).sum())
                              for c in range(len(CONCEPTS))},
    }
    # 检索标签 vs CLIP 中文标签一致率
    retriev_idx = {c: i for i, c in enumerate(CONCEPTS)}
    agree = sum(1 for i in range(N) if labels[i] == retriev_idx[retriev[i]])
    metrics["clip_vs_retrieval_accuracy"] = float(agree / N)
    print("[zh] metrics:", json.dumps(metrics, ensure_ascii=False, indent=2))

    np.save(os.path.join(args.out, "zh_clip_probs.npy"), probs)
    np.save(os.path.join(args.out, "zh_clip_labels.npy"), labels)
    np.save(os.path.join(args.out, "zh_n_kc.npy"), n_kc)
    np.save(os.path.join(args.out, "zh_P_k.npy"), P_k)
    json.dump(metrics, open(os.path.join(args.out, "zh_metrics.json"), "w"),
              ensure_ascii=False, indent=2)

    with open(os.path.join(args.out, "zh_per_crop.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["idx", "crop_path", "retrieval_concept", "clip_concept",
                    "clip_conf", "clip_top2", "clip_prob_vec"])
        for i in range(N):
            top2 = np.argsort(-probs[i])[:2].tolist()
            w.writerow([i, crop_rel[i], retriev[i], CONCEPTS[labels[i]],
                        f"{conf[i]:.4f}", "+".join(CONCEPTS[t] for t in top2),
                        ",".join(f"{v:.3f}" for v in probs[i])])
    print(f"[zh] done → {args.out}")


if __name__ == "__main__":
    main()
