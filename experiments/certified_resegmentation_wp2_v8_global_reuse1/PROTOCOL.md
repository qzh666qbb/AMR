# Certified Resegmentation WP2-v8 Global-Reuse Protocol

日期：2026-09-23

状态：**在任何 WP2-v8 派生结果或新增模型访问前冻结。**

WP2-v6 因 SimMark 保守端到端外推为
71.81268827979129 GPU-hours/system、超过 48 GPU-hours/system 而
Stop。WP2-v7 又证明当前 RTX 3090 上单纯增大 batch 只能获得
1.00271644461975x speedup，低于 1.15x probe 门。两轮结论和 artifact
均保持不变。

WP2-v8 是新的、独立的零模型机会审计，只回答：在不改变 SimMark
scorer、float32 feature、数据、threat set、tokenizer、core 或数值容差的
前提下，跨文档复用**逐字节完全相同**的渲染 span，理论上能否把冻结的
SimMark 全量上界压到 48 GPU-hours/system 内。

## 1. 冻结输入

- WP2-v5 selection SHA256：
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`；
- WP2-v6 protocol SHA256：
  `ddab1e0f8d3714dda22ae383395ea91e14ff10ac55d59e63b0708806d533a350`；
- WP2-v6 workload runner SHA256：
  `17e8f704cf5353d64daa0d12b214af7b8d3081aad2aaced32d121adf894cf12a`；
- Linux v6 core SHA256：
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`；
- v3 SimMark audit SHA256：
  `c2a1374e2f7bb1caf809b6cf2497c9bb18fe6c1d17219399e0e09c7dc3df778f`；
- v3 SimMark row manifest SHA256：
  `cdc7140b774b5dc5f4e1c30c719f3cc65f36f6974190eaea20555f87f09aa668`；
- v6 SimMark workload rows SHA256：
  `04f17eb7c73f6ca9a8e379615e1062eaee37a63a3794ae39ff81b835929de6eb`；
- v6 SimMark workload result SHA256：
  `a027577ae2b8e0adfb64fcddf71965be31a1927b705dfebf8ef6a8a4cd075d15`；
- v7 probe summary SHA256：
  `16cf3006935e8c701ee119ea3e1001c74eee8cfef92518683a940fbd67d4be83`；
- Instructor model revision：
  `54e5ffb8d484de506e59443b07dc819fb15c7233`；
- tokenizer 文件 SHA256：
  `tokenizer.json=72fb264ef4324ec23bc4e8b94167134eaf031b2048fd51a2c2f5a329c7695847`，
  `tokenizer_config.json=c31a902ec8f6335e196f500d15c9f974e5c69715b7d375642555c32113b3fdf3`，
  `spiece.model=d60acb128cf7b7f2536e8f38a5b18a05535c9e14c7a355904270e15b0945ea86`，
  `special_tokens_map.json=5c87151ef0f72a99d1f766a4c418bd2a1f90aaa30a8e22fe5eca9641daebb64f`。

只读取冻结的 2,000 篇 SimMark `detector_fit` null。禁止 calibration、
test、positive、gamma、detector score、certificate 或生成数据访问。

## 2. 不可变语义

完整继承 v6：

- typed-list structural separator 和 direct unit-list adapter；
- 原生 tokenizer 512-token legality；
- `k in {0,1,2,3}`、相同 boundary threat set 和实际 query topology；
- SimMark `preprocess_unit`、Instructor prompt 及
  `normalize_embeddings=True`；
- 每篇内部先按 exact UTF-8 文本去重；
- v6 的相邻 atom-count 较慢 feature rate；
- 48 GPU-hours/system、50 GiB cache 和原有资源门。

跨文档复用只允许发生在渲染文本 UTF-8 bytes 完全相同的记录之间。禁止
近似匹配、归一化、trim、改写、token-ID 相同替代文本相同、降维、FP16、
BF16、量化、换模型或改变 batch 结果容差。

## 3. 零模型记录提取

对 2,000 篇文档按冻结 manifest 顺序重建 v6 实际合法 query span。每篇
完成既有文档内去重后，每个待 embedding 文本写一条定长记录：

```text
SHA256(UTF-8) || SHA512(UTF-8) || native_token_count
```

文档 header 另记录 manifest index、raw SHA256、记录数、token 总数和该篇
冻结的保守 feature seconds/token。输出不得包含原始文本或 embedding。

每篇记录数和 token 总数必须逐项等于 v6 workload row；全量必须等于：

- 2,000 eligible rows；
- 36,090,669 个文档内去重 feature texts；
- 2,438,253,276 个文档内去重 input tokens；
- v6 feature seconds `237283.27002381114`。

任一身份、结构、计数、token 数或双哈希一致性检查失败即 Stop。

## 4. 全局复用估计

以 SHA256 分区并聚合全部记录。同一 SHA256 下若 SHA512 或 token count
不一致，按碰撞 fail-closed。令每个跨文档 identity 组为 $g$，token 数为
$t_g$，出现文档的冻结保守 feature rate 为 $r_{g,d}$。

原 v6 feature 收费重建为：

$$
F_{\mathrm{v6}}=\sum_g\sum_d t_g r_{g,d}.
$$

全局 exact cache 的保守 feature 收费定义为每个 identity 只计算一次，
但使用该 identity 所有出现文档中最慢的 rate：

$$
F_{\mathrm{cache}}=\sum_g t_g\max_d r_{g,d}.
$$

冻结非 feature 时间为：

$$
T_{\mathrm{fixed}}
=258525.67780724863-237283.27002381114
=21242.40778343749\ \mathrm{seconds}.
$$

理论缓存端到端上界为：

$$
T_{\mathrm{cache}}=T_{\mathrm{fixed}}+F_{\mathrm{cache}}.
$$

同时报告全局唯一 token 工作量降幅：

$$
R_{\mathrm{token}}
=1-\frac{\sum_g t_g}{2438253276}.
$$

由 v6 预算可知，单独缩放 feature 至少需要
`1.565631035393820x`，对应均匀工作量降幅
`0.361279907338794`。

## 5. Cache 与执行资源门

只为跨文档出现至少两次的 identity 建立持久 cache。按每条
`3,200 bytes` 保守计费，覆盖双哈希、token metadata、768 维 float32
embedding 和定长记录余量。该 cache 加 v6 最大单篇 sidecar
2,962,165,858 bytes 必须 `<=50 GiB`。

本轮临时 record/shard 总磁盘必须 `<=15 GiB`，聚合进程 peak RSS 必须
`<=16 GiB`，总墙钟必须 `<=4 hours`。使用 256 个 SHA256 首字节分区；
同一冻结记录集执行两次独立聚合，离散结果和 canonical metrics SHA256
必须相同。

## 6. Go / No-Go

只有以下条件全部满足才裁为 **Global-Reuse-Opportunity-Ready**：

- 第 3 节全部身份和 v6 计数交叉检查通过；
- 双哈希无碰撞，两个聚合 replay 完全一致；
- `R_token >= 0.361279907338794`；
- `T_cache / 3600 <= 48`；
- repeated-identity cache 加最大 sidecar `<=50 GiB`；
- 时间、RSS 和临时磁盘门全部通过。

任一门失败即 **Stop / No-Go for WP2-v8**，不得加载模型或运行 3090
cache probe。通过也只解锁另行冻结的 3090 cache runner 协议；不得直接
进入完整模型实验。

## 7. 执行边界

本轮 GPU 模型加载、模型 forward、detector document score、SimMark
gamma、calibration/test/positive feature、正式 certificate、FPR/TPR、
watermark generation 和 provider/API 调用必须全部为 `0`。

不得因结果接近门限而修改 hash identity、token 计费、cache record 大小、
选择部分文档或改变 v6 保守 rate。WP2-v6 和 WP2-v7 始终保持封存。
