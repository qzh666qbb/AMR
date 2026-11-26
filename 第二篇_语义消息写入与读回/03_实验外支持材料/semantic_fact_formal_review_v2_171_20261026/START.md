# v2 正式独立评审入口

入口已实测启动：<http://127.0.0.1:60499/>。
两位独立真人的空白包和回收说明见 [报告](REPORT.md)。现有正式确认 0/171；
页面先只看原图，全部锁定后才能载入文字。已接触助手答案者不能承担这套盲评。

[评审包 1](private_review/reviewer1.zip) · [评审包 2](private_review/reviewer2.zip)。
每人仍需完整 192 条 × 3 阶段，回收报告单独汇总本批 171。
完成包解压后使用报告中的 v2 回收命令，不能混用 v1 回收器。

```bash
PYTHONPATH=/tmp/amr_fact_readout_deps python3 report_assets/semantic_fact_formal_review_v2_171_20261026/serve_review.py --port 60499
```
