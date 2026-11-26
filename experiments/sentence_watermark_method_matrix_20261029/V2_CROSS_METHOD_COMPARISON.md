# 句级水印五方法 v2 横向对比（2026-10-29）

本文件把五个方法第二层 v2（C4 正常长度 + chat 续写 + 64 候选）的结果放在一张表里。**全部仍是机制层 smoke，不是 FPR/TPR**：每方法 10 篇，无 human null，无经验阈值。

## 1. 配置对齐

| 项 | SwordStamp | SemStamp | SAMark | PMark | AliMark |
|---|---|---|---|---|---|
| 生成模型 | Qwen2.5-3B-Instruct（chat template + 纯续写 system） | 同左 | 同左 | 同左 | 同左 |
| 语料 | C4 `c4-val-500` 前 10 篇 | 同左 | 同左 | 同左 | 同左 |
| prompt | 首句（≤48 词） | 首句（≤48 词） | 首句 | 首句 | 首句 |
| 候选数 | 64 | 64（批量拒绝采样，`MAX_TRIALS=100` 回退） | 64 | 64 | 64 |
| 生成长度 | 205 token 预算 | 205 token 预算 | 12 句 / ≥205 token | 12 句 | 12 句 |
| 官方编码器 | bge-base-en-v1.5 | SemStamp-c4-sbert | all-mpnet-base-v2 | all-mpnet-base-v2 | all-mpnet-base-v2 |
| 检测统计量 | LSH 转移 z（fixed key） | LSH 转移 z（context key） | 全文档方向对齐 z（盲推断） | online 多比特软计数 z（p₀=0.5） | RS 搜索 + ABSA 原始分 |
| 干预 | clean / 换序 / 合并首对句 / 拆分最长句 | 同左 | 同左 | 同左 | 同左 |

## 2. 原始结果

| 方法 | 指标 | clean | 换序 | 合并首对句 | 拆分最长句 |
|---|---|---:|---:|---:|---:|
| SwordStamp | 平均 n / z | 7.1 / 4.109 | 7.1 / 4.109 | 6.1 / 3.820 | 8.1 / 4.242 |
| SemStamp | 平均 n / z | 8.1 / 1.862 | 8.1 / 0.951 | 7.1 / 1.263 | 9.0 / 0.943 |
| SAMark | 平均 n / z | 13.0 / 7.650 | 13.0 / 7.650 | 12.0 / 7.641 | 14.0 / 7.381 |
| PMark | 平均 n / z | 12.8 / 6.354 | 12.8 / 2.595 | 11.8 / 4.615 | 13.8 / 4.728 |
| AliMark | 平均 n / ABSA 分 | 12.9 / 1.459 | 12.9 / 0.797 | 11.9 / 1.489 | 13.9 / 1.267 |

阈值口径：`z≥2.33` 是名义 1% 单侧阈值，**不是 TPR**；AliMark 的 ABSA 分没有阈值。

| 方法 | clean 达标 | 换序达标 | 合并达标 | 拆分达标 |
|---|---:|---:|---:|---:|
| SwordStamp | 10/10 | 10/10 | 9/10 | 10/10 |
| SemStamp | 4/10 | 2/10 | 3/10 | 1/10 |
| SAMark | 10/10 | 10/10 | 10/10 | 10/10 |
| PMark | 10/10 | 7/10 | 9/10 | 10/10 |
| AliMark | 无阈值 | 无阈值 | 无阈值 | 无阈值 |

## 3. 相对变化（同方法内，相对 clean 的百分比）

| 方法 | 换序 | 合并首对句 | 拆分最长句 | 换序逐篇改变 |
|---|---:|---:|---:|---:|
| SwordStamp | **0.00%** | −7.03% | +3.25% | 0/10 |
| SAMark | **−0.0001%** | −0.11% | −3.52% | 0/10（差 ≤1.5e-6） |
| PMark | **−59.16%** | −27.36% | −25.60% | 10/10 |
| SemStamp | −48.94% | −32.18% | −49.32% | 7/10 |
| AliMark | −45.42% | +2.03% | −13.17% | 10/10 |

（负号表示相对 clean 下降；AliMark 是 ABSA 原始分，其余是 z。）

## 4. 三种行为形态

1. **固定单元 / 全文聚合：换序不变**
   SwordStamp（fixed key）与 SAMark（全文档方向推断）对换序 0 改变。这是设计性质，不是鲁棒性证据：两者的统计量都不依赖句子顺序。句界干预仍改变 `n`（合并 −1、拆分 +1），SwordStamp 合并掉 7%、SAMark 几乎不变。

2. **前缀 / 上下文键控：换序重创**
   PMark 掉 59%、SemStamp 掉 49%。两者都在“当前前缀”上重新采样或重算有效区，换序直接破坏前缀—后继关系。合并与拆分对它们的影响接近（PMark −27%/−26%，SemStamp −32%/−49%）。

3. **块序列绑定：换序部分受损，句界反而可恢复**
   AliMark 换序掉 45%，但合并后分数反而 +2%：内部 RS 搜索能在被合并/拆分的输入上重建接近原划分的候选，`max` 聚合把“外部扰动”吸收掉了一部分。

## 5. 可比性边界（重要）

- **z 不可跨方法比较**：SAMark 的方向由同文响应盲推断，天然偏高（7.65）；PMark 用理论 null p₀=0.5；SemStamp 是二项转移；SwordStamp 是固定密钥 LSH。只有**同方法内的相对变化**可比。
- **阈值达标数不是检测率**：无 human null，`2.33` 是名义值；SAMark 的 10/10 在任何条件下都成立，不携带信息。
- **文档长度不同**：SwordStamp / SemStamp 用 205 token 预算（约 6–11 个单元），SAMark / PMark / AliMark 用 12 句（约 13 个单元）。`n` 越大 z 越大，跨方法的绝对量级因此不可比。
- **两处生成退化**：SemStamp 有 31/78 句是 `MAX_TRIALS` 回退（未满足签名），clean 因此偏弱；SwordStamp doc 8 复读 prompt，只剩 1 个单元。两者都保留在分母。
- 所有方法都只做了**单侧**句界干预（合并首对、拆分最长句），没有固定字节 / 固定有效 `n` 的迁移实验。

## 6. 可以支持的结论（与不能支持的）

**可以**：句界与句序对检测分数的影响**依赖方法的设计**，不是普适常数；固定单元/聚合方法主要受 `n` 影响，前缀键控方法受顺序影响最大，块序列方法可被内部搜索部分吸收。

**不能**：不能说“某方法 FPR/TPR 为 X”，不能说“合并/拆分导致检测率下降 Y%”，也不能把 SAMark 的高 z 当作更强水印。

## 7. 证据

- 远程结果：`/root/swan_pilot/pilot_generation/l2v2/{swordstamp,semstamp,samark,alimark}/result.json`、`l2v2/pmark/detect/result.json`。
- 各方法报告：
  [SwordStamp](pilot_generation_swordstamp/REPORT_normal_length.md)、
  [SemStamp](pilot_generation_semstamp/REPORT_normal_length.md)、
  [SAMark](pilot_generation_samark/REPORT_normal_length.md)、
  [PMark](pilot_generation_pmark/REPORT_normal_length.md)、
  [AliMark](pilot_generation_alimark/REPORT_normal_length.md)。
- 每份报告都记录了脚本 / 结果 SHA256 与官方代码差异（chat 模板、批量采样、vLLM stub）。
