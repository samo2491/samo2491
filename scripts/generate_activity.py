"""Generate a public-only repository dashboard using the GitHub REST API."""
import datetime as dt
import html
import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

owner = os.environ.get("PROFILE_OWNER", "samo2491")
headers = {"Accept": "application/vnd.github+json",
           "X-GitHub-Api-Version": "2022-11-28",
           "User-Agent": "profile-telemetry"}
if os.environ.get("GH_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]

repos = []
for page in range(1, 101):
    url = f"https://api.github.com/users/{quote(owner, safe='')}/repos?type=owner&per_page=100&page={page}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        batch = json.load(response)
    repos.extend(r for r in batch if not r.get("private") and r.get("visibility", "public") == "public")
    if len(batch) < 100:
        break
else:
    raise RuntimeError("Repository pagination limit reached")

originals = [r for r in repos if not r.get("fork") and r["name"].lower() != owner.lower()]
recent = sorted(originals, key=lambda r: r.get("pushed_at") or "", reverse=True)[:5]
stars = sum(r.get("stargazers_count", 0) for r in originals)
stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

def esc(value):
    return html.escape(str(value), quote=True)

def label(x, y, value, color="#cbd5e1", size=15, weight="normal"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" font-family="monospace">{esc(value)}</text>'

def short(value, n):
    return value if len(value) <= n else value[:n-1] + "…"

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="410" viewBox="0 0 1200 410" role="img">',
       '<title>Public GitHub project activity</title>',
       '<rect x="1" y="1" width="1198" height="408" rx="14" fill="#090e17" stroke="#26384b"/>',
       label(28, 33, "PROJECT TELEMETRY // PUBLIC REPOSITORIES", "#22d3ee", 16, "bold"),
       label(920, 33, "UTC " + stamp, "#94a3b8", 14)]
for x, heading, value, color in [
    (28, "ORIGINAL PROJECTS", len(originals), "#8bd448"),
    (416, "STARS ON ORIGINALS", stars, "#22d3ee"),
    (804, "PUBLIC FORKS", sum(bool(r.get("fork")) for r in repos), "#a78bfa"),
]:
    svg += [f'<rect x="{x}" y="52" width="368" height="90" rx="9" fill="#111a28" stroke="#26384b"/>',
            label(x+16, 78, heading, color, 14, "bold"),
            label(x+16, 120, value, "#f8fafc", 32, "bold")]

svg += [label(28, 177, "RECENTLY PUSHED // ORIGINAL PROJECTS", "#22d3ee", 14, "bold"),
        label(685, 177, "LANGUAGE", "#94a3b8", 13),
        label(1000, 177, "LAST PUSH (UTC)", "#94a3b8", 13)]
for i, r in enumerate(recent):
    y = 194 + i * 38
    svg += [f'<rect x="28" y="{y}" width="1144" height="33" rx="5" fill="#111a28"/>',
            label(42, y+22, short(r["name"], 48), "#f8fafc", 15),
            label(685, y+22, short(r.get("language") or "Not detected", 25), "#cbd5e1", 14),
            label(1000, y+22, (r.get("pushed_at") or "Unknown")[:10], "#94a3b8", 14)]
if not recent:
    svg.append(label(42, 223, "No public original projects found."))
svg += [label(28, 396, "Source: GitHub REST API | Excludes private repositories and this profile repository", "#94a3b8", 12), "</svg>"]
target = Path("assets/generated/activity.svg")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text("\n".join(svg) + "\n", encoding="utf-8")
