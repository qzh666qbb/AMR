# Certified Resegmentation WP2-v8 Global-Reuse 结论

日期：2026-09-23

## 裁决

**Invalid / Stop / No-Go for WP2-v8.**

本轮不能被认定为通过冻结协议的机会审计。冻结协议要求只读取 2,000 篇
SimMark `detector_fit` null，并禁止读取 calibration、test 和 positive；
但冻结的 v3/v6 SimMark workload 实际组成是：

| role / cohort | 行数 | manifest index |
|---|---:|---:|
| null / `detector_fit` | 200 | 0--199 |
| null / `certificate_calibration` | 400 | 200--599 |
| null / `independent_test` | 400 | 600--999 |
| positive / `positive` | 1,000 | 1,000--1,999 |

审计 runner 没有实现 cohort/role fail-closed 检查，而是按 v3/v6 manifest
读取了全部 2,000 行。因此“2,000 篇 detector-fit null”这一冻结输入本身
不存在，本轮违反了数据范围合同。`audit_results.json` 的 `status=stop`
保留为原始运行结果，但不能把其中通过的 identity/count gate 解读为协议
范围合规。

按 fail-closed 规则，范围违约已经独立触发 Stop。不得修改 v8 协议或结果
补写为通过，也不得据此实现或运行 3090 cache runner。

## 探索性观测

虽然本轮不是协议合规执行，但对实际 2,000 行完整 v6 workload 的 exact
UTF-8 双哈希聚合仍给出以下只读观测：

| 指标 | 观测值 | 冻结门 | 结果 |
|---|---:|---:|---|
| 文档内去重 feature texts | 36,090,669 | 36,090,669 | 一致 |
| 全局唯一 feature texts | 35,247,291 | - | - |
| 移除的重复 occurrence | 843,378 | - | - |
| 全局唯一 token 工作量降幅 | **0.674829%** | **>=36.127991%** | Fail |
| feature speedup 上界 | 1.006602x | 约 1.565631x | Fail |
| cache 后端到端上界 | **71.380365 GPU-hours** | **<=48** | Fail |

也就是说，即使暂时忽略范围违约并把结果解释为完整 workload 的探索性
机会估计，跨文档 exact reuse 也只把 v6 的 71.812688 GPU-hours 降到
71.380365 GPU-hours，节省约 0.432323 GPU-hours。该收益远不足以支持
继续投入 3090 cache runner。

## 完整性与资源

- `rows.jsonl` 和 `records_manifest.sha256` 均为 2,000 行；
- 两次独立聚合的 canonical metrics SHA256 均为
  `8772eecaaaa126d7e80ad94c3f39edc3e4e822f7e2d27534d71d51dd0d766601`；
- repeated-identity cache 加最大 sidecar 为 4,220,921,058 bytes，
  低于 50 GiB；
- peak RSS 为 4,604,149,760 bytes，临时工作集为 7,362,632,476 bytes，
  总墙钟为 3,947.031889 秒，均通过冻结资源门；
- runner 以预期的 Stop exit code `3` 结束，远端已无活动审计进程且 GPU
  compute process 为空；
- 稳定同步产物不含原始文本；约 6.9 GiB 的临时 records/shards 只保留在
  远端 `tmp/v8_global_reuse1/`，未同步进实验目录。

## 执行边界

本轮 GPU 模型加载、模型 forward、detector document score、SimMark
gamma、正式 certificate、FPR/TPR、watermark generation 和 provider/API
调用均为 `0`。需要特别区分：虽然 calibration/test/positive 的**模型
feature**读取为 `0`，runner 确实读取了这些 cohort 的原始结构数据来构造
零模型记录，这正是本次协议范围违约。

WP2-v6 和 WP2-v7 的结果与 artifact 保持不变。当前 3090 上的 SimMark
exact-certificate 路线继续保持 Stop；不得通过删除 cohort、只处理部分
workload、放宽 48 小时门或把探索性结果重命名为预注册结果来补救。
