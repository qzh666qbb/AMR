# WP2-v13 H0 Identity Freeze Preparation

日期：2026-09-25

状态：**审计实现已准备；H0 执行仍须等待 G1 Go。**

## 1. 冻结实现

| 文件 | SHA256 |
|---|---|
| `scripts/audit_certified_resegmentation_wp2_v13_h0.py` | `ec5a54b2d51a3f79d8808fb6b0e92c99fbffd18a3e4fc3d7fa1ee72947db7396` |
| `scripts/test_audit_certified_resegmentation_wp2_v13_h0.py` | `4d191c3912b64b38efe479e144cb67e5a72374b927d0cbdaec5a5f500db05f64` |

本地和远端合成终态测试均为 `7/7` 通过；既有 G1 runner 测试仍为
`6/6` 通过。远端文件 SHA 与本地逐字节一致。

## 2. 执行边界

H0 runner 只允许消费：

- 终态 `G1_RESULT.json`；
- 终态 `POSITIVE_IDENTITIES.jsonl`；
- v13 source identity manifest；
- v12 source identity manifest 及其中两组 null cohort；
- v12 A1 smoke output identity；
- 历史 SemStamp/SimMark identity manifest；
- sealed checkpoint 的文件 SHA、字节数和相对路径。

runner 会计算 sealed checkpoint 的文件 SHA，但不会解析其 JSON 内容，也不会
复制其中原文。它不导入 detector、PyTorch、Transformers、SemStamp provider
或 certificate 实现。

## 3. Go/Stop 检查

H0 仅在以下条件全部成立时输出 Go：

1. G1 为 `target_eligible_reached` 的 Go 终态；
2. 1,000 条 positive 与 G1 eligible attempt 逐行一致且 identity 唯一；
3. attempt 顺序与 G0 的 1,600 条固定 source 队列前缀一致；
4. G1 failure summary、资源门和 score-blind attestation 一致；
5. positive 与 v13/v12 全部 source、v12 两组 null、历史 identity、
   v12 smoke output、G1 失败 output 的交集均为 0；
6. 公开结果中不存在 source、prompt 或 generated raw text。

任一结构、SHA 或终态合同不一致时直接报错；任一身份交集非零时 H0 输出
Stop。无论结果如何，H0 都不授权 B1。只有 H0 Go 才允许另立并冻结 B0
detector-health 协议。

## 4. 当前门禁

G1 仍由 Supervisor 运行。`G1_RESULT.json` 和
`POSITIVE_IDENTITIES.jsonl` 尚未生成，因此禁止执行 H0 runner。不得用
partial checkpoint、heartbeat 或当前成功率预判 H0。
