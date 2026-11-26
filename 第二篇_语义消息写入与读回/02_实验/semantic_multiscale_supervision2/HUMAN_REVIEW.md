# 真人补充监督入口

2026-10-26。两套材料已准备，当前有效真人提交0，全部标签空白。
每包192条实际全文事实／事件清单、96组原句—复述配对、
1320个共同候选，共1608行；事件清单在192条facts行内填写，不另计192行。
每条全文可能有多个事件，实际人时不能用行数当作已完成任务量。

- [评审者1完整包](private_review/reviewer1.zip)
- [评审者2完整包](private_review/reviewer2.zip)

分别交给两位真实评审者；本次未向他人发送材料。
不查看`semantic_fact_carrier_pilot2/private_review/model_review/`及模型完成答案。
先独立填写facts.csv，列全文实际事件，再标candidates.csv，最后核对pairs.csv。
详细字段、逐字字符证据和unknown政策见每包INSTRUCTIONS.md及SCHEMA.json。
原facts/pairs公共字段和匿名ID沿用载体v2，新增标签不重解释旧模型结果。

完成目录分别放回本实验`private_review/reviewer1/`、`reviewer2/`。
填写真实评审代号、完成时间和独立/真人/未用模型代填声明。
空白ZIP永久保留，返回CSV和声明在收集时另封SHA；不覆盖载体v2旧包。
管理员映射留在工作区外缓存，不复制给评审者。

```bash
.venv/bin/python -B scripts/collect_semantic_supervision2.py collect
.venv/bin/python -B scripts/run_semantic_supervision2.py check
```

字段或证据未完成时不会生成金标签。两人有分歧时产生第三位真人空白裁决包，
不带其他人的答案；完成裁决后再执行collect。
完整金标签也可能不过原90%/80%载体门或清单完整性要求；不得把unknown自动
转通过。收集封存的是本补充版本，不追溯改写载体v2原HUMAN_REVIEW_STATUS。
实际原载体门的计算规则与原冻结程序相同；模型辅助标签不进入此计算。

当前还缺新事实模板、核心匹配器和R-context原图特征。真人完成后，
先按[协议](PROTOCOL.md)完成图层语义与资源预检；不能直接启动旧结构簇
24列缓存上的新事实训练。
