"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

KO = "--ko" in sys.argv   # python analysis/before_after.py --ko -> before-after.ko.png only (Korean captions; the tool output stays as it prints)
T = lambda en, ko: ko if KO else en
KO_FONT = "C:/Windows/Fonts/NotoSansKR-VF.ttf"   # any Korean TTF; override with env KO_FONT


def _ko(size, path=None, bold=False):
    f = ImageFont.truetype(path or os.environ.get("KO_FONT", KO_FONT), size)
    try:  # 가변 글꼴은 기본이 Thin이라 굵기를 지정한다
        f.set_variation_by_name("Bold" if bold else "Medium" if size >= 24 else "Regular")
    except (OSError, AttributeError):
        pass  # 가변 글꼴이 아님
    return f
BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    if KO and not mono and not extra:
        extra = [os.environ.get("KO_FONT", KO_FONT)]
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            return _ko(size, n) if KO and not mono else ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, ("이전", "이후") if KO else ("Before", "After"), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import argparse, contextlib, io, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import yt_channel_insights as yci

# synthetic channel: 40 made-up videos, one breakout (fixed seed)
rnd = random.Random(11)
topics = ["sourdough", "espresso", "cast iron", "knife sharpening", "fermenting", "pizza dough", "tea", "meal prep"]
frames = ["Why your {} fails", "{} in 10 minutes", "I tried {} for 30 days", "The truth about {}", "{}: beginner mistakes"]
ids = [f"vid{n:03d}xyz" for n in range(40)]
views = [int(rnd.lognormvariate(11.7, 0.45)) for _ in ids]
views[17] = 912_000
titles = [rnd.choice(frames).format(rnd.choice(topics)).capitalize() for _ in ids]
tsv = "\n".join(f"{i}\t{v}\t{t}" for i, v, t in zip(ids, views, titles))

# the real command code runs on that raw listing; only the yt-dlp call is replaced
yci.run = lambda args: tsv
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    yci.cmd_outliers(argparse.Namespace(url="https://example.invalid/@kitchen-lab/videos", n=120, out=None))
md = buf.getvalue().splitlines()

before = [("$ yt-dlp --flat-playlist --print '%(id)s\\t%(view_count)s\\t%(title)s' <channel>", DIM)] + \
         [(l.replace("\t", "  "), FG) for l in tsv.splitlines()[:26]] + [(T("... 14 more lines. Which one is the outlier?", "... 14줄 더 있어요. 어느 것이 이상치일까요?"), AMBER)]
after = [("$ python yt_channel_insights.py outliers <channel>", DIM)]
for l in md[:2]:
    after.append((l, FG))
after.append(("", FG))
for l in md[5:13]:
    cells = [c.strip() for c in l.strip("|").split("|")]
    rank, title, views_, lift, verdict = cells
    title = title[1:title.index("](")]
    after.append((f"{rank:>2}  {title[:38]:38}{views_:>9} {lift:>5}x  {verdict}", GREEN if verdict else FG))
after += [("", FG), (T("Ranked against the channel's own median. The 912,000-view video", "채널 자신의 중앙값과 견줘 순위를 매겼어요. 조회수 912,000인 영상이"), AMBER), (T("is the only breakout.", "유일한 대박이에요."), AMBER)]
h = 34 + 28 * 21
compose(term([(t[:96], c) for t, c in before], 13, "raw listing", min_h=h), term(after, 13, "yt_channel_insights.py", min_h=h),
        T("Synthetic channel (40 made-up videos): the raw yt-dlp listing, unsorted, no baseline. No network, no real channel.",
          "가짜 채널(지어낸 영상 40편)의 yt-dlp 목록 원본이에요. 정렬도 기준선도 없어요. 네트워크도 실제 채널도 쓰지 않았어요."),
        T("Real output of yt_channel_insights.py outliers on that same listing: median-relative ranking and a verdict. Only the yt-dlp call is replaced by the listing.",
          "같은 목록에 yt_channel_insights.py outliers를 돌린 실제 출력이에요. 중앙값 기준 순위와 판정이 나와요. yt-dlp 호출만 목록으로 바꿨어요."),
        str(ROOT / "assets" / ("before-after.ko.png" if KO else "before-after.png")))
