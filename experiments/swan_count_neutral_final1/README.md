# final1 手动执行入口

状态：预执行。当前没有预算授权、模型调用、人工质量标签或最终检测结果。
所有命令必须在同一终端串行执行；不要并发运行 `prepare/check/status`。

## 1. 冻结与离线检查

```bash
cd /Users/bytedance/AMR
source .venv-swan-positive/bin/activate
export PYTHONPATH=scripts

python scripts/run_swan_count_neutral_final1.py prepare
python scripts/run_swan_count_neutral_final1.py check
python scripts/run_swan_count_neutral_final1.py status
```

`prepare` 只创建文件并计算本地环境哈希，不调用生成 API、parser 或
S2Match。已有 manifest 时它等价于 `check`，不会覆盖冻结合同。

## 2. Pilot 授权后运行

只有明确授权 **USD 27.13 / 9601 calls** 后，才在同一终端依次执行：

```bash
python scripts/run_swan_count_neutral_final1.py record-price \
  --evidence-file /ABSOLUTE/PATH/deepseek-official-price-evidence.txt \
  --input-price 0.30 --output-price 1.20

python scripts/run_swan_count_neutral_final1.py authorize --phase pilot \
  --max-calls 9601 --max-cost-usd 27.13 \
  --authorized-by "真实授权人" \
  --authorization-text "对 final1 pilot 的明确独立授权原文"

python scripts/run_swan_count_neutral_final1.py run --phase pilot \
  --max-new-calls 9601
```

价目证据必须是最近24小时内实际读取的官方页面文本，包含官方 URL、
模型名及明确费率。不要把本目录的预注册价目摘录当成新核验。
可把 `--max-new-calls` 设得更低以分段运行；它只能在新槽开始前暂停，
不能重发已开始但不确定的请求。

## 3. Pilot 双人盲评与门

生成全部终态后依次导出、由两位不同真人独立填写模板，再冻结标签：

```bash
python scripts/run_swan_count_neutral_final1.py export-quality \
  --phase pilot --kind baseline
# 两位评审分别生成 review_A.json 和 review_B.json
python scripts/run_swan_count_neutral_final1.py finalize-quality \
  --phase pilot --kind baseline

python scripts/run_swan_count_neutral_final1.py transform --phase pilot
python scripts/run_swan_count_neutral_final1.py export-quality \
  --phase pilot --kind pair
# 两位评审分别生成 review_A.json 和 review_B.json
python scripts/run_swan_count_neutral_final1.py finalize-quality \
  --phase pilot --kind pair

python scripts/run_swan_count_neutral_final1.py gate --phase pilot
```

本执行代理不能代填真人评审。pilot 失败即进入分支 C，不解封 main
正文，不修改 prompt、停止规则或质量门。

## 4. 后续阶段

main 上限为 **USD 1694.88 / 600000 calls**，必须在 pilot 通过后单独授权，
pilot 授权不继承。main、human 构造、双盲质量和 Gate A/C/D 全部完成后，
才允许冻结检测计划。检测严格按以下顺序：

```bash
python scripts/run_swan_count_neutral_final1.py freeze-detection-plan
python scripts/run_swan_count_neutral_final1.py detect --stage gate_b_calibration
python scripts/run_swan_count_neutral_final1.py detect --stage gate_b_positive
python scripts/run_swan_count_neutral_final1.py detect --stage calibration
python scripts/run_swan_count_neutral_final1.py detect --stage positive
python scripts/run_swan_count_neutral_final1.py detect --stage test
python scripts/run_swan_count_neutral_final1.py analyze
python scripts/run_swan_count_neutral_final1.py audit
```

每一步都会从原始质量标签和保存的 score vectors 重算门。任一计划检测
对象出现 parser/S2Match 缺失即停止确认性结论，不将缺失默认成 red，
不在 test 后调整阈值。
