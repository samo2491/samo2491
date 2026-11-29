#!/usr/bin/env python3
"""Run a local llama-bench experiment. Never uploads files or changes services."""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import subprocess
import uuid

def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return n

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", required=True, choices=["desktop", "dgx-spark"])
    p.add_argument("--bench", required=True, type=Path)
    p.add_argument("--model", required=True, type=Path)
    p.add_argument("--model-id", required=True, help="Public model label, not a local path")
    p.add_argument("--gpu-layers", type=int, default=99)
    p.add_argument("--threads", type=positive, default=8)
    p.add_argument("--prompt", type=positive, default=128)
    p.add_argument("--generate", type=positive, default=128)
    p.add_argument("--repetitions", type=positive, default=3)
    p.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "runs-local")
    args = p.parse_args()
    bench = args.bench.expanduser().resolve()
    model = args.model.expanduser().resolve()
    if not bench.is_file() or not os.access(bench, os.X_OK):
        p.error("llama-bench executable not found or not executable")
    if not model.is_file() or model.suffix.lower() != ".gguf":
        p.error("select a local GGUF file (first shard for a split model)")
    if args.gpu_layers < 0:
        p.error("gpu-layers must be nonnegative")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._/-]{0,99}", args.model_id) or ".." in args.model_id:
        p.error("use a short public model label without local paths")
    now = dt.datetime.now(dt.timezone.utc)
    run_id = now.strftime("%Y%m%dT%H%M%SZ") + "-" + args.host + "-" + uuid.uuid4().hex[:8]
    out = args.output_dir / run_id
    out.mkdir(parents=True, exist_ok=False)
    cmd = [str(bench), "-m", str(model), "-ngl", str(args.gpu_layers),
           "-p", str(args.prompt), "-n", str(args.generate), "-t", str(args.threads),
           "-r", str(args.repetitions), "-o", "json"]
    (out / "command-local.json").write_text(json.dumps(cmd, indent=2) + "\n")
    print("Local evidence directory:", out, flush=True)
    with (out / "raw.json").open("w") as raw, (out / "stderr.log").open("w") as err:
        completed = subprocess.run(cmd, stdout=raw, stderr=err, check=False)
    if completed.returncode:
        raise SystemExit(f"Benchmark failed ({completed.returncode}); inspect stderr.log. No summary generated.")
    raw = json.loads((out / "raw.json").read_text())
    if not isinstance(raw, list):
        raise SystemExit("Unexpected JSON format; inspect raw.json.")
    tests = []
    builds = set()
    for item in raw:
        pp, tg = int(item["n_prompt"]), int(item["n_gen"])
        if (pp > 0) == (tg > 0):
            continue
        rate, sd = float(item["avg_ts"]), float(item["stddev_ts"])
        if not math.isfinite(rate) or rate <= 0 or not math.isfinite(sd) or sd < 0:
            raise SystemExit("Invalid throughput measurement.")
        tests.append({"kind": "pp" if pp else "tg", "tokens": pp or tg,
                      "mean_tps": round(rate, 3), "stddev_tps": round(sd, 3)})
        build = str(item.get("build_commit", "unknown"))
        builds.add(build if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", build) else "unknown")
    if sorted(t["kind"] for t in tests) != ["pp", "tg"]:
        raise SystemExit("Expected exactly one pp and one tg result; inspect raw.json.")
    summary = {"schema": 1, "run_id": run_id, "timestamp_utc": now.isoformat(),
               "host": args.host, "engine": "llama.cpp", "model": args.model_id,
               "build": ",".join(sorted(builds)), "gpu_layers": args.gpu_layers,
               "threads": args.threads, "repetitions": args.repetitions, "tests": tests}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Review summary.json before copying it to results/. Nothing was uploaded.")

if __name__ == "__main__":
    main()
