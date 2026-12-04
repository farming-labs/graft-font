import localFont from "next/font/local";

export const GraftSans = localFont({
  src: [
    { path: "../fonts/Graft-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "../fonts/Graft-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  variable: "--font-graft-sans",
  weight: "100 900",
  fallback: ["ui-sans-serif", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
});
