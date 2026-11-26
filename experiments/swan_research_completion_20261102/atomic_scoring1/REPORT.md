# W05 只读原图评分后继

2026-11-03。用户授权“补齐评分依赖并建立评分后继。审计已完成的 822 项图并只读引用”。

## 当前状态

**已完成：84/84 行 A0/A1 评分，最终审计 PASS，closure=true。**
新评分目录 `atomic_alignment_scoring1_runtime` 的 v2 队列在
2026-11-03 13:08 北京时间完成，预检和评分两个节点均 success。
真实预检、全部依赖、逐行结果及终态 SHA 均通过；本地下载保留远端 JSON
原字节，交叉 SHA 链再次通过。A2 保持待独立真人。

## 开发结果

979 次候选出现中，856 次可用、123 次排除；这是出现次数，
不同于 822 个唯一图中的 703 合格、119 排除。没有删除任何来源或候选分母。
完整共同对应全集 23,229 对，事件编码上下文额外擦除 0。

A1 与 A0 的固定统计量在 73 行相等、11 行更低、0 行更高。
本次短文本开发集没有观察到 A1 提高该统计量；没有标签和独立校准，
不能据此宣称正式检测性能更好或更差。84 行来自 12 个来源，不能视作 84 个独立样本。

| 条件（各12来源） | A0均值 | A1均值 | A1−A0均值 | 相等／更低／更高 |
|---|---:|---:|---:|---:|
| baseline | −0.125809 | −0.138018 | −0.012210 | 11／1／0 |
| boundary_only_candidate_0 | −0.323378 | −0.340279 | −0.016901 | 10／2／0 |
| semicolon_all | −0.143972 | −0.158496 | −0.014525 | 9／3／0 |
| semicolon_pairs | −0.154764 | −0.169757 | −0.014992 | 10／2／0 |
| comma_all | −0.298544 | −0.299797 | −0.001253 | 11／1／0 |
| newline_all | −0.109540 | −0.119645 | −0.010104 | 11／1／0 |
| space_all | −0.326781 | −0.327468 | −0.000687 | 11／1／0 |

## 来源和分母

沿用原 12 个短文本来源、7 个条件、84 行、979 次候选出现、822 个唯一图。
全部原冻结文件和原图逐项 SHA 通过；703 图合格，119 图因绑定的
parser/roundtrip diagnostic 排除，原图和候选分母均保留。

原图仍在原目录，通过只读入口逐次校验。没有复制、修补或重新解析原图；
原 HALT 不恢复、不改写。新评分结果绑定新冻结，原图审计继续绑定原冻结。
Bank100、MiniLM 资产、spaCy 模型、FP32、256 token 原生上下文、
候选规则、A0/A1 算法和固定聚合保持不变。

| 制品 | SHA256 |
|---|---|
| 原冻结 | `4d159a3dcedfa8e4512229fa0f03b2eada9df2fb29540f31c4edb6801b518d32` |
| 原图封存 | `d2a1411eb61f89ae17f876a7a8aa420023ca37d8e9d8e0a751d9d6e94bcb5563` |
| 原 HALT | `d734eb4d3d39fbdc1db30880aba994fea1dcc0abdbff285efa2123f1911d3016` |
| 评分后继冻结 | `3bf00933100034b0f7f846e46ec8980c1fa589b4de0fbd33853d4443acf9b07b` |
| 新队列 manifest | `dcb146d0def1a4623d71857e3ff6467fa859faaab8f53f95396305893f1b9aab` |

## 依赖与验证

缺失评分依赖放入独立 overlay，没有改共享环境：
sentence-transformers 3.2.1、scikit-learn 1.6.1、Pillow 11.0.0、
joblib 1.4.2、threadpoolctl 3.5.0。整个实际运行依赖闭包共
78 包、22,677 文件，固定版本、位置和 SHA；同时绑定原 Python 可执行文件。

本地和远端各 38 项回归通过，覆盖图集合完整性、每次读取的 SHA、
原冻结与评分冻结区分、同分母擦除、A0/A1、真人回收、校准和队列依赖。
真实预检两次独立加载 MiniLM、spaCy、Bank，对同一行完整观测做双回放：
结果逐项完全相等，编码向量最大绝对误差 0，保持 FP32 和 256 token
原生上限，未初始化 CUDA。该模型/观测探针耗时 4.232 秒；
不含之前的全量文件 SHA 核验时间。

历史成本继续计入：直接父任务 worker 用时 1542.664 秒，另保留其原始
carry-forward 记录及共享修复成本。worker 用时不等于 GPU 核心时间。
本后继预检 worker 21.970 秒、评分 worker 55.045 秒；队列自身反复核验依赖
的时间不包含在这两个 worker 用时内。实际新增解析与 provider 调用均为零。

## 解释边界

这次工作补的是短文本开发评分。A2 仍需独立真人；正式 FPR/TPR、
正常长度确认和独立质量没有由本后继补齐。独立 Bank 后继已经建成
三库各 50 模板、字面重叠为零；建库完成不代表独立校准完成。

## 实现

- [最终审计](FINAL_AUDIT.json)、[聚合结果](RESULT_AGGREGATE.json)、[终态](TERMINAL.json)
- [真实预检](readiness/RESULT.json)、[评分前来源审计](SOURCE_AUDIT_BEFORE.json)、[评分后来源审计](SOURCE_AUDIT_AFTER.json)
- [来源引用清单](SOURCE_REFERENCE.json)、[运行依赖清单](RUNTIME_ENVIRONMENT.json)、[历史成本](CARRY_FORWARD_COST.json)
- [新队列回执](queue/run_TERMINAL.json)、[完整SHA清单](SHA256.json)、[部署代码包](SCORING_CODE.tar.gz)
- [只读图入口与评分后继](../../../scripts/run_atomic_alignment_scoring1.py)
- [原评分器的可选图源接口](../../../scripts/run_atomic_alignment_completion2.py)
- [只读引用回归测试](../../../scripts/test_atomic_scoring1.py)

本目录只收集聚合结果、SHA 清单和执行代码；原文、图正文及真人待评包保留在远端私有目录。
