import alpine from "../assets/islands/alpine.webp";
import caldera from "../assets/islands/caldera.webp";
import citadel from "../assets/islands/citadel.webp";
import gloom from "../assets/islands/gloom.webp";
import kiln from "../assets/islands/kiln.webp";
import mesa from "../assets/islands/mesa.webp";
import roots from "../assets/islands/roots.webp";
import shore from "../assets/islands/shore.webp";
import tropics from "../assets/islands/tropics.webp";
import alpineModel from "../assets/models/alpine.glb?url";
import calderaModel from "../assets/models/caldera.glb?url";
import citadelModel from "../assets/models/citadel.glb?url";
import gloomModel from "../assets/models/gloom.glb?url";
import kilnModel from "../assets/models/kiln.glb?url";
import mesaModel from "../assets/models/mesa.glb?url";
import rootsModel from "../assets/models/roots.glb?url";
import shoreModel from "../assets/models/shore.glb?url";
import tropicsModel from "../assets/models/tropics.glb?url";
import type { MapKey } from "./rotation";

/** Sky colors from top to horizon, then the mountain silhouette. */
export type Sky = readonly [
  top: string,
  middle: string,
  horizon: string,
  mountain: string,
];

/** Moving details that the scene adds around a model. */
export type Effects = {
  /** Small things in the air. */
  motes?: { kind: "spores" | "snow" | "embers"; color: string };
  /** Color of the birds that circle the island. */
  birds?: string;
  /** Color of the low mist. */
  mist?: string;
  /** Burning spots: x, y, z and size. */
  flames?: readonly (readonly [number, number, number, number])[];
};

export type Biome = {
  name: string;
  model: string;
  /** Shown until the model is ready, or when the browser cannot draw it. */
  still: string;
  /** The angle that shows the best side first, in radians. */
  facing?: number;
  /** Open in front: swing from side to side instead of turning around. */
  cutaway?: boolean;
  effects?: Effects;
  sky: Sky;
};

export const sunset: Sky = ["#4b2f8f", "#b45fa8", "#ff9f8a", "#7d3f8c"];

export const biomes: Record<MapKey, Biome> = {
  SHORE: {
    name: "Shore",
    model: shoreModel,
    still: shore,
    effects: { birds: "#fdf6e9" },
    sky: ["#1b5d78", "#4fa79f", "#f3cf9a", "#2f7f86"],
  },
  TROPICS: {
    name: "Tropics",
    model: tropicsModel,
    still: tropics,
    facing: 0.2,
    sky: ["#12403f", "#2f7a5c", "#b5d69a", "#1f5a4c"],
  },
  ROOTS: {
    name: "Roots",
    model: rootsModel,
    still: roots,
    facing: 1.6,
    effects: { motes: { kind: "spores", color: "#ffe9a3" } },
    sky: ["#3d2a6b", "#8a64b4", "#e9b9dc", "#5c3f8a"],
  },
  ALPINE: {
    name: "Alpine",
    model: alpineModel,
    still: alpine,
    facing: 0.3,
    effects: { motes: { kind: "snow", color: "#ffffff" } },
    sky: ["#1f5f7d", "#5fb0b8", "#dcf0e4", "#3b8796"],
  },
  MESA: {
    name: "Mesa",
    model: mesaModel,
    still: mesa,
    facing: 0.3,
    sky: ["#a4562f", "#dd9a45", "#fbe08e", "#b96c35"],
  },
  CALDERA: {
    name: "Caldera",
    model: calderaModel,
    still: caldera,
    facing: 0.2,
    effects: {
      flames: [
        [-0.72, 0.62, 0.4, 0.5],
        [0.6, 0.72, -0.52, 0.55],
        [0.34, 0.5, 0.52, 0.42],
      ],
    },
    sky: ["#54152c", "#b8322c", "#ff9a4d", "#7a1e2c"],
  },
  GLOOM: {
    name: "Gloom",
    model: gloomModel,
    still: gloom,
    facing: 0.3,
    effects: {
      motes: { kind: "snow", color: "#ffb8de" },
      birds: "#1d1838",
      mist: "#c9bdf5",
    },
    sky: ["#34357f", "#7472c8", "#cbb8ee", "#4d4c9f"],
  },
  KILN: {
    name: "The Kiln",
    model: kilnModel,
    still: kiln,
    facing: 0.1,
    cutaway: true,
    effects: { motes: { kind: "embers", color: "#ffa040" } },
    sky: ["#260d1c", "#6e1f22", "#d8562f", "#401320"],
  },
  CITADEL: {
    name: "Citadel",
    model: citadelModel,
    still: citadel,
    facing: 0.1,
    cutaway: true,
    sky: ["#17233a", "#3f5470", "#cf8a5c", "#26344f"],
  },
};
