# SemStamp 合同级 pilot（E1 预检，2026-10-29）

本实验是 [句级水印六项对照](../../../句级水印_六项文献对照与实验选择_20261029.md) §4 E1 的**合同级预检**，不是水印检测实验。没有生成带水印文本，没有校准阈值，**不产生 FPR/TPR 或认证结论**。

## 目的

1. 用官方 SemStamp 代码跑通 context-keyed LSH 检测；
2. 观察固定单元换序、合并首对句、拆分最长句后，计分单元数 `n` 与转移命中 `G` 的变化；
3. 为后续“固定 N 边界迁移”正式实验确认接口。

## 设置

- 代码：`bohanhou14/SemStamp`，HEAD `97db73d11fd80f376a02b0a604d500627622f7e6`（与项目脚本记录的 revision 一致）。
- 运行：远程 RTX 3090；Python 3.12；`torch 2.9.1+cu130`。
- 编码器：`sentence-transformers/all-MiniLM-L6-v2`（384 维）。**不是论文的 `AbeHou/SemStamp-c4-sbert`，只用于机制检查。**
- 检测：SemStamp LSH，`lsh_dim=3`，`λ=0.25`；前一句种子决定下一句的有效区。
- 文本与 E4 相同的 10 篇 SWAN 短文本（42–61 词）。
- 干预：clean、固定单元换序（随机置换句子）、合并首对句、拆分最长句。
- 统计：`n` 为句子数；`n_test=n-1`；`G` 为转移命中；`z=(G-n_test λ)/sqrt(n_test λ(1-λ))`。

## 结果

| 条件 | 文本数 | 有效 z | 平均 n | 平均 G | 平均 z |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 9 | 4.50 | 0.80 | −0.091 |
| reorder | 10 | 9 | 4.50 | 0.70 | −0.220 |
| merge | 10 | 9 | 3.50 | 0.50 | −0.206 |
| split | 10 | 10 | 5.40 | 1.00 | −0.135 |

- clean→reorder：6/9 个有效配对 z 改变，3 个恰好不变；1 篇因 `n=1` 的 z 未定义，已跳过。
- 合并首对句使 `n` 从 4.50 降到 3.50；拆分最长句升到 5.40。

## 解释边界

- 文本没有经过 SemStamp 生成器写入；`G` 接近 null 期望（λ·n_test），不能读成 TPR。
- zero/negative z 是 null 附近的正常波动，不是检测失败。
- MiniLM 不是官方 c4-sbert embedder；LSH 分区和具体 z 值只用于相对比较。
- 短文本 42–61 词，不是正常长度主实验；`n=1` 的 1 篇说明短文本分层会制造无效端点。
- 本实验只确认“换序会改变 context-keyed 统计量，合并/拆分改变 n”，不回答检测损失的大小。

## 结论

SemStamp 的官方 context-keyed LSH 代码可以跑通；换序在多数有效配对上改变 z，合并/拆分改变 `n`。这与方法定义一致：SemStamp 没有 fixed-key 模式，因此不能像 SwordStamp 那样做严格的固定单元换序不变性检验。正式 E1 仍需：官方 embedder、带水印正例、null 校准和正常长度样本。

## 产物

- `run_semstamp_pilot.py`：SHA256 `a7befe212a9b36beee376ce7c1f0177eac2c1ce06c372e60c6e5d09330e6b16d`
- `texts.json`：SHA256 `ff752862bf09013014f550b6b6fd347fb996d7c93a6f3da5663a343c34c2a0cf`
- `pilot/result.json`：SHA256 `78df936e7f7abf5e77ad95785d11d8157550b74cdc248223e5760b428b9db9c7`
- `pilot/summary.json`

运行环境：`/root/swan_pilot/`，远程 RTX 3090；未改动作者仓库源码。
