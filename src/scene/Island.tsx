import { useFrame } from "@react-three/fiber";
import { useEffect, useRef } from "react";
import { MathUtils, type Group } from "three";
import type { Effects } from "../lib/biomes";
import { ISLAND_TILT, VIEW_HEIGHT, type Spot } from "../lib/layout";
import Model from "./Model";
import Birds from "./Birds";
import Flame from "./Flame";
import Mist from "./Mist";
import Motes from "./Motes";
import type { Motion } from "./motion";
import type { Anchor } from "./Rope";

const { damp } = MathUtils;
const REST_SPEED = 0.16;

type IslandProps = {
  model: string;
  facing: number;
  cutaway: boolean;
  effects: Effects;
  index: number;
  spot: Spot;
  motion: Motion;
  anchor: Anchor;
  still: boolean;
  onReady: (index: number) => void;
};

export default function Island({
  model,
  facing,
  cutaway,
  effects,
  index,
  spot,
  motion,
  anchor,
  still,
  onReady,
}: IslandProps) {
  const place = useRef<Group>(null);
  const spin = useRef<Group>(null);
  const age = useRef(0);
  const idle = useRef(0);

  useEffect(() => onReady(index), [onReady, index]);

  useFrame((state, rawDelta) => {
    const group = place.current;
    const body = spin.current;
    if (!group || !body) return;
    // A background tab can report a very long frame.
    const delta = Math.min(rawDelta, 0.05);

    if (still) {
      group.position.set(spot.x, spot.y, spot.z);
      group.scale.setScalar(spot.scale);
      group.rotation.x = ISLAND_TILT;
      body.rotation.y = facing + motion.turn;
    } else {
      if (age.current === 0) {
        group.position.set(spot.x, spot.y - VIEW_HEIGHT, spot.z);
        group.scale.setScalar(spot.scale);
        group.rotation.x = ISLAND_TILT;
      }
      age.current += delta;
      // On page load the islands rise one after the other.
      const speed = age.current < index * 0.16 ? 0 : 3.6;
      const lift = motion.hovered ? 0.16 : 0;
      const bob = Math.sin(state.clock.elapsedTime * 0.8 + index * 1.9) * 0.06;
      group.position.x = damp(group.position.x, spot.x, speed, delta);
      group.position.y = damp(
        group.position.y,
        spot.y + (lift + bob) * spot.scale,
        speed,
        delta,
      );
      group.position.z = damp(group.position.z, spot.z, speed, delta);
      group.scale.setScalar(
        damp(
          group.scale.x,
          spot.scale * (motion.hovered && spot.scale < 1.3 ? 1.07 : 1),
          speed * 1.4,
          delta,
        ),
      );

      if (!motion.dragging) {
        idle.current += delta;
        motion.turn += motion.speed * delta;
        motion.speed = damp(motion.speed, 0, 1.9, delta);
      }
      const lean = motion.hovered && !motion.dragging ? 1 : 0;
      const rest = cutaway
        ? Math.sin(idle.current * 0.32) * 0.65
        : idle.current * REST_SPEED;
      body.rotation.y = facing + rest + motion.turn;
      group.rotation.x = damp(
        group.rotation.x,
        ISLAND_TILT + motion.y * 0.3 * lean,
        6,
        delta,
      );
      group.rotation.y = damp(
        group.rotation.y,
        motion.x * 0.7 * lean,
        6,
        delta,
      );
    }
    anchor.position.copy(group.position);
    anchor.scale = group.scale.x;
  });

  return (
    <group ref={place}>
      <group ref={spin}>
        <Model url={model} />
        {effects.motes && <Motes {...effects.motes} />}
        {effects.mist && <Mist color={effects.mist} />}
        {effects.flames?.map(([x, y, z, size]) => (
          <Flame key={x} position={[x, y, z]} size={size} />
        ))}
      </group>
      {effects.birds && <Birds color={effects.birds} />}
    </group>
  );
}
