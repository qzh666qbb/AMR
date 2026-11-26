# Certified Resegmentation WP2a Adapter Preflight Conclusion

日期：2026-09-22

裁决：**零模型 WP2a adapter/cohort preflight 通过；真实 WP2 仍为
No-Go，整体项目维持 Conditional-Go。**

本轮实现并验证了冻结 WP2 合同中不依赖模型、数据 payload 或 CUDA 的部分。
没有调用真实 watermark detector，也没有生成或下载文本。

## 1. 通过结果

### Canonical adapter

- 字符串只调用一次注入式 splitter，list 完全绕过 splitter；
- `P0` 在 canonical tape 上逐 unit 精确回放；
- Unicode、tab、内部空白和标点在候选跨度中保持原样；
- SemStamp unit 无 prefix；
- SimMark 仅对 non-first unit 增加一个 ASCII leading space；
- string/list raw identity 使用不同字节域；
- 非法 unit、边界、system 和 scorer 结果全部 fail closed。

### Cohort split

合成输入含 110 条 null，其中 103 条 raw-hash 唯一；另有 6 条 positive：

| 项目 | 数量 |
|---|---:|
| null input | 110 |
| unique null | 103 |
| duplicate null removed | 7 |
| detector-fit | 20 |
| certificate calibration | 41 |
| independent test | 42 |
| positive retained | 4 |
| positive/null overlap excluded | 2 |

调换 null 和 positive 输入顺序后，完整 split 完全相同。余数全部进入
independent test。

### Pairwise DP 集成

| 指标 | 结果 |
|---|---:|
| 合成实例 | 500 |
| SemStamp adapter 实例 | 250 |
| SimMark adapter 实例 | 250 |
| DP/oracle comparisons | 500 |
| 穷举 threat-set members | 3,831 |
| direct-P0 `k=0` checks | 500 |
| 最大 DP/oracle score 误差 | 0 |
| 最大 witness 复算误差 | 0 |
| fail-closed 预期失败路径 | 8/8 |

这证明从 canonical tape、候选 unit render、系统特定 prefix、文本 pair scorer
到既有 exact edge-state DP 的软件合同在合成输入上自洽，并且 cohort 身份
不依赖输入顺序。

## 2. 未通过或未执行

以下 readiness 门没有因本轮改变：

- 官方 SemStamp/SimMark detector 的 `k=0` 入口等价：未执行；
- Arrow schema、row count、真实去重和 overlap：未执行；
- 真实 detector-fit/calibration/test cohort：未物化；
- 模型与数据 payload：未下载；
- 两套 immutable Linux dependency lock：未构建；
- SemStamp CUDA 官方 RNG/mask 路径：当前主机不可用；
- 数据/模型使用依据：未闭合；
- 真实 FPR、TPR 和 certificate non-vacuity：无证据。

特别地，本轮的 `synthetic_k0_direct_list_equivalence` 只比较同一个合成 scorer
在 direct P0 与 adapter 路径上的结果，不能替代协议第 3.3 节要求的官方
入口等价门。

## 3. 项目状态

| 门 | 结果 |
|---|---|
| canonical unit-list adapter | Pass |
| stable score-blind cohort split algorithm | Pass |
| synthetic scorer 到 pairwise DP | Pass |
| synthetic `k=0` direct-P0 等价 | Pass |
| official detector `k=0` 等价 | 未执行 |
| real Arrow/cohort audit | 未执行 |
| 当前主机真实 WP2 | No-Go |
| 整体项目 | Conditional-Go |

因此本轮只关闭了软件合同缺口，没有解锁真实实验。下一合法动作仍须先满足
readiness 目录冻结的许可、Linux CUDA、独立 dependency lock、payload 和
detector 执行授权门；获得授权后也必须先做 Arrow 身份审计，再加载模型。

## 4. 调用声明

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`
- 网络访问：`0`

机器可读结果见 `audit_results.json`。
