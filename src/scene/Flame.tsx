import { PlaneGeometry, ShaderMaterial } from "three";
import { noise } from "./glsl";
import { uniforms } from "./materials";

const plane = new PlaneGeometry(1, 1).translate(0, 0.5, 0);

const material = new ShaderMaterial({
  uniforms: { uTime: uniforms.uTime },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      // Always face the camera, also on an island that turns.
      vec4 foot = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
      vec2 size = vec2(length(modelViewMatrix[0].xyz), length(modelViewMatrix[1].xyz));
      gl_Position = projectionMatrix * (foot + vec4(position.xy * size, 0.0, 0.0));
    }
  `,
  // Four flat colors with licking edges, like a painted flame.
  fragmentShader: /* glsl */ `
    uniform float uTime;
    varying vec2 vUv;
    ${noise}
    void main() {
      vec2 p = vec2((vUv.x - 0.5) * 2.0, vUv.y);
      float lick = fbm(vec2(p.x * 2.2, p.y * 2.4 - uTime * 1.7)) - 0.5;
      p.x += lick * 0.75 * p.y + sin(uTime * 2.3 + p.y * 4.0) * 0.07 * p.y;
      float body = 0.62 * pow(max(0.0, 1.0 - p.y), 0.75) * smoothstep(-0.12, 0.2, p.y);
      float heat = body - abs(p.x) + lick * 0.38 * p.y;
      // Close the tip before it reaches the top of the plane.
      heat -= smoothstep(0.82, 0.98, p.y) * 0.5;
      if (heat < 0.0) discard;
      vec3 color = vec3(0.93, 0.16, 0.05);
      color = mix(color, vec3(1.0, 0.38, 0.04), step(0.1, heat));
      color = mix(color, vec3(1.0, 0.72, 0.16), step(0.24, heat));
      color = mix(color, vec3(1.0, 0.95, 0.66), step(0.4, heat));
      gl_FragColor = vec4(color, 1.0);
      #include <colorspace_fragment>
    }
  `,
});

type FlameProps = { position: [number, number, number]; size: number };

export default function Flame({ position, size }: FlameProps) {
  return (
    <mesh
      geometry={plane}
      material={material}
      position={position}
      scale={[size * 0.76, size, 1]}
    />
  );
}
