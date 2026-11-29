# Experiment backlog

All experiments below are planned; no speed or memory claim is made.

| ID | Host | Engine | Experiment | Status |
|---|---|---|---|---|
| B01 | Desktop | llama.cpp | Small GGUF baseline, pp128/tg128 on RTX 4060 only | Planned |
| B02 | DGX Spark | llama.cpp | Same artifact and settings as B01 | Planned |
| B03 | Desktop | InferSSD | MoE expert offload; compare prefetch settings and disk throughput | Planned |
| B04 | DGX Spark | InferSSD | Large MoE model; memory, prefill and decode observations | Planned |
| B05 | Both | Ollama | API timing with a fixed prompt and generation settings | Planned |
| B06 | Both | llama.cpp | Same model across quantisation levels; throughput and quality | Planned |

## Run report template

- Experiment ID and UTC timestamp:
- Host label:
- Engine, build commit/version:
- Model repository, revision, quantisation, shard hashes:
- Exact redacted launch command and environment:
- GPU/CPU offload settings and context:
- Repetitions and warmup:
- Prompt processing (mean ± SD):
- Generation (mean ± SD):
- Peak memory and measurement method (or not measured):
- Power and measurement method (or not measured):
- Errors, observations, limitations:
- Evidence files (review and redact before publishing):

For InferSSD and Ollama, capture the runtime's own logs and version first. Use an identical workload where possible and record measurement boundaries. Do not publish an apples-to-oranges engine ranking.
