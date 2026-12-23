/**
 * Pointer input for one island. The HTML button on top of the island writes to
 * it and the 3D scene reads it on every frame, so React does not re-render.
 */
export type Motion = {
  /** Extra turn from dragging, in radians. */
  turn: number;
  /** Current speed of that turn, in radians per second. */
  speed: number;
  dragging: boolean;
  hovered: boolean;
  /** Pointer position over the island, from -0.5 to 0.5. */
  x: number;
  y: number;
  /** Set by the scene. Draws a frame when animations are off. */
  redraw?: () => void;
};

export const createMotion = (): Motion => ({
  turn: 0,
  speed: 0,
  dragging: false,
  hovered: false,
  x: 0,
  y: 0,
});
