# 统一投稿使用的最终文献刷新

执行日期：2026-10-02

状态：**已完成；投稿前唯一一次文献刷新已使用。**

> 2026-10-06投稿结构纠正：本次冻结检索原本服务于SWAN Branch C定位，
> 统一稿同时纳入此前已完成并已有固定来源的SemStamp、k-SemStamp、
> SimMark与certified-resegmentation工作。该编辑不构成第二次主题检索，
> 不改变本文件的查询截止日，也不授权新实验。

## 1. 范围与方法

本轮严格执行 `PROTOCOL.md` 的六组固定查询、八项已知工作版本核验和停止
规则。检索截止时间为2026-10-02。搜索摘要只用于定位；版本、发表状态和
方法边界以 arXiv、OpenReview、作者/会议页面和官方仓库为准。

本轮没有运行代码、模型、数据生成、parser、S2Match、detector 或
certificate，也没有扩展 citation network。

## 2. 固定查询结果

| 查询 | 纳入的直接结果 | 处理 |
|---|---|---|
| semantic watermark + sentence segmentation/resegmentation | SWAN、AliMark、SwordStamp | 进入最近邻矩阵 |
| sentence-level watermark + split/merge | AliMark、FreqMark、CoheMark | 后两者仅作广义句级背景 |
| SWAN AMR watermark segmentation | SWAN | 核验其公开检测链路和未来方向 |
| AliMark sentence watermark | AliMark | 核验 split/merge 与重构检测覆盖 |
| SwordStamp watermark resegmentation | SwordStamp | 核验 resegmentation、`N` 效应和 semspan |
| watermark robustness unitization boundary | 无新增直接 SWAN 复现 | 通用编码界、图像水印和非学术页面排除 |

固定结果中还出现 SAEMark。SAEMark、FreqMark 和 CoheMark 都使用句级或
分段机制，但本轮没有发现它们直接报告 SWAN 的严格标点 A-B-A，也没有
提供本项目缺失的正常长度 `N` 守恒 SWAN 端点。因此它们扩充背景，不改变
主张裁决。

## 3. 已知工作最终版本

| 工作 | 2026-10-02 官方状态 | 相对旧矩阵 | 主张影响 |
|---|---|---|---|
| [SWAN](https://arxiv.org/abs/2605.04305v1) | arXiv v1，2026-05-05；ACL 2026 Main | 补充正式发表状态 | 不变；被审计系统 |
| [AliMark](https://arxiv.org/abs/2605.29434v1) | arXiv v1，2026-05-28；ICML 2026 regular | 补充正式发表状态 | 更强地限制 merge/split 新颖性 |
| [SwordStamp](https://arxiv.org/abs/2608.27666v1) | arXiv v1，2026-08-27 | 无版本变化 | 仍是最直接最近邻 |
| [SIRA](https://openreview.net/forum?id=fE3kgW7kMp) | ICML 2025 poster；页面最后修改于2025-07-24 | 无变化 | 仅作方法级攻击背景 |
| [DIPPER](https://arxiv.org/abs/2303.13408v2) | arXiv v2；NeurIPS 2023 | 明确当前为v2 | 不变；强复述背景 |
| [WaterPark](https://arxiv.org/abs/2411.13425v4) | arXiv v4，2025-09-29；EMNLP 2025 | **v3更新为v4** | FPR/质量联合口径不变 |
| [RLCracker](https://arxiv.org/abs/2509.20924v2) | arXiv v2，2026-05-14；ICML 2026 | 补充正式发表状态 | 不变；自适应攻击背景 |
| [Chainwash](https://arxiv.org/abs/2605.05503v1) | arXiv v1，2026-05-06 | 无变化 | 不直接覆盖SWAN句界接口 |

## 4. 本轮出现的广义句级工作

| 工作 | 与本项目关系 | 是否进入直接最近邻 |
|---|---|---|
| [SAEMark](https://arxiv.org/abs/2508.08211v1) | 以句子等单元承载多比特信号 | 否；未直接研究SWAN句界A-B-A |
| [FreqMark](https://arxiv.org/abs/2410.10876v1) | 提供句级局部检测，但基于频域token信号 | 否 |
| [CoheMark](https://arxiv.org/abs/2504.17309v1) | 使用句间连贯关系改善句级水印质量 | 否 |

搜索结果聚合页曾显示一个 `SAMark` 相关摘要，但固定查询没有返回可核验的
论文主页或版本。按协议不将其写入主张矩阵，也不继续做 citation
snowballing。

## 5. 官方代码 HEAD 核验

2026-10-02 对七个已知官方仓库执行 `git ls-remote ... HEAD`，结果与
2026-09-16 冻结值全部一致：

| 仓库 | HEAD |
|---|---|
| `amazon-science/SWAN` | `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a` |
| `imethanlee/AliMark` | `975039c390078e17b913dc88f5e873a3f62fdf37` |
| `D-Diaa/SwordStamp` | `b7925dc76d56403ee94f80c9b7737c6d10306088` |
| `Allencheng97/Self-information-Rewrite-Attack` | `eeae0b50bc64bed3e9730ef43d48da5a182983a0` |
| `martiansideofthemoon/ai-detection-paraphrases` | `95f3e2cb5e239929a1fc4bed26bf93f2c368da31` |
| `JACKPURCELL/sok-llm-watermark` | `76b66dfa604075c9c79be71dcaebb5afe652d882` |
| `OTTO-OTO/RLCracker` | `bb78b6ced7d756a9ee36b4b2129e184fa0c9161d` |

## 6. 最终主张影响

- CL03 保持“短文本历史范围支持”，不扩大到正常长度；
- CL04--CL08 全部保持未确认；
- 不声称首次提出 merge/split、resegmentation、unit-count 效应或
  segmentation-aware detection；
- 不把固定查询范围内“未发现直接 SWAN A-B-A 复现”写成全局不存在证明；
- WaterPark 引用更新到v4，其他主张边界不变；
- certified-resegmentation证据流纳入同一篇统一稿，但不改变CL03--CL08；
  其算法、detector-health和readiness主张使用各自冻结证据。

## 7. 最终裁决

本轮没有发现能恢复完整SWAN攻击机制论文定位的新证据，也没有发现推翻
短文本A-B-A保存结果的直接复现。结合已冻结的certificate证据流，最终
可辩护定位更新为：

> 以SWAN行为审计揭示句界接口，再以exact resegmentation框架和
> SemStamp/SimMark系统验证界定可证明保证与现实资源边界。

本文件完成后不再以“投稿前刷新”为理由进行第二轮在线检索。未来若出现
新论文，只能作为投稿后版本维护，不得回溯触发本项目的新实验。
