# SWAN短长度/边界压力验证：完整图恢复审计版

日期：2026-10-14。

本轮沿用[原后续计划](../swan_elastic_length_boundary1/PLAN.md)的全部输入、
长度层、固定标点变体、calibration规则和统计门限。新增上游图恢复日志
绑定，执行修正见[修正记录](../swan_elastic_length_boundary1/AMENDMENT_PARSER_AUDIT.md)。
原运行在192/1000条calibration后停止，保留partial而不恢复其成功状态。

本轮输入JSONL与原运行字节相同：1000短calibration、1000独立test、5214行
既有/标点压力输入。Bank、模型、detector、$K=3$及评分参数不变；
原calibration保持冻结，新制品补1000条短文本桶。测试及攻击不进入拟合。

外置`parser_recovery_audit.py`不改变beam选择或AMR输出，逐Span保存全部
尝试beam的warning/error及选中beam。缺绑定则停止，选中beam有ERROR则
保留全分母，但联合工程Go为false。这不把格式修复等同于语义正确。
原长文本calibration缺上游恢复审计，此历史限制仍明确保留。

真模型等价核对：108个固定Span的插桩/未插桩AMR逐字相同；固定16篇
原partial的统计量差值均为0，检测单元数相同。证据见
[`RECOVERY_EQUIVALENCE.json`](../swan_elastic_length_boundary1/RECOVERY_EQUIVALENCE.json)。
相关25项自动化测试通过。

任务名：`swan-elastic-length-boundary-audited2`；持久化使用Supervisor和flock。
缓存为`build/length_boundary_audited_v2.db`，不复用无上游审计的旧缓存。
进度见`HEARTBEAT.json`，日志见`RUN.log`、`STDERR.log`。
全部检测与自动无模型审计完成后产出`results/RESULT.json`、
`results/REPORT.md`、`AUDIT.json`。失败不改样本、参数、阈值或门限。

阶段1–3已完成：补短Null→固定压力测试→Go/No-Go，完整结论见[`CLOSEOUT.md`](CLOSEOUT.md)。
后续边界改版/消融/正常长度新cohort必须由该结果和数据资格决定，
不恢复旧失败生成或certificate路径。

执行补充见[`FOLLOWUP.md`](FOLLOWUP.md)：全量及独立Supervisor收尾均已完成，
`AUDIT.json`和`COMPLETION_AUDIT.json`为pass，`DECISION.md`为联合工程No-Go。
新FPR10/1000、单侧95%上界1.6903%；baseline26/30、既有攻击17/30、
五变体最坏条件存活0/26；24个选中beam ERROR。评分实现、样本和门限均未改变。
