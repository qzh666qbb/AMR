# SemStamp Certified Defense v2 - WP3 P0 结论

日期：2026-10-08  
终态：**WP3_P0_GO_FOR_SMOKE_DESIGN**  
detector smoke：**未授权执行**

## 1. 裁决

v2 refined renderer 已在冻结 v17 的 3,000 条 cohort 上通过 model-free
readiness gate。允许下一步另行冻结 96-row detector smoke 协议，但本裁决
不授权导入 detector、加载模型、调用 GPU、计算 score、执行 smoke、运行
3,000-row detector replay、生成 certificate 或启动 WP4。

## 2. P0 结果

| 项目 | 结果 |
|---|---:|
| input manifest | `38/38` Pass |
| 本地/远端单元测试 | `18/18`, `18/18` Pass |
| renderer rows | `3,000/3,000` Pass |
| raw identities | `3,000/3,000` unique |
| raw-byte reconstruction | `3,000/3,000` exact |
| v2 WP1 structural reference | `3,000/3,000` exact |
| v1 legacy failures | `42/42` retained and repaired |
| refined zero-byte gaps | `59/59` authorized by $B_0$ |
| renderer replay | `2/2` byte-identical |
| smoke-plan replay | `2/2` byte-identical |
| independent audit | `22/22` checks Pass |

两次 renderer row SHA256 均为：

```text
8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474
```

两次 smoke plan 及最终冻结计划 SHA256 均为：

```text
f4354914023a62927931e1423fa4db119cc202b6c002e765b3a79a1bd80509bf
```

## 3. Score-blind smoke plan

冻结计划共 96 行，每个 cohort 32 行：

- 先纳入全部 42 条 `refinement_count > 0` 或
  `zero_byte_gap_count > 0` 的 mandatory risk rows；
- calibration/test/positive mandatory 分布为 `17/20/5`；
- 其余 54 行按冻结 structural midpoint quantiles 选择；
- 计划覆盖全部 59 个 zero-byte gaps；
- 选择过程未读取 region、hit、score、threshold 或 detection outcome。

## 4. 独立审计

auditor 未导入 v2 WP3 runner 或 refined renderer。它从 sealed bytes
重新物化 3,000 条输入，使用冻结 WP1 独立 raw-byte 实现重新计算：

- 全部 parent WP1 rows；
- 全部 P0 rows；
- 全部 legacy alignment failures；
- 完整 96-row smoke plan。

独立审计 SHA256：

```text
af21e2c408bbb5936c1c646b84ac8ddc2dafba8cb53f3f47ac592755e0041d78
```

最终 readiness SHA256：

```text
eb4da58d35be349a53aa4580884d23e6ecbb9d534a34c4f19d09769378b7a8f9
```

## 5. 零调用证明

两个 replay、finalize 和独立审计均记录：

- `detector_imports=0`；
- `detector_model_loads=0`；
- `detector_score_reads=0`；
- `detector_scores_computed=0`；
- `gpu_calls=0`；
- `certificate_calls=0`；
- `generation_calls=0`；
- `smoke_executed=false`。

v17 detector-health result 与 audit 只按冻结 SHA 作不透明身份校验，P0
未解释其中的历史 score 字段。

## 6. 下一步

唯一获准动作是另立并冻结 96-row detector smoke protocol。该协议至少要
冻结模型加载边界、official/direct 对照、v17 reference equality、失败门、
资源上限和双 replay 语义。协议获得单独批准前不得执行 smoke。
