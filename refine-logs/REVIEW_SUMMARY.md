# Review Summary（research-refine-pipeline）

> 方法精化过程的外部批判历史。reviewer = gpt-6-astra（Codex MCP, ultra），threadId `01a268bc-3920-7f13-bf50-6d774fa94f75`。trace：`.aris/traces/research-review/2026-12-12_run01/`。

## Round 1（verdict: REVISE）

四个 blocking weaknesses：

1. **W1 因果断言不成立**：Claim 1「低纯度 → 不可控 root cause」是无效推理（反例 Y=Z1⊕Z2）。
2. **W2 度量无定义 + 统计设计缺失**：熵估计器未定义；支持度偏差制造伪相关；FID 统计单元错误。
3. **W3 架构/资产假设不成立**：TiTok 无固定 latent↔patch 对应；TiTok checkpoint 是 ImageNet 训练（=迁移）；K sweep 非推理期旋钮。
4. **W4 「新度量」framing 已被占用**：SGC-VQGAN Table 1、Analyzing the Language of Visual Tokens、LEASE Appendix D 已含底层统计量。

## Round 2（verdict: READY）

修订解除全部 blocker：

- W1 → 撤销因果断言，改为可证伪的预测性问题（replacement-code 语义一致性能否预测成功编辑）。
- W2 → 度量精确定义（p̂(c|k)、P_k、H_k、activation-weighted purity）+ 支持度匹配 null + 等支持度子采样 + source-design 分组。
- W3 → Phase 1 收窄到空间 VQGAN（grid-crop 为评估约定）；TiTok + 强制 K sweep 推迟。
- W4 → 撤销「首次度量」定位；新颖点改放「纹样域 + 直接编辑有用性 + 受控预测问题」。

## 收敛共识

- 核心命题（central question）：在留出源图案上，替换 code 的语义一致性是否在 code 频率 + 编辑前重构质量之外，改进「成功且保内容编辑」的预测。
- 贡献定位：**验证过的诊断协议 + 实证发现**（非「新度量」）。
- 明确执行前冻结项：trial/predictor/target 定义、显式预测对比、单 tokenizer 用区域级重构、发现/评估分离、shuffle null 正确解读、bounded 资源上限。
- Reviewer 原话：「I would not require multiple tokenizer families, TiTok attribution, a large benchmark, or a new training intervention before this pilot.」
