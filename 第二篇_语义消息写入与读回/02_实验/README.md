# 02 实验总索引

2026-10-30 迁移。以下 16 个目录为第二篇的全部实验原件，已从 `experiments/` 物理移动到本目录；文件内容与 SHA 未改写。目录存在不等于结论成功，终态以各自报告与 JSON 为准。

| 目录 | 角色 | 关键终态 | 入口 |
|---|---|---|---|
| [semantic_sequence_readout1](semantic_sequence_readout1) | 正文主结果 | 必要标记 82/96；W 复述顺序胜率 77.48%；等频唯一第一 0/12 | [FINAL_REPORT.md](semantic_sequence_readout1/FINAL_REPORT.md) |
| [semantic_channel_audit1](semantic_channel_audit1) | 全消息失败 | 65,536 消息盲恢复四条件各 0/12；计划符号替换仅真值诊断 | [REPORT.md](semantic_channel_audit1/REPORT.md) |
| [semantic_sequence_cycle1](semantic_sequence_cycle1) | 冻结 No-Go | 必要结构 16/24，低于 20/24 门 | [FINAL_REPORT.md](semantic_sequence_cycle1/FINAL_REPORT.md) |
| [semantic_sequence_cycle2](semantic_sequence_cycle2) | 冻结 No-Go / 版本容器 | 必要结构 19/24；execution2–5 为另立修复与后置诊断 | [REPORT.md](semantic_sequence_cycle2/REPORT.md) |
| [semantic_multiscale_readback1](semantic_multiscale_readback1) | 开发增益 No-Go | attention 22.97% vs gate 28.93%；十方法完整恢复各 0/12 | [REPORT.md](semantic_multiscale_readback1/REPORT.md) |
| [semantic_multiscale_supervision2](semantic_multiscale_supervision2) | 实现准备 / NOT_READY | 17 项工程测试；真人有效提交 0，未训练、无新效果 | [REPORT.md](semantic_multiscale_supervision2/REPORT.md) |
| [semantic_fact_carrier_pilot1](semantic_fact_carrier_pilot1) | 模型审查 / 真人待定 | 严格 83/96；事后 88–89/96 不追认过门 | [REPORT.md](semantic_fact_carrier_pilot1/REPORT.md) |
| [semantic_fact_carrier_pilot2](semantic_fact_carrier_pilot2) | 模型过门 / 真人待定 | 新 96+96 模型 96/96；13 组复述未变化 | [REPORT.md](semantic_fact_carrier_pilot2/REPORT.md) |
| [semantic_fact_layers_v2_execution1](semantic_fact_layers_v2_execution1) | 门控执行 | 分层函数 192 次；本版无真实原 AMR | [REPORT.md](semantic_fact_layers_v2_execution1/REPORT.md) |
| [semantic_fact_layers_v3_parse1](semantic_fact_layers_v3_parse1) | 原图完成 / 归因待定 | 原 AMR 192/192；结构 172 合格、20 排除；194 解析 | [REPORT.md](semantic_fact_layers_v3_parse1/REPORT.md) |
| [semantic_fact_layers_v4_readout1](semantic_fact_layers_v4_readout1) | 图事实读出开发 | 开发一致 93/192；擦除 99；错误字母 0；正式归因 0 | [REPORT.md](semantic_fact_layers_v4_readout1/REPORT.md) |
| [semantic_sequence_stage1_design1](semantic_sequence_stage1_design1) | 通道/分层设计 | 设计文档，无独立效果结论 | [PROTOCOL.md](semantic_sequence_stage1_design1/PROTOCOL.md) |
| [semantic_sequence_stage1_prompt_repair1](semantic_sequence_stage1_prompt_repair1) | 提示修复资产 | 仅提示修复说明，不作独立试验 | [PROMPT_REPAIR.md](semantic_sequence_stage1_prompt_repair1/PROMPT_REPAIR.md) |
| [semantic_sequence_stage1_run2](semantic_sequence_stage1_run2) | 通道/分层诊断 | 符号读出、盲定位、顺序与全消息终点诊断 | [STAGE1A_REPORT.md](semantic_sequence_stage1_run2/STAGE1A_REPORT.md)、[SEQUENCE_DIAGNOSTIC_REPORT.md](semantic_sequence_stage1_run2/SEQUENCE_DIAGNOSTIC_REPORT.md) |
| [semantic_triplet_review1](semantic_triplet_review1) | 通道/分层诊断 | 12 条分层审查的选取与准备 | [README.md](semantic_triplet_review1/README.md) |
| [semantic_triplet_model_review1](semantic_triplet_model_review1) | 通道/分层诊断 | 12 条模型审查：7 合同不符、4 原图明确错误、重叠 3 | [REPORT.md](semantic_triplet_model_review1/REPORT.md) |

## 迁移注意

- `semantic_sequence_cycle2/execution2`–`execution5` 是同一批 54 回执的版本修复与后置诊断，**不重新计为独立试验**。
- `semantic_sequence_stage1_run2/multiscale_transfer*` 子目录属于 P4 档案来源（检测融合迁移），**不计入 P2 读回证据**，详见 [06_迁移记录/迁移说明](../06_迁移记录/迁移说明.md)。
- 远端原始运行证据（documents/parses/predictions 等）未包含在这些目录中，见 [04_服务器远端资产](../04_服务器远端资产/SERVER_ASSETS.md)。
- 冻结报告内保留的 `experiments/…` 旧路径字符串是历史来源标识，未做改写，以免破坏 SHA 与冻结身份。

## 完整材料入口

- 原始回执、评审包、训练检查点与本机计算资产见 [08_本地原始资产](../08_本地原始资产/README.md)；它们按对应实验名保存。
- 运行脚本、核心模块、测试与本地依赖已保存到 [代码快照](../05_脚本与测试/代码快照.md)。
- 冻结报告中的旧链接见 [历史链接导航](../06_迁移记录/历史报告链接导航.md)；原报告保持字节与SHA。
