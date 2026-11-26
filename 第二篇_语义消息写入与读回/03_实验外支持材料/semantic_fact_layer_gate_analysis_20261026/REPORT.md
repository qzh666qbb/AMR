# 192条pending与原AMR空值的原因

已核对执行REPORT、192条ROWS.csv、输入准备脚本、批量执行脚本与归因函数，
并完成6组人工构造的条件对照。直接触发192条“待真人确认”的条件是调用者
固定传入`text_human_confirmed=False`；函数在检查图事实之前立即返回。
原AMR为空是另一项未完成输入，其原因是解析环节从未执行。

## 真实记录与判断路径

192条记录包含96原句与96复述；`human_text_confirmed=False`、
`raw_graph_present=False`、`revised_graph_present=False`均为192条。
`confirmed_failure_layers`全空表示未形成确认归因，不能解释为没有失败。

执行器[第121—131行](file:///Users/bytedance/AMR/scripts/run_semantic_fact_layers_v2.py#L121-L131)
固定传入三项确认标记为False。归因函数
[第52—54行](file:///Users/bytedance/AMR/src/core/semantic_fact_layers.py#L52-L54)
首先检查真人文本确认，立即返回`PENDING_TEXT_CONFIRMATION`。
图事实缺失的判断位于
[第60—62行](file:///Users/bytedance/AMR/src/core/semantic_fact_layers.py#L60-L62)，
本批192条均不会走到这个分支。

## 原AMR为何为空

准备脚本[第39—50行](file:///Users/bytedance/AMR/scripts/prepare_semantic_fact_layers_v2.py#L39-L50)
主动初始化`original_penman`、`original_graph_facts`、独立修订图/事实和
两路分类预测为None。后续执行器读取的仍是这个封存的pending表，
没有调用AMR解析器、没有图转事实步骤，也没有运行新的图分类器。
因此原AMR空值表示“尚未生成”，并非192次解析全部失败。

归因函数只消费四字段事实映射与分类输出，不消费PENMAN字符串。
函数中的`raw_graph_available`实际检查`raw_graph_facts is not None`；
CSV中的`raw_graph_present`则检查`original_penman`是否非空，两个字段
代表不同阶段。仅获得原AMR全文还不能完成比较，仍需从图独立读出
发送者、接收者、物品与状态，以及对应符号预测。

## 条件对照

以下为人工构造的逻辑输入，未改真实真人标记、未生成AMR，不算实验性能。
通过行级执行追踪确认前两组未到达图缺失判断。

| 文本已确认 | 图事实存在 | 图事实独立确认 | 修订已独立确认 | 返回状态 |
|---|---|---|---|---|
| 否 | 否 | 否 | 否 | PENDING_TEXT_CONFIRMATION |
| 否 | 是 | 是 | 是 | PENDING_TEXT_CONFIRMATION |
| 是 | 否 | 否 | 否 | PENDING_RAW_GRAPH |
| 是 | 是 | 否 | 否 | PENDING_RAW_GRAPH_FACT_CONFIRMATION |
| 是 | 是 | 是 | 否 | PENDING_INDEPENDENT_REVISION |
| 是 | 是 | 是 | 是 | LAYER_COMPARISON_COMPLETE |

6组结果全部符合预期；详见[条件对照与执行行记录](PROBES.json)。
由此确认：即使图事实齐全，文本确认标记为False仍会返回同一个pending；
若真实文本确认完成但图事实缺失，才进入`PENDING_RAW_GRAPH`。

## 工程结论

当前函数的提前返回符合既定确认规则。批量脚本的能力止于读取封存模型
事实和调用门控函数，尚未接通“文本→原AMR→图事实→独立修订→分类”链路。
12项测试验证了归因与门控规则，不能验证这条尚未接通的真实链路。
此前“192条输入执行完成”仅指校验与函数调用完成，完整图层诊断完成仍为0。

这个执行版本还在
[第74—79行](file:///Users/bytedance/AMR/scripts/run_semantic_fact_layers_v2.py#L74-L79)
明确拒绝新增真人结果，因此真人回收完成后也需要另立绑定真实标签的新版本。
后续需要接入实际核验标签、Linux CUDA解析worker、保留完整PENMAN的图事实
读出器、独立图核验/修订与两路分类输出，才能计算解析损失和分类错误。
目前两项错误率保持null是正确口径。

真实输入、ROWS.csv、原执行报告和源代码均未修改；本次没有解析或provider调用。
证据入口：[分析结果与来源SHA](RESULT.json)、[条件对照](PROBES.json)。
