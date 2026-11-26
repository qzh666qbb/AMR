# WP1 v2 SemStamp Refined-Atom 威胁模型

版本：v1.0  
日期：2026-10-08  
状态：**冻结，等待 2x3,000 model-free 审计裁决。**

## 1. 研究对象

本项目认证 SemStamp detector 对**固定原文字节上的 detector unitization
变化**的稳定性。攻击者只能改变 detector 接收的 unit boundary 集合：

- 不插入、删除、替换或移动字符；
- 不修改标点、空白、大小写或词序；
- 不执行释义或重新生成；
- 不声称覆盖 surface-edit sentence split/merge。

v2 与 v1 的唯一实质变化是：atom tape 必须先用冻结 NLTK 原句界细化，以
确保原 detector unitization 总能被 tape 精确表示。

## 2. 固定输入与原划分

每篇文档先冻结：

```text
raw_utf8_bytes
raw_utf8_sha256
```

strict UTF-8 decode 后，不执行 Unicode normalization、trim、空白折叠或
换行转换。

原划分使用 NLTK `3.8.1` English Punkt：

$$
P_0=(u_1,\ldots,u_{N_0}).
$$

对每个 $u_i$，从上一匹配终点开始选择第一个 exact substring。跳过的前缀、
unit 间切片和尾部切片必须为空或全为 Unicode whitespace。unit 必须非空且
等于自身 `.strip()`。任一条件失败均 fail closed。

## 3. Lexical spans 与 refined atoms

### 3.1 Lexical spans

先以 Python Unicode 正则 `\S+` 提取 maximal non-whitespace lexical spans：

$$
W(x)=(w_1,\ldots,w_K).
$$

每个 lexical span 保存 code-point 与 UTF-8 byte 半开区间及 payload SHA256。

### 3.2 Refinement cuts

令 $E_0$ 为全部已对齐 NLTK unit 的 start/end code-point offset。对每个
lexical span $w_k=[s_k,e_k)$，cut 集合为：

$$
R_k=\{s_k,e_k\}\cup\{p\in E_0:s_k<p<e_k\}.
$$

按 $R_k$ 的升序相邻位置切分 $w_k$，得到非空 refined atoms：

$$
A_2(x)=(a_1,\ldots,a_L).
$$

因此：

- 每个 refined atom 完全位于一个 lexical span 内；
- atom payload 和顺序固定；
- 所有 cut 都来自 lexical endpoint 或 NLTK unit endpoint；
- 不新增、删除或移动任何原文字节；
- 若 NLTK 边界位于 `\S+` 内部，该位置成为两个 refined atoms 间的零字节
  gap。

refinement 依赖公开、冻结、score-blind 的原 detector unitization，不依赖
模型 embedding、密钥或 detector outcome。

## 4. 原边界与候选边界

每个 $u_i$ 的 start/end 必须落在 refined-atom 边界。非末 unit 的 atom
终点构成：

$$
B_0=(b_1,\ldots,b_{N_0-1}).
$$

候选内部边界全集为：

$$
G_2(x)=\{1,\ldots,L-1\}.
$$

对任意 $g\in G_2(x)$，gap bytes 定义为 $a_g$ 末字节至 $a_{g+1}$ 首字节
之间的原始连续切片，并满足且只能满足以下二者之一：

1. gap 非空且 strict UTF-8 decode 后 `.isspace()` 为真；
2. gap 为空且 $g\in B_0$。

禁止产生不属于 $B_0$ 的零字节 candidate gap。

## 5. Renderer

对严格递增边界集合 $B\subseteq G_2(x)$，unit `[start,end)` 是从首 atom
首字节到末 atom 末字节的原文连续切片：

```text
raw_utf8_bytes[
    atom_byte_start[start]:
    atom_byte_end[end - 1]
]
```

- 未选 gap 保留在 unit 内；
- selected gap 作为 separator sidecar，可为原始 whitespace 或零字节；
- 首尾 whitespace 作为 outer-gap sidecar；
- 按原顺序拼接 sidecar 与 units 必须逐字节恢复 raw bytes；
- `render(B0)` 必须逐 unit、逐字节等于 $P_0$。

renderer 不调用第二个 segmenter，也不读取 detector 输出。

## 6. 合法划分与操作预算

`legal(x,B)` 当且仅当：

1. $B$ 严格递增、无重复且属于 $G_2(x)$；
2. $|B|\ge1$，因此 SemStamp 至少有一条 pair edge；
3. 每个 unit 至少包含一个 refined atom；
4. byte reconstruction invariant 通过；
5. 每个 unit 使用冻结 MPNet tokenizer、`add_special_tokens=True`、
   `truncation=False` 时 token count 不超过 `512`；
6. tokenizer 返回有限、非空 `input_ids`；
7. 对 $B_0$，renderer 与 NLTK units exact equal。

定义：

$$
i(B)=|B\setminus B_0|,
\qquad
d(B)=|B_0\setminus B|,
$$

$$
c(B,B_0)=\max(i(B),d(B)).
$$

半径 $b$ 的 threat set 为：

$$
\mathcal U_b^{(2)}(x)
=
\left\{
B\subseteq G_2(x):
\operatorname{legal}(x,B)
\land c(B,B_0)\le b
\right\}.
$$

主半径仍为 $b=1$，精确包含 identity、一次 insertion、一次 deletion 和
一次 relocation。半径 2、3 只作次要分析。

## 7. Score-blind construction

允许读取：

- raw bytes 与 SHA256；
- NLTK `3.8.1` 原划分及其 exact offsets；
- lexical/refined atom 与 gap offsets；
- tokenizer token count；
- 半径、边界集合和机械 legality。

禁止读取：

- SBERT embedding 或 LSH region；
- secret relation/mask；
- hit、clean score、worst-case score；
- threshold、label 或 certificate outcome。

必须输出：

```text
topology_sha256
legality_sha256
score_access_count_during_construction = 0
```

## 8. Detector 与 certificate

detector statistic 与 v1 数学定义不变。若划分 $B$ 有 $m(B)=|B|$ 条边和
$G(B)$ 个 hit：

$$
D(B)
=
\frac{G(B)-0.25m(B)}
{\sqrt{0.25(1-0.25)m(B)}}.
$$

exact certificate 为：

$$
C_b^{(2)}(x)
=
\min_{B\in\mathcal U_b^{(2)}(x)}D(B).
$$

由于 refined tape 改变了 $L$、$G(x)$、span 和 pair-hash identity，v1 WP2
correctness 不能自动继承。v2 必须重新完成 oracle、fixed-$N$ reduction、
witness、tie 和 replay 测试。

## 9. Calibration 与主张边界

每个半径仍需在独立 calibration null 的同一 exact statistic
$C_b^{(2)}$ 上单独校准，并严格使用：

$$
\operatorname{detect}_b(x)
=
\mathbf 1[C_b^{(2)}(x)>\tau_b].
$$

本版本最终最多允许声明：

> 对固定 raw UTF-8 bytes、冻结 NLTK baseline、refined-atom tape、
> renderer、native legality 和 $\mathcal U_b^{(2)}(x)$ 中全部 detector
> unitizations，SemStamp score 均严格高于半径特异阈值。

不得声明对任意自然语言分句、改标点、释义、插删词或来源证明鲁棒。
