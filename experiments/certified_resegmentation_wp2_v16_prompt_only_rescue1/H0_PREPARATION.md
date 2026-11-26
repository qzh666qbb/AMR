# WP2-v16 H0 Preparation

日期：2026-09-30

状态：**在 G1R 终态产生前冻结 auditor 与测试；终态三项 SHA 产生后作为命令行
输入绑定。**

| Artifact | SHA256 |
|---|---|
| `PROTOCOL.md` | `0449b363abff408007de8e6024c2d147b5aa586c00ad8b19a8b519e080c41cfe` |
| `G1R_CONTRACT.md` | `c8344700cf6c420bfb4cbe0fe6fb4870febf70aa772a5c328d5ecfba5dfe3fe9` |
| G1R runner | `080c847c0cf1168ba05e2b4ebe2a12206cce9b09a98d74c20cebeaf5a48ef927` |
| H0 auditor | `008b4a65fa73f706f0157f3973cb610bcd7e6bb422901b27769b8ccfb59d97f6` |
| H0 tests | `3a4701318a4cfd6e053fa7800cc96c8cd07f7212c8ef6e303a64188cf4958323` |
| v15 H0 auditor dependency | `01ec7d4208dda55550b575db57cc0f521f6afb7f72c026756ea31f0306c7ba3f` |

H0 只允许读取公开 G1R result、公开 supplement manifest 和两个 sealed
checkpoint 的 metadata/SHA；不得解析 sealed 正文。它必须独立验证：

- v15 1000 claimed positives 中恰有 5 条 prompt-only，保留 995 条；
- supplement 从 attempt 1111 连续运行并产生 5 条合法 positive；
- `prompt_only_output`、v15 duplicate 和 supplement duplicate exclusion
  均与公开 identity 证据一致；
- combined 1000 条 output/source identity 全局唯一；
- combined outputs 与全部 source、历史数据、v12 smoke 和失败输出无重叠；
- detector、score、resegmentation 和 certificate 调用均为 0。

只有上述检查全部通过，才写出 `COMBINED_POSITIVE_IDENTITIES.jsonl` 和
`H0_RESULT.json`，并裁决 H0 Go。
