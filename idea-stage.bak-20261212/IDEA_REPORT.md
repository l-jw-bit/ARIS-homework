# Idea Discovery Report

**Direction**: 纹样离散码本的语义对齐
**Date**: 2026-12-11
**Pipeline**: research-lit → idea-creator → novelty-check → research-review → research-refine-pipeline
**Run ID**: pattern-codebook-semantic-alignment-20261211

> ⚠️ **REVIEW_UNAVAILABLE 降级说明**：本报告的 cross-model reviewer（Codex MCP）通道不可用（`codex login status` = Not logged in；`mcp__codex__codex` 工具未加载；`reviewer_fallback_provider = null`）。因此 `novelty-check`、`research-review` 及 `idea-creator` Phase-4 跨模型评审团**未能执行**，其结论以 executor（deepseek-v4-pro）的初步判断替代并明确标注。最终证据门预期 `BLOCKED`。

---

## Executive Summary

**方向**：让离散码本（VQ codebook）条目与纹样语义概念（云纹、回纹、缠枝纹、龙纹、花卉纹等）显式对齐，实现可控、可编辑、可解释的纹样生成。

**核心发现**：文献调研确认「语义对齐的纹样离散码本」是一个**几乎空白的交叉点**——离散码本技术（VQ-VAE→VQGAN→TiTok）的演进主线始终是「压缩率/稳定性/质量」，码本语义结构长期被忽略；纹样生成（diffusion 基线）走连续隐空间，缺乏离散可组合的语义单元。

**推荐 idea**（executor 排序，未跨模型验证）：① **码本语义纯度度量**（诊断型，零训练成本，先回答「现有码本到底有多无语义」这一根本问题）；② **语义锚定码本**（CLIP 文本锚对齐，核心方法）；③ **对齐-保真度权衡**（诊断型，校准「对齐是否值得」）。

**推荐下一步**：先跑 Idea 1「码本语义纯度度量」（零训练成本、信息价值最高），确认「现有码本无语义」这一前提，再决定是否投入方法型 idea（Idea 2「语义锚定码本」）。

---

## Literature Landscape

> 来源：arXiv API（13 篇全部 `verified via arxiv`）+ WebSearch。gemini-cli 未安装（优雅跳过）；Semantic Scholar 触发 429 限流（跳过）；本地论文库为空（无 `papers/`、`literature/`、`CLAUDE.md`）。

### 三条技术脉络

「纹样离散码本的语义对齐」落在三条脉络的交汇处：

**脉络 A —— 离散码本表征（VQ / tokenization）**

| 论文 | 年份 | 核心贡献 |
|------|------|----------|
| VQ-VAE (1711.00937) | 2017 | 提出向量量化自编码器，把连续隐变量离散化为码本条目，奠定离散表征基础 |
| VQ-VAE-2 (1906.00446) | 2019 | 层次化多尺度 VQ，大幅提升生成多样性与保真度 |
| VQGAN (2012.09841) | 2020 | VQ + GAN 感知损失 + Transformer，实现高分辨率图像生成，成为文生图离散化标准 |
| DALL-E (2102.12092) | 2021 | 把文本与图像统一为离散 token，零样本文生图 |
| MaskGIT (2202.04200) | 2022 | 掩码双向生成替代自回归，加速推理 |
| RQ-VAE (2203.01941) | 2022 | 残差量化，用更短码串表达高分辨率 |
| FSQ (2309.15505) | 2023 | 有限标量量化，去训练简化 VQ |
| TiTok (2406.07550) | 2024 | 一张图压缩到 32 个 token 的极简 tokenizer |
| LooC (2601.00222) | 2026 | 低维组合式 VQ 码本，显式分解码本维度 |
| Group-Wise Self-Extensible Codebooks (2510.13331) | 2025 | 码本分组优化与自扩展 |

**脉络 B —— 语义对齐 / 码本可解释性（新兴）**

- 脉络 A 的演进主线始终是「压缩率、训练稳定性、生成质量」，**码本条目的语义结构长期被忽略**：码本是无序的、无语义的，哪个 code 对应哪个概念不可知。
- 语义对齐相关线索（LooC 的组合式低维码本、Group-Wise 的分组优化）刚触碰「码本应有结构」的问题，但都未显式建模「码本条目 ↔ 语义概念」的对齐。

**脉络 C —— 纹样 / 图案生成（领域应用）**

| 论文 | 年份 | 核心贡献 |
|------|------|----------|
| Planar ornament analysis (1710.04623) | 2017 | 用 17 种平面对称群自动分析纹样结构，揭示纹样的强结构性与对称约束 |
| Textile Pattern Generation (2304.00520) | 2023 | 用 diffusion 做文本引导的织物图案生成，是纹样生成的直接基线 |
| TexTile (2403.12961) | 2024 | 可微分 tileability 度量，量化纹理无缝拼接质量 |

### 结构性缺口（研究机会）

1. **离散码本无语义**：无法指定某个 code 生成「云纹」「回纹」等特定语义；码本冗余（多 code 对应同义）、不可编辑、不可解释。
2. **纹样生成用连续隐空间**：diffusion 基线缺乏离散、可组合、可编辑的语义单元，也难以注入纹样特有的对称性/重复性约束。
3. **交叉点空白**：「语义对齐的纹样离散码本」——让离散码本条目与纹样语义概念显式对齐——在文献中几乎未被直接探索。这是本方向的立足点。

### 关键推论

纹样具有**强结构化、强语义、可枚举**的特征（对称群约束 + 有限语义类别），是「语义对齐离散码本」最理想的试验场：比通用自然图像更可控、更容易量化对齐质量，同时能产出可直接用于设计/文化遗产数字化/文创生成的成果。

---

## Ranked Ideas

> 由 executor 生成与排序（candidate production，非跨模型 verdict）。排序标准：信息价值（正负皆可发表）> 可行性（≤8x RTX 3090）> 新颖性 > 核心机制简洁度。

### 🏆 Idea 1: 码本语义纯度度量（Codebook Semantic Purity）— 推荐，诊断型

- **Method（我们实际做什么）**：① 取一个现成的纹样 VQ 模型（VQGAN / TiTok，无需训练）；② 对每个 code，采样其激活的图像 patch 集；③ 用 CLIP 计算该 code 的语义一致性（如 patch 集的语义熵、top-1 概念纯度）；④ 聚合所有 code 得到「码本语义纯度」分布，报告有多少 code 是「语义纯净」的、有多少是「语义混杂」的。
- **Hypothesis**：现有 VQ 码本的语义纯度很低——大量 code 对应多个无关概念（这正是不可控性的根源），且语义纯度与码本利用率、生成质量存在可量化的关联。
- **Minimum experiment**：对 VQGAN/TiTok 码本直接计算，零训练、纯诊断，几天内出分布图。
- **Expected outcome**：正=「码本确实无语义」被量化证实（为所有方法型 idea 提供基线+动机）；负=「码本意外地有语义结构」也是一个有价值的反直觉发现。
- **Contribution type**：diagnostic（诊断工具 + 度量贡献）
- **Risk**：LOW（一定能算出结果，洞见在于分布形状是否反直觉）
- **Effort**：days
- **Novelty（executor 初判）**：码本利用率/坍缩有研究，但「以 CLIP 语义纯度量化码本条目的概念对齐」未见直接工作——接近本方向的定义性度量。
- **Reviewer objection（预判）**：「度量不解决任何问题，只是观察」。回答：诊断型贡献的价值在于它把「码本无语义」从轶事变成可引用的量化事实，且是后续所有方法的必要前提。

### 🏆 Idea 2: 语义锚定码本（Semantic-Anchored Codebook, SAC）— 推荐，方法型

- **Method**：① 训练纹样 VQGAN；② 给码本加一个 CLIP 对比对齐损失，使每个 code 的嵌入与其对应的纹样概念文本（"云纹""回纹"…）对齐；③ 生成时可通过选择 code 控制纹样语义。
- **Hypothesis**：语义锚定后，单 code 激活图像的语义一致性上升、码本冗余下降，且可控性（指定 code→指定语义）显著优于普通 VQGAN。
- **Minimum experiment**：小纹样数据集上，VQGAN + CLIP 对齐损失 vs 普通 VQGAN，比较语义纯度（用 Idea 1 的度量）与重构质量。
- **Expected outcome**：正=对齐损失以极小的保真度代价换来可量化、可控的语义结构；负=对齐与重构冲突（自然的 informative negative，接 Idea 9）。
- **Contribution type**：new method
- **Risk**：MEDIUM（对齐损失可能与重构损失冲突）
- **Effort**：weeks
- **Novelty（executor 初判）**：CLIP 对齐广泛用于生成，但「在码本条目级别做概念锚定」而非隐空间/全局，是交叉点空白。
- **Reviewer objection（预判）**：「CLIP 对齐是老把戏」。回答：新颖点不在 CLIP，而在「离散码本条目作为对齐单元」——这是连续隐空间对齐无法直接迁移的。

### Idea 3: 对齐-保真度权衡（Alignment-Fidelity Tradeoff）— 诊断型

- **Method**：扫描语义对齐损失（或对齐强度）的权重，画「码本语义纯度 vs 生成保真度（FID/重构））」曲线，定位帕累托前沿。
- **Hypothesis**：对齐与保真度存在可测量的权衡，前沿形状揭示「完全对齐是否可行、代价多大」。
- **Minimum experiment**：与 Idea 2 同一次训练，仅多扫几个权重档位。
- **Expected outcome**：前沿陡峭=对齐代价大（需换思路）；前沿平缓=对齐几乎免费（强烈支持 Idea 2）。
- **Contribution type**：diagnostic
- **Risk**：LOW
- **Effort**：days-weeks
- **Novelty（executor 初判）**：通用 VQ 的「码本利用率-质量」权衡有研究，但「语义对齐度-保真度」这个特定轴在纹样域未见系统测量。

### Idea 4: 文本重排码本（Text-Reordered Codebook）— 可解释性

- **Method**：用文本查询对现成码本重排，使码本索引按语义有序（"云纹→回纹→…"），让索引本身可读、可导航。
- **Hypothesis**：语义有序的码本能揭示语义覆盖度（哪些概念缺失/过表达），且重排本身可作为「对齐度」的廉价代理。
- **Minimum experiment**：CLIP 查询重排 + 人工评估有序性，零训练。
- **Contribution type**：empirical finding / tool
- **Risk**：LOW-MEDIUM
- **Effort**：days-weeks

### Idea 5: 码本语义编辑（Codebook Semantic Editing）

- **Method**：在码本上学习语义编辑方向（如"云纹→回纹"的 code 位移向量），通过编辑 code 序列实现纹样属性编辑。
- **Hypothesis**：离散码本上的语义方向编辑比连续隐空间编辑更稳定、更可控（离散决策边界 vs 连续漂移）。
- **Minimum experiment**：训练后找语义方向，验证编辑一个 code 只改变目标属性、不破坏其它属性。
- **Contribution type**：new method
- **Risk**：MEDIUM
- **Effort**：weeks

### Idea 6: 小样本语义对齐（Few-Shot Codebook Alignment）

- **Method**：预训练码本 + 每概念仅几张标注样本，训练轻量对齐头，把码本对齐到新概念，无需重训练。
- **Hypothesis**：码本的语义对齐可通过轻量适配实现（对齐是"读出"问题而非"重学"问题）。
- **Minimum experiment**：预训练码本 + 少量新概念样本，测新概念可控性。
- **Contribution type**：empirical finding / method
- **Risk**：MEDIUM
- **Effort**：weeks

### Idea 7: 纹样语义对齐基准（Pattern-Align Benchmark）— 贡献型

- **Method**：构建带语义标注的纹样数据集 + 对齐度量协议 + 可控生成评测，作为领域公共基准。
- **Hypothesis**：领域缺基准，基准能催化后续研究（且是独立可引用的贡献）。
- **Minimum experiment**：整理/标注现有纹样数据，发布基准 + 基线。
- **Contribution type**：resource / benchmark
- **Risk**：LOW-MEDIUM
- **Effort**：months

### Idea 8: 对称群约束码本（Symmetry-Group-Aware Codebook）

- **Method**：把 17 种平面群对称性作为码本学习的归纳偏置（对称等变正则），让每个 code 对应「对称原语」。
- **Hypothesis**：对称约束让码本条目对应更结构化的纹样原语，减少对称等价图案上的码本冗余。
- **Minimum experiment**：VQGAN 加对称等变正则，比较码本利用率与生成对称性保持度。
- **Contribution type**：new method
- **Risk**：HIGH（对称等变约束实现复杂）
- **Effort**：months

### Idea 9: 组合式纹样码本（Compositional Pattern Codebook）

- **Method**：把纹样分解为「基础原语 × 对称操作 × 空间排列」三因子，码本分别编码，生成时组合。
- **Hypothesis**：因子分解让码本具备组合泛化（新纹样=已知因子的新组合），每个因子维度语义清晰。
- **Minimum experiment**：用可控因子的合成纹样数据集，验证码本能恢复真实因子。
- **Contribution type**：new method / theoretical
- **Risk**：HIGH
- **Effort**：months

### Idea 10: 概念瓶颈离散码本（Concept-Bottleneck VQ）

- **Method**：在 VQ 码本与解码器之间插入可解释的概念瓶颈层（纹样属性：类型/方向/密度），强制码本通过概念中间层表达。
- **Hypothesis**：概念瓶颈让码本可解释、可编辑，代价是少量生成质量损失。
- **Minimum experiment**：小规模 VQ + 概念层，验证瓶颈是否带来可解释性与可编辑性。
- **Contribution type**：new method
- **Risk**：MEDIUM（概念瓶颈方法有较多相关工作，新颖性需靠纹样域特殊性）
- **Effort**：months

---

## Novelty Verification

> 已对 top idea「码本语义纯度度量」执行 `/novelty-check`（Phase B 多源检索完成，7 篇候选论文全部 `verified via arxiv`）。Phase C（cross-model verification）因 reviewer 通道不可用（`REVIEW_UNAVAILABLE`）未执行，以下为 executor（deepseek-v4-pro）初判，**非 cross-model verdict**。完整报告：`idea-stage/NOVELTY_CHECK.md`。

### 关键查新发现（修正了 Phase 2 的「交叉点空白」判断）

1. **「码本缺乏语义」已被占用**：SGC-VQGAN (2409.06105, 2024) 明确 claim「tokenizer 缺乏语义」，并用 segmentation 语义做「语义引导聚类码本」。
2. **「语义引导码本」已有 2 篇直接工作**：SGC-VQGAN (2409.06105) + SemHiTok (2503.06764, 2025)，均在通用图像/多模态域——**此点同时威胁 Idea 2「语义锚定码本」**。
3. **「码本利用率/坍缩」是 2024-2026 活跃领域**：Beyond Stationarity (2602.18896)、NSVQ (2606.11363)、FlowVQ (2610.34828)、Group-VQ (2510.13331)、ERVQ (2410.12359)——但研究的是「利用率」（code 是否被用），**非「语义纯度」**（被用的 code 是否语义一致）。

### 新颖性评估（executor 初判）

- **Idea 1（码本语义纯度度量）Score: 4/10 — PROCEED WITH CAUTION**
- 唯一站得住的 delta：把「码本缺乏语义」从*方法动机*转成*可复用、可量化的诊断度量*，并在**纹样域**（强结构/可枚举语义）首次系统测量「语义纯度 ↔ 生成质量」关联。
- 无具名论文已包含「码本语义纯度度量」这一具体结果，故不判 ABANDON；但 delta 薄，需靠「独立可复用度量 + 纹样域」撑起。
- **连带影响**：Idea 2「语义锚定码本」同样收窄到「纹样域 + 码本条目级锚定机制」的差异。

---

## External Critical Review

> ❌ **REVIEW_UNAVAILABLE**：本阶段需 cross-model senior reviewer（NeurIPS/ICML 级）做外部批判（`/research-review`），当前 reviewer 通道不可用，未执行。
>
> **executor 预判的最强反驳（非 verdict）**：
> 1. 「度量（Idea 1）不解决问题，只是观察」——但它是后续方法的前提，且独立可引用。
> 2. 「CLIP 对齐（Idea 2）是老把戏」——新颖点在「离散码本条目作为对齐单元」，非 CLIP 本身。
> 3. 「纹样域太小众，没有顶会市场」——纹样可作为「强结构化离散表征」的测试床，结论可推广到更广的「语义对齐离散码本」。
> 建议恢复 reviewer 后对推荐 idea 跑 `/research-review`，聚焦：核心假设是否成立、最小可行实验是否能给出决定性信号。

---

## Eliminated Ideas

| Idea | 原因 |
|------|------|
| （暂无） | 本轮 10 个候选均通过客观可行性 gate（算力 ≤8x RTX 3090、数据可用），无预算性淘汰。 |

---

## Refined Proposal

> ❌ **未执行**：`/research-refine-pipeline` 内含 GPT-6-Astra 方法精化 review，依赖 reviewer 通道。恢复 reviewer 后再跑，产出 `refine-logs/FINAL_PROPOSAL.md` 与 `refine-logs/EXPERIMENT_PLAN.md`。

---

## Next Steps

- [ ] **恢复 reviewer 通道**（三选一）：`codex login`（+ 重启会话）／ `aris setup` 配置 HTTP fallback（用现有 GLM_API_KEY）／ 加 `— reviewer: manual`。
- [ ] 恢复后：对 Idea 1/2/3 跑 `/novelty-check`（深度查新）。
- [ ] 对存活 idea 跑 `/research-review`（外部批判）。
- [ ] `/research-refine-pipeline` 产出方法精化 + 实验规划。
- [ ] `/run-experiment` 部署 pilot（本机为 macOS 无 GPU，pilot 需远程 GPU）。
- [ ] 或直接 `/research-pipeline` 走完整端到端流程（含 reviewer）。

<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->
## Evidence Gate
**Status:** BLOCKED

The workflow is not complete. Required stage evidence is missing:
- BLOCKED: novelty-check evidence missing (status=skipped)
- BLOCKED: research-review evidence missing (status=skipped)
- BLOCKED: research-refine-pipeline evidence missing (status=skipped)
<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->
