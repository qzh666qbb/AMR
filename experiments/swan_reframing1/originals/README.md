# AMR / SWAN 研究工作区

更新日期：2026-09-18

## 唯一活动入口

按以下顺序阅读和执行：

1. [`任务清单.md`](任务清单.md)：当前唯一执行计划、停止规则和完成标准；
2. [`叙事.md`](叙事.md)：从 Plan A 到当前纠偏的研究演进；
3. [`RESEARCH_STATE.md`](RESEARCH_STATE.md)：现有运行状态与开放问题；其中机制措辞仍须按任务清单 P1/P2 纠偏；
4. [`CLAIM_EVIDENCE_MATRIX.md`](CLAIM_EVIDENCE_MATRIX.md)：主张证据账本；C5/C6 等因果措辞在完成 P2 前不得直接引用；
5. [`CURRENT_RESULTS.md`](CURRENT_RESULTS.md)：历史事实与实验产物索引，不是当前任务授权文件。

## 当前研究定位

> 审计 SWAN 端到端检测对句子分割粒度的依赖。

当前不允许把项目描述为“攻击 AMR 语义”。AMR-Bank 始终固定；必须区分固定模板库、真实 parser 产生的候选模板图和人为组合诊断图。

## 当前运行状态

- 没有获授权的活动生成、攻击或付费 API 任务；
- 正常长度、质量合格、检测单元数 `N` 不变的确认实验尚未完成；
- 新实验必须从 `任务清单.md` 的 P0 开始，完成预注册和 Gate 后才能执行；
- 旧脚本、旧协议或单个实验目录不得自行恢复为活动任务。

## 目录规则

- `experiments/`：原始实验、协议、检查点和审计产物；状态见 [`experiments/README.md`](experiments/README.md)；
- `archive/`：已归档的旧叙事、旧规划、旧论文和历史脚本；归档内容不是当前权威入口；
- `scripts/`：历史与当前脚本混合目录；只有被当前预注册 manifest 固定的脚本才允许执行；
- `third_party/`：第三方实现和冻结 checkout；
- `artifacts/`、`models/`、`vectors/`：大体积本地资产，不作为研究结论入口；
- `.secrets/`：本地凭据隔离区，已被 Git 忽略，旧脚本不得默认读取。

## 防误用规则

- 不从 `archive/` 恢复旧主线，除非 `任务清单.md` 明确要求；
- 不把实验目录中的 `report.md` 自动视为当前结论；
- 不运行默认读取根目录 `api.txt` 或 `1.txt` 的旧脚本；这些默认路径已被有意移除；
- 不移动、删除或覆盖原始实验证据；归档只整理入口文件；
- 任何新结论必须进入 `CLAIM_EVIDENCE_MATRIX.md` 并通过独立审计。
