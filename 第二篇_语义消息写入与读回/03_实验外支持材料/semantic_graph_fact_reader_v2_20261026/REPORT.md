# 读图器 v2：让步作用域与移动／接收规则

原始 23 条疑问中，17 条按 v2 开发规则恢复完整读出：11 条让步作用域、6 条移动／接收组合；6 条继续擦除。这里的恢复指同一批原图与非独立助手文字事实的一致性，不是正式语义正确率或责任层结论。

v1 模块、v4 冻结实验、原图、助手归因包和真人评审材料均保持原 SHA。v2 使用独立模块与入口；192 条原图的两个版本读出先保存，再加载助手事实对照。

## 规则边界

让步规则仅接受直接连接的计划交付和同物品、同方向、完整绑定的 negative＋yet 交付，要求唯一局部 decide-01／plan-01 及同一具名计划者。内部作用域遍历将现实否定解释为局部计划的并列断言；原 concession 的方向和三元组不改写。外层 say／want／plan／or、condition、purpose、future、even-if 仍阻断读出。这种局部作用域解释是待独立判定的开发假设，并非 AMR 规范保证。have-concession-91 的重述形式本轮不新增作用域豁免，不能把任意让步边视为可自由翻转。[cite:3]

移动规则支持 slide-01 与 pass-05，并要求明确、非否定、非计划／条件／未来的 receive-01。发送者来自移动 ARG0，接收者来自 receive ARG0；遗漏来源可以联合绑定，明确未绑定或冲突来源不能当作遗漏。slide 的 beneficiary／ARG4／direction 仅作一致性约束，空间 ARG2 不作为人名。共享物品节点优先；不同节点必须完整描述一致且双方唯一配对，描述中未被读出的限定关系也不能被忽略。重复候选、冲突目标、未绑定方向代词或未绑定竞争移动均擦除。物品描述相同并不独立证明两事件同指，跨事件连接仍是显式开发假设。

PropBank pass.05 的 ARG0／ARG1／ARG2 分别是给予者／易手物／接收者；pass.04 是允许经过，不能扩入 give 白名单。[cite:1] slide.01 的标准核心角色只有 causer 和 moving thing，ARG4 不能当作规范接收者。[cite:2]

失败时，顶层汇总保留 receive 的具名接收者与完整物品。三项角色／物品部分事实保留不构成完整转移状态，ABCD 继续擦除。局部解码 warning 也会在 v2 单独调用时阻断预测，冻结的 20 条结构排除继续留在全量分母中。

## 23 条原图结果

| 规范索引 | 原因族 | v1 | v2 | 与助手四事实一致 |
|---|---|---|---|---|
| 26 | scope | 擦除 | C | 是 |
| 38 | scope | 擦除 | C | 是 |
| 39 | scope | 擦除 | C | 是 |
| 48 | scope | 擦除 | C | 是 |
| 54 | object_relation | 擦除 | 擦除 | 否 |
| 55 | object_relation | 擦除 | 擦除 | 否 |
| 58 | scope | 擦除 | 擦除 | 否 |
| 77 | object_relation | 擦除 | 擦除 | 否 |
| 80 | scope | 擦除 | D | 是 |
| 81 | scope | 擦除 | D | 是 |
| 94 | scope | 擦除 | C | 是 |
| 112 | scope | 擦除 | D | 是 |
| 126 | scope | 擦除 | D | 是 |
| 127 | scope | 擦除 | D | 是 |
| 130 | motion_transfer | 擦除 | A | 是 |
| 131 | motion_transfer | 擦除 | A | 是 |
| 150 | motion_transfer | 擦除 | A | 是 |
| 151 | motion_transfer | 擦除 | 擦除 | 否 |
| 170 | motion_transfer | 擦除 | A | 是 |
| 171 | motion_transfer | 擦除 | A | 是 |
| 176 | scope | 擦除 | D | 是 |
| 182 | motion_transfer | 擦除 | B | 是 |
| 183 | motion_transfer | 擦除 | 擦除 | 否 |

继续擦除：54／55 的 ink:instrument 限定、77 的 sample:ARG0 限定本轮不扩白名单；58 的 i 仍未绑定为 Ivo，不能靠计划／让步规则猜姓名；151 的 pass-04 不支持交付；183 的 direction→she 未绑定，不能用配对接收者回填该代词。151 仍保留已知接收者和物品，183 还保留已知发送者，状态继续 unknown。

## 192 条回放与退化核对

| 冻结结构资格后的全量分母 | v1 | v2 |
|---|---:|---:|
| 分母 | 192 | 192 |
| 完整四事实与助手一致 | 93 | 110 |
| 符号与助手一致 | 93 | 110 |
| 擦除 | 99 | 82 |
| 未擦除符号不一致 | 0 | 0 |

结构资格仍为 172 条合格、20 条排除。原有合格成功案例退化数为 0；原有合格非擦除读出的预测或四事实变化数为 0。17 条新增完整读出全部在这 23 条疑问内。68／69 的局部 warning 图从 v1 原始 A 改成 v2 原始擦除；两行一直属于冻结排除，主口径均为擦除。

四事实对照使用助手核对的实际文字候选，不使用计划符号；因此数字可能与基于此前模型文字事实的 v4 表格不同。这组数字反映开发对照，不能作为 independent FPR／TPR、泛化准确率或正式归因。

## 验证与复现

51 项测试通过，包括原 v1 的 21 项兼容测试及新增规则反例。测试图是明确标注的合成单元用例，不计入 192 条观察或任何效果统计。192 条原始归一化三元组在 v1／v2 间完全一致；顶层、事件、提示和规则轨迹的证据均逐条核对为原图三元组。两次 v2 原图回放结果一致；v1 重放与冻结输出逐项一致。全部源封印在前后核验通过。

运行环境为 Python 与 penman 1.3.1，不需要 GPU、parser、provider 或 detector。

```bash
PYTHONPATH=/tmp/amr_fact_readout_deps python3 scripts/run_semantic_fact_graph_readout_v2.py read --input report_assets/semantic_graph_fact_reader_v2_20261026/supporting_code/graph_contract.example.json --out /tmp/readout_v2.json
PYTHONPATH=/tmp/amr_fact_readout_deps python3 report_assets/semantic_graph_fact_reader_v2_20261026/supporting_code/test_reader_v2.py
PYTHONPATH=/tmp/amr_fact_readout_deps python3 scripts/run_semantic_fact_graph_readout_v2.py replay --tests-source report_assets/semantic_graph_fact_reader_v2_20261026/supporting_code/test_reader_v2.py --out /tmp/semantic_reader_v2_replay
```

read 输入是仅含 original_penman、contract 的 JSON 对象或对象列表；case_id 可选。contract 严格限定 role_one、role_two、object。附带的 graph_contract.example.json 是合成使用示例，不计入观察数据。额外目标／答案字段会被拒绝。新 replay 目录必须不存在，避免覆写已保存结果。跨目录运行可设 AMR_READER_ROOT 为仓库根目录。

开发输出与全部三元组位于 private_development/；代码快照和测试位于 supporting_code/。SHA256.json 覆盖交付文件且排除自身。公开共享时只取规则、汇总、脚本和 SHA，private_development 含私有原图派生材料，不作为公开包。

正式独立真人确认仍为 0/192。v2 不更新原归因层标签，不把开发恢复追溯写成 v1 成功。

## 证据与规则来源

- [逐条对照与规则轨迹](private_development/COMPARISONS.json)
- [23 条逐行表](private_development/CASES23.csv)
- [保存后才加载参考的阶段记录](PRE_REFERENCE_SAVE.json)
- [汇总与验证](RESULT.json)
- [封印核验](SOURCE_SHA256.json)
- [先前 23 条分析](../semantic_fact_unresolved23_analysis_20261026/REPORT.md)
- <a id="cite-1"></a>[cite:1] PropBank pass frames（单一一手规范源）：https://raw.githubusercontent.com/propbank/propbank-frames/master/frames/pass.xml
- <a id="cite-2"></a>[cite:2] PropBank slide frames（单一一手规范源）：https://raw.githubusercontent.com/propbank/propbank-frames/master/frames/slide.xml
- <a id="cite-3"></a>[cite:3] AMR concession annotation guidance（单一一手规范源）：https://uhermjakob.github.io/amr/lib/popup/concession.html

frame 与让步关系的上述规范约束来自各自一手规范。局部 scope 修复和跨事件补全的有效性来自本批开发回放与规则反例；没有独立评审证明它们普遍正确。
