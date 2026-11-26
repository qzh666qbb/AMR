# SWAN 文献创新性审计与论文主线决策

冻结日期：2026-09-16

> **2026-09-19 BRANCH C UPDATE / SUPERSEDED POSITIONING：**
> 本文件保留 2026-09-16 时点的检索、版本和历史选题决策。final1 后续在
> 生成质量 pilot 停止，故下文“攻击 + 机制审计”完整论文定位及自然文本
> 机制归因不再是当前结论。当前文献矩阵、可写主张和防御处理以
> [`BRANCH_C_UPDATE.md`](BRANCH_C_UPDATE.md) 为准；旧数值和文字保留用于
> 追溯，不授权新增实验。

**最终选择：以“攻击 + 机制审计”为论文主线，不以“分割无关防御”为当前论文主线。**

建议标题：

> Sentence Semantics Are Not Document Semantics: A Segmentation Audit of AMR Watermarking

这不是“首个句界攻击”论文，也不是新的通用改写攻击算法。可辩护的定位是：对 SWAN 的句级 AMR 检测假设进行系统特异的因果审计，分离检测单元数、whole-graph S2Match 归一化和神经重解析三条路径，并检验该现象是否迁移到非 AMR 水印。

## 1. 审计范围与判定规则

本轮核对了论文原文、公开实现和当前项目证据。检索覆盖 SWAN、AliMark、SwordStamp/EDA、SIRA、DIPPER、WaterPark、RLCracker 和 Chainwash，并对有公开实现且与主张直接相关的仓库固定了核验版本。

冲突等级按“可写主张”而不是按论文题目判定：

- **高冲突**：已有工作已明确提出同一现象、机制或防御原则，不能再作为首次贡献。
- **中冲突**：研究问题或威胁模型相近，但对象、因果分解或实证结论不同；只能作窄化后的系统特异贡献。
- **低冲突**：主要作为攻击强度、质量或评测协议基线，不直接覆盖核心主张。

这是截至冻结日期的定向新颖性审计，不是覆盖全部数据库和引文网络的系统综述。未检索到直接攻击 SWAN 句界或拆解其 AMR 匹配机制的先行论文，只能表述为“在本轮检索范围内未发现”，不能表述为不存在相关工作。

## 2. 攻击与机制文献矩阵

| 工作 | 已覆盖内容 | 是否直接研究句界 | 是否研究 SWAN/AMR | 与本项目的冲突 | 对论文定位的约束 |
|---|---|---:|---:|---|---|
| [SWAN](https://arxiv.org/html/2605.04305v1) | AMR 模板注入、逐句 AMR 匹配、one-proportion z 检验；主张语义保持复述应保留语义水印 | 否 | 是 | 基线工作 | 必须针对其实际检测定义和公开实现，不能泛化为所有语义水印 |
| [AliMark](https://arxiv.org/html/2605.29434v1) | 将 sentence splitting/merging 明确视为句级水印的结构扰动；RS 枚举 re-merge/re-split，ABSA 做对齐；指出 3--4 句短文本统计功效不足 | 是 | 否 | **高**：一般句界攻击；**中**：SWAN 特异机制 | 禁止声称首次发现句级水印对拆句/合句敏感；必须比较其攻击与对齐思想 |
| [SwordStamp / EDA](https://arxiv.org/html/2608.27666v1) | 分离 rewording、reordering、resegmentation；代码含 `merge_adjacent`、`split_midpoint`、`boundary_exchange`、`uniform_rechunk`；明确讨论单元数对 z 统计量的影响 | 是 | 否 | **高**：零词汇重分句和样本数机制 | 禁止把“改句界降低 n”作为新攻击或新机制；最近邻基线必须进入最终实验 |
| [SIRA](https://openreview.net/forum?id=fE3kgW7kMp) | 按 token self-information 定向掩码和重写 | 否 | 否 | 低 | 作为定向改写基线；当前结果必须标为 SIRA-adapted |
| [DIPPER](https://arxiv.org/abs/2303.13408) | 可控词汇差异和内容重排的段落复述；训练对齐允许译者拆句/合句 | 非因果主线 | 否 | 低 | 作为强段落复述基线；本地替代实现不能称官方等价复现 |
| [WaterPark](https://arxiv.org/html/2411.13425v3) | 多水印、多攻击的统一鲁棒性评测，强调固定 FPR 下比较 | 否 | 否 | 低至中 | 约束评测协议：必须报告实际 FPR、TPR 和攻击质量，不能只报固定 z 逃逸 |
| [RLCracker](https://arxiv.org/html/2509.20924v2) | 零检测器访问的 RL 自适应攻击与 robustness radius，覆盖多类 token/sampling 水印 | 否 | 否 | 中：自适应攻击叙事 | 禁止把多候选选优包装成通用最坏情况攻击；突出 SWAN 因果审计 |
| [Chainwash](https://arxiv.org/html/2605.05503v1) | 面向 diffusion LM 水印的多步重写攻击 | 否 | 否 | 低 | 仅作多步重写相关工作，不是 SWAN/AMR 的直接先行结果 |
| 本项目 | 250 段结构改写；独立 30 段句界确认；严格标点干预；句数/命中率代数拆分；组合图/重解析图拆分；跨 KGW/SynthID 检验 | 是 | **是** | 剩余空间为 SWAN 特异审计 | 贡献必须落在目标系统、因果分解和边界条件，而不是攻击原语本身 |

### 2.1 可保留的经验贡献

1. **SWAN 特异的严格句界反例。** 在 30 个独立五句基线上，仅把句末标点替换为分号、保持词汇与词序不变，固定阈值逃逸从 1/30 变为 30/30；精确按分号恢复五个检测单元后回到 1/30。
2. **两类效应的显式分离。** 句数减少给出 one-proportion z 的确定性功效上限；实际 AMR 模板命中率下降解释上限之外的损失。该分解针对 SWAN，但“较少单元降低统计功效”本身已被 SwordStamp 覆盖。
3. **whole-graph 评分路径的量化。** 在 108 个已接受目标上，S2Match F1 中位数从原组成图 0.8197 降到确定性组合图 0.4502，合句重解析图为 0.5200；precision 的中位下降大于 recall。该现象由评分定义预期，只能作为 SWAN 实现审计和定量归因，不能称为新算法机制。
4. **排除当前资产上的 parser-drift 主导解释。** 合句重解析相对确定性组合图并未造成额外总体损失，说明当前 pair 的失败无需诉诸重解析漂移。该结论限定于现有低质量 oracle 资产。
5. **初步系统特异性。** 冻结的 SWAN 句界攻击在 KGW 和 SynthID-Text 上无反馈 Valid ASR 为 0/30 和 1/30。由于文本长度和生成模型不匹配，目前只能作为支持性证据，不能作为已完成的跨水印因果结论。

## 3. 分割无关防御文献矩阵

| 路线 | 已有或当前方法 | 现有证据 | 创新冲突/技术状态 | 决策 |
|---|---|---|---|---|
| AliMark | RS 重构候选 + ABSA 比特序列对齐 | 论文已把拆句/合句作为主要结构扰动处理 | 通用“重分句后对齐检测”高冲突 | 不作为本项目首次防御贡献 |
| SwordStamp | 固定 valid set + 确定性子句 `semspan`；在 EDA-S 下评测 k-SwordStamp | 已给出分割更稳健的检测设计和攻击结果 | 通用“子句级分割无关检测”高冲突 | 必须作为最近邻防御工作，不能复述其原则 |
| 本项目：局部多实例证据 | 局部 coverage/precision、节点去重、证据计数 | 36 条规则在开发集三种表示均为 0/15；锁定 holdout 原图 1/15、重解析 0/15 | 已明确失败 | 停止当前规则 |
| 本项目：模板特异性经验尾 | calibration 经验尾 + top-k 聚合 | 最佳规则原图 4/15、重解析 2/15，未过 8/15 双门 | 已明确失败 | 停止当前规则与同资产调参 |
| 本项目：关系锚定 motif | 直接关系子图枚举和候选排序 | `relation_coverage` recall@5 原图 41/56、重解析 33/56，分别比门槛少 1 | 接近但未过门；粗类型并列严重 | 不扩大 top-k；仅保留为未来排序研究 |
| 候选未来方法 | context-conditional likelihood 或学习式候选排序 | 尚无冻结结果 | 可能形成 AMR 特异增量，但需要新方法、新开发资产和完整 FPR/TPR 闭环 | 不进入当前论文主线 |

防御方向同时面临两个问题：其一，AliMark 和 SwordStamp 已占据一般性的重分割/子句检测空间；其二，本项目三条 AMR 特异路线均未产生可报告的成功防御。因此当前选择防御论文意味着必须先完成一个新的候选建模方法，再做独立校准和攻击评测，既没有现成结果，也无法仅靠阈值修补获得。

## 4. 逐主张冲突判定

| 候选主张 | 判定 | 可否写入摘要 |
|---|---|---:|
| “首次发现句级水印对拆句/合句敏感” | 被 AliMark、SwordStamp 直接覆盖 | 否 |
| “首次提出零词汇句界攻击” | 被 SwordStamp 的结构原子直接覆盖 | 否 |
| “首次指出句数下降削弱 z 检验” | 被 AliMark/SwordStamp 覆盖，且有直接统计定义解释 | 否 |
| “首次提出子句级或分割无关检测” | 被 AliMark/SwordStamp 覆盖 | 否 |
| “发现大图导致 S2Match precision 稀释” | 可量化，但属于评分定义的预期结果 | 否，不能作为独立算法创新 |
| “系统审计 SWAN 的句界假设并做因果分解” | 本轮未发现直接先行工作；与通用句界论文有中等邻近性 | **是，需限定检索范围和系统对象** |
| “边界恢复可逆转严格标点干预结果” | SWAN 特异、因果证据直接 | **是，作为机制证据** |
| “parser drift 不是当前资产的主导原因” | SWAN 特异的排除性结论 | **是，需保留资产限制** |
| “该攻击只对 SWAN 有效” | 当前跨水印实验有长度和生成混杂 | 暂否；完成匹配对照后才能写 |
| “提出有效的分割无关 AMR 防御” | 三条路线均未通过预注册门 | 否 |

## 5. 最终选题

### 5.1 选择

选择 **攻击机制论文**，但将论文类型收窄为“SWAN/AMR 水印的 segmentation audit 与 failure decomposition”，不把方法包装成新的通用攻击算法。

主问题应是：

> 当文本语义与词序基本保持不变时，SWAN 的检测结论是否仍依赖外部句界；若依赖，检测单元数、whole-graph 匹配归一化和神经重解析分别贡献什么？

摘要中的核心结论应按以下顺序组织：

1. 严格边界干预建立因果反例；
2. 统计功效和 AMR 匹配分量拆解失效路径；
3. exact restoration 证明失败与检测分割直接相关；
4. 最近邻攻击和非 AMR 水印对照界定结论边界；
5. 防御预检只放讨论或负结果附录。

### 5.2 为什么不选防御

| 维度 | 攻击 + 机制审计 | 分割无关防御 |
|---|---|---|
| 通用概念冲突 | 高，但可收窄为 SWAN 特异因果审计 | 高，AliMark/SwordStamp 已给出直接方案 |
| 当前正结果 | 250 段攻击、30 段确认、图级拆分、跨水印初测 | 三条路线均未过开发门 |
| 投稿前新增技术 | 主要是匹配基线、正常长度复验和独立质量/FPR | 需要新排序模型、独立训练/校准及完整攻击评测 |
| 失败风险 | 中 | 高 |
| 当前可形成的诚实叙事 | 完整 | 不完整 |

## 6. 投稿前最小实验清单

以下是攻击机制主线的必要项，不再以提高 ASR 为目标。

1. **正常长度、质量合格的独立最终集。** 使用冻结且可追溯的 SWAN 生成链路；清楚区分官方代码与本地适配。长度至少包含不会仅因 `n` 太小而必然低于阈值的层。若主比例要求最坏 95% Clopper--Pearson 区间总宽度不超过 20 个百分点，单一主层至少需要 104 篇独立文档；配对差异另做预注册功效分析。
2. **最近邻结构攻击的同预算复现。** 在相同文本、相同无反馈预算和相同质量门下实现或调用 SwordStamp 的 `merge_adjacent`、`boundary_exchange`、`uniform_rechunk`，并加入普通复述。AliMark 的重构攻击作为方法级对照；若声称优于强复述，再补官方等价 DIPPER，否则删除该比较主张。
3. **在最终质量集上重复因果拆分。** 每篇同时保存原分句、严格标点合并、精确边界恢复、确定性组合 AMR、合并文本重解析；统一报告检测单元数、green 数、z、S2Match precision/recall/F1。该实验必须验证正常长度下仍存在命中率路径，而不只是短文本的代数上限。
4. **独立 FPR 与未攻击 TPR。** 用领域和长度匹配的人类文本独立校准/测试；同时报告 SWAN 官方阈值和固定目标 FPR 下的结果。任何多切分取最大值的检测流程都必须整体重新校准。
5. **盲质量验证。** 在检测分数不可见时完成语义保持、事实一致性和自然度判断，报告全分配分母、无合格候选失败和评审一致性。不能按检测结果筛掉困难样本。
6. **条件性跨水印匹配实验。** 只有要保留“SWAN 特异性”主张时才必做：统一生成模型、文本长度、提示和攻击预算后比较 SWAN、KGW、SynthID-Text；否则将现有 0/30 和 1/30 降为附录观察。

完成前 5 项即可形成攻击机制论文的最小闭环；第 6 项决定能否保留跨水印特异性主张。

## 7. 冻结停止项

- 不再追求更高的反馈选优 ASR，也不把 87.2% 继续向上推作为主任务。
- 不再声称一般性的句界攻击、句数机制或子句防御为首次提出。
- 不再通过增大 top-k 挽救 relation-motif 预检；41/56 和 33/56 仍是未过门。
- 不再在同一开发资产上放宽局部 coverage、precision、文档阈值或经验尾规则。
- 不再依赖单次提示词完成严格长度控制或 microfact 构造。
- 不把确定性组合图的 precision 稀释包装成机制发明，也不把当前低质量 oracle 资产外推到自然长文本。
- 不在缺少官方模型/配置时把 SIRA-adapted 或本地 DIPPER 替代称为等价复现。
- 在长度和生成模型未匹配前，不把 KGW/SynthID 结果写成普遍的水印特异性结论。
- 当前论文不要求成功的新防御。防御只在“新开发资产 + context-conditional/学习式排序 + 预注册候选门”同时就绪后重启。

如果正常长度最终集上只剩 SwordStamp 已描述的 `sqrt(n)` 效应，且没有 SWAN 特异的匹配归一化或边界恢复证据，则停止将其包装为完整新方法论文，改为系统审计/短文定位，而不是扩大搜索预算制造更高 ASR。

## 8. 来源与版本固定

| 项目 | 论文/页面 | 核验代码版本 |
|---|---|---|
| SWAN | [arXiv:2605.04305v1](https://arxiv.org/html/2605.04305v1) | [amazon-science/SWAN](https://github.com/amazon-science/SWAN) `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a` |
| 本地 SWAN 适配 | - | [qzh666qbb/AMR](https://github.com/qzh666qbb/AMR) `6f2a7df11aaed0d86a0aeb7abb724d6f8c154b96` |
| AliMark | [arXiv:2605.29434v1](https://arxiv.org/html/2605.29434v1) | [imethanlee/AliMark](https://github.com/imethanlee/AliMark) `975039c390078e17b913dc88f5e873a3f62fdf37` |
| SwordStamp | [arXiv:2608.27666v1](https://arxiv.org/html/2608.27666v1) | [D-Diaa/SwordStamp](https://github.com/D-Diaa/SwordStamp) `b7925dc76d56403ee94f80c9b7737c6d10306088` |
| SIRA | [OpenReview](https://openreview.net/forum?id=fE3kgW7kMp) | [Allencheng97/Self-information-Rewrite-Attack](https://github.com/Allencheng97/Self-information-Rewrite-Attack) `eeae0b50bc64bed3e9730ef43d48da5a182983a0` |
| DIPPER | [arXiv:2303.13408](https://arxiv.org/abs/2303.13408) | [martiansideofthemoon/ai-detection-paraphrases](https://github.com/martiansideofthemoon/ai-detection-paraphrases) `95f3e2cb5e239929a1fc4bed26bf93f2c368da31` |
| WaterPark | [arXiv:2411.13425v3](https://arxiv.org/html/2411.13425v3) | [JACKPURCELL/sok-llm-watermark](https://github.com/JACKPURCELL/sok-llm-watermark) `76b66dfa604075c9c79be71dcaebb5afe652d882` |
| RLCracker | [arXiv:2509.20924v2](https://arxiv.org/html/2509.20924v2) | [OTTO-OTO/RLCracker](https://github.com/OTTO-OTO/RLCracker) `bb78b6ced7d756a9ee36b4b2129e184fa0c9161d` |
| Chainwash | [arXiv:2605.05503v1](https://arxiv.org/html/2605.05503v1) | 本轮未固定公开实现 |

上述 commit 是本轮核验时的仓库版本，不自动等同于论文作者用于最终实验的私有或提交版本。本地 AMR 仓库当前含未提交和未跟踪实验资产，因此 `6f2a7df...` 只是基础 `HEAD`；现有结果的精确恢复还必须依赖各实验目录中的 manifest、缓存与审计记录。
