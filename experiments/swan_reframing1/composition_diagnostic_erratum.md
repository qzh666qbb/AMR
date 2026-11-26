# 人工组合图证据边界修订

证据类固定为`synthetic_scorer_diagnostic`。
涉及`swan_amr_composition_decomposition1`与`swan_amr_precision_recall1`。
原始summary、checkpoint、分数、统计及审计标签均保留。

构造对象是D：对两个保存raw图重命名变量后添加multi-sentence根和
:snt1/:snt2连接，再通过T规范化形成评分输入。新增的连接也属于图结构；
“不增加语义边”的旧说法不能被理解为完全未改变输入图。
它与真正的`T(R(合句文本))`是不同对象，不是gold AMR，也不是自然文本
在parser不变条件下应有的反事实图。

108个已接受目标，原候选T(R(s))的F1中位数为0.8197，人工D条件为
0.4502，保存的真实合句候选为0.5200；目标green为108/108、0/108、
8/108。D相对组成图的文档级F1差中位数−0.3889，30/30为负。
这些数值说明S2Match对该人工扩大图输入的作用域敏感。

独立分量诊断保存的F1中位数为0.8197、0.4488、0.5157；
与上一诊断小幅不同，因为这是另一组已保存的随机匹配观测，不能混用
为同一个逐项恒等式。该诊断D的precision与recall中位变化为−0.5048、
−0.1123，是软图匹配量。没有证明recall等价或目标语义完全无损。

`composition_dilution_only`和`precision_normalization_dilution_supported`
仅为原文件中的历史标签；当前解释不允许“真实攻击已由归一化主要解释”
或“真实parser变化不是必要条件”。真实重解析相对D在25/30文档上升，
也不识别真实文本中parser的单独效应。

任何后续新cohort上的D实验都只能放附录实现检查，不进入H1--H3，
不用于纳入、阈值、边界选择或ASR。真实表示分析必须使用新最终集上的
R(s)、T(R(s))与固定B，并先通过H2、盲质量及独立FPR门。
