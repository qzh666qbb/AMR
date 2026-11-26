# 语义符号生成提示修订草案 v1

2026-10-25。状态：**仅修订设计；未生成新文本、未解析新图、未训练模型。**
适用对象是 Stage1B run2 的原 24 模板字典。该批语料和已有标签保持封存；
本草案不追认旧批次为写入成功，也不授权重采样或恢复已 HALT 的迁移运行。

## 需要修的实际问题

原提示将 `X` 定义为 “another unspecified concept”，而官方归一化将
`amr-unknown` 映射为 `X`。两者并不等价。原场景提示还统一要求过去时陈述，
与部分模板的命令、请求或未知信息结构存在冲突。

固定开发样本中，18/24 个模板要求 X，实际原句图中没有 amr-unknown；
14/24 个模板要求至少一个多段姓名，实际原句图中没有这种姓名结构。
这些是写入与解析结果不一致的证据，不是通过生成对照测得的因果错误率。
另外，明确命令漏掉 imperative，以及“花盆”被解析为人物，是已有的解析损失实例。

来源：[对齐复核](../semantic_sequence_stage1_run2/alignment_review1/REVIEW_REPORT.md)、
[原生成函数](../../scripts/run_semantic_sequence_stage1b.py)、
[官方归一化](../../third_party/SWAN_official_2ca0c207_clean/utils/amr_utils.py)。

## 建议替换的正例结构要求

以下英文内容是新版本候选提示，尚未执行。场景的语气要求也应同步修改，
允许目标语义要求的疑问、命令与陈述，不能只在载体提示后追加一条相互冲突的要求。

> Realize the semantic relations in the supplied abstract AMR graph in natural English.
> Treat repeated AMR variables as references to the same entity or event.
> Preserve which participant performs the action, which is affected, and which is
> the recipient or destination. Preserve nested events and their attachment.
>
> V is a predicate placeholder. N is a common concept placeholder. NE represents
> the named entity structure specified by the graph. A name with :op1 and :op2
> requires two parts of the same entity's name, not two different named people.
> A name with three operands requires three name parts.
>
> X denotes an unknown semantic value corresponding to amr-unknown under the
> official normalizer. Do not replace it with a concrete answer or an arbitrary
> ordinary noun. Express the unknown value in the semantic role specified by the
> graph. Do not assume that every occurrence of X can be expressed by negation.
>
> Respect :mode imperative, :polite, :polarity, and the distinction between a
> request and an assertion. Do not turn a command into a past-tense report solely
> to match the surrounding style. Preserve the graph's propositions and entities.
> Variable names are not words to emit. Output the English text only.

`X` 是归一化后的占位概念，不是可以直接指导自然语言的完整语义说明。
尤其 `:polarity X` 与 `:polarity -` 不同：前者不能默认翻译为否定。
实施前必须逐模板人工核对源图，写出可实现的命题说明；无法解释的模板记为
“语义要求待确认”。不能在看过识别分数后删模板、改组或将其标签变成另一个符号。
如需调整字典，应另立版本并重新冻结。

## 不训练模型的分层核验

| 层 | 要比较的两端 | 足以定位问题的证据 | 当前限制 |
|---|---|---|---|
| 提示契约 | 目标图要求与提示中的占位解释 | 例如 X 的两种定义直接矛盾 | 已发现，修订尚未经过生成对照 |
| 生成实现 | 目标命题与人读到的文本命题 | 双人独立标注 yes/no/uncertain，并仲裁 | 当前没有独立人工真值 |
| 解析保留 | 已确认表达的命题与实际 AMR | 人工语义图或明确、逐项可核对的损失 | 仅有少数具体实例，无错误率 |
| 分类读出 | 已确认目标图与四类分数 | 直接输入完整目标模板图的自检 | 可在 CPU 上完成，属于分类器诊断 |
| 复述保真 | 原文事件与复述事件 | 独立事件映射，允许一对多、遗漏和重排 | 现有映射为 AI 辅助，不能作为金标准 |

Embedding 原型应由全部开发正例的计划标签建立，不按成功与否筛选，
不查看读出结果调原型或温度。它检验另一个表示能否读出计划身份，
不能代替人工确认目标语义已经实现。

## 后续执行时应保留的记录

若另外启动新的生成修复验证，须先冻结新提示、逐模板语义解释、
模型版本、采样参数、样本与请求上限。每个计划位置保留第一次完整输出，
不以 AMR 覆盖或分类正确作为补样条件。

评估顺序应为：文本语义实现核验 → 冻结解析结果 → 符号读出 →
等频候选顺序比较。原句和复述均保留全部计划分母。
在符号身份未稳定前，扩大序列模型或训练 CRF/LSTM 没有得到本轮证据支持。
