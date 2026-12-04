import { CodePanel } from "./code-panel";

const WEIGHTS = [200, 400, 600, 800] as const;

const CODE = `// Comments lean, so they read as asides.
export function total(items: Item[]) {
  // Tabular figures keep the column still.
  return items.reduce((sum, item) => sum + item.price, 0);
}`;

/** Graft Italic and Graft Mono Italic: a display line, a weight ladder, and code. */
export function Italics() {
  return (
    <div className="italics">
      <p className="italic-hero">
        Read it upright. <em>Lean in for emphasis.</em>
      </p>
      <div className="italic-rows rows">
        {WEIGHTS.map((weight) => (
          <div key={weight} className="italic-row">
            <span className="tag tnum">{weight} Italic</span>
            <em className="italic-sample" style={{ fontWeight: weight }}>
              Emphasis in the same voice.
            </em>
            <em className="italic-mono mono" style={{ fontWeight: weight }} aria-hidden="true">
              {"// "}
              {weight}
            </em>
          </div>
        ))}
      </div>
      <div className="italic-code">
        <CodePanel label="total.ts" language="ts" code={CODE} />
      </div>
    </div>
  );
}
