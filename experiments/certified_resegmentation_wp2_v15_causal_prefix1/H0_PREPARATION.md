# WP2-v15 H0 Identity Freeze Preparation

日期：2026-09-28

状态：**实现与测试已冻结；G1 Go 前禁止执行 H0。**

## 1. 冻结实现

| 文件 | SHA256 |
|---|---|
| `scripts/audit_certified_resegmentation_wp2_v15_h0.py` | `01ec7d4208dda55550b575db57cc0f521f6afb7f72c026756ea31f0306c7ba3f` |
| `scripts/test_audit_certified_resegmentation_wp2_v15_h0.py` | `9c5c3069f689ec5937e2174e27acb7ee9777b7da275ae7d6b857c1232c6cc843` |

2026-09-28 使用同一冻结文件执行：

- 本地合成终态测试：`11/11` 通过；
- 远端正式主机测试：`11/11` 通过；
- 远端 runner/test SHA 与本地逐字节一致；
- 测试不加载 generator、embedder、detector 或 certificate。

测试覆盖合法 Go 终态、patch-explained 前缀差异、unexplained 差异、
causal digest 漂移、source 顺序漂移、sampling cap 违规、重复 positive、
历史身份重叠、公开原文字段和非终态输入。

## 2. 输入边界

H0 只允许消费：

- v15 冻结 protocol、G1 contract、runner 和 bounded sampler；
- v13 G0 readiness、1,600 条 source identity 和 372 条 committed prefix；
- v13/v14 公开 Stop 证据及 v14 公开终态；
- v12 source identity、A1 smoke result 和历史 SemStamp/SimMark identity；
- v15 终态 `G1_RESULT.json` 与 `POSITIVE_IDENTITIES.jsonl`；
- v15 sealed checkpoint 的终态 SHA256、字节数和相对路径。

H0 会顺序读取并重算全部公开 G1 attempt、positive manifest 和
causal-prefix evidence。对 v15 sealed checkpoint 只计算文件 SHA 和字节数，
不解析 JSON、不读取字段、不复制原文。v13/v14 sealed checkpoint 不作为输入。

## 3. Go/Stop 检查

H0 仅在以下条件全部成立时输出 Go：

1. G1 为 `target_eligible_reached` 的 Go 终态，恰有 1,000 条 eligible；
2. G1、positive 和 sealed checkpoint 的三个终态 SHA 与命令行参数一致；
3. 公开 attempt 严格对应 G0 source 前缀，positive 与 eligible attempt
   逐行一致且所有 output identity 唯一；
4. 372/372 causal-prefix row 均由 H0 独立重算，且
   `unexplained_divergence=0`；
5. bounded sampling 汇总、failure summary、资源门和 score-blind
   attestation 全部可由公开证据复算；
6. positive 与 v15/v12 source、两组 null、历史 identity、v12 smoke
   output、G1 failed output 的交集均为 0；
7. 公开 G1 和 positive 中不存在 source、prompt 或 generated raw text。

结构、SHA、因果证据或终态合同不一致时直接报错；身份交集非零时输出 Stop。
无论 H0 结果如何，B1 都保持 Stop。只有 H0 Go 才允许把
`B0_DRAFT_NOT_AUTHORIZED.md` 改写为独立冻结协议。

## 4. 当前门禁

v15 G1 正由独立 Supervisor 从 attempt 0 运行。当前不得：

- 用 heartbeat 或 partial checkpoint 代替终态文件；
- 为 H0 预填或猜测三个终态 SHA；
- 解析运行中的 sealed checkpoint；
- 运行 H0、加载 detector、计算 score 或调用 certificate。

终态后的唯一执行步骤见 `H0_EXECUTION_RUNBOOK.md`。
