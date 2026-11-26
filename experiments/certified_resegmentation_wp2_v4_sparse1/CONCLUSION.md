# Certified Resegmentation WP2-v4 Sparse Engineering 结论

日期：2026-09-22

## 裁决

**Algorithm-Ready.**

WP2-v4 在不改变 v3 数据、typed-list structural separator、native-token
span 合同、`k<=3` threat set 或资源门的前提下，通过了编译 sparse core
的正确性门、`n=300` 预检及最大真实结构双重重放。

该裁决只说明零模型 sparse 算法已达到冻结工程门。它不授权或证明真实模型
加载、detector、SimMark gamma、真实 pair score、certificate endpoint、
FPR/TPR 或 non-vacuity。WP2-v1、v2、v3 的历史 Stop 结论保持不变。

## 实现

v4 保留 v3 的二阶 DP 递推，工程实现改为 C++17：

- 用闭式区间生成与 v3 完全相同的 rank candidate projection；
- 按 `(left,middle)` 合并 move-state，单次计算共享 pair score；
- 只保留相邻数值 layer；
- predecessor 和 boundary 使用紧凑索引数组保存并确定性回放 witness；
- pair cache 只保留一个 triple 可能重复出现的 `2k+1` layer 窗口；
- threat-set count 使用带显式溢出检查的 128 位无符号整数。

纯 Python grouped 版本保留为可读 reference；正式规模门使用
`certified_resegmentation_wp2_v4_core.cpp` 编译核心。Linux 编译命令为：

```text
g++ -O3 -DNDEBUG -std=c++17 -Wall -Wextra -Werror
```

编译器为 GCC 11.4.0。

## 正确性

Linux 正式审计结果：

- 5,000 个随机 adapter 布局、19,157 个候选划分继续全部通过；
- 2,646 个系统性和 7,354 个随机实例，共 10,000 个；
- 编译 v4、冻结 v3 和独立 brute-force oracle 三方核对；
- 共核对 87,531 个 threat-set 成员；
- original/certified score 最大误差 `0.0`；
- histogram、threat-set size 和 canonical witness 全部一致；
- reachable states、transitions、peak states、candidate positions、
  unique span 和 unique pair 六项 instrumentation 与 v3 完全一致；
- 额外 all-zero tie case 的 canonical witness 一致；
- 编译核心连续两次输出逐字节相同，SHA256 为
  `d28a9e3164fa77bc1979fb792c122907f690314e1efa17efd6ef5566d547937f`；
- Mac 与 Linux 的 10,000 例 stdout SHA256 相同。

`n=300,m=60,k=3` 预检也与 v3 逐字段一致，score 误差为 `0.0`。

## 最大结构门

冻结输入为 v3 同一最大真实结构：

- `n=14,169` atoms；
- `m=844` internal boundaries，即 845 units；
- `k=3`；
- structural tape SHA256：
  `d31e34cc1873d933c8100dd799af58adf2168ee930873bd0040a2523a7b6bfbc`。

| 指标 | Linux replay 1 | Linux replay 2 | 冻结门 |
|---|---:|---:|---:|
| 墙钟 | 18.3506s | 18.4693s | `<=60s` |
| Peak RSS | 164,880,384 B | 164,773,888 B | `<=4 GiB` |
| Unique span | 961,430 | 961,430 | `<=2,000,000` |
| Unique pair score | 38,664,070 | 38,664,070 | `<=50,000,000` |

两次重放均独立完成并通过全部门。这里的 unique pair 是冻结资源门所计数的
唯一 `(left,middle,right)` scorer 输入；move-state transition 总数为
86,090,838，不与 unique pair 门混写。

两次完整结果一致：

- candidate boundary positions：85,678；
- reachable states：4,886,324；
- peak layer states：26,247；
- threat-set size：39,353,742,686,409,367,909；
- original synthetic score：46.415876777251185；
- certified synthetic score：45.161137440758296；
- 完整 stdout SHA256：
  `b33505b4f2f4862e0c728acb1b3670a80b29f237a73404af8078ab3f7315289c`。

move histogram 同时通过独立闭式计数
`C(844,r) * C(13,324,r)`：

| `r` | threat members |
|---:|---:|
| 0 | 1 |
| 1 | 11,245,456 |
| 2 | 31,575,241,568,196 |
| 3 | 39,353,711,111,156,554,256 |

移除 replay ID、环境、墙钟和 RSS 后，两份结果的规范化 SHA256 同为
`6e45042a2386204555f546716824d2640f1266e79d24d1af8a8c67754335085f`。

## 可重复性

- 68 项 certified-resegmentation 相关单元测试全部通过；
- C++ 以 `-Wall -Wextra -Werror` 无告警编译；
- model load、tokenizer load、detector call、detector score read、
  generation 和 provider/API 调用均为 `0`；
- shape 和审计结果不含原始正文。

关键 SHA256：

- 冻结协议：
  `d54acb720780b2377dda5bcf9ebef02db5c73f451d0a1dae785ccf9f27bd866b`
- 冻结 shape：
  `c1b35f15658e3a3f069bcda5330fc794fb63f8a2b3b69702b3ca143a67fcf35d`
- C++ source：
  `903d3abf24b4e536e5d7142c52df2fe3fb645efaa732fe76f436d13de7581f6f`
- Linux binary：
  `93849e60b8888297b70f2835ee00ecae62fddc6963cc0451622b9ec1a705f499`
- Linux correctness：
  `7a019985b73646125dc48d23d28340216c6a954d83af7dea204263e330e85304`
- replay 1 / replay 2：
  `ff1a12ca6f42c44eb80de3f8dd624d99fdf57eac0903506ea1b0a001baed786e` /
  `8673ac21e7549c1364815cf6e3a52a9049e38ac4bf4bfc7edb41f4b416caed8c`
- 十项输入 manifest：
  `a57c78df83ebabee7fa49879bf056c4baf1f91ac681e851e97d32c211ccee7f4`

## 后续边界

下一步只能新建独立的 WP2-v5 真实 scorer readiness 协议，先验证模型侧能否
以批处理或离线 score provider 接入编译 core，并重新执行 native-token span
和计时审计。WP2-v4 本身不得静默扩展到模型、gamma、FPR/TPR 或正式
certificate。
