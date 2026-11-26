# 主张纠偏登记

日期：2026-09-18。原始副本由pre_reset_hashes.json锁定；原实验JSON、
日志、分数与manifest保持不变。修订后的文档哈希另列于errata_audit.json，
不得为了通过旧审计重新生成旧manifest。

| 位置/旧主张 | 当前处理 | 原因/唯一必要端点 |
|---|---|---|
| 旧矩阵C1混合191/250与218/250 | 拆为CL01/CL02 | 固定K与反馈预算是不同威胁模型 |
| 旧矩阵C3把代数/oracle称suggestive | CL04未确认 | 只能由正常长度C2 vs C0的H2确认 |
| 旧矩阵C5合并人工图与605候选关联 | CL09独立D诊断；候选门贡献CL14 | 不同观测对象，不能拼成一个机制端点 |
| 旧矩阵C6、组合报告、旧叙事的parser必要性判断 | CL10撤回真实文本结论 | D不是合句文本的无drift反事实 |
| precision主导/whole-graph主要因果路径 | CL07未确认 | 缺真实候选图上的因果对照 |
| 249/250原始低分覆盖率 | 仅描述 | 包含质量失败，不是Valid ASR |
| 29/30、A-B-A | 限定短文本与原阈值 | 未匹配正常长度、盲质量、条件FPR |
| 公式N=1最高z | 保留sqrt(3)代数事实，新增接口区别 | 官方直接AMR入口NaN；预解析入口计算z |
| KGW 0/30、SynthID 1/30 | 未匹配范围对照 | 生成模型、长度与SWAN不匹配 |
| 局部多实例/经验尾/motif | 三条开发负结果 | 不可后验放宽门；不启动防御 |
| “完整复现SWAN模型” | 按具体checkout及后端声明范围 | 本地适配不等于论文生成模型复现 |
| “不存在万能AMR算子” | 限制为已尝试算子和资产 | 有限失败不能推出普遍不可能 |
| 历史质量统一称人工 | 保留原始评审来源和口径 | 不得伪造两名独立人工评审 |
| 旧confirmation3、15单元A/B为下一步 | 标记inactive/superseded | 新清单取代旧长度/接受门及共同阈值 |
| 旧论文假设z_sem+z_parse等可直接解释分解 | 归档解释，不作当前证据 | 未有可识别的真实文本因果估计 |

扫描范围：根目录`叙事.md`、`CURRENT_RESULTS.md`、`RESEARCH_STATE.md`、
`CLAIM_EVIDENCE_MATRIX.md`，归档`SWAN_RESEARCH_NARRATIVE.md`、
`任务规划.md`，以及`paper_strict30_draft`中的全部Markdown/TeX。
归档正文原样保存，入口加superseded标记并引用本表；不能将带标记的旧
正文复制到新论文。旧编译PDF/DOCX未重生成，属于已撤下的历史版本。

新论文用`lint_research_claims.py --mode final`，不允许用历史标记绕过。
Lint只检查已列高风险短语与端点合同，不替代人工核读，也不声称覆盖所有
可能的因果过度表述。原始实验输出中的旧字段通过TERMINOLOGY解释映射；
不修改原始schema来制造历史合规性。

当前无normal-length、count-neutral、quality-qualified确认结果。
P0/P1/P2文件处理不产生新的模型、parser、S2Match或检测观测。
