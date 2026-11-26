# WP2-v15 Follow-up B0 SemStamp Detector Health Draft

日期：2026-09-28

状态：**设计草案，不是冻结协议；H0 Go 前禁止执行、禁止加载 detector。**

## 1. 目的

B0 只回答一个问题：在 identity 隔离的 1,000 calibration null、1,000
independent-test null 和 1,000 v15 SemStamp positive 上，固定官方 detector
是否同时保持可接受的 FPR 和 TPR。

B0 不运行重分句搜索、provider 或 exact certificate，也不直接授权鲁棒性
结论。v15 的 causal-prefix 门只证明生成变更可归因，不替代 detector 健康证据。

## 2. 前置门与终态绑定

只有以下条件全部满足后，才可把本草案改写为独立冻结协议：

1. v15 G1 以 `target_eligible_reached` 产生恰好 1,000 条 positive；
2. 372/372 causal-prefix row 已检查，`unexplained_divergence=0`；
3. v15 H0 identity freeze 为 Go；
4. v15 protocol、G1 contract、generation runner、bounded sampler、H0
   runner、G1 result、positive manifest、sealed checkpoint 和 H0 result
   的 SHA256、字节数与路径全部写入 B0 合同；
5. v12 的 calibration/test null manifest 及两个 remote sealed 输入的
   SHA256、字节数与路径写入 B0 合同；
6. B0 runner、测试、环境、模型和官方源码 SHA 在第一次 detector load 前
   冻结；
7. 本草案中的模型、统计量、阈值和 Go/Stop 门不得根据任何新 score 修改。

G1 或 H0 Stop 时不得通过换样本、删异常点、改 split、改模型或复用 v13/v14
positive 继续 B0。

## 3. 固定 cohort

| cohort | 数量 | 来源 | 用途 |
|---|---:|---|---|
| `calibration_null` | 1,000 | v12 固定 C4 source | 只确定阈值 |
| `independent_test_null` | 1,000 | v12 固定 C4 source | 只评估 FPR |
| `positive` | 1,000 | v15 G1 eligible output | 只评估 TPR |

null 原文只从远端
`certified_resegmentation_wp2_v12_fresh_assets1/sealed/source_rows.jsonl`
按公开 identity 映射。positive 原文只从 v15 终态 sealed checkpoint 按
`POSITIVE_IDENTITIES.jsonl` 映射。不得复制 sealed 原文到本地或公开结果。

三个 cohort 的顺序分别保持公开 manifest 中的 `cohort_index` 或
`positive_index`。不得按长度、主题、fallback、prefix classification、
生成耗时或 score 重排。

## 4. 固定 detector

| 项 | 固定值 |
|---|---|
| SemStamp revision | `97db73d11fd80f376a02b0a604d500627622f7e6` |
| C4 SBERT revision | `a77dce8530e100ac1101981e4be390546c1cb282` |
| SBERT weight SHA256 | `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee` |
| NLTK | `3.8.1` |
| `lsh_dim` | `3` |
| `lambda` | `0.25` |
| random projection seed | `1234` |
| relation SHA256 | `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1` |
| arithmetic | FP32 |
| device | `cuda:0` |
| embedding batch size | `64` |

每篇文本按 NLTK 原始句界得到 `u>=2` 个单位。每个单位必须保持 G1 记录的
512-token 原生合法性。模型把单位映射到 region `r in {0,...,7}`；对
`m=u-1` 条相邻边，命中数为 `G`，分数固定为：

$$
D=\frac{G-0.25m}{\sqrt{m\cdot0.25\cdot0.75}}.
$$

每篇必须同时计算：

1. 官方 `detect_lsh` score；
2. 从冻结 relation table 和 region 序列直接重算的 score。

两者误差必须精确为 `0`。每行公开证据只包含 identity、cohort、unit/edge/
hit count、region/hit SHA 和 score，不含原文。

## 5. 执行顺序与重放

### B0-P0 只读预检

- 校验 H0 Go、全部终态 artifact SHA、代码/模型 SHA 和 sealed 文件权限；
- 逐 identity 映射 3,000 条原文，复算 raw SHA 与 unit/token 统计；
- 验证三个 cohort 数量、顺序、唯一性和零交集；
- 验证 v15 positive 顺序与 H0/G1 一致，不按 causal-prefix 类别分层；
- detector import、model load、score、resegmentation 和 certificate 调用均
  为 0。

### B0-P1 detector health

1. runner 在单次冻结执行中完成两次全量 replay；
2. 每次按 calibration null、test null、positive 的固定顺序处理；
3. 每篇完成后原子写入 remote sealed checkpoint，heartbeat 只公开进度；
4. 两次 replay 的 region、hit、score 和公开行必须逐行一致；
5. 两次 replay 完成前不生成最终统计摘要；
6. 基础设施中断只允许从同一输入、代码和 checkpoint 恢复。

不得因首轮分数修改 batch size、模型、阈值、cohort 或第二次 replay。

## 6. 统计合同

目标 FPR 固定为 `alpha=0.05`。对升序排列的 1,000 个 calibration score：

$$
r=\left\lceil(1001(1-0.05)\right\rceil=951,\qquad
\tau=D_{(951)}.
$$

所有检测严格使用 `D>tau`。Go 必须同时满足：

1. 1,000 个 independent-test null 的单侧 95% Clopper-Pearson FPR upper
   `<=0.08`，等价于最多 65 个 exceedance；
2. 1,000 个 positive 的 raw TPR `>=0.80`；
3. positive 的单侧 95% Clopper-Pearson lower `>0.75`；
4. 两次 replay 完全一致，官方/direct score 最大误差为 `0`；
5. 无样本排除、补样、non-finite score 或 identity/结构漂移。

这里使用 **CP95**，继承 v12 冻结 B0 口径。v10 最终 B1 的 `k=1` FPR
曾使用 97.5% 上界，那是 certificate 多重门，不能回写本阶段。

AUROC、score 分布、阈值 ties、causal-prefix 类别和预注册 unit-count decile
可以作为诊断项报告，但不得参与 Go/Stop，也不得用于修改阈值。

## 7. 结果与门禁

B0 结果至少包含：

- 全部冻结输入、终态 artifact、runner、环境、官方源码与模型 SHA；
- 两次 replay 的行级公开结果 SHA；
- 阈值、ties、三组 score SHA 与分布；
- test FPR/CP95 upper、positive TPR/CP95 lower；
- 官方/direct 等价性、峰值 VRAM 和调用 attestation；
- remote sealed checkpoint 的 SHA、字节数和路径。

任一门失败即 `b0_stop_without_certificate`。B0 Go 只允许另立 B1 exact
certificate 协议；不得由 B0 runner 自动启动 B1。

## 8. H0 Go 后的落地顺序

1. 把终态 G1/positive/sealed/H0 SHA 填入独立 B0 协议并冻结；
2. 实现只读 P0 preflight 与正式 P1 runner；
3. 用合成 fixture、历史 v10/v11 row 做 score/统计回归测试；
4. 远端执行 P0，两次 replay 均一致后封存 readiness；
5. Supervisor 启动 P1，完成后先裁决 B0，再决定是否设计 B1。
