# WP2-v11 R1/R2 Detector Reproduction 结论

日期：2026-09-25

状态：**R1/R2 完成；R4 维持 `not_run_capacity_stop`。**

## 1. 总裁决

WP2-v11 将 v9/v10 的两个异常成功拆开：

| 系统 | R1 官方 core/direct | R2 根因分类 | 结论 |
|---|---|---|---|
| SimMark | Pass，2,000/2,000 | `instructor_prompt_pooling_compatibility` | 固定环境中的默认 prompt pooling 与发布区间不兼容；不是 histogram gamma 或前导空格导致 |
| SemStamp | Pass，1,999/1,999；固定排除 1 条 | `deterministic_split_instability_with_length_association` | 官方全量语义正常；v10 的独立 split 是 100 个固定旋转 split 中偏坏的一次，并伴随 unit-count 分层差异 |

这两个结论都只是已观察 C4 发布集上的**探索性机制诊断**。它们不能把
v9/v10 升级为确认实验，也不能恢复 exact-certificate 主线。

## 2. R1：实现等价成立

### SimMark

- 2,000/2,000 条发布身份完成；
- embedding 最大绝对误差：`9.872019290924072e-07`；
- cosine 最大绝对误差：`4.76837158203125e-07`；
- soft-count 最大绝对误差：`2.0987661412995574e-14`；
- 文档分数最大绝对误差：`1.1546319456101628e-14`；
- aggregate rows SHA256：
  `475d069e24949461d11f476e254a5e4778ed9da1b8c4253302768e5bf719525f`。

因此 v9 的异常不能归因于 direct 实现偏离官方 `calculate_embeddings`、
`calc_dist`、`distance_to_intervals` 或 `detect`。

### SemStamp

- 1,999/1,999 条合法身份完成；
- manifest index `1432` 继续按冻结规则在 detector 前排除；
- 与 1,799 个 v10 checkpoint 比较：region mismatch `0`，score 最大误差
  `0`；
- aggregate rows SHA256：
  `207bc9a7a82e65bb12e25199ef497bc8b5de7c07c588f6f151210505c296adc0`。

因此 v10 的 FPR 健康门失败不能归因于 LSH region、accept mask、hit 或
z-score 的实现偏差。

## 3. SimMark R2

### 3.1 冻结五臂结果

| arm | 使用 gamma | fit 区间 pair | null/positive 全量区间率 | AUROC | 同样本 5% FPR / TPR | split FPR / CP95 upper / TPR |
|---|---:|---:|---:|---:|---:|---:|
| S0 all-null | `0` | `0/20,813` | `0% / 0%` | `0.6673` | `100% / 100%`* | `6.75% / 9.19% / 8.9%` |
| S1 v9 split | `0` | `0/3,337` | `0% / 0%` | `0.6673` | `100% / 100%`* | `6.75% / 9.19% / 8.9%` |
| S2 exact gamma | `0` | `0/3,337` | `0% / 0%` | `0.6673` | `100% / 100%`* | `6.75% / 9.19% / 8.9%` |
| S3 no prompt pooling | `0.183698` | `614/3,337` exact | `17.48% / 95.78%` | `0.9966` | `5.4% / 98.9%` | `6.0% / 8.33% / 99.0%` |
| S4 no leading space | `0` | `0/3,337` | `0% / 0%` | `0.6665` | `100% / 100%`* | `9.25% / 11.99% / 10.4%` |

\* 官方 `evaluate_z_scores` 没有找到 5% 阈值时保留初值 `0`，而所有退化
分数均为正数，所以得到 FPR/TPR 都为 100%。这不是一个有效的 5% 工作点。
同一函数的 1% 阈值回退到 `2.33`，对应 FPR/TPR 都为 0%。

### 3.2 根因

默认 pooling 将 instruction prompt 纳入 mean pooling。固定环境中的
sentence-transformers 已明确警告 Instructor 模型应设置
`set_pooling_include_prompt(False)`。默认设置下：

- 全部 20,813 个 null pair 的 cosine 最小值仍为 `0.8415`，完全落在
  `[0.68,0.76]` 之外；
- S2 的精确 gamma 仍为 `0`，排除 histogram bin-center 估计；
- S4 仍无任何 interval pair，排除前导空格为主因；
- 只有 S3 将 null interval mass 恢复到 `17.48%`，并将 positive
  interval mass 恢复到 `95.78%`。

因此按冻结分类为
`instructor_prompt_pooling_compatibility`。S3 是机制诊断，不是事后批准
的新 detector。即使按 v9 split 评估，S3 的 FPR CP95 上界仍为 `8.33%`，
略高于旧 `8%` 健康门。

S1 复现 v9：gamma、test exceedance `27/400` 和 positive exceedance
`89/1000` 完全一致；threshold 仅有 `7.25e-13` 数值差。

## 4. SemStamp R2

### 4.1 官方 M0

官方 raw-list 的 1,000 条 clean 和 1,000 条 para 均成功评分；被 direct
合同排除的 index `1432` 在官方 raw-list 路径产生分数 `-1.0`。确认统计
仍严格维持 direct-list 的 999 分母。

| 指标 | clean | para |
|---|---:|---:|
| AUROC vs human | `0.9934` | `0.9799` |
| TPR @ 官方 1% 阈值 `2.49` | `94.79%` | `83.98%` |
| TPR @ 官方 5% 阈值 `1.74` | `97.20%` | `91.89%` |

对应 human 经验 FPR 分别为 `1.0%` 和 `4.5%`。这证明固定代码和资产上的
官方检测语义在操作上正常，但由于仓库没有发布数值 oracle，不能声称复现
了论文表格中的精确数值。BERTScore 未运行。

### 4.2 M1 与 M2

M1 逐字段精确复现 v10：

- threshold：`1.6329931618554523`；
- test FPR：`33/400 = 8.25%`；
- 单侧 CP95 upper：`10.876%`；
- clean-positive TPR：`974/999 = 97.50%`。

100 个预注册 SHA256 rotated split 给出：

- test FPR：min `2.25%`，p05 `2.75%`，median `4.75%`，
  mean `4.795%`，p95 `7.0%`，max `10.25%`；
- CP95 upper：median `6.89%`，p95 `9.47%`；
- raw FPR 超过 5%：`36/100`；
- CP95 upper 超过 8%：`26/100`；
- 两门同时失败：`26/100`，不构成多数。

M1 FPR 位于经验第 `99` 百分位并高于 M2 p95。按全部 1,000 null 的
unit-count rank decile 固定分层后，test exceedance rate 在 `8/10` 层高于
calibration、`1/10` 相等、`1/10` 更低。因此分类为
`deterministic_split_instability_with_length_association`。这里的
“association”只表示分层后方向仍主要一致，不是长度导致偏移的因果证明。

固定理论阈值对照：

| threshold | human FPR | clean TPR | para TPR |
|---:|---:|---:|---:|
| `1.645` | `5.9%` | `97.50%` | `92.19%` |
| `2.33` | `1.3%` | `95.80%` | `85.49%` |

## 5. 可复现性

- R2 runner SHA256：
  `060fe7b4e0ce124bc9660c6b71deb12762f4455f7cca67e9f36aeca1783e4017`；
- SimMark 两次完整 replay 文件逐字节一致，SHA256：
  `c6c006418f9ff2c5e1a5e1df0c9c9db17a6c92cdeb4ad717bacfbc3c3faeda7b`；
- SemStamp 两次完整 replay 文件逐字节一致，SHA256：
  `398e88d37d49bb8b1bb1d88a7602bde8d34618880ac33843d9b0c6408ff9f6bf`；
- 官方 SimMark threshold 函数已从固定源码单独抽取重放；
- SemStamp 100 个 salted split 已从 R1 行级分数独立重建；
- 结果 payload、逐臂 score SHA 和 pair count 已重算；
- 全程离线；certificate、生成、provider API 和 BERTScore 调用均为 `0`；
- 结果不含原文。

机器可读证据见 `r1_simmark.json`、`r1_semstamp.json`、
`r2_simmark.json`、`r2_semstamp.json` 和 `REPLAY_VERIFICATION.json`。

## 6. 后续边界

1. R4 保持 `not_run_capacity_stop`，不得启动 resegmentation 或 exact
   certificate。
2. 向 SimMark 上游请求论文运行时的 sentence-transformers 版本、Pooling
   配置和原始 C4 detector 输出，以确认 `include_prompt=False` 是否为作者
   实际语义。
3. 向 SemStamp 上游请求原始 C4 z-score 数组和样本顺序；当前只能证明固定
   发布代码在本环境中可运行且有区分度，不能核对论文数值。
4. 若继续确认研究，必须另立 score-blind 资产协议，独立取得每系统至少
   2,000 个全新唯一 null 和 1,000 个全新唯一 positive；不得按本次 R2
   指标选择候选域、模型或变体。
