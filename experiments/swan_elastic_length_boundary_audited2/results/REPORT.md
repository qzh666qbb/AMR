# SWAN 短文本校准与标点压力验证

状态：完成。原检测器与旧 calibration 保持冻结；新增制品只扩充短文本 Null。

| 指标 | 原 calibration | 扩充后 calibration |
|---|---:|---:|
| 短文本独立 FPR | 168/1000 (16.80%) | 10/1000 (1.00%) |
| 既有 baseline 检出 | 28/30 (93.33%) | 26/30 (86.67%) |
| 既有句界改写检出 | 27/30 (90.00%) | 17/30 (56.67%) |
| 既有改写条件存活 | 27/28 (96.43%) | 17/26 (65.38%) |
| 5 种标点变体全部存活 | 1/28 (3.57%) | 0/26 (0.00%) |
| Null 任一标点变体误报 | 179/1000 (17.90%) | 11/1000 (1.10%) |

## legacy_calibration

| 变体 | 正例条件存活 | Null FPR | Null 单侧 95% 上界 |
|---|---:|---:|---:|
| semicolon_all | 28/28 (100.00%) | 171/1000 (17.10%) | 19.18% |
| semicolon_pairs | 28/28 (100.00%) | 172/1000 (17.20%) | 19.28% |
| comma_all | 4/28 (14.29%) | 55/1000 (5.50%) | 6.84% |
| newline_all | 1/28 (3.57%) | 63/1000 (6.30%) | 7.71% |
| space_all | 1/28 (3.57%) | 63/1000 (6.30%) | 7.71% |

干净短文本 FPR 单侧 95% 上界：18.87%。
严格 1% 支撑：False；预声明工程 Go：False。

## calibration

| 变体 | 正例条件存活 | Null FPR | Null 单侧 95% 上界 |
|---|---:|---:|---:|
| semicolon_all | 25/26 (96.15%) | 11/1000 (1.10%) | 1.81% |
| semicolon_pairs | 25/26 (96.15%) | 9/1000 (0.90%) | 1.57% |
| comma_all | 0/26 (0.00%) | 1/1000 (0.10%) | 0.47% |
| newline_all | 0/26 (0.00%) | 1/1000 (0.10%) | 0.47% |
| space_all | 0/26 (0.00%) | 1/1000 (0.10%) | 0.47% |

干净短文本 FPR 单侧 95% 上界：1.69%。
严格 1% 支撑：False；预声明工程 Go：False。

## 证据边界

30 篇正例是已观察的开发资产，部分注入有 fallback，不能当作新的质量合格 cohort。
标点变体保持词汇与词序；问句/感叹句合并可能改变语气，没有独立语义质量评审，这里报告压力测试检出率，不报告 Valid ASR。
同一文档的五个变体相关，任一变体指标按独立来源文档计数。
自然人类 Null 与短句模板注入文本仍有生成方式、句长和语体差异。
本轮没有证明通用鲁棒性、正常长度推广或认证边界。

## PENMAN 审计

| 队列 | Span | graph-valid | round-trip-valid | warning Span |
|---|---:|---:|---:|---:|
| calibration | 6339 | 6339 | 6339 | 16 |
| independent_test | 6373 | 6373 | 6373 | 25 |
| stress | 24430 | 24430 | 24430 | 82 |

## amrlib上游图恢复

逐Span绑定22163个唯一解析；1647个Span有诊断，24个选中beam有ERROR。
诊断可定位不代表恢复语义正确；选中beam有ERROR时工程门不通过。
联合审计/统计工程Go：False。

## SHA256

- INPUT_MANIFEST.json: `3e4ba2599fa50d99db0eaadd9eb3b57b942c31119609918d99a8e46159a0f07b`
- RUNTIME_MANIFEST.json: `8a026b9fd84ce62b6dc1f1856e29dcd97a5a55c3c2c68be3f3e8d11306e97092`
- results/CALIBRATION.json: `942b5d8b0ea85bf68d942354fb36700e2ce8046037b9ee27284f6986f4103cf6`
- results/calibration_rows.jsonl: `a9b87bbc868256265762f169c870511f2d0308c26365a8e290063ba4b1a55f8d`
- results/independent_test_rows.jsonl: `57ad0bb7a416987b56324c52254ca2982719f6ca71762d767ee1206517f6b149`
- results/stress_rows.jsonl: `321de1cf303b77e3985cbdbcdf9ad7267d51408b3fbeb0b7f682c9b94f9a03be`
- results/parser_recovery_rows.jsonl: `b9187f702f599ca73a4b0e42882d3bb42d743e9dffdd3dea0803396b8702ec52`
