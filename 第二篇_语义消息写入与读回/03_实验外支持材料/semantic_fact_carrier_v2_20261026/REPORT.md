# 事实载体 v2：新批执行与模型开发核验

2026-10-26。v2新生成96原句＋96复述全部完成。模型按冻结严格状态规则逐条判定原句目标符合96/96、复述目标符合96/96、配对方向/状态/事件关系三项同时保留96/96。模型开发数值门通过，正式真人门未评，当前不能据此声称AMR读出稳定或消息恢复成功。

| 项目 | 结果 |
|---|---|
| 原句目标符合 | 96/96；24场景bootstrap 95%区间 [1.0, 1.0] |
| 复述目标符合 | 96/96；区间 [1.0, 1.0] |
| 配对三项保留 | 96/96；区间 [1.0, 1.0] |
| 四类分组 | A/B/C/D原句与复述各24/24；擦除0 |
| 完全相同的复述 | 13/96，即 13.54% |
| 表层token序列相似度 | 均值 87.78%；中位数 91.04%；仅描述改写幅度 |
| 模型质量均值 | 原句与复述均 4.0521/5 |
| 真人确认 | 0；两套192事实＋96配对空白包保留 |
| AMR / Embedding / 盲恢复 | 新调用均0；尚未评估 |

v2修复让叙述者直接确认当前计划与未交付；完成类直接确认实际交付和接收。这批复用v1的24个开发场景，各符号新生成一次，没有重采样、剔除或补样。它验证同场景提示修复，不能充当未见场景确认。

模型先读不含当前目标的打乱文本，填写192条实际事实和96条配对，封存逐字字符证据后再对齐目标。模型成对阅读且已接触v1场景与字母表；没有独立性或真人身份。unknown、缺失和拒绝保留全分母。区间使用冻结的24场景配对bootstrap、10000次、seed=20261026、排序第250/9750个值。全成功数据给出的[1,1]是经验bootstrap退化，不代表总体正确率确定为100%。

需要保留三个限制：13组复述逐字不变，其余总体改写也很轻；第25组存在不合常识的背景动作，两侧忠实保留；第21组缺少两个背景活动之间的明确同时关系，属于写作要求偏离，载体事实本身明确。另有5组叙述时态或次要代词问题，质量分已下调。这些开发附项不追溯改写冻结数值门，更不能把本批称为强复述鲁棒性验证。

精确字符串核对发现原封存附注误把第3组也记为完全相同；该组实际删除一个冠词。原判断和SHA保留，附项计数显式改按字符串比对的13组报告。

192个请求回执均完整，不确定请求0；生成用时71.10秒。实际用量46265输入、9977输出tokens，按当日峰时费率估算上界$0.0258519，实际账单未查询。生成审计51项通过，672个来源SHA核验；v1保护清单64文件全部未变。本模型评审不发新provider请求，正式真人评审文件未代填。

后续分层输入与代码准备见 [事实层准备](../../experiments/semantic_fact_carrier_pilot2/FACT_LAYER_PREPARATION.md)。原始完整PENMAN须保留名字属性、否定、计划范围、角色方向与时间关系。现有只保留概念与ARG边的特征投影不能直接作为该事实层的充分输入。通过正式载体门后，先固定载体位置比较实际文本事实、原图和独立修订图；单符号稳定后再另冻全部256四符号消息的盲恢复。

入口：[冻结协议](../../experiments/semantic_fact_carrier_pilot2/PROTOCOL.md)、[模型聚合结果](MODEL_RESULT.json)、[生成审计](../../experiments/semantic_fact_carrier_pilot2/AUDIT.json)、[逐条模型评审](../../experiments/semantic_fact_carrier_pilot2/private_review/model_review/逐条评审.md)、[模型评审包](../../experiments/semantic_fact_carrier_pilot2/private_review/model_review_completed.zip)、[真人包1](../../experiments/semantic_fact_carrier_pilot2/private_review/reviewer1.zip)、[真人包2](../../experiments/semantic_fact_carrier_pilot2/private_review/reviewer2.zip)。逐条材料和原文只留private，不纳入公开复现包。


后续准备已落盘：192条无目标解析输入与独立修订核对模板，以及12项逻辑测试通过的逐层归因模块。只读GPU检查确认Linux、RTX3090、CUDA可用和9个解析器/tokenizer文件SHA一致；未加载解析器，不等于后续worker已就绪。v2真人回收入口复用已通过2项隔离测试的程序，未执行真人收集。详细见 [真人说明](../../experiments/semantic_fact_carrier_pilot2/HUMAN_REVIEW.md)、[事实层准备](../../experiments/semantic_fact_carrier_pilot2/FACT_LAYER_PREPARATION.md)、[只读GPU检查](../../experiments/semantic_fact_carrier_pilot2/GPU_READ_ONLY_PROBE.json)、[执行收口](CLOSEOUT.json)。实际图读出器、新匹配器与解析worker仍未实现/冻结/执行，后续需正式载体核验结果再形成执行版本。本次关联文档与交付SHA见 [收口核验](VALIDATION.json)。
