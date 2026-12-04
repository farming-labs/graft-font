import { CodePanel } from "@/components/code-panel";
import { Credits } from "@/components/credits";
import { Download } from "@/components/download";
import { FaceDock } from "@/components/face-dock";
import { GlyphInspector } from "@/components/glyph-inspector";
import { Hero } from "@/components/hero";
import { Italics } from "@/components/italics";
import { MonoShowcase } from "@/components/mono-showcase";
import { Numbers } from "@/components/numbers";
import { PixelShowcase } from "@/components/pixel-showcase";
import { Section } from "@/components/section";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { Specimens } from "@/components/specimens";
import { Statement } from "@/components/statement";
import { Stats } from "@/components/stats";
import { Tester } from "@/components/tester";
import { Weights } from "@/components/weights";
import { fontData, kb } from "@/lib/format";

const NUMBERS_CSS = `.price { font-variant-numeric: tabular-nums; }
.recipe { font-variant-numeric: diagonal-fractions; }
.footnote { font-variant-position: super; }`;

// The page reads no cookies, headers or session data, so it renders once at build time.
export const dynamic = "force-static";

const { sans, mono, pixel } = fontData.families;

export default function HomePage() {
  const numberRows = [
    { label: "Graft-Variable.woff2", value: sans.files.woff2.bytes, unit: "bytes" },
    { label: "GraftMono-Variable.woff2", value: mono.files.woff2.bytes, unit: "bytes" },
    { label: "Graft-Variable.ttf", value: sans.files.ttf.bytes, unit: "bytes" },
    { label: "Sans characters", value: sans.characters, unit: "chars" },
    { label: "Mono characters", value: mono.characters, unit: "chars" },
    { label: "GraftMono-Variable.ttf", value: mono.files.ttf.bytes, unit: "bytes" },
  ];

  return (
    <>
      <a className="skip-link" href="#content">
        Skip to content
      </a>
      <SiteHeader />
      <main id="content" tabIndex={-1}>
        <Hero />
        <Stats />
        <Statement />
        <Section
          id="glyphs"
          index="01"
          label="Glyphs"
          title={
            <>
              Every character, up close. <span>Filled, or down to its points.</span>
            </>
          }
        >
          <GlyphInspector
            families={{
              sans: { chars: sans.chars, metrics: sans.metrics },
              mono: { chars: mono.chars, metrics: mono.metrics },
              pixel: { chars: pixel.chars, metrics: pixel.metrics },
            }}
          />
        </Section>
        <Specimens />
        <Section
          id="tester"
          index="02"
          label="Tester"
          title={
            <>
              Your own words. <span>At any size and weight.</span>
            </>
          }
        >
          <Tester />
        </Section>
        <Section
          id="weights"
          index="03"
          label="Weights"
          title={
            <>
              Nine named weights. <span>Every step between.</span>
            </>
          }
          lede="One variable file covers 100 to 900, in both the sans and the mono."
        >
          <Weights />
        </Section>
        <Section
          id="italic"
          index="04"
          label="Italic"
          title={
            <>
              An italic for each. <span>One slant, every weight.</span>
            </>
          }
          lede={
            <>
              Graft Italic and Graft Mono Italic have every character and weight of the uprights and
              lean twelve degrees. Set <code>font-style: italic</code>; the package loads them with
              the uprights.
            </>
          }
        >
          <Italics />
        </Section>
        <Section
          id="numbers"
          index="05"
          label="Numbers"
          title={
            <>
              Figures that line up. <span>And sit still.</span>
            </>
          }
          lede="Tabular, fraction, superscript and subscript figures are drawn with the digits, so every numeric style matches. Toggle the OpenType features to compare."
        >
          <Numbers rows={numberRows} />
          <div className="num-css">
            <CodePanel label="styles.css" language="css" code={NUMBERS_CSS} />
          </div>
        </Section>
        <Section
          id="mono"
          index="06"
          label="Mono"
          title={
            <>
              Graft Mono. <span>Same width, every character.</span>
            </>
          }
        >
          <MonoShowcase />
        </Section>
        <Section
          id="pixel"
          index="07"
          label="Pixel"
          title={
            <>
              Graft Pixel. <span>One grid, five shapes.</span>
            </>
          }
          lede={
            <>
              Grafted from Vercel&rsquo;s{" "}
              <a href="https://vercel.com/font" rel="noreferrer">
                Geist Pixel ↗
              </a>
              : its drawings, spacing and kerning, with every pixel redrawn so the Element Shape
              axis, <code>ELSH</code>, turns it into a square, a tile, a dot, a diamond or a spark,
              and anything between. All five are in one {kb(pixel.files.woff2.bytes)} file.
            </>
          }
        >
          <PixelShowcase shapes={pixel.axis.instances} />
        </Section>
        <Section
          id="install"
          index="08"
          label="Install"
          title={
            <>
              Add it to a project. <span>A package, a URL, or the files.</span>
            </>
          }
        >
          <Download />
        </Section>
        <Section id="license" index="09" label="License">
          <Credits />
        </Section>
      </main>
      <SiteFooter />
      <FaceDock />
    </>
  );
}
