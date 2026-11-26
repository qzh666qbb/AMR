# WP2-v14 G1 启动记录

日期：2026-09-28

状态：**运行中。**

- v13 Supervisor：STOPPED；
- v14 Supervisor：RUNNING，独立 program、flock、checkpoint 和日志；
- v14 从 attempt 0 开始，没有读取或复制 v13 sealed checkpoint；
- 启动后 22 项冻结输入 SHA 全部匹配；
- 首 2 条 committed prefix 全部匹配；
- attempt 0：eligible，output identity 与 v13 相同，`total_trials=220`，
  `fallback_acceptances=1`，172.137 秒完成；
- attempt 1：`invalid_or_short_p0`，output identity 与 v13 相同，
  `total_trials=5`，4.168 秒完成；
- heartbeat：2 attempts、1 eligible、1 failure，当前 attempt 2；
- detector score 和 certificate 调用均为 0；
- checkpoint 权限 0600，未在启动核查中解析正文。

attempt 0 已在真实模型上走过修复分支并有限完成，同时保持最终 output
identity 不变。这证明 bounded fallback 在至少一个真实前缀样本上生效；
完整正确性仍取决于 372/372 前缀门和最终 1,000 条 G1 终态。

机器可读启动快照见 `G1_START.json`，SHA256：
`fe5c3f9d879ea1ca41de05ef2711ddd3f0fe0fc9bccd87b1ea0fc4fe72b47d1c`。
