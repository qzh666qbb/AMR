# path0 同源补全后继

2026-11-02，用户授权“都补一补吧”。原 Stop、旧 Null 结果和来源保持。

PROTOCOL.md 是原 INPUT_MANIFEST 绑定的 development2 工程协议，逐字保留；ORIGINAL_SCIENTIFIC_PROTOCOL.md 是其引用的完整科学协议。

旧逐行结果及压缩候选证据不完整，因此新缓存重算1000校准、200×6 Null及50×6正例。核心依赖逐字等于原runtime；两臂共享AMR，Bank100、batch16/request128、FP32、hops3/span80/capgap12/longgap40、center .65、green .75、p2=p3=.18不变。TF32关闭。

先执行全部50个正例生成，再开始检测。四层固定2句×9–12词、3句×9–10词、4句×9–10词、4句×11–12词，共最多161句。每句官方10模板×5尝试，S2Match≥.75，50输出tokens、temperature .7、top_p .9。模板抽样沿用已验证官方RNG，全部候选模板索引及长度提示在GENERATION_ASSIGNMENT.json中预封。deepseek-flash，最多8050次请求，累计25美元保护，保守最多22.73964美元；记录usage估算，不将其称为已核账单。没有历史调用复用。

首个耗尽句槽使该文档自动资格失败，继续下一冻结来源，全部失败保留50篇分母；不按检测结果重新生成。所有生成完毕后两臂分别从row0校准，保留六个alpha曲线和完整证据。自动资格至少40/50仅为工程样本充分性；独立真人质量缺失时不作最终开发Go。两名独立真人盲审grammar/coherence/no-AMR-leak，双方三项均通过才为真人质量通过；全部50篇提供材料，缺失/分歧保留分母并记未通过，不能由模型代填。

CUDA准入低于3072MiB、parse余量低于512MiB、OOM或磁盘余量低于1GiB保存断点exit75。这不是方法失败；磁盘须等待可用资源，不删旧数据。只把同步绑定到候选的生成parser/normalizer/template诊断记拒绝；检测沿用原恢复审计及非法边剔除，无法绑定的诊断或未知消费永久halt。所有已付响应原样重放，HTTP重试0。没有72小时或整卡80%永久停止门。
