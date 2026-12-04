"use client";

import { useId, useRef, useState } from "react";
import { axisStyle, FACE_AXIS, FACE_FONT, FACE_NAME, useFace } from "@/lib/family";
import { useSweep } from "@/lib/use-sweep";
import { Slider } from "./slider";

const DEFAULT_TEXT = "Write something worth reading.";
const DEFAULTS = {
  weight: 500,
  shape: 0,
  size: 128,
  spacing: -3,
  align: "center" as Align,
  italic: false,
};
type Align = "left" | "center" | "right";

const ALIGNS: Array<{ key: Align; label: string; path: string }> = [
  { key: "left", label: "Align left", path: "M2 4h12M2 8h8M2 12h10" },
  { key: "center", label: "Align center", path: "M2 4h12M4 8h8M3 12h10" },
  { key: "right", label: "Align right", path: "M2 4h12M6 8h8M4 12h10" },
];

export function Tester() {
  const face = useFace();
  const axis = FACE_AXIS[face];
  const [weight, setWeight] = useState(DEFAULTS.weight);
  const [shape, setShape] = useState(DEFAULTS.shape);
  const [italic, setItalic] = useState(DEFAULTS.italic);
  const [size, setSize] = useState(DEFAULTS.size);
  const [spacing, setSpacing] = useState(DEFAULTS.spacing);
  const [align, setAlign] = useState<Align>(DEFAULTS.align);
  const [text, setText] = useState(DEFAULT_TEXT);
  const [playing, setPlaying] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);
  const textId = useId();
  const value = axis.tag === "wght" ? weight : shape;
  const setValue = axis.tag === "wght" ? setWeight : setShape;
  // Graft Pixel has no italic.
  const slanted = italic && face !== "pixel";

  // Play sweeps the face's axis end to end and back (weight 100 to 900, or
  // every pixel shape), and restarts on the new axis when the face changes.
  useSweep(playing, rootRef, axis, value, setValue, face);

  return (
    <div className="tester" ref={rootRef}>
      <div className="tester-bar">
        <span className="tester-face tag">
          {FACE_NAME[face]}
          {slanted ? " Italic" : ""}
        </span>
        <div className="tester-group" role="group" aria-label="Alignment">
          {ALIGNS.map((item) => (
            <button
              key={item.key}
              type="button"
              className="icon-btn"
              aria-label={item.label}
              aria-pressed={align === item.key}
              onClick={() => setAlign(item.key)}
            >
              <svg viewBox="0 0 16 16" aria-hidden="true">
                <path d={item.path} />
              </svg>
            </button>
          ))}
        </div>
        <Slider
          label={axis.label}
          value={value}
          min={axis.min}
          max={axis.max}
          onChange={(next) => {
            setPlaying(false);
            setValue(next);
          }}
        />
        <Slider label="Size" value={size} min={16} max={200} onChange={setSize} />
        <Slider label="Spacing" value={spacing} min={-8} max={12} unit="%" onChange={setSpacing} />
        <div className="tester-group">
          <button
            type="button"
            className="icon-btn"
            aria-label="Italic"
            aria-pressed={slanted}
            disabled={face === "pixel"}
            title={face === "pixel" ? "Graft Pixel has no italic" : undefined}
            onClick={() => setItalic((on) => !on)}
          >
            <svg viewBox="0 0 16 16" aria-hidden="true">
              <path d="M7 3h6M3 13h6M10 3 6 13" />
            </svg>
          </button>
          <button
            type="button"
            className="icon-btn tester-play"
            aria-pressed={playing}
            aria-label={
              playing
                ? `Pause the ${axis.label.toLowerCase()} sweep`
                : `Sweep the ${axis.label.toLowerCase()} axis`
            }
            onClick={() => setPlaying((value) => !value)}
          >
            <svg viewBox="0 0 16 16" aria-hidden="true">
              {playing ? <path d="M5 3v10M11 3v10" /> : <path d="M5 3l8 5-8 5z" />}
            </svg>
          </button>
          <button
            type="button"
            className="icon-btn"
            aria-label="Reset"
            onClick={() => {
              setPlaying(false);
              setWeight(DEFAULTS.weight);
              setShape(DEFAULTS.shape);
              setItalic(DEFAULTS.italic);
              setSize(DEFAULTS.size);
              setSpacing(DEFAULTS.spacing);
              setAlign(DEFAULTS.align);
              setText(DEFAULT_TEXT);
            }}
          >
            <svg viewBox="0 0 16 16" aria-hidden="true">
              <path d="M3 8a5 5 0 1 0 1.5-3.5M3 2.5v3h3" />
            </svg>
          </button>
        </div>
      </div>
      <label htmlFor={textId} className="sr-only">
        Sample text
      </label>
      <textarea
        id={textId}
        className="tester-text"
        spellCheck={false}
        rows={2}
        value={text}
        onChange={(event) => setText(event.target.value)}
        style={{
          fontFamily: FACE_FONT[face],
          ...axisStyle(axis, value),
          fontStyle: slanted ? "italic" : "normal",
          fontSize: `min(${size}px, 14vw)`,
          letterSpacing: `${spacing / 100}em`,
          textAlign: align,
        }}
      />
    </div>
  );
}
