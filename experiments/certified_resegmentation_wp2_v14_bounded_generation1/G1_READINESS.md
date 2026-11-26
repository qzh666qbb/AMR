# WP2-v14 G1 Readiness

日期：2026-09-28

裁决：**Go，仅授权 v14 G1 bounded generation。**

## 已通过

- v13 已停止，原 checkpoint 未解析、未修改、未用于 v14 恢复；
- 本地与远端新增逻辑测试均为 13/13；
- `G1_INPUTS.sha256` 的 22 项远端文件全部匹配；
- 从冻结 v13 generation log 独立重建 372 行 prefix，与
  `V13_COMMITTED_PREFIX.jsonl` 逐字节一致；
- 1,600 条 public/sealed source、历史排除集、模型 manifest、官方源码及
  Python/CUDA 依赖均通过 runner preflight；
- v14 checkpoint、heartbeat、positive manifest 和 result 在 preflight
  时均不存在，满足从 attempt 0 开始；
- preflight 未加载 generator/embedder，未生成文本，detector、
  resegmentation、certificate 调用均为 0。

关键 SHA：

| 项 | SHA256 |
|---|---|
| protocol | `5a27c3c541b885510fc4b1f5e3647a77540367fd980e5cc824509d35df6cb4be` |
| contract | `784e43ec624f169edf1491bcda3aed1065f04f64d228f7769748167c6b1b786b` |
| runner | `732ba2bb107a67d2e71a39ad7b257ab50f6df51c8a464b1162fc908b4528bb06` |
| bounded sampler | `f00c6ddbad960b64aa386e06e519ed9c3011a70b8726fabeb9b1643828ef93cb` |
| G1 input manifest | `ed2daa295e314c7ee56450246872393ea3c81cdb6a3f2e1c1f709ad50fa6363d` |
| remote preflight | `d044db03f3fbbf5d11b8b6f15cb03f34738b59a1c73ff4fd68a947abe5530066` |
| v13 prefix | `607c7bc63c7271419c063d4d31cfc2b1fbf8b0e91a533c130cf20ec4851cce2e` |

机器可读裁决见 `G1_READINESS.json`。本裁决不授权 H0/B0/B1，也不说明
真实 detector 或 certificate 已通过。
