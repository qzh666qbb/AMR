# WP2-v11 R0 Detector Reproduction 资产审计

日期：2026-09-25

状态：**R0 完成；仅诊断阶段 Partial-Go，确认阶段 Stop。**

## 1. 裁决

R0 在不导入 detector、不加载模型、不读取或计算任何新 detector score 的
前提下，完成了官方仓库、源码、模型、Arrow 数据和历史样本身份审计。

| 门 | 裁决 | 解释 |
|---|---|---|
| repository/source identity | Pass | 三个仓库 revision、origin、clean worktree 和九个源码 SHA 均匹配 |
| R1/R2 发布集复现诊断 | Go | C4 官方代码、数据和模型均已固定，可复用旧样本做明确标注的探索性诊断 |
| R4 全新确认集 | Stop | 没有候选同时提供 2,000 条全新唯一 null 和 1,000 条全新 positive |
| umbrella confirmatory protocol | Stop | 在补齐全新资产前不得冻结或执行确认性性能协议 |

因此，下一步只能冻结并执行**诊断版** v11：回答官方入口、我们的 direct
实现和 v9/v10 扩展统计合同之间究竟哪里发生偏差。它不能产生新的确认性
TPR/FPR 结论，也不能恢复 exact-certificate 主线。

## 2. 官方配对与参数来源

### 2.1 SemStamp

最高优先级候选由官方 `README.md:70-81` 的完整命令直接指定：

- positive：
  `c4-semstamp-pegasus-parrot/semstamp-pegasus-bigram=False`；
- null：`original-c4-texts`；
- detector：LSH；
- `sp_dim=3`；
- embedder：`AbeHou/SemStamp-c4-sbert`；
- `detection.py:16-26` 给出默认 `lmbd=0.25`。

代码 revision 为
`97db73d11fd80f376a02b0a604d500627622f7e6`，数据 revision 为
`bd6e948de2a6fc30f7670dfad347c2b79e252687`，C4 SBERT revision 为
`a77dce8530e100ac1101981e4be390546c1cb282`。

### 2.2 SimMark

最高优先级候选由官方 `README.md:59-69` 的完整命令直接指定：

- positive：`watermarked/c4/c4-cosine`；
- null：`human/c4`；
- detector：cosine；
- interval：`[0.68, 0.76]`；
- `detection.py:46-57` 和 `README.md:91-107` 给出
  `K=250`、embedder `hkunlp/instructor-large`。

代码与数据 revision 为
`8b91c97cc1d8cc4a219917cdff628ae750f8dd5a`，Instructor revision 为
`54e5ffb8d484de506e59443b07dc819fb15c7233`。

Euclidean/PCA 是另一个 detector 变体，不得用其结果补救本轮 cosine
复现失败。paraphrase 资产也不得替代 clean-positive baseline。

## 3. C4 历史覆盖

两个系统的最高优先级 C4 pair 都只有 `1,000 null + 1,000 positive`。
v3 manifest 已逐行覆盖这些发布资产：

| 系统 | 发布 null | 已观察 null | 全新 null | 发布 positive | 已观察 positive | 全新 positive |
|---|---:|---:|---:|---:|---:|---:|
| SemStamp | 1,000 | 1,000 | **0** | 1,000 | 1,000 | **0** |
| SimMark | 1,000 | 1,000 | **0** | 1,000 | 1,000 | **0** |

“已观察”按 text identity 计算，而不是只按成功评分计算。SemStamp 唯一
atomless positive 即使在 detector 前排除，也已进入历史 manifest，不能
重新包装为全新确认样本。

两个系统的 C4 null 并非独立：raw text SHA 交集为 `750/1000`。因此以后
联合报告双系统结果时，也不能把两套 null 当作 2,000 个独立文本。

## 4. 备选发布资产容量

确认目标在查看任何新分数前固定为：

- calibration null：1,000；
- independent-test null：1,000；
- clean positive：1,000；
- null 去重并排除跨角色 overlap；所有确认身份必须未出现在历史 manifest。

| 候选 | 来源等级 | 全新唯一 null | 全新唯一 positive | 额外阻塞 | R4 |
|---|---|---:|---:|---|---|
| SemStamp C4 Pegasus | README 完整命令 | 0 | 0 | 发布集已全部观察 | Stop |
| SemStamp C4 GPT-3.5 | 仅发布资产 | 0 | 249 | 与 Pegasus positive 重合 736 | Stop |
| SemStamp BookSum Pegasus | README 提及模型+发布资产 | 993 | 1,000 | null 少 1,007；BookSum SBERT 未固定 | Stop |
| SimMark C4 cosine | README 完整命令 | 0 | 0 | 发布集已全部观察 | Stop |
| SimMark BookSum cosine | README 参数+发布资产 | 1,000 | 1,000 | null 少 1,000 | Stop |
| SimMark TIFU cosine | README 参数+发布资产 | 1,000 | 1,000 | null 少 1,000 | Stop |

SemStamp BookSum null 的 1,000 行中只有 993 个唯一文本。SimMark 与
SemStamp 的 BookSum null 另有 518 个 raw-text identity 重合。

所有候选都在不知道其 detector 表现的情况下按 README 明确程度排序；没有
按 TPR、FPR 或其他结果择优。

## 5. 数值 oracle 边界

官方仓库提供运行命令，但没有提供可逐值核验的 C4 detector 输出：

- SimMark `c4-cosine/results.txt` 和 distribution 文件均为 0 byte，
  SHA256 都是空文件 SHA
  `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`；
- SemStamp 目标数据目录没有 tracked detector-output 文件。

因此后续 R1 可以证明“固定官方源码路径与 direct 路径逐项相同”，但不能
仅凭仓库内 artifact 证明论文表格数值被复现。论文级数值比较必须单独声明
指标定义、样本和不确定性，不能把代码等价偷换成结果复现。

## 6. 对 v9/v10 的解释

- SimMark v9 的 `gamma=0` 和 8.9% baseline TPR 是需要诊断的真实观察，
  但 v9 使用 `200/400/400` 三段 null 和 split-conformal 阈值，不是官方
  `detection.py` 对全部 human 先拟合 gamma、再在同一 human 上找阈值的
  原样命令。
- SemStamp v10 的 8.25% independent-test FPR 及其 CP 上界失败，是我们
  新增的独立泛化健康门。官方脚本没有 calibration/test split，也没有承诺
  该 CP 门，因此它首先是“扩展统计合同失败”，不能直接写成“官方命令无法
  复现”。

v11 必须把“官方代码执行一致性”和“更严格的独立统计有效性”分开报告。

## 7. 后续执行边界

允许：

1. 使用已观察 C4 发布集完成 R1 official-core/direct 全量逐项等价；
2. 按事前冻结矩阵执行 R2 环境、预处理、gamma/threshold 和 split
   敏感性诊断；
3. 将全部性能统计明确标为 exploratory。

禁止：

1. 把旧 C4 行重新称为确认集；
2. 根据新读到的分数挑 BookSum、TIFU、GPT-3.5 或 detector 变体；
3. 把两个不同域各 1,000 条 null 事后拼成“官方同域 2,000 null”；
4. 在 R4 资产门通过前启动 certificate 或提出新的鲁棒性主张。

## 8. 证据

- 机器审计：
  `R0_ASSET_AUDIT.json`，SHA256
  `d3b87d868cc47a771e4bfae80c9cdfc704d9e5087b7c4fab13b132edcdd65713`；
- 审计脚本：
  `scripts/audit_certified_resegmentation_wp2_v11_assets.py`，SHA256
  `5b4e571a9a74f014f4b9e48f279c3ca9c2e81de4ddcd056172c1612e1fe9b2d2`；
- 两次独立执行的 JSON 逐字节一致；
- score-blind attestation：detector import/model load/score read/score compute
  均为 `0`，输出不含原文。
