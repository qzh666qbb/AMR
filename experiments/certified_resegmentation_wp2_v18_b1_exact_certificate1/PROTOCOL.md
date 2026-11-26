# WP2-v18 B1 SemStamp Exact-Certificate Protocol

日期：2026-10-01

状态：**冻结。P0 workload/readiness 通过前禁止加载 SBERT、计算新 region、
certificate score、阈值、FPR 或 TPR。**

## 1. 研究问题与前置门

B1 回答：在固定文本、固定单位数和完整合法边界重划分集合中，SemStamp
最坏分数是否仍构成一个可校准且非平凡的检测统计量。

唯一授权前置是 WP2-v17 B0 Go：

| 证据 | SHA256 |
|---|---|
| v17 B0 protocol | `435234b89955935272f7fc59c8d7e6d04de0c9ee579556f06151e4dd63458dd4` |
| v17 B0 result | `c17a382d6946fe93e09df34f420b2ff07a9ccc9daad184b55c71d23118cf9e9e` |
| v17 independent audit | `bb152276a01c1b7a78671061a30ac6219a3905fcafebb454ba2a270782a8f342` |
| v17 terminal manifest | `58f28e7088100548b95e2ab0e880e8333f30695ca24bc5bbbf44d2f2d52677d1` |
| v17 public plan | `a1427a9978751c756ad5072aeb45bb6cb393713d8339d62ff6ef4397591fc4e2` |
| v17 replay-0 rows | `75d0fe012215958727da715a0e916240837dd2ef0daac6b02c78c6500410824f` |
| v17 sealed checkpoint | `b4fbd2d9d610fe170f1a4700ac35c2b1c405b1a145e8bc1d32cd7d7ec0f8d909` |

B0 固定阈值为 `tau0=1.6666666666666667`。B0 的 test FPR 为
`47/1000`，单侧 CP95 upper 为 `0.059545101427783215`；positive TPR 为
`954/1000`，单侧 CP95 lower 为 `0.9415636272974373`。B0 通过后才冻结
本协议，因此所有 B1 结论必须披露该顺序选择，不能声称无条件于 B0 gate
的覆盖保证。

## 2. 固定 cohort

完整继承 v17 的同一 3,000 条 identity、sealed 正文和公开顺序：

| cohort | 数量 | B1 角色 |
|---|---:|---|
| `calibration_null` | 1,000 | 每个半径单独校准 exact threshold |
| `independent_test_null` | 1,000 | 独立 FPR 检验 |
| `positive` | 1,000 | certified detection rate |

不得重排、排除、替换或补样。v16 positive 仍是已披露的 post-hoc `995+5`
validation rescue；B1 不改变该事实。公开产物不得包含原文、prompt 或生成
文本。

## 3. 威胁模型与 exact 统计量

对 NLTK `3.8.1` 产生的原划分 $P_0$ 构造 typed structural tape。仅允许
移动内部单位边界，不改变 atom 顺序或单位数。一次 relocation 删除一个
原边界并添加一个非原边界：

$$
\rho(P,P_0)=|B(P_0)\setminus B(P)|
           =\tfrac12|B(P)\triangle B(P_0)|.
$$

对 $k\in\{0,1,2,3\}$，合法球和 exact 最坏分数为：

$$
\mathcal B_k(P_0)=
\{P:\rho(P,P_0)\le k,\ |B(P)|=|B(P_0)|,\ P\text{ native-legal}\},
$$

$$
C_k(P_0)=\min_{P\in\mathcal B_k(P_0)}D(P).
$$

`native-legal` 表示每个渲染单位经官方 MPNet tokenizer、加入 special
tokens、不截断后的长度不超过 512。不得增加历史 5--35 atoms 过滤，不得
采样候选划分。使用 v6 factorized C++ core 精确枚举 DP 状态并返回
canonical worst witness。

SemStamp 仍使用固定 8x8 directed relation。若划分含 $u$ 个单位、
$m=u-1$ 条边和 $G$ 个 hits：

$$
D(P)=\frac{G-0.25m}{\sqrt{0.25\cdot0.75m}}.
$$

必须满足 $C_0=D(P_0)$ 以及
$C_0\ge C_1\ge C_2\ge C_3$。

## 4. 主分析与辅助分析

### 4.1 主分析

每个半径分别使用固定 1,000 calibration null 的 exact score，升序第 951
个顺序统计量作为 $\tau_k$：

$$
\tau_k=C_{k,(951)}.
$$

所有判断严格使用 `score > threshold`，ties 留在 null 侧。`k=1` 是唯一
预指定主半径；Go 必须同时满足：

1. independent-test null 的单侧 CP97.5 FPR upper `<=0.08`；
2. positive certified rate `>=0.20`；
3. positive certified rate 的单侧 CP95 lower `>0.10`；
4. clean `k=0` positive rate `>=0.80`；
5. 第 6--8 节全部工程门通过。

`k=0,2,3` 完整报告，但不新增通过门。四个半径使用相同样本，不能把四个
单独区间解释为整体联合置信区间。

### 4.2 固定 B0 阈值辅助分析

对每个 $k$ 报告：

- exact fixed-threshold：$C_k>\tau_0$；
- 5k cheap bound fixed-threshold：$L_k>\tau_0$；
- 5k cheap bound calibrated-threshold：$L_k>\tau_k$。

其中

$$
L_k=
\frac{\max(0,G_0-5k)-0.25m}{\sqrt{0.25\cdot0.75m}}.
$$

同一阈值下必须有 `cheap_only=0`，即
$\{L_k>\tau\}\subseteq\{C_k>\tau\}$。辅助分析不得替换主门，也不得把
重新校准后的高检出率表述为原 B0 工作点的鲁棒率。

## 5. P0 score-blind workload/readiness

P0 在独立进程中完成，禁止加载 SBERT、计算 region、hit、certificate
score、阈值、FPR 或 TPR。它必须：

1. 校验 v17 全部父证据、3,000 条 identity/sealed 正文、核心源码和
   tokenizer 文件 SHA；
2. 逐篇重建 typed tape，验证原单位逐字恢复；
3. 对 `k=0..3` 用 v6 core 计算 all-allowed topology；
4. 用固定 tokenizer 计算 native legality，并重跑 pruned exact topology；
5. 输出逐 identity workload、总 spans/pairs/token 和保守两-replay 估时；
6. 对历史 12 个 RTX 3090 SemStamp provider profile 按相邻 atom anchor
   取较慢单位速率；超出 anchor 范围时取最近两个端点中的较慢者；
7. 将两次完整 feature/topology/sidecar/core replay 全额计入预算。

P0 Go 的正式资源门：

- 3,000/3,000 rows 完成且全部 identity/结构精确；
- 单篇 all-allowed 和 pruned unique spans 均 `<=2,000,000`；
- 单篇 all-allowed 和 pruned unique pairs 均 `<=50,000,000`；
- 最大 sidecar `<=50 GiB`；
- 当前磁盘可用空间 `>=5 GiB`；
- 两次 replay 保守总预算 `<=72 GPU-hours`。

历史 v5 external-pair 实现曾使用 5M pair 门；P0 继续报告单篇是否超过 5M，
但该值不是本轮 Stop 门。正式硬门来自已通过 correctness/maximum-scale
验证的 v6 factorized core：50M pairs、2M spans。

P0 任一正式门失败即 `b1_readiness_stop`，禁止正式 B1。失败后不得缩小
threat set、删样本、改分母或调高资源门。

## 6. 正式执行与重放

P0 Go 后使用同一 RTX 3090、`cuda:0`、FP32、batch size 64、
`CUBLAS_WORKSPACE_CONFIG=:4096:8`、关闭 TF32 并启用 deterministic
algorithms。一次加载固定官方 SBERT 后，按
`calibration_null -> independent_test_null -> positive` 顺序完成 replay 0，
再按同一顺序完成 replay 1。

每篇每次 replay：

1. 重新构造、tokenize 并验证冻结 workload topology；
2. 只为最大半径实际查询的合法 span 计算 region；
3. 子半径复用同一篇内的 span feature，但不得跨 identity 复用；
4. 对 `k=0..3` 分别调用 factorized core；
5. 用返回 witness 的 boundaries 重算 hits，要求与 exact minimum 精确相等；
6. 检查 $L_k\le C_k\le D(P_0)$、半径单调性和 `k=0` 与 B0 完全一致；
7. 原子提交该篇 checkpoint 后才推进 heartbeat。

replay 1 的 identity、topology、feature cache、exact hits/score、witness、
cheap bound 和 certificate digest 必须与 replay 0 逐字节一致。计时与资源
字段单独保存，不参与 deterministic row 比较。

正式运行必须支持同一协议、代码、workload 和 checkpoint SHA 下的逐篇
恢复。任何 witness、单调性、replay、非有限值、输入或 SHA 漂移立即 Stop。

## 7. 输出

逐 identity 公开：

`plan_index, cohort, cohort_index, raw_text_sha256, tape_sha256,
original_units_sha256, atom_count, unit_count, edge_count, original_hits,
original_score`，并对每个半径保存：

`exact_min_hits, exact_score, cheap_min_hits, cheap_score, threat_set_size,
reachable_state_count, unique_span_count, unique_pair_count,
witness_boundaries, witness_score, feature_cache_sha256,
certificate_sha256`。

逐半径汇总 exact recalibrated、exact fixed-$\tau_0$、cheap
fixed-$\tau_0$、cheap at $\tau_k$ 的 threshold、ties、exceedance、rate 和
单侧 CP 区间；同阈值 exact/cheap 保存完整 paired 四格。

资源日志至少包含逐篇阶段耗时、峰值 CUDA allocated/reserved、进程 RSS、
sidecar bytes、恢复次数和终态 wall time。公开 artifact 只保存 identity 与
派生统计，不保存正文。

## 8. 终态

全部门通过输出 `b1_go`；主统计门失败输出
`b1_exact_certificate_stop`；readiness 或工程门失败输出对应 Stop 原因。
无论 Go/Stop 都封存两次 replay、独立 auditor、结论和 SHA 清单，不允许
结果后改阈值、改半径、重抽样或补跑成功子集。

本协议只覆盖 SemStamp。SimMark 既有 Stop 保持不变，因此 B1 Go 也只能
形成单系统证据。本 runner 不自动启动任何后续阶段。
