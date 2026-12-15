# Experiment Tracker（research-refine-pipeline）

> 状态：**Phase 0 完成；Phase 1 完成 —— 人类验证 Gate 未通过（STOP），按预注册停止语义解释，贡献降级为负结果；双标注者稳健性已验证（κ 补齐）**。
> 详见 `refine-logs/HUMAN_VALIDATION_RESULTS.md`（裁决 + §7 双标注者）与 `PHASE1_FINDINGS.md`（度量发现）；资产见 `ASSETS.md`；论文规划见 `PAPER_PLAN.md`。

## Run Status

| Phase | 状态 | 备注 |
|-------|------|------|
| P0 资产锁定（VQGAN checkpoint + 纹样语料） | ✅ 完成 | VQGAN checkpoint 已硬锁定（URL 已验证）；纹样语料经**自建协议**已采集 bootstrap 36 张/6 类（许可纯净 + 256 crop + manifest，见 ASSETS.md §2.4） |
| P1 度量与验证（人类验证 + 支持度 null） | ✅ 完成（Gate 未通过 → STOP，双标注者稳健性已验证） | 度量+null 全跑通；人类验证裁决：CLIP vs 人类 top-1 一致率 EN 37.0% / ZH 48.1%（<50%）；第二标注者 wang 补齐 Cohen's κ（macro 0.641，cloud −0.071 / winding 0.464 <0.6），四口径 Gate 全部 <50%，见 `HUMAN_VALIDATION_RESULTS.md §7` → 触发停止准则第 1 条 |
| P2 编辑有用性实验（held-out + 预测对比） | ⛔ 不进入 | Gate 未通过（语义 oracle 不可靠），按预注册停止语义解释 |
| P3 泛化（多 checkpoint / TiTok attribution） | ⬜ 待做 | 视 P2，本机 MPS 可跑；多 checkpoint 才需远端 CUDA |

## 结果矩阵（待填）

| Claim | 结果 | 支持/否定/不确定 |
|-------|------|-----------------|
| C1 描述性 | 纯度观测 0.59(EN)/0.55(ZH)，相对 null 无稳健信号（p=0.43/0.03） | 不确定（无法区分「code 无选择性」与「CLIP oracle 失效」，需人类验证） |
| C2 预测性 | 未测（P1 oracle 未过，不能进 P2） | 待定 |
| C3 范围 | 被测 CLIP 零样本配置（EN+多语）在 6 类中文纹样上预测集中到单一主导类（geometric=0 全局预测），且 vs 人类一致率 EN 37.0% / ZH 48.1%（<50%） | **被测配置未通过验收门（人类验证裁决 STOP）**；诊断协议有效性仅在人类验证/受控条件下成立 |

## 停止准则（预注册）

- ~~人类验证失败 → 停止语义解释~~ → **已触发（2026-12-12）**：CLIP vs 人类一致率 EN 37.0% / ZH 48.1% < 50%，STOP，贡献降级为「诊断协议 + CLIP 零样本失效证据」。
- C2 增量预测力 interval 覆盖「可忽略 ↔ 有用」→ inconclusive，降级贡献。（未到 P2，不再评估）
- C2 稳健增量预测 → 进 Phase 3。（未到 P2，不再评估）
