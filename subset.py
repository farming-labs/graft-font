#!/usr/bin/env python3
"""Split the upright Graft and Graft Mono into a Latin file and an extended file.

The Latin file covers Latin-1, general punctuation, arrows, box drawing and the
few symbols interface and docs text use, so most pages download only it. The
extended file holds every other character the font draws (Latin Extended, Greek,
Cyrillic, more symbols); with its `unicode-range` the browser downloads it only
for a page that renders one of them.

    python subset.py           # write fonts/*-Latin[wght].woff2 and *-Extended[wght].woff2
    python subset.py --check   # also fail if a package file has a stale unicode-range

Run it after `python build.py`. The package's CSS and font modules repeat the
ranges below; `--check` compares them with what this script computes.
"""

from __future__ import annotations

import sys
from pathlib import Path

from fontTools.subset import Options, Subsetter, parse_unicodes
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
PACKAGE = ROOT / "package"

# Google Fonts' "latin" range, plus arrows, box drawing, geometric shapes and
# the check, cross and command marks.
LATIN = (
    "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, "
    "U+0329, U+2000-206F, U+20AC, U+2122, U+2190-21FF, U+2212, U+2215, U+2318, U+2500-25FF, "
    "U+2713, U+2715, U+2717, U+FEFF, U+FFFD"
)

# Gaps up to this size inside the extended set are folded into one range, which
# keeps the descriptor short. A gap never spans a Latin character, so the two
# ranges stay disjoint. A page that renders a character in a gap the font
# does not draw downloads the extended file without using it, so keep it small.
MAX_GAP = 32

FACES = {
    "Graft[wght]": ("Graft-Latin[wght]", "Graft-Extended[wght]"),
    "GraftMono[wght]": ("GraftMono-Latin[wght]", "GraftMono-Extended[wght]"),
}


def format_ranges(codepoints: set[int], max_gap: int = 0, keep_out: set[int] = frozenset()) -> str:
    """Format codepoints as a unicode-range, folding small gaps that hold no `keep_out` codepoint."""
    ranges: list[list[int]] = []
    for codepoint in sorted(codepoints):
        if (
            ranges
            and codepoint - ranges[-1][1] <= max_gap + 1
            and not any(gap in keep_out for gap in range(ranges[-1][1] + 1, codepoint))
        ):
            ranges[-1][1] = codepoint
        else:
            ranges.append([codepoint, codepoint])
    return ", ".join(
        f"U+{start:04X}" if start == end else f"U+{start:04X}-{end:04X}" for start, end in ranges
    )


def subset(source: Path, unicodes: set[int], output: Path) -> None:
    options = Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.drop_tables = [*options.drop_tables, "meta"]
    font = TTFont(source)
    subsetter = Subsetter(options)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    font.flavor = "woff2"
    font.save(output)


def main() -> int:
    latin = set(parse_unicodes(LATIN.replace(" ", "")))
    stale: list[str] = []
    for face, (latin_name, extended_name) in FACES.items():
        source = FONTS / f"{face}.woff2"
        if not source.exists():
            print(f"Missing {source.relative_to(ROOT)}. Run `python build.py` first.")
            return 1
        drawn = set(TTFont(source).getBestCmap())
        extended = drawn - latin
        subset(source, drawn & latin, FONTS / f"{latin_name}.woff2")
        subset(source, extended, FONTS / f"{extended_name}.woff2")
        extended_range = format_ranges(extended, MAX_GAP, latin)
        for name, size in (
            (latin_name, (FONTS / f"{latin_name}.woff2").stat().st_size),
            (extended_name, (FONTS / f"{extended_name}.woff2").stat().st_size),
        ):
            print(f"[{face}] wrote fonts/{name}.woff2 ({size / 1024:.1f} KiB)")

        if "--check" in sys.argv:
            family = face.split("[")[0]
            for path in (
                PACKAGE / "graft.css",
                PACKAGE / ("mono.css" if family == "GraftMono" else "sans.css"),
                PACKAGE / "farm" / ("mono.js" if family == "GraftMono" else "sans.js"),
            ):
                text = path.read_text()
                for expected in (LATIN, extended_range):
                    if expected not in text:
                        stale.append(f"{path.relative_to(ROOT)} lacks {family}'s range:\n  {expected}")

    if stale:
        print("\n".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
