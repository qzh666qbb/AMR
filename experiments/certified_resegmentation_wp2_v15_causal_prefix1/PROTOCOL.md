# WP2-v15 SemStamp Causal-Prefix Bounded Generation Protocol

日期：2026-09-28

状态：**在任何 v15 模型加载和生成前冻结。**

## 1. 前序裁决

WP2-v14 已按其冻结合同在 attempt 2 封存 Stop。v14 前两个 attempt 与 v13
committed prefix 严格一致；attempt 2 的一个 segment 到达 100-trial cap，
执行 bounded fallback 后输出 identity 与 v13 不同。v14 没有调用 detector、
resegmentation 或 certificate。

该结果否定“修复 fallback 不改变 372 条已提交输出”的假设，但没有否定
bounded sampler 本身。官方实现只在 signature 命中时进入
`current_trials >= MAX_TRIALS` 分支；v14 修复恰好让 cap 处未命中的 regular
continuation 被接受。因此，patch 未触发时应逐条复现，patch 触发后允许输出
变化，才是可检验的因果口径。

v15 是独立后继协议，不修改或恢复 v14。它使用新 runner、新 checkpoint 和
新 Supervisor，从 attempt 0 重跑；v14 的 2 条 eligible 不计入样本量。

## 2. 固定继承项

以下项目逐字继承 v14：

- G0 的 1,600 条 source identity、顺序、sealed 原文和排除集；
- SemStamp、generator、C4 SBERT revision 与全部权重；
- seed salt、每 attempt 重置 RNG 的方法和 deterministic 环境；
- generation、LSH、NLTK、native-token 和 P0 资格参数；
- `semstamp-max-trials-control-flow-v1` bounded sampler；
- 目标 1,000 eligible、最多 1,600 attempts；
- 显存低于 80%、磁盘至少 5 GiB；
- detector、score、resegmentation 和 certificate 调用均为 0。

关键父证据：

| 输入 | SHA256 |
|---|---|
| v14 runtime Stop JSON | `93bb0533e805c9a09b450bee5a18249a0363a8e49e656e9e3d331b8f09874d38` |
| v14 terminal G1 result | `12f19815fd72c8b2a2b402d4e65928419f621739a7241d1b200fd55ccbd19a4c` |
| v14 terminal positive identities | `d482a4ebd0169a726ac91769e489c31f67cabb65855f568d1509df82c7f6f8b4` |
| v13 runtime Stop JSON | `387eb8c2c1f3226c85f7bd6fb8bbf851d5b36f6d9bf99e0bedd849607abbdfac` |
| v13 committed prefix | `607c7bc63c7271419c063d4d31cfc2b1fbf8b0e91a533c130cf20ec4851cce2e` |
| bounded sampler | `f00c6ddbad960b64aa386e06e519ed9c3011a70b8726fabeb9b1643828ef93cb` |

v13/v14 sealed checkpoint 均不得被 v15 读取或复制。

## 3. Causal-prefix 门

对 attempt `0..371`，从冻结 v13 prefix 取以下期望字段：

- `attempt_index`；
- `output_raw_text_sha256`；
- `eligible`；
- `exclusion_codes`；
- `eligible_count`。

其中 attempt-local 语义是 output identity、eligibility 和 exclusion codes；
累计 eligible count 单独作为序列诊断。v15 为每条记录：

- `semantic_match`；
- `cumulative_eligible_match`；
- `fallback_activated`，当且仅当 `fallback_acceptances > 0`；
- expected/actual 的 semantic 与完整 row SHA256；
- 以下四类之一。

| classification | 条件 | 门 |
|---|---|---|
| `exact` | local 语义与累计数都一致 | 通过 |
| `cumulative_shift_only` | local 语义一致，仅累计数因先前差异偏移 | 通过 |
| `patch_explained_divergence` | output identity 不一致，且本 attempt 实际触发 fallback | 通过并计数 |
| `unexplained_divergence` | 无 fallback 的 output 差异，或 output 相同但 eligibility/exclusion 异常变化 | 立即 Stop |

`attempt_index` 不一致始终 Stop，不能由 fallback 豁免。累计偏移必须等于此前
逐 attempt eligibility 差的代数和；runner 每次加载 checkpoint 时重算。

fallback 只能解释生成文本 identity 的变化；若 output identity 相同，
eligibility 或 exclusion codes 也必须相同。该门不要求 bounded 输出复现有
缺陷的官方控制流。它要求所有未执行 patch 分支的 attempt 保持逐条等价，
并把所有允许差异绑定到实际 runtime fallback 证据。attempt 间 RNG 独立
重置，因此先前差异不能解释后续无 fallback 的 local 语义差异。

## 4. 执行与恢复

v15 使用独立：

- `sealed/generation_checkpoint.json`；
- `heartbeat.json`；
- `generation.log`；
- `POSITIVE_IDENTITIES.jsonl`；
- `G1_RESULT.json`；
- Supervisor program 和 flock 文件。

每条 attempt 先原子提交 checkpoint，再更新公开 heartbeat。恢复只允许同一
v15 输入、代码和 checkpoint；已提交 attempt 不重做。首次执行前必须确认
全部 v15 runtime 输出不存在。

## 5. G1 Go/Stop

### Go

- 获得恰好 1,000 个合法且 identity-unique output；
- attempt 数不超过 1,600；
- 372/372 prefix rows 均完成分类且 `unexplained_divergence=0`；
- 所有 sampling metrics 合法，最大 segment trial count 不超过 100；
- 输入、代码、模型、协议和合同 SHA 全部匹配；
- 峰值 VRAM 低于 80%，磁盘不低于 5 GiB；
- detector、score、resegmentation、certificate 调用均为 0。

`patch_explained_divergence` 的数量和 eligibility 影响必须完整报告，但不单独
构成 Stop；这是预注册的算法修复影响，不是结果后豁免。

### Stop

任一无 fallback 的 local 语义差异、prefix 结构漂移、队列耗尽、trial cap
违规、输入/SHA 漂移、磁盘/显存门失败或 non-finite runtime 均 Stop。Stop
后不得补样、删行、改 cap、改 seed 或调整资格门。

## 6. 后续门禁

v15 G1 Go 后只允许运行 v15 专用 H0 identity audit。H0 必须绑定 v15
protocol、contract、runner、bounded sampler、causal-prefix 汇总和终态
artifact SHA。H0 Go 后另立 B0；B0 Go 后另立 B1。

SimMark 继续保持 Stop，SemStamp 的结果不能替代第二系统证据。
