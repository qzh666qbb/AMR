# Certified Resegmentation WP2 Execution Contract

日期：2026-09-22

状态：**执行合同已冻结，但当前主机 No-Go；本文件不授权模型/数据 payload
下载、依赖安装、detector 调用或外部 GPU。**

本协议把 WP2 限定为两个非 SWAN 官方系统的已发布 clean positive 与
human/null 审计。禁止重新生成水印文本，禁止使用 paraphrased positive
承担主端点，禁止在看到 detector 分数后修改 threat set、样本资格或阈值。

## 1. 系统与版本

| 系统 | 冻结配置 | 代码 revision | Embedder revision |
|---|---|---|---|
| SemStamp | C4、LSH、`sp_dim=3`、`lambda=0.25` | `97db73d11fd80f376a02b0a604d500627622f7e6` | `AbeHou/SemStamp-c4-sbert@a77dce8530e100ac1101981e4be390546c1cb282` |
| SimMark | C4、cosine、`[a,b]=[0.68,0.76]`、`K=250`、无 PCA | `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a` | `hkunlp/instructor-large@54e5ffb8d484de506e59443b07dc819fb15c7233` |

只使用官方检测公式。SemStamp 使用固定 LSH projection、前一 unit region
导出的 accept mask 和严格的相邻 hit；SimMark 使用官方 instruction
`Represent the sentence for cosine similarity:`、`fix_space=True`、归一化
embedding 与 soft count。

SimMark 的 `gamma` 是需要从 human pair distances 估计的 detector 参数，
只能使用独立 `detector_fit` null。它不得使用 certificate calibration、
test 或 positive。计算必须复现官方 1,000-bin histogram 和 bin-center
interval mask，不得改成逐 pair 精确计数。SemStamp 的 `lambda=0.25` 是
固定参数，不从数据重估。

## 2. 冻结数据

### 2.1 SemStamp

- 数据 revision：
  `abehou/semstamp-data@bd6e948de2a6fc30f7670dfad347c2b79e252687`；
- clean positive：
  `c4-semstamp-pegasus-parrot/semstamp-pegasus-bigram=False/` 的 `text`；
- human/null：`original-c4-texts/` 的 `text`；
- 不使用 `para_text`、bigram、k-SemStamp、BookSum 或 vanilla 文件。

### 2.2 SimMark

- 数据与代码 revision：
  `DabiriAghdam/SimMark@8b91c97cc1d8cc4a219917cdff628ae750f8dd5a`；
- clean positive：`watermarked/c4/c4-cosine/` 的 `text`；
- human/null：`human/c4/` 的 `text`；
- 不使用 `test-gen-embed.pkl`，因为其 preprocessing、模型 revision 和
  row alignment 尚无独立锁定；
- 不使用 paraphrased、bigram、Euclidean/PCA、BookSum 或 TIFU 文件。

每个 Arrow row 必须保存：

- source repository、revision、relative path 和 row index；
- raw field type、UTF-8 SHA256、canonical tape SHA256；
- 原始 unit 数、atom 数、资格状态和唯一排除原因；
- calibration/test/positive 身份。

数据 payload 获得单独授权后，第一步只能做 schema、row count、重复项、
跨 cohort overlap 和 source identity 审计。未通过前不得加载模型。

## 3. Direct unit-list adapter

官方入口会对字符串调用 `nltk.sent_tokenize`，对 list 直接使用元素。WP2
必须先构造一次原划分 `P0`，之后所有候选划分都直接传 unit list 给冻结
detector core，禁止把候选重新拼成文档后再次调用自然语言 segmenter。

### 3.1 原划分

每个系统使用其官方 requirements 中冻结的 NLTK 版本：

- SemStamp：`nltk==3.8.1`；
- SimMark：`nltk==3.9.1`。

若数据字段是字符串，`P0=sent_tokenize(text)`；若字段是 list，
`P0=list(text)`。每个 unit 必须非空、等于自身 `.strip()`，并能按顺序无歧义
映射到 canonical tape，否则在读取任何 detector score 前排除。

canonical tape 定义为：

```text
" ".join(P0)
```

atom 是 canonical tape 中 maximal non-whitespace span，即正则 `\S+`。
这保留 atom 的字节、身份和顺序，只把原 unit 之间的空白规范化为一个 ASCII
space；因此本协议是 **word/punctuation-atom-preserving partition
certificate**，不是原始字节串或自然句法等价证书。

### 3.2 候选 unit

候选边界只能位于相邻 atom 之间。unit 文本是 canonical tape 对应跨度的
原样 substring，去掉边缘空白；不增加句号、不改大小写、不移动标点。

SimMark 严格复现官方 `fix_space=True`：

- 文档首 unit 原样 embed；
- 所有后续 unit 在 embed 前增加一个 ASCII leading space。

SemStamp 不增加该 prefix。对所有合法 span，prefix 状态由其起点是否为
`0` 唯一决定，所以 pair score 仍是确定的 `q(h,i,j)`。

### 3.3 Adapter 等价门

在任何完整 cohort 运行前，对 detector-fit/null/positive 各取冻结 hash
排序最前的至多 20 篇，比较：

1. 官方入口在 `P0` 上的 unit、edge score 和文档 score；
2. direct-list adapter 的 `k=0` unit、edge score 和文档 score。

SemStamp 的 region、mask、hit 和最终 z-score 必须逐项相同；SimMark 的
preprocessed unit 字符串必须相同，cosine/soft count/z-score 的最大绝对
误差不得超过 `1e-6`。任一失败即 Stop，不得通过改文本或容差补救。

## 4. Threat set

沿用 WP1b 的固定单位数定义：

$$
\mathcal A_k(x,P_0)=
\left\{
P:
\begin{array}{l}
B(P)\subseteq G,\ |B(P)|=|B_0|,\\
|B(P)\setminus B_0|\le k,\\
5\le |u|\le35\quad\forall u\in P
\end{array}
\right\}.
$$

冻结参数：

- atom 序列：第 3 节的 `\S+`；
- 合法 gap `G`：全部相邻 atom 间 gap；
- 固定单位数：`m=|P0|`；
- unit atom 长度：`5--35`；
- 半径：`k in {0,1,2,3}`；
- 主半径：`k=1`；
- 文档必须有 `m>=2`，且 `P0` 自身满足长度门。

全部资格条件只依赖文本与协议，不依赖 detector 分数。该 broad lattice
允许语言学上不自然的 unit，因此证书解释严格限于显式 partition threat
set；不声称每个划分都能由表面标点编辑或真实 segmenter 产生。

对每篇文档、每个 `k`，使用已验证的 exact edge-state DP 计算：

$$
C_k(x)=\min_{P\in\mathcal A_k(x,P_0)}D(x,P).
$$

必须保存最坏 witness、完整重新计分、threat-set size、逐 relocation
计数、状态数、转移数和运行时间。缺失/非有限 score、空 threat set、witness
复算不一致或设备非确定性均 fail closed。

## 5. Null 隔离与阈值

每个系统独立处理，不跨系统池化。先按 raw UTF-8 SHA256 去重，并对
positive/null 做交叉碰撞检查；任何相同文本只能保留 null 身份，positive
侧记为预分数排除。

对剩余 null 计算：

```text
H = SHA256(system_id || data_revision || row_index || raw_text_sha256)
```

按 `H`、row index 稳定排序后，精确切成：

- 前 20%：`detector_fit`；
- 中间 40%：`certificate_calibration`；
- 最后 40%：`independent_test`。

取整余数全部给 independent test。身份冻结后不可因长度流失或结果重新分配。
最低门为：

- SimMark detector-fit：`>=200` 篇；
- certificate calibration：`>=399` 篇；
- independent test：`>=400` 篇；
- score-blind eligible clean positive：`>=200` 篇。

任一系统不足即 Stop。SemStamp 的 detector-fit 仅作为未消费 holdout，不参与
参数或阈值。

目标 FPR 固定为 `alpha=0.05`。对每个系统和每个 `k`，只用完整
calibration certificate scores 冻结：

$$
r_k=\left\lceil(n_{\rm cal}+1)(1-\alpha)\right\rceil,
\qquad \tau_k=C_{k,(r_k)}.
$$

判定严格使用 `C_k > tau_k`。test 和 positive 不得进入 `gamma`、阈值、
threat set 或资格规则。主半径 `k=1` 的两个系统各报单侧 97.5%
Clopper--Pearson 上界，以 Bonferroni 控制两个主 FPR 门的 familywise 95%
置信度；两者都必须 `<=0.08`。`k=0,2,3` 报单侧 95% 区间，明确为次要分析。

## 6. Positive 与 non-vacuity 门

positive 全部保持独立，不按 raw detection 结果筛选。每个系统报告：

- `C0 > tau0` 的 clean baseline TPR；
- `C1 > tau1` 的主 certified-positive rate；
- `k=0,2,3` 的全部 rate 和精确二项区间；
- `C0-Ck`、raw-positive conditional retention 和 threat-set size；
- 所有预分数排除、计算失败和设备失败。

继续进入论文级 WP3 的最低门为：

1. 每个系统 clean baseline TPR `>=0.80`；
2. 每个系统 `k=1` certified-positive point estimate `>=0.20`；
3. 每个系统 `k=1` rate 的单侧 95% Clopper--Pearson 下界 `>0.10`；
4. 第 5 节两个主 FPR 门都通过。

这些是项目 Stop/Go 门，不是效果量显著性结论。任一失败即把该方向封存为
算法可算但真实 certificate vacuous 或 detector reproduction 不足，不换域、
不换 positive、不缩 threat set 补救。

## 7. 环境、缓存与资源

SemStamp 与 SimMark 的官方 requirements 冲突，必须用两个独立 immutable
Linux 环境。SemStamp 官方 LSH 路径在
`sampling_lsh_utils.get_mask_from_seed` 中创建 CUDA generator 并硬编码
`torch.randperm(..., device='cuda')`；因此 SemStamp 必须在 NVIDIA CUDA
环境运行，当前 Mac CPU/MPS 不允许宣称等价。SimMark README 也把论文复现
标为 GPU。

下载获得另行授权后必须：

- 按 revision 获取模型快照，核验主权重 LFS SHA256；
- 只获取第 2 节所列 Arrow、`dataset_info.json` 和 `state.json`；
- 核验每个 Arrow 的 Git blob SHA-1；
- 保存 Python、package lock、OS、GPU、driver、CUDA 和 deterministic
  setting；
- 禁止 floating revision、自动回退模型或在线补文件。

adapter 只抽取 pinned source 中的 LSH/embedding、pair score 和 z-score
核心，不执行官方 CLI 的无关 import side effect。尤其不得实例化
`detection_utils.py` 顶层的 `BERTScorer`，也不得加载默认 OPT tokenizer；
它们不参与本协议 detector score，却可能隐式下载未预算的 DeBERTa/OPT
资产。该最小适配仍必须通过第 3.3 节的 `k=0` 等价门。

缓存键至少包含：

```text
system/code/data/model revision
weight SHA256 + dependency lock + device fingerprint
detector parameters + canonical tape SHA256
span endpoints + is_first_unit + unit UTF-8 SHA256
```

SemStamp 可持久化 span region；SimMark 可在单文档内暂存 normalized
embedding，持久化 pair score 和 DP 结果。不得复用来源不明的
`test-gen-embed.pkl`。

资源阶段门：

1. adapter 等价最多 60 篇；
2. 冻结 20 null + 20 positive 做计时，不得查看 aggregate TPR/FPR；
3. 由实际 span 数外推完整运行 GPU-hours、peak VRAM、cache 和墙钟；
4. 若任一 300-atom 文档预计超过 10 分钟、peak VRAM 超设备 80%、完整运行
   超过 48 GPU-hours/系统或 derived cache 超过 50 GiB/系统，则 Stop 并
   重新做资源授权，不能静默缩小 threat set。

## 8. Payload 预算

当前 metadata 给出的 content-byte 下界：

| 项目 | Bytes | GiB |
|---|---:|---:|
| SemStamp model snapshot | 438,964,159 | 0.409 |
| Instructor-large snapshot | 1,346,259,440 | 1.254 |
| 冻结四个 dataset 目录的 load-from-disk 文件 | 8,418,870 | 0.008 |
| **最小冻结 payload** | **1,793,642,469** | **1.670** |
| 两仓全部 Arrow（参考，不计划全取） | 147,254,848 | 0.137 |
| 两模型 + 全部 Arrow | 1,932,478,447 | 1.800 |

Hugging Face 两仓 `usedStorage` 合计 `7,588,361,586` bytes，包含仓库历史，
不能作为当前 snapshot 的传输预算。上表也不含 package wheels、Git/HTTP
overhead 和 derived cache。

## 9. 许可与授权门

- SemStamp code 仓、data 仓和模型 card/API 均未给出明确 license；
- SimMark code 是 MIT；
- Instructor-large 是 Apache-2.0；
- SimMark dataset metadata 的 license 字段为空。

因此公开可访问不等于已获得可复现实验的再分发/使用依据。payload 下载前
必须记录机构或项目层面的使用依据；本协议不作法律结论。

当前调用与授权固定为：

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`

只有许可/使用依据、独立 Linux CUDA 环境、两个 dependency lock、payload
下载预算和 detector 执行预算被用户逐项明确授权后，才能创建新的执行目录；
本 readiness 目录永久保持只读审计性质。
