# SemStamp Certified Defense v1 - WP3 Detector Health Protocol

版本：v1.0  
日期：2026-10-08  
状态：**冻结；仅授权本文件定义的 P0、96-row smoke 和 2x3000 B0 replay。**

## 1. 目的与边界

WP3 只回答：在 WP1 fixed-byte renderer 下，冻结 SemStamp detector 是否仍有
健康的 null FPR 和 clean positive TPR。

WP3 不运行 variable-`N` certificate、不构造半径大于 0 的 topology、不生成
文本、不修改阈值、不启动 WP4。v17 数值仅作为 exact reference，不能直接
复制为 WP3 结果。

## 2. 冻结输入

cohort、顺序和 sealed 正文完全继承经审计的 v17 B0：

| cohort | 数量 | 顺序 |
|---|---:|---|
| `calibration_null` | 1,000 | `cohort_index=0..999` |
| `independent_test_null` | 1,000 | `cohort_index=0..999` |
| `positive` | 1,000 | `cohort_index=0..999` |

输入 SHA 由 `INPUT_MANIFEST.sha256` 和 `CONTRACT.json` 双重绑定。不得删样、
补样、换样、重排或读取其他 attempt。sealed 正文和运行 checkpoint 必须为
mode `0600`；公开产物不得包含正文、prompt 或生成文本。

冻结 detector：

- SemStamp revision:
  `97db73d11fd80f376a02b0a604d500627622f7e6`
- semstamp-data revision:
  `bd6e948de2a6fc30f7670dfad347c2b79e252687`
- SBERT model revision:
  `a77dce8530e100ac1101981e4be390546c1cb282`
- relation SHA256:
  `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1`
- NLTK `3.8.1`, MPNet native limit `512`
- `lsh_dim=3`, $\lambda=0.25$, seed `1234`
- `cuda:0`, FP32, batch size `64`, TF32 disabled

## 3. Fixed-byte renderer bridge

每篇输入先冻结 `raw_utf8_bytes` 与 SHA256，再按 Python Unicode `\S+`
提取 maximal non-whitespace atom。renderer 必须：

1. strict UTF-8 解码，不做 normalization、trim 或换行转换；
2. 从前一匹配终点开始顺序对齐 NLTK `sent_tokenize` 的每个 unit；
3. 被跳过的前缀、unit 间和末尾内容只能是原始 whitespace；
4. 每个 unit 起止必须恰好落在 atom 边界；
5. 候选 unit 是首 atom 首字节到末 atom 末字节的连续原文切片；
6. boundary gap 与 outer gap 作为 sidecar 原样保留；
7. 对原边界逐 unit、逐 UTF-8 byte 等于 NLTK 输出；
8. `outer gaps + units + selected gaps` 逐字节恢复原文；
9. renderer 不读取 region、hit、score、threshold、cohort label 或 v17 score。

P0 公开每行的 atom count、原边界、unit/topology/gap/reconstruction digest，
不公开正文或 atom payload。任一对齐、重建或 SHA 不一致立即 Stop。

## 4. P0 model-free readiness

P0 在不 import detector、不加载 SBERT、不计算 region/score 的进程中：

1. 校验协议、合同、runner、renderer、测试、父证据、模型和官方源码 SHA；
2. 映射全部 3,000 条 sealed 正文并复算 raw SHA；
3. 对全部 3,000 条执行 fixed-byte renderer bridge；
4. 确认新 renderer 的原 unit list 与冻结 NLTK unit list逐字节相同；
5. 确认 unit count 与 v17 plan 相同，原 unit 因而继承 v17 tokenizer legality；
6. 输出 `P0_RENDERER_ROWS.jsonl`、`SMOKE_PLAN.jsonl` 和
   `P0_READINESS.json`。

P0 attestation 中 detector import/load/score、generation、certificate 和
score access 必须全为 0。

## 5. Score-blind smoke selection

smoke 固定为每 cohort 32 条，共 96 条。每 cohort 仅使用 P0 公开结构字段：

1. 按 `(atom_count, unit_count, raw_text_sha256, plan_index)` 升序；
2. 对 $j=0,\ldots,31$ 选择 rank
   $\lfloor(2j+1)1000/(2\cdot32)\rfloor$；
3. 选择完成并写入 `SMOKE_PLAN.jsonl` 后，才允许读取 v17 score reference。

selection 不能读取 score、region、hit、threshold 或 label-dependent outcome。

## 6. Detector 等价与 replay

每篇文本只做一次 embedding，得到 region 后同时计算：

1. 官方 `detect_lsh` score；
2. 冻结 relation table 的 direct score；
3. v17 对应行的 exact reference。

必须同时满足：

- official/direct Python float 完全相等；
- region SHA、hit SHA、hit count、official/direct score 与 v17 reference
  完全相等；
- fixed-byte renderer unit list 与 NLTK 原 unit list逐字节相等；
- replay 1 的公开行与 replay 0 逐字节相等；
- 无 non-finite score、样本排除或补样。

先执行两次完整 96-row smoke。只有 smoke 全部门通过后才允许执行两次完整
3,000-row replay。smoke 失败立即 `WP3_HEALTH_STOP`，禁止全量运行。

## 7. 固定统计门

目标 FPR 为 `0.05`。对 1,000 个 calibration score：

$$
r=\lceil1001(1-0.05)\rceil=951,\qquad \tau=D_{(951)}.
$$

检测严格使用 $D>\tau$，tie 留在 null 侧。WP3 Go 必须同时满足：

1. threshold 与 v17 reference 精确相等；
2. independent-test null 单侧 CP95 FPR upper `<=0.08`；
3. positive TPR `>=0.80`；
4. positive 单侧 CP95 lower `>0.75`；
5. official/direct 最大误差 `0`；
6. 与 v17 reference 的 region/hit/score mismatch `0`；
7. 两次 3,000-row replay 逐字节一致；
8. 全部 3,000 分母完成，无排除、补样或 non-finite score；
9. peak allocated VRAM `<80%`；
10. smoke 加 full detector wall time `<=2 GPU-hours`。

任一门失败不得改阈值、容差、选样、batch size 或分母。

## 8. 资源与失败

- 运行前可用磁盘至少 `5 GiB`；
- 只允许一个可见 CUDA GPU；
- checkpoint 每行完成后以 mode `0600` 原子更新；
- 基础设施中断只允许从同一 protocol、contract、P0 和 checkpoint 恢复；
- renderer、official/direct、v17 reference、replay、health、时间或显存门失败
  均立即 Stop；
- v18 保持历史 `STOPPED / Not started`，不得改写或补跑。

## 9. 终态

Go 只表示 WP3 detector health 通过，允许另行设计 WP4 score-blind resource
preflight。它不表示已完成 certificate 或证明水印对重分句稳健。

固定终态：

- `WP3_DETECTOR_HEALTH_GO_FOR_WP4_DESIGN`
- `WP3_HEALTH_STOP`
- `WP3_INVALID_OR_INCOMPLETE`

runner 不得自动启动 WP4。
