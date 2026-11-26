# 23 条归因层待定案例的原因分析

23 条全部已经完成助手核对。它们由 **12 条修订后读出恢复、但作用域归因仍未定**，以及 **11 条保留原图且读出仍不完整**构成。当前缺口在于原图语义与读图规则之间的判定，独立真人正式证据仍未提交。

本分析核对了原 REPORT.md、CASES.csv、CASES.json 的逐条文字、原始三元组、事件读出、修订增删记录，以及冻结读图与分类代码。原辅助归因包的 14 个文件 SHA 核验一致；没有修改原包、冻结代码或真人答案。

## 数量与含义

| 原因族 | 案例数 | 当前重放结果 | 待确定的边界 |
|---|---:|---|---|
| 让步分句与计划／否定作用域 | 12 | 修订后全部读出匹配 | 原图挂点错误，还是读图器错误继承作用域 |
| 物品限定关系 | 3 | 保留原图，仍擦除 | 关系本身是否恰当，以及规则是否漏掉合法表达 |
| 移动／传递事件与角色绑定 | 8 | 保留原图，仍擦除 | frame、角色及跨事件连接是否足以支持完整转移 |

23 条全部 structurally_eligible=true，原始读出没有当前 decode warning。这组疑问与原阶段冻结排除的 20 条 warning 案例不同。所有原始 ABCD 都是擦除，分类函数的原因均为 missing_or_unknown_fact；现有证据没有显示纯 ABCD 映射在正确四项事实上出错。

报告中的“作用域主类 11 条”与此处的“作用域相关 12 条”采用不同口径。规范索引 58 的主类是 named_sender_replaced_by_pronoun，但 candidate_layers 同时包含 parser_or_reader_scope_unresolved。它既把具名发送者表示成 i，又把否定挂在计划 hand 下；这是一个复合案例。

## 12 条作用域疑问

10 条普通正向挂点案例的原图结构为：

```text
decide :ARG1 hand
hand   :concession negative-hand
negative-hand :polarity -
negative-hand :time yet
```

原图已有双方、完整物品、否定与 yet。contexts() 沿 incoming 的 concession 继续向上走，再经过 decide:ARG1，把 negative-hand 也记入 plans；event() 因此给它 asserted=false。状态组装要求“计划交付 + 同一转移的现实否定”，所以这组图无法产生 planned_not_occurred。对应规范索引为 26、38、48、80、81、94、112、126、127、176。

规范索引 39 使用反向挂点，归一化后为 negative-hand:concession→hand。否定事件本身 asserted=true，但计划 hand 经 incoming 路径遇到否定父节点，被加入 negated_embedding:hand-over-02；plan_agent_consistent 因 blockers 非空而失败。这条的擦除路径与普通正向挂点不同。

规范索引 58 同时有姓名表示问题和普通正向作用域问题。保存的修订既重连了三个 ARG0，又移动 concession；读出恢复只说明联合改动足以通过当前规则，不能把整个案例归为单一原因。CSV 的 rationale 只概述了姓名问题，完整的作用域证据在 CASES.json 的 reader_chain_note、candidate_layers 与 focal_patch 中。

12 条均通过移动 concession 到 decide 的对照恢复读出；索引 58 还修了姓名连接。这个结果确认了规则对挂点的敏感性。它没有单独证明原挂点在 AMR 语义下错误，也没有证明从原图推导现实否定的正确规则。若原图已经充分表达文字事实，则问题在读图器；若原图确实把现实否定放进了计划内容，则存在上游表示问题。原图独立语义判定缺失，使两种解释仍然并存。

## 3 条物品关系疑问

规范索引 54、55 都把 ink roller 表示为 roller，并有 ink-01:instrument→roller。object() 只为 record-01、survey-01、sample-01、label-01 接受特定逆向限定关系，没有 ink-01:instrument。于是它找到 roller，却不能补齐 ink，物品读出为 unknown；完整转移状态随之擦除。读图关系覆盖缺口是明确的机械原因，原关系能否充分且正确表示该物品仍需要语义判定。54、55 的文字与原图相同，属于两个条件行，不是两个独立的表达形态。

规范索引 77 使用 sample-01:ARG0→tin，冻结规则只接受 sample-01:ARG1 作为 sample 限定词。配对原句索引 76 恰好使用 ARG1，并成功读出完整事实。这个对照说明 ARG0/ARG1 变化影响当前读出；它没有证明两个角色可以语义等价地互换。这里需要首先审定原角色是否恰当，不能只扩大白名单来消除擦除。

这 3 条都有 hand 和 receive，事件方向可绑定。unknown 状态主要由物品限定读不全引起，不等同于原图遗漏接收事件。

## 8 条移动／传递表达疑问

| 规范索引 | 原图表达 | 当前读图卡点 | 仍缺的语义判定 |
|---|---|---|---|
| 130、131、170、171 | slide-01；目的地人用 beneficiary | slide-01 不在 TRANSFER_FRAMES；receive 无来源 ARG2 | beneficiary 是否足以确定收取者；两事件是否是同一物品的同一转移 |
| 182 | slide-01；目的地人用 ARG4 | frame 不支持，角色也不同于固定 ARG2 映射 | ARG4 的语义与跨事件同指 |
| 183 | slide-01；direction→she | frame 不支持，并有目的地方向代词未连回人名 | 方向实体绑定与跨事件连接 |
| 150 | pass-05；ARG2→across | frame 已支持，但 ARG2 被当作人名读取，实际是路径／位置 | 能否从配对 receive 补回收取者 |
| 151 | pass-04；ARG2→across | pass-04 不支持；来源缺失，物品还使用不同节点 | frame 语义与同一物品／事件的连接 |

冻结 event() 对所有 giving frame 固定使用 ARG0=发送者、ARG2=接收者；receive 使用 ARG2=来源、ARG0=接收者。完成状态先要求 giving 已有完整的发送者、接收者和物品，才允许借用 source_omitted 的 receive；它不实现“giving 缺收取者、receive 缺来源，两事件互补”的联合绑定。

因此，只增加 slide-01/pass-04 到 frame 列表仍不足以解决全部 8 条：还涉及各 frame 的角色含义、地点与人的区别、同一物品和跨事件同指。直接给 receive 添加来源会让当前规则更容易通过，但会将本应判断的语义连接提前写入图里，不能用来确定责任层。

另有一个读出展示问题：8 条中的 7 条顶层四项事实全为 unknown，但它们的 receive 事件级读出仍保留了接收者和完整物品。原因是失败后的 partial-facts 分支只汇总 gives，不汇总 receives；被忽略 frame 对应 gives 为空，所以已知接收事实未进入顶层。这是代码中的信息汇总限制，不能据顶层 unknown 判断原图没有这些事实。

## 归因判定应补的证据

作用域案例应先由独立评审者判断原图中的否定是现实断言还是计划内容；物品案例应审定 ink/sample 的限定关系；移动案例应审定 frame 角色及两事件的方向、物品和同指关系。判断对象应保持为原图，避免预先接受助手修订形态。

当独立原图事实与文字一致而当前读出不一致时，可以归到图事实读出层；当独立原图事实与文字不一致时，可以记录上游表示问题。若修订后的正确图仍被误读，或者一个案例同时存在多个问题，应保留多层问题，不能强制给一个互斥责任标签。规范索引 58 尤其需要分开姓名连接和作用域两个维度。

当前可以确认的是 23 条的具体规则擦除路径与证据缺口。正式归因仍为 0/192；本分析没有补造独立真人结论，也没有启动模型、GPU、修改读图规则或运行新性能实验。

## 复核来源

- [原汇总报告](../semantic_fact_assistant_attribution_all192_20261026/REPORT.md)
- [原 CASES.csv](../semantic_fact_assistant_attribution_all192_20261026/private_assistant_attribution/CASES.csv)
- [原 CASES.json](../semantic_fact_assistant_attribution_all192_20261026/private_assistant_attribution/CASES.json)
- [本次 23 条机械原因与原三元组索引](private_evidence/CASES23.json)
- [读图器 frame 与限定关系规则](../../src/core/semantic_graph_fact_reader.py#L18-L32)
- [物品限定读出](../../src/core/semantic_graph_fact_reader.py#L93-L130)
- [作用域遍历及断言判定](../../src/core/semantic_graph_fact_reader.py#L132-L221)
- [转移状态组装与部分事实汇总](../../src/core/semantic_graph_fact_reader.py#L259-L318)
- [ABCD 分类的未知事实擦除](../../src/core/semantic_fact_carrier.py#L71-L78)

全部语义候选来自本项目非独立助手材料；代码路径检查可复核，但不能替代独立 AMR 语义评审。
