# B0 模型无关工具与接入边界

日期：2026-09-27。状态：离线工具已验证；**不是正式 B0 readiness**。

## 1. 已实现

`scripts/certified_resegmentation_wp2_v13_b0_support.py` 只依赖 Python 标准库
和现有纯统计 helper，不 import torch、NLTK、transformers 或 detector。

| 入口 | 校验内容 |
|---|---|
| `validate_h0` | 终态 H0 Go、已冻结 H0 runner SHA、全部零交集项、计数、零 score/certificate attestation |
| `load_public_plan` | 调用方提供未来协议冻结的 H0 SHA；验证公开 G1/positive/v12 文件 bytes/SHA；只读取公开文件 |
| `make_public_plan` / `validate_plan` | 3×1,000 顺序、身份唯一与跨组零重合、单位数及原生 token 统计；不排序、不排除 |
| `make_public_score` | 固定 8×8 directed relation SHA；region 值域、边数、hit、两种分数零误差与 uint8 字节 SHA |
| `validate_public_score` | 字段白名单、身份/结构不漂移、有限分数、严格计数；额外原文字段会被拒绝 |
| `validate_checkpoint` | 同一协议/plan SHA；两轮只能按完整前缀恢复；从保存的 regions 重算所有 hit/score/SHA；逐行 replay 完全一致 |
| `summarize_checkpoint` | 两轮各 3,000 行完成后才生成统计；第 951 顺序统计量、严格大于、CP95 固定门 |
| `atomic_write_checkpoint` | 临时文件 0600、fsync、原子替换、目录 fsync；替换失败保留前一断点 |

统计工具只返回 `statistics_pass`，明确 `b1_authorized=false`。它没有
启动 detector、Supervisor 或 B1 的入口，也不会自行把统计通过改成正式
B0 Go。私有 checkpoint 可以保存 region 序列，公开行仅保存其 SHA。

## 2. 验证结果

测试入口：`scripts/test_certified_resegmentation_wp2_v13_offline.py`。

覆盖 H0 非终态/缺项、manifest 顺序/重复/非法 token 统计、文件 SHA 漂移、
方向关系、非法 region/non-finite 分数、官方/direct 非零误差、行字段泄漏、
不完整/损坏/重排 replay、合同漂移、原子替换中断、CP 门边界和理论反例。

`audit_certified_resegmentation_wp2_v13_offline.py` 另生成可重放证据：

- 3,000 个纯合成 identity，两轮各自构建 region/hit/score 证据并全行验证。
  合成 relation 的替换仅在 fixture 的 mock 作用域内；生产 helper 没有
  更换冻结 relation SHA 的参数。
- 校验 v11 封存的 R1/R2 文件 SHA，再从 1,999 条历史公共结果重算分数。
- 历史分数、阈值、计数与比例精确一致；复现 v10 的 test `33/400`、
  positive `974/999`，仍保留其健康门失败结论。
- 本地 macOS 对历史 Linux CP 区间的最大绝对误差约
  `1.67e-15`；跨平台历史 CP 回归容差为 `1e-12`。计数、分数、阈值、
  官方/direct 和同环境两次 replay 仍要求精确一致。
- 两次独立进程的 `B0_SUPPORT_REPLAY_*.json` 逐字节一致。

首次测试对历史 CP 要求逐位相等，观察到约 `1.19e-15` 的平台数值差异。
只对**历史 CP 数值比较**改用上述容差；没有修改统计合同、门槛或真实
score 等价要求。最终测试结果和重放 SHA 见本目录证据文件。

```bash
python3 -m unittest discover -s scripts -p test_certified_resegmentation_wp2_v13_offline.py -v
python3 scripts/audit_certified_resegmentation_wp2_v13_offline.py --output /tmp/b0-offline.json
```

## 3. H0 Go 后还必须完成

1. 独立 B0 协议绑定终态 H0/G1/positive/null 和两个 sealed 文件 SHA、
   bytes、路径，并冻结最终 runner/环境/模型/官方源码。
2. 在 Linux CUDA 环境中映射 3,000 条原文，复核 raw SHA、分句结果及
   512-token 合法性；本工具读取公开统计，不证明这些统计与原文一致。
3. tokenizer-only P0 核对远端 sealed 权限、资源和两次预检一致性；
   detector import/load/score 继续为零。
4. 实现固定官方 `detect_lsh` 与 direct 的真实接入，绑定实际 relation、
   模型 revision、FP32、batch size 64；本轮合成 relation 不可带入。
5. 接入 Supervisor/flock、heartbeat、资源熔断与恢复 attestation，
   使已完成样本只从同一输入/代码/模型的断点恢复。
6. 正式 P1 完成双全量 replay，联合输入/运行时证据与本工具统计裁决 B0。

`load_public_plan` 有意不打开 sealed checkpoint，也不重演完整 H0 审计；
它依赖未来协议冻结的可信 H0 SHA。现有冻结 H0 审计器保持原样。
