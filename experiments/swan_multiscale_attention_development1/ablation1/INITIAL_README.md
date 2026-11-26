# SWAN 分数级跨尺度注意力融合

版本：`swan-score-msa-v1`，2026-10-23。已完成真实语料缓存上的15组开发验证：学习融合相对短窗、等权平均有检出率收益；交叉注意力相对普通门控的稳定额外增益尚未建立。详见[验证报告](validation1/REPORT.md)和[聚合结果](validation1/SUMMARY.json)。

## 1. 接入位置与边界

```text
S6（6词/步长1）   ─┐
S12（12词/步长6） ─┼→ 各100维S2Match分数 → 分尺度归一化
Ssub（事件子图）  ─┘       → 同模板跨尺度Q/K/V交互 → 动态权重
                          → 100维融合分数 → 全库最大值 → 重新校准
```

这是 MSA 思路在现有不可微检测链上的轻量适配：注意力处理的是三个尺度的**模板匹配证据**，不是原始 token 或 AMR 节点。Ssub 是语义视图，并非严格的等距特征金字塔层。第一版没有尺度内部的 token 自注意力，不能命名为完整的端到端多尺度语义编码器。

当前缓存由 `run_dataset4_fusion_recovery.py` 按已知载体 `span` 汇聚候选窗口。因此，即便融合层不读取目标模板，评估单元仍是 **oracle 对齐的载体槽位**。这不能直接升级为未知句界下的盲文档检测；文档级验证需要先固定不依赖注入记录的候选单元与聚合流程。

代码作为独立后处理入口接在保存的 `vec_d1/vec_d2` 后；历史检测器、P0–P3 输出与论文数字不由此更改。

## 2. 模块关系与对照

| 版本/模式 | 输入与融合 | 要回答的问题 |
|---|---|---|
| 历史 D3/D4 | 整图/子图 max、RRF | 既有规则融合证据 |
| `raw_s6` | S6 原始分数取 bank-max | 原 P1 短窗分数口径；重新校准 |
| `s6` / `s12` / `ssub` | 单尺度，先按模板归一化 | 归一化后单尺度基线 |
| `mean` | 可用尺度等权平均 | 多尺度本身是否有用 |
| `gate` | 无 Q/K/V，逐尺度小网络生成权重 | 仅学习权重是否足够 |
| `attention` | 同模板的三个尺度交互，再生成权重 | 交叉注意力是否带来额外收益 |

所有模式使用相同源文档划分。`raw_s6` 与 `s6` 不可混称：按模板归一化可能改变最终 bank-max 排序。每种模式必须单独定阈值；`attention` 和 `gate` 分别训练，不能拿训练过的注意力与未训练门控对比。

现有缓存无法给出严格的等 S2Match 调用预算对照；短窗与三尺度融合的上游计算成本不同。`new_s2match_calls=0` 仅表示复用缓存，不代表整体检测成本为零。

## 3. 计算方式

输入 $x_{b,s,t}$ 的形状为 `[batch, 3, 100]`。缺失值为 NaN，三个尺度顺序固定为 S6、S12、Ssub。

只用 **训练分区负例** 估计每个尺度、每个模板的均值与标准差：

$$
z_{b,s,t}=\frac{x_{b,s,t}-\mu_{s,t}}
{\max(\sigma_{s,t},0.05)}.
$$

这是用于特征对齐的标准化分数，不是官方 SWAN 的文档 $z$ 检验。保留连续分数，可避免把所有输入先压成有上限的经验尾部值；这不保证解决原始分数并列或低假阳工作点分辨率问题。

每个模板在每个尺度形成特征 $[z_{s,t},z_{s,t}-\max_jz_{s,j}]$，投影到 16 维并加尺度编码。模板间不互做注意力，也没有可学习的模板编号编码。注意力版共1,507个参数，门控版387个参数。两头注意力只在三个尺度间计算：

$$
H'_t=\operatorname{LayerNorm}
\left(H_t+\operatorname{MHA}(Q=H_t,K=H_t,V=H_t)\right),
\qquad
\alpha_{s,t}=\operatorname{softmax}_{s}g(H'_{s,t}).
$$

$$
f_t=\sum_s\alpha_{s,t}z_{s,t},
\qquad
\ell=\operatorname{softplus}(a)\max_tf_t+b.
$$

最终 $\ell$ 是训练用 logit；其 sigmoid 不解释为已校准水印概率。权重和为 1，缺失尺度权重为 0；全部尺度无有效分数则 abstain，并保留在分母。单尺度对照缺失时同样 abstain，不自动借用其他尺度。

模型输入不包括 `template_index`、`score_*_true`、`rank_*`、attack 或正负标签。训练标签仅用于 BCE 损失；doc/slot/attack 仅用于记录连接、分组划分和报告。注意力权重仅描述模型内部加权，不能作为“谓词机制”的因果证明。

标准全局自注意力本来就能覆盖全序列，多尺度的作用是调整分辨率、局部归纳偏置与计算分配。这里注意力项约为 $O(BTS^2d)$，其中 $T=100,S=3$；不主张整个 AMR 检测流程达到 $O(N\log N)$。

## 4. 数据与统计隔离

`fit` 必须显式提供四个互不重叠、共同覆盖两侧全部源文档的分区：

1. `train`：拟合负例归一化参数；正负例训练融合层。每个类别、每篇源文档总权重相同。
2. `validation`：只选择训练 epoch，以按文档加权的 BCE 为准。
3. `calibration`：模型冻结后，仅负例用于最终阈值。
4. `test`：一次性报告保留测试区 TPR/FPR；不得反过来定阈值。

同一源文档的正例、配对负例、全部槽位与七类扰动必须同组。代码拒绝重复键、跨分区文档重叠、分区遗漏和正负两侧并集键不一致。

阈值使用**上尾**：目标假阳 $\alpha$ 对应约 $1-\alpha$ 分位，而非下尾的 $\alpha$ 分位。具体取排序后第 $\lceil(n+1)(1-\alpha)\rceil$ 项，只允许 `score > threshold`，并列不触发检测。样本不足则输出 `insufficient_calibration`，不生成该工作点 TPR/FPR。

这是保守的经验阈值，不对相关槽位承诺 IID/conformal 保证。95% 区间按源文档 bootstrap 1,500 次，条件于已训练模型和已定阈值；不包含重新训练/校准的不确定性。报告保留实测 FPR，不能仅标“TPR@1%”却隐藏测试假阳超标。

示例划分保留旧后15篇为测试区；前15篇再分为8篇训练、3篇验证、4篇校准。它只是工程开发示例，不是正式预注册：这30篇数据此前已被查看，只有4篇独立校准文档，也不能因槽位多就证明1%文档假阳率。独立 human-test FPR 与文档级端点明确为 `null`。

## 5. 复现入口

依赖使用现有 `.venv`：PyTorch 2.4.1、NumPy；CPU 即可运行融合部分。

仅检查缓存，不训练、不计算检测结果：

```bash
.venv/bin/python scripts/run_multiscale_fusion.py \
  --mode audit \
  --output experiments/swan_multiscale_attention_development1/cache_audit2
```

单次训练与开发集评估入口：

```bash
.venv/bin/python scripts/run_multiscale_fusion.py \
  --mode fit --fusion attention \
  --split experiments/swan_multiscale_attention_development1/DEVELOPMENT_SPLIT.example.json \
  --output experiments/swan_multiscale_attention_development1/attention_dev1
```

使用同一 split 分别将 `--fusion` 改成 `gate`、`mean`、`raw_s6`、`s6`、`s12`、`ssub`，每次指定新输出目录。默认30 epochs、seed 20261023、batch 128；输出目录已存在即拒绝覆盖。固定种子不构成跨硬件/跨 PyTorch 版本的逐位复现保证。

训练输出包括 `CACHE_AUDIT.json`、`MODEL.pt`、`RESULT.json`。记录输入 SHA256、分区 SHA256、模型 SHA256、配置、训练历史和校准/测试样本量。缓存没有独立冻结的历史 bank-order 元数据，当前只继承其模板列顺序，不能把输入哈希误称为已验证历史模板映射。

工程测试：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover \
  -s tests -p test_multiscale_fusion.py -v
```

## 6. 当前核验

真实缓存审计见 [CACHE_AUDIT.json](cache_audit1/CACHE_AUDIT.json)：正负例各3,297条、各30篇；S6负例20条缺失被保留，正负并集键完全一致。解析器与S2Match新增调用均为0。

10项工程测试已通过，覆盖反向梯度、缺失视图、空证据 abstain、批次重放、模板列置换、真模板字段隔离、文档泄漏拒绝、阈值并列与小样本、checkpoint 保存/读取、端到端训练入口和拒绝覆盖。真实缓存上的示例划分也已通过8/3/4/15篇文档的隔离校验。测试用的人工张量仅验证代码，不作为性能证据。

交付源码、协议接入说明、示例划分及缓存审计的校验值见 [SHA256SUMS.json](SHA256SUMS.json)。

真实语料开发验证已完成：注意力与门控各5个种子、5个确定性基线，共15组；配置在本轮测试计分前固定，未按测试结果选种子或调整阈值。所有checkpoint已重放核对，独立复算了15个AUROC、30个阈值和60个TPR/FPR，见[ANALYSIS_CHECKS.json](validation1/ANALYSIS_CHECKS.json)。

在1%校准目标下，原始S6、等权平均、门控、注意力的测试TPR分别为19.61%、46.25%、60.96%、61.67%，实际FPR分别为1.21%、0.54%、0.57%、0.51%。学习方法取全部5个种子的均值，未构成模型集成。注意力相对门控仅提高0.71个百分点，源文档配对95%区间为[−0.59, 2.12]，且仅3/5种子胜出。注意力的split条件FPR为2.29%，不能将总体0.51%解读为所有条件均满足1%。

本轮固定工程增益规则的结果是 `gain_not_established`。现有结果支持将学习权重保留为开发候选，尚不能证明交叉注意力本身是必要改进。没有独立human-test FPR或盲文档检测结果。基于缓存的注意力训练加评估每种子约10秒、峰值内存约358 MiB，CPU足够；该计时不含上游AMR解析和S2Match成本。

完整配置、逐条件结果、配对区间、种子结果、执行日志和复现命令见[validation1/REPORT.md](validation1/REPORT.md)。本轮使用的核心模型源码与单次训练入口保持不变，历史协议与论文数字未被更新。
