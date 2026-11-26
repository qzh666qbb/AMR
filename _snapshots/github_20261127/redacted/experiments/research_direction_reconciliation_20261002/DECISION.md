# 研究证据流与统一投稿裁决

原裁决日期：2026-10-02；投稿结构纠正：2026-10-06

状态：**证据流已归位；统一TMLR投稿；无新实验获授权。**

> 2026-10-06纠正：本文件原先正确区分了SWAN与certificate的系统特异
> 证据边界，但错误地把这种证据隔离延伸成投稿隔离。当前只有一篇投稿：
> SWAN审计与certified-resegmentation完整纳入统一稿；“投稿收口”是交付
> 阶段，不是第三条研究支线。

## 1. 裁决

当前研究主线仍是：

> 在正常长度、质量合格的 SWAN 水印文本上，保持检测单元数 `N` 不变，
> 仅改变句界位置，是否会降低检测；若会，真实 parser 候选表示和固定
> AMR bank 匹配是否随之变化。

这对应 `CLAIM_EVIDENCE_MATRIX.md` 的 CL04--CL08。final1 和
source-anchored 两条确认路线都已在检测前进入 Branch C，故这些主张仍为
未确认。当前可交付物是范围受限的 Branch C 系统审计，不是完整攻击机制
论文。

`certified_resegmentation_wp2_*` 是 2026-09-22 后另立的独立证据流。
它研究 SemStamp/SimMark 检测结果在合法 word-preserving resegmentation
集合上的最坏情况认证，不使用 SWAN 主线的正常长度 count-neutral 主端点，
也不产生 SWAN 的 parser、S2Match 或 AMR-bank 机制证据。因此该支线不能
补齐或升级 CL04--CL08。该限制只针对主张互证，不表示另投一篇论文；
它与SWAN证据流共同进入统一TMLR稿。

## 2. v18 的含义

v17 只证明冻结 SemStamp detector 的健康门通过。v18 随后完成 3,000 条
score-blind B1 readiness，但在任何正式 certificate score 前触发三项
冻结 Stop 门：

| 门 | 阈值 | 观测 |
|---|---:|---:|
| 单篇 pruned pairs | `<=50,000,000` | `78,642,945` |
| 单篇 all-allowed pairs | `<=50,000,000` | `83,540,900` |
| 两次 replay 预算 | `<=72 GPU-hours` | `86.6501 GPU-hours` |

模型、region、score、threshold、generation 和 certificate 调用均为 0，
没有产生 threshold、FPR、TPR、witness 或 certified rate。v18 的结论只
是“当前 exact 实现和冻结预算不足”，不是 SemStamp 鲁棒性结论，更不是
SWAN 主线结论。

## 3. 为什么不继续 v19

继续 v19 只会回答“如何扩大 exact core 容量或预算”的工程问题，不能回答
SWAN证据流缺失的count-neutral行为端点，也不能在当前冻结预算内补出
certificate实证主端点。它会继续扩大工程链，而不是提高统一稿现有证据的
可解释性。

因此：

- 不创建 v19；
- 不把 cheap-bound-only 改写为 v18 exact 的替代结果；
- 不删除 calibration index 800，不缩小 threat set，不提高 v18 门后补跑；
- 不因 v17 B0 Go 自动继承任何后续执行授权；
- v18 历史终态和全部 SHA 保持不变。

## 4. 当前唯一下一步

当前没有活动实验任务。唯一获授权的研究工作是使用冻结证据整理统一
TMLR稿和投稿材料，不新增生成、parser、S2Match、detector、certificate
或付费 API 观察。

执行更新：上述证据稿整理和预投稿审计已于2026-10-02完成。裁决为内部
技术报告Go、主会立即投稿No-Go。随后按冻结协议使用唯一一次文献刷新，
选择TMLR作为同行评审目标；2026-10-06已将原SWAN-only稿重构为纳入
全部研究内容的统一匿名英文稿，详见
`experiments/swan_branch_c_final_literature_refresh_20261002/`。当前没有
活动研究任务；外部提交待作者和许可确认，不授权第二次刷新或新实验。

若未来重新提出实验，必须先形成新的研究问题与投稿价值论证，并获得显式
授权。历史协议中的“若继续”条件只定义未来重启门，不构成当前待办。

## 5. 远端停止态核验

2026-10-01T19:28:05Z 核验
`[REDACTED]:/workspace/amr-certified-resegmentation-wp2`：

- `wp2-v18-b1` 为 `STOPPED / Not started`；
- readiness 与 gate 均为 `EXITED`；
- 三个 v18 Supervisor program 均为 `autostart=false`；
- 无 v18 runner 或 supervisor 匹配进程；
- 未配置自动后继任务。

机器可读裁决见 `DECISION.json`。
