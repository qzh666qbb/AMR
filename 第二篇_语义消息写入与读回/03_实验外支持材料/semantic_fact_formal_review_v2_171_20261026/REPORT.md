# v2 正式独立归因入口与 171 条恢复核验

本包绑定 semantic-graph-fact-reader:v2-development。独立评审入口已准备；
现有两个正式答案包均为空，正式确认 0/171，完整队列仍为 0/192。
“171 条”精确绑定此前 NEW_171_CASES.json，排除首批 21 条，不是待定 23 条或全部 192 条。

## 171 条开发核验

| 全量分母 171，保留结构排除 | 完整四事实与助手一致 |
|---|---:|
| v1 原图 | 93 |
| v2 原图 | 109 |
| v2 已保存的助手修订图 | 147 |

171 条中有 152 条结构合格、19 条冻结排除；全部继续保留在分母。
原图仅因 v2 规则新增恢复 16 条，索引为 [38, 39, 48, 80, 81, 94, 112, 126, 127, 130, 131, 150, 170, 171, 176, 182]。
首批 21 条中的索引 26 是另外一条作用域恢复，因此全 192 条新增 17 与本批新增 16 不矛盾。
原有合格成功案例退化为 0。

助手修订图仍有合格擦除 5 条：[54, 55, 77, 151, 183]。
另有 0 条合格非擦除四事实不一致。
原图恢复和助手修订后恢复是两个不同结果；助手修订不证明原图已恢复，更不能证明正式责任层。
不能宣称 171 条全部恢复。

每个新读图调用仅接收图和公共角色／物品，先保存 171 条修订图读出，再计算助手事实对照；
抽取容器包含先前助手材料，已明确记录非独立暴露。没有把助手材料导入真人答案。
171 条新的证据三元组均核对为各自保存图中的字面三元组，未调用 parser、provider、detector 或 GPU。

## 正式评审与回收

两名尚未接触助手／模型答案的真实评审，分别完成全 192 条原图、文字、独立修订图三阶段。
每人 576 条答案；先锁定原图，再加载文字，最后独立修订；分歧由第三人裁决。
正式报告单独汇总本批 171，完整 192 分母和 20 条冻结排除仍保留。

原图页面只包含图和公共合同，没有助手修订、文字事实、v2 预测、规则提示或计划符号。
页面草稿与 reviewer.json 绑定 v2 版本，不能混入 v1 草稿。
回收器复用冻结的真人声明、时间顺序、SHA 和字面证据校验；新增 v2 绑定与两套修订图共同核验。
未填写的真实声明保持 false。初始回收核验合法独立证据为 [0, 0]；正式确认 0。

页面：<http://127.0.0.1:60499/>。页面启动状态以 START.md 和 STATUS.json 的实测结果为准。
原图离线入口：[index.html](index.html)。
[评审包 1](private_review/reviewer1.zip) · [评审包 2](private_review/reviewer2.zip)。

入口已通过 HTTP 与浏览器实测；原图数据没有文字、事实答案、助手修订或预测，
后续阶段与完整导出在未完成原图／文字前保持锁定。7 项回收校验测试通过，
包括真实声明、独立裁决人、不同匿名代码、版本绑定与阶段顺序拒绝。
测试使用明确标注的合成校验夹具，不属于真人提交或实验观察。
规范化 API 只返回三元组，不预测事实；私有源文件路径不经 Web 服务暴露。

```bash
PYTHONPATH=/tmp/amr_fact_readout_deps python3 scripts/collect_semantic_graph_fact_reviews_v2.py \
  --experiment report_assets/semantic_fact_formal_review_v2_171_20261026 \
  --reviewer1 /path/to/completed/reviewer1 \
  --reviewer2 /path/to/completed/reviewer2 \
  --out /tmp/semantic_fact_v2_human_collection
```

评审收集器只使用独立提交事实、原始规范输入和封印 v2 原图读出，
不读取助手事实或行政计划符号。只有真实独立材料通过后，original_restoration_verified /
revised_restoration_verified 才能计数为正式恢复。机器不能证明真人身份或自动证明语义蕴含。

## 证据文件

- [开发核验汇总](RESULT.json)
- [171 条逐条开发 CSV](private_review/CASES171.csv)
- [171 条逐条开发 JSON](private_review/DEVELOPMENT_COMPARISONS_171.json)
- [初始正式回收核验](FORMAL_ENTRY_AUDIT.json)
- [版本与输入冻结](FREEZE.json)
- [源 SHA 核验](SOURCE_SHA256.json)
- [交付 SHA](SHA256.json)

私有文本、图和答案位于 private_review，不属于公开材料。原 v1、v4、
首次正式入口、全 192 助手包和 v2 开发包均未修改。
