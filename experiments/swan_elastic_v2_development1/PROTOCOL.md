# SWAN 弹性检测 v2：P1 开发验证协议

状态：冻结，待执行。日期：2026-10-14。

## 目的与证据边界

P1 检查 v2 边界提议和 count-state DP 接入真实 AMR parser/Bank scorer 后，能否在重新校准的 1% 阈值下恢复现有五类开发压力输入。

现有 30 篇正例及其攻击均已观察，只能用于开发门，不能形成正式 TPR 或鲁棒性 claim。P1 不使用已观察的 independent Null test 估计 FPR。

## 冻结输入

- calibration：`swan_elastic_length_boundary_audited2` 的 1000 篇短文本 calibration，只复用文本身份，不复用 v1 分数、阈值或 AMR 输出。
- development：30 篇 baseline、30 篇既有句界攻击和 150 篇固定标点压力，共 210 行。
- P0：`swan_elastic_v2_preflight1/PRECHECK.json` 必须为 Go，且其中绑定的 v2 代码 SHA 必须与本轮一致。

calibration 和 development 不重叠。development 不参与 calibration 拟合。

## 检测流程

1. 使用 v2 proposer 生成候选格；
2. 重新运行 AMR parser 和 Bank scorer；
3. 每条候选边必须绑定 upstream recovery journal；
4. 选中 beam 含 `ERROR/CRITICAL` 的边标为无效，不进入 DP；
5. 缺失或无法绑定 recovery 证据时整轮停止；
6. count-state DP 精确最大化 $\max_N U_N/\sqrt{N}$；
7. 无完整有效路径返回 `abstain`，保留在 calibration 或开发全分母中，不删样、不替换。

v2 使用 1000 篇短 Null 从头拟合经验 calibration。abstain calibration 样本使用固定负无穷近似哨兵进入无条件 Null 分布；开发 abstain 强制判为未检出。

## P1 门限

同时满足才为 Go：

- baseline 开发检出至少 24/30（80%）；
- 在 baseline 可检出条件分母上，五个固定变体全部检出的文档比例至少 80%；
- 所有候选边均有 recovery 证据，所有选中单元均来自有效边；
- 所有 calibration 和 development 样本保留在各自全分母；
- 冻结输入、代码、模型、Bank、parser 和 calibration SHA 可复核。

既有句界攻击存活率、各单变体存活率、abstain 和无效边数量全部报告，但不单独替代“五变体全部存活”主门。

## 止损

P1 No-Go 后不在这 30 篇上继续补规则、改词表或调阈值；收口为系统审计/负结果。P1 Go 只授权准备 P2 新来源正式确认，不能升级现有 claim。

