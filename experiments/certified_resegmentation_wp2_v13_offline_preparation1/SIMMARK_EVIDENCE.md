# SimMark 第二系统证据与待补材料

日期：2026-09-27。状态：整理完成，正式生成/评分/证书仍 Stop。

## 1. 版本与结论演进

| 阶段 | 环境或改动 | 已有证据 | 结论边界 |
|---|---|---|---|
| v9 固定 detector | sentence-transformers 3.2.1 默认 prompt pooling | interval gamma=0；test 27/400，positive 89/1000 | 健康门失败 |
| v11 R1 | 同固定版本，官方 core/direct 对照 | 2,000 条全部等价，score 最大误差约 1.15e-14 | 异常不是 direct 偏离官方实现 |
| v11 R2 S0/S1/S2 | all-null/v9 split/exact gamma | 都没有落入指定 interval 的 null pair | histogram gamma 估计不是主因 |
| v11 R2 S3 | 只关闭 prompt pooling | AUROC 0.9966；split TPR 99%，FPR CP95 upper 8.33% | 支持 pooling 兼容性机制；未获得正式 detector 身份 |
| v11 R2 S4 | 去掉 leading space | 未恢复 interval mass 或原区分度 | 前导空格不是主因 |
| v12/v13 | 未选择或重训 SimMark detector | 等待作者运行时语义；SemStamp 独立推进 | 不能据 S3 胜出解除第二系统门 |

冻结代码/数据 revision：
`8b91c97cc1d8cc4a219917cdff628ae750f8dd5a`；
模型 revision：`54e5ffb8d484de506e59443b07dc819fb15c7233`。

R1/R2 环境为 Python 3.10.12、torch 2.4.1+cu121、transformers 4.46.3、
sentence-transformers 3.2.1、NLTK 3.9.1、NumPy 1.24.4。R1 batch size 64，
R2 encoding batch size 256；这是历史阶段的固定配置，不是本轮新改动。

原始模型权重 SHA：

| 文件 | SHA256 |
|---|---|
| `pytorch_model.bin` | `fb7f63752cf10103be938bc50dfad0b6fa1e63bc67b963471fc827838d9bbb41` |
| `2_Dense/pytorch_model.bin` | `a6e82cba0876dacbadccdea565c9e19e29848d994d23968bd1343b8f0f762bdc` |
| 官方 `detection.py` | `f54c907d9534c50b6e403cdadafcd88dd98eec6b5b2659a7a9d09029f726bd79` |

## 2. 上游只读核查

本轮读取 [issue #3](https://github.com/DabiriAghdam/SimMark/issues/3) 及
comments API：问题名为 `Low AUROC`，独立用户报告
`AUROC=0.667347`。截至本次查询，评论数为 **0**；issue 由提问者自己在
2026-07-18 关闭，最后更新时间未变。

因此 issue 的 `closed` 状态不能视为作者确认修复，也没有提供论文
运行环境、Pooling 配置或原始 score oracle。选取字段保存在
`UPSTREAM_STATUS.json`；本轮未向作者或其他人发送消息。

## 3. 最小待补材料

| 缺口 | 需要的材料 | 为何需要 |
|---|---|---|
| 作者实际运行时 | Python/torch/transformers/sentence-transformers 版本或完整 lockfile | 区分版本兼容性与作者原检测语义 |
| Pooling 语义 | 模型保存的 Pooling 配置、`include_prompt` 实际值、instruction 与正文编码路径 | 确认是否应排除 instruction tokens |
| 数值 oracle | 固定发布身份/顺序的 embeddings 或 cosine、gamma、z-score 数组及 SHA | 定位第一处数值分歧，核对论文工作点 |
| 统计口径 | gamma 拟合身份、阈值选择、ties 和 FPR/TPR 分母 | 避免把官方回退阈值当作有效 5% 工作点 |

只要获得其中材料，先按固定历史身份建立最小对照，检查 tokenizer 输出、
prompt mask、pooling 后向量、cosine、interval hit、gamma、z-score 的第一
处分歧。该运行仍须单独定义输入和执行范围；本轮不启动模型验证。

正式恢复顺序为：作者语义证据 → detector 合同冻结 → 新的 score-blind
资产与生成协议 → 各系统独立 B0 → 通过后 B1。不得以历史 S3 的好结果
选择同批数据上的新正式模型。

## 4. 当前论文范围

若 SemStamp 后续 B0/B1 通过，最多形成单系统实证加上一般 pairwise
理论。SimMark 当前可以作为运行时兼容性诊断案例和外部有效性限制，
不能作为已通过确认门的第二系统，也不能通过另一个系统成功来补齐。

历史来源：
`../certified_resegmentation_wp2_v11_detector_reproduction1/R1_R2_CONCLUSION.md`、
`r1_simmark.json`、`r2_simmark.json` 与 `RESULTS.sha256`。
