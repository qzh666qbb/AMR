# SemStamp 第二层 smoke：Qwen2.5-3B + 官方 c4-sbert（2026-10-29）

本实验是 E1 的第二层：**真实带水印生成 + 官方编码器 + 官方 LSH 检测**。仍是 10 篇 smoke，不是 100 篇正式筛查；**没有 human null 校准**，因此不是正式 FPR/TPR。

## 设置

- 生成模型：`Qwen/Qwen2.5-3B-Instruct`（本地快照 `models/qwen2.5-3b-instruct`）。
- 编码器：`AbeHou/SemStamp-c4-sbert`（论文官方 encoder，768 维）。
- 水印：SemStamp LSH，`sp_dim=3`，`λ=0.25`，`MAX_TRIALS=100`，`margin=0.002`（与第一层 pilot 同参数）。
- 生成：10 个 SWAN prompt；`extract_prompt_from_text(len_prompt=48)` 取首句作 prompt；`max_new_tokens=96`、`temperature=0.7`、`repetition_penalty=1.05`（论文为 205 token，smoke 降配）。
- 检测：同密钥、同 LSH 配置；clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 设备：RTX 3090；Python 3.12；`torch 2.9.1+cu130`。

## 与官方代码的差异（唯一一处）

`sampling_lsh_utils.lsh_reject_completion` 里有 `if "opt" in model.config._name_or_path` 的模型分支，非 OPT 会直接 `NotImplementedError`。本实验把这一分支替换为无条件调用官方 `gen_sent`，**接受的哈希判定、掩码、种子链、`MAX_TRIALS`、`margin` 均未改动**。检测侧完全调用官方 `detect_lsh` 的等价逻辑（含 `get_mask_from_seed` 与转移计数）。

## 生成结果

- 10 篇生成完成，共 58 句（10 个 prompt 句 + 48 个生成句）。
- 48 个生成句全部通过接受准则；总采样 346 次，接受率 **13.87%**（理论期望 ≈ λ=0.25，实测偏低来自 `margin=0.002` 的距离过滤与被拒样本的重复采样）。
- 没有触发 `MAX_TRIALS` 上限（maxed_out = 0）。
- 每篇 4–8 句（4, 8, 4, 6, 5, 6, 7, 7, 5, 6）。

## 检测结果（z，非校准）

| 条件 | 文本数 | 平均 n | 平均命中 G | 平均 z | z≥2.33 篇数 |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 5.8 | 4.8 | 3.762 | 10/10 |
| reorder | 10 | 5.8 | 1.8 | 0.644 | 0/10 |
| merge | 10 | 4.8 | 3.4 | 2.882 | 8/10 |
| split | 10 | 6.8 | 4.1 | 2.482 | 6/10 |

逐篇 clean z：`3.00, 4.58, 3.00, 3.87, 3.46, 3.87, 4.24, 4.24, 3.46, 3.87`
逐篇 reorder z：`0.33, 1.96, 0.33, 1.81, 1.15, −1.29, −0.47, −0.47, 2.31, 0.77`

- clean→reorder：**10/10 篇 z 改变**，平均 z 从 3.762 掉到 0.644，命中从 4.8 掉到 1.8，且 0/10 仍在 2.33 之上。
- 合并首对句：2/10 从 clean 的 z≥2.33 掉到 <2.33。
- 拆分最长句：4/10 从 clean 的 z≥2.33 掉到 <2.33。

## 解释边界

- `2.33` 是名义 1% 单侧 z 阈值，不是 human null 校准得到的经验阈值；`10/10` 不是正式 TPR。
- reorder 造成系统性崩塌，机制上符合 SemStamp 的 **context-keyed** 设计：前一句的哈希决定下一句的有效区，换序会破坏种子链；这不是“检测器失效”，而是“检测器把句序当成密钥的一部分”。
- 合并/拆分只改一侧句界，掉阈比例（2/10、4/10）明显小于换序，说明**句序**比**句界**更关键；但这只是 10 篇短文本的相对量级。
- 生成侧接受率 13.87% 低于 λ 的理论值，且 `max_new_tokens=96` 远低于论文的 205 token；不能代表 64/100 候选与正常长度下的论文配置。
- Qwen2.5-3B-Instruct 以纯 completion 方式续写，生成质量偏“维基/问答体”；这与 SwordStamp 第二层使用同一生成设置，问题同源。

## 产物

- `gen_and_detect.py`：SHA256 `13f540cd3fcd38dbd3edef5d918f1e3718e48ee26e049120b379e79daa7a7c75`
- `result.json`（远程 `l2/semstamp/result.json`）：SHA256 `d2b54be018365b36b839970c8bf884409a50b8d4a7befaf2a18d8cfd10d2decf`
- 远程生成数据：`/root/swan_pilot/pilot_generation/l2/semstamp/*.json`（含生成文本，不进入公开制品）
- 环境：远程 RTX 3090，`/usr/local/miniconda3/envs/py312`；未改动作者仓库源码。
