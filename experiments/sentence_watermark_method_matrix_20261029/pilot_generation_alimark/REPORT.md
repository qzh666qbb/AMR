# AliMark 第二层 smoke：Qwen2.5-3B + 官方 mpnet（2026-10-29）

本实验是 E5 的第二层：**真实带水印生成 + 官方编码器 + 官方 RS/ABSA 检测**。仍是 10 篇 smoke，不是 100 篇正式筛查；**没有零分布/阈值校准**，因此分数不是 FPR/TPR。

## 设置

- 生成模型：`Qwen/Qwen2.5-3B-Instruct`（本地快照 `models/qwen2.5-3b-instruct`）。
- 编码器：`sentence-transformers/all-mpnet-base-v2`（AliMark 默认 `all-mpnet-base-v2`，768 维），使用官方 `secret_vectors_4_768.pkl` 与 `secret_bit_sequence_4.pkl`。
- 水印：`block_size=4`，seed=42 的官方密钥文件；候选 8（论文 64）。
- 生成：10 个 SWAN prompt，`prompt=首句`；`max_new_tokens=128`、`temperature=0.7`、`top_p=0.95`、`repetition_penalty=1.15`（AliMark 类常量）；每篇 6 句。
- 检测：官方 `AliMark.detect_watermark`，`rs_enable_merge=True`、`rs_enable_split=True`、`rs_dropout=0.0`、`rs_multistep=False`；ABSA `lower_ratio=0.5`、`upper_ratio=1.5`、`criterion=block_edit_distance`。
- 干预：clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 设备：RTX 3090；Python 3.12；`torch 2.9.1+cu130`。

## 与官方代码的差异

- 仅替换采样后端：`AliMark._model_generate_vllm` 改为 HF `model.generate(num_return_sequences=n)`，采样参数沿用类常量。块比特提取、最佳比特匹配选择（含并列随机）、RS 搜索、ABSA 评分全部是官方实现。
- `watermark/alimark.py` 在模块层 `import vllm`；由于本环境 torch 2.9 无法安装 vLLM，脚本注入了一个**仅用于满足 import、从不调用**的 `vllm` stub（`load_llm=False`）。

## 生成结果

- 10 篇全部生成，每篇 7 句（1 个 prompt 句 + 6 个生成句）。
- 生成质量偏“清单体/教程体”：Qwen2.5-3B-Instruct 续写 SWAN 式维基句时常输出 `Here are the essential elements ... 1. ... 2. ...`，句子被 nltk 切成碎片化小句。

## 检测结果（ABSA 分数，非校准）

| 条件 | 文本数 | 平均句数 | 平均搜索候选数 | 平均最高分 | 分数区间 |
|---|---:|---:|---:|---:|---|
| clean | 10 | 7.0 | 13.7 | 1.359 | 0.660–1.873 |
| reorder | 10 | 7.0 | 13.7 | 0.770 | 0.009–1.606 |
| merge | 10 | 6.0 | 11.7 | 1.506 | 0.966–1.873 |
| split | 10 | 8.0 | 15.7 | 1.065 | 0.514–1.217 |

逐篇 clean 分：`1.34, 1.87, 1.34, 1.61, 1.61, 1.07, 1.87, 0.88, 0.66, 1.34`
逐篇 reorder 分：`0.54, 0.01, 1.32, 1.61, 0.54, 1.34, 0.27, 0.88, 0.44, 0.75`
逐篇 merge 分：`1.45, 1.87, 1.61, 1.61, 1.61, 1.52, 1.61, 1.22, 0.97, 1.61`
逐篇 split 分：`1.01, 1.21, 1.21, 1.21, 1.10, 1.01, 1.22, 0.97, 0.51, 1.21`

- clean→reorder：**8/10 分数改变**，平均分从 1.359 降到 0.770（块序列被打乱，ABS 对齐成本上升）。
- 合并首对句：候选数 13.7→11.7，平均分**升到 1.506**（高于 clean）。
- 拆分最长句：候选数 13.7→15.7，平均分降到 1.065。

## 关键解释

- AliMark 的分数是“在 RS 搜索出的所有重分句版本里，块比特序列与密钥序列的最优对齐分”，**取 max**。因此外部合并/拆分不必然降低分数：只要内部搜索还能重建出接近原划分的候选，分数甚至上升。这与第一层 pilot（merge 0.715 > clean 0.661）方向一致。
- 换序是 AliMark 的**真实弱点**：句子顺序与密钥块序列的顺序绑定，换序后 ABS 只允许有限插入/删除，平均分掉 43%。
- 但 1.34 → 0.77 是否跨过检测阈值未知：AliMark 的判定阈值依赖 BER 图与 key 校准，本实验**没有做零分布**，不能读成 TPR/FPR。

## 解释边界

- 8 候选 vs 论文 64；每篇 7 句 vs 正常长度；无阈值校准。
- 生成文本碎片化（清单体）会让 nltk 切句与 AliMark 的 RS 搜索同时失真，clean 分本身就不稳定（逐篇 0.66–1.87）。
- HF 后端与 vLLM 后端的采样实现不同（batch vs 逐条），分布相同但随机流不同；不能与论文数值直接对齐。

## 产物

- `gen_and_detect.py`：SHA256（远程 `l2/alimark/gen_and_detect.py`）`49ffe70d0262841ede21a8267bf5e8fa6b9637d4d8210755b82c0551924feb7b`
- `result.json`：见远程 `l2/alimark/result.json`
- 远程生成数据：`/root/swan_pilot/pilot_generation/l2/alimark/*.json`（含生成文本，不进入公开制品）
- 环境：远程 RTX 3090，`/usr/local/miniconda3/envs/py312`；未改动作者仓库源码。
