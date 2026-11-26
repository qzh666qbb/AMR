# 人工盲评交付与回收

两套私有盲评包已经生成，答案全部空白。每位真人独立处理96条载体语义检查、
96条复述语义/事件对应检查、72篇全文盲事件标注。总计每人264项；
unknown、未定位和失败均保留完整分母。当前人工完成数为0，
正式人工G1/G2/G3与G4语义顺序机制均为NOT_EVALUATED。

先完成只看全文的blind_events.csv，再看其余两个任务；三个任务采用不同匿名ID。
两位评审者材料顺序分别随机化，不显示文档/槽位/模板编号、计划符号、条件或模型分数。
语义检查需要显示待实现目标意义图，但不显示字典分类和检测分数。
复述检查只看源文本与复述，不显示目标图或符号。完整操作说明在各包内INSTRUCTIONS.md。

包位于工作区外，内含原始研究文本，只向实际参与授权评审的人提供：

- [评审者1压缩包](file:///Users/bytedance/.cache/amr/semantic_sequence_readout1/human_review/reviewer1.zip)
- [评审者2压缩包](file:///Users/bytedance/.cache/amr/semantic_sequence_readout1/human_review/reviewer2.zip)
- [评审者1目录](file:///Users/bytedance/.cache/amr/semantic_sequence_readout1/human_review/reviewer1/)
- [评审者2目录](file:///Users/bytedance/.cache/amr/semantic_sequence_readout1/human_review/reviewer2/)

admin目录含对照键，不在评审压缩包内；不要交给评审者。
已准备材料但没有向任何人发送，也没有将模型判断充作真人判断。
压缩包仅是交付快照；回收时将填写完成的CSV和reviewer.json放回对应reviewer目录。
reviewer.json填写不同评审者代号、时间及真人/独立完成声明。

回收检查命令（仓库根目录）：

```bash
.venv-swan-positive/bin/python scripts/prepare_semantic_readout_review.py collect
```

检查逐条核对匿名ID、未改动的输入正文、完整计划行数、合法答案、
字符范围与原文一致、无重复范围，以及不同真人完成声明。
空白包已实际运行回收检查，正确返回human_completed=false和0完成行，
没有自动把空白或unknown计为语义正确。
检查通过后的标签存私有RETURNED_LABELS.json；分歧须第三位真人裁决，
通过回收检查本身也不自动升级任何正式研究门。

当前状态见[HUMAN_REVIEW_STATUS.json](HUMAN_REVIEW_STATUS.json)与
[HUMAN_COLLECTION_CHECK.json](HUMAN_COLLECTION_CHECK.json)。
