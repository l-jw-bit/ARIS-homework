# Pipeline Summary

**Problem**: 离散码本条目无语义，无法指定 code 生成特定纹样语义；纹样域是研究「码本语义对齐」的理想试验场。
**Final Method Thesis**: 把已确立的码本语义一致性统计量做成一个经过验证的诊断协议，回答「替换 code 的语义一致性是否在 code 频率 + 编辑前重构质量之外，改进成功编辑的预测」。
**Final Verdict**: READY
**Date**: 2026-12-12

## Final Deliverables
- Proposal: `refine-logs/FINAL_PROPOSAL.md`
- Review summary: `refine-logs/REVIEW_SUMMARY.md`
- Refinement report: `refine-logs/REFINEMENT_REPORT.md`
- Experiment plan: `refine-logs/EXPERIMENT_PLAN.md`
- Experiment tracker: `refine-logs/EXPERIMENT_TRACKER.md`

## Contribution Snapshot
- Dominant contribution: 经过验证的诊断协议 + 实证发现（纯度何时/多大程度预测可靠编辑）。
- Optional supporting contribution: 纹样域诊断协议可作为基准/资源（Phase 3 视结果）。
- Explicitly rejected complexity: 训练型语义锚定方法、因果 root-cause 断言、TiTok 混用、强制 K sweep、frontier primitive。

## Must-Prove Claims
- C1: 存在相当比例 code 缺乏对单一纹样概念的选择性（相对 null + 频率基线）。
- C2: 替换 code 的纯度在 code 频率 + 重构之外对成功编辑提供增量预测力。

## First Runs to Launch
1. P0: 锁定 VQGAN checkpoint + 纹样语料 + 概念词库（先于一切）。
2. P1: 度量 + 人类验证 crop 协议 + 支持度受控 null（零训练）。
3. P2: held-out 编辑实验 + 显式预测对比（核心，零训练）。

## Main Risks
- R1 贡献体量（单 tokenizer 能否支撑独立论文）:
  - 缓解: C2 的增量预测力 + 预注册的停止/降级准则。
- R2 CLIP 语义有效性:
  - 缓解: P1 人类验证 gate，失败即停止语义解释。
- R3 资产未决:
  - 缓解: P0 先行锁定 checkpoint + 语料。

## Next Action
- Proceed to `/run-experiment`（P0 资产锁定 → P1 度量验证）。
