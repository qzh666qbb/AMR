# WP2-v13 G0 SemStamp Generation Source 结论

日期：2026-09-25

状态：**G0 Go；只授权冻结并启动 G1，detector/certificate 继续 Stop。**

## 1. 资产裁决

固定 C4 shard 在 SemStamp NLTK 3.8.1 和 C4 SBERT tokenizer 下得到
`13,862` 条合法唯一 source。依次排除历史 identity、v12 的 3,500 条已分配
source 和 v12 A1 smoke output 后，仍有 `9,112` 条候选。

候选按
`SHA256("WP2-v13-semstamp-formal-source-order-v1" || NUL || identity)`
排序，固定前 `1,600` 条为 G1 唯一 attempt 队列：

| 检查 | 结果 |
|---|---:|
| selected unique | `1,600/1,600` |
| 与历史 identity 重合 | `0` |
| 与 v12 source 重合 | `0` |
| 与 v12 smoke output 重合 | `0` |
| unit count min/median/max | `3 / 15 / 268` |
| max native tokens min/median/max | `10 / 53 / 247` |

## 2. Replay 与身份

两次完整 G0 审计的公开 JSON、公开 identity manifest 和远端 sealed source
manifest 均逐字节一致：

- G0 audit SHA256：
  `937e0388da8aba10bde503f80e13df831a007f96369a76cf4e2c5ceed4ca7953`；
- public identity manifest SHA256：
  `27e9967972acff5118a5bb9c112e0724463644139a8aed321ac0c2e8d965bddf`；
- remote sealed source manifest SHA256：
  `5b172d040257f53ee843ee4ca50d1a05c38ba7f75b26d9f27f7576192c7e35b7`；
- G0 runner SHA256：
  `6d4181dc68f95daa7322505efd012d2f03fa97ca55269059356ac788e560a7d3`。

Generator manifest、weight、embedder 文件和 SemStamp 官方源码身份全部通过。
公开产物不含原文，sealed manifest 权限为 `0600`。

## 3. 门禁

G0 只执行 shard 解析、身份排除、NLTK 分句、tokenizer 长度检查和固定顺序
分配。Generator model load、detector import/model load/score、
resegmentation 和 certificate 调用均为 `0`。

下一步只能执行冻结的 G1 replacement-aware 生成：每个 source 至多一次
语义 attempt，按顺序保留全部失败，达到 1,000 个合法 unique 输出即停止。
正式 positive identity 未冻结前，H0、B0 和 B1 继续 Stop。
