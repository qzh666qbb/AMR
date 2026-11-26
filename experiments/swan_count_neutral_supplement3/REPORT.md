# SWAN 正常长度、同单元数补实验

本轮确实使用 Linux / RTX 3090 服务器执行了 pilot。最终状态为 **Halt**：第一篇第二个 slot 的候选触发 AMR 图解析警告，按冻结协议永久停止。累计收到 64 个完整 API 响应，完成 1 个接受 slot、0 篇完整文档；峰值价格费用估算 $0.0106911。主实验、独立 FPR 和真人质量结果尚未完成，本轮没有补齐正常长度证据，也不能宣称论文指标提升。

## 本轮已经完成

- 固定 2,208 个 C4 来源：pilot 8、main 200、calibration 1,000、test 1,000。扫描 86,924 行、精确身份排除 84,716 行；历史与跨 cohort 身份 overlap 为 0。失败不得替换，来源文件未因工程修订重选。
- 设计目标为每篇生成 16 个 7–12 词句子，先证明每个 slot 按官方模板 S2Match ≥0.75 接受，再构造 A/B 各 15 单元的边界对比；本轮尚未得到任何完整 A/B 实验对。边界选择器的词序、大小写、词汇和标点不变量只完成了合成工程核验。
- 服务器 FP32、关闭 TF32，三次解析完全一致；三个缓存 S2Match/官方入口对照的误差均为 0；峰值模型分配约 1.575 GiB。
- 新增完整调用日志路径预检：用已经收到的响应验证“候选 → parse/normalize/template → score → 原子 JSON”。匹配布尔和分数正确转换为 Python 标量，序列化检查通过。
- 首个 slot 在 33 次候选后接受；第二个 slot 在第 31 次候选的图解析中触发 warning，停止。1 个 slot 接受不等于整篇或整个 pilot 通过。
- 6,400 次累计调用和 agent 自设 $20 支出保护；不确定 API 请求不自动重试；single-writer 锁、slot/文档冻结和 heartbeat 已启用。Supervisor 对异常不自动重启。
- 双人真人盲评模板及回收验证工具已实现，真实标签为 0。工程至少 6/8 成功后等待真人门，至少 6/8 质量通过后再进入 main。

## 必须披露的版本关系

| 版本 | 实际结果 | 如何处理 |
|---|---|---|
| supplement1 | bank JSON 记录被当作字符串，离线 CUDA 预检失败；0 模型调用 | 原冻结保存为 Stop，新版本解包 `normalized_template_amr` |
| supplement2 | 银行解包与 GPU 预检通过；1 次 API complete 后，NumPy 布尔标量写 JSON 触发 TypeError，0 完成 slot | 原冻结保存为 Halt，费用 $0.0001563；新版本只修记录标量类型 |
| supplement3 | 预检通过并实际运行；63 次新调用，加父版本 1 次，全部响应完整；AMR 解析 warning 导致永久 Halt，0 完整文档 | 保留结果、不自动恢复；已关闭本轮 Supervisor，校验 64 条响应与费用，未扩大样本或放宽 warning 门 |

继承父来源和已有 response 是显式记录的工程修订，不是旧预注册成功，也不是依据 detector 结果挑样或调参。随机模板、提示、来源、拒绝采样门、句界威胁集和完整分母保持冻结值。Supervisor 的 socket 路径过长也已在确认 daemon/pilot 均未派发后修复。

## 目前能说与还不能说

已证明环境与缓存等价可用，且严格 warning 门能捕获并停止真实解析异常。末次警告来自图解析器的括号/概念解析，函数未向调用方抛异常，但 logger 发出了 warning；本实验按预注册规则仍停止，不能静默忽略或将其降级为普通拒绝候选。

没有完整 pilot 文档，真人盲评包有 0 个合格 item，真实人评为 0。尚未证明正常长度正例稳定写入、真人质量合格、同单元数检测效果或独立 test FPR。独立 calibration/test 各 1,000 只是已冻结来源。C4 常用为 human-null，但没有逐篇人类作者认证。

完整实验规则见 [PROTOCOL.md](PROTOCOL.md)，新执行冻结见 [FREEZE.json](FREEZE.json)，来源审计见 [SOURCE_AUDIT.json](SOURCE_AUDIT.json)，人评说明见 [HUMAN_REVIEW.md](HUMAN_REVIEW.md)。[READINESS.json](READINESS.json) 记录预检成功；[HALT.json](HALT.json) 与 [CLOSEOUT.json](CLOSEOUT.json) 记录实际终态。heartbeat 中 33 次是已完成 slot 的候选数，完整 API 分母必须读取 CLOSEOUT 的累计 64 次，不能把两者混用。

本轮已核验所有 63 个新 response SHA，加父版本 1 个 response；费用与账本独立复算一致，不确定请求为 0，Supervisor 已关闭，服务器临时凭据副本已移除，无后台继续执行或自动重试。后续需要针对解析失效建立明确的新协议；本轮不自动改门、不扩源、不恢复已 Halt 的 manifest。

公开包只含协议、代码、聚合状态与 SHA，排除源文、生成文、provider response、真人正文、凭据和远端连接信息。`.gitignore` 已屏蔽三个版本的 private 目录和身份 snapshot。
