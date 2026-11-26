# X03 独立解析器资产已恢复，推理尚未执行

2026-11-02。

模型为作者发布的
`xfbai/AMRBART-large-finetuned-AMR3.0-AMRParsing-v2`，
固定revision `12f7e78e3dfa6f37ddbbf77c4c152b4fc39bc512`。
8文件下载完成并再次SHA核验；权重1,637,686,081字节，
SHA256 `febdb7fe8d8295dfbd560e790c741e13ed92f717144dfbf73112f168bc98c3c0`。
本地目录`models/amrbart-amr3-v2-12f7e78e3dfa/`及其`ASSET_MANIFEST.json`。
该权重是独立checkpoint，仍属于BART家族，不能说成独立架构。

作者原生代码已通过gh的公开raw/仓库archive入口取得。
普通gh API/clone的认证失败不再构成代码资产获取阻塞。
权威仓库为`goodbai-nlp/AMRBART`，不是HF用户名对应的同名仓库。
固定commit `37e5742411e74d4269c33e8f2c5f5a8a0ed51241`，
由公开commit feed解析并以该commit的README核验。
归档SHA256 `cb3d6caea7593201246185656e937a5080c796f9bced9086ea651032352b00d2`；
75文件逐项SHA记录于
`third_party/AMRBART-37e5742411e74d4269c33e8f2c5f5a8a0ed51241/LOCAL_SOURCE_MANIFEST.json`。

本地transformers4.45.2已成功实例化原生AMRBartTokenizer，
没有补token：词表/encoder均53228，与checkpoint相同；
AMR BOS/EOS为53226/53227。未运行模型推理。
原生输入需要统一格式后缀`<AMR><mask></AMR>`，
解码需要原生tokenizer及后处理，不能套用amrlib的旧反序列化器。
代码自身含修复/回退逻辑，后继必须记录OK/FIXED/BACKOFF、
截断、诊断日志与图roundtrip，不能把回退的固定图作为有效证据。

下一步：冻结适配及模型配置，CUDA排队双回放；
同候选两解析器消融及新检测流程整体重校准、独立Null误报。
源码获取和tokenizer可用都不等于多解析器实验已完成。

后续进展：已完成原生CUDA适配和恢复审计，全部8个模型资产已传至远端并
核验原SHA。新增5512行三臂后继已经冻结、部署、通过本地及远端各10测试，
持久队列已启动，排在独立Bank端点后。详见
[多解析器启动记录](../swan_multiparser1/START.md)。
仍未执行CUDA推理或取得效用结果；模型独立性仅到checkpoint层。
