# SWAN 系统审计：公开数值聚合复现包

实验线关闭：`confirmation_permanent_halt`；候选选择不表示独立确认成功。

本包可重算开发保守5%阈值、各条件判定、计数、完整分母、弃权和区间。若RESULTS.json存在，亦重算最后确认的校准、全部指标与冻结门。全局SHA清单覆盖全部交付文件，数值容差为1e-12。

在本目录执行：

```bash
python -m pip install -r requirements-replay.txt
python source/scripts/replay_swan_public_aggregates.py --package .
```

确认重算仅用临时的candidate_method包装数值输入，原始freeze SHA保留在原聚合中；该包装不是原始实验冻结文件，不声称重建了全部执行资产。重算不会读取原文、加载模型、生成文本或调用detector/API。

本包不含原始人类/生成文本、秘密模板、模型、凭证、本地配置、远程访问元数据或无再分发权限的第三方payload。因此它支持数值聚合复现，不能独立重跑生成、AMR解析及图匹配。保留代码依赖完整，未提供可启动新实验的控制器。

主结论见FINAL_REPORT.md及CLAIM_REGISTRY.md；历史开发结果不能充当通用人类文本FPR证明。SOURCE_VERSION.json固定人类参考来源版本。DEVELOPMENT_5PCT_RESULTS.json及DEVELOPMENT_DOCUMENT_SCORES.json是开发数值输入；REPORT.md/RESULTS.json仅在新确认完整结束时存在。
