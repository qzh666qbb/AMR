# SWAN Branch C 投稿前最终文献刷新协议

冻结日期：2026-10-02

状态：**本文件写入后开始唯一一次投稿前刷新；不授权任何新实验。**

> 2026-10-06说明：本协议及其六组查询保持冻结，不执行第二次文献刷新。
> 投稿结构已改为统一纳入SWAN与certified-resegmentation；新增引用仅来自
> 2026-09-22已完成的certificate接口审计和已知论文入口，不扩展检索集合。

## 1. 目标

本轮只回答两个问题：

1. 截至2026-10-02，是否出现会改变 Branch C 主张边界的直接最近邻；
2. 哪个发布渠道最适合当前“范围受限系统审计”证据形态。

不搜索新的攻击参数、数据集、模型或防御实现，不由检索结果触发实验。

## 2. 固定检索源

- arXiv 与论文落地页；
- OpenReview；
- 已知工作的官方代码仓库；
- 候选 venue 的官方 scope、submission 和 review 页面。

博客、聚合转载和搜索摘要只能用于定位，不能单独作为裁决证据。

## 3. 固定主题查询

每个查询最多核验前10个可见结果，按论文标题和版本去重：

1. `"semantic watermark" sentence segmentation resegmentation 2026`
2. `"sentence-level watermark" split merge detection 2026`
3. `SWAN AMR watermark segmentation`
4. `AliMark sentence watermark`
5. `SwordStamp watermark resegmentation`
6. `watermark robustness unitization boundary 2026`

纳入条件：工作直接涉及文本水印检测中的 sentence split/merge、
resegmentation、unit-count、segmentation-aware detection，或直接复现
SWAN 的句界行为。只讨论通用改写攻击而不涉及这些对象的工作不进入最近邻
矩阵。

## 4. 已知工作版本核验

固定核验以下8项，不因结果增补新种子：

| 工作 | 冻结入口 |
|---|---|
| SWAN | arXiv `2605.04305` |
| AliMark | arXiv `2605.29434` |
| SwordStamp | arXiv `2608.27666` |
| SIRA | OpenReview `fE3kgW7kMp` |
| DIPPER | arXiv `2303.13408` |
| WaterPark | arXiv `2411.13425` |
| RLCracker | arXiv `2509.20924` |
| Chainwash | arXiv `2605.05503` |

记录标题、当前版本、更新时间、官方页面和是否改变现有裁决。

## 5. 固定 venue 候选

只评估以下三条路线：

1. TMLR：滚动评审的机器学习论文渠道；
2. ReScience C：计算研究复现渠道；
3. arXiv：非同行评审技术报告发布。

评估维度：scope fit、是否接受复现/审计或负结果、篇幅/模板要求、数据与
代码开放要求、截止方式，以及当前稿件缺口是否可在不新增实验的前提下满足。

## 6. 停止规则

- 六个固定查询和八项版本核验完成即停止；
- 三个 venue 的官方页面核验完成即停止；
- 不做 citation snowballing；
- 不把未正式发表、无法确认正文或只有搜索摘要的结果升级为主张依据；
- 不启动代码下载、模型运行、数据生成或检测；
- 本轮完成后将清单中的“投稿前一次文献更新”标记为已使用。

## 7. 交付物

- `LITERATURE_REFRESH.md`：检索结果、版本变化和主张影响；
- `VENUE_DECISION.md`：发布渠道 Go/No-Go；
- `REFRESH.json`：机器可读查询、来源、裁决和零实验声明；
- 英文证据稿与 SHA 清单；
- 权威入口同步更新。
