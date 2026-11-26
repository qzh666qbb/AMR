# Certified Resegmentation WP2 Readiness Conclusion

日期：2026-09-22

裁决：**执行合同冻结完成；当前 Mac 主机对两系统真实 WP2 均为 No-Go，
WP2 继续未授权。certified-resegmentation 项目仍为 Conditional-Go。**

本轮只读取公开 metadata/source 并运行离线本机检查。没有获取模型或 Arrow
payload，没有安装依赖，没有调用 watermark detector，也没有启动外部 GPU。

## 1. 冻结对象

未来 WP2 若被单独授权，只允许两个主系统：

| 系统 | 主配置 | Positive | Null |
|---|---|---|---|
| SemStamp | C4 LSH，`sp_dim=3`，`lambda=0.25` | 官方 C4 Pegasus、非 bigram 的 `text` | `original-c4-texts` |
| SimMark | C4 cosine，`[0.68,0.76]`，`K=250`，无 PCA | 官方 `c4-cosine` 的 `text` | `human/c4` |

代码、数据和模型 revision 均已固定在 `PROTOCOL.md`。禁止重新生成、换域、
使用 paraphrase positive 或根据结果缩小 threat set。

## 2. 资源核算

| 资源 | 当前 snapshot/content bytes |
|---|---:|
| `AbeHou/SemStamp-c4-sbert` | 438,964,159 |
| `hkunlp/instructor-large` | 1,346,259,440 |
| 冻结四个 dataset 目录所需文件 | 8,418,870 |
| **最小冻结 payload** | **1,793,642,469** |
| 两仓全部 Arrow | 147,254,848 |
| 两模型 + 全部 Arrow | 1,932,478,447 |

最小 payload 约 `1.670 GiB`，模型加全部 Arrow 约 `1.800 GiB`。本机审计时
约有 `207 GiB` 可用，按“两倍 broad payload + 20 GiB”预留规则仍通过，
因此 **storage 不是 No-Go 原因**。

Hugging Face 两模型仓 `usedStorage` 合计 `7,588,361,586` bytes，但该字段
包含仓库历史，不能当作当前 snapshot 下载量。

## 3. 当前主机阻塞

### 3.1 SemStamp 硬件不等价

官方 `detection.py` 把 LSH model 固定到 `device='cuda'`；
`sampling_lsh_utils.get_mask_from_seed` 又硬编码：

```python
torch.randperm(n_bins, device="cuda", generator=rng)
```

当前机器是 macOS arm64，两个现有 torch 环境均为：

- `torch==2.4.1`；
- `cuda_available=false`；
- `mps_available=true`。

MPS 可用不能替代官方 CUDA RNG/mask 路径。强行改成 CPU/MPS 会改变待复现
实现，不能称为官方 SemStamp 等价 detector。

### 3.2 模型与依赖未就绪

两个目标 Hugging Face cache 均不存在，两个现有虚拟环境也都没有
`sentence-transformers`。更重要的是官方 lock 冲突：

| 包 | SemStamp | SimMark |
|---|---:|---:|
| torch | 2.3.0 | 2.4.1 |
| transformers | 4.35.2 | 4.46.3 |
| sentence-transformers | 3.0.1 | 3.2.1 |
| numpy | 1.26.4 | 1.24.4 |
| datasets | 2.19.1 | 3.1.0 |

所以不能在现有共享环境中“补一个包”后宣称复现；未来至少需要两个独立、
不可变的 Linux GPU 环境。

### 3.3 数据和许可未闭合

- SemStamp code、data 和 model metadata 均无明确 license；
- SimMark code 为 MIT，Instructor-large 为 Apache-2.0；
- SimMark dataset metadata 的 license 字段为空。

公开可访问不自动构成再分发或使用授权。本轮不作法律结论，但将使用依据
保留为 payload 下载前的硬门。

Arrow 正文尚未读取，因此 row count、重复项、source overlap、实际字段
类型、eligible 文档数和 20/40/40 null split 都仍是未验证状态。公开数据
“存在”不能替代这些执行证据。

## 4. 已解决的执行歧义

本协议已冻结以下此前缺失项：

1. 两个主系统、代码/数据/model revision 和 clean-positive 文件；
2. 不生成新文本，只读取官方已发布 positive/null；
3. 原始字符串只分句一次，之后所有候选直接传 unit list；
4. `\S+` atom、全 gap、固定 `N`、unit 长度 `5--35`、`k=0..3`；
5. SemStamp 无 prefix，SimMark 严格复现 non-first leading space；
6. adapter 的 `k=0` 官方入口等价门；
7. SimMark `gamma`、certificate calibration 和 test 三者隔离；
8. post-certificate split-conformal 阈值和 strict `>`；
9. 主半径 `k=1`、两个系统 Bonferroni FPR 门及 non-vacuity Stop 门；
10. 模型/跨度/pair-score/DP 缓存键和 GPU 资源停止条件。

这说明后续若获得资源授权，不需要边跑边决定统计协议。但“协议完整”不等于
“环境就绪”或“实验已授权”。

## 5. Readiness 门

| 门 | 结果 |
|---|---|
| WP1b exact pairwise DP | Pass（既有） |
| WP1c post-certificate calibration 实现 | Pass（合成预检） |
| WP2 执行合同 | Pass（已冻结） |
| 本机存储预留 | Pass |
| 两个目标模型已缓存 | Fail |
| SemStamp exact dependency lock | Fail |
| SimMark exact dependency lock | Fail |
| SemStamp CUDA 官方路径 | Fail |
| 许可/使用依据 | 未解决 |
| Arrow schema/row/overlap | 未执行 |
| direct-list adapter + `k=0` 等价 | 未实现 |
| 独立真实 null cohorts | 未物化 |
| payload 下载授权 | 无 |
| detector 执行授权 | 无 |
| **当前主机 WP2** | **No-Go** |
| **整体项目** | **Conditional-Go** |

## 6. 下一合法动作

当前不应在 Mac 上下载模型后尝试“先跑 SimMark，再想办法兼容 SemStamp”，
因为这会形成单系统、环境不对称且阈值未物化的半成品证据。

只有以下五项同时获得明确授权后，才可新建 WP2 execution 目录：

1. 记录 SemStamp 与 SimMark 数据/模型的使用依据；
2. 分配 NVIDIA CUDA Linux 主机，并分别构建两个官方 dependency lock；
3. 授权最小 `1,793,642,469` bytes payload 及 package/cache 预算；
4. 先执行 Arrow schema/row/overlap 审计，再决定数据门是否通过；
5. 单独授权 adapter equivalence、detector-fit、calibration/test 和 positive
   detector 运行。

任一项未满足，WP2 保持未授权。机器可读证据见 `audit_results.json`。

## 7. 调用声明

本轮实际新增：

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`

公开网络活动仅限 GitHub/Hugging Face metadata、README、requirements 和
source code 的只读核验。
