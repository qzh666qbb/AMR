# SemStamp Certified Defense v2 - WP2 CPU Correctness Protocol

版本：v2.0  
日期：2026-10-08  
阶段：WP2 Algorithm 1  
状态：冻结并获准执行

## 1. 目标

本阶段只验证 refined-atom topology 上的 variable-`N` exact certificate
正确性。v1 WP2 的数学核心可作为只读依赖，但 v1 的通过结果不能直接继承。

v2 必须新增并验证：

1. solver 输入显式携带全部 internal refined-atom gap 的 byte length；
2. gap 数量严格等于 `atom_count - 1`；
3. gap length 只能是非负整数；
4. 每个零字节 gap 必须属于原始边界集 $B_0$；
5. 上述 metadata 在任何 `span_allowed` 或 `pair_hit` callback 前 fail closed；
6. refined renderer 到 solver 的 bridge 必须保持 atom count、$B_0$ 和 gap
   metadata；
7. 零字节 gap 上的 identity、deletion 和 relocation 与普通 atom gap 使用
   相同的 boundary-set 组合语义。

本阶段不读取 detector score，不加载模型，也不访问真实或 sealed cohort。

## 2. 授权边界

允许：

- 本地 CPU；
- 合成整数 refined-atom lattice；
- 合成 gap byte lengths、span legality 和 binary pair hits；
- Python 标准库；
- 只读调用 v1 exact core；
- 使用手工构造的短 synthetic bytes 测试 renderer bridge。

禁止：

- 加载 SemStamp、SentenceTransformer、MPNet、SBERT 或其他模型；
- 使用 GPU、付费 API、网络下载或远端算法任务；
- 读取 calibration、test、positive 或其他 sealed cohort；
- 计算真实 detector score 或 certificate；
- 把 fixed-`N`、beam、sampled minimum 或 lower bound 当作主结果。

机器结果必须记录：

```text
model_loads=0
gpu_calls=0
remote_calls=0
network_downloads=0
sealed_examples_read=0
detector_score_reads=0
```

## 3. 冻结实现对象

新增实现：

```text
scripts/semstamp_certified_defense_v2_variable_n.py
```

实现必须提供：

- `RefinedVariableNPairwiseProblem`；
- refined metadata 的 fail-closed validator；
- variable-`N` exact wrapper；
- independent combinations-oracle wrapper；
- fixed-count reduction wrapper；
- renderer-to-solver bridge；
- witness verifier；
- 将 gap metadata 纳入语义 replay 的 canonical digest。

v1 core 文件不得修改。

## 4. Refined gap 合同

设 atom 数为 $L$，metadata 为：

$$
g=(g_1,\ldots,g_{L-1}),\qquad g_j\in\mathbb Z_{\ge0}.
$$

边界位置 $j$ 的 gap byte length 是 $g_j$。必须满足：

$$
g_j=0\Longrightarrow j\in B_0.
$$

零字节 gap 仍是一个独立的 atom boundary。删除它只表示两个 detector unit
合并，不删除或插入 raw byte。把它 relocation 到其他 gap 仍按：

$$
i(B)=|B\setminus B_0|,\quad
d(B)=|B_0\setminus B|,\quad
c(B,B_0)=\max(i,d)
$$

计数。gap byte length 不进入 pairwise score，也不能折叠 atom index。

renderer bridge 还必须直接检查每个非空 gap 只含 Unicode whitespace，并
检查 renderer 报告的全部零字节 gap 均属于 $B_0$。

## 5. Correctness 审计

固定参数：

| 项目 | 数值 |
|---|---:|
| systematic DP/oracle cases | `5,000` |
| random DP/oracle cases | `2,000` |
| fixed-N reduction cases | `1,000` |
| random seed | `20261008` |
| maximum synthetic atom count | `10` |
| oracle combination limit | `1,000,000` |
| full semantic replays | `2` |
| independent disclosed sample | `64` |

每个 variable-`N` case 必须逐项一致：

- exact `(hits, edge_count)`；
- report-only float score；
- strict decision；
- canonical witness；
- threat-set size；
- insertion/deletion、edge-count 和 operation-cost histogram；
- refined gap metadata digest。

fixed-`N` reduction 必须与既有 sparse pairwise DP 一致：

- minimum hit count；
- original hit count；
- witness；
- threat-set size；
- exact move histogram；
- strict decision。

## 6. 专项门

除 v1 已有的 cross-`m` tie、strict tie、radius monotonicity、operation class、
two-unit、illegal span 和 callback failure gates 外，v2 必须新增：

- zero-gap identity；
- zero-gap deletion；
- zero-gap relocation；
- unauthorized zero gap；
- malformed gap count；
- negative 和 boolean gap length；
- metadata validation before callbacks；
- renderer-to-solver bridge；
- bridge 对非 whitespace gap 和未授权零 gap 的独立拒绝测试。

两次 full replay 的 correctness、fixed-`N` 和 disclosed audit-sample semantic
SHA256 必须完全一致。

## 7. 独立审计

独立 auditor 不导入 v2 wrapper 或 v1 core。它必须：

1. 校验两份 replay 的 schema、冻结计数、attestation 和 semantic SHA；
2. 对 `64` 个公开 synthetic descriptors 直接枚举 boundary combinations；
3. 独立复算 legality、operation cost、binary hits、exact cross-`m` order、
   canonical witness 和全部 histogram；
4. 检查所有 disclosed zero gaps 均属于 $B_0$；
5. 检查专项门和双重 replay。

公开 descriptor 只能包含整数 topology 和 synthetic truth table，不含文本或
真实 detector 数据。

## 8. 硬失败与裁决

任一条件触发 `WP2_ALGORITHM_STOP`：

- 少于冻结实例数；
- 任一 DP/oracle、fixed-`N` 或 independent sample 不一致；
- zero-gap metadata 未先于 callback fail closed；
- 任一 zero-gap 专项门、replay 或 attestation 失败；
- 修改 v1 core；
- 读取模型、GPU、网络、远端算法任务、sealed cohort 或 detector score。

全部通过时只允许裁决：

> WP2 Algorithm Go for v2 WP3 design.

该裁决不自动启动 WP3，也不授权模型、GPU、真实 cohort、detector score、
certificate 或生成实验。
