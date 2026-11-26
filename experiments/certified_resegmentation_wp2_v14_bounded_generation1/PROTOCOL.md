# WP2-v14 SemStamp Bounded Generation Protocol

日期：2026-09-28

状态：**在任何 v14 模型加载和生成前冻结。**

## 1. 动机与前序裁决

WP2-v13 已按 `RUNTIME_STOP.md` 封存为 Stop。它在提交 372 个 attempt、
得到 326 个 eligible output 后，于 attempt 372 连续 84,981 秒没有提交。
停止前进程仍持续占用 CPU/GPU，冻结输入未漂移，detector 和 certificate
调用均为 0。

根因是官方 `lsh_reject_completion` 的控制流不能保证
`MAX_TRIALS=100` fallback 生效：

```python
if lsh_candidate not in accept_mask:
    continue
if (lsh_candidate in accept_mask) or current_trials >= MAX_TRIALS:
    ...
```

持续不命中的 candidate 会在第一处分支继续，无法到达第二处分支的 cap。
v13 不能原地修改、跳过 source 或用同一 seed 无限重启。

v14 是独立后继协议。它只修复该终止语义，使用新 runner、新 checkpoint，
从 attempt 0 重跑。v13 的 326 条结果不计入 v14 样本量。

## 2. 固定继承项

以下项目逐字继承 v13，不根据 v13 eligibility 或运行时间调整：

- G0 的 1,600 条 source identity、顺序、sealed 原文和排除集；
- SemStamp、generator、C4 SBERT revision 与权重；
- seed salt 和每 attempt 重置 RNG 的方法；
- `max_new_tokens=205`、`min_new_tokens=195`、sampling 参数；
- LSH `sp_dim=3`、`lambda=0.25`、`margin=0.02`、`max_trials=100`；
- FP32、batch size 1、CUDA deterministic 设置；
- 输出 identity、唯一性、NLTK 分句和 512 native-token 资格门；
- 目标 1,000 eligible、最大 1,600 attempts；
- 显存低于 80%、磁盘至少 5 GiB；
- detector、resegmentation 和 certificate 调用全部为 0。

v13 G0 仍是 source readiness 的权威输入：

| 输入 | SHA256 |
|---|---|
| `G0_READINESS.json` | `937e0388da8aba10bde503f80e13df831a007f96369a76cf4e2c5ceed4ca7953` |
| `SOURCE_IDENTITIES.jsonl` | `27e9967972acff5118a5bb9c112e0724463644139a8aed321ac0c2e8d965bddf` |
| sealed `source_rows.jsonl` | `5b172d040257f53ee843ee4ca50d1a05c38ba7f75b26d9f27f7576192c7e35b7` |
| v12 source identities | `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb` |
| v12 A1 result | `86cae250106c7de5fc7d7f1025a696737e572d109c350f7e0dab18c270bf8faf` |

复用 source 队列不构成 detector 反馈选择：v13 从未加载或计算 detector，
v14 不更换、删除或重排任何 source。

## 3. 唯一算法改动

patch 标识为 `semstamp-max-trials-control-flow-v1`。每个 sentence candidate
依次执行：

1. `current_trials += 1`；
2. 若 close-margin 不通过且 `current_trials < 100`，拒绝；
3. 计算 LSH candidate；
4. 若 signature 不命中且 `current_trials < 100`，拒绝；
5. 否则接受当前 regular continuation 并进入下一 segment。

因此第 100 次 candidate 无论 close/signature 是否通过都接受，符合官方
warning 中 “use regular (non-filtered-by-sig) continuation” 的意图。
不改变前 99 次 candidate 的生成、过滤、RNG 消耗或接受规则。

每条完成 attempt 额外记录：

- `total_trials`；
- `accepted_segments`；
- `max_trials_reached_segments`；
- `fallback_acceptances`；
- `max_current_trials_observed`；
- 是否以 empty generation 终止。

必须满足 `max_current_trials_observed <= 100`。该离散 cap 是协议语义，不以
wall-clock、GPU 型号或观察到的耗时决定。

## 4. v13 前缀重放门

v13 的公开 generation log SHA256 为
`c803a91e4f5be5ce645e70d8765913e913571d34d85dc9fda85ed1724fb7f46a`。
从中冻结 372 行无原文前缀：

- 文件：`V13_COMMITTED_PREFIX.jsonl`
- SHA256：`607c7bc63c7271419c063d4d31cfc2b1fbf8b0e91a533c130cf20ec4851cce2e`
- counts：372 attempts、326 eligible、46 failures。

v14 对 attempt `0..371` 逐条比较：

- output raw-text SHA256；
- eligibility；
- exclusion codes；
- cumulative eligible count。

任一字段不一致，先原子保存该 v14 attempt，再以
`v13_committed_prefix_mismatch` Stop。不得忽略差异或继续累计。
运行时间和新的 sampler metrics 不参与前缀等价，因为 v13 未公开这些
metrics，且 wall-clock 不是语义字段。

前缀全部匹配只证明 patch 没有改变这些已完成样本；它不把 v13 checkpoint
并入 v14。attempt 372 及之后没有冻结期望输出。

## 5. 执行与恢复

v14 使用独立：

- `sealed/generation_checkpoint.json`；
- `heartbeat.json`；
- `generation.log`；
- `POSITIVE_IDENTITIES.jsonl`；
- `G1_RESULT.json`；
- Supervisor program 和 flock 文件。

首次执行必须确认 v14 checkpoint 不存在。每条 attempt 原子提交后才更新
heartbeat。进程若在提交前异常，可从同一 source、同一 seed 重做；已提交
attempt 不重做。不得读取或复制 v13 sealed checkpoint 正文。

## 6. Go/Stop 门

### G1 Go

- 新 checkpoint 从 attempt 0 开始；
- 前 372 条全部通过 v13 committed-prefix replay 门；
- 按固定队列获得恰好 1,000 个合法 unique output；
- attempt 数不超过 1,600；
- 每条 `max_current_trials_observed <= 100`；
- 输入、协议、合同、runner、patch、模型和官方源码 SHA 全部匹配；
- 峰值 VRAM低于 80%，无 non-finite 状态；
- detector/model score、resegmentation、certificate 调用均为 0。

### Stop

以下任一发生即 Stop：前缀不一致、队列耗尽、trial cap 证据违规、磁盘低于
5 GiB、显存达到 80%、non-finite runtime 或输入/SHA 漂移。Stop 后不得
基于同批结果调整 cap、seed、模型、队列或资格门。

## 7. 后续门禁

v14 G1 Go 只允许冻结并运行 **v14 专用 H0 identity audit**。v13 H0 的
硬编码父 SHA 不得直接使用。H0 Go 后另立 B0；B0 Go 后另立 B1。

SimMark 仍因作者 Pooling 语义未确认而 Stop。SemStamp 成功不能补齐第二
系统证据。
