#!/usr/bin/env python3
"""Make the TerminalDeck cover and thumbnail.

Two images, built from the repository's own screenshot:

    docs/cover.png      1200x630   the social card, the Gumroad cover
    docs/thumbnail.png  1200x1200  the square Gumroad thumbnail

The screenshot is the artwork; the type is set over a darkened copy of it in
the app's own palette - the dark purple and the blue out of the window
chrome, not the palette of some other product.

Run it with any Python that has Pillow:

    python3 scripts/make-cover.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    print("this needs Pillow: pip install pillow", file=sys.stderr)
    raise SystemExit(1)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"

# The app's own colours.
BG = (13, 17, 23)
FG = (239, 239, 239)
DIM = (150, 162, 184)
PURPLE = (124, 92, 255)
BLUE = (31, 111, 235)
GREEN = (52, 211, 153)

MONO = [
    "/System/Library/Fonts/SFNSMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/PTMono.ttc",
]
SANS = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def font(paths: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def tracked(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
            f: ImageFont.FreeTypeFont, fill: tuple[int, int, int],
            spacing: float) -> int:
    """Draw text with extra letter spacing. Returns the width."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + spacing
    return x - xy[0] - spacing


def cover_background(size: tuple[int, int], hero: Image.Image, square: bool) -> Image.Image:
    """The screenshot, cropped to fill, darkened on the left for the type."""
    w, h = size
    scale = max(w / hero.width, h / hero.height)
    art = hero.resize((max(1, int(hero.width * scale)), max(1, int(hero.height * scale))),
                      Image.LANCZOS)
    left = (art.width - w) // 2
    top = (art.height - h) // 2
    art = art.crop((left, top, left + w, top + h))

    # A gradient of darkness over the art, heaviest on the left.
    shade = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(shade)
    for x in range(w):
        t = x / max(1, w - 1)
        d.line([(x, 0), (x, h)], fill=int(244 * (1 - t) ** 1.4))
    shade = shade.filter(ImageFilter.GaussianBlur(24))
    dark = Image.new("RGB", (w, h), BG)
    canvas = Image.composite(dark, art, shade)

    # The app's own window chrome is busy enough that type set straight on it
    # reads as clutter, so the text sits on a panel of its own, with a soft
    # edge into the artwork.
    panel_w = int(w * (0.60 if not square else 0.82))
    feather = 70
    alpha = Image.new("L", (w, h), 0)
    ad = ImageDraw.Draw(alpha)
    for x in range(w):
        if x < panel_w - feather:
            a = 222
        elif x < panel_w:
            a = int(222 * (1 - (x - (panel_w - feather)) / feather))
        else:
            a = 0
        ad.line([(x, 0), (x, h)], fill=a)
    overlay = Image.new("RGBA", (w, h), BG + (0,))
    overlay.putalpha(alpha)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    return canvas


def build(width: int, height: int, hero: Image.Image, square: bool) -> Image.Image:
    canvas = cover_background((width, height), hero, square)
    d = ImageDraw.Draw(canvas)

    mark = font(MONO, 50 if not square else 60)
    headline = font(SANS, 29 if not square else 35)
    small = font(MONO, 17 if not square else 20)

    pad = 64 if not square else 78
    top = 74 if not square else 96

    # ── the mark ──
    tracked(d, (pad, top), "TERMINALDECK", mark, FG, 5.5)

    # ── a two-colour rule under it ──
    rule_y = top + (68 if not square else 82)
    d.rectangle([pad, rule_y, pad + 62, rule_y + 4], fill=BLUE)
    d.rectangle([pad + 70, rule_y, pad + 112, rule_y + 4], fill=PURPLE)

    # ── the headline ──
    y = rule_y + 36
    lines = ["Every CLI on your machine, in one dashboard,",
             "with a real terminal built in."]
    if square:
        lines = ["Every CLI on your machine,",
                 "in one dashboard, with a real",
                 "terminal built in."]
    for line in lines:
        d.text((pad, y), line, font=headline, fill=(206, 216, 232))
        y += 40 if not square else 48

    # ── the facts ──
    y += 20 if not square else 28
    facts = [("150+ tools", GREEN), ("real PTY", BLUE), ("MIT", DIM), ("macOS", DIM)]
    x = pad
    for text, colour in facts:
        d.text((x, y), text, font=small, fill=colour)
        x += d.textlength(text, font=small) + 22

    # ── the price, bottom right ──
    price = font(MONO, 26 if not square else 30)
    label = "£5"
    w_lab = d.textlength(label, font=price)
    bx1 = width - pad
    bx0 = int(bx1 - w_lab - 34)
    by1 = height - (52 if not square else 66)
    by0 = by1 - 44
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=9, fill=BLUE)
    d.text((bx0 + 17, by0 + 8), label, font=price, fill=(255, 255, 255))

    cap = "the built app"
    cf = font(MONO, 15 if not square else 18)
    cw = d.textlength(cap, font=cf)
    d.text((bx0 - cw - 14, by0 + 14), cap, font=cf, fill=DIM)

    return canvas


def main() -> int:
    # The freshly captured terminal shot is the better hero: it shows the
    # tool list and a live terminal together, which is what the app is.
    hero_path = ROOT / "docs" / "media" / "04-terminal.png"
    if not hero_path.exists():
        hero_path = ROOT / "docs" / "04-terminal-output.png"
    if not hero_path.exists():
        print("missing", hero_path)
        return 1
    hero = Image.open(hero_path).convert("RGB")

    OUT.mkdir(parents=True, exist_ok=True)

    cover = build(1200, 630, hero, square=False)
    cover.save(OUT / "cover.png", optimize=True)
    print("wrote", OUT / "cover.png", cover.size)

    thumb = build(1200, 1200, hero, square=True)
    thumb.save(OUT / "thumbnail.png", optimize=True)
    print("wrote", OUT / "thumbnail.png", thumb.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
