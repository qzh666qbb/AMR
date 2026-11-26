# SemStamp Certified Defense v2 - WP1 Threat-Model Protocol

版本：v1.0  
日期：2026-10-08  
状态：**冻结；仅授权纯 CPU 定义审计、renderer 测试和 2x3,000
model-free replay。**

## 1. 版本身份

本工作包是独立项目版本 `semstamp_certified_defense_v2` 的 WP1，不是 v1
WP3 补跑。v1 终态保持 `WP3_HEALTH_STOP`，其 42 条失败样本不得删除、替换
或改写。

v2 只修改 atomization：

- 先冻结 raw UTF-8 bytes；
- 调用冻结 NLTK `3.8.1` 并顺序 exact alignment；
- 从 Unicode `\S+` maximal lexical spans 出发；
- 在所有 NLTK unit start/end code-point offset 处细化 lexical span；
- refined atoms、原始 NLTK boundaries 和全部 refined-atom gaps 随后冻结。

操作预算、variable-`N` score、半径特异校准和证书主张不在本 WP1 中计算。

## 2. 允许执行

本协议只允许：

1. 静态定义审计；
2. 新 renderer 的纯 CPU 单元测试；
3. 对冻结 v17 三个 cohort 共 3,000 条正文做两次 model-free replay；
4. 独立 auditor 重新 materialize 正文并复算全部 row；
5. 生成不含正文的结构证据、裁决和 SHA256 清单。

禁止：

- import SemStamp detector；
- 加载 SBERT 或 MPNet 模型；
- 调用 GPU；
- 计算 region、hit、score、threshold 或 certificate；
- 生成文本；
- 读取 outcome 后删除、补充或修改样本；
- 自动启动 WP2 或 WP3。

## 3. 冻结输入

cohort、顺序和 raw identity 继承经审计的 v17 B0：

| cohort | 数量 | 顺序 |
|---|---:|---|
| `calibration_null` | 1,000 | `cohort_index=0..999` |
| `independent_test_null` | 1,000 | `cohort_index=0..999` |
| `positive` | 1,000 | `cohort_index=0..999` |

所有输入由 `INPUT_MANIFEST.sha256` 与 `CONTRACT.json` 双重绑定。sealed
正文保持 mode `0600`，公开 artifacts 禁止包含正文、prompt 或生成文本。

原分句器冻结为：

- package：NLTK `3.8.1`；
- entrypoint：English `sent_tokenize`；
- Punkt payload SHA256：写入冻结合同并在每次 replay 核验；
- alignment：从前一 unit 终点开始选择第一个 exact match。

## 4. Renderer 硬不变量

每条输入必须同时满足：

1. strict UTF-8 decode，禁止 normalization、trim 和换行转换；
2. NLTK unit 逐个、按顺序 exact alignment；
3. 被跳过的前缀、unit 间和尾部内容只能是 Unicode whitespace；
4. 每个 refined atom 是某个原 `\S+` lexical span 的非空连续子串；
5. refinement cut 只能来自 NLTK unit start/end；
6. 每个 NLTK unit start/end 都落在 refined-atom 边界；
7. 每个非空 atom gap 都是原始 whitespace；
8. 每个零字节 atom gap 都必须属于原始边界集合 $B_0$；
9. `render(B0)` 与 NLTK units 逐字符串、逐 UTF-8 byte 相等；
10. outer gaps、rendered units 和 selected gaps 可逐字节重建 raw bytes；
11. topology construction 的 score access count 为 `0`。

候选边界全集是全部 internal refined-atom gaps。空 gap 不被排除，但由于硬
不变量，它只能是 NLTK 原始边界；后续 deletion 可删除它，不能凭空创建新的
零字节插入位置。

## 5. 双重重放

replay 0 与 replay 1 必须由两个独立进程执行。每次均重新：

1. 校验 protocol、contract、代码与输入 SHA；
2. materialize 全部 3,000 条正文；
3. 调用冻结 NLTK；
4. 构建 refined atoms、$B_0$ 和公开 digest；
5. 验证 unit exactness 与 byte reconstruction。

两个 `P0_RENDERER_ROWS_REPLAY*.jsonl` 必须逐字节相等。时间字段不得写入
逐行 replay，以免掩盖非确定性。

## 6. WP1 Go 门

WP1 Go 必须全部满足：

1. 两次 replay 均覆盖固定 `3,000/3,000`，三个 cohort 各 1,000；
2. raw identity 与 v17 plan 全部一致；
3. NLTK unit count 与 v17 plan 全部一致；
4. `3,000/3,000` 的原始 NLTK unit 可由 refined atoms exact render；
5. `3,000/3,000` 的 raw bytes 可 exact reconstruct；
6. 每个零字节 gap 都属于 $B_0$；
7. v1 的 42 个失败 plan index 全部保留，并在 v2 中通过；
8. replay 0 与 replay 1 逐字节一致；
9. 独立 auditor 对 3,000 条逐行复算完全一致；
10. detector/model/score/certificate/generation/GPU 调用均为 `0`；
11. 公开 artifacts 不含 raw text。

任一门失败即 `WP1_DEFINITION_STOP`。不得删样、调分句器、修改 refinement
规则或在同一冻结版本中放宽门。

## 7. 终态

- `WP1_GO_FOR_WP2_DESIGN`
- `WP1_DEFINITION_STOP`
- `WP1_INVALID_OR_INCOMPLETE`

Go 只允许另行冻结 v2 WP2 correctness protocol。它不继承 v1 WP2 的算法
Go，不授权模型、GPU、detector health 或 certificate 实验。
