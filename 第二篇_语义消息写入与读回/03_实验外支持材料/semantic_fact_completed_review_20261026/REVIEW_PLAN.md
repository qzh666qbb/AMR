# Problem Review

- Files read: 原始 reviewer1 事实表与配对表、评审说明、冻结协议、既有模型逐条标注、事后口径复核及目标对齐核验结果。
- Task understanding: 将192条事实和96组配对的模型评审填写为完整表格，并补充逐版本自然度评分、精确字符证据和解释。另保存R1表达意向口径，供对照查看。
- Provenance: 本轮复用既有语义标注并逐条重读自然度；模型已接触目标。不是独立、盲法或真人评审。原真人材料与正式门禁保持原有状态。

# Detailed Plan

## Sheet Plan

1. Sheet: 说明 — 身份、口径、证据索引及使用方法。
2. Sheet: 事实 — 填满原事实模板中的标签、证据、质量和解释。
3. Sheet: 配对 — 填满原配对模板中的事实、状态、次序保留标签和双侧证据。
4. Sheet: 条件事实 — R1表达意向口径的完整副本。
5. Sheet: 自然度 — 每版本的质量分、依据、评分出处和证据。

## Schema Plan

1. Sheet: 说明
   - Row fields: 属性、值。
   - Column fields: 身份声明、目标暴露、口径、质量尺度、字符索引、文件用途。
   - Value source/calculation: 评审方法和文件来源的文字说明；无计算单元格。
2. Sheet: 事实
   - Row fields: 原事实表192行。
   - Column fields: 原模板全部字段，保留ID、公共角色、物品与文本。
   - Value source/calculation: 原模板payload＋既有逐条严格语义标注＋本轮自然度分数；无公式。
3. Sheet: 配对
   - Row fields: 原配对表96行。
   - Column fields: 原模板全部字段，保留ID、原句与复述。
   - Value source/calculation: 原模板payload＋既有逐条配对判断；字符证据由原文定位并验证；无公式。
4. Sheet: 条件事实
   - Row fields: 与事实表相同的192行。
   - Column fields: 与事实表相同。
   - Value source/calculation: 只在事后R1接受的第9、37、38、45、86组使用明确表达意向的状态标注；解释中逐行标明条件；无公式。
5. Sheet: 自然度
   - Row fields: 每条文本一行，与事实ID关联。
   - Column fields: item_id、pair_index、version、quality、reason、evidence_json、provenance。
   - Value source/calculation: 模型逐条重读后的评分及理由；与目标是否正确分开；无公式。

## Style Plan

1. 所有工作表统一Arial字体，深蓝表头、白色加粗文字；正文使用白色与浅灰交替底色、浅色行分隔线。
2. 事实、配对及自然度工作表冻结表头并启用筛选，正文换行；文本、证据和解释列设较宽。
3. unknown与4分项以浅色突出，identity声明加粗；不引入统计计算单元格。统计汇总放入另行核验的Markdown/JSON报告。
4. CSV遵循原模板字段及次序；附模型身份元数据、私有逐条可读报告、SHA清单和ZIP。含原文的文件仅保存在已忽略的private_review目录。
