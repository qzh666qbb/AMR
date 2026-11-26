# KARW x SWAN 融合可行性审计

> **2026-10-20 证据更正：下文保留为旧探索记录，原综合 No-Go 不再作为选题裁决。**
>
> 1. P5 的 `doc_key()` 去掉了 `calibration/test` 前缀，把不同集合的相同序号误配为同一文档。回读两组原始输入，1000 对 1000 的 `window_sha256`、`normalized_source_sha256`、`source_text_sha256`、`url_sha256`、`locator`、完整 `allocation_id` 交集均为 **0**。609 个序号碰撞中，相同原文哈希数为 **0**。因此“配对 609 篇”“攻击仅 0.11σ”“非配对膨胀是抽样假象”均撤回；391/391 也不是据来源哈希构造的无泄漏子集。
> 2. P3 观测按每个变体的边数分桶，置换时却把整篇文档的所有变体都分到另一文档首个变体的桶。置换前后统计量不一致，`p=0.8421` 不能用来排除搜索尺寸效应；即使检验有效，不显著也不等于证明无效应。
> 3. P4 定义了 `Z()`，实际给融合函数传入原始特征。另有正例用于估方向后又在同一正例上评价、丢掉中心化与 hop 惩罚、固定已选路径而未重跑完整搜索等问题。22% 与 80.7% 不构成公平融合比较，也不能证明现役统计量最优。
> 4. P1 用不同 N 文档之间的方差与平均文档内方差做启发式比值；DP 选后数据并不满足该等相关模型的已验证假设。`rho_hat≈0` 不是独立性证明。`S=U/√N` 本身是统计量定义，不要求独立；完整流程的经验 Null 校准可包含搜索与相关性。
> 5. P2 的随机拆分观察可保留为探索，但包含校准误差和测试计数误差；正态参数仍需估计，不能称“解析阈值零估计误差”。
>
> 本次更正基于脚本静态核对与输入哈希回读，没有重跑模型或修改历史 RESULT.json。旧数字仅为旧实现输出，不能支持方法有效、无效或投稿就绪的主张。

> 只读 SWAN 冻结行级数据；零 GPU、零新生成。用于判定「融合冲刺 Information Fusion 特刊」是否可行。
> 机制依据：KARW 的相关修正 `n_eff=n(1-rho)/(1+rho)` + Bonferroni 多重校正 + 解析 Z 阈值。

## 结论速览

1. **单元独立性（P1）**：rho_hat = **-0.0193**，Var(U)/(N·s²) 在各 N 上为 [0.7024, 1.0923] 且不随 N 增长。**SWAN 文档内单元近似独立，`√N` 归一化本来就正确；KARW 的 rho 修正在此处没有靶子。**
2. **阈值估计（P2）**：split-half held-out FPR（名义 1%）——经验分位中位 1.2%、上尾 2.4%、极值 3.6%；解析正态中位 1.0%、上尾 2.0%、极值 2.6%。**解析阈值更稳，但幅度温和。**
3. **搜索空间多重性（P3）**：置换检验 p = **0.8421**。**FPR 随 lattice 尺寸的非平稳不成立**，此前 0%~5.8% 的散布是多重比较假象。
4. **多视图融合（P4）**：现役统计量 baseline 检出 80.7%@FPR1.96%，而朴素三视图融合最高仅 22.0%。**融合不能提升检出率；现役统计量已接近最优。**
5. **攻击效应（P5，配对 609 篇）**：零分布均值抬升 0.0184（≈0.11σ，t=1.89），标准差变化 0.25%。FPR 1.15% → 1.38%。非配对口径下 stress FPR 达 2.51%，**但那是文档构成差异的抽样假象**。

## 判定

**No-Go（面向 Information Fusion 特刊）**：五个方向全部为负或仅温和改善，没有一个能支撑 IF(17.4) 级别的正面主张。核心原因是不存在可修的「大病灶」——统计量已接近最优、单元独立、FPR 大致标称、攻击效应很小。

## 明细

### P1 单元独立性

```json
{
 "pooled_within_doc_unit_var": 0.02738,
 "pooled_within_doc_unit_sd": 0.1655,
 "by_N": [
  {
   "N": 2,
   "count": 77,
   "var_U": 0.0392,
   "ratio": 0.7158,
   "expected_if_indep": 1.0,
   "n_minus_1": 1
  },
  {
   "N": 3,
   "count": 189,
   "var_U": 0.07558,
   "ratio": 0.92,
   "expected_if_indep": 1.0,
   "n_minus_1": 2
  },
  {
   "N": 4,
   "count": 193,
   "var_U": 0.1027,
   "ratio": 0.9376,
   "expected_if_indep": 1.0,
   "n_minus_1": 3
  },
  {
   "N": 5,
   "count": 188,
   "var_U": 0.12793,
   "ratio": 0.9344,
   "expected_if_indep": 1.0,
   "n_minus_1": 4
  },
  {
   "N": 6,
   "count": 147,
   "var_U": 0.15298,
   "ratio": 0.9311,
   "expected_if_indep": 1.0,
   "n_minus_1": 5
  },
  {
   "N": 7,
   "count": 77,
   "var_U": 0.16603,
   "ratio": 0.8662,
   "expected_if_indep": 1.0,
   "n_minus_1": 6
  },
  {
   "N": 8,
   "count": 52,
   "var_U": 0.2393,
   "ratio": 1.0923,
   "expected_if_indep": 1.0,
   "n_minus_1": 7
  },
  {
   "N": 9,
   "count": 34,
   "var_U": 0.20243,
   "ratio": 0.8214,
   "expected_if_indep": 1.0,
   "n_minus_1": 8
  },
  {
   "N": 10,
   "count": 22,
   "var_U": 0.19234,
   "ratio": 0.7024,
   "expected_if_indep": 1.0,
   "n_minus_1": 9
  }
 ],
 "ratio_flat_check": {
  "min": 0.7024,
  "max": 1.0923
 },
 "rho_hat": -0.0193,
 "verdict": "单元近似独立 (rho~0)，KARW 的 n_eff 相关修正在此处无靶子"
}
```
### P2 阈值规则

```json
{
 "n_fit": 500,
 "trials": 400,
 "empirical_q99": {
  "median": 1.2,
  "p05": 0.2,
  "p95": 2.4,
  "max": 3.6
 },
 "normal_analytic": {
  "median": 1.0,
  "p05": 0.4,
  "p95": 2.0,
  "max": 2.6
 },
 "note": "解析阈值用全部样本估 2 个参数；经验分位仅由尾部约 10 个点决定，故方差更大。"
}
```
### P3 搜索空间多重性

```json
{
 "threshold": 0.1127,
 "observed_spread": 2.81,
 "permutation_p": 0.8421,
 "coarse_strata": {
  "edges<=12": {
   "n": 1774,
   "fpr": 1.69
  },
  "13-21": {
   "n": 1672,
   "fpr": 1.85
  },
  ">21": {
   "n": 1554,
   "fpr": 1.93
  }
 },
 "verdict": "搜索尺寸效应不显著，此前 0%~5.8% 的散布是多重比较假象"
}
```
### P4 多视图融合

```json
{
 "null_corr_matrix": [
  [
   1.0,
   0.832,
   0.631
  ],
  [
   0.832,
   1.0,
   0.65
  ],
  [
   0.631,
   0.65,
   1.0
  ]
 ],
 "signal_direction_pos_mean_z": [
  1.113,
  1.702,
  1.013
 ],
 "rules": {
  "fixed_025_05_025": {
   "fpr": 2.2,
   "tpr_stress": 10.0,
   "tpr_baseline": 0.0
  },
  "equal_weight": {
   "fpr": 2.64,
   "tpr_stress": 10.0,
   "tpr_baseline": 0.0
  },
  "lda_direction": {
   "fpr": 2.44,
   "tpr_stress": 10.0,
   "tpr_baseline": 0.0
  },
  "corr_aware_lda": {
   "fpr": 2.6,
   "tpr_stress": 22.0,
   "tpr_baseline": 6.7
  },
  "single_relation": {
   "fpr": 2.16,
   "tpr_stress": 10.7,
   "tpr_baseline": 0.0
  },
  "max_or": {
   "fpr": 1.16,
   "tpr_stress": 6.7,
   "tpr_baseline": 0.0
  },
  "incumbent_S_recorded": {
   "fpr": 1.96,
   "tpr_stress": 80.7,
   "tpr_baseline": 83.3
  }
 },
 "note": "三视图统计量为 Σview/√N；不含 hop 惩罚与偏移，故弱于现役 utility。",
 "verdict": "朴素三视图融合弱于现役统计量，融合不能提升检出率"
}
```
### P5 攻击效应

```json
{
 "paired_docs": 609,
 "clean": {
  "mean": -0.2676,
  "sd": 0.1673,
  "fpr": 1.15
 },
 "stress": {
  "mean": -0.2492,
  "sd": 0.1677,
  "fpr": 1.38
 },
 "per_variant": {
  "semicolon_all": {
   "mean": -0.249,
   "sd": 0.1684,
   "delta": 0.0186
  },
  "semicolon_pairs": {
   "mean": -0.2489,
   "sd": 0.1688,
   "delta": 0.0187
  },
  "comma_all": {
   "mean": -0.2508,
   "sd": 0.169,
   "delta": 0.0168
  },
  "newline_all": {
   "mean": -0.247,
   "sd": 0.1691,
   "delta": 0.0206
  },
  "space_all": {
   "mean": -0.2501,
   "sd": 0.1631,
   "delta": 0.0175
  }
 },
 "sd_change_pct": 0.25,
 "paired_delta_mean": 0.0184,
 "paired_delta_se": 0.00974,
 "paired_t": 1.89,
 "paired_frac_positive": 52.9,
 "unpaired_control": {
  "fit_clean_docs": 391,
  "test_stress_docs": 391,
  "clean_fpr": 1.02,
  "stress_fpr": 2.51,
  "warning": "非配对下 stress FPR 显著更高，但主要由两组文档构成不同导致，非攻击效应。"
 },
 "verdict": "攻击只带来约 +0.11σ 的零分布均值抬升，标准差基本不变；非配对的 2.5x 膨胀是抽样假象"
}
```
