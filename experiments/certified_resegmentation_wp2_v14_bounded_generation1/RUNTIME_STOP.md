# WP2-v14 G1 Runtime Stop

日期：2026-09-28

裁决：**Stop 并封存；不运行 H0、B0 或 B1。**

## 1. 终态

v14 按冻结合同从 attempt 0 使用独立 checkpoint 重跑，在 attempt 2 提交后
检测到首个 v13 committed-prefix 不一致并自动停止：

| 项 | 值 |
|---|---:|
| attempts | 3 |
| eligible | 2 |
| failures | 1 |
| prefix checked | 3 / 372 |
| strict prefix matches | 2 / 3 |
| bounded fallback acceptances | 2 |
| detector / certificate calls | 0 / 0 |

Supervisor 终态为 `EXITED`，GPU 已释放。不得恢复该 checkpoint、跳过
attempt 2 或把这 2 条 eligible 并入后继实验。

## 2. 首个差异

attempt 2 的 bounded sampler 在一个 segment 到达冻结的 100-trial cap，
执行 1 次 fallback acceptance。该 attempt 共执行 218 trials、接受 10 个
segments，最大 segment trial count 为 100。其公开前缀比较为：

- expected row SHA256:
  `7f66a93f2afc4c3820c8cf59d22914412f904adb9966d8c53e46d5b8462ae03c`
- actual row SHA256:
  `c9b06f856a27c08a031e3058874c4ef2d3ef251c55ce0fb78aa4d936f73c38f4`

这否定了 v14 的假设：“修复官方 fallback 控制流后，v13 已提交的 372 条
输出仍会逐条相同”。v14 的 Stop 是合同预期行为，不是基础设施故障。

## 3. 封存身份

| 文件 | SHA256 |
|---|---|
| `heartbeat.json` | `d3daf9939e1c07c993207f4254b16a2488f35bf8dcfb0f091164af0e7292dd69` |
| `G1_RESULT.json` | `12f19815fd72c8b2a2b402d4e65928419f621739a7241d1b200fd55ccbd19a4c` |
| `POSITIVE_IDENTITIES.jsonl` | `d482a4ebd0169a726ac91769e489c31f67cabb65855f568d1509df82c7f6f8b4` |
| sealed checkpoint | `320edbd49cd80b84c3181d5adebbb06ce2fab4c5c68ec325515f933b2b935961` |

sealed checkpoint 为 15,176 bytes、权限 `0600`。本 Stop 证据只记录其
metadata，没有解析或复制正文。

## 4. 后继约束

若建立独立 v15，必须保留相同 source、seed、模型、资格门和 100-trial
bounded sampler，并从 attempt 0 使用新 checkpoint 重跑。前缀门须区分：

1. 未触发 fallback 的 attempt 必须与 v13 的 attempt-local 语义严格一致；
2. 只有实际触发 fallback 的 attempt 才允许记录为 patch-explained
   divergence；
3. 前序已解释差异造成的累计 eligible count 偏移只作诊断，不得误报为当前
   attempt 的生成差异；
4. 任一无 fallback 的语义差异立即 Stop。

该后继约束需在运行前写入新协议、实现、测试和 readiness。不得修改 v14
协议或重解释其 Stop。
