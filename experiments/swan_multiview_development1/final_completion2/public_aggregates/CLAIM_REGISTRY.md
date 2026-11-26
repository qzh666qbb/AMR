# SWAN 修复版主张登记

C01–C14保持原失败版本的历史作用域。

| ID | 状态 | 主张 | 证据 |
|---|---|---|---|
| C01 | confirmed-code-and-development | 官方两阶段检测使用实际 N、完整 bank-max、0.65 与 λ=0.25。 | PROTOCOL.md §2；blind_eval1/run2/OFFICIAL_DIAGNOSTICS.json |
| C02 | confirmed-development | semicolon/comma/space 在本开发语料被分为单句，z≤√(3N) 阻止其越过统一阈值。 | blind_eval1/run2/OFFICIAL_DIAGNOSTICS.json |
| C03 | bounded-development | merge 的零检出同时涉及计数限制和单元分数变化，单一因果机制未识别。 | blind_eval1/run2/OFFICIAL_DIAGNOSTICS.json |
| C04 | bounded-development | 保守 5% 规则下 S6 检出 52/105、误报 2/105，newline 仍误报 2/15。 | threshold5_reassessment1/P0_S6_S8_S10_S12/RESULTS.json |
| C05 | bounded-development | S8/S10/S12 的零实测误报伴随高弃权，不能推出优于 S6。 | threshold5_reassessment1/P0_S6_S8_S10_S12/RESULTS.json |
| C06 | confirmed-audit | 失败窗口最终图可解码，但含 token 忽略或结构恢复风险；严格解析规则未放宽。 | abstention_audit1/REPORT.md；abstention_audit1/OLD_S6_CACHE_AUDIT.json |
| C07 | bounded-development | newline 新旧生成批次的 FPR 不可解释为同分布的 13.3%→1% 修复。 | newline_negative_expansion1/REPORT.md |
| C08 | frozen-design | S8 由开发数据按既定排序选择，并在新增响应前冻结；不称为全面最优。 | final_completion1/CANDIDATE_SELECTION.json |
| C09 | confirmed-input-audit | 300 篇历史 WikiText 来源冻结；生成目标250篇、4000次单次请求，不按分数筛样。 | final_completion1/SOURCE_FREEZE.json；final_completion1/INPUT_AUDIT.json |
| C10 | not-established | 冻结协议内的可用恢复收益。 | final_completion1/CLOSURE.json；final_completion1/RESULTS.json |
| C11 | retracted | 旧稿事件子图额外贡献约15pp、SAQS全面优越以及作用域错配的单一因果解释。 | 历史 oracle 与域不匹配对照；新稿不保留该主张 |
| C12 | not-tested | AMR 特有机制、对复述/翻译的鲁棒性、长期部署和通用人类文本 FPR 保证。 | 不在本次冻结确认范围 |
| C13 | confirmed-input-audit | 生成资格审计0/250合格，1912/4000句不符合表面规则；无法校准生成负例。 | final_completion1/GENERATION_FAILURE_AUDIT.json |
| C14 | confirmed-execution-audit | 新增执行因字符串路径SHA调用失败在冻结创建时永久停止，未开始AMR推理或评分。 | final_completion1/EXECUTION_FAILURE_AUDIT.json；final_completion1/HALT.json |
| C15 | confirmed-input-audit | 事后生成修复合格203/250；新增请求2371/4000；原分母与S8选择保留。 | final_completion2/INPUT_AUDIT.json |
| C16 | not-completed | 修复版已执行CUDA就绪检查，未通过time_budget门，正式评分未开始。精确重放=True，预计30.36小时，预检剩余15.92小时。没有新增FPR/TPR。 | final_completion2/CLOSURE.json |
| C17 | not-established | 修复版冻结范围内的可用恢复收益。 | final_completion2/CLOSURE.json |
