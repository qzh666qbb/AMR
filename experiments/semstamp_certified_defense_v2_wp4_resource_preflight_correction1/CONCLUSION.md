# SemStamp Certified Defense v2 - WP4 纠正结论

日期：2026-10-08

终态：**WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP**

## 1. 裁决

WP4 已获执行授权，但首次 runner 在执行 83/3,000 行后被主动停止并判为
无效。原因不是运行错误，而是设计实现只调用 fixed-`N` sparse solver，
遗漏了 v2 已冻结的 boundary insertion/deletion 分支，不能作为
variable-`N` certificate 的资源上界。该前缀已封存且禁止恢复。

纠正协议随后使用集合下界：

$$
\mathcal U_3^{\mathrm{fixed}}
\subseteq
\mathcal U_3^{\mathrm{variable}}.
$$

对 `plan_index=800` 的 unchanged refined topology，新鲜运行冻结 Linux v6
core 得到：

| 指标 | 观测 | 冻结门 | 结果 |
|---|---:|---:|---|
| all-allowed spans | 769,113 | 2,000,000 | Pass |
| all-allowed pairs | 83,540,900 | 50,000,000 | **Stop** |

仅 fixed-`N` relocation 子集就超出 pair cap `33,540,900`，即
`1.670818x` 冻结上限。variable-`N` 完整集合不可能通过该门，因此无需读取
其余样本的 detector score，也不得启动 WP5 certificate。

## 2. 执行与审计

- 首次授权 SHA256：
  `697eb51628906e2060190c8cbbb84a26e48b4d4d4a9e462d397e23135172dced`；
- 无效前缀：83 行，顺序 `0..82`，score access 全为 `0`；
- 无效记录 SHA256：
  `46e42adc1fe0aae9bb2e322d3dc112e2c530f91c6c64d9fd2a2eae4bff55fae6`；
- 纠正授权 SHA256：
  `2b3df26ed1b45d6df82c2114a3dbaadfee46ba167a87b98527dac04a3c466f2f`；
- 两次独立 core 执行 stdout SHA256 均为
  `4c37491d61cf1ed09e22d8dcb380eb1b189c6efadabf999efa2dcba858990d9c`；
- 独立审计：`21/21` checks Pass；
- SBERT load、CUDA initialization、detector score、threshold、
  certificate、generation 和 WP5 调用均为 `0`。

## 3. WP5 边界

用户已给予计划内后续阶段总授权，但授权不能覆盖失败的技术硬门。按冻结
裁决树，WP4 Core-Cap Stop 后：

- WP5 baseline exact certificate 不启动；
- WP6 robust encoder、WP7 pilot 和 WP8 confirmatory 均不启动；
- 不删除 `plan_index=800`，不缩小半径，不把 fixed-`N` 冒充
  variable-`N`，也不把 50M 改成更高常数。

旧 v18 在更弱的 fixed-`N` 问题上还曾给出 `86.6501 GPU-hours` 的双重
replay 投影，已超过当前 `72 GPU-hours` 门。因此仅提高 core pair cap
仍不足以解锁当前 WP5。若未来继续，必须另立同时覆盖 variable-`N`、
更高 maximum-scale correctness 和端到端运行时优化的新研究版本；这不再
属于当前冻结计划的自动续跑。

## 4. 可声明结论

本阶段只证明当前 exact implementation/resource contract 无法承载完整
variable-`N` threat set。它不证明 SemStamp 不鲁棒，也没有产生任何
certificate threshold、FPR、TPR、witness 或 certified rate。
