# Kill-Argument Response —— 修复记录

> 日期：2026-12-13。响应上一轮 `/kill-argument`（verdict=FAIL, reason_code=unresolved_critical）的修复。
> 攻击核心：gate 测「类名一致」而 purity 测「分区集中」，二者缺验证联系；§5 错误地把「collapse」归因给 labeler。
> 裁决 6 点：0 answered / 4 partial / 2 still_unresolved（P_2、P_3 均 critical）。

## 一、CVPR 格式转换（用户要求）

论文原先用 ICLR 2026 格式（`\documentclass{article}` + `\usepackage{iclr2026_conference,times}`）。
已改为 **CVPR 2027 官方模板**（`cvpr-org/author-kit`）：

| 项 | 旧 (ICLR) | 新 (CVPR 2027) |
|----|-----------|----------------|
| documentclass | `article` | `[10pt,twocolumn,letterpaper]{article}` |
| 样式 | `iclr2026_conference` | `\usepackage[review]{cvpr}`（匿名 review） |
| bibstyle | `iclr2026_conference` | `ieeenat_fullname`（natbib numbers） |
| 编译结果 | 8 页 | **7 页**（正文 5 页至 Conclusion + 参考文献 1 页 + 附录 1 页；双栏更紧凑） |

验证：`Package: cvpr 2027 LaTeX class for IEEE CVPR` + `8.5x11` + `lineno`（review 行号）。
0 undefined reference/citation、0 error、9 bibitem、2 overfull。

## 二、P_3 人类参照纯度（新增 cheap 分析，关键反转）

**方法**：用已存在的人类标注（liu + wang）替代 CLIP top-1 标签，重算 activation-weighted purity。
crop 级多标签传播约定：patch 计入概念 c 当且仅当 c ∈ 该 crop 的人类标签集合（与 gate 的「any hit counts」一致）。

**结果**（`results/phase1/human_purity.json`）：

| 口径 | purity | null mean | p |
|------|--------|-----------|---|
| CLIP EN（36 crops） | 0.594 | 0.591 | 0.43 |
| CLIP EN（27 valid） | 0.587 | — | — |
| 人类 liu（27 valid） | **0.463** | 0.4445 | **0.025** |
| 人类 union（27 valid） | **0.540** | 0.5096 | **0.0002** |
| 人类 liu（19 单标签） | 0.438 | 0.4241 | 0.0976 |

> ⚠️ **勘误（2026-12-14）**：本表旧版曾记录人类 null mean 0.351/0.406、p<0.001。该值来自旧 `compute_human_purity.py` 的 null 实现——在**全部 36 个 crop**（含 9 个 noise 空标签）上置换，把空标签混入 valid crop，稀释标签边际，使 null 均值跌破 11/27≈0.407 的必要下界（0.3505 < 0.4074，违反数学下界；已被 kill-argument run02 P_1 抓出）。修复为**仅在 27 个 valid crop 之间置换**、空标签留在 noise crop 原位后，null 均值回升为 0.4445/0.5096，p 值变为 0.025/0.0002。上表为修复后值，与 `human_purity.json` 及论文 §4.3 一致。

**关键反转**：人类标签算出的 purity（0.463）**低于** CLIP 标签（0.594），不是更高。
→ 推翻 §5 原「labeler 是 collapse 的来源」的错误因果方向。
正确结论：(a) CLIP 的预测 collapse（EN winding 21/36 + meander 10/36）把 code 标签同质化，**虚高**了 purity；(b) 人类标签下 codes **确实有显著**（liu p=0.025，union p=0.0002）但更弱的语义集中。

## 三、修复映射

| Point | 严重度 | 修复 |
|-------|--------|------|
| P_2 | critical | §5 删除「labeler is the source of the collapse」，改为 gate+人类参照共同解歧：labeler 是「虚高 + 漏预测两类」，而非「压低」 |
| P_3 | critical | §4.3 新增 `A human-grounded purity reference` 段（0.463/0.540，p=0.025/0.0002） |
| P_6 | major | Abstract universal claim 收窄为「any codebook-semantics claim **that depends on named-concept labels**」 |
| （新增） | — | §6 Limitations 加 (vi)：人类参照是 crop 级标签传播近似，非 patch 级 gold purity |

## 四、落盘

- 脚本：`scripts/compute_human_purity.py`
- 结果：`results/phase1/human_purity.json`
- 论文：`paper/sections/{0_abstract,4_experiments,5_discussion,6_conclusion}.tex` 已改
- 模板：`paper/cvpr.sty` + `paper/ieeenat_fullname.bst`（CVPR 2027 官方）
