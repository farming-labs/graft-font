import { localFont } from "@farm.js/core/font";

export const GraftMono = localFont({
  src: [{ path: "../fonts/GraftMono-Latin-Variable.woff2", unicodeRange: "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2190-21FF, U+2212, U+2215, U+2318, U+2500-25FF, U+2713, U+2715, U+2717, U+FEFF, U+FFFD" }],
  family: "Graft Mono",
  weight: "100 900",
  variable: "--font-graft-mono",
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"],
});

// The characters outside Latin-1, punctuation, arrows and box drawing (Latin
// Extended, Greek, Cyrillic, more symbols) are their own file, so only the Latin
// file is preloaded; the browser downloads this one when a page renders one of them.
const _extended = localFont({
  src: [{ path: "../fonts/GraftMono-Extended-Variable.woff2", unicodeRange: "U+0100-0130, U+0134-0151, U+0154-01E9, U+0218-0237, U+0259, U+02B9, U+02C7-02D9, U+02DB, U+02DD, U+0300-0303, U+0306-0307, U+0309-0328, U+0335-0338, U+039B-03C0, U+0400-04EF, U+0E3F, U+1E20-1E21, U+1E80-1EF9, U+2070-20AA, U+20B1-20BD, U+2107-2117, U+2153-215E, U+2202-2211, U+221A-2265, U+2326-232B, U+23CE, U+240B-2423, U+2460-2468, U+24EA-24FF, U+2776-277E, U+3003-301C, U+A78B-A78C, U+F8FF" }],
  family: "Graft Mono",
  weight: "100 900",
  preload: false,
});

// Graft Mono Italic shares the family name, so `font-style: italic` picks it.
// It is its own font so only the upright is preloaded; the italic loads when used.
// Farm compiles localFont() only into a module-scope variable, hence the name.
const _italic = localFont({
  src: "../fonts/GraftMono-Italic-Variable.woff2",
  family: "Graft Mono",
  weight: "100 900",
  style: "italic",
  preload: false,
});
