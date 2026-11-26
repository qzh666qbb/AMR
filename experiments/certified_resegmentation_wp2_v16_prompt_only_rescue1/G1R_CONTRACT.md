# WP2-v16 G1R Prompt-Only Rescue Contract

日期：2026-09-30

状态：**在 v16 首次模型加载和补样生成前冻结。**

## 1. 固定输入

runner 必须逐项校验 v13/v14/v15 已冻结的协议、合同、source manifests、
runtime Stop、terminal result、positive manifest、父 runner、bounded
sampler、模型权重、SemStamp revision/files 和运行时版本。

v15 terminal G1 result、positive identities 和 H0 Stop 的 SHA256 分别固定为：

```text
c9d8bc4d1c56d39efbc01993e563403a299a66d55ea9de27a522b0ecdf1a2a3f
fde40f2ecb8fcfe5653111739ea42bd2a7a8b5ae05da0b66c2b654fc6d5d6d38
c832cea4ac029111a3a4239d441cd3618f578690dc1fe8155bf4cc1262c1b681
```

v15 sealed checkpoint 正文禁止读取。其 frozen metadata 为 SHA256
`b60bfdb8d84e358dca049f73a681609e23991c05e1f2327f1038c5d5e11d9404`、
5,329,796 bytes、mode `0600`。

## 2. 父样本

runner 必须从 v15 公开 G1 result 和 positive manifest 交叉验证 claimed
positive。新增 exclusion 固定为：

```text
text == prompt -> prompt_only_output
```

五条受影响 attempt 固定为 `8, 561, 823, 834, 912`。它们不得进入 retained
parent manifest；其余 995 条按 v15 positive order 保留。不得使用 detector
score、certificate 或 generated raw text 做父样本选择。

v15 公开 G1 result 的全部非空 output identities 构成 supplement 的
duplicate exclusion set。

## 3. 补样事务

supplement attempt 的全局 index 从 1111 开始严格连续。每条事务：

1. 按 index 读取固定 public/sealed source 并验证 identity；
2. 用冻结方法提取 prompt、计算 seed、重置 RNG；
3. 调用一次 frozen bounded sampler；
4. 验证 sampler invariants 和原 P0 资格；
5. 若 `generated == prompt`，加入 `prompt_only_output`；
6. 验证 output 不与 v15 或此前 supplement output identity 重复；
7. 原子提交 v16 sealed checkpoint；
8. checkpoint 提交后更新公开 heartbeat/log。

不得回放 0..1110，不得跳号或重试已提交 attempt。runner 在获得第 5 条
eligible supplement 后立即停止。

## 4. 终态输出

公开 supplement attempt 必须包含 source/prompt/output/hidden-log identity、
seed、结构统计、exclusion codes、eligibility、runtime 和完整 bounded
sampling metrics，不得包含原文。

G1R result 必须绑定：

- v16 protocol、contract、runner 和 bounded sampler SHA；
- v15 terminal G1、positive manifest、H0 Stop 和 sealed metadata；
- source、模型、环境和 generation parameters；
- retained parent count 995；
- supplement attempts、eligible/failure counts；
- detector/certificate/resegmentation 调用均为 0；
- 独立 v16 sealed checkpoint 的 SHA、bytes 和私有权限。

G1R Go 的唯一成功条件是 5 条 eligible supplement。成功后只授权独立 v16
H0 identity audit；不得自动运行 detector、B0 或 B1。
