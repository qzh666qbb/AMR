# 服务器资产清单与本地对应关系

2026-10-30 完善归档。通过既有SSH入口只读扫描9个已定位的P2相关远端目录，逐文件取得体积与SHA256，并核对本目录中的副本。认证信息未写入本表。

## 本次核对

- 远端共 7,687 个文件；7,373 个文件在本目录找到SHA相同的副本。
- 补齐948个此前遗漏文件，约21.22MB；原有本地实验文件未覆盖。
- 服务器证据区实际保存 3,727 个普通文件；其余已核对副本位于02_实验，无须重复下载。
- 另保留6个源码符号链接，全部指向本目录内部存在的文件，单独记入目录清单。
- 314 个文件保留在服务器：预训练模型缓存、进程配置/管理日志及锁文件，逐项记录见下表。
- 原6份SHA清单（2,779条）保留；新补齐文件以本次完整远端清单为准。

## 运行目录对照

| 运行目录 | 远端位置 | 对应实验 | 远端文件 | 本地SHA一致 | 仅远端 |
|---|---|---|---:|---:|---:|
| cycle2-base | `/workspace/semantic-sequence-cycle2-private` | [实验](../02_实验/semantic_sequence_cycle2) | 62 | 31 | 31 |
| cycle2-execution2 | `/workspace/semantic-sequence-cycle2-execution2-private` | [实验](../02_实验/semantic_sequence_cycle2/execution2) | 90 | 56 | 34 |
| cycle2-execution3 | `/workspace/semantic-sequence-cycle2-execution3-private` | [实验](../02_实验/semantic_sequence_cycle2/execution3) | 77 | 43 | 34 |
| cycle2-execution4 | `/workspace/semantic-sequence-cycle2-execution4-private` | [实验](../02_实验/semantic_sequence_cycle2/execution4) | 499 | 465 | 34 |
| cycle2-execution5 | `/workspace/semantic-sequence-cycle2-execution5-private` | [实验](../02_实验/semantic_sequence_cycle2/execution5) | 196 | 162 | 34 |
| readout1 | `/workspace/semantic-sequence-readout1-private` | [实验](../02_实验/semantic_sequence_readout1) | 2120 | 2086 | 34 |
| fact-layers-v3 | `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1` | [实验](../02_实验/semantic_fact_layers_v3_parse1) | 213 | 208 | 5 |
| alignment-review1 | `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_alignment_review1_7967edd4b292` | [实验](../02_实验/semantic_sequence_stage1_run2/alignment_review1) | 54 | 54 | 0 |
| stage1-run2 | `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2` | [实验](../02_实验/semantic_sequence_stage1_run2) | 4376 | 4268 | 108 |

## 本地文件结构

`evidence/<运行名>/` 保留远端相对目录。旧6批主体为 `run/private/`，新增日志/控制文件位于运行目录根或 `run/`；v3与stage1运行副本按其原目录布局保存。
相同相对路径但SHA不同的远端文件单独保存于evidence，不覆盖02_实验已有文件。

`stage1-run2`中的`multiscale_transfer*`仍属于P1 §7的共享档案；归档不新增P2样本或独立实验。

## 完整机器清单

- [远端路径、体积和SHA](manifests/REMOTE_INVENTORY_20261030.json)
- [逐文件本地对应、保留状态和SHA](manifests/REMOTE_LOCAL_COMPARISON_20261030.json)
- [整理后独立校验](../06_迁移记录/整理校验.json)

## 仅在服务器保留的文件

模型缓存记录其所在目录和逐文件SHA；配置与日志只记录元数据，不复制进程管理或认证配置内容。

| 远端文件 | 保留类别 | 字节数 |
|---|---|---:|
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-cycle2-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-cycle2-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-cycle2-execution2-private/gpu.lock` | 锁文件 | 0 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-cycle2-execution2-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-cycle2-execution2-private/supervisor.conf` | 运行管理文件 | 1040 |
| `/workspace/semantic-sequence-cycle2-execution2-private/supervisord.log` | 运行管理文件 | 793 |
| `/workspace/semantic-sequence-cycle2-execution3-private/gpu.lock` | 锁文件 | 0 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-cycle2-execution3-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-cycle2-execution3-private/supervisor.conf` | 运行管理文件 | 1040 |
| `/workspace/semantic-sequence-cycle2-execution3-private/supervisord.log` | 运行管理文件 | 797 |
| `/workspace/semantic-sequence-cycle2-execution4-private/gpu.lock` | 锁文件 | 0 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-cycle2-execution4-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-cycle2-execution4-private/supervisor.conf` | 运行管理文件 | 1040 |
| `/workspace/semantic-sequence-cycle2-execution4-private/supervisord.log` | 运行管理文件 | 793 |
| `/workspace/semantic-sequence-cycle2-execution5-private/gpu.lock` | 锁文件 | 0 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-cycle2-execution5-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-cycle2-execution5-private/supervisor.conf` | 运行管理文件 | 1043 |
| `/workspace/semantic-sequence-cycle2-execution5-private/supervisord.log` | 运行管理文件 | 793 |
| `/workspace/semantic-sequence-readout1-private/gpu.lock` | 锁文件 | 0 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/1_Pooling/config.json` | 模型缓存 | 190 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/config.json` | 模型缓存 | 612 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/model.safetensors` | 模型缓存 | 90868376 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/modules.json` | 模型缓存 | 349 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/sentence_bert_config.json` | 模型缓存 | 53 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/special_tokens_map.json` | 模型缓存 | 112 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/tokenizer.json` | 模型缓存 | 466247 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/tokenizer_config.json` | 模型缓存 | 350 |
| `/workspace/semantic-sequence-readout1-private/run/private/minilm/vocab.txt` | 模型缓存 | 231508 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/config.cfg` | 模型缓存 | 5741 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/meta.json` | 模型缓存 | 10128 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/semantic-sequence-readout1-private/run/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/semantic-sequence-readout1-private/supervisor.conf` | 运行管理文件 | 949 |
| `/workspace/semantic-sequence-readout1-private/supervisord.log` | 运行管理文件 | 1592 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1/private/supervisor/daemon.log` | 运行管理文件 | 1050 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1/private/supervisor/error.log` | 运行管理文件 | 0 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1/private/supervisor/run.lock` | 运行管理文件 | 0 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1/private/supervisor/runner.log` | 运行管理文件 | 876 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_fact_layers_v3_parse1/private/supervisor/supervisord.conf` | 运行管理文件 | 1578 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/LICENSE` | 模型缓存 | 1056 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/LICENSES_SOURCES` | 模型缓存 | 2347 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/README.md` | 模型缓存 | 2587 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/accuracy.json` | 模型缓存 | 6341 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/config.cfg` | 模型缓存 | 5527 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/meta.json` | 模型缓存 | 10106 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1/private/supervisor.conf` | 运行管理文件 | 1440 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/LICENSE` | 模型缓存 | 1056 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/LICENSES_SOURCES` | 模型缓存 | 2347 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/README.md` | 模型缓存 | 2587 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/accuracy.json` | 模型缓存 | 6341 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/config.cfg` | 模型缓存 | 5527 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/meta.json` | 模型缓存 | 10106 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer1_run2/private/supervisor.conf` | 运行管理文件 | 1485 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/LICENSE` | 模型缓存 | 1056 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/LICENSES_SOURCES` | 模型缓存 | 2347 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/README.md` | 模型缓存 | 2587 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/accuracy.json` | 模型缓存 | 6341 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/config.cfg` | 模型缓存 | 5527 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/meta.json` | 模型缓存 | 10106 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer2/private/supervisor.conf` | 运行管理文件 | 2171 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/LICENSE` | 模型缓存 | 1056 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/LICENSES_SOURCES` | 模型缓存 | 2347 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/README.md` | 模型缓存 | 2587 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/accuracy.json` | 模型缓存 | 6341 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/attribute_ruler/patterns` | 模型缓存 | 14735 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/config.cfg` | 模型缓存 | 5527 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/lemmatizer/lookups/lookups.bin` | 模型缓存 | 972893 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/meta.json` | 模型缓存 | 10106 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/ner/cfg` | 模型缓存 | 221 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/ner/model` | 模型缓存 | 6154601 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/ner/moves` | 模型缓存 | 1064 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/parser/cfg` | 模型缓存 | 222 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/parser/model` | 模型缓存 | 319909 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/parser/moves` | 模型缓存 | 1571 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/senter/cfg` | 模型缓存 | 23 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/senter/model` | 模型缓存 | 197089 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/tagger/cfg` | 模型缓存 | 615 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/tagger/model` | 模型缓存 | 19829 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/tok2vec/cfg` | 模型缓存 | 4 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/tok2vec/model` | 模型缓存 | 6269370 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/tokenizer` | 模型缓存 | 77066 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/vocab/key2row` | 模型缓存 | 1 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/vocab/lookups.bin` | 模型缓存 | 70040 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/vocab/strings.json` | 模型缓存 | 1103983 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/vocab/vectors` | 模型缓存 | 128 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/spacy_model/vocab/vectors.cfg` | 模型缓存 | 22 |
| `/workspace/swan-elastic-reconstruct/experiments/semantic_sequence_stage1_run2/multiscale_transfer3/private/supervisor.conf` | 运行管理文件 | 2918 |

## 范围说明

这9个目录是依据既有协议与远端工作区定位的范围，不声称扫描服务器全部磁盘。模型和第三方运行环境的恢复依赖对应实验FREEZE/ASSET_MANIFEST与原运行环境，文件整理通过不等于模型推理或科学复现通过。
本次未启动实验、未调用GPU模型、未改写冻结数据或终态。
