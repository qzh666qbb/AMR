# SWAN 弹性检测后续计划

日期：2026-10-14。用户已要求“思考规划一下，后续怎么做并执行”。
本计划定义新评估；不恢复任何已停止的生成 pilot 或 certificate 实验。

## 当前判断

已有完整链路与冻结参数下的检出结果，但还不足以宣布完成鲁棒防御。

| 事实 | 意义 |
|---|---|
| 原 independent Null 6/1000 误报 | 支持原 100–220 词人类文本分布的 observed FPR=0.6%；单侧 95% 上界 1.1808%，不是严格 FPR≤1% 证明 |
| 30 篇正例只有 17–46 词，攻击 17–48 词 | 原 calibration 没有短文本桶；93.3%/90.0% 是长度分布外回退下的检出率 |
| 30 篇只有 21 篇 all-injection-accepted | 全部30篇保留为开发分母；不能统一称为严格注入、质量合格正例 |
| 唯一新增逃逸组 `c4-validation-252` 只有一个候选 Span | 候选边界漏掉了 that/as/though/yet 等连接点；属于边界覆盖线索，不证明 AMR Parser 是唯一原因 |
| C0/R0/R1/R4 来自同一篇126词文档 | 是相关 case study，不是4篇独立正常长度正例 |
| 当前 DP 优化 utility 总和，再计算 $U/\sqrt{N}$ | 没有声称在所有 $N$ 上全局最大化归一化统计量，也不提供重分句证书 |

## 执行顺序

| 阶段 | 动作 | 交付与继续条件 |
|---|---|---|
| 1，当前执行 | 1000短文本校准+1000独立测试；与原正式集来源无交集 | 新短文本桶制品、原/新 calibration 对照、精确FPR区间 |
| 2，当前执行 | 30篇baseline的5种固定标点变体；1000独立Null的相同变体；保留既有64行 | 每条件检出/FPR；每文档五变体最坏存活率、任一变体误报率 |
| 3，完成后裁决 | 按冻结判据做Go/No-Go，审计全部SHA、p-value、PENMAN与分母 | 失败也写结论；不在本轮改阈值、样本、parser、Bank或边界规则 |
| 4，条件性下一轮 | 如果边界覆盖不足，设计基于句法/局部片段的候选边界版本，冻结新开发/测试身份 | 对完整新检测流程重新校准；不把往词表追加本次失败连接词当作独立验证 |
| 5，条件性下一轮 | 在新detector通过开发门后，做hard-only/soft-lattice与结构分数消融 | 每种模式各自校准，并报告同长度独立Null FPR、检出率及冷/热耗时 |
| 6，正式确认 | 新来源、不同模板的100–220词水印正例；质量冻结后盲测 | 来源/严格注入/独立质量/Null资格齐全，才报告正式正常长度鲁棒性；付费生成前另写预算 |

当前直接执行阶段1–3。阶段4–6依赖结果和数据资格，不提前运行失败路线，
也不把已有开发集转换为新的独立holdout。

## 本轮冻结规模

| 输入 | 文档/行数 | 说明 |
|---|---:|---|
| short calibration | 1000 | 17–24、25–32、33–40、41–48词四层各250；每源文档一个完整句前缀 |
| short independent test | 1000 | 同样四层；与calibration、原正式集六种身份均无交集 |
| prior evaluation | 64 | 30baseline+30既有攻击+同一文档的4个case |
| positive punctuation stress | 150 | 30文档×5固定变体 |
| independent Null punctuation stress | 5000 | 1000文档×同5变体 |
| 总检测输入 | 7214 | 变体之间相关，不当作7214个独立样本 |

固定变体为全分号合并、相邻两句分号合并、全逗号合并、换行合并、空格合并。
保持大小写敏感词汇序列和词序。合并问句/感叹句可改变语气；不报告Valid ASR。
自然人类文本Null与模板注入文本仍有语体与生成方式差异。

输入来源来自既有sealed calibration/test分配表后续区间。独立性结论针对
明确声明的原正式cohort与正例输入，不能追认为未见过的全历史数据。
未访问sealed main，不更改原失败pilot。

## Calibration 与统计规则

- 原 calibration SHA256：
  `a739d390819e65b22fd153ad363490076f08a4e1181fe40b348e9ed8665f7c7d`。
- 原制品保留。新制品用原1000条长文本calibration和新增1000条短文本
  calibration重建；原已有长度桶中的统计值必须逐项相等。
- 独立测试与攻击分数不进入拟合；不根据TPR调整阈值。
- 所有决策使用上尾有限样本p值与固定 $\alpha=0.01$。
- FPR分别报告干净文本、每个固定变体、每文档任一变体和干净/变体任一误报；
  后两项是选优攻击的family指标，不直接等同于每条件1%目标。
- 正例分别报告原文、既有改写、每个固定变体和全部五变体均检出的条件存活率；
  条件分母只用同一calibration下原文可检出的文档。
- 95%二项区间用Clopper–Pearson。五个条件的区间是逐项区间，没有同时置信保证。
- 严格1%支撑：干净短文本FPR单侧95%上界≤1%。
- 工程Go：干净与每个固定Null变体FPR单侧95%上界≤2%，
  且原文可检出条件下五变体全部存活率≥80%。
  2%是探索性工程门，不替代严格1%主张。

## 工程与资源

- 固定原Bank、Parser、detector源文件SHA和参数：$K=3$，
  `max_span_words=80`、`score_center=0.65`、`green_threshold=0.75`。
- 网络API/新文本生成调用数为0；使用已部署3090。
- CPU预检：全部输入存在full-coverage path；22163个唯一normalized Span，
  37270条Span访问记录。按11 Span/s加30%余量约0.73解析小时；
  实际还包含Bank结构打分、checkpoint写盘与审计。
- 独立缓存：`build/length_boundary_v1.db`。
- 23项相关测试通过。新增5项覆盖词序、标点、去重、恢复拒绝和相关分母。
- Supervisor持久化、flock互斥、逐行fsync、HEARTBEAT.json。
  出错停止并写FAILURE.json，不自动反复重启；同配置可显式断点恢复。
- 完成后自动运行无模型审计，产出`AUDIT.json`。

## 产物与进度

- 冻结输入：`INPUT_MANIFEST.json`、`inputs/*.jsonl`。
- 运行绑定：`RUNTIME_MANIFEST.json`。
- 结果：`results/CALIBRATION.json`、`results/*_rows.jsonl`、
  `results/RESULT.json`、`results/REPORT.md`。
- 运行进度：`HEARTBEAT.json`、`RUN.log`、`STDERR.log`。
- 最终裁决在结果与审计完成后更新总体规划和主张矩阵；
  本轮结果不会自动升级旧CL04–CL08、CL12或CR08。
