# SWAN 文献与创新定位 Branch C 更新

更新日期：2026-10-02

状态：**当前文献定位依据。** 本文件基于 2026-09-16 已冻结的原文与代码
核验结果，结合 final1 pilot 的 Branch C 判定修订论文定位。它不是投稿前
唯一一次最终文献刷新的原始记录。2026-10-02 已按冻结协议完成该次刷新：
没有发现直接复现 SWAN 严格 A-B-A 的新工作；SWAN 与 AliMark 的正式发表
状态分别核验为 ACL 2026 Main 和 ICML 2026 regular；SwordStamp 仍为
arXiv v1；WaterPark 从旧表的 v3 更新为 v4。刷新不改变 Branch C 主张，
也没有触发新实验。完整记录见
`experiments/swan_branch_c_final_literature_refresh_20261002/`。

> 2026-10-06投稿结构纠正：下文定位只约束统一稿中的SWAN证据流。最终
> TMLR稿同时纳入既有certified-resegmentation方法与系统证据；这不改变
> 本文件对SWAN主张和最近邻的裁决，也不构成第二次文献刷新。

## 1. 当前裁决

当前可辩护的论文类型是：

> 对 SWAN 短文本固定阈值和句级检测接口的范围受限复现实证审计。

不再采用旧报告中的“完整攻击机制论文”定位。final1没有形成正常长度、
质量合格的确认cohort；独立source-anchored Pilot又因结构仅5/8通过而在
质量前停止。两者均未运行句数守恒变换、条件特异FPR或检测主端点。因此，
当前不能声称：

- 已确认正常长度、`N` 守恒的句界效应；
- 已分离 parser、候选图作用域和匹配归一化的自然文本因果贡献；
- 已确认 SWAN 相对其他水印的特异效应；
- 已得到有效的分割无关检测方法；
- 句界攻击原语或 unit-count 统计效应具有首创性。

最终刷新后，同行评审目标收敛为 TMLR：其官方 scope 接收揭示既有方法
优缺点的实证研究和 reproducibility studies，且评审强调主张与证据匹配。
ReScience C 因公开端到端重跑和 replication 类型要求不匹配而 No-Go；
arXiv 只作为后续预印本渠道。该 venue 选择不改变论文主张。

## 2. 当前最近邻矩阵

| 工作 | 已覆盖内容 | 对当前稿件的约束 | 当前用途 |
|---|---|---|---|
| [SWAN](https://arxiv.org/html/2605.04305v1) | AMR 模板注入、逐句匹配、one-proportion z 检验；RealNews 和选定复述条件下的实证鲁棒性 | 必须承认其已报告结果；只审计实际检测接口 | 被审计系统 |
| [AliMark](https://arxiv.org/html/2605.29434v1) | sentence splitting/merging、重构和比特对齐；讨论短文本统计功效 | 已覆盖一般句界扰动和重构检测思路 | 高邻近工作 |
| [SwordStamp/EDA](https://arxiv.org/html/2608.27666v1) | resegmentation、`boundary_exchange`、`uniform_rechunk` 及检测单元数效应 | 已覆盖零词汇重分句原语、unit-count 机制和子句检测 | 最接近的结构攻击与缓解基线 |
| [SIRA](https://openreview.net/forum?id=fE3kgW7kMp) | self-information 定向掩码与重写 | 本地实验配置只能称 `SIRA-adapted` | 历史方法级基线 |
| [DIPPER](https://arxiv.org/abs/2303.13408) | 可控词汇差异和内容重排的段落复述 | 未完成官方等价复现时不得声称优于 DIPPER | 相关强复述工作 |
| [WaterPark](https://arxiv.org/html/2411.13425v4) | 多水印、多攻击的统一鲁棒性评测 | 新检测流程必须报告独立实际 FPR、TPR 和质量 | 评测规范 |
| [RLCracker](https://arxiv.org/html/2509.20924v2) | 零检测器访问的 RL 自适应攻击与 robustness radius | 历史反馈选优不能包装为通用最坏情况攻击 | 自适应威胁模型邻近工作 |
| [Chainwash](https://arxiv.org/html/2605.05503v1) | 面向 diffusion LM 水印的多步重写攻击 | 不直接覆盖 SWAN 或 AMR 句界接口 | 广义重写背景 |

当前检索范围内没有发现直接报告 SWAN 严格标点 A-B-A
`1/30 -> 30/30 -> 1/30` 的先行工作。该句只描述 2026-09-16 已完成的
定向检索范围，不构成系统综述意义上的不存在证明。

## 3. 已覆盖主题与剩余空间

| 主题 | 既有工作是否覆盖 | 本项目当前增量 |
|---|---|---|
| merge/split 作为攻击原语 | AliMark、SwordStamp 已覆盖 | 无算法首创 |
| 零词汇 resegmentation | SwordStamp 已覆盖 | 无算法首创 |
| 较少检测单元降低 z 统计功效 | AliMark、SwordStamp 已覆盖 | 仅核验 SWAN 的具体公式与入口差异 |
| 重分句或子句级检测 | AliMark、SwordStamp 已覆盖 | 当前没有成功的新防御 |
| SWAN 短文本句界 A-B-A | 本轮定向检索未见直接复现 | 30 篇既有短文本上的系统行为审计 |
| SWAN 正常长度、`N` 守恒效应 | 未由当前证据回答 | 开放问题；两条Pilot均未产生端点 |
| SWAN 真实候选图因果路径 | 未由当前证据回答 | 开放问题；人工图不足 |

因此，创新只能落在**特定系统、特定短文本行为和证据边界审计**，不能落在
攻击原语、统计现象或分割无关防御原则上。

## 4. 基线处理

### 4.1 普通复述

既有独立三臂实验在相同 30 个 source、相同 `K=4` 候选预算和相同历史
质量门下比较普通复述、仅句界重组与完整 Plan E。普通复述的有反馈和
无反馈 Valid ASR 均为 `2/30`。该比较保留为历史方法排序，不升级为正常
长度确认结果，也不替代条件特异 FPR。

### 4.2 SIRA 与 DIPPER

现有 SIRA 结果始终写作 `SIRA-adapted`。由于本地模型、硬件与调用配置
不等价于原论文，不报告官方 SIRA 复现。

当前稿件不声称优于强段落复述，也不包含官方等价 DIPPER 结果，因此不启动
新的 DIPPER 实验。DIPPER 只作为相关工作出现。

### 4.3 SwordStamp 与 AliMark

两条正常长度生成路线均在质量或结构门停止，未形成可用于同预算最近邻
复现的正常长度最终集。
因此不运行 SwordStamp/EDA 或 AliMark 新基线，也不以缺失基线支持优越性
主张。两者在正文中用于界定：一般 merge/split、boundary exchange、
unit-count 和子句检测均已有先行覆盖。

## 5. 当前可写与不可写主张

| 主张 | 当前裁决 | 依据 |
|---|---|---|
| SWAN 短文本判定依赖外部句界 | 可写，严格限定 | 五单元 A-B-A 行为端点 |
| `N=1` 时公开公式阈值不可达 | 可写为代数事实 | `z_max=sqrt(3)<2.33` |
| 正常长度、`N` 守恒后仍有下降 | 不可写 | final1 未运行 H2 |
| 真实候选匹配是自然文本主要路径 | 不可写 | 缺 H2/M1；人工图仅为 scorer 诊断 |
| parser 的变化可从真实失效中排除 | 不可写 | 缺合法自然文本对照 |
| 句界攻击只对 SWAN 有效 | 不可写 | KGW/SynthID 对照长度和模型未匹配 |
| 本项目提出有效分割无关防御 | 不可写 | 三条路线均未通过开发门 |
| 本项目首次提出句界攻击 | 不可写 | AliMark、SwordStamp 已覆盖 |

## 6. 防御文献与本地负结果

| 路线 | 冻结结果 | 当前处理 |
|---|---|---|
| AliMark RS + ABSA | 已处理拆句/合句后的重构与对齐 | 最近邻，不作本项目贡献 |
| SwordStamp `semspan`/k-SwordStamp | 已给出更稳健的子句级检测设计 | 最近邻，不复述其原则 |
| 本地局部 multi-instance | 36 条规则在开发集三种表示均为 `0/15` | 停止，不调同一网格 |
| 本地模板经验尾 | 原图 `4/15`、重解析 `2/15`，未过 `8/15` 双门 | 停止，不解锁 holdout |
| 本地 relation motif | 原图/重解析 recall@5 为 `41/56`、`33/56`，各差一个过门 | 停止，不扩大 top-k |
| 现有重新分句 | 攻击有效逃逸 `23/30 -> 19/30`，配对 `p=.125` | 仅作 mitigation clue |
| 精确保存跨度恢复 | 短文本固定阈值下恢复原判定 | 机制可逆性，不是部署防御 |

任何改变检测流程的未来方法都必须整体重新 calibration，并在独立 human
test 报告实际 FPR。现有负结果不能通过后验阈值或 top-k 调整升级。

## 7. 版本固定与后续规则

本更新沿用 2026-09-16 报告固定的来源和版本：

| 项目 | 核验代码版本 |
|---|---|
| SWAN | `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a` |
| AliMark | `975039c390078e17b913dc88f5e873a3f62fdf37` |
| SwordStamp | `b7925dc76d56403ee94f80c9b7737c6d10306088` |
| SIRA | `eeae0b50bc64bed3e9730ef43d48da5a182983a0` |
| DIPPER | `95f3e2cb5e239929a1fc4bed26bf93f2c368da31` |
| WaterPark | `76b66dfa604075c9c79be71dcaebb5afe652d882` |
| RLCracker | `bb78b6ced7d756a9ee36b4b2129e184fa0c9161d` |
| Chainwash | 未固定公开实现 |

RLCracker 的准确冻结提交仍以原报告第 8 节为准；若本表与原报告不一致，
必须在投稿前刷新时重新核对，不能据此运行代码。

投稿前唯一一次文献刷新已于2026-10-02使用完毕。七个已知官方代码仓库
HEAD 均与2026-09-16冻结值一致；论文版本和新增广义句级工作见最终刷新
记录。此后不再以投稿准备为由执行第二轮检索，也不得由新文献触发对已观察
source 的后验实验。
