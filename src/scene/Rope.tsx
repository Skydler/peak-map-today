import { useFrame } from "@react-three/fiber";
import { useMemo } from "react";
import {
  CatmullRomCurve3,
  ShaderMaterial,
  TubeGeometry,
  Vector3,
  type Vector3 as Vector,
} from "three";

export type Anchor = { position: Vector; scale: number };

// A straight tube from 0 to 1. The shader hangs it between two islands.
const geometry = new TubeGeometry(
  new CatmullRomCurve3([new Vector3(0, 0, 0), new Vector3(1, 0, 0)]),
  48,
  0.034,
  7,
);

const vertexShader = /* glsl */ `
  uniform vec3 uFrom;
  uniform vec3 uTo;
  uniform float uSag;
  uniform float uThickness;
  varying vec2 vUv;
  varying float vLight;
  void main() {
    vUv = uv;
    float t = position.x;
    vec3 center = mix(uFrom, uTo, t);
    center.y -= uSag * 4.0 * t * (1.0 - t);
    vec3 along = normalize(uTo - uFrom + vec3(0.0, uSag * 4.0 * (2.0 * t - 1.0), 0.0));
    vec3 side = normalize(cross(along, vec3(0.0, 0.0, 1.0)));
    vec3 front = cross(side, along);
    vec3 offset = side * position.y + front * position.z;
    vLight = normalize(offset).y * 0.5 + 0.5;
    gl_Position = projectionMatrix * viewMatrix * vec4(center + offset * uThickness, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform float uLength;
  varying vec2 vUv;
  varying float vLight;
  void main() {
    float twist = fract(vUv.x * uLength * 7.0 + vUv.y);
    vec3 color = mix(vec3(0.34, 0.15, 0.1), vec3(0.93, 0.66, 0.36), smoothstep(0.0, 0.35, twist) * (0.35 + 0.65 * vLight));
    gl_FragColor = vec4(color, 1.0);
    #include <colorspace_fragment>
  }
`;

export default function Rope({ from, to }: { from: Anchor; to: Anchor }) {
  const material = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader,
        fragmentShader,
        uniforms: {
          uFrom: { value: new Vector3() },
          uTo: { value: new Vector3() },
          uSag: { value: 0 },
          uThickness: { value: 1 },
          uLength: { value: 1 },
        },
      }),
    [],
  );

  useFrame(() => {
    const { uFrom, uTo, uSag, uThickness, uLength } = material.uniforms;
    const a = uFrom.value as Vector3;
    const b = uTo.value as Vector3;
    // Both ends stay inside the rock, so the islands can turn freely.
    a.copy(from.position).y -= 0.3 * from.scale;
    b.copy(to.position).y -= 0.3 * to.scale;
    const length = a.distanceTo(b);
    uSag.value = length * 0.13;
    uLength.value = length;
    uThickness.value = Math.min(1.2, (from.scale + to.scale) / 2);
  });

  return <mesh geometry={geometry} material={material} frustumCulled={false} />;
}
