"""Real run of yt_channel_insights on public channels. Writes results.json (counts and public titles only, no comment text)."""
import json, re, subprocess, sys, time, platform
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import yt_channel_insights as y

CHANNELS = {"science": "https://www.youtube.com/@veritasium/videos", "programming": "https://www.youtube.com/@Fireship/videos"}
N = 30
res = {"date": time.strftime("%Y-%m-%d"), "machine": platform.platform(), "n_per_channel": N, "channels": {}, "commands": []}

def cli(*a):
    t = time.time()
    r = subprocess.run([sys.executable, str(ROOT / "yt_channel_insights.py"), *a], capture_output=True, text=True, encoding="utf-8")
    dt = time.time() - t
    res["commands"].append({"args": " ".join(a), "seconds": round(dt, 1), "exit": r.returncode})
    return r.stdout, dt

for kind, url in CHANNELS.items():
    out, dt = cli("outliers", url, "--n", str(N))
    rows = [l for l in out.splitlines() if l.startswith("| ") and l[2].isdigit()]
    head = out.splitlines()[1]
    n = int(re.search(r"(\d+) videos", head).group(1)); med = int(re.search(r"median views ([\d,]+)", head).group(1).replace(",", ""))
    parsed = []
    for l in rows:
        c = [x.strip() for x in l.strip("|").split("|")]
        parsed.append({"title": re.sub(r"^\[|\]\(.*$", "", c[1]), "views": int(c[2].replace(",", "")), "x_median": float(c[3]), "verdict": c[4]})
    res["channels"][kind] = {"url": url, "videos": n, "analysed": len(parsed), "median_views": med, "seconds": round(dt, 1),
        "breakout_5x": sum(p["verdict"].startswith("breakout") for p in parsed),
        "strong_2_5x": sum(p["verdict"].startswith("strong") for p in parsed),
        "mild": sum(p["verdict"].startswith("mild") for p in parsed),
        "max_x_median": max((p["x_median"] for p in parsed), default=0), "top": parsed[:5], "table_rows": parsed}
    time.sleep(2)
    (ROOT / "analysis" / f"outliers_{kind}.md").write_text(out, encoding="utf-8")

# comments for one video per channel (top 3 by multiple, but first listed row), 100 comments max
for kind, ch in res["channels"].items():
    top = ch["top"][0]
    vid = re.search(r"youtu\.be/([\w-]+)", (ROOT / "analysis" / f"outliers_{kind}.md").read_text(encoding="utf-8")).group(1)
    out, dt = cli("comments", f"https://www.youtube.com/watch?v={vid}", "--max", "100")
    ls = [l for l in out.splitlines() if re.match(r"- \(\d+\) ", l)]
    likes = [int(re.match(r"- \((\d+)\)", l).group(1)) for l in ls]
    ch["comments"] = {"video": top["title"], "downloaded": len(ls), "seconds": round(dt, 1), "top_comment_likes": max(likes, default=0), "median_comment_likes": sorted(likes)[len(likes)//2] if likes else 0}
    time.sleep(2)

res["total_seconds"] = round(sum(c["seconds"] for c in res["commands"]), 1)
(ROOT / "analysis" / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
for k, c in res["channels"].items():
    print(k, c["videos"], c["median_views"], c["breakout_5x"], c["strong_2_5x"], c["seconds"], c["comments"])
