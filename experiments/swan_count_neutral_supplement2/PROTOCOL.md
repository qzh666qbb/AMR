# SWAN 同单元数补实验：supplement2

这是 supplement1 离线预检失败后的显式工程修订，不恢复旧冻结运行。supplement1 未调用生成 API，也未检测任何实验文本；其 `FREEZE.json` 和 `PREFLIGHT_STOP.json` 保留原状。

完整实验规则继承 [supplement1/PROTOCOL.md](../swan_count_neutral_supplement1/PROTOCOL.md)，唯一执行修订为官方 bank JSON 解包：文件是 50 个 `{normalized_template_amr, count}` 记录，传给注入/匹配函数的应为 50 个 `normalized_template_amr` 字符串。保持原银行顺序、完整 bank、阈值、随机种子、提示、来源、分母、预算及威胁集不变。

来源是已经冻结但未生成/检测的同一 2,208 行，逐字节继承 manifest、身份 snapshot 和四个私有 cohort 文件，不补样、不根据任何水印结果重选。新 `FREEZE.json` 同时锁定父版本代码、修订入口、父版本冻结及停止记录、继承协议和本版本来源。

本轮只派发服务器上的 8 篇有界 pilot，使用 RTX 3090、CUDA FP32，先通过解析三次一致和缓存 S2Match 与官方字符串入口的误差 ≤1e-6 门。生成器仍为 `deepseek-flash`，50 calls/slot ×16 slots ×8 documents，总 6,400 calls，agent 自设 $20 保护。

任一运行期 warning、身份/SHA 漂移或不确定 API 请求均永久 Halt；pilot 工程成功不足 6/8 则 Stop。工程通过后须两位独立真人盲评至少 6/8，通过之前不启动 main 或正例检测。不把模型评分当真人标签，也不将离线预检成功当作研究结果。

独立 calibration/test 各 1,000 来源已经准备，尚未运行。本轮 main 和完整 FPR 补实验是否能够继续由 pilot 工程和真人门决定。
