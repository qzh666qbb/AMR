# WP2-v12 A1 SemStamp Deterministic Generation Smoke Contract

日期：2026-09-25

状态：**在 A1 smoke 生成前冻结。**

父协议：`PROTOCOL.md`，SHA256
`0d8815e7bdf979d42118c56a8450ad1b11a5069c78e1ae9b5bffa233bcd3627e`。

## 1. 范围

本阶段只验证 SemStamp 全新 positive 生成链路能否固定、离线加载、断点恢复
并重放。它不运行 detector，不计算 TPR/FPR，不执行重分句或 certificate。
20 条 smoke 输出不能进入后续 1,000 条正式 positive。

SimMark 不在本阶段执行；其
`author_pooling_semantics_resolved=false` 门保持不变。

## 2. 固定输入

- A0 identity manifest SHA256：
  `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb`；
- A0 sealed source manifest SHA256：
  `8a65987196c14fab5eb2d0bf5ff7ec23b4748607b32e076e8fbcc2595efa18b3`；
- 选样：`generation_primary` 中 `cohort_index=0..19`，不得替换；
- prompt：官方 `extract_prompt_from_text(text, len_prompt=32)`；
- source 与 prompt 仅写入 sealed checkpoint，不写公开结果。

## 3. 固定源码与模型

| 项 | 固定值 |
|---|---|
| SemStamp revision | `97db73d11fd80f376a02b0a604d500627622f7e6` |
| `sampling_utils.py` SHA256 | `35164c4e99057617b93dcb98f4a507f34f8007b61536f7f7ab3333987f3e721e` |
| `sampling_lsh_utils.py` SHA256 | `5fe536616f8d4845cd7d19eddc622b055380dd9364499ce03d4e0b6a5dde2a65` |
| `sbert_lsh_model.py` SHA256 | `5e8735e0bd2b8530035b1a9b7951c5f1b002ab875bb706066be5b5925896963a` |
| generator revision | `32662c77794b4f5cbe3d00bcf76fa8653b59bf73` |
| generator weight SHA256 | `9f90897038cfabef26c1d797864e22d00720e3255666e8f9076c54fd43fecbbf` |
| C4 SBERT revision | `a77dce8530e100ac1101981e4be390546c1cb282` |
| C4 SBERT weight SHA256 | `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee` |

所有模型只允许从本地固定目录离线加载。禁止 FP16、量化和动态下载。

## 4. 固定生成参数

- `max_new_tokens=205`；
- `min_new_tokens=195`；
- `do_sample=true`；
- `temperature=0.7`；
- `top_k=0`；
- `repetition_penalty=1.05`；
- LSH `sp_dim=3`；
- `lambda=0.25`；
- `delta/margin=0.02`；
- `max_trials=100`；
- device `cuda:0`，batch size `1`。

每行 seed 固定为：

```text
digest = SHA256(
  "WP2-v12-semstamp-generation-seed-v1" || NUL || raw_text_sha256
)
seed = big_endian_uint64(digest[0:8]) mod 2^31
```

每行开始前同时重置 Python、NumPy、PyTorch CPU 和全部 CUDA seed。设置
`CUBLAS_WORKSPACE_CONFIG=:4096:8`、关闭 TF32，并启用 PyTorch
deterministic algorithms。

## 5. Replay 与合法性门

同一进程加载模型一次，按相同 20 条顺序执行 replay 0 和 replay 1；每行均
重新设置固定 seed。每条输出必须：

1. 两次 replay 的 UTF-8 output SHA256 完全一致；
2. 非空且不与 source、历史或其他 smoke 输出 raw identity 重合；
3. NLTK `3.8.1` 下至少有 2 个单位；
4. C4 SBERT tokenizer 下每单位最多 512 tokens；
5. 无异常、OOM 或 non-finite runtime 状态。

runner 每完成一行原子更新 sealed checkpoint。公开 JSON 只包含 identity、
seed、单位统计、replay 一致性、环境和 SHA，不含 prompt/output 原文。

全部 20 条通过时 A1 SemStamp smoke 为 Go；任一条失败即 Stop，禁止修改
seed、参数或样本后重跑为主结果。

## 6. 后续边界

A1 smoke Go 只允许冻结 1,000 条正式生成 runner 和资源预算。正式生成仍需
使用 `generation_primary` 全集，从空的正式 checkpoint 开始；smoke 产物
不得复用。B0 detector 和 B1 certificate 在正式 positive 身份门完成前继续
保持 Stop。
