# 新语料 SWAN 检测与冻结模型迁移状态

2026-10-23。当前运行入口为 `multiscale_transfer3/`，执行用户授权的四步诊断。原生成、AI 核验与实际 AMR 对齐报告保持封存口径。

2026-10-25 补充：[已有语料符号与顺序诊断](symbol_order_diagnostic1/REPORT.md)已独立完成。
AMR/Embedding 原句 BA 为 36.46%/59.38%，软 DP 等频排序胜率为 84.04%/99.20%，
两者唯一正确第一均为 1/12；Embedding 复述实际句流软胜率为 74.16%，唯一第一为 0/12。
目标模板图自检 24/24。该补充仅复用不可变缓存和固定 MiniLM，在 CPU 上执行；
没有新生成、训练或 AMR 解析，没有恢复此迁移 manifest。
AMR 全量复述和独立人工标签仍缺失，正式盲提取及攻击结论保持未完成。

24 对原文和全部 384 个原句完整保留。先对全部正负原句使用同一 SWAN bank-max 流程，再重新计算 S6、S12 与事件子图的全部 100 模板分数，随后评估冻结的旧模型。原句未通过预定开发信号门时，不进入攻击阶段。

校准文档、信号决策文档和读出文档分别为 6、6、12 对，完全分离。13 个旧模型文件及归一化器已冻结，不重训、不选择最好种子，也不使用读出结果调整阈值。

状态：**原句信号完成；clean 特征阶段因整卡显存门永久 HALT，融合与攻击比较未完成**。本轮已停止，没有恢复同一 manifest 或启动后继实验。实际结果见 [停止报告](multiscale_transfer3/OVERVIEW.md)、[停止诊断](multiscale_transfer3/HALT_DIAGNOSIS.json) 和 [封存复核](multiscale_transfer3/HALT_AUDIT.json)。冻结流程与 SHA 见 [冻结协议](multiscale_transfer3/PROTOCOL.md)、[输入审计](multiscale_transfer3/INPUT_AUDIT.json) 和 [冻结记录](multiscale_transfer3/FREEZE.json)。

`multiscale_transfer2` 的全部 384 个原句已完成 SWAN bank-max 匹配；开发信号门为 Go，独立读出原句 AUROC=0.741、文档 AUROC=0.931。它在完成 2 对 clean 特征的资源预检后保留 **STOP**：逐条件累计工作量估计为 12.918 小时，超过冻结的 12 小时门，尚无全量融合或攻击结果，见 [停止记录](multiscale_transfer2/STOP_OVERVIEW.md)。

`multiscale_transfer3` 将工作量估计改为解析缓存的唯一文本键：共 22,056 项，扣除原句阶段后为 21,672 项。预算仍为 12 小时；旧消耗计入，从独立缓存重跑并重新通过资源预检。输入、模型、匹配函数 AST 与阈值规则逐项核对一致，见 [执行溯源](multiscale_transfer3/EXECUTION_LINEAGE.json)。额外解析进程只在冻结阶段门通过后填充当前缓存，须完成固定样本的精确 SHA 重放；它们不执行匹配或模型评分，见 [解析缓存计划](multiscale_transfer3/PREFILL_PLAN.json)。

`multiscale_transfer3` 的 384 条原句全部完成，开发信号门 Go。12 对独立读出原句 AUROC=0.741，原句均分的文档 AUROC=0.931、配对胜率=11/12；这是原句诊断，不是盲文档结果。2026-10-23 11:01:04（北京时间）协调器报告 `Global GPU memory gate failed`，触发整卡显存 80% 门后停止。已有 5/24 对 clean 特征，全部属于校准分区；载体记录为 `[80,3,100]`，盲锚记录为 `[208,3,100]`。共有 2,395 个解析记录，未形成全量 clean 完成标记、模型比较或攻击结果。[封存复核](multiscale_transfer3/HALT_AUDIT.json) 通过仅覆盖原句信号、冻结 SHA 与已有部分记录，不能代替最终实验审计。

此前 `multiscale_transfer1_run2` 在形成任何完成文档记录前已停止，因其原句和窗口处理顺序不符合本次要求。它的 283 个解析缓存不用于本轮，新运行使用独立缓存；旧尝试消耗计入预算。此前 `0/24` 只表示固定开发样本的完整目标图覆盖，不能代替本轮真实检测分数。

这批数据不足以证明 1% 文档误报率，也没有独立人类测试 FPR。W/E1/C 序列恢复与原 Stage1B 人工真值核验未由本轮替代。

文本、图、模型、位置映射与缓存保留在 `private/`；没有重新生成、补样、发送或发布原文。
