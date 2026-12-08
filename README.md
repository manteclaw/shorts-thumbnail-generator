# shorts-thumbnail-generator

Render a **1080×1920 vertical thumbnail** for a Short, Reel, or TikTok
from just a title: pure black background, white bold centred text that
auto-shrinks to fit at most 4 lines, and a small footer. No browser, no
design tool, no API — one Pillow call, about a second per image.

This is a fixed-layout renderer, not a design tool. The point is the
same clean thumbnail every time, with zero effort, so a daily
vertical-video cadence never stalls on artwork.

## Install

```bash
pip install Pillow
```

DejaVu Sans is the reference font. On Debian/Ubuntu it ships in
`fonts-dejavu-core`; the renderer also falls back to Pillow's built-in
default font if no TrueType font is found (much smaller — install
DejaVu for the intended look).

## Usage

```bash
# Basic: title + your footer text
python3 thumbnail.py --title "Five Tools I Use Every Day" \
    --output thumb.png --footer "My Channel"

# No footer
python3 thumbnail.py --title "Five Tools I Use Every Day" \
    --output thumb.png --footer ""

# Custom fonts
python3 thumbnail.py --title "..." --output thumb.png \
    --font-bold /path/to/MyFont-Bold.ttf \
    --font-regular /path/to/MyFont-Regular.ttf
```

Font paths can also come from the environment:
`THUMB_FONT_BOLD` and `THUMB_FONT_REGULAR`.

As a library:

```python
from thumbnail import make_thumbnail
make_thumbnail("My Title", "My Channel", "thumb.png")
```

## The layout

- Canvas 1080×1920, solid black.
- Title wrapped to ≤900px wide, starting at 110pt and shrinking in
  6pt steps (floor 48pt) until it fits: ≤4 lines, block ≤820px tall,
  no line wider than the wrap width.
- Title block centred at 57.5% of frame height.
- Footer in regular weight at 44pt, centred at 92% of frame height.

## Tests

```bash
python3 -m unittest -v
```

## Limits

- One fixed style. If you want per-video art direction, use a design
  tool — this exists for the opposite workflow.
- Shrinking stops at the 48pt floor: a single extremely long word can
  still overflow the wrap width there, and an absurdly long title can
  spill past 4 lines. Titles are expected to be titles.
- Output is PNG only.

## License

MIT — see `LICENSE`.
