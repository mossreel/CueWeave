from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cueweave import compare, norm, parse_srt, render, run, srt
from transcribe import segments_to_rows
from types import SimpleNamespace as Item


def cues(*lines):
    return [dict(start=i*1000, end=i*1000+990, text=t) for i, t in enumerate(lines)]


class ReviewTests(unittest.TestCase):
    def test_time_roundtrip(self):
        rows = [dict(start=3600123, end=3601500, text="Test")]
        self.assertEqual(parse_srt("\ufeff"+srt(rows).replace("\n", "\r\n")), rows)

    def test_bad_time(self):
        with self.assertRaises(ValueError):
            parse_srt("1\n00:00:02,000 --> 00:00:01,000\nOh")

    def test_punctuation_and_case(self):
        self.assertFalse(compare(cues("NOTE"), "Note!")[0]["issue"])

    def test_omission(self):
        r = compare(cues("一二", "五六"), "一二，三四，五六")
        self.assertEqual(r[1]["gap"], "三四，")
        self.assertFalse(r[0]["issue"])

    def test_repeated(self):
        self.assertTrue(compare(cues("说说说"), "说说")[0]["issue"])

    def test_wrong_number(self):
        self.assertEqual(compare(cues("six"), "seven.")[0]["ref"], "seven.")

    def test_no_script(self):
        with self.assertRaises(ValueError):
            compare(cues("hi"), " ！")

    def test_fragments(self):
        rows = compare(cues("Open", "source"), "Open source!")
        self.assertEqual([norm(r["ref"]) for r in rows], ["open", "source"])

    def test_html_injection(self):
        with TemporaryDirectory() as d:
            page = render(cues("</script>hello"), "hello", Path(d))
            self.assertNotIn("</script>hello", page.read_text(encoding="utf8"))

    def test_demo(self):
        demo = Path(__file__).resolve().parents[1] / "demo"
        with TemporaryDirectory() as d:
            for lang, ext in (("zh", ""), ("en", ".en")):
                a, b = demo/f"sample{ext}.srt", demo/f"draft{ext}.txt"
                page = run(a, b, Path(d), lang=lang)
                text = page.read_text(encoding="utf8")
                self.assertIn("Export SRT" if lang == "en" else "导出字幕", text)
                self.assertEqual(text.count('"issue": true'), 3)

    def test_pause_split(self):
        words = [Item(start=0, end=.4, word="One"), Item(start=1, end=2, word=" two")]
        rows = segments_to_rows([Item(words=words)])
        self.assertEqual([r["start"] for r in rows], [0, 1000])
