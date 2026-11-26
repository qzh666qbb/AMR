# WP2 Variable-N Exact Algorithm 裁决

日期：2026-10-08  
裁决：**WP2 Algorithm Go for WP3 design**  
后续授权：**`wp3_authorized=false`**

## 1. 结论

WP1 合同要求的纯 CPU variable-`N` exact verifier 已实现，并通过冻结的
correctness hard gates：

| 门 | 结果 |
|---|---:|
| systematic DP / oracle | `5,000 / 5,000` Pass |
| random DP / oracle | `2,000 / 2,000` Pass |
| fixed-`N` reduction | `1,000 / 1,000` Pass |
| full semantic replay | `2 / 2` identical |
| unit tests | `18 / 18` Pass |
| existing fixed-`N` regression | `10 / 10` Pass |

DP 与独立 combinations oracle 在以下对象上逐例完全一致：

- exact $(H,m)$ 与报告 float score；
- strict threshold decision；
- canonical witness；
- threat-set size；
- $(i,d)$、edge-count 和 operation-cost histogram。

## 2. Exact 与 reduction 证据

variable-`N` 双重 replay 的语义 SHA256 为：

```text
886e1c381f1b0c177f78f47647a933c041299eb6338b089814a619a35047afc3
```

fixed-`N` reduction 双重 replay 的语义 SHA256 为：

```text
6b8081a4806c01251aa48c4382df6a694172c75379946ce1298a7b445b546c5f
```

专项 cross-`m` case 验证：

$$
D(0,2)=D(1,8)=-0.8164965809277261.
$$

实现使用整数符号与交叉乘积识别该 exact tie，并按 operation cost、
insertions、deletions、edge count、boundary tuple 的冻结顺序选择 canonical
witness `(2, 6)`。argmin 和 strict decision 不使用 float tolerance。

## 3. Threat-set 与失败态

审计覆盖：

- identity、insertion、deletion、relocation 和 mixed operation；
- two-unit 原始划分；
- radius `0` clean equality；
- radius `0..3` monotonicity；
- illegal span filtering；
- all-zero 和 tied-hit witness；
- non-boolean legality、non-binary hit 和 missing hit fail-closed；
- topology 构造期 `pair_hit` 调用数严格为 `0`。

两次主 replay 每次各审计 `7,000` 个 variable-`N` 实例，共覆盖
`102,845` 个合法 threat members；单次 replay 的最大可达 state 数为 `292`，
最大评分 transition 数为 `441`。

## 4. 执行边界

本阶段：

- `model_loads=0`；
- `gpu_calls=0`；
- `remote_calls=0`；
- `network_downloads=0`；
- `sealed_examples_read=0`；
- `generated_text_examples=0`。

因此本裁决只证明合成小实例上的算法正确性。它不证明：

- 官方 SemStamp adapter 或真实 tokenizer/renderer 等价；
- 真实 cohort 上的 detector health；
- 正式规模的时间、内存或 pair-cache 可行性；
- baseline certified TPR 或防御提升。

## 5. 下一步

允许起草 WP3 协议，冻结 official/direct adapter 等价和 detector-health
验证口径。未经单独批准，不得启动模型、GPU、真实 cohort、网络下载、生成或
远端任务。
