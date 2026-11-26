# final1 主分析（无观测预注册）

固定最大 main=500，至少320个基线质量合格文档、200个共同完整配对。
使用全部完整配对，超过200不截断；不足不补抽。推断单位为独立source，
同一 source 不生成多篇。功效依据 ../swan_reframing1/statistical_design.md，
设定真实下降.20、discordance .30–.50；这不是从pilot拟合的效应。

## 主端点及门

| ID | 唯一主端点 | 方向/决策 |
|---|---|---|
| H1 | 条件特异1%经验FPR阈值下 TPR(C0)−TPR(C1) | 单侧下降 |
| H2 | 相同共同cohort、各自阈值下 TPR(C0)−TPR(C2) | 单侧下降且点估计>=.10 |
| H3 | 各自阈值下 TPR(C4)−TPR(C2) | 单侧恢复 |

三项精确 McNemar 检验以有利/不利 discordant 数做单侧二项检验；
无discordance时p=1。Holm校正三个p，家族错误率.05。主张 Gate E
要求 H2 adjusted p<=.05 且差>=.10，同时逐篇 N(C2)=N(C0)。
不把“.10实际效应门”解读成95%区间下界超过.10。
H1或H3不能替代H2；H3的完全恢复可能来自相同输入缓存，是oracle
接口检查，独立证据强度有限。C3为次级控制，不加入主检验家族。

每条件 calibration 选最小观测阈值 t 使 #score>t<=floor(.01*n)；
严格 >，整个同分块均判不检出。分别报告官方公共 t=2.33。
calibration/test 匹配和质量先冻结再看分数。缺失/NaN/parser failure
不排序为低分、不默认red；先列出失败，再按预注册规则停止或降级。
同FPR主结论还要求独立test每条件实际FPR的单侧95% Clopper–Pearson
上界<=.03（目标.01的有限样本容差，不能称FPR恰为1%）。
若实测FPR过门失败，报告结果，禁止根据test再调阈值。
最终共同cohort在主C0阈值下TPR也必须>=.80，否则 Gate B 失败；
这是在所有标签冻结后预注册的整组门，不逐样本筛掉不检出文档。

## 分母和失败

1. allocation全分母：8 pilot、500 main、4000 calibration、4000 test；
   未请求、运行失败、结构失败、质量失败、构造失败逐级列数。
2. baseline cohort：所有通过基线结构和双人质量者，不能由检测决定。
3. intention-to-transform：baseline cohort全体。构造/质量失败记
   “无有效变换”，不能计成功攻击；分别给确认失败与未知检测失败。
4. quality-qualified：条件各自构造+质量合格分母，报告各自结果。
5. 共同配对：C0/C1/C2/C3质量全部合格且恢复校验通过；H1–H3共用。
   C4不重复人工评原文，必须逐字节恢复为已评C0单元。
6. Valid ASR：baseline detected中，构造及质量合格且该条件不检出
   的比例；全baseline detected分母计构造/质量失败为非成功。
   quality-qualified ASR另列，两者不混称。

运行/解析失败率以各条件计划检测数为分母；任何共同cohort出现
parser/S2Match failure，停止确认性主检验并报告缺失边界。
允许保存的完整图/分数离线恢复；禁止重新采样parser修补。
保守缺失敏感性另给效应上下界，不能替代完整配对主检验。
重复文档按分配顺序保留第一篇，后续计身份失败，不补抽。

## 统计呈现

TPR/FPR/ASR 给点估计与双侧95% Clopper–Pearson区间。TPR配对差、
z差和green-rate差用source配对bootstrap（20000次、seed=20260918）
百分位95%区间，同时报告discordant四格表；区间不替代精确主检验。
连续配对差使用单侧精确符号检验：零差去掉但报告数量，不依赖正态。
该连续检验为次级描述，不参与 Gate E，也不据其反向选择主端点。
报告每篇N/G/green-rate/z和条件阈值，另按预注册接受比例两层描述，
不在分层中寻找更有利的主结论。

## 实际候选表示（Gate E 后）

只使用同一共同cohort的真实 R(s)、T(R(s)) 和 bank50分数向量。
先验证N不变，再计算每文档 mean(max_bank_score) 与green-rate差；
比较C0→C2与C0→C3的差。对应单侧符号检验作为两项次级机制
检验用Holm .05。两项方向均支持且通过，才允许升级为“真实候选
匹配参与”，不证明唯一/主要因果路径。
实现定义在无观测时明确：对每个source的指标m，机制差
`(m(C0)-m(C2))-(m(C0)-m(C3))=m(C3)-m(C2)`，正差为支持方向。
两项均需均值>0、各自单侧符号检验经二项Holm校正后<=.05，
且C0−C2两项均值>0。恢复方向要求H3均值>0且主家族Holm p<=.05。
bootstrap采用NumPy default_rng，source行有放回抽取，按原allocation
顺序，20000次、seed=20260918；每项重新设同seed，零差不设浮点容差。
每个实际单元保存文本跨度、raw和template图、全部50分、最大模板、
已知target分、P/R/F1、图大小、连通性、错误、revision和缓存键。
多目标合句/拆句的target映射按C0原字符重叠记录全部target，不挑最优；
target分析仅描述，不代替bank主匹配。
若 H2不成立或C3比较不支持，机制结果明确为探索性。
人工 D(g1,g2) 不进入任何主检验或纳入判定。

## 结论分支

A（SWAN内 count-neutral 依赖）：A–E、test FPR容差、真实候选
匹配方向及恢复方向均通过。仅限本后端/英语/本parser/RealNews-like
范围，不自动称跨水印特异、AMR语义受攻击或可部署防御。
B（证据不足）：基线与数量/质量/构造门均通过，但H2实际/显著性门、
匹配控制或恢复方向未满足；按实际结果写 unit-count复现或
“未复现稳定效应”，不得假定H1必然成功。
C（不可行/基线不可靠）：pilot、A/B/C/D、匹配数量、独立FPR容差、
完整性任一关键门失败。保留全流失和负结果，停止新付费生成路线。
分支优先级C>B>A。任何未来跨水印主张另需清单P11独立合同。

## 保存产物与执行顺序

所有质量原件、确定性变换及匹配名单绑定detection_plan.json；
`gate_b_calibration → gate_b_positive → calibration → positive → test`依次执行。
两套calibration阈值在下游正例检测前落盘冻结，test不可改写阈值。
为完整报告Valid ASR，positive检测全部条件质量合格样本；主H1–H3仍
仅使用预冻结的共同cohort。任何计划检测阶段有缺失，保守停止后续
确认阶段（比仅共同cohort缺失时停止更严格）；不把未知检测计入成功。
完整阶段内部继续记录其他预分配对象的失败，但不重试已开始的操作。

内容缓存以精确单元文本、局部跨度[0,len(text)]和全revision身份为键；
文档引用另以原文哈希、原绝对跨度及内容缓存键生成provenance键。
每个单元的raw、normalize→template→normalize、bank50逐项评分均在
开始前fsync日志；保存完整操作可离线复用，开始但无终态则不重算。
日志含原图/候选图、全部P/R/F1、种子、时间及哈希链，汇总由原件重建。
最终端点写results.json，程序恢复核验写audit.json及recovery_verification.json；
这是程序审计，不冒充P13要求的独立人工审计。
