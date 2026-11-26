# PMark offline/prior 合同级 pilot（E2 预检，2026-10-29）

本实验是 [句级水印六项对照](../../../句级水印_六项文献对照与实验选择_20261029.md) §4 E2 的**离线合同预检**。只跑 PMark 的 `prior` 中位数路径（零中位数近似），**没有 online 前缀采样**，没有生成带水印文本，没有阈值校准，**不产生 FPR/TPR**。

## 目的

1. 用 PMark 的 `secret_mbit` 多通道与 `prior` 中位数路径跑通软计数聚合；
2. 观察换序、合并、拆分后测试数 `n` 与 z 的变化；
3. 记录 online 与 offline 不能混报的原因。

## 设置

- 代码：`D-Diaa/PMark`，分支 `codex/fair-evaluation`，浅克隆；运行在 PMark 根目录上。
- 运行：远程 RTX 3090；Python 3.12；`torch 2.9.1+cu130`。
- 编码器：`sentence-transformers/all-MiniLM-L6-v2`（非论文 provider encoder）。
- 模式：`median_method="prior"`（中位数固定 0），`msig=4`，`K=150`，`delta=0.001`，`p0=0.5`。
- 文本：与 E4/E1/E3 相同的 10 篇 SWAN 短文本。
- 统计：`n_tests = (句子数-1) × msig`；z 按二项零假设 `p0=0.5` 计算。

## 结果

| 条件 | 文本数 | 有效 z | 平均句数 | 平均 n_tests | 平均 z |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 9 | 4.50 | 14.0 | 0.265 |
| reorder | 10 | 9 | 4.50 | 14.0 | 0.684 |
| merge | 10 | 9 | 3.50 | 10.4 | 0.282 |
| split | 10 | 10 | 5.40 | 17.6 | 0.615 |

- clean→reorder：9/9 个有效配对的 z 全部改变；1 篇 `n=1` 跳过。
- 合并首对句：`n_tests` 从 14.0 降到 10.4；拆分最长句升到 17.6。

## 解释边界

- 这是 **offline/prior 近似**，不是 online 检测器；online 的零中位数来自前缀重采样，必须单独冻结与报告。
- 文本没有加水印，z 在 null 附近；不能把 0.684 读成 TPR。
- 换序改变的是 `secret_mbit` 与句子位置的对应关系，因此 z 变化；这与 SemStamp 的“前句播种”机制不同，但同样说明顺序进入统计量。
- `n=1` 的文本无法构成 `n_tests>=2`，按未定义处理，不记 0。
- MiniLM 非官方编码器；短文本分层。

## 结论

PMark 的 offline/prior 软计数可以跑通；换序改变 z，合并/拆分改变 `n_tests`。但 online 版本的前缀采样与中位数、以及真正的正例/null，仍未运行；因此 E2 只能算合同级预检，不能回答 online/offline 的检测差异。

## 产物

- `run_pmark_pilot.py`：SHA256 `58506fe6d4adeddde33af95cfb380dc6bff8778fbfcd6cba62f0d8cf6cd05329`
- `texts.json`：SHA256 `ff752862bf09013014f550b6b6fd347fb996d7c93a6f3da5663a343c34c2a0cf`
- `secret_mbit.json`：SHA256 `05e81408c400a31cbf73642796b348673342d3335712c2fc95e7c9bde329e399`
- `pilot/result.json`：SHA256 `8f2a67d97c96f9039158e40dbe5bb770752dfe67ff8d2f71b339a353d2759b86`
