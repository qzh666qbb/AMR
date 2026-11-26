# 复现与版本边界

本版本是开发载体生成与真人材料交付，不是已通过的完整通信实验。
公开结果不包含封存原句/复述、第三方payload、凭据或运行配置；
SOURCE_SHA256.json只能用于在已获研究数据授权时核对原始文件。

## 生成源码与输入

FREEZE.json固定生成入口、事实字母表、测试代码、协议、预算及字面private
计划SHA。现有manifest不允许修改、补样或重试；不可把脚本prepare改指向
旧数据来声称重跑成功。若要新实验，须另立目录、协议和预算，并单独冻结。
API别名底模可能变化，复现需记录provider回执model和当时官方展示版本。

调用语义与人类标签分别封存，公开表不能代替封存文本或真人证据。
既有0/12诊断以及旧No-Go/Halt/Stop仍独立保留。

## 验证入口

依赖：Python、requests、supervisor。运行无计费单元测试：

```bash
.venv-swan-positive/bin/python scripts/test_semantic_fact_carrier_pilot.py
.venv-swan-positive/bin/python scripts/test_semantic_fact_review_handoff.py
```

测试只在临时目录使用测试构造，不生成真人结论或实验性能。
公开冻结源码SHA对应执行前测试，不要覆盖TEST_RESULT.json或旧FREEZE。

已授权private数据存在时，核对当前生成冻结：

```bash
.venv-swan-positive/bin/python scripts/run_semantic_fact_carrier_pilot.py verify
```

两位真人完成后，使用隔离回收入口：

```bash
.venv-swan-positive/bin/python scripts/collect_semantic_fact_carrier_reviews.py collect
```

此入口没有provider、parser或decoder调用。它核对完整标签、证据与真人
声明，有分歧则产生无键裁决包，最终按生成前冻结门统计。不要直接调用
旧式run脚本collect子命令，以免把管理员键交付给裁决者。

audit_semantic_fact_carrier_pilot.py是**空白包交付时**的独立审计入口，
会验证空白标签并重建评审压缩包；真人开始标注后不要用它覆盖交付版本。
未来回收使用上面的collect入口，新的结果单独封存。

## SHA与公开材料

生成冻结、人工交付隔离release、源文件SHA、收口状态和根文档当前SHA
分别记录。根文档修改前快照在report_assets/semantic_fact_carrier_pilot1_20261026/
snapshots_before；此前graph_template与roadmap核验保留历史身份。
人类评审压缩包属于private_review，不纳入公开文件清单。
