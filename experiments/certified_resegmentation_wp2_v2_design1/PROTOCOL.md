# Certified Resegmentation WP2-v2 Design Audit Protocol

日期：2026-09-22

状态：**在读取 WP2-v2 row-level 结果前冻结。**

本目录是独立的新协议设计审计，不修改
`certified_resegmentation_wp2_eligibility1` 的 Stop / No-Go 结论。本轮只
允许读取冻结 Arrow 文本、官方 NLTK 分句结果、冻结 tokenizer 配置与
tokenizer 输出；禁止加载模型权重、调用 detector、读取 detector score、
生成文本或调用外部 API。

## 1. 审计问题

WP2-v1 的资格流失包含两个正交接口选择：

1. list 字段的 unit 必须等于自身 `.strip()`；
2. 每个 unit 必须含 `5--35` 个 `\S+` atom。

WP2-v2 检查能否用 detector 原生输入能力替代这两个人为条件，同时保留身份、
原始 unit 数、atom 字节与顺序以及官方 `k=0` 语义。不得在看到任何 detector
分数后调整规则。

## 2. 冻结身份

沿用 WP2-v1 的两套系统、数据 revision、raw-value 哈希、去重、positive/null
overlap 排除和 `20%/40%/remainder` null split。禁止补样、重排或从其他数据
目录增加身份。

最低资格门保持不变：

- 每系统 certificate calibration `>=399`；
- 每系统 independent test `>=400`；
- 每系统 positive `>=200`；
- SimMark detector fit `>=200`。

## 3. P0 合同

字符串字段仍只调用对应系统冻结版本的 `nltk.sent_tokenize` 一次。

### 3.1 strict P0

复现 v1：每个 unit 非空、含至少一个 `\S+` atom，且
`unit == unit.strip()`。

### 3.2 lossless P0

- 字符串字段与 strict P0 相同；
- list 字段必须只含字符串；每个元素的 `.strip()` 非空且含至少一个
  `\S+` atom，但允许边缘空白；
- 原始 list 元素、其 UTF-8 字节及边界位置必须单独保存，未来 adapter 的
  `k=0` 必须逐元素返回原始 list，不能通过 `.strip()` 假装等价；
- flatten 后相邻 atom 之间必须存在至少一个原始 whitespace byte。若两个
  list 元素在边界处会把相邻 atom 直接粘连，则以
  `missing_cross_unit_whitespace` 排除；
- 移动边界时只能重分配既有 whitespace；不得增加、删除或替换非 whitespace
  字节。非原始边界使用 right-attribution，即 gap whitespace 归入右侧
  unit；保留的原始 list 边界仍按原始左右元素恢复。

该合同是 list-byte-lossless 的 unitization 合同。它不把 trim 后文本冒充
官方 P0，也不声称恢复字符串字段中已被 NLTK 丢弃的原始间隔。

## 4. 长度合同

### 4.1 legacy `5--35`

逐 unit 使用 `\S+` 计数并复现 v1，仅用于归因。

### 4.2 native context

每个 unit 至少含一个 `\S+` atom，不设人为 atom 上限。用冻结 tokenizer
计算官方预处理后的**未截断**输入长度：

- SemStamp：`AbeHou/SemStamp-c4-sbert` 的 MPNet tokenizer，包含 special
  tokens；
- SimMark：`hkunlp/instructor-large` 的 T5 tokenizer，输入为
  `Represent the sentence for cosine similarity:` 与官方 `fix_space=True`
  unit 的直接拼接，包含 special tokens；
- 两套冻结配置的上限均为 512 tokens；
- P0 的每个 unit 必须不超过 512 tokens；
- 未来 threat set 中也只允许不超过 512 tokens 的 candidate unit，禁止
  依赖静默 truncation。

tokenizer 只能从已校验的本地 snapshot 离线加载。加载 tokenizer 不计为
model load，但必须记录 tokenizer 文件 SHA 和调用次数。

## 5. 冻结候选

| ID | P0 | unit 长度 | 用途 |
|---|---|---|---|
| `V1_STRICT_5_35` | strict | `5--35` atoms | v1 重放 |
| `W_LOSSLESS_5_35` | lossless | `5--35` atoms | 空白因素归因 |
| `L_STRICT_NATIVE_512` | strict | native context | 长度因素归因 |
| `V2_LOSSLESS_NATIVE_512` | lossless | native context | **唯一主候选** |

四个候选同时计算，但只能用
`V2_LOSSLESS_NATIVE_512` 作 WP2-v2 Go/No-Go。不得因主候选失败而改用另一个
候选，也不得从结果反推 atom 阈值。

## 6. 零分数输出

每个系统、role、cohort 至少保存：

- 四候选资格状态和不互斥排除码；
- raw/P0 类型、unit 数、atom 数；
- unit atom 与未截断 native-token 长度的 min/max；
- list 边缘空白和跨 unit 粘连计数；
- identity hash 和 canonical/list-layout hash，不保存正文；
- `model_loads=0`、`detector_calls=0`、`score_reads=0`。

汇总报告四候选的交集、差集、cohort 资格数及分位数。两次独立重放的 row
manifest 必须逐字节一致。

## 7. 复杂度代理与裁决

对主候选记录：

$$
N_{\mathrm{threat}}(k)=
\sum_{r=0}^{k}
\binom{m-1}{r}\binom{n-m}{r},
$$

其中 $n$ 是 atom 数、$m$ 是固定 unit 数；这是只要求每 unit 至少一个 atom、
尚未施加 native-token span 门时的上界。另记录 eager adjacent-pair lattice
上界 $\binom{n+1}{3}$。

若主候选通过全部资格门，则本设计审计裁为 **Eligibility-Go**，但只解锁：

1. lossless adapter 的独立 oracle 与官方 `k=0` 等价设计；
2. native-token span 可行性实现；
3. 利用小半径 `k<=3` 的 sparse/lazy pair-score DP。

任一 eager pair 上界超过 50,000,000 时，现有全量
`build_pair_scores` 路径明确为 No-Go；必须先完成 sparse 算法证明和合成规模
测试。Eligibility-Go 不授权模型加载或 detector 调用。

若主候选任一冻结资格门失败，则 WP2-v2 方向 Stop。若 tokenizer provenance、
重放或无分数 attestation 失败，也立即 Stop。
