# 正式 100 篇 + human null 校准：冻结协议（2026-10-29）

本文件在开跑前冻结输入、生成、截断、检测与统计口径。任何偏离都要单独记录，不得事后补样或按分数筛样。

## 目的

把 v2 的 10 篇机制层 smoke 升级成可报 FPR/TPR 的正式口径：每方法 100 篇带水印正例 + 100 篇 human null，用 null 的经验分位数定阈值。

## 冻结输入

- 正例：`/root/swan_pilot/SAMark/data/c4-val-500` 的 **index 0–99**（C4 验证段落，取首句作 prompt）。
- 空例（human null）：同数据集 **index 100–199**（真人文本，同样截断，不经过任何生成器）。
- 正例与空例不重叠；不改 index、不替换、不丢弃。
- 输入文件与 index 清单在开跑时记录 SHA256。

## 生成配置（与 v2 一致）

- 模型：`Qwen/Qwen2.5-3B-Instruct`，chat template + “纯文本续写”system prompt。
- 候选数 64；SAMark / PMark / AliMark 目标 12 句；SwordStamp / SemStamp 205 token 预算。
- 官方编码器：SwordStamp `bge-base-en-v1.5`；SemStamp `AbeHou/SemStamp-c4-sbert`；SAMark / PMark / AliMark `all-mpnet-base-v2`。
- 唯一变更（开跑前冻结）：SemStamp 每步批量 64、`MAX_TRIALS=200`（v2 为 16 / 100）。理由：v2 的回退句占 31/78，会稀释正例信号；提高采样预算以减少回退，回退率仍逐篇记录并在结果中报告。

## 文档标准化

- 正例与空例都截断到**前 10 个 sentence-level 单元**（不足 10 则保留全部）。
- 截断只作用于检测输入，不改变已生成文本的存档。
- SemStamp / SwordStamp 的首单元是未加水印的 prompt 句，正例与空例同样保留，口径一致。

## 检测与阈值

- 各方法用自己的官方检测器：SwordStamp LSH fixed z；SemStamp context-keyed LSH z；SAMark 盲方向 z；PMark online 软计数 z；AliMark RS+ABSA 原始分。
- 阈值：null 分数的 95% 分位数（`numpy.quantile(..., method="higher")`），严格大于为阳性。主口径 **5% FPR**。
- 1% 阈值同时报告，但 n=100 时只有 1 个样本支撑，标注为“指示性”。
- 同时报告 AUROC（100 正例 vs 100 空例）。
- 不调参、不选条件、不按分数剔除任何文档；退化文档（复读、回退、单元数 <3）保留并单独计数。

## 统计口径

- 每个方法输出：n_pos、n_null、平均 n、阈值（5%/1%）、经验 FPR、TPR（5%/1%）、AUROC、退化计数、回退计数。
- 所有数字标注“经验分位数阈值”，不写成理论 z 阈值。

## 恢复与产物

- 每篇生成结果落盘为 `{index}.json`，存在即跳过（原子恢复）。
- 结果写 `result.json`，附脚本与输入 SHA256。
- 生成文本留在远程，不进入公开制品。

## 不做

- 不把 5% 阈值写成论文的 z=2.33。
- 不在同一批数据上调阈值再报 TPR（阈值只用 null，TPR 只用正例）。
- 不在本阶段做 attacked-null、固定有效 n 迁移、复述与认证；这些留到下一阶段。

## 附：SemStamp 8-bit LSH 诊断（主线跑完后执行）

3-bit 主线上观察到签名接受率只有 0.4–3%（远低于 λ=0.25），怀疑是 256 以内 8 个 bin 在 chat 模型 C4 续写上被少数 bin 吃掉。为避免把“分箱退化”误写成“方法弱”，主线结束后跑一个**同协议、仅 `lsh_dim=8`** 的诊断：

- 输入、截断、候选数、预算、批量、`MAX_TRIALS` 全部不变，只把 LSH 分箱 8 → 256。
- 输出 `l3/formal/semstamp_8bit/result.json`：接受率、回退单元数、5% 经验阈值、FPR、TPR(5%/1%)、AUROC。
- 与 3-bit 的对比写入 `l3/formal/SEMSTAMP_LSH_COMPARISON.md`（脚本 `compare_semstamp_lsh.py`）。
- 定位：**诊断，不替代主线**。若 8-bit 接受率回升而 TPR 仍低，则结论是该方法在 chat 模型 C4 续写上写入不足；若接受率与 TPR 都回升，则主线结果需要标注“3-bit 空间退化”。
- 执行方式：`run_8bit_after.sh` 监听主线最后一步（PMark 检测结果落盘）后自动依次跑汇总、8-bit、对比。
