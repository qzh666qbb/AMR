# WP2-v15 G1 Readiness

日期：2026-09-28

裁决：**Go，仅授权 v15 causal-prefix bounded generation。**

## 已通过

- v14 已按原合同在 attempt 2 封存 Stop，没有修改或恢复其 checkpoint；
- v15 使用新 runner、目录、checkpoint、Supervisor 和 flock，从 attempt 0
  重跑，不复用 v13/v14 eligible；
- 远端 `G1_INPUTS.sha256` 28/28 项匹配；
- 本地与远端各 32/32 项测试通过；
- v14 三条公开终态复算为
  `exact, exact, patch_explained_divergence`；
- fallback 不能豁免 attempt index 差异，也不能豁免 output 相同但
  eligibility/exclusion 不同的异常；
- preflight 核验 1,600 条 public/sealed source、372 条 v13 prefix、模型、
  官方源码、依赖版本和单张 RTX 3090；
- v15 checkpoint、heartbeat、positive manifest 和 result 均不存在；
- preflight 的 generator/embedder load、generation、detector、
  resegmentation 和 certificate 调用均为 0。

## 冻结身份

| 项 | SHA256 |
|---|---|
| protocol | `3cbbdb1569577ff0d104c9c9eaeeea54e3fbcae4423707db6b1023c01d095f9b` |
| contract | `eb680c6b646b1712c043c2c2e3ca3b853a08a5b37f23f5547a643303eb39840f` |
| runner | `1d91a61f24d82f483652244a0c526dbda1371ad940d99fec20ce1998d2a2230f` |
| bounded sampler | `f00c6ddbad960b64aa386e06e519ed9c3011a70b8726fabeb9b1643828ef93cb` |
| input manifest | `a57950a667e533571701339ab7737107be44b520e55167c28c0c76ad6616d6ec` |
| preflight | `87be9e929cfdd29af5ccca97d699029e4938f0e68de57e433a9affc06c974f1f` |
| local tests | `5eb254d6725c6436517b50d77e860a6d0d06b278f83351cbfd658f92782fad2f` |
| remote tests | `6cdcf52ec3f47d0ec44b5601a980e5e9ec77846eb562cf8b9d1c6dc5197e2ba7` |
| v14 runtime Stop | `93bb0533e805c9a09b450bee5a18249a0363a8e49e656e9e3d331b8f09874d38` |

机器可读裁决见 `G1_READINESS.json`。本裁决不授权 H0、B0 或 B1。
