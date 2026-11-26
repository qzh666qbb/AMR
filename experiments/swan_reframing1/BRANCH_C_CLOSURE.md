# SWAN 句界审计 Branch C 收口记录

日期：2026-09-20

状态：**研究主线停止并封存；两条正常长度生成路线均进入 Branch C。**

> 2026-10-06投稿结构说明：本文件只关闭SWAN确认性执行，不关闭统一稿的
> 证据范围。SWAN审计与certified-resegmentation证据流共同进入同一篇
> TMLR投稿，但certificate不得补写本文件中未运行的SWAN端点。

## 1. 停止判定

`swan_count_neutral_final1` 的八 source pilot 在当前冻结标签下得到：

- 8/8 source 形成 100--220 词终态文档；
- 6/8 通过结构门；
- baseline 辅助质量标签通过 0/6；
- `C2` 构造 0；
- 共同质量配对 0；
- pilot gate `passed=false`。

失败发生在生成质量门，早于变换、神经 parser、S2Match、检测和主检验。
因此按预注册 P14 进入 Branch C。该结果不等于攻击失败、检测稳健或
正常长度无效应。

当前 A/B 标签来自语言模型辅助评审，不满足两名独立真人评审协议。它们
只承担停止当前路线的保守决策，不承担正式人类质量通过率估计。

独立的`swan_source_anchored1`未复用final1 source或输出。其8-source
Pilot以1,891次确定终态调用得到5/8结构通过，低于预注册6/8下限，因此在
质量评审前进入Branch C。60个完成槽均为fallback，另有3个槽在30次候选
全部不通过表面门后终止。质量、变换、检测和main均未运行。

## 2. 已完成的收口工作

| 工作 | 状态 | 权威产物 |
|---|---|---|
| Pilot 结论 | 已完成 | `experiments/swan_count_neutral_final1/PILOT_CONCLUSION.md` |
| Pilot 流失与账目重建 | 已完成 | `experiments/swan_count_neutral_final1/pilot_closure/` |
| 无计算恢复核验 | 已完成 | `experiments/swan_count_neutral_final1/pilot_closure/recovery_verification.json` |
| 主张降级与 CL15 登记 | 已完成 | `CLAIM_EVIDENCE_MATRIX.md`、`experiments/swan_reframing1/claims_v2.json` |
| Source-anchored 结论与 CL16 登记 | 已完成 | `experiments/swan_source_anchored1/PILOT_CONCLUSION.md`、`CLAIM_EVIDENCE_MATRIX.md` |
| Source-anchored 无计算收尾 | 已完成但保留 warning 停止项 | `experiments/swan_source_anchored1/pilot_closure/` |
| 人工组合图降级 | 已完成 | `experiments/swan_reframing1/composition_diagnostic_erratum.md` |
| Branch C 文献定位 | 已完成 | `experiments/literature_novelty_audit1/BRANCH_C_UPDATE.md` |
| 范围受限系统审计稿 | 已完成 | `experiments/swan_reframing1/BRANCH_C_SYSTEM_AUDIT.md` |

final1 收尾审计覆盖 29 个关键文件，保存的聚合哈希为
`5c841fa1310b882262de831bc9b438d835bafaf1ac2379c6473dfc32c8d658da`。
收尾和本轮文档整理均没有新增 API、parser、S2Match 或 detector 调用。

source-anchored收尾审计核验3,925个文件，保存的稳定聚合哈希为
`6ea3550ab5dafead68abeb23334944499c2a869266ac6cb9ec8e43c9b50b404b`。
第二次`--verify-only`与五项冻结产物逐字节一致。运行时parser诊断没有被
原runner持久化，因此该审计保留`parser_warning_stop_resolved=false`，
不能表述为无保留审计通过。

### 2.1 收口后 main 内容访问事件

`2026-09-19T13:28:05Z`，一次用于清单对账的范围过宽 `rg` 命令只读扫描
了 `sealed/main_sources.json`，并在截断输出中显示了部分 main source
正文。没有文件修改或模型/检测调用，但该行为违反了 pilot 失败后不得访问
main 内容的隔离约束。完整命令和处置记录见
`experiments/swan_reframing1/decision_log.md` 的 D007。

final1 全部 main source 分配自此永久视为已观察/污染，不得用于任何后续
确认实验或新实验。pilot closure 中 `main_access_blocked=true` 只描述
收尾审计当时的历史状态。本事件发生在 Branch C 停止后，不改变 pilot
gate 或既有结果，但必须随项目 provenance 一并披露。

## 3. 明确未执行的端点

以下项目不是零结果，而是**未运行/不适用**：

| 阶段 | 未执行内容 | 原因 |
|---|---|---|
| P5/P6 | final1 `C2` 构造及 pair 真人盲评 | baseline 质量门前置失败 |
| P7 | 条件特异 calibration、human test、TPR/FPR/ASR | 没有合格正例或配对 |
| P8 | final1 `R(s)`、`T(R(s))`、bank score vectors | H2 前置数据不存在 |
| P10 | 正常长度 SwordStamp/AliMark 同预算基线 | 最终 cohort 不存在 |
| P11 | 匹配的跨水印确认 | 条件性支线未触发 |
| P13 | final1 green/z/TPR/FPR/ASR 重建 | 没有生成这些结果 |
| main | 全部生成、变换、检测与分析执行 | pilot gate 未通过；source 内容后续发生只读污染 |
| source-anchored P6--P8 | 真人质量、C2、FPR和检测端点 | 结构门仅5/8，质量前停止 |
| source-anchored main | 全部main生成与下游执行 | Pilot结构门失败且parser warning停止项未解决 |

任何表格中的 `0` 只用于实际存在的计数，例如 `C2_constructed=0`；
未运行的 TPR、FPR、ASR 和机制端点必须写作“未估计”，不能写成 `0`。

## 4. P9 人工图处理

人工组合图 `D(g1,g2)` 只保留为 `synthetic_scorer_diagnostic`：

- 与真实 `R(s)` 和 `T(R(s))` 分开命名；
- 与真实 reparse 图只作描述性比较；
- 不用于样本纳入、阈值、边界位置或攻击成功；
- 不进入 H1--H3；
- 只出现在系统审计稿附录。

既有 `108/108 -> 0/108` target-green 变化描述评分器对人工图作用域的
敏感性，不识别自然文本失效的主要因果路径。

## 5. P10/P11 文献与跨水印处理

AliMark 和 SwordStamp/EDA 已覆盖一般 merge/split、零词汇 resegmentation、
unit-count 统计效应及重分句/子句检测思想。当前不保留首创性主张。

现有普通复述比较只按历史相同 source、`K=4` 预算和质量门报告。
SIRA 始终写作 `SIRA-adapted`。由于不声称优于强复述，不启动官方 DIPPER
复现。

KGW `0/30` 和 SynthID-Text `1/30` 来自长度和生成模型未完全匹配的历史
范围对照，已移入附录。当前删除强 SWAN 特异性主张，不运行 P11。

## 6. P12 防御处理

| 路线 | 冻结结果 | 决策 |
|---|---|---|
| 局部 multi-instance | 开发集三种表示 36 条规则均为 `0/15` | 停止，不调同一网格 |
| 模板经验尾 | 原图 `4/15`、reparse `2/15`，未过 `8/15` 双门 | 停止，不解锁 holdout |
| relation motif | recall@5 原图 `41/56`、reparse `33/56`，各差一个过门 | 停止，不扩大 top-k |
| 现有重新分句 | 有效逃逸 `23/30 -> 19/30`，`p=.125` | 仅作 mitigation clue |
| 精确跨度恢复 `C4` | 历史短文本中恢复原判定 | 机制可逆性，不作部署贡献 |

任何未来检测流程变化都必须重新 calibration，并在独立 human test 报告
实际 FPR。当前没有可称为有效的 segmentation-invariant 防御。

## 7. 当前可报告结论

唯一主行为结论是：

> 在保存的 30 篇 17--46 词、五检测单元文本上，固定词项和词序的严格
> 标点 A-B-A 使公开阈值逃逸由 `1/30` 变为 `30/30`，恢复原跨度后回到
> `1/30`；该结果支持短文本 SWAN 判定依赖外部句界。

必须同时报告：

- `N=1` 时默认公式 `z_max=sqrt(3)=1.7321<2.33`；
- 该设计没有保持 `N`；
- 没有条件特异 FPR；
- 没有正常长度、双人盲质量的确认；
- 人工图和跨水印结果均不能补足这些缺口。

## 8. 重启条件

当前清单中的未执行实验项不构成继续运行授权。若未来提出新的研究路线，
必须同时满足：

1. 新实验名和全新、未观察 source；
2. 新生成策略在执行前重新预注册；
3. pilot/main 隔离和独立预算授权；
4. 两名独立真人评审，不以语言模型标签替代；
5. 质量冻结后才允许 parser、S2Match 和检测；
6. 每个检测条件独立 calibration/test FPR；
7. 任何曾在对话或日志中暴露的 API key 在调用前完成轮换。

在这些条件满足前，不读取本地凭据文件，不恢复 final1 main，也不从失败
source 派生新的 prompt 或阈值。

## 9. 清单状态解释

`任务清单.md` 当前为151/236完成。剩余85项中，71项因Branch C缺少最终
cohort而阻断，14项为条件未触发或必须保持不活动；分类见
`CHECKLIST_STATUS_20260920.md`。这些未勾选项表示“没有生成该证据”，
不是待当前实验继续执行。已完成的证据降级、收尾重放、附录处理、文献
定位、防御负结果记录和项目停止动作可以勾选。

投稿前一次文献刷新仍保持未执行。只有实际进入投稿准备时才使用该机会，
且更新不得触发后验实验支线。
