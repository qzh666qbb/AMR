# WP2-v10 SemStamp Conditional Exact-Certificate 结论

日期：2026-09-25

## 裁决

**Stop / No-Go at the P0 detector health gate.**

冻结的 400 篇 calibration null、400 篇 independent test null 和 999 篇
clean positive 已全部完成 P0 官方 SemStamp 检测。baseline TPR 门通过，
但 independent-test FPR 门失败，因此 runner 按预注册条件正常早停，
certificate 保持 `0/1799`：

- split-conformal threshold：`1.6329931618554523`；
- calibration 严格超阈值：`19/400 = 0.0475`；
- independent-test FPR：`33/400 = 0.0825`；
- test FPR 单侧 95% Clopper--Pearson 上界：
  `0.10876230052642065 > 0.08`；
- clean-positive baseline TPR：`974/999 = 0.974974974974975`；
- positive 单侧 95% Clopper--Pearson 下界：
  `0.965222876964917`。

这说明冻结 SemStamp 检测器能够识别其 clean positive，但在独立 human/null
上的误报率及不确定性未达到预注册健康门。由于 P0 已失败，本轮没有运行
重分句攻击或 exact certificate，不能得出 certificate non-vacuity、攻击
成功率或防御效果结论。

## 执行完整性

- protocol SHA256：
  `cfded9faee1d4d9bf617a05393b185ffbe054d9bb0800bebfa7fdaba8ebe663b`；
- runner SHA256：
  `f003aff6aa8245a7fdb619c7a5a7af5544fb1fb51de2df0de2ab6774b6d86583`；
- relation SHA256：
  `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1`；
- preflight SHA256：
  `e28cd23434662eb342c139b3aef79778f736aae74d4bb3c46a6c5cbdcd50b2f7`；
- P0 summary SHA256：
  `c2aa47f6c4dbfda6ea03f1d9b9966582d1c931a9a30d5a3c81520b2d00ed8b34`；
- final summary SHA256：
  `6ef37c0dfbf54a81d6db176520ce2a04ba220a6c37a1f157d53755eb0508d124`；
- `RESULTS.sha256` 文件 SHA256：
  `a936dfcc0329e9335fd18ed487a288ff6557a02bb0daac3b5c1a3b844c9c290b`；
- 1,799 个 P0 checkpoint 的聚合 SHA256：
  `f85fd1b08f95caf1ae231bf9e5c489c862645165e058b4ea10ff7b32d6f79f32`。

远端 `sha256sum --quiet -c RESULTS.sha256` 返回成功。另以不导入 runner 的
独立脚本从 1,799 个 checkpoint 重算，得到相同 threshold 和
`19/33/974` 三组严格超阈值计数；SciPy 独立重算得到相同 test CP upper
和 positive CP lower。

## 环境与运行

- Supervisor program：`wp2-v10-semstamp`；
- Python PID：`2006552`；
- GPU：NVIDIA GeForce RTX 3090；
- batch size：64；
- 运行区间：
  `2026-09-24T18:45:22.017605+00:00` 至
  `2026-09-24T18:46:27.037353+00:00`，约 65 秒；
- 最终 Supervisor 状态：`EXITED`，属于 exit code 0 的预期早停；
- P0 checkpoint：`1799/1799`；
- certificate checkpoint：`0/1799`；
- 新 runner 8 项测试和继承 v6 core 7 项测试全部通过；
- preflight 通过 CUDA、2,000 条身份、1,799 条正式资格、唯一排除项、
  code/data/model revision、权重、官方源码、tokenizer、core 和磁盘门。

唯一排除项保持为 manifest index `1432` 的 atomless positive，没有修复、
补样或重新分配。

## 研究解释与边界

WP2-v9 与 WP2-v10 暴露了两个不同的 detector reproduction 问题：

| 系统 | clean-positive baseline | independent null | P0 裁决 |
|---|---:|---:|---|
| SimMark v9 | `89/1000 = 8.9%` | `k=0: 27/400 = 6.75%` | baseline TPR 失败 |
| SemStamp v10 | `974/999 = 97.60%` | `33/400 = 8.25%` | FPR 上界失败 |

因此当前证据不支持继续支付全量 exact-certificate 计算成本。不能通过改成
经验点估计、放宽 CP 门、使用 calibration FPR、事后提高阈值、删除 test
样本或只报告高 TPR 来补救。

WP2-v6/v7/v8/v9 的结论保持不变；SemStamp 单系统 baseline TPR 通过也不能
恢复原双系统 WP2 合同。若未来继续，只能另立明确研究问题的新协议，例如把
“发布 detector 在独立 human/null 上的 calibration shift”作为独立复现
研究，而不是把本轮包装为重分句鲁棒性结果。
