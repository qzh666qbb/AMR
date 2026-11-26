# SWAN 弹性检测 v2：P1 启动状态

日期：2026-10-14。

状态：**P1 在 calibration 144/1000 处工程停止，未形成P1裁决。**

## 已完成

- P0 score-blind 预检为 Go：五变体句界恢复 `600/600`，完整路径
  `5150/5150`，正例与历史 Null Span 预算分别为 `1.4793x` 和
  `2.9582x`；
- P1 冻结 1000 条短 calibration 和 210 条已观察开发行，development
  不参与 calibration 拟合；
- v2 实现 SHA256 为
  `78add0bc0d7282e43681ae557ec51620c440304810832bd3819094a91f748c12`；
- P1 输入 manifest SHA256 为
  `5c7a170e05260d77b0efc78707c982e9691d6bc947fb76ed2e461a93e82a421a`；
- 本地 `test_swan_*.py` 共 39 项通过，`prepare` 幂等复放后输入与
  manifest SHA 均未变化。

## 本次运行

旧SSH入口不可达，用户提供纠正入口后已停止本地轮询器。新入口核验为
Python 3.10.12、RTX 3090和约21 GiB可用磁盘；旧v1与finalizer任务均已退出。

白名单同步完成后，远端39项SWAN测试通过，其中1项按远端条件跳过；v2代码、
P1 runner、input manifest及两份输入的五个SHA全部通过。Supervisor任务
`swan-elastic-v2-development1`随后启动，并完成144条calibration。

2026-10-14 03:43:56Z，一个3词候选Span `FORT SILL, Okla.,` 的选中beam
在amrlib PENMAN反序列化时产生`Unhandled token` warning，恢复图未通过
结构合法性审计。冻结fail-closed门按预期停止任务，Supervisor为`EXITED`，
GPU已释放；development为0/210，`RESULT.json`和`AUDIT.json`均不存在。

因此这是**P1裁决前工程停止**，不是P1 No-Go。144行partial、2814条恢复
记录、日志和SHA已同步到`remote_partial_20261014/`，机器可读记录为
`PARTIAL_STOP.json`。不得修改代码后从该partial续跑；若采用“结构非法边
无效化”策略，必须另立版本、重跑score-blind P0并从calibration第0行开始。

## 人工恢复参考

以下命令仅用于Supervisor终态失败后的同配置恢复。远端没有`rsync`，同步时
使用冻结文件清单的tar流；`GPU_HOST`和端口取本机SSH配置，不在文档中保存
凭据。

```bash
export GPU_HOST='<configured-gpu-host>'

tar -cf - -T experiments/swan_elastic_v2_development1/DEPLOY_FILES.txt |
  ssh "$GPU_HOST" \
  'cd /workspace/swan-elastic-reconstruct && tar -xf -'

ssh "$GPU_HOST" '
  set -euo pipefail
  cd /workspace/swan-elastic-reconstruct
  .venv/bin/python -m unittest \
    tests.test_swan_elastic_v2 \
    tests.test_swan_elastic_v2_development \
    tests.test_swan_elastic_integration
  .venv/bin/python -m src.core.elastic_v2_development prepare \
    --output-root experiments/swan_elastic_v2_development1
  sha256sum \
    src/core/elastic_v2.py \
    experiments/swan_elastic_v2_development1/INPUT_MANIFEST.json \
    experiments/swan_elastic_v2_development1/inputs/calibration_rows.jsonl \
    experiments/swan_elastic_v2_development1/inputs/development_rows.jsonl
'
```

只有测试通过且五个 SHA 分别等于 `START_STATUS.json` 中的冻结值后，才注册
后台任务：

```bash
ssh "$GPU_HOST" '
  set -euo pipefail
  cd /workspace/swan-elastic-reconstruct
  install -m 0644 \
    experiments/swan_elastic_v2_development1/supervisor.conf \
    /etc/supervisor/conf.d/swan-elastic-v2-development1.conf
  supervisorctl reread
  supervisorctl update
  for attempt in $(seq 1 20); do
    test -f experiments/swan_elastic_v2_development1/HEARTBEAT.json && break
    sleep 1
  done
  supervisorctl status swan-elastic-v2-development1
  cat experiments/swan_elastic_v2_development1/HEARTBEAT.json
'
```

启动成功的最低证据是 Supervisor 为 `RUNNING`，`HEARTBEAT.json` 的 stage
为 `calibration` 且计数单调增加，日志无 `FAILURE.json`，GPU 可见 parser
负载。运行完成后必须执行零模型 `audit`，再按 baseline 至少 `24/30` 且
五变体全部条件存活至少 `80%` 的联合门裁决。
