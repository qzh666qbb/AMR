# Certified Resegmentation WP2-v4 Sparse Engineering Protocol

日期：2026-09-22

状态：**在任何 WP2-v4 实现、profile 结果或规模结果前冻结。**

WP2-v1、WP2-v2 和 WP2-v3 的 Stop / No-Go 结论永久保持不变。WP2-v4
不是新 detector 实验，而是对 v3 已验证 sparse DP 的独立、低层、语义等价
工程预检。本轮模型加载、detector、detector score、SimMark gamma、
generation、FPR/TPR、certificate endpoint 和 provider API 调用均固定为
`0`。

## 1. 不可变合同

以下内容逐项继承 v3，禁止修改：

- 唯一主路线 `STRUCTURAL_SEPARATOR_NATIVE_512`；
- typed `list[str]` 的 virtual ASCII-space structural separator；
- `k=0` 原始 list 逐元素、逐 UTF-8 字节恢复；
- 非 whitespace atom 的字节、身份与顺序；
- SemStamp 和 SimMark 的官方预处理及冻结 tokenizer；
- 每个候选 span 的 native 512-token 合法性；
- 固定单位数和 threat set `|B(P) \ B0| <= k`，`k in {0,1,2,3}`；
- 一阶相邻 pair score、normalization、bias、threshold；
- canonical witness 的比较顺序：score、move 数、边界字典序；
- v3 已冻结的数据 revision、身份、cohort 和资格结果。

禁止缩短文档、删除系统、降低 `k`、增加 atom 长度门、改用 strict 对照、
放宽 tokenizer context、减少合法 span 或修改 score 来换取运行时间。

## 2. 允许的优化

只允许不改变输出的实现级优化：

- 按最后两个边界或 move 数对状态分组；
- 使用连续数组、整数编码或 layer-local 容器替代 Python 对象/tuple；
- 预计算与 rank、original membership 和 completion bound 有关的元数据；
- 去除全局 pair-score cache，或把 cache 生命周期限制到当前 layer；
- 合并对同一 `(left,middle,right)` 的重复 scorer 调用；
- 只保留相邻 DP layer；
- 使用确定性 checkpoint/replay 恢复 canonical witness；
- 使用语义等价的编译实现，但必须保留独立 Python oracle。

优化实现不得调用 v3 DP 作为内部计算捷径。v3 只用于外部差分验证。

## 3. 正确性门

在规模门前必须通过：

1. v3 的 5,000 个 adapter 随机布局与 19,157 个候选划分继续通过；
2. 至少 10,000 个系统性/随机小实例同时运行 v4、冻结 v3 和独立
   brute-force oracle；
3. 三方 original/certified score 最大误差 `<=1e-12`；
4. v4 与 oracle 的 exact move histogram、threat-set size、canonical
   witness 完全一致；
5. 对非法原始 span、空 threat set、非 bool span 返回和非有限 score
   保持 fail-closed；
6. 结果重复运行逐字段一致。

任一失败即 Stop，不得改 seed、删 case 或仅比较 score。

## 4. 工程门

零模型规模使用 v3 同一 synthetic deterministic scorer，并执行两级门：

- synthetic 预检：`n=300`，使用冻结构造，验证重复运行结果与 witness；
- 真实最大结构：`n=14,169, m=845, k=3`，从 v3 同一冻结文档重建。

真实最大结构门保持：

- 单篇 CPU 墙钟 `<=60s`；
- peak RSS `<=4 GiB`；
- unique span checks `<=2,000,000`；
- unique pair transitions/scores `<=50,000,000`。

真实最大结构至少执行两次完整重放。两次的 score、witness、histogram、
threat-set size、状态数、转移数、span 数和 pair 数必须完全一致。墙钟和
peak RSS 可不同，但每次都必须独立过门。超时或未完成时，未知计数必须保持
未知，不能用部分值宣称通过。

## 5. 裁决

只有正确性门、300 规模门和真实最大结构双重重放全部通过，WP2-v4 才裁为
**Algorithm-Ready**。该裁决只证明 sparse 算法工程门通过，不自动授权模型、
detector、gamma、真实 pair score、FPR/TPR 或 non-vacuity。

任一门失败即 **Stop / No-Go for WP2-v4**。禁止提高 60 秒门、使用首次
缓存加速第二次、只报告较快重放，或把接近门限解释为通过。
