# Final Proposal: 码本语义纯度的预测有用性（Codebook Semantic Purity as a Predictive Diagnostic）

> 由 `/research-refine-pipeline` 产出。方法已通过 cross-model reviewer（gpt-6-astra, ultra）两轮外部批判，最终 verdict = **READY**（threadId `01a268bc-3920-7f13-bf50-6d774fa94f75`）。

## Problem Anchor（问题锚点）

离散码本（VQ codebook）是无序、无语义的：无法指定某个 code 生成「云纹」「回纹」等特定纹样语义，码本冗余、不可编辑、不可解释。文献中「码本语义结构」长期被忽略，而纹样因其强结构化、强语义、可枚举的特征，是研究这一问题的理想试验场。

## Final Method Thesis（最终方法命题）

**不是**「发明一个新度量」，**而是**把已确立的码本语义一致性统计量（top-1 概念纯度 P_k、条件熵 H_k）作为一个**经过验证的诊断协议**，在纹样域回答一个可证伪的预测性问题：

> **在留出源图案上，替换 code 的语义一致性是否能在 code 频率与编辑前重构质量之外，改进「成功且保内容的编辑」的预测？**

## Dominant Contribution（主导贡献）

一个**经过验证的、可复用的诊断协议 + 一个实证发现**：系统量化「单个 code 的语义一致性何时、在多大程度上预测可靠编辑」，并明确其**失效条件**（上下文/组合式编码、频率混淆、CLIP 语义标注误差）。

## Complexity Intentionally Rejected（有意拒绝的复杂度）

- ❌ 拒绝「语义锚定码本（SAC）」等**训练型方法**——先证明诊断有用性，再投入对齐训练（避免在「码本是否有语义/对齐是否有用」这一前提未验证时设计方法）。
- ❌ 拒绝把 Claim 1 写成「低纯度 → 不可控」的**因果 root-cause 断言**——它是无效推理（反例 Y=Z1⊕Z2）。
- ❌ 拒绝「首次提出语义纯度度量」的**新颖性定位**——底层统计量已有 SGC-VQGAN / Analyzing the Language of Visual Tokens / LEASE 先例。
- ❌ 拒绝 Phase 1 混用 TiTok（无固定 latent↔patch 对应）+ 强制 K sweep（非推理期旋钮）——推迟到 Phase 2。
- ❌ 无 frontier primitive（不引入 LLM/VLM/Diffusion/RL 生成组件）——本工作是冻结模型上的诊断，明确声明不需要。

## Key Claims（关键声明，可证伪）

- **C1（描述性）**：在选定纹样 tokenizer + 数据集 + 概念词库 + 评估尺度下，存在相当比例的 code，其激活 patch 集缺乏对单一纹样概念的选择性（相对标签打乱 null + 频率匹配基线）。
- **C2（预测性，核心）**：替换 code 的语义一致性（P_k 或 target 专属 p̂(c_target|k)）在 code 频率与编辑前重构质量之外，对「成功且保内容的编辑」提供**增量预测力**。
- **C3（范围）**：该诊断协议的有效性仅在经过人类验证、支持度受控、独立评判的条件下成立；necessity 由实证有效性决定，不作先验断言。

## Must-Run Ablations（必跑消融/对照）

1. **支持度匹配 null**（标签 shuffle 保留边缘分布 + 保持 code 分组）——消除「稀有 code 天然显纯」的伪相关。
2. **等支持度子采样** + 每 code 观测数不确定性 + 分离未使用 code。
3. **独立评判器**（编辑成功不用 CLIP 自判，避免共享误差）；编辑前已存在目标概念不计为成功控制。
4. **显式预测对比**：baseline（code 频率 + 区域级重构）vs baseline+纯度，在留出 source design 上比较。

## Remaining Risks（剩余风险）

- **R1（贡献体量）**：单 tokenizer + 单数据集能否支撑独立顶会论文，取决于 C2 的增量预测力是否 robust——若 interval 覆盖「可忽略 ↔ 有用」，则 inconclusive，须诚实降级为「诊断协议的阶段性结果」。
- **R2（CLIP 语义有效性）**：CLIP 对纹样细粒度概念/小 crop 的判别能力未经验证——须在 pilot 第一阶段做人类验证。
- **R3（资产未决）**：可下载的纹样语料 + 现成 VQGAN checkpoint 尚未锁定，是 pilot 的 prerequisites。

## Final Verdict

**READY** — 修订后的预测性问题 + 受控最小 pilot 科学上合理，可进入实验。可发表性由结果挣得，不再是延迟 pilot 的理由。
