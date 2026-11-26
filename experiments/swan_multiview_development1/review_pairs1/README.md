# 对应审核说明

本包含一个旧来源、七种条件的169个池化预测对应。`reviewer_A.tsv`与`reviewer_B.tsv`内容相同且标签为空，交给两名审核者独立填写。方法名、模板分数、聚合统计量和权重已隐藏；`private/method_key.json`仅用于审核后回连，不交给盲审者。

先只判断待测文字中的支持关系：

- `same_fact`：两个现有片段是否表达同一事件/事实，填true/false/uncertain。
- `event_faithful_to_support`：AMR事件描述是否忠实于事件所属文字，填true/false/uncertain；区分模型自己提错与对齐器配错。
- `candidate_supports_event`：候选文字是否足够支持该事件，填true/false/partial/uncertain。
- `fact_id`：同一条待测记录内给同一事实统一编号；事实身份按角色、否定、数量、时间与条件判断，共享实体不能代替同一事实。
- `contradiction_type`：role/negation/number/time/condition/other/none。
- `reviewer_id`填写审核人标识；完成后将`label_status`改成reviewed，备注说明歧义或遗漏。

两人先独立完成，再统计一致率并讨论分歧，不用检测器分数裁决。

这个包只含各方法提出的对应项，不能据此计算对应recall。需另遍历完整待测文本，补全部事实和可用支持区间，包括无事件名词结构、漏提取和未匹配事实，才形成E1/E2的完整金标。源事实保留和水印载体保留另用原文/生成记录审核，不能从本包的相似描述直接推断。
