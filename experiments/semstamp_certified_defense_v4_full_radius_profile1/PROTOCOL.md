# v4 完整半径合同与资源重新审计

日期：2026-10-25  
阶段：`semstamp_certified_defense_v4_full_radius_profile1`

## 1. 本轮授权与历史边界

用户授权：“针对第三篇的半径覆盖差异问题，先对齐合同并重新审计资源”。
本轮仅授权合同修正、无模型的正确性验证与资源审计。不授权 detector、
embedding、真实 LSH region、校准、证书、生成或后续工作包。
资源 Go 也不能自动启动后续计算。

v1/v2/v3 的冻结文件、代码与终态保持不变。v3 的
`V3_VARIABLE_N_PROFILE_READINESS_STOP` 仅对应其
`min(b,original_edge_count)` 有效半径合同；不追溯记为完整 U2/U3 profile。

## 2. 对齐的数学对象

保留已验证的 v2 refined NLTK-boundary atom renderer、原字节、全部候选 gap
和 MPNet 原生合法性。这里修正操作预算，不撤销 v2 renderer 的独立修订。
原划分为 B0，候选为 B：

$$
i=|B\setminus B_0|,\quad d=|B_0\setminus B|,\quad c=\max(i,d).
$$

$$
\mathcal U_b=\{B:\operatorname{legal}(B),\ \max(i,d)\le b\},\qquad
b\in\{0,1,2,3\}.
$$

`effective_radius = requested_radius = b`，不按 m0 截断。
只有 deletion 数天然不超过 m0；insertion 不受这个限制。
每个半径求解全部非空、至少两 unit 的最终边界数层：

$$
\max(1,m_0-b)\le m\le\min(n-1,m_0+b).
$$

固定 m、选中 a 个非原边界时，终态要求
`i=a, d=m0-m+a, d>=0, max(i,d)<=b`。
有限全集的 `n-1` 上界只排除不可能的 m，不缩小 U_b。

## 3. 工程修正和正确性门

v4 复制而不覆盖 v3。C++ 唯一算法入口修正为移除 `b>m0` 拒绝条件；
`b<=3`、checked 128-bit counts、rank pruning、native legality 和 DP 不变。
Python 调度实际提交 b，不再重复利用截断半径。

原 rank pruning 仍适用：候选第 r 个边界之前，新增边界至多 b，
删除原边界至多 b，因此其位置位于原第 r-b 和第 r+b 个边界之间；
越界端点分别取 0 和 n。这个论证不需要 b<=m0。
completion 检查直接使用可用原/非原位置数与最终 i/d，亦不依赖该假设。

必须执行：

1. 至少 5,000 个系统小实例，对 b=0..3 全部按原公式穷举；
2. 2,000 个随机合法性实例，b 独立于 m0，包括空集合 fail closed；
3. 1,000 个旧适用域实例，v3/v4 输出逐字节相等；
4. m0=1 的 b=2/3 和 m0=2 的 b=3 纯插入专项；
5. 全部计数、insertion histogram、canonical witness 与 oracle 相等；
6. 同一批两次 replay 逐字节相同；
7. profile 调度的完整目标层、native-pruned sidecar 与半径子集映射专项。

所有测试分数/region 都是程序内的合成占位数字，用于机械遍历测试；
不加载或计算 SemStamp 的语义特征。它们不能记为 detector 或证书结果。

## 4. 分母与全量 profile

冻结 3,000 行，三 cohort 各 1,000；保留 42 个 refinement-risk rows 和
59 个 zero-byte gaps。每篇按原 plan-index、原文 SHA、unit/atom 数、
boundaries、topology/gap/reconstruction SHA 重建核验。
禁止换样、补样、删短文本或只保留容易运行的前缀。

完整 profile 的准备条件是原密封输入和冻结 tokenizer 全部可用且 SHA 一致。
正确性、输入与预算 readiness 先检查；任一硬门失败时记录 Stop，不启动
完整 profile。不得用旧 profile 冒充新完整半径的实测结果。

完整 profile 若满足准备条件，仍使用六个 spawn workers，batch=64、
原生 512 tokens、FP32 provider 假设、逐行原子组合 checkpoint、
heartbeat 和进程锁。checkpoint 绑定合同与输入 manifest；
恢复只接续同合同同输入的完整已提交前缀。

## 5. 资源门与费率

保留冻结 v6 的 12 个相邻锚点最大费率，禁止替换成 batch128 费率。
门限：每目标层 200M pairs；每半径 union 2M spans；每进程 RSS 16 GiB；
sidecar 50 GiB；双 replay 72 GPU-hours；RTX3090 身份须匹配。

设 F、S_rate、C_rate 为完整 ledger 的特征、sidecar 和 pair 费率投影，
S_measured、C_measured、T 为实测时间，L 为继承 model-load 时间：

$$
A=L+2(F+\max(S_{\rm rate},S_{\rm measured})+C_{\rm measured}+T),
$$

$$
B=L+2(F+S_{\rm rate}+C_{\rm rate}+T),\qquad H=\max(A,B)/3600.
$$

正式 full projection 必须从新 3,000 行 profile 重算。
该费用投影是冻结协议的预算模型，不是实际 GPU 耗时的数学保证。

## 6. 可以提前判 Stop 的预算下界

v3 的每个 distinct radius 是 0..min(3,m0)，全部属于 v4 的 0..3；
这些共同半径的 core 行为不变。v4 最大半径的 all-allowed span union
包含 v3 最大半径 union；精确字节去重后，旧的每种合法 feature text
仍在新集合中，token 数和邻近锚点费率不变。因此：

$$
F_4\ge F_3,\quad S_{{\rm rate},4}\ge S_{{\rm rate},3},
\quad C_{{\rm rate},4}\ge C_{{\rm rate},3},\quad T_4\ge0.
$$

$$
H_4\ge
\frac{L+2(F_3+S_{{\rm rate},3}+C_{{\rm rate},3})}{3600}.
$$

这个下界须逐行独立重算旧 3,000 行 ledger 的整数计数和冻结费率，
验证旧共同半径、来源 SHA 与全部分母。若下界已经超过 72，
完整 profile 在当前预算合同下不可能 Go，可以在准备阶段终止。
不得把这个下界写成新完整 profile 的实测耗时或精确投影。

## 7. 终态

准备阶段硬门失败：`V4_FULL_RADIUS_READINESS_STOP`，明确指出是预算、
输入或正确性问题，并标记 `full_profile_executed=false`。

完整 profile 全部门通过：`V4_FULL_RADIUS_RESOURCE_GO`；
完整 profile 不通过：`V4_FULL_RADIUS_RESOURCE_READINESS_STOP`。

所有终态都保留 `successor_execution_authorized=false`、
`certificate_authorized=false`。缺失 FPR、TPR、threshold、witness 或
certified-rate 时必须记为未计算，不得由资源审计推断检测性能。
