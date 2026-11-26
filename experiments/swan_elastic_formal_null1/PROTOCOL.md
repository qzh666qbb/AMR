# SWAN Elastic 正式 1% Null 校准与独立 FPR 协议

日期：2026-10-13。状态：正式运行已完成，结果冻结。

## 1. 研究问题

在不读取水印目标序列的 Bank100 Lattice detector 上，用冻结的
calibration Null 拟合经验上尾 p 值，并仅在完全独立的 test Null 上报告
`alpha=0.01` 的实际 FPR。test 不参与阈值、分桶、结构权重或任何运行参数
调整。

## 2. 冻结输入

- 数据：`allenai/c4 realnewslike`，revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`。
- calibration allocation：4000 条，SHA256
  `4274031baa8f5591c854b2f5da51b0800c1fdd4bd12744fe0b794942ad8b95a9`。
- test allocation：4000 条，SHA256
  `a51500c15a48818406693b364e241132714544fd894852587734f06c2ca9a877`。
- 每组按 allocation ordinal 取前 1000 个合格窗口，不替换、不按 parser
  或 detector 结果筛选。
- 窗口是从原文开头到 hard boundary 的最短前缀，同时满足至少 100 个
  whitespace words 和 8 个 hard units；在达到条件前超过 220 词或 24
  units 即判不合格。

该规则得到 calibration 2760 个合格来源，第 1000 个的原 allocation
ordinal 为 1447；test 对应为 2764 和 1448。两组在 allocation ID、
locator、规范化 source SHA、原文字节 SHA、URL SHA 和窗口 SHA 上的交集
均为 0。

| 制品 | SHA256 |
|---|---|
| `INPUT_MANIFEST.json` | `59e430ed2b71235f78cbffde242d8e855710a404b84243e4268183d73fb986ce` |
| `inputs/calibration_windows.jsonl` | `9987263442459fa2803afc70b34c8e8e5b204433579445f4786ac6c901befa49` |
| `inputs/independent_test_windows.jsonl` | `ce607a1f52cad9d880c43f2a4f251991e3ad5ad931ac039465ed027799134959` |

## 3. 冻结运行合同

远端路径为 `/workspace/swan-elastic-reconstruct`，GPU 为 RTX 3090。
`RUNTIME_MANIFEST.json` 在第一次正式 parser 执行前写入，SHA256 为
`d36b0029f5186c2293d9aa1c76249853d8f57ab40f9c8097f169fe1b11d66963`。
其中逐文件绑定 detector、scorer、parser audit、SQLite、calibrator 和
正式 runner 代码。

固定参数：

- `max_boundary_hops=3`，`max_span_words=80`；
- `score_center=0.65`，`green_threshold=0.75`；
- parser/model batch size 16，request batch size 128；
- document batch size 16；
- Bank100 SHA256
  `7e51393dacc5473ac9b3d96a12ba2a2591503432277ede174a125864e755a777`；
- detector、Bank 和 parser 三重指纹必须与 calibration artifact 完全一致。

## 4. PENMAN 审计门禁

SQLite schema v3 保存每个 AMR Span 的 audit version、PENMAN warning、
graph validity 和 encode/decode round-trip validity。旧 schema 行没有当前
audit version，必须重解析，不能静默命中。

每个候选 Span 必须同时满足：

1. PENMAN 可解码且 top、instance、triple 基本结构合法；
2. encode 后再次 decode，top 和 triple 多重集完全一致；
3. warning 按阶段、logger、级别和消息逐条持久化。

任一 Span 不合法或 round-trip 不一致，正式运行立即停止，不生成最终统计。
可恢复 warning 不静默丢弃，最终同时报告 document-level 和 span-level
warning rate 及消息计数。

## 5. 统计与执行顺序

经验 p 值固定为：

$$
p=\frac{1+\#\{S_i^{null}\ge S_{obs}\}}{n+1}.
$$

先完成 1000 条 calibration 并原子冻结 `CALIBRATION.json`；该制品明确记录
`independent_test_used_for_fitting=false`。只有此后才处理 1000 条 test。
拒绝规则为 `p <= 0.01`。

最终报告 test 的 false-positive count、observed FPR、双侧 95% 精确
Clopper-Pearson 区间和单侧 95% 精确上界。内部 beta quantile 实现已在
本地逐点与 SciPy 对照，误差低于 `2e-15`；远端不依赖 SciPy。

运行按篇追加 JSONL 并 `fsync`。基础设施中断只允许在相同输入、代码、
参数、指纹和 SQLite 缓存上恢复；不得补样或根据 test 结果改动系统。

## 6. 最终结果

正式运行在远端完成，最终状态为 `complete`。calibration 与
independent test 均完成 1000/1000 条，且 independent test 未参与任何拟合
或参数调整。

独立 FPR：

- false positives：6/1000；
- observed FPR：0.006；
- 双侧 95% 精确 Clopper-Pearson CI：[0.002205, 0.013013]；
- 单侧 95% 精确上界：0.011808。

PENMAN 审计：

- calibration：105/1000 篇文档有 warning，162/37232 个 Span 有 warning；
- independent test：114/1000 篇文档有 warning，201/37276 个 Span 有
  warning；
- 两组 graph-valid 与 round-trip valid 均为 100%，没有触发 fail-closed。

最终制品：

| 制品 | SHA256 |
|---|---|
| `results/CALIBRATION.json` | `a739d390819e65b22fd153ad363490076f08a4e1181fe40b348e9ed8665f7c7d` |
| `results/calibration_rows.jsonl` | `1e952a3d497540322729a7291b2e8dbd571c2b6bbd1e733c13f5f236dd27da02` |
| `results/independent_test_rows.jsonl` | `aa8c773d84f203a48126f03496d08799dbc600645203e0570ecab9d8e6ef1d19` |
| `results/RESULT.json` | `341344a27cf49ea493c9b7087f2710655db601d4a742316ae767603db507b60b` |
| `results/REPORT.md` | `3c9d69be154643566c59a82c56bd1a54831b5e90c0dce321e2db16a7beb3df00` |
