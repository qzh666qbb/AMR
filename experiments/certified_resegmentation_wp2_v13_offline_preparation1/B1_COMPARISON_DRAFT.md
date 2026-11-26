# B1 比较设计草案

日期：2026-09-27。状态：score-blind 准备；**尚未冻结、不得执行**。

前置依赖：G1 Go → H0 Go → 独立 B0 Go → 新 B1 协议与 readiness。
本文固定解释框架，不修改 v12/v13 的既有主门，不自动授权新推理。

## 1. 研究问题与主次顺序

主问题仍是：固定文本与单位数，在完整合法重划分集合中精确求得的最坏
分数，能否形成有非平凡检出率的已校准统计量。

另单列两个辅助问题：

1. 在 B0 固定阈值 $\tau_0$ 下，原检测器有多少样本可以被严格认证？
2. 已有计数给出的廉价下界 $L_k$ 能认证多少，exact DP 又多认证多少？

不能依据辅助结果替换原主门，也不能把重新校准的检出率写成固定阈值下的
原检测器鲁棒率。精确定义与反例见 `THEORY.md`。

## 2. 固定比较矩阵

所有行均使用同一批 identity、相同顺序、同一 native-token threat set、
同一 renderer 和相同固定单位数；分母均为完整 1,000 positive 或
1,000 independent-test null。阈值仅来自固定 1,000 calibration null。

| 分析 | 统计量与阈值 | 解释 | 角色 |
|---|---|---|---|
| B0 原检测器 | $D(P_0)>\tau_0$ | 无重划分时的基线工作点 | 已有前置门 |
| B1 重新校准 exact | $C_k(P_0)>\tau_k$ | 校准后的最坏分数统计量检出率 | 保留主分析 |
| 固定阈值 exact | $C_k(P_0)>\tau_0$ | 原检测器在 $\tau_0$ 下的严格鲁棒率 | 辅助 |
| 固定阈值廉价界 | $L_k(P_0)>\tau_0$ | 同一原检测器工作点的充分认证率 | 辅助 |
| 同 $\tau_k$ 廉价界 | $L_k(P_0)>\tau_k$ | 对照 exact 的搜索收益，阈值仍来自 exact calibration | 辅助 |

按 $k=0,1,2,3$ 报告，不另立廉价界自己的 $\tau^{L}_k$ 来混淆比较。
每个半径中，廉价认证集合必须包含于同阈值的 exact 认证集合：

$$
\{L_k>\tau\}\subseteq\{C_k>\tau\}.
$$

比较 exact 和廉价界时，阈值与分母必须相同。廉价界没有通过只表示
无法认证；exact 的 witness 才能证明在给定球内存在低于或等于阈值的划分。

## 3. 主门、显著性与校准边界

沿用 v12 §7：$k=1$ 主 certified rate 的 raw rate `>=0.20` 且
单侧 CP95 lower `>0.10`。这里的“主 certified rate”按继承的重新校准
统计量解释；正式 B1 必须把该定义、阈值来源和 FPR 门完整写入协议。

不得直接把 v10 的 CP97.5 门搬入 B0，也不得在本草案中把固定阈值分析
替换为新的通过标准。B1 的 test-null FPR 置信水平与联合判定细节须在
第一次新 certificate score 前明确冻结；不从 CP95 健康门推导出不存在的
多半径联合保证。

- 每个 $\tau_k$ 按 calibration 的第 951 顺序统计量取值，判定严格
  `score > threshold`，ties 留在 null 侧。
- 在 detector 与统计量事先固定、calibration 与新 null 可交换的假设下，
  split-conformal 的边际 FPR 上界为 `50/1001`。它不是每个固定 calibration
  集条件下都成立的 FPR 硬上界。
- $k=1$ 为预指定主半径；$k=0,2,3$ 与辅助比较完整报告。若要声称多半径、
  多系统的联合覆盖，须事先分配 error budget 或采用明确的多重校正。
- 同一批样本计算多个半径时，统计量相关。不能把四个 CP95 区间说成
  “整体 95% 置信”。
- B0 通过后才运行 B1 的门控使用了同批 test/positive 数据；因此不能宣称
  原边际保证自动变成“条件于 B0 通过”的覆盖率。公开整个顺序实验的
  通过/失败路径，不用成功样本集的选择性报告替代完整记录。
- 辅助 exact/廉价比较只报告完整 paired 计数和差值，不新增事后显著性门。

## 4. 必需输出

### 逐 identity

`cohort, cohort_index, raw_text_sha256, tape_sha256, original_units_sha256,
unit_count, edge_count, original_hits, original_score`；每个半径记录：

`radius, exact_min_hits, exact_score, cheap_min_hits, cheap_score,
threat_set_size, reachable_pair_count, witness_boundaries, witness_score,
feature_cache_sha256, certificate_sha256, runtime_seconds, peak_vram_bytes`。

witness 不含原文；在远端保存可复算材料，公开 identity、边界及其 SHA。
计时与资源字段不参与逐字节算法输出 replay 比较，须另存日志；identity、
feature、score、witness 的确定性输出必须一致。

### 每半径、每比较行

`threshold_kind, threshold, order_rank, calibration_ties, calibration_exceedances,
test_exceedances, test_total, test_rate, test_cp_confidence, test_cp_upper,
positive_exceedances, positive_total, positive_rate, positive_cp_confidence,
positive_cp_lower`。

另存同阈值 paired 四格：`both_certify, exact_only, cheap_only, neither`。
`cheap_only` 必须为零；否则先判实现/假设错误，不能作为研究结果。

### 工程证据

- $k=0$ 与 B0 原计数/分数完全一致，$\tau_{k=0}=\tau_0$；
- exact 最坏 witness 合法，重算分数等于最小值；
- $L_k\le C_k\le D(P_0)$，两条分数序列分别随 $k$ 不增；
- 重新校准后的判定序列不强制单调，因为 $\tau_k$ 也变化；
- 单篇 reachable pair 硬门 `5M`，精确搜索全部合法重划分；
- 使用原生 tokenizer/context 合法性，不新增 5--35 atoms 筛选；
- 继续要求 FP32、不量化、显存低于 80%；两次 replay 与冻结 SHA 核验；
- 失败/资源不足不通过缩小 threat set、丢样本或改分母补救。

## 5. 失败解释预案

| 观察 | 允许的结论与下一步 |
|---|---|
| B0 Stop | 当前 detector/资产未过健康门；不运行 B1 |
| exact $k=1$ 主门 Stop | 在冻结合同下未取得非平凡主结果；封存 |
| 重新校准率高，固定 $\tau_0$ 率低 | 新统计量可检出，但原工作点鲁棒性弱 |
| exact 与廉价界几乎相同 | DP 的认证增益有限，如实报告算力成本；不补跑寻找优势 |
| exact 明显优于廉价界 | 存在计数界未利用的结构收益，报告同阈值 paired 差值 |
| renderer 无法满足逐字恢复 | 5k 界不能接入；先记录理论适用性缺口，不更改已运行数据 |
| witness/单调性/replay 不一致 | 工程正确性未通过，不发布鲁棒性结论 |
| SemStamp 通过但 SimMark 未通过 | 单系统证据；不声称双系统合同完成 |
