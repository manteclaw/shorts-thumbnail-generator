#!/usr/bin/env python3
"""Tests for thumbnail.py. Run: python3 -m unittest -v"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PIL import Image, ImageDraw

import thumbnail


class RenderTests(unittest.TestCase):
    def render(self, title, footer="Your Channel"):
        tmp = tempfile.mkdtemp()
        out = Path(tmp) / "thumb.png"
        thumbnail.make_thumbnail(title, footer, out)
        return out

    def test_short_title_renders_correct_size(self):
        out = self.render("A Short Title")
        self.assertTrue(out.is_file())
        self.assertGreater(out.stat().st_size, 1000)
        with Image.open(out) as img:
            self.assertEqual(img.size, (thumbnail.W, thumbnail.H))
            self.assertEqual(img.mode, "RGB")

    def test_background_is_black_and_text_is_white(self):
        out = self.render("Hello World")
        with Image.open(out) as img:
            self.assertEqual(img.getpixel((0, 0)), (0, 0, 0))
            colors = img.getcolors(maxcolors=1 << 22)
            self.assertIn((255, 255, 255), [c[1] for c in colors])

    def test_empty_footer_still_renders(self):
        out = self.render("No Footer Here", footer="")
        with Image.open(out) as img:
            self.assertEqual(img.size, (thumbnail.W, thumbnail.H))


class FitTitleTests(unittest.TestCase):
    def setUp(self):
        img = Image.new("RGB", (thumbnail.W, thumbnail.H))
        self.draw = ImageDraw.Draw(img)

    def test_short_title_uses_start_size(self):
        _, size, lines = thumbnail.fit_title(self.draw, "Tiny")
        self.assertEqual(size, thumbnail.TITLE_START_SIZE)
        self.assertEqual(lines, ["Tiny"])

    def test_long_title_shrinks_and_stays_within_four_lines(self):
        long_title = ("This Is A Much Longer Video Title Than Usual "
                      "With Plenty Of Extra Words Packed Into It")
        _, size, lines = thumbnail.fit_title(self.draw, long_title)
        self.assertLess(size, thumbnail.TITLE_START_SIZE)
        self.assertLessEqual(len(lines), thumbnail.TITLE_MAX_LINES)

    def test_no_line_exceeds_max_width(self):
        long_title = ("Wrapping Must Respect The Maximum Width Budget "
                      "Even When The Title Is Extremely Verbose And "
                      "Full Of Long Words Like Antidisestablishmentarianism")
        fnt, _, lines = thumbnail.fit_title(self.draw, long_title)
        for line in lines:
            w = self.draw.textbbox((0, 0), line, font=fnt,
                                   stroke_width=thumbnail.STROKE)[2]
            self.assertLessEqual(w, thumbnail.MAX_WIDTH)

    def test_wrap_text_basic(self):
        fnt = thumbnail.load_font(40)
        lines = thumbnail.wrap_text(self.draw, "one two three four five",
                                    fnt, 120)
        self.assertGreater(len(lines), 1)
        self.assertEqual(" ".join(lines), "one two three four five")


if __name__ == "__main__":
    unittest.main()
