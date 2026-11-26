# 因果链共同门槛就绪审计协议

日期：2026-11-09。

## 目的

只读核验当前因果链执行集的共同门槛：M1、M2、M3、endpoint5 与多解析器
父实验的输入冻结、SHA256 绑定、完整分母、失败保留、阈值先验冻结、停止或终点
证据、自动接续 watcher 以及磁盘门。

## 输入与范围

- M1：`experiments/short_text_mechanism_scope1`。
- M2：`experiments/short_text_representation_audit1`。
- M3：`experiments/short_text_multiparser_replication1` 及服务器同名 queue。
- endpoint5：服务器 `independent_endpoint2_runtime` 与 `independent_endpoint5_queue`。
- 多解析器父实验：服务器 `multiparser2_runtime`、原失败队列和
  `multiparser3_after_endpoint5_queue` 接续 watcher。

审计不运行 parser、detector、S2Match、生成模型或 provider API，不获取 GPU 锁，
不重启任何进程，不修改上述实验的文件。

## 判定规则

1. M1、M2 已有终态时，必须复核协议、结果和输入绑定；只有保存证据完整才可记
   `PASS`。
2. M3、endpoint5、多解析器仍在执行或等待依赖时，状态记为 `RUNNING` 或
   `WAITING`；缺少未来终点不得记失败，也不得伪造完成。
3. 完整分母必须在执行前冻结；解析失败、API失败、空图、超时和不兼容流程必须有
   明确保留规则或已保存停止记录。
4. M3 阈值映射和父校准必须先于本30篇运行冻结；endpoint5 和多解析器必须绑定既有
   校准与冻结父依赖。
5. watcher 的 PID、命令身份和近期心跳必须同时通过；仅有 LAUNCH 文件不算存活。
6. 磁盘可用空间必须不低于 watcher 冻结的2 GiB门。审计只报告当前快照，不承诺
   后续运行一定通过资源门。

## 输出

输出 `RESULT.json`、`REPORT.md` 和 `MANIFEST.sha256`。总体状态允许为
`READY_WITH_WAITING_DEPENDENCIES`，表示已完成项通过、未完成项保持等待；该状态
不是实验性能结论。
