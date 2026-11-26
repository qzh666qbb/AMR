# Certified Resegmentation WP2a Adapter Scale Protocol

日期：2026-09-22

状态：**零模型、零数据 payload 的规模与确定性审计；不授权真实 WP2。**

本审计验证已通过小实例合同测试的 canonical unit-list adapter，在冻结
threat set 的 100/200/300-atom 尺度上仍能完整预计算文本 pair score，并
驱动 exact edge-state DP。它只测量 Python 文本 render、合成 scorer 和 DP，
不估计真实 embedding、CUDA、VRAM 或完整 WP2 GPU-hours。

## 1. 冻结配置

| 参数 | 值 |
|---|---|
| 系统字符串合同 | `semstamp`、`simmark` |
| atom 数 | 100、200、300 |
| 原 unit 长度 | 20 atoms |
| unit 数 | 5、10、15 |
| 合法 unit 长度 | 5--35 atoms |
| 合法边界 | 全部内部 atom gap |
| 半径 | `k=0,1,2,3` |
| scorer | SHA256-based deterministic adjacent-text pair function |
| normalization | 固定 edge 数 `m-1` |
| threshold | `0.0`，仅用于软件路径，不作效果解释 |

每个 atom 是唯一 ASCII token。`P0` 以 list 形式进入 adapter，候选 unit
必须由 canonical tape 原样切片。SemStamp 不加 prefix；SimMark 对所有
non-first unit 增加一个 ASCII leading space。

合成 pair scorer 定义为：

```text
b = SHA256(UTF8(previous) || 0x00 || UTF8(current))[0:8]
q = ((big_endian_uint64(b) mod 2001) - 1000) / 100
```

该 scorer 只提供确定、有限且内容敏感的 pair 值，不模拟任何 watermark
detector。

## 2. 审计项

对每个 atom 数与 system 的 6 个主配置：

1. 预计算全部合法 `q(h,i,j)`；
2. 检查 scorer 调用数等于 pair-score map 大小；
3. 对 `k=0..3` 分别运行 exact edge-state DP；
4. 检查 $C_{k+1}\le C_k$；
5. 检查 threat-set size 随 $k$ 不减；
6. 直接用 rendered P0 复算 original score；
7. 直接 render 最坏边界并复算 certified score；
8. 核对两个 system 的 threat-set histogram 完全相同；
9. 核对 SimMark leading-space 确实使 pair-score SHA 与 SemStamp 不同。

另对两个 system 的 300-atom 配置完整重复 pair 预计算和四个半径。排除时间
字段后，canonical tape SHA、pair-score SHA、score、边界、histogram、
状态数和转移数必须逐项相同。

## 3. 工程门

沿用 WP1b 已冻结的 300-token 单次 DP 10 秒 Stop 门：

```text
max elapsed exact DP at N=300 < 10 seconds
```

文本 pair 预计算采用 5 秒本机工程门：

```text
max elapsed adapter pair precompute at N=300 < 5 seconds
```

5 秒门是在一次不写证据的 smoke measurement 后、正式审计前固定；它不是
预注册统计门，也不能外推真实 embedder 时间。正式结果必须同时满足：

- 300 atom pair 数为 `250,821`；
- 300 atom、`k=3` threat-set size 为 `14,606,509`；
- 所有 P0 与 witness 复算误差 `<=1e-12`；
- 两个 300-atom repeat 的稳定输出完全一致；
- 两个时间门均通过。

## 4. 解释边界

Pass 只说明 adapter 增加文本 render 和系统 prefix 后，现有 exact DP 在冻结
规模上仍可行且确定。它不能说明：

- 官方 NLTK 对真实 Arrow 字段的 P0；
- SemStamp region/mask/hit 或 SimMark embedding/cosine 的等价性；
- 模型 forward、batching、GPU cache、VRAM 或完整运行时；
- 真实 positive/null 的 certificate score、FPR、TPR 或 non-vacuity；
- 当前 Mac 能替代 SemStamp 官方 CUDA RNG 路径。

因此本审计不改变
`certified_resegmentation_wp2_readiness1` 的 current-host No-Go，也不解除
payload、许可、依赖 lock、Linux CUDA 或 detector 执行授权门。

## 5. 调用边界

- provider/API：`0`
- watermark generation：`0`
- watermark detector：`0`
- LLM judge：`0`
- AMR parser：`0`
- S2Match：`0`
- 模型 payload 下载：`0`
- 数据 payload 下载：`0`
- 外部 GPU：`0`
- 网络访问：`0`
