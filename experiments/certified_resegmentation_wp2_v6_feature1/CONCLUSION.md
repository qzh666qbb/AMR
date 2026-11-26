# Certified Resegmentation WP2-v6 Factorized-Feature 结论

日期：2026-09-23

## 裁决

**Stop / No-Go for WP2-v6.**

WP2-v6 的 factorized span-feature core、模型无关正确性、最大结构工程门和
两系统真实 provider 等价门均通过，但 SimMark 全量 score-blind 工作量的
保守端到端外推为 **71.812688 GPU-hours/system**，超过预冻结的
**48 GPU-hours/system** 硬门。协议要求两系统全部通过，因此 SemStamp
单系统通过不能把本轮裁为 `Factorized-Scorer-Ready`。

该失败是冻结实现和冻结吞吐 profile 下的 **SimMark 全量计算预算失败**，
不是 DP/core 正确性失败、provider 数值不等价、显存不足、cache 超限或
detector 效果结论。WP2-v5 的 external pair-table Stop / No-Go 结论保持
不变。

## 冻结身份

- WP2-v6 protocol SHA256：
  `ddab1e0f8d3714dda22ae383395ea91e14ff10ac55d59e63b0708806d533a350`；
- v5 score-blind selection SHA256：
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`；
- v6 C++ source SHA256：
  `d77d23c0e44a343c154e93d9897ee3e40c1a05194d9200108ff7e619f52e1360`；
- Linux v6 core SHA256：
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`；
- 全量 workload audit source SHA256：
  `17e8f704cf5353d64daa0d12b214af7b8d3081aad2aaced32d121adf894cf12a`；
- 60 项输入/代码/结果 manifest SHA256：
  `6df6d341aa33ccd8b28033768d583856de8553f7cf00f02dd8b9baf8797a8502`。

## Core 正确性与规模门

新的 mode 5/6 sidecar 只缓存 span region 或 768 维 float32 embedding，
pair value 由 core 按需组合；没有生成 external pair table。

- 2,000 个系统性/随机小实例完成 Python reference、C++ core 和
  brute-force oracle 三方校验；
- SemStamp 与 SimMark 最大最终 score 误差均为 `0.0`；
- histogram、threat-set size、canonical witness 和六项 instrumentation
  全部一致，sidecar 两次生成逐字节一致；
- v5 external-pair mode 由单元测试保持兼容，v4 modes 1--3 的 10,000
  实例 stdout SHA256 保持
  `d28a9e3164fa77bc1979fb792c122907f690314e1efa17efd6ef5566d547937f`；
- malformed sidecar、missing/duplicate/extra span、非法排序和 endpoint、
  错误 header、truncated/trailing bytes、非法 feature、非有限值及零范数
  均 fail-closed。

最大冻结结构为 `n=14,169`、844 boundaries、`k=3`：

| mode | unique spans | unique pairs | 两次 core replay | peak RSS | sidecar |
|---|---:|---:|---:|---:|---:|
| SemStamp region | 961,430 | 38,664,070 | 24.785s / 23.703s | 229,466,112 B | 9,614,392 B |
| SimMark embedding | 961,430 | 38,664,070 | 66.451s / 68.060s | 3,183,263,744 B | 2,962,165,858 B |

两种 mode 的结果、sidecar 和计数重放一致；时间、RSS、50 GiB cache、
2M span 和 50M pair 门全部通过。`n=300` 的两种 mode 也均通过。

## 真实 provider 门

每系统固定的 12 篇 `detector_fit` null 均完成两次 provider replay、
官方 scalar 抽查、Python reference 和 C++ core 校验，24/24 artifact
状态均为 `pass`。

- SemStamp 最大样本为 row `576`，`n=3,213`、163 units、242,106 spans、
  10,424,267 pairs，总墙钟 776.345s；region、pair 和 core 结果精确一致。
- SimMark 最大样本为 row `793`，`n=2,326`、100 units、191,740 spans、
  8,356,794 pairs，总墙钟 1,607.428s。
- SimMark 全部样本的最大 embedding 误差为
  `9.834766387939453e-7`，最大 cosine 误差为
  `6.556510925292969e-7`，最大 pair-value 误差为
  `2.8168453582104566e-10`，最大 core score 误差为
  `2.5510120844164662e-24`，均在冻结容差内。
- 300-atom probe 墙钟为 SemStamp 52.800s、SimMark 167.000s，均低于
  600s；24 篇中的最大 CUDA reserved 为 3,055,550,464 B，最大进程 RSS
  为 5,851,865,088 B，最大 sidecar 为 590,750,968 B，资源门均通过。

SimMark 使用的是优化后 probe artifact
`a722fc253dcd638a021427b636208df6a45d44d303f3d281fe897194f55bce34`；
较慢的原 probe 不作为 canonical profile。

## 全量 score-blind 外推

全量过程只读取 v3 row manifest、原始 null 文本、冻结 tokenizer、结构计数
和上述 12 个 provider profile。每篇使用相邻 atom-count anchor 中更慢的
feature/sidecar/core 单位吞吐，并把完整两次 replay 耗时不除以二地计作
一次未来运行，因此结果是保守上界。

| 指标 | SemStamp | SimMark |
|---|---:|---:|
| manifest / eligible | 2,000 / 1,999 | 2,000 / 2,000 |
| total unique query spans | 37,273,612 | 36,654,543 |
| total legal query spans | 37,273,510 | 36,654,319 |
| total unique pairs | 1,460,697,367 | 1,436,577,167 |
| max document spans | 961,430 | 961,430 |
| max document pairs | 43,190,061 | 43,185,454 |
| feature-only estimate | 18.515451 h | 65.912019 h |
| conservative end-to-end | **22.442475 h** | **71.812688 h** |
| 48-hour gate | Pass | **Fail** |

两系统各 12 个 provider 文档的 workload topology 与 provider artifact
逐项精确匹配。其余 9 个 workload gate 全部通过；唯一 false gate 是
SimMark 的 `conservative_end_to_end_hours_le_48`。逐行 JSONL SHA256
分别为：

- SemStamp：
  `783916556e80d8900b5e64c922c5c33e6c39c9d8c1c2f35d54ef81750d38f23e`；
- SimMark：
  `04f17eb7c73f6ca9a8e379615e1062eaee37a63a3794ae39ff81b835929de6eb`。

## 执行边界

全量 workload 阶段的模型加载、detector document score、SimMark gamma、
calibration/test/positive feature、生成和 provider/API 调用均为 `0`。
真实 provider 阶段只访问冻结的 24 篇 `detector_fit` null feature；没有运行
gamma、正式 certificate、threshold、FPR/TPR、positive scoring 或
watermark generation。

因此本轮没有水印鲁棒性、non-vacuity、攻击成功率或防御效果结论。不得通过
降低 SimMark 工作量、替换 profile、放宽 48 小时门或只保留 SemStamp
静默补救。任何后续优化必须另立新版本协议；WP2-v6 到此停止并封存。
