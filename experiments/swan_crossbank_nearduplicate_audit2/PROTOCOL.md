# 独立模板库跨组近重复审计协议

日期：2026-11-09  
状态：执行前冻结  
运行约束：本地离线 CPU；禁止下载模型、调用 API、读取检测分数或修改远端文件

## 目的

扩展乙七精确泄漏审计，检查三套建库来源、校准、独立 Null 与 endpoint 来源
之间的跨组语义近重复，并检查 public/A/B 模板库之间变量重命名不变的 AMR
结构近重复。高相似只标记潜在近重复，不等同抄袭、数据泄漏或同一事件。

## 输入与全分母

- 服务器根目录固定为 `/workspace/swan-elastic-reconstruct`，只读 SSH 获取：
  `BANK_INPUTS.json`、calibration `INPUTS.json`、endpoint `SOURCES.json`、
  endpoint `BANK_BINDING.json`。
- 来源组固定为 public_bank、target_a_bank、target_b_bank、calibration、null、
  endpoint_pilot、endpoint_main。
- calibration/null 只取 `condition=clean` 作为来源原文；条件变体不重复计入。
- 每个跨组组合比较全部笛卡尔积，不抽样、不删高分、不按结果补样。
- 模板比较固定为 public/A/B 各50个实际绑定模板，共三组跨库组合。

## 文本语义近重复

1. 模型固定为本地缓存
   `sentence-transformers/all-MiniLM-L6-v2` revision
   `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`。
2. 设置 `HF_HUB_OFFLINE=1`、`TRANSFORMERS_OFFLINE=1`，设备固定 CPU；任何缺失
   文件立即停止，禁止联网补齐。
3. 文本先做 Unicode NFKC、空白折叠和首尾清理。保存的句子列表逐句编码，
   以规范化后字符数加权平均句向量，再做 L2 归一化；endpoint prompt 作为单段。
4. 相似度为文档向量余弦。主标记阈值冻结为 `cosine >= 0.95`；
   `0.90 <= cosine < 0.95` 为复核区，不计主标记。
5. 固定分布区间：`[-1,.50), [.50,.60), [.60,.70), [.70,.80),
   [.80,.85), [.85,.90), [.90,.95), [.95,1.000001]`。
6. 每个跨组组合保存最高20对；仅输出稳定 pair SHA256、左右组名、相似度，
   不输出来源编号或正文。

## AMR 结构近重复

1. 使用 `penman 1.3.1` 解析实际绑定模板。变量名不进入任何特征。
2. 节点标签为 concept 与排序后的常量属性；边标签保留方向和 role。
3. 完全结构重复：使用标签感知的有向多重图同构判断，变量重命名不影响结果。
4. 近重复：对每个节点计算0至2轮有向 Weisfeiler–Lehman 标签，组成多重集；
   分数为两图特征多重集的加权 Jaccard。
5. 主标记冻结为 `WL-Jaccard >= 0.90` 且节点数比 `min/max >= 0.80`；
   `WL-Jaccard >= 0.80` 且节点数比达门为复核区。
6. 分布区间与文本相同。三组跨库比较全部笛卡尔积；每组保存最高20对的
   pair SHA256、组名、分数、节点数，不输出模板正文。

## 判定与停止

- 报告主标记数、复核区数、全分母、分布和 top pair 哈希。
- 任一来源、模板或模型资产不可读取，或解析失败，停止并保留全分母失败记录。
- 主标记出现时记录为需人工核查的近重复候选；不得直接写成泄漏或抄袭。
- 本审计不支持检测性能、攻击成功率、人工质量、事件级重叠或因果结论。

