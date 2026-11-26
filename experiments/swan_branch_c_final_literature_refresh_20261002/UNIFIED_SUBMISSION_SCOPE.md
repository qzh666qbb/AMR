# 统一投稿范围

日期：2026-10-06

状态：**TMLR 统一稿已重构；不是“SWAN 稿 + 独立 certificate 稿”两次投稿。**

## 1. 单一论文问题

统一论文围绕同一个问题组织：

> 句子边界是句级语义水印检测接口的一部分。现有系统在该接口上会出现什么
> 可复现行为，以及能否对声明的完整重分句集合给出精确、可校准的最坏情况
> 保证？

论文内保留两个证据流，但只形成一篇投稿：

1. **SWAN 行为与机制审计**：给出短文本 A-B-A 反例、统计上限、正常长度
   确认路线的停止记录和探索性正例工程；
2. **certified resegmentation 方法与系统验证**：给出固定 token、固定
   单元数、边界 relocation 威胁集，exact additive/pairwise DP、
   post-certificate calibration、SemStamp/SimMark 复现、v17 B0 Go 和
   v18 readiness Stop。

两个证据流共同支持“句界必须进入检测与评测合同”这一总论点，但不得互相
替代系统特异端点。SemStamp/SimMark 结果不补齐 SWAN CL04--CL08；SWAN
短文本反例也不构成 SemStamp/SimMark 的 certificate。

## 2. 统一稿核心主张

| ID | 主张 | 状态 |
|---|---|---|
| U1 | SWAN 在 30 篇短文本上的最终判定可由句界合并与保存跨度恢复可逆改变 | 支持，限于冻结设置 |
| U2 | 固定 token、固定 `N`、有限 boundary-relocation 集合可由 exact DP 求最坏分数 | 算法与 oracle 支持 |
| U3 | 一阶相邻跨度 detector 可由 edge-state DP 精确求解 | 7,669 组 oracle 对照和 1,000 组退化对照支持 |
| U4 | certificate score 应在独立 null 上按半径重新校准，并以独立 test 审计 FPR | 合成统计实现支持 |
| U5 | 最终 SemStamp detector-health 设置可用 | v17：FPR 47/1000，TPR 954/1000 |
| U6 | 最终 SemStamp exact certificate 已完成 | **不支持；v18 在 score 前 Stop** |
| U7 | SimMark 已得到可解释的真实 certified rate | **不支持；v9 baseline detector 不健康** |
| U8 | SWAN 正常长度、句数守恒 AMR 机制已确认 | **不支持；端点未运行** |

## 3. 稿件结构

1. 引言与统一问题；
2. 相关工作；
3. 证据分层与 fail-closed 方法；
4. Part I：SWAN 句界接口审计；
5. Part II：exact resegmentation certificate；
6. 算法、适配器、真实 detector 与资源验证；
7. 讨论、局限性与责任边界；
8. 附录：SWAN 探索/防御负结果、certificate WP1--v18 演进、
   未估计端点和复现边界。

当前英文稿：
`tmlr_submission/main.tex`，编译产物为 `tmlr_submission/main.pdf`。

## 4. 投稿裁决

- 唯一同行评审目标：**TMLR**；
- 主会立即投稿：**No-Go**，因为 SWAN 正常长度主端点和真实最终
  certified rate 均缺失；
- ReScience C：No-Go；
- arXiv：可作为 TMLR 同期或之后的预印本；
- 外部提交仍需作者确认署名、机构、冲突、伦理、资金和公开 artifact 许可。

投稿收口是交付阶段，不是第三条研究支线。当前不授权新实验、v19、缩小
threat set、提高 v18 资源门或第二次文献刷新。
