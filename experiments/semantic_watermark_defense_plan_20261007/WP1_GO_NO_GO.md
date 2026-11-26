# WP1 Threat Model 与 Theorem Contract 裁决

日期：2026-10-08  
裁决：**Go for WP2 design；WP2 尚未启动，也未获自动执行授权。**

## 1. 审计范围

本轮只执行：

- 既有 fixed-count pairwise DP、adapter、v17 与 v18 协议的静态审计；
- fixed-byte renderer 和 variable-`N` threat set 定义；
- exact DP 状态、递推、跨 edge count 比较和 theorem contract；
- baseline 与 certificate-guided defense 的操作性区分；
- 机器可读 threat model。

调用计数：

| 对象 | 次数 |
|---|---:|
| 模型加载 | 0 |
| SBERT/region/hit 计算 | 0 |
| GPU | 0 |
| 数据下载 | 0 |
| 新数据读取或评分 | 0 |
| 文本生成 | 0 |
| 远端任务 | 0 |

## 2. 既有资产审计

### 2.1 可继承

- 官方 SemStamp detector 已静态确认是一阶相邻 unit pair-hit 聚合；
- v17 已证明旧 renderer/identity 下 clean detector health 为 Go；
- fixed-count exact edge-state DP、brute-force oracle、canonical witness 和
  factorized core 可作为 reduction reference；
- v18 的 score-blind resource Stop 保持不变。

### 2.2 不可直接继承

既有实现不能直接作为新协议算法：

1. `PairwiseCertificateProblem` 固定 boundary count 和 normalization；
2. `boundary_moves` 明确拒绝 unequal boundary counts；
3. Python sparse DP 与 v6 C++ core 都按 fixed rank/fixed `m` 展开；
4. v18 只认证 relocation，不包含 insertion/deletion；
5. v18 的结构 tape 使用 typed-list virtual separator，不满足本项目要求的
   raw UTF-8 byte identity；
6. v18 的 50M pair 与 72 GPU-hour Stop 不能外推成 variable-`N` 可运行。

因此新项目不是 v18 补跑，也不能命名为 v19。

## 3. WP1 三个 Go 门

### 3.1 每个操作可机械判定：Pass

冻结：

$$
i=|B\setminus B_0|,
\qquad
d=|B_0\setminus B|,
\qquad
c=\max(i,d).
$$

半径 1 的 identity、insertion、deletion 和 relocation 四类互斥且完备。成员
身份由最终 boundary tuple 决定，不依赖非唯一操作序列。

### 3.2 Threat construction 完全 score-blind：Pass

候选边界是全部 internal atom gaps。legality 只读取：

- raw bytes；
- NLTK 原划分；
- Unicode atom/gap offsets；
- native tokenizer token count；
- 固定半径。

SBERT、region、relation、hit、score、threshold 和 label 均禁止进入 topology
construction。

### 3.3 Variable-N 主 threat set 无歧义：Pass

完整集合冻结为：

$$
\mathcal U_b(x)
=
\{B\subseteq G(x):
\operatorname{legal}(B)
\land
\max(|B\setminus B_0|,|B_0\setminus B|)\le b\}.
$$

原文和标点字节固定；变化对象只是 detector unit list。该范围比“移动标点”
更窄，但可重放、可穷举且与主张一致。

## 4. Exactness 可行性

裁决为可行，理由是：

1. SemStamp hit 可写为 $q(h,j,k)\in\{0,1\}$；
2. 对每个最终 edge count $m$，edge-state DP 可精确最小化 hit count；
3. insertion count $i$ 与 $m$ 足以恢复
   $d=m_0-m+i$，不需要枚举操作序列；
4. variable-`N` 的分母变化通过按 $m$ 分层解决；
5. $\lambda=1/4$ 时可用整数乘积精确比较
   $(4H-m)/\sqrt{3m}$，不依赖 float tolerance；
6. fixed `m=m0` 时严格退化为既有 relocation DP；
7. 小实例 combinations oracle 可独立枚举同一集合。

这证明了“算法对象存在”，不证明实现已正确或资源可承受。后两项分别属于
WP2 和 WP4。

## 5. Calibration 一致性：Pass

同一个 exact $C_b$ 被要求同时用于：

- calibration null；
- independent test null；
- baseline positive；
- defended positive。

每个半径单独校准 $\tau_b$，并严格使用 `C_b > tau_b`。clean score、fixed-N
score、cheap bound 或 approximate minimum 都不能替代。

## 6. Defense 与最近邻的区分

WP1 将防御主 arm 收紧为：

$$
x_{\rm A4}
=
\arg\max_{x\in\mathcal G_M^Q(p)}C_1(x).
$$

必须对每个质量合格候选完成 exact certificate。以下对象不再允许冒充该 arm：

- clean-score reranking；
- SwordStamp-style margin best-of-N；
- beam/sampled $\widehat C_1$；
- canonical segmentation；
- multi-segmentation ensemble。

这满足 WP0 对 C4 的操作性要求，但产生明确资源风险：A4 的 exact 成本是每个
prompt 最多 $M$ 次完整 certificate，不再适用“只给最终选中文本跑 exact”的
旧预算表述。

## 7. 遗留风险

以下风险不否定 WP1 定义，但必须在后续门解决：

| 风险 | 所属门 | 失败终态 |
|---|---|---|
| 新 raw-byte renderer 无法覆盖冻结 cohort | WP3 | Health/identity Stop |
| variable-N core 与 oracle 不一致 | WP2 | Algorithm Stop |
| 全 atom-gap lattice 超过资源门 | WP4 | Readiness Stop |
| v18 超限在新 lattice 中加重 | WP4 | Readiness Stop |
| A3 SwordStamp author baseline 无法合法复现 | WP6 前 | 防御创新性保持 unresolved |
| A4 每候选 exact 成本不可承受 | WP4/WP6 | Defense Stop，不退回 A5 冒充 |
| baseline certified TPR 已过高 | WP5 | Reframe 或 Stop |

特别地，新 renderer 的 raw-byte 对齐只完成了形式定义，尚未在 v17 sealed
cohort 上运行。WP3 必须重新做 official/direct、FPR 和 TPR；v17 数值只能作为
预期范围。

## 8. 交付物

- `THREAT_MODEL.md`；
- `THREAT_MODEL.json`；
- `ADMISSIBLE_RESEGMENTATION.md`；
- `ALGORITHM_CONTRACT.md`；
- `BASELINE_COMPARISON_CONTRACT.md`；
- 本裁决。

## 9. 裁决

WP1 三个正式 Go 门全部通过，且 WP0 的七个 Conditional-Go 条件在定义层面
没有触发 No-Go：

- threat set score-blind；
- pair score 可分解；
- exact minimum 有明确 DP；
- calibration/test statistic 一致；
- baseline detector 可复现地定义；
- A4 与 SwordStamp best-of-N 有操作性差异；
- 没有通过缩小 threat set 获得可运行性。

因此裁决为：

> **Go for WP2 design。**

该 Go 只说明可以实现并验证 variable-`N` exact DP。它不授权：

- 模型、GPU 或远端任务；
- 读取 sealed cohort 做新统计；
- certificate、threshold、FPR 或 TPR 计算；
- 文本生成；
- 自动进入 WP3--WP8。

下一步若获明确批准，只能启动 **WP2：纯 CPU 合成输入上的算法实现、独立
oracle 和 correctness tests**。

