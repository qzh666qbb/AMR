# 192条原AMR生成与归因重跑

已完成真实Linux CUDA解析：**192/192条原AMR已保存，原AMR为空0条**。
原句96条、复述96条全部保留。结构审计合格172条，
排除20条；额外两条确定性重放完全一致。
实际推理192＋2＝194次，归因函数重新调用192次。

| 输入 | 完整分母 | 原AMR存在 | 结构审计合格 | 审计排除 |
|---|---:|---:|---:|---:|
| 原句 | 96 | 96 | 85 | 11 |
| 复述 | 96 | 96 | 87 | 9 |

## 修复内容

旧准备脚本仅生成空槽位，旧批执行没有调用parser。此次另立
`semantic_fact_layers_v3_parse1`，准备脚本冻结真实CUDA worker、模型与代码SHA，
将原文字节和不透明ID送入amrlib BART解析器。每个输入单独解析一次，
重复文本也不以缓存代替推理。原始PENMAN、恢复事件、beam、token长度、
图节点/边/属性及roundtrip检查逐条保存，未改写图或补样。

新ROWS分别列出`raw_AMR_present`、`parse_status`、`raw_graph_facts_present`和
`attribution_status`。原AMR、审计和SHA也已填入新的分层表及独立图评审包，
原来的v2封存文件不变。

## 为什么归因仍待确认

192条原归因函数结果仍是`PENDING_TEXT_CONFIRMATION`，但现在原AMR全部存在。
该函数接收的是**已读出的图事实**，不会自行把PENMAN转换为发送方、接收方、
物品、完成/计划状态。因此`comparison.raw_graph_available`仍表示
`raw_graph_facts`可用性，不能拿它当作原AMR是否存在的指标。

当前真人事实确认0、独立原图事实标注0、独立修订图0、图ABCD预测0。
新表逐条列出这些阻塞项。模型文字参考保持原有身份；没有伪造真人确认、
从目标反填图事实或把pending算成成功。完整文本—原图—修订图—分类对照
完成0条，解析事实损失率和分类错误率仍为null。下一步需要在已有原AMR
上核对事实证据，再做独立修订与图分类。

## 运行与验证

- 环境：Linux，NVIDIA GeForce RTX 3090；torch 2.4.1+cu121，
  amrlib 0.8.0，transformers 4.45.2，
  penman 1.3.1。
- FP32、batch=1、4 beams、TF32关闭、原生1024上下文；9项模型/tokenizer资产SHA通过。
  输入token长度39–70，
  未截断、未使用FP16或量化。
- 解析进程耗时615.3秒（约10.3分钟），观测峰值总显存
  14.37%，低于冻结80%上限。
- 已绑定诊断行20、非零beam行
  0。已绑定异常保留原图并按审计规则排除；
  未绑定推理诊断会永久停止。加载时已知torch.load库弃用提示独立保留。
  基础parser无效图0条，截断
  0条；warning涉及序列化括号恢复及重复三元组
  epigraph，不能据此声称20条存在语义错误。聚合见
  [warning统计](PARSER_WARNING_SUMMARY.json)。
- 12项既有归因测试＋8项新SHA/ID/beam/重放/目标隔离测试全部通过；
  全192条实际GPU输出与本地join、两条精确重放、192条评审包对应检查通过。
- 旧v1/v2/前次执行共97个保护文件不变，包含v1的64项；
  前次39项release中33项当前仍匹配，6份关联Markdown
  文档在本轮运行期间由外部工作修改。这些文档不在本轮冻结输入/代码集合中，
  未回滚或改写；旧SHA清单保留。差异见
  [文档并发修改记录](EXTERNAL_DOCUMENT_DRIFT.json)，不宣称39项全局文件均未变。
- 未调用provider、detector、Embedding或256消息盲恢复。

整段固定位置输入包含多句；结构上可decode/roundtrip不代表各句事实、
否定作用域和计划状态已完整保留。此轮结果只证明原AMR生成与归因批处理
实际执行，不能作为正式载体门或消息恢复成功。

## 交付入口

- [192条状态CSV](private_review/ROWS.csv)、
  [逐条原AMR与归因JSON](private_review/ROWS.json)
- [原AMR合集](private_review/RAW_AMR_192.penman)、
  [带原AMR的分层表](private_review/LAYER_TABLE_WITH_RAW_AMR.json)
- [无目标独立图评审输入](private_review/GRAPH_REVIEW_WITH_RAW_AMR_NO_TARGET.json)
- [聚合结果](RESULT.json)、[执行审计](AUDIT.json)、
  [验证](VALIDATION.json)、[测试](TEST_RESULT.json)、[冻结协议](PROTOCOL.md)

包含原文/原图/模型参考的逐条材料位于忽略目录，供本地研究核验。
公开聚合材料没有实验原文、图payload或远程访问配置。
