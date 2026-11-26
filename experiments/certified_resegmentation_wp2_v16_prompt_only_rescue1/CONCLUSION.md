# WP2-v16 Prompt-Only Rescue Conclusion

日期：2026-09-30

裁决：**G1R Go；H0 Go；B0 仅获准另立协议，尚未执行。**

## 结果

- v15 原终态与 H0 Stop 保持不变；
- 对 v15 公开 positive 做固定重分类，排除 5 条
  `output_equals_prompt=true`，保留 995 条；
- 从固定 source queue attempt 1111 顺序运行至 1116；
- 6 次补样中，attempt 1111 被 `prompt_only_output` 排除，1112--1116
  产生 5 条合法 supplement；
- G1R attempt runtime 合计 901.293 秒，峰值显存占 23.62%；
- combined manifest 为 `995 + 5 = 1000`，output identity 和 source
  identity 均 1000/1000 唯一；
- combined outputs 与全部 source、历史集合、v12 smoke、v15
  non-retained/failed 及 supplement failed outputs 的重叠均为 0；
- detector、score、resegmentation 和 certificate 调用均为 0。

## 终态身份

| Artifact | SHA256 |
|---|---|
| G1R result | `4ecf7f92aaf6bd554d6d3a50da41edb7ae60bb69ebbe69cc4886e5f69134d146` |
| Supplement positives | `eb988c7e10190d7a5a76d2605f49a428d2c64835b6177cd9b8b9a1ae86d56f3e` |
| Supplement sealed checkpoint | `81bb32e33629b71dbfb4ac93a930c1eaeaa294387d938597106fa9aee0a693ba` |
| Combined positives | `cae59db1b40d8c9e14bb95f88999ef29639cde0a89f7baddfa41504b3e992598` |
| H0 result | `9fa13f542414a29734b367d0e73a04675ad212e8980aa7b1fafdc00468cdf5b4` |

## 解释边界

v16 是在观察到 v15 validator 缺口后冻结和执行的 post-hoc validation
rescue。它证明固定规则重分类、固定队列 continuation 和 identity-only H0
能够得到一组可审计的 1,000 条 positive；它不把 v15 改写为 Go，也不能
表述为从 v15 开始即预注册的无修订生成实验。

下一步只能先冻结独立 B0 detector-health 协议。H0 Go 本身不提供 detector
性能、FPR、TPR、certificate non-vacuity 或攻击效果结论。
