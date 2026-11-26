# PMark 第二层 smoke：Qwen2.5-3B + 官方 mpnet（2026-10-29）

本实验是 E2 的第二层：**真实带水印生成 + 官方编码器 + 官方 online 多比特检测**。仍是 10 篇 smoke，不是 100 篇正式筛查；**没有 human null 校准**，因此不是正式 FPR/TPR。

## 设置

- 生成模型：`Qwen/Qwen2.5-3B-Instruct`（本地快照 `models/qwen2.5-3b-instruct`）。
- 编码器：`sentence-transformers/all-mpnet-base-v2`（PMark `scripts/gen.sh` 指定的官方 embedder，768 维）。
- 水印：`msig=4`（与第一层 pilot 相同），`secret_mbit.json` 官方密钥切成 4 比特一组；`pivot=rand`（seed 42）；候选 8（论文 64/100）。
- 生成：10 个 SWAN prompt，`prompt=首句`；`max_new_sentences=6`，`temperature=0.9`、`top_p=0.9`、`repetition_penalty=1.05`，`median_method=torch`（online 逐通道中位数）。
- 检测：官方 `utils.detect.detect_paragraph`，`msig=4`、`num_samples=8`、`soft_k=150`、`soft_delta=0.001`、`median_method=torch`；即 PMark online 软计数 + 理论 null（p₀=0.5）z 检验。
- 干预：clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 设备：RTX 3090；Python 3.12；`torch 2.9.1+cu130`。

## 与官方代码的差异

1. `pmark.py` 与 `utils/*` 在模块层 `import vllm`；本环境 torch 2.9 无法装 vLLM，启动器注入**仅用于 import、从不调用**的 `vllm` stub，然后 `runpy` 执行未修改的官方 `pmark.py`（`--backend hf`）。
2. 官方 HF 分支 `generate_next_sentences_hf` 有两个问题：(a) 逐条串行采样且每步解码全序列，比 vLLM 慢约 30 倍；(b) 返回**原始续写**而不是清洗后的第一条新句（vLLM 分支返回后者）。本实验把该函数替换为 `fast_gen.generate_next_sentences_hf`：一次批量采样 8 条、逐行“超过一条新句即停”的停止准则、返回清洗后的第一条新句，**与 vLLM 分支语义一致**。采样温度/top_p/重复惩罚未变。
3. 其余（中位数、软计数、z 检验、密钥调度）全部调用官方实现。

## 生成结果

- 10 篇全部生成，每篇 7 句（1 个 prompt 句 + 6 个生成句），共 70 句。
- 生成质量偏“问答/推理体”：Qwen2.5-3B-Instruct 续写 SWAN 式维基句时常输出 `Is the above claim true? Options: yes/no`、`Chain of reasoning:` 等模板段落。

## 检测结果（z，理论 null 非经验校准）

| 条件 | 文本数 | 平均 n | 平均 z | z≥2.33 篇数 |
|---|---:|---:|---:|---:|
| clean | 10 | 7.0 | 2.620 | 7/10 |
| reorder | 10 | 7.0 | 0.365 | 0/10 |
| merge | 10 | 6.0 | 1.483 | 0/10 |
| split | 10 | 8.0 | 2.575 | 5/10 |

逐篇 clean z：`1.81, 3.05, 2.85, 1.98, 2.81, 1.69, 2.56, 3.08, 3.06, 3.31`
逐篇 reorder z：`0.11, −0.42, −1.29, 0.65, 1.41, 0.39, 0.04, 0.60, 1.71, 0.46`
逐篇 merge z：`1.78, 1.64, 0.22, 1.19, 0.92, 1.31, 2.23, 2.32, 1.90, 1.33`
逐篇 split z：`2.08, 2.24, 4.54, 3.50, 2.61, 1.79, 2.60, 1.54, 2.74, 2.12`

- clean→reorder：**10/10 篇 z 改变**，平均 z 2.620→0.365，7 篇从 ≥2.33 掉到 <2.33。
- 合并首对句：**7/10 掉阈**，平均 z 1.483，0/10 仍在 2.33 之上。
- 拆分最长句：3/10 掉阈，平均 z 2.575。

## 关键解释

- PMark online 的 z 是**理论** null（p₀=0.5）下的检验量，不是 human null 校准值；`7/10` 不是 TPR，`2.33` 只是名义 1% 阈值。
- 换序对 PMark 是致命的：online 检测在**当前前缀**上重新采样候选并估计中位数，换序后“前缀—后继”语义被打断，软计数大面积失效（平均 z 掉 86%）。
- 合并比拆分更伤：合并后 n 从 7 降到 6，且被合并的两个句子跨了密钥比特位置，逐通道中位数与软计数同时错位（7/10 掉阈）；拆分只多切一刀，损失小得多（3/10）。
- 这一方向与第一层 offline pilot（换序 9/9 改变 z）一致，但幅度更大，因为 online 检测依赖前缀重采样。

## 解释边界

- 8 候选 vs 论文 64/100；每篇 7 句 vs 正常长度；无 human null，`z≥2.33` 仅是名义阈值。
- 生成质量差（模板化推理段落）会同时抬高/压低所有条件，不能外推到正常写作分布。
- 检测阶段每个句子最多重采样 3 轮 × 8 条；论文配置更多，理论上中位数估计更稳，掉阈比例可能不同。
- 官方 `detect_paragraph` 用 `secret_sbit[i % len]` 索引密钥，本实验沿用未改；这是原实现的索引约定。

## 产物

- `run_pmark_gen.py`：SHA256 `7470286aba90eb462ae0e5de624d31d4efe56d84e6c784cd93d177e51a459f61`
- `detect_conditions.py`：SHA256 `509211630f0a86e68fe5836317d7cd61e3b4628a4534d9bee91a9b2ebdd480c8`
- `fast_gen.py`：SHA256 `53f42a9f493769e3edb853251af3d0c53614193eb287d8f225d090b17bb67bd6`
- `detect/result.json`：SHA256 `a87147f59c99b198f75a4ddc5941e005962f3d9d32da1fbd0ffe2514b826c824`
- 远程生成数据：`/root/swan_pilot/pilot_generation/l2/pmark/gen/*.json`（含生成文本，不进入公开制品）
- 环境：远程 RTX 3090，`/usr/local/miniconda3/envs/py312`；未改动作者仓库源码（vLLM/matplotlib 通过 stub 或安装解决）。
