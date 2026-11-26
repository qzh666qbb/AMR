# 因果链共同门槛就绪审计

终态：`READY_WITH_WAITING_DEPENDENCIES`。

八项只读门槛全部通过。M1、M2 已完成；M3 和多解析器父实验保持等待，endpoint5
仍在运行。未完成项没有被记作失败或完成。

| 对象 | 快照状态 | 共同门槛结果 |
|---|---|---|
| M1 短文本 A-B-A | PASS，30/30 | 输入 SHA、完整分母、5→1→5及失败政策通过 |
| M2 表示变化审计 | PASS，30/30 | 完整分母、失败记录及零新增调用通过 |
| M3 跨解析器复现 | WAITING | 30篇输入、协议SHA、阈值映射和失败保留已冻结 |
| endpoint5 | RUNNING，2015/4608，6 workers | FREEZE、校准绑定、全分母和旧HALT保留通过 |
| multiparser2 | WAITING | FREEZE及bank/calibration/endpoint父绑定通过；旧失败证据保留 |

两个自动接续进程均通过 PID、命令身份和近期心跳核验：多解析器接续等待
endpoint5，M3接续等待 multiparser2。审计时磁盘可用 `6,474,375,168` bytes，
高于冻结的2 GiB启动门。

endpoint5 尚无终点文件，多解析器父实验也尚无成功终点，因此本报告不发布M3、
跨解析器或endpoint5性能结论。审计没有获取GPU锁，没有运行parser、detector、
S2Match或provider调用，也没有重启任何进程。
