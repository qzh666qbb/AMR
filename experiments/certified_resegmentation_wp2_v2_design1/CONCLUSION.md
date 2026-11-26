# Certified Resegmentation WP2-v2 设计审计结论

日期：2026-09-22

## 裁决

**Stop / No-Go for the frozen WP2-v2 primary candidate.**

唯一主候选 `V2_LOSSLESS_NATIVE_512` 在 SemStamp positive 上为 `0/1000`
eligible，未达到冻结的 `>=200` 门。按协议，本轮不进入 lossless adapter、
sparse DP、detector、gamma、certificate 或 FPR/TPR 阶段；WP2-v1 的
Stop 结论也不变。

SimMark 的全部主资格门通过，但统一双系统规则要求两系统同时通过，不能只
保留成功系统。

## 冻结候选结果

表内顺序为 detector-fit / calibration / test / positive。

### SemStamp

| 候选 | Eligible | 裁决 |
|---|---:|---|
| `V1_STRICT_5_35` | 54 / 100 / 119 / 102 | 复现 v1 资格数，Fail |
| `W_LOSSLESS_5_35` | 54 / 100 / 119 / 0 | Fail |
| `L_STRICT_NATIVE_512` | 200 / 400 / 400 / 234 | 诊断候选通过，但非主候选 |
| `V2_LOSSLESS_NATIVE_512` | 200 / 400 / 400 / 0 | **主候选 Fail** |

### SimMark

| 候选 | Eligible | 裁决 |
|---|---:|---|
| `V1_STRICT_5_35` | 63 / 113 / 96 / 129 | 复现 v1 资格数，Fail |
| `W_LOSSLESS_5_35` | 63 / 113 / 96 / 129 | Fail |
| `L_STRICT_NATIVE_512` | 200 / 400 / 400 / 1,000 | 诊断候选通过 |
| `V2_LOSSLESS_NATIVE_512` | 200 / 400 / 400 / 1,000 | 主候选单系统通过 |

`L_STRICT_NATIVE_512` 是预先列出的正交归因候选，但协议明确禁止在主候选
失败后替换主规则。它只能说明“移除人为 `5--35` 门、继续排除不满足 strict
P0 的 list”具有新的 score-blind 可行性，不能授权本轮继续。

## 失败归因

两套 tokenizer 的冻结上下文均为 512 tokens。全部可解析 P0 都低于原生
上限：

| 系统 / cohort | fit max | calibration max | test max | positive max |
|---|---:|---:|---:|---:|
| SemStamp MPNet | 135 | 221 | 168 | 326 |
| SimMark T5 + instruction | 204 | 161 | 167 | 420 |

因此主候选失败不是 tokenizer context 问题。

SemStamp positive 的直接原因是：

- 999 篇至少有一个相邻 list unit 边界在原始字节中没有 whitespace；
- 1 篇含 atomless unit；
- 按冻结的 list-byte-lossless 合同，前一类边界被移除时会把相邻 atom
  直接粘连，因此不能静默插入 ASCII space 后继续。

这个条件对 SemStamp positive 是结构性全灭，不是阈值附近的小样本波动。
若把 list 的结构边界解释成可渲染的虚拟 space，则属于新的表示合同，必须
另行版本化，不能回写本轮协议。

## 复杂度边界

即使忽略主资格失败，现有 eager `build_pair_scores` 也不能直接用于
native-context lattice：

- 单篇最大 eager adjacent-pair key 上界为
  `474,096,062,440`；
- SemStamp fit/calibration/test 中分别有 35/75/59 篇主候选身份超过冻结的
  50,000,000 key 工程门；
- SimMark 对应为 25/69/87 篇；
- 单篇 `k=3` 未施加 native-token span 门的 threat-set 上界最高为
  `39,353,742,686,409,367,909`。

任何后续新协议都必须先实现并证明 radius-aware sparse/lazy pair scoring，
不能直接把 atom 上限从 35 改为 512 或全文长度。

## 可重复性与边界

两系统均执行第二次独立重放：

- 各 2,000 行 row manifest 逐字节一致；
- summary 移除输出文件名后逐项一致；
- 54 项 certified-resegmentation 相关测试全部通过；
- model load、detector call、detector score read、generation 和 provider/API
  调用均为 `0`；
- tokenizer 各离线加载一次，固定文件 SHA 已写入系统 summary；
- 产物不含正文。

关键 SHA256：

- 冻结协议：
  `0b9ed7d0d9538e387ad9696b2e2ac75a37f2bbf41951d1c72ddee0f8e62444a7`
- 审计脚本：
  `cbc8f48e0d8bb1557a643aa9009f1e6b77932a9a2a5729c3d3fd751fe9100bee`
- SemStamp summary：
  `604d375ca72a6dd1a0bbf64e7b174154d8b4be2ff897f260e3e6ff8a847c6600`
- SemStamp rows：
  `6d39837e0ad5538e19c756d0f0323e3ad79556b3b245295a7588cd8e9e138484`
- SimMark summary：
  `59d1498b71270d112c92a3dd39d8f86ee11168862ead5bc810ac3335d965438b`
- SimMark rows：
  `b0f0c98e7931ff1f1041231a8fe19f03754f358d3606de994d0d7107ed738cc9`
- 远端六项 manifest：
  `9b23195e29d6c514e52b48b224bb4f107926275fdfb51b2ad5f7da5f9db24f98`

## 后续边界

本轮没有解锁任何模型阶段。若继续，只能新建 WP2-v3 readiness，并在读取
detector 分数前明确二选一：

1. 采用已预列但未获主候选资格的 `STRICT_NATIVE_512`，接受 SemStamp
   positive 的大幅 score-blind attrition；
2. 为 list 结构边界定义虚拟 separator，但承认它不再是原始 whitespace
   byte-lossless 合同。

两条路线都必须先经过论文主张、选择偏差和 sparse-DP 工程门审计，不能把
本轮诊断候选直接当作 Go。
