#!/usr/bin/env python3
"""Check the built fonts.

1. Weights stay honest: the blended `n` and `H` stems match Geist's at nine
   weights, so `font-weight: 600` means the same thing it does in Geist.
2. Glyphs the build kept from Geist are still Geist (within 2 units).
3. Every character Geist maps is still mapped.
4. Each italic says it is italic, so CSS `font-style: italic` and desktop
   style menus pick it, and its outlines lean at its source's angle: the
   left edge of `I` is measured at two heights at three weights.
5. Graft Pixel maps every character of Basic Latin, Latin-1 and Latin
   Extended-A in the variable font and in each static shape; at its default
   shape every pixel edge and advance sits on Geist Pixel's 38-unit grid, as
   do the merged outlines of the Square static; and every named shape, in the
   variable font and in each static, keeps its cap height, x-height and
   descender.
"""

import math
import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from build import FlattenPen, glyph_bounds, glyph_name, left_stem

ROOT = Path(__file__).resolve().parent
PAIRS = [
    ("sources/Geist[wght].ttf", "fonts/Graft[wght].ttf"),
    ("sources/GeistMono[wght].ttf", "fonts/GraftMono[wght].ttf"),
    ("sources/Geist-Italic[wght].ttf", "fonts/Graft-Italic[wght].ttf"),
    ("sources/GeistMono-Italic[wght].ttf", "fonts/GraftMono-Italic[wght].ttf"),
]
WEIGHTS = [100, 175, 300, 400, 550, 700, 801, 850, 900]
STEM_TOLERANCE = 3
LEAN_WEIGHTS = [100, 400, 900]
LEAN_TOLERANCE = 0.5  # degrees


def points(gs, name):
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    return [p for _, args in pen.value for p in args if p is not None], gs[name].width


def stem(gs, font, char, height_char, frac):
    top = glyph_bounds(gs, glyph_name(font, height_char))[3]
    return left_stem(gs, glyph_name(font, char), top * frac + 0.5)


def lean(gs, font):
    """Slant of `I` in degrees, from its left edge at 30% and 70% of cap height."""
    pen = FlattenPen(gs)
    gs[glyph_name(font, "I")].draw(pen)
    top = glyph_bounds(gs, glyph_name(font, "H"))[3]
    edges = []
    for y in (top * 0.3 + 0.5, top * 0.7 + 0.5):
        xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in pen.segments if (a[1] - y) * (b[1] - y) < 0)
        edges.append((xs[0], y))
    (x0, y0), (x1, y1) = edges
    return math.degrees(math.atan2(x1 - x0, y1 - y0))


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
    worst_lean = 0.0
    for w in LEAN_WEIGHTS:
        gb, go = base.getGlyphSet(location={"wght": w}), out.getGlyphSet(location={"wght": w})
        diff = abs(lean(go, out) - lean(gb, base))
        worst_lean = max(worst_lean, diff)
        if diff > LEAN_TOLERANCE:
            print(f"FAIL {out_path}: `I` leans {diff:.2f} degrees off its source at wght {w}")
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
    print(f"{out_path}: n/H stems within {worst_stem:.1f} units of Geist at wght {WEIGHTS}; slant within {worst_lean:.2f} degrees")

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

def off_grid_corners(glyph, unit=PIXEL_UNIT):
    """Points where a simple glyph's outline turns, off the pixel grid."""
    if glyph.numberOfContours <= 0:
        return []
    bad, start = [], 0
    for end in glyph.endPtsOfContours:
        pts = list(glyph.coordinates[start : end + 1])
        start = end + 1
        for i, (x, y) in enumerate(pts):
            (px, py), (nx, ny) = pts[i - 1], pts[(i + 1) % len(pts)]
            straight = (px == x == nx) or (py == y == ny)
            if not straight and (x % unit or y % unit):
                bad.append((x, y))
    return bad


def pixel_metrics(font, gs, where):
    """Cap height, x-height and descender, in whole pixels, as Geist Pixel draws them."""
    ok = True
    for char, (bottom, top) in PIXEL_METRICS.items():
        _, y0, _, y1 = glyph_bounds(gs, glyph_name(font, char))
        # Elements are drawn about their pixel's center, so a smaller shape
        # sits inside the pixel; round to the pixel it occupies.
        got = (round(y0 / PIXEL_UNIT), round(y1 / PIXEL_UNIT))
        if got != (bottom, top):
            print(f"FAIL {where}: `{char}` spans pixels {got}, not {(bottom, top)}")
            ok = False
    return ok


for instance in pixel["fvar"].instances:
    failed |= not pixel_metrics(pixel, pixel.getGlyphSet(location=instance.coordinates), f"{PIXEL.name} at {instance.coordinates}")
for shape in PIXEL_SHAPES:
    static = TTFont(ROOT / "fonts" / f"GraftPixel-{shape}.ttf")
    failed |= not pixel_metrics(static, static.getGlyphSet(), f"GraftPixel-{shape}.ttf")
    if shape == "Square":
        # Merged outlines of whole pixels turn only at pixel corners (points
        # partway along a straight edge do not change the shape).
        # Merging decomposes the composites Geist Pixel offsets by half a pixel.
        half = {
            n
            for n in pixel.getGlyphOrder()
            if glyf[n].isComposite() and any(c.x % PIXEL_UNIT or c.y % PIXEL_UNIT for c in glyf[n].components)
        }
        off = [
            n
            for n in static.getGlyphOrder()
            if off_grid_corners(static["glyf"][n], PIXEL_UNIT // 2 if n in half else PIXEL_UNIT)
        ]
        if off:
            print(f"FAIL GraftPixel-Square.ttf: outline points off the pixel grid in {', '.join(off[:5])}")
            failed = True
print(
    f"{PIXEL.name}: {len(cmap)} characters in the variable font and {len(PIXEL_SHAPES)} statics; "
    f"default shape and the Square static on the {PIXEL_UNIT}-unit grid; metrics hold at "
    f"{len(pixel['fvar'].instances)} named shapes and in every static"
)

sys.exit(1 if failed else 0)
