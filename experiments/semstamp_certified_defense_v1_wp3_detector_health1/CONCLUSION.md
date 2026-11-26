# WP3 Detector Health 结论

日期：2026-10-08  
终态：**WP3_HEALTH_STOP（renderer contract gate；模型未加载）**

## 裁决

WP3 在 P0 fixed-byte renderer gate 停止。不得启动 96-row GPU smoke、两次
3,000-row detector replay 或 WP4。

原因不是 FPR/TPR 失败，而是冻结 WP1 输入合同与当前 cohort 不完全相容：

- 完整分母：`3,000/3,000` 已检查；
- 可严格对齐：`2,958/3,000`；
- `P0_ALIGNMENT_FAILED`：`42/3,000`；
- 42 条全部属于 `end_inside_atom`，即 NLTK 原句界落在 Unicode `\S+`
  maximal atom 内部；
- cohort 分布：calibration null `17`、independent-test null `20`、
  positive `5`。

WP1 明确要求 NLTK 原 unit 的起止必须落在 atom 边界，且原划分失败时不得
删样、补样或修正文案。因此不能把 42 条排除后继续，也不能在 WP3 内改 atom
定义。

## 执行证明

- 输入、模型和官方源码 manifest：`27/27` SHA256 通过；
- fixed-byte renderer 与 runner 的模型无关测试：`13/13` 通过；
- P0 renderer rows：`3,000`；
- 独立 auditor 重新映射 sealed 正文并复现全部 `42` 个失败；
- detector import：`0`；
- detector model load：`0`；
- detector score：`0`；
- certificate call：`0`；
- generation call：`0`；
- `SMOKE_PLAN.jsonl`、`SMOKE_RESULT.json`、`ROWS_REPLAY*.jsonl` 和
  `RESULT.json` 均未创建；
- RTX 3090 未进入模型执行，核验时显存占用 `12 MiB`、利用率 `0%`。

关键证据：

| 文件 | SHA256 |
|---|---|
| `PROTOCOL.md` | `394368de4f1ec863e142d0f477c96e0053dd0ad03cd32312df8e1f2ff88a6684` |
| `CONTRACT.json` | `748bf60da9af95611c4c335e66c6c33e614efc3a4d43f12c7d581118cd007b51` |
| `P0_READINESS.json` | `e7c9d6fca7da7803913b62e8e6024865c0c3ea9dc8e3764061979a6f00c971ee` |
| `P0_RENDERER_ROWS.jsonl` | `889c1f310c896205604e971d6329d59da6a0d8f30b53ee83488a5271c5710f0c` |
| `AUDIT.json` | `d5a84316c79a1dc3a9a9a0733f9fa8f414f8f2a6b071f0a2e7804fdfd1ac1e42` |

## 解释边界

本结果不能解释为 SemStamp detector 不健康，因为没有计算任何新 score、
threshold、FPR 或 TPR。它只证明：

> 当前冻结的 `\S+` atom 定义无法无损表示全部 v17 NLTK baseline
> unitization，因此 WP3 detector-health 问题在该合同下不可执行。

若继续研究，必须另立版本回到 threat-model design，预注册一种仍保持原始
UTF-8 bytes、但把原 NLTK unit 边界纳入 atom refinement 的定义，并重新完成
WP1、WP2 与 WP3 P0。该路线不是本 WP3 的补跑，当前未获授权。
