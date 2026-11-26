# P0 裁决：Go

日期：2026-10-14。

本裁决只表示 v3 保持 v2 边界/复杂度能力，并正确实现“结构非法边不进入
DP”的工程策略；不表示 FPR、TPR 或攻击鲁棒性已经通过。

## 结果

| 门限 | 结果 | 裁决 |
|---|---:|---|
| 五类变体原句界恢复率 | 每类 120/120，100% | Pass |
| 正例压力 Span 预算 | 2685/1815，1.4793 倍 | Pass |
| 历史 Null 压力 Span 预算 | 94513/31950，2.9582 倍 | Pass |
| 完整路径 | 5150/5150 | Pass |
| 词法序列与身份 | 5150/5150 | Pass |
| 非法高分边排除 | 合法两边路径被选择 | Pass |
| 全非法路径 | `no_complete_valid_path` abstain | Pass |
| 缺失 recovery 证据 | 抛错停止 | Pass |
| parser/scorer/calibrator/GPU/network 调用 | 全部 0 | Pass |

## 授权边界

授权建立 `swan_elastic_v3_development1` P1b：

1. 使用独立 v3 runner、输出目录、cache、Supervisor 和锁；
2. calibration 必须从第 0 行开始；
3. 不得复制或续跑 v2 的 144 行 partial；
4. 非法候选边可记录，但选中非法边必须为 0；
5. 无完整合法路径记 abstain，并保留在 calibration/development 全分母；
6. P1b Go 只授权准备新来源 P2。

证据：[`PRECHECK.json`](PRECHECK.json)、[`PROTOCOL.md`](PROTOCOL.md)。
