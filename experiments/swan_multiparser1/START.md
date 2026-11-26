# X03 多解析器消融：已部署并启动持久队列

2026-11-02。后继冻结 SHA256：
`47217e6ae90ca9622291a305481182089a5d9f4f6afc64261ff448fdb6df1373`。

原 amrlib、独立 AMRBART checkpoint、两者联合三臂读取完全相同的文本候选，
使用固定目标 Bank A 和同一官方归一化、S2Match 匹配及 0.65 命中规则。
联合统计为两 z 相加除以 sqrt(2)，三臂分别全流程重新校准，不假设解析器独立。
Bank A 由原解析器构造，写入同样来自原解析器，因此这是固定 SWAN 系统的读回
增量审计，不能作为解析器中立训练条件下的排名。

400 calibration + 400 独立 human-source Null、5 条件，4000 行；
12 pilot + 60 main，固定 A 写入臂、5 句界条件和每文16个全新复述，
1512 行；合计5512行。全部输入由父生成端点封存后绑定，不按得分选择来源。
攻击使用父实验已经选择的同一文本，不能称为针对联合解析器的自适应攻击。
本项不新增付费调用；真人质量复用父端点回收，不代填，不提前输出 TPR/ASR/ATR。

两套解析均从新缓存开始，所有图先封存再评分；分别记录完整分母、擦除、
单独命中/共同命中、耗时和逻辑匹配成本。AMRBART 使用作者原生 tokenizer、
统一输入格式、5 beam、FP32、eager attention、关闭 TF32；原解析器保持4 beam。
输入不截断，超出原生1024限制作为擦除，保留文档分母。输出达到1024或缺
自然 AMR EOS 不视为完整。

原生解码保留 OK/FIXED/BACKOFF、token IDs、节点、诊断及图 roundtrip。
另用不补括号、不重编号、不补缺失三元组的严格 pointer 语法交叉核对。
只有无诊断的 OK、图结构未改变且 roundtrip 通过才可计分；BACKOFF 固定图
绝不作为水印证据。严格语法不能验证的输出记为“修复或语法未证实”，
不能全归因于解析器语义错误。

本地10项、远端10项测试通过，覆盖原生词表/解码、回退/静默修复排除、
输入不截断、输出自然终止、诊断捕获、完整分母、source-role隔离、同分阈值、
候选一致性及恢复证据校验。权重实际完整加载：409,325,568参数，
全部FP32；missing/unexpected/mismatched keys均0，加载诊断0。
这项完整加载是本地CPU静态检查，未执行模型推理。

远端165个冻结文件、8个AMRBART资产、9个原解析器资产、GloVe和1471个
任务环境文件逐SHA通过，真实S2Match自匹配双回放1.0。
持久队列进程已启动，排在 independent_endpoint1 之后；manifest SHA256：
`aaacfb9bc7afa6390faa075781cbc9706761e93aece3c35bba813ec88864188c`。
部署后磁盘余量4,034,285,568字节。CUDA双回放将在队列获得资源后执行，
当前新推理、检测结果、正式效用结果均0。

运行器：[run_swan_multiparser1.py](../../scripts/run_swan_multiparser1.py)。
解析适配：[swan_amrbart_audited1.py](../../scripts/swan_amrbart_audited1.py)。
正式完成以 RESULT、AUDIT、TERMINAL 及 SHA 相互核验为准。
