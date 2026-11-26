# 句级水印五方法矩阵：实验目录

2026-10-29。对应 [句级水印：六项文献对照与实验选择](../../句级水印_六项文献对照与实验选择_20261029.md) §4–§5。

## 当前进度

已完成 **五个核心方法的合同级 pilot**（机制检查，不是检测率实验）：

| 顺序 | 方法 | pilot 问题 | 报告 |
|---|---|---|---|
| E4 | SwordStamp | fixed-key 换序不变性；semspan 单元化 | [REPORT](pilot_swordstamp/REPORT.md) |
| E1 | SemStamp | context-keyed 换序；合并/拆分的 n | [REPORT](pilot_semstamp/REPORT.md) |
| E3 | SAMark | 全文方向/方差下的换序；合并/拆分 | [REPORT](pilot_samark/REPORT.md) |
| E2 | PMark | offline/prior 软计数；换序；n_tests | [REPORT](pilot_pmark/REPORT.md) |
| E5 | AliMark | 块比特 + RS + ABSA；候选覆盖 | [REPORT](pilot_alimark/REPORT.md) |

## 第二层 smoke（五个方法全部完成）

统一配置：Qwen2.5-3B-Instruct（HF，纯 completion）+ 各方法官方编码器；10 个 SWAN prompt；每句 8 候选（论文 64）；无 human null 校准。

| 方法 | 生成设置 | 编码器 | clean | 换序 | 合并首对句 | 拆分最长句 | 报告 |
|---|---|---|---|---|---|---|---|
| SwordStamp | 8 候选 / 96 tok | bge-base-en-v1.5 | z=2.869（8/10） | 10/10 不变 | 7/10 保持（z=2.889） | 9/10 保持（z=2.953） | [REPORT](pilot_generation_swordstamp/REPORT.md) |
| SemStamp | LSH 逐句拒绝 / 96 tok | SemStamp-c4-sbert | z=3.762（10/10） | **0/10**（z=0.644） | 8/10（z=2.882） | 6/10（z=2.482） | [REPORT](pilot_generation_semstamp/REPORT.md) |
| SAMark | 8 候选 / 6 句 | all-mpnet-base-v2 | z=6.975（10/10） | **10/10 不变** | 10/10（z=6.718） | 10/10（z=6.871） | [REPORT](pilot_generation_samark/REPORT.md) |
| PMark | 8 候选 / 6 句 / msig=4 | all-mpnet-base-v2 | z=2.620（7/10） | **0/10**（z=0.365） | **0/10**（z=1.483） | 5/10（z=2.575） | [REPORT](pilot_generation_pmark/REPORT.md) |
| AliMark | 8 候选 / 6 句 / block=4 | all-mpnet-base-v2 | 分 1.359 | 分 0.770（8/10 改变） | 分 1.506（上升） | 分 1.065 | [REPORT](pilot_generation_alimark/REPORT.md) |

括号内是 `z≥2.33`（名义 1% 单侧）的篇数，**不是 TPR**；AliMark 的 ABSA 分数没有阈值，列数字只是相对比较。

### 跨方法观察（仍属机制层）

1. **换序是分水岭**：context-keyed / 前缀重采样的方法（SemStamp、PMark）在换序后系统崩塌；固定单元或全文聚合的方法（SwordStamp fixed、SAMark）对换序严格或近似不变；AliMark 因块序列与句序绑定而部分崩塌（平均分 −43%）。
2. **合并比拆分更伤**：PMark 合并 7/10 掉阈、拆分 3/10；SemStamp 合并 2/10、拆分 4/10（反向）；SwordStamp 合并后 7/10、拆分后 9/10 篇仍在 2.33 之上。方向不一致说明“哪一侧句界更关键”依赖具体统计量，不能一概而论。
3. **SAMark 的 z 不可当检测率**：方向由同文响应盲推断，天然偏高，10/10 在全条件下都成立。
4. 五个方法的生成质量都受 Qwen2.5-3B-Instruct 以纯 completion 续写 SWAN 式维基句的限制（模板化、问答体、清单体），这一步是 smoke 的共性缺陷。

### 第二层 v2：C4 正常长度 + chat 续写 + 64 候选（2026-10-29）

针对 v1 的两个缺陷，五个方法统一重跑：Qwen2.5-3B-Instruct 改走 chat template（system 明确“纯文本续写，禁止提问/回答/列表”），源文档换成 `c4-val-500`（C4 验证段落），每句 64 候选。

| 方法 | clean | 换序 | 合并首对句 | 拆分最长句 | 报告 |
|---|---|---|---|---|---|
| SwordStamp | z=4.109（10/10） | **不变**（0/10 改变） | 3.820（9/10） | 4.242（10/10） | [REPORT](pilot_generation_swordstamp/REPORT_normal_length.md) |
| SemStamp | z=1.862（4/10） | 0.951（2/10；7/10 改变） | 1.263（3/10） | 0.943（1/10） | [REPORT](pilot_generation_semstamp/REPORT_normal_length.md) |
| SAMark | z=7.650（10/10） | **不变**（≤1.5e-6） | 7.641（10/10） | 7.381（10/10） | [REPORT](pilot_generation_samark/REPORT_normal_length.md) |
| PMark | z=6.354（10/10） | 2.595（7/10；−59%） | 4.615（9/10） | 4.728（10/10） | [REPORT](pilot_generation_pmark/REPORT_normal_length.md) |
| AliMark | 分 1.459 | 0.797（10/10 改变；−45%） | 1.489 | 1.267 | [REPORT](pilot_generation_alimark/REPORT_normal_length.md) |

v2 与 v1 的差别（都是机制层，仍无 FPR/TPR）：

1. **问答体消失**：五个方法的生成都变成正常百科段落，方法间差异不再被 Qwen 的模板化输出掩盖。
2. **SemStamp 接受率崩塌**：C4 风格续写在 c4-sbert 的 3-bit LSH 空间高度聚集，签名接受率只有 1.96%（v1 在 SWAN 短句上 13.9%），31/78 句是 `MAX_TRIALS` 回退，clean z 从 3.76 掉到 1.86。**v1 的高 clean z 部分是短文本分布红利。**
3. **PMark 换序损失收窄**：v1 6 句/8 候选时换序后 z 只剩 0.365，v2 12 句/64 候选仍有 2.595（7/10 保持）。前缀更长、候选更多让 online 中位数更稳，但 −59% 仍是五方法中最大。
4. **SAMark 的 z 随 n 膨胀**（n 7.6→13，z 6.98→7.65），仍是自锚定统计量，不能当检测率。
5. **AliMark 换序仍是硬弱点**：10/10 改变、平均分 −45%；合并/拆分后分数不降反升（内部 RS 搜索可找回对齐）。
6. SwordStamp 已接入 v2：子类化 `HFSampler` 只替换 token 引擎（chat 渲染 + 批量采样），官方 best-of-n/分段/检测未改。生成 10 篇中 1 篇退化（模型复读 prompt，仅 1 个单元），保留在分母里。

五方法 v2 的配置对齐、原始结果、相对变化与可比性边界见 **[V2 横向对比](V2_CROSS_METHOD_COMPARISON.md)**。

## 共同设置

- 远程 RTX 3090；Python 3.12 conda 环境；`torch 2.9.1+cu130`。
- 第二层统一使用 Qwen2.5-3B-Instruct 与各方法**官方编码器**（SwordStamp bge、SemStamp c4-sbert、SAMark/PMark/AliMark mpnet）。
- v1：10 篇 SWAN 短文本（42–61 词）、每句 8 候选、SemStamp 96 token。
- v2：10 篇 C4 验证段落（`c4-val-500`）、每句 64 候选、12 句 / SemStamp 205 token、Qwen chat template 续写。
- 两套都无 human null 校准、无经验阈值，因此 **结果不是 FPR/TPR**。

## 共同结论（仅机制层）

1. 固定密钥方法（SwordStamp fixed）对单元换序严格不变；SAMark 的全文档聚合也近似不变。
2. context-keyed / 前缀重采样的方法（SemStamp、PMark）对换序敏感：v1 短文本下接近崩塌，v2 正常长度下 PMark 仍掉 59%，SemStamp 也掉约一半。
3. SAMark 的 z 由同文响应盲定方向，天然偏高，不能当检测率。
4. AliMark 内部搜索会改变候选覆盖；合并/拆分同时改变 `n` 与候选数，且合并后分数可能上升。
5. 所有方法在合并/拆分句界后都改变实际计分单元数 `n` 或测试数 `n_tests`。

## 尚未运行（正式实验）

- 每种方法 100 篇正常长度正例的生成与筛查（当前 v2 为 10 篇 C4 段落）。
- SwordStamp 的 v2 配置（chat 模板 + 64 候选）。
- 5% FPR 独立校准与 human null；attacked-null。
- 固定字节、固定有效 n 的边界迁移；连续多次拆合；复述。
- 认证阶段（小实例穷举、完整检测器一致性）。

## 环境与代码

远程 `/root/swan_pilot/`：`SwordStamp`、`SemStamp`、`SAMark`、`PMark`、`AliMark`、模型快照（`qwen2.5-3b-instruct`、`semstamp-c4-sbert`、`all-mpnet-base-v2`、`bge-base-en-v1.5`、`minilm`）、`pilot_generation/l2/`（v1 脚本与结果）、`pilot_generation/l2v2/`（v2 脚本与结果）。未改动作者仓库源码；vLLM 以 import stub 替代，matplotlib/seaborn 由 pip 补齐。

## 产物规则

- 每个 pilot 的报告只引用自身 `pilot/result.json` 与 SHA。
- `texts.json` 是内部输入，不进入公开制品。
- 不把合同 pilot 的分数写成 TPR/FPR。
