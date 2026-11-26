# v2 独立真人核验入口

本批为新96原句＋96复述；与v1分开。每人填写192条实际事实、96条原句—复述
配对和真实评审声明。两包各自打乱，不含目标符号，不互看，不用模型代填。
当前真人完成0。模型已完成的开发评审另放`private_review/model_review/`，
不应在完成独立判断前给真人阅读。

- [评审者1空白包](private_review/reviewer1.zip)
- [评审者2空白包](private_review/reviewer2.zip)

先填写facts，再填写pairs；状态严格要求叙述者直接确认完成/收到，或当前
确定计划＋尚未发生。预留、转述意向、过去计划、可能或普通将来时不足。
unknown保留未知，不根据公共角色与物品补事实；逐字字符证据、质量与notes
必填。每包内INSTRUCTIONS.md是具体schema说明。

完成后的真人目录可放回`private_review/reviewer1/`与`reviewer2/`；
不要改ID、原文或公共字段。原空白ZIP仍保留，提交内容另存备份并记录SHA。
已提供v2回收入口：

```bash
python3 scripts/collect_semantic_fact_carrier_reviews2.py verify
python3 scripts/collect_semantic_fact_carrier_reviews2.py collect
```

回收复用原隔离管理员key的程序，仅本批路径与版本改变。其版本封存在
COLLECTION_RELEASE_FREEZE.json，未修改生成协议、提示词或门限。
遇到分歧会输出不含管理员key/目标符号的第三位真人裁决包；unknown不得
自动转yes。事实封存后才与冻结目标对齐，按96全分母与24场景bootstrap评门。
当前未调用collect，尚未写入真人声明或结果。

正式载体门确认后，继续[事实—原图—独立修订图—符号对照](FACT_LAYER_PREPARATION.md)；
单符号稳定后再做全部256种四符号消息盲恢复。本批模型数值门不能替代此门。
