import { localFont } from "@farm.js/core/font";

// One file holds all five element shapes; pick one with
// font-variation-settings: "ELSH" 0 (Square) to 100 (Spark).
export const GraftPixel = localFont({
  src: "../fonts/GraftPixel-Variable.woff2",
  family: "Graft Pixel",
  weight: "400",
  variable: "--font-graft-pixel",
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"],
  preload: false,
});
