# Certified Resegmentation WP2a Adapter Scale Conclusion

日期：2026-09-22

裁决：**冻结规模下的零模型 adapter scale/determinism gate 通过；真实 WP2
仍为 No-Go，项目维持 Conditional-Go。**

## 1. 结果

对 SemStamp 和 SimMark 字符串合同分别运行 100、200、300 atom 配置，每个
配置计算 `k=0..3`，共 6 个主配置、24 次 certificate：

| Atoms | Units | Pair scores/system | Threat sizes for `k=0,1,2,3` |
|---:|---:|---:|---|
| 100 | 5 | 58,621 | 1 / 121 / 5,527 / 94,239 |
| 200 | 10 | 154,721 | 1 / 271 / 37,527 / 3,001,649 |
| 300 | 15 | 250,821 | 1 / 421 / 98,077 / 14,606,509 |

两个系统的 threat-set histogram、状态数和转移数逐配置相同；pair-score SHA
不同，说明 SimMark non-first leading-space 路径实际参与了评分。

全部 6 个 direct-P0 score 和 24 个最坏 witness 均重新 render、重新计分，
最大绝对误差为 `0`。每个配置均满足：

$$
C_0\ge C_1\ge C_2\ge C_3,
$$

且 threat-set size 随半径单调不减。

## 2. 性能与确定性

300-atom 主运行和完整重复中的最大观测值：

| 指标 | 最大值 | 门 | 结果 |
|---|---:|---:|---|
| 250,821 个文本 pair 预计算 | 0.8425 s | 5 s | Pass |
| 单次 exact DP | 0.8614 s | 10 s | Pass |

SemStamp 与 SimMark 的 300-atom 配置均完整重复。排除时间字段后，tape SHA、
pair-score SHA、原始/证书分数、最坏边界、move histogram、状态数和转移数
逐项一致。

这表明 adapter 的字符串切片和 prefix 处理没有破坏既有 DP 的规模表现；
在本机纯 Python 合成 scorer 下，300 atom、`k=3` 的完整 14,606,509 划分
证书仍可在 1 秒内完成。

## 3. 不构成的证据

本结果不包含官方 detector 或真实数据。特别是 0.8425 秒只测量 SHA256
合成文本 scorer，不能预测 sentence-transformer embedding 时间、GPU
batching、VRAM、cache 大小或完整 WP2 GPU-hours。

以下门仍未执行：

- 官方 SemStamp/SimMark `k=0` adapter 等价；
- Arrow schema、row count、去重、overlap 和资格审计；
- 真实 detector-fit/calibration/test cohort；
- 真实 FPR、TPR 和 certificate non-vacuity；
- Linux CUDA、两个 dependency lock、payload 与许可门。

所以本轮关闭的是“adapter 在冻结 lattice 尺度上是否会成为算法瓶颈”这一
工程问题，答案为否；它没有改变 current-host WP2 No-Go，也没有授权真实
detector 运行。

## 4. 调用声明

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`
- 网络访问：`0`

机器可读逐配置结果见 `audit_results.json`。
