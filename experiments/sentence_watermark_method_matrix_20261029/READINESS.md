# 句级水印五方法矩阵：Readiness 审计（2026-10-29）

本文件对应 [句级水印_六项文献对照与实验选择_20261029.md](../../句级水印_六项文献对照与实验选择_20261029.md) 的 §4–§5。它只记录“能否开跑”的工程事实，不产生 FPR/TPR，不替代实验。

## 结论

**五个核心方法的合同级 pilot：已完成（2026-10-29）。**
**第二层 v1（SWAN 短文本 + 8 候选）：已完成（2026-10-29）。**
**第二层 v2（C4 正常长度 + chat 续写 + 64 候选，五方法）：已完成（2026-10-29）。**
**全量检测实验：仍未开始（缺 100 篇、human null 校准）。**

| pilot | 结果摘要 | 报告 |
|---|---|---|
| E4 SwordStamp | fixed-key 换序不变 20/20；semspan 改变 n | [REPORT](pilot_swordstamp/REPORT.md) |
| E1 SemStamp | 换序在 6/9 有效配对改变 z；合并/拆分改变 n | [REPORT](pilot_semstamp/REPORT.md) |
| E3 SAMark | 换序 9/10 精确不变；z 非 null 校准 | [REPORT](pilot_samark/REPORT.md) |
| E2 PMark offline | 换序 9/9 改变 z；n_tests 随 n 变化 | [REPORT](pilot_pmark/REPORT.md) |
| E5 AliMark | 换序 7/10 改变分数；合并/拆分改变候选数 | [REPORT](pilot_alimark/REPORT.md) |

| 第二层 smoke | 结果摘要 | 报告 |
|---|---|---|
| E4 SwordStamp | 接受率 85.45%；clean z 2.869；换序 10/10 不变 | [REPORT](pilot_generation_swordstamp/REPORT.md) |
| E1 SemStamp | clean z 3.762；换序 0/10（z 0.644） | [REPORT](pilot_generation_semstamp/REPORT.md) |
| E3 SAMark | clean z 6.975；换序至浮点精度不变 | [REPORT](pilot_generation_samark/REPORT.md) |
| E2 PMark | clean z 2.620（7/10）；换序 0/10；合并 0/10 | [REPORT](pilot_generation_pmark/REPORT.md) |
| E5 AliMark | clean 分 1.359；换序 0.770；合并 1.506 | [REPORT](pilot_generation_alimark/REPORT.md) |

| 第二层 v2（C4 正常长度 + chat + 64 候选） | 结果摘要 | 报告 |
|---|---|---|
| E4 SwordStamp | clean z 4.109（10/10）；换序 0/10 改变；合并 9/10 | [REPORT](pilot_generation_swordstamp/REPORT_normal_length.md) |
| E1 SemStamp | 接受率 1.96%；clean z 1.862（4/10）；换序 0.951 | [REPORT](pilot_generation_semstamp/REPORT_normal_length.md) |
| E3 SAMark | clean z 7.650；换序不变（≤1.5e-6） | [REPORT](pilot_generation_samark/REPORT_normal_length.md) |
| E2 PMark | clean z 6.354；换序 2.595（−59%）；合并 4.615 | [REPORT](pilot_generation_pmark/REPORT_normal_length.md) |
| E5 AliMark | clean 分 1.459；换序 0.797（−45%） | [REPORT](pilot_generation_alimark/REPORT_normal_length.md) |

以上全部是**机制/合同检查**，不产生 FPR/TPR，也不构成论文结果。

## 逐方法状态

| 方法 | 本地代码 | 远程官方实现状态 | 所需模型 | 当前阻断 | 判定 |
|---|---|---|---|---|---|
| SemStamp | 仅 adapter/认证脚本；无官方 repo | `bohanhou14/SemStamp` @ `97db73d…` 已克隆到远程 `/root/swan_pilot/SemStamp` | c4-sbert + LSH 资产；CUDA | 正式实验缺 100 篇/null；非 OPT 分支需去掉模型守卫 | 第二层 smoke 已完成 |
| PMark | `third_party/SwordStamp/external/pmark` 为空 submodule | `D-Diaa/PMark`（`codex/fair-evaluation`）已部署到远程 `/root/swan_pilot/PMark` | 生成 LLM、mpnet、多通道候选 | 官方 HF 分支需批量重写；vLLM 不可装 | 第二层 smoke 已完成 |
| SAMark | `third_party/SwordStamp/external/SAMark` 为空 submodule | `D-Diaa/SAMark`（`codex/fair-evaluation`）已部署到远程 `/root/swan_pilot/SAMark` | 生成 LLM、mpnet、固定方向/标志模式 | 正式实验缺 100 篇/null | 第二层 smoke 已完成 |
| AliMark | 未找到 | `imethanlee/AliMark` 已部署到远程 `/root/swan_pilot/AliMark` | 生成 LLM、mpnet、密钥序列 | vLLM 模块级 import 需 stub；正式实验缺 100 篇/null | 第二层 smoke 已完成 |
| SwordStamp | `third_party/SwordStamp` 完整代码 | 远程 `/root/swan_pilot/SwordStamp` 完整代码 | 生成 LLM、bge/Provider encoder、spaCy `en_core_web_md` | 正式实验缺 100 篇/null；本地 Python 版本不兼容 | 第二层 smoke 已完成 |
| SWAN | `third_party/SWAN` + S2Match runtime | 已有本地 runner 与冻结资产 | AMR parser（本地 BART 可用） | 新生成需 LLM；检测可复用旧资产 | 可做检测复算，不做新生成 |
| SimMark | 仅冻结分数与 adapter 记录 | 本地无 repo | 句向量编码器 | 无编码器、无生成代码 | Blocked for new runs |

代码可获得，但“可获得”不等于“已冻结”：正式实验前仍需固定 commit、依赖与模型 SHA。上表“判定”指正式检测实验的状态，不否定已完成的合同 pilot 与第二层 smoke。

## 环境事实

远程（第二层 smoke 实际执行环境）：
- RTX 3090 24GB；Ubuntu；conda `py312`；`torch 2.9.1+cu130`、`transformers 4.57.6`、`sentence-transformers 3.1.0`。
- 模型快照：`qwen2.5-3b-instruct`、`semstamp-c4-sbert`、`all-mpnet-base-v2`、`bge-base-en-v1.5`、`minilm`。
- vLLM 未安装（与 torch 2.9 不兼容），以 import stub 绕过；`matplotlib`/`seaborn` 已补装。

本地（写文档/脚本）：
- macOS，PyTorch 2.4.1 仅在 `.venv`（Python 3.9），`torch.backends.mps=True`，**无 CUDA**。
- Hugging Face 缓存只有 `facebook/bart-large` 与 `Qwen/Qwen2.5-0.5B-Instruct`；`models/` 下另有 OPT-2.7B、BART parser 与 tokenizer。
- spaCy 仅安装 `en_core_web_sm`；SwordStamp semspan 论文配置使用 `en_core_web_md`。

## 实验顺序与可执行性

| 顺序 | 文档中的实验 | 当前能否开跑 | 说明 |
|---|---|---|---|
| E0 | 锁定完整流水线与统一提示 | 是 | v2 已固定 C4 语料、64 候选、12 句、chat 模板与同一 Qwen 快照 |
| E1 | SemStamp 固定 N 边界迁移、换序 | v2 已完成 | c4-sbert + Qwen3B chat；接受率 1.96%；clean 4/10、换序 2/10 |
| E2 | PMark online/offline 边界迁移、通道数 | v2 已完成（online） | mpnet + msig=4 + 64 候选；clean 10/10、换序 7/10 |
| E3 | SAMark 换序、方向/方差诊断 | v2 已完成 | mpnet + msig=8 + 64 候选；换序至浮点精度不变 |
| E4 | SwordStamp context/fixed/semspan 消融 | v2 已完成（fixed） | bge + best-of-n + 64 候选；clean 4.109、换序 0/10 改变 |
| E5 | AliMark no-RS/RS、候选覆盖 | v2 已完成（full-RS） | mpnet + block=4 + 64 候选；换序 10/10 改变分数 |
| E6 | SWAN/SimMark 补充对照 | 仅旧资产复算 | 新生成不可行；旧检测可核 |

## 最小补齐路径

1. 把 v2 从 10 篇扩到 100 篇 C4 段落，保持 64 候选 / chat 模板。
2. 处理 v2 的两处生成退化：SemStamp 的 `MAX_TRIALS` 回退（31/78 句）与 SwordStamp doc 8 的复读。
3. 为每个方法跑 5% FPR 的独立 human null 校准（含 attacked-null）。
4. 补做 AliMark no-RS/full-RS 对照，以及连续多次拆合、固定字节、固定有效 `n` 的边界迁移。
5. 固定各仓库 commit 与模型 SHA，产出可复现清单。
6. 认证阶段：小实例穷举与完整检测器一致性。


## 不做什么

- 不用 0.5B 模型或 MiniLM 冒充论文配置后报告 FPR/TPR。
- 不在 macOS MPS 上把 SemStamp 结果与 CUDA 结果混记。
- 不把 SwordStamp 单元测试或分段计数写成水印检测结果。
- 不在代码缺失时用“预期结果”填表。

## 来源

- `third_party/SwordStamp/pyproject.toml`、`.gitmodules`、`external/`、`README.md`。
- `scripts/run_semstamp_certified_defense_v1_wp3.py` 的 `SEMSTAMP_REVISION` 与 repo 检查。
- 本地 `.venv`、`/opt/homebrew/bin/python3.12`、`~/.cache/huggingface/hub`、`models/`。
- 文档 §4–§5 与 [P1 正文](../../论文/01_句界审计与精确评估/P1_句界接口审计.md)。
