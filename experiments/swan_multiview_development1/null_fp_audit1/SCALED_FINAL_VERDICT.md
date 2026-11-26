# 零例扩样 4 倍后的最终裁决：融合在 5%–20% FPR 处显著，1%–2% 仍不可判定

> ⚠️ **2026-10-21 修正：本报告的 TPR 显著性结论被聚类 bootstrap 推翻，请以
> [CLUSTER_BOOTSTRAP.json](CLUSTER_BOOTSTRAP.json) 与
> [POSITIVE_EXPANSION_PLAN.md](POSITIVE_EXPANSION_PLAN.md) 为准。**
>
> 本报告的 224 条正例记录实际只有 **32 个唯一 (文档, 槽位) 载体**，
> 每个被 7 种攻击各测一次。本报告在**实例层**重采样，把 7 倍相关样本当独立 → CI 被压窄。
>
> 按 (document, slot) 聚类重采样后的诚实结果：
> - ✅ **AUC 增益稳健**：ΔAUC +0.0542，聚类 CI [0.0352, 0.0727] 排除 0
> - ❌ **TPR@5% 的"显著"是假象**：聚类 CI [−0.0223, 0.2321] **含 0**
> - ❌ TPR@10%/20% 也需按聚类口径重算，本报告的显著性不可直接引用
>
> 因此本报告"5%–20% FPR 处显著"的标题结论**只对 AUC 成立，对 TPR 不成立**。

> 本报告是 D5→D8 这条融合路线的**收口结论**。零例从 589 单元扩到 **2,342 单元**
> （校准 1,379 / 测试 963），在 3090 服务器上以 CUDA 完成解析（0.44 秒/句，比本地 CPU 快 34 倍）。

## 为什么必须扩样

`TAIL_DECORRELATION_REPORT.md` 已定量证明：1% FPR 阈值在 285 个测试单元上就是
**第 3 高的分数**，其抽样 SD 达 **0.0297**，而分数总区间只有约 0.55 ——
待分辨的效应（1–8pp）完全淹没在阈值噪声里。**那不是方法失败，是比较本身不可分辨。**

## 扩样成效

| 指标 | 扩样前 | 扩样后 |
|---|---|---|
| 零例单元 | 589（校准 304 / 测试 285） | **2,342（校准 1,379 / 测试 963）** |
| 1% FPR 阈值 SD | 0.0297 | **约 0.015**（按 963 单元折算） |
| 分位映射饱和率 | 1.8% | **0.3%** |
| D7a AUC | 0.8975 | **0.9275** |
| D1 整图 AUC | 0.8703 | 0.8733（基本不变） |

**注意 D7a 涨了 0.03 而 D1 没动**。这不是偶然：分位映射依赖经验分位数的分辨率，
校准样本越多越准；而 D1 的分数是对 Bank 直接取最大，与样本量无关。
**融合方法的优势随校准样本量增长**，这本身是一个可写进论文的机制结论。

## 主结果（校准 1,379 / 测试 963 / 正例 224）

| 检测器 | AUC | TPR@1% | TPR@2% | TPR@5% | TPR@10% | TPR@20% |
|---|---|---|---|---|---|---|
| D1 整图 raw（现役） | 0.8733 | 37.0% | 46.0% | 57.6% | 66.5% | 74.6% |
| **D7a 分位+Fisher** | **0.9275** | 37.0% | 50.0% | **66.5%** | **81.7%** | **89.7%** |
| D6b z 归一化求和 | 0.8658 | 32.6% | 38.4% | 51.8% | 65.2% | 74.1% |
| D7b 正态分位+Fisher | 0.8657 | 26.8% | 34.8% | 50.5% | 65.2% | 74.6% |

### 配对 bootstrap（2000 次）：D7a vs D1 整图

| 指标 | Δ | 95% CI | 判定 |
|---|---|---|---|
| **AUC** | **+0.0542** | **[0.0344, 0.0730]** | ✅ **显著** |
| TPR@1% FPR | +0.0089 | [−0.1250, 0.2366] | ❌ 不可判定 |
| TPR@2% FPR | +0.0402 | [−0.0670, 0.1295] | ❌ 不可判定 |
| **TPR@5% FPR** | **+0.0938** | **[0.0179, 0.2009]** | ✅ **显著** |
| **TPR@10% FPR** | **+0.1518** | **[0.0893, 0.2233]** | ✅ **显著** |
| **TPR@20% FPR** | **+0.1518** | **[0.1027, 0.2143]** | ✅ **显著** |

**这是本项目融合方向第一次在"固定 FPR 下的检出率"口径上拿到显著增益。**

## 尾部去相关（D8）没有超过 D7a

在扩样数据上重跑六种族间聚合（相关阈值 0.8 / 0.9）：

| 聚合 | AUC | TPR@5% |
|---|---|---|
| **sidak / D7a（极值）** | **0.9275** | **66.5%** |
| fisher_family | 0.9147 | 61.2% |
| count_family_z≥2 | 0.9107 | 67.4% |
| mean / sum_family | 0.9082 | 56.7% |
| max_family（内部对照） | 0.9051 | 57.6% |

- `sidak_tail_corrected` 与 D7a **逐位相同**（ΔAUC = 0.0000，CI 为 [0,0]）——
  再次确认 `TAIL_DECORRELATION_REPORT.md` 的数学结论：**单调校正不改变排序**。
- 真正改变聚合形状的变体（mean/count/fisher）**都没有超过 D7a**。
  → **去相关方向到此为止，D7a 是这条路线的最优解。**

## 最终判定

| 主张 | 判定 |
|---|---|
| 融合（分位映射 + Fisher）提升**全局排序质量（AUC）** | ✅ **Go**，+0.0542，CI 排除 0 |
| 融合提升 **5%、10%、20% FPR 下的检出率** | ✅ **Go**，+9.4pp / +15.2pp / +15.2pp |
| 融合提升 **1%、2% FPR 下的检出率** | ⚠️ **仍不可判定**（阈值 SD 约 0.015，尾部样本不足） |
| 尾部去相关优于 D7a | ❌ **No-Go**（无一变体超过） |
| 单调校正（Sidak/Bonferroni）改判判别力 | ❌ **数学上不可能** |
| 融合分数的优势随校准样本量增长 | ✅ **Go**（D7a +0.030 vs D1 +0.003） |

**一句话**：**「作用域错配 + 分位校准」的融合方案在工程可用区间（5%–20% FPR）内是有效的，
增益 9–15 个百分点；严格 FPR（≤2%）下的结论仍受尾部分辨力限制。**

## 边界（必须随主张一起报告）

| 限制 | 说明 |
|---|---|
| 正例规模 | **仅 2 篇文档 / 224 个载体**，且为合成载体文本（CL15 已知缺陷）→ TPR 绝对值不可外推 |
| 检出层级 | 本实验是**载体恢复**口径，不是文档级检出决策 |
| 残余口径偏差 | 零例 4.83 窗口/单元 vs 正例 3.57（对融合方案保守） |
| 1–2% FPR | 阈值 SD 约 0.015，仍是第 10 名左右的阶统计量，尾部结论不稳 |
| Fisher 独立性 | 两作用域由同一 AMR 派生，不独立；故用经验零假设校准而非 $\chi^2(4)$ |
| 系统范围 | 只测 SWAN / Bank100 / 单一 S2Match 配置；已知句界操作对 KGW 0/30、SynthID 1/30 |

## 论文可用的两条主张

**Tier A（可断言）：**

> Substituting scope-local subgraph scoring for whole-graph matching, combined with
> rank-calibrated (quantile-mapped) fusion of the two scopes, improves global ranking
> quality (AUC +0.054, 95% CI [0.034, 0.073]) and carrier recovery at 5%–20% FPR
> (+9.4 to +15.2 pp, all CIs excluding zero) over the incumbent whole-graph detector,
> on 963 held-out null units and 224 carriers.

**Tier B（机制解释）：**

> Naive view addition fails (D3 max-fusion loses ranking; D2/D3 mis-classify 83–85% of
> human sentences as watermark hits). What matters is not the number of views but
> (i) aligning the scoring scope to the injection unit and (ii) calibrating the fused
> score on a null distribution. Monotone corrections of extremum statistics cannot
> change ranking; only changing the aggregation functional can.

## 产出文件

- `PARTIAL_WINDOW_SCALED.json`：2,342 个零例单元（含完整分数向量）
- `THRESHOLD_POWER_SCALED.json`：扩样后的阈值稳定性
- `QUANTILE_FISHER_SCALED.json`：D7 各变体 AUC + 曲线
- `QUANTILE_FISHER_SIGNIFICANCE_SCALED.json`：配对 bootstrap（2000 次）
- `TAIL_DECORRELATION_SCALED.json`：D8 六种聚合 × 两阈值
- 脚本：`scripts/run_null_window_audit.py`、`merge_null_window_shards.py`、
  `analyze_threshold_power.py`、`analyze_quantile_fisher.py`、
  `analyze_fisher_significance.py`、`analyze_tail_decorrelation.py`
