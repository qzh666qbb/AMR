# 队列 v2 依赖契约

入口：`scripts/run_research_completion_queue.py /absolute/path/MANIFEST.json`。
清单必须使用 `schema: research-completion-queue/v2`。旧清单不自动迁移，
旧队列的 `queue_finished` 不作为成功证据。

## 调度规则

- `resource_lock`：可选的共享 GPU 互斥锁，仅控制资源占用；不能替代依赖。
- `jobs`：拓扑顺序。每个任务都必须显式写 `requires`，无依赖时为 `[]`。
- 同队列依赖：`{"job_id": "producer"}`，producer 必须列在当前任务之前。
- 跨队列依赖：`{"manifest": "/absolute/parent/MANIFEST.json",
  "manifest_sha256": "...", "job_id": "producer"}`。若已有回执，额外固定
  `terminal_sha256`。父队列必须同为 v2；旧版结果需要独立审计后另建接入任务，
  不能把旧 `queue_finished` 直接改写成 v2 success。
- 启动前递归核验父任务：清单身份、job 身份、退出码 0、成功回执、代码 SHA、
  terminal/result/seal 的条件与字节 SHA，以及父任务自己的依赖快照。
- 完成后再次核验当前任务及依赖。只有退出码 0 **并且**完成契约通过才记 success。
  子进程返回 0 但缺产物、状态不符或 hash link 不符，仍为 failed。
- 父任务不可用时，子任务记录 blocked，绝不启动；独立任务继续。

## 完成契约

每个 job 必须包括 `id`、`argv`（字符串数组）、绝对 `cwd`、
非空 `code_sha256`（绝对路径到 SHA 的映射）、`requires`、`completion`。
`completion` 至少包括 `terminal`、`result`、`seal` 三个命名产物，
也可追加 raw graph seal、thresholds 等真正会被消费者读取的文件。
每个产物是 JSON，支持：

| 字段 | 含义 |
|---|---|
| `path` | 绝对路径，不得被多个任务共用 |
| `equals` | JSON 点分字段到预期值的映射；terminal 必填成功条件 |
| `sha256_fields` | 当前 JSON 的 SHA 字段到另一个命名产物的映射 |
| `sha256` | 可选的预先冻结文件 SHA |

独立 Bank 构建的典型契约如下。路径需在**新运行目录**生成，以下片段不是
已经授权或已经启动的实验清单：

```json
{
  "terminal": {
    "path": "/new-runtime/banks/TERMINAL.json",
    "equals": {"status": "INDEPENDENT_BANKS_CONSTRUCTED"},
    "sha256_fields": {"result_sha256": "result", "audit_sha256": "seal"}
  },
  "result": {
    "path": "/new-runtime/banks/RESULT.json",
    "equals": {"status": "INDEPENDENT_BANKS_CONSTRUCTED"}
  },
  "seal": {
    "path": "/new-runtime/banks/AUDIT.json",
    "equals": {"all_300_source_documents_processed": true},
    "sha256_fields": {"raw_graph_seal_sha256": "raw_graph"}
  },
  "raw_graph": {"path": "/new-runtime/banks/RAW_GRAPH_SEAL.json"}
}
```

消费者使用的 Bank、thresholds 等其他文件也应加入 completion 并声明现有
seal 中的 SHA 关联。队列核验清单声明的文件，不自动推断业务文件的含义。
实际业务脚本内的冻结校验、输入绑定和质量门仍必须执行。

## 现有研究流程应声明的依赖

| 消费任务 | 真正的前置证据 | 不构成前置成功 |
|---|---|---|
| 独立 Bank 构建 | 已冻结的建库输入和 parser/runtime 完整性 | GPU 前驱锁释放 |
| 独立校准及 human null | Bank 任务成功，状态为 `INDEPENDENT_BANKS_CONSTRUCTED` | `INSUFFICIENT_BANK_POOL` |
| 秘密 Bank／黑盒／多 Bank 端点 | Bank 成功 + `CALIBRATION_AND_INDEPENDENT_NULL_COMPLETE`，threshold SHA 通过 | 校准进程退出或排队结束 |
| 多解析器比较 | Bank + calibration + 父端点机器产物完成，固定攻击与输入绑定通过 | 只有前一个队列的锁 |
| 质量调整指标 | 对应机器结果 + 完整独立人评／裁决，使用单独质量契约 | `*_HUMAN_QUALITY_PENDING` |
| 正常长度检测 | 完整生成封存及本流程的输入冻结，按新运行的任务拆分声明 | 部分生成、退出码 76 |
| 短文本对齐 | 自身冻结输入与模型；与 Bank 构建没有天然数据依赖 | 单纯因为排在同一 GPU 队列后面 |

机器计算完成不表示科学指标或人评完成。terminal 的预期状态必须与下游实际
消费的证据一致，不能把 pending 状态当成完整研究成功。

## 暂停、恢复和失败

- 75：资源暂停；按 `resource_retry.max_retries` 有限重试（默认 3 次重试），
  间隔 `delay_seconds` 默认 30 秒，允许 0–60 秒。每次重试前重新核验依赖与代码。
  耗尽后记 paused，不计作科学失败。
- 76：暂停，需要后续处置；本次不自动重试，依赖任务 blocked，独立任务继续。
- 汇总状态：有失败或失效回执为 failed；否则有暂停为 paused；否则有阻塞为
  blocked；全部成功才是 complete。对应进程退出码 1／76／1／0。
- 再次执行同一清单只核验和保留既有终态；success 不重复执行。
  产物或依赖漂移会记录 invalidated，并阻止消费者。
- failed、blocked、paused 不通过删回执自动恢复。需要检查原因，另建后继清单；
  因此本实现不会自动等待尚未完成的外部父任务。应在父任务完成后提交外部消费者，
  或将依赖链放进同一队列。
- STARTED 存在而无回执视为中断，要求人工检查后建立后继；避免不确定副作用被重发。
- 首次启动前存在完成产物视为 stale，拒绝以旧产物冒充新运行完成。
  对于合法断点恢复，应由显式审计的后继接入任务处理，不绕过这些检查。

旧 HALT、原始证据和冻结代码保留原样。迁移必须新建 runtime、cache、freeze
和队列清单，并计入既有 GPU 用量；本次工程修复不重启这些历史实验。
