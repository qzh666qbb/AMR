# WP2-v15 H0 Stop

日期：2026-09-30

裁决：**Stop。v15 positive cohort 不得进入 B0/B1。**

## 1. G1 终态

远端 v15 G1 正常退出并自报 Go：

- 1,111 attempts；
- 1,000 条 claimed eligible；
- 111 条 `invalid_or_short_p0`；
- 372/372 causal-prefix 全部可接受；
- `exact=93`、`patch_explained_divergence=156`、
  `cumulative_shift_only=123`、`unexplained_divergence=0`；
- detector、score、resegmentation 和 certificate 调用均为 0。

这证明 bounded generation 已终止且 causal-prefix 门通过，但不覆盖 H0 对
positive cohort 的独立结构复算。

## 2. H0 拒绝

冻结 H0 runner/test SHA 分别为：

- `01ec7d4208dda55550b575db57cc0f521f6afb7f72c026756ea31f0306c7ba3f`；
- `9c5c3069f689ec5937e2174e27acb7ee9777b7da275ae7d6b857c1232c6cc843`。

本地和远端测试均为 `11/11`。H0 使用三项终态 SHA 执行后，在公开 G1 行
复算阶段抛出：

```text
ValueError: eligible G1 output fails P0 structure
```

`H0_RESULT.json` 未生成。sealed checkpoint 仅计算 SHA 和字节数，未解析
正文。

## 3. 根因

公开证据中有 5 条 G1 eligible row 同时满足：

- `output_equals_prompt=true`；
- `terminated_with_empty_generation=true`；
- `accepted_segments=0`；
- `exclusion_codes=[]`。

| attempt | positive index | unit count | max native tokens |
|---:|---:|---:|---:|
| 8 | 7 | 3 | 49 |
| 561 | 504 | 2 | 27 |
| 823 | 745 | 5 | 33 |
| 834 | 756 | 2 | 32 |
| 912 | 829 | 4 | 22 |

继承的 `validate_output` 会记录 `output_equals_prompt`，但只用单位数、token
上限和 identity 集合产生 exclusion code。当 prompt 本身含至少两个合法单位
时，空 continuation 返回的 prompt-only 文本因此被错误计为 eligible。

现有单元测试只覆盖了单句 prompt-only，它因 `unit_count<2` 被间接拒绝，没有
覆盖多句 prompt-only。

该行为违反 v13 冻结协议第 8 节“不得把 prompt-only 输出视为 positive”，
且 v15 明确逐字继承 generation/P0 资格参数。H0 的拒绝是预注册检查，不是
结果后新增门。

## 4. 门禁

- 不删除这 5 条后补样；
- 不从 attempt 1111 继续凑数；
- 不修改冻结 G1/H0 后重写本次裁决；
- 不加载 detector，不执行 B0/B1；
- v15 全部公开终态和 sealed checkpoint 原样保留。

若继续研究，只能另立独立后继协议：在首次生成前把
`output_equals_prompt` 明确加入 exclusion code，从 attempt 0 使用新
checkpoint 全量重跑，并增加多句 prompt-only 回归测试。

机器可读证据见 `H0_STOP.json`。
