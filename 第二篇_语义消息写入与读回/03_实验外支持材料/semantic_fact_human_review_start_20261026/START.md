# 96＋96载体小试：开始真人评审

2026-10-26。按用户要求完成评审包完整性、字段、数量、源码和生成冻结SHA
检查。当前进入真人填写交付阶段；没有向他人发送材料，真人已完成0项。
两套材料标签仍空白，本记录不代表语义评审完成或载体门通过。

## 分别交给两位真人

- [评审者1材料](../../experiments/semantic_fact_carrier_pilot1/private_review/reviewer1.zip)
- [评审者2材料](../../experiments/semantic_fact_carrier_pilot1/private_review/reviewer2.zip)

每位评审者只拿自己的压缩包，解压后先读 `INSTRUCTIONS.md`。
每人完成192行 `facts.csv`、96行 `pairs.csv`，共288项。
两人独立判断，不互看，也不用模型代填。无需实名，用不同真实评审代号。
管理员目录、计划符号、目标事实及另一位评审答案均不交给评审者。

## 填写顺序

1. **先完成facts.csv。** 读实际文本，填写实际发送者、接收者、物品、
   发生状态、可读性、明确状态、质量和解释。每个明确事实必须有精确
   字符证据；证据用 `evidence_json`，位置从0起、左闭右开，quote逐字匹配。
   状态必须是 `completed`、`planned_not_occurred`、`other` 或 `unknown`；
   只凭动词时态、愿望、可能或引语不能补出明确发生状态。
2. **再完成pairs.csv。** 对照源文实际意义与复述，分别判断事实、
   明确状态和事件次序是否保留，填写 `yes/no/unknown` 及两侧精确证据。
   忠实保留错误源文可以记保留；不能用“是否符合计划”替代这一判断。
3. **最后填写reviewer.json。** 填实际评审代号、实际带时区完成时间，
   完成真人独立评审后才填写真人和独立声明。不要提前把空白包标成完成。
4. **交回完整目录或压缩包。** 保留全部文件、原ID、原文、公共字段、
   行数和CSV列名。unknown、无法判断和缺失文本都保留；notes不能空白。

包内 `text_words.txt` 提供字符索引，完整证据格式以 `INSTRUCTIONS.md`
为准。可分多次填写，但最终需完成全部行；不要因样本难判断而删除它。
材料含封存生成文本，只用于本研究，不进入公开复现包。

## 回收与评门

两位评审者完成后，上传两套完整回收包，或将完成文件放回工作区对应
`private_review/reviewer1`、`reviewer2` 目录。回收包内若只有一套完成，
先检查该套完整性，不进行双人最终评门。

管理员使用已冻结的隔离入口：

```bash
.venv-swan-positive/bin/python scripts/collect_semantic_fact_carrier_reviews.py collect
```

回收检查真实独立声明、精确证据、ID/正文未改、完整分母及两位不同评审者。
发现分歧后生成不含答案键的第三人裁决材料；第三位真人完成后再评门。
目前空白材料已经确认，不重复运行写入式collect去产生新的空白失败记录。

冻结载体门保持：写入正确及复述事实/明确状态/次序保留各至少90%，
24场景配对bootstrap的95%区间下界各至少80%，unknown计未通过。
复述目标符合度另报，防止把“保留错误原句”误写为正确通道。
只有标签回收及裁决完整后才评门；这一步不运行AMR、Embedding或盲解码。

原始[人工交付说明](../../experiments/semantic_fact_carrier_pilot1/HUMAN_REVIEW.md)、
[冻结协议](../../experiments/semantic_fact_carrier_pilot1/PROTOCOL.md)和
[本次交付状态](STATUS.json)分别保留。本记录没有改动原材料、评分或门限。
