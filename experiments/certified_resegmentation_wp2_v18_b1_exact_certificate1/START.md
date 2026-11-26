# WP2-v18 B1 启动记录

日期：2026-10-01

状态：**B1-P0 readiness 运行中；正式 certificate 尚未启动。**

## 冻结范围

- v17 的 calibration null、independent-test null、positive 各 1,000 条；
- `k=0..3`、固定单位数、native MPNet 512-token 合法性；
- v6 factorized exact core，正式门为单篇 2M spans / 50M pairs；
- 两次完整 replay，保守预算不超过 72 GPU-hours；
- `k=1` 是唯一主半径，固定 B0 threshold 和 5k bound 只作辅助分析。

协议 SHA 为
`0da27bc53e06e76ba5f1d25aefe3bf787893c0fa4421113dddb1a995892ab82d`，
合同 SHA 为
`117ea262c253299f2762f167a2ebfcfe4145efb76fb3eee48b54f5f0b6de2481`。

## 启动验证

- 本地回归测试：`12/12`；
- 远端回归测试：`12/12`；
- Linux core SHA：
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`；
- 单篇 score-blind smoke：860 atoms、34 units，`k=3` 为
  75,681 spans / 3,747,649 pairs，26.16 秒；
- smoke 后 GPU 为 12 MiB、0%，证明 P0 未加载 detector。

## 自动门控

三个独立 Supervisor program 已注册：

1. `wp2-v18-b1-readiness`：执行 3,000-row model-free workload；
2. `wp2-v18-b1-gate`：等待 P0 终态并运行独立 readiness auditor；
3. `wp2-v18-b1`：只有 `P0_READINESS=go` 且 `P0_AUDIT=pass` 才启动。

2026-09-30T17:54:53Z 快照为 readiness `315/3000`、gate `RUNNING`、
formal certificate `STOPPED`。后续状态以 `B1_HEARTBEAT.json`、
`B1_GATE_RESULT.json` 和 Supervisor 为准。
