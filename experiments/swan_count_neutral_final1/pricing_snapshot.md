# DeepSeek 公开价目核验

检索日期：2026-09-18。来源：
https://api-docs.deepseek.com/quick_start/pricing

本轮通过 WebFetch 读取官方页面，页面列示：

| 项 | deepseek-flash |
|---|---|
| 展示模型版本 | DeepSeek-V4.1-Flash |
| 输入 cache miss 高峰 / 百万token | USD 0.30 |
| 输入 cache hit 高峰 / 百万token | USD 0.006 |
| 输出高峰 / 百万token | USD 1.20 |
| 非高峰 | 以上各项的一半 |

模型支持 thinking/non-thinking，默认 thinking；本协议明确 disabled。
页面声明供应商可调整价格。上表是本日核验摘录，不是供应商价格保证；
每阶段付费执行前需再次核验，若上涨则现有预算合同不能直接继续。
预算按高峰、输入全部cache miss预留，不把缓存/非高峰优惠当预算保障。

请求体字节上限8192、输入额外预留1024 token、输出最多50 token：
单次硬预留最高 `(8192+1024)*.30/1e6+50*1.20/1e6 = .0028248 USD`。
pilot 最多9601次，向上取整到美分为 **USD 27.13**；
main 最多600000次，最高 **USD 1694.88**，需单独授权。
这些是最坏预算上限，不是预计实付；实际调用按usage结算保守高峰费用，
不确定请求始终占满预留额。身份探测按50输出token上界计入pilot，
虽然实际请求仅1 token。预算文件将由runner按以上常量自动重建。
