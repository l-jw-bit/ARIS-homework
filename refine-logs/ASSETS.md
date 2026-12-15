# Phase 0 资产锁定记录（Asset Lock）

> 由 `/run-experiment` 执行，grounded 在 `refine-logs/EXPERIMENT_PLAN.md` 的 Phase 0。
> 锁定日期：2026-12-12。状态：**2/2 资产已锁定** —— VQGAN checkpoint 硬锁定（URL 已验证）+ 纹样语料经自建协议已采集 bootstrap（36 张源图/6 类，许可纯净、256×256 crop + manifest 溯源齐全；概念级 relevance curation 与人类标注按计划留到 P1）。

## 1. VQGAN tokenizer checkpoint —— ✅ 已硬锁定（URL 已验证可达）

| 字段 | 值 |
|------|-----|
| 模型 | VQGAN ImageNet (f=16), 码本 1024 |
| 来源仓库 | CompVis/taming-transformers（CVPR 2021 Oral） |
| checkpoint 目录 URL | `https://heibox.uni-heidelberg.de/d/8088892a516d4e3baf92/`（**已验证 HTTP 200**） |
| 配置文件 | `configs/imagenet_vqgan.yaml` |
| 码本大小 K | **1024**（`n_embed: 1024`） |
| 嵌入维度 | `embed_dim: 256` |
| 量化 | VQ（`double_z: False`，非 Gumbel） |
| 下采样 | f=16（`ch_mult: [1,1,2,2,4]` → 4 次下采样） |
| 输入分辨率 | 256×256 → 潜在网格 **16×16 = 256 codes/图** |

**配置关键字段（已从官方仓库核对）**：
```yaml
model:
  target: taming.models.vqgan.VQModel
  params:
    embed_dim: 256
    n_embed: 1024
    ddconfig:
      double_z: False
      z_channels: 256
      resolution: 256
      in_channels: 3
      ch: 128
      ch_mult: [1,1,2,2,4]   # num_down=4 → f=16
      num_res_blocks: 2
      attn_resolutions: [16]
```

**选择理由**：这是「码本语义纯度」诊断最广泛引用的标准 VQGAN（SGC-VQGAN / "Analyzing the Language of Visual Tokens" 均用该系列）；f=16 提供 16×16 的显式 latent↔patch 对应（满足 Phase 1 对「固定 latent↔patch 对应」的要求，避开 TiTok 的无固定对应问题）。

## 2. 纹样语料 —— ✅ 自建协议已执行（bootstrap 36 张）

**结论**：未发现「带概念标注、可直接下载」的规范纹样语料（这正是 FINAL_PROPOSAL 标记的 R3）。按 EXPERIMENT_PLAN 的 fallback「若无，自建小规模标注集（明确标注协议 + 工作量上限）」，采用**自建协议**（Wikimedia Commons 公有领域检索 → 许可过滤 → 256×256 crop → manifest 溯源），并已于 2026-12-12 实际执行 bootstrap 采集。实现见 `scripts/collect_corpus.py`。

### 2.1 概念词库（锁定，6 类初始集合）

`云纹 (cloud)` / `回纹 (meander/fret)` / `缠枝纹 (winding-branch)` / `龙纹 (dragon)` / `花卉纹 (floral)` / `几何纹 (geometric)`

> 词库可扩展，但 Phase 1 度量阶段**固定为上述 6 类**，扩展只在 Phase 2 作为新词库重跑。

### 2.2 采集协议（预注册）

- **来源**：公有领域纹样图（Wikimedia Commons「Chinese patterns/ornaments」等）+ 可确认许可的公开纹样集合；**禁止爬取受版权保护的现代设计图**。
- **规模上限（工作量上限）**：≤ 6 概念 × 20 张源图 = **120 张源图**；每张源图可裁 1–4 个 crop，目标 **200–400 个 crop**。超过上限即停止采集，进入标注。
- **crop 尺度**：锁定 256×256 源图；VQGAN 在 256×256 上编码为 16×16 latent grid，每 crop 产生 256 个 code。

### 2.3 标注协议（预注册，多标签）

- **标注单元**：crop 级多标签（一个 crop 可属多个概念）。
- **语义 vs 感知分离**：每个 crop 标注 (a) motif 身份（云纹/回纹/…）；(b) 显式标注「该标签依据的是 motif 语义，而非颜色/原语/纹理/对称」——即分离语义身份与低级感知属性，避免把「都是红色」误判为「都是云纹」。
- **多人标注**：≥ 2 名标注者对分层抽样 crop 独立标注，报告类别错误率、一致性（Cohen's κ）、覆盖度。
- **Gate（R2 触发）**：CLIP 概念识别 vs 人类标注，若类别错误率不可接受 → 停止语义解释。

### 2.4 采集执行结果（bootstrap，2026-12-12）

- **产出**：`assets/corpus/` 下 `raw/` + `crops/` + `manifest.json` + `manifest.csv`；**36 张源图（6 类 × 6）**，全部 36 个 crop 已校验为 **256×256** 有效图像。
- **许可纯净**：`license_short` 分布 = CC BY-SA 4.0 ×22 / CC BY-SA 3.0 ×5 / CC BY 4.0 ×2 / CC BY-SA 2.0 ×2 / Public domain ×3 / CC0 ×2；**零 NC / ND / All-rights-reserved**（白名单过滤生效）。
- **溯源**：每张含 Commons 页面 URL + 原图尺寸 + raw sha256。
- **诚实 caveat（relevance curation 留到 P1）**：检索词有跨语言同形歧义——`meander`（英语「回纹」撞「河流弯道」）与 `cloud`（撞「云纹石斑鱼」等）两类存在噪声（如 `Meandering_Mississippi`、某 `.djvu` 年鉴扫描、鱼类标本图被误入）；`winding/dragon/floral/geometric` 四类干净（均为具名纹样文物实拍）。**这是 FINAL_PROPOSAL R3 的具体化**：自建协议能稳定拿到许可纯净的公有领域纹样图，但概念级 relevance 需 P1 人类 curation（含把「回纹」检索改为纯中文 `回纹/回字纹/拐子纹` 并人工剔除英文 meander 歧义项）。

## 3. 停止准则（预注册，与 EXPERIMENT_PLAN 一致）

1. 人类验证失败 → 停止语义解释，报告「CLIP 不适合该纹样词库/尺度」。
2. C2 增量预测力 interval 覆盖「可忽略 ↔ 有用」→ inconclusive，降级为「诊断协议 + 描述性发现」。
3. C2 稳健增量预测 → 进 Phase 3（多 checkpoint，GPU）。

## 4. 资产锁定状态汇总

| 资产 | 状态 |
|------|------|
| VQGAN checkpoint（URL+config+K=1024） | ✅ 硬锁定（URL 已验证） |
| 纹样语料 | ✅ 自建协议已执行：bootstrap 36 张/6 类（许可纯净 + 256 crop + manifest）；概念级 curation + 人类标注留 P1 |
| 概念词库 | ✅ 锁定（6 类） |
| 评估 crop 尺度 | ✅ 锁定（256×256 → 16×16 grid） |
| 停止准则 | ✅ 预注册 |
