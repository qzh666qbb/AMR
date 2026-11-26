# 语义写入—解析—分类的模型辅助分层审查

2026-10-25。已审查原封存的 12 条样本；本轮发现 7 条明确写入合同不符、4 条原图存在明确语义错误，分类阶段的独立责任仍未裁定。两类问题重叠 3 条，不能把计数相加。这些是单助手的事后解释，不能替代真人确认，也不能估计总体错误率。

## 输入与判定依据

样本固定为四个符号各一条原模型正确、错误、擦除，共 12 条，覆盖 9 篇和 12 个模板。载体整句、原段落、目标合同与原 parser 记录来自既有三方包；抽样中的“模型正确”只表示预测命中计划标签，不表示语义写入成功。原句级 parser 仅收到载体，未收到整段上下文。

判定分别使用原文字符证据、目标角色/姓名合同、原图规范方向三元组。逐条证据与不确定性见[完整样本册](private_review/MODEL_COMPARISON_SAMPLES.md)。输入身份由既有 SHA manifest 校验，完整源包在本轮前后逐文件哈希一致。本轮聚合可由 [RESULT.json](RESULT.json)、私有 CASE_INDEX 与 audit 复核。

## 分层结果

| 维度 | 本组结果 | 解释 |
|---|---|---|
| 写入 | 7 条明确合同不符 | 疑问类别/作用域、topic 与执行者混淆，或必需姓名缺失 |
| 写入 | 1 条在检查要求内支持 | 请求、礼貌及内容 domain 相容；不证明全模板或解码 |
| 写入 | 4 条不确定 | 抽象 V 缺少 sense，或内嵌 wh 与码本直接未知节点不易等同 |
| 原图语义 | 4 条明确错误 | 非人部件误成人/事件、材料误为感觉、性质或 degree 错接 |
| 原图语义 | 7 条核心可接受 | 未发现高把握错误；不代表全图真人确证 |
| 原图语义 | 1 条本体待定 | 撤去无充分依据的 city 类型，保留实体类型不确定性 |
| 原冻结通道 | 1 条严格无效 | 原 deserialize warning 保留；不因新图有效解除 |
| 修订候选 | 4 条明确错误修订、1 条保守泛化、7 条保留原图 | 12/12 格式及范围检查通过 |
| 分类 | 12 条 UNRESOLVED | 修订图没有调用原冻结神经分类器重算 |
| 真人 | 0 条确认、0 条修订 | 原两位评审者表单及声明均保持空白 |

## 可定位的故障与解释边界

写入方面，参数疑问与是否疑问不同；在请求中担任执行者也不等于请求内容的 topic。必需姓名的字符级缺失可直接由文本与合同核验。这些问题发生在文本/合同接口，修正图中词义无法补回未写入的目标关系。解析方面，家具转盘部件被误拆为人名与事件，材料被误解为感觉谓词，以及性质和比较 domain 的错接，均有具体词组与原图三元组证据。修订只针对这些证据，未用目标图强行补上角色或姓名。

官方 [AMR Questions](https://github.com/amrisi/amr-guidelines/blob/master/amr.md#questions)规定嵌入 whether 可用 truth-value 与 polarity-of；某些嵌入 wh 可使用名词/反向角色。因此不能把“内层没有 amr-unknown”单独认定为解析故障。[Core roles](https://github.com/amrisi/amr-guidelines/blob/master/amr.md#core-roles)说明 ARG 编号依赖具体 predicate sense；抽象 V 未固定 sense 的差异要保留不确定性。[Degree](https://github.com/amrisi/amr-guidelines/blob/master/amr.md#degree)用于核对比较的 domain、attribute 和 degree；本轮引用规范的检索字节 SHA 与摘录存于私有 AMR_SPEC_REFERENCE.json。这些规范判断依据一份官方来源，未取得第三位标注者的独立语义验证。

## 逐条索引

| 样本 | 写入 | 原图语义 | 图处理 |
|---|---|---|---|
| [27ffe4d7545f](private_review/cases/27ffe4d7545f/MODEL_COMPARISON.md) | 明确合同不符 | 核心意义可接受 | 保留原图 |
| [3881c48cf6c6](private_review/cases/3881c48cf6c6/MODEL_COMPARISON.md) | 待定 | 核心意义可接受 | 保留原图 |
| [493d125709ba](private_review/cases/493d125709ba/MODEL_COMPARISON.md) | 明确合同不符 | 明确语义错误 | 修订明确错误 |
| [72105a210775](private_review/cases/72105a210775/MODEL_COMPARISON.md) | 检查范围内支持 | 核心意义可接受 | 保留原图 |
| [821b0c2efbfb](private_review/cases/821b0c2efbfb/MODEL_COMPARISON.md) | 明确合同不符 | 明确语义错误 | 修订明确错误 |
| [bbc93ad5ca59](private_review/cases/bbc93ad5ca59/MODEL_COMPARISON.md) | 明确合同不符 | 实体类型待定 | 保守泛化类型 |
| [bdc6fe89b973](private_review/cases/bdc6fe89b973/MODEL_COMPARISON.md) | 待定 | 核心意义可接受 | 保留原图 |
| [c665dc51662c](private_review/cases/c665dc51662c/MODEL_COMPARISON.md) | 待定 | 明确语义错误 | 修订明确错误 |
| [cbfa81c320ae](private_review/cases/cbfa81c320ae/MODEL_COMPARISON.md) | 待定 | 核心意义可接受 | 保留原图 |
| [cecda439c5fb](private_review/cases/cecda439c5fb/MODEL_COMPARISON.md) | 明确合同不符 | 明确语义错误 | 修订词义与结构 |
| [d7f91df3271f](private_review/cases/d7f91df3271f/MODEL_COMPARISON.md) | 明确合同不符 | 核心意义可接受 | 保留原图 |
| [dcf01350af2e](private_review/cases/dcf01350af2e/MODEL_COMPARISON.md) | 明确合同不符 | 核心意义可接受 | 保留原图 |

## 分类归因仍缺少的对照

同一冻结分类器对原图与修订候选图的成对评分，才能测试明确图修订能否改变读出。即使修订后标签改变，也不能据此自动确认文本已经满足写入合同，或证明修订图是独立语义金标准。本轮只完成已授权的本地意义审查与候选图整理，没有运行该对照，没有新 parser/provider 调用或后台实验；原 readout1 No-Go 不变。

## 校验与复核

候选通过 PENMAN/AMR 模型角色、root、变量唯一性、连通性与 roundtrip；证据字符范围、姓名在输入内、相关 degree domain 唯一性及原图/目标三元组引用均已检查。这只确认文件可处理、证据引用准确，不能代替语义裁决。公开摘要与校验入口不含封存全文；private_review 含原始文本、原图与逐条候选，已被 gitignore 排除。

```bash
.venv-swan-positive/bin/python scripts/build_semantic_triplet_model_review.py --verify
```
