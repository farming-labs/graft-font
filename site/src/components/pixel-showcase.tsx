"use client";

import { useRef, useState } from "react";
import { useSweep } from "@/lib/use-sweep";
import { CodePanel } from "./code-panel";
import { Slider } from "./slider";

type Shape = { name: string; value: number };

const RANGE = { min: 0, max: 100 };

const SIZES = [
  { size: 16, label: "16px", note: "Labels" },
  { size: 32, label: "32px", note: "Headings" },
  { size: 64, label: "64px", note: "Display" },
];

const CSS = `@import "@farming-labs/graft/pixel.css";

.display {
  font-family: var(--font-graft-pixel);
  /* 0 Square, 25 Grid, 50 Dot, 75 Diamond, 100 Spark */
  font-variation-settings: "ELSH" 50;
}`;

function shapeStyle(value: number) {
  return { fontVariationSettings: `"ELSH" ${value}` };
}

/** Graft Pixel's Element Shape axis: pick a named shape or drag between them. */
export function PixelShowcase({ shapes }: { shapes: Shape[] }) {
  const [value, setValue] = useState(0);
  const [playing, setPlaying] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);
  const named = shapes.find((shape) => shape.value === value);

  useSweep(playing, rootRef, RANGE, value, setValue);

  const pick = (next: number) => {
    setPlaying(false);
    setValue(next);
  };

  return (
    <div className="pixel" ref={rootRef} data-playing={playing ? "" : undefined}>
      <div className="tester-bar pixel-bar">
        <span className="tester-face tag">Graft Pixel</span>
        <div className="chips" role="group" aria-label="Element shape">
          {shapes.map((shape) => (
            <button
              key={shape.name}
              type="button"
              className="chip"
              aria-pressed={value === shape.value}
              onClick={() => pick(shape.value)}
            >
              {shape.name}
            </button>
          ))}
        </div>
        <Slider label="ELSH" value={value} min={RANGE.min} max={RANGE.max} onChange={pick} />
        <button
          type="button"
          className="icon-btn tester-play"
          aria-pressed={playing}
          aria-label={playing ? "Pause the shape sweep" : "Sweep every shape"}
          onClick={() => setPlaying((on) => !on)}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            {playing ? <path d="M5 3v10M11 3v10" /> : <path d="M5 3l8 5-8 5z" />}
          </svg>
        </button>
      </div>

      <div className="pixel-stage" style={shapeStyle(value)}>
        <p className="pixel-display">Graft Pixel</p>
        <p className="pixel-text">The quick brown fox jumps over the lazy dog.</p>
        <p className="pixel-figures tnum">0123456789 ½ € &amp; @ ← →</p>
        <p className="pixel-readout tag" aria-live="polite">
          ELSH {value}
          {named ? ` · ${named.name}` : " · between shapes"}
        </p>
      </div>

      <ul className="pixel-shapes" aria-label="The five named shapes">
        {shapes.map((shape) => (
          <li key={shape.name}>
            <button
              type="button"
              className="pixel-shape"
              aria-pressed={value === shape.value}
              aria-label={`${shape.name}, ELSH ${shape.value}`}
              onClick={() => pick(shape.value)}
            >
              <span
                className="pixel-shape-glyph"
                style={shapeStyle(shape.value)}
                aria-hidden="true"
              >
                Aa
              </span>
              <span className="tag">
                {shape.name} <span className="tnum">{shape.value}</span>
              </span>
            </button>
          </li>
        ))}
      </ul>

      <div className="pixel-sizes rows">
        {SIZES.map((step) => (
          <div key={step.label} className="pixel-size">
            <span className="tag tnum">
              {step.label} <span className="pixel-size-note">{step.note}</span>
            </span>
            <span style={{ ...shapeStyle(value), fontSize: step.size }}>
              Every shape, at every size.
            </span>
          </div>
        ))}
      </div>

      <CodePanel label="styles.css" language="css" code={CSS} />
    </div>
  );
}
