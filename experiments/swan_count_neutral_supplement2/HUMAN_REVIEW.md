# Pilot 双人盲评

这一步用于判断正常长度的水印生成文是否可读，以及 A/B 句界变换是否保持意义。两位评审必须是真人，独立完成，不能查看检测结果，也不能互相复制标签。

生成完成后材料位于 `private/human_review/`：

- `pilot_packet.json`：每个匿名 item 的两个随机顺序版本，不提供模板、生成分数、arm 身份或检测结果。
- `reviewer1.csv`、`reviewer2.csv`：分别交给两位评审，各自填写。

每个版本给语法、连贯性 1–5 分；语法 ≥4、连贯 ≥3 才通过。`version*_no_AMR_leak` 和 `meaning_preserved` 使用 `yes` / `no`。意义保持是判断两段文本描述的事实关系和逻辑是否相同，不要求逐字句式一致。`reviewer_id` 必须由评审填写一个非空、自选标识；`is_human` 必须填写 `yes`。`notes` 可选。

若只有部分文档生成成功，仍须保留 pilot 8 篇的完整工程分母。完成的材料可用于诊断；不足 6/8 工程成功时，真人评分不能把 pilot Stop 改为 Go。

填写后执行：

```bash
.venv-swan-positive/bin/python scripts/run_swan_supplement2.py finalize-review \
  --reviewer1 experiments/swan_count_neutral_supplement2/private/human_review/reviewer1.csv \
  --reviewer2 experiments/swan_count_neutral_supplement2/private/human_review/reviewer2.csv
```

工具只做表格完整性和规则核验，不填标签、不代理真人，也不自动启动 main。真人身份自声明是流程约束，不是工具能够证明的身份事实。
