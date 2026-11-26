# WP1 Baseline and Defense Comparison Contract

版本：v1.0  
日期：2026-10-08  
依赖：`NOVELTY_GO_NO_GO.md`、`THREAT_MODEL.md`、
`ALGORITHM_CONTRACT.md`

## 1. 目的

本合同回答两个不同问题：

1. exact certificate 是否能正确评价原始 SemStamp；
2. 使用 exact certificate 选择生成候选，是否比已有 best-of-N 思路带来新的
   paired certified-TPR 提升。

只有第 2 个问题通过，项目才能称为 defense。只实现 verifier、canonical
segmentation、multi-segmentation ensemble 或普通 margin best-of-N，均不能
称为新防御。

## 2. 冻结的候选池

对每个 prompt $p$，先生成有序 full-document candidate pool：

$$
\mathcal G_M(p)=(x_1,\ldots,x_M).
$$

冻结：

- 同一语言模型、SemStamp revision、key 和生成参数；
- 同一 prompt；
- 同一 candidate 数 $M$；
- candidate seed 公式和顺序；
- 同一 timeout、重试和失败规则；
- 每个候选的 raw UTF-8 SHA256；
- candidate 生成结束后再运行文档级 reranking。

每个 $x_j$ 必须是一次完整、独立、官方 SemStamp generation 的终态文本。
不得把同一次 sequential generation 中尚未提交的 sentence proposal 当成独立
full-document candidate。

所有数值比较 arm 使用同一冻结 candidate pool，避免语言模型采样差异混入
选择目标差异。

## 3. 独立质量门

质量门记为：

$$
Q(x,p)\in\{\text{pass},\text{fail}\}.
$$

它必须：

- 在查看 clean score、region、hit、$C_1$ 或 threshold 前冻结；
- 不调用 watermark detector；
- 对所有 reranking arm 完全相同；
- 保存 pass/fail 原因；
- 在 development、pilot、confirmatory 使用冻结版本；
- 不因某 arm 无候选而放宽。

定义：

$$
\mathcal G_M^Q(p)
=
\{x_j:Q(x_j,p)=\text{pass}\}.
$$

若集合为空，所有 quality-constrained arm 记为
`NO_QUALITY_QUALIFIED_CANDIDATE`。该 prompt 保留在分母中。

## 4. 必须比较的 arm

### A0：Original single-output SemStamp

$$
x_{\rm A0}=x_1.
$$

这是原系统参考，不使用 $x_2,\ldots,x_M$，也不使用外部质量门做选择。它用于
报告原始 clean/certified behavior，但不是唯一的预算匹配主对照。

### A1：Budget-matched first-qualified

$$
x_{\rm A1}
=
\text{candidate pool 中第一个通过 }Q\text{ 的候选}.
$$

A1 逻辑预算同样为 $M$，但不读取任何 watermark score。它是 robust
reranking 的主要 paired baseline。

### A2：Clean-score reranking

$$
x_{\rm A2}
=
\arg\max_{x\in\mathcal G_M^Q(p)}D(x,B_0).
$$

A2 使用原始 deterministic segmentation 的 clean SemStamp score。它检验提升
是否只是“多生成几个，再取 clean score 最大者”。

### A3：SwordStamp-style margin/best-of-N

A3 必须使用冻结 SwordStamp author artifact 中与原始 context-dependent
SemStamp 对应的 region-depth/margin 选择规则，或一个在独立 equivalence
测试中被证明逐候选、逐 tie 等价的实现：

$$
x_{\rm A3}
=
\arg\max_{x\in\mathcal G_M^Q(p)}S_{\rm margin}(x).
$$

禁止把 clean z-score、$C_1$ 或自创 heuristic 重命名为 SwordStamp baseline。
若代码、许可、模型接口或配置无法合法复现：

- 保留 feature/claim 对齐表；
- A3 数值标为 `NOT_REPRODUCED`；
- C4 新防御主张保持 unresolved，不得宣称优于 SwordStamp。

### A4：Exact-certificate-guided reranking

对 $\mathcal G_M^Q(p)$ 中**每一个**候选完整计算 exact $C_1$：

$$
x_{\rm A4}
=
\arg\max_{x\in\mathcal G_M^Q(p)}C_1(x).
$$

这才是本项目允许主张的 certificate-guided encoding。选择前必须已经冻结：

- threat model 和 exact implementation；
- radius `1`；
- candidate pool；
- quality gate；
- tie rule；
- calibration null 与 $\tau_1$。

若任一 quality-qualified candidate 的 exact 计算不是完整终态，整个 prompt 的
A4 记为 `INVALID_OR_INCOMPLETE`。不得忽略难算候选后在剩余子集选最大值。

### A5：Approximate-certificate reranking

开发阶段可定义：

$$
x_{\rm A5}
=
\arg\max_{x\in\mathcal G_M^Q(p)}\widehat C_1(x).
$$

A5 是资源/方法消融，不是 A4 的替代。它必须报告：

- $\widehat C_1$ 与 exact $C_1$ 的 rank correlation；
- 选择一致率；
- selected-candidate exact gap；
- certified TPR。

若最终只能运行 A5，项目最多声称 approximate certificate-aware heuristic，
不能使用 WP0 保留的 `exact-certificate-guided encoding` 贡献。

## 5. Tie semantics

所有 arm 的 argmax tie 统一按：

1. primary selection score 较大；
2. quality gate 的冻结 secondary tuple 较优；
3. candidate pool index 较小；
4. raw UTF-8 SHA256 字典序较小。

quality secondary tuple 必须在 detector score 之前冻结。若未预注册，直接跳到
pool index，不能事后增加文本指标打破 tie。

A4 的 $C_1$ 相等使用 `ALGORITHM_CONTRACT.md` 的 exact symbolic comparator，
不是 float tolerance。

## 6. Evaluation statistic

每个被选文本统一报告：

- clean $D(B_0)$；
- exact $C_0,C_1,C_2,C_3$；
- radius-specific margin $C_b-\tau_b$；
- clean detection；
- exact certified detection；
- threat-set size、witness type、coverage 和资源。

主端点：

$$
\Delta_{\rm cert}^{\rm A4-A1}
=
\Pr[C_1(x_{\rm A4})>\tau_1]
-
\Pr[C_1(x_{\rm A1})>\tau_1].
$$

创新性关键次比较：

$$
\Delta_{\rm cert}^{\rm A4-A3}.
$$

若 A3 未合法复现，后者不能用数值替代，防御创新性结论保持有条件。

所有 arm 使用同一个 $\tau_1$。禁止按 arm 分别校准阈值。

## 7. 防御 Go 门

A4 形成“有效防御”必须同时满足 `PLAN.md` 主门，并额外满足：

1. A4 对 A1 的 paired certified-rate 提升达到预注册门；
2. A4 对 A2 有正的 paired certified-rate 增量；
3. A4 对 A3 的差异可报告，或明确降级为未完成的 comparison；
4. A4 的提升不是由更多 candidate、不同 quality gate 或失败样本删除造成；
5. exact selection score 与 exact evaluation score 完全同构；
6. clean TPR、FPR、质量和 coverage 门全部通过。

若 A2 与 A4 等效，说明 exact worst-case objective 没提供额外价值。若 A3 与
A4 等效，不能把普通 margin best-of-N 重写为本项目创新。

## 8. 与最近邻的操作性差异

| 方法 | 选择/恢复目标 | 完整 finite lattice minimum | variable-N | 同 statistic null calibration | 主输出 |
|---|---|---:|---:|---:|---|
| Original SemStamp | first accepted | 否 | 否 | 否 | clean z-score |
| Clean-score best-of-N | clean $D(B_0)$ | 否 | 否 | 否 | clean margin |
| SwordStamp | region depth、fixed valid set、semspans | 否 | empirical | 否 | attacked ASR/TPR |
| AliMark | restructuring + bit alignment | 否 | finite reconstruction candidates | 否 | empirical TPR |
| A4 | exact $C_1$ | 是 | 是 | 是 | certified TPR |

本表只说明方法对象不同，不授权“first”主张。

## 9. 数据隔离

### Development

允许选择：

- candidate budget $M$；
- quality gate；
- A5 surrogate；
- exact implementation 的工程参数。

### Pilot

只做冻结配置的 Go/No-Go。失败后不得在同一 60 prompts 上调参重跑。

### Confirmatory

禁止用于：

- 选择 $M$、quality gate、surrogate 或 tie；
- 修改 threat set、radius 或 threshold；
- 选择更有利的 baseline；
- 删除 generation/certificate 失败。

同一 prompt 的全部 arm 显式配对。development、pilot、confirmatory prompt
identity 必须零交集。

## 10. 预算公平

每个 prompt、每个逻辑 arm 的可用信息为：

| arm | full-document candidate budget | detector score access |
|---|---:|---|
| A0 | 1 | none for selection |
| A1 | $M$ | none |
| A2 | $M$ | clean $D(B_0)$ |
| A3 | $M$ | frozen SwordStamp margin |
| A4 | $M$ | exact $C_1$ |
| A5 | $M$ | approximate $\widehat C_1$ |

候选池可以物理共享以降低生成成本，但报告必须披露逻辑预算和实际总调用数。
A4 的 exact scoring 成本必须完整计入，不得只报告生成成本。

## 11. 失败计入分母

对每个 prompt 保存：

```text
generation_terminal
candidate_count
quality_pass_count
selection_terminal_by_arm
certificate_terminal_by_arm
selected_candidate_index_by_arm
```

规则：

- generation 少于冻结 $M$：全部 budget-matched arm 失败；
- 无质量合格候选：A1--A5 失败；
- A4 任一合格候选 certificate 不完整：A4 失败；
- selected output final evaluation 不完整：对应 arm 失败；
- 失败 prompt 保留在 intention-to-treat 分母并按未 certified 计；
- 同时单独报告 complete-case 结果，但它不是主端点。

不得补 prompt、补 candidate 或延长单个 arm 的预算。

## 12. 禁止的包装

- 不把 A2 称为 certificate-guided；
- 不把 A3 称为本项目新方法；
- 不把 A5 的 sampled/beam minimum 称为 exact；
- 不把 verifier 本身称为 defense；
- 不把 A4 在 development 上的提升称为 confirmatory；
- 不把同一 candidate pool 的事后最优上界称为可部署 encoder；
- 不因 A3 复现失败就声称 A4 优于 SwordStamp；
- 不用 SemStamp 结果补 SWAN 结论。

