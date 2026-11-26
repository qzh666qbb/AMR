# SWAN 正常长度补实验运行记录

本版本已在 Linux / RTX 3090 服务器派发第一条生成调用，但随后因 JSON 序列化 TypeError 停止，最终状态为 Halt。该调用完整响应并记账为 $0.0001563，0 完成 slot，0 实验检测；未自动重发。后续由显式新版本 supplement3 承接，不能把本版本记为成功运行。

## 实验与前置核验

- 目标：A/B 词序、词汇、大小写和标点 multiset 相同，各 15 检测单元，仅改变合并边界；用同单元数对比排除短文本中 N 减少的解释。
- 来源：固定 C4 revision 的 20–23 shards 顺序分配，扫描 86,924 行，筛出 2,208 行。pilot 8、main 200、独立 calibration/test 各 1,000；历史身份排除及跨 cohort 精确重叠为 0。来源已冻结，失败不补样。
- 模型/代码：DeepSeek `deepseek-flash` + 官方 SWAN 50-bank 与注入循环，补长度/主题提示；是指定生成器下的系统审计。37 项父版本依赖加修订依赖均有 SHA256，远端部署校验通过。
- GPU 预检：RTX 3090、CUDA FP32、TF32 关闭；三次解析完全一致；三个缓存 S2Match 对照误差均为 0，峰值模型分配 1,691,116,544 bytes，约 1.575 GiB。
- 工程校验：合成文本的 A/B 单元数、词序、标点不变量通过；来自其他 logger 的 warning 被捕获；缺真人声明的评审表被拒绝。合成校验未写入真人标签或研究结果。

## 显式版本关系

| 版本 | 行为和结果 | 后续 |
|---|---|---|
| supplement1 | 离线预检因把官方 bank JSON 记录直接传入字符串匹配器而出现 AttributeError；0 生成调用、0 实验检测调用。原冻结保存为 Stop。 | 新版本修正字段解包 |
| supplement2 | 银行解包及 GPU 预检通过。1 条生成 response 完整收到；候选记录写 JSON 时，NumPy 布尔标量导致 TypeError，永久 Halt。 | supplement3 修正记录类型并读回已完成响应 |

Supervisor 首次启动因 UNIX socket 路径过长失败。经核验 daemon/pilot 均未运行且没有 API journal，再缩短 socket 路径重新启动。这是运行环境修复，未改变实验冻结。Supervisor 对实验异常不自动重启，避免重发不确定模型请求。

## 后续门与证据限制

8 篇中至少 6 篇全部 16 slots 接受且边界构造通过，才达到工程门。官方拒绝采样的 fallback 是失败，不能当成功水印。通过后必须两位独立真人完成 [盲评说明](HUMAN_REVIEW.md) 的质量/意义标签，至少 6/8 通过才进入 main。当前真实人评为 0，不能由 agent 或模型替代。

1,000 calibration 和 1,000 test 只是冻结来源，不是已完成 FPR 结果。C4 来源也不是逐条验证的人类作者证明。正例必须质量先冻结、后检测；阈值须整体独立校准。证书分支与原论文结论保持各自证据边界。

协议见 [PROTOCOL.md](PROTOCOL.md)，冻结见 [FREEZE.json](FREEZE.json)，来源核验见 [SOURCE_AUDIT.json](SOURCE_AUDIT.json)，GPU 预检见 [READINESS.json](READINESS.json)，最终停止见 [HALT.json](HALT.json)。私有账本确认 1 reserve、1 complete、0 uncertain。私有源文、生成文、API response、凭据及连接信息不进入公开包。
