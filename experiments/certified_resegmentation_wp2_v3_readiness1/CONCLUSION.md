# Certified Resegmentation WP2-v3 Readiness 结论

日期：2026-09-22

## 裁决

**Stop / No-Go for the current WP2-v3 sparse implementation.**

`STRUCTURAL_SEPARATOR_NATIVE_512` 同时通过两系统的 score-blind 资格门，
typed-list adapter 和 sparse DP 也通过小规模 exactness 门；但最大真实结构
`n=14,169, m=845, k=3` 在两套环境中都触发 70 秒硬超时，未通过冻结的
`<=60s` 工程门。

按协议，本轮不加载模型、不运行 detector、SimMark gamma、certificate、
FPR/TPR 或 non-vacuity。WP2-v1、v2 的历史 Stop 结论不变。

## v3 合同

v3 明确使用了 v2 的 score-blind 文本统计，因此是 v2 后制定的探索性新合同，
不是回写的预注册。

主路线把官方 `list[str]` 的元素边界表示成一个 virtual ASCII-space
structural separator：

- `k=0` 时 separator 不进入任一 unit，原始 list 逐元素、逐字节恢复；
- 原始边界被移除时，separator 才进入合并 unit；
- 新边界只重分配原有 whitespace；
- 所有 `\S+` atom 的字节、身份和顺序保持不变。

因此本合同只能称为 **typed unit-list structural equivalence**，不能称为
raw-string byte equivalence。

## 资格与选择偏差

表内顺序为 detector-fit / calibration / test / positive。

| 系统 | `STRUCTURAL_SEPARATOR_NATIVE_512` | `STRICT_NATIVE_512` |
|---|---:|---:|
| SemStamp | 200 / 400 / 400 / 999 | 200 / 400 / 400 / 234 |
| SimMark | 200 / 400 / 400 / 1,000 | 200 / 400 / 400 / 1,000 |

两系统主资格门全部通过。SemStamp 唯一主候选排除是 1 篇 atomless positive。
strict 对照额外排除 765 篇含 unit 边缘空白的 positive；这证明 strict 路线
存在严重的格式选择偏差，不能作为主分析替代 structural separator。

冻结 tokenizer 的 P0 均未超过 512-token context。本轮另在每系统
fit/calibration/test/positive 各取 atom 数最小的 5 篇，共 20 篇，实际用
typed-list renderer、官方预处理和 tokenizer 构造
`span_allowed(start,end)`：

- 40/40 文档 threat set 非空；
- SemStamp 单篇最多检查 1,593 个 span、21,952 个 unique pair；
- SimMark 单篇最多检查 1,581 个 span、26,960 个 unique pair。

该结果只验证 content-dependent span 合法性已进入 DP，不是模型计时。

## Adapter 与 DP 正确性

固定 seed 的双平台审计完成：

- 5,000 个随机 whitespace/list 布局；
- 19,157 个候选划分；
- `k=0` 原始 unit 逐字节回放全部一致；
- atom 序列、virtual separator 和两系统预处理全部一致；
- 2,646 个系统性和 7,354 个随机 sparse-DP 实例，共 10,000 个；
- 与独立 brute-force oracle 核对 87,531 个 threat-set 成员；
- score 最大误差 `0.0`；
- histogram、threat-set size 和 canonical witness 全部一致。

Mac 与 Linux 输出移除环境和墙钟后，规范化 SHA256 相同：
`c8e342950a747f0927045982d05831d88dc606e2230eb9906b6934caddb03e29`。

因此失败不是 adapter/DP 正确性问题。

## 规模失败

冻结规模门要求最大真实结构在 CPU 上：

- 墙钟 `<=60s`；
- peak RSS `<=4 GiB`；
- unique span `<=2,000,000`；
- unique pair `<=50,000,000`。

实际结果：

| 系统环境 | 结构 | 结果 | 墙钟 | Peak RSS |
|---|---|---|---:|---:|
| SemStamp | `14,169 / 845 / k=3` | 70s hard timeout | 70.0008s | 1,958,612,992 B |
| SimMark | `14,169 / 845 / k=3` | 70s hard timeout | 70.0010s | 1,988,714,496 B |

两次完整重放再次分别在约 70.001 秒超时。由于计算未完成，unique span/pair
终值按 fail-closed 记为未知，不能用部分值宣称通过。RSS 门通过，但墙钟门
确定失败，故 `Algorithm-Ready=false`。

## 可重复性

- 两系统各 2,000 行 row manifest 在第二次运行中逐字节一致；
- summary 移除墙钟、RSS 和输出路径后逐项一致；
- 64 项 certified-resegmentation 相关单元测试全部通过；
- model load、detector call、detector score read、generation 和 provider/API
  调用均为 `0`；
- 所有同步产物均不含正文。

关键 SHA256：

- 冻结协议：
  `377f205d3e053cdbed046b1c07721a57732dc6cb5122f60ec11d225586d0f253`
- v3 adapter/sparse DP：
  `31e89a3be64780ae3d5537fc93ac4715b2ed3a88427fac20b0fe2007831a39d3`
- correctness 脚本：
  `0302a27d425a6b0c029c6f3cf71a36ba8bf6da0c0b5b3701e2d96e45cd200a97`
- system audit 脚本：
  `ea65f33d04890c63288e0a1ce3466219cd845a96aa2a4cc1c855b69c077abd0e`
- Linux correctness：
  `eadbd38123f542c09343fbcf562f4a92661a9e568fecbc42ad5c6e723a406a34`
- SemStamp summary / rows：
  `da2df148276696bcdec52133e87f2855fc596789c05475a08a80e284cf202d55` /
  `fbda89650be020c396df2d4995b4c372069b612890086dc265d0edfe3e1f1218`
- SimMark summary / rows：
  `c2a1374e2f7bb1caf809b6cf2497c9bb18fe6c1d17219399e0e09c7dc3df778f` /
  `cdc7140b774b5dc5f4e1c30c719f3cc65f36f6974190eaea20555f87f09aa668`
- 远端九项 manifest：
  `bb90b8a3d727c4c9fd3ea3c66a534141950fa0a6151bbe25ee5a0572c3713212`

## 后续边界

WP2-v3 不进入模型阶段。若继续，只能新建独立的 v4 算法工程预检，在完全
保持 v3 数据、typed-list 语义、native-token span 门和 `k<=3` threat set
不变的前提下，优化状态表示、layer-local pair cache 或使用编译实现。

不得提高 60 秒门、恢复人工 atom 上限、缩短文档、降低 `k`、只保留
SimMark，或把 70 秒超时解释为接近通过。
