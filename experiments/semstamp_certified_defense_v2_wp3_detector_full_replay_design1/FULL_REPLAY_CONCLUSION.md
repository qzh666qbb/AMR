# SemStamp Certified Defense v2 - WP3 Full Replay 结论

日期：2026-10-08  
终态：**WP3_FULL_REPLAY_GO_FOR_WP4_DESIGN**  
WP4：**只允许设计，未授权执行**

## 1. 裁决

冻结的 `2 x 3,000` full detector replay 已完成。完整分母、official/direct
score、v17 detector reference、v2 P0 structure、双 replay 和统计口径均
严格一致，独立无模型 auditor 复算通过。

因此 v2 refined-atom renderer 的 detector-health 门为 Go，允许下一步另行
冻结 WP4 score-blind resource preflight 设计。该裁决不授权执行 WP4 或
任何 certificate。

## 2. 结果

| 项目 | 结果 |
|---|---:|
| rows per replay | `3,000` |
| replay | `2/2` complete |
| cohort | `1,000 / 1,000 / 1,000` |
| official/direct score | `6,000/6,000` exact |
| v17 reference | `6,000/6,000` exact |
| P0 structure | `3,000/3,000` exact |
| refinement-risk rows | `42/42` retained |
| zero-byte gaps | `59/59` retained |
| exclusions / supplements | `0 / 0` |
| process attempts / resumes | `1 / 0` |
| model loads | `1` |
| independent audit | `29/29` checks Pass |
| detector runtime | `593.52s` |
| peak VRAM | `3,050,013,696` bytes (`12.06%`) |

两次公开 replay SHA256 均为：

```text
50b37b7f716accc4728f5b9ca7f0d7377cb9b578c5c07d78b4eb776d6f20b21e
```

sealed checkpoint SHA256：

```text
0b455ec7ec4aec1acd7797a00ace1e3bcea1f647224b2319b4a4cfd349e8e80d
```

## 3. Detector Health

独立 auditor 从 sealed regions 重算全部 6,000 个 region hash、hit hash 和
direct score，并独立重算统计：

| 指标 | 结果 |
|---|---:|
| calibration threshold | `1.6666666666666667` |
| calibration strict exceedances | `44/1000` |
| independent test FPR | `47/1000 = 4.7%` |
| test one-sided CP95 upper | `5.95%` |
| positive TPR | `954/1000 = 95.4%` |
| positive one-sided CP95 lower | `94.16%` |

全部数值与冻结 v17 detector-health 证据逐值一致。

## 4. 执行边界

本次执行使用精确绑定的 authorization：

```text
9f4a76d655d7ae11af2249fe7908e423b9639e311f1ac6b0a5806caa91cd7b3b
```

执行前显式校验 `CUBLAS_WORKSPACE_CONFIG=:4096:8`、单 GPU 和离线环境。
全程只有一个进程 attempt、一次模型加载，没有中断或 resume。终态无
heartbeat、无 failure，checkpoint 与公开输出均为 mode `0600`。

certificate、generation、WP4 调用均为 `0`。

## 5. 关键绑定

- full replay result SHA256:
  `5892ab27bd9bde618ee44612a0e047ac258a51c02f06f4311c26442822dba0ab`
- independent execution audit SHA256:
  `1ced8396070eabdac75f40ebac1d34d5a38229e7bf93f44a916e23eeb1dc91a2`

## 6. 下一步

下一步只能设计并冻结 WP4 score-blind resource preflight。设计完成并获得
再次单独授权前，不得执行 WP4、加载新的 detector workload、运行 exact
certificate 或启动 WP5。
