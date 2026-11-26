# WP2-v12 A0 Fresh C4 Source Readiness 结论

日期：2026-09-25

状态：**A0 Go；生成、detector 与 certificate 仍为 Stop。**

## 1. 裁决

WP2-v12 已在零 detector score 条件下建立足量的全新同域 C4 源身份：

| 指标 | 结果 |
|---|---:|
| C4 validation 总行数/唯一数 | `13,863 / 13,863` |
| 双 tokenizer 合法身份 | `13,862` |
| 与历史身份重合 | `1,250` |
| 全新双系统合法身份 | `12,612` |
| 固定需求 | `3,500` |
| 最终分配 | `3,500/3,500` |

固定分配为 1,000 calibration null、1,000 independent-test null、1,000
generation primary 和 500 generation reserve。四组之间、null 与 prompt
之间、最终身份与历史 manifest 之间的交集均为 0。

因此数据来源、容量、身份和 tokenizer 合法性门全部通过。该结果只允许继续
A1 生成链路验证，不允许直接运行 detector。

## 2. 来源与合法性

源 shard 固定为：

`allenai/c4@1588ec454efa1a09f29cd18ddd04fe05fc8653a2`

`realnewslike/c4-validation.00000-of-00001.json.gz`

其字节数为 `15,284,943`，SHA256 为
`42ac859dc1c4d48d165ec602909403e2066ce1d4854149ed70b9ec9cc96dc65f`。

SemStamp NLTK 3.8.1 + MPNet tokenizer 与 SimMark NLTK 3.9.1 + T5
tokenizer 都只排除同一条超过原生 512-token 上限的文本。最终 3,500 条中：

- 两系统 unit count 均为 min `3`、median `15`、max `622`；
- SemStamp 最大单元 tokens 为 min `10`、median `53`、max `487`；
- SimMark 最大单元 tokens 为 min `21`、median `68`、max `507`。

没有人为设置原子长度上限；这里只执行模型原生 tokenizer/context 门。

## 3. 统计合同

样本量 1,000 下，预注册门对应：

- FPR 单侧 CP95 upper `<=0.08`：最多 `65` 个 exceedance；真实 FPR
  `0.05` 时通过概率 `0.9851`；
- raw TPR `>=0.80` 且 CP95 lower `>0.75`：至少 `800` 个成功；真实 TPR
  `0.85` 时通过概率 `0.99999`；
- raw `k=1` certified rate `>=0.20` 且 CP95 lower `>0.10`：至少 `200`
  个成功；真实 rate `0.25` 时通过概率 `0.99992`。

阈值只由 1,000 calibration null 的第 951 个顺序统计量确定，test
exceedance 固定使用严格 `score > threshold`。

## 4. Replay 与保密边界

- A0 完整执行两次；
- `A0_READINESS.json`、`SOURCE_IDENTITIES.jsonl` 和远端 sealed source
  JSONL 均逐字节一致；
- 公开身份 manifest SHA256：
  `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb`；
- 远端 sealed manifest SHA256：
  `8a65987196c14fab5eb2d0bf5ff7ec23b4748607b32e076e8fbcc2595efa18b3`；
- detector import/model load/score read/score compute、resegmentation 和
  certificate 调用均为 `0`；
- 公开结果不含原文。

## 5. 仍未通过的门

1. generator 在 A0 时尚未物化，A1 需要独立校验完整模型 manifest；
2. SemStamp 需完成 20 条 deterministic smoke 的两次 replay；
3. SimMark 的作者 pooling 语义仍未解决，不得选择 WP2-v11 的 S3 胜出臂；
4. 正式 1,000 positive 尚未生成，所以 B0 detector 与 B1 certificate
   继续 Stop。

下一步只执行已冻结的 `A1_SEMSTAMP_CONTRACT.md`。SimMark 同时等待上游
运行时/Pooling 配置或原始数值输出，不能用 SemStamp 的进度绕过。
