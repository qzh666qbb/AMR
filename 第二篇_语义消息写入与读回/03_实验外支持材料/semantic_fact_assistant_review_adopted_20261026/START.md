# 当前项目评审入口

171/171 条助手评审已完成并采纳；全部为 192/192。
直接打开 [已完成结果页](review-status/review-status.html)，或访问当前本地入口：

http://127.0.0.1:60499/

入口已切换为完成结果，可切换 171／192 条、筛选剩余 5 条、下载去除私有文本的状态清单。
请看 [采纳结果与清单](REPORT.md)。真人空模板不是本批验收前置。

本地服务仅提供结果页、状态清单和汇总材料；私有事实、图与原文目录不通过该服务提供。
重启命令（在仓库根目录）：

```bash
python3 -B report_assets/semantic_fact_assistant_review_adopted_20261026/supporting_code/serve_status.py --port 60499
```
