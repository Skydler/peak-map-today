"""Mesa: layered sandstone towers, yellow dunes and plump cacti."""

import math

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector

SAND = rgb("#ffd85c")
SAND_LIGHT = rgb("#fff0a0")
SAND_DARK = rgb("#eab04a")
STONE = rgb("#bd5c2e")
STONE_LIGHT = rgb("#e8944e")
STONE_DARK = rgb("#5e2620")
CACTUS = rgb("#7cb84a")
CACTUS_LIGHT = rgb("#c4e07a")
CACTUS_DARK = rgb("#2f6f3f")
SPINE = rgb("#fffbe0")
BLOOM = rgb("#ff6f8a")


def build() -> Island:
    island = Island("mesa", seed=59)
    rand = island.random

    stones = [island.boulder((0, 0, -0.14), (1.22, 1.16, 0.36), 0.8, 30)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        x, y, _ = polar(angle, rand.uniform(0.44, 0.66))
        # The underside is layered like the towers.
        for layer in range(4):
            wide = 0.46 - layer * 0.075 + rand.uniform(-0.03, 0.03)
            z = -0.28 - layer * 0.14 - rand.uniform(0, 0.03)
            stones.append(
                island.boulder((x * (1 - layer * 0.1), y * (1 - layer * 0.1), z), (wide, wide, 0.1), 0.7, 14)
            )
    stones.append(island.boulder((0, 0, -0.82), (0.36, 0.34, 0.36)))
    for center, size in (
        ((0.1, 0.2, 0.06), (0.8, 0.7, 0.3)),
        ((-0.6, -0.4, 0.02), (0.5, 0.4, 0.2)),
        ((0.62, -0.36, 0.02), (0.46, 0.42, 0.22)),
    ):
        stones.append(island.boulder(center, size, 0.9, 28))
    # x, y, height, width at the foot, width at the top
    for x, y, height, foot, top in (
        (-0.12, 0.16, 1.02, 0.36, 0.33),
        (0.12, 0.3, 1.5, 0.26, 0.15),
        (-0.4, 0.36, 1.72, 0.21, 0.13),
        (0.56, 0.2, 1.16, 0.2, 0.13),
        (0.46, 0.5, 0.66, 0.25, 0.24),
        (-0.72, 0.1, 0.72, 0.17, 0.14),
        (-0.52, -0.42, 0.42, 0.19, 0.17),
        (0.82, -0.28, 0.4, 0.15, 0.12),
        (0.05, 0.82, 0.5, 0.18, 0.14),
        (-0.74, 0.6, 0.38, 0.17, 0.15),
    ):
        _tower(island, stones, x, y, height, foot, top)

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        band = math.sin(p.z * 46 + fbm(p, 1.4) * 5)
        stone = mix(STONE, STONE_LIGHT, smoothstep(0.0, 0.9, band) * 0.55)
        stone = mix(stone, STONE_DARK, smoothstep(0.1, 0.9, -band) * 0.5)
        stone = mix(stone, STONE_DARK, smoothstep(0.03, -0.12, curve) * 0.9)
        stone = mix(stone, STONE_LIGHT, smoothstep(0.08, 0.3, curve) * 0.6)
        stone = mix(stone, STONE_DARK, smoothstep(-0.3, -1.1, p.z) * 0.6)
        sand = mix(SAND, SAND_LIGHT, smoothstep(-0.2, 0.35, fbm(p, 1.8)))
        ripple = math.sin((p.x * 0.8 + p.y) * 42 + fbm(p, 2.5) * 5)
        sand = mix(sand, SAND_DARK, smoothstep(0.55, 1, ripple) * 0.4)
        cover = smoothstep(0.52, 0.64, n.z + grain * 0.2)
        return mix(stone, sand, cover if p.z > -0.08 else 0)

    island.terrain(stones, paint, triangles=21000, rough=0.008, smooth=1, voxel=0.018)

    for x, y, height, arms in (
        (0.16, -0.62, 0.56, 3),
        (-0.24, -0.78, 0.34, 2),
        (0.62, -0.6, 0.4, 2),
        (0.96, 0.16, 0.44, 2),
        (0.7, 0.72, 0.4, 2),
        (-0.3, 0.86, 0.44, 3),
        (-0.98, 0.3, 0.36, 1),
        (-0.88, -0.24, 0.44, 2),
    ):
        _cactus(island, x, y, height, arms)
    for i in range(15):
        spot = polar(i * 2.39996 + 0.5, 0.58 + (i % 5) * 0.105)
        _barrel(island, spot, rand.uniform(0.04, 0.075))
    return island


def _tower(
    island: Island, stones: list, x: float, y: float, height: float, foot: float, top: float
) -> None:
    """A stack of slabs. Uneven widths give the crooked outline."""
    rand = island.random
    z = 0.0
    while z < height:
        t = z / height
        wide = (foot + (top - foot) * t) * rand.uniform(0.7, 1.2)
        thick = rand.uniform(0.035, 0.08)
        center = (
            x + rand.uniform(-0.025, 0.025),
            y + rand.uniform(-0.025, 0.025),
            z + thick,
        )
        stones.append(
            island.boulder(center, (wide, wide * rand.uniform(0.85, 1.1), thick * 1.2), 0.5, 13)
        )
        z += thick * 1.45


def _skin(t: float, angle: float, p: Vector, ribs: int) -> Color:
    ridge = 0.5 + 0.5 * math.cos(angle * ribs)
    color = mix(CACTUS_DARK, CACTUS, smoothstep(0, 0.55, ridge))
    color = mix(color, CACTUS_LIGHT, smoothstep(0.55, 1, ridge) * 0.7)
    return mix(CACTUS_DARK, color, 0.6 + 0.4 * smoothstep(0, 0.3, t))


def _column(island: Island, path: list[Vector], width: float) -> None:
    """A ribbed stem with a round top and rows of spines."""
    ribs = 7

    def radius(t: float, angle: float) -> float:
        cap = math.sqrt(max(0.0, 1 - max(0, (t - 0.8) / 0.2) ** 2))
        return width * (0.04 + 0.96 * cap) * (1 + 0.13 * math.cos(angle * ribs))

    part = island.tube(path, radius, lambda t, a, p: _skin(t, a, p, ribs), sides=28)
    for ring in range(1, len(path) - 2, 2):
        for rib in range(ribs):
            index = ring * 28 + rib * 4
            _spine(island, part.verts[index], (part.verts[index] - path[ring]).normalized(), width * 0.42)


def _spine(island: Island, at: Vector, out: Vector, size: float) -> None:
    side = out.cross(UP).normalized()
    verts, faces = [], []
    for direction in (side + UP * 0.5, UP * 0.5 - side, -UP + side * 0.1):
        n = len(verts)
        tip = at + (direction * 0.7 + out * 0.6) * size
        verts += [at - side * size * 0.09, at + side * size * 0.09 + UP * size * 0.06, tip]
        faces.append((n, n + 1, n + 2))
    island.add(Part(verts, faces, [SPINE] * len(verts), "leaf", 0))


def _cactus(island: Island, x: float, y: float, height: float, arms: int) -> None:
    rand = island.random
    base = island.settle(x, y)
    width = height * 0.125 + 0.012
    _column(island, [base + UP * (height * t - 0.03) for t in steps(13)], width)
    turn = rand.uniform(0, math.tau)
    for i in range(arms):
        out = polar(turn + i * 2.5, 1)
        start = base + UP * height * rand.uniform(0.32, 0.52)
        reach, rise = width * 2.1, height * rand.uniform(0.26, 0.42)
        path = []
        for t in steps(12):
            bend = min(1, t / 0.45) * math.pi / 2
            path.append(
                start
                + out * reach * math.sin(bend)
                + UP * (reach * 0.5 * (1 - math.cos(bend)) + rise * max(0, (t - 0.45) / 0.55))
            )
        _column(island, path, width * 0.68)
    if arms > 1:
        verts, faces = island.boulder(base + UP * (height - 0.015), (0.03, 0.03, 0.024), 1, 12)
        island.flat(verts, faces, lambda p, n: BLOOM, occlusion=0)


def _barrel(island: Island, spot: Vector, size: float) -> None:
    try:
        base, normal = island.drop(spot.x, spot.y)
    except ValueError:
        return
    if normal.z < 0.8 or base.z > 0.4:
        return
    path = [base + UP * size * (1.9 * t - 0.25) for t in steps(9)]
    ribs = 9
    part = island.tube(
        path,
        lambda t, a: size * math.sqrt(max(0.01, 1 - (2 * t - 1) ** 2)) * (1 + 0.09 * math.cos(a * ribs)),
        lambda t, a, p: _skin(t, a, p, ribs),
        sides=27,
    )
    for ring in (4, 6):
        for rib in range(ribs):
            index = ring * 27 + rib * 3
            _spine(island, part.verts[index], (part.verts[index] - path[4]).normalized(), size * 0.36)
