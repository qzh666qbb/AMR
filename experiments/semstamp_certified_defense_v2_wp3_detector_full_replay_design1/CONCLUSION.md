# SemStamp Certified Defense v2 - WP3 Full Replay Design 结论

日期：2026-10-08  
终态：**WP3_FULL_REPLAY_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION**  
full detector replay：**未授权执行**

## 1. 裁决

v2 WP3 的 3,000-row full detector replay 设计已冻结。协议、合同、runner、
完整分母、确定性环境、checkpoint 恢复语义和资源门均已通过无模型审计。

该裁决只表示设计可进入单独的 execution authorization 审批。它不授权加载
模型、调用 GPU、计算 score、执行 full replay、启动 WP4 或生成
certificate。

## 2. 冻结范围

| 项目 | 冻结值 |
|---|---:|
| rows per replay | `3,000` |
| replay count | `2` |
| cohort | `1,000 / 1,000 / 1,000` |
| mandatory refinement-risk rows | `42/42` |
| zero-byte refined gaps | `59/59` |
| direct input bindings | `11/11` |
| inherited smoke input bindings | `46/46` |
| local model-free tests | `14/14` |
| remote model-free tests | `14/14` |
| independent design audit | `21/21` |

完整分母严格沿用 v17 顺序，不允许删样、补样、重排或按 score
短路。两次 replay 全部完成前禁止生成 threshold、FPR、TPR、分布或终态
裁决。

## 3. 关键执行门

detector import 前必须同时满足：

```text
CUBLAS_WORKSPACE_CONFIG=:4096:8
CUDA_VISIBLE_DEVICES=0
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
TOKENIZERS_PARALLELISM=false
```

runner 不会自动补齐缺失变量。任何不一致都在模型导入前裁为
`WP3_FULL_REPLAY_INVALID_OR_INCOMPLETE`。

首次执行必须有精确绑定的 `EXECUTION_AUTHORIZATION.json`。若进程中断，
原授权不能自动许可重启；每次恢复还必须有新的
`RESUME_AUTHORIZATION.json`，绑定 checkpoint SHA、已完成前缀、上一失败
或 heartbeat 证据及下一 attempt index。已完成行不得删除或重算。

## 4. 执行期 Go 门

未来若单独获准执行，Go 至少要求：

- `2 x 3,000` 全量完成；
- `6,000/6,000` official/direct score 精确相等；
- `6,000/6,000` v17 regions、hits 与 score 精确一致；
- public replay 与 sealed region replay 双重一致；
- v17 calibration、test FPR 和 positive TPR 统计逐值一致；
- terminal successful invocation 只加载一次模型；
- 峰值显存 `<80%`，成功 invocation `<=1,800s`；
- certificate、generation 与 WP4 调用均为 `0`。

## 5. 当前调用计数

本设计冻结阶段：

- authorization files：`0`;
- detector imports / model loads：`0 / 0`;
- detector score reads / computations：`0 / 0`;
- GPU calls：`0`;
- full replay executions：`0`;
- WP4 / certificate calls：`0 / 0`.

## 6. 关键绑定

- protocol SHA256:
  `c4102127400bf1b20c7aa9a9849252bc7f737e8b628e67699bb4269213fb0d91`
- contract SHA256:
  `d62eeca5efdfb5b86554bf01060509b1211a0c7e52d3662a185b28b911ef0451`
- runner SHA256:
  `0c5d53c033b3d2f0605da0e51b84d807eb471fdbe9306502776f601e37fea93c`
- independent design audit SHA256:
  `d38df9f98ef255afca45e21dd55004b06813815ee9fe4348b84e4fd7a21944b3`

## 7. 下一步

停止并等待单独的 full-replay execution authorization。授权前不得创建执行
authorization、加载模型、调用 GPU、计算 score 或启动后续 WP4。
