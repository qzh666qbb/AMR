# SWAN 弹性检测 v3：P0 非法边策略预检协议

状态：冻结，待执行。日期：2026-10-14。

## 目的

本轮只验证 v3 工程策略，不估计 FPR、TPR 或攻击存活率。v3 保持冻结的
v2 候选拓扑和 count-state DP，仅新增以下规则：

1. selected beam 含 `ERROR/CRITICAL` 的边无效；
2. PENMAN `graph_valid=false` 的边无效；
3. PENMAN `roundtrip_valid=false` 的边无效；
4. 无效边在 DP 状态转移前移除；
5. 无完整有效路径时返回 `abstain`，后续保留在全分母；
6. recovery 或 AMR 审计证据缺失时整轮停止。

## 输入与禁止项

边界覆盖和 Span 预算复算只读取：

- `experiments/swan_elastic_length_boundary_audited2/inputs/stress_rows.jsonl`
- `experiments/swan_elastic_length_boundary_audited2/inputs/independent_test_windows.jsonl`

输入 SHA、身份、词法序列、边界恢复和预算门与 v2 P0 相同，但本轮重新执行，
不读取 v2 `PRECHECK.json` 或任何 `results/`。禁止调用 AMR parser、Bank
scorer、calibrator、GPU 和网络。

## 合成策略门

固定三节点 DAG 上必须同时通过：

- 一条高分结构非法直达边不得进入 DP，合法两边路径必须被选择；
- 全部边非法时必须返回 `no_complete_valid_path` abstain；
- 缺失 recovery 证据必须抛错停止；
- v3 proposer 必须是无覆盖实现的 v2 版本化别名，保证候选拓扑不变。

## 裁决

边界/预算/完整路径全部沿用原门限重新过门，且合成策略门全部通过，才为
`Go`。`Go` 只授权建立全新的 v3 P1b 输出目录、cache 和 calibration，
必须从 calibration 第 0 行开始；v2 的 144 行 partial 不得复用。
