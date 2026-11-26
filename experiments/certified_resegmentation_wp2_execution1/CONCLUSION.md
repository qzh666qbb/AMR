# Certified Resegmentation WP2 数据与等价预检结论

日期：2026-09-22

## 裁决

本轮获授权范围内的两个门均已完成：

1. **Arrow 身份门：Pass。**
2. **官方 detector core 与 direct-list adapter 的 `k=0` 等价门：Pass，
   但 SemStamp 存在预分数 positive attrition。**

这不是完整 WP2 主实验。未运行完整 cohort、完整 SimMark `gamma` 拟合、
certificate、阈值校准、FPR、TPR 或 non-vacuity 分析；整体项目仍为
**Conditional-Go**。

## 固定环境

执行机为 Ubuntu 22.04.5、16 核 Xeon Gold 6226R、RTX 3090 24GB，
NVIDIA driver 595.80。两套环境隔离：

| 系统 | Torch | CUDA | Transformers | SentenceTransformers | NLTK |
|---|---|---|---|---|---|
| SemStamp | `2.3.0+cu121` | `12.1` | `4.35.2` | `3.0.1` | `3.8.1` |
| SimMark | `2.4.1+cu121` | `12.1` | `4.46.3` | `3.2.1` | `3.9.1` |

两环境 `pip check` 均通过；真实 CUDA tensor 运算通过。SemStamp 额外执行了
与官方硬编码路径一致的 CUDA `Generator` 和
`randperm(device="cuda")` smoke。

## Payload 身份

| 系统 | null | positive | 组内重复 | 跨角色 overlap | 冻结 null split |
|---|---:|---:|---:|---:|---|
| SemStamp | 1,000 | 1,000 | 0 | 0 | 200 / 400 / 400 |
| SimMark | 1,000 | 1,000 | 0 | 0 | 200 / 400 / 400 |

四个 Arrow blob、代码 revision、schema 和字段类型均与冻结合同一致。
身份在资格判断和 detector score 前冻结；未进行补样或重分配。

模型权重也通过固定 revision 和 SHA256 核验：

- SemStamp：
  `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee`；
- Instructor-large 主权重：
  `fb7f63752cf10103be938bc50dfad0b6fa1e63bc67b963471fc827838d9bbb41`；
- Instructor-large Dense 权重：
  `a6e82cba0876dacbadccdea565c9e19e29848d994d23968bd1343b8f0f762bdc`。

## `k=0` 等价结果

每个系统按冻结 identity hash 选择最前的 20 篇 detector-fit null、
20 篇 calibration null 和 20 篇 positive。没有查看或报告聚合
TPR/FPR。

| 系统 | 选择身份 | 实际评分 | 预分数排除 | 等价门 | 最大误差 | 墙钟 | 峰值显存 |
|---|---:|---:|---:|---|---:|---:|---:|
| SemStamp | 60 | 43 | 17 | 258/258 gate 为真 | 精确相同 | 32.002s | 452,979,200 B |
| SimMark | 60 | 60 | 0 | 240/240 gate 为真 | `0.0` | 9.229s | 1,759,754,752 B |

SemStamp 逐项核对 P0 unit、LSH region、CUDA accept mask、hit 和最终
z-score。20+20 个 null 全部通过；hash 最前的 20 个 positive 中仅 3 个
满足 P0 合同，另外 17 个因原始 list unit 含边缘空白，在读取 detector
score 前排除。未用后续 positive 补位。

SimMark 逐项核对官方 `fix_space=True` 预处理字符串、cosine、soft count
和 z-score，最大绝对误差均为 `0.0`。20 篇 detector-fit 子样本的
1,000-bin histogram 给出退化临时 `gamma`；完整 `gamma` 按合同需要全部
200 篇 detector-fit，超出本轮最多 60 篇的授权。因此等价测试显式使用
`gamma=0.5` sentinel。它只验证两条实现路径，不是冻结 detector 参数，
不能用于 FPR/TPR。

固定的 SimMark 版本组合在加载 Instructor 模型时提示
`include_prompt=False` pooling 警告。官方代码没有执行该修改，本轮为保持
官方路径一致也未修改模型配置。等价门通过不消除该 detector 复现解释风险。

## 调用与边界

- provider/API 调用：`0`
- watermark generation：`0`
- LLM judge：`0`
- 唯一 detector 身份上限：每系统 `60`
- 等价运行期间网络访问：`0`
- 正文写入审计产物：`0`

本轮没有授权、也没有执行完整 200 篇 SimMark fit、完整 eligibility、
pair-score lattice、certificate、calibration/test 或 positive 主实验。

## 证据

核心结果：

- `detector_equivalence/semstamp_equivalence_60.json`：
  `c19917805248bff95afe2bc4f820ed781cb6728088cb45d8d3ee02098bc24861`
- `detector_equivalence/simmark_equivalence_60.json`：
  `8023b97d408da5cb0eee0eee26398b00d1df6b3caee4c5713b4acffbfab6e30b`
- 远端 19 项执行 manifest：
  `ce9a678128409e05701a1b04b250f97d4da8558f62e20d0a54e64b6acad373e3`

同步后对这 19 项逐项复算，失败数为 `0`。完整环境锁、CUDA smoke、NLTK
资源 hash、模型文件 manifest、Arrow identity manifest 和运行日志均位于
本目录。

## 后续裁决

后续全量 score-blind eligibility 已在
`../certified_resegmentation_wp2_eligibility1/` 完成。两系统的冻结
calibration、test 和 positive 最低门均失败，SimMark detector-fit 门也
失败。因此当前 WP2 已按合同 **Stop / No-Go**，不再进入 `gamma`、真实
span 计时或完整 certificate/FPR/non-vacuity 运行。
