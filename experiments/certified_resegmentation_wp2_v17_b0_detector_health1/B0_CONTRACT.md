# WP2-v17 B0 SemStamp Detector Health Execution Contract

日期：2026-09-30

状态：**冻结；本合同 SHA、runner SHA、测试 SHA 和 P0 readiness 在首次
detector load 前锁定。**

## 1. 协议与父证据

冻结协议 SHA256：

```text
435234b89955935272f7fc59c8d7e6d04de0c9ee579556f06151e4dd63458dd4
```

runner 必须逐项校验协议第 2 节的 v12/v15/v16 公开与 sealed 输入，包括
SHA256、bytes、sealed mode `0600`、H0 Go 和全部零 overlap/零 detector
attestation。不得用路径存在性代替内容校验。

## 2. P0 事务

`--preflight-only` 必须在没有 detector 源码 import、SBERT 权重加载和 score
计算的进程中完成。P0 使用 NLTK `3.8.1` 和固定 MPNet tokenizer 对三组
共 3,000 条 sealed 正文复算：

- UTF-8 raw SHA256；
- NLTK sentence units；
- unit count；
- 每单位 `add_special_tokens=True`、不截断的 native token count；
- 最大 native token 数不超过 512。

P0 输出的 `B0_PLAN.jsonl` 固定为 calibration 0..999、test 0..999、
positive 0..999。公开 plan 只保留 identity 和结构字段。P0 readiness 必须
绑定当前 protocol、contract、runner、support module、test file、全部输入、
官方源码、模型文件、环境、plan SHA 和零调用 attestation。

## 3. P1 模型与评分

P1 必须先无模型地重做 P0 校验，并要求当前 deterministic readiness 与已
封存文件逐字节一致。随后设置 deterministic CUDA，单次加载官方
`SBERTLSHModel`，把 `batch_size` 固定为 64，并从官方
`get_mask_from_seed(3, 0.25, previous)` 构造 8x8 directed relation。

每篇文本的事务固定为：

1. 对 NLTK units 调用一次 `model.get_hash`；
2. 校验所有 region 为整数 0..7；
3. 用只读 replay model 调用官方 `detect_lsh`；
4. 断言官方函数恰好消费全部 region；
5. 用冻结 relation 直接计算 hits 和 score；
6. 要求 official/direct Python float 精确相等；
7. replay 1 还必须与 replay 0 完整公开行和 regions 逐字节一致；
8. 原子提交 sealed checkpoint 后才更新 heartbeat。

checkpoint 只允许同一 contract SHA、plan SHA 和两个 replay 前缀。replay 1
开始前 replay 0 必须恰好 3,000 行。恢复时必须完整验证全部已提交行。

## 4. 输出与裁决

两次 replay 完成前不得生成统计结果。完成后原子写出：

- `B0_ROWS_REPLAY0.jsonl`；
- `B0_ROWS_REPLAY1.jsonl`；
- `B0_RESULT.json`；
- `CONCLUSION.md` 和终态 SHA 清单由独立终态步骤生成。

结果必须绑定两份 row 文件及 sealed checkpoint 的 SHA/bytes。统计严格使用
协议中的 rank 951、`D>tau`、单侧 CP95 门。任一统计门失败输出
`status=stop`、`terminal_reason=b0_stop_without_certificate`；全部通过才输出
`status=go`、`terminal_reason=b0_detector_health_go`。

无论 Go 或 Stop，`b1_exact_certificate` 均不得由本 runner 启动。Go 仅写
`authorized_to_freeze_separate_protocol`，Stop 写 `stop`。
