# Certified Resegmentation Preflight Protocol

日期：2026-09-22

状态：**WP0/WP1 冻结；仅授权纯 CPU 数学与算法正确性验证。**

本协议不续跑旧 SWAN 实验，不调用真实 watermark detector、AMR parser、
S2Match、生成 API、LLM judge 或外部 GPU。它只验证一个条件性问题：

> 对固定词序列和独立单元加性检测器，能否精确计算声明半径内所有合法
> 重分句的最坏检测分数？

## 1. 与已有工作的边界

SwordStamp 的 `boundary_exchange` 从选定原句中取中点，一对一替换边界；
AliMark 枚举或搜索若干重构候选。这些是经验攻击或候选搜索。本协议不提出
新的经验变换，而要求覆盖预先声明的完整有限划分集合，并返回其中的精确
最小值。

该区别只在以下全部条件成立时有效：

1. 划分集合在查看跨度分数和结果前固定；
2. DP 没有抽样或 beam pruning；
3. 每个合法跨度都有确定分数；
4. detector 的文档分数确实按本协议的加性形式分解；
5. 阈值是证书流程外部预先给定的固定值。

本阶段不声称已排除所有先行工作，也不声称形成论文贡献。

## 2. 冻结对象

### 2.1 Tokens

输入是调用方已经冻结的不可变 token 序列：

$$
x=(x_1,\ldots,x_L).
$$

实现只使用 token 数量 `L` 和半开跨度 `[i,j)`，不读取 token 内容。内部
候选边界只能放在 gap `1,...,L-1`。

这里的 token 是协议对象，不等同于某个未冻结 tokenizer 的输出。“词和
词序保持不变”指 token 数量、token 身份和全局顺序均不变。标点移动、
大小写修复、字符串渲染和自然语言分句器的再解析均不在 WP1 内。因此，
本阶段证书是**显式切分 lattice 上的证书**，不是对任意表面文本编辑的
证书。

### 2.2 原划分与合法边界

原划分 `P0` 的内部边界集合为 `B0`，单位数为

$$
m=|B_0|+1.
$$

合法 gap 集合 `G` 必须在分数计算前冻结，且 `B0` 必须是 `G` 的子集。
WP1 的默认定义令所有内部 gap 合法。未来若使用句法规则缩小 `G`，规则
必须只依赖冻结文本和外部语言约束，不能读取 detector score。

每个单位长度必须满足：

$$
\ell_{\min}\le j-i\le\ell_{\max}.
$$

原划分本身也必须满足该长度门，否则输入无效。

### 2.3 固定单位数与攻击半径

WP1 **固定 `N=m`**。候选划分 `P` 的内部边界 `B(P)` 必须满足
`|B(P)|=|B0|`。定义边界移动数：

$$
\rho(P,P_0)=|B(P)\setminus B_0|.
$$

因为两个边界集合大小相同，上式也等于被删除的原边界数；一次移动表示
删除一个原边界并在任意合法 gap 增加一个新边界。它不限制移动距离。

半径 `k` 的完整 threat set 为：

$$
\mathcal A_k(x,P_0)=
\left\{
P:
\begin{array}{l}
B(P)\subseteq G,\ |B(P)|=|B_0|,\\
\rho(P,P_0)\le k,\\
\ell_{\min}\le |u|\le\ell_{\max}\quad\forall u\in P
\end{array}
\right\}.
$$

本阶段明确不覆盖：

- 增加或删除边界导致的可变 `N`；
- merge/split 与 boundary move 的混合编辑距离；
- 仅允许局部位移的带距离匹配；
- 改词、换词序、插入、删除或释义；
- 后验修改 `G`、长度门或 `k`。

变量 `N` 会同时改变聚合归一化、阈值和 null 分布，不能在固定 `N` 证书
中偷偷合并处理。若后续研究它，必须另写协议和校准方法。

## 3. Detector 类

每个合法跨度 `[i,j)` 有一个预计算分数 `s(i,j)`。WP1 只覆盖：

$$
D(x,P)=b+\frac{1}{m}\sum_{[i,j)\in P}s(i,j),
$$

其中 `b`、`m` 和阈值 `tau` 对所有 `P` 固定。跨度分数只能依赖 `x[i:j]`
及冻结 detector 参数，不能依赖相邻单位、整个划分、候选排名或搜索历史。

因此，下列 detector 不在当前 soundness 范围内：

- 当前单位分数依赖前一单位的 SemStamp/SimMark 类接口；
- 使用跨单位 alignment、全局 attention 或全局归一化的 detector；
- 先选择最高分区域再计算统计量的 scan detector；
- 分数计算会随机变化或缺失某些合法跨度的 detector；
- 阈值随单位数、划分或已观察分数改变的流程。

相邻单位依赖只能在 WP1 全部门通过后另行评估 edge-state DP，不能把当前
实现直接套用。

## 4. 证书与判定

定义：

$$
D_{\mathrm{cert}}(x;k)
=
\min_{P\in\mathcal A_k(x,P_0)}D(x,P).
$$

仅当

$$
D_{\mathrm{cert}}(x;k)>\tau
$$

时返回 `certified_positive=true`。严格大于号与普通 detector 判定保持
一致；等于阈值不认证。

### Soundness 命题

若第 2、3 节条件全部成立，算法返回值等于上式最小值，则
`D_cert > tau` 蕴含每个 `P in A_k` 都满足 `D(x,P)>tau`。

这只是声明 threat set 内的确定性保证。它不证明文本自然、语义保持、
真实分句器会产生该划分，也不覆盖浮点硬件或 detector 非确定性。

## 5. Exact DP

令 `F(t,j,r)` 为前 `j` 个 token 恰好切成 `t` 个单位、已引入 `r` 个
非原始内部边界时的最小跨度分数和。对合法前驱 `i`：

$$
F(t,j,r)=
\min_i
\left[
F(t-1,i,r-\delta(j))+s(i,j)
\right],
$$

其中内部终点 `j<L` 时

$$
\delta(j)=\mathbf 1[j\notin B_0],
$$

最终终点 `j=L` 时 `delta(j)=0`。只保留 `r<=k`、合法 gap、固定单位数
和长度门满足的状态。

最终：

$$
D_{\mathrm{cert}}(x;k)
=
b+\frac{1}{m}\min_{0\le r\le k}F(m,L,r).
$$

实现同时累计每个 `r` 下的合法路径数，用于识别空集合、单元素集合和
预算没有真正可达等 vacuity。

若最大单位长度为 `W`，预计算跨度分数后，数值 DP 的时间复杂度为
`O(m k L W)`，状态与前驱的空间复杂度为 `O(m k L)`。独立 oracle 枚举
`G` 中 `m-1` 个边界的全部组合，只允许用于小实例。

## 6. 正确性门

WP1 通过必须同时满足：

1. 手工边界样例通过；
2. 所有已生成的小实例上，DP 与 brute-force oracle 的最小分数、
   threat-set 大小和逐半径计数完全一致；
3. DP 返回划分重新计分后等于报告的最坏分数；
4. `k=0` 只返回原划分；
5. 缺失跨度分数、非法原划分、非法边界或超界半径必须 fail closed；
6. 100、200、300 token 合成分数实例可在本机 CPU 完成；
7. 报告 singleton threat set、可达最大半径、请求半径是否可达、
   原划分是否已是最坏情况及 score drop。

合成分数只测试算法和复杂度。它不能用于判断真实 watermark 证书是否
vacuous，也不能代替完整流程 FPR 校准。

## 7. 授权边界

- provider/API 调用：`0`
- watermark generation：`0`
- LLM judge：`0`
- watermark detector：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型下载：`0`
- 外部 GPU：`0`

WP1 通过后也不自动授权 WP2。真实 detector 适配、公开数据读取、模型
下载、相邻单位 edge-state DP 和 FPR 实验都需要新的独立决定。
