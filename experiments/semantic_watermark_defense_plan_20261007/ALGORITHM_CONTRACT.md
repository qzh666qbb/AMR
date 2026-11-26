# WP1 Variable-N Exact Algorithm Contract

版本：v1.0  
日期：2026-10-08  
依赖：`THREAT_MODEL.md`、`ADMISSIBLE_RESEGMENTATION.md`

## 1. 目标

WP2 必须实现一个 exact verifier，返回：

$$
C_b(x)
=
\min_{B\in\mathcal U_b(x)}
\frac{G(B)-0.25|B|}
{\sqrt{0.25\cdot0.75|B|}}.
$$

本合同只证明算法对象和递推可成立，不授权实现、模型加载或实验。

## 2. Pair-score factorization

令合法 partition 的端点为：

$$
0=b_0<b_1<\cdots<b_m<b_{m+1}=L.
$$

其中 $m=|B|$ 是 edge count，unit 数是 $m+1$。定义：

$$
q(h,j,k)
=
\mathbf 1\left[
r([j,k))\in M(r([h,j)))
\right]\in\{0,1\}.
$$

$r([s,e))$ 是 SemStamp 对 `render_unit(s,e)` 的冻结 8-way LSH region。
于是：

$$
G(B)=\sum_{t=1}^{m}q(b_{t-1},b_t,b_{t+1}).
$$

该分解成立的必要条件：

1. 每个 rendered unit 的 region 只依赖该 unit 和冻结模型；
2. accept relation 只依赖前一 unit region、当前 unit region 和冻结密钥；
3. detector 不使用更早 prefix、全局 attention、scan 或 post-selection；
4. batching 不改变 region；
5. 所有 region、relation 和 hit 都确定且有限。

官方 SemStamp 是 predecessor-conditioned pair score，不是 arbitrary-prefix
detector。若未来 detector 改为高阶依赖，本合同立即失效。

## 3. 按最终 edge count 分层

设原 edge count：

$$
m_0=|B_0|.
$$

半径 $b$ 下只需考虑：

$$
\mathcal M_b
=
\left\{
m:
\max(1,m_0-b)\le m\le m_0+b
\right\}.
$$

对每个 $m\in\mathcal M_b$ 单独求解。选中 $m$ 个内部边界，其中 $a$ 个不是
原边界时：

$$
i=a,
\qquad
d=m_0-m+a.
$$

终态只接受：

$$
d\ge0,
\qquad
\max(a,d)\le b.
$$

这保证 insertion、deletion、relocation 和 mixed operation 使用同一个、
无歧义的预算。

## 4. Fixed-m edge-state DP

### 4.1 状态

对固定 $m$，定义：

$$
F_m(\ell,h,j,a)
$$

为已经选择 $\ell$ 个内部边界、最后两个 unit endpoint 为 $h<j$、其中有
$a$ 个非原边界时，可达路径的最小**部分 hit count**。

此时：

```text
h = b_(ell-1)
j = b_ell
```

状态还必须保存：

- 到达该状态的全部合法路径数；
- 最小 hit path 的 canonical predecessor；
- 用于 tied path 的 lexicographic path rank。

### 4.2 初值

对每个 $j\in G(x)$：

$$
F_m(1,0,j,\mathbf 1[j\notin B_0])=0,
$$

当且仅当：

- `span_legal(0,j)`；
- 剩余边界数和 atom 数仍可完成；
- 当前 insertion count 不超过 $b$；
- 至少存在一个满足最终 deletion 预算的 completion。

第一 unit 不产生 hit。

### 4.3 转移

从 $(\ell,h,j,a)$ 选择下一个内部边界 $k>j$：

$$
a'=a+\mathbf 1[k\notin B_0],
$$

$$
F_m(\ell+1,j,k,a')
=
\min_h
\left[
F_m(\ell,h,j,a)+q(h,j,k)
\right].
$$

只保留：

- $k\in G(x)$；
- `span_legal(j,k)`；
- $a'\le b$；
- 剩余边界可严格递增完成；
- 最终 $d=m_0-m+a_{\rm final}$ 仍可能位于 `[0,b]`。

### 4.4 终止

选择完 $m$ 个内部边界后，对每个状态检查：

- `span_legal(j,L)`；
- $d=m_0-m+a\ge0$；
- $\max(a,d)\le b$。

最终 hit count 为：

$$
H=F_m(m,h,j,a)+q(h,j,L).
$$

固定 $m$ 的最优值是：

$$
H_m^\star
=
\min_{\substack{h,j,a\\\text{valid terminal}}}
H.
$$

不得在不同 $m$ 之间直接比较 $H_m^\star$。

## 5. 跨 edge count 的 exact 比较

冻结 $\lambda=1/4$ 时：

$$
D(H,m)
=
\frac{4H-m}{\sqrt{3m}}.
$$

令：

$$
A=4H-m.
$$

跨 $m$ argmin 禁止依赖 float tolerance。比较
$D(H_1,m_1)$ 与 $D(H_2,m_2)$ 时，常数 $1/\sqrt3$ 可消去：

1. 若 $A_1,A_2$ 符号不同，按负、零、正排序；
2. 若都为正，比较 $A_1^2m_2$ 与 $A_2^2m_1$，较小者分数较小；
3. 若都为负，比较同一整数乘积，较大者分数较小；
4. 若乘积相等，则 detector score 精确 tie。

所有乘积必须使用不会溢出的整数表示。float z-score 只用于输出，不参与
argmin、tie 或 decision。

最终：

$$
C_b(x)
=
\min_{m\in\mathcal M_b}D(H_m^\star,m).
$$

## 6. Canonical witness 与 tie

候选 partition 的全序固定为：

1. exact detector score 较小；
2. operation cost `max(i,d)` 较小；
3. insertion count $i$ 较小；
4. deletion count $d$ 较小；
5. edge count $m$ 较小；
6. boundary tuple 的整数词典序较小。

DP 对相同 state、相同 hit count 的路径必须保留词典序最小的 boundary prefix。
不得使用 unordered-map 迭代顺序、线程完成顺序或浮点近似打破 tie。

返回 witness 后，独立 verifier 必须从 boundary tuple 重新：

1. 检查 membership、operation cost 和 legality；
2. 渲染全部 unit；
3. 计算 region 和 binary hit；
4. 计算整数 $(H,m)$；
5. 用 exact comparator 验证它等于全局 minimum；
6. 验证报告 float score 与 $(H,m)$ 的公式值一致。

## 7. Threat-set 计数

每个 DP state 同时累计**所有合法路径数**，而不是只累计最优路径数。终态至少
输出：

```text
threat_set_size
histogram_by_insertions_deletions
histogram_by_edge_count
histogram_by_operation_cost
```

计数使用 checked integer。溢出不得饱和或回绕，必须
`INVALID_OR_INCOMPLETE/COUNT_OVERFLOW`。

同一最终 boundary tuple 只能计数一次。operation pairing 不产生额外成员。

## 8. Correctness theorem

### Theorem

若：

1. `THREAT_MODEL.md` 和 `ADMISSIBLE_RESEGMENTATION.md` 的输入、renderer、
   candidate universe、legality 和预算全部成立；
2. $q(h,j,k)$ 对每个可达合法 span pair 完整、确定且等于官方 SemStamp hit；
3. DP 使用第 4 节全部状态、转移和终态，不做 score-dependent pruning；
4. 跨 $m$ 使用第 5 节 exact comparator；

则算法返回：

$$
(C_b,B_b^\star)
$$

满足：

$$
C_b
=
\min_{B\in\mathcal U_b(x)}D(B),
$$

且 $B_b^\star$ 是第 6 节全序下的唯一 canonical minimizer。

### Proof sketch

1. 任意 $B\in\mathcal U_b(x)$ 有唯一严格递增 boundary tuple 和唯一最终
   edge count $m$。
2. 该 tuple 的每个 prefix 唯一对应一个 DP state；span legality 保证全部转移
   可达，最终 insertion/deletion 公式保证预算恰好一致。
3. 反过来，每条接受的 DP terminal path 唯一生成一个
   $B\in\mathcal U_b(x)$，因此存在双射。
4. 对 layer 归纳，递推返回每个 state 的最小部分 hit count；终止 hit
   恰好等于 $G(B)$。
5. 固定 $m$ 时，$D(H,m)$ 对 $H$ 严格单调，故最小 hit 即最小 score。
6. exact comparator 对所有 $m$ 返回全局最小 score；canonical tie rule
   产生唯一 witness。

完整证明必须在 WP2 实现前写入代码旁的 theorem note，并由 oracle 测试覆盖。

## 9. Fixed-N reduction

当强制：

$$
m=m_0
$$

时：

$$
d=m_0-m+a=a=i,
$$

且：

$$
\max(i,d)=i.
$$

因此 variable-N DP 必须逐实例退化为既有 fixed-count relocation DP：

- 最小 hit；
- detector score；
- threat-set size；
- move histogram；
- canonical witness；
- strict decision；

全部一致。该 reduction 是 WP2 的硬门，不是诊断项。

## 10. Calibration contract

算法输出的唯一主统计量是 exact $C_b$。以下对象必须使用同一个实现、renderer、
legality、半径和 exact comparator：

- calibration null；
- independent test null；
- baseline positive；
- defended positive。

每个半径的阈值只从该半径 calibration-null 的 $C_b$ 得到。禁止：

- 用 clean $D(B_0)$ 的阈值判断 $C_b$；
- 用 fixed-N 阈值判断 variable-N statistic；
- 用 lower bound、beam 或 sampled minimum 校准 exact test；
- 对 null 与 positive 使用不同 legality；
- certificate-guided arm 选择后改变 threshold。

## 11. 复杂度对象

令 $W_x$ 为该文档任一 legal span 覆盖的最大 atom 数，$|\mathcal M_b|\le2b+1$。
采用 radius-aware candidate pruning 和 lazy pair cache 时，目标复杂度为：

$$
O\left(
\sum_{m\in\mathcal M_b}
m(b+1)LW_x^2
\right)
$$

时间，以及 layer-local：

$$
O((b+1)LW_x)
$$

活跃 DP state，加 predecessor history 和 feature sidecar。

这只是实现目标，不是未经测试的资源保证。若没有有限 $W_x$ 优化，朴素有限
上界可退化到 $O(m(b+1)L^3)$。WP4 必须在 score-blind topology 上重新测量，
不能继承 v18 fixed-N 的 50M pair 结论。

## 12. WP2 正确性门

实现阶段必须至少通过：

1. `5,000` 个 systematic 小实例；
2. `2,000` 个 random lattice/legality/tied-hit 实例；
3. 每例 DP 与独立 combinations oracle 的 score、$(H,m)$、decision、
   threat-set size、全部 histogram 和 witness 完全一致；
4. `1,000` 个 fixed-N reduction 实例与既有 pairwise DP 一致；
5. radius 0 逐例等于 official/direct clean score；
6. radius monotonicity；
7. insertion-only、deletion-only、relocation、mixed、两-unit、illegal-span、
   threshold tie 和 cross-$m$ exact tie 专项测试；
8. 两次 replay 逐字节一致；
9. 无 NaN、score-dependent pruning、漏 partition 或未验证 witness。

## 13. Fail-closed 条件

任一情况返回 `INVALID_OR_INCOMPLETE`：

- threat construction 读取 score；
- 缺失或非 binary pair hit；
- region 不在 `[0,7]`；
- relation 不是冻结的 `8x8` binary matrix；
- legal span feature 缺失；
- threat set 为空；
- count 或整数 comparator 溢出；
- DP/oracle、fixed-N、witness 或 replay 不一致；
- timeout、OOM、进程异常或 partial checkpoint；
- calibration/test statistic contract 漂移。

失败后不得返回近似值并标为 exact。

