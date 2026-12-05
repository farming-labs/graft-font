# @farming-labs/graft

**Graft, Graft Mono and Graft Pixel as an npm package, for Next.js, Farm.js or plain CSS. The sans and mono are variable from 100 to 900 and include their italics.**

`font-weight: 600` is as heavy in Graft Mono as it is in Graft, so interface text and code match. Specimen and downloads: [graft.farming-labs.dev](https://graft.farming-labs.dev).

```sh
npm install @farming-labs/graft
```

## Next.js

Each export is a `next/font/local` font with a CSS variable.

```tsx
// app/layout.tsx
import { GraftSans } from "@farming-labs/graft/font/sans";
import { GraftMono } from "@farming-labs/graft/font/mono";
import { GraftPixel } from "@farming-labs/graft/font/pixel";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${GraftSans.variable} ${GraftMono.variable} ${GraftPixel.variable}`}>
      <body className={GraftSans.className}>{children}</body>
    </html>
  );
}
```

`GraftSans` and `GraftMono` include their italics, so `<em>` and `font-style: italic` use them. Next.js preloads every file a font lists, so each one preloads its italic too.

Then use `var(--font-graft-sans)`, `var(--font-graft-mono)` and `var(--font-graft-pixel)`, or in Tailwind v4:

```css
@theme inline {
  --font-sans: var(--font-graft-sans);
  --font-mono: var(--font-graft-mono);
  --font-pixel: var(--font-graft-pixel);
}
```

## Farm.js

Each export is a Farm `localFont` with a CSS variable. Needs `@farm.js/core` 0.1.85 or later. `GraftSans` and `GraftMono` include their italics, which load when first used. Each upright is split in two: a Latin file (Latin-1, punctuation, arrows, box drawing) that is preloaded, within Farm's budget of two, and an extended file (Latin Extended, Greek, Cyrillic, more symbols) that the browser downloads only for a page that uses one of its characters. A page in English downloads 106 KB of fonts instead of 185 KB. `GraftPixel` is not preloaded either.

```tsx
// src/app/layout.tsx
import { defineLayoutFonts } from "@farm.js/core/font";
import { GraftSans } from "@farming-labs/graft/farm/sans";
import { GraftMono } from "@farming-labs/graft/farm/mono";
// And for display type: import { GraftPixel } from "@farming-labs/graft/farm/pixel";

export const fonts = defineLayoutFonts({ body: GraftSans, code: GraftMono });

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${GraftSans.variable} ${GraftMono.variable}`}>
      <body className={GraftSans.className}>{children}</body>
    </html>
  );
}
```

On an older Farm, point `localFont` at the package's files instead:

```tsx
import { localFont } from "@farm.js/core/font";

const graft = localFont({
  src: "@farming-labs/graft/fonts/Graft-Variable.woff2",
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
});
```

## CSS

Any bundler that resolves `url()` in CSS (Vite, webpack, Parcel) can import the stylesheets. Each one declares the font and a CSS variable. The uprights are split into Latin and extended files the same way, so the browser downloads the extended one only when a page needs it.

```ts
import "@farming-labs/graft/graft.css"; // Graft and Graft Mono, with their italics
import "@farming-labs/graft/sans.css"; // Graft and Graft Italic
import "@farming-labs/graft/mono.css"; // Graft Mono and Graft Mono Italic
import "@farming-labs/graft/pixel.css"; // Graft Pixel
```

```css
body {
  font-family: var(--font-graft-sans);
}
code {
  font-family: var(--font-graft-mono);
}
```

## Graft Pixel

One variable file holds five element shapes on the `ELSH` axis. Pick one with `font-variation-settings`, or any value between them:

```css
h1 {
  font-family: var(--font-graft-pixel);
  font-variation-settings: "ELSH" 50;
}
```

| `ELSH` | 0 | 25 | 50 | 75 | 100 |
| --- | --- | --- | --- | --- | --- |
| Shape | Square | Grid | Dot | Diamond | Spark |

It is grafted from Vercel's Geist Pixel, has one weight, and covers Basic Latin, Latin-1 and Latin Extended-A.

## Files

| Path | What it is |
| --- | --- |
| `fonts/Graft-Variable.woff2` | Graft, web |
| `fonts/Graft-Variable.ttf` | Graft, desktop |
| `fonts/Graft-Italic-Variable.woff2` | Graft Italic, web |
| `fonts/Graft-Italic-Variable.ttf` | Graft Italic, desktop |
| `fonts/GraftMono-Variable.woff2` | Graft Mono, web |
| `fonts/GraftMono-Variable.ttf` | Graft Mono, desktop |
| `fonts/GraftMono-Italic-Variable.woff2` | Graft Mono Italic, web |
| `fonts/GraftMono-Italic-Variable.ttf` | Graft Mono Italic, desktop |
| `fonts/GraftPixel-Variable.woff2` | Graft Pixel, all five shapes, web |
| `fonts/GraftPixel-Variable.ttf` | Graft Pixel, all five shapes, desktop |

## What it does not do

- It ships one variable file per family, not one file per weight.
- Graft Pixel has one weight and no italic.

## License

SIL Open Font License 1.1. `OFL.txt` carries the license and the copyright notices it requires. Source: the [repository](https://github.com/farming-labs/graft-font).
