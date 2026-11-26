# 真人监督与独立拒绝校准：修改交付

2026-10-26。方案、补充评审包、监督接口、四组隔离和独立阶段入口已实现。
目前真人有效提交0；新事实模板、核心匹配器及图分数未封存，故新训练、
新拒绝阈值和效果复评均未执行。旧attention22.97%、gate28.93%及0/12
完整恢复保持原身份，不能用准备工作宣称性能改善。

| 修改 | 实际完成情况 |
|---|---|
| 真人事实、背景、unknown | 两套空白包；每人192全文事实/事件＋96配对＋1320候选 |
| 重复和漏项 | 真实事件先独立列清单；一个主候选，其余可标duplicate；漏锚点保留 |
| 监督 | 四类事件头carrier/background/duplicate/unknown＋条件ABCD头，接口已实现 |
| 选择目标 | 按不加置信度拒绝的全文原计划身份F1选epoch，额外输出及写入失败计分 |
| 分组 | 12场景train、4validation、4calibration、4development test，全部变体同组 |
| 校准隔离 | 固定checkpoint后仅选择20组拒绝规则；不改权重、温度或epoch |
| 盲预测 | 先封存预测，后独立evaluate加入测试金标签；不读测试标签作预测 |
| 实验状态 | PENDING_HUMAN_RETURNS / NOT_READY；新模型0、新AMR/Embedding调用0 |

监督版本使用载体v2已有24场景192文本，spaCy提取1320共同锚点，固定1/2/3句
范围，不生成新正文或人工补锚点。它与旧12场景的结构簇多尺度复评是不同任务；
不把旧结构分数重新命名为事实分数。当前新核心匹配器仍待实现及语义验证。

事件头对所有融合使用相同40参数接口：事件判断与身份判断分开。
unknown和背景不按计划符号训练身份头；duplicate有实际身份监督，但事件头
须学会不重复输出。此设计尚未证明实际有效。无证据、矛盾或非法核心映射
不能由另一个高分视图抵消；真实图匹配必须在封存新特征前验证这项约束。

四组场景及来源见[SPLITS](SPLITS.json)、[MEMBERSHIP](MEMBERSHIP.json)和
[FREEZE](FREEZE.json)。24场景已被模型开发分析，因此最后4场景只用于
开发留出，不能当作未见数据确认。每组文本数分别96、32、32、32；
每方法3模型配置＋20拒绝规则共23，保留原24预算上限。
4个校准场景不支持可靠风险/FPR保证；权重不称真实后验概率。

17项新测试和5项原融合回归检查已通过，包括真实封存得分上的前后向、未知标签损失隔离、
全缺失/并列擦除、证据校验、重复与漏项、编辑原文拒收、裁决隔离、分组
无交叉，以及临时工程夹具中的完整select→calibrate→predict→evaluate。
夹具用来测试访问和封存行为，不是新实验数据或效果结果。训练仅解析train/
validation标签，校准仅解析calibration，predict不解析任何标签，evaluate
才解析test；校准前后checkpoint SHA相同，修改封存权重会被拒绝。
实际包核验5517项通过，其中5280次锚点/上下文逐字检查；50份历史保护文件
SHA不变，另核对旧72特征与72预测全部封存SHA。见[AUDIT](AUDIT.json)。

入口：[真人说明及ZIP](HUMAN_REVIEW.md)、[冻结协议](PROTOCOL.md)、
[收集状态](COLLECTION_STATUS.json)、[就绪缺口](READINESS.json)。
源码：[标签与全分母计分](../../src/core/semantic_supervision.py)、
[事件／身份头](../../src/core/semantic_multiscale_supervised.py)、
[准备](../../scripts/prepare_semantic_supervision2.py)、
[回收](../../scripts/collect_semantic_supervision2.py)、
[独立阶段执行](../../scripts/run_semantic_supervision2.py)。

没有填写真人答案或声明，没有发送包给其他人，没有启动新GPU或付费调用。
当前可继续的输入是真人独立返回及分歧裁决；消息恢复、ECC、P2确认仍为
NOT_EVALUATED。准备和工程实现完成与研究闭环完成分别记账。
