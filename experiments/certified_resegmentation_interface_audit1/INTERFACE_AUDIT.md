# Certified Resegmentation Interface and Data Audit

日期：2026-09-22

状态：**两个非 SWAN 官方系统的数据存在性门通过；相邻依赖分类通过；
只解锁零模型 edge-state DP（WP1b），不解锁 WP2 detector 实验。**

本轮是只读接口审计。没有下载数据集或模型，没有运行 watermark
detector、生成、parser、S2Match、LLM judge 或外部 GPU 作业。

## 1. 审计对象

| 系统 | 官方代码 revision | 数据 revision/位置 |
|---|---|---|
| SemStamp / k-SemStamp | `97db73d11fd80f376a02b0a604d500627622f7e6` | 官方 submodule `abehou/semstamp-data@bd6e948de2a6fc30f7670dfad347c2b79e252687` |
| SimMark | `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a` | 同一官方仓库 `human/` 与 `watermarked/` |

两个代码 revision 和 SemStamp 数据 revision 在 2026-09-22 仍分别是三个
远端仓库的 `HEAD`。

## 2. Detector 分解

### 2.1 SemStamp / k-SemStamp

官方 `detection_utils.py` 对单位序列 `u_1,...,u_m` 先计算离散区域
`h(u_i)`。第 `i` 个计分项为：

$$
q(u_{i-1},u_i)
=
\mathbf 1\left[h(u_i)\in M(h(u_{i-1}))\right],
\qquad i=2,\ldots,m.
$$

其中 SemStamp 用 LSH region，k-SemStamp 用最近 k-means cluster；
`M(.)` 是由前一单位 region 和 secret key 决定的 accept mask。最终：

$$
z
=
\frac{\sum_{i=2}^{m}q(u_{i-1},u_i)-\lambda(m-1)}
{\sqrt{(m-1)\lambda(1-\lambda)}}.
$$

本地 SwordStamp revision
`b7925dc76d56403ee94f80c9b7737c6d10306088` 的
`watermarking/detect.py` 独立确认了同一循环结构。

结论：

- 原始 SemStamp/k-SemStamp **不是**独立跨度加性 detector；
- 它们是**一阶相邻跨度 pairwise-additive detector**；
- 固定 `m` 后，z-score 分母和 null offset 是常数，最小化 z 等价于最小化
  相邻 pair hit 之和；
- 已完成的 independent-span DP 不能直接使用，但有限 edge-state DP
  原理上适用。

SwordStamp 的 `*_fixed` 变体使用固定 secret-message mask，检测时可降为
独立跨度计分；这不是原始 SemStamp/k-SemStamp baseline，不能替代后者。

### 2.2 SimMark

官方 `detection.py` 对相邻句嵌入计算 cosine similarity 或 Euclidean
distance：

$$
d_i=d(e(u_{i-1}),e(u_i)).
$$

每条边的 soft count 为：

$$
q(u_{i-1},u_i)
=
\exp\left[-K\cdot\operatorname{dist}
\left(d_i,[a,b]\right)\right].
$$

随后：

$$
z_{\mathrm{soft}}
=
\frac{\sum_{i=2}^{m}q(u_{i-1},u_i)-\gamma(m-1)}
{\sqrt{(m-1)\gamma(1-\gamma)+10^{-12}}}.
$$

`gamma` 由 human 相邻句距离落入 `[a,b]` 的经验比例得到，最终阈值也从
human z-score 估计。固定 `m`、冻结 embedder/PCA/`gamma`/阈值后，SimMark
同样是**一阶相邻跨度 pairwise-additive detector**。

## 3. Edge-state DP 可行性

令相邻两个单位为 `[h,i)` 和 `[i,j)`，预计算 pair score
`q(h,i,j)`。状态必须保留上一单位起点：

$$
F(t,i,h,r)
=
\text{前 }i\text{ 个 token 切成 }t\text{ 个单位、}
\text{末单位为 }[h,i)\text{ 时的最小 pair-score 和}.
$$

向新单位 `[i,j)` 转移时：

$$
F(t+1,j,i,r+\delta(j))
=
\min_h
\left[
F(t,i,h,r)+q(h,i,j)
\right].
$$

在最大单位长度 `W` 下，候选前一跨度至多 `W` 个，候选下一终点至多
`W` 个，因此预期时间复杂度为：

$$
O(mkLW^2),
$$

状态空间为：

$$
O(mkLW).
$$

这说明 edge-state DP 有明确、有限且可穷举核验的算法形式。它尚未实现，
也尚未证明 100--300 token 下的实际常数可接受。

## 4. 公开数据资产

### 4.1 SemStamp / k-SemStamp

官方代码仓库把 `semstamp-data` 固定为 revision
`bd6e948de2a6fc30f7670dfad347c2b79e252687`。该 revision 的递归 tree：

- `128` 个条目；
- `30` 个 Arrow 文件；
- Arrow blob 总大小 `59,889,432` bytes；
- 包含 C4 与 BookSum 的 SemStamp、k-SemStamp 和 vanilla 结果；
- 包含 `original-c4-texts` 与 `original-booksum-texts` human/null；
- watermarked/paraphrased dataset schema 包含 `text` 和 `para_text`；
- human dataset schema 包含 `text`。

因此官方 positive 文本和 human/null 文本在技术上存在，不要求重新生成。
但本轮没有下载 Arrow 文件，未核验行数、内容去重、source overlap、
最短单位数或 clean-positive 检测率。

### 4.2 SimMark

官方 revision 的递归 tree：

- `215` 个条目；
- `45` 个 Arrow 文件；
- Arrow blob 总大小 `87,365,416` bytes；
- 三个 human/null 文件：BookSum、C4、Reddit-TIFU；
- 六个未加 paraphraser 后缀的 clean watermarked 文件：
  三个数据域各有 cosine 与 Euclidean/PCA 版本。

例如固定 C4 cosine positive blob 为
`bc8d8f2fa75773b46ca48380ef1ee8bf2077e518`，大小 `1,051,856`
bytes；对应 human C4 blob 为
`263ef71411062841c43abfb7cf552599ef831d32`，大小 `2,606,472`
bytes。两者 schema 都包含 `text`。

因此 SimMark 也满足“公开 positive 与 human/null 文件存在”。本轮同样
没有读取 Arrow 正文或核验样本数、重叠和 baseline TPR。

## 5. 复现与合规阻塞

| 项目 | SemStamp/k-SemStamp | SimMark |
|---|---|---|
| positive/null 存在 | 是 | 是 |
| 无需重新生成 | 是 | 是 |
| detector 依赖 | `AbeHou/SemStamp-c4-sbert`；k-means 另需 centers | 默认 `hkunlp/instructor-large`；Euclidean C4/TIFU 另需 PCA |
| 当前本地模型缓存 | 未发现 | 未发现 |
| 官方 CPU 等价性 | 未建立；代码/README 强调 CUDA seed 一致性 | 代码可选默认设备，但 README 把结果复现标为 GPU |
| 数据许可 | data repo 无显式 license | dataset metadata 的 license 字段为空；不能自动假定上游数据许可 |
| 独立 calibration/test null | 未提供冻结划分 | 未提供冻结划分 |

特别是：

1. SemStamp mask 使用设备相关 `torch.Generator`/`randperm`，官方 README
   明确要求生成和检测使用 GPU 以保持随机种子行为一致；在当前 Mac CPU/MPS
   上不能宣称官方等价检测。
2. SimMark 会先用 human pair-distance 估计 `gamma`，再从 human z-score
   估计阈值。正式证书实验必须将 null 拆成互不重叠的 calibration/test，
   且只能在完整 certificate 流程后校准。
3. 两个数据发布都没有现成的“certificate calibration null”与
   “certificate test null”，所以数据存在不等于 FPR 门已满足。

## 6. 裁决

| 门 | 结果 | 解释 |
|---|---|---|
| 两个非 SWAN 官方系统有公开 positive/null | **Pass（存在性）** | SemStamp/k-SemStamp 与 SimMark 均有固定公开 Arrow 资产 |
| detector 可分解性 | **Pass（pairwise）** | 两者均是一阶相邻跨度 pair score 的固定 `N` 聚合 |
| independent-span DP 可直接复用 | **Fail** | 当前实现没有上一跨度状态 |
| 零模型 edge-state WP1b | **Go** | 递推和复杂度上界明确，可用合成 pair scores + oracle 验证 |
| 当前机器官方 detector 复现 | **No-Go** | 模型未缓存；SemStamp 还有 CUDA RNG 等价约束 |
| WP2 真实 positive/null certificate | **未授权** | 尚无模型、数据本地冻结、独立 null split 和 FPR protocol |
| 整体项目 | **Conditional-Go** | 仍缺真实 non-vacuity、FPR 和跨系统结果 |

说人话：

> 数据不是不存在，算法也不是全局黑盒。SemStamp 和 SimMark 都只依赖
> 相邻两个分段，所以值得继续写并验证 edge-state DP。但现在还不能跑官方
> 检测，更不能把公开数据存在误写成真实证书有效。

## 7. 下一步边界

当前只授权新的零模型 WP1b：

1. 冻结 pairwise detector 的数学接口；
2. 实现 exact edge-state DP 与独立 brute-force oracle；
3. 在全部小实例逐项比对；
4. 检查 100--300 token、合理 `W` 与 `k` 下的 CPU 时间和内存；
5. 保留与 independent-span DP 的退化一致性测试。

WP1b 通过后仍不得自动下载模型或执行 WP2。WP2 必须先冻结：

- 两个仓库和数据 revision；
- 数据下载清单、哈希和许可处理；
- tokenizer、句界渲染和 span-to-text 规则；
- embedder/PCA/cluster-center revision；
- calibration/test null 的独立划分；
- certificate 后阈值与 FPR 估计协议；
- 资源和预算。

## 8. 来源

- [SemStamp official repository](https://github.com/bohanhou14/SemStamp)
- [SemStamp official data repository](https://github.com/abehou/semstamp-data)
- [SemStamp paper](https://arxiv.org/abs/2310.03991)
- [k-SemStamp paper](https://arxiv.org/abs/2402.11399)
- [SimMark official repository](https://github.com/DabiriAghdam/SimMark)
- [SimMark paper](https://arxiv.org/abs/2502.02787)
- [SwordStamp artifact](https://github.com/D-Diaa/SwordStamp)

精确 blob、tree、revision 和零调用声明见 `evidence_manifest.json`。
