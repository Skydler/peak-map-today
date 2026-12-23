"""Caldera: wavy rock columns that stand in a lake of lava."""

import math

from lib import Color, Island, fbm, mix, polar, rgb, smoothstep
from mathutils import Vector
from volcanic import EMBER, HOT, crack, fall, hot_rocks, pool

ROCK = rgb("#b4583c")
ROCK_DARK = rgb("#43181f")
ROCK_LIGHT = rgb("#e08a58")
CRUST = rgb("#5a4234")
LAKE = 0.02


def build() -> Island:
    island = Island("caldera", seed=67)
    rand = island.random

    stones = [island.boulder((0, 0, -0.3), (1.16, 1.1, 0.3), 0.7, 28)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.74), rand.uniform(-0.52, -0.4)),
                (0.43, 0.43, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0, 0, -0.88), (0.42, 0.42, 0.42)))

    # The rim, with gaps where the lava spills over.
    falls = (4.45, 0.35, 2.35)
    for i in range(26):
        angle = i / 26 * math.tau
        if any(abs(math.remainder(angle - f, math.tau)) < 0.2 for f in falls):
            continue
        size = rand.uniform(0.13, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.98, 1.07), rand.uniform(-0.04, 0.04)),
                (size, size, size * rand.uniform(0.9, 1.5)),
                0.8,
                16,
            )
        )
    # x, y, height, width
    for x, y, height, width in (
        (0.12, 0.2, 1.86, 0.25),
        (-0.44, 0.06, 1.34, 0.21),
        (0.56, -0.02, 1.0, 0.2),
        (-0.14, 0.62, 1.12, 0.2),
        (0.6, 0.52, 0.74, 0.18),
        (-0.7, 0.5, 0.7, 0.17),
        (-0.72, -0.4, 0.62, 0.17),
        (0.34, -0.52, 0.5, 0.17),
        (0.82, -0.44, 0.44, 0.13),
        (-0.18, -0.44, 0.3, 0.14),
    ):
        _column(island, stones, x, y, height, width)

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        rock = mix(ROCK, ROCK_DARK, smoothstep(-0.2, 0.4, fbm(p, 2.4)) * 0.6)
        rock = mix(rock, ROCK_DARK, smoothstep(0, -0.8, n.z) * 0.5)
        rock = mix(rock, ROCK_LIGHT, smoothstep(0.06, 0.26, curve) * 0.6)
        rock = mix(rock, ROCK_DARK, crack(p, 5) * 0.55)
        # Dark, flaky crust on every top.
        rock = mix(rock, CRUST, smoothstep(0.45, 0.62, n.z + grain * 0.6))
        rock = mix(rock, ROCK_DARK, smoothstep(-0.3, -1.1, p.z) * 0.6)
        # The lake lights the rock from below.
        inside = 1 - smoothstep(0.98, 1.12, math.hypot(p.x, p.y))
        if p.z < -0.12:
            inside = 0
        glow = (1 - smoothstep(LAKE, LAKE + 0.5, p.z)) * inside
        rock = mix(rock, EMBER, glow * 0.75)
        return mix(rock, HOT, (1 - smoothstep(LAKE, LAKE + 0.1, p.z)) * inside * 0.7)

    island.terrain(stones, paint, triangles=16000, rough=0.024, smooth=5)

    pool(island, LAKE, lambda a: 1.02 + 0.03 * math.sin(a * 5))
    for angle, width, drop in zip(falls, (0.17, 0.15, 0.14), (0.8, 0.7, 0.75), strict=True):
        fall(island, angle, width, (1.04, LAKE + 0.012), drop, 0.16)

    hot_rocks(
        island,
        [
            (Vector((0.1, -0.78, 0.04)), 0.12),
            (Vector((-0.46, -0.7, 0.03)), 0.09),
            (Vector((0.86, 0.1, 0.05)), 0.1),
            (Vector((0.24, 0.84, 0.05)), 0.11),
            (Vector((-0.86, 0.04, 0.05)), 0.11),
        ],
    )
    return island


def _column(
    island: Island, stones: list, x: float, y: float, height: float, width: float
) -> None:
    """Fat and thin stones in turn give the melted, wavy outline."""
    rand = island.random
    z, fat = -0.12, True
    sway = rand.uniform(0, math.tau)
    while z < height:
        t = max(0, z / height)
        wide = width * (1.25 - 0.4 * t + 0.5 * max(0, 0.25 - t) / 0.25)
        wide *= rand.uniform(1.0, 1.25) if fat else rand.uniform(0.62, 0.8)
        thick = rand.uniform(0.1, 0.19)
        # Lean to one side and then the other, like the towers in the game.
        shift = polar(sway + rand.uniform(-0.6, 0.6), 0.3 * width * (1 if fat else -0.6))
        stones.append(
            island.boulder(
                (x + shift.x, y + shift.y, z + thick * 0.6),
                (wide, wide * rand.uniform(0.85, 1.1), thick),
                0.75,
                18,
            )
        )
        z += thick * 1.05
        fat = not fat or rand.random() < 0.2
