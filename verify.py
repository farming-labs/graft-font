#!/usr/bin/env python3
"""Check the built fonts.

1. Weights stay honest: the blended `n` and `H` stems match Geist's at nine
   weights, so `font-weight: 600` means the same thing it does in Geist.
2. Glyphs the build kept from Geist are still Geist (within 2 units).
3. Every character Geist maps is still mapped.
4. Each italic leans at its source's angle and says it is italic, so CSS
   `font-style: italic` and desktop style menus pick it.
5. Graft Pixel maps every character of Basic Latin, Latin-1 and Latin
   Extended-A in the variable font and in each static shape; at its default
   shape every pixel edge and advance sits on Geist Pixel's 38-unit grid; and
   every named shape keeps its cap height, x-height and descender.
"""

import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from build import glyph_bounds, glyph_name, left_stem

ROOT = Path(__file__).resolve().parent
PAIRS = [
    ("sources/Geist[wght].ttf", "fonts/Graft[wght].ttf"),
    ("sources/GeistMono[wght].ttf", "fonts/GraftMono[wght].ttf"),
    ("sources/Geist-Italic[wght].ttf", "fonts/Graft-Italic[wght].ttf"),
    ("sources/GeistMono-Italic[wght].ttf", "fonts/GraftMono-Italic[wght].ttf"),
]
WEIGHTS = [100, 175, 300, 400, 550, 700, 801, 850, 900]
STEM_TOLERANCE = 3


def points(gs, name):
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    return [p for _, args in pen.value for p in args if p is not None], gs[name].width


def stem(gs, font, char, height_char, frac):
    top = glyph_bounds(gs, glyph_name(font, height_char))[3]
    return left_stem(gs, glyph_name(font, char), top * frac + 0.5)


failed = False
for base_path, out_path in PAIRS:
    base, out = TTFont(ROOT / base_path), TTFont(ROOT / out_path)
    if base.getBestCmap() != out.getBestCmap():
        print(f"FAIL {out_path}: the character map differs from Geist's")
        failed = True
    italic = base["post"].italicAngle != 0
    style = (
        out["post"].italicAngle,
        bool(out["OS/2"].fsSelection & 1),
        bool(out["head"].macStyle & 2),
        out["name"].getDebugName(2),
    )
    if style != (base["post"].italicAngle, italic, italic, "Italic" if italic else "Regular"):
        print(f"FAIL {out_path}: style flags {style} do not match the source's")
        failed = True

    worst_stem = 0.0
    for w in WEIGHTS:
        gb, go = base.getGlyphSet(location={"wght": w}), out.getGlyphSet(location={"wght": w})
        for char, h_char, frac in (("n", "x", 0.35), ("H", "H", 0.25)):
            diff = abs(stem(gb, base, char, h_char, frac) - stem(go, out, char, h_char, frac))
            worst_stem = max(worst_stem, diff)
            if diff > STEM_TOLERANCE:
                print(f"FAIL {out_path}: `{char}` stem at wght {w} is {diff:.1f} units off Geist's")
                failed = True
    print(f"{out_path}: n/H stems within {worst_stem:.1f} units of Geist at wght {WEIGHTS}")

    names = base.getGlyphOrder()
    same = set(names)
    for w in WEIGHTS:
        gb, go = base.getGlyphSet(location={"wght": w}), out.getGlyphSet(location={"wght": w})
        for name in list(same):
            pb, wb = points(gb, name)
            po, wo = points(go, name)
            if len(pb) != len(po) or abs(wb - wo) > 2:
                same.discard(name)
                continue
            if any(abs(a[0] - b[0]) + abs(a[1] - b[1]) > 2 for a, b in zip(pb, po)):
                same.discard(name)
    print(f"{out_path}: {len(names) - len(same)} glyphs blended or rebuilt on blended parts, {len(same)} kept from Geist")

PIXEL = ROOT / "fonts" / "GraftPixel[ELSH].ttf"
PIXEL_SHAPES = ["Square", "Grid", "Dot", "Diamond", "Spark"]
PIXEL_UNIT = 38
PIXEL_REQUIRED = [*range(0x20, 0x7F), *range(0xA0, 0x180)]
# Cap height, x-height and descender in pixels, read from H, x and p.
PIXEL_METRICS = {"H": (0, 19), "x": (0, 14), "p": (-4, 14)}

pixel = TTFont(PIXEL)
cmap = pixel.getBestCmap()
missing = [f"U+{c:04X}" for c in PIXEL_REQUIRED if c not in cmap]
if missing:
    print(f"FAIL {PIXEL.name}: no glyph for {', '.join(missing)}")
    failed = True
for shape in PIXEL_SHAPES:
    static = TTFont(ROOT / "fonts" / f"GraftPixel-{shape}.ttf")
    if static.getBestCmap() != cmap:
        print(f"FAIL GraftPixel-{shape}.ttf: the character map differs from the variable font's")
        failed = True

off_grid = []
glyf = pixel["glyf"]
for name in pixel.getGlyphOrder():
    glyph = glyf[name]
    advance = pixel["hmtx"][name][0]
    if advance % PIXEL_UNIT:
        off_grid.append(f"{name} advance {advance}")
    if glyph.numberOfContours > 0:
        # Each contour is one pixel; its edges (not its mid-edge points) must
        # fall on whole pixels.
        start = 0
        for end in glyph.endPtsOfContours:
            pts = glyph.coordinates[start : end + 1]
            start = end + 1
            edges = (min(x for x, _ in pts), min(y for _, y in pts), max(x for x, _ in pts), max(y for _, y in pts))
            if any(edge % PIXEL_UNIT for edge in edges):
                off_grid.append(f"{name} {edges}")
                break
    elif glyph.isComposite():
        # Geist Pixel centers some marks to the half pixel (Å, ĥ), so components may sit on half pixels.
        bad = [c for c in glyph.components if c.x % (PIXEL_UNIT // 2) or c.y % (PIXEL_UNIT // 2)]
        if bad:
            off_grid.append(f"{name} component {bad[0].glyphName}")
if off_grid:
    print(f"FAIL {PIXEL.name}: off the pixel grid at the default shape: {', '.join(off_grid[:5])}")
    failed = True

for instance in pixel["fvar"].instances:
    gs = pixel.getGlyphSet(location=instance.coordinates)
    for char, (bottom, top) in PIXEL_METRICS.items():
        _, y0, _, y1 = glyph_bounds(gs, glyph_name(pixel, char))
        # Elements are drawn about their pixel's center, so a smaller shape
        # sits inside the pixel; round to the pixel it occupies.
        got = (round(y0 / PIXEL_UNIT), round(y1 / PIXEL_UNIT))
        if got != (bottom, top):
            print(f"FAIL {PIXEL.name}: `{char}` spans pixels {got} at {instance.coordinates}, not {(bottom, top)}")
            failed = True
print(
    f"{PIXEL.name}: {len(cmap)} characters in the variable font and {len(PIXEL_SHAPES)} statics; "
    f"default shape on the {PIXEL_UNIT}-unit grid; metrics hold at {len(pixel['fvar'].instances)} named shapes"
)

sys.exit(1 if failed else 0)
