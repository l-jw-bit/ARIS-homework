# Research Review Request — Codebook Semantic Purity (纹样离散码本的语义对齐)

> 本 brief 供 cross-model senior reviewer（gpt-6-astra, ultra）做外部批判。Executor 为 deepseek-v4-pro；executor 笔记本身不是证据，请核对引用的 artifact 文件再下判断。

## 研究上下文

**方向**：让离散码本（VQ codebook）条目与纹样语义概念显式对齐，实现可控、可编辑、可解释的纹样生成。

**选定 idea（Idea 1，诊断型）**：提出一个量化「VQ 码本条目语义对齐度」的度量（码本语义纯度，Codebook Semantic Purity）——对每个 code 采样其激活的图像 patch 集，用 CLIP 计算语义一致性（语义熵 / top-1 概念纯度），聚合得到码本语义纯度分布。零训练、纯诊断，回答「现有码本到底有多无语义」这一根本问题。

**Core Claims（研究契约 `idea-stage/docs/research_contract.md` 中的 Selected Idea）**：
1. 现有 VQ 码本（VQGAN / TiTok）的语义纯度显著偏低——大量 code 对应多个无关概念，这是纹样生成不可控、不可编辑的根源。
2. 码本语义纯度与码本利用率、生成质量之间存在可量化的关联（低纯度 ↔ 低可控性）。
3. （范围/局限）该度量是「诊断工具」，本身不改进生成，但其量化结论是后续语义对齐方法的必要基线。

## 已知弱点（novelty-check Phase C 已揭示，供 reviewer 聚焦而非代替其判断）

- **Claim 1 的「root cause」因果断言不被观察性审计支持**：度量混合概念 ≠ 证明混合概念导致不可控。
- **Claim 2 尚未被证明**：单 tokenizer + 单数据集只有单一 model-level FID，纯度↔FID 相关性需多模型/多 checkpoint 才可辨识。
- **度量的底层统计量已有先例**：SGC-VQGAN (2409.06105) Table 1 已量「semantic uniqueness」；Analyzing the Language of Visual Tokens (2411.05001) 的 Part Purity 与含 H(Y|Z) 的 NMI；LEASE (2605.25012) Appendix D 已算 token 条件熵；CLIP-Dissect (2204.10965) 是 CLIP 语义诊断先例。→ 残余 delta 是「纹样域 + CLIP 派生标签 + 纯度↔性能关系」。
- **方法细节未定**：p(c|k) 的定义、频率混淆（稀有 code 显得「完美纯净」）、TiTok 无固定 latent↔patch 对应。

## 需 reviewer 审阅的 artifact（绝对路径）

- `/Users/mr.liufiles/ARIS/idea-stage/docs/research_contract.md` — Selected Idea + Core Claims + Method Summary + Experiment Design
- `/Users/mr.liufiles/ARIS/idea-stage/NOVELTY_CHECK.md` — Phase C cross-model novelty verdict
- `/Users/mr.liufiles/ARIS/idea-stage/IDEA_REPORT.md` — 完整 idea 列表（Idea 1-10）

## 具体问题（请逐条回答）

1. 核心假设（Claim 1 / 2）是否成立？哪些是 unjustified 或不可证伪的？
2. 最小可行实验（对 VQGAN/TiTok 直接计算纯度分布 + 与利用率/FID 相关）是否能给出**决定性信号**？还是只能给出噪声相关性？
3. 若要作为一篇顶会诊断型论文（如 NeurIPS D&B / ICML 分析型 track），还缺哪些关键实验？
4. 这个「诊断度量」的贡献是否足以支撑一篇独立论文？还是只配作为后续方法型 paper 的一个小节/动机？
5. 请给出明确 verdict：**READY（可进实验）/ REVISE（需先补实验设计）/ RETHINK（贡献不足，应换方向）**，并说明理由。

## 计算约束

- 本机 macOS 无 GPU；pilot 需远程 GPU。目标 ≤ 8x RTX 3090 级别。诊断型 idea 零训练（纯推理 + CLIP 编码），CPU/单卡即可。
- 数据：纹样数据集（优先现有公开纹样/织物图案数据；或 Textile Pattern Generation 2304.00520 所用织物数据集；或自建小规模带语义类别标签的纹样图集）。
