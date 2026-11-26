# Variable-N Pairwise DP Theorem Note

版本：v1.0  
日期：2026-10-08  
对应实现：`../../scripts/semstamp_certified_defense_v1_variable_n.py`

## 1. 定理

给定：

- atom 数 $L\ge2$；
- 非空、严格递增且合法的原边界 $B_0$；
- 半径 $b\ge0$；
- 完整、确定的 span-local legality predicate；
- 对每个可达合法三元组完整、确定的 binary pair hit $q(h,j,k)$；

`exact_variable_n_pairwise_certificate` 返回的
`(exact_score, worst_boundaries)` 满足：

$$
\text{exact\_score}
=
\min_{B\in\mathcal U_b}
\frac{4G(B)-|B|}{\sqrt{3|B|}},
$$

且 `worst_boundaries` 是 WP1 canonical 全序下唯一的最小 witness。返回的
threat-set size 和三个 histogram 等于 $\mathcal U_b$ 的精确计数。

## 2. Edge-count 完备性

对任意 $B\in\mathcal U_b$，令：

$$
m_0=|B_0|,\quad m=|B|,\quad
i=|B\setminus B_0|,\quad d=|B_0\setminus B|.
$$

保留的原边界数同时等于 $m-i$ 和 $m_0-d$，所以：

$$
d=m_0-m+i.
$$

由 $\max(i,d)\le b$ 得：

$$
m\le m_0+i\le m_0+b,
$$

$$
m=m_0+i-d\ge m_0-b.
$$

合法 statistic 要求 $m\ge1$，内部 gap 总数要求 $m\le L-1$。因此每个合法
成员的 edge count 必在实现枚举的：

$$
\max(1,m_0-b)\le m\le\min(L-1,m_0+b)
$$

内。反过来，实现不会仅凭 edge count 接受成员；终态仍显式检查
$d=m_0-m+i\ge0$ 和 $\max(i,d)\le b$。

## 3. 固定 edge count 的路径双射

固定 $m$。任意严格递增边界 tuple：

$$
B=(b_1,\ldots,b_m)
$$

唯一对应状态序列：

$$
(0,b_1,i_1),
(b_1,b_2,i_2),
\ldots,
(b_{m-1},b_m,i_m),
$$

其中：

$$
i_\ell
=
\left|\{b_1,\ldots,b_\ell\}\setminus B_0\right|.
$$

若 $B$ 合法，则：

1. 首 span `[0,b1)` 合法，故首状态被构造；
2. 每个后续 span `[b_(ell-1),b_ell)` 合法，故对应 transition 被构造；
3. 最后 span `[b_m,L)` 合法，故状态被列为 terminal；
4. 最终 $i_m,d$ 满足预算，故不会被终态过滤。

`_can_complete` 只检查剩余原边界与非原边界的组合容量。真实合法 completion
存在时，其最终 insertion count 位于该函数计算的可达区间，因此该 pruning
不会删除上述路径。

反过来，每条 terminal path 的 boundary value 严格递增、位于内部 gap，
每个相邻 span 都通过 legality，且最终 insertion/deletion 满足半径预算。
因此它唯一生成一个 $\mathcal U_b$ 成员。

两方向互逆，所以 terminal paths 与固定 $m$ 的合法 boundary tuples 存在
双射。不同操作配对不会产生额外路径，因为路径身份只由 boundary tuple
决定。

## 4. Threat-set 计数不变量

topology 构造期，每个 state 的 `count` 等于到达该 state 的全部合法 boundary
prefix 数。

基础层中，每个可达首边界只有一个 prefix，所以 count 为 `1`。

归纳假设第 $\ell$ 层成立。每个第 $\ell+1$ 层 prefix 有唯一的最后 transition：

$$
(\ldots,h,j)\rightarrow(\ldots,h,j,k).
$$

实现把每个 predecessor 的全部 count 加到对应 next state。不同 predecessor
prefix 互斥，且所有合法 transition 都被枚举，所以求和既不遗漏也不重复。

由路径双射，对所有 terminal state 的 count 求和等于固定 $m$ 的 threat-set
大小。按 terminal 的 $(i,d)$、$m$ 和 $\max(i,d)$ 分桶并求和，分别得到三个
精确 histogram。跨 $m$ 的 boundary tuple 不可能相同，因此继续求和仍不
重复。

## 5. 最小 hit DP 不变量

评分阶段才读取 $q$。对第 $\ell$ 层状态 $(h,j,i)$，定义部分 hit：

$$
G_\ell
=
\sum_{t=1}^{\ell-1}
q(b_{t-1},b_t,b_{t+1}).
$$

首层尚无相邻 unit pair，故 `best_hits=0`，与 $G_1=0$ 一致。

假设 predecessor cell 保存到达该 state 的最小 $G_\ell$。转移到新边界 $k$
时，唯一新增项是：

$$
q(h,j,k).
$$

实现对所有进入同一 next state 的 predecessor 取整数最小值，因此得到该
state 的最小 $G_{\ell+1}$。归纳后，terminal cell 保存除最后一条 edge 外的
最小 hit；加上：

$$
q(b_{m-1},b_m,L)
$$

恰得完整 $G(B)$。

固定 $m$ 时：

$$
D(H,m)=\frac{4H-m}{\sqrt{3m}}
$$

对整数 $H$ 严格单调递增，所以最小 hit path 正是固定 $m$ 的最小 score
path。

## 6. 跨 edge count exact comparator

令 $A=4H-m$。常数 $1/\sqrt3$ 不影响顺序。

- $A$ 异号时，负数小于零，零小于正数；
- 两者同正时，平方保持顺序：

$$
\frac{A_1}{\sqrt{m_1}}<
\frac{A_2}{\sqrt{m_2}}
\iff
A_1^2m_2<A_2^2m_1;
$$

- 两者同负时，绝对值更大的数更小，因此上述交叉乘积方向反转；
- 交叉乘积相等时，两个 score 精确相等。

`compare_exact_scores` 只执行整数符号与乘法。Python integer 无固定宽度溢出。
报告 float 不进入 argmin、tie 或 decision。

## 7. Canonical witness

同一 DP state、同一最小部分 hit 下，未来合法 transition 与新增 hit 只依赖
state，不依赖更早 prefix，因此可以丢弃非 canonical tied prefix。

首层按 boundary value 排名，等价于 prefix 字典序。若第 $\ell$ 层
`path_rank` 等于 prefix 字典序，则第 $\ell+1$ 层按：

```text
(predecessor_rank, new_boundary)
```

排序，恰等于把等长 prefix 追加一个整数后的字典序。归纳可知每层 tied path
保留字典序最小 prefix。

terminal 和跨 $m$ 候选最终统一按：

1. exact score；
2. operation cost；
3. insertions；
4. deletions；
5. edge count；
6. boundary tuple；

比较。因此返回 witness 是冻结全序下唯一 minimizer。

## 8. Score-blind topology

`_solve_dp` 在所有 `_build_topology` 完成前保持
`callbacks.scoring_started=False`。该阶段只允许调用 `span_allowed`；
`pair_hit` 若被调用会立即返回
`INVALID_OR_INCOMPLETE/SCORE_ACCESS_DURING_CONSTRUCTION`。

全部 topology、terminal 和 counts 冻结后才把 phase 切换为 scoring。结果
同时断言并报告：

```text
score_access_count_during_construction = 0
```

因此任何 hit 值都不能改变 candidate universe、state、transition、terminal
或 threat-set histogram。

## 9. Fixed-N reduction

`exact_fixed_count_reduction_certificate` 只构造 $m=m_0$。此时：

$$
d=m_0-m_0+i=i,
$$

所以预算：

$$
\max(i,d)\le b
$$

严格化为：

$$
i\le b.
$$

这与既有 fixed-count relocation DP 的成员定义相同。两者使用相同 span
legality 和 pair hit；固定 $m$ 时又都最小化 hit count，并按 moves 后的
boundary tuple 打破 tie。因此 minimum hits、score、witness、threat-set
size、move histogram 和 strict decision 必须一致。WP2 的 1,000 个 reduction
实例逐例验证了该推论。

## 10. Oracle 独立性

`brute_force_variable_n_pairwise_certificate` 不读取 DP layer、state、
transition、predecessor 或 count。它按 edge count 和
`itertools.combinations` 直接枚举 boundary tuple，独立过滤 operation budget
与全部 spans，再直接求和 pair hits。

oracle 与 DP 只共享输入类型、score 的数学定义和冻结 canonical 全序。故两者
在 7,000 个实例上的逐字段一致，为路径双射、递推、计数和 tie 实现提供独立
可执行证据。
