# Paper Plan（诊断型负结果）

**Title**（working）: The Oracle Comes First: A Pre-Registered Audit of CLIP-Based Labels for Chinese Ornaments
**One-sentence contribution**: We report a pre-registered audit in which two fixed CLIP-based labeling configurations failed a 50% human-agreement gate (10/27 and 13/27 matches on valid crops), blocking semantic interpretation of a VQ codebook-purity analysis; we provide the diagnostic protocol and characterize prediction concentration in the evaluated sample.
**Venue**: ICLR（负结果诊断型定位；正文 4–6 页，不撑满 9 页）
**Type**: empirical / diagnostic negative result
**Date**: 2026-12-12
**Page budget**: 5–6 页正文（至 Conclusion 结束，不含参考文献与附录）
**Section count**: 6

---

## 元数据（诚实声明）

- **这是负结果，不是方法论文**。核心可发表点只有两个：①一个可复用、**已注册**的诊断协议；②一个实证发现——被测 CLIP 零样本配置在细粒度中文纹样上未通过人类一致率验收门，并给出失效模式。
- **体量限制（已承认）**：单 tokenizer（VQGAN f=16 K=1024）、单数据集（36 张 bootstrap / 6 类）、单标注者（κ 无法计算）。这些是 R1/R2/R3 风险的具体化，必须在正文 Limitations 里写清楚。
- **不主张**：码本「有/无语义」的任何结论；C2 预测有用性（未进 P2）；「新度量」（底层统计量已有 SGC-VQGAN / Analyzing the Language of Visual Tokens / LEASE 先例）。
- **措辞纪律（审阅者强制）**：不写「CLIP 不适合中文纹样」这类总体断言，只写「两个被测配置在评估样本上未通过预注册验收门」。不写「系统性失效」，只写「预测集中/坍缩到某类（在本样本上）」。不写「结论对标注者数量不敏感」（已撤回）。

---

## Claims-Evidence Matrix

| Claim | 证据 | 状态 | Section |
|-------|------|------|---------|
| **核心负结果**：两个被测 CLIP 配置在评估样本上未通过预注册人类一致率验收门 | 人类验证 Gate：EN top-1 一致率 10/27=37.0%（Wilson95% [21.5%,55.8%]）、ZH 13/27=48.1%（[30.7%,66.0%]），均 <50% 阈值 | ✅ 支持（预注册 Gate 裁决 STOP） | §4.1 |
| **失效模式**：CLIP 预测集中到单一主导类，且 geometric/cloud 召回率为 0% | EN winding 21/36(58%)、geometric 0；ZH dragon 18/36(50%)、geometric 0；逐类精确召回率 geometric 0%/cloud 0% | ✅ 支持 | §4.2 |
| **纯度数字不可解读**：激活加权纯度相对 null 无稳健信号，但该数字不能解释为「code 语义」 | EN obs 0.594 vs null 0.591（p=0.43）；ZH 0.548 vs null 0.518（p=0.031，边缘） | ⚠️ 不可解读（oracle 未过验收门） | §4.3 |
| **协议**：度量 + 支持度受控 null + 人类验证 Gate 是可复用诊断协议 | 管线全跑通：VQGAN recon MSE 0.0148、256 code/crop、448/1024 利用率；null 2 万次 shuffle 支持度分层 | ✅ 支持（「可复用实现 + 已记录应用」，不称「方法论新贡献」） | §3、§5 |

> 注：本项目未产出 `CLAIMS_FROM_RESULTS.md`（未走 `/result-to-claim`），以上 claims 从 `FINAL_PROPOSAL.md` 的 C1/C3 + `PHASE1_FINDINGS.md` + `HUMAN_VALIDATION_RESULTS.md` 提取，均标 `[unadjudicated]`。

---

## Structure

### §0 Abstract
- **What we achieve**: 一个预注册的人类一致率验收门显示，两个被测 CLIP 配置在细粒度中文纹样 crop 上未通过（10/27 与 13/27）。
- **Why it matters / is hard**: 任何「码本语义」诊断工作的结论都取决于 oracle 可靠性；oracle 未过验收门时，纯度数字无法区分「code 无选择性」与「oracle 失效」。细粒度文化纹样（云纹/回纹/缠枝/龙纹/花卉/几何）是 CLIP 预训练分布覆盖薄弱的类别。
- **How we do it**: 冻结 VQGAN 编码 36 张纹样 crop（6 类 × 6）→ 度量 + 支持度受控 null → 人类标注 Gate 比对 CLIP top-1。
- **Evidence**: 明确给出 36→27 样本流动、27 例一致率子集的选择依据、EN 37.0% / ZH 48.1%、以及下游语义解释被阻断的后果。
- **Most remarkable result**: geometric 与 cloud 的 CLIP top-1 精确召回率为 0%（CLIP 全局从不预测这两类）。
- **Estimated length**: 180–220 words
- **Self-contained check**: 可独立理解（含数字与样本量）。

### §1 Introduction
- **Opening hook**: 离散码本（VQ codebook）长期被假设为「无语义」，但量化「无语义」需要先有一个可信的语义 oracle。CLIP 零样本是社区默认选择，却很少在**细粒度文化纹样**这种预训练覆盖薄弱的领域被验证。
- **Gap / challenge**: 现有「码本语义」文献（SGC-VQGAN、Analyzing the Language of Visual Tokens、LEASE）直接信任 CLIP 作为语义标注器，缺少一个「先验证 oracle 再谈语义」的预注册门槛。
- **One-sentence contribution**: 同上。
- **Approach overview**: 把「oracle 验证」本身做成一个预注册 Gate：度量 → 支持度受控 null → 人类标注比对，任一环失败即停止语义解释。
- **Key questions**: ① 被测零样本 CLIP 配置能否可靠判别细粒度中文纹样概念？② 预测如何集中？③ 一个预注册的诊断协议能否在「garbage-in」进入下游结论前拦截它？
- **Contributions**（2 bullets，保持一贯）:
  1. 一个**预注册的诊断协议**（度量 + 支持度受控 null + 人类验证 Gate），用于在任何「码本语义」结论前验证语义 oracle。
  2. 一个**实证审计负结果**：两个被测 CLIP 配置（EN ViT-B/32 + 多语 XLM-R）在细粒度中文纹样 6 类上未通过 50% 一致率验收门（10/27、13/27），并刻画了预测集中模式（不单列「失效模式」为第三个贡献）。
- **Results preview**: EN 37.0% / ZH 48.1% < 50% → Gate 触发 STOP。
- **Hero figure**: Fig 1 = 总体 EN/ZH 一致率（含分母与 Wilson 区间）对照 50% 注册线，叠加逐类混淆计数。**不做**逐类 50% 线（会暗示不存在的类别级 gate）。
- **Estimated length**: 1–1.2 页
- **Key citations**: CLIP (2103.00020)、VQGAN (2012.09841)、SGC-VQGAN (2409.06105)、CultureCLIP（域外失效背景）。
- **Front-loading check**: 扫读读者在方法前即知「被测配置未过验收门、STOP、负结果」。

### §2 Related Work
- **Subtopics**（按三个问题组织，非逐篇列举）:
  1. **视觉 token 编码了什么语义结构？**（SGC-VQGAN、SemHiTok、Analyzing the Language of Visual Tokens）——作为动机保留。
  2. **CLIP 衍生标签何时无法捕获目标概念？**（CultureCLIP 2507.06210、ARO 2210.01936 作为诊断先例）——与本文最直接相关。
  3. **本协议如何约束从这些标签得出的结论？**——本文定位。
- **Positioning**: 本文不与上述任何方法竞争；本文填补的是「在信任 oracle 之前先验证 oracle」这一被忽略的前置环节。
- **压缩**：码本利用率/坍缩方法（Beyond Stationarity、NSVQ、FlowVQ、Group-VQ）压缩为一段；**删除 ERVQ**（audio codec，与视觉语义审计无关）。
- **Minimum length**: ~0.4 页（负结果压缩，但需合成而非罗列）。
- **Organization rule**: 按「语义标注的信任假设」这条主线组织。

### §3 Diagnostic Protocol（方法/协议）
- **Notation**: crop 集 X；code k 的激活 patch 集 S_k；n_k=|S_k|；n_{kc} = S_k 中属概念 c 的计数；p̂(c|k)=n_{kc}/n_k；P_k=max_c p̂(c|k)；H_k=−Σ_c p̂(c|k)log p̂(c|k)；activation-weighted purity = Σ_k p(k)·P_k。
- **问题形式化**: 在信任任何「码本语义」结论前，先验证语义 oracle 的判别可靠性。
- **协议三步**（预注册，记录执行顺序）:
  1. **度量**：VQGAN f=16 编码 256×256 crop → 16×16=256 code → p̂/P_k/H_k/activation-weighted purity。
  2. **支持度受控 null**：标签 shuffle（保留边缘分布 + code 分组）2 万次，按 n_k≥{1,3,5,10} 报告（说明是嵌套敏感性分析还是真实分层）。
  3. **人类验证 Gate**：人类多标签标注 vs CLIP top-1，最宽松口径（top-1 ∈ 人类命中集合即算对），阈值 50%，未过 → STOP。
- **注册与可复现**（审阅者要求的具体 substance）：给出注册记录与时间戳、可执行分析脚本、标注说明、精确决策规则；null 的置换单元/固定量/类别频率与 code 支持度如何保留/crop 相关性如何处理。
- **Formal statements**: 无定理（负结果诊断型）。
- **定位**：描述为「可复用实现 + 已记录应用」，不称「方法论新贡献」。
- **Estimated length**: 1.2 页

### §4 Experiments / Main Results（审阅者建议的重排顺序）
- **Figures planned**:
  - Fig 1（hero）: 总体 EN/ZH 一致率（含分母 + Wilson 区间）vs 50% 注册线，叠加逐类混淆计数。
  - Fig 2（可选，仅当信息增量）: 示例 crop 图 + 人类标签 vs CLIP 预测。
  - Table 1: Gate 裁决表（EN 37.0% / ZH 48.1% vs 50% → STOP，含 Wilson 区间）。
  - Table 2: 逐类混淆矩阵（人类命中 → CLIP top-1 精确召回率 + 分布，来自 `human_validation.json.class_confusion`）。
  - Table 3（附录）: 支持度分层 null 结果。
- **Data source**: `results/phase1/{metrics.json, zh_metrics.json, null.json, human_validation.json, per_crop.csv, zh_per_crop.csv}`。
- **§4.1 人类验证 Gate（核心，先呈现）**: 样本流动（36→27，9 张排除原因）；EN 10/27=37.0% [21.5%,55.8%]、ZH 13/27=48.1% [30.7%,66.0%] < 50% → STOP。
- **§4.2 误差结构**: 逐类混淆 + 预测集中（EN→winding 21/36、ZH→dragon 18/36；geometric/cloud 召回率 0%）。
- **§4.3 纯度解释受限**: 报告已算的度量 + null（EN p=0.43、ZH p=0.031），但明确其「人类语义纯度」解读在 Gate 失败后不被支持。

### §5 Discussion / Analysis
- **为什么这个负结果有用**: 它拦截了一个会在下游「码本语义」结论里传播的 garbage-in；它说明「码本无语义」这类叙述在细粒度文化纹样上无法用被测 CLIP 配置负责任地量化。
- **诊断协议的可复用性**: 三步协议可迁移到任何「用 CLIP 做语义 oracle」的 domain-specific 工作。
- **失效模式的机制猜想（谨慎）**: 细粒度纹样在 CLIP 预训练分布中覆盖率低；英文「meander/winding」的跨语言同形歧义（河流弯道 vs 回纹）是已知噪声源之一。
- **一个概念性限定**: top-1 一致率低不等于纯度无语义——类别名的某种一致置换可同时摧毁一致率却保留类别划分与纯度。Gate 支持「停止」，但不是「所有结果统计量都无语义」的证明。
- **Estimated length**: 0.6 页

### §6 Conclusion & Limitations
- **Restatement**: 负结果 + 协议 + 失效模式三件事。
- **Limitations**（诚实，重点写）:
  1. 单 tokenizer/单数据集/36 张 bootstrap；
  2. 单标注者，κ 未算——**且 ZH 门对单张标签翻转敏感**（13/27→14/27=51.9%），标注变异稳健性未验证；
  3. 未进 P2（编辑有用性），不主张任何预测性结论；
  4. 仅两个 CLIP 配置，且二者共享图像编码器/训练谱系，EN/ZH 对比不隔离「语言效应」；
  5. 依赖所选 prompt 与 taxonomy；
  6. 阈值裁决的不确定性（尤其 ZH）。
- **Future work**: ①换更强 oracle（CN-CLIP / 多模态 VLM）作为独立新一轮；②补第二标注者补齐 κ；③扩大语料与概念词库；④未来协议修订可加类别级/不确定性感知的门。
- **Estimated length**: 0.5 页

---

## Figure Plan

| ID | Type | Description | Data Source | Priority |
|----|------|-------------|-------------|----------|
| Fig 1 | Hero | 总体 EN/ZH 一致率（含分母 + Wilson 区间）vs 50% 注册线，叠加逐类混淆计数 | `human_validation.json` | HIGH |
| Fig 2 | 示例 crop（可选） | 示例 crop 图 + 人类标签 vs CLIP 预测（仅当信息增量） | `assets/corpus/crops/` | MEDIUM |
| Table 1 | Gate 裁决表 | EN 37.0% / ZH 48.1% vs 50% → STOP（含 Wilson 区间） | `human_validation.json` | HIGH |
| Table 2 | 逐类混淆矩阵 | 人类命中 → CLIP top-1 精确召回率 + 分布 | `human_validation.json.class_confusion` | HIGH |
| Table 3 | null 分层表 | n_k≥{1,3,5,10} obs vs null p 值（入附录） | `null.json` | MEDIUM |

**Hero Figure (Fig 1) 详细要求**: 总体 EN/ZH 一致率（10/27、13/27）带 Wilson 误差条，对照 50% 注册阈值线；下方叠加逐类混淆计数。读者一眼看出：①两个配置都在 50% 线下；②geometric/cloud 召回率为 0（CLIP 从不预测）。**不在逐类面板上画 50% 线**（注册的是总体阈值，非类别级 gate）。caption 草案：「Overall CLIP top-1 vs. human-label agreement (valid crops, n=27) against the pre-registered 50% gate, with 95% Wilson intervals. Both English (ViT-B/32) and multilingual (XLM-R) configurations fall below the gate; per-class recall shows geometric and cloud at 0% (never predicted).」

---

## Citation Plan

- §1 Intro: CLIP (2103.00020) [问题背景]、VQGAN (2012.09841) [码本背景]、SGC-VQGAN (2409.06105) [最接近的语义码本工作]、CultureCLIP (2507.06210) [域外失效背景]。
- §2 Related: ①码本语义: SGC-VQGAN (2409.06105)、SemHiTok (2503.06764)、Analyzing the Language of Visual Tokens (2411.05001)、LEASE；②CLIP 衍生标签失效: CultureCLIP (2507.06210)、ARO (2210.01936)；③码本坍缩/利用率（压缩为一段）: Beyond Stationarity (2602.18896)、NSVQ (2606.11363)、FlowVQ (2610.34828)、Group-VQ (2510.13331)——**删除 ERVQ**（audio codec）。
- §3 Method: VQGAN (2012.09841)、CLIP (2103.00020)。
- 全部 citation 在 `/paper-write` 阶段**逐条验证**（作者/年份/venue，禁从记忆生成 BibTeX）；未验证者标 `[VERIFY]`。

---

## 关键诚实性检查（写前必读）

1. **不 overclaim**：任何句子不得暗示「码本确实无语义」——我们只证明了「两个被测 CLIP 配置在该样本上未通过预注册验收门」。
2. **标注者限制必须显式声明**：κ 无法计算，写进 Limitations；**不写「结论不敏感」**（已撤回），改为「ZH 门对单张标签翻转敏感，标注变异稳健性未验证」。
3. **null 结果的正确解读**：EN p=0.43 不是「code 无选择性」的证据，是「oracle 未过验收门使得纯度数字不可解读」的证据。
4. **逐类数字用精确召回率**：geometric/cloud = 0%（不是 14%）。
5. **所有数字从 `results/phase1/` 直接引用**，不凭记忆。

---

## Next Steps

- [ ] `/paper-write` 起草 LaTeX（含上述 6 节）
- [ ] `/paper-figure` 生成 Fig 1 / Fig 2（从 human_validation.json / metrics.json）
- [ ] `/paper-compile` 编译 PDF
- [ ] 更新 `research_contract.md` 与 `EXPERIMENT_TRACKER.md` 为负结果收敛状态
