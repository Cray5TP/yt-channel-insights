<p align="center"><img src="assets/hero.png" alt="Which videos beat their own channel median? 7.2x for the best video on a science channel, found in 2 seconds, no API key." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-5_passing-00a888?style=flat-square" alt="5 tests passing">
  <img src="https://img.shields.io/badge/API_key-none-e76624?style=flat-square" alt="no API key">
</p>

<h1 align="center">🎯 One video got 7.2x its channel's median views.<br>Found in 2 seconds, with no API key.</h1>

<h3 align="center">A single-file CLI on top of yt-dlp that ranks a channel's latest videos against its own median, pulls top comments and fetches transcripts.<br>Measured on two public channels, 59 videos, 4 commands, 17 s in total.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 2.1 s</h2><b>to rank 30 videos of one channel</b><br><sub>one <code>--flat-playlist</code> request, no per-video calls</sub></td>
<td align="center" width="33%"><h2>🎯 1 of 59</h2><b>videos was a 5x+ breakout</b><br><sub>plus 3 strong (2-5x) and 3 mild (1.5-2x)</sub></td>
<td align="center" width="33%"><h2>💬 100 comments</h2><b>in 6.5 s per video</b><br><sub>top comments by likes, anonymous</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Each video as a multiple of its channel's median, two channels" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="Bars grow for the latest 30 videos; one stands out at 7.2x the median" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: a raw yt-dlp listing for a synthetic 40-video channel. Right: the real `outliers` command output on that listing (only the yt-dlp call is replaced by the listing, no network). Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Before making content in a niche, three questions matter: which videos on this channel beat its own baseline, what do viewers say about them, and what exactly is said in them. Paid research APIs answer this for money; yt-dlp can answer it for free on public pages. This tool wraps the three steps and writes Markdown you can read or hand to an LLM.

| Command | Question it answers | Output |
|---|---|---|
| `outliers` | Which recent videos beat this channel's median? | ranked table with a multiple and a verdict |
| `comments` | What do viewers say under one video? | top comments by likes |
| `transcript` | What is said in it? | `[mm:ss]` lines, auto-caption repeats removed |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="outliers and comments run for real, with timing" width="88%"></p>

```
pip install .                 # installs yt-dlp too
# or: pip install yt-dlp  and run python yt_channel_insights.py
```

Python 3.9+. yt-dlp is called as `python -m yt_dlp`, so no PATH setup is needed.

## 📊 Results

Real run on 2026-12-13 (Windows 11, yt-dlp 2026.11.23, home connection). Two public channels with large audiences, latest 30 videos each, top comments of one video per channel. Reproduce: `python analysis/measure.py` (writes `analysis/results.json`).

| | science channel | programming-education channel |
|---|--:|--:|
| videos with a view count (of 30) | 29 | 30 |
| median views | 9.9M | 1.9M |
| breakout (5x+) | **1** | 0 |
| strong (2-5x) | 2 | 1 |
| mild (1.5-2x) | 2 | 1 |
| best video vs median | **7.2x** (71M views) | 3.5x (6.7M views) |
| `outliers` time | 2.1 s | 2.1 s |
| `comments --max 100` time | 6.6 s | 6.5 s |

- **A breakout is rare.** Out of 59 videos, one cleared 5x. The programming channel's best video reached 3.5x, so a fixed "viral" bar would have found nothing there. The median makes each channel its own baseline.
- **Comments cost more than the ranking.** 100 comments take about three times as long as listing 30 videos (6.5 s vs 2.1 s).
- **View counts come rounded.** Flat playlists return roughly two significant digits (71,000,000; 6,700,000), so multiples near a threshold can flip with the exact count.

<table><tr>
<td width="50%"><img src="assets/results.png" alt="Fig. 1"><br><sub><b>Fig. 1</b> All 59 videos as a multiple of their channel's median. One bar clears 5x.</sub></td>
<td width="50%"><img src="assets/terminal.gif" alt="Fig. 2"><br><sub><b>Fig. 2</b> The commands as run, with <code>time</code>: 2.1 s for 30 videos, 100 comments saved to a 104-line file.</sub></td>
</tr></table>

## 🛠️ Usage

```
# Videos that beat the channel median (top 30, with a multiple and a verdict)
python yt_channel_insights.py outliers https://www.youtube.com/@SomeChannel/videos --n 120 --out outliers.md
python yt_channel_insights.py outliers https://www.youtube.com/@SomeChannel/shorts

# Top comments by likes
python yt_channel_insights.py comments https://www.youtube.com/watch?v=VIDEO_ID --max 300 --out comments.md

# Timestamped transcript (manual subs first, auto-captions otherwise)
python yt_channel_insights.py transcript https://www.youtube.com/watch?v=VIDEO_ID --lang en --out t.txt

python yt_channel_insights.py demo      # offline self-test
```

Without `--out`, the result is printed to stdout.

## ⚙️ How it works

- `outliers`: `yt-dlp --flat-playlist` lists the latest N videos with view counts (no per-video requests). Each video's views are divided by the median; 5x+ is "breakout", 2-5x "strong", 1.5-2x "mild". Confidence depends on the sample size (under 10 videos is low).
- `comments`: yt-dlp's comment extractor, sorted by like count. The output leaves a category line (question, complaint, praise, ...) for you or an LLM to fill in.
- `transcript`: downloads subtitles only, then removes the repeated overlapping lines of auto-captions and prefixes each line with `[mm:ss]`.

## ⚠️ Limits

- View counts in flat playlists can be missing or rounded; videos without a count are skipped.
- The median of recent uploads is a rough baseline; it ignores channel growth, upload age and Shorts vs long-form mixes.
- Comments and subtitles depend on what YouTube serves anonymously. Instagram and some TikTok pages need login and often fail.
- If there are no subtitles, the tool stops; transcribe the audio yourself (for example with faster-whisper).
- Scraping may break when sites change; update yt-dlp first. Respect each platform's terms of service and rate limits.
- Tests mock yt-dlp; they do not hit the network.
- The measurements above are one run on one day: 2 channels, 30 videos each, 2 videos' comments. They show what the tool outputs, not how typical channels behave.
- A video without a view count in the flat list (1 of 59 here) is skipped, not counted as zero.

## 🧪 Tests

```
python -m unittest
```

## ⭐ If this helped

A star helps others find it. Issues and pull requests are welcome, especially for channels where the median baseline misleads.

## 📄 License

MIT
