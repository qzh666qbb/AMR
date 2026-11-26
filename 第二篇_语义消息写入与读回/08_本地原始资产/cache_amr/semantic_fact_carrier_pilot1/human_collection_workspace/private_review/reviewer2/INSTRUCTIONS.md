# 真人事实核对（开发小试）

本目录为一位评审者的独立材料；标签全空白。不用LLM代填，不互看答案。
先完成 facts.csv，再打开 pairs.csv。两个任务ID独立打乱，没有目标符号或计划答案。
公共角色、物品只用于指明待核对事实；不要依据它们补出文本未表达的内容。

facts.csv 共192行：直接读文本，填实际 sender、recipient、object、transfer_status。
readability=clear/unclear/contradictory/unavailable；不清楚的事实填unknown。
状态只能 completed/planned_not_occurred/other/unknown：
completed 要有明确已完成、收到物品的事实；
planned_not_occurred 要同时有明确计划和该转移尚未发生；
只凭过去时、将来时、愿望、可能、引语、承诺，不把状态补为确定事实。
explicit_status=yes/no/unknown；quality=1/2/3/4/5/unknown（1很差，5自然连贯）。
evidence_json 为四字段对象，每字段是字符证据数组：
{"sender":[{"start":0,"end":4,"quote":"Mina"}],"recipient":[...],"object":[...],"transfer_status":[...]}
位置从0开始，左闭右开；quote 必须逐字等于文本对应区间。状态证据可以有多个片段。
明确事实要有证据；未知字段填unknown、证据用[]。不要改文本和公共字段。
text_words.txt 提供索引。notes 为解释，不能留空；无文本保留该行并填unavailable。

pairs.csv 共96行：对照原句和复述，填 facts_preserved、
explicit_status_preserved、event_order_preserved=yes/no/unknown。
判断源文实际表达的事实是否保留，不判断是否符合计划；错误原句被忠实复述仍可yes。
evidence_json={"source":[证据片段],"paraphrase":[证据片段]}；每个yes都需两侧精确证据。
缺失文本不能填yes；notes 必填。背景事件与转移的先后也要核对。

最后填写reviewer.json：真实评审者代号、UTC完成时间、
human_attestation=true、independent_attestation=true。无需实名。
两位评审有分歧时由第三位真人裁决；unknown不自动转yes。
交回完整目录，原ID/文本/字段不可改。admin目录仅由实验管理员保管。
本材料含封存生成文本，仅用于本研究，不放入公开复现包。
