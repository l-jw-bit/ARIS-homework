# Novelty Dossier — Phase C Cross-Model Verification

> 本 dossier 供 cross-model reviewer（gpt-6-astra, xhigh）对「码本语义纯度度量」idea 做独立查新核验。
> 方法描述与 Core Claims 取自 `idea-stage/docs/research_contract.md` 的 Selected Idea；候选论文为 Phase B 多源检索结果（7 篇，全部 `verified via arxiv`）。

## Proposed Method（Selected Idea）

提出一个量化「VQ 码本条目语义对齐度」的度量（码本语义纯度，Codebook Semantic Purity）：对每个 code 采样其激活的图像 patch 集，用 CLIP 计算语义一致性（语义熵 / top-1 概念纯度），聚合得到码本语义纯度分布。零训练、纯诊断，回答「现有码本到底有多无语义」这一根本问题。

具体：取一个现成的纹样 VQ 模型（VQGAN 或 TiTok，无需训练）。对每个码本条目 code，采样其激活的图像 patch 集（在纹样数据集上跑编码器，统计每个 patch 被量化到哪个 code）。用 CLIP 对每个 code 的 patch 集计算语义一致性：语义熵（patch 集 CLIP 嵌入的熵）与 top-1 概念纯度（patch 集与纹样概念词库的最大匹配比例）。聚合所有 code 得到码本语义纯度分布，报告「语义纯净 code / 语义混杂 code」的比例，并与码本利用率（每个 code 的激活频率）、生成质量（FID）做相关性分析。

## Core Claims（需要逐条判断新颖性）

1. **现有 VQ 码本语义纯度低**——大量 code 对应多个无关概念，这是纹样生成不可控、不可编辑的根源。
2. **码本语义纯度与码本利用率、生成质量之间存在可量化的关联**——低纯度 ↔ 低可控性。
3. **该度量是「诊断工具」**——本身不改进生成，但其量化结论是后续语义对齐方法的必要基线。

## Candidate Papers（Phase B 检索结果，均已 verified via arxiv）

| Paper | Year | arXiv | 与本文的关系 |
|-------|------|-------|-------------|
| SGC-VQGAN: Semantic Guided Clustering Codebook | 2024 | 2409.06105 | 明确 claim「tokenizer 缺乏语义」，用 segmentation 语义做「语义引导聚类码本」——最接近的「语义码本」方法 |
| SemHiTok: Semantic-Guided Hierarchical Codebook | 2025 | 2503.06764 | 语义引导层次码本，解耦语义/像素——另一篇「语义引导码本」方法 |
| Beyond Stationarity: Codebook Collapse | 2026 | 2602.18896 | 码本坍缩（利用率）的理论解释 + 缓解 |
| NSVQ: Mitigating Codebook Collapse | 2026 | 2606.11363 | 码本坍缩（encoder drift）缓解 |
| FlowVQ: Quantiles to Codebook | 2610 | 2610.34828 | 码本坍缩（flow matching） |
| Group-VQ: Self-Extensible Codebooks | 2025 | 2510.13331 | 码本分组优化，缓解坍缩 |
| ERVQ: Enhanced Residual VQ | 2024 | 2410.12359 | 码本坍缩（audio codec） |

（注：VQGAN 2012.09841 / TiTok 2406.07550 / VQ-VAE 1711.00937 / Textile Pattern Generation 2304.00520 为方法背景与基线，非 novelty 威胁，此处不重复。）

## Questions for the Reviewer

请独立判断并回答：

1. 该方法（码本语义纯度度量）是否新颖？是否已有具名论文包含「码本语义纯度度量」这一具体结果？
2. 最接近的 prior work 是什么？delta 是什么？
3. Core Claim 1 / 2 / 3 各自的新颖性如何？是否被上述候选论文（或你检索到的其它论文）占用？
4. 给出 Overall Novelty Assessment：Score (X/10)、Recommendation (PROCEED / PROCEED WITH CAUTION / ABANDON)、Key differentiator、Risk（reviewer 会引用的 prior work）。
5. 用一句话诚实陈述 delta（可被 reviewer 验证）。

=== NOVELTY VERDICT LIMITS (these bound how you judge, never how widely you search) ===
Search exhaustively; judge calibrated. Two failures waste months equally:
passing an idea a published paper already contains, and killing a viable idea
because the territory has neighbors.
1. Proximity is information, not a verdict. Someone working nearby goes in the
   report; it is not by itself a reason to reject.
2. ABANDON has exactly one qualification: a specific published paper already
   contains this result — name that paper. No named paper, no ABANDON.
3. Crowded-but-deltaed is PROCEED: state the delta in one sentence a reviewer
   could verify. Thin or contested delta is PROCEED WITH CAUTION — say what
   would make it carry, not why it should die. CAUTION is not a safe middle:
   if you cannot name the specific thing that makes the delta thin, the
   verdict is PROCEED.
4. Concurrent or competing work is not a veto. That is a race — report it and
   let the user decide whether to run it.
5. A direct attack on a central problem is legitimate novelty when nobody has
   executed it well. "This area is hot" does not mean "this area is taken."
6. This check is an early gate, never the last one — more triage, pilots, or
   external review still stand between any idea and a paper, whatever order
   this run uses. A wrongly passed idea dies cheaply at one of them; a wrongly
   killed idea is never seen again. When torn between two verdicts, choose the
   more permissive one.
Say plainly when an idea clears the check. Do not manufacture overlap.
