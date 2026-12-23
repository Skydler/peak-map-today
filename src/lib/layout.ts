/** The scene always shows this many world units from top to bottom. */
export const VIEW_HEIGHT = 10;
export const CAMERA_FOV = 22;
export const CAMERA_DISTANCE =
  VIEW_HEIGHT / 2 / Math.tan((CAMERA_FOV * Math.PI) / 360);

/** Islands are about this wide and tall at scale 1. */
export const ISLAND_WIDTH = 2.6;
export const ISLAND_HEIGHT = 3.4;
/** Lean toward the camera, in radians, so that the ground is visible. */
export const ISLAND_TILT = 0.2;
/** The middle of an island is above its origin, which is at ground level. */
export const ISLAND_MIDDLE = 0.45;

export type Spot = { x: number; y: number; z: number; scale: number };

export type Layout = { route: Spot[]; fire: Spot };

/**
 * Place the route. It climbs from the first biome at the bottom to the last at
 * the top: a diagonal on wide screens and a zigzag on tall ones. When a biome is
 * selected it fills the view, and its neighbors wait below and above it.
 */
export function getLayout(
  count: number,
  aspect: number,
  selected: number | null,
): Layout {
  const width = VIEW_HEIGHT * aspect;
  const tall = aspect < 0.95;
  const fire: Spot = tall
    ? { x: -width * 0.25, y: -4.35, z: 0, scale: 0.5 }
    : { x: width * 0.5 - 6.2, y: -3.95, z: 0, scale: 0.95 };

  // The campfire belongs to the overview. It drops out of view on the climb.
  if (selected !== null) fire.y -= 4;

  const route = Array.from({ length: count }, (_, i): Spot => {
    if (selected !== null) {
      const offset = i - selected;
      if (offset === 0) {
        const scale = tall
          ? Math.min(1.5, (width * 0.92) / ISLAND_WIDTH)
          : 1.8;
        return { x: 0, y: tall ? -0.5 : -1.45, z: 0, scale };
      }
      // Below on the left, above on the right, clear of the name and buttons.
      return {
        x: offset * width * (tall ? 0.68 : 0.57),
        y:
          offset > 0
            ? offset * (tall ? 4.4 : 2.7)
            : offset * (tall ? 3.2 : 2.3),
        z: -6,
        scale: tall ? 0.7 : 1.1,
      };
    }
    const progress = count > 1 ? i / (count - 1) : 0;
    if (tall) {
      const scale = Math.min(0.62, width * 0.125);
      return {
        x: (i % 2 ? 1 : -1) * width * 0.21,
        y: -2.75 + progress * 4.95,
        z: 0,
        scale,
      };
    }
    const spacing = Math.min(3.5, (width - 3.9) / (count - 1));
    return {
      x: (progress - 0.5) * spacing * (count - 1),
      y: -2.1 + progress * 3.65,
      z: 0,
      scale: Math.min(1.18, spacing / 2.75),
    };
  });
  return { route, fire };
}

/** Convert a spot to CSS, as a share of the view, for the HTML on top of it. */
export function toScreen(spot: Spot, aspect: number) {
  const depth = CAMERA_DISTANCE / (CAMERA_DISTANCE - spot.z);
  const scale = spot.scale * depth;
  const middle = spot.y * depth + ISLAND_MIDDLE * scale;
  return {
    left: `${50 + ((spot.x * depth) / (VIEW_HEIGHT * aspect)) * 100}%`,
    top: `${50 - (middle / VIEW_HEIGHT) * 100}%`,
    width: `${((ISLAND_WIDTH * scale) / (VIEW_HEIGHT * aspect)) * 100}%`,
    height: `${((ISLAND_HEIGHT * scale) / VIEW_HEIGHT) * 100}%`,
  };
}
