# AliMark 合同级 pilot（E5 预检，2026-10-29）

本实验是 [句级水印六项对照](../../../句级水印_六项文献对照与实验选择_20261029.md) §4 E5 的**合同级预检**。没有生成带水印文本，没有冻结阈值/零分布，**不产生 FPR/TPR**。

## 目的

1. 用官方 AliMark 的块比特、重分句搜索（RS）与 ABSA 对齐评分跑通检测；
2. 比较 clean、换序、合并、拆分四种输入下的候选数与最高分；
3. 为后续 no-RS / full-RS 对照确认接口。

## 设置

- 代码：`imethanlee/AliMark`，本地浅克隆；使用 `ReStructurer`、`AdaptiveBitSequenceAlignment`、`Utils`。
- 运行：远程 RTX 3090；Python 3.12；`torch 2.9.1+cu130`。
- 编码器：`sentence-transformers/all-MiniLM-L6-v2`（384 维）。**不是官方 768 维 mpnet**；因此用 `Utils._gen_secret_vectors` 生成 384 维密钥向量，块密钥序列 `secret_bit_sequence_4.pkl` 保持官方文件。
- 参数：`block_size=4`，`BER` 使用官方 `ber_map_4.json`，`lower_ratio=0.5`，`upper_ratio=1.5`，`criterion=block_edit_distance`。
- 文本：与 E4/E1/E2/E3 相同的 10 篇 SWAN 短文本。
- 评分：`global_max_score`，越高越好；不是 z，也不是阈值判定。

## 结果

| 条件 | 文本数 | 平均句数 | 平均候选数 | 平均最高分 |
|---|---:|---:|---:|---:|
| clean | 10 | 4.50 | 9.00 | 0.6612 |
| reorder | 10 | 4.50 | 9.00 | 0.7393 |
| merge | 9 | 3.89 | 7.78 | 0.7150 |
| split | 10 | 5.40 | 10.80 | 0.7799 |

- clean→reorder：7/10 个样本分数改变，3 个恰好不变。
- 合并减少候选数（9.00→7.78）；拆分增加候选数（9.00→10.80）。
- 三种输入的最高分都上升，但这是**搜索空间变化**，不是检测成功。

## 解释边界

- 文本没有用 AliMark 生成器写入；分数只反映“当前密钥下块比特与搜索候选的匹配程度”。
- AliMark 检测内部本来就会搜索 merge/split；因此输入被合并或拆分后，搜索仍可能找回部分对齐。这正是 E5 要区分的“内部恢复”与“外部划分”效应。
- 384 维密钥向量与官方 768 维不同；分数不能跨维度比较。
- 没有零分布/阈值，0.66–0.78 不是 TPR。
- 每篇只有 4–6 句，候选数 8–11，搜索规模远小于论文设置。

## 结论

AliMark 的块比特 + RS + ABSA 路径可跑通；换序改变分数，合并/拆分会改变候选覆盖。正式 E5 仍需：官方 mpnet、带水印正例、no-RS 与 full-RS 分开校准、连续多次拆合、以及 human null。

## 产物

- `run_alimark_pilot.py`：SHA256 `1e97535212b832d5cb3e699746f5bfafd31efdf7f96bdacb52a7ad3088d6daba`
- `texts.json`：SHA256 `ff752862bf09013014f550b6b6fd347fb996d7c93a6f3da5663a343c34c2a0cf`
- `pilot/result.json`：SHA256 `81854fec9e3bf54798ae9aa87374445cfe4235fa8f35be147d9da32f4a87053b`
