# 独立模板库精确泄漏审计协议

日期：2026-11-09  
状态：执行前范围冻结，随后一次性只读运行

## 目的

执行因果链设计乙七中不占 GPU 的精确重叠检查，确认三套模板库来源、校准、
独立 Null 与 endpoint 来源之间不存在相同来源编号或相同正文 SHA256，并确认
三套基础模板库不存在完全相同的模板字符串。

## 冻结范围

- 服务器根目录：`/workspace/swan-elastic-reconstruct`。
- 来源组：public/target-A/target-B 建库来源、calibration、independent null、
  endpoint pilot、endpoint main。
- 条件变换会复用来源编号并改变正文；校准和 Null 的来源身份固定取 `clean` 行。
- 模板组：endpoint 实际绑定的 public/A/B 三套基础库。
- 校验：来源编号交集、正文 SHA256 交集、模板字符串交集、Bank 结果绑定、
  calibration/endpoint Bank 载荷一致性。

## 判定

所有组内正文哈希唯一，任意两来源组的编号和正文哈希交集为零，三套基础库
两两模板字符串交集为零，两个消费者绑定同一 Bank 载荷，则精确泄漏审计通过。

## 边界

本审计不判断语义近重复、同一新闻事件或发布者重叠，不运行解析器、检测器或
生成模型，不读取 endpoint 分数，不支持攻击成功率、质量或跨库迁移结论。

