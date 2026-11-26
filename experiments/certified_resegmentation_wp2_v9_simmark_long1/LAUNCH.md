# WP2-v9 SimMark Long Run Launch Record

Date: 2026-09-23

Status: **RUNNING**

The user explicitly withdrew the 48 GPU-hour limit for this exploratory
protocol and authorized an approximately three-day RTX 3090 run. WP2-v6,
WP2-v7, and WP2-v8 remain unchanged and stopped.

## Frozen execution

- Protocol SHA256:
  `221a57b207507571d434ac242530a70e5cfdd51ed047adb708f711e335bf81af`
- Runner SHA256:
  `2e8978c35c4c4ecccca2092d0979fceceea9f08a64fec7926610df523cf5bcaf`
- Supervisor config SHA256:
  `734a774cda878af287d7122e0beaf9740a73b9bcfec3e416feb64bd63799b615`
- Remote preflight SHA256:
  `bf450f4cf6c47fa2ffe43fa652e5145b2a6e05b7a6f65b4459a5d728cfbca263`
- Frozen v6 core executable SHA256:
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`
- Device: NVIDIA GeForce RTX 3090, 24,576 MiB
- Batch size: 128
- Expected wall time: approximately 60--72 hours; no time stop gate

The remote preflight passed CUDA, code/data/model hashes, all 2,000
reconstructed structural identities, all 1,800 certificate eligibility and
topology contracts, and the 10 GiB free-space gate. The new runner passed 10
no-model regression tests; the inherited v6 core passed 7 regression tests;
the calibration helper passed 10 regression tests.

## Gamma fit

All 200 detector-fit checkpoints completed atomically. The 3,337 official P0
adjacent cosine similarities range from `0.8494622707366943` to
`1.0000001192092896`. Therefore the official 1,000-bin bin-center estimator
has zero mass in `[0.68,0.76]` and yields:

`gamma = 0.0`

Gamma artifact SHA256:
`30193a829b1f0ed24bbde2ff386d11d0f79a470e8c2ae6614182aa50bb84d436`

This is retained as a detector-reproduction result. The official detector
formula remains finite through its frozen `+1e-12` denominator term. No
sentinel or post-hoc gamma replacement is used.

## Persistent process

- Supervisor program: `wp2-v9-simmark-long`
- Supervisor PID at launch: `1590052`
- Python PID at launch: `1590053`
- Process start: `2026-09-23T06:01:28.160071+00:00`
- Verified from a fresh SSH connection: `RUNNING`
- Verified GPU allocation: approximately 4,880 MiB
- Launch checkpoint: fit `200/200`, certificate `0/1800`, manifest index 200

The resident container `supervisord` starts the program automatically,
restarts unexpected failures, and uses `flock` to prevent duplicate runners.
The runner resumes only from validated atomic per-document checkpoints.

## Operations

```bash
supervisorctl status wp2-v9-simmark-long
cat /workspace/amr-certified-resegmentation-wp2/experiments/certified_resegmentation_wp2_v9_simmark_long1/heartbeat.json
tail -f /workspace/amr-certified-resegmentation-wp2/experiments/certified_resegmentation_wp2_v9_simmark_long1/run.log
supervisorctl restart wp2-v9-simmark-long
```

Prelaunch fail-closed records are retained under `prelaunch_failures/`.
Neither prelaunch incident produced a certificate checkpoint. This launch
record is not a result conclusion; final FPR, positive-rate, and Go/Stop gates
remain pending.
