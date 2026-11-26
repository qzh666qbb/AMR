# SemStamp Certified Defense v3 - Compiled Core Scale 2 结论

日期：2026-10-08

终态：**V3_WP2_COMPILED_CORE_GO_FOR_THROUGHPUT_PREFLIGHT**

## 1. Correctness 证据

Compiled Core 1 的正式矩阵已在 macOS arm64 与 Linux x86-64 各重放两次：

- `5,000` systematic target problems；
- `2,000` random legality problems，其中 `171` 个 empty fail-closed；
- `1,000` fixed-`N` reductions，与 v6 全部 12 字段逐行一致；
- `200` mode-5 variable problems，共 `569` 个 target solves。

四次 observation-stream SHA256 均为
`7390f0e621279891703f287c7faf1d9aa428e9b53546c04f55be1dd15f3fde68`。

## 2. Scale 2 结果

Core 1 的真实七层选择 Stop 保持不变。两次 Scale 2 replay 独立重建真实
pair counts：

| target edges | pairs | spans |
|---:|---:|---:|
| 170 | 1,710 | 690 |
| 171 | 161,302 | 43,460 |
| 172 | 5,382,303 | 769,113 |
| 173 | 83,540,900 | 769,113 |
| 174 | 38,944,844 | 535,449 |
| 175 | 22,688,541 | 356,480 |
| 176 | 10,429,436 | 177,363 |

因此真实 target `173` 确为最大 pair 层，没有真实层严格超过历史值。

冻结的 `n=6500` deterministic amplification 两次均得到：

| 指标 | 观测 | 门 | 结果 |
|---|---:|---:|---|
| unique pairs | 133,713,262 | `(83,540,900, 200,000,000]` | Pass |
| unique spans | 1,052,797 | `<=2,000,000` | Pass |
| threat-set size | 35,764,598,403,774,249 | exact count | Pass |
| maximum child RSS | 4,457,680,896 B | `<=16 GiB` | Pass |
| slowest core call | 109.7171 s | `<=3,600 s` | Pass |

两次 replay 的：

- score-blind topology stdout SHA256 均为
  `fea29ce2a452ef02b129f029558a812e7ea50dbd6e62fe71ec025ca0dd77fb8d`；
- sidecar SHA256 均为
  `0dc1f473503131b8bec71717c97aed39b1d9ffa1d8a0ec12261b8c1889b56f10`；
- mode-5 stdout SHA256 均为
  `affe575fa069203ea0de9a2ebe76414a69d18f03bbc458508e7c250016804e4d`。

本地与远端独立 auditor 的同一 artifact SHA256 为
`ad7b3f281510fc0470e692855829c2c0cbe23de377a5a392570d649122fdb2f1`，
`30/30` checks Pass。

## 3. 裁决边界

v3 compiled core 已证明：

1. exact target solver 可覆盖 insertion/deletion/relocation 的全部合法
   final edge counts；
2. exact cross-`m` SemStamp 比较与 Python oracle 一致；
3. fixed-`N` 严格退化到 v6；
4. factorized mode-5 可在 RTX 3090 主机的 CPU 侧完成 `133.7M` pair
   maximum-scale，未触发 200M cap、16 GiB RSS 或 3,600 秒门。

该结果允许进入特征吞吐实测与完整双 replay 预算重算。它不是 certificate
结果；model load、CUDA、detector score、threshold、cohort certificate、
generation 和 network provider 调用均为 `0`。只有后续预算
`<=72 GPU-hours` 且新 WP4 全部门通过后，才允许启动 WP5。
