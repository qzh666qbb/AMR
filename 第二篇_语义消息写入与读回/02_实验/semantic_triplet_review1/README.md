# 12 条写入—解析—分类对照样本

本组已整理好真实原文与原解析图。**真人确认事实、人工修订图和最终裁决尚未完成，当前均为 0。**
因此它是可开始填写的对照包，尚不是已确认的金标准。

## 直接查看与填写

| 用途 | 文件 | 当前内容 |
|---|---|---|
| 用户查看全部三方样本 | [12 条完整样本册](private_review/COMPARISON_SAMPLES.md) | 真实原句、上下文、原 AMR，以及待填写的人工栏 |
| 管理端逐条查看 | [管理索引](private_review/admin/INDEX.md) | 原图、空白修订图、待确认事实和原分类结果 |
| 真人评审者 1 开始填写 | [文本阶段压缩包](private_review/reviewer1_text.zip) | 12 条文本事实任务，无目标、原图或模型预测 |
| 真人评审者 2 独立填写 | [文本阶段压缩包](private_review/reviewer2_text.zip) | 同样本、独立随机顺序 |
| 在本地直接填写 | [评审者 1 说明](private_review/reviewer1/INSTRUCTIONS.md)、[评审者 2 说明](private_review/reviewer2/INSTRUCTIONS.md) | 字段格式、证据范围和提交命令 |

完整样本册是管理端材料，包含目标和原模型结果。做文本盲评时只使用相应评审包，
不先看样本册或管理索引。
private_review/ 已被本地 .gitignore 排除，含真实研究文本，不进入公开实验归档。

## 这组如何选择

从 readout1 的 96 条完整原句载体中，按“四个计划符号 × 整句 W 正确/错误/擦除”分成 12 层，
每层取一条。覆盖 9 篇原段落、12 个不同模板，每篇最多两条。
抽样使用固定 seed 与确定性 SHA 排序，选中名单在取回原图前封存。

| 材料 | 数量 | 含义 |
|---|---:|---|
| 完整原句及上下文 | 12 | 来自原实验，无重新生成 |
| 原 CUDA 解析记录与原 AMR | 12 | 原解析输入与文本 SHA 完全对应 |
| 原解析严格有效 | 11 | 只说明格式/工程检查通过，不证明语义正确 |
| 原解析严格无效 | 1 | 原 warning 保留，没有重解析或换样 |
| 两人独立文本任务 | 每人 12 | 先确认实际意义，不看目标和解析 |
| 真人已确认事实 / 人工已修订图 | 0 / 0 | 全部保持待办，没有模型代填 |

这组刻意覆盖失败类型，不能根据组内比例估计总体错误率。
四个计划符号沿用旧 24 模板分组；本组没有生成新“转移方向 × 状态”候选载体。
来源：[抽样状态](SELECTION_STATUS.json)、[原图取回审计](PARSE_FETCH_AUDIT.json)。

## 一条样本包含什么

每条管理目录保存：

```text
TRIPLET.md                    真实原文、原图和人工待办说明
case.json                     原来源、目标、上下文、原预测与解析记录
original_parse.penman         原解析图，保持原字节
original_parse_record.json    原严格有效性、warning 与 SHA
human_confirmed_text.json     待真人确认，初始 PENDING
human_revised.penman          待人工修订，初始为空
comparison.json               写入/解析/分类均 NOT_EVALUATED
```

原解析器仅接收原句。段落上下文单独提供给真人；若实际理解必须依赖外部上下文，
标记 context_required=true。此类应先检查解析输入上下文不足，不能直接归为同输入解析器错误。

## 真人完成顺序

**第一步：只读文本。** 在 reviewer1 或 reviewer2 的 `01_text/<样本>/text_response.json`
记录实际意义、事实角色、否定/模态/语气和原文字符证据。
`confirmed` 表示真人确认实际意义，不表示目标已经写入；看不清楚填 `unknown` 并说明。
完成全部 12 条后填写 reviewer.json 的真人代号、时间及独立完成声明。

```bash
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-text --reviewer 1
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-text --reviewer 2
```

文本校验通过后，工具封存答案并为该评审者生成 `02_graph/` 及图阶段包。
现在图阶段尚未开放。

**第二步：核验与修订图。** 对照已经封存的实际文本事实，逐项标原图 preserved/missing/changed/unknown，
由真人填写 `human_revised.penman`，标明 corrected/unchanged/unrecoverable/unknown。
目标图不在这一阶段展示。原图正确也必须明确人工确认；空白不会自动复制成已修订。

```bash
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-graph --reviewer 1
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-graph --reviewer 2
```

**第三步：检查写入。** 图阶段封存后生成 `03_target/`，才展示目标意义。
比较目标与已封存的实际事实，填 yes/no/unknown，不反向改写文本或图答案。

```bash
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-target --reviewer 1
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-target --reviewer 2
```

**第四步：第三人裁决。** 两位不同真人完整提交后生成裁决包；第三人独立裁决事实、图与写入核验。
unknown 保留完整 12 条分母，不筛掉失败样本。

```bash
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py prepare-adjudication
.venv-swan-positive/bin/python scripts/prepare_semantic_triplet_review.py collect-adjudication
```

第三人完成后，管理端人工事实与修订图才写入实际内容。
以相同冻结分类器重新评分原图/修订图是后续独立步骤，本次尚未执行。

## 准备验收

12 份文本与原图身份核对通过，11 个原严格有效图完成 PENMAN roundtrip；
两个真人包不包含目标、原图或预测。空白提交实际检查返回 0/12，
提前提交图阶段被拒绝。证据篡改、输入篡改、非法/空白图和缺失真人声明也会被拒绝。
这些校验确认材料与格式，不自动判断人类语义正确。
见[准备审计](PREPARATION_AUDIT.json)、[评审者 1 文本状态](REVIEWER1_TEXT_CHECK.json)、
[评审者 2 文本状态](REVIEWER2_TEXT_CHECK.json)。

本次没有新生成/解析/分类调用，没有向任何人发送材料，没有新增后台实验。
协议与原结果未改写。下一步需要实际真人填写上述 12 条文本事实。
