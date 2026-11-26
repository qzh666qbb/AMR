# Certified Resegmentation WP2-v7 SimMark 吞吐结论

日期：2026-09-23

## 裁决

**Stop / No-Go for WP2-v7.**

固定的 batch-size probe 已完成。四个候选均通过 provider 数值等价和资源
门，但筛选 winner `batch_size=128` 相对同轮 `batch_size=64` baseline
仅有 **1.002716x** feature-rate speedup，低于预冻结的 **1.15x** probe
门。因此按协议早停，不运行最大样本、其余 11 个 profile 或全量外推，
也不进入 WP3。

该结果否定的是“只增大 `SentenceTransformer.encode` batch size 即可解决
当前 RTX 3090 上 SimMark 预算超支”这一工程假设。它不是 scorer 正确性
失败、数值等价失败、显存不足或 detector 效果结论。WP2-v6 的
71.81268827979129 GPU-hours/system 和 Stop / No-Go 裁决保持不变。

## 冻结身份

- WP2-v7 protocol SHA256：
  `436a0e8fdb7aa3d161cdaa5632d747a2467b6a506a82a55650c4759b44dafcb3`；
- WP2-v7 probe runner SHA256：
  `483448f6e2114ced2c301149d98351306f19268d0f97f58b23aa199ca3a59706`；
- WP2-v6 provider runner SHA256：
  `d4715aef3516493983748ba29e0f89bf1886fdf791ad7610c4c9dfe530500a14`；
- WP2-v5 selection SHA256：
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`；
- Linux v6 core SHA256：
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`；
- probe summary SHA256：
  `16cf3006935e8c701ee119ea3e1001c74eee8cfef92518683a940fbd67d4be83`；
- telemetry summary SHA256：
  `8bafb55a6eaad48e53269f85dd36176c33444f3b6b4cd5212118fad9a915a847`；
- 26 项输入/代码/结果 manifest SHA256：
  `7d30f97aed503c2cf0736b029c341cc42da4d5b12d4b87ac123ecdd08b22a30b`。

## Probe 结果

唯一访问的冻结样本是 SimMark `nearest_300`：row `699`、301 atoms、
14 units。每个 batch 使用全新进程并执行两次完整 provider replay。

| batch | 两次 replay | 秒/token | 相对 baseline | CUDA reserved | peak RSS |
|---:|---:|---:|---:|---:|---:|
| 64 | 124.882708s | 9.459672e-5 | 1.000000x | 2,472,542,208 B | 2,125,631,488 B |
| 128 | 124.544390s | 9.434045e-5 | **1.002716x** | 3,565,158,400 B | 2,126,524,416 B |
| 256 | 125.080494s | 9.474654e-5 | 0.998419x | 5,752,487,936 B | 2,126,168,064 B |
| 384 | 125.906946s | 9.537256e-5 | 0.991865x | 7,925,137,408 B | 2,126,684,160 B |

四个 artifact 的 status 均为 `pass`，全部 provider gates 为 true。跨四个
候选的最大误差为：

- feature：`4.4330954551696777e-7 <= 1e-6`；
- cosine：`2.980232238769531e-7 <= 1e-6`；
- pair value：`2.8168453582104566e-10 <= 2.5e-4`；
- core score：`1.2251009858082313e-27 <= 1e-8`。

core 离散字段和两次 provider replay 均一致。最大 CUDA reserved
为 GPU 总显存的约 31.33%，远低于 80% 门；最大 RSS 也低于 16 GiB。
四候选总墙钟为 766.456564 秒，即 0.212905 GPU-hours，低于本轮 2
GPU-hours 上限。runner 以预期的 exit code `3` 表示 probe Stop。

## GPU 遥测

`nvidia-smi dmon` 以 1 秒间隔覆盖每个独立候选。以下均只统计
`SM > 0` 的样本；高负载功耗均值只统计 `SM >= 90%` 的样本。

| batch | 活跃样本 | SM mean / max | SM>=90 样本 | 高负载功耗 mean / max |
|---:|---:|---:|---:|---:|
| 64 | 145 | 86.07% / 100% | 122 | 344.57 W / 349 W |
| 128 | 147 | 86.67% / 100% | 110 | 346.69 W / 350 W |
| 256 | 148 | 86.36% / 100% | 112 | 344.67 W / 349 W |
| 384 | 147 | 86.80% / 100% | 112 | 334.29 W / 349 W |

baseline 已有持续高 SM 和接近功耗上限的区间。更大 batch 主要增加显存，
没有提高 token throughput，因此当前瓶颈不是 batch 64 下的 GPU
underfill。完整解析值及四个源 telemetry SHA 见
`telemetry_summary.json`。

## 预算解释

WP2-v6 SimMark 外推中，feature-only 为 65.91201945105865 GPU-hours，
冻结的其他阶段约为 5.900669 GPU-hours。若仅缩放 feature 阶段，要把
端到端上界压到 48 GPU-hours，至少需要约 **1.565631x** feature
speedup。本轮观测的 1.002716x 与该需求相差过大，也未达到较宽松的
1.15x probe 门，故没有依据消耗最大样本和 12-profile 预算。

## 执行边界

本轮只运行四次冻结 `detector_fit` null probe。最大样本运行数、12-profile
阶段运行数、全量 workload 重跑数和 WP3 模型访问数均为 `0`。detector
document score、SimMark gamma、calibration/test/positive feature、
正式 certificate、threshold、FPR/TPR、watermark generation 和
provider/API 调用均为 `0`。

远端 sweep 结束后无活动 compute process，GPU utilization 为 0%。本轮未
修改任何 v6 artifact，也不得事后增加新 batch、重跑更快候选或跳过 probe
门继续。当前 SimMark exact-certificate 路线在既定 RTX 3090 与冻结实现
下到此停止；任何架构级优化或硬件迁移都必须作为新的、独立预注册项目。
