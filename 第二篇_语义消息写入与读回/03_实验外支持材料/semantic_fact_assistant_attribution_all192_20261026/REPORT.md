# 192 条助手辅助归因全量结果

覆盖全部 96 条原句及 96 条复述。本轮新增核对 171 条，追溯导入此前 21 条。所有结论均为助手依据字面文字及原图的候选解释；正式独立真人确认仍为 0/192。

[逐条证据](private_assistant_attribution/REPORT.md) · [192 条 CSV](private_assistant_attribution/CASES.csv) · [实际重放验证](REPLAY_RESULT.json)

## 汇总与口径

| 候选问题／核对结果 | 案例数 |
|---|---:|
| 四项事实未发现焦点差异 | 93 |
| 冻结排除且四项事实一致 | 11 |
| 代词同指／省略角色未绑定 | 41 |
| 物品头或同一物品连接错误 | 5 |
| 让步作用域，解析／读图层未定 | 11 |
| 接收来源角色错连 | 12 |
| 明确接收分句缺失 | 1 |
| 明确否定交付分句缺失 | 1 |
| 接收者姓名与角色未连接 | 2 |
| 物品限定关系，表示／读图层未定 | 3 |
| 具名发送者被表示成代词 | 4 |
| 移动／传递表达与来源读出覆盖 | 8 |

原图四项事实与助手文字解释一致 104/192。沿用冻结结构排除后，原图主要公开分类一致为 93/192，擦除 99 条。原 v4 开发结果 93/192 与 99 条擦除未改写。
上表为互斥主类。冻结排除共 20 条，其中 11 条四项事实一致，另 9 条同时有语义问题，已按具体语义候选列入其他主类；结构排除并未减少。

实际保存并重放 79 个焦点修订图，其中 79 个重读四项事实与助手解释一致；另有 113 个保持语义的原图重放。全部 192 个候选／原图重放通过当前 PENMAN/AMR roundtrip，无当前 warning。
79 个焦点修订中，77 个改变焦点语义连接，2 个仅去重序列化三元组。

候选重读仍有 11 条未形成完整事实，涉及移动／传递表达及物品限定关系；未添加专门迎合规则的来源或限定词。另有让步作用域对照虽然恢复读出，归因层仍未确定。共 23 条保留解析／读图层不确定性。

## 主要发现

确定计划与尚未发生要在同一方向、物品及断言作用域中形成证据。许多图保留否定和 yet，却把否定的 he/she/it 留作孤立身份或缺少接收角色。另一组计划图已有完整实体和状态，但 concession 挂在计划内 hand 上，冻结遍历使现实否定也进入计划作用域；移动挂点只能验证敏感性，不能证明哪一层错误。

receive:ARG2 的来源错连、匿名 person 未连回具名接收者、物品错误连接和明确分句遗漏都有可核查的文字—图差异。纯 ABCD 分类没有观察到四项事实正确却映射错误的候选。移动表达 slide/pass 与物品用途逆关系则有读图覆盖不足的迹象，需要保留角色语义是否合理的另一种解释。

20 条原解析 warning／结构排除保持冻结。只有 2 条在当前本地解码中仍复现重复三元组 warning；其余原阶段 warning 不能由当前解码未报警来撤销。2 个重复图仅做三元组去重对照，仍不纳入原主要正确数。

## 证据与复现

私有 CASES.json/CASES.csv 含全部 192 条文字跨度、原图三元组、原始读出、候选归因、精确增删三元组、修订 PENMAN 及真实重读；NEW_171_CASES.json单列本轮。IMPORTED_PREVIOUS_21.json 保留此前 21 条原记录，原文件未改。private_assistant_attribution/REPORT.md 提供逐条可读证据。

运行 replay_counterfactuals.py 可重新核对 SHA、三元组增删、roundtrip 及四项重读。SOURCE_SHA256.json 指向冻结原材料，VALIDATION.json 记录 59 个文件前后逐项一致及当前代码与 v4 冻结一致。没有调用生成模型、AMR 模型或 GPU。

## 独立评审边界

助手已经接触开发结果，本批不能充当两个独立真人。每条 human_confirmed、independent_review、formal_attribution_confirmed 均为 false。reviewer1/2的身份声明、三个阶段答案及冻结回收结果保持原样；正式入口沿用此前评审 UI。

这些焦点修订是同批、文字引导的开发反事实，不是整篇人工 AMR 金标准，也不是新的正式正确率。配对行和重复文字仍保留在 192 条分母，不能当作192 个独立基础样本。公开报告仅含聚合结果与版本／校验信息；文字、原图和详细证据放在 git 忽略的私有目录。

192 行共有 179 个不同的字面文本 SHA，以及 96 个不同的助手四项事实组。本包用于开发复核；正式盲评继续使用独立空白包，按原图、文字、修订三个阶段完成。

## 本地来源

- 冻结规范输入：experiments/semantic_fact_layers_v4_readout1/private_review/FORMAL_CANONICAL_INPUTS.json
- 冻结图读出：同目录 GRAPH_ONLY_READOUTS.json；现有开发口径见上级 REPORT.md。
- 实际读图与分类：src/core/semantic_graph_fact_reader.py、src/core/semantic_fact_carrier.py。
- 首批证据：report_assets/semantic_fact_formal_review_start_20261026/private_assistant_attribution/CASES.json。

来源均为本项目原始材料。本分析没有独立外部语义评审来源；语义候选不标为正式确认。
原解析 warning 家族由 experiments/semantic_fact_layers_v3_parse1/PARSER_WARNING_SUMMARY.json记录：20 条带绑定诊断，其中 19 条出现已有概念的括号序列化问题，1 条缺少起始括号，2 条出现重复三元组 epigraph；家族计数重叠，不能相加成分母。该摘要明确诊断不是真正语义错误标签。本轮未重新运行原 AMR 模型。
