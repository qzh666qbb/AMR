# WP2-v17 B0 SemStamp Detector Health Protocol

日期：2026-09-30

状态：**冻结；在本协议、实现合同和 P0 readiness 全部通过前，禁止加载
detector 或计算 score。**

## 1. 目的与边界

B0 只回答一个问题：固定官方 SemStamp detector 在 identity 隔离的
1,000 calibration null、1,000 independent-test null 和 1,000 v16
combined positive 上，是否同时保持可接受的 FPR 与 TPR。

v16 positive 是明确披露的 post-hoc validation rescue：保留 v15 的 995 条
合法输出，并从同一冻结队列顺序补入 5 条合法输出。B0 不把 v15 的 H0 Stop
改写为 Go，也不把 v16 rescue 追认为预注册生成实验。

B0 不执行生成、重分句搜索、provider、攻击或 exact certificate。B0 Go
只允许另立 B1 协议；runner 不得自动启动 B1。

## 2. 冻结父证据

| 输入 | bytes | SHA256 |
|---|---:|---|
| v16 protocol | 4,870 | `0449b363abff408007de8e6024c2d147b5aa586c00ad8b19a8b519e080c41cfe` |
| v16 G1R contract | 2,879 | `c8344700cf6c420bfb4cbe0fe6fb4870febf70aa772a5c328d5ecfba5dfe3fe9` |
| v16 G1R result | 13,959 | `4ecf7f92aaf6bd554d6d3a50da41edb7ae60bb69ebbe69cc4886e5f69134d146` |
| v16 H0 result | 7,004 | `9fa13f542414a29734b367d0e73a04675ad212e8980aa7b1fafdc00468cdf5b4` |
| v16 combined positive identities | 351,993 | `cae59db1b40d8c9e14bb95f88999ef29639cde0a89f7baddfa41504b3e992598` |
| v12 source identities | 1,426,865 | `ebc1b60759008bc97e0701eef7ba35baa5df35ba8fb1d7c4d8141fcf7ff9cceb` |
| v12 sealed source rows | 10,537,171 | `8a65987196c14fab5eb2d0bf5ff7ec23b4748607b32e076e8fbcc2595efa18b3` |
| v15 sealed generation checkpoint | 5,329,796 | `b60bfdb8d84e358dca049f73a681609e23991c05e1f2327f1038c5d5e11d9404` |
| v16 sealed supplement checkpoint | 18,058 | `81bb32e33629b71dbfb4ac93a930c1eaeaa294387d938597106fa9aee0a693ba` |
| v16 H0 auditor | 29,055 | `008b4a65fa73f706f0157f3973cb610bcd7e6bb422901b27769b8ccfb59d97f6` |

H0 必须保持 `status=go`、`h0_identity_freeze=go`、
`b0_detector_health=authorized_to_freeze_protocol`、combined positive
`995+5=1000`，且所有 identity overlap 为 0。H0 中 detector、score、
resegmentation 和 certificate 调用必须全为 0。

## 3. 固定 cohort 与正文映射

| cohort | 数量 | 公开顺序 | sealed 正文来源 |
|---|---:|---|---|
| `calibration_null` | 1,000 | v12 `cohort_index=0..999` | v12 sealed source rows |
| `independent_test_null` | 1,000 | v12 `cohort_index=0..999` | v12 sealed source rows |
| `positive` | 1,000 | v16 `positive_index=0..999` | v15 checkpoint 995 + v16 checkpoint 5 |

每个 null 通过 `allocation_index`、cohort、cohort index 和 raw SHA 唯一映射。
每个 positive 通过 combined manifest 的 `origin`、`origin_index`、
`attempt_index` 和 output raw SHA 唯一映射。v15 正文只允许取 995 条
`origin=v15_retained`；v16 正文只允许取 5 条
`origin=v16_supplement`。不得读取其他 attempt 的 score，不得按正文内容、
长度、prefix 类型或任何结果重排、排除、替换或补样。

sealed 输入和 B0 checkpoint 必须为 mode `0600`。公开产物只包含 identity、
结构统计、region/hit digest 和 score，不包含原文、prompt 或生成文本。

## 4. 固定 detector

| 项 | 固定值 |
|---|---|
| SemStamp revision | `97db73d11fd80f376a02b0a604d500627622f7e6` |
| semstamp-data revision | `bd6e948de2a6fc30f7670dfad347c2b79e252687` |
| SBERT model revision | `a77dce8530e100ac1101981e4be390546c1cb282` |
| SBERT config SHA256 | `77d80f1542b994cb16f9b9dadd34e04e6ab7a0f79ca201ce309f3d7cf1c82b97` |
| SBERT weight SHA256 | `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee` |
| NLTK | `3.8.1` |
| device / arithmetic | `cuda:0` / FP32 |
| embedding batch size | `64` |
| `lsh_dim` / `lambda` | `3` / `0.25` |
| random projection seed | `1234` |
| relation SHA256 | `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1` |

官方源码 SHA256 固定为：

- `sbert_lsh_model.py`:
  `5e8735e0bd2b8530035b1a9b7951c5f1b002ab875bb706066be5b5925896963a`
- `sampling_lsh_utils.py`:
  `5fe536616f8d4845cd7d19eddc622b055380dd9364499ce03d4e0b6a5dde2a65`
- `detection_utils.py`:
  `2ab984bc838cb36db5213398dcd162ddc6625500d9d52eb2cff813f74bb2d9cd`

每篇正文用 NLTK 原始句界得到 `u>=2` 个单位，并用固定 MPNet tokenizer
复算每单位原生 token 数，要求最大值 `<=512` 且与公开 manifest 完全一致。
官方 SBERT 把单位映射到 region `r in {0,...,7}`。对 `m=u-1` 条相邻边，
命中数为 `G`，分数固定为：

$$
D=\frac{G-0.25m}{\sqrt{m\cdot0.25\cdot0.75}}.
$$

每篇只做一次 embedding。得到 region 后，必须同时：

1. 由官方 `detect_lsh` 对只读 replay model 计算 official score，并断言恰好
   消费全部 region；
2. 由冻结 relation table 直接计算 hit 和 direct score；
3. 要求 official 与 direct score 的 Python float 精确相等。

## 5. 执行阶段

### B0-P0 只读预检

P0 必须在不 import detector 源码、不加载 SBERT 权重、不计算 region/score
的进程中：

1. 校验协议、合同、runner、测试、父证据、官方源码、模型和 sealed 文件
   SHA/bytes/mode；
2. 逐 identity 映射全部 3,000 条正文，复算 UTF-8 raw SHA、句界、unit
   count 和 native token 上限；
3. 验证 cohort 数量、顺序、唯一性和零交集；
4. 原子输出公开 `B0_PLAN.jsonl` 与 `P0_READINESS.json`；
5. 证明 detector import/load/score、生成、resegmentation 和 certificate
   调用均为 0。

P0 失败即 Stop，禁止进入 P1。

### B0-P1 detector health

1. 单个冻结进程只加载一次官方 SBERT；
2. 按 `calibration_null -> independent_test_null -> positive` 顺序完成 replay
   0，再按同一顺序完成 replay 1；
3. 每篇完成后原子写入 mode `0600` sealed checkpoint；heartbeat 只公开
   replay、进度、耗时和资源；
4. replay 1 的 regions、hits、official/direct score 和完整公开行必须与
   replay 0 逐字节一致；
5. 两次 3,000-row replay 完成前禁止计算或输出阈值、FPR、TPR 或分布；
6. 基础设施中断只允许从同一合同、runner、plan 和 checkpoint 恢复；
7. 任一正文、结构、非有限值、官方/direct 或 replay 漂移立即 Stop，不得
   排除、替换、补样或修改参数。

## 6. 固定统计门

目标 FPR 固定为 `alpha=0.05`。将 1,000 个 calibration score 升序排列：

$$
r=\left\lceil(1001(1-0.05)\right\rceil=951,\qquad
\tau=D_{(951)}.
$$

所有检测严格使用 `D>tau`。B0 Go 必须同时满足：

1. independent-test null 单侧 CP95 FPR upper `<=0.08`，即最多
   `65/1000` 个 strict exceedance；
2. positive raw TPR `>=0.80`；
3. positive 单侧 CP95 lower `>0.75`；
4. 两次全量 replay 完全一致；
5. official/direct score 最大误差精确为 `0`；
6. 样本排除、补样、non-finite score、identity/结构漂移均为 0；
7. 峰值 GPU 显存 `<80%`，运行前可用磁盘 `>=5 GiB`。

AUROC、分位数、threshold ties、origin 与 unit-count 分层只允许作为诊断，
不得参与裁决或修改阈值。统计口径固定为单侧 CP95；不得回写为 B1 的
97.5% certificate 多重门。

## 7. 终态与门禁

终态至少封存：P0 readiness、公开 plan、两次公开 replay rows、B0 result、
结论、sealed checkpoint SHA/bytes/path、runner/合同/环境/模型/官方源码
身份、峰值 VRAM 和调用 attestation。

任一门失败均裁为 `b0_stop_without_certificate`。B0 Go 只表示 detector
health 通过，并把 B1 状态写为 `authorized_to_freeze_separate_protocol`；
不得声称已获得重分句鲁棒性或 exact certificate。
