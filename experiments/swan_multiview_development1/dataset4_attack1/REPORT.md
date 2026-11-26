# dataset4 攻击变体 + 多视图检测 + 载体恢复率

## 实验配置

- **数据集**：dataset4（2 篇文档，每篇 16 个 carrier slot，共 32 个载体）
- **载体标签**：构造已知（slot 的 template_index + text），非人工标注
- **检测器**：现役 multiview_detector（light-weight bank_scorer = multiset-F1，**非官方 S2Match**）
- **候选窗口**：surface_boundary + word_window_12（去掉 48 词窗口以提速）
- **恢复率双口径**：
  - `light`：检测器证据中 template_index 与载体模板精确匹配且 span 重叠
  - `s2match`：与载体 span 重叠的候选中，S2Match(候选AMR, 载体模板) 最大值 ≥ 0.75（与注入时同一指标）

## 核心结果

| 攻击变体 | light 恢复率 | **S2Match 恢复率** | 候选数 | 检测器 statistic |
|----------|------------|-------------------|-------|-----------------|
| baseline（原文） | 25.0% | **100.0%** | 34 | -0.068 |
| split（拆句） | 18.8% | 62.5% | 42 | +0.055 |
| merge（并句） | 18.8% | **0.0%** | 28 | -0.518 |
| semicolon（句号→分号） | 25.0% | **100.0%** | 34 | +0.067 |
| comma（句号→逗号） | 15.6% | 6.2% | 18 | -0.364 |
| newline（句号→换行） | 25.0% | **100.0%** | 34 | -0.068 |
| space（去句号） | 21.9% | 6.2% | 18 | -0.369 |

## 关键发现

### 1. 恢复率是 (评分器, 判据) 二元组的函数，且两者强交互（**已修正**）

> **修正记录**：本报告初版把 baseline 下 light 25% vs S2Match 100% 归因于"换评分器"。
> 该归因错误——两个变量被混在一起。`scripts/audit_dataset4_metric_criterion.py`
> 的 2×2 消融（224 carrier 实例）分离后发现：差距几乎全部来自**判据**变化，不是评分器。

2×2 消融结果：

|  | argmax-identity 判据 | target-conditioned 判据 |
|---|---|---|
| light 评分器 | 52/224 = 23.2% | 21/224 = 9.4% |
| S2Match | 50/224 = 22.3% | 120/224 = 53.6% |

- **评分器的影响取决于判据**：argmax 判据下两评分器几乎无差别（23.2% vs 22.3%）；
  target 判据下差 5.7 倍（9.4% vs 53.6%）。
- **判据的影响远大于评分器，且对两评分器方向相反**：light 换判据下降（−13.8pp），
  S2Match 换判据上升（+31.3pp）。

### 1b. argmax-identity 判据不成立（可举反例）

诊断：light + argmax 的 52 次命中中，仅 16 次同时满足 target 判据；
**36 次（69%）是假命中**——注入模板自身分数中位仅 0.564（范围 0.465–0.733），
其中 **30/36（83.3%）连候选的全库最高分都 < 0.75**。

即：整库评分都很低，注入模板只是"矮子里拔将军"碰巧排第一。
argmax-identity 把"没匹配上"记成了"恢复成功"。

**结论**：模板级恢复率必须用 **target-conditioned 判据 + 注入时的评分器（S2Match）**；
argmax-identity 与 scorer 替换都会显著且方向不可预测地改变读数。

### 2. 句界是 SWAN 载体的生命线

- **保句界的标点替换**（semicolon、newline）：S2Match 恢复率 100%，完全无损。
- **破坏句界的攻击**（comma、space、merge）：S2Match 恢复率 0–6%，几乎全灭。
  - merge：两句合并后 AMR 变成复合图，S2Match 降至 0.39–0.62。
  - comma/space：整篇变成一个长句，候选窗口不再对应单个 carrier。

### 3. split（拆句）中度受损

split 把偶数 slot 从中间拆成两句，S2Match 恢复率 62.5%。
被拆的 carrier 其 AMR 结构改变，部分降至阈值以下；未被拆的 carrier 完好。

### 4. 检测器 statistic 与恢复率不直接对应

merge 的 statistic 最低（-0.518），但 baseline 的 statistic 也是负的（-0.068）。
statistic 是未校准的开发诊断量，不能直接作为水印判定阈值。

## 攻击分类

| 类别 | 变体 | S2Match 恢复率 | 说明 |
|------|------|---------------|------|
| 无损 | baseline, semicolon, newline | 100% | 句界保留，载体完整 |
| 中度 | split | 62.5% | 部分载体被拆分破坏 |
| 毁灭性 | merge, comma, space | 0–6% | 句界消失，AMR 结构崩塌 |

## 产出文件

- `RECOVERY_SUMMARY.json`：完整汇总（含 per-document-per-attack 明细）
- `detection_outputs.json`：每个 (doc, attack) 的检测器输出 + per-slot 恢复明细
- `METRIC_CRITERION_ABLATION.json`：2×2 口径消融 + argmax 判据诊断
- 脚本：`scripts/run_dataset4_attack_recovery.py`、`scripts/audit_dataset4_metric_criterion.py`
