# Certified Resegmentation WP2 全量资格审计结论

日期：2026-09-22

## 裁决

**Stop / No-Go under the frozen WP2 contract.**

两套系统的 score-blind eligibility 最低门均失败。按预注册顺序，本轮在任何
新 detector score、完整 SimMark `gamma` 拟合、span 计时或 certificate
之前停止。不得补样、重分配、静默 `.strip()` 或修改 `5--35` atom 门继续。

## 审计范围

在已冻结且无重复/overlap 的身份上，对两系统各 1,000 篇 null 和 1,000 篇
positive 全量检查：

1. 字符串字段只调用对应官方 NLTK 版本的 `sent_tokenize` 一次；list 字段
   直接作为 P0；
2. 每个 P0 unit 必须非空且等于自身 `.strip()`；
3. 文档必须有至少 2 个 unit；
4. P0 的每个 unit 必须含 `5--35` 个 `\S+` atom；
5. 身份和 200/400/400 null split 不因资格流失重排。

该过程没有加载模型或读取 detector score。

## 结果

### SemStamp

| Cohort | 冻结身份 | Eligible | 最低门 | 结果 |
|---|---:|---:|---:|---|
| detector-fit holdout | 200 | 54 | 不参与参数拟合 | 记录 |
| certificate calibration | 400 | 100 | 399 | Fail |
| independent test | 400 | 119 | 400 | Fail |
| positive | 1,000 | 102 | 200 | Fail |

主要流失：

- positive 中 766 篇因原始 list unit 含边缘空白而 P0 无效；
- calibration 中 253 篇含 `>35` atom unit，136 篇含 `<5` atom unit；
- test 中对应计数为 237 和 121。

同一文档可同时包含过短和过长 unit，因此原因计数不互斥。

### SimMark

| Cohort | 冻结身份 | Eligible | 最低门 | 结果 |
|---|---:|---:|---:|---|
| detector fit | 200 | 63 | 200 | Fail |
| certificate calibration | 400 | 113 | 399 | Fail |
| independent test | 400 | 96 | 400 | Fail |
| positive | 1,000 | 129 | 200 | Fail |

主要流失：

- 832 篇 positive 含 `<5` atom unit；
- 174 篇 positive 含 `>35` atom unit；
- calibration/test 的过长 unit 计数分别为 246/255。

全部四个冻结最低门均失败。

## 可重复性

两系统均执行第二次独立重放：

- 4,000 行 row manifest 逐字节一致；
- summary 在移除输出路径字段后逐项一致；
- 每行只含身份哈希、row index、计数和排除码，不含正文；
- model load、detector、generation、provider/API 调用均为 `0`。

关键 SHA256：

- SemStamp summary：
  `c918d9edf650b175f7c3039ac8eb51c79d02ddf1b37f50c5611c5870b44f8a06`
- SemStamp rows：
  `cd8c43645471eab9c8cd2d9e20985d74ecc311671ed9c945faabcbaa75e506cf`
- SimMark summary：
  `69e02efb17672eb859cd6182040d333e5711abd379227138986c7cf7e0b3644f`
- SimMark rows：
  `65960232e780ec8cf59c5a41976d034c905846a55353c4f5ec81d8b96af76418`
- 11 项远端 manifest：
  `970f1f08112bcf1b462a31da19edad841ad53654b2d7d6dddc475d0b1800921a`

## 解释边界

此前 `k=0` detector 等价门仍然有效，但它只证明 adapter 在可评分身份上复现
官方 detector core。它不覆盖资格流失，也不能替代真实 cohort 门。

当前失败来自冻结 threat-set 与公开数据 P0 的接口不兼容，不是 DP 算法错误。
任何放宽 unit 长度、规范化 list 空白或重新抽样的方案都属于**新协议**，必须
明确版本化并重新做 Go/No-Go；不能作为当前 WP2 的补救继续执行。
