# W04 独立确认：来源与运行器已冻结，持久排队

2026-11-02。用户授权“都补一补吧”。原P2同源误报记录和No-Go保留，
本后继检查固定v4流程；没有宣称原候选已通过新的开发分离门。

已真实完成：

- 6项来源逻辑测试通过，覆盖历史/同组重复、URL归一化、来源分配及请求分母。
- 获取2250篇独立来源，分配1000 calibration、1000 Null、250 positive_source。
- 来源、完整文章/窗口SHA、历史排除、分组shuffle逐项重放通过。
- 41份历史快照/当前来源登记；在此范围内历史及跨组精确身份重叠均0。
- 新数据的Parser/Detector/API调用均0；来源审计时的runtime_prepared=false为历史快照。
- 新单臂运行器已完成，本地及远端10项运行器、6项来源测试通过。
- 83项代码/数据/共享模型依赖SHA通过；21个核心模块与原开发runtime一致。
- 8组完整行评分与旧control完全一致；P0的10400分量、240个DP/穷举案例通过。
- 已实际观察持久队列`waiting_for_predecessor`，排在W06原图补跑之后。

[SOURCE_AUDIT.json](SOURCE_AUDIT.json)记录实际核验；
INPUT_MANIFEST SHA256为
`5d5b19ff080cb8878e057696c01c63131c742f94f37cae1ad6d54164e98d0500`。
来源合同、排除快照和完整原文分别保存在SOURCE_CONTRACT.json、private/HISTORY.json、
private/SOURCE_POOL.jsonl，私有材料不公开再分发。

运行器执行规则见[执行合同](RUN_AMENDMENT.md)；GPU实际准入和模型检查在任务启动时执行。
运行目录标识为`v4_confirmation1_runtime`，先生成全部250来源，再重新校准并评分。
正式计算1000+6000+1500=8500行，来源单位1000+1000+250。
费用保护25美元可能不足覆盖最坏40550次生成尝试，达到预算须暂停，不删分母或继续付费。
生成后还需独立真人质量；目前没有新TPR/FPR或方法成功/失败裁决。

冻结SHA256：`bf2107a793efd00092714d2533c0d737f778f7cabad2d5f95ef684d1daf05824`

部署包SHA256：`afe2526c43ecb7a7d4780693b7112461a0d267ea3ee610bc3ae9b2756ad86d95`

队列清单SHA256：`89929f87e1312d80cfb0b5472237f3e6e1b110c8dc2e4c9241936d6a8c6a4251`

预算不足记exit76并释放队列，不封生成完成、不进入检测、不永久Halt；资源暂停exit75。
人工回收入口见[说明](HUMAN_REVIEW.md)。所有计算结果必须有RESULT/AUDIT/TERMINAL，
独立真人结果另存正式评估，不改写既有计算阶段审计。
