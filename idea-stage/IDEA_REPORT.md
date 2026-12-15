# Idea Discovery Report

**Direction**: 纹样离散码本的语义对齐
**Date**: 2026-12-11
**Pipeline**: research-lit → idea-creator → novelty-check → research-review → research-refine-pipeline
**Run ID**: pattern-codebook-semantic-alignment-20261211

> ✅ **Reviewer 通道已恢复，三个缺口已补齐**（2026-12-12）：Codex MCP reviewer（gpt-6-astra）现已可用。此前 2026-12-11 的 `REVIEW_UNAVAILABLE` 为旧结论。本轮已对 Selected Idea 补做：① `novelty-check` Phase C 跨模型查新（verdict = PROCEED WITH CAUTION, 4/10）；② `research-review` 外部批判（Round 1 = REVISE → Round 2 = READY）；③ `research-refine-pipeline` 方法精化 + 实验规划（READY）。各阶段 verdict 已记录于下方对应小节，证据门见文末。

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

> ✅ **Phase C（cross-model verification）已完成**（2026-12-12，Codex MCP / gpt-6-astra + xhigh）。完整报告：`idea-stage/NOVELTY_CHECK.md`；verdict_id（reviewer threadId）：`01a268b2-eca5-7ac0-9385-c88df6b2b65b`；trace：`.aris/traces/novelty-check/2026-12-12_run01/`。

### Cross-model verdict（gpt-6-astra / xhigh）

- **Score: 4/10**；**Recommendation: PROCEED WITH CAUTION**——idea **clears 本次早期查新 gate**，但作为「窄的实证诊断研究」；其更广的 framing（「引入码本语义纯度度量」）已被 prior work 大量覆盖。无具名论文包含完整「CLIP / 纹样 / 性能分析」组合，故不判 ABANDON。
- **Key differentiator**: 在冻结模型上、用 CLIP 派生概念标签，对**纹样概念**做 per-code 纯度 profile，并检验其与利用率、下游性能的关系。
- **Reviewer 的单句诚实 delta**: 把已确立的 code-conditioned 纯度/熵度量应用到冻结的纹样图像 tokenizer（CLIP 派生标签），并检验这些度量能否在 code 利用率之外解释性能。

### 关键查新发现（reviewer 比 Phase B 更直接地锁定 prior work）

1. **「码本缺乏语义」已被占用且已有量化先例**：SGC-VQGAN (2409.06105) Table 1 已量「semantic uniqueness」（per-entry 语义类概率 + 阈值超配比）并报告利用率/质量；Analyzing the Language of Visual Tokens (2411.05001) 的 Part Purity 与含 H(Y|Z) 的 NMI 直接预期 top-1 纯度/条件熵；LEASE (2605.25012) Appendix D 已算 VQGAN/DINOv2 token 条件熵分布；CLIP-Dissect (2204.10965) 是 CLIP 语义诊断先例。
2. **码本利用率/坍缩**（Beyond Stationarity、NSVQ、FlowVQ、Group-VQ、ERVQ）研究「code 是否被用」，**非「语义纯度」**（被用的 code 是否语义一致）——「语义纯度 ↔ 生成质量」特定轴仍未见系统测量（Claim 2 的残余 delta）。

### Core-claim 判定（cross-model）

- **Claim 1（低纯度→不可控）**：一般性观察新颖性 LOW；「root cause」因果断言不被观察性审计支持。
- **Claim 2（纯度↔利用率/质量）**：**潜在有用的实证新颖性，但尚未证明**（需多模型/多 checkpoint 才可辨识）。
- **Claim 3（诊断 framing）**：独立新颖性小。

### Reviewer 给出的「让贡献 carry」四要件（已纳入实验设计）

1. **定义并验证度量**：明确 p(c|k)、purity = max_c p(c|k)、熵 = −Σ_c p(c|k) log p(c|k)；标签对照人工判断验证。
2. **控制频率混淆**：稀有 code 会显得「完美纯净」；分离未使用 code、保证支持度、报告不确定性。
3. **让 Claim 2 可辨识**：需多模型/多 checkpoint 或直接测编辑/控制成功率。
4. **解决 patch 对应假设**：TiTok 无固定 latent↔patch 对应；从空间 VQ 模型开始或另做 attribution。

### 连带影响（对 Idea 2 的提醒）

「语义引导/语义对齐码本」已有 2 篇直接工作（SGC-VQGAN 2024、SemHiTok 2025），Idea 2「语义锚定码本」的新颖性同样收窄到「纹样域 + 码本条目级锚定的具体机制」。

---

## External Critical Review

> ✅ **已执行**（2026-12-12，Codex MCP / gpt-6-astra + ultra，两轮）。verdict_id（reviewer threadId）：`01a268bc-3920-7f13-bf50-6d774fa94f75`；trace：`.aris/traces/research-review/2026-12-12_run01/`。Round 1 brief：`idea-stage/RESEARCH_REVIEW_REQUEST.md`；Round 2 brief：`idea-stage/RESEARCH_REVIEW_ROUND_2.md`。

### Round 1 verdict: REVISE（四个 blocking weaknesses）

1. **W1 因果断言不成立**：Claim 1「低纯度 → 不可控 root cause」是一般性无效推理——反例（Y=Z1⊕Z2，单 token 纯度 1/2 但 pair 完全决定概念）；「多类别」≠「无语义」（可能是原语复用）。
2. **W2 度量无定义 + 统计设计缺失**：「CLIP 嵌入熵」未定义；支持度依赖的估计器偏差会制造伪「纯度↔利用率」相关（n=1 时经验纯度恒为 1）；FID 统计单元错误。
3. **W3 架构/资产假设不成立**：TiTok 无固定 latent↔patch 对应（§3.2）；TiTok 官方 checkpoint 为 ImageNet 训练（=迁移评估）；K sweep 非推理期旋钮。
4. **W4 「新度量」framing 已被占用**：SGC-VQGAN Table 1、Analyzing the Language of Visual Tokens（Part Purity/PNMI）、LEASE Appendix D 已含底层统计量。

### Round 2 verdict: READY（修订后解除全部 blocking weaknesses）

修订后的可证伪核心问题（论文 central question）：

> **在留出源图案上，替换 code 的语义一致性是否能在 code 频率与编辑前重构质量之外，改进「成功且保内容的编辑」的预测？**

- **W1 → resolved**：撤销因果 root-cause 断言，改为可证伪的预测性问题。
- **W2 → resolved**：度量精确定义（p̂(c|k)=n_{kc}/n_k、P_k=max_c p̂(c|k)、H_k=−Σ_c p̂(c|k)log p̂(c|k)、activation-weighted purity=Σ_k p(k)P_k = 仅用 code ID 的最佳分类器准确率）+ 支持度匹配 null + 等支持度子采样 + source-design 分组。
- **W3 → resolved**：Phase 1 收窄到空间 VQGAN（grid-crop 作为评估约定）；TiTok 与强制 K sweep 推迟到 Phase 2。
- **W4 → resolved**：撤销「首次提出度量」定位，新颖点改放在「纹样域 + 直接编辑有用性检验 + 受控预测问题」。

### Reviewer 明确的执行前需冻结项（非 blocker）

1. 冻结 trial/predictor/target 定义（用替换 code 的 P_k，或 target 专属 p̂(c_target|k)）。
2. 增加显式预测对比（baseline = code 频率 + 重构；检验纯度的增量预测力）。
3. 单 tokenizer pilot：model-level FID/perplexity 为常量，用 code 频率 + 区域级重构；model-level 比较留 Phase 2。
4. 发现/评估分离（在检视留出结果前冻结替换策略与阈值）。
5. 正确解读 shuffle null（作为关联偏差参照，非「选择性」阈值）。
6. 给「bounded」可操作资源上限（source designs / codes / trials / 人类判断数）。

> Reviewer 原话：「I would not require multiple tokenizer families, TiTok attribution, a large benchmark, or a new training intervention before this pilot.」——可发表性需由结果挣得，但不再是延迟本 pilot 的理由。

---

## Eliminated Ideas

| Idea | 原因 |
|------|------|
| （暂无） | 本轮 10 个候选均通过客观可行性 gate（算力 ≤8x RTX 3090、数据可用），无预算性淘汰。 |

---

## Refined Proposal

> ✅ **已执行**（2026-12-12，`/research-refine-pipeline`）。方法精化基于 research-review Round 2 的 READY verdict（gpt-6-astra / ultra）。产出：`refine-logs/FINAL_PROPOSAL.md`、`refine-logs/EXPERIMENT_PLAN.md`、`refine-logs/REVIEW_SUMMARY.md`、`refine-logs/REFINEMENT_REPORT.md`、`refine-logs/EXPERIMENT_TRACKER.md`、`refine-logs/PIPELINE_SUMMARY.md`。

### 精化后的方法命题（central question）

> **在留出源图案上，替换 code 的语义一致性是否能在 code 频率与编辑前重构质量之外，改进「成功且保内容的编辑」的预测？**

### 精化的三个关键转变

1. **从「新度量」→「验证过的诊断协议 + 预测性问题」**：底层统计量（P_k、H_k）已有 SGC-VQGAN / Analyzing the Language of Visual Tokens / LEASE 先例；新颖点移到实证发现。
2. **从「因果 root-cause 断言」→「可证伪预测问题」**：撤销「低纯度是不可控根源」这一无效推理。
3. **从「宽泛诊断」→「受控最小 pilot」**：Phase 1 只用空间 VQGAN + 支持度匹配 null + 等支持度子采样 + held-out 编辑 + 独立评判器；TiTok / K sweep 推迟 Phase 2。

### 必证声明（Must-Prove Claims）

- **C1（描述性）**：存在相当比例 code 缺乏对单一纹样概念的选择性（相对 null + 频率基线）。
- **C2（预测性，核心）**：替换 code 的纯度在 code 频率 + 重构之外对成功编辑提供增量预测力。
- **C3（范围）**：诊断协议有效性仅在人类验证 + 支持度受控 + 独立评判条件下成立。

### 下一步实验（详见 `refine-logs/EXPERIMENT_PLAN.md`）

1. **P0 资产锁定**：VQGAN checkpoint + 带概念标注的纹样语料 + 概念词库（先于一切）。
2. **P1 度量与验证**：度量定义 + 人类验证 crop 协议 + 支持度受控 null（零训练）。
3. **P2 编辑有用性**：held-out 编辑 + 显式预测对比（核心，零训练）。
4. **P3 泛化**：多 checkpoint / TiTok attribution（视 P2 结果，GPU）。

---

## Next Steps

- [x] ~~恢复 reviewer 通道~~ —— 已恢复（Codex MCP / gpt-6-astra 可用）。
- [x] ~~对 Idea 1/2/3 跑 `/novelty-check`（深度查新）~~ —— 已完成 Phase C（PROCEED WITH CAUTION, 4/10）。
- [x] ~~对存活 idea 跑 `/research-review`（外部批判）~~ —— 已完成（REVISE → READY）。
- [x] ~~`/research-refine-pipeline` 产出方法精化 + 实验规划~~ —— 已完成（READY）。
- [ ] **`/run-experiment`**：P0 资产锁定（VQGAN checkpoint + 带概念标注的纹样语料）→ P1 度量与验证（人类验证 + 支持度受控 null，零训练）。本机为 **Apple M5（10 核 GPU / Metal 4 / 16 GB 统一内存）**，conda base 已装 torch 2.11.0 且 **PyTorch MPS 后端实测可用**（2048×2048 matmul 0.237 s）；P0/P1 为冻结推理 + CLIP 编码，可直接在本机用 `mps` device 启动并加速。**本机无 `nvidia-smi` / CUDA**，ARIS 的远程 GPU 编排（`CUDA_VISIBLE_DEVICES`、Vast.ai/Modal）不适用；仅 P3 多 checkpoint 阶段需要远程 CUDA GPU。详见 `.aris/compute/local.md`。

<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->
## Evidence Gate
**Status:** PASS

All required stage records, review receipts, artifacts, and report sections are present.
<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->
