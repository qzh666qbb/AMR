# WP2-v15 H0 Execution Runbook

日期：2026-09-28

状态：**命令已冻结；仅在 v15 G1 终态 Go 后授权执行。**

## 1. 前置条件

执行前必须同时确认：

1. `supervisorctl status wp2-v15-semstamp-causal-prefix` 为正常 `EXITED`；
2. `G1_RESULT.json`、`POSITIVE_IDENTITIES.jsonl` 和
   `sealed/generation_checkpoint.json` 均存在且不再写入；
3. 公开 G1 终态为 `status=go`、`terminal_reason=target_eligible_reached`、
   `eligible_count=1000`、`prefix_replay.checked=372`、
   `prefix_replay.classifications.unexplained_divergence=0`；
4. detector、score、resegmentation 和 certificate 调用均为 0；
5. `H0_RESULT.json` 不存在；
6. 已分别从终态文件计算 G1、positive 和 sealed checkpoint SHA256。

检查 sealed checkpoint 时只允许 `stat`、权限检查和流式 SHA256；禁止解析
JSON 或读取其中任何字段。

任一条件不满足即停止，不执行下面命令。

## 2. 终态 SHA 参数

在远端正式主机上设置：

```bash
ROOT=/workspace/amr-certified-resegmentation-wp2
RUN=$ROOT/experiments/certified_resegmentation_wp2_v15_causal_prefix1
G1_SHA=<TERMINAL_G1_RESULT_SHA256>
POSITIVE_SHA=<TERMINAL_POSITIVE_IDENTITIES_SHA256>
SEALED_SHA=<TERMINAL_SEALED_CHECKPOINT_SHA256>
```

三个占位符必须替换为终态文件的实际 64 位小写 SHA256。不得从 heartbeat、
partial checkpoint 或预估结果填入。

## 3. 冻结实现复核

```bash
cd "$ROOT"
sha256sum scripts/audit_certified_resegmentation_wp2_v15_h0.py
sha256sum scripts/test_audit_certified_resegmentation_wp2_v15_h0.py
PYTHONPATH=scripts envs/semstamp/bin/python -m unittest -v \
  scripts/test_audit_certified_resegmentation_wp2_v15_h0.py
```

必须得到：

- runner：
  `01ec7d4208dda55550b575db57cc0f521f6afb7f72c026756ea31f0306c7ba3f`；
- test：
  `9c5c3069f689ec5937e2174e27acb7ee9777b7da275ae7d6b857c1232c6cc843`；
- 测试：`Ran 11 tests` 和 `OK`。

## 4. H0 唯一执行命令

```bash
cd "$ROOT"
umask 077
PYTHONPATH=scripts envs/semstamp/bin/python \
  scripts/audit_certified_resegmentation_wp2_v15_h0.py \
  --root "$ROOT" \
  --protocol "$RUN/PROTOCOL.md" \
  --contract "$RUN/G1_CONTRACT.md" \
  --g0 "$ROOT/experiments/certified_resegmentation_wp2_v13_semstamp_generation1/G0_READINESS.json" \
  --v15-source-identities "$ROOT/experiments/certified_resegmentation_wp2_v13_semstamp_generation1/SOURCE_IDENTITIES.jsonl" \
  --v12-source-identities "$ROOT/experiments/certified_resegmentation_wp2_v12_fresh_assets1/SOURCE_IDENTITIES.jsonl" \
  --v12-a1-result "$ROOT/experiments/certified_resegmentation_wp2_v12_fresh_assets1/A1_SEMSTAMP_SMOKE.json" \
  --historical-semstamp "$ROOT/experiments/certified_resegmentation_wp2_v3_readiness1/system/semstamp_v3_readiness_rows.jsonl" \
  --historical-simmark "$ROOT/experiments/certified_resegmentation_wp2_v3_readiness1/system/simmark_v3_readiness_rows.jsonl" \
  --generation-runner "$ROOT/scripts/run_certified_resegmentation_wp2_v15_generation.py" \
  --parent-generation-runner "$ROOT/scripts/run_certified_resegmentation_wp2_v14_generation.py" \
  --bounded-sampler "$ROOT/scripts/semstamp_bounded_generation.py" \
  --v13-runtime-stop "$ROOT/experiments/certified_resegmentation_wp2_v13_semstamp_generation1/RUNTIME_STOP.json" \
  --v13-prefix "$ROOT/experiments/certified_resegmentation_wp2_v14_bounded_generation1/V13_COMMITTED_PREFIX.jsonl" \
  --v14-runtime-stop "$ROOT/experiments/certified_resegmentation_wp2_v14_bounded_generation1/RUNTIME_STOP.json" \
  --g1-result "$RUN/G1_RESULT.json" \
  --positive-identities "$RUN/POSITIVE_IDENTITIES.jsonl" \
  --sealed-checkpoint "$RUN/sealed/generation_checkpoint.json" \
  --expected-g1-result-sha256 "$G1_SHA" \
  --expected-positive-identities-sha256 "$POSITIVE_SHA" \
  --expected-sealed-checkpoint-sha256 "$SEALED_SHA" \
  --output "$RUN/H0_RESULT.json"
```

不得增加自动启动 B0/B1 的后续命令。

## 5. 终态裁决

执行后只读取公开 `H0_RESULT.json`，核对：

- `stage=WP2-v15-H0-identity-freeze`；
- `scope=identity_only_no_detector_scores`；
- `counts.positive=1000` 且 `counts.positive_unique=1000`；
- causal-prefix `expected=372`、`unexplained_divergence=0`；
- 所有 overlap count 为 0；
- `execution_attestation.sealed_checkpoint_content_parsed=false`；
- detector、score、resegmentation 和 certificate 调用均为 0。

`status=go` 只授权冻结独立 B0 detector-health 协议。`status=stop` 或任何异常
均立即封存，不换样本、不改身份集合、不加载 detector。
