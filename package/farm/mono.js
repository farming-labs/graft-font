import { localFont } from "@farm.js/core/font";

export const GraftMono = localFont({
  src: [
    { path: "../fonts/GraftMono-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "../fonts/GraftMono-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  family: "Graft Mono",
  weight: "100 900",
  variable: "--font-graft-mono",
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"],
});
