# WP2-v17 B0 SemStamp Detector Health Conclusion

日期：2026-09-30

裁决：**Go**

## 1. 结果

固定三组各 1,000 条，阈值由 calibration null 第 951 顺序统计量确定：

| 指标 | 结果 | 门 | 裁决 |
|---|---:|---:|---|
| threshold `tau` | `1.6666666666666667` | 固定 rank 951 | Pass |
| calibration strict exceedance | `44/1000` | 诊断项 | - |
| independent-test FPR | `47/1000 = 0.047` | CP95 upper `<=0.08` | Pass |
| independent-test CP95 upper | `0.059545101427783215` | `<=0.08` | Pass |
| positive TPR | `954/1000 = 0.954` | `>=0.80` | Pass |
| positive CP95 lower | `0.9415636272974373` | `>0.75` | Pass |
| replay 一致性 | `3000/3000` 逐行、逐字节一致 | 完全一致 | Pass |
| official/direct | `6000/6000` 精确相等 | 最大误差 `0` | Pass |
| 排除/补样/non-finite | `0/0/0` | 全为 0 | Pass |
| 峰值显存 | `3,050,013,696 / 25,297,354,752 = 0.12057` | `<0.80` | Pass |

运行耗时 476.90 秒。两次 replay 公开行文件具有相同 SHA256：
`75d0fe012215958727da715a0e916240837dd2ef0daac6b02c78c6500410824f`。

## 2. 证据链

- protocol:
  `435234b89955935272f7fc59c8d7e6d04de0c9ee579556f06151e4dd63458dd4`
- contract:
  `ff5256aa75675536ad3c8dc200341be0eff726ae73d06db7bb65c0a056240848`
- runner:
  `a15c7bfc65b6b7bea62bbeb012484532e389972e7d6d5bc45833e2a98d0f5c72`
- P0 readiness:
  `e1f8990e2612018eadccba2020346710a638efc1e73180389b4d8a54206e2725`
- 3,000-row plan:
  `a1427a9978751c756ad5072aeb45bb6cb393713d8339d62ff6ef4397591fc4e2`
- B0 result:
  `c17a382d6946fe93e09df34f420b2ff07a9ccc9daad184b55c71d23118cf9e9e`
- independent terminal audit:
  `bb152276a01c1b7a78671061a30ac6219a3905fcafebb454ba2a270782a8f342`
- sealed checkpoint:
  `b4fbd2d9d610fe170f1a4700ac35c2b1c405b1a145e8bc1d32cd7d7ec0f8d909`

P0 在 detector import/load/score 全为 0 的条件下，逐条复算了 3,000 条
sealed 正文的 raw SHA、句界、unit count 和 native token 上限。终态 auditor
不加载模型，独立重建 plan、公开 rows、checkpoint 和统计量，确认全部 B0
门通过且公开产物不含正文。

## 3. 解释边界

该结果证明固定 SemStamp detector 在当前 identity 隔离的 v12 null 与 v16
combined positive 上健康：独立 test FPR 受控，positive 检出率充足。

v16 positive 仍是明确披露的 post-hoc `995+5` validation rescue；B0 Go
不改变 v15 H0 Stop 的历史事实。B0 也不证明重分句攻击鲁棒性，不构成 exact
certificate。

下一步只被授权为：**另立并冻结 B1 exact-certificate 协议**。本次 runner
没有启动 B1，certificate 调用为 0。
