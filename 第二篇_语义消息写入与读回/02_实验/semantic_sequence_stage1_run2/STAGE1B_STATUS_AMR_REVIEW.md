# 新文本验证执行状态（实际 AMR 复核版）

2026-10-23 · `semantic_sequence_stage1_run2`

本文件是实际 AMR 复核后的当前状态。原 `STAGE1B_STATUS.md` 被旧核验 SHA 清单封存，保留历史内容。

**新语料生成、AI 代审及固定开发样本的真实 AMR 对齐复核已完成。目标/实际 AMR 错位已确认；正式读出、独立人工 G1 及检测效果尚未评估，全量盲提取尚未启动。**

用户已授权助手代替人工核验和作决定，并要求复核目标图与实际 AMR。最新依据为 [实际 AMR 对齐复核](alignment_review1/REVIEW_REPORT.md)：开发集前三篇覆盖全部 24 模板，完成 43 次真实解析；原句与复述的完整目标结构覆盖均为 0/24。主要错位包括 `X/amr-unknown` 的提示解释、未生成的多段姓名/角色链及可观察的解析器损失。该数字不是模糊检测检出率，也不能推断全部文本语义不合格。

此前 [AI 核验报告](ai_review1/AI_REVIEW_REPORT.md) 保持封存，其读出 yes 1、no 89、uncertain 6 及 7.3% 只描述 AI 标签，不能记为实际注入率或真实成功率上界。原始语料、人工空表及冻结协议均未改写；本次没有重生成或补样。

## 已完成的工作

| 项目 | 实际结果 |
|---|---:|
| 独立主题提示对 | 24：三个主题域各 8 |
| 开发 / 新读出 | 各 12 对；每域各 4 对 |
| 正例 / 配对无水印原文 | 24 / 24 篇 |
| 计划载体 / 保留候选 | 384 / 384 |
| 整段复述 | 48 篇，每篇一次 |
| 已完成 API 请求 | **432 / 432** |
| 重试、按分数筛选、补样 | **均为 0** |
| 正例 / 无水印文本版本 | 168 / 48，共 **216** |
| 空输出 / 非正常完成原因 | 0 / 0 |

每篇正例 A/B/C/D 各两个；每一半区每个模板恰好使用四次。无水印文本沿自身上下文生成，不读取正例文本或模板。所有候选保留，提示长度偏差不触发重采样。

1A 的 S6 已通过前置工程门槛：不同文本等权的 clean BA 为 0.636，split/merge/space 平均为 0.553。S12、旧 E_max 没有通过各自的完整门槛。该历史缓存诊断只授权进入新语料验证，不证明 AMR 子图增益。

## 生成配置与审计

生成前已冻结提示、分组、序列、源文件 SHA 和调用代码：

- Provider/model：DeepSeek / `deepseek-flash`；同一模型别名用于正例、无水印和复述。
- `temperature=0.9`，`top_p=1`，`max_tokens=1600`，`n=1`，thinking disabled。
- 432 个不同响应 ID；实际响应模型均为 `deepseek-flash`，记录到同一 system fingerprint。供应商没有提供可固定的不可变模型 revision，不能将别名写成精确权重版本。
- 共 166,507 个报告 token：输入 150,891，输出 15,616。没有价格凭据，未推算费用。
- 首次生成开始至完成约 183 秒；四个独立提示对并行。使用独立后台进程与 advisory flock 防重复启动，已正常退出。没有后台生成任务继续消耗调用预算。

`FREEZE_1B.json` SHA256：

`3086aedc9995a6254993084064fbcfb9fb428b546d65ef0f4d17682b9c3a3345`

生成文件清单 SHA256：

`60ea1fc09b832ba74f2c4816853befec5e51b5a15a087b16452e3da596cf0559`

20 项工程检查通过。已验证 **1,335 个文件 SHA**，逐条核对请求上下文、原始响应和组装文档；216 个变体全部重新派生并逐项比对一致。盲输入只有匿名 ID、文本和文本 SHA，目标模板、攻击条件及构造位置在单独的评估文件中。

## 数据质量现状

大小写保留、压缩空白后的重复检查：

- 384 个载体对应 384 个不同非空文本。
- 开发/读出完全重复污染：0 组。
- 新原文/复述整段完全重复：0 组。
- 与既有正负语料的载体及整段完全重复：0。

这只是完全重复检查，不代表语义独立性或人工质量核验通过。

| 原文长度与格式 | 正例 | 配对无水印 |
|---|---:|---:|
| 平均空白词数/篇 | 114.8 | 140.8 |
| 范围/篇 | 98–139 | 123–154 |
| 未满足 12–22 词提示目标的载体 | 49/192 | 6/192 |
| 其中低于 12 词 | 45 | 0 |
| 其中超过 22 词 | 4 | 6 |
| 启发式多句/缺少终止标点 | 0 / 0 | 0 / 0 |

**实际文本长度不匹配。**两组使用相同长度提示，但不能将这批数据描述为长度匹配对照。该差异完整保留，后续按原分母报告，不重采样修正。表面格式检查也不能证明目标 AMR 已实现或复述语义保真。

五类确定性编辑没有记录到操作失败。它们与 clean、整段复述共同形成正例七条件；无水印仅有 clean/复述两条件。delete-2、insert-2 改变内容，不称为严格语义等价变换。

## 待完成的核验与评估

双人核验材料已准备，每位核验者需要处理 24 对源文/复述，以及 192 个计划载体的 clean/复述共 384 项判断。**目前完成人工判断为 0，未计算实现率和语义保真率。**

先提供只含文本的第一阶段材料，锁定各自答案 SHA 后再发放目标图材料；保留两份原始判断、分歧率、uncertain 比例及仲裁。机器没有填写人工真值。

W/E1/C 全量盲推理尚未启动，embedding、S2Match 调用仍为 0。新增隔离的开发诊断已完成 Linux/CUDA 环境与模型 SHA 检查，执行 43 次 FP32 AMR 解析；它不替代 W/E1/C 完整候选流程的 readiness 或算力预检。12 GPU 小时、24 小时墙钟预算保持原协议口径；不以本次诊断完成宣告整个验证完成。

生成完成时的状态为 `PENDING_HUMAN_LABELS_AND_BLIND_INFERENCE`；随后 AI 代审曾记录 `AI_NO_GO_CURRENT_GENERATION_AND_TEMPLATE_CHANNEL`，该记录属于历史判断。当前依据实际开发图更新为 **`TARGET_ACTUAL_AMR_MISALIGNMENT_CONFIRMED_IN_FIXED_DEVELOPMENT_SAMPLE`**。原协议人工标签仍未完成；没有新文本 BA/F1/顺序胜率、1B Go 或水印低误报结论。`QUALITY_AUDIT.json` 与 `ai_review1/AI_QUALITY_AUDIT.json` 均保持原封存口径；新诊断见 [机器可读对齐结果](alignment_review1/ALIGNMENT_SUMMARY.json) 与 [修正说明](alignment_review1/REVIEW_CONCLUSIONS.json)。

## 文件入口

- [最新实际 AMR 复核](alignment_review1/REVIEW_REPORT.md)、[逐模板诊断](alignment_review1/PER_TEMPLATE_DIAGNOSIS.json)、[复核校验](alignment_review1/VERIFICATION.json)
- [生成冻结](FREEZE_1B.json)、[完成记录](GENERATION_COMPLETE.json)、[生成心跳](heartbeat.json)
- [数据质量审计](QUALITY_AUDIT.json)、[重复审计](DUPLICATE_AUDIT.json)、[完整性验证](GENERATION_VERIFICATION.json)
- [SHA 清单](MANIFEST_GENERATION.sha256)、[数据就绪记录](DATA_READY.json)
- [私有双人标注说明](private/annotation/README.md)
- [核验者一：仅文本](private/annotation/rater_1/stage1_text_only.jsonl)、[核验者二：仅文本](private/annotation/rater_2/stage1_text_only.jsonl)
- [私有盲输入](private/BLIND_INPUTS.jsonl)、[私有评估映射](private/EVALUATOR_MANIFEST.jsonl)
- [生成器](../../scripts/run_semantic_sequence_stage1b.py)、[派生与标注打包](../../scripts/materialize_semantic_sequence_stage1b.py)

`private/` 存放提示、原始响应、生成文本、位置映射、标注包和进程元数据，已通过本目录 `.gitignore` 排除。`alignment_review1/private/` 保存实际解析图和逐项对齐证据，另有本地忽略规则。没有向他人发送材料，没有发布任何原文或第三方图资产。
