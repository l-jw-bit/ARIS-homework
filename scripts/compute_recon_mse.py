#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VQGAN reconstruction MSE 度量 —— 补齐论文 §3 引用的 recon MSE 0.0148 的可回溯落盘。

对 36 张 crop 做 encode → decode_code → MSE（在 [-1,1] 归一化空间），
落盘 results/phase1/recon.json（含逐 crop MSE + 均值/中位数/std）。
"""
import os
import sys
import json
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


def load_vqgan(device):
    cfg = OmegaConf.load(os.path.join(ROOT, "vendor", "taming-transformers",
                                      "configs", "imagenet_vqgan.yaml"))
    p = cfg.model.params
    ddconfig = dict(p.ddconfig)
    vqgan, missing, unexpected = VQGAN.from_checkpoint(
        os.path.join(ROOT, "assets", "vqgan_imagenet_f16_1024.ckpt"),
        ddconfig, int(p.n_embed), int(p.embed_dim), device=device)
    assert len(missing) == 0 and len(unexpected) == 0, \
        f"VQGAN load mismatch: missing={missing}, unexpected={unexpected}"
    return vqgan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default=None, help="mps|cpu")
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "phase1"))
    args = ap.parse_args()

    device = args.device or ("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"[recon] device={device}")

    manifest = json.load(open(os.path.join(ROOT, "assets", "corpus", "manifest.json")))
    crop_abs = [os.path.join(ROOT, "assets", "corpus", e["crop_path"])
                for e in manifest]

    vqgan = load_vqgan(device)
    tf = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
    ])

    mses = []
    per_crop = {}
    for i, path in enumerate(crop_abs):
        img = Image.open(path).convert("RGB")
        x = tf(img).unsqueeze(0).to(device)
        with torch.no_grad():
            _, idx = vqgan.encode(x)
            rec = vqgan.decode_code(idx)
        mse = float(((x - rec) ** 2).mean().cpu())
        mses.append(mse)
        per_crop[i] = mse
        print(f"[recon] crop {i:2d}: MSE={mse:.6f}")

    result = {
        "n_crops": len(mses),
        "recon_mse": {
            "mean": float(np.mean(mses)),
            "median": float(np.median(mses)),
            "std": float(np.std(mses)),
            "min": float(np.min(mses)),
            "max": float(np.max(mses)),
        },
        "per_crop": per_crop,
    }
    json.dump(result, open(os.path.join(args.out, "recon.json"), "w"),
              ensure_ascii=False, indent=2)
    print(f"[recon] mean={np.mean(mses):.4f} median={np.median(mses):.4f} "
          f"std={np.std(mses):.4f} → {os.path.join(args.out, 'recon.json')}")


if __name__ == "__main__":
    main()
