# WP2-v13 后续执行计划与离线准备

日期：2026-09-27

状态：本轮离线准备完成。本目录是 v13 的辅助准备工作，不是新的生成、
检测或 B1 冻结协议。

## 1. 目标与当前状态

在 G1 正式生成期间完成不依赖新样本分数的理论验证、B0 工具准备和 B1
比较设计，使后续结果能被正确解释、校验和复算。

2026-09-27 00:35:44（北京时间）的远端 heartbeat：
360 attempts、315 eligible、45 failures，状态 running；
detector_scores_computed=0、certificate_calls=0。
该记录仅为启动本轮准备时的快照，不是 G1 终态或 H0 证据。

本轮只使用本地 CPU、合成数据、已经公开并封存的历史结果及上游公开资料。
不解析 G1 partial checkpoint，不读取 v12/v13 sealed 正文，不运行新的真实
detector、span provider 或 certificate，不改变任何已冻结输入或参数。

## 2. 立即执行

| 顺序 | 工作 | 可验收交付物 | 状态 |
|---|---|---|---|
| 1 | 明确固定阈值认证、重新校准统计量与重新定中心的区别 | `THEORY.md`、可重放反例 | 完成 |
| 2 | 证明并验证 SemStamp 的 5k 局部影响下界 | 28,179 对穷举、2,000 对随机验证、双 replay | 完成 |
| 3 | 准备 B0 身份、统计、replay 与 checkpoint 工具 | `B0_SUPPORT.md`；15 项测试、1,999 条历史回归 | 完成 |
| 4 | 固定 B1 比较的解释与输出要求 | `B1_COMPARISON_DRAFT.md` | 草案完成，待 B0 后冻结 |
| 5 | 整理 SimMark 上游运行时证据及缺口 | `SIMMARK_EVIDENCE.md`、`UPSTREAM_STATUS.json` | 完成，第二系统仍 Stop |
| 6 | 同步任务清单并封存本轮准备产物 | `CONCLUSION.md`、`RESULTS.sha256`、任务清单 §23 | 完成 |

第 3 项的完成仅表示模型无关部分可用。正式 B0 的 tokenizer/原文映射、
官方检测器接入、环境及运行合同必须在 H0 Go 后完成预检并冻结；不能用
合成测试代替真实 B0 readiness。

本轮结束时的只读状态：北京时间 2026-09-27 00:43:45 heartbeat 为
363 attempts、318 eligible、45 failures；00:47:39 核查 Supervisor
正常、14 项远端冻结输入 SHA 全部匹配。见 `G1_REMOTE_STATUS.json`。

## 3. 主实验后续顺序

1. **G1 终态核验**：确认 target_eligible_reached、恰好 1,000 个正例、
   attempts 不超过 1,600；校验冻结输入、终态文件 SHA、资源和权限。
   G1 Stop 时封存，不追加来源或改 seed。
2. **H0**：执行已经冻结的 identity-only 审计器，核对顺序、唯一性和全部
   排除集零交集。只哈希 sealed checkpoint，不解析正文。完整重放后封存。
3. **B0 冻结与预检**：将 H0/G1/positive/null/sealed 的终态 SHA 写入独立
   协议；完成 tokenizer、身份映射、官方/direct 接口及代码/模型 SHA
   核验。统计门继续继承 v12 和现有 B0 草案。
4. **B0 正式执行**：1,000 calibration null、1,000 independent-test null、
   1,000 positive，两次全量 replay；只有全部健康门通过才考虑 B1。
5. **B1 冻结与 readiness**：在新 B1 分数产生前固定半径、完整 threat set、
   native-token 合法性、资源合同、主统计门和辅助比较；不把本目录的草案
   当作可执行协议。
6. **B1 正式执行与裁决**：精确计算 k=0,1,2,3；核对 k=0、最坏 witness、
   单调性、分母、阈值与重放，再按预先固定的门给出结果。

B0 或 B1 不通过时保留失败结论，不调整同批数据的阈值、模型或 threat set
后补跑。SemStamp 的通过不自动恢复 SimMark，也不宣称双系统合同通过。

## 4. 本轮必须解决的解释问题

- C_k > tau_0 认证的是原检测器固定阈值下的判定。
- C_k > tau_k 是重新校准的最坏分数统计量；它只保证各划分的原始分数
  超过 tau_k，不能替代前一条。
- 攻击后重新以新划分为中心计算 C_k，其判定稳定性必须另证。
- 5k 下界依赖确定性、局部相邻计分及未变单位逐字恢复；不外推全局
  编码器、可变单位数、改词或任意表面标点编辑。
- 现有预注册的重新校准主门不回写；固定阈值和廉价下界比较属于独立列出的
  辅助分析，不能根据结果替换主门。
- 单侧 CP 区间、split-conformal 边际保证及多个半径的联合保证分别表述。
  B0 成功后选择性进入 B1，不意味着获得条件于“B0 通过”的新覆盖率定理。

## 5. 关联入口

- ../certified_resegmentation_wp2_v13_semstamp_generation1/PROTOCOL.md
- ../certified_resegmentation_wp2_v13_semstamp_generation1/H0_PREPARATION.md
- ../certified_resegmentation_wp2_v13_semstamp_generation1/B0_DRAFT_NOT_AUTHORIZED.md
- ../certified_resegmentation_wp2_v12_fresh_assets1/PROTOCOL.md
- ../certified_resegmentation_wp2_v11_detector_reproduction1/R1_R2_CONCLUSION.md
- ../../任务清单.md
- THEORY.md
- B0_SUPPORT.md
- B1_COMPARISON_DRAFT.md
- SIMMARK_EVIDENCE.md
- CONCLUSION.md
