# 后续执行与当前局限

2026-10-14。全量冻结评估、两套审计与结果收口已完成，最终联合工程No-Go。
本文保留执行时诊断及后续顺序，最终结果见[`CLOSEOUT.md`](CLOSEOUT.md)：
旧/新短FPR16.8%/1.0%，新baseline26/30、既有攻击17/30、五变体最坏存活0/26。

## 已观察的工程问题

2026-10-13T18:23:03Z，短calibration为368/1000，journal已写2394条Span。
其中两个选中beam记录amrlib ERROR：

- `3d9eccf34aea1bde0cc5630a64100a46dff3732c54362c64f33ef9dfdd1b2113`
- `667dfc44b64d2a0b1363c7c58520ae2fe2200c62baaf6e04a8bead650cf28d0e`

内容为`Initial node constructed when triples not empty, ignoring token.`。
执行时已触发本轮预声明的联合工程No-Go；最终仍完成全部冻结检测和统计，
24个唯一Span的选中beam有ERROR。未删Span、换样本或改变beam选择。
图合法与round-trip通过不代表语义正确。

冻结输入的零模型边界检查：

| 既有30篇开发正例条件 | 仅一个候选Span | 其他 |
|---|---:|---|
| 原文、全分号、两两分号 | 0/30 | 29篇12条候选边、1篇15条 |
| 全逗号、换行、空格 | 每条件29/30 | 另一篇3条候选边 |
| 既有句界改写 | 1/30 | 唯一组`c4-validation-252` |

独立Null在逗号/换行/空格条件下每条件370/1000仅一个候选Span。
这些是候选格事实，不是检测结果或因果归因。换行和空格文本在cache
normalize后相同，共享推理结果；五个条件仍按原文档计算相关分母。

## 执行顺序

1. 已完成1000短calibration、1000独立test和5214行既有/固定压力输入。
   原detector、Bank、Parser、参数和alpha保持冻结。
2. 原任务自动生成RESULT、REPORT和AUDIT。独立Supervisor收尾任务
   `swan-elastic-length-boundary-audited2-finalize`已在全量完成后只读验证
   原/新calibration、长桶不变、Span/cache/选中beam图SHA、恢复日志及
   联合工程门，已产出`COMPLETION_AUDIT.json`与`DECISION.md`，两任务正常退出。
   收尾异常保存`FINALIZATION_FAILURE.json`，不自动重跑或改分数。
3. 全量审计后结果同步本地，冻结门限裁决已更新EL03、总体规划、
   部署手册及任务清单。工程No-Go与统计FPR结果分别报告。
4. 先诊断上游恢复ERROR和候选边界缺口。解析输出、拒识或边界算法一旦
   改变，必须冻结新detector版本并重新校准整个流程；旧开发样本只做诊断。
   hard-only/soft-lattice及结构分数消融各自校准、各自报告独立FPR和耗时。
5. 新正常长度正例需来源独立、100–220词、严格注入和独立质量资格。
   在上述门通过后才盲测；不把30篇开发资产或单篇126词case当作正式确认。
   付费生成先有具体预算，旧失败生成与certificate任务继续封存。

完整门限沿用PLAN.md；本附录未改任何统计或解析质量门。
收尾代码不在冻结检测实现中；新增3项异常审计测试在本地和远端均通过。
原25项检测相关测试结果继续保留。
