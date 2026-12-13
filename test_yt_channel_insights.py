"""Offline tests: yt-dlp is mocked."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yt_channel_insights as y


class TestPure(unittest.TestCase):
    def test_demo(self):
        y.demo()

    def test_label_thresholds(self):
        self.assertEqual([y.label(x) for x in (1, 1.5, 2, 5)],
                         ["", "mild (1.5-2x)", "strong (2-5x)", "breakout (5x+)"])

    def test_vtt_dedupes_overlap(self):
        vtt = "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nhello\n\n00:00:02.000 --> 00:00:03.000\nhello\nworld\n"
        self.assertEqual(y.vtt_to_text(vtt), "[00:01] hello\n[00:02] world")


class TestOutliers(unittest.TestCase):
    def test_outliers_report(self):
        raw = "\n".join(f"id{i}\t{v}\tTitle {i}" for i, v in enumerate([100] * 10 + [1000]))
        a = y.argparse.Namespace(url="https://youtube.com/@x", n=120, out=None)
        buf = io.StringIO()
        with patch("yt_channel_insights.run", return_value=raw), contextlib.redirect_stdout(buf):
            y.cmd_outliers(a)
        text = buf.getvalue()
        self.assertIn("11 videos sampled, median views 100", text)
        self.assertIn("| 1 | [Title 10](https://youtu.be/id10) | 1,000 | 10.0 | breakout (5x+) |", text)

    def test_emit_writes_file(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            p = Path(d) / "o.md"
            y.emit("hi", str(p))
            self.assertEqual(p.read_text(encoding="utf-8"), "hi")


if __name__ == "__main__":
    unittest.main()
