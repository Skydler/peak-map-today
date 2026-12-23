import { useMemo } from "react";
import { CircleGeometry, Color, DoubleSide, ShaderMaterial } from "three";
import { noise } from "./glsl";
import { uniforms } from "./materials";

const LAYERS = [0.1, 0.17, 0.24, 0.31, 0.38, 0.45, 0.52];
const disc = new CircleGeometry(1.5, 40).rotateX(-Math.PI / 2);

const vertexShader = /* glsl */ `
  varying vec2 vPlace;
  void main() {
    vPlace = position.xz;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform float uTime;
  uniform vec3 uColor;
  uniform float uSeed;
  varying vec2 vPlace;
  ${noise}
  void main() {
    vec2 drift = vec2(uTime * 0.05, uSeed * 3.7 + uTime * 0.02);
    float puff = smoothstep(0.34, 0.72, fbm(vPlace * 1.7 + drift));
    float edge = 1.0 - smoothstep(0.75, 1.48, length(vPlace));
    gl_FragColor = vec4(uColor, puff * edge * mix(0.42, 0.14, uSeed));
    #include <colorspace_fragment>
  }
`;

/** Thin sheets of fog between the trees. */
export default function Mist({ color }: { color: string }) {
  const sheets = useMemo(
    () =>
      LAYERS.map(
        (_, i) =>
          new ShaderMaterial({
            vertexShader,
            fragmentShader,
            uniforms: {
              uTime: uniforms.uTime,
              uColor: { value: new Color(color) },
              uSeed: { value: i / (LAYERS.length - 1) },
            },
            side: DoubleSide,
            transparent: true,
            depthWrite: false,
          }),
      ),
    [color],
  );
  return sheets.map((material, i) => (
    <mesh
      key={LAYERS[i]}
      geometry={disc}
      material={material}
      position-y={LAYERS[i]}
      renderOrder={1}
    />
  ));
}
