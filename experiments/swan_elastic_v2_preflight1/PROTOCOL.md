# P0 零 GPU 预检协议

状态：已执行并冻结。日期：2026-10-14。

## 输入

只允许读取：

- `experiments/swan_elastic_length_boundary_audited2/inputs/stress_rows.jsonl`
  - SHA256：`6570ae7b5c91542eead1b4873143ddc1ebf2ac5bae5711416bc351e61fda1d77`
  - 使用 30 篇 `confirmation_baseline_positive` 和对应 150 篇 `confirmation_punctuation_stress`。
- `experiments/swan_elastic_length_boundary_audited2/inputs/independent_test_windows.jsonl`
  - SHA256：`978028bba9a9b31806556156e2d4c3ce706c9fa30102cd96f30ec41199006e2d`
  - 只用于给 5000 篇历史 Null 压力变体提供原文复杂度参照。

禁止读取 `results/`、检出标签、p 值、AMR cache、parser recovery 或 Bank 分数。上述输入都已经观察，P0 结论仅是开发就绪性，不是独立统计证据。

## 身份与真值

- 正例按 `group_id` 一一对应。
- Null 按 `allocation_id == group_id` 一一对应。
- 每个压力变体的大小写敏感词法序列必须与原文一致。
- 正例原句界真值由 baseline 的硬句界转换成累计词法 token 下标；不使用检测输出。
- v2 候选边界也转换成累计词法 token 下标后计算恢复率。

## 冻结配置

| 参数 | 值 |
|---|---:|
| `max_boundary_hops` | 3 |
| `max_span_words` | 80 |
| `capitalization_gap_words` | 12 |
| `long_gap_stride_words` | 40 |
| 正例每变体最低原句界恢复率 | 95% |
| 最大聚合 Span 预算倍数 | 4.0 |
| 完整路径要求 | 100% |

Span 预算的参照不是 v1 在攻击后退化出的单 Span，而是同一来源原文的 v1 候选边数，并按五个变体重复五次。该参照衡量“恢复原文可搜索结构”的额外成本：

$$
\text{budget ratio}
=
\frac{\sum_{d,v}|E_{\mathrm{v2}}(T_v(d))|}
{5\sum_d|E_{\mathrm{v1}}(d)|}
$$

正例开发集和历史 Null 压力集分别过门，不能用一方抵消另一方。

## DP 正确性门

- 对合成小 DAG，count-state DP 必须与完整路径枚举的最终统计量和路径一致。
- 必须包含“总 utility 更大但归一化统计量更小”的反例。
- 无效边必须从状态转移中移除。
- 无完整有效路径必须返回 `abstain`，不得回退到无效边或静默删样。

## 裁决

同时满足以下条件才为 `Go`：

1. 五个正例变体各自原句界恢复率至少 95%；
2. 正例聚合 Span 预算倍数不高于 4.0；
3. 历史 Null 压力聚合 Span 预算倍数不高于 4.0；
4. 所有 5150 个压力输入均存在完整 v2 路径；
5. 词法序列、身份和输入 SHA 全部通过；
6. v2 单元测试与 DP oracle 全部通过。

失败后保留完整分母和失败项，不在同一预检运行中改参数重跑。
