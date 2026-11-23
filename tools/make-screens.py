"""Builds the website's phone screenshots from the Play Store raw captures.

The emulator draws the clock 51px from the left screen edge, which the rounded phone
frame on the site clips. This moves it inward so it sits clear of the corner radius
(the wifi and battery icons already end 76px from the right edge and stay put), then
writes 720px WebP files to img/. The numbers below fit captures from the Pixel 6 AVD
(1080x2400, 420dpi) with SystemUI demo mode on, where the status bar content is y 46-80.

The raw 1080x2400 captures live in the app repo, under docs/launch/play-store/src/raw.
Run from this repo's root, passing that folder:

    python tools/make-screens.py ../Finorvia/docs/launch/play-store/src/raw
"""
import sys
from pathlib import Path
from PIL import Image

if len(sys.argv) != 2:
    sys.exit(__doc__)
RAW = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / "img"
NAMES = ["home", "home_dark", "subs", "add", "analytics2", "goals", "widgets"]

BAR_H = 96          # rows the status bar content lives in (content is y 46-80)
CLEAR_H = 96        # rows repainted with the background before pasting back
LEFT = (0, 0, 140, BAR_H)       # clock (x 51-113)
INSET_X = 50        # clock moves right by this much, to start near x 100
DROP_Y = 0          # it is already low enough to clear the frame's corner


def repaint(im, box, sample_x):
    """Fill box row by row with the colour at sample_x, which keeps wallpaper gradients."""
    x0, y0, x1, y1 = box
    px = im.load()
    for y in range(y0, y1):
        c = px[sample_x, y]
        for x in range(x0, x1):
            px[x, y] = c


def fix(im):
    im = im.convert("RGB")
    clock = im.crop(LEFT)
    repaint(im, (0, 0, 200, CLEAR_H), 240)
    # Paste only the glyphs, not their background, so the repainted rows show through.
    for part, box, dx in ((clock, LEFT, INSET_X),):
        bg = part.getpixel((part.width - 1, BAR_H - 2))
        mask = Image.new("L", part.size, 0)
        mp, pp = mask.load(), part.load()
        for y in range(part.height):
            for x in range(part.width):
                d = sum(abs(a - b) for a, b in zip(pp[x, y], bg))
                mp[x, y] = min(255, d * 2)  # soft edge keeps the glyphs' anti-aliasing
        im.paste(part, (box[0] + dx, box[1] + DROP_Y), mask)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for n in NAMES:
        im = fix(Image.open(RAW / f"{n}.png"))
        im.resize((720, 1600), Image.LANCZOS).save(OUT / f"{n}.webp", "WEBP", quality=84)
        print("wrote", OUT / f"{n}.webp")


if __name__ == "__main__":
    main()
