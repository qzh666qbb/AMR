# SemStamp Certified Defense v2 - WP2 裁决

日期：2026-10-08  
终态：**WP2_ALGORITHM_GO_FOR_V2_WP3_DESIGN**  
WP3 状态：**`wp3_started=false`**

## 1. 裁决

refined-atom topology 上的 pure-CPU variable-`N` exact verifier 已通过全部
冻结 hard gates。允许另行冻结 v2 WP3 detector-health 设计，但本裁决不自动
授权加载模型、调用 GPU、读取真实 cohort、计算 detector score 或启动 WP3。

## 2. Correctness 结果

| 项目 | 结果 |
|---|---:|
| systematic DP / oracle | `5,000 / 5,000` Pass |
| random DP / oracle | `2,000 / 2,000` Pass |
| fixed-`N` reduction | `1,000 / 1,000` Pass |
| full semantic replay | `2 / 2` identical |
| independent disclosed enumeration | `64 / 64` Pass |
| unit + regression tests | `46 / 46` Pass |

两个完整 replay 的总 semantic SHA256 均为：

```text
e6a475efe7cf9ea3b206d436fb9fb9a5ab521c4965c4a3d8dfacd508e416d03f
```

其中：

- variable-`N` correctness SHA256：
  `5f9c64df11a9974e5168bbd5d50168fb323a56cbd48e46fcec90e92dbc636a3d`；
- fixed-`N` reduction SHA256：
  `57ea3daaba129a25243c72840be05eea3453e7eac2db1e8cf06579143b656908`；
- 64-case 独立枚举 SHA256：
  `287b467010fd9b8cf3f7865c2c649c8ade79def87e67ae13fac917443645e0df`。

## 3. Refined zero-gap 证据

v2 wrapper 在调用任何 legality 或 pair-hit callback 前验证：

- `len(gap_byte_lengths) == atom_count - 1`；
- 每个长度是非 bool 的非负整数；
- 每个 zero-byte gap 都属于 $B_0$。

覆盖结果：

| 集合 | 含 zero-gap 的 case |
|---|---:|
| 7,000 个 variable-`N` case | `4,670` |
| 1,000 个 fixed-`N` case | `678` |
| 64 个独立审计 case | `43` |

专项 identity、删除 zero-byte $B_0$ gap、把该边界 relocation 到其他 gap、
unauthorized zero gap、错误 gap 数、负数/bool length、renderer bridge 和
非 whitespace gap 拒绝均通过。

zero-byte gap 不按 raw-byte 拼接结果折叠。它仍是独立 atom boundary，并按：

$$
c(B,B_0)=\max(|B\setminus B_0|,\ |B_0\setminus B|)
$$

进入 threat-set 计数。

## 4. Exact 与独立审计

每个 DP/oracle case 在以下字段完全一致：

- exact `(hits, edge_count)` 与 report-only float score；
- strict threshold decision；
- canonical witness；
- threat-set size；
- insertion/deletion、edge-count、operation-cost histogram；
- gap metadata 与 canonical digest。

独立 auditor 未导入 v1 core 或 v2 wrapper，而是从 64 个 synthetic truth
table 直接枚举 boundary combinations，复算 826 个合法 threat members，
score、decision、witness、histogram 和 gap metadata 全部一致。

冻结 v1 core SHA256 保持：

```text
cacde2fb0d238d6c1ae7469d49dccc0a62453dcb4c03fe4b5a81a46a269be19e
```

## 5. 执行边界

WP2 算法进程记录：

- `model_loads=0`；
- `gpu_calls=0`；
- `remote_calls=0`；
- `network_downloads=0`；
- `sealed_examples_read=0`；
- `detector_score_reads=0`；
- `generated_text_examples=0`。

静态审计同时确认 execution modules 不导入冻结禁止的模型或网络库。

## 6. 下一步

只允许另行冻结 v2 WP3 P0：

1. 绑定 v17 detector、模型、relation、tokenizer、renderer 和 cohort SHA；
2. 重做 model-free 3,000-row refined renderer bridge；
3. P0 通过后才可单独裁决是否运行 96-row detector smoke；
4. smoke 通过后才可单独裁决是否运行两次 3,000-row detector replay。

WP1 renderer Go 与 WP2 algorithm Go 都不能替代 WP3 detector health。
