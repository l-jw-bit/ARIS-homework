# 人类验证协议（Human Validation Protocol）—— Phase 1 C3 门

> grounded 在 `EXPERIMENT_PLAN.md` Phase 1「人类验证实际 crop 协议」+ `ASSETS.md §2.3 标注协议`。
> 目标：判定「CLIP 是否适合作为中文纹样概念（6 类）的语义 oracle」——这是进 P2 的预注册 Gate。

## 1. 任务

对 36 张纹样 crop（`assets/corpus/crops/**/*.jpg_256.jpg`）做**多标签 motif 身份标注**，
回答每张 crop 属于哪些概念（可多选）。

## 2. 概念词库（6 类 + 背景）

| 编号 | 概念 | 含义 | 典型视觉特征 |
|------|------|------|-------------|
| 1 | 云纹 (cloud) | 祥云/云气纹 | 螺旋卷曲的云头、如意形 |
| 2 | 回纹 (meander) | 回字/拐子纹 | 方折的连续回字形、希腊回纹 |
| 3 | 缠枝纹 (winding) | 缠枝/卷草 | 藤蔓般连续缠绕的花卉枝条 |
| 4 | 龙纹 (dragon) | 龙纹 | 龙形、龙首、龙身鳞甲 |
| 5 | 花卉纹 (floral) | 花卉 | 花朵、莲瓣、牡丹等 |
| 6 | 几何纹 (geometric) | 几何 | 直线/方格/菱形/点线构成的抽象纹 |
| 0 | 背景/其他 (none) | 无上述纹样或非纹样 | 噪声图（鱼/河流/桥/文字扫描等） |

## 3. 标注规则（关键：语义 vs 感知分离）

- **多标签**：一张 crop 可同时属多个概念（如「缠枝花卉纹」同时是 3 缠枝 + 5 花卉）。
- **依据语义身份，而非低级感知属性**：判断「这是云纹」必须基于 motif 语义（卷曲云头形态），
  而不是「颜色相同」「都是螺旋」「都是蓝色」等低级线索。即分离「语义身份」与「颜色/原语/纹理/对称」。
- **存疑标 0**：拿不准就标 0（背景/其他），不要硬归到某个概念。
- **噪声图处理**：明显不是纹样（鱼、河流、桥、djvu 扫描文字页）→ 全部标 0 并备注「noise」。

## 4. 标注表

`assets/corpus/annotation_sheet.csv`，每行一张 crop，列：
`crop_path, annotator, is_noise, cloud, meander, winding, dragon, floral, geometric, note`
- `is_noise`：0/1（是否噪声图）
- `cloud..geometric`：0/1（该概念是否命中）
- `note`：自由备注（可空）

## 5. 多人标注与质量门槛

- 至少 2 名标注者独立标注（互不看结果）。
- 报告：类别错误率、Cohen's κ、覆盖度（命中任一概念的 crop 占比）。
- **Gate 判据（预注册 R2）**：CLIP 概念识别 vs 人类多数投票，若类别错误率不可接受
  （例如人类 κ < 0.6，或 CLIP vs 人类 top-1 一致率 < 50%）→ **停止语义解释**，
  报告「CLIP 不适合该纹样词库/尺度」。

## 6. 与 CLIP 结果的对齐

CLIP 已给出每个 crop 的 top-1 概念（英文 `results/phase1/per_crop.csv` 的 `clip_concept`；
中文 `results/phase1/zh_per_crop.csv`）。人类标注完成后，我这边会：
1. 用人类多数投票作为 ground-truth，计算 CLIP 的 top-1 类别错误率。
2. 若通过 Gate，用人类标签重跑纯度度量 + null（替换 CLIP 标签）。
3. 若未通过 Gate，按预注册停止语义解释，输出负结果 + 完整诊断协议。
