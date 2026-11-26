# SWAN 弹性检测 v3：P1b 开发验证协议

状态：冻结，待执行。日期：2026-10-14。

## 目的与证据边界

P1b 检查 v3 非法边排除策略接入真实 AMR parser/Bank scorer 后，能否在完整
重校准的 1% 阈值下保留 v2 的开发检出和五类边界变体存活能力。

现有 30 篇正例、既有攻击和固定压力变体均已观察，只能形成开发门结论。
P1b 不使用已观察 independent Null test 估计 FPR。

## 冻结输入

- calibration：与 v2 P1 相同的 1000 篇短文本身份，但从第 0 行重新解析、
  计分并拟合 calibration；
- development：30 篇 baseline、30 篇既有句界攻击和 150 篇固定标点压力；
- 不复用 v2 的 AMR cache、144 行 partial、parser recovery journal、
  calibration 分数或 runtime artifact。

calibration 和 development 不重叠，development 不参与 calibration 拟合。

## 检测流程

1. v3 proposer 保持 P0 绑定的 v2 候选拓扑；
2. 每条唯一 Span 重新运行 AMR parser，并绑定 recovery journal；
3. selected beam 含 `ERROR/CRITICAL`、PENMAN 结构非法或 round-trip 非法的
   候选边全部标为无效；
4. 无效边不计算 Bank match，不进入 count-state DP；
5. recovery 或 AMRRecord 缺失、身份不一致时整轮停止；
6. DP 精确最大化 $\max_N U_N/\sqrt{N}$；
7. 无完整合法路径返回 `abstain`；
8. abstain 在 calibration 中使用冻结负哨兵进入无条件 Null 分布，在
   development 中强制未检出，两个阶段均保留全分母。

## 门限

同时满足才为 `Go`：

- baseline 检出至少 24/30；
- baseline 可检出条件下，五个固定变体全部检出的文档比例至少 80%；
- 选中非法边为 0；
- calibration 1000 行和 development 210 行全部保留；
- 输入、代码、模型、Bank、parser、cache 路径和 calibration SHA 可复核。

非法候选边、原因、abstain、warning 和既有句界攻击均完整报告，但不代替
主门。

## 止损

P1b No-Go 后不在现有 30 篇上继续补规则或调阈值。P1b Go 只授权准备新来源
P2，不能升级正式防御 claim。
