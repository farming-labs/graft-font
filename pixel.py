#!/usr/bin/env python3
"""Build Graft Pixel.

Graft Pixel is grafted from Geist Pixel, the way Graft is grafted from Geist:
Geist Pixel supplies the drawings, spacing, kerning and OpenType features, and
this script redraws every pixel and fills out the character set.

Each Geist Pixel glyph is a bitmap of 38-unit pixels (cap height and ascenders
19 pixels, x-height 14, descenders 4). Every pixel is redrawn as one element,
a contour with the same 12 points in every shape, so one variable axis,
Element Shape (`ELSH`, from the Google Fonts axis registry), interpolates
smoothly between five shapes:

    0 Square   25 Grid   50 Dot   75 Diamond   100 Spark

Characters of Basic Latin, Latin-1 and Latin Extended-A that Geist Pixel does
not draw are built from its own glyphs: accented letters from its marks, the
rest from its letters' bitmaps. Each named shape is also written as a static
font for apps that do not set axes.

Usage: python pixel.py
"""

from __future__ import annotations

import copy
import math
import sys
from pathlib import Path

from fontTools.agl import UV2AGL
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import (
    Glyph,
    GlyphComponent,
    GlyphCoordinates,
    flagOnCurve,
    flagOverlapSimple,
)
from fontTools.varLib import build as build_variable_font
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "sources" / "GeistPixel[ELSH].ttf"
# Geist Pixel draws every pixel as a full 38-unit square at this ELSH value.
SOURCE_SQUARE = 0
OUTPUT = ROOT / "fonts"
VERSION = "0.2.000"

FAMILY = "Graft Pixel"
PS_FAMILY = "GraftPixel"
PX = 38

# An element is drawn about its pixel's center as four on-curve points (top,
# right, bottom, left) with two off-curve points between each pair. In the
# top-right quarter the off-curve points are (a, b) and (b, a), mirrored into
# the other three. `h` is the distance from the center to an on-curve point.
# All three are fractions of a pixel.
TAN = math.tan(math.pi / 8)
SHAPES = {
    # Full pixels: neighbours meet edge to edge.
    "Square": {"value": 0, "h": 0.5, "a": 0.5, "b": 0.5},
    # Three-quarter tiles with a gap between them.
    "Grid": {"value": 25, "h": 0.375, "a": 0.375, "b": 0.375},
    # Round dots. Off-curve points at tan(22.5°) give a true eight-arc circle.
    "Dot": {"value": 50, "h": 0.46, "a": 0.46 * TAN, "b": 0.46},
    # Diamonds whose points meet their neighbours'.
    "Diamond": {"value": 75, "h": 0.55, "a": 0.18, "b": 0.37},
    # Four-pointed stars with curved, pinched sides.
    "Spark": {"value": 100, "h": 0.6, "a": 0.12, "b": 0.3},
}

# Every character in these must have a glyph; the build stops otherwise.
REQUIRED = [
    *range(0x0020, 0x007F),  # Basic Latin
    *range(0x00A0, 0x0100),  # Latin-1 Supplement
    *range(0x0100, 0x0180),  # Latin Extended-A
]


class BuildError(Exception):
    pass


# --- reading Geist Pixel -------------------------------------------------------


def pixel_cells(font, name) -> set[tuple[int, int]]:
    """The pixels of a simple glyph as (column, row), row 0 on the baseline.
    Every contour must be one whole pixel on the grid."""
    glyph = font["glyf"][name]
    cells = set()
    start = 0
    for end in glyph.endPtsOfContours:
        pts = glyph.coordinates[start : end + 1]
        start = end + 1
        x0, y0 = min(x for x, _ in pts), min(y for _, y in pts)
        x1, y1 = max(x for x, _ in pts), max(y for _, y in pts)
        if (x1 - x0, y1 - y0) != (PX, PX) or x0 % PX or y0 % PX:
            raise BuildError(f"`{name}` has a contour at {(x0, y0, x1, y1)} that is not one {PX}-unit pixel.")
        cells.add((x0 // PX, y0 // PX))
    return cells


def decomposed_cells(font, name) -> set[tuple[int, int]]:
    """The pixels of any glyph, composites included, as (column, row)."""
    gs = font.getGlyphSet()
    rec = DecomposingRecordingPen(gs)
    gs[name].draw(rec)
    cells, points = set(), []
    for op, args in rec.value:
        if op == "moveTo":
            points = [args[0]]
        elif op in ("lineTo", "qCurveTo", "curveTo"):
            points.extend(p for p in args if p is not None)
        elif op in ("closePath", "endPath"):
            cells.add((round(min(x for x, _ in points) / PX), round(min(y for _, y in points) / PX)))
    return cells


def ink_center(font, name) -> float:
    """Horizontal center of a glyph's ink, in units."""
    cols = [c for c, _ in decomposed_cells(font, name)]
    return (min(cols) + max(cols) + 1) * PX / 2


def glyph_name(char: str) -> str:
    return UV2AGL.get(ord(char), f"uni{ord(char):04X}")


# --- filling out the character set ----------------------------------------------


def add_glyph(font, name, code, glyph, advance):
    if name in font["glyf"].glyphs:
        raise BuildError(f"`{name}` is already in Geist Pixel.")
    font.setGlyphOrder(font.getGlyphOrder() + [name])
    font["glyf"].glyphOrder = font.getGlyphOrder()
    font["glyf"][name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = (advance, getattr(glyph, "xMin", 0))
    if code is not None:
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[code] = name
    class_def = font["GDEF"].table.GlyphClassDef
    if class_def:
        class_def.classDefs[name] = 1  # base glyph


def bitmap_glyph(cells) -> Glyph:
    """A glyph of full square pixels, the form Geist Pixel's glyphs are read in."""
    return element_glyph(cells, SHAPES["Square"])


def composite(parts) -> Glyph:
    glyph = Glyph()
    glyph.numberOfContours = -1
    glyph.components = []
    for name, dx, dy in parts:
        comp = GlyphComponent()
        comp.glyphName = name
        comp.x, comp.y = dx, dy
        comp.flags = 0x0004
        glyph.components.append(comp)
    return glyph


def accented(font, base, mark, cap):
    """Base plus mark, centered over the base's ink to the half pixel and
    raised five pixels for capitals, as Geist Pixel places its own (Ğ, Ě)."""
    dx = ink_center(font, base) - ink_center(font, mark)
    dx = round(dx / (PX / 2)) * (PX // 2)
    return composite([(base, 0, 0), (mark, dx, 5 * PX if cap else 0)])


def hooked(cells, hook_from):
    """Extend a letter's rightmost stem below the baseline and end it with the
    descender hook of `hook_from` (Geist Pixel's j)."""
    stem = max(c for c, r in cells if r == 0) - 1
    hook_stem = max(c for c, r in hook_from if r == 0) - 1
    return cells | {(c - hook_stem + stem, r) for c, r in hook_from if r < 0}


def fill_out(font):
    """Glyphs for the required characters Geist Pixel leaves out, built from its own."""
    by_char = {chr(code): glyph for code, glyph in font.getBestCmap().items()}
    hmtx = font["hmtx"]

    def adv(glyph):
        return hmtx[glyph][0]

    breve = by_char["̆"]
    for char, base, cap in (("Ĕ", "E", True), ("ĕ", "e", False), ("Ĭ", "I", True), ("Ŏ", "O", True), ("ŏ", "o", False)):
        add_glyph(font, glyph_name(char), ord(char), accented(font, by_char[base], breve, cap), adv(by_char[base]))
    add_glyph(font, glyph_name("ĭ"), ord("ĭ"), accented(font, "dotlessi", breve, False), adv("dotlessi"))

    # ĸ: k cut at the x-height.
    x_top = max(r for _, r in decomposed_cells(font, by_char["x"]))
    k = decomposed_cells(font, by_char["k"])
    add_glyph(font, "kgreenlandic", ord("ĸ"), bitmap_glyph({(c, r) for c, r in k if r <= x_top}), adv(by_char["k"]))

    # ſ: f without its crossbar.
    f = decomposed_cells(font, by_char["f"])
    stem = [c for c, r in f if r == 0]
    longs = {(c, r) for c, r in f if min(stem) <= c <= max(stem) or r > x_top}
    add_glyph(font, "longs", ord("ſ"), bitmap_glyph(longs), adv(by_char["f"]))

    # Ŧ and ŧ: a second bar across the stem.
    T = decomposed_cells(font, by_char["T"])
    left = min(c for c, r in T if r == 0)
    bar = {(c, r) for c in range(left - 3, left + 5) for r in (8, 9)}
    add_glyph(font, "Tbar", ord("Ŧ"), bitmap_glyph(T | bar), adv(by_char["T"]))
    t = decomposed_cells(font, by_char["t"])
    left = min(c for c, r in t if r == 4)
    bar = {(c, r) for c in range(left - 2, left + 4) for r in (6, 7)}
    add_glyph(font, "tbar", ord("ŧ"), bitmap_glyph(t | bar), adv(by_char["t"]))

    # Ŋ and ŋ: N and n with j's descender hook on the right stem.
    j = decomposed_cells(font, by_char["j"])
    add_glyph(font, "Eng", ord("Ŋ"), bitmap_glyph(hooked(decomposed_cells(font, by_char["N"]), j)), adv(by_char["N"]))
    add_glyph(font, "eng", ord("ŋ"), bitmap_glyph(hooked(decomposed_cells(font, by_char["n"]), j)), adv(by_char["n"]))

    # Ŀ and ŀ: the centered dot after the stem, at mid cap height and mid x-height.
    dot = by_char["·"]
    dot_cells = decomposed_cells(font, dot)
    dot_left = min(c for c, _ in dot_cells)
    dot_mid = (min(r for _, r in dot_cells) + max(r for _, r in dot_cells)) / 2
    L = decomposed_cells(font, by_char["L"])
    L_stem = max(c for c, r in L if r == max(r for _, r in L))
    raise_by = round(max(r for _, r in L) / 2 - dot_mid) * PX
    Ldot = composite([(by_char["L"], 0, 0), (dot, (L_stem + 3 - dot_left) * PX, raise_by)])
    add_glyph(font, "Ldot", ord("Ŀ"), Ldot, adv(by_char["L"]))
    l_right = max(c for c, _ in decomposed_cells(font, by_char["l"]))
    ldot = composite([(by_char["l"], 0, 0), (dot, (l_right + 1 - dot_left) * PX, 0)])
    add_glyph(font, "ldot", ord("ŀ"), ldot, (l_right + 1 - dot_left) * PX + adv(dot))

    # ŉ: the apostrophe, then n.
    quote = by_char["’"]
    napostrophe = composite([(quote, 0, 0), (by_char["n"], adv(quote) - PX, 0)])
    add_glyph(font, "napostrophe", ord("ŉ"), napostrophe, adv(quote) - PX + adv(by_char["n"]))

    # The soft hyphen is a hyphen wherever it shows.
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x00AD] = by_char["-"]


# --- drawing -------------------------------------------------------------------


def element(shape, cx, cy):
    """One pixel's contour: 12 points, clockwise, starting at the top."""
    h, a, b = shape["h"] * PX, shape["a"] * PX, shape["b"] * PX
    pts = [
        (0, h, 1), (a, b, 0), (b, a, 0),
        (h, 0, 1), (b, -a, 0), (a, -b, 0),
        (0, -h, 1), (-a, -b, 0), (-b, -a, 0),
        (-h, 0, 1), (-b, a, 0), (-a, b, 0),
    ]  # fmt: skip
    return [(round(cx + x), round(cy + y), on) for x, y, on in pts]


def element_glyph(cells, shape) -> Glyph:
    contours = [
        element(shape, col * PX + PX / 2, row * PX + PX / 2) for col, row in sorted(cells, key=lambda p: (-p[1], p[0]))
    ]
    glyph = Glyph()
    if not contours:
        glyph.numberOfContours = 0
        return glyph
    glyph.numberOfContours = len(contours)
    coords, flags, ends = [], [], []
    for contour in contours:
        for x, y, on in contour:
            coords.append((x, y))
            flags.append(flagOnCurve if on else 0)
        ends.append(len(coords) - 1)
    # Elements of some shapes overlap their neighbours; tell renderers so.
    flags[0] |= flagOverlapSimple
    glyph.coordinates = GlyphCoordinates(coords)
    glyph.flags = bytearray(flags)
    glyph.endPtsOfContours = ends
    glyph.program = ttProgram.Program()
    glyph.program.fromBytecode(b"")
    return glyph


def master(base, bitmaps, shape):
    """`base` with every simple glyph redrawn in one element shape."""
    font = copy.deepcopy(base)
    glyf, hmtx = font["glyf"], font["hmtx"]
    for name, cells in bitmaps.items():
        glyf[name] = element_glyph(cells, shape)
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        glyph.recalcBounds(glyf)
        hmtx[name] = (hmtx[name][0], getattr(glyph, "xMin", 0) if glyph.numberOfContours else 0)
    return font


# --- naming ----------------------------------------------------------------------


def rename(font, source, family, ps_name, style, typographic=None):
    """Graft Pixel's names over Geist Pixel's, keeping the stylistic-set names
    its features point at."""
    name = font["name"]

    def get(nid):
        record = source["name"].getName(nid, 3, 1, 0x409)
        return record.toUnicode() if record else ""

    for nid in range(26):
        name.removeNames(nameID=nid)
    records = {
        0: f"{get(0)}. Graft modifications Copyright 2026 Farming Labs.",
        1: family,
        2: style,
        3: f"{VERSION};FRML;{ps_name}",
        4: f"{family} {style}" if style != "Regular" or not typographic else family,
        5: f"Version {VERSION}",
        6: ps_name,
        8: "Farming Labs",
        9: f"Geist Pixel: {get(9)}",
        13: get(13),
        14: get(14),
    }
    if typographic:
        records[16], records[17] = typographic
    for nid, text in records.items():
        name.setName(text, nid, 3, 1, 0x409)
    font["head"].fontRevision = float(".".join(VERSION.split(".")[:2]))
    leaked = [(r.nameID, r.toUnicode()) for r in name.names if r.nameID not in (0, 9, 13) and "Geist" in r.toUnicode()]
    if leaked:
        raise BuildError(f"Geist Pixel names leaked into {family}: {leaked}")


def stat(font):
    buildStatTable(
        font,
        [
            {
                "tag": "ELSH",
                "name": "Element Shape",
                "values": [{"value": s["value"], "name": n} for n, s in SHAPES.items()],
            }
        ],
    )


def static_instance(vf, source, shape_name):
    """One shape as its own family, for apps that do not set axes."""
    font = instancer.instantiateVariableFont(vf, {"ELSH": SHAPES[shape_name]["value"]}, inplace=False)
    if shape_name in ("Square", "Grid"):
        # Straight-sided pixels are better as plain outlines: full squares merge
        # with no seams where they meet, and each tile keeps 4 of its 12 points.
        removeOverlaps(font)
    # A static has no axis left to describe.
    del font["STAT"]
    rename(
        font,
        source,
        f"{FAMILY} {shape_name}",
        f"{PS_FAMILY}-{shape_name}",
        "Regular",
        (FAMILY, shape_name),
    )
    font["name"].removeUnusedNames(font)
    return font


# --- building --------------------------------------------------------------------


def snap_advances(font):
    """Put every advance on whole pixels. A few Geist Pixel glyphs (‡, ℗ and
    the line and paragraph separators) are 600 units wide, between 15 and 16
    pixels; 16 is the width that centers their ink."""
    hmtx = font["hmtx"]
    snapped = []
    for name in font.getGlyphOrder():
        advance, lsb = hmtx[name]
        if advance % PX:
            hmtx[name] = (round(advance / PX) * PX, lsb)
            snapped.append(name)
    return snapped


def build():
    source = TTFont(SOURCE)
    base = instancer.instantiateVariableFont(source, {"ELSH": SOURCE_SQUARE}, inplace=False)
    snapped = snap_advances(base)
    if snapped:
        print(f"[pixel] snapped {len(snapped)} advances to whole pixels: {', '.join(snapped)}")
    fill_out(base)
    cmap = base.getBestCmap()
    missing = [f"U+{c:04X} {chr(c)}" for c in REQUIRED if c not in cmap]
    if missing:
        raise BuildError(f"No glyph for {', '.join(missing)}.")

    glyf = base["glyf"]
    bitmaps = {name: pixel_cells(base, name) for name in base.getGlyphOrder() if glyf[name].numberOfContours > 0}

    ds = DesignSpaceDocument()
    ds.addAxis(AxisDescriptor(tag="ELSH", name="Element Shape", minimum=0, default=0, maximum=100))
    for shape_name, shape in SHAPES.items():
        src = SourceDescriptor()
        src.font = master(base, bitmaps, shape)
        src.location = {"Element Shape": shape["value"]}
        src.name = shape_name
        ds.addSource(src)
        inst = InstanceDescriptor()
        inst.familyName = FAMILY
        inst.styleName = shape_name
        inst.postScriptFontName = f"{PS_FAMILY}-{shape_name}"
        inst.location = {"Element Shape": shape["value"]}
        ds.addInstance(inst)
    vf, _, _ = build_variable_font(ds)
    stat(vf)
    rename(vf, source, FAMILY, f"{PS_FAMILY}-Regular", "Regular")
    vf["name"].setName(PS_FAMILY, 25, 3, 1, 0x409)
    vf["name"].removeUnusedNames(vf)

    OUTPUT.mkdir(exist_ok=True)
    out = OUTPUT / f"{PS_FAMILY}[ELSH]"
    vf.save(f"{out}.ttf")
    vf.flavor = "woff2"
    vf.save(f"{out}.woff2")
    vf.flavor = None
    glyphs, chars = len(vf.getGlyphOrder()), len(vf.getBestCmap())
    print(f"[pixel] {glyphs} glyphs, {chars} characters; wrote {out.name}.ttf and .woff2")

    for shape_name in SHAPES:
        font = static_instance(TTFont(f"{out}.ttf"), source, shape_name)
        path = OUTPUT / f"{PS_FAMILY}-{shape_name}"
        font.save(f"{path}.ttf")
        font.flavor = "woff2"
        font.save(f"{path}.woff2")
        print(f"[pixel] wrote {path.name}.ttf and .woff2")


def main():
    try:
        build()
    except BuildError as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
