# SWAN 弹性检测 v3：P1b 开发验证

裁决：**Go**。本裁决仅限开发门，不是正式 FPR/TPR 证据。

| 指标 | 结果 |
|---|---:|
| baseline 检出 | 25/30 (83.3%) |
| 五变体全部条件存活 | 20/25 (80.0%) |
| calibration abstain | 0/1000 (0.0%) |
| development abstain | 0/210 (0.0%) |
| 无效候选边 | 7 |
| 选中无效边 | 0 |

无效原因计数：`{"graph_invalid": 2, "roundtrip_invalid": 2, "selected_beam_error": 5}`。

引入 Hop Penalty：2-hop/3-hop 及以上均惩罚 0.18，非法候选边在 DP 前排除；断路样本记 abstain 并保留在全分母。
P1b Go 只授权准备新来源 P2。
