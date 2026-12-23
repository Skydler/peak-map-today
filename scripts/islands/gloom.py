"""Gloom: twisted blossom trees in a misty swamp below the Citadel tower.

The website adds the mist and the crows.
"""

import math

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from shapes import box, tuft

MUD = rgb("#756cab")
MUD_DARK = rgb("#3f3b74")
MUD_LIGHT = rgb("#b7afe2")
MOSS = rgb("#8a86b8")
MOSS_DARK = rgb("#535a90")
MOSS_LIGHT = rgb("#c3b8e6")
BARK = rgb("#4b2e4a")
BARK_LIGHT = rgb("#8a5a78")
PETALS = (rgb("#ff9fd2"), rgb("#ffd3ea"), rgb("#d58ae6"), rgb("#fff3f8"), rgb("#ee74b4"))
BRICK = rgb("#8a83bd")
BRICK_LIGHT = rgb("#b9b1e2")
BRICK_DARK = rgb("#4e4a86")
WINDOW = rgb("#ffd890")


def build() -> Island:
    island = Island("gloom", seed=83)
    rand = island.random

    stones = [island.boulder((0, 0, -0.16), (1.22, 1.16, 0.34), 0.75, 30)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.74), rand.uniform(-0.44, -0.3)),
                (0.44, 0.44, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0, 0.05, -0.78), (0.42, 0.42, 0.46)))
    stones.append(island.boulder((0.1, 0.36, 0.1), (0.6, 0.5, 0.36), 0.8, 26))
    for i in range(15):
        angle, radius = i * 2.39996, 0.45 + (i % 5) * 0.13
        size = rand.uniform(0.12, 0.24)
        stones.append(
            island.boulder(polar(angle, radius, 0.08), (size, size, size * 0.75), 0.6, 16)
        )

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        rock = mix(MUD, MUD_DARK, smoothstep(-0.2, 0.4, fbm(p, 2.2)) * 0.8)
        rock = mix(rock, MUD_LIGHT, smoothstep(0.08, 0.3, curve) * 0.5)
        rock = mix(rock, MUD_DARK, smoothstep(-0.2, -1, p.z) * 0.6)
        moss = mix(MOSS, MOSS_DARK, smoothstep(-0.2, 0.35, fbm(p, 3)) * 0.8)
        moss = mix(moss, MOSS_LIGHT, smoothstep(0.15, 0.35, fbm(p, 7)) * 0.5)
        # Fallen petals.
        moss = mix(moss, PETALS[0], smoothstep(0.3, 0.42, fbm(p, 13)) * 0.8)
        return mix(rock, moss, smoothstep(0.5, 0.64, n.z + grain * 0.3) if p.z > -0.1 else 0)

    island.terrain(stones, paint, triangles=11000, rough=0.024, smooth=6)

    _tower(island, Vector((0.12, 0.42, 0)))
    for x, y, height, lean in (
        (-0.44, -0.3, 0.95, 0.24),
        (0.62, -0.34, 0.74, 0.2),
        (-0.68, 0.46, 0.8, 0.2),
        (0.82, 0.5, 0.62, 0.18),
        (0.1, -0.82, 0.46, 0.14),
        (-0.98, -0.06, 0.46, 0.14),
        (0.14, 1.0, 0.5, 0.14),
    ):
        _tree(island, x, y, height, lean)

    # Reeds and a broken fence.
    reeds = (MUD_DARK, MOSS_DARK, MUD_LIGHT)
    for i in range(46):
        spot = polar(i * 2.39996 + 0.7, 0.4 + (i % 8) * 0.09)
        tuft(island, spot, rand.uniform(0.07, 0.13), reeds, 6)
    for i in range(6):
        spot = Vector((-0.1 + i * 0.14, -0.98 + 0.05 * abs(i - 2), 0))
        try:
            base, _ = island.drop(spot.x, spot.y)
        except ValueError:
            continue
        tall = rand.uniform(0.12, 0.2)
        box(
            island,
            base + UP * tall * 0.4,
            (0.022, 0.018, tall),
            rand.uniform(-0.4, 0.4),
            lambda p, n: BARK_LIGHT if n.z > 0.5 else BARK,
            rand.uniform(-0.25, 0.25),
        )
    return island


def _tree(island: Island, x: float, y: float, height: float, lean: float) -> None:
    rand = island.random
    base = island.settle(x, y) - UP * 0.04
    away = polar(rand.uniform(0, math.tau), 1)
    side = UP.cross(away)
    # An S-shaped trunk on splayed roots.
    path = [
        base
        + UP * height * 0.72 * t
        + away * lean * height * math.sin(t * 4.4) * (0.4 + t * 0.6)
        + side * lean * 0.5 * height * math.sin(t * 3)
        for t in steps(13)
    ]
    width = 0.028 + height * 0.05

    def bark(t: float, angle: float, p: Vector) -> Color:
        streak = fbm(Vector((p.x * 9, p.y * 9, p.z * 2)), 1.6)
        return mix(BARK, BARK_LIGHT, smoothstep(-0.05, 0.4, streak) * 0.8)

    island.tube(
        path,
        lambda t, a: width * (1.0 - 0.5 * t + 0.9 * math.exp(-t * 12)) * (1 + 0.12 * math.cos(a * 4 + t * 5)),
        bark,
        sides=11,
    )
    for i in range(5):
        out = polar(i / 5 * math.tau + rand.uniform(-0.3, 0.3), height * rand.uniform(0.2, 0.32))
        root = [
            base + UP * (0.1 * height + 0.04) * (1 - t) + out * t + UP * 0.02 * math.sin(t * 6)
            for t in steps(6)
        ]
        island.tube(root, lambda t, _: width * 0.62 * (1 - t) + 0.004, bark, sides=6)

    crown = path[-1]
    count = 8
    for i in range(count):
        out = polar(i / count * math.tau + rand.uniform(-0.25, 0.25), 1)
        reach = height * rand.uniform(0.2, 0.36)
        rise = height * rand.uniform(0.1, 0.26)
        branch = [
            crown - UP * 0.02 + out * reach * t + UP * rise * math.sin(t * 2.3) for t in steps(7)
        ]
        island.tube(branch, lambda t, _: width * 0.42 * (1 - t) + 0.005, bark, sides=6)
        for point in branch[1:]:
            for _ in range(3):
                start = point + Vector(
                    (rand.uniform(-1, 1), rand.uniform(-1, 1), rand.uniform(-0.2, 0.7))
                ) * height * 0.07
                _strand(island, start, height * rand.uniform(0.14, 0.38))


def _strand(island: Island, start: Vector, length: float) -> None:
    """A hanging chain of blossoms."""
    rand = island.random
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    colors: list[Color] = []
    count = max(3, round(length / 0.03))
    tone = rand.randrange(len(PETALS))
    for i in range(count):
        t = i / count
        size = 0.031 * (1 - 0.5 * t)
        center = start - UP * length * t + Vector((rand.uniform(-1, 1), rand.uniform(-1, 1), 0)) * 0.012
        side = polar(rand.uniform(0, math.pi), size)
        n = len(verts)
        verts += [center + UP * size, center + side, center - UP * size * 1.1, center - side]
        faces += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        petal = PETALS[tone if rand.random() < 0.6 else rand.randrange(len(PETALS))]
        colors += [mix(petal, PETALS[2], 0.35), petal, petal, petal]
    island.add(Part(verts, faces, colors, "petal", occlusion=0.45))


def _tower(island: Island, spot: Vector) -> None:
    """The Citadel, small and far away: a round tower with a jagged crown."""
    rand = island.random
    base, _ = island.drop(spot.x, spot.y)
    courses, height = 17, 1.42

    def radius(t: float) -> float:
        # A wide foot and a collar below the battlements.
        return 0.27 + 0.1 * (1 - t) ** 2.2 + 0.05 * smoothstep(0.8, 0.88, t)

    def brick(tone: float):
        def color(p: Vector, n: Vector) -> Color:
            shade = mix(BRICK, BRICK_LIGHT, tone)
            shade = mix(shade, BRICK_DARK, smoothstep(0.1, 0.4, fbm(p, 4)) * 0.6)
            return mix(shade, BRICK_LIGHT, 0.5) if n.z > 0.5 else shade

        return color

    island.tube(
        [base + UP * height * t for t in steps(12)],
        lambda t, _: radius(t) - 0.025,
        lambda t, _, p: BRICK_DARK,
        sides=20,
    )
    for course in range(courses):
        t = course / (courses - 1)
        count = 17
        for i in range(count):
            angle = (i + course % 2 * 0.5) / count * math.tau
            r = radius(t)
            if rand.random() < 0.06:
                continue
            box(
                island,
                base + polar(angle, r - 0.02 + rand.uniform(-0.006, 0.01), height * t),
                (0.06, r * math.tau / count * 0.95, height / courses * 0.94),
                angle,
                brick(rand.uniform(0, 0.6)),
            )
    for i in range(9):
        angle = i / 9 * math.tau
        tall = rand.uniform(0.1, 0.15) if i != 3 else 0.05
        box(
            island,
            base + polar(angle, radius(1) - 0.01, height + 0.03 + tall / 2),
            (0.08, 0.125, tall),
            angle,
            brick(0.5),
        )
    for angle, z in ((-1.5, 1.0), (-2.4, 0.62), (0.2, 0.8), (1.7, 1.02), (2.9, 0.7), (-0.8, 0.4)):
        t = z / height
        box(
            island,
            base + polar(angle, radius(t) + 0.004, z),
            (0.05, 0.055, 0.12),
            angle,
            lambda p, n: WINDOW,
            layer="glow",
        )
