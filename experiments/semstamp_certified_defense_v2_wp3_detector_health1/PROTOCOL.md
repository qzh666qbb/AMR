# SemStamp Certified Defense v2 - WP3 P0 Detector-Health Protocol

版本：v1.0  
日期：2026-10-08  
阶段：WP3 P0  
状态：**冻结；只授权 model-free P0，不授权 detector smoke。**

## 1. 目的

本阶段只回答：

> v2 refined-atom renderer 能否在冻结 v17 的全部 3,000 条输入上再次无损
> 表示原 NLTK detector units，并为后续 detector-health smoke 冻结一个
> score-blind、覆盖全部 refinement 风险行的 96-row 计划？

WP1 renderer Go 与 WP2 algorithm Go 都不能直接替代本 P0。P0 必须在新
stage、contract 和 artifacts 下重新物化输入并双重 replay。

## 2. 明确禁止

P0 进程禁止：

- import SemStamp detector、SentenceTransformer、Torch 或 Transformers；
- 加载模型权重、初始化 CUDA 或计算 embedding；
- 读取 v17 region、hit、score、threshold 或 detection outcome；
- 运行 radius 大于 0 的 certificate；
- 生成或改写文本；
- 删除、替换、重排任何 cohort 行；
- 启动 96-row smoke、3,000-row detector replay 或 WP4。

以下计数必须全部为 `0`：

```text
detector_imports
detector_model_loads
detector_score_reads
detector_scores_computed
certificate_calls
generation_calls
gpu_calls
```

## 3. 冻结系统绑定

虽不在 P0 加载模型，仍预先绑定后续 smoke 的系统身份：

- SemStamp revision:
  `97db73d11fd80f376a02b0a604d500627622f7e6`
- semstamp-data revision:
  `bd6e948de2a6fc30f7670dfad347c2b79e252687`
- SBERT model revision:
  `a77dce8530e100ac1101981e4be390546c1cb282`
- relation SHA256:
  `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1`
- NLTK `3.8.1`
- English Punkt payload SHA256:
  `5cad3758596392364e3be9803dbd7ebeda384b68937b488a01365f5551bb942c`
- MPNet native limit `512`
- future detector constants: `lsh_dim=3`, $\lambda=0.25$, seed `1234`
- future execution constants: `cuda:0`, FP32, batch size `64`, TF32 disabled

P0 只校验这些文件和 revision 的 identity，不导入或执行 detector。

## 4. 冻结 cohort

输入、顺序与 v17 B0 完全一致：

| cohort | 数量 | 顺序 |
|---|---:|---|
| `calibration_null` | 1,000 | `cohort_index=0..999` |
| `independent_test_null` | 1,000 | `cohort_index=0..999` |
| `positive` | 1,000 | `cohort_index=0..999` |

必须满足：

- `plan_index=0..2999` 连续；
- raw-text SHA 与 v17 plan 完全一致；
- 3,000 个 raw identity 全局唯一；
- sealed 正文文件 mode 为 `0600`；
- public JSON/JSONL 不包含正文、prompt 或生成文本。

## 5. Refined renderer bridge

每篇输入先冻结 raw UTF-8 bytes，再调用冻结 NLTK 得到 original units。随后：

1. 用 Unicode `\S+` 构造 maximal lexical spans；
2. 在 NLTK unit start/end 落入 lexical span 内部时细化；
3. 每个 atom 是非空、连续的原始 byte span；
4. 非空 internal gap 必须只含原始 whitespace；
5. zero-byte gap 只能属于原始边界集 $B_0$；
6. 原 NLTK unit list 必须逐 unit、逐 byte 恢复；
7. outer gaps、units 与 selected gaps 必须逐 byte 重建 raw input；
8. atom、gap、$B_0$、legality 与 reconstruction digest 必须确定。

每个 P0 row 还必须与 v2 WP1 replay 0 的对应结构 evidence 完全一致；只允许
stage/protocol/reference-binding 字段不同。

## 6. 双重 replay

独立执行两次完整 3,000-row P0：

```text
P0_RENDERER_ROWS_REPLAY0.jsonl
P0_RENDERER_ROWS_REPLAY1.jsonl
P0_SMOKE_PLAN_REPLAY0.jsonl
P0_SMOKE_PLAN_REPLAY1.jsonl
```

两份 renderer rows 必须逐 byte 一致，两份 smoke plan 也必须逐 byte一致。
时间、环境展示字段只进入 replay summary，不进入 row bytes。

## 7. Score-blind smoke plan

每个 cohort 固定选择 32 条，共 96 条。

先定义 mandatory risk rows：

```text
refinement_count > 0 or zero_byte_gap_count > 0
```

每个 cohort：

1. mandatory rows 按 `plan_index` 升序全部纳入；
2. 若 mandatory 数超过 32，P0 Stop，不允许事后抽样；
3. 其余行按
   `(atom_count, unit_count, raw_text_sha256, plan_index)` 升序；
4. 设待补数量为 $K$、非 mandatory 行数为 $N$，选择：

$$
r_j=\left\lfloor\frac{(2j+1)N}{2K}\right\rfloor,
\qquad j=0,\ldots,K-1.
$$

5. 最终每 cohort 内按 `(selection_class, structural_rank, plan_index)`
   排序并编号。

选择必须覆盖 v1 的全部 42 条 alignment failure/refinement 行和全部 59 个
zero-byte gaps，且不得读取 score、region、hit、threshold 或 label outcome。

## 8. P0 hard gates

全部满足才可裁为 P0 Go：

1. contract 和 input manifest 全部 SHA/size/mode 通过；
2. v17 B0 保持 audited Go；
3. v1 WP3 保持 `WP3_HEALTH_STOP`；
4. v2 WP1 保持 audited Go；
5. v2 WP2 保持 Algorithm Go，`wp3_started=false`；
6. 3,000/3,000 rows 有唯一 identity；
7. 3,000/3,000 original units exact；
8. 3,000/3,000 raw bytes reconstructed；
9. 42/42 legacy failures 保留且修复；
10. 59/59 zero-byte gaps 全属于 $B_0$；
11. 与 v2 WP1 structural evidence 3,000/3,000 一致；
12. renderer rows 与 smoke plan 双重 replay 逐 byte 一致；
13. smoke plan 为 96 行、每 cohort 32 行并覆盖全部 42 个 risk rows；
14. 独立 auditor 从 sealed bytes 重新计算全部 3,000 rows 和 smoke plan；
15. 所有禁止调用计数为 0；
16. public artifacts 不含 raw text。

任一失败立即：

```text
WP3_P0_STOP
```

不得进入 detector smoke。

## 9. P0 Go 的含义

P0 Go 只表示：

> refined renderer、输入绑定和 score-blind smoke 计划已准备好，可以另行
> 冻结 96-row detector smoke 协议。

P0 Go 不证明 detector health、FPR、TPR、official/direct 等价或 certificate
正确，也不自动授权加载模型或 GPU。

允许的终态：

- `WP3_P0_GO_FOR_SMOKE_DESIGN`
- `WP3_P0_STOP`
- `WP3_P0_INVALID_OR_INCOMPLETE`
