"use client";

import { useSyncExternalStore } from "react";

export type Face = "sans" | "mono" | "pixel";

/**
 * The family the whole page is showing, switched from the header. It lives on
 * `<html data-face>` so CSS can follow it without a render, and components read
 * it through `useFace`.
 */
const listeners = new Set<() => void>();

function read(): Face {
  const face = document.documentElement.dataset.face;
  return face === "mono" || face === "pixel" ? face : "sans";
}

export function setFace(face: Face) {
  document.documentElement.dataset.face = face;
  for (const listener of listeners) listener();
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

export function useFace(): Face {
  return useSyncExternalStore(subscribe, read, () => "sans");
}

export const FACE_FONT: Record<Face, string> = {
  sans: "var(--sans)",
  mono: "var(--mono)",
  pixel: "var(--pixel)",
};

export const FACE_NAME: Record<Face, string> = {
  sans: "Graft",
  mono: "Graft Mono",
  pixel: "Graft Pixel",
};

/**
 * The axis each face varies: weight for the sans and mono, element shape for
 * the pixel face. Sliders, the hero and the tester read it to drive the face.
 */
export type FaceAxis = { tag: "wght" | "ELSH"; label: string; min: number; max: number };

export const FACE_AXIS: Record<Face, FaceAxis> = {
  sans: { tag: "wght", label: "Weight", min: 100, max: 900 },
  mono: { tag: "wght", label: "Weight", min: 100, max: 900 },
  pixel: { tag: "ELSH", label: "Shape", min: 0, max: 100 },
};

/**
 * Style that sets one axis value: `font-weight` for weight, so it composes with
 * CSS, and `font-variation-settings` otherwise. Strings, so it fits both a
 * React style prop and an element's `style`.
 */
export function axisStyle(axis: FaceAxis, value: number) {
  return axis.tag === "wght"
    ? { fontWeight: String(value) }
    : { fontVariationSettings: `"${axis.tag}" ${value}` };
}
