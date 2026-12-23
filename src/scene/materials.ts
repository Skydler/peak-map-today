import {
  Color,
  DoubleSide,
  FrontSide,
  MeshLambertMaterial,
  ShaderMaterial,
  type Material,
} from "three";
import { noise } from "./glsl";

/** Shared by every material, so one update per frame moves the whole scene. */
export const uniforms = {
  uTime: { value: 0 },
  uRim: { value: new Color("#ffb7a0") },
  uHaze: { value: new Color("#b45fa8") },
};

const sway = /* glsl */ `
    float gust = sin(uTime * 1.3 + position.x * 2.4 + position.z * 1.7);
    float flutter = sin(uTime * 3.9 + position.x * 21.0 + position.y * 17.0);
    transformed.x += (gust * 0.014 + flutter * 0.004) * smoothstep(0.0, 1.2, position.y);
    transformed.y += flutter * 0.0035;`;

const movement = {
  solid: "",
  leaf: sway,
  petal: sway,
  glow: "",
  water: /* glsl */ `
    float angle = atan(position.z, position.x);
    transformed.y += sin(uTime * 1.4 + angle * 5.0) * 0.012
      + sin(uTime * 2.1 - length(position.xz) * 11.0) * 0.008;`,
};

const surface = {
  solid: "",
  leaf: "",
  petal: "",
  // Hot colors shine without light, and breathe slowly.
  glow: /* glsl */ `
    float heat = smoothstep(0.2, 0.55, vColor.r);
    float breath = 1.05 + 0.25 * sin(uTime * 1.5 + (vLocal.x + vLocal.y + vLocal.z) * 5.0);
    outgoingLight = mix(outgoingLight, vColor.rgb * breath, heat);`,
  // Light bands that roll toward the beach.
  water: /* glsl */ `
    float ring = length(vLocal.xz) + sin(atan(vLocal.z, vLocal.x) * 7.0) * 0.03;
    float swell = sin(ring * 30.0 + uTime * 1.5) * sin(atan(vLocal.z, vLocal.x) * 4.0 + uTime * 0.35);
    outgoingLight += vec3(0.75, 1.0, 0.9) * smoothstep(0.72, 0.95, swell) * 0.2;`,
};

type LitLayer = keyof typeof movement;

function createMaterial(layer: LitLayer) {
  // On thin leaves a full rim light looks like dust.
  const thin = layer === "leaf" || layer === "petal";
  const rim = thin ? 0.08 : 0.3;
  const material = new MeshLambertMaterial({
    vertexColors: true,
    side: thin ? DoubleSide : FrontSide,
  });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        "#include <common>\nuniform float uTime;\nvarying vec3 vLocal;",
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>\nvLocal = position;${movement[layer]}`,
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        "#include <common>\nuniform float uTime;\nuniform vec3 uRim;\nuniform vec3 uHaze;\nvarying vec3 vLocal;",
      )
      .replace(
        "#include <opaque_fragment>",
        /* glsl */ `${surface[layer]}
        float facing = saturate(dot(normal, normalize(vViewPosition)));
        outgoingLight += uRim * pow(1.0 - facing, 3.0) * ${rim};
        // The broken underside fades into the sky, like the fog in the game.
        outgoingLight = mix(outgoingLight, uHaze, smoothstep(-0.15, -1.35, vLocal.y) * 0.62);
        #include <opaque_fragment>`,
      );
  };
  if (layer === "petal") softenNormals(material);
  material.customProgramCacheKey = () => layer;
  return material;
}

/** Point the petals mostly up, so that a crown is lit as one soft shape. */
function softenNormals(material: Material) {
  const compile = material.onBeforeCompile;
  material.onBeforeCompile = (shader, renderer) => {
    compile.call(material, shader, renderer);
    shader.vertexShader = shader.vertexShader.replace(
      "#include <beginnormal_vertex>",
      "vec3 objectNormal = normalize(mix(normal, vec3(0.0, 1.0, 0.0), 0.8));",
    );
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <normal_fragment_begin>",
      "#include <normal_fragment_begin>\nnormal = normalize(vNormal);",
    );
  };
}

const lava = new ShaderMaterial({
  side: DoubleSide,
  uniforms,
  vertexShader: /* glsl */ `
    varying vec3 vLocal;
    varying float vUp;
    void main() {
      vLocal = position;
      vUp = abs(normal.y);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform vec3 uHaze;
    varying vec3 vLocal;
    varying float vUp;
    ${noise}
    float flow(vec2 p) {
      vec2 bend = vec2(fbm(p + uTime * 0.05), fbm(p + 5.2 - uTime * 0.04));
      return fbm(p + bend * 1.8);
    }
    void main() {
      float lake = flow(vLocal.xz * 2.6 + vec2(uTime * 0.03, 0.0));
      // Falls run down, in long vertical streaks.
      vec2 streak = vec2(atan(vLocal.x, vLocal.z) * 11.0, vLocal.y * 1.7 + uTime * 0.42);
      float heat = mix(flow(streak) + 0.06, lake, smoothstep(0.35, 0.75, vUp));
      vec3 color = vec3(0.52, 0.03, 0.02);
      color = mix(color, vec3(1.0, 0.13, 0.01), smoothstep(0.33, 0.41, heat));
      color = mix(color, vec3(1.0, 0.42, 0.03), smoothstep(0.46, 0.52, heat));
      color = mix(color, vec3(1.0, 0.86, 0.35), smoothstep(0.58, 0.64, heat));
      color = mix(color, uHaze, smoothstep(-0.5, -1.3, vLocal.y) * 0.5);
      gl_FragColor = vec4(color, 1.0);
      #include <colorspace_fragment>
    }
  `,
});

export const materials = {
  solid: createMaterial("solid"),
  leaf: createMaterial("leaf"),
  petal: createMaterial("petal"),
  water: createMaterial("water"),
  glow: createMaterial("glow"),
  lava,
};

export type Layer = keyof typeof materials;
