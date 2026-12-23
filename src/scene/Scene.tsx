import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Suspense, useEffect, useMemo } from "react";
import { Color, MathUtils, Vector3 } from "three";
import type { Biome, Sky } from "../lib/biomes";
import {
  CAMERA_DISTANCE,
  CAMERA_FOV,
  VIEW_HEIGHT,
  type Layout,
} from "../lib/layout";
import Campfire from "./Campfire";
import Island from "./Island";
import { uniforms } from "./materials";
import type { Motion } from "./motion";
import Rope, { type Anchor } from "./Rope";

type SceneProps = {
  biomes: Biome[];
  layout: Layout;
  motions: Motion[];
  sky: Sky;
  still: boolean;
  onReady: (index: number) => void;
};

export default function Scene(props: SceneProps) {
  return (
    <Canvas
      flat
      shadows="percentage"
      dpr={[1, 2]}
      frameloop={props.still ? "demand" : "always"}
      camera={{
        fov: CAMERA_FOV,
        position: [0, 0, CAMERA_DISTANCE],
        near: 5,
        far: 60,
      }}
    >
      <World {...props} />
    </Canvas>
  );
}

function World({ biomes, layout, motions, sky, still, onReady }: SceneProps) {
  const invalidate = useThree((state) => state.invalidate);
  useEffect(() => {
    for (const motion of motions) motion.redraw = () => invalidate();
  }, [motions, invalidate]);

  const anchors = useMemo(
    () =>
      layout.route.map(
        (spot): Anchor => ({
          position: new Vector3(spot.x, spot.y, spot.z),
          scale: spot.scale,
        }),
      ),
    // Islands move their own anchor. Only a new route needs new ones.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [layout.route.length],
  );

  return (
    <>
      <Lights sky={sky} still={still} />
      <Suspense>
        <Campfire spot={layout.fire} still={still} />
      </Suspense>
      {biomes.map(
        ({ name, model, facing = 0, cutaway = false, effects = {} }, i) => (
          <Suspense key={name}>
            <Island
              model={model}
              facing={facing}
              cutaway={cutaway}
              effects={effects}
              index={i}
              spot={layout.route[i]}
              motion={motions[i]}
              anchor={anchors[i]}
              still={still}
              onReady={onReady}
            />
          </Suspense>
        ),
      )}
      {anchors.slice(1).map((anchor, i) => (
        <Rope key={i} from={anchors[i]} to={anchor} />
      ))}
    </>
  );
}

function Lights({ sky, still }: { sky: Sky; still: boolean }) {
  const aspect = useThree(({ size }) => size.width / size.height);
  const target = useMemo(
    () => ({ haze: new Color(sky[1]), rim: new Color(sky[2]) }),
    [sky],
  );
  useFrame((_, delta) => {
    if (!still) uniforms.uTime.value += Math.min(delta, 0.05);
    const blend = still ? 1 : 1 - Math.exp(-3 * delta);
    uniforms.uHaze.value.lerp(target.haze, blend);
    uniforms.uRim.value.lerp(target.rim, blend);
  });

  const half = MathUtils.clamp((VIEW_HEIGHT * aspect) / 2, 5, 11) + 1;
  return (
    <>
      <hemisphereLight args={["#c4b4ff", "#8a4c62", 1.75]} />
      <directionalLight
        key={half}
        castShadow
        color="#ffe0b5"
        intensity={4.3}
        position={[-8, 11, 10]}
        shadow-mapSize={[4096, 4096]}
        shadow-normalBias={0.025}
      >
        <orthographicCamera
          attach="shadow-camera"
          args={[-half, half, 8, -8, 0.1, 40]}
        />
      </directionalLight>
    </>
  );
}
