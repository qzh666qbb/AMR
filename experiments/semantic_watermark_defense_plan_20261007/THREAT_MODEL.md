# WP1 SemStamp 重分句威胁模型

版本：v1.0  
日期：2026-10-08  
状态：**已冻结；WP1 Go，但不自动授权 WP2 或任何模型计算。**

## 1. 研究对象

本项目认证的是 SemStamp detector 对**固定原文字节上的 detector
unitization 变化**的稳定性。

给定原始 UTF-8 字节串 $x$、冻结原划分 $B_0$ 和半径 $b$，证书只回答：

> 在本文件声明的全部合法 unit boundary 集合中，SemStamp detector 的最坏
> 分数是否仍严格高于同一最坏统计量校准出的阈值。

这里的 insertion、deletion 和 relocation 都是**边界操作**，不是字符操作：

- 不插入、删除、替换或移动字符；
- 不移动标点；
- 不改词、词序、大小写或空白字节；
- 不重新调用自然语言生成器或释义器；
- 不声称覆盖 surface-edit sentence split/merge。

为避免术语混淆，论文正文应优先称其为
`fixed-byte detector-unitization lattice`。只有同时披露上述限制时，才可简称
`resegmentation lattice`。

## 2. 固定输入身份

### 2.1 原文字节

每篇文档先冻结：

```text
raw_utf8_bytes
raw_utf8_sha256
```

要求：

1. 字节串可严格解码为 UTF-8；
2. 后续所有阶段使用同一字节串和 SHA256；
3. 不执行 Unicode normalization、trim、换行转换或标点修复；
4. 公开产物只保存 SHA256，不保存无再分发权限的原文。

### 2.2 原始 detector unitization

原划分使用冻结的 NLTK `3.8.1` English Punkt
`sent_tokenize(decoded_text)`，记为：

$$
P_0=(u_1,\ldots,u_{N_0}).
$$

必须通过确定性的顺序对齐恢复每个 $u_i$ 在原文中的唯一使用位置：

1. 从上一个匹配终点开始，选择第一个与 $u_i$ 字节完全相等的子串；
2. 跳过的前缀、相邻 unit 之间和末尾未消费部分必须全为 Unicode
   whitespace；
3. 每个 $u_i$ 必须从一个 atom 起点开始并在一个 atom 终点结束；
4. 重新渲染 $B_0$ 必须逐 unit、逐字节等于 $P_0$；
5. 任一条件失败，文档终态为 `INVALID_OR_INCOMPLETE`，不得修正文案后继续。

该对齐规则处理重复句子时仍是确定的，因为始终选择当前 cursor 之后的第一个
精确匹配。

## 3. Atom tape 与 renderer

### 3.1 Atom

在 UTF-8 解码后的原文上，atom 定义为 Python Unicode 语义下 maximal
non-whitespace span，即正则 `\S+` 的每个非重叠匹配。按原文顺序记为：

$$
A(x)=(a_1,\ldots,a_L).
$$

每个 atom 同时保存：

- Unicode code-point 半开区间；
- UTF-8 byte 半开区间；
- atom bytes 的 SHA256。

atom payload、顺序和字节在所有候选划分中固定。标点若与词相连，属于同一个
atom；本协议不拆开它，也不把它移动到相邻 atom。

### 3.2 Candidate boundary universe

候选内部边界全集为所有相邻 atom 之间的 gap：

$$
G(x)=\{1,\ldots,L-1\}.
$$

边界 $g$ 表示在 $a_g$ 与 $a_{g+1}$ 之间切分。由于 atom 是 maximal
non-whitespace span，对应的原文字节 gap 只含 whitespace，允许为空的情况
不存在；若实现观察到非 whitespace gap，立即 fail closed。

候选全集不按标点、句法、region、hit 或 detector score 筛选。自然性只在
后续 surface-realization audit 中报告，不能事后缩小认证集合。

### 3.3 Renderer

候选边界集合 $B\subseteq G(x)$ 严格升序。令：

$$
0=b_0<b_1<\cdots<b_s<b_{s+1}=L.
$$

第 $t$ 个 detector unit 是从 $a_{b_t+1}$ 的首字节到
$a_{b_{t+1}}$ 的末字节之间的原文连续子串。其性质是：

1. unit 内未选为边界的原始 whitespace gap 原样保留；
2. 被选为边界的 gap 作为 separator sidecar 保存，不进入左右 unit；
3. 原文首尾 whitespace 作为 outer-gap sidecar 保存；
4. `outer gaps + rendered units + selected separator gaps` 可逐字节重建 $x$；
5. renderer 不调用 sentence splitter，不读取 detector 输出。

因此，候选之间变化的是 detector 接收的 unit list，不是原文 $x$。

## 4. 合法划分

对任意 $B\subseteq G(x)$，`legal(x,B)` 当且仅当：

1. $B$ 严格递增且无重复；
2. unit 数 $N(B)=|B|+1\ge2$；
3. 每个 unit 至少包含一个 atom；
4. renderer 的 byte-reconstruction invariant 通过；
5. 每个 unit 使用冻结 MPNet tokenizer、`add_special_tokens=True`、
   `truncation=False` 时 token 数不超过 `512`；
6. tokenizer 返回有限、非空的 `input_ids`；
7. 对 $B_0$，renderer 输出与官方 $P_0$ 逐 unit、逐字节一致。

不设置历史 `5--35 atoms` 门，不按 detector score 排除跨度，不允许 tokenizer
静默截断。

原划分 $B_0$ 必须合法。否则该文档不进入 calibration、test 或 positive
主分析，所在工作包按冻结的完整分母规则 Stop，不能补样。

## 5. 边界操作与预算

对候选 $B$ 定义：

$$
i(B)=|B\setminus B_0|,
\qquad
d(B)=|B_0\setminus B|.
$$

其中：

- insertion：新增一个非原边界；
- deletion：删除一个原边界；
- relocation：删除一个原边界并新增一个非原边界，作为一个复合操作。

把一次 relocation 尽可能配对后，达到 $B$ 所需的最少操作数为：

$$
c(B,B_0)
=
\min(i,d)+|i-d|
=
\max(i,d).
$$

半径 $b$ 的完整 threat set 为：

$$
\mathcal U_b(x)
=
\left\{
B\subseteq G(x):
\operatorname{legal}(x,B)
\land
\max(i(B),d(B))\le b
\right\}.
$$

主半径固定为 $b=1$。因此 $\mathcal U_1$ 精确包含：

- identity：$i=0,d=0$；
- 一次 insertion：$i=1,d=0$；
- 一次 deletion：$i=0,d=1$；
- 一次 relocation：$i=1,d=1$。

$b=2,3$ 只作次要分析。它们使用同一公式，允许 insertion、deletion 和
relocation 的全部混合组合，不改成“恰好移动 $b$ 个边界”。

## 6. Score-blind construction

以下对象可以用于构造 threat set：

- raw bytes 与 SHA256；
- NLTK `3.8.1` 原划分；
- Unicode whitespace/atom offsets；
- 冻结 tokenizer 的 token count；
- 半径、边界集合和机械 legality predicate。

以下对象在 threat set 完全冻结前禁止读取：

- SBERT embedding 或 LSH region；
- secret relation/mask；
- hit、clean score、worst-case score；
- calibration threshold；
- null/positive label；
- candidate 的 certificate 结果。

实现必须分别输出：

```text
topology_sha256
legality_sha256
score_access_count_during_construction = 0
```

任何 score-dependent pruning 都使证书失效，终态为
`INVALID_OR_INCOMPLETE`。

## 7. Detector statistic

对合法划分 $B$，SemStamp 为每个 rendered unit 计算冻结的 8-way LSH
region $r_t$。相邻单位的 binary hit 为：

$$
q_t
=
\mathbf 1[r_{t+1}\in M(r_t)],
\qquad t=1,\ldots,m(B),
$$

其中：

$$
m(B)=N(B)-1=|B|,
\qquad
G(B)=\sum_{t=1}^{m(B)}q_t.
$$

冻结 $\lambda=0.25$，detector statistic 为：

$$
D(B)
=
\frac{G(B)-\lambda m(B)}
{\sqrt{\lambda(1-\lambda)m(B)}}.
$$

由于 insertion/deletion 会改变 $m(B)$，算法不得只在所有候选上最小化
$G(B)$。它必须保留最终 edge count，并精确计算：

$$
C_b(x)
=
\min_{B\in\mathcal U_b(x)}D(B).
$$

$b=0$ 必须满足：

$$
C_0(x)=D(B_0),
$$

且完整计算应满足半径单调性：

$$
C_0(x)\ge C_1(x)\ge C_2(x)\ge C_3(x).
$$

## 8. Calibration 与判定

每个半径分别在独立 calibration null 的同一 exact statistic $C_b$ 上校准。
固定 1,000 条 calibration null 时：

$$
\tau_b=C_{b,(951)},
$$

即升序第 951 个顺序统计量。判定严格使用：

$$
\operatorname{detect}_b(x)
=
\mathbf 1[C_b(x)>\tau_b].
$$

ties 留在 null 侧。禁止用 clean $D(B_0)$ 校准阈值后评估 $C_b$，也禁止用
approximate score 校准 exact statistic。

API 终态只有：

- `CERTIFIED_WATERMARKED`：完整 exact 计算且 $C_b>\tau_b$；
- `NOT_CERTIFIED`：完整 exact 计算且 $C_b\le\tau_b$；
- `INVALID_OR_INCOMPLETE`：输入、映射、legality、score、资源、witness 或
  replay 任一不完整。

`NOT_CERTIFIED` 不表示“确定无水印”。

## 9. 主张范围

证书允许声明：

> 对固定 raw UTF-8 bytes、冻结 NLTK baseline、atomization、renderer、
> native legality 和 $\mathcal U_b(x)$ 中的全部 detector unitizations，
> SemStamp score 均严格高于半径特异阈值。

证书不允许声明：

- 对任意自然语言分句方式鲁棒；
- 对改标点、释义、插词、删词或换序鲁棒；
- 对 surface-edit split/merge 鲁棒；
- 对任意 tokenizer、模型或密钥鲁棒；
- 原文来源得到密码学证明；
- 攻击者无法移除水印；
- `INVALID_OR_INCOMPLETE` 样本已认证。

## 10. 冻结参数

| 字段 | 冻结值 |
|---|---|
| primary radius | `1` |
| secondary radii | `0, 2, 3` |
| operation cost | `max(insertions, deletions)` |
| candidate boundaries | every internal atom gap |
| atom rule | Unicode regex `\S+` |
| original segmenter | NLTK `3.8.1` English Punkt |
| detector family | original context-dependent SemStamp |
| LSH dimension | `3` |
| region count | `8` |
| lambda | `0.25` |
| native tokenizer limit | `512`, including special tokens |
| decision | strict `score > threshold` |
| raw text mutation | forbidden |
| threat construction score access | forbidden |
