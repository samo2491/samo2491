#!/usr/bin/env python3
"""Render the research dashboard from reviewed result summaries."""
import argparse
import datetime as dt
import html
import json
import math
from pathlib import Path

def label(x, y, value, color="#cbd5e1", size=15, bold=False):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="monospace" '
            f'font-size="{size}" font-weight="{"bold" if bold else "normal"}">'
            f'{html.escape(str(value))}</text>')

def load_results(directory):
    records = []
    ids = set()
    for path in sorted(directory.glob("*.json")):
        r = json.loads(path.read_text())
        if r.get("schema") != 1 or r.get("host") not in {"desktop", "dgx-spark"} or r.get("engine") != "llama.cpp":
            raise ValueError(f"Unsupported result: {path.name}")
        if r["run_id"] in ids:
            raise ValueError(f"Duplicate run id: {path.name}")
        ids.add(r["run_id"])
        stamp = dt.datetime.fromisoformat(r["timestamp_utc"])
        if stamp.tzinfo is None:
            raise ValueError("Timestamp must include timezone")
        tests = r["tests"]
        if sorted(t["kind"] for t in tests) != ["pp", "tg"]:
            raise ValueError("Expected one pp and one tg test")
        for t in tests:
            if not isinstance(t["tokens"], int) or t["tokens"] < 1:
                raise ValueError("Invalid token count")
            if not math.isfinite(t["mean_tps"]) or t["mean_tps"] <= 0 or not math.isfinite(t["stddev_tps"]) or t["stddev_tps"] < 0:
                raise ValueError("Invalid measurement")
        records.append((stamp, r))
    return sorted(records, key=lambda row: row[0], reverse=True)

def render(records):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img">',
           '<title>Local AI research benchmark dashboard</title>',
           '<rect x="1" y="1" width="1198" height="298" rx="14" fill="#090e17" stroke="#26384b"/>',
           label(28, 35, "LOCAL AI LAB // BENCHMARK TELEMETRY", "#22d3ee", 16, True),
           label(885, 35, f"PUBLISHED RUNS: {len(records)}", "#94a3b8", 14)]
    for x, host, title, color in [(28, "dgx-spark", "NVIDIA DGX SPARK", "#8bd448"),
                                  (612, "desktop", "DESKTOP WORKSTATION", "#22d3ee")]:
        svg += [f'<rect x="{x}" y="55" width="560" height="202" rx="10" fill="#111a28" stroke="#26384b"/>',
                label(x+18, 83, title, color, 15, True)]
        found = next((r for _, r in records if r["host"] == host), None)
        if found is None:
            svg += [label(x+18, 132, "BASELINE PENDING", "#f8fafc", 23, True),
                    label(x+18, 166, "No published measurements yet.", "#94a3b8"),
                    label(x+18, 195, "Run the collector and review evidence.", "#94a3b8", 14)]
        else:
            name = str(found["model"])
            svg.append(label(x+18, 111, name[:51] + ("…" if len(name)>51 else ""), "#f8fafc", 15))
            for i, kind in enumerate(["pp", "tg"]):
                t = next(t for t in found["tests"] if t["kind"] == kind)
                svg.append(label(x+18, 150+i*35, f"{kind}{t['tokens']}: {t['mean_tps']:.2f} ± {t['stddev_tps']:.2f} tok/s", color, 17, True))
            svg.append(label(x+18, 226, f"{found['repetitions']} reps | {found['timestamp_utc'][:10]} | llama-bench", "#94a3b8", 13))
    svg += [label(28, 282, "Latest author-reviewed summary per host; settings may differ. Not a direct speed comparison.", "#94a3b8", 13), "</svg>"]
    return "\n".join(svg)+"\n"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results", type=Path, default=Path(__file__).resolve().parents[1]/"results")
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    if not args.results.is_dir():
        p.error("results directory not found")
    svg = render(load_results(args.results))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
