# SemStamp Certified Defense v3 - Compiled Core 1 结论

日期：2026-10-08

终态：**CORRECTNESS_GO / MAXIMUM_SCALE_SELECTION_STOP**

## 1. Correctness

同一 v3 source 分别在 macOS arm64 与 Linux x86-64 以冻结 flags 编译。
两平台各完成两次正式 replay：

| 验证族 | 每次规模 | 结果 |
|---|---:|---|
| systematic target problems | 5,000 | Pass |
| random legality problems | 2,000 | Pass，含 171 个 empty fail-closed |
| fixed-N reduction | 1,000 | 与 v6 12 字段逐行一致 |
| mode-5 variable problems | 200 / 569 target solves | Pass |

四次 observation-stream SHA256 均为
`7390f0e621279891703f287c7faf1d9aa428e9b53546c04f55be1dd15f3fde68`。
这证明 target solver、fixed-`N` 退化、mode-5 sidecar 路径及 exact
cross-`m` 聚合在当前验证域内一致。

## 2. Maximum-Scale Attempt 0

冻结协议要求在真实 `plan_index=800` 的七个 target edge count
`170..176` 中选择满足：

```text
83,540,900 < unique_pair_scores <= 200,000,000
```

的最大一层。七个 score-blind topology core call 全部完成，但没有 target
满足严格下界，因此 runner 在 sidecar dump 和 mode-5 replay 前按协议
停止。该尝试不恢复、不改写选择规则，也不产生
`MAXIMUM_SCALE_LINUX_REPLAY0.json`。

本次失败只说明“真实七层中存在比历史 fixed-N 层更大的 pair 层”这一
规模样本选择假设错误，不否定 compiled variable-`N` correctness。失败时
model load、CUDA、detector score、certificate、generation、sidecar dump
和 mode-5 replay 均为 `0`。

## 3. 后续边界

core1 不能单独满足计划要求的 `>83,540,900` maximum-scale 证据，因此
尚不允许进入新 WP4。若继续，必须另立预注册 scale protocol，使用与
cohort 无关的确定性 synthetic amplification；不得回写本协议或声称真实
样本 pair count 已超过历史值。
