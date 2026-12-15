# Refinement Report（research-refine-pipeline）

> V3 方法精化记录：从「码本语义纯度度量（诊断型）」精化为「码本语义纯度的预测有用性」这一可证伪问题。

## 起点

Idea 1「码本语义纯度度量」：对每个 code 采样激活 patch，用 CLIP 计算语义一致性（语义熵/top-1 纯度），聚合得到码本语义纯度分布，回答「现有码本有多无语义」。

## 精化过程（三处关键修改）

1. **从「度量」到「预测有用性」**：原始 idea 的贡献点是「新度量」，但查新揭示底层统计量已有先例（SGC-VQGAN、Analyzing the Language of Visual Tokens、LEASE）。精化为「验证过的诊断协议 + 预测性问题」——新颖点移到实证发现，而非统计量本身。
2. **从「因果断言」到「可证伪问题」**：原始 Claim 1 断言「低纯度是不可控的根源」（无效因果推理）。精化为可证伪的预测问题，撤销因果断言。
3. **从「宽泛诊断」到「受控最小 pilot」**：原始 design 混用 VQGAN/TiTok + K sweep + FID 相关。精化为 Phase 1 只用空间 VQGAN + 支持度受控 null + held-out 编辑实验 + 独立评判器。

## 最终方法命题

在留出源图案上，替换 code 的语义一致性是否能在 code 频率与编辑前重构质量之外，改进「成功且保内容的编辑」的预测？

## 复杂度决策

- 拒绝训练型方法（SAC）、因果 root-cause 断言、「首次度量」定位、TiTok 混用、强制 K sweep。
- 无 frontier primitive，明确声明不需要。

## 最终 verdict

**READY**（cross-model reviewer，两轮收敛）。
