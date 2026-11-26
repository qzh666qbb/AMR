# 第三篇完整半径：合同已对齐，资源准备仍 Stop

日期：2026-10-25  
终态：**`V4_FULL_RADIUS_READINESS_STOP`**

原半径的工程覆盖差异已在独立 v4 中修正，并通过本地与 Linux 的无模型
正确性检查。资源重审给出更明确的结论：在保持原 72 小时门限、冻结费率、
完整样本与精度合同的条件下，扩大半径后的完整计算不能通过预算门。
本轮完成的是合同与 readiness 审计；新全量 profile 没有执行。

## 合同与覆盖

原公式保持为：

$$
\mathcal U_b=\{B:\operatorname{legal}(B),\max(|B\setminus B_0|,
|B_0\setminus B|)\le b\}.
$$

Python 调度直接使用请求半径 b；C++ 移除 `b>m0` 的入口拒绝条件。
其余 DP、候选位置约束、合法性与计数逻辑不变。保留 v2 refined renderer、
原文字节和全部 gap，b 取 0、1、2、3。

| 覆盖项 | 旧 v3 | 修正 v4 |
|---|---|---|
| 半径规则 | `min(b,m0)` | `b` |
| 原边界数 1、请求 b=2 | 28 篇截到 b=1 | 纳入完整 b=2 目标层 |
| 原边界数不足 3、请求 b=3 | 155 篇截到 b=1/2 | 纳入完整 b=3 目标层 |
| 完整输入分母 | 3,000 篇 | 同一 3,000 篇 |
| 目标层总数 | 46,501，已 profile | 47,332，已逐行建立计划 |
| 新增目标层 | — | 831，未做真实输入 profile |

有限原子全集只限制最终边界数不能超过 n−1。新增边界数不再受 m0 限制。
旧 v3 的协议、代码、结果 SHA 和 Resource Stop 保持原身份。

参见：[v4 协议](PROTOCOL.md)、[冻结合同](CONTRACT.json)、
[完整半径逐行计划](CORRECTED_RADIUS_PLAN.jsonl)。

## 正确性检查

macOS 与 Linux 分别执行：

- 5,000 个系统实例，其中 643 个实例满足 b>m0；
- 2,000 个随机合法性实例，其中 372 个满足 b>m0；
- 219 个空 threat-set 实例均 fail closed；
- 1,000 个共同适用域实例，v3/v4 输出逐字节相同；
- 小 m0 纯插入、native-pruned profile、完整目标层专项；
- 原子 checkpoint 恢复、输入身份漂移拒绝、readiness Stop 阻断执行。

各实例的计数、insertion histogram 与 canonical witness 对照独立
combinations oracle；全允许实例另用二项式计数核对。每批重复执行输出
逐字节相同，两平台的 oracle 摘要也相同：

```text
68453d1a3e54133a631f94ebb63e0174be0ca9618b6f3c0ae803b81f7f44cc70
```

这些是合成 CPU 正确性检查，没有加载真实 SemStamp 模型、生成语义特征
或产生真实证书。计数与覆盖的通过不代表 FPR、TPR 或 certified rate 通过。

参见：[本地结果](LOCAL_CORRECTNESS.json)、[Linux 结果](LINUX_CORRECTNESS.json)、
[Linux 构建身份](LINUX_BUILD.json)。

## 资源重审

[独立资源审计](RESOURCE_AUDIT.json)对旧 3,000 行账本重新核算，
25/25 项检查通过：分母、42 个 refinement-risk rows、59 个零字节 gap、
全部历史目标层、all-allowed 二项式计数、整数工作量、冻结费率与投影一致。

新集合包含旧集合。共同半径的核心行为逐字节兼容，新增半径和最大 span
union 只会增加工作；精确字节去重不会删除旧合法 feature text。因此，
在同一费用模型下，F、S_rate、C_rate 不会下降。新拓扑耗时至少为零。
完全不计入旧实测时间，也可得到：

$$
H_4\ge
\frac{L+2(F_3+S_{{\rm rate},3}+C_{{\rm rate},3})}{3600}
=75.3111351768\ {\rm hours}.
$$

| 重新核算项 | 数值 |
|---|---:|
| 去重合法输入 tokens | 3,773,876,226 |
| 历史 distinct-radius union spans | 122,451,013 |
| 历史 native-pruned pairs | 6,315,999,311 |
| 双 replay 费用模型下界 | 75.3111 小时 |
| 冻结门限 | 72 小时 |
| 下界超额 | 3.3111 小时，4.60% |

**75.3111 是完整半径预算投影的下界，不是新完整 profile 的精确耗时或
实际 GPU 用时。** 旧 77.6152 小时仍只属于旧 capped-radius 上界。
新半径的实际 pair/span/RSS 峰值没有测量，不能直接继承旧值记为 Pass。

此外，当前可访问的 RTX3090 环境里不存在旧认证实验目录；
对当前环境的目录搜索未找到历史密封输入。具体缺失：

- 冻结的三份密封 source/positive checkpoint；
- 冻结 MPNet tokenizer 五个配置/词表文件；
- 冻结 NLTK English Punkt 文件。

本地现存输入逐项 SHA 一致，但上述九个文件缺失。当前环境的 GPU 身份
匹配，空闲磁盘约 20.50 GiB；无数据条件下无法重放完整原生合法性。
原始文本没有从公开账本重建，也没有生成或补充替代样本。

参见：[本地输入准备检查](LOCAL_INPUT_READINESS.json)、
[当前远端准备检查](REMOTE_INPUT_READINESS.json)。

## 收口与后续边界

本轮没有启动长任务、Supervisor 全量进程、detector、校准、证书或生成。
Linux 工作仅为短时 CPU 构建与验证。新 full profile 行数为 0；
FPR、TPR、threshold、certified rate 均未计算。

即使恢复全部原始输入，当前冻结费用模型仍会预算 Stop。继续推进需要
另立合同，解决预算或特征计算成本，并恢复 SHA 完全一致的密封输入与
tokenizer；优化必须保持语义特征和检测结果等价。当前未授权这些后续工作。

第三篇仍缺真实证书与防御提升，独立方法论文的判断不变。
