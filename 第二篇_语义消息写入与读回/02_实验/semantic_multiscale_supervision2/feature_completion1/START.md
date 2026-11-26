# W06 特征补全：已冻结，等待原图与真人

2026-11-02。原192文本、1320候选、3960视图和12/4/4/4场景划分保持。
不是已完成特征、训练或独立确认。

- 原候选全部逐项重放一致，lemma SHA256：
  `60f52f5f04b51ee23a3e4a1b806b993d4a1185754984e90b0dacdc1953f462d4`。
- spaCy 3.8.2 / en_core_web_sm 3.8.0；全部模型文件SHA见LEXICAL_MODEL.json。
- 9份旧源文件、96份生成文档、50份历史制品、2份原评审ZIP通过原SHA验证。
- 7项实现测试通过；只使用合成数据检验逻辑，不计入科学结果。
- 实际collect结果：完整真人0、gold=false、training_runs=0。
- 实际check结果：原始图未完成、真人未返回、实际24模板和特征未释放。

实现与限制见[W06记录](../../../../experiments/swan_research_completion_20261102/W06_IMPLEMENTATION.md)。
新完整图在相邻graph_completion1任务中排队，特征不复用旧结构字典分数。

运行命令（仓库根目录，依次执行）：

```bash
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py check
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py collect
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py templates
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py features
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py select
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py calibrate
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py predict
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py evaluate
```

模板仅使用训练原句的真人实际carrier符号，先封存后评分；不访问计划符号或其他角色标签。
图语义完整性采用v2开发规则，一致性不是独立图真值。旧test已经暴露，
完成后仍只报告开发结果；完整消息恢复不属于本候选身份端点。
