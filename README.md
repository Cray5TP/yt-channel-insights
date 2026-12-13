# yt-channel-insights

**A single-file CLI that uses yt-dlp to find a channel's breakout videos (views vs the channel median), pull top comments, and fetch transcripts, with no API key.**

## Why

Before making content in a niche, three questions matter: which videos on this channel beat its own baseline, what do viewers say about them, and what exactly is said in them. Paid research APIs answer this for money; yt-dlp can answer it for free on public pages. This tool wraps the three steps and writes Markdown you can read or hand to an LLM.

## Install

```
pip install .                 # installs yt-dlp too
# or: pip install yt-dlp  and run python yt_channel_insights.py
```

Python 3.9+. yt-dlp is called as `python -m yt_dlp`, so no PATH setup is needed.

## Usage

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

## How it works

- `outliers`: `yt-dlp --flat-playlist` lists the latest N videos with view counts (no per-video requests). Each video's views are divided by the median; 5x+ is "breakout", 2-5x "strong", 1.5-2x "mild". Confidence depends on the sample size (under 10 videos is low).
- `comments`: yt-dlp's comment extractor, sorted by like count. The output leaves a category line (question, complaint, praise, ...) for you or an LLM to fill in.
- `transcript`: downloads subtitles only, then removes the repeated overlapping lines of auto-captions and prefixes each line with `[mm:ss]`.

## Limits

- View counts in flat playlists can be missing or rounded; videos without a count are skipped.
- The median of recent uploads is a rough baseline; it ignores channel growth, upload age and Shorts vs long-form mixes.
- Comments and subtitles depend on what YouTube serves anonymously. Instagram and some TikTok pages need login and often fail.
- If there are no subtitles, the tool stops; transcribe the audio yourself (for example with faster-whisper).
- Scraping may break when sites change; update yt-dlp first. Respect each platform's terms of service and rate limits.
- Tests mock yt-dlp; they do not hit the network.

## Tests

```
python -m unittest
```

## License

MIT
