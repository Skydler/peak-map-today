import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { MathUtils, PlaneGeometry, ShaderMaterial, type Group } from "three";
import fire from "../assets/models/campfire.glb?url";
import { CAMERA_DISTANCE, VIEW_HEIGHT, type Spot } from "../lib/layout";
import Flame from "./Flame";
import { noise } from "./glsl";
import { uniforms } from "./materials";
import Model from "./Model";

/** The campsite rises into view from below the screen. */
const START_Y = -9;
/** The fire never rests lower than this in the overview. */
const FIRE_LOWEST = -4.45;
/** Where the smoke leaves the flame, above the origin of the campsite. */
const FLAME_TIP = 1.18;
const SMOKE_DEPTH = -5;
const SMOKE_HEIGHT = VIEW_HEIGHT * 1.25;

// The foot of the plane is at its origin, so the smoke starts there.
const plane = new PlaneGeometry(1, 1).translate(0, 0.5, 0);

const vertexShader = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform float uTime;
  uniform vec3 uHaze;
  uniform float uStrength;
  varying vec2 vUv;
  ${noise}
  void main() {
    vec2 p = vec2((vUv.x - 0.5) * 2.0, vUv.y);
    float rise = p.y * 2.6 - uTime * 0.075;
    // No drift at the foot: the smoke always leaves from the flame.
    float drift = (fbm(vec2(1.7, rise)) - 0.5) * 1.1 * p.y;
    float center = -0.42 * p.y * p.y + drift;
    float width = 0.022 + 0.34 * pow(p.y, 0.9);
    float across = (p.x - center) / width;
    float folds = fbm(vec2(across * 1.3 + sin(rise * 3.0), rise * 2.4));
    float edge = abs(across) + (folds - 0.5) * 0.9;
    float shape = 1.0 - smoothstep(0.5, 1.0, edge);
    // Darker folds give the smoke the soft volume it had on the first site.
    float shade = smoothstep(0.3, 0.75, folds);
    vec3 color = mix(uHaze * 0.4, uHaze * 0.9, shade);
    float alpha = shape * mix(0.6, 0.26, shade);
    alpha *= smoothstep(0.0, 0.03, p.y) * (1.0 - smoothstep(0.55, 1.0, p.y));
    gl_FragColor = vec4(color, alpha * uStrength);
    #include <colorspace_fragment>
  }
`;

export default function Campfire({
  spot,
  still,
}: {
  spot: Spot;
  still: boolean;
}) {
  const place = useRef<Group>(null);
  const smoke = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader,
        fragmentShader,
        uniforms: {
          uTime: uniforms.uTime,
          uHaze: uniforms.uHaze,
          uStrength: { value: 1 },
        },
        transparent: true,
        depthWrite: false,
      }),
    [],
  );

  // The smoke is far behind the islands. Perspective pulls distant things to the
  // middle of the screen, so move it out until it lines up with the flame.
  const depth = (CAMERA_DISTANCE - SMOKE_DEPTH) / CAMERA_DISTANCE;
  const restY = Math.max(spot.y, FIRE_LOWEST);

  useFrame((_, delta) => {
    const group = place.current;
    if (!group) return;
    group.position.y = still
      ? spot.y
      : MathUtils.damp(group.position.y, spot.y, 4, Math.min(delta, 0.05));
    // The smoke fades when the fire leaves, so it never covers a biome name.
    smoke.uniforms.uStrength.value = MathUtils.smoothstep(
      group.position.y,
      FIRE_LOWEST - 1.2,
      FIRE_LOWEST,
    );
  });

  return (
    <>
      <mesh
        geometry={plane}
        material={smoke}
        position={[
          spot.x * depth,
          (restY + FLAME_TIP * spot.scale) * depth,
          SMOKE_DEPTH,
        ]}
        scale={[SMOKE_HEIGHT * (0.45 + 0.6 * spot.scale), SMOKE_HEIGHT, 1]}
        renderOrder={-1}
      />
      <group
        ref={place}
        position-x={spot.x}
        position-y={START_Y}
        rotation-x={0.12}
        scale={spot.scale}
      >
        <Model url={fire} />
        <Flame position={[0, -0.02, 0.1]} size={1.4} />
        <pointLight
          color="#ff8a3c"
          intensity={5}
          distance={4}
          position={[0, 0.7, 0.4]}
        />
      </group>
    </>
  );
}
