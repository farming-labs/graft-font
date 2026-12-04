import { localFont } from "@farm.js/core/font";

export const GraftSans = localFont({
  src: [
    { path: "../fonts/Graft-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "../fonts/Graft-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
  fallback: ["ui-sans-serif", "system-ui", "Segoe UI", "Roboto", "sans-serif"],
});
