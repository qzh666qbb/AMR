# WP2-v12 Fresh C4 Asset Acquisition Protocol

日期：2026-09-25

状态：**在任何 WP2-v12 detector score 前冻结；当前仅允许 A0 源资产审计。**

## 1. 目的与证据边界

WP2-v11 已证明：

1. 已发布 C4 资产已被完整观察，不能再作为确认集；
2. BookSum/TIFU 的单域 null 容量均不足 2,000，不能事后拼域补足；
3. SimMark 的 Instructor prompt pooling 语义仍需上游确认；
4. SemStamp 的单次独立 null split 存在较大波动。

WP2-v12 因此不直接执行 detector 或 exact certificate，而是建立一个
score-blind 的全新同域 C4 资产协议。当前阶段只回答：

- 能否从固定上游 revision 获得足量、唯一、未观察且可被两套冻结 tokenizer
  合法处理的源文本；
- 能否在不查看分数的前提下固定 null、生成 prompt 和替补顺序；
- 还缺哪些模型、运行时或上游语义证据，才允许进入生成和检测。

本协议不会把 WP2-v11 的 S3 诊断臂包装为正式 SimMark detector，也不会
改变 v9/v10/v11 的历史结论。

## 2. 分阶段执行

| 阶段 | 内容 | 当前权限 |
|---|---|---|
| A0 | 固定 C4 shard，审计历史重合、双 tokenizer 合法性并分配源身份 | 允许 |
| A1 | 下载并校验 generator；固定可重放生成 runner 和 20 条 smoke | A0 通过后允许 |
| A2 | 按冻结 prompt 顺序生成 1,000 条/system 全新 positive | A1 通过后允许 |
| B0 | detector 健康门：独立 calibration/test null 与 clean-positive | A2 和系统合同门通过后允许 |
| B1 | 仅对 B0 通过的系统执行 `k=0,1,2,3` exact certificate | B0 通过后允许 |

任何阶段失败均停止后续阶段。不得在失败后静默补样、改域、改模型、改
pooling、改阈值或重排 cohort。

## 3. 固定来源与选择理由

选择 C4 `realnewslike` 不是依据 WP2-v11 的 detector 指标，而是因为它是
SemStamp 和 SimMark 两个官方 README 都给出完整命令的共同最高 provenance
域。固定上游资产：

| 项 | 固定值 |
|---|---|
| repository | `allenai/c4` |
| revision | `1588ec454efa1a09f29cd18ddd04fe05fc8653a2` |
| config/split | `realnewslike` / `validation` |
| shard | `realnewslike/c4-validation.00000-of-00001.json.gz` |
| compressed bytes | `15,284,943` |
| compressed SHA256 | `42ac859dc1c4d48d165ec602909403e2066ce1d4854149ed70b9ec9cc96dc65f` |

完整 shard 先按 raw UTF-8 text SHA256 去重，再排除两个 v3 manifest 的身份
并取两套 tokenizer 都合法的交集。候选顺序固定为：

```text
SHA256("WP2-v12-c4-source-order-v1" || NUL || raw_text_sha256)
```

不得按文本主题、长度、后续分数或生成成功率改变该顺序。

## 4. A0 身份与 cohort

两系统共享同一组源身份，以支持配对分析；联合报告不得把它们当作两份独立
样本。A0 按固定顺序分配：

| cohort | 数量 | 用途 |
|---|---:|---|
| `calibration_null` | 1,000 | 只拟合 detector 阈值 |
| `independent_test_null` | 1,000 | 只评估 FPR |
| `generation_primary` | 1,000 | 每系统 positive 的主生成 prompt |
| `generation_reserve` | 500 | 仅替换 A2 的预分数生成失败 |

合法源文本必须同时满足：

1. 是非空字符串且 raw identity 唯一；
2. 不出现在 SemStamp 或 SimMark 的 v3 历史 identity manifest；
3. NLTK `3.8.1` 与 `3.9.1` 各自 `sent_tokenize` 后均至少有 2 个非空单位；
4. 两套官方 tokenizer 下每个原始单位均不超过原生 512-token 上限；
5. 四个 cohort 之间 raw-text identity 交集为 0。

A0 公开 manifest 只写 row index、identity hash、cohort 和合法性统计，不写
原文。远端 sealed JSONL 可保存后续生成所需原文，但必须记录 SHA256、字节数
和固定路径。

## 5. 模型与实现合同

### 5.1 共同 generator

固定 `AbeHou/opt-1.3b-semstamp` revision：

`32662c77794b4f5cbe3d00bcf76fa8653b59bf73`

`pytorch_model.bin` 固定为：

`9f90897038cfabef26c1d797864e22d00720e3255666e8f9076c54fd43fecbbf`

固定生成公共参数：`max_new_tokens=205`、`min_new_tokens=195`、
`temperature=0.7`、`top_k=0`、`repetition_penalty=1.05`。每行随机种子
由系统名和 source identity 的 SHA256 确定。A1 runner 必须原子 checkpoint，
20 条 smoke 两次 replay 的输出 identity 必须一致。

### 5.2 SemStamp

- code：`bohanhou14/SemStamp@97db73d11fd80f376a02b0a604d500627622f7e6`；
- embedder：`AbeHou/SemStamp-c4-sbert@a77dce8530e100ac1101981e4be390546c1cb282`；
- generation：LSH，`sp_dim=3`、`lambda=0.25`、`delta=0.02`；
- detection：LSH，`sp_dim=3`、`lambda=0.25`；
- NLTK：`3.8.1`。

### 5.3 SimMark

- code：`DabiriAghdam/SimMark@8b91c97cc1d8cc4a219917cdff628ae750f8dd5a`；
- embedder：
  `hkunlp/instructor-large@54e5ffb8d484de506e59443b07dc819fb15c7233`；
- cosine interval：`[0.68,0.76]`，`K=250`，`max_trials=100`；
- NLTK：`3.9.1`。

SimMark 当前额外有一个 fail-closed 门：
`author_pooling_semantics_resolved=false`。在得到作者运行时版本/Pooling 配置
或可核对的原始 detector 输出之前：

- 不选择 `include_prompt=True` 或 `False` 作为确认合同；
- 不运行 A1/A2 SimMark 生成；
- 不运行任何新 SimMark detector score。

这保证 WP2-v11 中表现最好的 S3 臂不会被后验升级。

## 6. A2 生成失败与替补

“生成失败”只能由 detector 前可判定条件触发：

- 进程异常或非有限运行状态；
- 输出为空、identity 重复或与任一 null/历史 identity 重合；
- 冻结 P0 下少于 2 个单位；
- 任一单位超过原生 tokenizer 上限。

失败 prompt 保留在日志中，不删除。替补严格按
`generation_reserve` 顺序逐个启用，直到得到 1,000 个合法 unique positive
或 reserve 用尽。不得读取 detector score 后替补。reserve 用尽即 Stop，不
临时追加来源。

## 7. B0 统计合同与功效

每系统独立执行，但共享 source identity 产生的相关性必须在联合报告中声明。

1. 用 1,000 calibration null 的第
   `ceil((1000+1)*0.95)=951` 个顺序统计量定阈值；
2. exceedance 固定为严格 `score > threshold`；
3. 在 1,000 independent-test null 上要求单侧 95% Clopper-Pearson
   FPR upper `<=0.08`，等价于最多 65 个 exceedance；
4. 在 1,000 clean-positive 上要求 raw TPR `>=0.80` 且单侧 95% CP lower
   `>0.75`；
5. 只有 B0 全部门通过，才运行 B1；
6. B1 的 `k=1` certified rate 要求 raw rate `>=0.20` 且单侧 95% CP
   lower `>0.10`。

预注册功效：

| 门 | 假定真实率 | 通过概率 |
|---|---:|---:|
| FPR CP upper `<=0.08` | `0.05` | `0.9851` |
| TPR 双门 | `0.85` | `0.99999` |
| `k=1` certified 双门 | `0.25` | `0.99992` |

边界真实率等于 raw 门时，通过概率约为 0.5，这是单侧确认门的预期行为，
不是额外功效承诺。

## 8. Go/Stop 门

### A0 Go

- shard revision、字节数和 SHA256 精确匹配；
- 两份历史 manifest SHA256 精确匹配；
- 双 tokenizer/model 文件身份精确匹配；
- 至少 3,500 个 fresh、unique、双系统合法源身份；
- cohort 数量和所有交集精确满足第 4 节；
- 审计两次 replay 逐字节一致；
- detector import/model load/score read/score compute 均为 0。

### A1/A2 Go

- A0 Go；
- generator 全文件 SHA manifest 完成且离线加载成功；
- 对应系统合同无 unresolved gate；
- runner、环境、随机种子、checkpoint 与替补规则已冻结；
- 20 条 smoke 两次 replay 一致且资源门通过。

### B0/B1 Go

- 每系统恰有 2,000 fresh unique null 和 1,000 fresh unique positive；
- null/positive/历史 identity 交集均为 0；
- B0 前冻结结果 manifest，之后不补样；
- B0 通过才允许 B1；任一系统单独失败不由另一系统补救。

## 9. 禁止事项

- 不读取或计算任何既有未观察候选的 detector score 来选域或模型；
- 不拼接 BookSum、TIFU 或旧 C4 来补容量；
- 不把 source prompt 当作 positive，也不让 prompt cohort 兼任 null；
- 不按生成或检测结果调整 seed、pooling、参数、阈值或 cohort；
- 不在 A0/A1/A2 阶段运行 resegmentation、span provider 或 certificate；
- 不在公开 JSON/JSONL 中写原文；
- 不覆盖 v9/v10/v11 的协议、结果或结论。

## 10. 当前预期裁决

A0 若通过，只能得到 `source_assets_ready`。当前 generator 尚未物化，
SimMark pooling 语义尚未解决，所以全局 detector/certificate 仍应为 Stop。
下一项可执行工作是校验 generator 权重并实现 A1 deterministic smoke；
SimMark 同时等待上游证据，不能用 SemStamp 的进度绕过该门。
