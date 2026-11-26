# 修复与投稿执行方案 v2

> 依据：第三次复盘（❌ 当前稿暂不适合投稿）。
> 目标：让论文的每一条主张都能追溯到实验产物，并把中心归因从“谓词锚定 15pp”改为与 6w/1 证据一致的口径。
> 约束：截稿 2026-10-31；服务器 `[REDACTED]:23`（3090）当前空闲。

---

## 0. 当前裁决

| 项 | 状态 |
|---|---|
| 核心实验 | 已完成，无需推倒重来 |
| 中心归因 | **错误**：论文写 15pp，实测 6w/1 只差 4.9pp |
| 逐攻击 | **存在反例**：space 上 B1 63.9% > E 52.0% |
| P1 对照 | **逻辑反常未解释**：盲恢复 76.6% > oracle 63.9% |
| 文档级 | 已降级，但 λ 冲突未结清 |

---

## 1. 三条铁律

1. **单一短窗基线**：主表只放 6w/1；6w/3、8w/3、10w/3 只作扫描脚注。
2. **单一数字源**：所有进入论文的数字由 `RESULTS_REGISTRY.json` 生成，禁止手抄。
3. **预先登记门槛**：R2 的判定在跑之前写死，避免事后挑结果。

---

## 2. 工作分解

### 阶段 A：分离“窗口尺寸”与“采样步长”（GPU，必做）

| ID | 任务 | 产出 | 依赖 |
|---|---|---|---|
| A1 | 8w/1：正例 3 片 + 零例 4 片 | `window8s1_pos/`、`window8s1_null/` | 无 |
| A2 | 10w/1：正例 3 片 + 零例 4 片 | `window10s1_pos/`、`window10s1_null/` | 无 |
| A3 | 合并扫描：`analyze_window_sweep.py --configs 6x3 6x1 8x1 8x3 10x1 10x3` | `WINDOW_SWEEP_V2.json` | A1、A2 |

**正例命令（每片，`off ∈ {0,10,20}`）**

```bash
python scripts/run_dataset4_fusion_recovery.py \
  --dataset experiments/swan_multiview_development1/dataset5/documents.json \
  --doc-offset $off --limit-docs 10 \
  --window-lengths 8 --window-stride 1 --views d1 \
  --device cuda --batch-size 12 \
  --output experiments/swan_multiview_development1/dataset5_eval/window8s1_pos/s$off
```

**零例命令（8w/1 为例，4 片）**

```bash
# s0：校准 0–104 + 测试 0–54
python scripts/run_null_window_audit.py --window-lengths 8 --window-stride 1 \
  --calibration-docs 105 --cal-offset 0 --test-docs 55 --test-offset 0 \
  --device cuda --batch-size 12 \
  --output experiments/swan_multiview_development1/null_fp_audit1/window8s1_null/s0
# s1：校准 110–219 + 测试 55–109
python scripts/run_null_window_audit.py --window-lengths 8 --window-stride 1 \
  --calibration-docs 110 --cal-offset 110 --test-docs 55 --test-offset 55 \
  --device cuda --batch-size 12 \
  --output experiments/swan_multiview_development1/null_fp_audit1/window8s1_null/s1
# s2、s3：只测试（加 --no-calibration）
python scripts/run_null_window_audit.py --window-lengths 8 --window-stride 1 \
  --no-calibration --test-docs 55 --test-offset 110 \
  --device cuda --batch-size 12 \
  --output experiments/swan_multiview_development1/null_fp_audit1/window8s1_null/s2
python scripts/run_null_window_audit.py --window-lengths 8 --window-stride 1 \
  --no-calibration --test-docs 55 --test-offset 165 \
  --device cuda --batch-size 12 \
  --output experiments/swan_multiview_development1/null_fp_audit1/window8s1_null/s3
```

10w/1 同构，仅改 `--window-lengths 10` 与目录名。

**判定门槛 G1（跑之前写死）**

设 `g = E_T1 − max(B1_6/1, B1_8/1, B1_10/1)`：

| g | 处理 |
|---|---|
| `g ≤ 2pp` | 方法定位改为“短作用域 + 密集采样 + 分位校准”；事件子图降为可选组件，标题与贡献重写 |
| `2pp < g < 8pp` | 保留子图作为“次要改进”，明确写出逐攻击反例（space） |
| `g ≥ 8pp` | 子图仍是有效改进，但仍以 6w/1 为主基线，删除“15pp、不可替代” |

### 阶段 B：论文核心重写（离线，必做，可先于 A 完成骨架）

| ID | 任务 | 位置 |
|---|---|---|
| B1 | 摘要改为 24.9pp / 5.0pp（CI [0.6, 9.0]） | 摘要、贡献（3） |
| B2 | 6.4 删除“幅度相当、不可互相替代”，加入 space 反例 | 6.4 |
| B3 | 表 1 的 B1 行换 6w/1；其余配置进脚注 | 表 1 |
| B4 | “性能回退”限定“在 5% 工作点” | 贡献（3）、局限（4） |
| B5 | 7.3 改用两侧均约 11.5% 的等 FPR 版本 | 7.3 |
| B6 | “6 种组合”改“7 种”；newline 不再称“恢复” | 摘要、7.2 |
| B7 | 生成 `RESULTS_REGISTRY.json` + `make_paper_tables.py` | 新增脚本 |

**门槛 G2**：稿中每个数字都能在 registry 中找到，且由脚本重生成；人工核对一遍摘要、表 1–2、结论。

### 阶段 C：P1 与 λ（离线 + 小 GPU，必做）

**C1（二选一）**

- C1a（最省）：P1 只保留 space 行（52.0% → 11.9%，79/471 可定位），删除分号/逗号盲恢复；
- C1b（更诚实，推荐）：补“标点归一化对照”——把原文的 `?`/`!` 统一改成 `.` 后重新打分，证明 76.6% 的增益来自归一化而非恢复。

C1b 需要新脚本 `run_p1_punctuation_control.py`：读 `dataset5/documents.json` 的 baseline 槽位文本，替换标点，按 12 词窗口重打分，输出 `P1_PUNCT_CONTROL.json`。

**C2（λ）**

- 附录 B 的 $z$ 改为实测 $p_0=0.416$，或直接删除 $z$ 与 2.33，只保留描述性文档级分析；
- 6.3 加一句：“在本语料上官方规则的零例 green 率为 0.416，不满足 $\lambda=0.25$ 的零模型假设”。

**门槛 G3**：全文不再出现“76.6% > oracle”这类未解释数字；λ 只在一个地方定义。

### 阶段 D：补充攻击（GPU + API，按剩余时间取舍）

| ID | 任务 | 成本 | 优先级 |
|---|---|---|---|
| D1 | 纯逗号 merge（不加 `and`）在 30 篇 / 471 槽上重跑 | 小 | 高 |
| D2 | 同义改写攻击（100–200 个载体，API + 打分） | 中 | 中 |
| D3 | 学习式标点恢复基线（需模型） | 大 | 低 |

D1 实现：在 `run_dataset4_fusion_recovery.py` 的 attack 表中新增 `merge_comma`，只跑该变体。
D3 若不可行，7.2 明确“本文只否定规则恢复”。

**门槛 G4**：若 D2 显示改写后 E 低于 A 或低于 50%，标题/摘要限定为“格式性编辑”，删除通用鲁棒性表述。

### 阶段 E：定位与文献（离线，必做）

| ID | 任务 |
|---|---|
| E1 | 补 8–12 条文献：S2Match、文本水印综述、标点恢复代表工作、后生成编辑检测 |
| E2 | k-SwordStamp：尝试公开代码；不可行则给协议映射表并写明“不可直接比较” |
| E3 | 术语表：carrier / detection unit / scope / formatting edit，全文统一 |

**门槛 G5**：相关工作覆盖“直接相关 + 对立结论 + 相近但不同任务（水印 vs 天然指纹）”。

### 阶段 F：投稿包（离线，必做）

1. 图 1–3 转 PDF，按 Elsevier 单栏 90 mm / 双栏 190 mm 重排字号与线宽；
2. 英文摘要、关键词；
3. `elsarticle` LaTeX，表格由 `make_paper_tables.py` 生成，参考文献转 BibTeX；
4. 复现附录：版本、种子、命令、数据可得性说明；
5. 终检清单：主张 → 表/图 → JSON 三级追溯。

---

## 3. 主张分级（写作时对照）

| 级别 | 主张 | 状态 |
|---|---|---|
| **可写（事实）** | 1% 工作点上 E 比 A 高约 30pp；破句界三类 52.0%–64.8% 对 0.4%–1.5% | 稳 |
| **可写（事实）** | 双域取最大 / Fisher 均未超过单作用域 | 稳 |
| **可写（事实）** | 文档级阈值跨语料不可迁移（E 11.8%–18.2% vs 目标 5%） | 稳 |
| **条件可写** | 谓词锚定带来约 5pp 的额外增益，且依赖攻击类型 | 需按 G1 调整 |
| **条件可写** | 短作用域 + 密集采样是主要驱动 | 需 8w/1、10w/1 支撑 |
| **不可写** | “A 在破句界下失效”（官方 0.65 下仍有 74.7%–86.4% green） | 删除 |
| **不可写** | “多视图融合普遍无效”（只测两种规则、一个任务） | 限定 |
| **不可写** | “文档级 94.2%” | 已降级，勿回填 |

---

## 4. 执行顺序

**第一波（并行）**
- GPU：A1 → A2（4 路分片）
- 离线：B1–B7 骨架、C2、E1

**第二波**
- GPU：C1b（若选）、D1
- 离线：按 G1 结果改 B2/B3、写逐攻击反例段

**第三波**
- GPU：D2、D3（可选）
- 离线：F1–F5

**止损线**：若 A1/A2 显示 `g ≤ 2pp`，立即停止 D3，把全部剩余精力转入重写与投稿包；若 `g` 仍在 8pp 以上，保留子图主张，但仍按 6w/1 报主表。

---

## 5. 风险登记

| 风险 | 触发条件 | 应对 |
|---|---|---|
| 10w/1 追平 E | `g ≤ 2pp` | 改标题与贡献，子图降级 |
| 改写攻击使 E 失效 | E < A 或 < 50% | 限定“格式编辑”，删除通用鲁棒 |
| P1 归一化对照仍反常 | 对照也高于 oracle | 改用 C1a，删除该实验 |
| 文献撞车 | k-SwordStamp 已覆盖同设定 | 差异化到 AMR 子图 + 负融合证据 |
| 截稿压力 | 第三波未完成 | 砍 D3、D2，保 A/B/C/E/F |

---

## 6. 交付物

| 路径 | 内容 |
|---|---|
| `dataset5_eval/WINDOW_SWEEP_V2.json` | 6 配置扫描 |
| `dataset5_eval/RESULTS_REGISTRY.json` | 论文全部数字的唯一来源 |
| `scripts/make_paper_tables.py` | 由 registry 生成表 1–2 |
| `null_fp_audit1/P1_PUNCT_CONTROL.json` | 标点归一化对照（若做） |
| `figures/fig{1,2,3}.pdf` | 投稿尺寸矢量图 |
| `paper/main.tex`、`paper/refs.bib` | LaTeX 与参考文献 |
| `PAPER_DRAFT.md` | 中文定稿（与 registry 对齐） |

---

## 7. 今天先做

1. 启动 A1（8w/1），按 4 片零例 + 3 片正例；
2. 同时写 `RESULTS_REGISTRY.json` 的 schema 与生成脚本；
3. A1 完成即启动 A2（10w/1），不要等全部跑完再排下一档。
