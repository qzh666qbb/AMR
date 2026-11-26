# 图事实正式评审入口

入口已启动：<http://127.0.0.1:8768/>。
离线入口：[index.html](index.html)。原图阶段可直接离线填写；在线解析修订图需本机服务。

每位评审使用自己的浏览器和不同的匿名代码。页面初始为空白；
不含文字、目标符号、模型读出或辅助归因答案。

1. 填写全部192条原图答案，逐项选择三元组证据；无法确定时选unknown并写原因。
2. 锁定原图阶段后，载入自己评审包中的 `text_task.json`，完成192条文字答案。
3. 锁定文字阶段后，依据文字独立修订192个图。选修订图三元组证据，并注明修订依据。
4. 完成全部阶段后，由本人确认真实声明，导出ZIP。中途可“保存草稿文件”及“恢复草稿”。

评审包：
[reviewer1.zip](../../experiments/semantic_fact_layers_v4_readout1/private_review/reviewer1.zip)、
[reviewer2.zip](../../experiments/semantic_fact_layers_v4_readout1/private_review/reviewer2.zip)。
包内说明：[INSTRUCTIONS.md](../../experiments/semantic_fact_layers_v4_readout1/private_review/reviewer1/INSTRUCTIONS.md)。
每个包共有三个阶段，每人576条答案。

若已经接触辅助归因、目标或模型答案，则可以继续辅助讨论，但不能承担这套独立盲评。
正式确认需两位独立真人；有分歧的案例由第三位独立真人裁决。

服务仅提供本机页面和规范化三元组，不自动预测事实。关闭后可在项目根目录重启：

```bash
python3 report_assets/semantic_fact_formal_review_start_20261026/serve_review.py \
  --port 8768 --dependency-path /tmp/amr_fact_readout_deps
```

`penman==1.3.1`已经安装在当前依赖目录；安装于Python环境时可省去dependency-path。

完成包解压后，用新的回收输出目录执行：

```bash
python3 scripts/collect_semantic_graph_fact_reviews.py \
  --experiment experiments/semantic_fact_layers_v4_readout1 \
  --reviewer1 /path/to/completed/review-human-01 \
  --reviewer2 /path/to/completed/review-human-02 \
  --out experiments/semantic_fact_layers_v4_readout1/private_review/human_collection2 \
  --dependency-path /tmp/amr_fact_readout_deps
```

原始v4输入、正式评审空包与冻结代码未修改。
