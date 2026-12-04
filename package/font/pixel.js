import localFont from "next/font/local";

// One file holds all five element shapes; pick one with
// font-variation-settings: "ELSH" 0 (Square) to 100 (Spark).
export const GraftPixel = localFont({
  src: "../fonts/GraftPixel-Variable.woff2",
  variable: "--font-graft-pixel",
  weight: "400",
  adjustFontFallback: false,
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
});
