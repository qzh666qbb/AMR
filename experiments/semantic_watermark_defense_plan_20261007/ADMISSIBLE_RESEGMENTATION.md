# WP1 Admissible Resegmentation Contract

版本：v1.0  
日期：2026-10-08  
依赖：`THREAT_MODEL.md`

## 1. 目的

本合同把 `THREAT_MODEL.md` 的自然语言定义收紧为可机械实现的对象。任何实现
若不能从同一输入独立重建相同 atom、boundary universe、legality 和 threat
set digest，不得进入 WP2。

## 2. 索引约定

设原文有 $L$ 个 atom。所有 atom span 和 unit span 使用零基半开区间：

```text
atom indices:       0, 1, ..., L-1
unit atom span:     [start, end), 0 <= start < end <= L
internal boundary:  g, 1 <= g <= L-1
```

边界 $g$ 把 `[0, g)` 与 `[g, L)` 分开。边界集合必须编码为严格递增整数数组，
集合身份使用该数组的 canonical JSON SHA256。

## 3. 原文解析

### 3.1 UTF-8 与 offset

输入只接受 bytes。步骤固定为：

1. 以 strict UTF-8 解码；
2. 在 Unicode string 上用 `re.finditer(r"\S+")` 提取 atom；
3. 通过每个 code-point 前缀的 UTF-8 长度映射到 byte offset；
4. 保存 raw、atom payload list 和 offset table 的 SHA256；
5. 不执行任何 normalization。

同一 code-point 不能跨 atom 或 gap。每个相邻 atom 之间的 byte slice 必须：

```text
gap_bytes.decode("utf-8").isspace() is True
```

否则 fail closed。

### 3.2 原划分对齐

`sent_tokenize` 只调用一次。对每个返回 unit：

```text
match_start = decoded_text.find(unit, cursor)
```

并要求：

- `match_start >= 0`；
- `decoded_text[cursor:match_start]` 全为 whitespace；
- unit 非空且等于其自身 `.strip()`；
- match start/end 恰好落在 atom start/end；
- 更新 `cursor = match_end`。

全部 unit 完成后，尾部也必须全为 whitespace。由每个非末 unit 最后一个 atom
之后的累计 atom 数构成 $B_0$。

最终强制：

```text
render(B0) == tuple(sent_tokenize(decoded_text))
```

逐字符串、逐 UTF-8 byte 比较，不使用 Unicode 等价或容差。

## 4. Renderer 的唯一语义

给定边界：

```text
B = (b1, ..., bs)
endpoints = (0, *B, L)
```

unit `[start,end)` 的 byte slice 固定为：

```text
raw_utf8_bytes[
    atom_byte_start[start]:
    atom_byte_end[end - 1]
]
```

不存在 `.strip()`、空白折叠或标点规则。选择为边界的 atom gap 不进入 unit，
但仍保留在 reconstruction sidecar 中。

实现必须验证：

```text
prefix_gap
+ unit_0 + gap_at_b1
+ unit_1 + gap_at_b2
+ ...
+ unit_s
+ suffix_gap
== raw_utf8_bytes
```

该等式中的 `+` 是 byte concatenation。

## 5. Candidate boundary universe

若 $L\ge2$：

$$
G(x)=(1,\ldots,L-1).
$$

若 $L<2$，输入无有效 pairwise threat set，返回
`INVALID_OR_INCOMPLETE/INSUFFICIENT_ATOMS`。

禁止：

- 只保留标点附近边界；
- 按 atom 数或 unit 数做数据驱动截断；
- 按 embedding、region、hit 或 score 预筛；
- 因运行时间删除远距离 relocation；
- 将边界位置解释为字符插入点并修改原文。

## 6. Native legality

### 6.1 Span-local predicate

对任意 atom span `[start,end)`：

```text
span_legal(start, end) =
    0 <= start < end <= L
    and render_unit(start, end) is nonempty UTF-8
    and native_token_count(render_unit(start, end)) <= 512
```

`native_token_count` 必须使用冻结 SemStamp MPNet tokenizer：

```text
add_special_tokens=True
truncation=False
return_attention_mask=False
return_token_type_ids=False
```

tokenizer exception、空 `input_ids`、溢出或隐式 truncation 都返回非法，不得
回退到 atom-count proxy。

### 6.2 Partition predicate

$$
\operatorname{legal}(B)
\Longleftrightarrow
\left[
|B|\ge1
\right]
\land
\left[
B\subseteq G(x)
\right]
\land
\left[
\text{$B$ strictly increasing}
\right]
\land
\bigwedge_{[s,e)\in P(B)}
\operatorname{span\_legal}(s,e).
$$

`|B|>=1` 保证至少一条 SemStamp edge，避免零分母。不存在额外的最短句法、
标点或语言模型质量门。

## 7. 距离与操作类型

定义：

```text
inserted = sorted(B - B0)
deleted  = sorted(B0 - B)
i = len(inserted)
d = len(deleted)
cost = max(i, d)
```

最小操作序列的规范化表示为：

1. 将 `deleted[:min(i,d)]` 与 `inserted[:min(i,d)]` 按索引配对为 relocation；
2. 剩余 inserted 为 insertion；
3. 剩余 deleted 为 deletion。

这个 operation list 只用于报告。threat-set 成员身份由最终 $B$ 决定，不因另一
种操作配对方式重复计数。

半径 $b$ 的成员判定是：

```text
admissible(B, b) = legal(B) and max(i, d) <= b
```

不是：

- `i + d <= b`；
- 只允许 `i == d`；
- 只允许局部相邻移动；
- 恰好使用 `b` 次操作；
- 对每种操作序列重复计算同一个最终边界集合。

## 8. Variable-N 范围

令原始 edge count：

$$
m_0=|B_0|.
$$

半径 $b$ 下可能的最终 edge count 必定位于：

$$
\max(1,m_0-b)
\le
m
\le
m_0+b.
$$

但该区间只是必要条件。某个 $m$ 是否存在合法划分，仍由完整 boundary 和
native legality 判定。

对于固定 $m$ 和插入数 $i$：

$$
d=m_0-(m-i)=m_0-m+i.
$$

因此 fixed-$m$ DP 只需显式累计 $i$，终态即可机械恢复 $d$ 并检查：

$$
\max(i,m_0-m+i)\le b.
$$

当 $m=m_0$ 时，$d=i$，本合同严格退化为既有 fixed-count relocation
threat set。

## 9. 半径 1 的完整分类

主半径的合法成员必须且只能落入下表：

| 类别 | $i$ | $d$ | edge count |
|---|---:|---:|---:|
| identity | 0 | 0 | $m_0$ |
| insertion | 1 | 0 | $m_0+1$ |
| deletion | 0 | 1 | $m_0-1$ |
| relocation | 1 | 1 | $m_0$ |

若 $m_0=1$，deletion 会产生零 edge，因 detector statistic 无定义而非法；
其他三类仍按完整 legality 判断。

## 10. 例子

设：

```text
atoms = [A, B, C, D, E, F]
B0 = (2, 4)
```

则：

| B | i | d | cost | b=1 |
|---|---:|---:|---:|---|
| `(2,4)` | 0 | 0 | 0 | admissible |
| `(1,2,4)` | 1 | 0 | 1 | admissible insertion |
| `(2,)` | 0 | 1 | 1 | admissible deletion if spans legal |
| `(1,4)` | 1 | 1 | 1 | admissible relocation |
| `(1,3,4)` | 2 | 1 | 2 | excluded |
| `(1,3)` | 2 | 2 | 2 | excluded |

这里没有任何字符或标点发生变化。

## 11. Enumeration 与 digest

小实例 oracle 按以下顺序枚举：

1. final edge count $m$ 升序；
2. `itertools.combinations(G, m)` 字典序；
3. 过滤 operation cost；
4. 过滤 legality。

完整 threat-set digest 输入为每个合法成员的：

```text
{
  "boundaries": [...],
  "edge_count": m,
  "insertions": i,
  "deletions": d,
  "operation_cost": max(i, d)
}
```

使用 key-sorted、无多余空白的 UTF-8 JSON Lines，并按上述顺序计算 SHA256。
正式规模 DP 不要求物化全部成员，但小实例 DP 与 oracle 必须得到相同成员数、
按 $(i,d)$ 的 histogram 和 canonical witness。

## 12. 失败码

至少冻结以下失败码：

| code | 含义 |
|---|---|
| `INVALID_UTF8` | 原文字节不能 strict UTF-8 解码 |
| `INSUFFICIENT_ATOMS` | 少于两个 atom |
| `P0_SEGMENTATION_INVALID` | 官方原划分少于两个 unit |
| `P0_ALIGNMENT_FAILED` | NLTK unit 不能与原文逐字节顺序对齐 |
| `P0_RENDER_MISMATCH` | renderer 不能逐 unit 恢复官方 P0 |
| `P0_NATIVE_ILLEGAL` | 原划分存在超过 tokenizer 上限的 unit |
| `TOKENIZER_FAILURE` | tokenizer 异常或出现隐式截断 |
| `EMPTY_THREAT_SET` | 声明半径没有合法成员 |
| `SCORE_ACCESS_DURING_CONSTRUCTION` | score-blind 合同被破坏 |
| `TOPOLOGY_NONDETERMINISTIC` | 两次 topology replay 不一致 |

这些终态均不得改写为 `NOT_CERTIFIED`。

