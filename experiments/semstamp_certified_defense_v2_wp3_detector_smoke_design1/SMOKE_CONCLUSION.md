# SemStamp Certified Defense v2 - WP3 Detector Smoke 结论

日期：2026-10-08  
终态：**WP3_SMOKE_GO_FOR_FULL_REPLAY_DESIGN**  
full detector replay：**只允许设计，未授权执行**

## 1. 裁决

冻结的 96-row detector smoke 已完成。两次 replay 的 regions、hits、
official/direct score、v17 reference 和公开输出逐字节一致，独立 auditor
复算通过。允许下一步另行冻结 3,000-row full detector replay 设计。

该裁决不授权执行 full replay、WP4 或 certificate。

## 2. 结果

| 项目 | 结果 |
|---|---:|
| smoke rows | `96`，每个 cohort `32` |
| replay | `2/2` complete |
| official `detect_lsh` calls | `192` |
| independent direct-score recomputation | `192/192` exact |
| v17 reference comparison | `192/192` exact |
| P0 structural comparison | `192/192` exact |
| mandatory risk rows | `42/42` retained |
| zero-byte gaps | `59/59` retained |
| exclusions / supplements | `0 / 0` |
| successful transaction model loads | `1` |
| peak VRAM | `817,988,608` bytes (`3.23%`) |
| detector runtime | `11.17` seconds |
| independent audit | `27/27` checks Pass |

两次公开 replay SHA256 均为：

```text
a4b7403bae9095be1a5235b447a57bfc722f19c6c20556c6aae0df867dc2cc7b
```

sealed checkpoint SHA256：

```text
999f919009ca1de4f8dfe059fee951edaef611c49d2564dbcaae553a61dfceda
```

## 3. 启动失败披露

首次进程因缺少 `CUBLAS_WORKSPACE_CONFIG=:4096:8`，在 replay 0 首个
embedding 完成前触发 PyTorch deterministic runtime error：

- completed rows：`0`;
- detector scores：`0`;
- checkpoint entries：`0/0`;
- model loads：`1`.

失败证据已独立封存在
`../semstamp_certified_defense_v2_wp3_detector_smoke_attempt0/`。随后在不改变
合同、runner、模型、授权或 smoke plan 的条件下，补齐 SemStamp 历史基线
统一使用的确定性环境变量，从同一空 checkpoint 重启。最终累计进程
attempt 为 `2`、累计模型加载为 `2`；成功事务自身只加载模型一次。

该失败发生在任何 score 或样本级结果产生前，因此没有形成选择性重试。
后续 full replay 设计必须将 `CUBLAS_WORKSPACE_CONFIG=:4096:8` 写入显式
pre-model hard gate，避免再次依赖启动命令约定。

## 4. 关键绑定

- authorization SHA256:
  `3f39cffa92b3a34aae0f955c260f2d8a13e0ab2a2563f258921984525bcb8e79`
- smoke result SHA256:
  `b604c5ce22be68a1fb08d0774b39f37aa19007c5d5d9b9bc998594aa696b0fe8`
- execution audit SHA256:
  `163933e86d171fe5f289441580606d7bce66cfe6867baf59553438579f9badf5`
- final result SHA256:
  `64e509330781183057c7c479dacc3ae5862a39923f18dbfa3401c53236baa637`

## 5. 下一步

下一步只能设计并冻结 3,000-row full detector replay protocol。设计至少要
绑定本 smoke 终态、确定性环境、单进程加载、checkpoint 恢复语义、完整
3,000 行分母、双 replay、v17 equality、资源上限和失败终态。设计完成并
获得再次单独授权前，不得启动 full replay。
