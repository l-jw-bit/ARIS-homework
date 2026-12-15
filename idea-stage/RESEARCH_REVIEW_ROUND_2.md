# Research Review — Round 2（响应 Round 1 批判后的修订版设计）

> 供同一 reviewer thread（gpt-6-astra, ultra）复核。已逐条响应 Round 1 的四个 blocking weaknesses，修订为「可证伪的预测性问题 + 受控最小 pilot」。请复核后给出更新 verdict。

## 对 Round 1 四个 blocking weaknesses 的逐条修订

### W1（Claim 1 因果断言不成立）→ 撤销因果断言，改为可证伪的预测性问题

**撤回**「低纯度是纹样生成不可控、不可编辑的根源」这一 root-cause 因果声明（它确是不可从观察性审计推出的）。

**改为**可证伪的核心问题（作为论文的 central question）：

> **单个 code 的语义一致性，在多大程度上、在哪些条件下，能超出利用率与重构质量之外预测「指定 code → 指定概念」的编辑成功率？何时上下文/组合式编码会让它失效（误导）？**

Claim 1 降级为纯描述性假设（可测）：*「在选定的纹样 tokenizer + 数据集 + 概念词库 + 评估尺度下，存在相当比例的 code，其激活 patch 集缺乏对单一纹样概念的选择性。」*——附带明确的可证伪条件与比较基准（见 W2）。

Claim 3 措辞修正：不再称「necessary baseline」，改为「若验证有效，可成为后续对齐方法的诊断基线」——necessity 由实证有效性决定，不作先验断言。

### W2（Claim 2 无定义结果 + 无统计设计）→ 精确定义度量与统计设计

**度量精确定义**（单标签版本，作为主度量）：
- 标签生成规则：对每个 code k 的激活 patch，用 CLIP 在固定纹样概念词库上做 zero-shot 分类，取 argmax 作为赋值概念 c。
- p̂(c|k) = n_{kc}/n_k；**P_k = max_c p̂(c|k)**（top-1 概念纯度）；**H_k = −Σ_c p̂(c|k) log p̂(c|k)**（条件熵）。
- 种群级：**activation-weighted purity = Σ_k p(k)·P_k**，可解释为「仅用 code ID 预测赋值概念的最佳分类器准确率」——这是有明确语义的受限诊断量。

**频率混淆控制（关键）**：
- 支持度匹配 null：对「标签 shuffle 但保留边缘分布 + 保持相同 code 分组」的对照，计算期望纯度，消除「稀有 code 天然显纯」的伪相关。
- 等支持度子采样（equal-support subsampling）+ 报告每个 code 的观测数不确定性；分离未使用 code。
- 明确「显著偏低」的比较基准：与 (a) 标签打乱 null、(b) 保留概念频率的基线对比，而非绝对阈值。

**Claim 2 的统计单元修正**：不再用「单个 code × 单个 FID」做相关性。改为：
- 单元 = source design（源图案），按 source 分组，避免重复 tile/crop 的伪重复。
- 若做「纯度 ↔ 生成质量」：需**多个可比 checkpoint / 架构**（非同一训练轨迹）提供多个 model-level 观测；并检验「纯度是否在利用率、压缩率、重构质量之外提供增量预测力」。
- **可控性（controllability）单独直接测量**（见 W3 的编辑实验），不与 FID 混为一谈。

### W3（共享 VQGAN/TiTok patch 协议不成立 + 资产假设未决）→ 收窄 pilot

- **主 tokenizer 改为空间 VQ 模型（VQGAN）**，明确用 grid-crop 作为「评估约定」（不声称 token 仅依赖该 crop）。
- **TiTok 推迟**：TiTok 无固定 latent↔patch 对应，需单独 attribution 协议；不在第一轮 pilot 中混用。作为 Phase 2（需另设计 attribution）明确标注。
- **checkpoint 资产**：明确列出可获取的现成 VQGAN checkpoint；TiTok 官方 checkpoint 为 ImageNet 训练，用于纹样属**迁移评估**，须把 domain shift 列为竞争解释（不声称「pattern-trained tokenizer 已存在」）。
- **码本大小 sweep（K=256/512/1024）不是推理期旋钮**：改为「若存在对应 pretrained 变体则比较，否则仅报告所选模型的实际 K，不强行 sweep」。
- **数据集**：需在 pilot 前验证一个可下载、带概念标注的纹样语料；若不存在则自建小规模标注集（明确标注工作量与协议）。不再假设「现成标注基准」已存在。

### W4（「新度量」framing 已被 prior work 占用）→ 重新定位

- **撤销**「首次提出可复用语义纯度度量」的 positioning。
- **改为**：把「码本语义纯度」作为一个**经过验证的诊断协议 + 一个预测性问题**的贡献：*「在纹样域，单个 code 的语义一致性何时、在多大程度上预测可靠编辑（超出利用率/重构质量）？」*
- 承认底层统计量（P_k、H_k、语义 uniqueness）已有 SGC-VQGAN / Analyzing the Language of Visual Tokens / LEASE 先例；新颖点**不在统计量本身**，而在「纹样域 + 直接编辑有用性检验 + 受控预测问题」。

## 修订后的最小 pilot（第一轮，零训练）

1. **一个具名空间 VQ tokenizer（VQGAN）** + 一个已验证可用的纹样语料（带概念标注或自建标注）。
2. **人类验证实际 crop 协议**：对实际被评分的 crop 分层抽样，多人标注（motif 身份与颜色/原语/纹理/对称分离），报告类别错误率、一致性、覆盖度。
3. **支持度受控的关联估计**：p̂(c|k)、P_k、H_k + 标签 shuffle null + 等支持度子采样 + 不确定性。
4. **小型 held-out token 编辑研究**：在留出图像上，比较「预定义语义替换策略」vs「匹配随机替换」vs「最近邻替换」，测目标概念变化 + 其他内容保持；用**独立评判器**（避免 CLIP 自选 code 又自判编辑成功的共享误差）。
5. **明确的停止准则**：人类验证失败 → 停止语义解释；增量预测力不显著（超出利用率/重构）→ 停止主张有用性。

Phase 2（视 Phase 1 结果）：多 checkpoint/架构泛化 + TiTok 专属 attribution 协议 + 更广的纯度↔性能预测。

## 请复核

1. 上述修订是否解除了 Round 1 的四个 blocking weaknesses？
2. 修订后的 central question 是否可证伪、且能支撑一篇诊断型顶会论文（如 NeurIPS D&B / ICML 分析型）？
3. 修订后的最小 pilot 是否「有界且决定性」？
4. 更新 verdict：**READY（可进实验）/ REVISE / RETHINK**。
