# WP2-v15 G1 Causal-Prefix Contract

日期：2026-09-28

状态：**在 v15 首次模型加载和生成前冻结。**

## 1. 输入与算法

v15 继承 v14 的 source、顺序、seed、模型、环境、生成参数、资格门及
`semstamp-max-trials-control-flow-v1`。每个 accepted segment 至多生成
100 个 candidates；第 100 个 candidate 若仍未通过 close/signature
过滤，则接受当前 regular continuation。

v15 必须绑定并校验：

- v13 G0 readiness、public source identities 和 sealed sources；
- v12 source identities、A1 result 和 smoke runner；
- v13 runtime Stop 与 372-row committed prefix；
- v14 runtime Stop、terminal G1 result 和 terminal positive manifest；
- v14 frozen runner 与 bounded sampler；
- generator、embedder、官方 SemStamp revision/files 和运行时版本。

不得读取 v13/v14 sealed checkpoint 正文。v15 使用独立 checkpoint，从
attempt 0 开始；v13/v14 的 eligible rows 均不计入 v15。

## 2. Attempt 事务

每个 attempt：

1. 从固定 sealed source 提取原 prompt 并重置冻结 RNG；
2. 调用一次 bounded sampler；
3. 验证 sampler 计数、输出身份、唯一性、分句和 native-token 资格；
4. 若 index `<372`，执行 causal-prefix 分类；
5. 原子提交含原文和 runtime 证据的 v15 sealed checkpoint；
6. checkpoint 提交后才更新公开 heartbeat/log；
7. 若分类为 `unexplained_divergence`，立即终止。

causal-prefix 分类固定为：

```text
index mismatch -> unexplained_divergence
local semantic match + cumulative match -> exact
local semantic match + cumulative mismatch -> cumulative_shift_only
output identity mismatch + fallback_acceptances > 0
    -> patch_explained_divergence
otherwise, local semantic mismatch
    -> unexplained_divergence
```

local semantic fields 为 output identity、eligible、exclusion codes。
fallback 不得豁免 output 相同但 eligibility/exclusion 不同的异常。
累计 eligible 偏移必须与逐行 eligibility 差一致。不得把当前 attempt 的
无 fallback 差异归因于先前 attempt。

## 3. 公开证据

公开 attempt 不包含 source/prompt/generated 原文，必须包含：

- source、prompt、output 和 hidden-log identity；
- eligibility、exclusion codes 和结构统计；
- 完整 bounded sampling metrics；
- causal-prefix expected/actual digest、布尔量与 classification。

heartbeat 和终态结果分别汇总：

- prefix checked；
- exact、cumulative-shift-only、patch-explained、unexplained 数量；
- fallback attempts 与 fallback acceptances；
- attempts、eligible、failures 和资源门。

## 4. 终态

G1 Go 需要 1,000 eligible、attempts `<=1600`、372 rows 全部检查、
`unexplained_divergence=0`、sampling/resource/input 门全部通过，且
detector、score、resegmentation、certificate 调用均为 0。

任一失败均 Stop，不补样、不改 cap、不跳过 attempt。G1 Go 后只授权另立
v15 H0；本 runner 不自动执行 H0/B0/B1。
