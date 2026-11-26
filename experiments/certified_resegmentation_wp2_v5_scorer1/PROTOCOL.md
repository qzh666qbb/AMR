# Certified Resegmentation WP2-v5 Real-Scorer Readiness Protocol

日期：2026-09-22

状态：**在任何 WP2-v5 模型加载或模型分数读取前冻结。**

WP2-v1、WP2-v2 和 WP2-v3 的 Stop / No-Go 结论永久保持不变；
WP2-v4 的 Algorithm-Ready 只作为本轮的算法前置条件。本轮仅判断冻结的
SemStamp 和 SimMark pair scorer 能否以批处理、去重、离线表方式等价接入
v4 sparse core，并在冻结资源门内覆盖既有工作量。

本轮不是正式 certificate 实验。禁止估计或读取 SimMark gamma，禁止访问
certificate-calibration、independent-test 或 positive 的模型分数，禁止
输出 detector-level 文档分数、阈值判定、FPR、TPR、non-vacuity、攻击成功率
或论文主端点，generation 和外部 provider/API 调用固定为 `0`。

## 1. 不可变合同

以下内容逐项继承 v3/v4，禁止修改：

- 唯一主路线 `STRUCTURAL_SEPARATOR_NATIVE_512`；
- typed `list[str]` 的 virtual ASCII-space structural separator；
- `k=0` 原始 list 逐元素、逐 UTF-8 字节恢复；
- 非 whitespace atom 的字节、身份与顺序；
- 固定单位数和 threat set `|B(P) \ B0| <= k`，`k in {0,1,2,3}`；
- SemStamp MPNet 和 SimMark T5 的冻结 tokenizer、512-token 原生上限及
  官方预处理；
- v4 的 rank candidates、span 合法性、二阶递推、计数与 canonical
  witness 规则；
- 已冻结的代码、数据、模型 revision、权重 SHA256、cohort 身份和资格结果。

禁止缩短文档、删系统、降 `k`、增加 atom 长度门、改用 strict 对照、放宽
tokenizer context、减少合法 span 或修改 scorer 来换取资源通过。

## 2. 冻结 pair scorer

SemStamp 的 span feature 是官方 `SBERTLSHModel.get_hash` 返回的 3-bit LSH
region，取值 `0..7`。相邻 pair `(previous,current)` 的值为：

```text
1[current_region in get_mask_from_seed(3, 0.25, previous_region)]
```

SimMark 的 span feature 是官方 Instructor prompt
`Represent the sentence for cosine similarity:` 下的归一化 embedding。
相邻 pair 先计算 cosine `c`，再计算：

```text
d(c,[0.68,0.76]) = 0                         if 0.68 <= c <= 0.76
                    min(|c-0.68|,|c-0.76|)  otherwise
pair_value = exp(-250 * d)
```

SimMark gamma 只参与文档级 affine normalization，不参与该 pair value，
因此本轮不得拟合、读取、占位或外推 gamma。C++ bridge 固定使用
`normalization=1`、`bias=0`，只验证同一 pair-value 表上的递推等价；其内部
pair sum 不得报告为 detector score。

## 3. Score-blind 选样

模型计时样本只来自两个系统各自已冻结的、主候选合格的 `detector_fit`
null cohort。不得读取 calibration、test 或 positive 的模型 feature 或
pair value。

每系统最多选择 12 篇。先过滤 `unit_count>=2`，再按以下规则在未选记录中
确定性选择：

1. 依次对 atom target
   `32,64,96,128,192,256,300,384,512,768,1024`，最小化
   `(abs(atom_count-target), raw_text_sha256, row_index)`；
2. 第 12 篇取剩余记录中 atom_count 最大者，并以
   `(raw_text_sha256,row_index)` 打破并列。

若同一记录最接近多个 target，只保留第一次选择并从后续 target 候选中移除。
不足 12 篇即 Stop。选择只允许使用 v3 冻结 row manifest 的 cohort、资格、
atom/unit count、raw hash 和 row index，并须在模型加载前写入
`selection.json` 及其 SHA256。

其中 target 300 对应的选中记录是冻结的单篇 `300-atom probe`；不得运行后
改选更快记录。

## 4. 模型前拓扑门

对 12 篇选中记录，先用冻结 tokenizer 和 native span 合同枚举 v4 实际可达
的合法 span 与 pair key，不加载 embedding 模型。每篇和每系统分别记录
atom/unit count、candidate positions、legal reachable spans、reachable
pair keys 及估计表字节数，不保存原始正文。

硬上限为：

- 每篇 legal reachable spans `<=250,000`；
- 每篇 reachable pair keys `<=5,000,000`；
- 每系统 12 篇合计 spans `<=1,000,000`；
- 每系统 12 篇合计 pair keys `<=20,000,000`；
- 预计离线 feature、key、score 与临时文件合计 `<=50 GiB`。

任一超限即该系统 Stop，并保持 model load 和 model score 为 `0`。禁止跳过
最大记录、截断 span/pair、只处理前缀或另选样本。

## 5. Provider 与 C++ bridge

新建独立 v5 C++ source，不修改已封存的 v4 source、binary 或 artifact。
v5 必须保留 v4 score mode `1..3` 的输入输出，并新增 external-table mode：

- 输入键严格为整数 `(left,middle,right)`，满足
  `0 <= left < middle < right <= n`；
- 每个键恰有一个有限 double pair value；
- duplicate、missing、unused、越界或 non-finite key/value 均 fail-closed；
- span table 继续使用 v4 同一 native legality；
- external table 不得通过默认值、重新调用模型或 synthetic scorer 补项。

provider 必须按渲染后的完整文本 SHA256 去重 span feature，但 table identity
仍使用完整 triple key。缓存命中与未命中路径必须返回相同 feature 和 pair
value。持久 artifact 不含原始正文；正式结果只保存 identity、计数、误差、
资源、table SHA256 和 core 输出的脱敏 SHA256。

## 6. 等价门

每系统均须通过以下门：

1. 所有选中 P0 span 的官方逐项路径与 provider feature 对齐；
2. 对每篇按
   `SHA256(system_id || raw_text_sha256 || left || middle || right)`
   排序后取前 512 个 reachable pair，另强制加入全部 P0 pair；每系统总量
   不超过 8,192 个；
3. SemStamp scalar/batch/cache 的 region 和 pair hit 必须逐项完全相同；
4. SimMark scalar/batch/cache 的 cosine 最大绝对误差 `<=1e-6`，
   pair value 最大绝对误差 `<=2.5e-4`；
5. provider 对同一冻结输入连续两次运行，key/feature identity 必须完全
   相同；SemStamp value 必须精确相同，SimMark pair value 最大绝对差
   `<=1e-6`；
6. 每篇 external table 同时输入 Python v4 reference 与 v5 C++ core；
   original pair sum、worst pair sum 绝对误差 `<=1e-10`，histogram、
   threat-set size、canonical witness 和六项 instrumentation 完全一致；
7. 删除一个必需 key、注入 duplicate、`NaN`、`Inf`、越界 key 和 unused
   key 的独立负例均须以非零退出，不得产生正常结果。

任一等价门失败即 Stop，不得放宽容差、删 pair 或只报告平均误差。

## 7. 资源与外推门

每系统独立记录冷启动 model load、tokenizer/native-span、deduplicated
feature batch、pair-table materialization、Python reference 和 C++ core
墙钟；另记录 process peak RSS、CUDA peak allocated/reserved、GPU 型号与
总显存、batch size、唯一文本/feature/span/pair 数及缓存字节。

冻结硬门：

- `300-atom probe` 从 native-span 开始到 C++ 结果结束 `<=600s`；
- CUDA peak reserved 和进程 GPU peak 均 `<=GPU total memory 的 80%`；
- process peak RSS `<=16 GiB`；
- 持久与临时 cache 合计 `<=50 GiB`；
- 任一系统完整既有 eligible workload 的保守预计 GPU 时间
  `<=48 GPU-hours`。

完整工作量只做 score-blind 外推，不读取非 fit 模型分数。对 v3 row
manifest 中所有主候选 eligible 文档，使用同一拓扑/native-tokenizer路径
计算需编码的去重 span 数和 tokenizer input-token 数；以本轮 fit 样本观测
到的较慢吞吐率乘总 input-token 数，再加按较慢 pair/core 吞吐率计算的
pair 与 DP 时间。未覆盖的形状使用更慢的相邻桶，不得线性外推为更快；模型
load 和固定开销每系统至少计一次。任何计数未知、profile 中断、OOM、预计
超过 48 小时或资源超过硬门，均裁为 Stop。

最大 v4 结构 `n=14,169,m=844,k=3` 只允许执行 score-blind tokenizer/span
和模型无关拓扑计数。其 961,430 spans / 38,664,070 pairs 不得在本轮盲目
提交模型；只有外推先通过 48 GPU-hour 和 50 GiB 门，才可另立协议授权。

## 8. 裁决

只有两个系统同时通过输入 SHA、选样、拓扑、provider、C++ bridge、逐项
等价、负例、300-atom、显存/RSS/cache 和完整工作量外推门，WP2-v5 才可裁为
**Scorer-Ready**。

该裁决最多说明 pair scorer 工程接口可进入下一份独立冻结协议，不证明正式
certificate 可计算，更不证明 detector 鲁棒性或统计效力。任一系统失败即
统一裁为 **Stop / No-Go for WP2-v5**；单系统通过不得外推到双系统结论。
