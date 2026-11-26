# WP2-v13 离线准备结论与下一步

日期：2026-09-27。裁决：**本轮准备完成，G1 继续运行；H0/B0/B1 尚未执行。**

## 1. 交付

| 交付 | 已完成的证据 | 实际价值 |
|---|---|---|
| `THEORY.md` | 证书含义、重新定中心反例、5k 下界证明 | 避免把新统计量检出率当成原检测器鲁棒率 |
| 组合审计脚本 | 28,179 对穷举、2,000 对固定 seed 验证、三种半径结构紧性、双 replay 一致 | 给 exact DP 一个可核查的低成本对照 |
| `B0_SUPPORT.md` 及工具 | 15 项测试通过；3,000×2 合成 replay；1,999 条历史分数精确回归 | 提前验证身份、统计、断点与重放逻辑 |
| `B1_COMPARISON_DRAFT.md` | 同阈值/同分母比较、主辅分析区分、字段与失败解释 | 确保后续能判断精确搜索带来的额外收益 |
| `SIMMARK_EVIDENCE.md` | 版本与模型 SHA、Pooling 机制证据、上游只读核查 | 清楚界定第二系统仍缺什么 |
| 任务清单 §23 与 Scripts 入口 | 执行依赖和文档口径同步 | 继续按同一顺序推进 |

历史 CP 区间跨平台回归的最大差异为 `1.6653345369377348e-15`；
此类历史数值比较采用 `1e-12` 容差。真实 score/计数/阈值及同环境
replay 的精确一致要求均未放宽。测试记录见 `TEST_RESULT.json`。

两组独立进程 replay 文件的 SHA256：

| 结果 | SHA256（每组两文件一致） |
|---|---|
| `LOCAL_BOUND_REPLAY_*.json` | `ff39bb45a41144b62763afe002cd7f6228d2c05d4d6089ab105bd4e49d450db7` |
| `B0_SUPPORT_REPLAY_*.json` | `163218b88f9c1cb12b307e8c8ee1787bc931a888b47ec2582bd343d803c83c11` |

完整核验见 `REPLAY_VERIFICATION.json` 和 `RESULTS.sha256`。

## 2. G1 当前状态

北京时间 2026-09-27 **00:43:45** 的 heartbeat：
**318/1000 eligible（31.8%）**，363 attempts、45 failures。

00:47:39 的只读核查：Supervisor RUNNING，显存约 6.30/24 GiB，
磁盘剩余 11.95 GiB，checkpoint 权限 0600；本地与远端的 14 项 G1
冻结输入 SHA 全部匹配。detector_scores_computed=0、certificate_calls=0。

这是运行快照，不是终态审计。本轮只查看 heartbeat、进程、资源、文件
元数据和冻结公开输入；没有解析 partial sealed checkpoint 正文。

## 3. 后续严格顺序

1. **等待 G1 终态。** 目标恰好 1,000 个合法唯一 positive，最多 1,600
   attempts；失败时封存，不改 seed 或来源补救。
2. **G1 Go → H0。** 先核验终态 SHA/资源，再运行已冻结的 identity-only
   审计器，确认来源、顺序、唯一性和全部零交集。
3. **H0 Go → 独立 B0。** 冻结真实输入/代码/模型合同，完成原文与
   tokenizer 映射、GPU/官方 detector 接入及 P0，再跑三组各 1,000
   的双全量检测 replay。FPR CP95 upper≤8%，TPR≥80% 且 CP95 lower>75%。
4. **B0 Go → 独立 B1。** 在新 certificate 分数前冻结主统计门、FPR
   多重口径与资源合同，再精确计算 k=0,1,2,3。先验证 renderer 和 unit
   feature 的局部不变性，才能把 5k 界作为真实模型的辅助证书。
5. **按冻结合同裁决。** 保留既有 k=1 重新校准主门；固定阈值鲁棒率与
   exact/廉价界增益单列。失败即记录，不调参补跑。

正式 B0 runtime readiness、本批真实模型健康、B1 exact 结果、以及
SimMark 作者运行时语义均尚未完成。本轮没有为这些未完成项给出 Go。
