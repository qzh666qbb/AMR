# SWAN 弹性检测 v3 P1b 启动记录

日期：2026-10-14。

## 启动前裁决

- v3 P0：Go，`PRECHECK.json` SHA256
  `b6af759d0822ad9c0271692881228a7506c8c92d0e6fe608cc07a02a1049182a`；
- 本地 SWAN 测试：50/50；
- 输入：1000 calibration + 210 development；
- calibration 起点：0；
- v2 partial 复用：否；
- 远端 v2 Supervisor：`EXITED`；
- 远端 v3 results 和 cache：启动前均不存在。

## 版本绑定

| 制品 | SHA256 |
|---|---|
| `src/core/elastic_v2.py` | `78add0bc0d7282e43681ae557ec51620c440304810832bd3819094a91f748c12` |
| `src/core/elastic_v2_development.py` | `2b3e9ce46df0f9b1680ec0f22def76a5fb647d85b698778e5b41f8ca253b9fc7` |
| `src/core/elastic_v3.py` | `e1a4060fc65c49fcbf2e369f732d5e22fa45d5d93217ea175e83f02775ea73fb` |
| `src/core/elastic_v3_development.py` | `9afa5f25140762886434a082a94945a61fd3e83847e657154883277be9f3dbac` |
| `INPUT_MANIFEST.json` | `a69f3122e98349de5425bb19fcd3ad014fb2eacc9b50aaef70b58514edf33d67` |
| calibration input | `754aae94f4210a681f3caa62449248a497595fc62af3ad024674367c1ed0e2ae` |
| development input | `50177525d7d4f823536db69248c0caa3fbe4bbf38a6d1b7e8cb0c685bfdc72fb` |

## 独立运行面

- 输出：`experiments/swan_elastic_v3_development1/`
- cache：`build/swan_elastic_v3_development1.db`
- Supervisor：`swan-elastic-v3-development1`
- flock：`/var/lock/swan-elastic-v3-development1.lock`
- runner：`src.core.elastic_v3_development`

部署只允许使用 `DEPLOY_FILES.txt`。注册 Supervisor 前必须在远端完成 50 个
SWAN 测试、输入 prepare 重放和 SHA 核验。启动后以远端
`HEARTBEAT.json` 为准；首次 heartbeat 必须是 calibration，且不能继承 v2
的 144 行进度。
