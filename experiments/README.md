# Experiments 状态索引

更新日期：2026-10-29

全量文章归属见[实验总表](../论文/全部实验_文章归属与转换总表.md)与
[两篇转换稿](../论文/README.md)：P1句界审计、精确评估、认证与修复边界；
P2指定消息读回。原P3/P4已并入P1 §6/§7，仅作档案来源。
父目录名称不替代子实验的实际终点。
192条事实载体原AMR已实际生成，真人及完整分层对照仍0，见
[最新原图报告](../第二篇_语义消息写入与读回/02_实验/semantic_fact_layers_v3_parse1/REPORT.md)。

本目录保存历史实验和复现证据。目录存在不代表实验仍然活动，也不代表其 `report.md` 可以作为当前论文结论。

按工作目的定位目录，请先看[研究工作导航](研究工作导航.md)。
旧检测“多尺度注意力”对应`swan_multiscale_attention_development1/`；
新24符号读回复评为`semantic_multiscale_readback1/`，两者终点分开。
旧检测模型的新24对文本迁移另见
`semantic_sequence_stage1_run2/multiscale_transfer3/`，后者仍保留HALT。

## 当前状态

`semantic_sequence_cycle2/` 的execution5已于2026-10-25完成协调器修复与三对诊断。
原18份预测与全部54回执沿用，新增3份模型辅助参考，总57请求，无重复生成；
18/18后置评估与独立核验通过。原句/复述BA为W54.17%/50%、E145.83%/33.33%、
C均33.33%；复述身份F1为W39.85%、E123.37%、C36.03%。
整体G1e=19/24、No-Go不变，无读出集或人工真值，G4不执行。
见[最终报告](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/execution5/FINAL_REPORT.md)、
[独立核验](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/execution5/RESULT_AUDIT.json)和
[状态](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/execution5/STATUS.json)。

以下为2026-10-24 execution4历史状态：
协议、代码和资产 SHA 已冻结，7项工程检查、CUDA FP32模型加载通过，
首批54请求已完成；初次因同篇负例复述等于原文的重复检查而永久停止。
execution2保留原halt和快照，沿用全部回执、不重生成；CUDA pilot为19/24，
低于20/24，整体No-Go。execution4修复协调器正常EXITED状态读取与预算JSON问题，
保留各次停止记录；18/18盲预测已封存并只读核验通过，但本地协调器在等待阶段
因远程检查退出码255永久停止，位置参考0份、SELECTION/RESULT不存在，
符号BA与定位/身份F1尚未计算。
W/E1/C使用同一候选，
先封存预测再加入构造/模型辅助位置；正式人工门未评估，G4未运行。
见 [实验记录](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/REPORT.md)、
[实时状态](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/execution4/STATUS.json)、
[冻结协议](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle2/execution4/PROTOCOL.md)。

`semantic_sequence_cycle1/` 已在写入读回 pilot **No-Go** 后审计收口：
24 个计划载体必要约束成功 16，未达到冻结 20/24 门。完整目标图覆盖
经归一化入口修正为 1/24；原结果和追加修正均保留，工程门不变。
54 次生成、24 个原句解析和三次额外重放完成；14 项原检查、
17 项补充检查、七项工程回归通过。独立人工 G1、原句/复述符号识别、
盲定位和实际 AMR/Embedding 顺序贡献均未完成。2,520 等频排列、
共同候选和精确 DP 只有工程验证。cycle1 无活动生成或 parser 任务，
该历史收口时未启动后继；用户随后独立授权cycle2，
cycle1进程核验不覆盖其他实验。
见 [最终报告](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle1/FINAL_REPORT.md)、
[收口](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle1/CLOSEOUT.json)、
[复现范围](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle1/REPRODUCTION.md)和
[未解决事项](../第二篇_语义消息写入与读回/02_实验/semantic_sequence_cycle1/FOLLOWUP.md)。

以下 path0 段落为 **2026-10-19 历史启动记录**。本次没有重新核验其最终归档状态，
不据旧入口声明它仍活动，也不改写 S8 或旧融合路线的裁决。

当时活动任务为`swan_elastic_v4_path0_development3`：Supervisor托管RTX3090
真实Parser、两臂校准和独立Null比较。1000/200/50来源已冻结，正例生成尚未启动。
见[状态](../archive/experiments/swan_elastic_v4_path0_development3/STATUS.md)、[新版协议](../archive/experiments/swan_elastic_v4_path0_development1/PROTOCOL.md)、
[执行修订](../archive/experiments/swan_elastic_v4_path0_development3/RUN_AMENDMENT.md)。
development1的AppleDouble扫描失败及development2的缺SciPy失败均保留，未产生检测结果。

`swan_elastic_v4_p2_audit1/`保存本次原件复算和阈值探索。v4 P1b开发原件确认
baseline25/30、五变体全部条件存活20/25；P2原51/5000逐行复现，无计数更正。
P2校准和压力变体同源1000/1000，缺正例端点，报告生成异常，不能作为正式
FPR/TPR或盲测成功。32个同步制品SHA全部一致；两套校准分布所有alpha≤0.01
判定断点均无联合可行解，22条P2误报路径全部为1-hop。后继机制诊断已完成，
未启动新的全量正式P2。见
[`REPORT.md`](swan_elastic_v4_p2_audit1/REPORT.md)和
[`FOLLOWUP.md`](swan_elastic_v4_p2_audit1/FOLLOWUP.md)。
`swan_elastic_v4_development1/`和`swan_elastic_v4_p2_formal/`是远端原件的本地
镜像；不得因目录名含formal或保存了RESULT而升级证据，原No-Go计数保持不变。

`swan_elastic_v4_mechanism1/`保存6210行已选路径结构诊断。当前参考代码的
AMR路径空-空满分贡献0.25，39/51误报、17/30 baseline和29/30空格正例变体
包含该项。候选仅取消这项奖励，已另立path0版本；固定路径扣分后排序变差，不能称
性能改善。P2实际代码绑定仍不完整。报告、没有正文的特征、SHA及1000校准/
200 Null validation/50正例槽位开发合同见
[`REPORT.md`](swan_elastic_v4_mechanism1/REPORT.md)和
[`DEVELOPMENT_PROTOCOL.md`](swan_elastic_v4_mechanism1/DEVELOPMENT_PROTOCOL.md)。
旧合同不追改，本轮使用上述新版协议。没有独立新正例TPR结果前不能发布完整开发Go，
也未启动正式P2。

`swan_elastic_length_boundary_audited2/`已完成全部7214行与两套零模型审计，
联合工程No-Go：新短FPR10/1000（单侧95%上界1.6903%），开发正例26/30、
既有句界改写17/30、五变体条件存活0/26；24个选中beam ERROR。
旧calibration在短Null上的FPR168/1000，不能以旧高检出率证明实际1%FPR下鲁棒性。
22163个Span的cache/图SHA绑定通过，GPU与收尾任务已正常退出。
结论见[`CLOSEOUT.md`](swan_elastic_length_boundary_audited2/CLOSEOUT.md)，
初版`swan_elastic_length_boundary1/`的192行partial由STOP.json永久封存。

`certified_resegmentation_wp2_*` SemStamp/SimMark 证据流已在
v17 完成 B0 detector-health Go，并在 v18 完成 3,000-row score-blind B1
readiness。v18 因单篇 pair 容量和双 replay 预算超出冻结门而 Stop，正式
certificate 未启动，模型/region/score/threshold 调用均为 0。该证据流
不为SWAN CL04--CL08提供证据，但与SWAN审计统一进入同一篇TMLR稿；
不是单独投稿。当前不授权 v19、exact 或cheap-bound 后继。方向裁决见
`research_direction_reconciliation_20261002/DECISION.md`。
`swan_count_neutral_final1/` 已完成并封存八 source pilot：8/8终态、
6/8结构通过、当前辅助标签下baseline质量0/6，故pilot gate失败并进入
分支C。变换、检测和main均未运行。当前A/B标签是语言模型辅助来源，不是
协议要求的两名独立真人评审；结论见该目录 `PILOT_CONCLUSION.md`。
收口后只读清单对账误读sealed main正文；main计算仍未运行，但该source
分配已永久标记为已观察/污染，事件见 `swan_reframing1/decision_log.md`
的D007。
`swan_source_anchored1/`使用独立source完成第二个八source Pilot：
8/8终态、5/8结构通过，低于6/8门，故在质量评审前进入分支C。1,891次
调用均为确定终态；main、变换和检测均未运行。只读closure已冻结，但
parser warning停止项仍未解决。
后续定向工程实验未复用上述source：`swan_injection_only_pilot1/`先证明
当前后端仍可产生真实`S2Match>=0.75`输出；`swan_coherent_injection_pilot2/`
随后得到10/10严格accepted、零fallback的53词事件日志。
`swan_coherent_baseline1/`以事后但检测盲的体裁纠正完成三次同后端辅助复核，
其中2/3过门；`swan_coherent_baseline_cached1/`在缓存实现与官方入口三个
固定配对逐值一致后完成Bank50检测，结果10/10 green、z=5.4772。
这只是单一有利模板47的探索性连贯正例，不是正常长度或真人质量Gate，
不构成攻击授权。
`swan_normal_length_coherent_pilot1/`随后在同一明确限制下扩展到126词、
20句，20/20槽严格accepted、零fallback，两次检测盲模型辅助复核均通过；
`swan_normal_length_coherent_baseline1/`完成20x50 Bank50检测，结果
20/20 green、z=7.7460，缓存/官方入口三个固定对照差值均为0。该结果满足
单篇探索性样本的技术长度门，但仍无source anchoring、独立真人质量和经验
FPR，不完成正式Gate A/B。
分支C稿件、文献定位和停止映射分别见
`swan_reframing1/BRANCH_C_SYSTEM_AUDIT.md`、
`literature_novelty_audit1/BRANCH_C_UPDATE.md`和
`swan_reframing1/BRANCH_C_CLOSURE.md`。
统一投稿范围见
`swan_branch_c_final_literature_refresh_20261002/UNIFIED_SUBMISSION_SCOPE.md`。
预投稿审计见
`swan_branch_c_submission_readiness_20261002/SUBMISSION_DECISION.md`：
内部技术报告Go、主会立即投稿No-Go。最终文献刷新、venue裁决和统一匿名
TMLR稿见`swan_branch_c_final_literature_refresh_20261002/`；唯一一次
刷新已使用。当前没有活动研究任务，外部提交待作者和许可确认。

其他最终确认实验必须依据根目录 [`任务清单.md`](../任务清单.md) 重新
预注册，不能把以下任一旧目录直接恢复为活动状态。

`swan_reframing1/`保存证据保护、文档纠偏、主端点合同、纯函数统计核验
和当前 Branch C 系统审计稿；它不运行新增生成、parser、S2Match或真实检测。

## 核心历史行为证据

- `planE_e2_joint250/`：历史结构改写攻击面；
- `confirmation_three_arm30/`：独立短文本三臂比较；
- `confirmation_mechanism30/`：严格标点和保存边界恢复；
- `segmentation_intervention/`：重新分句探索；
- `sira_adapted30/`：SIRA 方法适配基线；
- `cross_watermark_transfer30/`：长度和模型未匹配的跨水印范围对照；
- `literature_novelty_audit1/`：最近邻工作与创新边界。

这些目录只支持 `CLAIM_EVIDENCE_MATRIX.md` 允许的有限范围，不支持正常长度或 AMR 特异因果结论。

## 仅作实现诊断

- `swan_amr_composition_decomposition1/`；
- `swan_amr_precision_recall1/`；
- `swan_oracle_composition1/`。

其中人为组合图不是自然文本的 parser 输出，也不是 gold AMR。相关结果只能说明 S2Match 对合成图作用域的实现敏感性，不得用于排除真实文本中的 parser 输出变化，也不得用于证明 whole-graph 归一化是主要原因。

## 已终止或阻塞的确认路线

- `swan_count_neutral_final1/`：pilot生成质量门失败，分支C封存；
- `swan_source_anchored1/`：pilot结构门5/8失败，分支C封存；
- `swan_final_confirmation1/`：未到 Gate A，已终止；
- `swan_count_neutral_boundary1/`：短文本无自然拆分位置，检测前停止；
- `swan_count_neutral_confirmation1/`：下游协议准备目录，没有合格正例输入；
- `swan_positive_collection1/`：来源与执行契约准备完成，远程执行未授权；
- `swan_positive_deepseek_confirmation1/`：pilot gate 失败；
- `swan_positive_deepseek_length_confirmation2/`：不完整/停止路线；
- `swan_positive_deepseek_length_confirmation3/`：旧预冻结路线，零调用，现不活动；
- `swan_positive_deepseek_preflight1/`：preflight gate 失败；
- `swan_positive_local_qwen_preflight1/`：local backend gate 失败。

这些路线不得通过放宽门槛、增加重试或复用相同 source 重启。

## 已关闭的负结果分支

- `swan_atomic_fact_preflight1/`
- `swan_microfact_generation1/`
- `swan_microfact_sequential2/`
- `swan_bank_scale_pilot1/`
- `swan_bank100_null_calibration1/`
- `swan_bank100_microfact_null1/`
- `swan_constrained_microfact1/`
- `swan_deepseek_span_compiler1/`
- `swan_dependency_pruner1/`
- `swan_natural_mixed_windows1/`
- `swan_natural_narrative_windows2/`
- `swan_c4_train_narrative_windows3/`
- `swan_quality_first_windows4/`
- `swan_local_multi_instance1/`
- `swan_local_multi_instance2/`
- `swan_template_specificity1/`
- `swan_relation_motif1/`

只允许把这些目录作为负结果或设计约束引用，不得在相同开发资产上后验调参。

## 早期探索目录

`api_*`、`planB_*`、`planC_*`、`planD_*`、`planE_*`、`e1_*`、`e2_*`、`e3_*`、`e4_*`、`e5_*`、`targeted_sentence_*` 等目录属于攻击发现史。它们可用于叙事和历史核查，但不是确认性证据，也不是当前执行入口。

## 使用规则

1. 先查根目录 `README.md` 和 `任务清单.md`；
2. 再查 `CLAIM_EVIDENCE_MATRIX.md` 的允许范围；
3. 最后进入具体实验目录核对 protocol、manifest、summary、audit 和 raw checkpoints；
4. 没有 protocol、manifest 和独立 audit 的结果不得升级为主结论；
5. 不删除或覆盖任何历史实验产物。
