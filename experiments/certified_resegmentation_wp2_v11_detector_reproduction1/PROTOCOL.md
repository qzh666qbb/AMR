# WP2-v11 Detector Reproduction Diagnostic Protocol

日期：2026-09-25

状态：**在任何 WP2-v11 detector score 前冻结。**

## 1. 研究问题与证据等级

本协议只研究两个已观察异常：

1. 为什么冻结的 SimMark C4 cosine 发布链路在 WP2-v9 中得到
   `gamma=0` 和 `89/1000` clean-positive baseline；
2. 为什么冻结的 SemStamp C4 LSH 在 WP2-v10 中保持
   `974/999` clean-positive baseline，却在独立 null 上得到
   `33/400` false positives，未通过预注册 CP 健康门。

WP2-v11 是**诊断性、探索性复现审计**，不是新的确认实验。v9/v10 的
2,000 个 text identity/system 已全部观察；R0 又证明没有官方候选满足
`1,000 calibration null + 1,000 test null + 1,000 positive` 的全新容量。
因此：

- R1/R2 可以复用旧 C4 发布资产定位机制；
- 所有 TPR、FPR、AUROC、阈值和效应量必须标为 exploratory；
- R4 全新确认保持 Stop；
- 无论 R1/R2 结果如何，本协议都不得启动重分句或 exact certificate。

## 2. R0 冻结输入

R0 机器审计：

`R0_ASSET_AUDIT.json`

SHA256：

`d3b87d868cc47a771e4bfae80c9cdfc704d9e5087b7c4fab13b132edcdd65713`

R0 裁决为 `partial_go_diagnostic_only`。以下身份固定：

| 项 | SemStamp | SimMark |
|---|---|---|
| code revision | `97db73d11fd80f376a02b0a604d500627622f7e6` | `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a` |
| data revision | `bd6e948de2a6fc30f7670dfad347c2b79e252687` | `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a` |
| model revision | `a77dce8530e100ac1101981e4be390546c1cb282` | `54e5ffb8d484de506e59443b07dc819fb15c7233` |
| null | `original-c4-texts` | `human/c4` |
| positive | `semstamp-pegasus-bigram=False` | `watermarked/c4/c4-cosine` |
| method | LSH, `sp_dim=3`, `lambda=0.25` | cosine, `[0.68,0.76]`, `K=250` |
| environment | official requirements, NLTK 3.8.1 | official requirements, NLTK 3.9.1 |

模型和源码权重 SHA 继承 R0 JSON 与 v9/v10 preflight，必须再次 fail-closed
验证。运行时设置 `HF_HUB_OFFLINE=1` 和 `TRANSFORMERS_OFFLINE=1`。

## 3. 固定样本用途

沿用 v3 identity manifest，不改变任何行的 cohort：

| cohort | null/positive | 数量 | 用途 |
|---|---|---:|---|
| `detector_fit` | null | 200 | v9 SimMark gamma 对照 |
| `certificate_calibration` | null | 400 | v9/v10 threshold 对照 |
| `independent_test` | null | 400 | v9/v10 FPR 对照 |
| `positive` | positive | 1,000 | clean baseline 诊断 |

SemStamp manifest index `1432` 仍是唯一 `invalid_p0`，不得修复或补位。官方
raw-list 路径可单独记录其是否产生输出，但 direct-list 聚合必须维持
`999` 分母。

不得读取 BookSum、TIFU 或其他未观察候选的 detector score。它们保留给
后续另行冻结的资产协议，不参与本轮选型。

## 4. R1：官方 core 与 direct 路径全量等价

R1 先于任何诊断变体执行。对每个系统只加载一次模型，对全部发布 C4
identity 计算原划分 `k=0` trace。

### 4.1 SemStamp

官方路径直接提取固定 revision 的：

- `SBERTLSHModel.get_hash`；
- `get_mask_from_seed`；
- `detect_lsh`。

逐文档核对：

1. P0 units；
2. 每个 unit 的 region；
3. 每条边的 CUDA accept mask；
4. hit 序列和 hit sum；
5. 最终 z-score。

direct 路径继续使用 typed `list[str]` structural-separator 合同。units、
region、mask、hit 和分数必须逐项精确相同。

### 4.2 SimMark

官方路径直接提取固定 revision 的：

- `calculate_embeddings`；
- `calc_dist`；
- `distance_to_intervals`；
- `detect`。

固定 `prompt="Represent the sentence for cosine similarity:"`、
`fix_space=True`、normalized embedding、`K=250` 和 `[0.68,0.76]`。

R1 使用同一显式 `gamma=0.5` 只做函数等价，避免把待诊断的 gamma
估计混入实现比较。逐文档核对 preprocessing、每边 cosine、soft count 和
最终 z-score，最大绝对误差均须 `<=1e-6`。

### 4.3 R1 门

- identity、环境或源码 SHA 不匹配：Stop；
- 任一逐项等价门失败：Stop，不进入 R2；
- 两次独立 replay 的选样、trace 聚合和结果 SHA 必须一致；
- R1 不计算或解释 TPR/FPR。

既有 WP2 execution1 的 60 篇/system 结果仅作 smoke 证据；v11 必须覆盖
全部合法发布身份。

## 5. R2-S：SimMark 冻结诊断矩阵

所有变体必须执行并全部报告，不得在看到中间结果后新增、删除或择优。除
指定因素外，其余模型、数据、sentence units、cosine、soft-count 和阈值
代码保持相同。

| ID | 唯一变化 | 目的 |
|---|---|---|
| `S0_OFFICIAL_ALL_NULL` | 官方代码用全部 1,000 human pair 拟合 1,000-bin gamma，并在同一 human 上找官方 1%/5% 阈值 | 原样复现 README detector 语义 |
| `S1_V9_SPLIT` | 200 fit 拟合同一 histogram gamma，400 calibration 做 split-conformal，400 test | 精确重放 v9 P0 合同 |
| `S2_EXACT_GAMMA` | 相对 S1，只把 gamma 改为 pair distance 落入闭区间的精确比例 | 隔离 histogram bin-center 估计 |
| `S3_INCLUDE_PROMPT_FALSE` | 相对 S1，只执行模型警告建议的 `set_pooling_include_prompt(False)` | 隔离 Instructor pooling 兼容性 |
| `S4_NO_LEADING_SPACE` | 相对 S1，只设置 `fix_space=False` | 隔离非首句 ASCII-space 预处理 |

`S2--S4` 都不是官方修复候选，只是 one-factor-at-a-time 诊断。不得把其中
表现最好的变体升级为正式 detector。

每个变体固定报告：

- null/positive 的 sentence 数和 pair 数；
- cosine 的 min、max、p01、p05、p25、p50、p75、p95、p99；
- `[0.68,0.76]` 内 pair 数与比例；
- histogram gamma、精确 gamma 及差值；
- non-finite document score 数；
- 官方同样本阈值下的 exploratory TPR/FPR/AUROC；
- v9 split 下的 threshold、test FPR、clean-positive TPR 和 CP bounds；
- 相对 S1 的逐文档 score 差值分布。

### 5.1 SimMark 根因分类

按以下预先固定顺序裁决：

1. R1 不等价：`implementation_mismatch`；
2. S0 仍出现 gamma 退化且 clean/null 不可分：
   `released_pipeline_incompatibility_at_pinned_environment`；
3. 只有 S2 消除退化：
   `histogram_gamma_estimator`；
4. 只有 S3 使 distance mass 回到目标区间并恢复 clean/null 分离：
   `instructor_prompt_pooling_compatibility`；
5. 只有 S4 产生该现象：`leading_space_preprocessing`；
6. 多因素同时变化或均不能解释：`unresolved_or_interacting_causes`。

“恢复分离”只用于机制归类，不构成确认通过。

## 6. R2-M：SemStamp 冻结诊断矩阵

SemStamp region/hit/z-score 只计算一次；后续只对固定 1,000 个 null score
做统计重排。

| ID | 统计合同 | 目的 |
|---|---|---|
| `M0_OFFICIAL_ALL_NULL` | 官方脚本语义：全部 human 与 clean/para positive，报告 ROC/经验阈值统计 | 区分官方复现与外部健康门 |
| `M1_V10_SPLIT` | 固定 400 calibration、400 test、200 unused，严格 `score > tau` | 精确重放 v10 |
| `M2_ROTATED_SPLITS` | 100 个预注册 SHA256 salt，各取 400 calibration、400 test、200 unused | 测量单次 deterministic split 波动 |
| `M3_FIXED_Z` | 固定理论阈值 `1.645` 和 `2.33`，不做数据拟合 | 对照经验/共形阈值 |

第 `j` 个 rotated split 的排序键固定为：

```text
SHA256("WP2-v11-semstamp-split-" || decimal(j) || raw_text_sha256)
```

其中 `j=0,...,99`。每个 split 使用与 v10 相同的
`ceil((400+1)*0.95)` 顺序统计量和严格大于规则。不得挑选 split 作为主
结果。

固定报告：

- 官方 clean、para、human score 分布和 AUROC；
- M1 的 threshold、calibration exceedance、test exceedance、FPR 和
  单侧 95% CP 上界；
- M2 的 100 个 threshold、test FPR、CP upper 全表，以及 min、p05、
  median、p95、max；
- M1 在 M2 分布中的经验 percentile；
- 按 null 的 unit-count decile 报告 exceedance，不删除任何长度层；
- 两次统计 replay SHA 一致。

### 6.1 SemStamp 根因分类

1. R1 不等价：`implementation_mismatch`；
2. 官方 M0 正常而 M1 仅失败于新增 CP 门，且 M1 位于 M2 的
   5%--95% 区间：`external_generalization_gate_not_official_reproduction_failure`；
3. M1 高于 M2 p95，且固定长度层存在同向差异：
   `deterministic_split_instability_with_length_association`；
4. M2 多数 split 的 FPR/CP 门均失败：
   `persistent_null_calibration_mismatch`；
5. 其余情况：`unresolved_or_mixed_statistical_cause`。

## 7. R3 结论与 R4 阻断

R3 只按第 5.1 和 6.1 节分类，不进行新试验搜索。每个系统必须分别写：

- 代码等价是否成立；
- 官方命令语义是否复现；
- v9/v10 扩展合同为何失败；
- 哪些结论是证据支持、哪些仍未知；
- 是否需要向上游请求环境/模型/原始输出。

R4 在本协议内固定为 `not_run_capacity_stop`。要恢复确认阶段，必须另立
score-blind 资产协议并在读分前满足：

1. 每系统至少 2,000 个全新唯一 null 和 1,000 个全新唯一 positive；
2. positive 与 null 无 raw-text overlap；
3. 数据来源、生成器、模型 revision、环境和选择规则全部冻结；
4. 候选不基于 R2 指标选择；
5. 重新定义并做功效分析后才可冻结统计门。

不得把 BookSum/TIFU 拼接、旧 C4 重抽样或 R2 胜出变体当作默认补救。

## 8. 禁止事项与完整性

- 不运行任何 resegmentation、span provider 或 certificate；
- 不修改 v9/v10 结果或阈值；
- 不用同一 null 同时报“独立确认”；
- 不按结果选择模型版本、sentence splitter、参数或数据域；
- 不联网下载新模型；
- 不向结果文件写入原文；
- checkpoint 和 summary 必须原子写入；
- 最终 manifest 覆盖协议、runner、R0、输入 identity 和所有结果。

任何 SHA、revision、环境、row identity、分母、strict-threshold 或 replay
错误均 fail closed。
