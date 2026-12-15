# Novelty Check Report

> ✅ **Phase C（cross-model verification）已完成**（2026-12-12，Codex MCP / gpt-6-astra + xhigh）。以下「Overall Novelty Assessment」为 cross-model verdict（非 executor 初判）。verdict_id（reviewer threadId）：`01a268b2-eca5-7ac0-9385-c88df6b2b65b`；trace：`.aris/traces/novelty-check/2026-12-12_run01/`。

---

## Proposed Method

提出一个量化「VQ 码本条目语义对齐度」的度量（码本语义纯度）：对每个 code 采样其激活的图像 patch 集，用 CLIP 计算语义一致性（语义熵 / top-1 概念纯度），聚合得到码本语义纯度分布。零训练、纯诊断，回答「现有码本到底有多无语义」这一根本问题。

## Core Claims

1. **现有 VQ 码本语义纯度低**（大量 code 对应多个无关概念）—— Closest: SGC-VQGAN (2409.06105) —— **Delta**: SGC-VQGAN 已明确 claim「tokenizer 缺乏语义」，此 motivation 不新；但它是「方法动机」，未把「语义纯度」本身做成一个可复用的量化度量。
2. **码本语义纯度与码本利用率、生成质量存在关联** —— Closest: Beyond Stationarity (2602.18896)、NSVQ (2606.11363)、FlowVQ (2610.34828) —— **Delta**: 码本坍缩系列研究的是「码本利用率」（code 是否被用），**非「语义纯度」**（被用的 code 是否语义一致）。「语义纯度 ↔ 生成质量」这个特定轴未见系统测量。
3. **该度量是诊断工具**（本身不改进生成）—— 无直接对手。

## Closest Prior Work

| Paper | Year | 状态 | Overlap | Key Difference |
|-------|------|------|---------|----------------|
| SGC-VQGAN: Semantic Guided Clustering Codebook (2409.06105) | 2024 | ✅ verified | 明确 claim「tokenizer 缺乏语义」，用 segmentation 语义做语义码本 | 是「方法」（语义引导聚类），未提出独立「语义纯度度量」；通用自然图像域 |
| SemHiTok: Semantic-Guided Hierarchical Codebook (2503.06764) | 2025 | ✅ verified | 语义引导层次码本，解耦语义/像素 | 是「tokenizer 架构」，非「诊断度量」；多模态理解/生成域 |
| Beyond Stationarity: Codebook Collapse (2602.18896) | 2026 | ✅ verified | 码本坍缩的理论解释 + 缓解 | 度量「利用率/坍缩」，非「语义纯度」 |
| NSVQ: Mitigating Codebook Collapse (2606.11363) | 2026 | ✅ verified | 码本坍缩（encoder drift） | 同上 |
| FlowVQ: Quantiles to Codebook (2610.34828) | 2026 | ✅ verified | 码本坍缩（flow matching） | 同上 |
| Group-VQ: Self-Extensible Codebooks (2510.13331) | 2025 | ✅ verified | 码本分组优化，缓解坍缩 | 同上 |
| ERVQ: Enhanced Residual VQ (2410.12359) | 2024 | ✅ verified | 码本坍缩（audio codec） | 同上，且是音频域 |

## Overall Novelty Assessment（cross-model verdict，gpt-6-astra / xhigh）

- **Score: 4/10**；**Recommendation: PROCEED WITH CAUTION**（cross-model verdict，verdict_id `01a268b2-eca5-7ac0-9385-c88df6b2b65b`）
  - 该 idea **clears 本次早期查新 gate**，但作为「窄的实证诊断研究」；其更广的 framing（「引入码本语义纯度度量」）已被 prior work 大量覆盖。
  - 锚点：5/10 = 有清晰邻居但 delta 可辩护；1-3 = 已有一篇具名论文包含该结果。无具名论文包含完整「CLIP / 纹样 / 性能分析」组合，故不判 ABANDON。
- **Key differentiator**: 在冻结模型上、用 CLIP 派生概念标签，对**纹样概念**做 per-code 纯度 profile，并检验其与利用率、下游性能的关系——是潜在的协议/实证贡献；但底层纯度与熵统计量本身已确立。
- **Risk（reviewer 会引用的 prior work，比 Phase B 更直接）**:
  - **SGC-VQGAN (2409.06105)**：Table 1 已量「semantic uniqueness」（per-entry 语义类概率 + 阈值超配比），并报告利用率与生成质量——已实现大部分「纯/混杂 code」分析。
  - **Analyzing the Language of Visual Tokens (2411.05001)**：Part Purity = E_z[max_y p(y|z)] 与含 H(Y|Z) 的 NMI，直接预期 top-1 概念纯度与条件语义不确定性。
  - **LEASE / Learning from Semantic Dictionaries (2605.25012)**：Appendix D 已算 VQGAN/DINOv2 token 的条件熵分布。
  - **CLIP-Dissect (2204.10965)**：用 CLIP 做语义诊断的方法学先例。
- **Core-claim 判定**: Claim 1（低纯度→不可控）一般性观察新颖性 LOW，且「root cause」因果断言不被观察性审计支持；Claim 2（纯度↔利用率/质量）是**潜在有用的实证新颖性但尚未证明**；Claim 3（诊断 framing）独立新颖性小。

## Suggested Positioning

「我们首次提出一个可复用的**码本语义纯度度量**（CLIP 语义熵 / top-1 概念纯度），并系统量化了离散码本在**纹样域**的语义对齐度与其利用率、生成质量的关系——把『码本缺乏语义』从 SGC-VQGAN 等工作的*方法动机*升级为*可引用的量化事实*，为语义对齐码本方法提供缺失的诊断基线。」

**Reviewer 的单句诚实 delta**：该扩展把已确立的 code-conditioned 纯度/熵度量应用到冻结的纹样图像 tokenizer 上（用 CLIP 派生概念标签），并检验这些度量是否能在 code 利用率之外解释性能。

## 让剩余贡献「carry」的四个必要条件（reviewer 给出，纳入实验设计）

1. **定义并验证度量**：明确 p(c|k)、purity = max_c p(c|k)、熵 = −Σ_c p(c|k) log p(c|k)；标签须对照人工判断验证（否则低纯度可能反映 CLIP 误差/裁剪歧义/词库不当）。
2. **控制频率混淆**：稀有 code 会显得「完美纯净」（观测少）；分离未使用 code、保证足够支持度、报告不确定性，并与保留概念频率的基线对比。
3. **让 Claim 2 可辨识**：单 tokenizer + 单数据集只有一个 model-level FID，需多模型/多 checkpoint 或另设评估设计；若保留「可控性」claim 需直接测编辑/控制成功率。
4. **解决 patch 对应假设**：TiTok 无固定 latent↔patch 对应，不能直接用空间 tokenizer 的 patch 分配协议；从空间 VQ 模型开始或另做 attribution。

## 关键提醒（对 Idea 2 的连带影响）

本次查新揭示：**「语义引导/语义对齐码本」已有 2 篇直接工作**（SGC-VQGAN 2024、SemHiTok 2025），均在通用图像/多模态域。这意味着 Idea 2「语义锚定码本（CLIP 对齐码本条目）」的新颖性**同样受威胁**——其 delta 也收窄到「纹样域 + 码本条目级锚定的具体机制」。若推进，需明确与 SGC-VQGAN（segmentation 语义聚类）和 SemHiTok（语义-像素分层码本）的机制差异。
