#!/usr/bin/env python3
"""Phase 1 支持度受控 null 检验：标签 shuffle null + 等支持度子采样。

回答：观测到的 activation-weighted purity（及 mean/median P_k）是否在「code 频率
与概念边缘分布不变」的零假设下显著超出随机。

零假设：概念标签与 code 指派无关（shuffle 标签，保留标签边缘分布与 code 分组）。
统计量：activation-weighted purity = Σ_k p(k)·P_k，及 mean P_k。
支持度受控：对 n_k >= s 的 code 分别报告（s ∈ {1,3,5,10}），避免低支持度 code 的
          纯度在 6 类下因「1 次观测」虚高（1/1=1.0）。
输出：results/phase1/null.json（观测值 + 每个统计量在 null 分布下的 p 值 + 95% 区间）。
"""
import os
import sys
import json
import argparse

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def compute_stats(codes, labels, n_classes, support_thresh=1):
    N = len(codes)
    # np.add.at: a code may repeat inside one crop, and plain ``n_k[kk] += 1``
    # counts each repeated index only once, undercounting total activations
    # (5547 instead of 36x256 = 9216). Same fix for the per-class counts.
    n_k = np.bincount(codes.ravel(), minlength=1024).astype(np.int64)
    n_kc = np.zeros((1024, n_classes), dtype=np.int64)
    np.add.at(n_kc, (codes.ravel(), np.repeat(labels, codes.shape[1])), 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        p_hat = n_kc / n_k[:, None]
        P_k = np.nanmax(p_hat, axis=1)
    used = n_k >= support_thresh
    if used.sum() == 0:
        return float("nan"), float("nan")
    # The denominator is the total activation count over ALL codes, including
    # those below the support threshold: the threshold only restricts which
    # codes contribute to the numerator.
    p_k = n_k / n_k.sum()
    act = float(np.sum(p_k[used] * P_k[used]))
    mean_pk = float(P_k[used].mean())
    return act, mean_pk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "phase1"))
    ap.add_argument("--n-shuffle", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    codes = np.load(os.path.join(args.out, "codes.npy"))
    clip_labels = np.load(os.path.join(args.out, "clip_labels.npy"))
    N = len(codes)
    n_classes = int(clip_labels.max()) + 1
    rng = np.random.default_rng(args.seed)

    results = {"n_crops": N, "n_classes": n_classes, "n_shuffle": args.n_shuffle,
               "supports": {}}

    for s in [1, 3, 5, 10]:
        obs_act, obs_mean = compute_stats(codes, clip_labels, n_classes, s)
        null_act = np.empty(args.n_shuffle)
        null_mean = np.empty(args.n_shuffle)
        for t in range(args.n_shuffle):
            shuffled = rng.permutation(clip_labels)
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
            "null_mean_mean": float(null_mean.mean()),
            "null_mean_ci95": [float(np.percentile(null_mean, 2.5)),
                               float(np.percentile(null_mean, 97.5))],
            "p_value_act": p_act,
            "p_value_mean": p_mean,
        }
        print(f"[null] support n_k>={s}: n_codes={results['supports'][f'n_k>={s}']['n_codes']}, "
              f"obs_act={obs_act:.4f} (null mean {null_act.mean():.4f}, "
              f"p={p_act:.4f}), obs_meanPk={obs_mean:.4f} (p={p_mean:.4f})")

    json.dump(results, open(os.path.join(args.out, "null.json"), "w"),
              ensure_ascii=False, indent=2)
    print(f"[null] done → {os.path.join(args.out, 'null.json')}")


if __name__ == "__main__":
    main()
