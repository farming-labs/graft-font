# Graft

**A sans and a mono for interfaces and code, each with an italic, plus Graft Pixel for display. The sans and mono are variable from 100 to 900, every face shares one set of vertical metrics, and all of it is free under the SIL Open Font License.**

`font-weight: 600` is as heavy in Graft Mono as it is in Graft, so interface text and code sit together without a seam. Specimen and downloads: [graft.farming-labs.dev](https://graft.farming-labs.dev).

## The family

| | Graft | Graft Mono |
|---|---|---|
| Weights | 100 to 900, one variable file | 100 to 900, one variable file |
| Italic | Graft Italic, 100 to 900 | Graft Mono Italic, 100 to 900 |
| Characters | 723 | 884 |
| Glyphs | 975 | 1,159 |
| WOFF2 size | 99 KB, italic 106 KB | 86 KB, italic 93 KB |

- **Figures.** Tabular, fraction, superscript and subscript figures (`tnum`, `frac`, `sups`, `subs`), drawn to match the default digits. Tabular figures keep one width at every weight.
- **Code.** Graft Mono has a slashed zero, and `0O`, `Il1|` and every bracket pair are drawn to stay distinct at small sizes.
- **Italics.** Each italic has every character and weight of its upright and leans 12 degrees. They are built like the uprights, from Geist Italic with Public Sans Italic and JetBrains Mono Italic, and the second font is sheared to Geist's slant first so every glyph leans at one angle. Graft Mono Italic has cursive `a`, `f`, `g` and `z`.
- **Formats.** WOFF2 for the web and TTF for desktop apps.

### Graft Pixel

A display face grafted from Vercel's [Geist Pixel](https://vercel.com/font), the way Graft is grafted from Geist. Geist Pixel supplies the drawings, spacing, kerning and OpenType features on its grid of 38-unit pixels (19 to the cap height, 14 to the x-height, 4 below the baseline). `pixel.py` redraws every pixel as one element, so a single axis, Element Shape (`ELSH`, from the Google Fonts axis registry), changes what every pixel is:

| `ELSH` | 0 | 25 | 50 | 75 | 100 |
|---|---|---|---|---|---|
| Shape | Square | Grid | Dot | Diamond | Spark |

Values between them morph from one shape to the next, and all five are in one 22 KB variable WOFF2. Each shape also ships as its own static font for apps that do not set axes. Graft Pixel covers all of Basic Latin, Latin-1 and Latin Extended-A, plus Geist Pixel's arrows, math and punctuation; the 16 Latin characters Geist Pixel does not draw (such as `ĕ`, `ŋ`, `ſ` and `ŧ`) are built from its own letters and marks.

## What it does not do

- It ships one variable file per family, not one file per weight.
- It is not hand-finished. Curves at very large sizes still need a type designer's review.
- Graft Pixel has one weight and no italic, and covers Latin plus Geist Pixel's arrows, math and punctuation, not other scripts.

## Use

```sh
npm install @farming-labs/graft
```

Next.js: each export is a `next/font/local` font with a CSS variable. `GraftSans` and `GraftMono` include their italics, so `<em>` and `font-style: italic` use them.

```tsx
import { GraftSans } from "@farming-labs/graft/font/sans";
import { GraftMono } from "@farming-labs/graft/font/mono";
import { GraftPixel } from "@farming-labs/graft/font/pixel";
```

Farm.js 0.1.85 or later: each export is a Farm `localFont` with a CSS variable.

```tsx
import { GraftSans } from "@farming-labs/graft/farm/sans";
import { GraftMono } from "@farming-labs/graft/farm/mono";
import { GraftPixel } from "@farming-labs/graft/farm/pixel";
```

Pick a Graft Pixel shape with `font-variation-settings`:

```css
h1 {
  font-family: var(--font-graft-pixel);
  font-variation-settings: "ELSH" 50; /* Dot */
}
```

Without the package, load the published files with `remoteFont`, which downloads them during the build and serves them from your app.

```tsx
import { remoteFont } from "@farm.js/core/font";

const graft = remoteFont({
  src: "https://graft.farming-labs.dev/fonts/Graft-Variable.woff2",
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
});
```

Any bundler: `import "@farming-labs/graft/graft.css"` for both families and their italics, and `import "@farming-labs/graft/pixel.css"` for Graft Pixel. See [`package/README.md`](package/README.md) for every entry point. Without npm, download the files from [graft.farming-labs.dev](https://graft.farming-labs.dev) and declare them yourself:

```css
@font-face {
  font-family: "Graft";
  src: url("/fonts/Graft-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
}
@font-face {
  font-family: "Graft";
  src: url("/fonts/Graft-Italic-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-style: italic;
  font-display: swap;
}
@font-face {
  font-family: "Graft Mono";
  src: url("/fonts/GraftMono-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
}
@font-face {
  font-family: "Graft Mono";
  src: url("/fonts/GraftMono-Italic-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-style: italic;
  font-display: swap;
}
@font-face {
  font-family: "Graft Pixel";
  src: url("/fonts/GraftPixel-Variable.woff2") format("woff2");
  font-display: swap;
}
```

## Build

```sh
python3 -m venv .venv
.venv/bin/pip install fonttools brotli skia-pathops opentype-sanitizer
.venv/bin/python build.py          # or: build.py sans / mono / sans-italic / mono-italic
.venv/bin/python pixel.py          # Graft Pixel, from sources/GeistPixel[ELSH].ttf
.venv/bin/python subset.py --check # split the uprights into Latin and Extended files for the package
.venv/bin/python verify.py         # stem weights, italic flags, Graft Pixel's grid and coverage
.venv/bin/python -m ots "fonts/Graft[wght].woff2"
```

The fonts land in `fonts/`. Open `specimen.html` in a browser to see them.

`pixel.py` reads every Geist Pixel glyph as a bitmap and stops if any contour is not one whole 38-unit pixel, or if any character in Basic Latin, Latin-1 or Latin Extended-A has no glyph.

## Site

`site/` is the specimen site at [graft.farming-labs.dev](https://graft.farming-labs.dev), a Farm.js app.

```sh
.venv/bin/python export_site_data.py   # copy fonts into site/public, write site/src/data/font-data.json
cd site && pnpm install
pnpm dev                               # or: pnpm build && pnpm start
```

Every number on the site and the outline data in `site/public/outlines-*.json` come from `export_site_data.py`, so rerun it after every font build. Pushing to `main` deploys the site.

`node scripts/farmjs-preview.mjs` serves farmjs.dev at http://localhost:4318 set in Graft, to see the fonts on a real site. It reads `site/public/fonts` on every request.

## Package

`package/` is `@farming-labs/graft`. Its `prepack` step copies the built fonts and `OFL.txt` into it, so build the fonts first, then `npm pack` or publish from `package/`.

## License

SIL Open Font License 1.1. `OFL.txt` carries the license and the copyright notices it requires.
