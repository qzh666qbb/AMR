# Certified Resegmentation WP1c Calibration Conclusion

日期：2026-09-22

裁决：**post-certificate split-conformal calibration 的实现与合成独立
test 门通过；这只通过统计协议预检，真实 document-level FPR 仍未验证，
项目保持 Conditional-Go，WP2 不启动。**

## 1. 关键统计纠偏

对最坏划分证书：

$$
C_k(x)=\min_{P\in\mathcal A_k(x,P_0)}D(x,P),
$$

因为 threat set 随半径扩大且始终包含原划分：

$$
C_{k+1}(x)\le C_k(x)\le C_0(x).
$$

所以对任何固定上尾阈值 $\tau$：

$$
\{C_k>\tau\}\subseteq\{C_0>\tau\}.
$$

这意味着直接沿用 raw detector 阈值不会放大最小化证书的 null FPR；它的
问题是可能极度保守，从而把同 FPR 下的 TPR/non-vacuity 比较变成不同
operating point 的比较。

因此应区分：

| 目的 | 阈值策略 | 解释 |
|---|---|---|
| 保留原 detector 判定语义 | 固定使用 raw $\tau_0$ | FPR 不增加，但可能损失大量 power |
| 比较相同目标 FPR 下的 robust detector | 对完整 $C_k$ 分别校准 $\tau_k$ | 必须使用独立 calibration/test |

该包含关系不适用于多切分取最大值或其他 post-selection 上尾统计量。

## 2. 有限样本校准实现

对 $n=999$ 个 calibration null scores 和目标 $\alpha=0.05$，使用：

$$
r=\left\lceil(n+1)(1-\alpha)\right\rceil=950,
\qquad \tau=C_{(950)}.
$$

判定严格使用 $C>\tau$。每个 calibration split 中最多允许：

$$
n-r=49
$$

个严格超过阈值的样本；ties 只能让该数量更少。未来 exchangeable null 的
有限样本边际 exceedance 上界为：

$$
\frac{n+1-r}{n+1}=0.05.
$$

独立 test 另报单侧 95% Clopper--Pearson 上界。实现只依赖 Python 标准
库，包含 ties、极小样本 $+\infty$ fallback、非法值 fail-closed 和精确
二项根求解测试。

## 3. 冻结实验规模

| 项目 | 数量 |
|---|---:|
| Null families | 2 |
| Replicates / family | 10 |
| Calibration / replicate | 999 |
| Independent test / replicate | 4,000 |
| 合成 null 文档总数 | 99,980 |
| 半径 | 0, 1, 2, 3 |
| 合法划分数 | 1, 13, 49, 85 |
| 局部 pair keys | 325 |
| 独立枚举器与 edge-state DP 对照 | 200 |

两类 null 分别为连续 Gaussian pair scores 和带大量 ties 的九点离散 pair
scores。它们只用于检查统计实现，不是真实 watermark null 模型。

## 4. 结果

### 4.1 正确性门

- calibration helper 单元测试：`10/10` 通过；
- 预编译 85-partition 枚举器与 WP1b DP：`200/200` 一致；
- 最大绝对分数误差：`0`；
- 每篇文档均满足 $C_0\ge C_1\ge C_2\ge C_3$；
- 每个 replicate 均满足 $\tau_0\ge\tau_1\ge\tau_2\ge\tau_3$；
- 每个 calibration split 的 strict exceedance 均不超过 49；
- calibration/test seed 全部分离。

### 4.2 Independent-test FPR

以下为 10 个 replicate 的 test FPR 汇总：

| Family | $k$ | Post-cert FPR mean | Min--max | Raw-$\tau_0$ FPR mean | 最大单侧 95% 上界 |
|---|---:|---:|---:|---:|---:|
| Gaussian | 0 | 5.175% | 4.050--6.125% | 5.175% | 6.785% |
| Gaussian | 1 | 4.570% | 3.125--5.400% | 0.000% | 6.025% |
| Gaussian | 2 | 4.790% | 3.400--6.150% | 0.000% | 6.811% |
| Gaussian | 3 | 4.850% | 3.725--6.775% | 0.000% | 7.465% |
| Nine-point ties | 0 | 4.048% | 2.500--5.850% | 4.048% | 6.497% |
| Nine-point ties | 1 | 3.133% | 2.625--3.475% | 0.000% | 3.990% |
| Nine-point ties | 2 | 3.113% | 1.050--5.300% | 0.000% | 5.920% |
| Nine-point ties | 3 | 3.598% | 3.275--4.025% | 0.000% | 4.574% |

全部 80 个 family/replicate/radius 独立 test 的单侧 95% 上界都低于预冻结
的 8% Stop 门；最大值为 7.465%。连续 family 的 post-certificate test
检出数全部非零，排除了实现退化为永不检出的阈值。

在这两个合成 family 中，raw $\tau_0$ 一旦用于 $k\ge1$，test FPR 都降到
0；对完整 $C_k$ 重新校准后，连续 family 回到约 5% operating point，
离散 family 因 ties 和严格大于号保持更保守。这正是协议需要区分
“FPR 安全”与“同 FPR 可比性”的原因。

## 5. 可支持与不可支持的结论

本轮支持：

1. split-conformal rank 和 strict-threshold 实现符合冻结公式；
2. certificate score 必须先完整计算，再只用 calibration null 冻结阈值；
3. independent test 能在不回写阈值的情况下审计实际 FPR；
4. raw 阈值对最小化证书不会产生 FPR inflation，但可能严重过保守；
5. ties 需要整体保留在非检出侧，不能通过随机拆 tie 追求目标比例。

本轮不支持：

- SemStamp、k-SemStamp 或 SimMark 的真实 null 满足 exchangeability；
- 任一真实系统已经达到 5% 或 1% FPR；
- 真实 clean positive 在 post-certificate threshold 下仍可检出；
- 真实 certificate non-vacuity；
- 跨领域、长度或系统的统一阈值；
- 多半径同时推断已经完成 multiplicity 校正。

## 6. 裁决

| 门 | 裁决 |
|---|---|
| Post-certificate calibration 数学接口 | Pass |
| 独立 calibration/test 实现 | Pass |
| 连续与 ties 合成 null | Pass |
| 枚举器与 WP1b DP 交叉核验 | Pass |
| 真实 document-level FPR | 未执行 |
| 真实 positive non-vacuity | 未执行 |
| WP2 | **未授权** |
| 整体项目 | **Conditional-Go** |

WP1c 消除了 calibration 实现和阈值方向上的歧义，但 Conditional-Go 的
第 5、6 门仍必须由两个真实非 SWAN 系统的 clean positives 与独立 human
null 完成。模型、数据 payload、设备等价性和许可未解决前不得启动。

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
