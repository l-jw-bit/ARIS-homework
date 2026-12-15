# Experiment Plan: 码本语义纯度的预测有用性

> 由 `/research-refine-pipeline` 产出，grounded 在 `refine-logs/FINAL_PROPOSAL.md` + research-review Round 2 的 READY verdict。
> 目标算力：零训练（冻结模型推理 + CLIP 编码），CPU/单卡即可；最终 validation 若需多 checkpoint 才上 GPU（≤ 8x RTX 3090）。

## 核心命题与声明映射

**Central question**：在留出源图案上，替换 code 的语义一致性是否能在 code 频率与编辑前重构质量之外，改进「成功且保内容的编辑」的预测？

| Claim | 需要的实验 | 决定性判据 |
|-------|-----------|-----------|
| C1（描述性：存在相当比例 code 缺乏选择性） | 度量 + 支持度匹配 null | 相对 null 的超出幅度 + 不确定性区间 |
| C2（预测性：纯度有增量预测力） | held-out 编辑 + 显式预测对比 | baseline+纯度 是否在留出 source design 上显著优于 baseline |
| C3（范围：有效性有条件） | 人类验证 + 独立评判 + 停止准则 | 人类验证失败则停止语义解释 |

## Phase 0: 资产锁定（prerequisite，先于任何推理）

1. 锁定一个**具名空间 VQ tokenizer（VQGAN）** checkpoint（URL + 配置 + 码本大小 K）。
2. 锁定一个**可下载、带概念标注的纹样语料**；若无，自建小规模标注集（明确标注协议 + 工作量上限）。
3. 锁定概念词库（云纹/回纹/缠枝纹/龙纹/花卉纹…）+ 评估 crop 尺度。
4. **停止准则预注册**：人类验证失败 → 停止语义解释；增量预测力 interval 覆盖「可忽略 ↔ 有用」→ 停止主张有用性（inconclusive）。

## Phase 1: 度量与验证（零训练）

- **度量精确定义**：p̂(c|k) = n_{kc}/n_k；P_k = max_c p̂(c|k)；H_k = −Σ_c p̂(c|k) log p̂(c|k)；activation-weighted purity = Σ_k p(k)·P_k（= 仅用 code ID 的最佳分类器准确率）。
- **人类验证实际 crop 协议**：对实际被评分的 crop 分层抽样，多人标注（motif 身份 vs 颜色/原语/纹理/对称分离），报告类别错误率、一致性、覆盖度。
- **支持度受控关联估计**：标签 shuffle null（保留边缘分布 + code 分组）+ 等支持度子采样 + 每 code 观测数不确定性 + 分离未使用 code。
- **Gate**：CLIP 在纹样 crop 上的概念识别 vs 人类标注，若类别错误率不可接受 → 停止语义解释（R2 触发）。

## Phase 2: 编辑有用性实验（核心，held-out）

- **trial 定义**：每个 trial = (source design, 编辑位置, 原 code, 替换 code, 请求概念)。
- **predictor 冻结**：用替换 code 的 P_k（或 target 专属 p̂(c_target|k)），在**检视留出结果前**固定。
- **替换策略**：预定义语义替换 vs 匹配随机替换 vs 最近邻替换。
- **结果度量**：目标概念变化 + 其他内容保持（独立评判器，非 CLIP 自判）；编辑前已存在目标概念不计为成功控制。
- **显式预测对比**：baseline（code 频率 + 区域级重构）vs baseline+纯度；在留出 source design 上比较，报告增量预测力的显著性 + 区间。
- **发现/评估分离**：code profile + 概念赋值只用发现集；留出集完全隔离。

## Phase 3: 泛化与预测（视 Phase 2 结果，GPU）

- 多 checkpoint / 架构（非同一训练轨迹）提供多 model-level 观测。
- 检验纯度是否在利用率、压缩率、重构质量之外提供增量预测力。
- TiTok 专属 attribution 协议（Phase 2 才做，非 Phase 1）。

## 运行顺序、预算与决策门

| 步骤 | 预算 | Gate | 通过则 |
|------|------|------|--------|
| P0 资产锁定 | 半天 | 有具名 checkpoint + 语料 | 进 P1 |
| P1 度量+验证 | 1-2 天 | 人类验证通过 | 进 P2 |
| P2 编辑实验 | 2-3 天 | C2 增量预测力方向明确 | 进 P3 / 或诚实降级 |
| P3 泛化 | 数天-GPU | 多 checkpoint 增量预测稳健 | 考虑成文 |

## Frontier Primitive Necessity Check

**不适用 / 不需要**：本工作是冻结模型上的诊断，不引入 LLM/VLM/Diffusion/RL 生成组件（CLIP 仅作语义标注 oracle）。明确声明：无 frontier primitive，且不为此强行引入。

## 停止/降级条件（预先注册）

- 人类验证失败 → 停止语义解释，报告「CLIP 不适合该纹样词库/尺度」。
- C2 增量预测力 interval 覆盖「可忽略 ↔ 有用」→ inconclusive，把贡献降级为「诊断协议 + 描述性发现」，不主张预测有用性。
- C2 稳健的增量预测 → 进 Phase 3，考虑独立顶会诊断型论文（NeurIPS D&B / ICML 分析型 track）。
