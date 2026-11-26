# final1 Pilot 结论

日期：2026-09-19

状态：**已完成并封存；pilot 失败（negative result）。**

## 判定

冻结的 pilot gate 重算结果为：

- 分配 source：8；
- 形成终态文档：8；
- 结构合格：6；
- baseline 质量合格：0；
- `C2` 构造：0；
- 共同质量配对：0；
- `passed: false`。

当前生成策略虽然能够生成部分结构合格文档，但 6 篇候选正文均因明显
重复、命令式句子混入、角色冲突或指代不清等篇章质量问题未通过当前冻结
标签。因此，本 pilot 的失败原因为**生成文本质量不合格**，不是攻击效果
或检测效果的负结论；本轮没有进入变换、parser/S2Match 检测或主检验。

## 停止动作

- 不解封或运行 main；
- 不在相同 source 上修改模型、prompt、停止规则或质量门后重试；
- 若继续研究，建立新实验名并使用全新 source，重新预注册生成策略；
- 保留全部调用、失败、质量和 gate 产物，不覆盖本实验。

## 证据

- manifest SHA256：
  `252908e3c00d8406b3bbc9f5a2d31b1ce074d7284fce981295d52da19697e71e`
- baseline decision SHA256：
  `2229fc80aaee914ef113da88b28c3922531c05fc10584224bdca7253357a1ae0`
- pair decision SHA256：
  `78acce6043c84f1027bbf38e9b9bd3502f6683ac699a0ba4f15a34342d9672e1`
- transforms SHA256：
  `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570`
- 调用记账：3467 次，`uncertain_or_invalid_calls = 0`，峰值价格口径费用
  USD 0.5782413。

## 评审来源限制

`auxiliary_reviews/baseline_round1/report.md` 已披露当前 A/B 标签来源为语言
模型辅助评审，不满足协议要求的“两名独立真人”评审。因此，本文件仅归档
依据当前冻结标签得到的生成可行性负结果和停止决定，不把该标签表述为正式
真人双盲证据，也不据此提出检测或攻击效果结论。
