# WP2-v9 SimMark Exploratory Long-Run 结论

日期：2026-09-24

## 裁决

**Stop / No-Go for the SimMark stage.**

冻结的 200 篇 detector-fit、400 篇 calibration null、400 篇 independent
test null 和 1,000 篇 clean positive 已全部完成，没有补样、替换样本或
事后调参。主统计门全部失败，且最先需要解释的是官方冻结复现下的
SimMark clean-positive baseline 已失效：

- `k=0` clean-positive 检出率为 `89/1000 = 0.089`，远低于冻结门
  `0.80`；
- `k=1` certified-positive rate 为 `97/1000 = 0.097`，低于冻结门
  `0.20`；
- `k=1` 单侧 95% Clopper--Pearson 下界为
  `0.08200153994762971`，低于冻结门 `0.10`；
- `k=1` independent-test FPR 为 `37/400 = 0.0925`，单侧 97.5%
  Clopper--Pearson 上界为 `0.12524331309665748`，高于冻结门 `0.08`。

因此本轮不能把 positive rate 的下降归因于 word-preserving
resegmentation：在攻击前，冻结检测器已经无法可靠识别其发布的 clean
positive 资产。WP2-v9 不构成 SimMark 鲁棒性、攻击成功率或防御有效性证据。

WP2-v6、WP2-v7 和 WP2-v8 的 Stop / No-Go 结论保持不变。WP2-v9 仅运行
SimMark，不能把本轮结果回写为双系统 WP2 通过。

## 冻结执行与完整性

- protocol SHA256：
  `221a57b207507571d434ac242530a70e5cfdd51ed047adb708f711e335bf81af`；
- gamma artifact SHA256：
  `30193a829b1f0ed24bbde2ff386d11d0f79a470e8c2ae6614182aa50bb84d436`；
- final summary SHA256：
  `c8e74d75d2a5bdc7526399ea949c7764188699962a70a864c8549671c474e4b4`；
- `RESULTS.sha256` 文件 SHA256：
  `767de30c4819e2166064481fc6725a72dc1e671f70c43c618485d0b4a3835aaa`；
- 远端 `sha256sum --quiet -c RESULTS.sha256` 返回成功；
- 完成计数：fit `200/200`，certificate `1800/1800`；
- 运行区间：
  `2026-09-23T06:01:28.160071+00:00` 至
  `2026-09-24T11:12:49.408865+00:00`，约 29 小时 11 分；
- 最终状态：`simmark_stage_stop`。

每篇 fit 和 certificate 均使用原子 checkpoint；正式证书覆盖全部冻结合法
重分句，未使用随机采样、FP16、量化或近似搜索。

## Gamma 与校准

200 篇 fit 文档共产生 3,337 个官方 P0 相邻 cosine。距离范围为
`[0.8494622707366943, 1.0000001192092896]`，官方 1,000-bin estimator
在 `[0.68, 0.76]` 中没有质量，因此冻结得到 `gamma=0.0`。协议按官方
公式中的 `+1e-12` 分母继续执行，没有以 sentinel 或事后参数替换。

四个半径各使用独立的 400 篇 calibration null 做 split-conformal
校准，严格超阈值数均为 `19/400`。阈值为：

| radius | threshold |
|---:|---:|
| 0 | `1.5825713024930445e-6` |
| 1 | `2.4595873425614786e-8` |
| 2 | `5.508274610133133e-9` |
| 3 | `2.178128446219667e-9` |

## 结果

| radius | test FPR | positive rate | positive CP lower |
|---:|---:|---:|---:|
| 0 | `27/400 = 0.0675` | `89/1000 = 0.089` | `0.0746023` |
| 1 | `37/400 = 0.0925` | `97/1000 = 0.097` | `0.0820015` |
| 2 | `36/400 = 0.0900` | `64/1000 = 0.064` | `0.0517375` |
| 3 | `36/400 = 0.0900` | `34/1000 = 0.034` | `0.0251112` |

`k=1` 的 positive point estimate 略高于 `k=0`，是因为每个半径独立校准
了不同阈值；它不表示最坏情况原始分数上升。逐篇证书仍满足最小化关系，
`C_0-C_k` 非负。

## 后续边界

不在 WP2-v9 内修复 gamma、阈值、模型、数据或 positive 资产，也不追加
SimMark 样本。后续若继续，应另立新协议，先对另一个冻结官方系统执行
detector 健康门；只有 baseline TPR、独立 null FPR 和 primary `k=1`
non-vacuity 门通过，才允许进入其全量 exact certificate。任何单系统结果
都不能替代原双系统合同。
