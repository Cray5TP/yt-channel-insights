"""Builds data.js (figures + animation) and term.js (terminal GIF) from REAL runs. Run from anywhere: python build.py"""
import json, pathlib, subprocess, sys, time
HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
R = json.loads((ROOT / "analysis" / "results.json").read_text(encoding="utf-8"))
(HERE / "data.js").write_text("const D=" + json.dumps(R) + ";", encoding="utf-8")

URL = "https://www.youtube.com/@veritasium/videos"
VID = "https://www.youtube.com/watch?v=" + (ROOT / "analysis" / "outliers_science.md").read_text(encoding="utf-8").split("youtu.be/")[1].split(")")[0]
V = "https://www.youtube.com/@veritasium/videos"
W = VID
CMDS = [
    ("V=" + V, "V=" + V),
    ("time python yt_channel_insights.py outliers $V --n 30 | head -11 | cut -c1-100", None),
    ("W=https://www.youtube.com/watch?v=VIDEO_ID", "W=" + VID),
    ("python yt_channel_insights.py comments $W --max 100 --out c.md && wc -l c.md", None),
]
lines = []
pre = ""
for shown, real in CMDS:
    if real:
        pre += real + "; "
        lines.append(["cmd", shown]); continue
    r = subprocess.run(["bash", "-c", pre + shown], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    lines += [["cmd", shown], ["out", (r.stdout + r.stderr).strip("\n")]]
(ROOT / "c.md").unlink(missing_ok=True)
(HERE / "term.js").write_text("const L=" + json.dumps(lines) + ";", encoding="utf-8")
