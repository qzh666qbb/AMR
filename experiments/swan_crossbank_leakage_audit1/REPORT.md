# 独立模板库精确泄漏审计报告

日期：2026-11-09  
终态：精确身份审计通过；语义近重复未审计

## 结果

- 七个来源组分别包含：三套建库来源各100篇、校准400篇、独立Null 400篇、
  endpoint pilot 12篇、endpoint main 60篇。
- 七组内部均无重复正文 SHA256。
- 21个两两比较中的来源编号交集与正文 SHA256 交集全部为零。
- public、A、B 三套实际绑定模板库各50个唯一模板；三组两两完全字符串交集均为零。
- calibration 与 endpoint 绑定的 Bank 结果、终点和模板载荷逐项一致，且 Bank
  结果文件 SHA256 与两个消费者保存的绑定值一致。
- 服务器只读执行；未复制密封正文、prompt 或模板正文，本次不占 GPU。

## 元数据观察

两个 `BANK_BINDING.json` 的 `calibration_freeze_sha256` 字段值不同。calibration
侧值等于 calibration2 的 `FREEZE.json`，endpoint 侧值等于 endpoint2 自身的
`FREEZE.json`。实际 Bank 载荷完全一致，endpoint 另有独立
`DETECTOR_BINDING.json` 绑定 calibration 终点和阈值。该字段命名差异不构成
精确来源或模板泄漏，后续审计应继续单列记录。

## 结论边界

乙七的精确编号、精确正文和精确模板重叠项通过。语义近重复、事件级重叠、
跨库迁移率、多库检测性能和人工质量不在本次范围内。

