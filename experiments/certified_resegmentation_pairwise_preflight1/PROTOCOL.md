# Certified Resegmentation Pairwise WP1b Protocol

日期：2026-09-22

状态：**WP1b 协议冻结；仅授权纯 CPU、合成 pair score 的算法验证。**

本协议沿用 WP1 的固定 token、固定单位数、显式 boundary lattice 和
boundary relocation threat set，只把 detector 类扩展到一阶相邻跨度依赖。
不调用真实 watermark detector、模型、数据集、parser、S2Match、生成 API、
LLM judge 或外部 GPU，也不授权 WP2。

## 1. 冻结 threat set

输入是调用方冻结的 token 序列：

$$
x=(x_1,\ldots,x_L).
$$

原划分 $P_0$ 的内部边界为 $B_0$，单位数固定为：

$$
m=|B_0|+1.
$$

合法 gap 集合 $G$、最短单位长度 $\ell_{\min}$、最长单位长度
$\ell_{\max}$ 和最大 relocation 半径 $k$ 必须在查看分数前冻结，且
$B_0\subseteq G$。候选划分仍为：

$$
\mathcal A_k(x,P_0)=
\left\{
P:
\begin{array}{l}
B(P)\subseteq G,\ |B(P)|=|B_0|,\\
|B(P)\setminus B_0|\le k,\\
\ell_{\min}\le |u|\le\ell_{\max}\quad\forall u\in P
\end{array}
\right\}.
$$

一次 relocation 删除一个原边界并增加一个非原边界，不限制位移距离。
原划分必须合法。WP1b 要求 $m\ge2$；只有一个单位时没有相邻边，当前接口
fail closed，而不自行定义空统计量。

## 2. Pairwise detector 接口

若相邻两个单位是 $[h,i)$ 和 $[i,j)$，调用方为每个可能参与合法划分的
相邻跨度对预计算确定性有限分数：

$$
q(h,i,j).
$$

首单位不计分。候选划分端点为
$0=b_0<b_1<\cdots<b_m=L$ 时：

$$
S(P)=\sum_{t=2}^{m}q(b_{t-2},b_{t-1},b_t).
$$

文档分数必须是：

$$
D(x,P)=b+\frac{S(P)}{c},
\qquad c>0,
$$

其中 bias $b$、normalization $c$ 和 threshold $\tau$ 对整个 threat set
固定。要求 $c>0$，从而最小化 pair-score 和等价于最小化 detector 分数。
判定严格使用 $D>\tau$；等于阈值不认证。

固定 $m$ 后，SemStamp/k-SemStamp 的 null offset 可并入 $b$，正的
z-score 分母可作为 $c$。SimMark 冻结 embedder、PCA、区间、soft-count
参数、gamma 和阈值后也满足该接口。本轮只验证数学接口，不运行或声称复现
这些系统。

$q$ 只能依赖两个相邻 token span 及冻结 detector 参数。以下对象不在
soundness 范围内：

- 依赖三个或更多单位的高阶统计量；
- 跨单位 alignment、全局 attention 或候选划分归一化；
- scan/post-selection detector；
- 随划分、已观察分数或搜索结果改变的阈值、bias 或 normalization；
- 缺失分数、随机变化分数或非有限分数。

## 3. 证书与 soundness

定义：

$$
D_{\mathrm{cert}}(x;k)
=
\min_{P\in\mathcal A_k(x,P_0)}D(x,P).
$$

仅当 $D_{\mathrm{cert}}(x;k)>\tau$ 时返回
`certified_positive=true`。

若第 1、2 节全部前提成立，算法精确返回上述最小值，则：

$$
D_{\mathrm{cert}}(x;k)>\tau
\Longrightarrow
\forall P\in\mathcal A_k(x,P_0),\ D(x,P)>\tau.
$$

该保证仅覆盖显式有限 lattice。它不证明表面文本自然、语义保持、真实
segmenter 可产生该划分、tokenizer/rendering 等价、浮点跨硬件一致或真实
positive 在认证后仍可检出。

## 4. Exact edge-state DP

令：

$$
F(t,h,i,r)
$$

表示前 $i$ 个 token 恰好切成 $t$ 个单位、末单位为 $[h,i)$、已引入
$r$ 个非原始内部边界时的最小 pair-score 和。

第一单位 $[0,i)$ 的初值为 0。增加下一单位 $[i,j)$ 时：

$$
F(t+1,i,j,r+\delta(j))
=
\min_h
\left[
F(t,h,i,r)+q(h,i,j)
\right],
$$

其中内部终点 $j<L$ 时：

$$
\delta(j)=\mathbf 1[j\notin B_0],
$$

最终终点 $j=L$ 时 $\delta(j)=0$。只保留合法 gap、长度门、固定单位数和
$r\le k$ 的状态。

最终：

$$
D_{\mathrm{cert}}(x;k)
=
b+\frac{1}{c}
\min_{\substack{h\\0\le r\le k}}F(m,h,L,r).
$$

最大单位长度记为 $W$。预计算 pair scores 后，时间复杂度上界为：

$$
O(mkLW^2),
$$

保存全部 predecessor layer 的空间复杂度为：

$$
O(mkLW).
$$

实现必须累计每个精确 relocation 数下的合法路径数，并报告总 threat-set
大小、可达状态数、实际考察转移数和 peak layer states。独立 oracle 直接
枚举边界组合，只用于小实例。

## 5. 正确性与性能门

WP1b 通过必须同时满足：

1. 手工构造的已知最坏划分和 strict-threshold 样例通过；
2. 系统性生成的全部小实例上，DP 与独立 brute-force oracle 的最小分数、
   threat-set 大小、逐 relocation 计数和判定一致；
3. 额外随机 lattice、随机 tied pair scores 对照通过；
4. DP witness 独立重新计分等于报告值，且不超过声明半径；
5. `k=0` 只返回原划分；非法 normalization、原划分、边界、半径以及
   缺失或非有限 pair score 均 fail closed；
6. 当 $q(h,i,j)=s(i,j)$、所有可能首跨度的 additive score 为 0 且共享
   normalization $c=m$ 时，pairwise DP 与既有 additive DP 完全一致；
7. 既有 additive 单元测试全部继续通过；
8. 100、200、300-token、$\ell_{\min}=5$、$W=35$、$k=0,\ldots,3$
   的合成实例均完成；
9. 当前机器上每个 300-token DP 运行时间小于 10 秒；否则因
   $W^2$ 常数不可接受，WP1b 判 Stop。

运行时间是本机 preflight gate，不是跨平台性能保证。合成分数只测试算法
正确性和实际常数，不能支持任何真实 watermark 鲁棒性或 non-vacuity
主张。

## 6. 明确不覆盖与授权边界

WP1b 不覆盖：

- 可变单位数、boundary insertion/deletion 或 merge/split 混合距离；
- 改词、换序、插入、删除、释义、标点渲染和自然语言分句器再解析；
- 二阶以上或全局 detector；
- 真实 SemStamp、k-SemStamp、SimMark 或 SWAN 分数；
- positive/null 数据、clean TPR、certificate non-vacuity 或 FPR；
- calibration/test null 划分、模型 revision 和设备等价性。

调用预算固定为：

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型下载：`0`
- 数据集 payload 下载：`0`
- 外部 GPU：`0`

WP1b 通过后仍不得自动启动 WP2。
