# Claim & Citation Audit —— 负结果论文收敛前诚实性核查

> **⚠️ 历史快照（2026-12-13），纯度数字已过时。** 本文的激活加权纯度（EN 0.594 / ZH 0.548，p=0.43 / 0.031）
> 来自修正前的计数口径——当时脚本用 `n_k[kk] += 1`，同一 crop 内重复码字被少算（5,547 次，应为 9,216 次）。
> 现行论文的对应数值为 **EN 0.612 (p=0.19) / ZH 0.557 (p=0.089)**，见 `paper/sections/` 与 `results/phase1/`。
> 下文原文保留未改，仅作审计过程记录；门槛类数字（10/27、13/27、逐类召回、κ）不受影响，仍然成立。

> 日期：2026-12-13。对 `paper/` 负结果论文的每一个数字、每一处比较、每一条引用做零上下文核查。
> 原则：所有数字必须能从 `results/phase1/` 原始文件回溯，所有引用必须经 arXiv API 验证真实。

## 1. Claim Audit（数字 vs 原始数据）

| # | 论文声明 | 原始数据源 | 核对 |
|---|---------|-----------|------|
| 1 | EN top-1 一致率 10/27=37.0% | `human_validation.json.clip_en_agreement` {hit:10,n:27} | ✅ |
| 2 | ZH top-1 一致率 13/27=48.1% | `human_validation.json.clip_zh_agreement` {hit:13,n:27} | ✅ |
| 3 | EN winding 21/36, meander 10/36, cloud 0, geometric 0 | `metrics.json.clip_label_counts` | ✅ |
| 4 | ZH dragon 18/36, geometric 0 | `zh_metrics.json.clip_label_counts` | ✅ |
| 5 | EN 纯度 0.594 vs null 0.591, p=0.43 | `metrics.json`(0.5937) + `null.json`(0.5907, p=0.4279) | ✅ |
| 6 | ZH 纯度 0.548 vs null 0.518, p=0.031 | `zh_metrics.json`(0.5484) + `zh_null.json`(0.5183, p=0.0306) | ✅（补落盘） |
| 7 | 448/1024 codes used | `metrics.json.code_utilization`=0.4375 | ✅ |
| 8 | 人类分布 floral 11/geometric 7/dragon 6/winding 5/meander 3/cloud 3 | `human_validation.json.human_class_distribution` | ✅ |
| 9 | κ：noise 0.84 / meander 0.84 / dragon 0.89 / floral 0.88 / geometric 0.84 / winding 0.46 / cloud −0.07 / macro 0.64 | `inter_annotator.json.kappa` | ✅ |
| 10 | 四口径 Gate：liu 37.0/48.1、wang 34.5/41.4、union 44.4/48.1、inter 27.6/41.4 | `inter_annotator.json.gates` | ✅ |
| 11 | Wilson 区间 EN [21.5%,55.8%]、ZH [30.7%,66.0%] | `human_validation.json` / `inter_annotator.json` wilson 字段 | ✅ |
| 12 | null 分层（附录）：0.594/0.592/0.588/0.494 vs 0.591/0.589/0.585/0.490, p=0.43/0.43/0.44/0.39 | `null.json.supports` | ✅ |
| 13 | recon MSE 0.0148 | 无落盘 | ⚠️ **已修正**（见 §3） |

## 2. Citation Audit（9 条引用，arXiv API 逐条验证）

全部 9 条 arXiv 编号经 `export.arxiv.org` 验证为真实存在，标题/作者/年份/类别匹配，无幻觉引用：

| key | arXiv | 标题（验证） | 上下文是否恰当 |
|-----|-------|-------------|--------------|
| esser2021taming | 2012.09841 | Taming Transformers for High-Resolution Image Synthesis | ✅ VQGAN |
| radford2021clip | 2103.00020 | Learning Transferable Visual Models From Natural Language Supervision | ✅ CLIP |
| yuksekgonul2022when | 2210.01936 | When and why vision-language models behave like bags-of-words… | ✅ ARO 诊断先例 |
| ding2024sgc | 2409.06105 | SGC-VQGAN: …Semantic Guided Clustering Codebook | ✅ 码本语义 |
| chan2024analyzing | 2411.05001 | Analyzing The Language of Visual Tokens | ✅ 码本语义 |
| chen2025semhitok | 2503.06764 | SemHiTok: …Semantic-Guided Hierarchical Codebook… | ✅ 码本语义 |
| huang2025cultureclip | 2507.06210 | CultureCLIP: …Cultural Awareness… | ✅ CLIP 域外失效 |
| zheng2025group | 2510.13331 | Group-Wise Optimization for Self-Extensible Codebooks… | ✅ 码本利用率 |
| lu2026beyond | 2602.18896 | Beyond Stationarity: Rethinking Codebook Collapse… | ✅ 码本坍缩 |

## 3. 发现并修复的问题

1. **ZH null 数据缺失（重要）**：论文 §4.3/appendix 引用「ZH 0.548 vs null 0.518, p=0.031」，但 `phase1_clip_zh.py` 的 docstring 声称「重跑 null 得 zh_null.json」，代码里**从未实际运行 null**，`null.json` 只含 EN。→ 新增 `scripts/phase1_null_zh.py` 重算，落盘 `zh_null.json`，结果（0.5484/0.5183/p=0.0306）**与论文引用一致**，数字本身正确，仅缺落盘，已补齐。
2. **recon MSE 口径错误（重要）**：论文 §3 写「reconstruction MSE 0.0148」，该值是**单张 crop（idx 5）**的 MSE，非整体；36 张均值实为 **0.049**（中位数 0.040）。→ 新增 `scripts/compute_recon_mse.py` 重算并落盘 `recon.json`，论文修正为「mean 0.049 (median 0.040)」。
3. **中文导致编译失败**：§3 含中文 glosses「云纹/回纹/…」，pdflatex 无法处理。→ 移除（introduction 已用拼音+英文给出对照）。
4. **null 类数口径**：`phase1_null.py` 用 `clip_labels.max()+1` 推断类数=5（因 cloud/geometric 从未被 EN CLIP 预测）。这是「在 CLIP 预测分布内 shuffle」的合理口径，但需知晓——null 检验保留的是 CLIP 自己的标签边缘分布，而非固定 6 类。已在理解层面记录，未改论文（论文未声称固定 6 类 null）。

## 4. 结论

- **claim-audit**：13 项数字核查，12 项直接一致，1 项（recon MSE）已修正为准确口径。
- **citation-audit**：9 条引用全部真实、上下文恰当、BibTeX 由 arXiv API 元数据生成（非记忆生成）。
- 论文数字现可全部从 `results/phase1/`（含新增 `zh_null.json`、`recon.json`）回溯。
