# SAMark 第二层 smoke：Qwen2.5-3B + 官方 mpnet（2026-10-29）

本实验是 E3 的第二层：**真实带水印生成 + 官方编码器 + 官方盲推断检测**。仍是 10 篇 smoke，不是 100 篇正式筛查；**没有 human null 校准**，因此不是正式 FPR/TPR。

## 设置

- 生成模型：`Qwen/Qwen2.5-3B-Instruct`（本地快照 `models/qwen2.5-3b-instruct`）。
- 编码器：`sentence-transformers/all-mpnet-base-v2`（SAMark README 指定的官方 embedder，768 维）。
- 水印：`msig=8`（与第一层 pilot 相同），`flag_scope=document`（论文的 per-query 目标模式），`pivot_seed=42`；候选 8（论文 64）。
- 生成：10 个 SWAN prompt，`prompt=首句`；`max_new_tokens=128`、`temperature=0.7`、`top_p=0.95`、`repetition_penalty=1.0`；每篇目标 6 句、上限 10 次迭代，续写累计 token 超 96 且已达 6 句后停止。
- 检测：官方 `samark_detect.detect_sentence_level`，`msig=8`，`transform=tanh`，`k=30`（官方默认），方向由同文响应盲推断。
- 干预：clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 设备：RTX 3090；Python 3.12；`torch 2.9.1+cu130`。

## 与官方代码的差异

- 仅替换采样后端：`samark_gen.generate_candidates_vllm` 的 vLLM 调用换成 HF `model.generate(num_return_sequences=8)`；候选清洗（`extract_first_new_sentence` + `clean_sentence`）与去重逻辑保持官方实现。
- 选择器、多样性过滤、novelty、`epsilon=80`、`tanh(30·x)`、方向/标志构造全部调用官方函数，未改写。

## 生成结果

- 10 篇全部生成；每篇句数 `8, 7, 8, 7, 7, 7, 7, 7, 11, 7`（含 prompt 首句），平均 7.6。
- 每句 8 个候选，`channels_satisfied` 通常 4–8（8 通道里最多 8 个符号命中）。
- 生成质量偏“问答体/复读”：Qwen2.5-3B-Instruct 以纯 completion 续写 SWAN 式维基句时，出现 `Q: ... A: ...`、`Therefore, the answer is ...` 之类的模板化续写，句子高度相似。这是 smoke 的已知局限，不是 SAMark 生成器的缺陷。

## 检测结果（z，非校准）

| 条件 | 文本数 | 平均 n | 平均 z | 平均 mean_score | z≥2.33 篇数 |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 7.6 | 6.975 | 0.437 | 10/10 |
| reorder | 10 | 7.6 | 6.975 | 0.437 | 10/10 |
| merge | 10 | 6.6 | 6.718 | 0.451 | 10/10 |
| split | 10 | 8.6 | 6.871 | 0.419 | 10/10 |

逐篇 clean z：`9.61, 4.05, 5.91, 5.04, 7.35, 8.42, 5.91, 8.97, 8.70, 5.77`
逐篇 reorder z 与 clean 逐篇差的最大值：`9.86e-7`（浮点重算误差，统计上完全不变）。

- 固定单元换序：**10/10 至浮点精度不变**（与第一层 pilot 的 9/10 精确相等一致）。
- 合并首对句：n 从 7.6 降到 6.6，z 从 6.975 降到 6.718。
- 拆分最长句：n 升到 8.6，z 6.871。

## 关键解释

- SAMark 的方向 `r_j = sign(Σ_i C_ij)` 由同一文本的响应推断，方向与响应天然同号；因此即使未加水印的文本 z 也会偏高。**6.975 不是 TPR，"10/10" 不是检测率。**
- 换序不变是 SAMark 的结构性质（聚合量对单元顺序不敏感），不是鲁棒性证据；合并/拆分才改变句向量与 `n`。
- 合并/拆分后 z 变化很小（≈ ±0.25），但 `n` 确实变化；若按固定 `n` 归一化或做跨段迁移，差异会放大。

## 解释边界

- 8 候选 vs 论文 64；6–11 句 vs 正常长度；无 null 校准、无阈值。
- 生成文本质量差，句间高度重复，会同时抬高 clean z 与所有条件的稳定性，不能外推到正常写作分布。
- `flag_scope=document` 与发布代码默认（整轮固定 flags）不同；检测是盲推断，理论上不受影响，但没有做两种 scope 的对照。

## 产物

- `gen_and_detect.py`：SHA256（远程 `l2/samark/gen_and_detect.py`）`1ddb7472b2218cf159fd2a2f4fea07e66009d5844a5b1b78bccd1d0550d267f5`（transform=tanh 版本）
- `result.json`：SHA256 `f3d9a948e20d5a576df896a374912ebb26455b11cb0bca41de7988258c827500`（tanh 重跑后覆盖写）
- 远程生成数据：`/root/swan_pilot/pilot_generation/l2/samark/*.json`（含生成文本，不进入公开制品）
- 环境：远程 RTX 3090，`/usr/local/miniconda3/envs/py312`；未改动作者仓库源码。
