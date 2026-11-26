# Certified Resegmentation WP2-v5 Real-Scorer Readiness 结论

日期：2026-09-22

## 裁决

**Stop / No-Go for WP2-v5.**

WP2-v5 在任何 embedding 模型加载或真实 pair score 读取前，未通过冻结的
模型前拓扑门。失败对象是当前 **external keyed pair-score table** 接入设计，
不是 v4 sparse DP 正确性，也不是 SemStamp/SimMark 检测效果。

按预注册的 early-stop 规则，本轮没有继续运行 SemStamp provider、SimMark
拓扑或 provider、GPU 吞吐、显存门、完整工作量外推或正式 certificate。
本结论不能表述为 scorer 数值不等价、CUDA 不可用、48 GPU-hour 门失败，
更不能表述为水印鲁棒性结论。

## 冻结输入

协议在任何 v5 模型访问前冻结：

- protocol SHA256：
  `1af73c61817afce878d88ce29c5f626a981b2382af92ded634331cf9663c2c24`；
- score-blind selection SHA256：
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`；
- 每系统固定 12 篇合格 `detector_fit` null；
- SemStamp 选样覆盖 50--3,213 atoms、3--163 units；
- SimMark 选样覆盖 28--2,326 atoms、3--100 units。

选择只使用 v3 row manifest 的 cohort、资格、atom/unit count、raw hash 和
row index。calibration、test、positive 的模型 feature 和 score 均未访问。

## 触发 Stop 的门

SemStamp 按由小到大的冻结顺序执行 native-tokenizer 与 v4 可达拓扑：

- 前 11 篇完整完成；
- 第 12 篇固定为 row `576`；
- 结构为 `n=3,213` atoms、163 units，即 162 个 internal boundaries；
- `k=3`、固定单位数、native 512-token span 和 threat set 均未修改；
- pair callback 在第 `5,000,001` 个唯一可达 triple 触发硬停止；
- 冻结单篇上限为 `5,000,000`。

因此 `pairs_per_document` 门为 false，`all_12_documents_completed` 为
false。不得跳过最大样本、截断 pair、改选记录、降低 `k` 或提高上限补救。

前 11 篇的完整计数为：

| 指标 | 观测值 |
|---|---:|
| unique span checks | 274,681 |
| legal reachable spans | 274,681 |
| unique feature texts 上界 | 272,915 |
| deduplicated feature input tokens 上界 | 15,944,001 |
| reachable pair keys | 12,041,425 |
| 估计 cache | 805,584,320 B |
| 含第 12 篇部分遍历的墙钟 | 281.003s |
| peak RSS | 1,047,150,592 B |

冻结的 300-atom probe 为 row `701`，结构 301 atoms / 16 units。仅模型前
拓扑阶段耗时 7.726s，包含 17,912 个 span checks 和 634,867 个 pair keys。
由于全系统已在后续单篇门 Stop，协议要求的“native span 到真实 C++ 结果
`<=600s`”未执行，不能以这 7.726s 代替该门。

拓扑 artifact SHA256：
`648bf10ec3e978230d4dc3d07f86d855e63060f6679a08a5972c348bbc4c6b84`。

## Core 接口

在触发 Stop 前完成了不访问模型的 v5 core 工程验证：

- 未修改已封存的 v4 source；
- 新增 external `(left,middle,right)->double` table mode；
- missing、duplicate、non-finite、越界和 unused key 全部 fail-closed；
- Python v4 reference 与 C++ external mode 的 score、histogram、threat size、
  witness 和 instrumentation 对齐；
- macOS 与 Linux 各 7 项 external-table 测试通过；
- v5 modes 1--3 在 10,000 个冻结实例上保持 v4 字节级输出，
  stdout SHA256 仍为
  `d28a9e3164fa77bc1979fb792c122907f690314e1efa17efd6ef5566d547937f`；
- original/certified synthetic score 最大误差为 `0.0`。

关键 SHA256：

- v5 C++ source：
  `73c73dc0c88a3c8047baea8d69907e75d8a83fdecbf59e4afd813b06ead9991f`；
- macOS binary：
  `26ebccc81e33c7f53d887b90f42fc464e073ae2a06a31e00769a559af5d0fb64`；
- Linux binary：
  `bc419c3b7cc64de10e43df9a8f392e59c345cd0dd2acaa92c389429ce22aacbe`。

这只证明 external-table parser/core 语义正确，不证明真实 provider 等价。

## 执行边界

本轮计数保持：

- embedding model loads：`0`；
- model score reads：`0`；
- calibration/test/positive score reads：`0`；
- SimMark gamma fits/reads：`0`；
- detector-level document score：`0`；
- watermark generation：`0`；
- provider/API calls：`0`；
- GPU memory used after停止：仅驱动基线 `12 MiB`。

因此没有真实 scorer 值、文档级聚合、threshold、FPR/TPR 或 positive 结果
可供解释。

## 后续边界

若继续，只能另立 WP2-v6 协议，先审计 **factorized span-feature provider**：
只离线缓存唯一 span 的 region/embedding，由编译 core 按需组合 pair value，
把存储从 pair-table 规模降为 span-feature 规模。该路线必须保持同一
native span、固定单位数、`k<=3` threat set 和官方 scorer，并重新冻结
接口正确性、吞吐、显存、缓存及 48 GPU-hour 门。

WP2-v5 不得通过提高 `5,000,000` 上限或删除最大 detector-fit 样本重新打开。
