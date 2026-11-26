# WP2-v10 SemStamp Conditional Exact-Certificate Protocol

日期：2026-09-25

状态：**在首次 WP2-v10 SemStamp P0 score 前冻结。**

本协议是 WP2-v9 得到 SimMark detector-baseline failure 后新建的独立
SemStamp 协议。它不修改或回写 WP2-v6/v7/v8/v9 的结论，也不以 SemStamp
单系统结果宣称原双系统合同通过。

## 1. 目标与执行顺序

本轮只运行冻结的 SemStamp C4 LSH 检测器，分为不可颠倒的两个阶段：

1. **P0 detector health gate**：先计算冻结 calibration、independent test
   和 clean positive 的原划分分数，完成阈值、FPR 和 baseline TPR 审计；
2. **conditional exact certificate**：只有 P0 健康门全部通过，runner
   才自动计算同一批文档的 `k=0,1,2,3` exact certificate。

P0 失败时必须以成功终态写出 Stop 结果，不进入 span 枚举、全量 provider
或 certificate。不得根据 P0 分数修改模型、mask、阈值、样本、资格或门限。

## 2. 冻结输入

继承的 typed-list、native-token 和 factorized scorer 合同：

- WP2-v3 protocol SHA256：
  `377f205d3e053cdbed046b1c07721a57732dc6cb5122f60ec11d225586d0f253`；
- WP2-v6 protocol SHA256：
  `ddab1e0f8d3714dda22ae383395ea91e14ff10ac55d59e63b0708806d533a350`；
- SemStamp identity manifest：
  `experiments/certified_resegmentation_wp2_v3_readiness1/system/semstamp_v3_readiness_rows.jsonl`，
  SHA256
  `fbda89650be020c396df2d4995b4c372069b612890086dc265d0edfe3e1f1218`；
- SemStamp workload manifest：
  `experiments/certified_resegmentation_wp2_v6_feature1/semstamp_workload_rows.jsonl`，
  SHA256
  `783916556e80d8900b5e64c922c5c33e6c39c9d8c1c2f35d54ef81750d38f23e`；
- v6 C++ source SHA256：
  `d77d23c0e44a343c154e93d9897ee3e40c1a05194d9200108ff7e619f52e1360`。

冻结 SemStamp 身份：

- code revision：
  `97db73d11fd80f376a02b0a604d500627622f7e6`；
- data revision：
  `bd6e948de2a6fc30f7670dfad347c2b79e252687`；
- model：
  `AbeHou/SemStamp-c4-sbert@a77dce8530e100ac1101981e4be390546c1cb282`；
- `pytorch_model.bin` SHA256：
  `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee`；
- official source SHA256：
  `sbert_lsh_model.py=5e8735e0bd2b8530035b1a9b7951c5f1b002ab875bb706066be5b5925896963a`，
  `sampling_lsh_utils.py=5fe536616f8d4845cd7d19eddc622b055380dd9364499ce03d4e0b6a5dde2a65`，
  `detection_utils.py=2ab984bc838cb36db5213398dcd162ddc6625500d9d52eb2cff813f74bb2d9cd`。

## 3. 冻结样本

manifest 顺序和用途固定为：

| Manifest indices | Cohort | 总数 | eligible | 用途 |
|---|---:|---:|---:|---|
| 0--199 | `detector_fit` null | 200 | 200 | 未消费 holdout |
| 200--599 | `certificate_calibration` null | 400 | 400 | 阈值 |
| 600--999 | `independent_test` null | 400 | 400 | FPR |
| 1000--1999 | clean `positive` | 1000 | 999 | TPR/non-vacuity |

唯一排除项是 manifest index `1432`、source row `432`。其原始 list 含
atomless unit，在任何 detector score 前已由冻结 v3 manifest 判为
`invalid_p0`；本轮不得 trim、修复、补样或重新分配。正式 P0 和 certificate
集合均为其余 1,799 篇。

所有身份必须逐项匹配 raw SHA256、structural tape SHA256、atom count、
unit count、cohort、role 和 workload topology。任何差异立即失败。

## 4. 官方 SemStamp 统计量

参数固定为 `lsh_dim=3`、`lambda=0.25`。每个 unit 由冻结 SBERT 和
`RandomBinaryProjections(rand_seed=1234)` 映射到 region `r in {0,...,7}`。

对前一 region `r`，官方 mask 使用：

```text
cuda_generator.manual_seed(15485863 * r)
torch.randperm(8, device="cuda", generator=cuda_generator)[:2]
```

64 项有向 relation table 的冻结 SHA256 为：

`4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1`

相邻 region 命中 mask 记 `1`，否则记 `0`。若原划分有 `m=unit_count-1`
条相邻边，raw score `G` 是命中数，官方文档分数为：

$$
D=\frac{G-0.25m}{\sqrt{m\cdot0.25\cdot0.75}}.
$$

所有 eligible 文档必须有 `m>=1`。region 必须为 `[0,7]` 整数；relation、
batch replay、P0 raw sum 和 z-score 均须精确重放。

## 5. P0 detector health gate

P0 阶段只编码每篇文档的原始 units，不枚举候选 span。只用 400 篇
calibration null 按 `alpha=0.05` 做 split-conformal calibration：

$$
r_0=\left\lceil(400+1)(1-0.05)\right\rceil,\qquad
\tau_0=D_{0,(r_0)}.
$$

检测严格使用 `D_0 > tau_0`。随后冻结并同时检查：

1. 400 篇 independent test null 的单侧 95% Clopper--Pearson FPR 上界
   `<=0.08`；
2. 999 篇 clean positive 的 baseline TPR point estimate `>=0.80`。

任一门失败即 `semstamp_p0_stop`，全量 certificate model feature reads
必须为 `0`。P0 test 和 positive 不得反向修改 threshold。

## 6. Conditional exact certificate

仅在第 5 节通过后，对同一 1,799 篇计算半径 `k=0,1,2,3`。固定单位数，
threat set 和 typed-list structural separator 完整继承 WP2-v3/v6：

$$
\mathcal A_k(x,P_0)=
\{P:B(P)\subseteq G,\ |B(P)|=|B_0|,
|B(P)\setminus B_0|\le k\}.
$$

候选 unit 必须至少含一个 atom，并满足冻结 MPNet tokenizer 的原生
512-token 上限。禁止恢复 5--35 atom 人工长度门，禁止随机采样、近似搜索、
FP16 或量化。

每篇按以下顺序执行：

1. 对各 distinct effective radius 获取 exact sparse query topology；
2. 对最大半径查询集批量计算每个合法 span 的 `uint8` region；
3. 对非法 span 显式写入 `allowed=0`，不得删除 threat-set 成员；
4. 使用冻结 64 项 relation table 构造 mode-5 sidecar；
5. 运行 v6 C++ exact DP，得到最小 hit sum、canonical witness、完整 move
   histogram 和 instrumentation；
6. 独立复算 P0 与最坏 witness，误差必须为 `0`；
7. 用第 4 节固定公式把最小 hit sum转换为 `C_k`。

workload 中只有 manifest `482` 存在 native-token pruning：其 69,728 个
查询 span 中 69,626 个合法。runner 必须复现其冻结 actual topology 和
2,540,306 个 actual pairs；不得按 all-allowed topology 近似。

全量 workload 的冻结上界为 961,430 spans、43,190,061 pairs、约
18.5862 GPU-hours；保持 48 GPU-hours/system 预算门。运行中断可恢复，
但不得以超时为由缩小 threat set。

## 7. 最终统计门

每个 `k` 独立使用 400 篇 calibration certificate score 按第 5 节同一
规则校准 `tau_k`，检测严格使用 `C_k > tau_k`。

最终主门：

1. `k=1` independent-test FPR 的单侧 97.5% Clopper--Pearson 上界
   `<=0.08`；
2. clean baseline `k=0` TPR `>=0.80`；
3. `k=1` certified-positive point estimate `>=0.20`；
4. `k=1` certified-positive 单侧 95% Clopper--Pearson 下界 `>0.10`。

同时报告 `k=0,2,3` 的单侧 95% 区间、全部 rate、`C0-Ck`、
raw-positive conditional retention 和 threat-set size。P0 阶段与 full
certificate 的 `k=0` 分数、阈值和计数必须逐项完全一致。

全部主门通过才记为 `semstamp_stage_pass`；否则记为
`semstamp_certificate_stop`。即使单系统通过，也只表示 SemStamp stage
通过，不恢复 SimMark，不宣称双系统 WP2/WP3 通过。

## 8. 恢复、完整性与失败规则

- 只允许 NVIDIA CUDA Linux 环境，`nltk==3.8.1`；
- 模型、tokenizer、代码、数据、协议、manifest 和 core 均做 SHA/revision
  校验，offline 加载；
- model 每进程只加载一次；
- P0 与 certificate 均逐篇 temp-file、`fsync`、atomic rename；
- checkpoint 重启时必须完整验证身份、参数、分数和 protocol SHA；
- 每 30 秒更新 heartbeat；每篇前后清理 scratch；
- Supervisor 使用 `flock`、异常重启、进程组终止和 120 秒 stop grace；
- 最终 `RESULTS.sha256` 覆盖协议、runner、输入、core 和全部结果。

任何 hash、CUDA、cohort、relation、token legality、topology、region、
monotonicity、witness replay、checkpoint 或统计分母错误均 fail closed。
基础设施中断可按原 checkpoint 重试；确定性失败不得通过改代码参数、数据、
模型、batch size、阈值、容差或门限静默修复。
