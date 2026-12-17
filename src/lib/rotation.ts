// PEAK Wiki contributors, CC BY-SA 4.0. Biome names only; variants omitted.
// https://peak.wiki.gg/wiki/MediaWiki:Maps.json?oldid=12184
// Each route is named for the three variable biomes after Shore.
const TAC = ["SHORE", "TROPICS", "ALPINE", "CALDERA", "KILN"] as const;
const TAG = ["SHORE", "TROPICS", "ALPINE", "GLOOM", "CITADEL"] as const;
const TMC = ["SHORE", "TROPICS", "MESA", "CALDERA", "KILN"] as const;
const TMG = ["SHORE", "TROPICS", "MESA", "GLOOM", "CITADEL"] as const;
const RAC = ["SHORE", "ROOTS", "ALPINE", "CALDERA", "KILN"] as const;
const RAG = ["SHORE", "ROOTS", "ALPINE", "GLOOM", "CITADEL"] as const;
const RMC = ["SHORE", "ROOTS", "MESA", "CALDERA", "KILN"] as const;
const RMG = ["SHORE", "ROOTS", "MESA", "GLOOM", "CITADEL"] as const;

const rotation = [
  TAC, RMG, TMC, RAG, RMC, TAG, RAC, TMG, TAC, RMG, TAC, RMG, RAC,
  TMG, RMC, TAG, TMC, RMG, TAC, TMG, RMC, TAG, TAC, RMG, TAC, TMG,
  RAC, TAG, RMC, TMG, TAC, RMG, TAC, TMG, RAC, RAG, TMC, RMG, TAC,
  RAG, TMC, TAG, RMC, TAG, RAC, TMG, RMC, RAG, TAC, TMG, RMC, TAG,
  TMC, RMG, TAC, TAG, RMC, TAG, RMC, TMG, TAC, RAG, TMC, RAG, RMC,
  TMG, TAC, RAG, RMC, TAG, TMC, RAG, RMC, TAG, TAC, RMG, RAC, TMG,
  RAC, TMG, TAC, RMG, TMC, TAG, RMC, RMG, TAC, TMG, RMC, TAG, RMC,
  RAG, TMC, TAG, RAC, RMG, TAC, RMG, TMC, TAG, RMC, RAG, TAC, RMG,
  RMC, TAG, TMC, RMG, TAC, RMG, RAC, TAG, TMC, RMG, RAC, TMG, RMC,
  RAG, TMC, RAG, RMC, TAG, RMC, TMG, TAC, RAG, TMC, RMG, RAC, TAG,
  TMC, RMG, TAC, RAG, RMC, TAG, TAC, RMG, TAC, RAG, RMC, TMG, TAC,
  RAG, RMC, TAG, RAC, RMG, TAC, RMG, RAC, TAG, RMC, TMG, TAC, RAG,
  RMC, TAG, TAC, RMG, TAC, RAG, TMC, TMG, RAC, RMG, TMC, RAG, RAC,
  TMG, RMC, RAG, TAC, RMG, RAC, TMG, RMC, TAG, RAC, RMG, TMC, RAG,
  RAC, TMG, TMC, RAG, RMC, TAG, TAC, RMG, TAC, RMG, RMC, TAG, RAC,
  TMG, RAC, TAG, RMC, TAG, TMC, RMG, RAC, TAG, TMC, RAG, RMC, TAG,
];

export type MapKey = (typeof rotation)[number][number];

// Day zero in the wiki's schedule: https://peak.wiki.gg/wiki/MediaWiki:Common.js?oldid=12350
const start = Date.parse("2026-08-04T17:00:00Z");
const dayMs = 24 * 60 * 60 * 1000;

export function getRotation(now: number) {
  const day = Math.floor((now - start) / dayMs);
  const index = ((day % rotation.length) + rotation.length) % rotation.length;
  return {
    maps: rotation[index],
    nextReset: start + (day + 1) * dayMs,
  };
}
