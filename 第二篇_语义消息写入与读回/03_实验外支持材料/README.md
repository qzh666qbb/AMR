# 03 实验外支持材料

2026-10-30 迁移。以下 22 个 `report_assets` 支持包已物理移动到本目录，用于支撑第二篇的评审、诊断、码本与文献论证；它们是**实验外支持**，不是新增独立试验。

## 事实载体、评审与归因

| 目录 | 角色 | 关键状态 |
|---|---|---|
| [semantic_fact_model_review_20261026](semantic_fact_model_review_20261026) | v1 模型严格预审 | 同一批 96 对，不是独立新样本 |
| [semantic_fact_model_reassessment_20261026](semantic_fact_model_reassessment_20261026) | v1 口径敏感性 | 意向/过去计划事后口径，不能追认冻结门 |
| [semantic_fact_completed_review_20261026](semantic_fact_completed_review_20261026) | 助手代评 | 192 条及 96 对，不能冒充两位独立真人 |
| [semantic_fact_validation_20261026](semantic_fact_validation_20261026) | 目标对齐与区间 | R0/R1/R2 = 83/88/89；真人 0，不追认过门 |
| [semantic_fact_layer_gate_analysis_20261026](semantic_fact_layer_gate_analysis_20261026) | v2 门控分析 | 192 个 pending 由前置真人门触发；原图未生成 |
| [semantic_fact_carrier_v2_20261026](semantic_fact_carrier_v2_20261026) | v2 模型批次 | 模型 96/96；13 组复述不变；`[1,1]` 为退化经验区间 |
| [semantic_fact_carrier_pilot1_20261026](semantic_fact_carrier_pilot1_20261026) | v1 快照与前置校验 | before 快照、源 SHA，不产生新性能 |
| [semantic_fact_assistant_attribution_all192_20261026](semantic_fact_assistant_attribution_all192_20261026) | 192 条助手归因 | 171 条新增 + 21 条追溯；正式真人仍 0/192 |
| [semantic_fact_assistant_review_adopted_20261026](semantic_fact_assistant_review_adopted_20261026) | 助手评审采纳 | 192/192 助手评审完成；真人是另行模板，非项目验收前置 |
| [semantic_fact_formal_review_start_20261026](semantic_fact_formal_review_start_20261026) | 正式评审入口 v1 | 三阶段入口；正式确认 0/192 |
| [semantic_fact_formal_review_v2_171_20261026](semantic_fact_formal_review_v2_171_20261026) | 正式评审入口 v2 | 绑定 171 条；正式 0/171；全队列 0/192 |
| [semantic_fact_human_review_start_20261026](semantic_fact_human_review_start_20261026) | 人工评审启动 | 仅启动状态记录，无真人标签 |
| [semantic_fact_unresolved23_analysis_20261026](semantic_fact_unresolved23_analysis_20261026) | 23 条待定原因 | 12 条作用域归因未定 + 11 条读出仍不完整 |
| [semantic_graph_fact_reader_v2_20261026](semantic_graph_fact_reader_v2_20261026) | 读图器 v2 | 23 条疑问中 17 条恢复完整读出，6 条擦除；开发假设 |

## 多尺度复评与诊断

| 目录 | 角色 | 关键状态 |
|---|---|---|
| [semantic_multiscale_failure_analysis_20261026](semantic_multiscale_failure_analysis_20261026) | 失败诊断 | 固定旧预测的拒绝/监督诊断；未重训，不确认单一根因 |
| [semantic_multiscale_integration_20261026](semantic_multiscale_integration_20261026) | 集成校验 | 关联文档与结果 SHA 核验，不产生新指标 |
| [semantic_supervision_revision_20261026](semantic_supervision_revision_20261026) | 监督修订 | 22 项测试通过；模型/拒绝校准分离；真人 0 |

## 码本、认证、路线与文献

| 目录 | 角色 | 关键状态 |
|---|---|---|
| [semantic_innovation_validation_20261026](semantic_innovation_validation_20261026) | 码本算术 | 256 个 H8 码字、32,640 对；汉明距 3、编辑距 2；非通道实验 |
| [semantic_sequence_authentication_design_20261026](semantic_sequence_authentication_design_20261026) | 来源认证设计 | 60 项文档检查；未创建密钥、未运行认证或伪造测试 |
| [semantic_recovery_roadmap_20261026](semantic_recovery_roadmap_20261026) | 恢复路线快照 | 路线与文档快照校验，无新效果 |
| [semantic_sequence_literature_20261026](semantic_sequence_literature_20261026) | 定向文献对照 | 文献与文档层，未做性能复现、非穷尽新颖性检索 |
| [graph_template_readback_reframing_20261026](graph_template_readback_reframing_20261026) | 图模板读回转题 | 转题方案与来源/校验快照 |

## 规则

- 支持包的“通过”只表示文档、SHA 或工程检查通过，不等于效果成功。
- 模型与助手评审不得写成独立真人真值；事后接受口径不追认冻结门。
- 支持包内 `before/`、`after/` 快照保留历史文档副本，不作为当前正文入口。
