# WP1 v2 Admissible Resegmentation Contract

版本：v1.0  
日期：2026-10-08  
依赖：`THREAT_MODEL.md`

## 1. 索引与编码

所有 code-point、byte 和 atom span 使用零基半开区间。若 refined atom 数为
$L$：

```text
atom indices:       0, 1, ..., L-1
unit atom span:     [start, end), 0 <= start < end <= L
internal boundary:  g, 1 <= g <= L-1
```

边界 tuple 必须严格递增。所有 digest 使用 key-sorted、无多余空白、
`ensure_ascii=true`、`allow_nan=false` 的 canonical JSON。

## 2. 机械构造

输入只接受 bytes：

1. strict UTF-8 decode；
2. 调用一次冻结 `sent_tokenize(decoded_text)`；
3. 从 cursor 开始对每个 unit 做第一个 exact match；
4. 验证所有 skipped slice 为空或 `.isspace()`；
5. 用 `re.finditer(r"\S+")` 构造 lexical spans；
6. 收集所有 aligned unit start/end；
7. 在每个 lexical span 内按这些 endpoint 细化；
8. 建立 refined atom start/end 到 atom index 的映射；
9. 将每个 NLTK unit 映射为连续 atom span；
10. 从非末 unit 的 atom end 生成 $B_0$；
11. 验证 gap、render 和 reconstruction 不变量。

禁止用标点规则、正则分句或模糊匹配修正 NLTK 输出。

## 3. Refined atom 唯一性

对 lexical span $[s,e)$，令内部 cut 为所有满足 $s<p<e$ 的 NLTK unit
endpoint。refined atom 必须且只能是排序后的：

```text
(s, *internal_cuts, e)
```

中每对相邻位置定义的 slice。

要求：

- 每个 slice 非空；
- 每个 slice 满足 `re.fullmatch(r"\S+", slice)`；
- 每个 cut 是 Unicode code-point boundary；
- 同一 cut 去重；
- 不允许添加启发式 cut；
- lexical spans 与 refined atoms 都按原文顺序编号。

## 4. Gap 分类

对 boundary `g`：

```text
gap = raw[
    atoms[g - 1].byte_end:
    atoms[g].byte_start
]
```

合法 gap 分类为：

| 类型 | 条件 | 是否必须属于 $B_0$ |
|---|---|---|
| whitespace gap | `len(gap)>0` 且 decode 后 `.isspace()` | 否 |
| refinement gap | `len(gap)==0` | 是 |

其他情况一律 `INVALID_OR_INCOMPLETE`。特别地，不能为了扩大候选全集在普通
atom 内部人为创建零字节 gap。

## 5. Renderer

给定：

```text
B = (b1, ..., bs)
endpoints = (0, *B, L)
```

unit `[start,end)` 固定为：

```text
raw[
    atoms[start].byte_start:
    atoms[end - 1].byte_end
]
```

重建必须满足：

```text
prefix_gap
+ unit_0 + gap_at_b1
+ unit_1 + gap_at_b2
+ ...
+ unit_s
+ suffix_gap
== raw
```

这里 `+` 是 byte concatenation，零字节 gap 仍作为有身份的 sidecar 参与
边界顺序，但不改变拼接结果。

## 6. Candidate universe 与 legality

若 $L\ge2$：

$$
G_2(x)=(1,\ldots,L-1).
$$

`span_legal(start,end)` 要求：

```text
0 <= start < end <= L
render_unit(start, end) is nonempty strict UTF-8
native_token_count(render_unit(start, end)) <= 512
```

native tokenizer 参数固定为：

```text
add_special_tokens=True
truncation=False
return_attention_mask=False
return_token_type_ids=False
```

partition legality 为：

$$
\operatorname{legal}(B)
\Longleftrightarrow
|B|\ge1
\land B\subseteq G_2(x)
\land B\text{ strictly increasing}
\land\bigwedge_{[s,e)\in P(B)}\operatorname{span\_legal}(s,e).
$$

WP1 的 model-free audit 只验证 $B_0$ 的结构与继承的 v17 native legality。
所有 candidate span 的 tokenizer legality、digest 与缓存必须在 v2 WP2/WP3
另行冻结，不能由 WP1 假装已经计算。

## 7. 距离、类别与 variable-N

```text
inserted = sorted(B - B0)
deleted  = sorted(B0 - B)
i = len(inserted)
d = len(deleted)
cost = max(i, d)
```

半径 $b$ 的成员判定：

```text
admissible(B, b) = legal(B) and max(i, d) <= b
```

半径 1 的四类仍为：

| 类别 | $i$ | $d$ | edge count |
|---|---:|---:|---:|
| identity | 0 | 0 | $m_0$ |
| insertion | 1 | 0 | $m_0+1$ |
| deletion | 0 | 1 | $m_0-1$ |
| relocation | 1 | 1 | $m_0$ |

其中 $m_0=|B_0|$。对固定最终 edge count $m$：

$$
d=m_0-m+i.
$$

v1 的按 $m$ 分层 exact DP 形式仍适用，但必须在 v2 refined topology 上重做
correctness，不得直接继承旧测试裁决。

## 8. Canonical evidence

每行至少公开：

```text
raw_utf8_sha256
raw_utf8_bytes
lexical_span_count
atom_count
refinement_count
zero_byte_gap_count
zero_byte_gaps_all_original
zero_byte_gap_boundaries_sha256
unit_count
original_boundaries
refinement_cuts_sha256
original_units_sha256
gap_table_sha256
topology_sha256
byte_reconstruction_sha256
score_access_count_during_construction
```

不得公开 raw text、unit text 或 atom payload。payload 只进入 SHA256。

## 9. 失败码

| code | 含义 |
|---|---|
| `INVALID_UTF8` | strict UTF-8 decode 失败 |
| `P0_SEGMENTATION_INVALID` | NLTK 少于两个 unit |
| `P0_ALIGNMENT_FAILED` | unit 无法顺序 exact alignment |
| `REFINEMENT_INVALID` | refinement 产生空或 whitespace atom |
| `INSUFFICIENT_ATOMS` | refined atom 少于两个 |
| `NON_WHITESPACE_ATOM_GAP` | 非空 gap 不是纯 whitespace |
| `UNAUTHORIZED_ZERO_BYTE_GAP` | 零字节 gap 不属于 $B_0$ |
| `P0_RENDER_MISMATCH` | `render(B0)` 或 raw reconstruction 失败 |
| `TOPOLOGY_NONDETERMINISTIC` | 两次 replay 不一致 |
| `SCORE_ACCESS_DURING_CONSTRUCTION` | score-blind 合同被破坏 |

这些错误均 fail closed，不得改写为 `NOT_CERTIFIED`。
