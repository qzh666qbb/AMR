# 全量辅助归因材料

本轮新增 171 条，合并首批 21 条，全部 192 条助手核对已完成。正式独立真人确认仍为 0/192。

- [汇总报告](REPORT.md)
- [全部 192 条逐条证据](private_assistant_attribution/REPORT.md)
- [全部 192 条 CSV](private_assistant_attribution/CASES.csv)
- [全部 192 条 JSON](private_assistant_attribution/CASES.json)
- [本轮新增 171 条 JSON](private_assistant_attribution/NEW_171_CASES.json)
- [归因层疑问及冻结排除的核对队列](private_assistant_attribution/REVIEW_PRIORITY.json)
- [验证结果](VALIDATION.json)
- [真实重放结果](REPLAY_RESULT.json)

私有目录含真实文本和图，仅供本地审阅；公开报告和校验信息不含这些内容。

从项目目录复现全部 SHA、三元组增删、PENMAN/AMR roundtrip 和冻结读图器重读：

```bash
python3 report_assets/semantic_fact_assistant_attribution_all192_20261026/replay_counterfactuals.py \
  --dependency-path /tmp/amr_fact_readout_deps
```

依赖为 `penman==1.3.1`；若已安装，可省略临时依赖路径。脚本只核验保存的助手证据，不能证明其语义解释正确，也不能把重读成功当作独立评审成功。

两名真人的正式评审继续使用[已启动的正式入口](../semantic_fact_formal_review_start_20261026/START.md)。本批不会写入真人答案包，也不设置真人或独立性声明。
