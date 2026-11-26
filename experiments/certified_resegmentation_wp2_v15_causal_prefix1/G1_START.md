# WP2-v15 G1 启动记录

日期：2026-09-28

状态：**运行中。**

- v13 Supervisor：STOPPED；
- v14 Supervisor：EXITED，已保持原 Stop 终态；
- v15 Supervisor：RUNNING，使用独立 program、flock、checkpoint 和日志；
- v15 从 attempt 0 开始，未读取或复制 v13/v14 sealed checkpoint；
- 启动前 28 项冻结输入 SHA 全部匹配；
- 本地和远端 G1 逻辑测试各 `32/32` 通过；
- H0 本地和远端合成终态测试各 `11/11` 通过，但 H0 尚未获准执行；
- detector score 和 certificate 调用均为 0；
- checkpoint 权限 0600，启动核查只记录 SHA 和字节数，未解析正文。

启动后的前三条公开证据：

| attempt | eligible | fallback | trials | causal-prefix |
|---:|---|---:|---:|---|
| 0 | true | 1 | 220 | `exact` |
| 1 | false (`invalid_or_short_p0`) | 0 | 5 | `exact` |
| 2 | true | 1 | 218 | `patch_explained_divergence` |

attempt 2 在 164.403 秒内有限完成，并产生预注册允许的
`patch_explained_divergence`。这验证了 causal-prefix 门能区分 patch 实际
触发导致的 output 变化与无 fallback 的异常差异。当前汇总为：

- attempts：3；
- eligible：2；
- exact：2；
- patch-explained：1；
- cumulative-shift-only：0；
- unexplained：0；
- 当前正在执行 attempt 3。

该启动记录只证明前 3 条已提交 attempt 符合 v15 合同。完整 G1 Go 仍要求
1,000 eligible、372/372 prefix 全部检查、`unexplained_divergence=0` 和
全部资源/身份门通过。不得据此提前执行 H0、B0 或 B1。

机器可读快照见 `G1_START.json`。
