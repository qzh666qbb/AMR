# 事实载体小试：真人核对交付

本批96条原句＋96条复述已封存；事实写入、复述保留及载体门尚未得到
真人验证。两套标签全部空白，每位评审者完成192项事实核对＋96项配对
保留核对，共288项。请先完成事实任务，再打开配对任务。

## 评审者材料

- [评审者1压缩包](private_review/reviewer1.zip)
- [评审者2压缩包](private_review/reviewer2.zip)
- [评审者1填写说明](private_review/reviewer1/INSTRUCTIONS.md)
- [评审者2填写说明](private_review/reviewer2/INSTRUCTIONS.md)

压缩包只包含该评审者的CSV、索引、说明和空白身份声明，不含管理员键、
计划符号或目标事实。两位真人独立完成，不互看，不用LLM代填。
角色与物品是公共核对范围，不是答案；未明确表达的事实填unknown。
事件发生状态要有明确证据，不能只凭动词过去时或将来时推断。

facts.csv每行记录实际发送者、接收者、物品、状态、可读性、明确状态、
质量及四字段精确字符证据；pairs.csv每行判断源文实际事实、明确状态
及事件次序是否保留。缺失、未知或错误行都保留。精确格式以包内说明为准。
reviewer.json填写真实评审代号、带时区完成时间及真人/独立声明；无需实名。

材料含封存生成文本，仅用于本研究，已被gitignore排除；公开材料仅含
聚合结果、SHA、协议、脚本与版本。交回评审者目录，保持原ID及文本不变。
不要向评审者提供private_review/admin或实验计划/预测。

## 管理员回收

将完成目录放回private_review/reviewer1、reviewer2，再运行：

```bash
.venv-swan-positive/bin/python scripts/collect_semantic_fact_carrier_reviews.py collect
```

使用此隔离入口；不直接运行生成脚本中的原始collect子命令。
隔离入口保留冻结计分逻辑，将管理员键放在外部工作目录；如有分歧，
private_review/adjudicator只生成无键的裁决材料，由第三位真人独立填写。
不自动将unknown转为yes。

回收将核对完整分母、独立真人声明、精确证据、原文未改及分歧裁决。
门限已在生成前冻结，见[协议](PROTOCOL.md)：写入、复述保留各至少90%，
按24场景配对bootstrap的95%区间下界各至少80%。逐符号结果及擦除另报；
复述保留可以忠实保留错误原句，因此另列复述目标符合度。

当前空白包回收校验为INCOMPLETE_OR_INVALID；580项缺失校验提示属于
“两个声明/时间未填＋576任务行未填”，不是样本质量失败结论。
实际标签完成、裁决及统计前，human_gate始终NOT_EVALUATED。
载体门通过只允许进入事实/分类层准备，不能当作盲恢复成功。
