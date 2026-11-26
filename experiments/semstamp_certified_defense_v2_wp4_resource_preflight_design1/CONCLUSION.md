# SemStamp Certified Defense v2 - WP4 Resource Preflight 设计结论

日期：2026-10-08  
终态：**WP4_RESOURCE_PREFLIGHT_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION**  
WP4 execution：**未授权**

## 1. 裁决

v2 WP4 score-blind resource preflight 设计已冻结。该设计绑定 WP3 full
replay Go、完整 3,000 行分母、refined-atom variable-`N` topology、旧
factorized core 资源上限和两次 replay 的 RTX 3090 投影。

本裁决只表示可以等待单独的 WP4 execution authorization。当前没有运行
3,000-row topology preflight，也没有授权 SBERT、detector score、
certificate 或 WP5。

## 2. 冻结范围

| 项目 | 冻结值 |
|---|---:|
| denominator | `3,000` |
| cohort | `1,000 / 1,000 / 1,000` |
| radii | `0,1,2,3` |
| projected future replays | `2` |
| refinement-risk rows | `42/42` |
| zero-byte gaps | `59/59` |
| provider profiles | `12` |
| input bindings | `22/22` |
| local model-free tests | `18/18` |
| remote model-free tests | `18/18` |
| remote real-core smoke | `1/1` |
| independent design audit | `24/24` |

## 3. 硬资源门

- 单篇 all-allowed / pruned spans：`<=2,000,000`;
- 单篇 all-allowed / pruned pairs：`<=50,000,000`;
- 最大 projected sidecar：`<=50 GiB`;
- projected peak scratch：`<=15 GiB`;
- 运行前可用磁盘：projected scratch 加 `5 GiB` reserve；
- 两次 replay 保守投影：`<=72 GPU-hours`;
- 硬件：单张 `NVIDIA GeForce RTX 3090`；
- driver：`595.80`；
- `CUDA_VISIBLE_DEVICES=0`。

旧 50M pair 门没有上调。若执行时越过该门，终态必须是
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`。只有另立新 core 并
完成 correctness 与 maximum-scale validation 后，才允许讨论更高上限。

## 4. Score-Blind 边界

未来获准执行时只允许：

1. 重建并校验 frozen refined topology；
2. 使用冻结 MPNet tokenizer 计算 candidate span 的 native token count；
3. 调用 v6 core 的 synthetic topology 路径统计 spans、pairs 和 states；
4. 使用冻结 provider profiles 计算资源投影。

禁止读取或加载 `pytorch_model.bin`，禁止计算 SBERT embedding、region、
hit、detector score、threshold、certificate 或 generation。runner 在上述
任何延迟导入前先校验独立 authorization；中断后恢复还需要绑定精确前缀的
单独 resume authorization。

## 5. 历史 Stop 保留

v18 仍保持 `b1_readiness_stop`：

- max pruned pairs：`78,642,945`;
- max all-allowed pairs：`83,540,900`;
- projected two-replay budget：`86.6501 GPU-hours`。

WP4 是 refined-atom v2 的新设计，不是 v18 补跑，也不会把 v18 改写为成功。

## 6. 当前调用计数

- execution / resume authorization files：`0 / 0`;
- WP4 preflight executions：`0`;
- tokenizer loads：`0`;
- SBERT weight reads / model loads：`0 / 0`;
- CUDA initializations：`0`;
- region / hit / detector score computations：`0 / 0 / 0`;
- certificate / generation / WP5 calls：`0 / 0 / 0`;
- 只读 hardware inventory query：`1`。

## 7. 关键绑定

- protocol SHA256:
  `3334b8d5567db674f0350d37b8b1d345e27466d26e2dea4df44d4a7e2105f904`
- contract SHA256:
  `44dbb2cef52d1b9cc33b9f34d7d6f20098d20ec8d5324ce4824be6de213fbfb3`
- runner SHA256:
  `37c183640f84c8a9a9e803414b527201e836f6ce6bb39ee72c4e3f3fbd5ce606`
- independent design audit SHA256:
  `7d6c82871848e1fdd21e1c040ad141cb8a1fe35bc3c19e8e5a88d212c8f141bf`

## 8. 下一步

停止并等待单独的 WP4 resource preflight execution authorization。授权前
不得创建 execution authorization、加载 tokenizer 或执行 3,000-row
topology preflight；SBERT、detector score、certificate 和 WP5 继续禁止。
