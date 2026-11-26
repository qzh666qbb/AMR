# 独立真人证据回收入口

2026-11-02。程序准备、模型辅助诊断和独立真人证据分别记账。
本轮已实际运行v2图归因回收，两个评审的有效提交均为0，完整分母192。

## 优先：W08 图/文字/修订图三阶段

复用现有192例完整材料，不再生成重复空包。两位未接触模型或助手答案的评审分别使用：

- [评审包1](../../第二篇_语义消息写入与读回/03_实验外支持材料/semantic_fact_formal_review_v2_171_20261026/private_review/reviewer1.zip)
- [评审包2](../../第二篇_语义消息写入与读回/03_实验外支持材料/semantic_fact_formal_review_v2_171_20261026/private_review/reviewer2.zip)
- [三阶段本地界面](../../第二篇_语义消息写入与读回/03_实验外支持材料/semantic_fact_formal_review_v2_171_20261026/index.html)

原图阶段先锁定，再看文字，再独立修订。每人576条答案。公开合同、图和文字均已装入包中；
目标符号、预测和助手修订不用于真人填写。遇到分歧另由第三人裁决。
全192与历史171子集同时汇总，20条结构排除继续保留在全192分母内。

从仓库根启动支持图规范化的本地界面：

```bash
.venv/bin/python "第二篇_语义消息写入与读回/03_实验外支持材料/semantic_fact_formal_review_v2_171_20261026/serve_review.py" --port 8769
```

回收真实提交时使用新的输出目录：

```bash
.venv/bin/python scripts/collect_semantic_graph_fact_reviews_v2.py \
  --experiment "第二篇_语义消息写入与读回/03_实验外支持材料/semantic_fact_formal_review_v2_171_20261026" \
  --reviewer1 "/实际提交目录/reviewer1" \
  --reviewer2 "/实际提交目录/reviewer2" \
  --out "experiments/swan_research_completion_20261102/private/真实回收批次1"
```

本轮实际[回收审计](human_collection1/AUDIT.json)为NOT_READY；它不是新的人评结果。
上述包含私有文本/图，不能作为公开论文附件直接发布。

## W06 新事实监督

[评审包1](../../第二篇_语义消息写入与读回/02_实验/semantic_multiscale_supervision2/private_review/reviewer1.zip)、
[评审包2](../../第二篇_语义消息写入与读回/02_实验/semantic_multiscale_supervision2/private_review/reviewer2.zip)
包括192全文事实、96配对和1320共同候选。需要完整事件清单、背景/重复/未知分类，
不能直接用W08单个图的符号标签替代候选身份。这些材料已有，当前仍无有效真人提交。

迁移后的实际回收及后续特征/训练入口已接通，原ZIP与代码SHA保持不变。
两位真人完成各自原目录中的材料后，从仓库根执行：

```bash
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py collect
.venv/bin/python3.9 scripts/run_semantic_supervision_features_completion1.py check
```

存在分歧时回收器自动生成第三人独立裁决包。完整原图及真人证据满足条件后，继续
`templates`、`features`、`select`、`calibrate`、`predict`、`evaluate`，每阶段分别封存。
本轮实际执行collect仍为PENDING_HUMAN_RETURNS、完整评审0；无需重复生成空包。

## W05 三臂身份支持

严格三臂选择器、全共同候选全集和独立支持回收器已实现。
当前回放只有一个来源、7个条件、1434个可表示候选—事件关系；这批是工程开发验证。
原子全集与未填写支持格式保存在
`experiments/swan_atomic_alignment_completion1/private/`。
新独立效用比较还需来源隔离的数据、完整事实清单和各臂全流程再校准，
不能把这1434个关系当作1434篇独立样本或直接充作正式FPR测试。

W02、W03生成完成后各自产生质量评审材料；尚未生成的文本当前没有伪造占位答案。

## 新正常长度链路与X03

W02/W05 [正常长度后继](../swan_normal_completion1/START.md)已部署排队：
生成后产生W02双人A/B盲评CSV，使用`run_swan_normal_completion1.py quality`回收。
W05原图和自动预测先封存，再生成完整5400行共同对应全集；
使用`collect_atomic_alignment_oracle2.py`回收两人及必要第三人裁决，
再由`swan_normal_alignment1.py`消费真实Oracle结果完成三臂校准/统计。
支持对应不等于完整事实实例真值；身份F1仍需独立事实清单，不代填。

X03共享父独立Bank端点人评，无需为相同clean/selected rewrite重复标注。
[三流程回收后继](../swan_multiparser_quality_collection1/README.md)已部署，
按原文本/候选身份绑定到三个检测流程，不改变已经选择的攻击；
父包没有覆盖的句界条件不能借用复述标签。
