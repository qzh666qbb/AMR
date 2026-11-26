# 官方水印文本可用性核查

日期：2026-09-15。结论：**在本次实际核查范围内，未找到可直接使用、来源可追溯的官方预生成正常长度水印文本。** 不声明所有公开或未公开渠道都不存在该数据。

## 已核查来源

- [官方 SWAN 仓库](https://github.com/amazon-science/SWAN)：README 提供代码、模板库、样例及生成命令，要求用户自行生成 `output/watermarked`。未看到预生成水印文本的下载入口。
- [官方 Releases 页](https://github.com/amazon-science/SWAN/releases)：页面返回 “There aren't any releases here”。
- 本地固定版本目录：包含 `amr_bank/artifacts/human_parsed_amrs_250.json`、模板分布和模板样例。人类解析结果和示例句不等同于论文生成的水印测试文本。
- [论文](https://arxiv.org/html/2605.04305v1)的公开检索结果指向官方代码仓库；检索未定位额外水印文本数据发布页。不是完整的文献附件穷尽搜索。

GitHub REST API 仓库元数据请求返回 403 rate limit exceeded，未通过 API 枚举最新 commit 文件树或所有资产。通过公开仓库和 Releases 网页继续核查，没有更换账户或访问权限。

## 运行选择

本轮使用明确标注的新“源事实约束注入适配”做有预算上限的可行性试验，不称为官方论文复现。上游注入函数固定在此前核对的 commit `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`，源码及哈希沿用已有来源记录；生成模型仍为 DeepSeek，未使用论文的 Claude 模型。

官方 README 说明论文生成与评审使用的旧 Bedrock Claude 版本已退役，仓库默认指向更新版本。这个事实说明模型等价复现另有条件，不证明本地替代模型产生的失败就是 SWAN 方法失败。
