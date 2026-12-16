#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZH（多语 XLM-R）支持度受控 null 检验 —— 补齐 phase1_clip_zh.py 声称但未落盘的 zh_null.json。

复用 phase1_null.py 的 compute_stats 逻辑；输入 zh_clip_labels.npy（crop 级多语 CLIP top-1），
输出 results/phase1/zh_null.json。
"""
import os
import json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results", "phase1")

N_SHUFFLE = 20000
SEED = 0


def compute_stats(codes, labels, n_classes, support_thresh=1):
    # np.add.at: repeated codes inside one crop must each count as an activation.
    n_k = np.bincount(codes.ravel(), minlength=1024).astype(np.int64)
    n_kc = np.zeros((1024, n_classes), dtype=np.int64)
    np.add.at(n_kc, (codes.ravel(), np.repeat(labels, codes.shape[1])), 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        p_hat = n_kc / n_k[:, None]
        P_k = np.nanmax(p_hat, axis=1)
    used = n_k >= support_thresh
    if used.sum() == 0:
        return float("nan"), float("nan")
    # Denominator is the total activation count over ALL codes; the support
    # threshold only restricts which codes enter the numerator.
    p_k = n_k / n_k.sum()
    act = float(np.sum(p_k[used] * P_k[used]))
    mean_pk = float(P_k[used].mean())
    return act, mean_pk


def main():
    codes = np.load(os.path.join(OUT, "codes.npy"))
    labels = np.load(os.path.join(OUT, "zh_clip_labels.npy"))
    N = len(codes)
    n_classes = int(labels.max()) + 1
    rng = np.random.default_rng(SEED)

    results = {"n_crops": N, "n_classes": n_classes, "n_shuffle": N_SHUFFLE,
               "label_counts": {int(i): int((labels == i).sum())
                                for i in range(n_classes)},
               "supports": {}}

    for s in [1, 3, 5, 10]:
        obs_act, obs_mean = compute_stats(codes, labels, n_classes, s)
        null_act = np.empty(N_SHUFFLE)
        null_mean = np.empty(N_SHUFFLE)
        for t in range(N_SHUFFLE):
            shuffled = rng.permutation(labels)
            null_act[t], null_mean[t] = compute_stats(codes, shuffled, n_classes, s)
        p_act = float((null_act >= obs_act).mean())
        p_mean = float((null_mean >= obs_mean).mean())
        results["supports"][f"n_k>={s}"] = {
            "n_codes": int((np.bincount(codes.ravel(), minlength=1024) >= s).sum()),
            "obs_act_weighted_purity": obs_act,
            "obs_mean_Pk": obs_mean,
            "null_act_mean": float(null_act.mean()),
            "null_act_std": float(null_act.std()),
            "null_act_ci95": [float(np.percentile(null_act, 2.5)),
                              float(np.percentile(null_act, 97.5))],
            "p_value_act": p_act,
            "p_value_mean": p_mean,
        }
        print(f"[zh-null] support n_k>={s}: obs_act={obs_act:.4f} "
              f"(null mean {null_act.mean():.4f}, p={p_act:.4f})")

    json.dump(results, open(os.path.join(OUT, "zh_null.json"), "w"),
              ensure_ascii=False, indent=2)
    print(f"[zh-null] done → {os.path.join(OUT, 'zh_null.json')}")


if __name__ == "__main__":
    main()
