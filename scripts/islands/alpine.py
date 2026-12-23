"""Alpine: a forest of tall teal ice spires over snow and small firs."""

import math

from lib import UP, Color, Island, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from shapes import skirts

SNOW = rgb("#fbf6e6")
SNOW_SHADE = rgb("#a9d3d3")
ICE = rgb("#6fb9bd")
ICE_LIGHT = rgb("#bfe9e0")
ICE_DARK = rgb("#1f6c80")
ROCK = rgb("#6d8d92")
ROCK_DARK = rgb("#2e4f60")
FIR = rgb("#2c5f66")
FIR_LIGHT = rgb("#5f9a94")
FIR_DARK = rgb("#173743")
BARK = rgb("#6d5348")


def build() -> Island:
    island = Island("alpine", seed=47)
    rand = island.random

    stones = [island.boulder((0, 0, -0.14), (1.2, 1.14, 0.36), 0.8, 28)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.74), rand.uniform(-0.42, -0.28)),
                (0.44, 0.44, rand.uniform(0.3, 0.44)),
            )
        )
    stones.append(island.boulder((0, 0.02, -0.78), (0.44, 0.42, 0.48)))
    for center, size in (
        ((0.05, 0.1, 0.12), (0.72, 0.66, 0.4)),
        ((-0.15, 0.2, 0.42), (0.44, 0.42, 0.34)),
        ((-0.62, -0.3, 0.06), (0.4, 0.36, 0.26)),
        ((0.66, -0.24, 0.06), (0.4, 0.38, 0.28)),
        ((0.5, 0.56, 0.08), (0.42, 0.36, 0.3)),
        ((-0.6, 0.56, 0.06), (0.4, 0.36, 0.26)),
        ((0.1, -0.78, 0.04), (0.36, 0.3, 0.2)),
        ((0.42, -0.5, 0.24), (0.17, 0.15, 0.14)),
        ((-0.92, 0.12, 0.14), (0.19, 0.17, 0.17)),
        ((0.95, 0.3, 0.14), (0.18, 0.18, 0.17)),
    ):
        stones.append(island.boulder(center, size, 0.8, 24))

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 4)
        rock = mix(ROCK, ROCK_DARK, smoothstep(-0.2, 0.4, grain) * 0.75)
        rock = mix(rock, ICE, smoothstep(0, 0.4, fbm(p, 2)) * 0.5)
        rock = mix(rock, SNOW_SHADE, smoothstep(0.08, 0.3, curve) * 0.6)
        rock = mix(rock, ROCK_DARK, smoothstep(-0.2, -1, p.z) * 0.6)
        snow = mix(SNOW, SNOW_SHADE, smoothstep(0.92, 0.5, n.z) * 0.6)
        return mix(rock, snow, smoothstep(0.32, 0.46, n.z + grain * 0.3))

    island.terrain(stones, paint, triangles=12000, rough=0.018, smooth=9)

    # The tallest spires stand together, a little off center.
    for x, y, height, width, lean, toward in (
        (-0.28, 0.12, 1.4, 0.145, 0.1, 2.4),
        (-0.02, 0.28, 1.2, 0.12, 0.08, 0.6),
        (0.2, 0.0, 1.16, 0.12, 0.2, 0.2),
        (-0.5, -0.12, 1.08, 0.12, 0.16, 3.4),
        (0.52, 0.24, 1.22, 0.12, 0.26, 0.4),
        (-0.14, -0.22, 0.86, 0.09, 0.1, 4.4),
        (0.7, -0.12, 0.86, 0.095, 0.24, 5.9),
        (-0.46, 0.46, 1.06, 0.11, 0.18, 2.2),
        (0.16, 0.6, 0.92, 0.1, 0.16, 1.5),
        (-0.82, -0.3, 0.72, 0.085, 0.2, 3.7),
        (0.36, -0.42, 0.62, 0.075, 0.14, 5.2),
        (-0.3, -0.62, 0.58, 0.075, 0.16, 4.3),
        (0.86, 0.38, 0.62, 0.075, 0.2, 0.5),
        (-0.88, 0.24, 0.6, 0.075, 0.2, 2.9),
        (-0.2, 0.86, 0.56, 0.075, 0.2, 1.9),
        (0.56, 0.72, 0.66, 0.08, 0.18, 1.0),
        (0.72, -0.56, 0.44, 0.06, 0.2, 5.5),
        (-0.66, -0.62, 0.4, 0.055, 0.2, 4.0),
        (0.08, -0.5, 0.36, 0.05, 0.1, 4.8),
        (-0.68, 0.72, 0.42, 0.06, 0.2, 2.3),
    ):
        _spire(island, x, y, height, width, lean, toward)

    for angle, radius, height in (
        (4.3, 0.78, 0.36),
        (4.55, 0.92, 0.27),
        (5.05, 0.7, 0.4),
        (5.25, 0.94, 0.3),
        (5.75, 0.92, 0.36),
        (0.15, 0.98, 0.3),
        (1.2, 0.98, 0.38),
        (1.8, 0.7, 0.32),
        (2.6, 0.96, 0.36),
        (3.2, 0.72, 0.38),
        (3.5, 0.98, 0.3),
        (4.0, 0.42, 0.26),
        (0.9, 0.42, 0.28),
    ):
        _fir(island, polar(angle, radius), height)
    _bare_tree(island, Vector((0.24, -0.9, 0)))
    return island


def _spire(
    island: Island, x: float, y: float, height: float, width: float, lean: float, toward: float
) -> None:
    rand = island.random
    base = island.settle(x, y)
    base -= UP * 0.1
    height += 0.1
    away = polar(toward, 1)
    side = UP.cross(away)
    sway = rand.uniform(-0.05, 0.05)
    path = [
        base + UP * height * t + away * lean * height * (0.75 * t + 0.25 * t * t) + side * sway * math.sin(t * 5)
        for t in steps(26)
    ]
    phase = rand.uniform(0, 9)

    def radius(t: float, angle: float) -> float:
        # Lumpy shoulders, like the ice in the game, and a blunt tip.
        lump = 1 + 0.17 * math.sin(t * 9 + phase + math.cos(angle) * 1.8) * (1 - t * 0.5)
        facet = 1 + 0.07 * math.cos(angle * 4 + phase + t * 2)
        return width * ((1 - t) ** 0.72 * 0.93 + 0.055) * lump * facet

    def color(t: float, angle: float, p: Vector) -> Color:
        tone = mix(ICE_DARK, ICE, smoothstep(0.0, 0.45, t))
        tone = mix(tone, ICE_LIGHT, smoothstep(0.35, 1, t) * 0.75)
        streak = fbm(Vector((p.x * 8, p.y * 8, p.z * 1.6)), 1.5)
        tone = mix(tone, ICE_DARK, smoothstep(0.05, 0.4, streak) * 0.45)
        tone = mix(tone, SNOW, smoothstep(0.2, 0.3, fbm(p, 9)) * 0.75)
        return mix(tone, SNOW, smoothstep(0.88, 0.95, t))

    island.tube(path, radius, color, sides=18)


def _fir(island: Island, spot: Vector, height: float) -> None:
    base = island.settle(spot.x, spot.y)
    island.tube(
        [base - UP * 0.03, base + UP * height * 0.6],
        lambda t, _: 0.017,
        lambda t, _, p: BARK,
        sides=6,
    )
    skirts(
        island,
        base + UP * height * 0.1,
        height * 0.36,
        height * 0.9,
        4,
        (FIR_DARK, FIR, FIR_LIGHT),
        tip=SNOW,
    )


def _bare_tree(island: Island, spot: Vector) -> None:
    rand = island.random
    base = island.settle(spot.x, spot.y)
    trunk = [base + UP * 0.4 * t + Vector((0.03 * math.sin(t * 4), 0, 0)) for t in steps(7)]
    island.tube(trunk, lambda t, _: 0.014 * (1.1 - t), lambda t, _, p: BARK, sides=5)
    for i in range(9):
        start = trunk[2 + i % 4]
        out = polar(i * 2.39996, rand.uniform(0.08, 0.15))
        path = [start + out * t + UP * 0.14 * t * t for t in steps(4)]
        island.tube(path, lambda t, _: 0.007 * (1.15 - t), lambda t, _, p: BARK, sides=4)
