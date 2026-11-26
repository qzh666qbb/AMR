# 正常长度句数守恒 pilot：后继已排队

2026-11-02。后继已部署至原补实验隔离工作树，远端依赖与冻结来源 SHA 校验通过。持久调度器当前状态为 `waiting_for_predecessor`：等待正在运行的 W01 迁移 supervisor 释放锁后启动。本文件不代表 CUDA readiness 或生成完成。

- 继承64次完整调用，累计记录费用0.0106911美元；截至部署核验时，新调用0、未知消费0。
- 累计调用保护6400次、累计费用保护20美元；已付费响应只有请求内容相同时才重放。
- 5项本地无付费回归检查通过：历史计费只计一次及请求变更拒绝；未知响应不重试；候选警告与未归属警告分开处理；付费后解析前暂停恢复；完整50请求与官方循环逐字段一致。
- 远端队列 manifest SHA256：`90869893b1087f83df9ebb9c7cbc2412f471120ec851813094b6caa5f2fdf02a`。
- 原 supplement1–3 停止记录保留。新缓存和结果独立保存；没有导入旧候选评分。
- 最终检查入口为 `PILOT_RESULT.json`、`STATUS.json`、`READINESS.json` 及私有队列终态。只有完整8篇pilot分母完成后，才判断这份生成方案的资格覆盖；不能直接当作正常长度攻击结果。

运行器：[run_swan_supplement4.py](../../scripts/run_swan_supplement4.py)。测试：[test_swan_supplement4.py](../../scripts/test_swan_supplement4.py)。
