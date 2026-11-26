# 统一投稿准备裁决

日期：2026-10-06

状态：**TMLR 统一稿准备 Go；主会立即投稿 No-Go；外部提交待作者确认。**

## 1. 口径纠正

投稿收口不是第三条研究支线，也不单独投稿。当前只准备一篇论文，完整纳入：

1. SWAN 历史攻击面、短文本 A-B-A 主行为结果、机制诊断、正常长度确认
   Stop 和定向正例工程；
2. fixed-token/fixed-`N` certified resegmentation 的 threat set、exact
   additive/pairwise DP、校准协议、adapter/core 工程；
3. SemStamp/SimMark 官方接口与公开资产复现、远端 GPU 执行、v9/v10
   detector-health 问题、v11--v16 资产修复、v17 B0 Go 和 v18 readiness
   Stop。

certificate 证据流与 SWAN 证据流在同一稿件中共同回答“句界是否进入水印
检测合同”，但保持主张隔离：前者不补齐 SWAN CL04--CL08，后者不提供
SemStamp/SimMark certified rate。

## 2. 投稿价值判断

| 维度 | 状态 | 依据 |
|---|---|---|
| 统一研究问题 | Pass | 从可观察接口失效推进到完整有限 threat set 的精确认证 |
| SWAN 行为结果 | 有限支持 | 30 篇短文本 A-B-A；`N=1` 上限充分解释固定阈值翻转 |
| Exact 算法 | Pass | additive/pairwise DP 与独立 oracle、退化对照一致 |
| 统计协议 | Pass（合成） | 99,980 篇合成 null、80 个独立 FPR 门通过 |
| 官方接口适配 | Pass | SemStamp/SimMark 小样本等价及全量 official/direct 复算 |
| SemStamp detector health | Pass | v17 test FPR 4.7%，positive TPR 95.4% |
| 真实最终 certificate | Missing | v18 在 score-blind 容量与预算门停止 |
| SWAN 正常长度机制 | Missing | 两条确认路线均在检测前停止 |
| 可复现性 | Pass | 协议、终态、独立审计、replay 与 SHA 链完整 |

主会立即投稿仍为 No-Go：两个最强经验端点都不完整，即 SWAN 正常长度
count-neutral 机制未确认，最终 SemStamp real certified rate 未产生。

TMLR 统一稿为准备 Go。其价值不依赖把 Stop 包装成成功，而在于：

- 一个可复现的系统接口反例；
- 一个有精确 soundness 边界的 certificate 框架；
- 从数学正确性到官方 detector、数据身份和资源可行性的完整审计；
- 对缺失端点和失败门的可核查披露。

## 3. 明确不做

- 不拆成 SWAN 与 certificate 两篇分别投稿；
- 不把 v18 Stop 写成 SemStamp 不鲁棒；
- 不把 v9 SimMark 数值写成健康 detector 下的 certified rate；
- 不把 SWAN `30/30` 直接归因于 AMR parser 或候选图；
- 不把模型辅助质量标签写成独立真人评审；
- 不为提高投稿级别启动 v19、新生成、缩小 threat set 或调高资源门；
- 不执行第二次文献刷新。

## 4. 当前交付

统一范围说明：
`experiments/swan_branch_c_final_literature_refresh_20261002/UNIFIED_SUBMISSION_SCOPE.md`。

英文稿：
`experiments/swan_branch_c_final_literature_refresh_20261002/tmlr_submission/main.tex`。

外部提交前仍需作者确认作者顺序、机构、冲突、伦理、资金和公开 artifact
许可。OpenReview 和 arXiv 均未提交。
