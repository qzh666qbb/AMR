# S01/S02：恢复6个同SHA资产，三份密封输入仍缺

> 本报告保留为11月2日的历史查找结果。11月3日扩大搜索到现有压缩包后，
> 三份输入已全部同SHA恢复并部署；当前状态见[恢复报告](../recovery_assessment2/RECOVERY_AND_ACCOUNTING.md)。

2026-11-02。本轮实际搜索本地工作区、HF缓存、Downloads及当前远端
workspace/HF缓存。只按目标文件名及小型HF blob核算SHA，不读取正文进报告。
本地189个、远端68个候选文件均未匹配原9个缺失资产；未声称搜索了所有
历史服务器、备份或压缩包。

随后从`AbeHou/SemStamp-c4-sbert`固定revision
`a77dce8530e100ac1101981e4be390546c1cb282`真实恢复5个公开tokenizer文件，
与v4冻结SHA逐项一致，保存在本目录`recovered/`，没有改写旧协议或资产。
详见[TOKENIZER_RECOVERY.json](TOKENIZER_RECOVERY.json)。

后续还从NLTK官方公共Punkt归档恢复了原`english.pickle`，433305字节、
SHA `dda37972ae88998a6fd3e3ec002697a6bd362b32d050fda7d7ca5276873092aa`
与冻结值完全一致。只按归档成员读取二进制并校验，未加载或执行pickle，
未改写旧资产路径。详见[PUNKT_RECOVERY.json](PUNKT_RECOVERY.json)。

剩余3项：

- v12 `sealed/source_rows.jsonl`
- v15 `sealed/generation_checkpoint.json`
- v16 `sealed/supplement_checkpoint.json`

其中3份密封数据是继续原3000来源实验的实质依赖。现有用户授权允许另立
延长资源预算的后继，但不能替代这些原始输入，不能用新抽样补齐并冒称原
实验重放。当前没有执行新profile、模型评分、阈值、FPR、TPR或certificate。

S01原83,540,900 all-allowed pairs/约86.65h双回放，S02原≥75.3111h
下界均按原记录保留；不是本轮实测性能，也没有仅抬门就宣称实现容量通过。
后继还需恢复密封输入、验证容量与完整native-tokenizer合法性。

审计：[本地](LOCAL_AUDIT.json)、[远端](REMOTE_AUDIT.json)。
