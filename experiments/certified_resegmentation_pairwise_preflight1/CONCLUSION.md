# Certified Resegmentation Pairwise WP1b Conclusion

日期：2026-09-22

裁决：**一阶相邻跨度 detector 的 exact edge-state DP 正确性门和本机
性能门通过；整个 certified-resegmentation 项目仍为 Conditional-Go，
不启动 WP2。**

## 1. 本轮完成内容

本轮在既有固定 $N$、boundary relocation 和长度门上新增：

- pair score $q(h,i,j)$，表示相邻跨度 $[h,i)$ 与 $[i,j)$ 的边分数；
- 首单位不计分；
- 固定 affine 聚合 $D=b+S/c$，其中 $c>0$；
- 保留上一跨度的 exact edge-state dynamic program；
- 独立的边界组合 brute-force oracle；
- reachable states、实际转移数和 peak layer states 诊断；
- pairwise 目标退化为 additive 目标时的一致性检查。

实现没有导入或调用 SemStamp、k-SemStamp、SimMark、SWAN、embedder、
watermark detector、parser、S2Match、生成模型、数据集或网络 API。

## 2. 方法演进关系

| 阶段 | Detector 分解 | DP 状态 | 时间复杂度 | 当前裁决 |
|---|---|---|---|---|
| WP1 | 独立跨度 $\sum s(i,j)$ | 终点、单位数、relocation 数 | $O(mkLW)$ | Pass |
| WP1b | 相邻跨度 $\sum q(h,i,j)$ | 上一跨度、单位数、relocation 数 | $O(mkLW^2)$ | **Pass** |
| WP2 | 真实 detector、positive/null、完整 FPR | 还需冻结系统适配与校准协议 | 未验证 | **未授权** |

SemStamp/k-SemStamp 和 SimMark 的官方接口审计只证明它们在固定 $m$ 后
属于 WP1b 数学类。本轮没有证明当前实现已复现这些 detector。

## 3. 正确性结果

离线测试：

```text
Additive regression: Ran 12 tests ... OK
Pairwise WP1b:       Ran 13 tests ... OK
```

冻结审计结果：

| 检查 | 规模 | 结果 |
|---|---:|---|
| 系统性 pairwise DP-oracle 对照 | 5,669 组 | 全部一致 |
| 系统性 oracle threat members | 31,038 | 全部逐项计入 |
| 随机 tied-score 对照 | 2,000 组 | 全部一致 |
| 随机 oracle threat members | 8,456 | 全部逐项计入 |
| pairwise $\rightarrow$ additive 退化对照 | 1,000 组 | 全部一致 |
| 系统性 token 数 | 2--8 | 通过 |
| 随机 token 数 | 2--12 | 通过 |
| boundary lattice | 全 gap、原边界加 parity gap、仅原边界 | 通过 |
| 半径 | 每个系统性原划分的全部合法 $k$ | 通过 |
| fail closed | 单单位、非法 normalization/边界/半径、缺失或非有限分数 | 通过 |

系统性数量比 WP1 的 5,691 少 22，是因为 WP1b 按冻结协议排除没有相邻边
的一单位划分，而不是测试缺失。

每组 pairwise DP-oracle 对照同时核验：

1. 最坏 certified score；
2. threat-set 总大小；
3. 每个精确 relocation 数的划分数量；
4. strict-threshold 判定；
5. DP witness 独立重新计分；
6. witness 不超过声明半径。

退化检查只在冻结的可比子类中进行：$q(h,i,j)=s(i,j)$、所有可能首跨度
additive score 为 0，并让两者共享 $c=m$。在这 1,000 组实例中，两种 DP
的最坏分数、逐半径计数和判定全部一致。

因此，WP1b 支持以下有限结论：

> 对协议定义的固定 $N$、确定性一阶相邻跨度分数、固定正 normalization
> 和有限 boundary lattice，当前 edge-state DP 精确返回声明半径内所有
> 合法划分的最小检测分数。

## 4. 合成复杂度检查

以下使用确定性合成 pair scores，不是 watermark 实验。表中状态与转移为
$k=3$ 的实际计数：

| Tokens | Units | Pair scores | Threat set | Reachable states | Transitions | Peak layer | $k=3$ DP |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 5 | 58,621 | 94,239 | 5,463 | 54,809 | 2,612 | 0.0795 s |
| 200 | 10 | 154,721 | 3,001,649 | 22,497 | 250,057 | 3,496 | 0.3896 s |
| 300 | 15 | 250,821 | 14,606,509 | 39,977 | 449,337 | 3,496 | 0.8054 s |

300-token、$W=35$、$k=0,\ldots,3$ 的最慢运行是 `0.8054 s`，低于协议
预先冻结的每次 `10 s` Stop 门，性能门通过。完整审计总耗时约
`5.1625 s`。

这些是本机 Python 3.9.6 单次观测，不是跨平台性能保证。复杂度结论仍以
$O(mkLW^2)$ 时间和 $O(mkLW)$ predecessor state 空间为准。

## 5. Vacuity 与 soundness 边界

实现已报告：

- `threat_set_size` 和 `exact_move_histogram`；
- `max_realized_moves` 和请求半径是否可达；
- singleton threat set；
- 原划分是否已经是最坏点；
- score drop 和 certificate margin；
- reachable states、transitions 和 peak layer states。

三个合成实例在 $k=3$ 都是非单元素 threat set、实际达到半径 3，且原划分
不是最坏点。这只排除了合成 benchmark 的结构性 vacuity。

本轮仍不覆盖：

- 可变 $N$、boundary insertion/deletion 或 merge/split 混合距离；
- 文本改写、标点渲染、tokenizer 或真实 segmenter 等价性；
- 二阶以上、全局 alignment、scan 或 post-selection detector；
- 真实模型数值、设备差异和 SemStamp CUDA RNG 等价性；
- 公开 Arrow 正文、clean positive TPR、certificate non-vacuity；
- calibration/test null 独立划分和完整流程 FPR。

因此不得将本结果表述为“SemStamp/SimMark 已认证鲁棒”，也不得把合成
大 threat set 当成真实 positive 的证书有效率。

## 6. 裁决与下一门

| 门 | 裁决 |
|---|---|
| Pairwise 数学接口 | Pass |
| Edge-state DP 与 oracle 精确一致 | Pass |
| $W^2$ 本机性能门 | Pass |
| 真实 detector 复现 | 未执行 |
| 真实 certificate non-vacuity | 未执行 |
| 独立 null 与完整流程 FPR | 未执行 |
| WP2 | **未授权** |
| 整体项目 | **Conditional-Go** |

WP1b 消除了“相邻依赖不能精确搜索”和“$W^2$ 常数可能不可接受”两个算法
阻塞，但没有消除真实系统与统计有效性阻塞。若以后单独决定 WP2，仍必须
先冻结代码/数据 revision、许可处理、tokenizer/rendering、模型与
PCA/cluster-center 资产、设备等价性、独立 calibration/test null 及
certificate 后阈值/FPR 协议。

## 7. 调用声明

本轮实际新增：

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型下载：`0`
- 数据集 payload 下载：`0`
- 外部 GPU：`0`

机器可读结果见 `audit_results.json`；代码与产物哈希见
`evidence_manifest.json` 和 `SHA256SUMS`。
