# WP2-v16 Prompt-Only Validation Rescue Protocol

日期：2026-09-30

状态：**在任何 v16 模型加载和补样生成前冻结。**

## 1. 性质与目的

WP2-v15 已永久封存为 H0 Stop，不删除、不覆盖、不改写。Stop 原因是生成
validator 已记录 `output_equals_prompt=true`，却没有把它加入 exclusion
codes，导致 5 条未生成 continuation 的 prompt-only 输出被误计为 positive。
该缺口与 detector、score、resegmentation 和 certificate 无关。

v16 是透明的 post-hoc validation rescue，不把 v15 改写为 Go，也不声称
rescue 规则在 v15 前预注册。其唯一目的为：

1. 用固定、可机械复核的 `prompt_only_output` 规则重分类 v15；
2. 保留 v15 的 995 条合法 positive；
3. 从未运行的固定 source queue attempt 1111 开始顺序补足 5 条合法输出；
4. 形成新的 1,000-row combined positive manifest，供独立 v16 H0 审计。

## 2. 冻结父证据

| 输入 | SHA256 |
|---|---|
| v15 protocol | `3cbbdb1569577ff0d104c9c9eaeeea54e3fbcae4423707db6b1023c01d095f9b` |
| v15 G1 contract | `eb680c6b646b1712c043c2c2e3ca3b853a08a5b37f23f5547a643303eb39840f` |
| v15 generation runner | `1d91a61f24d82f483652244a0c526dbda1371ad940d99fec20ce1998d2a2230f` |
| v15 terminal G1 result | `c9d8bc4d1c56d39efbc01993e563403a299a66d55ea9de27a522b0ecdf1a2a3f` |
| v15 positive identities | `fde40f2ecb8fcfe5653111739ea42bd2a7a8b5ae05da0b66c2b654fc6d5d6d38` |
| v15 sealed checkpoint metadata | `b60bfdb8d84e358dca049f73a681609e23991c05e1f2327f1038c5d5e11d9404` |
| v15 H0 Stop | `c832cea4ac029111a3a4239d441cd3618f578690dc1fe8155bf4cc1262c1b681` |
| bounded sampler | `f00c6ddbad960b64aa386e06e519ed9c3011a70b8726fabeb9b1643828ef93cb` |

v16 可解析 v15 的公开 G1 result、positive manifest 和 H0 Stop；不得解析、
复制或修改 v15 sealed checkpoint 正文。v15 sealed checkpoint 仅以
SHA256、bytes 和 mode 作为父证据。

## 3. 父样本重分类

v15 的公开 G1 result 必须满足原终态：

- status `go`、terminal reason `target_eligible_reached`；
- 1,111 attempts、1,000 claimed eligible；
- 372/372 causal-prefix acceptable，unexplained divergence 为 0；
- detector、score、resegmentation 和 certificate 调用均为 0。

v16 对所有 1,000 条 v15 claimed positive 应用唯一新增规则：

```text
output.output_equals_prompt == true -> prompt_only_output -> ineligible
```

受影响 attempt 必须恰为 `8, 561, 823, 834, 912`，且均满足
`accepted_segments=0`、`terminated_with_empty_generation=true`。其余
995 条 claimed positive 全部保留，原 positive 顺序不变。该步骤是
deterministic reclassification，不按 score、文本内容或结果质量选择样本。

## 4. 固定 continuation

补样严格继承 v15：

- 同一 1,600-row source queue、顺序和 sealed source；
- 同一 generator、embedder、SemStamp revision 和权重；
- 同一 seed salt、per-attempt RNG reset 和 deterministic 环境；
- 同一 generation、LSH、NLTK、native-token 和 P0 参数；
- 同一 `semstamp-max-trials-control-flow-v1` bounded sampler；
- detector、score、resegmentation 和 certificate 调用均为 0。

首个补样 attempt 固定为 1111。之后按 1112、1113、... 顺序消费，直到获得
恰好 5 条 eligible supplement 或 attempt 1599 结束。不得跳过 source、
重试 attempt、改 seed、改 cap、按输出质量挑选，或回用 0..1110。

除 v15 原资格门外，v16 增加 `prompt_only_output` exclusion。补样输出还不得
与 v15 全部 1,111 条非空输出或此前补样输出 identity 重复。

## 5. 独立产物与恢复

v16 使用独立目录、sealed checkpoint、heartbeat、log、supplement positive
manifest、result 和 Supervisor/flock。每条 attempt 先原子提交 sealed
checkpoint，再更新公开 heartbeat。恢复只允许同一 v16 合同、runner、
输入和 checkpoint，已提交 attempt 不重做。

v16 不修改 v15 的任何 artifact。公开产物不得包含 source、prompt 或
generated 原文。

## 6. G1R 与 H0 门

### G1R Go

- 父样本机械重分类得到恰好 995 条 retained positives；
- supplement 得到恰好 5 条合法、唯一 positive；
- continuation 连续从 attempt 1111 开始，终点不超过 1599；
- sampling、模型、输入、磁盘和显存门全部通过；
- detector、score、resegmentation 和 certificate 调用均为 0。

### G1R Stop

父证据漂移、父重分类不等于固定 995、队列不连续、队列耗尽、输入/SHA
漂移、trial cap 违规、资源门失败或 non-finite runtime 均 Stop。

G1R Go 后必须由独立 v16 H0 auditor 生成 combined manifest，并验证
`995 + 5 = 1000`、全局 identity 唯一、source 唯一、结构资格、父子来源和
全部 SHA 绑定。H0 Go 前不得运行 detector/B0；H0 Stop 则封存终止。
