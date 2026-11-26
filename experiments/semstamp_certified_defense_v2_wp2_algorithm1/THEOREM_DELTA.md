# Refined-Atom Variable-N Theorem Delta

版本：v2.0  
日期：2026-10-08  
依赖：v1 `THEOREM_NOTE.md`

## 1. 保留的定理

v2 不改变 v1 exact DP 的组合对象。给定 atom count $L$、原边界 $B_0$、
半径 $b$、span-local legality 和 binary pair hit，v1 已证明 solver 返回：

$$
\min_{B\in\mathcal U_b}
\frac{4G(B)-|B|}{\sqrt{3|B|}},
$$

并返回冻结全序下唯一的 canonical witness 以及精确 threat-set histogram。

v2 的新增问题是：refinement 可能在相邻 atom 间产生零字节 gap。必须证明该
表示不会改变上述边界集合数学，并在进入 v1 core 前机械拒绝未授权 topology。

## 2. Gap metadata 合法性

对 $L$ 个 refined atoms，定义：

$$
g=(g_1,\ldots,g_{L-1}),
$$

其中 $g_j$ 是 atom $j$ 与 $j+1$ 之间的原始 byte 数。v2 wrapper 接受输入
当且仅当：

1. `len(g) = L - 1`；
2. 每个 $g_j$ 是非 bool 的整数；
3. 每个 $g_j\ge0$；
4. $g_j=0$ 时 $j\in B_0$。

这些检查只读取结构 metadata，且严格先于 legality 和 score callback。

renderer bridge 额外从 raw-byte document 独立导出 $g$，检查非空 gap 解码后
全为 whitespace，并验证全部零 gap 都属于 $B_0$。

## 3. 零 gap 不折叠边界

atom 是按非空 byte span 定义的有序对象。即使 $g_j=0$，atom $j$ 和
$j+1$ 仍具有不同、相邻且非空的 byte span，因此 $j$ 仍是唯一 internal
atom gap。

候选 partition 由边界集合：

$$
B\subseteq\{1,\ldots,L-1\}
$$

唯一确定。渲染时：

- 若 $j\in B$，gap $g_j$ 进入 boundary sidecar；
- 若 $j\notin B$，同一 gap 保留在合并后的 unit 内。

当 $g_j=0$ 时，两种情况都添加零个 byte，但 detector unit list 不同。故不能
按 raw-byte concatenation 结果把两个 partition 视为同一成员，也不能折叠
boundary index。

## 4. Threat-set 等价

v2 wrapper 把已验证的：

```text
atom_count
original_boundaries
radius
span_allowed
pair_hit
threshold
```

逐字段映射到 v1 `VariableNPairwiseProblem`。gap lengths 不参与 boundary
membership、operation cost、legality 或 pair score。

因此，对每个通过 metadata validator 的 v2 输入，v2 与映射后的 v1 core
具有同一个：

$$
\mathcal U_b,\quad G(B),\quad D(B),
$$

以及同一个 canonical 全序。v1 的 exactness、histogram 和 fixed-`N`
reduction 定理逐实例成立。

## 5. 新增 fail-closed 保证

如果 topology metadata 不满足第 2 节，v2 wrapper 在构造 v1 problem 前返回
稳定错误码：

| 条件 | 错误码 |
|---|---|
| gap tuple 长度不等于 $L-1$ | `REFINED_GAP_COUNT_MISMATCH` |
| gap length 非整数或为 bool | `INVALID_GAP_BYTE_LENGTH` |
| gap length 为负 | `INVALID_GAP_BYTE_LENGTH` |
| 零 gap 不属于 $B_0$ | `UNAUTHORIZED_ZERO_BYTE_GAP` |
| bridge 非空 gap 不是 whitespace | `NONWHITESPACE_REFINED_GAP` |

由于 callback 尚未移交给 v1 core，上述失败态的：

```text
span_allowed_calls = 0
pair_hit_calls = 0
```

## 6. Replay 绑定

v2 semantic payload 在 v1 结果之外绑定：

- `gap_byte_lengths`；
- `zero_byte_gap_boundaries`；
- 上述两者的 canonical SHA256。

因此两个 topology 即使产生相同 score 和 witness，只要 gap metadata 不同，
其 replay digest 也不同。DP 与 oracle 必须在同一 metadata 上逐字段一致。

## 7. 证明边界

该 delta 只证明：

- 合法 refined topology 到 v1 exact core 的保真映射；
- zero-byte $B_0$ gap 不破坏 boundary-set 组合数学；
- metadata 错误在 callback 前 fail closed。

它不证明：

- 真实 detector adapter、tokenizer 或 score 正确；
- 任意自然语言分句的完备性；
- 正式规模资源可行性；
- detector health、FPR、TPR 或防御收益。
