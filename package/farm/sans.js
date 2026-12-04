import { localFont } from "@farm.js/core/font";

export const GraftSans = localFont({
  src: "../fonts/Graft-Variable.woff2",
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
  fallback: ["ui-sans-serif", "system-ui", "Segoe UI", "Roboto", "sans-serif"],
});

// Graft Italic shares the family name, so `font-style: italic` picks it. It is
// its own font so only the upright is preloaded; the italic loads when used.
// Farm compiles localFont() only into a module-scope variable, hence the name.
const _italic = localFont({
  src: "../fonts/Graft-Italic-Variable.woff2",
  family: "Graft",
  weight: "100 900",
  style: "italic",
  preload: false,
});
