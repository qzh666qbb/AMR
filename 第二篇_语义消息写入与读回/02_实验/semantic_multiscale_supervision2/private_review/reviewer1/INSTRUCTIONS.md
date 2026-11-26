# 独立真人事实、背景与候选标注

这是事实载体 v2 的补充监督包。全部答案空白；由真实评审者独立填写，
不使用模型代填，不互看，不查看模型开发评审或计划答案。正文仅用于授权研究。
公共角色和物品不说明文本已经实现了事实。无需实名，但声明须真实。

先完成 facts.csv 的实际事实和全文事件清单，再填写 candidates.csv，最后 pairs.csv。
facts/pairs 原有字段沿用原冻结规则；新增 events_json 和 inventory_status。
每个文件和字符索引均使用同一份真实完整文本，不能改原文、ID、锚点或上下文。

1. facts.csv：sender、recipient、object 填文本实际实体或 unknown。
transfer_status=completed/planned_not_occurred/other/unknown。completed 必须明确完成并收到；
planned_not_occurred 必须由叙述者明确当前确定计划及尚未发生。时态、转述、预留不足。
readability=clear/unclear/contradictory/unavailable；explicit_status=yes/no/unknown；
quality=1/2/3/4/5/unknown。evidence_json 为四字段字符证据对象，unknown 字段证据 []。
notes 必填。pairs.csv 的三项保留判断为 yes/no/unknown，双侧证据及 notes 必填。
原句写错但被忠实复述可判断保留；不按目标纠正。

2. 在同一 facts 行填 inventory_status=complete/unknown/unavailable，
events_json 为全文实际事件数组。不要只抄候选，名词化和漏候选也必须列出。
没有事件可填 []；无法保证清单完整填 unknown。事件结构见 SCHEMA.json。
每事件有本段局部 event_id、主谓词的逐字 anchor、meaning、kind、
sender/recipient/object/transfer_status、readability、explicit_status、
四字段 evidence、background_reason 和 notes。
kind=carrier/background/unknown。carrier 是实际完整合同事实；全文若另有真实载体仍须列出。
background 必须根据实际不同活动/对象/角色给正面依据，不能因模型未匹配或事实不清楚判背景。
合同有关但缺证据、矛盾或无法定位的事件用 unknown；不强制 ABCD。
将同一转移的计划、完成/尚未发生证据绑定为同一事件，标一个主要谓词 anchor；
确实不同的转移事件分别列出。背景活动也列出。证据字符区间从0开始、左闭右开，
quote 必须逐字等于 text[start:end]。背景未知的转移字段填 unknown，证据 []，readability=unclear。

3. candidates.csv：fact_item_id 对应完整 facts 文本。这里只标预先提取的共同动词锚点。
kind=carrier/background/duplicate/unknown；event_ids_json 填本段清单的 event_id 数组。
carrier 必须与独立事件清单的主 anchor 完全相同，一事件至多一个 carrier 候选；
同一载体的附属/重复观测填 duplicate，仍绑定同一事件。背景链接背景事件。
多个可能事件或无法判定填 unknown，可用 []，不能猜负类。
evidence_json 是含此候选锚点的逐字证据数组；notes 解释对应关系。
事件没有任何候选不要补锚点，它将记为漏提取并保留在分母。

最后填写 reviewer.json 的真实代号、带时区完成时间和三个声明 true。
两名评审的分歧由第三名真人另包裁决，不自动投票或把 unknown 改成通过。
每人192全文事实/事件、96配对，以及本包列明数量的共同候选。admin 文件不在本包内。
