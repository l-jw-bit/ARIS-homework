#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人类参照纯度（human-grounded purity reference）—— 回应 kill-argument P_3。

问题：论文用 CLIP top-1 标签算的 activation-weighted purity（修正前为 0.594 EN / 0.548 ZH；
      计数 bug 修正后现为 0.612 EN / 0.557 ZH，修正说明见各脚本 np.add.at 处注释）
      从未与「人类标签算出的纯度」对照，因此无法判断「labeler 是 collapse 的来源」
      还是「codes 本身就不集中」。本脚本用已存在的人类标注（liu + wang，盲标）重算
      purity，并做 crop 级标签置换 null，回答「换标签后语义结论是否改变」。

口径：
  A. liu 单标注者标签（27 valid crops，与论文 gate 一致）
  B. union 多数投票标签（27 valid crops，任一标注者命中即命中）
  C. 单标签 crop 子集（19 crops，无多标签歧义的参照）
  D. CLIP top-1 标签（27 valid crops，与 CLIP 纯度的对照；全 36 crops 亦报告）

多标签传播约定：crop 的人类标签集合 L_i 传播到该 crop 的全部 256 个 patch；
  code k 的 n_{kc}(c) = code k 出现在「标签集合含 c」的 crop 中的 patch 数；
  P_k = max_c n_{kc}/n_k，activation-weighted purity = Σ_k (n_k/Σn_k)·P_k。
  这与 gate 的「CLIP top-1 命中人类集合任一成员即算对」口径一致。

输出：results/phase1/human_purity.json
"""
import os
import sys
import json
import csv

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CONCEPTS = ['cloud', 'meander', 'winding', 'dragon', 'floral', 'geometric']
N = 36


def load_human(path):
    d = {}
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            d[int(row['idx'])] = {
                'noise': int(row['is_noise']),
                'hits': frozenset(c for c in CONCEPTS if int(row[c]) == 1),
            }
    return d


def purity_from_crop_labels(codes, labels, valid, n_classes=6):
    """labels: list[crop_idx -> frozenset of concept indices]; valid: list of crop idx."""
    n_k = np.zeros(1024, dtype=np.int64)
    n_kc = np.zeros((1024, n_classes), dtype=np.int64)
    ci = {c: i for i, c in enumerate(CONCEPTS)}
    for i in valid:
        kk = codes[i]
        # np.add.at: repeated codes inside one crop must each count as an activation
        # (plain ``n_k[kk] += 1`` counted 5547 activations instead of 9216).
        np.add.at(n_k, kk, 1)
        for c in labels[i]:
            np.add.at(n_kc, (kk, ci[c]), 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        p_hat = n_kc / n_k[:, None]
        P_k = np.nanmax(p_hat, axis=1)
    used = n_k > 0
    if used.sum() == 0:
        return float('nan'), float('nan'), 0
    p_k = n_k / n_k.sum()
    act = float(np.sum(p_k[used] * P_k[used]))
    mean_pk = float(P_k[used].mean())
    return act, mean_pk, int(used.sum())


def null_distribution(codes, label_sets, valid, n_classes=6, n_shuffle=5000, seed=0):
    """crop 级标签置换 null：仅在 valid crops 内重排标签集合，noise crop 的空集合保持不动。

    修复说明（kill-argument run02 P_1）：旧实现用 `rng.permutation(N)` 在全部 36 个
    crop 上重排，会把 9 个 noise crop 的空标签集合混入 valid crop，稀释标签边际，
    使 null 均值跌破 11/27≈0.407 的必要下界（0.3505 < 0.4074，违反必要界）。
    正确做法是只在 valid crops 之间重排标签集合，空集合留在 noise crop 原位。
    """
    rng = np.random.default_rng(seed)
    valid = list(valid)
    nv = len(valid)
    sets = [label_sets[i] for i in range(N)]
    null_act = np.empty(n_shuffle)
    null_mean = np.empty(n_shuffle)
    for t in range(n_shuffle):
        shuffled = list(sets)
        perm = rng.permutation(nv)
        for j, i in enumerate(valid):
            shuffled[i] = sets[valid[perm[j]]]
        act, mean_pk, _ = purity_from_crop_labels(codes, shuffled, valid, n_classes)
        null_act[t] = act
        null_mean[t] = mean_pk
    return null_act, null_mean


def main():
    codes = np.load(os.path.join(ROOT, 'results', 'phase1', 'codes.npy'))
    liu = load_human(os.path.join(ROOT, 'assets', 'corpus', 'annotation_sheet_liu.csv'))
    wang = load_human(os.path.join(ROOT, 'assets', 'corpus', 'annotation_sheet_wang.csv'))

    # CLIP top-1 (EN) hard labels
    clip_labels = np.load(os.path.join(ROOT, 'results', 'phase1', 'clip_labels.npy'))
    clip_labels = clip_labels.astype(int)

    # valid crops
    liu_valid = [i for i in range(N) if not liu[i]['noise']]
    union_valid = [i for i in range(N) if not (liu[i]['noise'] or wang[i]['noise'])]
    single_valid = [i for i in liu_valid if len(liu[i]['hits']) == 1]

    # 标签集合
    liu_sets = [frozenset(liu[i]['hits']) for i in range(N)]
    union_sets = [frozenset(liu[i]['hits'] | wang[i]['hits']) for i in range(N)]

    out = {'n_crops': N, 'concepts': CONCEPTS,
           'liu_valid': liu_valid, 'union_valid': union_valid,
           'single_label_valid': single_valid,
           'multi_label_valid': [i for i in liu_valid if len(liu[i]['hits']) > 1],
           'configs': {}}

    def report(name, act, mean_pk, n_used):
        out['configs'][name] = {
            'activation_weighted_purity': act,
            'mean_Pk': mean_pk,
            'n_used_codes': n_used,
        }

    # ---- 人类纯度 ----
    # A: liu 标签, 27 valid
    act, mean_pk, n_used = purity_from_crop_labels(codes, liu_sets, liu_valid)
    report('human_liu_27valid', act, mean_pk, n_used)
    # B: union 标签, 27 valid
    act, mean_pk, n_used = purity_from_crop_labels(codes, union_sets, union_valid)
    report('human_union_27valid', act, mean_pk, n_used)
    # C: 单标签 crop 子集, 19 crops
    act, mean_pk, n_used = purity_from_crop_labels(codes, liu_sets, single_valid)
    report('human_liu_singlelabel_19', act, mean_pk, n_used)

    # ---- CLIP 纯度对照 ----
    # 全 36 crops（复现 0.612；计数修正前为 0.594）
    clip_sets_full = [frozenset([CONCEPTS[clip_labels[i]]]) for i in range(N)]
    act, mean_pk, n_used = purity_from_crop_labels(codes, clip_sets_full, list(range(N)))
    report('clip_en_all36', act, mean_pk, n_used)
    # 27 valid crops（同口径）
    act, mean_pk, n_used = purity_from_crop_labels(codes, clip_sets_full, liu_valid)
    report('clip_en_27valid', act, mean_pk, n_used)

    # ---- null 检验（crop 级置换）----
    for name, sets, valid in [('human_liu', liu_sets, liu_valid),
                              ('human_union', union_sets, union_valid),
                              ('human_singlelabel', liu_sets, single_valid),
                              ('clip_en_all', clip_sets_full, list(range(N)))]:
        null_act, null_mean = null_distribution(codes, sets, valid)
        obs = out['configs'][{
            'human_liu': 'human_liu_27valid',
            'human_union': 'human_union_27valid',
            'human_singlelabel': 'human_liu_singlelabel_19',
            'clip_en_all': 'clip_en_all36',
        }[name]]['activation_weighted_purity']
        out['configs'][{
            'human_liu': 'human_liu_27valid',
            'human_union': 'human_union_27valid',
            'human_singlelabel': 'human_liu_singlelabel_19',
            'clip_en_all': 'clip_en_all36',
        }[name]].update({
            'null_mean': float(null_act.mean()),
            'null_std': float(null_act.std()),
            'null_ci95': [float(np.percentile(null_act, 2.5)),
                          float(np.percentile(null_act, 97.5))],
            'p_value': float((null_act >= obs).mean()),
        })
        print(f"[human-purity] {name:22s} obs={obs:.4f}  null_mean={null_act.mean():.4f}  "
              f"p={float((null_act >= obs).mean()):.4f}")

    json.dump(out, open(os.path.join(ROOT, 'results', 'phase1', 'human_purity.json'),
                        'w'), ensure_ascii=False, indent=2)
    print("\n=== 汇总（activation-weighted purity）===")
    for k, v in out['configs'].items():
        print(f"  {k:26s} purity={v['activation_weighted_purity']:.4f}  "
              f"mean_Pk={v['mean_Pk']:.4f}  n_codes={v['n_used_codes']}")
    print(f"\n[human-purity] done → results/phase1/human_purity.json")


if __name__ == '__main__':
    main()
