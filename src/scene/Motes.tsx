import { useMemo } from "react";
import {
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  Color,
  NormalBlending,
  ShaderMaterial,
} from "three";
import type { Effects } from "../lib/biomes";
import { uniforms } from "./materials";

type Kind = NonNullable<Effects["motes"]>["kind"];

/** speed is in island heights per second; below zero falls. */
const kinds: Record<
  Kind,
  {
    count: number;
    speed: number;
    wander: number;
    size: number;
    bright: boolean;
  }
> = {
  spores: { count: 46, speed: 0.035, wander: 0.14, size: 0.05, bright: true },
  snow: { count: 90, speed: -0.07, wander: 0.16, size: 0.034, bright: false },
  embers: { count: 60, speed: 0.13, wander: 0.2, size: 0.042, bright: true },
};

const vertexShader = /* glsl */ `
  uniform float uTime;
  uniform float uSpeed;
  uniform float uWander;
  uniform float uSize;
  attribute float seed;
  varying float vGlow;
  void main() {
    // Travel up or down, wander sideways, then start again.
    float life = fract(seed * 7.31 + uTime * uSpeed * (0.7 + seed * 0.7));
    vec3 p = position;
    p.y = mix(0.0, 2.0, life);
    p.x += sin(uTime * 0.5 + seed * 40.0) * uWander;
    p.z += cos(uTime * 0.4 + seed * 60.0) * uWander;
    vGlow = sin(life * 3.1416) * (0.7 + 0.3 * sin(uTime * 2.0 + seed * 90.0));
    vec4 view = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * view;
    float size = length(modelViewMatrix[0].xyz) * uSize * (0.7 + 0.6 * seed);
    gl_PointSize = size * projectionMatrix[1][1] / -view.z * 900.0;
  }
`;

const fragmentShader = /* glsl */ `
  uniform vec3 uColor;
  varying float vGlow;
  void main() {
    float distance = length(gl_PointCoord - 0.5) * 2.0;
    float core = 1.0 - smoothstep(0.25, 0.45, distance);
    float halo = pow(max(0.0, 1.0 - distance), 2.0) * 0.5;
    gl_FragColor = vec4(uColor, (core + halo) * vGlow);
    #include <colorspace_fragment>
  }
`;

export default function Motes({ kind, color }: { kind: Kind; color: string }) {
  const [geometry, material] = useMemo(() => {
    const { count, speed, wander, size, bright } = kinds[kind];
    const positions = new Float32Array(count * 3);
    const seeds = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      const angle = i * 2.39996;
      const radius = 0.2 + 1.05 * Math.sqrt(i / count);
      positions.set(
        [Math.cos(angle) * radius, 0, Math.sin(angle) * radius],
        i * 3,
      );
      seeds[i] = (i * 0.618034) % 1;
    }
    const geometry = new BufferGeometry()
      .setAttribute("position", new BufferAttribute(positions, 3))
      .setAttribute("seed", new BufferAttribute(seeds, 1));
    const material = new ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        uTime: uniforms.uTime,
        uSpeed: { value: speed },
        uWander: { value: wander },
        uSize: { value: size },
        uColor: { value: new Color(color) },
      },
      transparent: true,
      depthWrite: false,
      blending: bright ? AdditiveBlending : NormalBlending,
    });
    return [geometry, material];
  }, [kind, color]);

  return (
    <points
      geometry={geometry}
      material={material}
      frustumCulled={false}
      renderOrder={2}
    />
  );
}
