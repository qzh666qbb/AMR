# cycle1 复现范围与公开包

日期：2026-10-24。结果是固定 pilot 的 No-Go，正式四阶段验证未完成。
以 [FINAL_REPORT.md](FINAL_REPORT.md)、[CLOSEOUT.json](CLOSEOUT.json) 和
[SHA256SUMS.json](SHA256SUMS.json) 为准。

## 包内内容

`public_reproducibility.zip` 保存：

- `experiments/semantic_sequence_cycle1/` 下的协议、结果、诊断修正、检查、
  标注状态、进程收口、阶段状态、收口报告和证据哈希；
- `src/core/semantic_sequence.py` 和自有解析审计/评分辅助代码；
- 生成与解析脚本、两套保存产物检查及工程测试的源码快照；
- 固定依赖版本、外部资产 SHA 与历史参考文件 SHA；
- 包内 `MANIFEST.sha256.json`，逐个校验其余所有成员字节。

包中不含 SYMBOL_MAP 的模板图 payload、Bank 图、第三方归一化源码、
模型/分词器权重、来源或生成正文、实际图、provider 回执、标注正文、
PropBank 数据、GPU 访问辅助模块、凭据、本地配置或私有路径清单。
保留的是这些资产的哈希与版本信息。
`public` 指仅采用允许的公开材料范围，不表示文件已经发布到外部。

## 只重放工程检查

解压后从包根目录运行。此操作没有 API、parser 或 Embedding 推理。
依赖使用包内 `requirements-engineering.txt` 中的版本。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-engineering.txt
.venv/bin/python scripts/test_semantic_sequence_cycle.py
.venv/bin/python scripts/package_semantic_sequence_closeout.py --verify-only public_reproducibility.zip
```

最后一条适用于原工作区的 zip 路径；若从解压后的包目录验证，应把原 zip 的实际路径
传给 `--verify-only`。它只读取 zip，不运行其中的代码。
七个测试方法验证 2,520 排列、560 个小编辑路径实例、精确重放、
无序同分、局部擦除、出现位置去重、预算弃权及写入提示合同。
这是工程夹具，不是水印有效性的实验结果。

## 完整保存产物审计

以下命令仅适用于有权限读取原私有运行目录和原外部资产的原工作区，
不是仅凭公开包可完成的复现：

```bash
.venv-swan-positive/bin/python scripts/check_semantic_sequence_cycle.py
.venv-swan-positive/bin/python scripts/check_semantic_sequence_closeout.py
```

私有材料必须与 FREEZE/PARSER_FREEZE 中的哈希一致：
生成提示和分配、54 个意图/响应/provider 回执、三个开发文档、
24 个输入/目标/实际解析、归一化修正详情和四份空白标注材料。
源码、官方归一化、spaCy 模型及 PropBank 资产也必须符合对应记录。
补充检查会写入新的检查时间记录；已有归档 zip 和清单不会因此自动更新。
需要保留逐字封存状态时，应在隔离副本中执行。

这些脚本复核保存材料，不能产生独立人工标签，也不能评估 G2/G3/G4。
原生成和 parser 脚本仅作为历史源码快照提供，当前版本已经失败并关闭，
不应以复现为由重新运行 `prepare`、`generate`、`parse` 或旧 `summarize`。
旧 `summarize` 保留了原归一化入口错误；正式辅助覆盖采用追加修正记录。

## 环境与依赖边界

开发审计环境为 Python 3.9.6；numpy 2.0.2、penman 1.3.1、
requests 2.32.5、spaCy 3.8.2、en_core_web_sm 3.8.0、NetworkX 3.2.1。
原神经解析使用 Linux NVIDIA CUDA、torch 2.4.1+cu121、amrlib 0.8.0、
transformers 4.45.2、penman 1.3.1、FP32、4 beams，关闭 TF32。
源码与运行端模型资产版本均由 SHA 绑定。

spaCy/PropBank 归一化资产的当前 SHA 与继承的 alignment_review1 资产清单一致；
cycle1 自身冻结了版本与 PropBank SHA，但没有另外在生成前复制一份完整 spaCy 文件清单。
该来源链在 SUPPLEMENTARY_AUDIT 中明确记录，不表述为新的独立模型资产冻结。
完整模型与第三方资源应从有权限的原始渠道获取，包内不再分发。

## 哈希验证

原工作区 `SHA256SUMS.json` 记录本轮报告、原结果、修正、代码及根目录状态文档。
它排除自身、zip 和 PACKAGE_VALIDATION，避免循环哈希。
zip 内的 `MANIFEST.sha256.json` 则覆盖包内除清单自身外的所有文件。
包外 `PACKAGE_VALIDATION.json` 记录 zip SHA、成员数量、字节校验和隐私扫描结果。

包采用明确成员白名单；隐私扫描核对封存文本、图与回执片段不会出现在成员正文，
并检查凭据模式、私有路径与访问端点。原始私有材料不写入扫描输出。
这类扫描用于验证本包的内容范围，不作对所有可能敏感信息的形式化保证。
