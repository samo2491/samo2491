# Benchmark methodology

## Baseline protocol

1. Record machine, OS, GPU/driver, engine version/commit, exact model source/revision, quantisation, and checksums of every model shard if feasible.
2. Use the same model and settings across hosts. Record GPU selection, layer offload, threads, batch size, KV cache settings, context depth, engine defaults and concurrent services.
3. Check available memory first. Do not start another model if it would interrupt existing services. Do not assume dual GPUs pool memory.
4. Start with pp128 and tg128, three repetitions with warmup enabled. Increase repetitions to at least five for a published comparison.
5. Record mean and standard deviation separately for prompt processing and generation. llama-bench excludes tokenisation and sampling, so do not equate it with end-to-end chat latency.
6. For API benchmarks report time to first token, decode throughput, total latency and token counts; do not mix API numbers with llama-bench synthetic tests.
7. Measure peak memory, power and temperatures separately when tools are available. On unified-memory systems distinguish system usage from discrete VRAM. This starter collector does not measure peak memory or power.
8. Publish failed runs as failures, never as zero-speed measurements. Preserve raw evidence and note limitations. Never expose tokens, hostnames, private IPs or absolute local paths.

## Comparison rules

- Same model revision, quantisation and workload before claiming a speedup.
- Distinguish cold startup, warm inference, prompt processing, decode and combined workloads.
- Report observed speed, not estimated or theoretical speed.
- Keep historical anecdotal observations separate from controlled runs.
- A model fitting in memory does not imply acceptable throughput or correctness.
- A benchmark summary is author-reviewed, not independently certified.
