"""Hot rock and lava, shared by Caldera and The Kiln."""

import math
from collections.abc import Callable

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep
from mathutils import Vector, noise

HOT = rgb("#ffb02e")
HOTTER = rgb("#ffd257")
EMBER = rgb("#ff5a1f")
CRUST = rgb("#3a1016")


def crack(p: Vector, frequency: float) -> float:
    """1 on the cracks between stone cells, 0 inside them."""
    warped = p * frequency + Vector((fbm(p, 6), fbm(p + UP, 6), 0)) * 0.35
    distances, _ = noise.voronoi(warped)
    return 1 - smoothstep(0.03, 0.17, distances[1] - distances[0])


def pool(
    island: Island, z: float, edge: Callable[[float], float], rings: int = 7, sides: int = 56
) -> None:
    """A disc of lava. edge returns its radius for every angle."""
    verts = [Vector((0, 0, z))]
    faces: list[tuple[int, ...]] = []
    for ring in range(1, rings + 1):
        for s in range(sides):
            angle = s / sides * math.tau
            verts.append(polar(angle, edge(angle) * ring / rings, z))
    for s in range(sides):
        faces.append((0, 1 + s, 1 + (s + 1) % sides))
    for ring in range(rings - 1):
        for s in range(sides):
            a = 1 + ring * sides + s
            b = 1 + ring * sides + (s + 1) % sides
            faces.append((a, a + sides, b + sides, b))
    island.add(Part(verts, faces, [EMBER] * len(verts), "lava", 0))


def fall(
    island: Island, angle: float, width: float, start: tuple[float, float], drop: float, reach: float
) -> None:
    """Lava that spills over the rim. start is its radius and height."""
    radius, z = start
    out, side = polar(angle, 1), polar(angle + math.pi / 2, 1)
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    rows, columns = 16, 7
    for row in range(rows):
        t = row / (rows - 1)
        # First over the rim, then straight down to a point.
        outward = radius - 0.3 + reach * min(1, t * 3.2) + 0.3 * min(1, t * 3.2)
        down = drop * max(0, t - 0.2) ** 1.25 / 0.8**1.25
        narrow = width * (1 - 0.8 * max(0, t - 0.35) / 0.65)
        for column in range(columns):
            across = column / (columns - 1) * 2 - 1
            bulge = 0.055 * (1 - across * across) * min(1, t * 4)
            wave = fbm(Vector((across, t * 2.5, angle)), 1.5) * 0.05
            verts.append(
                out * (outward + bulge) + side * (across * narrow + wave) + UP * (z - down)
            )
    for row in range(rows - 1):
        for column in range(columns - 1):
            a = row * columns + column
            faces.append((a, a + columns, a + columns + 1, a + 1))
    island.add(Part(verts, faces, [EMBER] * len(verts), "lava", 0))


def hot_rocks(island: Island, spots: list[tuple[Vector, float]]) -> None:
    """Boulders with glowing cracks."""
    stones = [
        island.boulder(center, (size, size * 0.9, size * 0.95), 0.9, 20) for center, size in spots
    ]

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        line = crack(p, 12)
        color = mix(CRUST, EMBER, smoothstep(0.1, 0.6, line))
        color = mix(color, HOT, smoothstep(0.5, 0.9, line))
        return mix(color, HOTTER, smoothstep(0.9, 1, line))

    island.terrain(
        stones, paint, triangles=900 * len(spots), voxel=0.012, rough=0.01, smooth=4,
        layer="glow", ground=False, occlusion=0,
    )
