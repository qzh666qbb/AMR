# KARW 图编辑定理：三类实验矩阵

运行时间 2.157s，seed=20261109，180 条 carrier path，180 条边，150 drug / 34 disease。

## 0. 这份实验能主张什么、不能主张什么

| 项 | 状态 |
|---|---|
| 文本级 Δ / λ | 实测，重复可复现（SHA 见 results.json） |
| 图级 κ / witness | 真实二部 KG + Dinic 独立重算 + 删边重验断连 |
| 比特恢复 | **未测**。catalog 180 条全部 bit=0 |
| 严格图编辑 | **未测**。文本编辑是短语级 analogue |
| WDR / TPR | **未测**。不是 KARW 主线复跑 |

## 1. 路径级 Δ：真路径 vs 最强竞争者

| 文档构造 | Δ 直方图 | 中位数 | p95 | Δ≤0 比例 |
|---|---|---|---|---|
| phrase_concat | 0:4, 3:169, 8:6, 10:1 | 3.0 | 3.0 | 0.0222 |
| sentence_only | 0:4, 2:169, 3:6, 4:1 | 2.0 | 2.0 | 0.0222 |
| joint_document | -141:1, -139:4, -137:2, -134:7, -132:2, -130:1, -128:1, -127:9, -126:1, -125:4, -121:1, -120:6, -119:1, -118:1, -116:1, -113:10, -106:2, -104:1, -102:1, -100:1, -99:6, -98:7, -95:1, -92:9, -90:6, -89:1, -85:7, -83:1, -81:1, -78:5, -76:3, -74:1, -73:1, -57:22, -55:2, -53:1, -50:20, -49:1, -48:7, -47:1, -8:14, -6:2, -4:1, -3:1, -2:1, 2:1 | -85.0 | -8.0 | 0.9944 |

scope 注记：`phrase_concat` / `sentence_only` 是单载体文档，Δ 才有 argmax 含义；
`joint_document` 把 180 条路径拼进同一文档后 Δ 全线为负，说明**子串计分下路径级 argmax
不构成共同文档下的身份判据**（KARW 实际用的是聚合统计量 S_KG）。这条是负结果，不是攻击。

Δ≤0 的样例（单载体文档下真路径已不是 argmax）：

| 路径 | Δ | 真路径分 | 最强竞争者 | 竞争者分 |
|---|---|---|---|---|
| armodafinil|treats|multiple sclerosis | 0 | 10 | modafinil|treats|multiple sclerosis | 10 |
| (+)-pseudoephedrine|treats|asthma | 0 | 10 | (−)-ephedrine|treats|asthma | 10 |
| dihydrocodeine|treats|cough | 0 | 10 | codeine|treats|cough | 10 |
| lamivudine/zidovudine|treats|HIV/AIDS | 0 | 10 | zidovudine|treats|HIV/AIDS | 10 |

## 2. λ 标定：四类编辑对分数的影响

解析式（本实验实际验证的式子）：

- `drop_slot(k)`：λ = Σ_j occ(needle_j inside span_k)
- `rewrite(t)`：λ = Σ_{span_k ∋ t} Σ_{j : t ∈ needle_j} occ(needle_j inside span_k)
- `insert`：λ = 竞争者自身质量（它自己的分数上限）
- 该式是**精确**的，前提是 span 之间不产生跨边界新命中；偏差即 seam 修正项

| 编辑 | n | λ_own 中位 | λ_own max | λ_max(全路径) max | 理想式 | 理想式 vs | 精确匹配率 | 膨胀比 | 平局或输 | 严格输 |
|---|---|---|---|---|---|---|---|---|---|---|
| drop_slot_0 | 180 | 4.0 | 4.0 | 4.0 | 4.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| drop_slot_1 | 180 | 1.0 | 1.0 | 1.0 | 1.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| drop_slot_2 | 180 | 1.0 | 1.0 | 1.0 | 1.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| drop_slot_3 | 180 | 2.0 | 2.0 | 2.0 | 2.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| drop_slot_4 | 180 | 2.0 | 2.0 | 2.0 | 2.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| rewrite_relation | 360 | 3.0 | 3.0 | 3.0 | 3.0 | lambda_own | 1.0000 | 1.0 | 0.0222 | 0.0000 |
| rewrite_head | 540 | 3.0 | 3.0 | 3.0 | 3.0 | lambda_own | 0.9907 | 0.990741 | 0.9537 | 0.0296 |
| rewrite_tail | 540 | 8.0 | 8.0 | 8.0 | 8.0 | lambda_own | 0.9963 | 0.998148 | 0.0556 | 0.0019 |
| insert_competitor | 180 | -7.0 | 0.0 | 10.0 | 10.0 | lambda_max_over_paths | 1.0000 | 1.0 | 1.0000 | 0.0222 |

解析式失配样例（数量很少，全部是同一类原因）：

| 编辑 | 路径 | 参数 | 预测 λ | 实测 λ_own |
|---|---|---|---|---|
| rewrite_head | modafinil|treats|fatigue | 'armodafinil' | 3 | 0 |
| rewrite_head | codeine|treats|cough | 'dihydrocodeine' | 3 | 0 |
| rewrite_head | modafinil|treats|multiple sclerosis | 'armodafinil' | 3 | 0 |
| rewrite_head | zidovudine|treats|HIV/AIDS | 'lamivudine/zidovudine' | 3 | 0 |
| rewrite_tail | nandrolone|treats|anemia | 'autoimmune hemolytic anemia' | 8 | 4 |
| rewrite_tail | deferasirox|treats|anemia | 'autoimmune hemolytic anemia' | 8 | 4 |

失配原因：替换名**包含**原名（`modafinil ⊂ armodafinil`、
`anemia ⊂ autoimmune hemolytic anemia`），原 needle 仍然命中，λ 被抵消。
这不是实现误差，而是子串计分下实体改写的真实性质：
λ_rewrite 不是常数，取决于替换名的字符串关系。

单路径实例（azathioprine treats Crohn's disease）：

基线真路径分 10，最强竞争者 natalizumab|treats|Crohn's disease 得 7，margin=3。

| 编辑 | 真路径分 | 竞争者分 | λ_own | λ_margin | 翻转 |
|---|---|---|---|---|---|
| drop_slot_0 (0) | 6 | 5 | 4 | 2 | False |
| drop_slot_1 (1) | 9 | 7 | 1 | 1 | False |
| drop_slot_2 (2) | 9 | 6 | 1 | 0 | False |
| drop_slot_3 (3) | 8 | 5 | 2 | 0 | False |
| drop_slot_4 (4) | 8 | 5 | 2 | 0 | False |
| rewrite_relation ('is associated with') | 7 | 5 | 3 | 1 | False |
| rewrite_relation ('may treat') | 7 | 5 | 3 | 1 | False |
| rewrite_head ('olanzapine') | 7 | 7 | 3 | 3 | True |
| rewrite_head ('theophylline') | 7 | 7 | 3 | 3 | True |
| rewrite_head ('clarithromycin') | 7 | 7 | 3 | 3 | True |
| rewrite_tail ("Parkinson's disease") | 2 | 0 | 8 | 1 | False |
| rewrite_tail ("Alzheimer's disease") | 2 | 0 | 8 | 1 | False |
| rewrite_tail ('amnesia') | 2 | 0 | 8 | 1 | False |
| insert_competitor (natalizumab|treats|Crohn's disease) | 17 | 17 | -7 | 3 | True |

## 3. 图级 κ 与 witness

| 锚点类型 | 数量 | κ 直方图 | κ 中位 | κ=1 比例 | κ=度 | witness 全部重验断连 |
|---|---|---|---|---|---|---|
| disease | 34 | 1:7, 2:6, 3:5, 4:2, 5:2, 6:2, 7:1, 8:2, 9:1, 10:1, 13:2, 14:2, 20:1 | 3.0 | 0.2059 | True | True |
| drug | 150 | 1:128, 2:17, 3:3, 4:1, 5:1 | 1.0 | 0.8533 | True | True |

## 4. tightness：r_cert 与 r_attack 的 gap

### 4a 删除模型（结构性）

- r_cert = κ-1，r_cert=0 的锚点比例 0.7337
- witness 找到率 1.0000，gap 恒为 1 → tight_rate = 1.0
- 注意：这是**构造性 tight**（最小割直接给出 witness），不是搜索发现的 tight

### 4b 竞争质量模型（经验性）

- disease: 27 个冗余锚点，tight=1.0000，失效=0.0000，保守=0.0000，gap 直方图 1:27
- drug: 22 个冗余锚点，tight=0.9545，失效=0.0455，保守=0.0000，gap 直方图 0:1, 1:21

### 4c margin 模型（经验性）

- 全局 λ_max = 10.0，r_cert 直方图 0:180
- 基线失败（Δ≤0，不计入 tightness）4 条；计入统计 176 条
- r_attack 直方图 1:176；单步内找不到攻击的路径数 0
- tight=1.0，失效=0.0，保守=0.0

## 5. 结论

1. 单载体文档上路径级 Δ 的中位数为 3（满分 10）；4/180 条路径在**基线**就不是 argmax，
   原因全部是近名实体子串碰撞。共同文档下路径级 argmax 不成立。
2. 单次编辑的 λ 与 Δ 同量级甚至更大，`floor(Δ/(2λ))` 在 180/180 条路径上恒为 0；
   margin 证书不是「弱」，而是**给不出非平凡半径**。且这个 0 是**紧的**：
   176/176 条非基线失败路径都能被单次编辑翻转，gap 恒为 1。
   所以问题不在定理松弛，而在 KARW 真实评分里根本没有 margin 可用。
3. 稳健性只来自结构冗余：真实 KG 上 κ-1 是唯一非零的证书半径，
   且删边模型的 tightness 是构造性的（witness 一定存在），不是经验发现。
4. 近名实体造成子串碰撞（如 modafinil ⊂ armodafinil），是 A1 锚点完整性的具体反例。
5. 单步最强攻击是**插边**（把最强竞争者的整套短语追加进文档）：
   180/180 使真路径不再严格领先（1.0000 平局或输，0.0222 反超）；
   head 改写次之（0.9537 平局或输），关系改写与删槽几乎无效。
6. 因为 180 条路径共用同一 5-短语模板，λ 按槽位是**常数**（4/1/1/2/2，关系 3，head 3，tail 8），
   与具体实体无关；只有替换名包含原名时才会下降。
7. 平局按攻击者有利计（与 Δ≤0 的判定同口径）。
8. 以上全部限定在：短语级文本编辑、180 条真实二部 KG、bit=0、固定模板库。

## 6. 复现

```bash
git clone https://gitee.com/quzehao/karw.git /tmp/karw_repo
python3 run_matrix.py --repo /tmp/karw_repo
```

输入 SHA256（也在 results.json 的 `meta.sha256` 里）：

```json
{
  "carrier_paths_wikidata_medical.json": "7dfccddf26118071cc8627728b00f5dcb515fc005233404d7f6bec77bb71527d",
  "wikidata_medical_triples.json": "8d19ab5a1796ea5269300b14e7927d90551187f9e0f31a6f0955293cc7b67da1",
  "path_watermark.py": "fa8f9a6fabdb13cb57364f9dabd1900b41ca558268b565fdb9ddabacb5360222"
}
```

打分等价性校验（FastScorer vs 原仓库 count_path）：True
