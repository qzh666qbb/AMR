# SemStamp 重分句认证防御研究计划

版本：v0.17  
日期：2026-10-09  
状态：**v1 已在 WP3 fixed-byte renderer P0 裁为 Health Stop；v2 refined-
atom WP1/WP2 与 WP3 detector health 已 Go；WP4 经授权执行后裁为
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`；v3 compiled
variable-`N` core 已通过 correctness 与 `133,713,262`-pair maximum-scale
验证，但完整 3,000-row profile 的保守双 replay 上界为
`77.6152 GPU-hours`，超过冻结的 `72` 小时门，裁为
`V3_VARIABLE_N_PROFILE_READINESS_STOP`。新 WP4、WP5 certificate 及
WP6--WP8 防御实验未启动。**

研究系统裁决：**选择 SemStamp 作为唯一主系统。**

该裁决表示另立 SemStamp certified defense 课题，不是把 SWAN 实验替换为
SemStamp 后继续沿用原主张。SWAN 保持冻结系统审计终态，只提供历史动机，
不进入本计划 baseline、主端点或防御有效性结论。

2026-10-08 的 WP0 审计进一步收窄主张：

- AliMark 和 SwordStamp 已覆盖 split/merge defense、alignment、best-of-N
  和 sub-sentence units；
- provable/certified text watermarking 和 watermark segmentation DP 均已有
  直接先例；
- 本项目只允许继续核验 SemStamp 上的 exact variable-`N` resegmentation
  certificate，以及与普通 best-of-N 明确不同的 certificate-guided
  encoding；
- 详见 `WP0_PROTOCOL.md` 与 `NOVELTY_GO_NO_GO.md`。

2026-10-08 的 v1 WP1 已冻结：

- fixed-byte detector-unitization threat model；
- insertion/deletion/relocation 的机械预算；
- variable-`N` exact DP theorem contract；
- exact-certificate-guided arm 与 SwordStamp-style best-of-N 的操作性差异。

详见 `THREAT_MODEL.md`、`ADMISSIBLE_RESEGMENTATION.md`、
`ALGORITHM_CONTRACT.md`、`BASELINE_COMPARISON_CONTRACT.md` 和
`WP1_GO_NO_GO.md`。

2026-10-08 的 v1 WP2 纯 CPU correctness audit 已完成：

- variable-`N` exact DP 与独立 combinations oracle 在 `5,000`
  systematic + `2,000` random 实例上完全一致；
- `1,000` 个 fixed-`N` reduction 与既有 sparse pairwise DP 完全一致；
- 双重完整 replay、cross-`m` exact tie、strict threshold tie、radius
  monotonicity、operation class、illegal span 和 fail-closed 门全部通过；
- 未加载模型，未调用 GPU、网络、远端或 sealed cohort。

详见 `../semstamp_certified_defense_v1_wp2_algorithm1/PROTOCOL.md`、
`RESULT.json` 和 `CONCLUSION.md`。该结果只允许进入 WP3 设计，不自动授权
WP3 执行。

2026-10-08 的 v1 WP3 P0 已完成并停止：

- 对冻结 3,000 条 v17 cohort 全量执行 fixed-byte renderer bridge；
- `2,958/3,000` 可严格恢复 NLTK 原划分；
- `42/3,000` 的 NLTK 句界落在 Unicode `\S+` maximal atom 内部，
  违反 WP1 原划分必须落在 atom 边界的硬合同；
- calibration/test/positive 分别失败 `17/20/5` 条；
- 独立 auditor 完整复现，且 detector import、model load、score、
  certificate 和 generation 调用均为 `0`；
- 按“不得删样、补样或在 WP3 改 threat model”裁为
  `WP3_HEALTH_STOP`，不启动 smoke、full replay 或 WP4。

详见
`../semstamp_certified_defense_v1_wp3_detector_health1/P0_READINESS.json`、
`AUDIT.json` 和 `CONCLUSION.md`。

2026-10-08 的 v2 WP1 已完成：

- 另立 `semstamp_certified_defense_v2`，不改写 v1 Stop；
- 在冻结 NLTK unit endpoint 处细化 `\S+` lexical spans；
- 两次全量 3,000-row model-free replay 逐字节一致；
- `3,000/3,000` exact unit rendering 与 raw-byte reconstruction；
- v1 的 42 条失败样本全部保留并修复，共产生 59 个零字节 $B_0$ gap；
- 独立 auditor 逐行复算通过，模型、GPU、score 和 certificate 调用均为 0；
- 裁决为 `WP1_GO_FOR_WP2_DESIGN`，WP3 仍未授权。

详见 `../semstamp_certified_defense_v2_wp1_threat_model1/PROTOCOL.md`、
`WP1_GO_NO_GO.md`、`RESULT.json` 和 `AUDIT.json`。

2026-10-08 的 v2 WP2 已完成：

- refined-gap wrapper 在任何 callback 前校验 gap count、非负整数 length 与
  zero-byte gap 的 $B_0$ 授权；
- variable-`N` exact DP 与 combinations oracle 在 `5,000` systematic +
  `2,000` random 实例上完全一致；
- `1,000` 个 fixed-`N` reduction 与冻结 sparse pairwise DP 完全一致；
- zero-gap identity、deletion、relocation、renderer bridge、canonical
  witness、tie、strict decision 和 monotonicity 全部通过；
- 两次完整 replay semantic SHA256 均为
  `e6a475efe7cf9ea3b206d436fb9fb9a5ab521c4965c4a3d8dfacd508e416d03f`；
- 不导入 solver 的 auditor 对 64 个公开 synthetic descriptors 独立枚举
  通过；
- 裁决为 `WP2_ALGORITHM_GO_FOR_V2_WP3_DESIGN`，`wp3_started=false`。

详见 `../semstamp_certified_defense_v2_wp2_algorithm1/PROTOCOL.md`、
`THEOREM_DELTA.md`、`RESULT.json`、`AUDIT.json` 和 `CONCLUSION.md`。

2026-10-08 的 v2 WP3 P0 已完成：

- 38 项输入、系统与父证据 SHA 全部通过；
- 两次 3,000-row model-free refined renderer replay 逐字节一致；
- `3,000/3,000` raw-byte reconstruction 与 v2 WP1 structural reference
  完全一致；
- v1 的 42 条 alignment failure 全部保留并修复，59 个 zero-byte gaps
  全部属于 $B_0$；
- score-blind smoke plan 固定为 96 行，每个 cohort 32 行，覆盖全部 42 条
  mandatory risk rows；
- 独立 auditor 从 sealed bytes 重算全部 3,000 rows 和 smoke plan，
  `22/22` checks Pass；
- detector import、model load、score read/compute、GPU、certificate、
  generation 和 smoke execution 均为 `0`；
- 裁决为 `WP3_P0_GO_FOR_SMOKE_DESIGN`，只授权另行冻结 detector smoke
  协议，不授权执行 smoke。

详见 `../semstamp_certified_defense_v2_wp3_detector_health1/PROTOCOL.md`、
`P0_READINESS.json`、`AUDIT.json`、`FINAL_RESULT.json` 和
`CONCLUSION.md`。

2026-10-08 的 v2 WP3 smoke design 已完成：

- 冻结 96-row、32/32/32 balanced smoke，只保留 P0 score-blind 选择；
- 46 项输入的 bytes、SHA256 与 mode 在远端全部通过；
- runner 在 detector import 前强制校验单独 authorization，且只暴露
  `smoke` phase，不含 full replay entrypoint；
- 本地/远端 model-free 单元测试均为 `10/10` Pass；
- 独立 design auditor 的 `19/19` checks Pass；
- authorization、detector import、model load、score、GPU、certificate、
  generation 与 smoke execution 计数均为 `0`；
- 终态为
  `WP3_SMOKE_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION`。

详见
`../semstamp_certified_defense_v2_wp3_detector_smoke_design1/PROTOCOL.md`、
`CONTRACT.json`、`DESIGN_AUDIT.json`、`DESIGN_RESULT.json` 和
`CONCLUSION.md`。

2026-10-08 的 v2 WP3 detector smoke 已完成：

- 冻结 96 行按 32/32/32 完成两次 replay；
- 192/192 official/direct score、v17 reference 与 P0 structure exact；
- 两次公开 replay SHA256 均为
  `a4b7403bae9095be1a5235b447a57bfc722f19c6c20556c6aae0df867dc2cc7b`；
- 峰值显存 `817,988,608` bytes（`3.23%`），成功事务运行 `11.17`
  seconds；
- 首个进程因缺少 `CUBLAS_WORKSPACE_CONFIG=:4096:8` 在首行 embedding
  前 invalid，完成行与 score 均为 `0`；失败证据独立封存，重启前未读取
  任何样本级结果；
- 独立 auditor 从 sealed regions 重算 192 个 region/hit hash 与 direct
  score，`27/27` checks Pass；
- 最终裁决为 `WP3_SMOKE_GO_FOR_FULL_REPLAY_DESIGN`，只允许另行冻结
  full replay 设计。

详见
`../semstamp_certified_defense_v2_wp3_detector_smoke_design1/SMOKE_RESULT.json`、
`EXECUTION_AUDIT.json`、`FINAL_RESULT.json` 与 `SMOKE_CONCLUSION.md`；
启动失败证据见
`../semstamp_certified_defense_v2_wp3_detector_smoke_attempt0/`。

2026-10-08 的 v2 WP3 full detector replay design 已完成：

- 固定完整 `3,000` 行分母，按 calibration/test/positive
  `1,000/1,000/1,000` 顺序执行两次 replay；
- 直接绑定 11 项 smoke 终态证据，并递归继承、复核 smoke 的 46 项冻结
  输入；
- 42/42 refinement-risk rows 与 59/59 zero-byte gaps 全部保留；
- `CUBLAS_WORKSPACE_CONFIG=:4096:8`、离线变量与单 GPU 可见性固定为
  detector import 前 hard gate；
- 初始 execution 与每次 checkpoint resume 分别要求精确授权，恢复必须
  绑定 checkpoint 前缀和上一失败或 heartbeat 证据；
- 本地/远端 model-free 单元测试均为 `14/14` Pass；
- 独立 design auditor 的 `21/21` checks Pass；
- authorization、detector import、model load、score、GPU、certificate、
  full replay 与 WP4 调用均为 `0`；
- 终态为
  `WP3_FULL_REPLAY_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION`。

详见
`../semstamp_certified_defense_v2_wp3_detector_full_replay_design1/PROTOCOL.md`、
`CONTRACT.json`、`DESIGN_AUDIT.json`、`DESIGN_RESULT.json` 和
`CONCLUSION.md`。

2026-10-08 的 v2 WP3 full detector replay 已完成：

- 冻结 calibration/test/positive 各 `1,000` 行，完成两次完整 replay；
- `6,000/6,000` official/direct score 与 v17 reference exact；
- `3,000/3,000` v2 P0 structure exact，42/42 risk rows 和 59/59
  zero-byte gaps 全部保留；
- 两次公开 replay SHA256 均为
  `50b37b7f716accc4728f5b9ca7f0d7377cb9b578c5c07d78b4eb776d6f20b21e`；
- 单进程、单模型加载、无 resume，运行 `593.52s`，峰值显存 `12.06%`；
- 独立无模型 auditor 重算全部 6,000 个 region/hit hash、score 与统计，
  `29/29` checks Pass；
- detector health 严格复现 v17：threshold `1.6667`、test FPR `4.7%`、
  positive TPR `95.4%`；
- certificate、generation 与 WP4 调用均为 `0`；
- 最终裁决为 `WP3_FULL_REPLAY_GO_FOR_WP4_DESIGN`，只允许另行冻结 WP4
  设计。

详见
`../semstamp_certified_defense_v2_wp3_detector_full_replay_design1/FULL_REPLAY_RESULT.json`、
`EXECUTION_AUDIT.json`、`FINAL_RESULT.json` 与
`FULL_REPLAY_CONCLUSION.md`。

2026-10-08 的 v2 WP4 score-blind resource preflight 设计已冻结：

- 绑定 WP3 full replay Go 与 calibration/test/positive 各 `1,000` 行的
  完整分母，半径固定为 `b=0,1,2,3`；
- 42/42 refinement-risk rows 与 59/59 zero-byte gaps 必须保留；
- 冻结旧 factorized core 的 `2M spans / 50M pairs` 上限，不允许由 runner
  或 authorization 抬高；
- sidecar、scratch、磁盘 reserve 与两次 replay `<=72 GPU-hours` 门均已
  明确定义；
- 目标硬件固定为单张 RTX 3090、driver `595.80`、device `0`；
- tokenizer、NLTK、NumPy、renderer 和 topology core 均延迟至独立
  authorization 校验后导入；
- 本地/远端 model-free 测试均为 `18/18` Pass，独立 design auditor 为
  `24/24` checks Pass；
- 远端 Linux v6 core 与 refined renderer 的 synthetic topology smoke
  `1/1` Pass；
- execution/resume authorization、tokenizer/SBERT load、CUDA、score、
  certificate、generation、preflight execution 与 WP5 调用均为 `0`；
- 终态为
  `WP4_RESOURCE_PREFLIGHT_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION`。

详见
`../semstamp_certified_defense_v2_wp4_resource_preflight_design1/PROTOCOL.md`、
`CONTRACT.json`、`DESIGN_AUDIT.json`、`DESIGN_RESULT.json` 和
`CONCLUSION.md`。

2026-10-08 的 v2 WP4 执行与纠正审计已完成并停止：

- 用户总授权落为 SHA256
  `697eb51628906e2060190c8cbbb84a26e48b4d4d4a9e462d397e23135172dced`
  的精确 WP4 execution authorization；
- 首次 runner 在完成 83 行后被主动停止：静态复核发现它只调用 fixed-`N`
  sparse solver，遗漏 v2 冻结 threat model 的 insertion/deletion 分支；
- 83 行前缀、timing、heartbeat 与 invalidation 证据全部封存，禁止 resume，
  未读取 detector score；
- 纠正协议利用
  $\mathcal U_3^{\mathrm{fixed}}\subseteq
  \mathcal U_3^{\mathrm{variable}}$ 的严格子集关系；
- 对 unchanged `plan_index=800` 新鲜运行 frozen Linux v6 core，两次独立
  replay stdout SHA256 均为
  `4c37491d61cf1ed09e22d8dcb380eb1b189c6efadabf999efa2dcba858990d9c`；
- fixed-`N` 子集已有 `769,113` all-allowed spans 和 `83,540,900`
  all-allowed pairs，后者超过 `50,000,000` 硬门；
- 独立纠正 auditor 的 `21/21` checks Pass；
- SBERT load、CUDA、detector score、threshold、certificate、generation
  与 WP5 调用均为 `0`；
- 最终裁决为 `WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`，WP5
  baseline exact certificate 不启动。

详见
`../semstamp_certified_defense_v2_wp4_resource_preflight_design1/EXECUTION_INVALIDATION.json`
与
`../semstamp_certified_defense_v2_wp4_resource_preflight_correction1/PROTOCOL.md`、
`CORRECTIVE_RESULT.json`、`CORRECTIVE_AUDIT.json` 和 `CONCLUSION.md`。

2026-10-08 的 v3 compiled-core WP2 已完成：

- 新 C++ core 按最终 edge count 分层求解完整 variable-`N`
  insertion/deletion/relocation threat set，factorized pair cap 冻结为
  `200,000,000`；
- macOS arm64 与 Linux x86-64 各完成两次正式 correctness replay，每次
  包含 `5,000` systematic、`2,000` random legality、`1,000` fixed-`N`
  reduction 和 `200` mode-5 variable problems；
- 四次 correctness observation SHA256 均为
  `7390f0e621279891703f287c7faf1d9aa428e9b53546c04f55be1dd15f3fde68`；
- Core 1 真实七层扫描确认 target `173` 的 `83,540,900` pairs 已是最大
  层，因此原“真实层严格更大”的选择协议按规则 Stop，未改写；
- 独立 Scale 2 使用预冻结 `n=6500` deterministic amplification，两次
  mode-5 replay 均完成 `133,713,262` pairs、`1,052,797` spans；
- 最大 child RSS `4,457,680,896` bytes，最慢单次 core `109.7171s`；
- topology、sidecar 与 mode-5 stdout 在双 replay 间逐字节一致；
- 本地/远端独立 auditor `30/30` checks Pass，artifact SHA256 一致；
- 裁决为 `V3_WP2_COMPILED_CORE_GO_FOR_THROUGHPUT_PREFLIGHT`，只允许
  特征吞吐实测与新 WP4 预算重算，不自动授权 WP5。

详见 `../semstamp_certified_defense_v3_wp2_compiled_core1/` 与
`../semstamp_certified_defense_v3_wp2_compiled_core_scale2/`。

2026-10-08 至 2026-10-09 的 v3 throughput 与完整 profile 已完成并停止：

- batch `64/128/256/512` 的 `nearest_300` probe 均通过；冻结 tie 规则选择
  batch 128，但其 `maximum_remaining` 两次 region SHA256
  `00d3ebbf...552a` 与 canonical batch-64
  `704a4724...8f43` 不同，因此裁为
  `THROUGHPUT_STOP_BATCH_DEPENDENT_REGION`，后续只能使用 batch 64；
- profile 对 3,000 条冻结 denominator 的每个半径遍历全部合法
  target-edge layers，共完成 `46,501` 个 distinct target solves；
- `3,000/3,000`、三 cohort `1,000/1,000/1,000`、42 条 refinement risk
  与 59 个 zero-byte gaps 全部保留；
- 最大单层 `78,642,945` pairs、最大 radius union `769,113` spans，
  worker/child RSS 分别不超过 `1,928,069,120` /
  `2,933,714,944` bytes，均通过资源门；
- exact-byte dedup 后共有 `67,001,110` 个 legal feature texts 与
  `3,773,876,226` 个 canonical batch-64 MPNet input tokens；
- 两条双 replay 公式分别为 `76.5346` 与 `77.6152 GPU-hours`，保守上界
  超过 72 小时门 `5.6152` 小时；
- row800 双重重放确定性 SHA256 为
  `444ce67db0a89a38ba2cef94dab9b1a1e26770c5ac7134aea95a39ddf30ceef9`；
- 独立 auditor `17/17` checks Pass，确认唯一失败门为
  `two_replay_upper_bound_le_72_gpu_hours`；
- 裁决为 `V3_VARIABLE_N_PROFILE_READINESS_STOP`，不得启动新 WP4 或 WP5。

详见 `../semstamp_certified_defense_v3_wp2_throughput1/CONCLUSION.md` 与
`../semstamp_certified_defense_v3_wp3_variable_n_profile1/PROTOCOL.md`、
`PROFILE_RESULT.json`、`AUDIT.json` 和 `CONCLUSION.md`。

## 0. 执行摘要

本计划建立一条独立的 SemStamp 纯防御侧研究线，目标是：

> 设计一个在声明的重分句攻击集合下仍具有可校准、非空洞 certified TPR
> 的语义文本水印系统。

唯一主系统为 **SemStamp**。原因是：

1. v17 已证明冻结 SemStamp detector 在当前数据上的 baseline health 可用：
   test FPR `47/1000=4.7%`，positive TPR `954/1000=95.4%`；
2. SemStamp detector 属于一阶相邻单位 pair-score，可复用已有 exact DP、
   calibration、adapter 和 factorized core；
3. SimMark 当前存在公开实现 detector-health 解释问题；
4. SWAN 的 whole-graph AMR matching 不满足当前 pairwise exact core 的直接
   分解条件，且既有局部 motif 防御已按冻结门停止。

本计划明确区分：

- **certificate**：验证现有文本是否对全部允许重分句稳健；
- **defense**：通过修改编码器或 detector，提高最坏情况下的检测裕量；
- **attack evaluation**：用于评估防御，不构成本文的独立攻击贡献。

论文主贡献只有在“robust encoder 相对原 SemStamp 显著提高 certified TPR，
同时保持 FPR、clean TPR 和文本质量”时才成立。

## 1. 与既有项目的边界

### 1.1 冻结继承

以下证据只读继承，不修改、不重命名、不追认为新协议结果：

| 资产 | 允许用途 |
|---|---|
| WP1 additive/pairwise exact DP | 算法基础和 oracle |
| calibration preflight | 阈值、strict tie 和 CP 区间实现 |
| WP2 adapter/interface audit | 官方接口映射与对象定义 |
| WP2-v17 B0 | baseline detector-health 前置证据 |
| WP2-v18 P0 Stop | 资源上限和失败模式 |
| SWAN A--B--A | 研究动机，不进入 SemStamp 防御主端点 |

v18 必须保持终态：

- `formal B1 = STOPPED / Not started`；
- 不删除超限样本；
- 不缩小旧 threat set；
- 不调高旧资源门；
- 不创建“v18 补跑成功”。

### 1.2 新项目身份

原始协议固定使用：

`semstamp_certified_defense_v1_*`

v1 WP3 Stop 后的 refined-atom 协议固定使用：

`semstamp_certified_defense_v2_*`

v2 不是 v1 WP3 补跑。不得继续编号为 `wp2_v19`，也不得使用 `swan_*`
命名或把结果写入 SWAN CL04--CL08。

### 1.3 明确排除

本计划不研究：

- 模型参数或行为水印；
- 来源凭证、C2PA 或可信执行环境；
- 通用文本来源证明；
- SWAN 攻击成功率；
- SWAN detector 修复或 SWAN segmentation-invariant defense；
- 任意释义、插入、删除或大规模词汇编辑；
- “不可移除水印”的无界保证。

## 2. 研究问题与假设

### RQ1：现有 SemStamp 是否可认证？

在健康 detector、独立 null calibration 和声明的重分句集合下，原始
SemStamp positive 的 certified TPR 是否非零且有实际意义？

### RQ2：仅做 certificate 是否足够？

若 baseline certified TPR 较低，主要瓶颈来自：

- 水印信号只对原始句界成立；
- detector 聚合对单位数敏感；
- exact threat set 过大；
- 或实现资源不足？

### RQ3：worst-case-aware 编码能否提升 certified TPR？

在相同 prompt、候选预算和质量门下，用近似最坏分段分数选择生成候选，
是否能提高 exact certified TPR？

### RQ4：提升是否以其他指标为代价？

防御必须同时满足：

- 独立 test FPR 受控；
- clean TPR 不显著下降；
- 文本质量非劣；
- exact coverage 充足；
- 资源消耗可披露、可重放。

### 核心假设

设 prompt 为 $p$，候选集合为 $\mathcal G(p)$，质量函数为 $Q$，允许的
重分句集合为 $\mathcal U_b(x)$，detector score 为 $D_k(x,u)$。

原始编码目标近似为：

$$
x_{\mathrm{base}}
=
\arg\max_{x\in\mathcal G(p),\,Q(x)\ge q_0}
D_k(x,u_0).
$$

防御编码目标为：

$$
x_{\mathrm{robust}}
=
\arg\max_{x\in\mathcal G(p),\,Q(x)\ge q_0}
\widehat C_b(x),
$$

其中 $\widehat C_b$ 是 score-blind threat construction 下的近似最坏分数。
最终评估禁止使用近似分数替代 exact certificate：

$$
C_b(x)
=
\min_{u\in\mathcal U_b(x)}D_k(x,u).
$$

## 3. 威胁模型

### 3.1 原子带与渲染

每篇文本先冻结 raw UTF-8 bytes，并调用冻结 NLTK `3.8.1` 得到原始
detector units。随后以 Unicode `\S+` maximal non-whitespace span 构造
lexical spans，并在所有已对齐 NLTK unit start/end 处细化为有序 atom tape：

$$
x=(a_1,\ldots,a_L).
$$

atom 和 renderer 必须满足：

1. 顺序固定；
2. 每个 atom 字节固定；
3. NLTK `3.8.1` 原始划分可以逐 unit、逐字节恢复；
4. 候选边界是全部 internal refined-atom gaps；
5. 非空 gap 必须是原始 whitespace，零字节 gap 必须属于 $B_0$；
6. 未选择 gap 的内容保留在 unit 内，选择为边界的 gap 作为 sidecar；
7. units、boundary gaps 与 outer gaps 可逐字节重建原文；
8. renderer 不读取 detector score、region、hit 或 threshold。

该 threat model 只改变 detector unit list，不修改原文或移动标点。完整机械
定义见
`../semstamp_certified_defense_v2_wp1_threat_model1/THREAT_MODEL.md` 与
`ADMISSIBLE_RESEGMENTATION.md`。

### 3.2 边界集合

原始内部边界为 $B_0$，候选划分边界为 $B$。定义：

$$
i(B)=|B\setminus B_0|,\qquad
d(B)=|B_0\setminus B|.
$$

三类操作：

- insertion：$i=1,d=0$；
- deletion：$i=0,d=1$；
- relocation：$i=1,d=1$，作为一个复合边界移动。

达到最终边界集合的最小操作数冻结为：

$$
c(B,B_0)=\max(i(B),d(B)).
$$

主 threat set 允许至多一个操作：

$$
\mathcal U_1(x)=
\{B:c(B,B_0)\le1,\ B\text{ legal}\}.
$$

其中 `legal` 至少要求：

- 每个单位非空；
- 单位数至少为 2；
- 官方 tokenizer 不截断；
- 每个单位至少含一个 atom；
- 所有 internal atom gaps 均进入 score-blind 候选全集。

半径 2 和 3 只作次要分析。若 variable-$N$ exact DP 未通过 WP2，
固定 $N$ relocation 只能保留为预检，不能替代主 threat set。

### 3.3 主张范围

最终证书只声明：

> 对冻结 atom tape、renderer、legality predicate 和
> $\mathcal U_b(x)$ 中的全部划分，detector score 均高于校准阈值。

它不声明：

- 对任意自然语言改写鲁棒；
- 对任意标点或 tokenizer 变化鲁棒；
- 文本来源得到密码学证明；
- 攻击者无法删除水印。

## 4. 防御系统设计

### 4.1 模块 A：健康 baseline detector

使用冻结 SemStamp 实现和密钥参数。任何新 adapter、renderer 或 threat
set 都必须重新完成：

- official/direct $k=0$ 等价；
- 独立 null FPR；
- clean positive TPR；
- 两次 replay 一致性；
- identity 零交集。

v17 数值可作预期范围，但不能自动视为新协议的 B0 结果。

### 4.2 模块 B：exact worst-case verifier

扩展 pairwise DP，使其支持：

- 固定 $N$ relocation；
- variable-$N$ insertion/deletion；
- 每个候选单位 native legality；
- canonical witness；
- score、hit、边界和 feature digest 重算；
- 半径单调性；
- exact/approximate dominance 检查。

若 detector 在划分 $u$ 上有 $m(u)$ 条相邻边、$G(u)$ 个 hit：

$$
D(u)=
\frac{G(u)-\lambda m(u)}
{\sqrt{\lambda(1-\lambda)m(u)}}.
$$

因为 variable $N$ 会改变分母，DP 必须以完整最终统计量或足够统计量求最小，
不得只最小化 hit count 后假定单位数固定。

### 4.3 模块 C：半径特异校准

每个半径使用独立 calibration null 的完整 $C_b$ 分布确定阈值
$\tau_b$。严格使用：

$$
\operatorname{detect}_b(x)
=
\mathbf 1[C_b(x)>\tau_b].
$$

ties 留在 null 侧。test null 与 calibration null identity 零交集。

输出三值语义：

- `CERTIFIED_WATERMARKED`；
- `NOT_CERTIFIED`；
- `INVALID_OR_INCOMPLETE`。

禁止把 `NOT_CERTIFIED` 解释为“确定无水印”。

### 4.4 模块 D：worst-case-aware 编码器

防御第一版采用**预算匹配候选重排**，不立即修改底层语言模型：

1. 对每个 prompt 生成固定 $M$ 个候选；
2. 使用与 detector score 隔离的质量门；
3. baseline 从同一候选流选择第一个质量合格候选；
4. clean-score arm 最大化 $D(B_0)$；
5. SwordStamp-style arm 使用冻结 author-artifact margin；
6. robust 主 arm 对每个质量合格候选计算 exact $C_1$ 并取最大值；
7. 所有 arm 选择后使用同一 exact statistic 和阈值评估。

开发阶段允许另设 approximate arm，但它只是消融，例如：

- 限定 beam 的边界搜索；
- differentiable surrogate；
- top-$r$ 候选 unitization；
- cheap lower bound。

主实验必须报告近似选择分数与 exact certificate 的差距。若最终只能运行
approximate arm，不得称为 WP0 保留的 exact-certificate-guided defense。
完整比较合同见 `BASELINE_COMPARISON_CONTRACT.md`。

### 4.5 模块 E：冗余增强

只有候选重排 pilot 失败时，才能在新版本中考虑冗余编码。候选方案包括：

- 在多个相邻 semantic transitions 中重复目标关系；
- 多尺度或重叠单位嵌入；
- 将边界变化建模为 erasure 并加入纠错冗余；
- 生成时优化多个 score-blind unitization 的联合 margin。

冗余增强不是同一协议中的事后补救。启动前必须另立版本和门。

## 5. 数据与切分

### 5.1 Null

建议保留两个独立 null：

| 角色 | 建议数量 | 用途 |
|---|---:|---|
| calibration null | 1,000 | 每个半径冻结 $\tau_b$ |
| independent test null | 1,000 | FPR 和 CP upper |

可以复用 v17 identity 清单，但任何 renderer、adapter 或 score 变化都必须
重新计算，且公开文本许可需重新核验。

### 5.2 Positive

防御主比较必须使用新鲜、prompt 配对的 positive：

| 角色 | 建议数量 | 用途 |
|---|---:|---|
| development prompts | 200 | 选择 $M$、近似 adversary 和质量门 |
| pilot prompts | 60 | 防御 Go/No-Go |
| confirmatory prompts | 1,000 | 唯一主结果 |

confirmatory prompt 在协议冻结前不得用于任何参数、预算或策略选择。

每个 prompt 产生：

- 一个 budget-matched baseline；
- 一个 robust candidate-selection 输出；
- 完整候选计数和终态；
- 质量门原因；
- raw text SHA；
- 生成配置和随机种子。

baseline 与 robust 必须使用：

- 相同 prompt；
- 相同语言模型；
- 相同候选预算；
- 相同采样参数；
- 相同质量门；
- 相同超时与失败处理。

### 5.3 身份与泄漏

必须证明：

- null calibration/test/positive prompt identity 零交集；
- development/pilot/confirmatory prompt 零交集；
- 同一 prompt 的 baseline/robust 配对关系显式保存；
- 候选选择不访问 confirmatory exact result；
- 失败 prompt 保留在分母中。

## 6. 指标与统计计划

### 6.1 唯一主端点

主半径为 $b=1$。主端点是同 prompt 配对的 certified detection 差：

$$
\Delta_{\mathrm{cert}}
=
\Pr[C_1(x_{\mathrm{robust}})>\tau_1]
-
\Pr[C_1(x_{\mathrm{base}})>\tau_1].
$$

主张“防御有效”必须同时满足：

1. robust certified rate `>=0.20`；
2. robust certified rate 单侧 CP95 lower `>0.10`；
3. 配对差 $\Delta_{\mathrm{cert}}\ge0.10$；
4. 配对提升的单侧 95% CI lower `>0`；
5. test-null 单侧 CP97.5 FPR upper `<=0.08`；
6. clean robust TPR `>=0.80`；
7. 第 7--10 节全部门通过。

前两项沿用 v18 原先对“非空洞 certificate”的最低解释门；第三和第四项
确保新编码器相对 baseline 有实际提升。

### 6.2 次要端点

- $b=0,2,3$ certified TPR；
- fixed-threshold robust rate；
- baseline/robust clean score；
- worst-case margin：

$$
M_b(x)=C_b(x)-\tau_b;
$$

- certificate completion coverage；
- threat-set size、states、spans、pairs；
- 单篇和总体运行时间；
- 峰值显存和 RSS；
- approximate/exact gap；
- witness 操作类型分布。

次要端点不产生新的 Go 门。

### 6.3 文本质量

质量主门使用至少 200 对 confirmatory baseline/robust 文本的双人盲评：

- fluency；
- coherence；
- prompt adherence；
- factual consistency（若 prompt 有可核对事实）；
- overall pass。

要求：

- 两名独立真人 reviewer；
- 条件与顺序随机；
- reviewer 不查看 detector 分数；
- 分歧保留并报告，不用模型标签替代真人；
- robust overall pass 相对 baseline 的非劣界不低于 `-5` 个百分点。

自动指标和 LLM judge 只作辅助。

## 7. Baselines 与消融

### 7.1 必须包含的 baseline

1. 原始 SemStamp detector；
2. deterministic canonical sentence segmentation；
3. 固定数量的 multi-segmentation ensemble；
4. budget-matched baseline candidate selection；
5. robust candidate reranking；
6. exact certificate。

若能合法复现最近邻鲁棒语义水印，增加一个外部 defense baseline；否则只做
明确的 feature/claim 对齐表，不做不等价数字比较。

### 7.2 必须消融

- 候选预算 $M$；
- approximate adversary 类型；
- quality gate；
- fixed-$N$ 与 variable-$N$；
- insertion、deletion、relocation；
- $b=0,1,2,3$；
- 重新校准阈值与固定 $\tau_0$；
- robust reranking 有无；
- 近似训练、exact 测试的 gap。

消融必须使用 development 或独立 ablation split，不读取 confirmatory 主端点
后再选择配置。

## 8. 工作包与 Go/No-Go

### WP0：创新性与研究身份

任务：

- 核验 certified text watermark、segmentation-robust watermark、
  synchronization/erasure defense、AliMark、SwordStamp 和最近工作；
- 建立 attack/defense/audit claim matrix；
- 确认 max-min robust encoding 是否已有直接同类。

Go：

- 至少存在一个可明确陈述且未被最近工作覆盖的增量；
- 主贡献不依赖“certificate 就是 defense”的错误表述。

No-Go：

- 只能复现已有多尺度/子句防御；
- 无新方法或真实 certified endpoint。

### WP1-v1：冻结原 threat model

状态：**已完成；Go for WP2 design。**

交付：

- `THREAT_MODEL.md`；
- `THREAT_MODEL.json`；
- `ADMISSIBLE_RESEGMENTATION.md`；
- `ALGORITHM_CONTRACT.md`；
- `BASELINE_COMPARISON_CONTRACT.md`；
- `WP1_GO_NO_GO.md`；
- renderer、legality、半径和 tie semantics；
- 主张范围与排除项。

Go：

- 每个攻击操作可机械判定；
- threat construction 完全 score-blind；
- variable-$N$ 主 threat set 无歧义。

结果：三项全部 Pass。该结果不自动授权 WP2。

### WP2-v1：算法正确性

状态：**已完成；Algorithm Go for WP3 design。**

任务：

- 实现 variable-$N$ exact DP；
- brute-force oracle；
- tied-score、degenerate、illegal-span 和 witness 测试；
- 固定 $N$ 退化到已有 pairwise DP。

Go：

- 至少 5,000 systematic + 2,000 random 实例 exact agreement；
- 1,000 fixed-$N$ reduction 一致；
- score、decision、witness 和 tie 全一致；
- 无 NaN、非确定性或漏分区。

结果：

- systematic DP/oracle：`5,000/5,000` Pass；
- random DP/oracle：`2,000/2,000` Pass；
- fixed-`N` reduction：`1,000/1,000` Pass；
- 两次完整 replay 的 variable-`N` 语义 SHA256：
  `886e1c381f1b0c177f78f47647a933c041299eb6338b089814a619a35047afc3`；
- 两次完整 replay 的 fixed-`N` 语义 SHA256：
  `6b8081a4806c01251aa48c4382df6a694172c75379946ce1298a7b445b546c5f`；
- 裁决：`WP2_ALGORITHM_GO_FOR_WP3_DESIGN`，`wp3_authorized=false`。

### WP3-v1：官方 detector 与 baseline health

状态：**已停止；WP3 Health Stop at renderer P0。**

任务：

- official/direct adapter 等价；
- 新 renderer 下 1,000/1,000 null 和 baseline positive；
- 两次 replay。

Go：

- test FPR CP95 upper `<=0.08`；
- clean positive TPR `>=0.80`；
- positive CP95 lower `>0.75`；
- official/direct 最大误差 `0` 或预注册容差；
- replay 逐行一致。

结果：

- 输入与代码 SHA manifest：`27/27` Pass；
- fixed-byte renderer/model-free tests：`13/13` Pass；
- 完整 P0 分母：`3,000/3,000`；
- renderer valid：`2,958`；
- `P0_ALIGNMENT_FAILED/end_inside_atom`：`42`；
- 独立审计复现：Pass；
- 模型加载和新 detector score：`0`；
- 裁决：`WP3_HEALTH_STOP`，`wp4_authorized=false`。

### WP1-v2：refined-atom threat model

状态：**已完成；WP1 Go for WP2 design。**

任务：

- 保留 raw UTF-8 bytes 与冻结 NLTK units；
- 在 NLTK endpoint 处细化 lexical spans；
- 允许且仅允许 $B_0$ 上的零字节 gap；
- 两次 3,000-row model-free replay；
- 独立 raw-to-row auditor。

结果：

- renderer：`3,000/3,000` Pass；
- raw reconstruction：`3,000/3,000` Pass；
- v1 失败样本：`42/42` 保留并修复；
- refinement：42 行、59 cuts、59 个零字节 $B_0$ gaps；
- 两次 row SHA256 均为
  `e93264866ceacebcba7883d4b2597d015fce7d08ca6ef5ff2c7570f110f46751`；
- 独立 auditor：Go；
- 模型、GPU、score、certificate 和 generation 调用：`0`；
- 裁决：`WP1_GO_FOR_WP2_DESIGN`。

### WP2-v2：refined-topology 算法正确性

状态：**已完成；Algorithm Go for v2 WP3 design。**

必须重新验证：

- systematic 与 random combinations oracle；
- fixed-$N$ reduction；
- 零字节 $B_0$ gap 的 identity/deletion/relocation；
- canonical witness、cross-$m$ tie、strict tie 和半径单调性；
- 双重重放与独立审计。

v1 WP2 结果只作 regression reference，不自动构成 v2 Algorithm Go。

结果：

- systematic DP/oracle：`5,000/5,000` Pass；
- random DP/oracle：`2,000/2,000` Pass；
- fixed-`N` reduction：`1,000/1,000` Pass；
- variable-`N` / fixed-`N` 中含 zero-gap 的 case：
  `4,670 / 678`；
- zero-gap identity、deletion、relocation 和 fail-closed metadata：
  Pass；
- 两次完整 replay semantic SHA256：
  `e6a475efe7cf9ea3b206d436fb9fb9a5ab521c4965c4a3d8dfacd508e416d03f`；
- 独立 auditor：`64/64` synthetic descriptors Pass，其中 43 个含
  zero-byte gap；
- 模型、GPU、网络、远端算法任务、sealed cohort 和 detector score 调用：
  `0`；
- 裁决：`WP2_ALGORITHM_GO_FOR_V2_WP3_DESIGN`，
  `wp3_started=false`。

### WP3-v2：refined renderer 与 baseline health

状态：**P0 与 96-row detector smoke 已 Go；只允许冻结 3,000-row full
detector replay 设计，未授权 full replay、WP4 或 certificate 执行。**

只有 v2 WP2 通过后，才可另行冻结：

- 3,000-row model-free refined renderer P0；
- 96-row detector smoke；
- 两次 3,000-row official/direct detector replay；
- 独立 null FPR、clean positive TPR 与 v17 reference equality；
- 模型、显存、时间和完整分母门。

WP1 的 renderer Go 不能替代 WP3 detector health。

P0 结果：

- input manifest：`38/38` Pass；
- model-free tests：本地/远端均 `18/18` Pass；
- refined renderer：`3,000/3,000` Pass；
- v2 WP1 structural binding：`3,000/3,000` exact；
- v1 legacy failures：`42/42` retained and repaired；
- zero-byte gaps：`59/59` authorized by $B_0$；
- 两次 renderer row SHA256：
  `8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474`；
- 两次 smoke plan SHA256：
  `f4354914023a62927931e1423fa4db119cc202b6c002e765b3a79a1bd80509bf`；
- 独立 audit：`22/22` checks Pass；
- 裁决：`WP3_P0_GO_FOR_SMOKE_DESIGN`，
  `smoke_execution_authorized=false`。

Smoke design 结果：

- input manifest：`46/46` 远端 bytes/SHA/mode exact；
- smoke cohort：`96` 行，32/32/32 balanced，覆盖 42/42 risk rows 与
  59/59 zero-byte gaps；
- 本地/远端 tests：`10/10`, `10/10` Pass；
- 独立 design audit：`19/19` checks Pass；
- runner 只包含 smoke entrypoint，且 authorization 严格先于 detector
  import；
- execution attestation：model/GPU/score/certificate/generation/smoke
  均为 `0`；
- 裁决：
  `WP3_SMOKE_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION`。

该裁决只表示 smoke 设计冻结。P0 Go 和 smoke design Go 均不等于
detector health Go。

Smoke execution 结果：

- 两次 `96` 行 replay 完成，公开与 sealed replay 均逐字节一致；
- official/direct score：`192/192` exact；
- v17 reference：`192/192` exact；
- P0 structure：`192/192` exact；
- sample exclusion/supplement：`0/0`；
- 成功事务 model load：`1`，detector runtime：`11.17` seconds；
- peak VRAM：`817,988,608` bytes，约 `3.23%`；
- 首次启动在 0 行/0 score 时因 deterministic CuBLAS 环境缺失而 invalid，
  失败证据已封存；累计 process attempts/model loads 为 `2/2`；
- 独立 execution audit：`27/27` checks Pass；
- 裁决：`WP3_SMOKE_GO_FOR_FULL_REPLAY_DESIGN`。

后续 full replay 设计必须把
`CUBLAS_WORKSPACE_CONFIG=:4096:8` 固定为 pre-model hard gate。
Smoke Go 只允许 full replay 设计，不等于 detector health Go。

Full replay design 结果：

- 完整分母：`3,000` 行，三 cohort 各 `1,000` 行，双 replay；
- direct/inherited input bindings：`11/11 + 46/46` exact；
- 42/42 risk rows 与 59/59 zero-byte gaps retained；
- 本地/远端 tests：`14/14`, `14/14` Pass；
- 独立 design audit：`21/21` checks Pass；
- execution 与每次 resume 均需单独、精确绑定的 authorization；
- deterministic CuBLAS 与 offline environment 在 detector import 前校验；
- execution attestation：model/GPU/score/certificate/full replay/WP4
  均为 `0`；
- 裁决：
  `WP3_FULL_REPLAY_DESIGN_FROZEN_PENDING_EXECUTION_AUTHORIZATION`。

该裁决只表示 full replay 设计冻结，不等于 detector health Go。未获得单独
execution authorization 前禁止加载模型或计算任何新 score。

Full replay execution 结果：

- 两次 `3,000` 行 replay 完成，公开与 sealed replay 均逐字节一致；
- official/direct score 与 v17 reference：`6,000/6,000` exact；
- P0 structure：`3,000/3,000` exact；
- threshold/FPR/TPR 与 v17 逐值一致：
  `1.6667 / 4.7% / 95.4%`；
- process attempts/resumes/model loads：`1 / 0 / 1`；
- detector runtime：`593.52s`，peak VRAM：`12.06%`；
- 独立 execution audit：`29/29` checks Pass；
- 裁决：`WP3_FULL_REPLAY_GO_FOR_WP4_DESIGN`。

该裁决完成 v2 WP3 detector health，只允许 WP4 设计，不授权执行 WP4 或
certificate。

### WP4：score-blind 资源预检

禁止加载 SBERT 或计算新 score。逐篇构建完整 topology 和成本投影。

状态：**已停止；WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP。**

原 execution runner 的 fixed-`N`/variable-`N` 不一致已封存为无效执行，
不得恢复或作为 Go 证据。纠正审计证明 variable-`N` 中一个 fixed-`N`
子集已超过 pair hard gate，因此无需继续读取其余样本即可作确定性 Stop。

Go 建议门：

- 全部分母完成；
- 单篇 spans/pairs 不超过已验证 core 上限；
- sidecar 不超过冻结磁盘门；
- 两次 replay 投影 `<=72 GPU-hours`；
- 无样本删除或 threat-set 缩小；
- selected hardware、driver 和预算冻结。

若需要提高旧 50M-pair 上限，必须先单独完成新 core 的 correctness 和
maximum-scale validation，不能直接改常数。

### WP5：baseline exact certificate

目的：先回答“原系统是否已经稳健”。

Go：

- 全部 null/positive exact 完成；
- FPR 门通过；
- baseline certified rate 可解释；
- 两次 replay 和独立 audit 通过。

分支：

- baseline certified rate 很高：防御提升空间不足，重新审计研究价值；
- baseline certified rate 很低：进入 robust encoder；
- exact 不可运行：资源 Stop，不启动生成防御。

### WP6：robust encoder development

只使用 development prompts：

- 冻结候选预算；
- 选择 approximate adversary；
- 冻结质量门；
- 记录每个候选的选择原因；
- 不读取 confirmatory。

Go：

- 在 development 上 exact certified rate 有预注册最小提升；
- clean score 和质量无明显崩溃；
- 生成预算可完成；
- approximate/exact 排序相关性达到预注册门。

### WP7：60-prompt 防御 pilot

pilot 只决定是否进入 main，不作为最终论文主结果。

Go 建议：

- 60/60 prompt 有确定终态；
- robust 相对 baseline certified count 至少增加 6；
- 无 detector-feedback 泄漏；
- 质量通过率下降不超过 10 个百分点；
- 资源投影满足 main 预算。

任何门失败即冻结当前 defense 版本，不得在同一 60 prompt 上调参后重跑。

### WP8：1,000-prompt confirmatory main

执行顺序：

1. 生成并封存 baseline/robust；
2. 完成双人盲质量；
3. 冻结质量标签；
4. 运行 exact certificate replay 0；
5. 运行 replay 1；
6. 独立 auditor；
7. 计算唯一主端点；
8. 生成终态。

不得在看到 certified TPR 后修改候选预算、质量门、半径、阈值或分母。

### WP9：论文与 artifact

只有 WP8 全部门通过才撰写“有效防御”论文。

若方法门失败，允许发布：

- exact certification 方法论文；
- 系统负结果；
- 或内部技术报告；

但不得使用“segmentation-robust watermark defense”标题。

## 9. 工程与运行规范

### 9.1 环境

- Python、CUDA、PyTorch、tokenizer、模型 revision 全冻结；
- 模型权重、代码、数据和编译器保存 SHA256；
- 禁止浮动 branch/tag；
- 正式运行启用 deterministic algorithms；
- 关闭 TF32 或明确冻结数值合同。

### 9.2 运行控制

- Supervisor + `flock`；
- `autostart=false`，通过 gate 后人工启动；
- 0600 保存 sealed 输入；
- heartbeat、checkpoint 和终态原子写；
- 每个 identity 完成后再推进；
- 失败恢复必须验证协议、输入和 checkpoint SHA。

### 9.3 双重重放

正式 exact 与主统计至少两次完整 replay：

- identity 顺序一致；
- feature、score、witness、certificate digest 一致；
- 时间和资源字段不参与逐字节比较；
- 任一差异立即 Stop。

### 9.4 独立审计

auditor 不调用模型，独立复算：

- identity 和零交集；
- calibration rank；
- FPR/TPR/CP 区间；
- paired certified difference；
- witness score；
- monotonicity；
- coverage 和失败分母；
- artifact 中无 sealed 正文。

## 10. 资源策略

### 10.1 原则

- approximate adversary 用于生成选择；
- exact-certificate-guided 主 arm 对每个质量合格候选运行 exact $C_1$；
- approximate arm 单独报告，不能替代 exact 主 arm；
- exact DP 同时用于冻结评估；
- 资源不足时 Stop，不删除困难样本。

### 10.2 硬件

开发可使用 RTX 3090。confirmatory 若使用 H100，必须：

- 另立环境 manifest；
- 保留 3090 资源投影；
- 在同硬件上完成两次正式 replay；
- 不混合两种硬件的主结果。

### 10.3 预算门

正式协议冻结前必须给出：

- 生成总调用数；
- 最大候选数；
- GPU-hour 上限；
- 单篇 timeout；
- 全局 wall-clock 上限；
- 磁盘和 sidecar 上限；
- 失败计入分母的规则。

## 11. 风险登记

| 风险 | 影响 | 预防/终态 |
|---|---|---|
| baseline certificate 已很高 | 无防御提升空间 | WP5 后转为认证论文或 Stop |
| baseline certificate 为零 | robust encoder 难以救回 | WP6/7 设置最小提升门 |
| variable-$N$ DP 不可分解 | 主 threat set失败 | 算法 Stop，不退回固定 $N$ 冒充主结果 |
| v18 资源问题重现 | 无真实 endpoint | P0 score-blind Stop |
| 近似选择过拟合 | exact 主结果无提升 | development/confirmatory 隔离 |
| 文本质量下降 | 防御不可用 | 双人盲评非劣门 |
| 最近工作已覆盖 | 创新性不足 | WP0 No-Go |
| renderer 不自然 | 证书失去攻击意义 | surface-realization audit |
| FPR 校准漂移 | 结果不可解释 | 每个半径独立 null calibration |
| 只认证不改进 | 不能称为防御 | 主标题和贡献降级 |

## 12. 预期交付物

计划通过后按阶段生成：

```text
experiments/semstamp_certified_defense_v{1,2}_*/
├── PROTOCOL.md
├── THREAT_MODEL.md
├── THREAT_MODEL.json
├── CONTRACT.json
├── PLAN.jsonl
├── ENVIRONMENT.json
├── INPUT_MANIFEST.sha256
├── HEARTBEAT.json
├── CHECKPOINT.json
├── RESULTS.json
├── AUDIT.json
├── CONCLUSION.md
└── TERMINAL.sha256
```

论文表格至少包含：

- null FPR；
- clean TPR；
- baseline certified TPR；
- robust certified TPR；
- paired improvement；
- quality pass；
- coverage；
- runtime；
- threat-set规模；
- Stop/invalid 分母。

## 13. 最终裁决树

1. WP0 创新性失败：**No-Go，停止防御主线**。
2. WP1 threat model 失败：**Definition Stop**。
3. WP2 算法失败：**Algorithm Stop**。
4. WP3 detector-health 失败：**Health Stop**。
5. WP4 资源门失败：**Readiness Stop**。
6. WP5 baseline 无研究空间：**Reframe 或 Stop**。
7. WP7 pilot 失败：**Defense Stop**。
8. WP8 FPR、质量或提升门失败：**防御主张 No-Go**。
9. WP8 全部门通过：**允许形成 SemStamp certified defense 主张**。

## 14. 当前下一步

v1 的 WP1/WP2 已完成，WP3 保持 `WP3_HEALTH_STOP`。v2 refined-atom
WP1/WP2 与 WP3 detector health 已完成，WP4 保持
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`。v3 compiled core、
throughput sweep 与完整 3,000-row variable-`N` profile 均已完成；v3
终态为 `V3_VARIABLE_N_PROFILE_READINESS_STOP`。

当前计划内没有可继续执行的新 WP4 或 WP5：

1. canonical batch 64 的双 replay 上界为 `77.6152 GPU-hours`，未通过
   72 小时硬门；
2. batch 128 已证明会改变冻结 region array，不能用作预算补救；
3. 不得复用无效 83 行前缀、缩小 threat set、删除样本、减少 target
   layers 或回退 fixed-`N`；
4. 任何后续优化必须另立新版本、预先冻结优化合同与预算门，并保留本
   v3 Stop，不得追溯修改当前裁决。
