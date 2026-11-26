# 修改结果与真人回收

方案和代码已修改，22项工程/回归测试通过，旧结果和SHA保留。
模型选择与拒绝校准现在是两个独立步骤：12场景训练、4场景验证选择模型、
模型封存后4场景只校准拒绝、4场景做开发留出；全部变体同组。

- [修改报告](../../experiments/semantic_multiscale_supervision2/REPORT.md)
- [真人评审包1](../../experiments/semantic_multiscale_supervision2/private_review/reviewer1.zip)
- [真人评审包2](../../experiments/semantic_multiscale_supervision2/private_review/reviewer2.zip)
- [填写与回收说明](../../experiments/semantic_multiscale_supervision2/HUMAN_REVIEW.md)

每位真人192条全文事实/事件清单、96组配对、1320个候选，共1608行。
背景、重复观测与unknown分别标注，不用模型代填。两人独立填写后运行回收，
分歧第三人裁决。当前有效真人提交0；新事实模板、核心匹配器及R-context
原图特征尚未就绪，所以尚未重训或获得新效果成绩。

没有将旧结构簇的A/B/C/D改名为新事实，也没有用模型完成答案充当真人标签。
旧attention22.97%、gate28.93%、完整恢复0/12保持历史身份。
4个开发留出场景已被前期分析，不作为新的独立确认。P2/P3/ECC仍未执行。

[交付核验与当前SHA](VALIDATION.json)记录关联8份文档、忽略规则、新代码/
材料和50份历史文件保护；原根文档及.gitignore见before快照。
