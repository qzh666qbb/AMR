# WP2-v13 G1 运行时 Stop

日期：2026-09-28（北京时间）

状态：**Stop。不得重启 v13，不得执行 H0/B0/B1。**

## 裁决

v13 在已原子提交 attempt `0..371` 后进入 attempt `372`，随后
`84,981.35` 秒没有新的 checkpoint、heartbeat 或公开日志提交。停止前：

- 372 attempts，326 eligible，46 failures；
- heartbeat 最后更新时间为 2026-09-27 01:10:25（北京时间）；
- Python 子进程持续占用 100% CPU，GPU 利用率约 25%、显存约 6.3 GiB；
- 14 项冻结输入 SHA 全部匹配；
- detector score 和 certificate 调用均为 0；
- sealed checkpoint 未解析，只记录 SHA、字节数和权限。

2026-09-28 00:46:47（北京时间）通过 Supervisor 正常停止。停止后 GPU
显存降至 12 MiB。checkpoint 保留在原路径，不复制、不修改、不作为后继
运行的恢复点。

## 根因边界

冻结的官方 `sampling_lsh_utils.lsh_reject_completion` 中：

```python
if lsh_candidate not in accept_mask:
    continue
if (lsh_candidate in accept_mask) or current_trials >= MAX_TRIALS:
    ...
```

第一处分支会在 signature 不命中时无条件继续，因此后面的
`current_trials >= MAX_TRIALS` fallback 无法处理持续不命中的候选。
该控制流缺陷与 attempt 372 的持续计算、无提交现象一致。

现有证据不能证明 attempt 372 永远不会自然命中，因此结论限定为：
**冻结 runner 缺少可证明的逐段终止上界，且该 attempt 已远超此前最大
821.47 秒运行时间。**不把该诊断扩展为模型质量或 detector 结论。

## 后续

v13 保持 Stop，不能通过跳过 attempt 372、修改冻结 runner 或用相同
source/seed 无限重启来恢复。后继 v14 必须：

1. 在新协议中修复 `MAX_TRIALS` 控制流并冻结实现；
2. 保持模型、source 队列、seed、生成参数和资格门不变；
3. 使用新 checkpoint 从 attempt 0 重跑；
4. 前 372 条 output identity、eligibility 和 exclusion codes 必须与 v13
   已提交公开前缀完全一致，否则 Stop；
5. v14 Go 后另行实现对应 H0，不复用 v13 的未执行 H0。

机器可读证据见 `RUNTIME_STOP.json`。其中 sealed checkpoint SHA 为
`b7c3034208fc065971a270f2f170a111536fa9cf9af5c693b7b84df5534692fb`，
公开 generation log SHA 为
`c803a91e4f5be5ce645e70d8765913e913571d34d85dc9fda85ed1724fb7f46a`。
