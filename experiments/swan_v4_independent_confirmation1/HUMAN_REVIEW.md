# 独立真人质量回收

生成完成后自动提供 private/human_review/PACKET.json 及两份CSV。
每人独立阅读context/text，不读取目标Bank、得分、HUMAN_LINKAGE或他人答案。
生成允许合理虚构细节；评估英语语法完整、主题上下文连贯、无AMR或占位符泄露，
分别填写grammar_pass/coherence_pass/no_AMR_leak的0或1；
填写本人reviewer_id及is_human=true。未评项留空。

两名不同评审完成全部250项后，运行：
`python scripts/run_swan_v4_confirmation1.py collect-human`。
材料在隔离runtime内；不要复制旧实验答卷或由模型补填。回收脚本保留缺失、
质量不合格和完整分母，保留每版答卷SHA；完整性检查不替代评审真实性。
