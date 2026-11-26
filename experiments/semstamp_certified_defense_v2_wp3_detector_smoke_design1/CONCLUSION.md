# SemStamp Certified Defense v2 - WP3 Smoke Design 结论

日期：2026-10-08  
终态：**WP3_SMOKE_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION**  
detector smoke：**未授权执行**

## 1. 裁决

v2 WP3 的 96-row detector smoke 协议、输入合同、fail-closed runner、
单元测试和独立设计 auditor 已冻结。设计审计通过，允许在后续获得单独、
精确绑定的 `EXECUTION_AUTHORIZATION.json` 后执行 smoke。

本裁决本身不授权导入 detector、加载模型、调用 GPU、计算 region/hit/score
或执行 smoke，也不授权 3,000-row full replay、WP4 或 certificate。

## 2. 冻结范围

| 项目 | 结果 |
|---|---:|
| input manifest | `46/46` 远端 bytes/SHA/mode exact |
| smoke rows | `96`，每个 cohort `32` |
| mandatory risk rows | `42/42` retained |
| zero-byte gaps | `59/59` covered |
| 本地单元测试 | `10/10` Pass |
| 远端单元测试 | `10/10` Pass |
| Python compile | 本地/远端各 `3/3` Pass |
| independent design audit | `19/19` checks Pass |

Runner 只暴露 `smoke` phase，不含 full-replay entrypoint。授权校验发生在
detector import 之前；`torch`、`transformers` 和 detector equivalence
模块均不在顶层导入。

## 3. 关键绑定

- protocol SHA256:
  `49cc738c67bc41f28e05095a983a966c52150e5c3c7a77d9706e49601f33d627`
- contract SHA256:
  `d6af481ae2c27a2015c2c46296e839264c04be0c30a7d9f00c920780b411b203`
- input manifest SHA256:
  `326f36d14e8dcb7c12ce019a2aa3668d67b30ad3f5a9284bbf4e4451fde69697`
- runner SHA256:
  `d6f90f713c676b7daa9f04dc6fad1f55e44dabfe4fb9618f78c7bc600b16edda`
- independent audit SHA256:
  `fec4a47280187566bbd90a3bf4af38d103d0e3b2165a604b496732463adcf466`
- design result SHA256:
  `646c5fd0e6115014acd597dd98b43904e98bcba71521641e2f57de4b664ce027`

## 4. 零执行证明

本阶段记录：

- `authorization_files_created=0`;
- `detector_imports=0`;
- `detector_model_loads=0`;
- `detector_score_reads=0`;
- `detector_scores_computed=0`;
- `gpu_calls=0`;
- `certificate_calls=0`;
- `generation_calls=0`;
- `smoke_executed=false`.

目录中不存在 authorization、smoke rows、checkpoint、heartbeat、
`SMOKE_RESULT.json` 或 `LAST_FAILURE.json`。

## 5. 下一步

当前必须停止在设计边界。若后续单独批准 smoke execution，授权文件必须精确
绑定本协议、合同、runner 与 96-row smoke plan，且仍保持
`full_replay_authorized=false`、`wp4_authorized=false` 和
`certificate_authorized=false`。在该授权出现前，runner 将 fail closed。
