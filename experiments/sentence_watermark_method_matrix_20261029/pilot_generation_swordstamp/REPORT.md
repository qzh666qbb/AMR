# SwordStamp 第二层 smoke：Qwen2.5-3B + bge（2026-10-29）

本实验是 E4 的第二层：**真实生成 + 官方编码器 + fixed-key 检测**。仍是 10 篇 smoke，不是 100 篇正式筛查；**没有 human null 校准**，因此不是正式 FPR/TPR。

## 设置

- 生成模型：`Qwen/Qwen2.5-3B-Instruct`（本地快照 `models/qwen2.5-3b-instruct`）。
- 编码器：`BAAI/bge-base-en-v1.5`（论文 provider encoder）。
- 水印：SwordStamp LSH fixed，`sp_dim=3`，`λ=0.25`，`best-of-n`，候选数 8（smoke 降配）。
- 生成：10 个 SWAN prompt，`max_new_tokens=96`，`len_prompt=48`。
- 检测：同密钥、同 LSH 配置；clean / 固定单元换序 / 合并首对句 / 拆分最长句。
- 设备：RTX 3090；Python 3.12；`torch 2.9.1+cu130`。

## 生成结果

- 10 篇生成完成，共 55 句；47 句被水印准则接受，接受率 85.45%。
- 每篇 4–10 个检测单元；平均 6.5 个。

## 检测结果（z，非校准）

| 条件 | 文本数 | 平均 n | 平均 G | 平均 z | z≥2.33 篇数 |
|---|---:|---:|---:|---:|---:|
| clean | 10 | 6.5 | 4.8 | 2.869 | 8/10 |
| reorder | 10 | 6.5 | 4.8 | 2.869 | 8/10 |
| merge | 10 | 5.5 | 4.3 | 2.889 | 7/10 |
| split | 10 | 7.5 | 5.4 | 2.953 | 9/10 |

- fixed-key 换序：10/10 逐样本 `G`、`n`、`z` 完全不变。
- 合并首对句：1/10 从 clean 的 z≥2.33 掉到 <2.33；平均 z 基本不变（+0.02）。
- 拆分最长句：0/10 掉下 2.33；平均 z 略升（−0.085 的 clean−split 差）。

## 解释边界

- `2.33` 是名义 1% 单侧 z 阈值，不是从 human null 校准得到的经验阈值；`8/10` 不是正式 TPR。
- clean 有 2/10 低于 2.33，其中 1 篇 z=0.218；说明 8 候选 + 96 token 的 smoke 生成质量不足，不能代表 64 候选的论文配置。
- 合并/拆分只改一侧句界；固定字节、固定有效 n、连续多次拆合尚未运行。
- 10 篇短 prompt 不足以支持正常长度或跨分布结论。
- 本次只跑 SwordStamp；SemStamp/PMark/SAMark/AliMark 的第二层仍需各自生成。

## 产物

- `texts.json`：输入 prompt
- `run_generated_interventions.py`：边界干预与 fixed-key 检测
- `generated_result.json`：逐篇逐条件 n/G/z
- 远程生成数据：`/root/swan_pilot/pilot_generation/out_smoke`（含生成文本，不进入公开制品）
