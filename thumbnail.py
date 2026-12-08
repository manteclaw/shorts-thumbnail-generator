#!/usr/bin/env python3
"""Render a 1080x1920 vertical thumbnail from just a title.

Fixed-layout renderer for Shorts / Reels / TikTok thumbnails:

  * Pure BLACK background (#000000) — no graphics, no branding, no
    colour accents.
  * White bold sans text, centred horizontally, wrapped to at most
    900px wide.
  * Title starts large (~110pt) and auto-shrinks to fit: at most 4
    lines and a block no taller than ~820px.
  * Title block centred around 57.5% of frame height.
  * Small footer text (configurable, blank for none) in white at
    ~92% height, ~44pt. Nothing else on the frame.

It is deliberately NOT a design tool: the same clean thumbnail every
time, in about a second, with no browser, no design app, and no API.

Usage:
    python3 thumbnail.py --title "The video's title" --output thumb.png
    python3 thumbnail.py --title "..." --output out.png --footer "My Channel"
    python3 thumbnail.py --title "..." --output out.png --footer ""

Fonts: DejaVu Sans / DejaVu Sans Bold are used when found. Override
with --font-bold / --font-regular or the THUMB_FONT_BOLD /
THUMB_FONT_REGULAR environment variables. If no TrueType font is
available, Pillow's built-in default font is used (much smaller —
install DejaVu for the intended look).

Deps: python3 + Pillow.
"""
import argparse
import os
import sys
from pathlib import Path

W, H = 1080, 1920
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
MAX_WIDTH = 900            # wrap width for the title text
TEXT_CENTER_Y = 0.575      # title block centre, fraction of height
LINE_SPACING = 1.18        # line pitch relative to font size
STROKE = 4                 # px, black (invisible on black)
TITLE_START_SIZE = 110
TITLE_MIN_SIZE = 48
TITLE_MAX_LINES = 4
TITLE_MAX_BLOCK_H = 820
FOOTER_SIZE = 44
FOOTER_CENTER_Y = 0.92

DEFAULT_FOOTER = "Your Channel"

# Common DejaVu install locations, tried in order after any explicit
# path from the CLI flags / environment variables.
_FONT_CANDIDATES = {
    True: [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/local/share/fonts/DejaVuSans-Bold.ttf",
    ],
    False: [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/local/share/fonts/DejaVuSans.ttf",
    ],
}


def resolve_font_path(bold: bool, explicit: str | None = None) -> str | None:
    """Return the first usable font file path, or None to fall back
    to Pillow's built-in default font."""
    env_name = "THUMB_FONT_BOLD" if bold else "THUMB_FONT_REGULAR"
    candidates = [explicit, os.environ.get(env_name)] + _FONT_CANDIDATES[bold]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    return None


def load_font(size: int, bold: bool = True, font_path: str | None = None):
    from PIL import ImageFont
    path = font_path or resolve_font_path(bold)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap_text(draw, text: str, fnt, max_width: int) -> list:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_title(draw, title: str, font_path: str | None = None):
    """Start at TITLE_START_SIZE and shrink until the wrapped title
    fits: <= TITLE_MAX_LINES lines, block height within budget, and
    no single line wider than MAX_WIDTH (a lone long word can exceed
    it at large sizes). Returns (font, size, lines)."""
    size = TITLE_START_SIZE
    lines = []
    while size >= TITLE_MIN_SIZE:
        fnt = load_font(size, bold=True, font_path=font_path)
        lines = wrap_text(draw, title, fnt, MAX_WIDTH)
        line_h = int(size * LINE_SPACING)
        widest = max(
            draw.textbbox((0, 0), ln, font=fnt, stroke_width=STROKE)[2]
            for ln in lines
        )
        if (len(lines) <= TITLE_MAX_LINES
                and line_h * len(lines) <= TITLE_MAX_BLOCK_H
                and widest <= MAX_WIDTH):
            break
        size -= 6
    size = max(size, TITLE_MIN_SIZE)
    fnt = load_font(size, bold=True, font_path=font_path)
    lines = wrap_text(draw, title, fnt, MAX_WIDTH)
    return fnt, size, lines


def make_thumbnail(title: str, footer: str, out_path,
                   font_bold: str | None = None,
                   font_regular: str | None = None) -> Path:
    """Render the thumbnail and save it to out_path. Returns the path."""
    from PIL import Image, ImageDraw

    out_path = Path(out_path)
    img = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(img)

    fnt, size, lines = fit_title(draw, title, font_path=font_bold)
    line_h = int(size * LINE_SPACING)
    block_h = line_h * len(lines)
    y = int(H * TEXT_CENTER_Y - block_h / 2)
    for line in lines:
        w = draw.textbbox((0, 0), line, font=fnt,
                          stroke_width=STROKE)[2]
        draw.text(((W - w) // 2, y), line, font=fnt, fill=WHITE,
                  stroke_width=STROKE, stroke_fill=BLACK)
        y += line_h

    if footer:
        ffnt = load_font(FOOTER_SIZE, bold=False, font_path=font_regular)
        fw = draw.textbbox((0, 0), footer, font=ffnt)[2]
        fh = draw.textbbox((0, 0), footer, font=ffnt)[3]
        fy = int(H * FOOTER_CENTER_Y - fh / 2)
        draw.text(((W - fw) // 2, fy), footer, font=ffnt, fill=WHITE)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Render a 1080x1920 vertical thumbnail "
                    "(black background, white bold centred title)")
    ap.add_argument("--title", required=True,
                    help="the video's title (must not be empty)")
    ap.add_argument("--output", required=True, help="output .png path")
    ap.add_argument("--footer", default=DEFAULT_FOOTER,
                    help=f"footer text (default: {DEFAULT_FOOTER!r}; "
                         "pass '' for none)")
    ap.add_argument("--font-bold", default=None,
                    help="path to a bold TrueType font "
                         "(default: THUMB_FONT_BOLD env or DejaVu Sans Bold)")
    ap.add_argument("--font-regular", default=None,
                    help="path to a regular TrueType font "
                         "(default: THUMB_FONT_REGULAR env or DejaVu Sans)")
    args = ap.parse_args()

    title = args.title.strip()
    if not title:
        print("ERROR: --title must not be empty", file=sys.stderr)
        return 2

    out_path = make_thumbnail(title, args.footer.strip(), args.output,
                              font_bold=args.font_bold,
                              font_regular=args.font_regular)
    print(f"OK: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
