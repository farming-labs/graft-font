import { localFont } from "@farm.js/core/font";

export const GraftMono = localFont({
  src: "../fonts/GraftMono-Variable.woff2",
  family: "Graft Mono",
  weight: "100 900",
  variable: "--font-graft-mono",
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"],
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
