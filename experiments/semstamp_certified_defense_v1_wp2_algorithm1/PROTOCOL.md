# SemStamp Certified Defense WP2 CPU Correctness Protocol

版本：v1.0  
日期：2026-10-08  
阶段：WP2 Algorithm 1  
状态：冻结并获准执行

## 1. 目标

本阶段只验证 `ALGORITHM_CONTRACT.md` 中 variable-`N` pairwise exact
certificate 的算法正确性。交付物必须证明：

1. dynamic program 与独立 combinations oracle 在小实例上完全一致；
2. 固定最终 edge count 为原始 edge count 时，严格退化到既有
   `exact_sparse_pairwise_certificate`；
3. 跨 edge count 的 argmin、tie 和 strict threshold decision 不读取浮点
   tolerance；
4. threat-set 计数覆盖 identity、insertion、deletion、relocation 和 mixed
   operation，且不按操作序列重复计数；
5. 两次完整 replay 的语义结果逐字节一致。

本阶段不是 detector-health、真实文本、资源扩展性或防御有效性实验。

## 2. 授权边界

允许：

- 本地 CPU；
- 合成整数 lattice；
- 合成 span-legality 和 binary pair-hit callback；
- Python 标准库；
- 读取既有 fixed-count CPU 实现用于 reduction test。

禁止：

- 加载 SemStamp、SentenceTransformer、MPNet、SBERT 或其他模型；
- 使用 GPU、远端任务、付费 API 或网络下载；
- 读取 sealed calibration、test 或 positive cohort；
- 生成、释义或修改自然语言样本；
- 用 fixed-`N`、beam、sampled minimum 或 lower bound 替代 variable-`N`
  主实现。

机器结果必须记录 `model_loads=0`、`gpu_calls=0`、
`remote_calls=0`、`sealed_examples_read=0`。

## 3. 冻结实现对象

实现文件：

```text
scripts/semstamp_certified_defense_v1_variable_n.py
```

必须包含：

- `ExactScore(hits, edge_count)`；
- 不使用浮点的 `compare_exact_scores`；
- `VariableNPairwiseProblem`；
- variable-`N` exact DP；
- 独立 combinations oracle；
- 单独的 fixed-count reduction solver；
- canonical witness 和 threat-set histogram；
- strict threshold decision；
- fail-closed callback validation。

主 solver 的 edge-count 范围只能由：

$$
\max(1,m_0-b)\le m\le\min(L-1,m_0+b)
$$

导出。主 API 不提供缩小该范围的参数。

## 4. Score-blind topology

每次求解分为两个阶段：

1. 只调用 `span_allowed`，冻结全部可达 state、transition、terminal 和
   threat-set counts；
2. topology 完成后才允许调用 `pair_hit` 并执行最短路递推。

结果中必须报告：

```text
score_access_count_during_construction = 0
```

`pair_hit` 缺失、异常或返回非二值对象时必须 fail closed，不能返回近似结果。

## 5. Exact 与 canonical 口径

令：

$$
D(H,m)=\frac{4H-m}{\sqrt{3m}}.
$$

跨 $m$ 比较只使用整数符号和交叉乘积。浮点 score 只用于报告。

canonical witness 全序为：

1. exact detector score；
2. `max(insertions, deletions)`；
3. insertions；
4. deletions；
5. edge count；
6. boundary tuple 字典序。

threshold 使用另一个 `ExactScore` 表示。判定严格为
`certificate_score > threshold`，exact tie 必须返回 `NOT_CERTIFIED`。

## 6. Correctness audit

固定参数：

| 项目 | 数值 |
|---|---:|
| systematic DP/oracle cases | `5,000` |
| random DP/oracle cases | `2,000` |
| fixed-N reduction cases | `1,000` |
| random seed | `20261008` |
| maximum synthetic atom count | `10` |
| oracle combination limit per solve | `1,000,000` |

每个 DP/oracle 实例必须逐项一致：

- `ExactScore(H,m)`；
- 报告 float score；
- strict decision；
- canonical witness；
- threat-set size；
- `(insertions,deletions)` histogram；
- edge-count histogram；
- operation-cost histogram。

fixed-N reduction 必须与既有 `exact_sparse_pairwise_certificate` 一致：

- minimum hit count；
- witness；
- threat-set size；
- exact move histogram；
- strict decision。

## 7. 专项门

审计器还必须覆盖：

- radius `0` 等于 direct clean score；
- radius `0..3` certificate 单调不升；
- insertion、deletion、relocation 和 mixed members；
- 原始 two-unit 输入；
- illegal span filtering；
- cross-`m` exact tie；
- strict threshold tie；
- all-zero 和 tied-hit canonical witness；
- callback 异常和 non-binary hit；
- 非 bool legality 返回值；
- 两次 solver replay 确定性；
- witness 的 membership、legality、hit count 和 exact score 独立复算。

## 8. 硬失败条件

任一条件触发 `Algorithm Stop`：

- 少于冻结实例数；
- 任一 DP/oracle 或 fixed-N reduction 不一致；
- exact argmin 或 decision 使用 float tolerance；
- radius `0`、monotonicity、专项门或 replay 失败；
- topology 构造期间读取 pair hit；
- 测试进程异常、超时、OOM 或只产生 partial output；
- 违反第 2 节零模型边界。

失败后不得把部分通过结果表述为 exact verifier 已完成。

## 9. 交付与裁决

冻结产物：

```text
experiments/semstamp_certified_defense_v1_wp2_algorithm1/
├── PROTOCOL.md
├── RESULT.json
├── CONCLUSION.md
└── SHA256SUMS
```

只有全部硬门通过时，`CONCLUSION.md` 才能裁决：

> WP2 Algorithm Go for WP3 design.

该裁决不自动启动 WP3，不授权模型、GPU、真实 cohort 或防御生成实验。
