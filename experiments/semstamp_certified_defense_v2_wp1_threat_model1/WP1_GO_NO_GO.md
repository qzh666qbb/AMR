# SemStamp Certified Defense v2 - WP1 裁决

日期：2026-10-08  
终态：**WP1_GO_FOR_WP2_DESIGN**

## 1. 裁决

v2 refined-atom threat model 通过定义与全量 renderer 审计，允许另行冻结并
执行纯 CPU WP2 correctness。

该 Go 只证明：

> 冻结 NLTK 原句界可作为 score-blind refinement cuts，使全部 v17
> detector units 在固定 raw UTF-8 bytes 上具有精确的 refined-atom 表示。

它不证明 variable-`N` 实现已适配新 topology，不授权模型、GPU、detector
score、certificate、FPR/TPR 或文本生成。

## 2. 全量结果

| 项目 | 结果 |
|---|---:|
| 固定输入 | 3,000 |
| calibration/test/positive | 1,000 / 1,000 / 1,000 |
| renderer 成功 | 3,000 / 3,000 |
| raw-byte reconstruction | 3,000 / 3,000 |
| v1 失败样本保留 | 42 / 42 |
| v1 失败样本修复 | 42 / 42 |
| 发生 refinement 的样本 | 42 |
| lexical spans | 1,009,282 |
| refined atoms | 1,009,341 |
| 新增 refinement cuts | 59 |
| 零字节 gaps | 59，全部属于 $B_0$ |
| replay | 2 次，逐字节一致 |
| 独立 auditor | Go |

两个 replay 的 row 文件 SHA256 均为：

```text
e93264866ceacebcba7883d4b2597d015fce7d08ca6ef5ff2c7570f110f46751
```

## 3. 独立审计

auditor 不导入新 renderer，独立实现：

1. raw input materialization；
2. NLTK `3.8.1` exact alignment；
3. lexical span 与 refinement cut 构造；
4. atom、gap、$B_0$、topology 和 reconstruction digest；
5. v1 旧规则失败位置复算。

审计确认：

- 旧规则失败索引仍精确为 42 条；
- 这 42 条在 v2 均通过；
- 3,000 行公开 row 与独立复算逐字节一致；
- 59 个空 gap 全部是原始 $B_0$ 边界；
- detector、model、score、certificate、generation 和 GPU 调用均为 0；
- 公开 JSON/JSONL 未包含 raw text。

## 4. 解释

v2 修复的是 carrier representation 的完备性，不是通过删样或缩小 threat
set 绕过 v1 Stop。与 v1 相比：

- raw bytes、NLTK units、cohort 和分母不变；
- 只在 NLTK endpoint 落入 `\S+` 内部时拆分 lexical span；
- candidate universe 仍是全部 internal atom gaps；
- 新增的零字节 gap 只能是 $B_0$，因此规则可机械审计。

## 5. 下一步硬门

WP2 必须在 refined topology 上重新完成：

- systematic combinations oracle；
- random oracle；
- fixed-`N` reduction；
- 零字节 gap 的 identity/deletion/relocation 对抗例；
- canonical witness、cross-$m$ tie、strict tie 与半径单调性；
- 双重重放与独立审计。

v1 WP2 的 5,000 + 2,000 + 1,000 结果只作为 regression reference，不能
直接继承为 v2 Algorithm Go。
