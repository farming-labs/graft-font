import localFont from "next/font/local";

export const GraftMono = localFont({
  src: [
    { path: "../fonts/GraftMono-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "../fonts/GraftMono-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  variable: "--font-graft-mono",
  weight: "100 900",
  adjustFontFallback: false,
  fallback: ["ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
});
