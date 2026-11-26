# Certified Resegmentation WP1c Calibration Protocol

日期：2026-09-22

状态：**WP1c 协议冻结；仅授权纯 CPU、合成 null 的 post-certificate
calibration/test 预检。**

本轮不下载或读取模型与数据集，不运行真实 watermark detector、parser、
S2Match、生成 API、LLM judge 或外部 GPU，也不授权 WP2。目标是验证：

> 最坏划分证书作为新的文档统计量后，能否只用独立 calibration null
> 冻结阈值，并在完全未见的 test null 上审计 FPR？

## 1. 统计对象

沿用 WP1b 的固定单位数和 threat set。对半径 $k$ 定义：

$$
C_k(x)=\min_{P\in\mathcal A_k(x,P_0)}D(x,P).
$$

原始分数是 $C_0(x)=D(x,P_0)$。由于
$\mathcal A_k\subseteq\mathcal A_{k+1}$ 且原划分始终在 threat set 中：

$$
C_{k+1}(x)\le C_k(x)\le C_0(x).
$$

因此，对任何预先固定阈值 $\tau$：

$$
\{C_k>\tau\}\subseteq\{C_0>\tau\}.
$$

说人话：对上尾检测规则，取最坏划分的最小值不会把 null FPR 放大。直接
沿用 raw-score 阈值是保守的，但通常会把 operating point 压到远低于目标
FPR，导致与原 detector 的 TPR 或 non-vacuity 比较不公平。若目标是比较
相同 FPR 下的效能，必须在完整 $C_k$ 流程后独立校准。

该结论只适用于最小化证书和固定上尾阈值。多切分取最大值、后验挑选最高
分数或改变阈值方向时不能套用。

## 2. Split-conformal 阈值

对 $n$ 个 exchangeable calibration null scores
$c_1,\ldots,c_n$，升序统计量记为 $c_{(1)}\le\cdots\le c_{(n)}$。
给定目标 FPR $\alpha$，冻结：

$$
r=\left\lceil(n+1)(1-\alpha)\right\rceil.
$$

若 $r\le n$，阈值为：

$$
\tau=c_{(r)}.
$$

若 $r=n+1$，阈值为 $+\infty$。检测严格使用 $C_k>\tau$。在 calibration
与未来 null exchangeable 的前提下：

$$
\Pr(C_k^{\mathrm{new}}>\tau)
\le
\frac{n+1-r}{n+1}
\le\alpha.
$$

ties 配合严格大于号只会使该界更保守。该保证是对 calibration 与新样本
共同随机性的有限样本边际保证，不是任意固定 calibration 集上的条件 FPR
保证。

所有 $k$ 必须分别把完整 $C_k$ 应用于同一 calibration cohort 后冻结
阈值。test scores、positive scores 或结果图不得参与阈值选择。

## 3. 独立 test 审计

每个冻结阈值在独立 test null 上报告：

- strict exceedance count 和 empirical FPR；
- 单侧 95% Clopper--Pearson 上界；
- calibration 中 strict exceedance 数；
- 与 raw $C_0$ 阈值相比的 FPR；
- 各半径阈值及 test score 的单调性。

Clopper--Pearson 上界只审计该固定 split 的 test 表现，不能替代
split-conformal 的 exchangeability 假设，也不能把一次通过写成总体 FPR
精确等于 $\alpha$。

## 4. 冻结合成设计

### 4.1 Threat set

- token 数：`24`
- 原边界：`(6, 12, 18)`
- 单位数：`4`
- 合法内部 gap：`1..23`
- 单位长度：`4..8`
- relocation 半径：`0, 1, 2, 3`

该 lattice 的精确 threat-set 大小预期为：

| 半径 | 划分数 |
|---:|---:|
| 0 | 1 |
| 1 | 13 |
| 2 | 49 |
| 3 | 85 |

每个合成文档先为所有局部合法 pair key 生成分数，再精确枚举 85 个合法
划分，计算每个 $k$ 的 $C_k$。枚举器不得抽样或 beam prune。

### 4.2 Null families

冻结两类互补 null：

1. `continuous_gaussian`：每个 pair score 独立取
   $\mathcal N(0,1)$；
2. `tied_nine_point`：每个 pair score 独立均匀取
   $\{-4,-3,\ldots,4\}$。

这些分布不是 SemStamp 或 SimMark 的真实性模型。Gaussian 检查连续
order statistic，nine-point 检查 ties 与 strict-threshold 实现。

### 4.3 Split 与重复

- replicate 数：每个 family `10`
- 每个 replicate 的 calibration：`999`
- 每个 replicate 的 independent test：`4,000`
- 目标 $\alpha$：`0.05`
- test FPR 上界置信度：`0.95`
- family、replicate、cohort 使用分别派生的固定 SHA-256 seed；
- calibration/test seed 和文档流不得重叠；
- 不保存或筛选单篇结果，只保存聚合审计。

另用独立 verification seed 生成每个 family `25` 条文档，对四个半径逐项
比较预编译枚举器和 WP1b edge-state DP，共 `200` 组。该 verification
cohort 不进入 calibration 或 test。

## 5. Go/Stop 门

WP1c 通过必须同时满足：

1. split-conformal rank、strict ties、$+\infty$ fallback、非法输入和
   Clopper--Pearson 边界单元测试通过；
2. 200 组预编译枚举器与 edge-state DP 分数逐项一致；
3. 每篇文档满足 $C_0\ge C_1\ge C_2\ge C_3$；
4. 每个 replicate 的 post-certificate 阈值满足
   $\tau_0\ge\tau_1\ge\tau_2\ge\tau_3$；
5. calibration strict exceedance 不超过 split-conformal 允许数量；
6. 对同一 test cohort，raw $\tau_0$ 下的 certified FPR 随 $k$ 不增加；
7. 每个 family、replicate、$k$ 的独立 test 单侧 95%
   Clopper--Pearson 上界不超过 `0.08`；
8. 连续 family 的每个 post-certificate test FPR 大于 0，排除实现退化为
   永不检出的阈值；
9. 相同 seed 重跑时，除运行时间外机器可读结果逐字段一致。

第 7 项是实现 preflight 的宽容差 Stop 门，不等于证明真实系统达到 5%
FPR。若失败，WP1c 判 Stop，不得查看 test 后改阈值、seed、样本量或
分布。

## 6. 不覆盖范围

本轮不覆盖：

- 真实 human/null 是否 exchangeable；
- 文档来源、领域、长度或重复污染；
- SemStamp/SimMark 的 gamma、PCA、cluster center 或设备等价性；
- 真实 positive 的 clean TPR 和 certificate non-vacuity；
- 1% FPR 所需的更大 calibration/test 样本；
- 多系统、多领域或多半径同时推断的 multiplicity；
- 阈值之外的模型选择或超参数调优。

合成通过最多说明 calibration 实现和统计协议自洽，不能满足 Conditional-Go
中的真实 document-level FPR 门。

## 7. 调用与资源边界

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型下载：`0`
- 数据集 payload 下载：`0`
- 外部 GPU：`0`

只允许 Python 标准库、本地 WP1b DP 和合成随机数。
