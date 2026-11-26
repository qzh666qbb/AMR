# Certified Resegmentation WP2a Adapter Preflight Protocol

日期：2026-09-22

状态：**仅执行零模型、零数据 payload 的 adapter/cohort 合同预检；不授权
真实 WP2。**

本预检解决 readiness 审计中可以在当前主机离线完成的两个工程缺口：

1. 把字符串或 unit list 一次性冻结为 canonical atom tape，之后候选划分只
   以 unit list 进入 scorer；
2. 在读取 detector score 前完成 null 去重、positive overlap 排除和稳定的
   `20%/40%/remainder` cohort 分配。

本轮只使用人工构造文本和纯函数合成分数。没有读取官方 Arrow、加载模型或
调用 SemStamp/SimMark detector。

## 1. Canonical adapter

实现文件：
`scripts/certified_resegmentation_wp2_adapter.py`。

### 1.1 原始字段

- 字符串字段必须提供注入式 sentence splitter，且恰好调用一次；
- list 字段原样复制元素，不调用 splitter；
- splitter 必须返回 `list[str]`；
- 每个 unit 必须非空、等于自身 `.strip()` 且至少包含一个 `\S+` atom；
- tuple、空 partition、非字符串元素和带边缘空白的 unit 全部 fail closed。

字符串 raw hash 是原始 UTF-8 bytes 的 SHA256。list 使用
`0xff || "WP2-LIST" || 0x00 || canonical_JSON_UTF8` 的类型域，避免字符串
和 list 的序列化身份混淆。

### 1.2 Tape、atom 与边界

冻结：

```text
canonical_tape = " ".join(P0)
```

atom 是 tape 上 maximal non-whitespace span。候选 unit `[i,j)` 直接取首尾
atom 覆盖的原始 tape substring；不改标点、大小写或内部空白。原边界是每个
原 unit 的累计 atom 数。

构造时必须验证：

```text
render_partition(original_boundaries) == tuple(P0)
```

任意候选边界必须是严格递增的内部 atom gap。

### 1.3 Detector 侧字符串

- SemStamp：所有 unit 原样传给 scorer；
- SimMark：文档首 unit 原样，所有后续 unit 前增加一个 ASCII space；
- prefix 状态只由候选 span 起点是否为 `0` 决定。

`build_document_pair_scores` 将文本 pair scorer 映射为现有
`build_pair_scores` 的 `q(h,i,j)`；`build_document_pairwise_problem` 再构造
现有 `PairwiseCertificateProblem`。adapter 不导入 NLTK、torch、
sentence-transformers 或任何 detector。

## 2. Stable cohort split

每条记录至少冻结：

- `system_id`；
- `data_revision`；
- `row_index`；
- raw field type；
- raw SHA256；
- 可选 source repository 和 relative path。

仅接受小写 `semstamp` 或 `simmark`。同一调用中的 system 和 data revision
必须一致。

null 先按 raw SHA256 去重；若重复，按 row index、repository、path、field
type 和 hash 的字典序选择唯一代表。positive 与去重后 null 的 raw hash
碰撞时，保留 null，positive 进入 `positive_overlap_excluded`。

对唯一 null 计算：

```text
H = SHA256(
    UTF8(system_id)
    || UTF8(data_revision)
    || ASCII(decimal(row_index))
    || ASCII(raw_text_sha256)
)
```

按 `H`、row index 和完整身份键排序。设唯一 null 数为 $n$，默认：

$$
n_{\rm fit}=\lfloor0.2n\rfloor,\qquad
n_{\rm cal}=\lfloor0.4n\rfloor,
$$

其余全部进入 independent test。输入顺序不得改变结果。比例必须有限、位于
`[0,1]` 且前两段之和不超过 1。

## 3. 离线验证

固定 seed：

- cohort permutation：`20260922`；
- pairwise integration：`22092026`。

验证项：

1. 字符串恰好一次分句、list 绕过分句器；
2. Unicode、tab、内部空白、标点和任意候选跨度原样保留；
3. SemStamp 无 prefix、SimMark non-first 单 ASCII-space prefix；
4. string/list raw hash 类型域隔离；
5. 103 个唯一 null、7 个重复 null 和 6 个 positive 的稳定划分；
6. SemStamp/SimMark 各 250 个合成文本 scorer 实例；
7. 每个实例 exact edge-state DP 对照独立 brute-force oracle；
8. 每个实例 `k=0` 对照 direct-P0 文本 pair score；
9. 最坏 witness 重新 render 和重新计分；
10. 非法 splitter、unit、边界、system、比例、cohort identity 和非有限 score
    均 fail closed。

通过标准：

- 500 个 DP/oracle certified score 最大绝对误差 `<=1e-12`；
- move histogram 和 threat-set size 逐实例一致；
- 500 个 direct-P0 `k=0` score 最大绝对误差 `<=1e-12`；
- witness 最大复算误差 `<=1e-12`；
- cohort 分配精确为 `20/41/42`；
- 调换输入顺序后完整 `CohortSplit` 不变。

## 4. 明确排除

本预检不能证明：

- NLTK 3.8.1/3.9.1 对真实字段的分句结果；
- 官方 SemStamp region/mask/hit/z-score 等价；
- 官方 SimMark embedding/cosine/soft-count/z-score 等价；
- Arrow schema、row count、重复率、跨 cohort overlap 或 eligible 数量；
- 真实 null FPR、positive TPR、certificate non-vacuity；
- CUDA、依赖 lock、许可或资源门已经解决。

因此 readiness 协议第 3.3 节的官方入口 `k=0` 等价门仍未执行。只有对应
payload、环境和 detector 执行获得单独授权后，才可将本 adapter 接到冻结
官方 core。

## 5. 调用边界

本轮固定为：

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`
- 网络访问：`0`
