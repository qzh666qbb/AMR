# 统一稿发布渠道裁决

原裁决日期：2026-10-02；统一稿更新：2026-10-06

裁决：**选择 TMLR 作为统一稿的唯一同行评审目标；ReScience C No-Go；arXiv 仅作
后续预印本渠道。**

统一稿同时纳入SWAN接口审计与SemStamp/SimMark
certified-resegmentation方法、复现和停止证据。“投稿收口”不是独立
研究支线。两个证据流同稿呈现，但不得互相补足系统特异主张。

## 1. 候选对比

| 渠道 | 官方要求与范围 | 当前适配 | 裁决 |
|---|---|---|---|
| [TMLR](https://jmlr.org/tmlr/editorial-policies.html) | 接收揭示既有方法优缺点的实证研究和 reproducibility studies；核心标准是主张有准确、可信证据，且结果对部分读者有兴趣 | 统一稿包含接口行为、exact方法、系统复现和停止provenance，且逐层限制主张 | **Go** |
| [ReScience C](https://rescience.github.io/write/) | 要求公开实现与数据，审稿人实际重跑，并明确复现或复现失败了原工作结果 | 当前结果不是对 SWAN 已报告主结果的完整复现；sealed 正文和第三方许可也阻止完整公开重跑 | **No-Go** |
| [arXiv](https://info.arxiv.org/help/submit/) | 接收可评审的科学贡献，但不是同行评审；作者需自行提交，CS 对 review/position 稿从严 | 可在论文完成后作为 research audit 预印本，不应包装成 review/position | **Secondary** |

## 2. 为什么选择 TMLR

TMLR 的官方 scope 明确包含：

- 使用既有技术揭示方法优缺点的应用研究；
- 对已发表结果或主张的 reproducibility studies；
- 对学习系统行为的新分析。

其 acceptance criteria 不以“必须达到新 SOTA”或“方法必须足够新”为门，
而要求：

1. 主张由准确、可信、清晰的证据支持；
2. 至少有一部分 TMLR 读者会对发现感兴趣，且论文表达清楚。

当前统一稿已把主张压缩到冻结证据能够支持的范围，符合第一项。其可辩护
兴趣点是：语义水印的句级接口如何把外部分句、统计样本量和表示范围绑定
在检测链中；如何对固定token、固定`N`的完整重分句集合求精确最坏分数；
以及真实detector、数据与资源门如何限制最终certificate。

TMLR 为滚动投稿，没有固定截止日；论文需匿名、使用官方 LaTeX 模板生成
PDF，可附不超过100MB的匿名补充材料。审稿在 OpenReview 上进行，投稿后
会公开。

## 3. TMLR 风险

选择 TMLR 不等于当前证据已经足够录用。主要拒稿风险仍是：

- 30篇短文本主结果被 `N=1` 代数边界充分解释；
- 正常长度、`N` 守恒和条件FPR端点缺失；
- final1质量停止依赖模型辅助标签；
- 最终SemStamp exact certificate在score前停止，没有真实certified rate；
- SimMark完成的exact run因baseline detector不健康而不能解释为鲁棒性；
- AliMark与SwordStamp已覆盖一般结构攻击。

应对方式只能是进一步收紧主张、突出系统审计和可复现决策过程，不能新增
实验补救。若编辑认为这些发现不足以引起TMLR部分读者兴趣，应接受No-Go，
而不是把历史探索升级为新端点。

## 4. ReScience C No-Go

ReScience C 要求两名审稿人能够运行公开实现并复现结果，失败复现还应详细
说明原论文错误并建议联系原作者。当前项目：

- 没有复现失败 SWAN 原论文在其声明条件下的结果；
- 主要新增观察来自不同的短文本句界条件；
- 完整工作区含sealed正文和不可自动再分发的第三方payload；
- 当前公开最小制品尚不足以让审稿人端到端重跑全部结果。

因此把本稿投 ReScience C 会产生类型错配。

## 5. arXiv 边界

arXiv 可作为 TMLR 投稿同期或之后的预印本渠道，但需要：

- 完整英文科学论文，而不是内部决策报告；
- 正确作者与机构信息；
- 完整参考文献；
- 可解析的 LaTeX/PDF；
- 所有声称公开的代码和数据链接真实可访问。

arXiv 账号、作者同意、许可选择和最终提交必须由作者本人确认，本轮不执行
外部提交。

## 6. 执行决定

当前已生成统一TMLR英文稿和本地可编译材料。提交前仍需用户完成：

1. 作者、机构、利益冲突和伦理声明确认；
2. 公开 artifact 的许可与脱敏审核；
3. OpenReview/TMLR 账号侧提交。

这些是发布动作，不是新实验授权。
