import type { LayoutProps, Metadata } from "@farm.js/core";
import { defineLayoutFonts, localFont } from "@farm.js/core/font";
import "./globals.css";

// Preloads are declared by hand in <head> for the two uprights only, so the
// italics and Graft Pixel (both below the fold) load when first used.
const graft = localFont({
  src: [
    { path: "/fonts/Graft-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "/fonts/Graft-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft",
  fallback: ["ui-sans-serif", "system-ui", "sans-serif"],
  preload: false,
});

const graftMono = localFont({
  src: [
    { path: "/fonts/GraftMono-Variable.woff2", weight: "100 900", style: "normal" },
    { path: "/fonts/GraftMono-Italic-Variable.woff2", weight: "100 900", style: "italic" },
  ],
  family: "Graft Mono",
  weight: "100 900",
  variable: "--font-graft-mono",
  fallback: ["ui-monospace", "SFMono-Regular", "monospace"],
  preload: false,
});

// One variable file holds all five element shapes, picked with the ELSH axis.
const graftPixel = localFont({
  src: "/fonts/GraftPixel-Variable.woff2",
  family: "Graft Pixel",
  weight: "400",
  variable: "--font-graft-pixel",
  fallback: ["ui-monospace", "monospace"],
  preload: false,
});

export const fonts = defineLayoutFonts({
  body: graft,
  code: graftMono,
});

export const metadata: Metadata = {
  metadataBase: new URL("https://graft.farming-labs.dev"),
  title: "Graft",
  description:
    "Graft is an open-source sans and mono for interfaces and code, each with an italic, plus Graft Pixel for display. Variable weights 100 to 900, free under the SIL Open Font License.",
  icons: {
    icon: [{ url: "/favicon.svg", type: "image/svg+xml", sizes: "any" }],
  },
};

export default function RootLayout({ children }: LayoutProps) {
  return (
    <html lang="en" className={`${graft.variable} ${graftMono.variable} ${graftPixel.variable}`}>
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#000000" />
        {/* Both uprights render above the fold, so they are preloaded here; the font calls above opt out of Farm's own hints. */}
        <link
          rel="preload"
          href="/fonts/Graft-Variable.woff2"
          as="font"
          type="font/woff2"
          crossOrigin="anonymous"
        />
        <link
          rel="preload"
          href="/fonts/GraftMono-Variable.woff2"
          as="font"
          type="font/woff2"
          crossOrigin="anonymous"
        />
      </head>
      <body className={graft.className}>{children}</body>
    </html>
  );
}
