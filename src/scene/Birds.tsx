import { useMemo } from "react";
import {
  BufferAttribute,
  BufferGeometry,
  Color,
  DoubleSide,
  ShaderMaterial,
} from "three";
import { uniforms } from "./materials";

const COUNT = 7;

// One bird from above: a slim body and two bent wings. x is the wing span.
const outline = [
  [0, 0, 0.07], [-0.012, 0, 0], [0.012, 0, 0],
  [0, 0, -0.06], [0.012, 0, 0], [-0.012, 0, 0],
  [0.006, 0, 0.03], [0.006, 0, -0.022], [0.07, 0, 0.016],
  [0.006, 0, -0.022], [0.07, 0, -0.02], [0.07, 0, 0.016],
  [0.07, 0, 0.016], [0.07, 0, -0.02], [0.15, 0, -0.035],
]; // prettier-ignore

const vertexShader = /* glsl */ `
  uniform float uTime;
  attribute float bird;
  void main() {
    float seed = fract(bird * 0.618);
    // Flap for a while, then glide.
    float effort = smoothstep(-0.2, 0.5, sin(uTime * 0.7 + bird * 2.1));
    float beat = sin(uTime * (9.0 + seed * 3.0) + bird) * effort + 0.25;
    vec3 p = position;
    p.y += abs(p.x) * beat * 0.85;
    float angle = -uTime * (0.28 + seed * 0.16) + bird * 0.9;
    float radius = 0.85 + seed * 0.55;
    // Turn along the circle and bank into it.
    p.y += p.x * 0.3;
    float c = cos(angle), s = sin(angle);
    vec3 world = vec3(c * p.x + s * p.z, p.y, s * p.x - c * p.z);
    world += vec3(c * radius, 1.15 + seed * 0.75 + sin(uTime * 0.6 + bird) * 0.06, s * radius);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(world, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform vec3 uColor;
  void main() {
    gl_FragColor = vec4(uColor, 1.0);
    #include <colorspace_fragment>
  }
`;

export default function Birds({ color }: { color: string }) {
  const [geometry, material] = useMemo(() => {
    const wings = outline.slice(6).map(([x, y, z]) => [-x, y, z]);
    const shape = [...outline, ...wings];
    const positions = Array.from({ length: COUNT }, () => shape).flat(2);
    const birds = Array.from({ length: COUNT }, (_, i) =>
      shape.map(() => i),
    ).flat();
    const geometry = new BufferGeometry()
      .setAttribute(
        "position",
        new BufferAttribute(new Float32Array(positions), 3),
      )
      .setAttribute("bird", new BufferAttribute(new Float32Array(birds), 1));
    const material = new ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        uTime: uniforms.uTime,
        uColor: { value: new Color(color) },
      },
      side: DoubleSide,
    });
    return [geometry, material];
  }, [color]);

  return <mesh geometry={geometry} material={material} frustumCulled={false} />;
}
