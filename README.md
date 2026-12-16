# ARIS — The Oracle Comes First

**A Pre-Registered Audit of CLIP-Based Labels for Chinese Ornaments**

CVPR 2026 格式论文（LaTeX），诊断型负结果：两个固定的 CLIP 零样本配置在细粒度中文纹样概念上未通过预注册的 50% 人类一致率验收门（EN ViT-B/32 10/27 = 37.0%，多语 XLM-R 13/27 = 48.1%），因此阻断对 VQ 码本纯度统计量的语义解读。

## 论文 PDF

| 文件 | 说明 |
|---|---|
| `ARIS_CVPR2026_review.pdf` | 论文 PDF（CVPR 2026 review 匿名版，7 页：正文 5 页 + 参考文献 + 附录，含全部实验结果） |

附录 B 引用的逐样本账本 `human_validation.csv`（36 张 crop：噪声标记、人类多标签集合、EN/ZH CLIP top-1、一致性标记）位于 `results/phase1/human_validation.csv`，由 `scripts/human_validation.py` 生成。

## 目录结构

```
ARIS_CVPR2026_review.pdf   论文 PDF（编译成品）
paper/            LaTeX 源码（CVPR 2026 官方模板 cvpr.sty）
  main.tex        主文件
  sections/       0_abstract … 6_conclusion, A_appendix
  figures/        Fig 1（gate + 逐类召回）、Fig 2（预测分布）
  references.bib  参考文献
scripts/          分析脚本（VQGAN 编码、纯度度量、置换 null、人类验证、标注工具）
results/phase1/   实验结果（metrics / null / human_validation / per_crop 等）
assets/corpus/    36 张纹样 crop 与标注工具
refine-logs/      研究过程记录（实验计划、发现、审阅意见）
idea-stage/       选题与新颖性核查文档
```

## 复现

```bash
cd paper && latexmk -pdf main.tex     # 需 TeX Live + CVPR 2026 author-kit 的 cvpr.sty
python3 scripts/phase1_measure.py     # 需先下载 VQGAN 权重到 assets/
```

未纳入版本库的内容（见 `.gitignore`）：VQGAN 预训练权重 `assets/vqgan_imagenet_f16_1024.ckpt`（914 MB，超 GitHub 单文件限制）、`vendor/taming-transformers`（第三方仓库）、`assets/corpus/raw/`（36 张原始下载图，约 10 MB）。

`assets/corpus/raw/` 未上传的原因：分析脚本只读取 `crops/` 下的 256 px 裁剪图（见 `scripts/phase1_measure.py`），原图仅作溯源保留。每张原图的下载地址与校验值记录在 `assets/corpus/manifest.csv` 的 `thumb_url` 与 `raw_sha256` 字段，可按该表重新下载并校验：

```bash
python3 scripts/collect_corpus.py     # 重新抓取语料并生成 crops/ 与 manifest
```

## 关键结果

| 指标 | English ViT-B/32 | Multilingual XLM-R |
|---|---|---|
| 人类一致率（27 张有效 crop） | 10/27 = 37.0% [21.5, 55.8] | 13/27 = 48.1% [30.7, 66.0] |
| 预注册验收门 | 50% → **未通过（STOP）** | 50% → **未通过（STOP）** |
| 主导预测类 | winding 21/36 | dragon 18/36 |
| geometric / cloud 逐类召回 | 0% / 0% | 0% / 0% |
| 激活加权纯度 vs null | 0.612 vs 0.607 (p=0.19) | 0.557 vs 0.542 (p=0.089) |

纯度数字在验收门失败后**不可解读**为码本属性，这正是本协议要拦截的情形。两组纯度在任一支持度阈值下都不与标签打乱 null 分离。

### 统计口径说明

- **激活计数**：每张 crop 贡献 256 个码字，共 36 × 256 = 9,216 次激活。同一张 crop 内重复出现的码字各计一次（脚本中用 `np.add.at`；早期版本用 `n_k[kk] += 1`，重复索引只计一次，得到 5,547 次，已修正）。
- **置换单位是 crop**：null 检验打乱的是整张 crop 的标签向量，而非逐 patch 标签。预注册记录只固定了「标签 shuffle + 保留 code 分组与标签边缘分布」，未指定置换单位，实际单位在实现时确定为 crop；论文 §3 已作为注册偏差披露。
- **支持度阈值的分母**：`tab:null` 的观测值分母始终是全部 9,216 次激活，阈值只限制哪些 code 进入分子，因此该值随阈值单调不增，不能解读为「保留下来的码字更不纯」。表中的 Kept 列给出达标 code 承载的激活占比。
