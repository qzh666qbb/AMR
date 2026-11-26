# WP2-v13 G1 SemStamp Formal Generation Contract

日期：2026-09-25

状态：**在 G1 首次生成前冻结。**

父协议 SHA256：
`e3fa05e532986077840651ae37a1ff1b9a43a9a52706d2337a2435420b274768`。

## 1. 固定输入

| 输入 | SHA256 |
|---|---|
| `G0_READINESS.json` | `937e0388da8aba10bde503f80e13df831a007f96369a76cf4e2c5ceed4ca7953` |
| `SOURCE_IDENTITIES.jsonl` | `27e9967972acff5118a5bb9c112e0724463644139a8aed321ac0c2e8d965bddf` |
| remote sealed `source_rows.jsonl` | `5b172d040257f53ee843ee4ca50d1a05c38ba7f75b26d9f27f7576192c7e35b7` |
| v12 source identities | `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb` |
| v12 A1 smoke result | `86cae250106c7de5fc7d7f1025a696737e572d109c350f7e0dab18c270bf8faf` |

G1 必须按 `attempt_index=0..1599` 的固定顺序运行，目标为前 1,000 个通过
预检测资格门的 unique output。不得跳过、重排或按内容选择 source。

## 2. 固定运行环境

| 项 | 固定值 |
|---|---|
| Python | `3.10.12` |
| PyTorch | `2.3.0+cu121` |
| CUDA | `12.1` |
| transformers | `4.35.2` |
| sentence-transformers | `3.0.1` |
| NumPy | `1.26.4` |
| NLTK | `3.8.1` |
| openai import dependency | `1.30.3` |
| tenacity import dependency | `8.3.0` |
| NearPy | `1.0.0` |

固定模型、SemStamp 源码、生成参数和 seed 公式与父协议第 4 节完全一致。
所有模型只从本地固定目录离线加载，禁止 FP16、量化、TF32 和动态下载。

## 3. Attempt 与恢复

Runner 对每个 attempt：

1. 从 sealed manifest 读取原文并使用官方
   `extract_prompt_from_text(text, len_prompt=32)`；
2. 按固定 source identity 计算 seed，并重置 Python、NumPy、PyTorch CPU
   和全部 CUDA RNG；
3. 调用一次官方 `lsh_reject_completion`；
4. 将 output、prompt、hidden log 的 SHA 与必要原文写入 sealed checkpoint；
5. 原子提交 checkpoint 后才更新不含原文的 heartbeat。

若进程在该 attempt 原子提交前退出，可用同一 source、同一 seed 重做该
attempt。已提交 attempt 永不重做。Supervisor 使用 `flock`，禁止并发实例。

## 4. 预检测资格门

输出只有同时满足以下条件才计入 1,000 条 positive：

- 非空；
- 不与历史、v12/v13 source 或 v12 smoke output identity 重合；
- 不与任何此前 G1 输出 identity 重合；
- NLTK `3.8.1` 下至少 2 个非空、trim-stable 单位；
- C4 SBERT tokenizer 下每单位不超过 512 tokens；
- attempt runtime 为有限值。

失败 attempt 保留 source/output identity、失败码和运行时间，然后直接进入
下一个固定 attempt。不得换 seed、调参或对同一 source 重试到成功。

## 5. 产物

- `sealed/generation_checkpoint.json`：含 source、prompt 和 output 原文，
  仅远端保存，权限 `0600`；
- `heartbeat.json`：仅含计数、阶段、当前 attempt 和 SHA；
- `POSITIVE_IDENTITIES.jsonl`：恰好 1,000 条公开 identity 与结构统计，
  不含原文；
- `G1_RESULT.json`：运行环境、计数、失败分布、资源、输入/代码 SHA 和
  sealed checkpoint SHA，不含原文。

完成条件为 `eligible_count=1000` 且 `attempt_count<=1600`。队列耗尽仍不足
1,000 条、VRAM 达到 80%、磁盘低于 5 GiB、出现 non-finite runtime 或输入
SHA 漂移时均为 Stop。

## 6. 后续门禁

G1 Go 只允许执行 H0 identity freeze。H0 必须验证 1,000 个 positive 与
全部 source、历史、v12 null 和 v12 smoke output 零重合，并封存最终
manifest。

在 H0 Go 前，detector import/model load/score、resegmentation 和
certificate 调用保持为 0。B0/B1 必须另立协议，不能由 G1 自动启动。
