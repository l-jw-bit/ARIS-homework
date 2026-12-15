#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 1 人类验证（C3 门）结果分析。

输入：
  assets/corpus/annotation_sheet_liu.csv   人类多标签标注
  results/phase1/per_crop.csv              CLIP 英文 top-1
  results/phase1/zh_per_crop.csv           CLIP 多语 top-1

输出：
  results/phase1/human_validation.json
  results/phase1/human_validation.csv

Gate 判据（预注册，HUMAN_VALIDATION_PROTOCOL.md §5）：
  CLIP vs 人类 top-1 一致率 < 50% → 停止语义解释。
"""
import csv
import json
from collections import Counter

CONCEPTS = ['cloud', 'meander', 'winding', 'dragon', 'floral', 'geometric']
N = 36


def load_human(path):
    d = {}
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            idx = int(row['idx'])
            d[idx] = {
                'noise': int(row['is_noise']),
                'hits': [c for c in CONCEPTS if int(row[c]) == 1],
                'note': row.get('note', '').strip(),
            }
    return d


def load_clip(path):
    d = {}
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            d[int(row['idx'])] = row['clip_concept']
    return d


def main():
    human = load_human('assets/corpus/annotation_sheet_liu.csv')
    clip_en = load_clip('results/phase1/per_crop.csv')
    clip_zh = load_clip('results/phase1/zh_per_crop.csv')

    valid = [i for i in range(N) if human[i]['noise'] == 0]
    noise = [i for i in range(N) if human[i]['noise'] == 1]

    # 协议口径：有效样本上 CLIP top-1 是否命中人类多标签集合
    def agree(clip, idxs):
        return sum(1 for i in idxs if clip[i] in human[i]['hits'])

    en_hit = agree(clip_en, valid)
    zh_hit = agree(clip_zh, valid)

    # 覆盖度：有效样本中人类命中 ≥1 概念
    covered = sum(1 for i in valid if human[i]['hits'])

    # 逐类人类命中分布
    class_cnt = Counter()
    for i in valid:
        for c in human[i]['hits']:
            class_cnt[c] += 1

    # 逐样本对照
    per_sample = []
    for i in range(N):
        row = {
            'idx': i,
            'is_noise': human[i]['noise'],
            'human_hits': human[i]['hits'],
            'clip_en': clip_en[i],
            'clip_zh': clip_zh[i],
            'en_hit': (clip_en[i] in human[i]['hits']) if not human[i]['noise'] else False,
            'zh_hit': (clip_zh[i] in human[i]['hits']) if not human[i]['noise'] else False,
        }
        per_sample.append(row)

    # 逐类混淆：人类命中该类 -> CLIP top-1 分布（有效样本）
    # 两个口径必须区分，否则产生误导性数字（例：geometric 的"样本级命中"14%
    # 实为 idx19 命中了 dragon 标签，与 geometric 无关；geometric 的精确
    # top-1 召回率实为 0%——两个 oracle 从未预测 geometric）：
    #   - 'recall'      = CLIP top-1 精确预测该类（== c）的比例（逐类诊断正确口径）
    #   - 'sample_hit'  = CLIP top-1 ∈ 人类多标签集合的比例（样本级口径，宽松）
    class_confusion = {}
    for c in CONCEPTS:
        idxs = [i for i in valid if c in human[i]['hits']]
        en_cnt = Counter(clip_en[i] for i in idxs)
        zh_cnt = Counter(clip_zh[i] for i in idxs)
        class_confusion[c] = {
            'n_human': len(idxs),
            'clip_en_top1': dict(en_cnt),
            'clip_zh_top1': dict(zh_cnt),
            'en_recall': sum(1 for i in idxs if clip_en[i] == c) / len(idxs) if idxs else None,
            'zh_recall': sum(1 for i in idxs if clip_zh[i] == c) / len(idxs) if idxs else None,
            'en_sample_hit': sum(1 for i in idxs if clip_en[i] in human[i]['hits']) / len(idxs) if idxs else None,
            'zh_sample_hit': sum(1 for i in idxs if clip_zh[i] in human[i]['hits']) / len(idxs) if idxs else None,
        }

    result = {
        'n_total': N,
        'n_noise': len(noise),
        'n_valid': len(valid),
        'noise_idx': noise,
        'coverage': {'n_covered': covered, 'n_valid': len(valid),
                     'rate': covered / len(valid)},
        'clip_en_agreement': {'hit': en_hit, 'n': len(valid),
                              'rate': en_hit / len(valid)},
        'clip_zh_agreement': {'hit': zh_hit, 'n': len(valid),
                              'rate': zh_hit / len(valid)},
        # 补充口径：噪声样本 CLIP 无「无纹样」选项，故全错
        'clip_en_agreement_all': {'hit': en_hit, 'n': N, 'rate': en_hit / N},
        'clip_zh_agreement_all': {'hit': zh_hit, 'n': N, 'rate': zh_hit / N},
        'human_class_distribution': dict(class_cnt),
        'class_confusion': class_confusion,
        'per_sample': per_sample,
        'gate': {
            'threshold': 0.50,
            'clip_en_pass': (en_hit / len(valid)) >= 0.50,
            'clip_zh_pass': (zh_hit / len(valid)) >= 0.50,
            'verdict': 'STOP' if (en_hit / len(valid)) < 0.50 or (zh_hit / len(valid)) < 0.50 else 'PASS',
        },
    }

    with open('results/phase1/human_validation.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # CSV 落盘（逐样本）
    with open('results/phase1/human_validation.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['idx', 'is_noise', 'human_hits', 'clip_en', 'clip_zh',
                    'en_hit', 'zh_hit'])
        for r in per_sample:
            w.writerow([r['idx'], r['is_noise'], '+'.join(r['human_hits']),
                        r['clip_en'], r['clip_zh'],
                        int(r['en_hit']), int(r['zh_hit'])])

    # 打印
    print(f"总样本={N} | 噪声={len(noise)} | 有效={len(valid)}")
    print(f"噪声 idx: {noise}")
    print(f"人类覆盖度: {covered}/{len(valid)} = {covered/len(valid):.1%}")
    print()
    print(f"CLIP 英文 top-1 一致率 (有效): {en_hit}/{len(valid)} = {en_hit/len(valid):.1%}")
    print(f"CLIP 多语 top-1 一致率 (有效): {zh_hit}/{len(valid)} = {zh_hit/len(valid):.1%}")
    print(f"CLIP 英文 top-1 一致率 (全36): {en_hit}/{N} = {en_hit/N:.1%}")
    print(f"CLIP 多语 top-1 一致率 (全36): {zh_hit}/{N} = {zh_hit/N:.1%}")
    print()
    print("逐类对照（人类命中 -> CLIP top-1 精确召回率）:")
    for c in CONCEPTS:
        cc = class_confusion[c]
        print(f"  {c:9s} n={cc['n_human']:2d}  EN_recall={cc['en_recall']:.1%}  ZH_recall={cc['zh_recall']:.1%}"
              f"  EN_top1={cc['clip_en_top1']}  ZH_top1={cc['clip_zh_top1']}")
    print()
    print(f"Gate 阈值 50%: EN {'通过' if result['gate']['clip_en_pass'] else '未通过'}, "
          f"ZH {'通过' if result['gate']['clip_zh_pass'] else '未通过'}")
    print(f"VERDICT: {result['gate']['verdict']}")


if __name__ == '__main__':
    main()
