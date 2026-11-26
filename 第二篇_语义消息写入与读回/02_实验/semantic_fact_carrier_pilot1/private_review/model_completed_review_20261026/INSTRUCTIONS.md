# 已完成模型评审

facts.csv为R0严格语义标签；pairs.csv为实际表达的配对保留标签。
facts_expressed_intent.csv为R1事后表达意向口径的完整副本。
quality.csv及QUALITY_DECISIONS.json记录逐版本1—5自然度评分和理由。
REVIEW.xlsx可以筛选；逐条评审.md按组排列，便于直接阅读。

由模型填写，已看过目标，不是独立盲法或真人评审。human_attestation与
independent_attestation均为false，原reviewer1/2材料不变。
本轮复用既有语义标注并逐条重读自然度，不能当成第二名独立评审者。

四字段证据start从0开始，end为右开；quote逐字等于原文区间。
未知状态保留unknown、证据[]。clear仅表示文本及角色物品可读。
配对yes判断原句实际表达是否保留，允许忠实保留原句的不确定性。
自然度分独立于目标符合度；4分为轻微生硬或冗余，5分为自然连贯。
第28组本轮给两版4分，是自然度细化，未改变历史语义标注或合同。

本目录含封存生成文本，仅供本研究内部查看，不进入公开复现包。
不要把此目录交给真人回收程序并绕过身份声明。
