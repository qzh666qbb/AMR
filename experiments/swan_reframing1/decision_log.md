# 纠偏决策日志（只追加）

## D001 — 2026-09-18：按新清单启动纠偏

依据：用户明确要求执行根目录 `任务清单.md`，该清单优先于旧协议、
旧执行授权和历史记忆。当前阶段仅允许证据复制/哈希、文档修订、
纯函数统计与合成文本单元测试；新增生成、神经 parser、S2Match、
检测调用暂停。新付费运行需要具体新预算与独立授权。

本轮前的工作区已经发生归档与部分措辞修订，因此 `pre_reset_*` 表示
本轮接续时的状态，不伪称回溯到此前清理前。保留全部现有历史目录，
不恢复用户删除/移动的文件，不重置工作区。

旧规则处理：

- `confirmation3` 保持零调用，按新清单停止；不再视为下一活动实验。
- 旧“16/16 接受槽、禁止保留 fallback、每槽 7–12 词”只描述旧实验；
  新协议按文档长度停止、如实保留官方 fallback，注入接受数不作为
  检测结果驱动的纳入门。
- 人工组合图 `D(g1,g2)` 仅为 `synthetic_scorer_diagnostic`，
  不识别真实文本中的 parser 或归一化因果贡献。
- 旧 A/B 两个 15 单元变体和共同阈值不能替代新 `C2 vs C0`
  句数守恒主实验及条件特异 FPR 校准。

快照范围：根目录 Markdown 和 experiments/archive/artifacts/scripts/paper
中的普通文件（排除凭据、git内部、临时文件、字节码、符号链接及本轮
输出树）。将拟修订的根文档、归档 Markdown/TeX、三个诊断报告另存
原始字节副本。模型/向量/依赖树沿用历史依赖哈希，不作为结论文件改写。

当前允许运行的基础设施脚本：`scripts/freeze_swan_reframing.py`。
此脚本不导入任何实验 runner，不调用模型、parser、S2Match 或检测器。

## D002 — 2026-09-18：P1/P2证据与术语纠偏

新增TERMINOLOGY及统一字段，核心文档修订并保留P0原件；归档叙事、
旧计划、旧论文入口添加superseded/erratum。旧论文子节正文保留，
由整个目录ERRATUM及main/draft可见标记限定。三个诊断report只修订
解释，summary/checkpoint/manifest/旧审计哈希不改。

CL01--CL14分别绑定一个必要主端点；保存端点需文件哈希及JSON路径匹配。
未来主端点缺失自动降级，探索性证据不可替代。旧C5拆分人工D诊断与
真实候选关联；旧C6撤回真实文本parser必要性主张。完整逐项裁决见
claim_errata.md和composition_diagnostic_erratum.md。

保留历史250篇191/250、218/250的不同预算口径；249/250仅低分覆盖。
30篇A-B-A仅短文本行为事实；正常长度N守恒/真实匹配/条件FPR未完成。
历史质量标签不得追认为新协议双人盲人工评审。

7项主张合同测试通过；新增audit_swan_reframing.py仅允许文档修订清单，
任何历史原始数据、manifest或实验脚本变化都会使审计失败。

## D003 — 2026-09-18：公式接口区别与样本量设计

通过AST只抽取官方两个函数，mock全部图处理，验证3366个数值返回。
官方直接AMR入口N<2返回NaN，预解析入口N=1仍算z；数学上默认
lambda=.25时z_max(1)=sqrt(3)<2.33。没有实际模型或检测调用。

新增6项统计测试，共13项定向测试通过，包括精确配对功效与全枚举
结果比较、保守同分校准、单侧方向及Holm校正。
statistical_design.md选定至少200个完整质量配对；H1--H3 Holm .05，
H2点估计下降至少.10，设计假设真实差.20。在discordance .30--.50
三种假设下联合功效.9979/.9915/.9694，假设不来自pilot拟合。
主协议尚待把最大分配、流失、控制来源与完整执行合同一起冻结，
不得把这个计算文档称为已完成final1预注册或实证门通过。

## D004 — 2026-09-18：final1预执行设计、盲变换与来源封存

创建独立swan_count_neutral_final1协议/分析/停止/质量规则及claims草案，
尚未生成最终manifest，不能称全部预注册冻结完成。固定8 pilot、
500 main、4000 calibration和4000 test；main至少320个基线质量合格、
C2构造/质量率各>=.80、共同完整配对>=200。先冻结全部质量，再以
独立C0 calibration判断整组TPR>=.80；H1–H3使用条件特异阈值。
没有按观测修改以上门，未产生新模型/parser/S2Match/检测结果。

新的case-sensitive变换仅替换两个标点；验证真正的边界offset，
而不只检验总N。候选选定后的核验失败不重选。C3为相同split及另一
merge的标点匹配边界控制，不能声称纯标点因果隔离。C4明确为已知
原跨度及编辑记录的oracle精确恢复，不声称成熟防御或独立发现。
合并后保持句中大写的首词限定专名/I，这一规则来自英语正字法，
在接触任何新生成文本之前写入。语义关系仍须真实双人盲评。

25项合成/隔离测试通过：token/边界/标点/恢复、缩写/列表/Unicode、
无失败重选、100词停止、历史CSV/归档/prompt/window身份、左右盲包、
缺评/同身份/包篡改/提前检测的冻结拒绝。测试只调用本地Punkt分句和
人工句法桩，不运行真实神经句法/AMR parser或S2Match。

从全新C4 shard13固定行序扫描8513条，排除5条，已封存8508个来源。
prior_identity_snapshot覆盖experiments/archive/artifacts及根数据文件，
凭据路径不读取；只输出汇总和哈希，不浏览main/control正文。
source_manifest和sealed文件通过独立check；后续仍需环境、预算、
执行runner及整包审计，原始来源不再重分配。

2026-09-18官方DeepSeek价目核验：deepseek-flash展示版本V4.1-Flash，
高峰输入cache miss .30 USD/M、输出1.20 USD/M。按8192字节请求上限
加1024输入token预留，pilot最多9601调用/27.13 USD，
main最多600000调用/1694.88 USD；均尚未授权，新请求数为0。

## D005 — 2026-09-18：final1 可执行合同与检测恢复边界

在任何final1模型/parser/S2Match/检测观测产生前，实现并测试完整执行链：
逐调用整数nanodollar预留和hash-chain journal、首次100词/最多24槽停止、
确定性C0--C4变换、双人原件重算、human匹配、条件阈值、Gate B/E、
bank50全向量、精确McNemar/Holm、Clopper--Pearson、source bootstrap
及A/B/C分支。运行顺序固定为Gate-B calibration、Gate-B positive、
条件calibration、positive、test；阈值在下游评分前单独落盘。

生成恢复重建官方prompt、模板随机序列、target、score seed、provider
响应和usage。检测缓存键包含精确单元文本、原文绝对跨度、parser/bank/
S2Match revision；每个单元用fsync的hash-chain保存raw图、实际候选图和
50组P/R/F1。开始但没有完整终态的parser/S2Match操作不重试、不记red，
对应确认阶段停止；完整产物可在不加载parser/S2Match时重建统计。
官方图函数内部“warning后返回原图”的路径升级为显式失败，避免把
normalize/template异常静默解释为真实候选表示。

来源共8508个，固定8 pilot、500 main、4000 calibration、4000 test；
main/control正文仍封存。60项合成与隔离测试通过，没有调用真实生成
API、神经parser或S2Match。程序audit只证明保存产物可重放，不冒充
清单P13要求的独立人工审计；本执行代理不会填写两位真人评审标签。

pilot合同上限为9601 calls / USD 27.13，main为600000 calls /
USD 1694.88。旧授权不继承；每阶段还要求最近24小时官方价目证据。
本条只记录预执行决策，不代表预算已授权、Gate已通过或实证已完成。

## D006 — 2026-09-18：冻结后审计纠正历史脚本边界

首次预执行manifest冻结后的P0审计发现，为保存final1中间图而对受保护
历史包装器`scripts/run_swan_positive_collection.py`增加了34行追踪代码。
当时无授权、无调用、无生成文档，故删除仅由本轮创建的manifest、
environment lock、预算/schema和授权模板；不改来源封存或历史结果。

同一追踪逻辑移至新文件`swan_final1_runtime.py`，历史包装器恢复P0字节。
73项测试再次通过，P0审计恢复为82份原件、0个越界修改。此纠正发生在
任何实验观测前，不修改样本、端点、门槛、预算或分析方向；最终manifest
必须在纠正后重新生成并采用新哈希。

## D007 — 2026-09-19：收口后 sealed main 只读访问事件

事件时间：`2026-09-19T13:28:05Z`。

在 Branch C 已停止封存后，为核对任务清单中“main source 已密封且 pilot
失败后不得访问”的状态，执行了范围过宽的只读命令：

`rg -n -C 3 'main.*sealed|main.*access|main_source|identity.*collision|overlap|unaccessed|not.*access' experiments/swan_count_neutral_final1 experiments/swan_positive_collection1 -g '*.json' -g '*.md'`

该命令扫描了 `experiments/swan_count_neutral_final1/sealed/main_sources.json`，
并因 JSON 正文按单行保存，在截断的工具输出中显示了部分 main source
正文。未修改任何文件，未运行生成 API、神经 parser、S2Match 或 detector，
也未产生或查看 main 检测结果。但这仍违反了“pilot 失败后不得访问 main
内容”的隔离约束，不能继续表述为 main 内容从未被访问。

处置如下：

1. final1 的全部 main source 分配永久标记为已观察/污染，不得用于任何
   后续确认实验、阈值开发或新实验 source；
2. `pilot_closure/audit.json` 中 `main_access_blocked=true` 只表示
   2026-09-19 pilot 收尾审计时点的历史状态，不作为本事件后的当前状态；
3. final1 本已因 baseline 质量门失败进入 Branch C，main 从未执行，
   因而本次只读事件不改变 pilot gate、负结果或现有行为端点；
4. 后续核验只读取 manifest、哈希和汇总字段，不再递归搜索
   `sealed/main_sources.json`、`sealed/calibration_sources.json` 或
   `sealed/test_sources.json` 的正文。

## D008 — 2026-09-20：source-anchored Pilot 进入 Branch C

`swan_source_anchored1`是独立于final1的新实验，使用全新ID、source、
预注册协议、独立预算授权和已轮换环境变量凭据。冻结Pilot完成8/8
allocation，共1,891次确定终态调用，峰值价格口径成本USD 0.4919673，
uncertain/invalid为0。

结果为5/8结构通过，低于预注册6/8下限。`anchor1-pilot-0000`、`0003`
和`0005`分别在6、2、2个检测单元后因一个槽的30个候选均未通过表面门而
终止。60个完成槽均用满30次尝试且全部为fallback，无槽达到
`S2Match>=0.75`。因此质量评审未导出，变换、检测、controls和main均未
运行；未执行质量不能记为质量失败。

生成期间冻结AMR依赖向stderr输出`cause-01`、`more`、
`ordinal-entity`、`name`和`temporal-quantity`诊断。原runner没有持久化
stderr或将其提升为异常，但`STOP_RULES.md`将parser warning定义为独立的
实验级待审计停止项。该问题不改变已经成立的5/8结构门失败，但进一步禁止
main，且不得追认为已解决。

新增只读closure auditor不读取凭据或main source正文，不加载神经parser、
不调用S2Match或detector。它从冻结JSON/JSONL重建1,890个attempt、
1,891个response、60个完成槽、3个失败槽和8篇终态文档，核验3,925个文件，
稳定聚合SHA256为
`6ea3550ab5dafead68abeb23334944499c2a869266ac6cb9ec8e43c9b50b404b`。
第二次`--verify-only`与五项closure产物逐字节一致，新增API、parser、
S2Match和detector调用均为0。

处置：

1. 以CL16登记“当前source-anchored路线未达到Pilot结构门”；
2. 保持CL04--CL08未确认，不把生成失败写成攻击失败或检测稳健；
3. 不授权main，不导出或伪造真人评审，不在相同source上调参；
4. 项目不再开启新的付费生成路线，只允许Branch C文稿、证据索引和
   无计算复现收口。

遗留审计说明：`audit_swan_reframing.py`当前仍报告一个既有
`unexpected_historical_changes`：
`experiments/literature_novelty_audit1/report.md`。其P0快照SHA256为
`35bf187df6429211ba328a284ae1b6a5bf245c5792e9b2709e97ca45fe0ed779`，
当前SHA256为
`f20a36b77357a7754dc7b541377e0672a6b9dfa016264a624238afda7d297c3b`。
差异对应2026-09-19加入的SUPERSEDED/BRANCH C说明，当前权威文件为
`BRANCH_C_UPDATE.md`。不事后扩大allowlist，故该历史审计保持
`ok=false`；82份P0原件和CL01--CL16端点校验均通过。

## D009 — 2026-09-20：版本化解释旧审计的唯一预期差异

保留`scripts/audit_swan_reframing.py`、旧allowlist和P0快照不变。新增
`scripts/audit_swan_reframing_v2.py`及冻结产物`audit_v2.json`，把旧审计
的`ok=false`作为预期历史结果，而不是将后加文档追认为P0允许修改。

v2验证当前`report.md`只比P0字节多一段固定的
SUPERSEDED/BRANCH C前言：移除该段后精确恢复15,617字节及P0 SHA256
`35bf187df6429211ba328a284ae1b6a5bf245c5792e9b2709e97ca45fe0ed779`；
当前报告SHA256固定为
`f20a36b77357a7754dc7b541377e0672a6b9dfa016264a624238afda7d297c3b`。
前言中的相对链接解析到当前权威`BRANCH_C_UPDATE.md`，其本轮固定SHA256为
`319d7e86a6b2da5f311852d257344617fb9d79cb281e0ebc166d217c6cf826fe`。

旧审计的82份P0原件、17项批准文档errata、28份文本扫描及CL01--CL16
端点结果均由v2复用；唯一unexpected仍是上述历史报告，bad endpoint为0。
生成后`--verify-only`逐字节重放通过。该审计未读取sealed main正文，
未调用API、神经parser、S2Match或detector，也不改变151/236的清单计数。
