# WP2-v14 G1 Bounded SemStamp Generation Contract

日期：2026-09-28

状态：**在 v14 首次模型加载和生成前冻结。**

父协议 SHA256：
`5a27c3c541b885510fc4b1f5e3647a77540367fd980e5cc824509d35df6cb4be`。

## 1. 输入与父证据

| 输入 | SHA256 |
|---|---|
| v13 `G0_READINESS.json` | `937e0388da8aba10bde503f80e13df831a007f96369a76cf4e2c5ceed4ca7953` |
| v13 `SOURCE_IDENTITIES.jsonl` | `27e9967972acff5118a5bb9c112e0724463644139a8aed321ac0c2e8d965bddf` |
| v13 sealed `source_rows.jsonl` | `5b172d040257f53ee843ee4ca50d1a05c38ba7f75b26d9f27f7576192c7e35b7` |
| v12 source identities | `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb` |
| v12 A1 result | `86cae250106c7de5fc7d7f1025a696737e572d109c350f7e0dab18c270bf8faf` |
| v12 smoke runner | `c266f6d8e14acccdc6360454c384a405c285dfbc52717c771339aef4823864df` |
| v13 frozen runner | `9a2785b302a4a66b2a432eb148b08d2856fa4308693d9117854e5ef8ceedb87b` |
| v13 runtime Stop JSON | `387eb8c2c1f3226c85f7bd6fb8bbf851d5b36f6d9bf99e0bedd849607abbdfac` |
| v13 committed prefix | `607c7bc63c7271419c063d4d31cfc2b1fbf8b0e91a533c130cf20ec4851cce2e` |
| bounded sampler module | `f00c6ddbad960b64aa386e06e519ed9c3011a70b8726fabeb9b1643828ef93cb` |

v14 按相同 `attempt_index=0..1599` 顺序从零运行。不得加载 v13 sealed
checkpoint，不得把 v13 的 326 条 eligible 直接复制到 v14。

## 2. 固定环境和算法

环境、模型、source、seed 和生成参数逐项继承父协议。唯一改动为
`semstamp-max-trials-control-flow-v1`：

```text
reject close/signature only while current_trials < 100
accept the current regular continuation when current_trials == 100
```

每个 accepted segment 的 candidate 次数必须在 `[1,100]`。runner 必须
公开每 attempt 的 sampler 计数，但不公开 prompt、source 或生成文本。

## 3. Attempt 事务

每个 attempt：

1. 从固定 sealed source 取原文并计算原 prompt/seed；
2. 重置全部冻结 RNG；
3. 调用一次 bounded sampler；
4. 验证输出身份、唯一性、分句和 native-token 资格；
5. 验证 sampler 计数和 trial cap；
6. 若 index `<372`，执行 v13 committed-prefix 精确比较；
7. 将原文、output 和 sampler 证据原子写入 v14 sealed checkpoint；
8. checkpoint 提交后才写 heartbeat 和公开日志。

前缀不一致的 attempt 也必须先保存，然后将 terminal reason 设为
`v13_committed_prefix_mismatch` 并 Stop。这样差异可审计，但不能继续使用
后续 source。

## 4. 产物与权限

- sealed checkpoint：权限 `0600`，只在远端保存；
- heartbeat、公开日志、positive manifest、G1 result：不含原文；
- 两个 replay 体系不能混用：v13 为 Stop 证据，v14 为新正式运行；
- Supervisor 使用独立 `wp2-v14-semstamp-bounded-generation` 与独立 flock。

恢复只允许同一 v14 输入、代码、合同和 checkpoint。模型加载时追加
`process_loads`，不重做已提交 attempt。

## 5. 终态

G1 Go 需要：

- 1,000 eligible，attempts `<=1600`；
- 前缀 372/372 一致；
- 所有 sampler 计数合法、每 segment 至多 100 trials；
- 输出 identity 唯一且与全部禁止集合零重合；
- 峰值 VRAM `<80%`，磁盘 `>=5 GiB`；
- detector、resegmentation、certificate 调用均为 0。

任一失败均 Stop，不补样、不改 cap、不跳过 attempt。G1 Go 后只授权另立
v14 H0；本 runner 不自动调用 H0/B0/B1。
