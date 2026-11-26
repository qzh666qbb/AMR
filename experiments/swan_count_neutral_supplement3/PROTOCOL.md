# SWAN 补实验 supplement3：JSON 记录类型修订

本版本继承 [supplement1 完整协议](../swan_count_neutral_supplement1/PROTOCOL.md) 和 [supplement2 银行解包修订](../swan_count_neutral_supplement2/PROTOCOL.md)。来源、分母、提示、种子、阈值、50 次/slot 预算和句界威胁集不变。

supplement2 在第一个候选的分数计算后，写 JSON 时遇到 NumPy 标量布尔值无法序列化的 TypeError。其运行已 Halt，原冻结和结果不改写。本版本仅在记录前将 `accepted` 转为 Python `bool`、`score` 转为 Python `float`，不改变判断或分数。

父版本仅有一条已完整收到并记账的 API response，没有完整 slot 或实验检测结果。新版本必须用完全相同 request 对这条 response 离线重放；通过完整候选记录序列化预检后，在实际 pilot 中再读回该 response，不能重新调用 API。父响应、请求账本及费用纳入新 SHA 冻结和累计 6,400-call / $20 保护，使用同一固定来源，不补样、不调参。由失败触发的工程修订必须在报告中披露，不能追溯称原预注册成功。

正式 pilot 启动前仍须服务器 FP32、三次解析一致、缓存 S2Match 对照误差 ≤1e-6，并补全“已有 response → 全候选匹配 → 不可变 JSON”的离线验证。预检不派发新 API 调用。

pilot ≥6/8 工程成功后，等待两位独立真人盲评；真人门之前不启动 main 或正例检测。当前独立 calibration/test 各 1,000 来源已冻结，未产生 FPR 结果。任何不确定 API 请求或 integrity warning 永久停止，不能自动重试。
