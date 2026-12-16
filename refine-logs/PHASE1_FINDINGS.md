# Phase 1 度量与验证 —— 执行结果（2026-12-12）

> **⚠️ 历史快照（2026-12-12），纯度数字已过时。** §2.2 表格的观测纯度与 p 值
> （EN 0.594 / null 0.591 / p=0.43；ZH 0.548 / null 0.518 / p=0.031）来自修正前的计数口径——
> 当时脚本用 `n_k[kk] += 1`，同一 crop 内重复码字被少算（5,547 次，应为 9,216 次）。
> 现行论文的对应数值为 **EN 0.612 / null 0.607 / p=0.19** 与 **ZH 0.557 / null 0.542 / p=0.089**，
> 两组在任一支持度阈值下都不与 null 分离，「边缘显著」的表述随之撤回。
> 下文原文保留未改，仅作过程记录；门槛类数字（10/27、13/27、逐类召回、κ）不受影响，仍然成立。

> grounded 在 `EXPERIMENT_PLAN.md` Phase 1；由 `/run-experiment` 执行。
> 结论先行：**测量管线已完整跑通；但 CLIP 作为「中文纹样概念」零样本语义 oracle 不成立**（英文与多语模型均坍缩到单一主导类，纯度相对 null 无稳健信号）。这触发了预注册的 C3 门（人类验证）——这是决定性的下一步。

## 1. 环境与管线（已全部跑通）

| 组件 | 状态 | 验证 |
|------|------|------|
| VQGAN ImageNet f16 K=1024 | ✅ 已加载（heibox ckpt 958MB 已下） | state_dict 0 missing / 0 unexpected；单 crop 编码 16×16=256 code，recon MSE **均值 0.049 / 中位 0.040**（范围 0.006–0.190，归一化 [-1,1]）；见 `results/phase1/recon.json` |
| 编码实现 | ✅ `scripts/vqgan_model.py`（轻量 loader，避开 pytorch_lightning/lpips/discriminator 重依赖） | — |
| CLIP 英文 oracle | ✅ `ViT-B-32/openai`（151M） | 经 hf-mirror 下载 |
| CLIP 多语 oracle | ✅ `xlm-roberta-base-ViT-B-32/laion5b_s13b_b90k`（366M） | 经 hf-mirror 下载；需 `transformers` |
| 度量 | ✅ `scripts/phase1_measure.py` / `phase1_clip_zh.py` | codes / clip_probs / P_k / H_k / n_kc 落盘 `results/phase1/` |
| null 检验 | ✅ `scripts/phase1_null.py`（标签 shuffle，2 万次，支持度分层） | `results/phase1/null.json` |

## 2. 核心发现（诚实、可复现）

### 2.1 CLIP 零样本分类坍缩（无论英文/多语）

对 36 张 crop（6 类 × 6），CLIP 类别分布：

| oracle | 分布（6 类计数） | 主导类占比 | vs 检索标签一致率 |
|--------|-----------------|-----------|------------------|
| 检索（采集协议标签，本身含噪声） | 6/6/6/6/6/6（均匀） | — | — |
| 英文 ViT-B/32 | winding 21 / meander 10 / dragon 3 / floral 2 / **cloud 0 / geometric 0** | 58% | 30.6%（剔除噪声 33.3%） |
| 多语 XLM-RoBERTa | **dragon 18** / meander 11 / floral 3 / winding 3 / cloud 1 / geometric 0 | 50% | 38.9%（剔除噪声 40.0%） |

- 英文模型把几乎所有「纹样」判成 winding（缠枝/卷草），中文多语模型把几乎一半判成 dragon（龙纹）。
- geometric（几何纹）在两个 oracle 下均为 0 —— 6 类里最可分的几何类反而最差，说明零样本决策边界在本任务上是退化的。

### 2.2 纯度相对支持度受控 null 无稳健信号

activation-weighted purity = Σ_k p(k)·P_k（仅用 code ID 的最佳分类器准确率）：

| oracle | 观测纯度 | null 均值 | p 值 |
|--------|---------|----------|------|
| 英文 ViT-B/32 | 0.594 | 0.591 | **0.43**（不显著） |
| 多语 XLM-RoBERTa | 0.548 | 0.518 | **0.031**（边缘显著） |

- 英文 oracle 下，观测纯度完全由类别不平衡解释（null 即 0.591），**无超出随机**。
- 多语 oracle 下有一丝边缘信号（p=0.03），但由「dragon 50% 主导」驱动，且该 oracle 本身分类不可靠（38.9%），不足以上升为语义主张。

### 2.3 判断

这两点合起来 = **CLIP 不适合作为该「中文纹样词库/尺度」的零样本语义 oracle**。当前纯度数字无法区分「code 确实缺乏语义选择性」与「oracle 坏了（garbage-in）」。这正是 EXPERIMENT_PLAN 预注册 C3 门要拦截的情形：**必须做人类验证，比较 CLIP vs 人类标注**。

## 3. 噪声 crop 清单（检索协议产生的误入，已定位，共 6 张）

`cloud`（3 张噪声）：KakehashiHT（桥）、M_rou_z_br_Epinephelus_radiatus（鱼类标本 ×2）
`meander`（3 张噪声）：CADAL11103362 / CADAL11105744（djvu 年鉴扫描）、Meandering_Mississippi（河流）

> 这是 FINAL_PROPOSAL R3 的具体化：英文 `meander`（撞河流）与 `cloud`（撞鱼/桥）检索歧义。已在 `ASSETS.md §2.4` 记录，需在人类 curation 中剔除。

## 4. 下一步（决策点）→ 已裁决

预注册 Gate 已执行：**人类验证未通过 → STOP（停止语义解释）**。完整裁决见 `HUMAN_VALIDATION_RESULTS.md`。

**裁决摘要**：

| 判据（预注册 §5） | 观测值 | 阈值 | 判定 |
|-------------------|--------|------|------|
| CLIP 英文 top-1 vs 人类一致率 | **37.0%**（10/27） | 50% | ❌ 未通过 |
| CLIP 多语 top-1 vs 人类一致率 | **48.1%**（13/27） | 50% | ❌ 未通过 |

人类标注（1 名标注者，36 张 = 9 噪声 + 27 有效，覆盖度 100%）。在**最宽松口径**（CLIP top-1 命中人类多标签集合中任意一个即算对）下两个被测配置均 <50%。逐类精确召回率（CLIP top-1 == 该类）显示：geometric（几何纹）与 cloud（云纹）召回率均为 **0%**——两个 oracle 全局**从未预测**这两类，人类标 geometric 的 7 张全被判成 meander/winding/dragon，与 §2.1 的「geometric=0 坍缩」完全一致。

**后果**：
- ❌ 不进 P2（编辑有用性实验）：语义 oracle（被测 CLIP 配置）未通过验收门，且人类标签仅 27 张 bootstrap 不足以支撑 held-out 编辑预测对比。
- ✅ 贡献降级为**可发表负结果**：(1) 诊断协议（度量 + 支持度受控 null + 人类验证 Gate）作为可复用资产；(2) 实证发现——被测 CLIP 零样本配置在细粒度中文纹样 6 类词库上未通过人类一致率验收门（EN 37.0% / ZH 48.1%），失效模式为「几何/云纹召回率 0%」「英文→缠枝/中文→龙纹」坍缩。
- ⏸️ 不重跑纯度度量（Gate 未通过，不进入「人类标签替换 CLIP」分支）。

**诚实 caveat**：协议 §5 要求 ≥2 名标注者报告 Cohen's κ，当前仅 1 名（liu），κ 无法计算。此前「结论对标注者数量不敏感」的说法已被撤回：ZH 门 13/27=48.1% 对单张标签翻转敏感（翻一张即 14/27=51.9% >50%），因此 ZH 的 STOP 裁决依赖该标注者，标注变异稳健性尚未验证（见 `HUMAN_VALIDATION_RESULTS.md §4`）。
