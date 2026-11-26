# X03 真实质量回收后继

该工具复用独立Bank端点的两份真实人评及必要的第三人裁决，不新增生成、
不修改原multiparser1冻结或已经选出的攻击，不代填标签。

在三解析流程机器TERMINAL与父端点TERMINAL均完成后，校验原始图/评分/
攻击选择封存及SHA；从封存逐行结果重新构造摘要，严格绑定
`source_id + "-a"`与已选择candidate。分别计算三检测流程的质量合格
clean检测比例、ASR与public代理ATR，完整来源分母保留质量失败。
零资格分母返回不可估计，不写成0%或100%。

两人质量格式与父端点相同，实际回收为0。该工具不提供句界条件的人评，
也不把固定父攻击写成针对集成解析器的自适应攻击。

入口：`scripts/collect_swan_multiparser1_quality.py --out 原X03目录
--parent 原独立Bank端点目录 --first 真人1.csv --second 真人2.csv
--destination 新回收目录`，有分歧时添加`--adjudication 真人3.csv`。
