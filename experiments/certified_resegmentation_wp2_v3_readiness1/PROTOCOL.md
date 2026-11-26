# Certified Resegmentation WP2-v3 Readiness Protocol

日期：2026-09-22

状态：**在任何 WP2-v3 detector score 前冻结。**

本协议是在 WP2-v2 score-blind 设计审计之后制定的探索性新版本。它明确使用
了 v2 的文本资格统计，不能表述为 v2 前的预注册；但制定过程中仍未读取新的
detector score。WP2-v1 和 WP2-v2 的 Stop / No-Go 结论永久保持不变。

本轮只允许实现和验证 typed-list adapter、文本资格与选择偏差审计、
radius-aware sparse DP。模型加载、detector、gamma、generation、provider
API 和论文主端点计算均继续为 `0`。

## 1. 路线选择

v2 留下两条候选路线：

1. `STRICT_NATIVE_512`：SemStamp 仅保留 234/1,000 positive；
2. typed-list structural separator：保留 list 元素及结构边界语义，不因
   unit 边缘空白或边界两侧缺少 whitespace 排除。

WP2-v3 冻结第 2 条为唯一主路线，ID 为
`STRUCTURAL_SEPARATOR_NATIVE_512`。选择依据不是 detector 效果，而是：

- 官方输入本来就是 `str | list[str]` 的类型化接口，list 边界本身携带 unit
  分隔语义；
- `k=0` 必须逐元素、逐 UTF-8 字节返回原始 list；
- 不应因 Arrow 序列化中的边缘空白格式排除 76.6% 的 SemStamp positive；
- 所有非 whitespace atom 的字节、身份和顺序必须保持不变。

`STRICT_NATIVE_512` 只作为选择偏差对照。主路线失败时不得回退到 strict
路线。

## 2. Typed-list structural tape

对字符串字段，先且仅先调用冻结 NLTK `sent_tokenize` 一次。对 list 字段，
直接使用原始元素。每个 P0 unit 必须是字符串、含至少一个 `\S+` atom，
文档必须至少含两个 unit。

定义结构 tape：

```text
T = " ".join(P0)
```

其中 join 插入的一个 ASCII space 是 **virtual structural separator**，不是
原始文本字节。它表示 list 元素之间已有的类型化边界。

每个原始边界保存两个字符切点：

- `left_cut`：左侧原始元素结束位置；
- `right_cut=left_cut+1`：右侧原始元素开始位置；
- 两切点之间只含 virtual separator。

渲染候选划分时：

- 保留的原始边界使用 `(left_cut, right_cut)`，因此 virtual separator 不进入
  任一 unit，`render(P0) == P0` 逐字节成立；
- 新边界位于同一原始 unit 的两个 atom 之间，切点固定在左 atom 之后，原有
  gap whitespace 归右侧 unit；
- 被移除的原始边界不切开 tape，virtual separator 成为合并 unit 内的一个
  ASCII space；
- 不添加、删除、替换或重排任何原始非 whitespace 字节。

该合同是 **typed unit-list structural equivalence**，不是 raw-string
byte equivalence。所有报告必须披露 virtual separator。

## 3. Detector 预处理与 native context

SemStamp 直接接收渲染 unit。SimMark 继续严格执行 `fix_space=True`，即非首
unit 在 embed 前增加一个 ASCII leading space。

使用冻结 tokenizer 对 detector 实际输入计算未截断 token 数：

- SemStamp MPNet：上限 512；
- SimMark T5：先拼接
  `Represent the sentence for cosine similarity:`，上限 512。

P0 和所有候选 unit 都必须至少含一个 atom且不超过 512 tokens。禁止依赖
tokenizer 静默 truncation。content-dependent span 合法性必须进入 sparse
DP，不能再用 atom 数近似。

## 4. 身份与资格门

沿用 WP2-v1/v2 的固定 revision、raw-value hash、去重、overlap 排除和
`200/400/400` null 身份，不补样、不重排。

主候选最低门不变：

- 每系统 calibration `>=399`；
- 每系统 test `>=400`；
- 每系统 positive `>=200`；
- SimMark detector-fit `>=200`。

资格只读取文本、类型、NLTK 与 tokenizer，不读取 detector score。另报告
strict 对照的保留率、按 cohort 的 attrition 和字段类型，禁止把 strict
子集上的结果外推到全部官方 positive。

## 5. Adapter 正确性门

在任何 sparse DP 前必须通过：

1. 至少 5,000 个随机 whitespace/list 布局的 `k=0` 逐元素精确回放；
2. 对全部生成的候选划分，atom 字节序列与 P0 完全相同；
3. virtual separator 只在被移除的原始边界处进入合并 unit；
4. 新边界的 whitespace right-attribution 唯一且确定；
5. SemStamp/SimMark 预处理与候选边界一一对应；
6. 重复运行结果和 manifest 逐字节一致。

任一失败即 Stop，不得通过 trim 或修改测试样本补救。

## 6. Radius-aware sparse DP

固定单位数、半径 `k in {0,1,2,3}` 和一阶相邻 pair score 不变。新 DP 必须：

- 接收 content-dependent `span_allowed(start,end)`；
- 只访问能出现在 `|B(P)\B0|<=k` 划分中的 boundary rank/state；
- pair score 按访问惰性计算并缓存；
- 保存精确 threat-set size、move histogram、最坏 witness、状态数、转移数、
  unique span 数和 unique pair 数；
- 在至少 10,000 个系统性/随机小实例上与独立 brute-force oracle 对齐，
  score 误差 `<=1e-12`，histogram、witness 和 threat-set size 完全一致。

零模型规模门使用最坏真实结构和 synthetic deterministic scorer：

- 最大 `n=14,169, m=845, k=3`；
- 单篇 sparse graph CPU 墙钟 `<=60s`；
- peak RSS `<=4 GiB`；
- unique span `<=2,000,000`；
- unique pair transition `<=50,000,000`。

任一门失败则当前 sparse 设计 Stop；不能恢复 eager
`binom(n+1,3)` pair lattice，也不能重新引入后验 atom 上限。

## 7. Readiness 裁决

只有主候选同时通过资格、adapter 和 sparse-DP 三组门，WP2-v3 才可裁为
**Algorithm-Ready**。这最多解锁一个新的、单独授权的真实 span 计时计划，
不自动授权模型加载、完整 SimMark gamma、certificate、FPR/TPR 或
non-vacuity。

任何门失败即封存 WP2-v3；不得改用 strict 对照、单系统结果或缩小
threat set 补救。
