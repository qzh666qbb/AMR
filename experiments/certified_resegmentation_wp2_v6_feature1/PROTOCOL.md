# Certified Resegmentation WP2-v6 Factorized-Feature Protocol

日期：2026-09-22

状态：**在任何 WP2-v6 实现、profile 或模型访问前冻结。**

WP2-v5 因 external pair table 的单篇 5,000,000 key 门失败，结论永久保持
Stop / No-Go。WP2-v6 是使用该负结果后制定的独立工程协议，不提高 v5
门限、不删除其最大样本，也不把 v6 结果回写为 v5 通过。

本轮先验证把 scorer 分解为“每个 span 一个 feature，core 内按需组合
pair value”是否能消除显式 pair table。低层门未通过前，embedding model
load、model score read、detector、SimMark gamma、generation、FPR/TPR、
positive 聚合和 provider/API 调用均固定为 `0`。

## 1. 不可变合同

逐项继承 v3/v4：

- `STRUCTURAL_SEPARATOR_NATIVE_512` 与 virtual ASCII-space separator；
- `k=0` typed list 逐元素逐 UTF-8 字节恢复；
- 非 whitespace atom 的字节、身份和顺序；
- 固定单位数、`k in {0,1,2,3}`、
  threat set `|B(P) \ B0| <= k`；
- SemStamp/SimMark 官方预处理、冻结 tokenizer 和 512-token 原生上限；
- v4 rank candidates、native `span_allowed`、DP 递推、计数、instrumentation
  与 canonical witness；
- 冻结代码、数据、模型 revision、cohort 身份和 v5 selection。

禁止缩文档、删系统、降 `k`、增加 atom 上限、减少合法 span、改 scorer、
量化 embedding 或修改阈值来换取通过。

## 2. Factorized scorer

每个实际被查询的 span `(start,end)` 必须在冻结二进制 feature 文件中恰有
一条记录。记录显式携带 native legality：

- `allowed=0`：该 span 超过原生 512-token 上限，不携带 feature；
- `allowed=1`：该 span 合法，必须携带对应系统的 feature。

缺少被查询 span、duplicate、额外未查询 span、非法 endpoint、非规范排序、
trailing bytes 或非法 feature 均 fail-closed。这样不得把“缺 feature”静默
解释为“非法 span”并缩小 threat set。

SemStamp feature 是 `uint8 region in [0,7]`。文件另携带由冻结
`get_mask_from_seed(3,0.25,previous_region)` 生成的完整 `8x8` 二值关系表；
pair value 为关系表中的 `0.0/1.0`。

SimMark feature 是冻结 Instructor 模型输出的 768 维 float32 embedding。
禁止量化。core 使用 double 累加重新计算：

```text
cosine = dot(left,right) / (norm(left) * norm(right))
pair_value = exp(-250 * distance(cosine,[0.68,0.76]))
```

所有 embedding 分量必须有限且向量范数非零。SimMark gamma 不属于 pair
feature 或 pair value，本轮继续禁止读取和拟合。

同一渲染文本必须先按完整 UTF-8 SHA256 去重后只编码一次，再映射回所有 span
identity；二进制文件仍按 `(start,end)` 保存，使 core 不依赖 hash 碰撞假设。

## 3. 二进制格式

新建独立 v6 core，不修改 v4/v5 source 或 artifact。feature sidecar 使用
little-endian、版本化格式：

```text
magic[8] = "WP2V6F1\0"
mode:u32          # 5=SemStamp region, 6=SimMark embedding
n:u32
record_count:u64
dimension:u32     # mode 5 必须为 1；mode 6 必须为 768
relation[64]:u8   # 仅 mode 5
records sorted by start*(n+1)+end:
  start:u32, end:u32, allowed:u8
  if allowed and mode=5: region:u8
  if allowed and mode=6: embedding[768]:float32
```

整数和 float32 必须显式按 little-endian 解码，禁止依赖宿主结构体 padding。
文件路径由单 case header 提供；path 不得含 whitespace。core 输出合同继续
保持 v4 的 12 列，不新增 detector 级字段。

v6 modes `1..4` 必须与 v5 字节兼容；新增 mode `5/6` 强制
`span_mode=2`，其 legality 和 feature 只来自 sidecar。

## 4. 正确性门

在规模测试前必须通过：

1. v5 modes `1..4` 全部回归；
2. 至少 2,000 个系统性/随机小实例，对同一冻结 feature 同时运行 Python
   reference、v6 core 和 brute-force oracle；
3. SemStamp score 误差 `<=1e-12`；SimMark pair value 最大误差
   `<=2.5e-4`，最终 original/worst pair sum 误差 `<=1e-8`；
4. histogram、threat-set size、canonical witness 和六项 instrumentation
   完全一致；若数值容差内出现 witness 分歧则 Stop，不得忽略；
5. sidecar 两次生成逐字节一致；
6. missing/duplicate/extra span、非法排序/endpoint、错误 magic/mode/n/dim、
   truncated/trailing file、非法 region、`NaN/Inf` 和零范数 embedding
   全部非零退出。

任一失败即 Stop，不得删 case、改 seed 或放宽容差。

## 5. 零模型规模门

使用确定性 synthetic region/embedding，不加载 tokenizer 或模型，分两级：

- `n=300,m=60,k=3`，all spans allowed；
- v4 同一最大真实结构 `n=14,169,m=844,k=3`，
  structural tape SHA256
  `d31e34cc1873d933c8100dd799af58adf2168ee930873bd0040a2523a7b6bfbc`，
  all spans allowed 上界。

两级均分别执行 SemStamp mode 5 和 SimMark mode 6。最大结构已知上界为
961,430 unique spans、38,664,070 unique pairs；不得降低。

冻结硬门：

- mode 5 最大结构每次 `<=60s`、peak RSS `<=4 GiB`；
- mode 6 `n=300` 每次 `<=60s`；
- mode 6 最大结构每次 `<=600s`、peak RSS `<=16 GiB`；
- 每个 sidecar `<=50 GiB`；
- unique spans `<=2,000,000`、unique pairs `<=50,000,000`；
- 每种 mode 的最大结构至少两次独立重放，结果逐字段一致；
- 第二次不得复用第一进程的内存状态或已计算 pair value。

sidecar 文件可复用，因为它代表冻结 scorer 输入；core 进程和任何内部 cache
不可复用。超时、OOM、计数未知或文件不完整均为 Stop。

## 6. 真实 provider 门

只有第 4、5 节全部通过才允许加载模型。沿用 v5 selection SHA256
`413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`，
且只访问 `detector_fit` null。

真实门顺序固定为 SemStamp 后 SimMark：

1. 先运行冻结 300-atom probe；
2. 再运行其余 11 篇，包括最大 detector-fit 结构；
3. 对所有 P0 span 和每篇按 identity hash 排序的前 512 个合法非 P0 span，
   比较官方 scalar 与 batch/cache feature；
4. SemStamp region/pair 必须精确一致；
5. SimMark cosine 误差 `<=1e-6`、pair value 误差 `<=2.5e-4`；
6. 同一输入两次 provider replay：identity 完全一致，SemStamp feature 精确
   一致，SimMark embedding 最大绝对差 `<=1e-6`；
7. 每篇 Python reference 与 core 的结果通过第 4 节同一门。

资源门保持：

- 300-atom probe 从 native span 到 core 结束 `<=600s`；
- CUDA peak reserved 与进程 GPU peak均 `<=总显存80%`；
- process peak RSS `<=16 GiB`；
- sidecar 与临时 cache 合计 `<=50 GiB`；
- 两系统合计 3,999 个既有 eligible system-document 分系统保守外推，
  各自 `<=48 GPU-hours/system`。

全量外推只能读取 v3 score-blind row manifest、文本、tokenizer 和结构计数，
不得读取 calibration/test/positive 模型 feature 或 score。使用观测到的较慢
相邻桶吞吐，未知或未覆盖形状按更慢桶处理。

## 7. 裁决

两个系统全部通过正确性、零模型规模、provider 等价、300-probe、最大
detector-fit、显存/RSS/cache 和 48 GPU-hour 门，才裁为
**Factorized-Scorer-Ready**。

任一低层门失败即 **Stop / No-Go for WP2-v6**，并保持真实模型访问为 0。
任一真实 provider 门失败同样统一 Stop；单系统通过不得外推到双系统。

即使通过，本轮也不授权 gamma、正式 certificate、threshold、FPR/TPR、
positive、non-vacuity 或攻击/防御结论，后续仍须另立协议。
