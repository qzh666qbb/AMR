# Unitization Watermark Project Go/No-Go

日期：2026-09-22

状态：**广义 unitization 主线 No-Go；仅保留“可认证重分句鲁棒性”作为条件性新方向。**

本文件是新项目立项审计，不是旧 SWAN 实验续跑授权。本轮没有调用生成
API、watermark detector、AMR parser 或 S2Match，也没有产生新的攻击、
检测或质量端点。

## 1. 执行结论

原拟主线：

> Sentence-level semantic watermarks suffer from unitization dependence.

不能作为新的 CCF-A 主线启动。原因不是现象不存在，而是核心内容已经被
2026 年最近邻直接覆盖：

- AliMark 已把 sentence splitting/merging 作为主要结构扰动，并通过
  re-structuring 和 bit-sequence alignment 缓解；
- SwordStamp 已在四个语义水印上统一研究 rewording、reordering 和
  resegmentation；
- SwordStamp 代码已包含 `merge_adjacent`、`split_midpoint`、
  `boundary_exchange` 和 `uniform_rechunk`；
- 其中 `boundary_exchange` 已经是保持检测单元数不变、词汇和词序不变的
  边界交换；
- SwordStamp/k-SwordStamp 已用 sub-sentence semantic spans 提出结构更
  稳健的检测和注入方法；
- SimMark、TextSeal、WaterSeeker 和 adaptive watermark segmentation
  又分别覆盖句级软统计、多区域检测和自适应片段定位。

因此，以下内容都不能再作为本项目的主要创新：

1. 首次发现句级语义水印依赖句界；
2. 首次提出 merge/split 或零词汇 resegmentation；
3. 首次用固定 `N` 的 boundary exchange 分离 unit-count 效应；
4. 首次提出子句、滑窗、多切分或重构集成检测；
5. 首次跨多个语义水印建立重分句 benchmark。

继续按该题目做实验，最多形成复现或补充 benchmark，不能解决当前
“超越 SWAN 单点漏洞”的创新问题。

## 2. 与最近邻的重叠

| 工作 | 已覆盖的 unitization 内容 | 对新主线的影响 |
|---|---|---|
| SemStamp / k-SemStamp | 逐句语义区域、前句条件、句级 z-test | 基础句级语义水印 |
| SimMark | 相邻句嵌入相似度、soft count、句级统计 | 又一个可运行句级体系，但不是新问题 |
| AliMark | 枚举 merge/split 重构，做自适应 bit alignment | “多重构检测”已被直接覆盖 |
| SwordStamp / EDA | 四个方案上的 reword/reorder/resegment；显式区分 unit count 与 unit contamination | 广义 unitization audit 已被直接覆盖 |
| SwordStamp structural atoms | `merge_adjacent`、`split_midpoint`、`clause_migrate`、`boundary_exchange`、`uniform_rechunk` | 原计划的最小变换矩阵已存在 |
| SwordStamp / k-SwordStamp | 固定 valid set、order-robust detection、sub-sentence semantic spans | 一般“子句级防御”已被直接覆盖 |
| WaterSeeker / geometric-cover detection | 滑窗、局部遍历、混合来源水印片段定位与 FPR 门 | 一般 window search 不是空白 |
| TextSeal | multi-region localization 与 adaptive ensemble | 一般 multi-region ensemble 不是空白 |
| Adaptive Testing for Segmenting Watermarked Texts | 自适应统计量和 change-point segmentation | 一般自适应片段检测不是空白 |
| PASA | semantic-invariant attack 下的理论误差、鲁棒性和无失真框架 | 泛化理论叙事也已有强邻近工作 |

SwordStamp 的覆盖尤其决定本次 No-Go。其公开 artifact 不只是论文摘要，
而是已经冻结：

- 1,024 篇 provider 文档和 1,024 篇独立 null；
- SemStamp、k-SemStamp、PMark、SAMark 四个比较方案；
- 5% FPR 和 90% content-preservation 条件；
- 句子、semantic span 和结构攻击矩阵；
- provider、embedder、paraphraser、judge 和数据集的精确 revision。

这已经比原拟“先找两个句级系统做 split/merge/count-neutral pilot”的范围
更广。重复该路线不满足立项门。

## 3. Baseline 可运行性审计

### 3.1 当前本地资产

| 系统 | 当前版本/状态 | 可运行性结论 |
|---|---|---|
| SWAN | 本地 `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a` | detector 可重放；source-anchored 正例生成已负向停止，只能作旧 case study |
| SwordStamp | 本地 `b7925dc76d56403ee94f80c9b7737c6d10306088`，工作树干净 | 代码和中心文件齐；无编译结果 bundle，无正式生成数据 |
| KGW | 本地 `82922516930c02f8aa322765defdb5863d07a00e` | 可作 token-level 对照 |
| SynthID-Text | 本地 `addb4a158143c7c6851a1308f78b89fceed59683` | 可作 token-level 对照 |
| PMark | SwordStamp 固定 gitlink `5a8ad3008fdc2c58e607de2f60941c2d1911deb9`，未初始化 | 需要补 submodule 和独立环境 |
| SAMark | SwordStamp 固定 gitlink `9160b8025fda05be9a36e02abf0450c1249693cc`，未初始化 | 需要补 submodule |

### 3.2 可获取但尚未纳入本地的实现

| 系统 | 2026-09-22 远端 HEAD | 官方状态 |
|---|---|---|
| AliMark | `975039c390078e17b913dc88f5e873a3f62fdf37` | ICML 2026 代码和数据入口已公开 |
| SemStamp / k-SemStamp | `97db73d11fd80f376a02b0a604d500627622f7e6` | 官方数据、generation 和 detection 已公开 |
| SimMark | `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a` | EMNLP 2025；公开生成、检测和水印数据入口 |
| SeqMark | `3c1ae8f9988e025e3d564839817a15a85bdcf0ff` | 公开 generation/detection 配置，但文档较薄 |
| PMark 默认分支 | `75140fe7142f88c51ba50984d9eb07f44f5961b3` | 正式实验应优先用 SwordStamp 的公平比较 pin |
| SAMark 默认分支 | `e098bd347ba936c3e9335db6f24632fd0c319141` | 正式实验应优先用 SwordStamp 的公平比较 pin |

### 3.3 资源门

当前本机 PyTorch 状态：

```text
torch=2.4.1
cuda_available=false
mps_available=true
```

SwordStamp artifact 明确要求：

- provider generation / EDA：至少一张 24 GB CUDA GPU；
- DIPPER 和部分比较生成：建议至少 40 GB CUDA GPU；
- Qwen3-32B 三次 judge：80 GB GPU 或等价并行资源；
- 完整模型、数据和输出：数百 GB 存储；
- 完整 1,024-document 矩阵：多日 GPU 调度。

因此，本机可以做代码审计、CPU 单测、数学原型和小型 detector 接口测试，
但不能诚实地称为 SwordStamp/AliMark 的正式等价复现。没有外部 CUDA 资源
和独立预算前，不启动多系统生成。

## 4. 条件性保留的新切口

广义 unitization 方向 No-Go 后，当前只保留下面这个不同的问题：

> Can a watermark detector certify that its decision survives every admissible
> word-preserving resegmentation within a declared boundary budget?

中文表述：

> 能否给水印检测结果附带一个“重分句鲁棒性证书”，证明攻击者在不改词和
> 词序、只允许移动至多 `k` 个边界时，任何合法切分都不能把判定翻转？

这与 SwordStamp/AliMark 的区别必须是：

- 不是再提出一个经验攻击；
- 不是尝试若干候选重构后取最好分数；
- 不是固定使用一种 semantic-span 分割；
- 而是对预先声明的完整切分威胁集合计算最坏情况，并给出可验证保证。

### 4.1 初步形式化

给定固定词序列 `x`、原划分 `P0` 和允许的划分集合
`A_k(x, P0)`，检测器在划分 `P` 下的统计量为：

$$
D(x,P).
$$

定义最坏情况证书：

$$
D_{\mathrm{cert}}(x;k)
=
\min_{P\in A_k(x,P_0)} D(x,P).
$$

当

$$
D_{\mathrm{cert}}(x;k) > \tau
$$

时，才声称该文本在半径 `k` 内对重分句保持 positive。

`A_k` 必须在任何结果前固定，并至少约束：

- 词和词序完全不变；
- 只移动、删除或增加声明数量的边界；
- 每个单元满足固定最小/最大词数；
- 可选地固定单元总数；
- 不允许根据真实 detector 输出修改语法合法性规则。

### 4.2 可能的算法空间

对每个单元独立计分、再可加聚合的 detector，可预计算所有合法跨度分数，
再用动态规划求最坏划分。

对 SemStamp/SimMark 这类相邻单元依赖 detector，需要把前一个跨度加入状态，
形成 edge-state 动态规划。复杂度会高于独立单元情形，必须先证明在正常
100--300 词文档上可计算。

对任意黑盒、全局非分解 detector，不保证存在有效动态规划。因此该方向
不能预先声称对所有水印通用。

### 4.3 当前新颖性状态

本轮定向检索没有发现直接对“watermark detector + word-preserving
resegmentation”给出完整划分集合最坏情况证书的工作。

但这不是不存在证明。以下工作构成必须进一步排除的邻近：

- RLCracker 的 adaptive robustness radius；
- Text-CRS 等文本分类 certified robustness；
- WaterSeeker、TextSeal 和 geometric-cover 的窗口搜索与 FPR 控制；
- AliMark 的重构候选搜索；
- SwordStamp 的 order/sub-sentence robustness。

所以该切口目前只是 **Conditional-Go**，不是已成立的论文创新。

## 5. 零付费数学可行性预检

只有以下工作允许立即开展：

### WP0：定义与先行工作排除

- 写出 threat set、证书、soundness 条件和不可覆盖的 detector 类；
- 定向核对 certified watermark robustness、scan statistics、
  segmentation lattice 和 post-selection FPR；
- 明确与 RLCracker、AliMark、SwordStamp、WaterSeeker、TextSeal 的差异。

### WP1：算法正确性

- 为独立单元加性 detector 实现 exact DP；
- 为小长度文本枚举全部合法划分，与 DP 逐项比对；
- 给出时间/空间复杂度；
- 再判断相邻单元依赖 detector 是否存在可用 DP。

### WP2：只读公开数据接口预检

- 优先使用官方已发布的 watermarked/human 数据，不重新生成；
- 首选两个独立体系，例如 SemStamp/k-SemStamp 与 SimMark；
- SWAN 只作第三个结构不同的支持性 case，不承担立项；
- 不修改官方 detector score，只在其上计算声明的最坏划分。

### Conditional-Go 门

必须全部满足：

1. 最新检索没有发现直接同题 certificate；
2. DP 与穷举在全部小实例逐字一致；
3. 至少覆盖独立单元和相邻单元依赖两类 detector 中的一类，并证明另一类
   的边界；
4. 至少两个非 SWAN 官方系统有可用的公开正例和 null；
5. 证书在正常长度文本上不是几乎全为 vacuous；
6. document-level FPR 能在完整 certificate 流程后独立校准；
7. 正式实验资源和预算另行冻结。

### Stop 门

任一项成立即停止：

- 只能在 SWAN 上运行；
- 与现有 certified robustness 或 watermark segment search 等价；
- 只能抽样若干划分，不能提供 exact 或概率保证；
- 正常长度复杂度不可接受；
- 证书对绝大多数 clean positive 都为 negative；
- 需要根据已见检测结果后验修改 threat set；
- 必须先运行新的大规模付费生成才能判断数学算法是否成立。

## 6. 旧实验处理

下列旧路线继续永久封存：

- target-47 单槽补跑；
- source-anchored 21 句生成；
- `swan_count_neutral_final1` main；
- `swan_source_anchored1` main；
- 在已观察 source 上换 prompt、target 或阈值；
- 为补齐旧 checkbox 而重新生成检测 cohort；
- 旧 SWAN 专用防御网格。

下列资产可作为开发资料，但不得升级其原有主张：

- 30 篇短文本 A-B-A；
- 126 词单篇 target-47 工程正例；
- `N` 守恒变换和精确恢复代码；
- SWAN parser/S2Match 缓存和审计接口；
- KGW/SynthID 本地 detector；
- 哈希、日志、预算和 FPR 协议基础设施。

## 7. 预算与授权

本 Go/No-Go 审计和后续 WP0/WP1 的授权边界为：

- provider/API 调用：`0`；
- 新 watermark generation：`0`；
- 新 LLM judge：`0`；
- 外部 CUDA 作业：`0`；
- 允许：本地 CPU/MPS、公开论文和代码读取、穷举单测、合成分数测试。

WP2 若只读取已公开结果和运行本地 detector，可在单独 protocol 冻结后执行。
任何模型下载、外部 GPU、付费 API 或正式多系统生成都需要新的明确授权。

## 8. 最终裁决

| 候选项目 | 裁决 | 原因 |
|---|---|---|
| Unitization dependence benchmark | **No-Go** | SwordStamp 已做多方案、结构攻击和 unit-count 分解 |
| Multi-segmentation / sub-sentence defense | **No-Go** | AliMark、SwordStamp、TextSeal 已直接覆盖 |
| SWAN count-neutral 正常长度补全 | **No-Go** | 仍是单系统补洞，且旧生成路线已触发停止 |
| Certified robustness to resegmentation | **Conditional-Go** | 本轮未见直接同题，但需先过理论、复杂度、FPR 和两系统门 |

说人话：

> 旧题不能再靠“多测几个水印”救回来。现在唯一值得花小成本验证的是：
> 不再找一个能绕过句界的例子，而是计算所有允许句界中最坏的那个，并证明
> 检测结果在给定攻击半径内不会翻转。这个证明做不出来，就停止整个句界方向。

## 9. 核验来源

检索和代码核验日期均为 2026-09-22。

- [SWAN, arXiv:2605.04305](https://arxiv.org/abs/2605.04305)
- [AliMark, arXiv:2605.29434](https://arxiv.org/abs/2605.29434)
- [SwordStamp, arXiv:2608.27666](https://arxiv.org/abs/2608.27666)
- [SemStamp, NAACL 2024](https://aclanthology.org/2024.naacl-long.226)
- [k-SemStamp, arXiv:2402.11399](https://arxiv.org/abs/2402.11399)
- [SimMark, arXiv:2502.02787](https://arxiv.org/abs/2502.02787)
- [PMark, arXiv:2509.21057](https://arxiv.org/abs/2509.21057)
- [PASA, arXiv:2605.10977](https://arxiv.org/abs/2605.10977)
- [TextSeal, arXiv:2605.12456](https://arxiv.org/abs/2605.12456)
- [WaterSeeker, arXiv:2409.05112](https://arxiv.org/abs/2409.05112)
- [Efficiently Identifying Watermarked Segments, arXiv:2410.03600](https://arxiv.org/abs/2410.03600)
- [Adaptive Testing for Segmenting Watermarked Texts, arXiv:2511.06645](https://arxiv.org/abs/2511.06645)
- [RLCracker, arXiv:2509.20924](https://arxiv.org/abs/2509.20924)
- [Text-CRS, arXiv:2307.16630](https://arxiv.org/abs/2307.16630)

精确仓库版本、旧审计输入哈希和本轮无调用声明见
`evidence_manifest.json`。
