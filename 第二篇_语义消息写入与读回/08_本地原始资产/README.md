# 本地原始资产与评审原件

2026-10-30 从本机 `.cache/amr` 补齐原始资产副本，保留相对目录与文件字节。该区包含生成/API回执、原文与复述、解析、代价、预测、人工评审空白包及训练检查点。它们是对应实验的原件或运行副本，不作为新增样本或新性能结果。

| 来源目录 | 本目录副本 | 已归档文件 | 体积（字节） |
|---|---|---:|---:|
| `semantic_channel_audit1` | [打开](cache_amr/semantic_channel_audit1) | 144 | 50548920 |
| `semantic_fact_carrier_pilot1` | [打开](cache_amr/semantic_fact_carrier_pilot1) | 694 | 1762143 |
| `semantic_fact_carrier_pilot2` | [打开](cache_amr/semantic_fact_carrier_pilot2) | 675 | 1011892 |
| `semantic_multiscale_failure_analysis_20261026` | [打开](cache_amr/semantic_multiscale_failure_analysis_20261026) | 2 | 68152 |
| `semantic_multiscale_failure_analysis_20261026.log` | [打开](cache_amr/semantic_multiscale_failure_analysis_20261026.log) | 1 | 3529 |
| `semantic_multiscale_readback1` | [打开](cache_amr/semantic_multiscale_readback1) | 351 | 130956371 |
| `semantic_multiscale_supervision2` | [打开](cache_amr/semantic_multiscale_supervision2) | 3 | 6228784 |
| `semantic_sequence_cycle1` | [打开](cache_amr/semantic_sequence_cycle1) | 206 | 653227 |
| `semantic_sequence_cycle2` | [打开](cache_amr/semantic_sequence_cycle2) | 943 | 3480814 |
| `semantic_sequence_readout1` | [打开](cache_amr/semantic_sequence_readout1) | 749 | 2434055 |
| `semantic_triplet_review1` | [打开](cache_amr/semantic_triplet_review1) | 13 | 26440 |

## 原位置保留项

以下文件只保存位置、体积、SHA和排除原因；不复制认证或运行配置内容。

| 原位置相对路径 | 原因 |
|---|---|
| `semantic_fact_carrier_pilot1/FREEZE.json` | 含认证配置字段，只记录元数据 |
| `semantic_fact_carrier_pilot1/human_collection_workspace/FREEZE.json` | 含认证配置字段，只记录元数据 |
| `semantic_fact_carrier_pilot1/runner.lock` | 绘图运行缓存或进程锁 |
| `semantic_fact_carrier_pilot1/supervisor/daemon.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot1/supervisor/error.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot1/supervisor/runner.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot1/supervisor/supervisord.conf` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot2/FREEZE.json` | 含认证配置字段，只记录元数据 |
| `semantic_fact_carrier_pilot2/runner.lock` | 绘图运行缓存或进程锁 |
| `semantic_fact_carrier_pilot2/supervisor/daemon.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot2/supervisor/error.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot2/supervisor/runner.log` | 运行配置与进程管理元数据 |
| `semantic_fact_carrier_pilot2/supervisor/supervisord.conf` | 运行配置与进程管理元数据 |
| `semantic_multiscale_failure_analysis_20261026/matplotlib/fontlist-v390.json` | 绘图运行缓存或进程锁 |
| `semantic_multiscale_readback1/matplotlib/fontlist-v390.json` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle1/generation.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/execution2/REMOTE_LAUNCH.json` | 本机或远端启动元数据 |
| `semantic_sequence_cycle2/execution2/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/execution2/remote_supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution2/supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution2/supervisord.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution3/REMOTE_LAUNCH.json` | 本机或远端启动元数据 |
| `semantic_sequence_cycle2/execution3/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/execution3/remote_supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution3/supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution3/supervisord.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution4/REMOTE_LAUNCH.json` | 本机或远端启动元数据 |
| `semantic_sequence_cycle2/execution4/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/execution4/remote_supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution4/supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution4/supervisord.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution5/REMOTE_LAUNCH.json` | 本机或远端启动元数据 |
| `semantic_sequence_cycle2/execution5/STARTED.json` | 含认证配置字段，只记录元数据 |
| `semantic_sequence_cycle2/execution5/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_cycle2/execution5/remote_supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution5/supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution5/supervisor_runner.py` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/execution5/supervisord.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/supervisor.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_cycle2/supervisord.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_readout1/REMOTE_LAUNCH.json` | 本机或远端启动元数据 |
| `semantic_sequence_readout1/coordinator.lock` | 绘图运行缓存或进程锁 |
| `semantic_sequence_readout1/local.conf` | 运行配置与进程管理元数据 |
| `semantic_sequence_readout1/local.supervisor.log` | 运行配置与进程管理元数据 |
| `semantic_sequence_readout1/remote_supervisor.conf` | 运行配置与进程管理元数据 |

[逐文件来源与SHA清单](CACHE_MANIFEST.json)

84 个 `.pt` 文件是已训练的实验模型，随证据保存；与远端未下载的 MiniLM/spaCy 预训练模型缓存分开记账。
