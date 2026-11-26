# Certified Resegmentation WP0/WP1 Conclusion

日期：2026-09-22

裁决：**独立单元加性 detector 的 exact DP 正确性门通过；整个
certified-resegmentation 项目仍为 Conditional-Go，不启动 WP2。**

## 1. 本轮完成内容

本轮冻结并实现了以下对象：

- 显式不可变 token 序列和合法 boundary lattice；
- 固定单位数 `N`；
- 至多 `k` 个一对一 boundary relocation；
- 固定最小/最大单位 token 数；
- 独立跨度分数的加性均值 detector；
- 严格阈值 `D > tau`；
- exact dynamic program；
- 组合枚举 brute-force oracle；
- threat-set 大小、逐半径计数和 vacuity diagnostics。

实现没有导入或调用 SWAN、SwordStamp、SemStamp、SimMark、AMR parser、
S2Match、生成模型或网络 API。

## 2. 正确性结果

离线单元测试：

```text
Ran 12 tests in 0.202s
OK
```

冻结审计结果：

| 检查 | 规模 | 结果 |
|---|---:|---|
| 系统性小实例 | 5,691 组 DP-oracle 对照 | 全部一致 |
| 系统性 oracle threat members | 31,060 | 全部逐项计入 |
| 随机小实例 | 2,000 组 | 全部一致 |
| 随机 oracle threat members | 5,764 | 全部逐项计入 |
| 小实例 token 数 | 系统性 2--8；随机 2--12 | 通过 |
| 边界 lattice | 全 gap、原边界加 parity gap、仅原边界 | 通过 |
| 半径 | 每个系统性原划分的全部合法 `k` | 通过 |
| fail-closed | 非法半径、边界、原划分、缺失/非有限分数 | 通过 |

每组对照同时核验：

1. DP 与 oracle 的最坏分数；
2. threat-set 总大小；
3. 每个精确移动数的划分数量；
4. 最终 strict-threshold 判定；
5. DP witness 重新计分；
6. witness 不超过声明半径。

因此，WP1 支持以下有限结论：

> 对协议定义的固定 `N`、独立跨度加性 detector 和有限 boundary
> lattice，当前 DP 精确返回声明半径内所有合法划分的最小检测分数。

## 3. 合成复杂度检查

以下只使用确定性合成跨度分数，不是 watermark 实验：

| Tokens | Units | 合法跨度预计算数 | `k=3` threat-set 大小 | `k=3` DP 时间 |
|---:|---:|---:|---:|---:|
| 100 | 5 | 2,511 | 94,239 | 0.0053 s |
| 200 | 10 | 5,611 | 3,001,649 | 0.0224 s |
| 300 | 15 | 8,711 | 14,606,509 | 0.0428 s |

三个长度上，半径从 `0` 增至 `3` 时：

- threat-set 大小单调不减；
- certified score 单调不增；
- 请求半径均有合法划分实际达到；
- 无需枚举百万级划分即可得到精确最小值。

完整审计总耗时约 `1.342 s`。时间是本机单次观测，不是跨平台性能保证。
理论复杂度仍以协议中的 `O(m k L W)` 时间和 `O(m k L)` 状态空间为准。

## 4. Vacuity 边界

实现已报告：

- `threat_set_size`；
- `exact_move_histogram`；
- `max_realized_moves`；
- `singleton_threat_set`；
- `budget_reaches_requested_radius`；
- `original_is_worst_case`；
- `worst_case_drop`；
- `certificate_margin`。

这些字段能发现“合法集合其实只有原划分”或“请求半径不可达”等结构性
vacuity。合成实例中的非单元素集合只证明实现能处理大集合，**不能证明
真实 watermark positive 在证书后仍为 positive**。

Conditional-Go 的真实非 vacuity 门仍未测试。

## 5. 不覆盖范围

本轮结果不覆盖：

- 可变 `N`、boundary insertion 或 deletion；
- 依赖前一单位的 SemStamp/SimMark 类 detector；
- 全局 alignment、scan statistic 或 post-selection detector；
- 标点和大小写如何渲染为自然文本；
- 实际 tokenizer/segmenter 与显式 lattice 的一致性；
- detector 数值非确定性；
- document-level FPR；
- 两个非 SWAN 官方系统；
- 任意真实 watermarked 或 human 文本。

所以不得把本结果写成“已认证 SWAN/SemStamp/SimMark 对重分句鲁棒”，也
不得写成“新方法已经通过完整 Go 门”。

## 6. Edge-state DP 决定

当前不立即实现通用 edge-state DP。

数学上，若 detector 可写成相邻跨度 pair score 之和，可把前一跨度加入
状态，得到约 `O(m k L W^2)` 的 DP。但 SemStamp、k-SemStamp 和 SimMark
的官方 detector 是否严格满足该分解、阈值如何校准、缓存哪些状态，必须
先基于冻结代码接口逐项证明。脱离真实公式先写一个泛化 pairwise 原型，
只会增加未验证抽象，不会推进两系统可运行门。

因此下一步只能是新的只读接口审计决定：

1. 找到至少两个非 SWAN 官方正例/null 资产；
2. 逐式确认 detector 是独立跨度、相邻跨度还是全局依赖；
3. 确认不下载模型时能否完成接口与数据存在性核验；
4. 再单独决定 edge-state DP 或 WP2 protocol。

该决定不构成 WP2、模型下载或 detector 执行授权。

## 7. 预算与调用声明

本轮实际新增：

- provider/API 调用：`0`
- watermark generation：`0`
- LLM judge：`0`
- watermark detector：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型下载：`0`
- 外部 GPU：`0`

详细机器可读结果见 `audit_results.json`，代码与产物哈希见
`evidence_manifest.json` 和 `SHA256SUMS`。
