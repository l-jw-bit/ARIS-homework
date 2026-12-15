# Research Contract: 码本语义纯度度量（Codebook Semantic Purity）

> **当前选中 idea 的聚焦工作文档。** 创建于 idea 从 `IDEA_REPORT.md` 选出之后，随实现与训练更新。这是会话恢复时 LLM 读取的文件——而非包含 8-12 个候选的完整 IDEA_REPORT。
>
> ✅ **已恢复 cross-model review**：本文档原先在 `REVIEW_UNAVAILABLE` 降级模式下创建（2026-12-11）。2026-12-12 Codex MCP reviewer（gpt-6-astra）已恢复，并已对本文档的 Core Claims 补做 `novelty-check`（Phase C，PROCEED WITH CAUTION, 4/10）与 `research-review`（REVISE → READY）跨模型验证。精化后的方法命题与实验规划见 `IDEA_REPORT.md` 的 Novelty Verification / External Critical Review / Refined Proposal 三节，及 `refine-logs/FINAL_PROPOSAL.md`、`refine-logs/EXPERIMENT_PLAN.md`。注意：Core Claims 中「低纯度是不可控的根源」这一因果断言已被 reviewer 判定为无效推理，精化后撤销；最新核心命题见 `refine-logs/FINAL_PROPOSAL.md`。

## Selected Idea

- **Description**: 提出一个量化「VQ 码本条目语义对齐度」的度量（码本语义纯度）：对每个 code 采样其激活的图像 patch 集，用 CLIP 计算语义一致性（语义熵 / top-1 概念纯度），聚合得到码本语义纯度分布。零训练、纯诊断，回答「现有码本到底有多无语义」这一根本问题。
- **Source**: IDEA_REPORT.md, Idea #1
- **Selection rationale**: ① 信息价值最高——无论结果正负都可发表（正=量化证实「码本无语义」，为后续方法提供基线+动机；负=反直觉发现「码本意外有语义」）；② 零训练成本（days 级）；③ 是本方向所有方法型 idea（语义锚定、概念瓶颈等）的必要前提与定义性度量。

## Core Claims

1. 现有 VQ 码本（VQGAN / TiTok）的语义纯度显著偏低——大量 code 对应多个无关概念，这是纹样生成不可控、不可编辑的根源。
2. 码本语义纯度与码本利用率、生成质量之间存在可量化的关联（低纯度 ↔ 低可控性）。
3. （范围/局限）该度量是「诊断工具」，本身不改进生成，但其量化结论是后续语义对齐方法的必要基线。

## Method Summary

取一个现成的纹样 VQ 模型（VQGAN 或 TiTok，无需训练）。对每个码本条目 code，采样其激活的图像 patch 集（在纹样数据集上跑编码器，统计每个 patch 被量化到哪个 code）。用 CLIP 对每个 code 的 patch 集计算语义一致性：语义熵（patch 集 CLIP 嵌入的熵）与 top-1 概念纯度（patch 集与纹样概念词库的最大匹配比例）。聚合所有 code 得到码本语义纯度分布，报告「语义纯净 code / 语义混杂 code」的比例，并与码本利用率（每个 code 的激活频率）、生成质量（FID）做相关性分析。

## Experiment Design

- **Datasets**: 纹样数据集（优先现有公开纹样/织物图案数据；若无则用 Textile Pattern Generation (2304.00520) 所用的织物数据集，或自建小规模纹样集）。核心是「有语义类别标签」的纹样图集。
- **Baselines**: 对比不同 VQ 模型的码本（VQGAN vs TiTok vs 普通 VQ-VAE），以及不同码本大小（256 / 512 / 1024）。
- **Metrics**: 码本语义纯度（语义熵、top-1 概念纯度）、码本利用率（perplexity / 激活频率分布）、FID（生成质量）。
- **Key hyperparameters**: 码本大小 K、patch 分辨率、CLIP 模型版本（如 ViT-B/32）。
- **Compute budget**: 几乎为零（纯推理 + CLIP 编码），CPU/单卡即可，days 级。

## Baselines

| Method | Dataset | Metric | Score | Source |
|--------|---------|--------|-------|--------|
| VQGAN (2012.09841) | 纹样集 | 语义纯度 | 待测 | 复现/现成权重 |
| TiTok (2406.07550) | 纹样集 | 语义纯度 | 待测 | 现成权重 |
| VQ-VAE (1711.00937) | 纹样集 | 语义纯度 | 待测 | 复现 |

## Current Results

> 随实验完成更新。初始为空。

| Method | Dataset | Metric | Score | Notes |
|--------|---------|--------|-------|-------|
| （待填） | | | | |

## Key Decisions

- 选「码本条目」而非「隐空间向量」作为对齐单元：离散码本是本方向的核心对象，且语义纯度度量可直接服务后续「语义锚定码本」方法。
- 用 CLIP 作为语义判据而非人工标注：可扩展、可复现，代价是 CLIP 对纹样细粒度概念的敏感度需验证。
- 先做诊断（Idea 1）再投入方法（Idea 2）：避免在「码本是否有语义」这个前提未验证时就设计对齐方法。

## Status

- [x] Idea selected
- [ ] Baseline reproduced（VQGAN/TiTok 现成权重跑通）
- [ ] 语义纯度度量实现
- [ ] 多模型/多码本大小对比
- [ ] 纯度-利用率-质量相关性分析
- [ ] 论文草稿
