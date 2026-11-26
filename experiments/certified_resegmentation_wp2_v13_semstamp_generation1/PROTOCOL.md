# WP2-v13 SemStamp Replacement-Aware Generation Protocol

日期：2026-09-25

状态：**在任何 WP2-v13 生成和 detector score 前冻结；当前仅允许 G0
score-blind 资产审计。**

## 1. 目的与继承结论

WP2-v12 A1 在固定 20 条 prompt 上完成两次 replay：

- 输出 identity `20/20` 一致；
- 每次 `18/20` 合法；
- 固定 index 2、3 均在首轮空 continuation 后返回 prompt-only 单句；
- detector、resegmentation 和 certificate 调用均为 0。

因此 v12 必须保持 Stop，但失败同时证明：生成随机性可重放，剩余缺口是
**预检测生成失败的确定性替补策略**。本协议把 v12 作为开发期 pilot，不改写
其裁决，也不复用其 smoke 输出。

WP2-v13 只生成并冻结 1,000 条全新 SemStamp positive identity。它不运行
detector 或 exact certificate。SimMark 不在本协议范围内，其作者 pooling
语义门继续保持 Stop。

## 2. 分阶段执行

| 阶段 | 内容 | 当前权限 |
|---|---|---|
| G0 | 从固定 C4 shard 分配 1,600 条未观察 attempt source，双 replay 审计 | 允许 |
| G1 | 按固定顺序生成，得到 1,000 条合法 unique positive | G0 Go 后允许 |
| H0 | 冻结 positive manifest，与 v12 null/历史身份做最终交集审计 | G1 Go 后允许 |
| B0 | calibration/test null 与 clean-positive detector 健康门 | H0 Go 后另立协议 |
| B1 | `k=0,1,2,3` exact certificate | B0 Go 后另立协议 |

任一阶段失败均停止后续阶段。不得把 v12 A1 的 18 条合法输出计入 G1。

## 3. 固定来源与排除集

源数据继承 v12 的同一固定 shard：

| 项 | 固定值 |
|---|---|
| repository | `allenai/c4` |
| revision | `1588ec454efa1a09f29cd18ddd04fe05fc8653a2` |
| config/split | `realnewslike` / `validation` |
| shard | `realnewslike/c4-validation.00000-of-00001.json.gz` |
| compressed bytes | `15,284,943` |
| compressed SHA256 | `42ac859dc1c4d48d165ec602909403e2066ce1d4854149ed70b9ec9cc96dc65f` |

候选 source 必须：

1. raw UTF-8 identity 唯一；
2. 不出现在 SemStamp/SimMark v3 历史 identity manifest；
3. 不出现在 v12 的 3,500 条已分配 source identity；
4. 不与 v12 A1 的 20 个 smoke output identity 重合；
5. NLTK `3.8.1` 分句后至少有 2 个非空单位；
6. C4 SBERT tokenizer 下每个单位不超过原生 512-token 上限。

合法候选按以下键升序排列，identity 作为并列次键：

```text
SHA256(
  "WP2-v13-semstamp-formal-source-order-v1" || NUL || raw_text_sha256
)
```

固定取前 1,600 条作为唯一的 `generation_attempt` 队列。不得按主题、长度、
生成耗时、生成成功率或任何 detector 信息重排。

公开 manifest 只写 source row index、identity、顺序键和 tokenizer 统计。
原文只写入远端权限 `0600` 的 sealed manifest。

## 4. 固定模型与生成语义

完全继承 v12 A1：

| 项 | 固定值 |
|---|---|
| SemStamp revision | `97db73d11fd80f376a02b0a604d500627622f7e6` |
| generator revision | `32662c77794b4f5cbe3d00bcf76fa8653b59bf73` |
| generator weight SHA256 | `9f90897038cfabef26c1d797864e22d00720e3255666e8f9076c54fd43fecbbf` |
| C4 SBERT revision | `a77dce8530e100ac1101981e4be390546c1cb282` |
| C4 SBERT weight SHA256 | `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee` |

生成参数保持：

- `max_new_tokens=205`，`min_new_tokens=195`；
- `do_sample=true`，`temperature=0.7`，`top_k=0`；
- `repetition_penalty=1.05`；
- LSH `sp_dim=3`，`lambda=0.25`，`margin=0.02`；
- `max_trials=100`，`len_prompt=32`；
- FP32，`cuda:0`，batch size `1`；
- `CUBLAS_WORKSPACE_CONFIG=:4096:8`，关闭 TF32，启用 deterministic
  algorithms。

继续使用已验证的 seed 公式，不因 v12 失败改 seed：

```text
digest = SHA256(
  "WP2-v12-semstamp-generation-seed-v1" || NUL || raw_text_sha256
)
seed = big_endian_uint64(digest[0:8]) mod 2^31
```

每个 attempt 开始前重置 Python、NumPy、PyTorch CPU 和全部 CUDA seed。

## 5. 固定替补状态机

G1 从 attempt 0 开始顺序执行，维护 `attempt_count` 和
`eligible_count`：

1. 每个 source 最多产生一次已完成的语义 attempt；
2. 进程在结果落盘前异常时，可从同一 source、同一 seed 恢复；
3. 输出非空、与所有 source/历史/v12 smoke output identity 不重合；
4. 输出与此前合法或失败输出均不得 identity 重复；
5. NLTK `3.8.1` 下至少 2 个合法单位；
6. C4 SBERT tokenizer 下每单位最多 512 tokens；
7. 通过全部条件才增加 `eligible_count`，否则保留失败行并继续下一 attempt；
8. `eligible_count=1000` 时立即停止，不再查看后续 source；
9. 1,600 条耗尽仍不足 1,000 条时 G1 Stop，不追加来源。

不得对同一 prompt 换 seed、调参或反复生成到成功。替补只由上述 P0
条件触发，所有 detector score 在 H0 前仍为 0。

## 6. 资源与容量

v12 A1 pilot 的一次 replay 结果为 `18/20` 合法，全部 attempt 平均约
`208` 秒，合法 attempt 平均约 `230` 秒。仅用于资源规划：

- 点估计成功率 `0.90` 下，达到 1,000 个合法输出预计约 1,112 attempts；
- 预计约 `64.2` GPU-hours；
- 1,600 attempts 按 pilot 均值约 `92.4` GPU-hours；
- `18/20` 成功率的单侧 97.5% Clopper-Pearson 下界约 `0.6830`；
- 在该下界代入二项规划时，1,600 attempts 得到至少 1,000 个成功的概率
  约 `0.9999996`。

这些数值不是生成质量或 detector 功效结论。Supervisor 必须持久化运行，
checkpoint 每条原子写入，并使用 `flock` 防止重复实例。峰值 VRAM 必须低于
RTX 3090 的 80%；磁盘不足 5 GiB 或出现 non-finite 状态时 Stop。

## 7. Go/Stop 门

### G0 Go

- source、父协议、v12 结果和模型/源码 SHA 全部匹配；
- 恰有 1,600 条 unique、未观察、合法 source；
- 与历史及 v12 的 3,500 条 source identity 交集均为 0；
- 两次完整审计的公开 manifest、sealed manifest 和审计 JSON 逐字节一致；
- detector/model score、resegmentation、certificate 调用均为 0。

### G1 Go

- 按固定 attempt 顺序得到恰好 1,000 条合法 unique output；
- attempt 数不超过 1,600，全部失败 attempt 原样保留；
- checkpoint 可恢复且输入、代码和合同 SHA 匹配；
- 峰值 VRAM 小于 80%，无 non-finite 状态；
- detector/model score、resegmentation、certificate 调用均为 0。

### H0 Go

- 1,000 个 output identity 与 v12 两组 null、全部 source、历史 positive、
  v12 smoke output 的 identity 交集均为 0；
- 公开 positive manifest 不含原文；
- sealed checkpoint SHA、字节数和远端路径已记录；
- H0 结果和 manifest 冻结后才可另立 B0 协议。

## 8. 禁止事项

- 不改变或删除 v12 A1 Stop 结论；
- 不复用 v12 smoke 输出；
- 不按 G1 结果修改 seed、参数、attempt 顺序或容量；
- 不把 prompt-only 输出视为 positive；
- 不在 G0/G1/H0 读取或计算 detector score；
- 不在 G0/G1/H0 运行 resegmentation、provider 或 certificate；
- 不在公开产物中写 source、prompt 或 generated output 原文；
- 不以 SemStamp 进展解除 SimMark pooling 门。
