# Novelty Check Report

> ⚠️ **REVIEW_UNAVAILABLE**：本报告的 Phase C（cross-model verification，Codex MCP / gpt-6-astra + xhigh）因 reviewer 通道不可用（`codex login status` = Not logged in；`reviewer_fallback_provider = null`）**未执行**。以下「Overall Novelty Assessment」为 executor（deepseek-v4-pro）初步判断，**非 cross-model verdict**，恢复 reviewer 后应重跑 Phase C 复核。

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

## Overall Novelty Assessment

- **Score: 4/10**（executor 初判，非 cross-model verdict）
  - 锚点：5/10 = 有清晰邻居但 delta 可辩护，值得 pilot；1-3 = 已有一篇具名论文包含该结果。
- **Recommendation: PROCEED WITH CAUTION**（executor 初判）
  - 按 verdict limits：无「具名论文已包含『码本语义纯度度量』这一具体结果」，故**不能判 ABANDON**。
  - 但 delta **薄**：①「码本缺乏语义」motivation 已被 SGC-VQGAN 占用；②「语义引导码本」方法已被 SGC-VQGAN + SemHiTok 占用（**此点同时威胁 Idea 2「语义锚定码本」**）。
- **Key differentiator（唯一站得住的 delta）**: 把「码本缺乏语义」从*方法动机*转成*可复用、可量化的诊断度量*，并在**纹样域**（SGC-VQGAN/SemHiTok 均为通用自然图像/多模态）首次系统测量「语义纯度 ↔ 生成质量」的关联。
- **Risk（reviewer 会引用的 prior work）**: SGC-VQGAN 的「tokenizer 缺乏语义」claim 会让 reviewer 质疑「度量」的新颖性——除非强调度量是独立的可复用工具，且纹样域提供通用域没有的强结构/可枚举语义。

## Suggested Positioning

「我们首次提出一个可复用的**码本语义纯度度量**（CLIP 语义熵 / top-1 概念纯度），并系统量化了离散码本在**纹样域**的语义对齐度与其利用率、生成质量的关系——把『码本缺乏语义』从 SGC-VQGAN 等工作的*方法动机*升级为*可引用的量化事实*，为语义对齐码本方法提供缺失的诊断基线。」

## 关键提醒（对 Idea 2 的连带影响）

本次查新揭示：**「语义引导/语义对齐码本」已有 2 篇直接工作**（SGC-VQGAN 2024、SemHiTok 2025），均在通用图像/多模态域。这意味着 Idea 2「语义锚定码本（CLIP 对齐码本条目）」的新颖性**同样受威胁**——其 delta 也收窄到「纹样域 + 码本条目级锚定的具体机制」。若推进，需明确与 SGC-VQGAN（segmentation 语义聚类）和 SemHiTok（语义-像素分层码本）的机制差异。
