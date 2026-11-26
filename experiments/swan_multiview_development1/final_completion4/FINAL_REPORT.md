# S8 全量独立确认：confirmation4

状态：`confirmation_complete`。
用户明确取消时间截止限制；同一运行已按最终实际结果收口。此前归档保持原SHA。
S8、550篇及五条件冻结；生成输入合格203/250，47篇失败保留在分母。
没有新增生成调用，没有复用旧检测cache或阈值。
方法为P0_raw、P0_strict和S8；整体重新经验校准，校准不使用测试集。

全量8250条检测口径结果和独立校准已完成；本地数值重放通过。
三项预定判据：{"human_fpr_5conditions_bonferroni99": false, "positive_and_human_completion80": false, "positive_improvement": false}。
预定门未全部通过，不能主张可用恢复成功。
逐条件TPR、生成/人类FPR、置信区间、全分母与完整子集、弃权和阈值见[数值报告](REPORT.md)、[结果](RESULTS.json)和[校准](CALIBRATION.json)。

![独立确认指标](confirmation.png)

CUDA就绪门：{"exact_replay": true, "vram_under80": true, "time_budget": true}；保守投影30.12小时。

结论仅适用于冻结生成批次与历史WikiText参考；不声称普适人类误报保证、独立语义质量验证、正式conformal保证或原预注册成功。
协议与授权见[执行协议](EXECUTION_PROTOCOL.md)。本身份关闭，不自动启动后继实验。

时间策略以[TIME_POLICY_AMENDMENT.md](TIME_POLICY_AMENDMENT.md)为准。原48小时CUDA就绪门仅为启动时的历史记录，不是本次最终运行截止。冻结输入、检测与校准代码、候选和三项性能门均未改变。

终态核验确认本任务的远程队列与两项守护均已退出或停止，它们的自动启动与自动重启均已关闭。记录见[REMOTE_AUTOSTART_CLOSURE.json](REMOTE_AUTOSTART_CLOSURE.json)。
