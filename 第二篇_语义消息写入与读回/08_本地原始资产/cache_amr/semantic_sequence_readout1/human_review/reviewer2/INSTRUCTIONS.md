# 独立人工盲评

当前包内答案全部空白。两位真人独立完成，不用LLM代填、不互看、不查看对照键或实验结果。
填写 reviewer.json 中真实评审者代号、完成时间与 human_attestation=true；不需要提供实名。
CSV里的文本和图仅用于授权研究，不对外转发；复制评审者目录时不要复制admin目录。

1. semantic.csv：匿名图是待实现的意义。检查载体是否实现该意义，给
semantic_preserved=yes/no/unknown、role_direction、unknown_role、name_coreference、
nested_event、speech_act同样取yes/no/unknown，并写依据。仅判断显式目标要求，
不凭出现的关键词判定。空槽也必须评审，按no或unknown保留。
2. paraphrase.csv：只看源载体和复述段落，判断原意及疑问/请求是否保留。
semantic_preserved=yes/no/unknown；如果唯一定位对应主要动词，填写
phrase为全文中唯一精确子串，predicate为其中准确动词，status=located；
否则status=unknown/changed/absent，保留行并说明。不看目标图或符号。
3. blind_events.csv：只看段落，独立列出主事件。events_json填JSON数组，
每项含start、end、predicate、meaning。字符位置从0开始，左闭右开，
predicate必须等于text[start:end]。无需凑足8个，也不要将每个附属动词算主事件。
相同文字在不同位置可以是不同事件；同一位置不得重复。无事件填[]，
无法判断status=unknown并写原因。text_words.txt提供字符索引辅助，只作位置查找。

三个任务分别填写，先完成blind_events再查看其他任务；对应ID在各任务间随机化。
不要查看原模板编号、计划符号、源槽位、文档条件或模型预测。
提交完整CSV与reviewer.json后运行自有回收验证入口。
分歧保留给第三位真人裁决；不自动把unknown转成yes。
