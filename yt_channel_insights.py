"""Free, yt-dlp based channel research: outlier videos vs the median, top comments, transcripts.

  python yt_channel_insights.py outliers <channel or shorts list URL> [--n 120] [--out report.md]
  python yt_channel_insights.py comments <video URL> [--max 300] [--out comments.md]
  python yt_channel_insights.py transcript <video URL> [--lang en] [--out transcript.txt]
  python yt_channel_insights.py demo        # self-test, no network

Works well for YouTube and TikTok. Instagram often blocks anonymous requests.
No API key needed; yt-dlp does the scraping. Respect each site's terms of service.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path


def run(args):
    r = subprocess.run([sys.executable, "-m", "yt_dlp", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 and not r.stdout:
        last = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""
        sys.exit("yt-dlp failed: " + last)
    return r.stdout


def label(lift):
    if lift >= 5:
        return "breakout (5x+)"
    if lift >= 2:
        return "strong (2-5x)"
    if lift >= 1.5:
        return "mild (1.5-2x)"
    return ""


def score(rows):
    """rows: [(id, views, title)] -> (median views, rows with a multiple of the median, descending)."""
    views = [v for _, v, _ in rows if v]
    if not views:
        return 0, []
    med = statistics.median(views)
    out = [(i, v, t, v / med) for i, v, t in rows if v]
    return med, sorted(out, key=lambda r: -r[3])


def cmd_outliers(a):
    raw = run(["--flat-playlist", "--playlist-end", str(a.n), "--print", "%(id)s\t%(view_count)s\t%(title)s", a.url])
    rows = []
    for line in raw.splitlines():
        p = line.split("\t", 2)
        if len(p) == 3:
            rows.append((p[0], int(p[1]) if p[1].isdigit() else 0, p[2].strip()))
    med, ranked = score(rows)
    conf = "low (<10 videos)" if len(rows) < 10 else ("medium" if len(rows) < 30 else "high")
    md = [f"# Outlier videos: {a.url}", f"- {len(rows)} videos sampled, median views {med:,.0f}, confidence {conf}", "",
          "| Rank | Title | Views | x Median | Verdict |", "|---:|---|---:|---:|---|"]
    for k, (i, v, t, lift) in enumerate(ranked[:30], 1):
        md.append(f"| {k} | [{t.replace('|', '/')}](https://youtu.be/{i}) | {v:,} | {lift:.1f} | {label(lift)} |")
    emit("\n".join(md), a.out)


def cmd_comments(a):
    with tempfile.TemporaryDirectory() as d:
        run(["--skip-download", "--write-comments", "--extractor-args",
             f"youtube:max_comments={a.max},all,100,0;comment_sort=top", "-o", f"{d}/c.%(ext)s", a.url])
        f = next(Path(d).glob("*.info.json"), None)
        if not f:
            sys.exit("no comments downloaded (the site may require login)")
        info = json.loads(f.read_text(encoding="utf-8"))
    cs = sorted(info.get("comments") or [], key=lambda c: -(c.get("like_count") or 0))
    md = [f"# {len(cs)} comments: {info.get('title')}", f"{a.url} - {info.get('view_count')} views", "",
          "Category column to fill in by hand or with an LLM: question / disagreement / complaint / praise / confusion / request / debate / meme.", ""]
    md += [f"- ({c.get('like_count') or 0}) {c.get('text', '').replace(chr(10), ' ')}" for c in cs]
    emit("\n".join(md), a.out)


def cmd_transcript(a):
    with tempfile.TemporaryDirectory() as d:
        run(["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", f"{a.lang}.*,{a.lang}",
             "--sub-format", "vtt", "-o", f"{d}/t.%(ext)s", a.url])
        f = next(Path(d).glob("*.vtt"), None)
        if not f:
            sys.exit("no subtitles available; transcribe the audio locally (e.g. faster-whisper) instead")
        text = vtt_to_text(f.read_text(encoding="utf-8"))
    emit(text, a.out)


def vtt_to_text(vtt):
    """Drop the overlapping lines of auto-captions; one [mm:ss] line per caption."""
    out, last, stamp = [], "", "00:00"
    for line in vtt.splitlines():
        m = re.match(r"(\d\d):(\d\d):(\d\d)\.\d+ -->", line)
        if m:
            h, mi, s = map(int, m.groups())
            stamp = f"{h * 60 + mi:02d}:{s:02d}"
            continue
        t = re.sub(r"<[^>]+>", "", line).strip()
        if not t or t == last or t.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        out.append(f"[{stamp}] {t}")
        last = t
    return "\n".join(out)


def emit(text, out):
    if out:
        Path(out).write_text(text, encoding="utf-8")
        print("saved:", out)
    else:
        print(text)


def demo():
    med, r = score([("a", 100, "x"), ("b", 200, "y"), ("c", 1000, "z")])
    assert med == 200 and r[0][0] == "c" and label(r[0][3]) == "breakout (5x+)"
    assert score([("a", 0, "x")]) == (0, [])
    assert vtt_to_text("WEBVTT\n\n00:01:02.000 --> x\nhi <c>there</c>\nhi there\n") == "[01:02] hi there"
    print("demo ok")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["demo"]:
        demo()
        return
    p = argparse.ArgumentParser(description="yt-dlp based channel outliers, comments and transcripts")
    sub = p.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("outliers"); o.add_argument("url"); o.add_argument("--n", type=int, default=120); o.add_argument("--out")
    c = sub.add_parser("comments"); c.add_argument("url"); c.add_argument("--max", type=int, default=300); c.add_argument("--out")
    t = sub.add_parser("transcript"); t.add_argument("url"); t.add_argument("--lang", default="en"); t.add_argument("--out")
    sub.add_parser("demo")
    a = p.parse_args(argv)
    {"outliers": cmd_outliers, "comments": cmd_comments, "transcript": cmd_transcript}[a.cmd](a)


if __name__ == "__main__":
    main()
