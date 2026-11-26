# WP0 创新性与研究身份审计

日期：2026-10-08  
检索截止：2026-10-08  
对应协议：`WP0_PROTOCOL.md`  
裁决：**Conditional Go**

## 1. 裁决摘要

原始候选主张不能原样进入实验。

已有工作已经覆盖：

- 文本水印的 provable/certified robustness；
- sentence split、merge 和 structural perturbation；
- SemStamp/k-SemStamp 上的重分句攻击；
- best-of-N 鲁棒候选选择；
- sub-sentence/semspan 检测；
- bit-sequence alignment；
- 使用 dynamic programming 处理文本水印分段或对齐。

因此，本项目不得声称：

- 首个 certified robust text watermark；
- 首个重分句防御；
- 首个 robust sentence-level watermark；
- 首个用 DP 处理文本水印分段；
- 首个 worst-case watermark robustness 研究。

在本次检索范围内，尚未发现直接工作同时完成：

1. 以 SemStamp 的 sentence-embedding pair detector 为对象；
2. 对一个预先声明、包含单位数变化的有限重分句集合求 exact worst-case
   detector statistic；
3. 在 worst-case null statistic 上重新校准低 FPR 阈值；
4. 报告真实系统的 certified TPR；
5. 使用该 exact certificate 作为生成时目标，并报告相对原 SemStamp 的
   paired certified-TPR 提升。

这个交集是当前唯一允许继续验证的主张。由于 AliMark 和 SwordStamp 已经
覆盖重分句防御、结构恢复、best-of-N 和 sub-sentence units，本项目必须把
创新点收窄到 **exact resegmentation certificate** 和
**certificate-guided encoding**，不能把普通 candidate reranking 本身写成
创新。

## 2. 冻结后的研究问题

### 2.1 认证问题

给定：

- 固定文本字节串 `x`；
- score-blind atomization `A(x)`；
- score-blind candidate boundary set `B(x)`；
- 预算 `k`；
- 允许 insertion、deletion 和 relocation 的有限分段集合
  `U_k(x; A, B)`；
- SemStamp-compatible detector statistic `D_K(x, u)`；

是否能精确计算：

$$
C_K(x)
=
\min_{u\in\mathcal U_k(x;A,B)}
D_K(x,u)
$$

并以独立 null calibration 得到阈值：

$$
\tau_k
=
\operatorname{Quantile}_{1-\alpha}
\left(
\left\{
C_K(x_i^{\mathrm{null}})
\right\}_{i=1}^{n_{\mathrm{cal}}}
\right)?
$$

当且仅当 `C_K(x) > tau_k` 时，文本对该声明集合 certified。

### 2.2 防御问题

给定一组质量合格候选 `G(p)`，是否能使用 exact certificate 选择：

$$
x^\star
=
\arg\max_{x\in\mathcal G(p)}
C_K(x)
$$

并在独立 test positive 上提高：

$$
\Delta_{\mathrm{cert}}
=
\operatorname{TPR}_{\mathrm{cert}}^{\mathrm{defended}}
-
\operatorname{TPR}_{\mathrm{cert}}^{\mathrm{baseline}},
$$

同时不破坏：

- target FPR；
- clean TPR；
- 预注册文本质量门；
- 预算公平性。

普通“取更多候选中检测分最高者”不是创新。允许研究的差异仅是：选择目标是
声明攻击集合上的 **exact minimum**，最终端点也是独立 test 上的
**certified TPR**。

## 3. 最近邻矩阵

| 工作 | 对象 | 威胁或问题 | 方法 | 形式保证 | 与本项目关系 |
|---|---|---|---|---|---|
| SemStamp, NAACL 2024 | sentence-level semantic watermark | paraphrase | LSH regions + rejection sampling | 无重分句 certificate | 主系统 |
| Provable Robust Watermarking, 2023 | Unigram token watermark | arbitrary token edits | fixed green list +理论界 | edit-distance robustness bound | certified/provable method neighbor |
| Provably Robust Multi-bit Watermarking, 2024/2025 | token multi-bit watermark | edits | pseudo-random segment assignment、ECC、DP | edit-tolerance theorem | 强 method neighbor；不同对象 |
| A Certified Robust Watermark, 2024 | neural token detector | embedding/permutation perturbation | randomized smoothing | certified radii | 已占“first certified robust watermark” |
| UWBench, 2025 | unbiased token watermark | token modifications | Lipschitz/effect-region analysis | edit-budget score bound | certified evaluation neighbor |
| DERMARK, 2025 | token multi-bit watermark | insertion/deletion/erasure | variable segment embedding + DP extraction | 理论与经验鲁棒性 | 已占“watermark segmentation DP” |
| RLCracker, 2025/2026 | 多种文本水印 | adaptive paraphrase | KL-ball robustness radius + RL attack | computable approximate radius | worst-case framing neighbor |
| AliMark, ICML 2026 | sentence-level watermark | split、merge、insertion、deletion、paraphrase | re-structurer + block edit alignment DP | 经验鲁棒性；有限重构候选 | **Strong neighbor** |
| SwordStamp, 2026 | SemStamp/k-SemStamp 等 EBW | rewording、reordering、resegmentation | best-of-N、fixed valid sets、semspans | 经验攻击评估 | **Strongest neighbor** |
| BREW, ICML 2026 | token multi-bit watermark | local edits、insertion/deletion-like changes | independent blocks + window shifting | FPR/FNR analysis | 同步与冗余 neighbor |
| Watermarking: Impossibility to Auditable Compliance, 2026 | text watermark policy/profile | ordinary/adaptive edits | robustness profile + conformal sets | finite-sample coverage | certificate 术语与报告边界 |

## 4. 直接证据

### 4.1 AliMark

URL：
<https://arxiv.org/html/2605.29434v1>

核验结果：

- 明确把 sentence split/merge 定义为 structural perturbation；
- detector 先生成 re-merge/re-split variants；
- 再通过 block edit distance 的 DP 与 secret bit sequence 对齐；
- 实际 re-structurer 为有限单步候选，原因是完整多步组合爆炸；
- 报告的是攻击后的经验 TPR，不是对声明全集的 sound certificate；
- 系统本身不是 SemStamp 的原 detector，而是新的 bit-sequence watermark。

结论：这是强邻近，不是 Direct。它禁止我们声称首次提出 split/merge defense
或首次用 DP 处理 sentence-level watermark。

### 4.2 SwordStamp

URL：
<https://arxiv.org/html/2608.27666v1>

核验结果：

- 在 SemStamp、k-SemStamp、PMark、SAMark 上研究 embedding displacement；
- EDA 明确包含 rewording、reordering 和 resegmentation；
- best-of-N 选择落在 valid region 更深处的候选；
- fixed valid sets 消除位置依赖；
- semspans 使用确定性 sub-sentence units 降低 split/merge 敏感性；
- 在 5% FPR 下报告攻击成功率和 fidelity；
- 仍是对所运行攻击的经验鲁棒性，不是声明完整集合上的 exact certificate。

结论：这是最强邻近。普通 robust reranking、固定 valid sets、sub-sentence
detector 都不能作为本项目新贡献。若最终只有经验 ASR 改进，本项目 No-Go。

### 4.3 A Certified Robust Watermark

URL：
<https://arxiv.org/html/2409.19708>

核验结果：

- 使用 neural generator 和 detector；
- 对 embedding space 加 Gaussian smoothing；
- 对 permutation space 加 Uniform perturbation；
- 输出 embedding/permutation certified radii；
- 研究对象和 perturbation geometry 与 SemStamp 重分句 lattice 不同。

结论：不是 Direct，但已经使“first certified robust watermark”主张无效。

### 4.4 Provable Robust Watermarking

URL：
<https://arxiv.org/html/2306.17439>

核验结果：

- 对 Unigram token watermark 给出 edit-distance 威胁模型；
- 分析 Type-I、Type-II、质量和 arbitrary-edit robustness；
- 保证来自固定 green list 下单次编辑对统计量的有界影响；
- 不处理句嵌入 pair score 或重分句 lattice。

结论：不是 Direct，但项目必须把“exact combinatorial certificate”与已有
edit-distance lower bound 明确区分。

### 4.5 UWBench

URL：
<https://arxiv.org/html/2509.24048>

核验结果：

- 对 token modification 给出 effect-region/Lipschitz 式 certified bound；
- 强调 FPR、detectability 与 robustness 的联合评价；
- 对象是 unbiased token watermarks，不是 SemStamp。

结论：method neighbor。项目不得把“同时报告 FPR 与 certificate”作为新意。

### 4.6 DERMARK

URL：
<https://arxiv.org/html/2502.05213>

核验结果：

- 在生成时动态决定 token segment；
- 在提取时通过 DP 最小化 segmentation loss 与 color loss；
- 面向 multi-bit extraction，不是在 attacker-defined sentence
  resegmentation 集合上最小化 detector score；
- 不输出 SemStamp certified TPR。

结论：method neighbor。项目的差异必须落在 adversarial minimum、soundness
和 null recalibration，而不是“使用 DP”。

### 4.7 RLCracker

URL：
<https://arxiv.org/html/2509.20924>

核验结果：

- 定义 adaptive robustness radius；
- 通过 KL divergence ball 构造可计算 certificate/近似；
- 使用 RL 寻找 worst-case paraphrase；
- 研究的是分布球和文本改写，不是同字节重分句全集。

结论：worst-case framing 已存在。本项目不能声称首次研究 worst-case watermark
robustness。

### 4.8 BREW

URL：
<https://openreview.net/forum?id=Ym1zKxtv8V>

核验结果：

- 2026 ICML regular；
- independent blocks、designated-codeword verification 和 window shifting；
- 报告低 FPR 下局部编辑鲁棒性；
- 是 token multi-bit scheme，不是 semantic resegmentation certificate。

结论：同步、冗余和低 FPR 防御已有强工作；只能作为对照思想。

### 4.9 最新边界工作

URL：
<https://arxiv.org/html/2610.06317v1>

核验结果：

- 2026-10-05 提出 description-length robustness profile；
- 使用 label-conditional conformal prediction 输出 supported、not supported、
  inconclusive；
- “certificate”主要是预部署审计与有限样本覆盖，不是重分句 exact
  worst-case certificate。

结论：不是 Direct，但论文必须避免把统计置信保证、合规 certificate 和
adversarial certificate 混称。

## 5. 允许保留的贡献

### C1：SemStamp-specific exact formulation

对 prefix-conditioned sentence-embedding pair score，形式化包含
variable-`N` 的有限 resegmentation lattice，并证明 DP 返回该集合上的
exact minimum。

要求：

- theorem 明确状态、转移、预算和终止；
- brute-force oracle 全覆盖小实例；
- adversarial exhaustive tests；
- tie、空集合和超时 fail-closed。

### C2：worst-case null calibration

在独立 null calibration 上对同一个 minimum statistic 校准阈值，并在独立
test null 上报告 one-sided Clopper--Pearson FPR 上界。

这不是新统计方法；贡献只在于将 calibration 与 exact resegmentation
statistic 正确组合。

### C3：真实 SemStamp certified TPR

在 detector-health 通过的真实 SemStamp positive 上报告：

- clean TPR；
- certified TPR；
- certificate coverage；
- timeout/abstain；
- 资源消耗。

若没有该端点，项目不能成为防御论文。

### C4：certificate-guided encoding

比较：

1. original first-accepted SemStamp；
2. clean-score reranking；
3. SwordStamp-style margin/best-of-N reranking；
4. exact-certificate-guided reranking。

只有第 4 项在 paired test 上提高 certified TPR，且质量、FPR、clean TPR 与
预算门全部通过，才允许称为新防御。

## 6. 明确禁止的主张

- 不称 first certified robust watermark；
- 不称 first provably robust watermark；
- 不称 first split/merge defense；
- 不称 first sentence-level alignment defense；
- 不称 first sub-sentence watermark；
- 不称 first DP watermark detector；
- 不称 all natural resegmentations；
- 不称 robustness against paraphrase；
- 不称 provenance proof；
- 不用 SemStamp 结果补 SWAN CL04--CL08。

## 7. Conditional Go 的条件

WP1 必须先证明候选 threat set 和算法对象可成立。以下任一项失败即 No-Go：

1. variable-`N` threat set 无法在不读取 detector score 的前提下冻结；
2. pair score 不能在 declared lattice 上准确分解；
3. DP 只能给 heuristic/bound，不能给 exact minimum；
4. calibration statistic 与 test statistic 不一致；
5. 对已有 v17 positive 无法定义可复现的 baseline detector；
6. C4 与 SwordStamp best-of-N 没有可操作的差异；
7. 完整 endpoint 仍只能靠缩小威胁集或改变主张来跑通。

## 8. 当前唯一授权

授权进入 **WP1：threat model 与 theorem contract**，范围仅包括：

- `THREAT_MODEL.md`；
- `ADMISSIBLE_RESEGMENTATION.md`；
- `ALGORITHM_CONTRACT.md`；
- `BASELINE_COMPARISON_CONTRACT.md`；
- 不运行模型的复杂度与状态空间推导。

继续禁止：

- GPU；
- 模型下载；
- embedding/scoring；
- 文本生成；
- 远端任务；
- v18 续跑；
- 新数据下载。

WP1 结束后必须再次 Go/No-Go，不能自动进入 WP2。

## 9. 最终结论

**Conditional Go，不是 Full Go。**

项目可以继续的理由不是“没人做过鲁棒水印”，而是本次检索未发现对
SemStamp 的完整声明重分句集合求 exact worst-case statistic、重新校准 FPR，
并用该 exact statistic 指导生成后报告 certified-TPR 提升的直接工作。

项目停止扩张的边界同样明确：如果最终结果退化为 sampled attacks、
best-of-N clean margin、canonical segmentation、semspans 或 multi-candidate
ensemble，那么其核心已经被 AliMark/SwordStamp 覆盖，应立即 No-Go。
