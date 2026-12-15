#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双标注者分析（B 选项）：Cohen's κ + Gate 重跑 + 多数投票 + ZH 敏感性。

输入:
  assets/corpus/annotation_sheet_liu.csv   第一标注者 (v1 工具，带分组/文件名)
  assets/corpus/annotation_sheet_wang.csv  第二标注者 (v2 盲标工具)
  results/phase1/per_crop.csv              CLIP 英文 top-1
  results/phase1/zh_per_crop.csv           CLIP 多语 top-1

输出:
  results/phase1/inter_annotator.json
"""
import csv
import json
import math

CONCEPTS = ['cloud', 'meander', 'winding', 'dragon', 'floral', 'geometric']
N = 36
Z = 1.96  # 95% Wilson


def load_human(path):
    d = {}
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            idx = int(row['idx'])
            d[idx] = {
                'noise': int(row['is_noise']),
                'hits': set(c for c in CONCEPTS if int(row[c]) == 1),
            }
    return d


def load_clip(path):
    d = {}
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            d[int(row['idx'])] = row['clip_concept']
    return d


def wilson(hit, n):
    if n == 0:
        return (None, None)
    p = hit / n
    denom = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / denom
    margin = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (center - margin, center + margin)


def cohen_kappa(n11, n10, n01, n00):
    """n11=both pos, n10=A pos B neg, n01=A neg B pos, n00=both neg."""
    tot = n11 + n10 + n01 + n00
    if tot == 0:
        return None
    po = (n11 + n00) / tot
    p_a_pos = (n11 + n10) / tot
    p_b_pos = (n11 + n01) / tot
    pe = p_a_pos * p_b_pos + (1 - p_a_pos) * (1 - p_b_pos)
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def main():
    liu = load_human('assets/corpus/annotation_sheet_liu.csv')
    wang = load_human('assets/corpus/annotation_sheet_wang.csv')
    clip_en = load_clip('results/phase1/per_crop.csv')
    clip_zh = load_clip('results/phase1/zh_per_crop.csv')

    # ---- 1) Cohen's kappa ----
    # 噪声判定 (二值)
    n11 = sum(1 for i in range(N) if liu[i]['noise'] and wang[i]['noise'])
    n10 = sum(1 for i in range(N) if liu[i]['noise'] and not wang[i]['noise'])
    n01 = sum(1 for i in range(N) if not liu[i]['noise'] and wang[i]['noise'])
    n00 = sum(1 for i in range(N) if not liu[i]['noise'] and not wang[i]['noise'])
    kappa_noise = cohen_kappa(n11, n10, n01, n00)

    # 逐类 (多标签，每类二值命中)
    per_class = {}
    for c in CONCEPTS:
        a = sum(1 for i in range(N) if c in liu[i]['hits'])
        b = sum(1 for i in range(N) if c in wang[i]['hits'])
        both = sum(1 for i in range(N) if c in liu[i]['hits'] and c in wang[i]['hits'])
        a_only = a - both
        b_only = b - both
        neither = N - both - a_only - b_only
        k = cohen_kappa(both, a_only, b_only, neither)
        per_class[c] = {
            'liu_pos': a, 'wang_pos': b, 'both_pos': both,
            'kappa': k,
        }

    macro_kappa = None
    ks = [per_class[c]['kappa'] for c in CONCEPTS if per_class[c]['kappa'] is not None]
    if ks:
        macro_kappa = sum(ks) / len(ks)

    # ---- 2) 样本级多标签一致性（Jaccard / 命中集合） ----
    # 两标注者在每张图上命中集合的完全一致 + Jaccard 平均
    exact = sum(1 for i in range(N)
                if liu[i]['hits'] == wang[i]['hits'] and liu[i]['noise'] == wang[i]['noise'])
    jac_list = []
    for i in range(N):
        a, b = liu[i]['hits'], wang[i]['hits']
        u = a | b
        inter = a & b
        jac_list.append(len(inter) / len(u) if u else (1.0 if a == b else 0.0))
    mean_jaccard = sum(jac_list) / len(jac_list)

    # ---- 3) Gate 重跑（多个 ground-truth 口径） ----
    def agreement(clip, gt_hits, valid):
        """有效样本上 CLIP top-1 是否 ∈ ground-truth 多标签集合。"""
        hit = sum(1 for i in valid if clip[i] in gt_hits[i])
        return hit, len(valid)

    gates = {}
    # 口径 A: liu 单标注者（复现原结果）
    liu_valid = [i for i in range(N) if not liu[i]['noise']]
    for name, clip, label in [('clip_en', clip_en, 'clip_en'),
                              ('clip_zh', clip_zh, 'clip_zh')]:
        h, n = agreement(clip, {i: liu[i]['hits'] for i in range(N)}, liu_valid)
        gates[f'A_liu_{name}'] = {'hit': h, 'n': n, 'rate': h / n,
                                  'wilson': wilson(h, n)}

    # 口径 B: wang 单标注者
    wang_valid = [i for i in range(N) if not wang[i]['noise']]
    for name, clip in [('clip_en', clip_en), ('clip_zh', clip_zh)]:
        h, n = agreement(clip, {i: wang[i]['hits'] for i in range(N)}, wang_valid)
        gates[f'B_wang_{name}'] = {'hit': h, 'n': n, 'rate': h / n,
                                   'wilson': wilson(h, n)}

    # 口径 C: 多数投票(宽松) —— 有效=并集排除(任一标噪声即剔除)；标签=并集(任一命中即命中)
    union_noise = [i for i in range(N) if liu[i]['noise'] or wang[i]['noise']]
    union_valid = [i for i in range(N) if i not in set(union_noise)]
    union_hits = {i: liu[i]['hits'] | wang[i]['hits'] for i in range(N)}
    for name, clip in [('clip_en', clip_en), ('clip_zh', clip_zh)]:
        h, n = agreement(clip, union_hits, union_valid)
        gates[f'C_majority_union_{name}'] = {'hit': h, 'n': n, 'rate': h / n,
                                             'wilson': wilson(h, n)}

    # 口径 D: 多数投票(严格) —— 有效=交集排除(都标噪声才剔除)；标签=交集(都命中才算命中)
    inter_noise = [i for i in range(N) if liu[i]['noise'] and wang[i]['noise']]
    inter_valid = [i for i in range(N) if i not in set(inter_noise)]
    inter_hits = {i: liu[i]['hits'] & wang[i]['hits'] for i in range(N)}
    for name, clip in [('clip_en', clip_en), ('clip_zh', clip_zh)]:
        h, n = agreement(clip, inter_hits, inter_valid)
        gates[f'D_majority_inter_{name}'] = {'hit': h, 'n': n, 'rate': h / n,
                                             'wilson': wilson(h, n)}

    # ---- 4) 噪声/有效样本集合记录 ----
    noise_sets = {
        'liu_noise': sorted([i for i in range(N) if liu[i]['noise']]),
        'wang_noise': sorted([i for i in range(N) if wang[i]['noise']]),
        'both_noise': sorted([i for i in range(N) if liu[i]['noise'] and wang[i]['noise']]),
        'liu_only_noise': sorted([i for i in range(N) if liu[i]['noise'] and not wang[i]['noise']]),
        'wang_only_noise': sorted([i for i in range(N) if not liu[i]['noise'] and wang[i]['noise']]),
    }

    # ---- 5) ZH 门敏感性（翻一张标签是否改变裁决） ----
    # 对每个口径，计算「把当前 miss 翻成 hit」的最小翻转数（= 到阈值 50% 的距离）
    def sensitivity(gate):
        hit, n = gate['hit'], gate['n']
        # 阈值：严格 >0.5 需要 hit >= ceil(0.5*n)；协议用 <0.5 判 STOP，即通过需 >=0.5
        need = math.ceil(0.5 * n)  # 达到 50% 所需的最小 hit 数
        return {'hit': hit, 'n': n, 'need_for_50pct': need,
                'flips_to_pass': max(0, need - hit)}

    sens = {}
    for k in gates:
        sens[k] = sensitivity(gates[k])

    result = {
        'n': N,
        'annotators': ['liu', 'wang'],
        'kappa': {
            'noise': kappa_noise,
            'noise_confusion': {'both_noise': n11, 'liu_only': n10,
                                'wang_only': n01, 'both_clean': n00},
            'per_class': per_class,
            'macro_kappa_6class': macro_kappa,
        },
        'agreement': {
            'exact_match_rate': exact / N,
            'mean_jaccard': mean_jaccard,
        },
        'noise_sets': noise_sets,
        'gates': gates,
        'sensitivity': sens,
    }

    with open('results/phase1/inter_annotator.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # ---- 打印 ----
    print(f"=== 噪声判定 Cohen's κ ===")
    print(f"  混淆: both_noise={n11}, liu_only={n10}, wang_only={n01}, both_clean={n00}")
    print(f"  κ_noise = {kappa_noise:.3f}")
    print()
    print("=== 逐类 Cohen's κ（多标签命中，36 张）===")
    for c in CONCEPTS:
        pc = per_class[c]
        k = pc['kappa']
        print(f"  {c:10s} liu+={pc['liu_pos']:2d} wang+={pc['wang_pos']:2d} "
              f"both+={pc['both_pos']:2d}  κ={k:.3f}" if k is not None else
              f"  {c:10s} liu+={pc['liu_pos']:2d} wang+={pc['wang_pos']:2d} κ=undef")
    print(f"  macro κ(6类) = {macro_kappa:.3f}")
    print()
    print(f"=== 样本级一致性 ===")
    print(f"  完全一致率 = {exact}/{N} = {exact/N:.1%}")
    print(f"  平均 Jaccard = {mean_jaccard:.3f}")
    print()
    print("=== 噪声集合 ===")
    for k, v in noise_sets.items():
        print(f"  {k}: {v}")
    print()
    print("=== Gate 重跑（各口径）===")
    for k, g in gates.items():
        lo, hi = g['wilson']
        print(f"  {k:28s} {g['hit']:2d}/{g['n']:2d} = {g['rate']:.1%}  "
              f"Wilson95% [{lo:.1%},{hi:.1%}]  {'<50% STOP' if g['rate'] < 0.5 else '>=50% PASS'}")
    print()
    print("=== ZH 门敏感性（翻几张 miss→hit 才过 50%）===")
    for k, s in sens.items():
        if 'clip_zh' in k:
            print(f"  {k:28s} hit={s['hit']} need={s['need_for_50pct']} "
                  f"flips_to_pass={s['flips_to_pass']}")


if __name__ == '__main__':
    main()
