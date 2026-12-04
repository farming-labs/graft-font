import { fontData, kb } from "@/lib/format";
import { CodePanel } from "./code-panel";

const { sans, mono, pixel } = fontData.families;

const NPM = "npm install @farming-labs/graft";

const NEXT = `import { GraftSans } from "@farming-labs/graft/font/sans";
import { GraftMono } from "@farming-labs/graft/font/mono";
import { GraftPixel } from "@farming-labs/graft/font/pixel";

export default function RootLayout({ children }) {
  return (
    <html className={\`\${GraftSans.variable} \${GraftMono.variable} \${GraftPixel.variable}\`}>
      <body className={GraftSans.className}>{children}</body>
    </html>
  );
}`;

const FARM_REMOTE = `import { remoteFont } from "@farm.js/core/font";

const site = "https://graft.farming-labs.dev/fonts";

const graft = remoteFont({
  src: [
    { path: \`\${site}/Graft-Variable.woff2\`, style: "normal" },
    { path: \`\${site}/Graft-Italic-Variable.woff2\`, style: "italic" },
  ],
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
});

const graftMono = remoteFont({
  src: [
    { path: \`\${site}/GraftMono-Variable.woff2\`, style: "normal" },
    { path: \`\${site}/GraftMono-Italic-Variable.woff2\`, style: "italic" },
  ],
  family: "Graft Mono",
  weight: "100 900",
  variable: "--font-graft-mono",
});

const graftPixel = remoteFont({
  src: \`\${site}/GraftPixel-Variable.woff2\`,
  family: "Graft Pixel",
  weight: "400",
  variable: "--font-graft-pixel",
});`;

const FARM_LOCAL = `import { localFont } from "@farm.js/core/font";

const graft = localFont({
  src: "@farming-labs/graft/fonts/Graft-Variable.woff2",
  family: "Graft",
  weight: "100 900",
  variable: "--font-graft-sans",
});`;

const CSS = `import "@farming-labs/graft/graft.css";
import "@farming-labs/graft/pixel.css";

/* Then, in your styles: */
body { font-family: var(--font-graft-sans); }
code { font-family: var(--font-graft-mono); }
h1 { font-family: var(--font-graft-pixel); }`;

/** How to install: a heading on the left, an accordion of methods on the right. */
export function Download() {
  const files = [
    { name: "Graft-Variable.woff2", use: "Web", ...sans.files.woff2 },
    { name: "Graft-Variable.ttf", use: "Desktop", ...sans.files.ttf },
    { name: "Graft-Italic-Variable.woff2", use: "Web", ...sans.italic.woff2 },
    { name: "Graft-Italic-Variable.ttf", use: "Desktop", ...sans.italic.ttf },
    { name: "GraftMono-Variable.woff2", use: "Web", ...mono.files.woff2 },
    { name: "GraftMono-Variable.ttf", use: "Desktop", ...mono.files.ttf },
    { name: "GraftMono-Italic-Variable.woff2", use: "Web", ...mono.italic.woff2 },
    { name: "GraftMono-Italic-Variable.ttf", use: "Desktop", ...mono.italic.ttf },
    { name: "GraftPixel-Variable.woff2", use: "Web", ...pixel.files.woff2 },
    { name: "GraftPixel-Variable.ttf", use: "Desktop", ...pixel.files.ttf },
  ];
  return (
    <div className="install">
      <div className="accordion">
        <details open>
          <summary>npm package</summary>
          <div className="accordion-body">
            <p>
              One package with every family, and italics for the sans and mono: a Next.js font, a
              Farm.js font source, or a stylesheet for any bundler.
            </p>
            <CodePanel label="Terminal" language="sh" code={NPM} />
          </div>
        </details>
        <details>
          <summary>Next.js</summary>
          <div className="accordion-body">
            <p>
              Each export is a <code>next/font/local</code> font with a CSS variable:{" "}
              <code>--font-graft-sans</code>, <code>--font-graft-mono</code> and{" "}
              <code>--font-graft-pixel</code>. The sans and mono include their italics.
            </p>
            <CodePanel label="app/layout.tsx" language="tsx" code={NEXT} />
          </div>
        </details>
        <details>
          <summary>Farm.js</summary>
          <div className="accordion-body">
            <p>
              No install needed. <code>remoteFont</code> downloads the files during the build and
              serves them from your app, fingerprinted like any other asset.
            </p>
            <CodePanel label="src/app/layout.tsx" language="tsx" code={FARM_REMOTE} />
            <p>
              Or, with the npm package, <code>localFont</code> reads the file straight from{" "}
              <code>node_modules</code>.
            </p>
            <CodePanel label="src/app/layout.tsx" language="tsx" code={FARM_LOCAL} />
          </div>
        </details>
        <details>
          <summary>Plain CSS</summary>
          <div className="accordion-body">
            <p>Vite, webpack and Parcel bundle the font files from the stylesheet.</p>
            <CodePanel label="main.ts" language="ts" code={CSS} />
          </div>
        </details>
        <details>
          <summary>Font files</summary>
          <div className="accordion-body">
            <p>
              Every family as variable WOFF2 for the web and TTF for desktop apps, with the license.
              The download also has each Graft Pixel shape as its own font, for apps that do not set
              variable axes.
            </p>
            <a className="btn primary" href={fontData.zip.url} download>
              Download everything <span className="tnum btn-meta">{kb(fontData.zip.bytes)}</span>
            </a>
            <table className="files">
              <thead>
                <tr>
                  <th scope="col">File</th>
                  <th scope="col" className="files-use">
                    Use
                  </th>
                  <th scope="col">Size</th>
                  <th scope="col">
                    <span className="sr-only">Download</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {files.map((file) => (
                  <tr key={file.name}>
                    <td className="mono">{file.name}</td>
                    <td className="files-use">{file.use}</td>
                    <td className="tnum">{kb(file.bytes)}</td>
                    <td>
                      <a href={file.url} download aria-label={`Download ${file.name}`}>
                        ↓
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </div>
    </div>
  );
}
