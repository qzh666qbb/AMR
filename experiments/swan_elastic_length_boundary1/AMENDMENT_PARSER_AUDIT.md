# 执行修正：amrlib图恢复审计缺口

2026-10-14，短文本calibration阶段已保存192/1000行后停止。

`STDERR.log`出现amrlib `PenmanDeSerializer`的重复概念修复以及
`Initial node constructed when triples not empty, ignoring token`提示。
当前AMRRecord只保存恢复后图的PENMAN decode/round-trip warning，未保存
上游反序列化的逐Span记录。图合法且round-trip相同不能替代该审计。

输入manifest、Bank、Parser模型、检测器、参数、旧calibration不变。
现有结果和缓存保留，当前目录不再恢复为完整成功实验。

新运行目录将使用同一冻结输入内容与新增外置日志绑定器：

1. 在amrlib反序列化调用期间捕获amrlib/penman日志，逐输入Span绑定所有
   尝试beam及选中beam；绑定失败或图为空则停止。
2. 独立JSONL审计存Span SHA、原AMR输出SHA、warning/error及attempt结果，
   不改变反序列化参数、beam选择或图三元组。
3. 新缓存不复用缺上游审计证据的旧记录。
4. GPU对同一批输入的插桩/未插桩输出做逐字比较；另从旧partial取固定
   前缀核对重解析输出和统计量。
5. 以新目录和runtime manifest重新运行全部冻结队列，审计完成后才判定。

这是日志证据修正，不是用已观察的分数调整检测器或calibration门限。
旧192行只保留为partial，不能计为完成的calibration cohort或正式FPR结果。
