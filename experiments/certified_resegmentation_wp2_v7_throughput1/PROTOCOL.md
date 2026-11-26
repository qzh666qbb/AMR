# Certified Resegmentation WP2-v7 SimMark Throughput Protocol

日期：2026-09-23

状态：**在任何 WP2-v7 模型访问或新吞吐计时前冻结。**

WP2-v6 因 SimMark 全量 score-blind 保守外推为
71.81268827979129 GPU-hours/system、超过 48 GPU-hours/system 而永久保持
Stop / No-Go。WP2-v7 是独立的单轮吞吐优化审计，不回写 v6，不改变其
计时口径或结论。

本轮只回答：保持 scorer、float32 feature、数据、threat set、core 和
数值容差不变时，增大 SimMark `SentenceTransformer.encode` batch size
能否使同一冻结工作量通过 48 GPU-hour 门。

## 1. 冻结输入

- WP2-v6 protocol SHA256：
  `ddab1e0f8d3714dda22ae383395ea91e14ff10ac55d59e63b0708806d533a350`；
- WP2-v5 selection SHA256：
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`；
- v6 provider runner SHA256：
  `d4715aef3516493983748ba29e0f89bf1886fdf791ad7610c4c9dfe530500a14`；
- v6 workload runner SHA256：
  `17e8f704cf5353d64daa0d12b214af7b8d3081aad2aaced32d121adf894cf12a`；
- Linux v6 core SHA256：
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`；
- SimMark model revision：
  `54e5ffb8d484de506e59443b07dc819fb15c7233`；
- v6 SimMark full-workload row SHA256：
  `04f17eb7c73f6ca9a8e379615e1062eaee37a63a3794ae39ff81b835929de6eb`；
- v6 SemStamp full-workload result SHA256：
  `4701a4b6d77f2d0c20e189853ec896d70ac205df05659ee38e576b5010119f6d`。

WP2-v7 复用不可修改的 v6 provider runner 作为测量引擎，因此 runner
继续校验 v6 base protocol。v7 protocol 是授权 envelope；所有新输出只能
写入独立的 `v7_throughput1` artifact/work 目录，不得覆盖 v6 artifact。

## 2. 不可变语义

完整继承 v6：

- 同一 12 篇 SimMark `detector_fit` null 和 selection slot；
- typed-list structural separator、native 512-token legality、
  `k in {0,1,2,3}` 和 `|B(P) \ B0| <= k`；
- Instructor model、prompt、tokenizer、preprocessing 和
  `normalize_embeddings=True`；
- 768 维 float32 embedding，禁止 FP16/BF16、量化、降维或换模型；
- exact UTF-8 SHA256 文本去重只限单篇既有语义，不新增跨文档 cache；
- sidecar、Python reference、C++ pair function 和 canonical witness；
- 两次 provider replay 的总耗时作为一次未来 feature pass 的保守收费，
  不得除以二；
- 相邻 atom-count anchor 中更慢的单位吞吐外推规则；
- 48 GPU-hours/system、80% VRAM、16 GiB RSS 和 50 GiB cache 门。

禁止减少文档、span、pair、`k`、样本角色，禁止改变阈值或用多卡并行降低
GPU-hour 口径。多卡只改变墙钟，不属于本轮优化。

## 3. 固定候选集

唯一允许变化的参数是 SimMark provider `batch_size`：

```text
baseline = 64
candidates = [128, 256, 384]
```

候选按 `64,128,256,384` 顺序运行。每个候选使用全新 Python 进程，内部执行
两次完整 provider replay。候选 OOM、非零退出、artifact 不完整或任一门
失败，只淘汰该候选；不得替换为新 batch size。

screening winner 在通过候选中按以下固定顺序确定：

1. `two_batch_provider_replays / deduplicated_input_tokens` 最小；
2. 若差值 `<=0.5%`，选择较小 batch；
3. baseline `64` 只作对照，不可成为“优化 winner”。

## 4. Probe 门

只使用冻结 `nearest_300`，即 row `699`、301 atoms、14 units。

每个候选必须保持：

- status 为 `pass` 且全部 v6 provider gates 为 true；
- feature 最大误差 `<=1e-6`；
- cosine 最大误差 `<=1e-6`；
- pair-value 最大误差 `<=2.5e-4`；
- core score 最大误差 `<=1e-8`；
- core 离散字段完全一致；
- 两次 replay feature 完全一致；
- CUDA reserved `<=80%`，RSS `<=16 GiB`，sidecar `<=50 GiB`。

同时用 `nvidia-smi dmon` 每秒记录 SM utilization、显存、功耗、温度和时钟。
运行前必须确认没有其他 compute process；telemetry 只用于诊断，不修改
数值 gate。

winner 相对同轮 baseline 的 feature-rate speedup 必须 `>=1.15x`，否则
Stop，不进入最大样本。

## 5. 最大样本与 12-profile 门

probe winner 固定后，先运行 SimMark `maximum_remaining`：
row `793`、2,326 atoms、100 units。必须通过第 4 节全部等价和资源门，且
相对 v6 batch-64 canonical profile 的 feature-rate speedup `>=1.15x`。
失败即 Stop。

最大样本通过后，只用该 winner 依冻结 slot 顺序运行其余 11 篇。不得根据
中间结果改 batch、重跑更快候选或删除慢 profile。12 篇必须全部通过 v6
provider gates，并保持 selection、raw hash、structure 和 topology 身份。

本轮新增真实模型运行总预算为 2 GPU-hours。到达预算时必须停止，不得以
已完成子集外推。

## 6. 全量外推

不重新读取 calibration/test/positive feature，不重新运行 2,000 篇模型。
聚合器只消费：

- v6 SimMark 2,000 行 score-blind topology checkpoint；
- v7 winner 的 12 个 provider artifact；
- v6 SemStamp 已封存 workload result。

SimMark 每篇继续按 v6 规则选择相邻 anchor 中更慢的 feature、sidecar 和
core rate；topology 计时和全部结构计数保持 v6 原值。12 个 provider
topology crosscheck 必须精确一致。

最终只有以下条件全部成立才裁为 **Throughput-Ready**：

- 12/12 winner provider artifact 全部通过；
- 全量结构、cache、span、pair 和身份门全部通过；
- SimMark 保守端到端 `<=48 GPU-hours/system`；
- SemStamp 封存结果仍为 22.44247509462516 GPU-hours/system 且 manifest
  校验通过。

否则统一裁为 **Stop / No-Go for WP2-v7**。

## 7. 执行边界

本轮禁止 SimMark gamma、detector document score、正式 certificate、
threshold、calibration/test/positive feature、FPR/TPR、non-vacuity、
watermark generation 和 provider/API 调用。

即使 Throughput-Ready，也只允许另立 WP3 协议；不得在本轮直接进入正式
统计实验。
