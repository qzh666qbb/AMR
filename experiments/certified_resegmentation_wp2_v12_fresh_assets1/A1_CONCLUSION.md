# WP2-v12 A1 SemStamp Deterministic Generation Smoke 结论

日期：2026-09-25

状态：**A1 Stop；A2 正式生成、B0 detector 与 B1 certificate 禁止启动。**

## 1. 裁决

固定 20 条 smoke 已在同一进程、同一模型加载下完成两次 replay：

| 指标 | 结果 |
|---|---:|
| replay 输出 identity 一致 | `20/20` |
| 每次 replay 合法输出 | `18/20` |
| 两次合计合法行 | `36/40` |
| 固定失败样本 | `cohort_index=2,3` |
| detector/certificate 调用 | `0/0` |

虽然随机性和生成身份完全可重放，但合同要求全部 20 条输出合法。固定样本
2、3 在两次 replay 中都只有 1 个 NLTK 单位，触发
`invalid_or_short_p0`，因此 A1 必须判为 Stop。

不得删除失败样本、替换 seed、调整生成参数或把其余 18 条包装成 A1 Go。
Smoke 输出也不得进入正式 positive。

## 2. 失败机制

两个失败样本在两次 replay 中分别产生相同输出 identity，且输出 SHA256
与对应 prompt SHA256 完全相同。结合冻结官方
`sampling_lsh_utils.lsh_reject_completion` 控制流，可唯一定位为：

1. 首次 `gen_sent` 在去掉触发停止的末 token 后得到空 continuation；
2. 官方函数命中 `new_text == ''` 分支并立即退出；
3. 函数返回尚未扩展的 prompt；
4. prompt 只有 1 个 NLTK 单位，未通过冻结 P0。

这是固定 generator/seed 下可重放的预检测生成失败，不是 detector
性能、阈值或 certificate 问题。失败输出未被静默替换。

## 3. 可复现性与资源

- Generator revision：
  `32662c77794b4f5cbe3d00bcf76fa8653b59bf73`；
- Generator weight：`5,263,157,438` bytes，SHA256
  `9f90897038cfabef26c1d797864e22d00720e3255666e8f9076c54fd43fecbbf`；
- Generator manifest SHA256：
  `58e0b3b9442b8abe40cec3a4f4ab3a9a9086317c5ddb4e413cf04ebbb07470c6`；
- Runner SHA256：
  `c266f6d8e14acccdc6360454c384a405c285dfbc52717c771339aef4823864df`；
- 公开结果 SHA256：
  `86cae250106c7de5fc7d7f1025a696737e572d109c350f7e0dab18c270bf8faf`；
- 远端 sealed checkpoint SHA256：
  `23428ad99e2cbb72b7a8b282fba4716a96379035dd63f71df17dc2e840fccdd5`。

两次 replay 总生成时间为 `8,319.12` 秒。单次 20 条平均约
`208` 秒/attempt；18 条合法样本在 replay 0 中平均约 `230` 秒。峰值 CUDA
allocated memory 为 `6,038,635,008` bytes。

## 4. 保密与门禁

- 公开 `A1_SEMSTAMP_SMOKE.json` 不含 prompt 或 output 原文；
- sealed checkpoint 权限为 `0600`，仅保留在远端；
- generator/embedder 各加载一次；
- detector import、score read、score compute、resegmentation 和
  certificate 调用均为 `0`；
- Supervisor 已正常退出，GPU 无遗留计算进程。

## 5. 后续

WP2-v12 在 A1 处封存为 Stop。若继续 SemStamp，必须另立 score-blind
后继协议，把本次结果仅作为开发期生成可行性证据，并在任何正式生成前冻结：

1. 与本次 smoke 不重合的全新 prompt cohort；
2. 仅依据预检测 P0 失败启用的确定性 reserve 顺序；
3. 不修改失败 prompt 的 seed，不对同一 prompt 反复试到成功；
4. 固定最大 attempt 数、1,000 个合法输出目标和资源上限；
5. 正式输出 identity 冻结后才允许 B0，B0 通过后才允许 B1。

SimMark 的作者 pooling 语义门仍未解除，继续保持 Stop。
