# WP0 创新性与研究身份审计协议

日期：2026-10-08  
状态：**冻结后执行。仅授权文献检索与文档核验；不授权实验。**

## 1. 审计对象

候选主张：

> 对 SemStamp 定义包含 boundary insertion、deletion 和 relocation 的完整
> variable-`N` 重分句集合，构造 exact worst-case verifier；进一步使用
> worst-case-aware candidate reranking 提高健康 detector 下的 certified
> TPR，同时保持 FPR、clean TPR 和文本质量。

必须分别核验：

1. exact certificate 是否已有直接同类；
2. variable-`N` 重分句威胁集是否已有完整认证；
3. robust/worst-case-aware semantic watermark encoding 是否已有直接同类；
4. 最近邻是否已经在 SemStamp 上报告 certified TPR；
5. 本项目是否只是在复现 merge/split defense、multi-scale detection 或
   adversarial training。

## 2. 检索截止与来源

检索截止：2026-10-08。

优先来源：

- arXiv；
- ACL Anthology；
- OpenReview；
- ICML、NeurIPS、ICLR、ACL、EMNLP、NAACL、USENIX Security、IEEE S&P、
  CCS 和 NDSS 官方论文页；
- 作者或会议官方代码仓库。

搜索结果摘要、二手博客和搜索片段只能用于发现候选，不作为最终证据。

## 3. 冻结查询簇

### Q1：文本水印认证

- `"certified robustness" text watermark`
- `"certified" semantic watermark resegmentation`
- `"provable robustness" LLM watermark`
- `"worst-case" text watermark detector`

### Q2：重分句与同步

- `sentence watermark resegmentation defense`
- `semantic watermark sentence split merge robust detection`
- `text watermark synchronization boundary insertion deletion`
- `watermark desynchronization error correction text`

### Q3：鲁棒编码

- `robust watermark encoder adversarial training text watermark`
- `worst-case aware watermark generation semantic`
- `min-max text watermark generation`
- `certified robust watermark encoding LLM`

### Q4：直接系统

- `SemStamp resegmentation robustness certificate`
- `k-SemStamp sentence split merge defense`
- `SimMark segmentation robustness`
- `SwordStamp certified robustness`
- `AliMark certified watermark`

### Q5：邻近理论

- `dynamic programming segmentation adversarial robustness certificate`
- `structured prediction segmentation certified robustness`
- `synchronization code semantic watermark`

## 4. 纳入与分类

候选文献至少满足一项才进入矩阵：

- 句级或语义文本水印；
- sentence split/merge/resegmentation；
- text-watermark certified robustness；
- robust watermark encoder；
- complete finite threat-set worst-case optimization。

分类字段：

- watermark system；
- attack object；
- fixed/variable unit count；
- sampled、heuristic、bound 或 exact；
- certificate soundness；
- null calibration；
- clean TPR/FPR；
- certified TPR；
- encoder 是否为 worst-case-aware；
- 是否报告真实系统和代码；
- 与候选主张的重合等级。

## 5. 重合等级

- **Direct**：同一问题、相同或更强 threat set、exact/sound certificate，
  且包含 robust encoding 或真实 certified TPR。
- **Strong neighbor**：覆盖重分句与防御，但没有完整 exact certificate，
  或 certificate 不覆盖 variable `N`。
- **Method neighbor**：有认证、DP、adversarial training 或同步码，但对象
  不是语义文本水印。
- **Context only**：只说明背景。

## 6. Go/No-Go 门

### Go

必须同时满足：

1. 没有 Direct 工作完整覆盖候选主张；
2. exact variable-`N` verifier 至少有一个可明确陈述的技术增量；
3. robust candidate reranking 不是最近工作的直接复现；
4. 能将 certificate 与实际 defense 区分；
5. 主端点能够定义为真实 SemStamp 的 certified TPR 提升。

### Conditional Go

若 exact verifier 有增量，但 robust encoder 已有强邻近工作，则只允许：

- 缩小为认证方法研究；
- 或明确提出不同的编码机制后重新审计。

### No-Go

任一情况触发：

1. 已有 Direct 工作；
2. 唯一增量只是工程扩容；
3. 只能报告 sampled attack robustness，无法形成 certificate；
4. 只能把 canonicalization、ensemble 或已有 sub-sentence detector 重命名；
5. 真实 certified endpoint 在定义上不可获得。

## 7. 终态

输出：

- `NOVELTY_GO_NO_GO.md`；
- 检索来源、版本、访问日期和直接证据 URL；
- 候选工作矩阵；
- Go、Conditional Go 或 No-Go；
- 下一步唯一授权。

WP0 终态前禁止启动 WP1--WP8。
