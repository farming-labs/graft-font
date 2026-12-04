"use client";

import { type RefObject, useEffect } from "react";

/**
 * While `playing`, sweeps a value end to end and back along `range` every four
 * seconds, starting from where it is, and pauses while `root` is off screen.
 * `restart` restarts the sweep when it changes (for example, a new axis).
 */
export function useSweep(
  playing: boolean,
  root: RefObject<HTMLElement | null>,
  range: { min: number; max: number },
  value: number,
  setValue: (value: number) => void,
  restart?: unknown,
) {
  useEffect(() => {
    const node = root.current;
    if (!playing || !node) return;
    let frame = 0;
    let visible = true;
    const mid = (range.min + range.max) / 2;
    const span = (range.max - range.min) / 2;
    let phase = Math.asin(Math.max(-1, Math.min(1, (value - mid) / span)));
    let last = performance.now();
    const tick = (now: number) => {
      phase += ((now - last) / 4000) * Math.PI * 2;
      last = now;
      setValue(Math.round(mid + span * Math.sin(phase)));
      if (visible) frame = requestAnimationFrame(tick);
    };
    const observer = new IntersectionObserver(([entry]) => {
      visible = Boolean(entry?.isIntersecting);
      cancelAnimationFrame(frame);
      if (visible) {
        last = performance.now();
        frame = requestAnimationFrame(tick);
      }
    });
    observer.observe(node);
    return () => {
      observer.disconnect();
      cancelAnimationFrame(frame);
    };
    // The sweep starts from the value at the moment Play is pressed.
  }, [playing, restart]);
}
