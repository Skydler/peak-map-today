import { useEffect, useRef, type PointerEvent } from "react";
import type { Biome } from "../lib/biomes";
import { toScreen, type Spot } from "../lib/layout";
import type { Motion } from "../scene/motion";

/** How far the pointer moves before a press counts as a drag, in pixels. */
const DRAG_START = 6;
const RADIANS_PER_PIXEL = 0.009;

type RouteStopProps = {
  biome: Biome;
  spot: Spot;
  aspect: number;
  motion: Motion;
  /** The 3D model is on screen, so the still image can go. */
  drawn: boolean;
  focused: boolean;
  onSelect: () => void;
};

export default function RouteStop({
  biome,
  spot,
  aspect,
  motion,
  drawn,
  focused,
  onSelect,
}: RouteStopProps) {
  const press = useRef({ start: 0, last: 0, time: 0, moved: false });

  const button = useRef<HTMLButtonElement>(null);

  // Keyboard focus follows the climb.
  useEffect(() => {
    if (focused) button.current?.focus({ preventScroll: true });
  }, [focused]);

  function onPointerDown(event: PointerEvent<HTMLButtonElement>) {
    if (event.button !== 0) return;
    press.current = {
      start: event.clientX,
      last: event.clientX,
      time: event.timeStamp,
      moved: false,
    };
    event.currentTarget.setPointerCapture(event.pointerId);
    motion.speed = 0;
  }

  function onPointerMove(event: PointerEvent<HTMLButtonElement>) {
    const box = event.currentTarget.getBoundingClientRect();
    motion.x = (event.clientX - box.left) / box.width - 0.5;
    motion.y = (event.clientY - box.top) / box.height - 0.5;
    if (!event.currentTarget.hasPointerCapture(event.pointerId)) return;

    const now = press.current;
    if (Math.abs(event.clientX - now.start) > DRAG_START) now.moved = true;
    if (!now.moved) return;
    motion.dragging = true;
    const turn = (event.clientX - now.last) * RADIANS_PER_PIXEL;
    const seconds = Math.max(0.004, (event.timeStamp - now.time) / 1000);
    motion.turn += turn;
    // Smooth the speed, so that letting go feels the same on every device.
    motion.speed += (turn / seconds - motion.speed) * 0.35;
    now.last = event.clientX;
    now.time = event.timeStamp;
    motion.redraw?.();
  }

  function onRelease(event: PointerEvent<HTMLButtonElement>) {
    // Holding the island still before letting go must not throw it.
    if (event.timeStamp - press.current.time > 80) motion.speed = 0;
    motion.speed = Math.min(9, Math.max(-9, motion.speed));
    motion.dragging = false;
  }

  return (
    <li
      className={focused ? "focused" : undefined}
      style={toScreen(spot, aspect)}
    >
      <button
        ref={button}
        aria-pressed={focused}
        onClick={(event) => {
          event.stopPropagation();
          if (press.current.moved && event.detail > 0) return;
          onSelect();
        }}
        onPointerEnter={(event) => {
          motion.hovered = event.pointerType === "mouse";
        }}
        onPointerLeave={() => {
          motion.hovered = false;
        }}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onRelease}
        onPointerCancel={onRelease}
      >
        <img
          className={drawn ? "drawn" : undefined}
          src={biome.still}
          alt=""
          draggable={false}
        />
        <span>{biome.name}</span>
      </button>
    </li>
  );
}
