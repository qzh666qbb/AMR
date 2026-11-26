# SwordStamp 第二层 v2：C4 正常长度 + chat 续写 + 64 候选（2026-10-29）

本文件把 SwordStamp 接入四方法 v2 的同一套配置，v1 报告保留在 [REPORT.md](REPORT.md)，两套结果不可混用。

## 修了什么

1. **问答体修复**：`HFSampler` 的 token 引擎被替换为 chat 模板版本（`ChatHFSampler`），system 要求“纯文本续写，只输出续写，禁止提问/回答/列表/标题”。官方的 best-of-n LSH 选择、分段、检测代码未改动。
2. **正常长度语料**：源文档改为 `c4-val-500` 的 C4 验证段落。
3. **论文配置**：每单元 64 候选（v1 为 8），续写预算 205 token（v1 为 96），`chunk_tokens=60`。

## 设置

- 生成：Qwen2.5-3B-Instruct；chat template；`lsh_fixed`，`sp_dim=3`、`λ=0.25`、`margin=0`、密钥 `The magic words are squeamish ossifrage.`、`hash_key=15485863`。
- 编码器：`bge-base-en-v1.5`（SwordStamp 官方 provider encoder）。
- 选择：官方 `best-of-n`（按 green 区域与深度排序）；检测：官方 `count_lsh_watermark_hits` / `compute_zscore`。
- 干预：clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 环境：RTX 3090，Python 3.12，`torch 2.9.1+cu130`；未改作者仓库源码（子类化采样后端）。

## 结果

- 10 篇生成完成；每篇 5–10 个单元（平均 7.1），其中 9/10 篇的单元全部为 green。
- 1 篇（doc 8）退化：模型复读了 prompt 句，只产出 1 个单元（2 句重复文本）。

| 条件 | 文本数 | 平均 n | 平均命中 G | 平均 z | z≥2.33 篇数 |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 7.1 | 6.6 | 4.109 | 10/10 |
| reorder | 10 | 7.1 | 6.6 | 4.109 | 10/10 |
| merge | 10 | 6.1 | 5.7 | 3.820 | 9/10 |
| split | 10 | 8.1 | 7.3 | 4.242 | 10/10 |

逐篇 clean z：`4.90, 4.75, 4.75, 2.84, 4.24, 4.08, 4.58, 3.30, 2.45, 5.20`
逐篇 merge z：`4.58, 4.43, 4.43, 3.46, 3.87, 3.71, 4.24, 2.84, 1.73, 4.90`
逐篇 split z：`5.20, 4.35, 4.35, 3.30, 4.58, 4.43, 4.90, 2.84, 3.00, 5.48`

- clean→reorder：**0/10 改变**，逐篇 n / G / z 完全相同（fixed-key 的结构不变性）。
- 合并首对句：1/10 从 ≥2.33 掉到 <2.33，平均 z 4.109→3.820。
- 拆分最长句：0/10 掉阈，平均 z 4.109→4.242（略升）。

## 解释与边界

- `2.33` 是名义 1% 阈值，无 human null，`10/10` 不是 TPR。
- v2 的 clean z（4.109）高于 v1（2.869）：候选数 8→64、长度 96→205 token，候选池更深，选中 green 的比例从 85% 升到接近 100%。
- 换序严格不变是 fixed-key 设计的定义性质，不是经验发现；真正有信息量的是合并（−7%）与拆分（+3%）。
- doc 8 退化说明该配置下 Qwen 仍可能复读 prompt；它是 10 篇里的 1 篇，报告保留在分母里。
- 与四方法 v2 的长度差异：SwordStamp/SemStamp 用 205 token 预算（约 6–10 句），SAMark/PMark/AliMark 用 12 句（约 12–13 句）；比较时需记住这一点。

## 产物

- 远程 `l2v2/swordstamp/gen_and_detect.py`：SHA256 `a5981ccd64a8c180b36f7144c578eab2bb3b91a8a7e04d42a5d1c4c2277aa193`
- 远程 `l2v2/swordstamp/result.json`：SHA256 `83bd16987e6eef5af57f6b00fddffdf7f245c0297fbcc3ae9d58e9fed4114623`
- 生成文本留在远程 `l2v2/swordstamp/*.json`，不进入公开制品。
