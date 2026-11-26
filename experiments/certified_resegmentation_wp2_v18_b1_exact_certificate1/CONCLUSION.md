# WP2-v18 B1 SemStamp 结论

日期：2026-10-01

终态：**P0 Stop。正式 B1 exact certificate 未启动。**

## 1. 裁决

v17 B0 Go 只授权冻结独立 B1 协议。v18 随后按冻结协议完成全部 3,000 条
score-blind workload/readiness，但同时触发三项 Stop 门：

| 门 | 冻结阈值 | 观测 | 结果 |
|---|---:|---:|---|
| 单篇 pruned pairs | `<=50,000,000` | `78,642,945` | Stop |
| 单篇 all-allowed pairs | `<=50,000,000` | `83,540,900` | Stop |
| 两次 replay 保守预算 | `<=72 GPU-hours` | `86.6501 GPU-hours` | Stop |

其余正式资源门全部通过：3,000/3,000 identity 与 renderer 精确，最大
pruned/all-allowed spans 均为 769,113，最大 sidecar 为 7,659,273 bytes，
启动时可用磁盘约 10.63 GiB。

因此终态为 `b1_readiness_stop`。自动 gate 检测到 Stop 后保持正式
`wp2-v18-b1` 为 `STOPPED`，没有通过提高门、删除样本、缩小 threat set
或改分母补救。

## 2. 超限样本

唯一超过 50M 正式 pair 门的是固定 calibration null：

| 字段 | 值 |
|---|---|
| `plan_index` | 800 |
| `cohort_index` | 800 |
| `raw_text_sha256` | `bcd44daf7325ffafccb45f6cb6d3d5dcc91012724800d65980054a175d588d68` |
| atoms / units | 5,554 / 174 |
| radius | 3 |
| pruned spans | 769,113 |
| pruned pairs | 78,642,945 |
| all-allowed pairs | 83,540,900 |

另有 79 篇超过历史 v5 的 5M external-pair 诊断线，其中 calibration null
39 篇、independent-test null 40 篇、positive 0 篇。5M 不是本轮正式 Stop
门；正式 Stop 来自 50M factorized 门和 72h 预算。

## 3. 独立审计

`audit_certified_resegmentation_wp2_v18_p0_stop.py` 不加载 runner 或模型，
从冻结 plan、3,000-row workload、3,000-row timing 和历史 provider
profiles 独立复算：

- cohort、spans、pairs、token、sidecar 汇总精确一致；
- 保守预算精确复算为 86.65007070459825 GPU-hours；
- 三个失败门与 `P0_READINESS.json` 完全一致；
- protocol、contract、runner、Linux core 和父输入 SHA 完全一致；
- 自动 gate 的 Stop 与 heartbeat 终态一致；
- detector/model/region/score/threshold/generation 调用均为 0；
- 不存在 `B1_RESULT.json`、B1 replay rows 或 sealed replay 目录；
- 公开产物不含原文。

独立审计终态为 `pass/stop`。

## 4. 允许与不允许的结论

允许：

- v18 固定 cohort 的完整 `k=0..3` exact workload 超过已验证实现和预算门；
- 自动 score-blind gate 正确阻止了未经授权的 GPU certificate；
- v17 B0 detector health 的 Go 结论保持不变。

不允许：

- 不能把 P0 Stop 解释为 SemStamp 在重划分下不鲁棒；
- 没有新的 certificate threshold、FPR、TPR、witness 或 certified rate；
- 不能删除 calibration index 800 后继续，也不能只报告成功子集；
- 不能事后把 k=3 改成辅助半径或把 50M/72h 门调高后仍称为 v18。

## 5. 后续边界

v18 到此封存，不自动启动后续实验。若继续 exact 路线，必须另立新版本，
在不读取新 certificate score 的条件下先完成算法/资源升级，并重新冻结：

1. 能覆盖至少 83,540,900 all-allowed pairs 的已验证 exact core；
2. 完整双 replay 的新资源预算与运行窗口；
3. 保持同一 3,000 条 identity、完整 threat set 和失败披露；
4. 新协议不能把 v18 的 Stop 从历史记录中删除。

另一条合法路线是另立 cheap-bound-only 研究问题，但它只能给出充分认证，
不能替代本轮未执行的 exact B1。
