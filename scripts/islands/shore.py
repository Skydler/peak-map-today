"""Shore: orange sand ledges, pale stone pillars, drooping palms, purple urchins."""

import math

from lib import (
    UP,
    Color,
    Island,
    Part,
    fbm,
    mix,
    polar,
    rgb,
    scale_color,
    smoothstep,
    steps,
)
from mathutils import Matrix, Vector

SAND = rgb("#f7a96a")
SAND_LIGHT = rgb("#ffc78c")
SAND_WET = rgb("#b9764c")
ROCK = rgb("#7d8a7c")
ROCK_DARK = rgb("#3f4f4d")
ROCK_WARM = rgb("#94856a")
STONE = rgb("#d9d6c0")
STONE_SHADE = rgb("#a9ab98")
MOSS = rgb("#8d9c4e")
LEAF = rgb("#2f9a4c")
LEAF_LIGHT = rgb("#7cc653")
LEAF_DARK = rgb("#12614a")
BARK = rgb("#b98a5a")
BARK_DARK = rgb("#7b5338")
URCHIN = rgb("#8a2f6b")
URCHIN_TIP = rgb("#e873a4")
SEA = rgb("#23a6a4")
SEA_DEEP = rgb("#0e5f78")
FOAM = rgb("#e9fff2")


def build() -> Island:
    island = Island("shore", seed=11)
    rand = island.random

    stones = [island.boulder((0, 0, -0.12), (1.16, 1.1, 0.34), 0.75, 26)]
    # The broken-off underside.
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.7), rand.uniform(-0.42, -0.28)),
                (0.42, 0.42, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0.05, 0, -0.78), (0.42, 0.4, 0.5)))
    # Ledges that climb around the central cliff. Each stone hangs over the last.
    for i in range(13):
        t = i / 12
        angle = 0.4 + t * math.tau * 1.9
        stones.append(
            island.boulder(
                polar(angle, 0.56 - t * 0.34, 0.2 + t * 1.2),
                (
                    rand.uniform(0.32, 0.44) - t * 0.08,
                    rand.uniform(0.32, 0.44) - t * 0.08,
                    rand.uniform(0.24, 0.36),
                ),
                rand.uniform(0.35, 0.6),
                rand.randint(14, 24),
            )
        )
    stones.append(island.boulder((0, 0.02, 0.4), (0.56, 0.54, 0.7), 0.8, 28))
    stones.append(island.boulder((0.02, 0.0, 1.0), (0.38, 0.38, 0.6), 0.8, 24))
    stones.append(island.boulder((0.04, 0.0, 1.5), (0.34, 0.3, 0.32), 0.5))
    stones.append(island.boulder((-0.1, 0.06, 1.8), (0.24, 0.22, 0.24), 0.5))
    # Loose stones on the beach.
    for angle, radius, size in (
        (4.0, 0.86, 0.17),
        (5.6, 0.92, 0.13),
        (1.9, 0.9, 0.15),
        (2.7, 0.82, 0.2),
    ):
        stones.append(
            island.boulder(polar(angle, radius, 0.12), (size, size * 0.8, size * 0.9))
        )

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        rock = mix(ROCK, ROCK_WARM, smoothstep(-0.2, 0.5, fbm(p, 1.7)))
        band = fbm(Vector((p.x * 0.6, p.y * 0.6, p.z * 3.4)), 2)
        rock = mix(rock, ROCK_DARK, smoothstep(0.0, 0.4, band) * 0.5)
        rock = mix(rock, ROCK_DARK, smoothstep(0.0, 0.45, grain) * 0.5)
        rock = mix(rock, ROCK_DARK, smoothstep(0.0, -0.9, p.z) * 0.75)
        rock = mix(rock, STONE_SHADE, smoothstep(0.08, 0.3, curve) * 0.55)
        sand = mix(SAND, SAND_LIGHT, smoothstep(-0.2, 0.4, fbm(p, 2.4)))
        sand = mix(sand, SAND_WET, smoothstep(0.1, 0.02, p.z))
        cover = smoothstep(0.6, 0.72, n.z + grain * 0.22)
        return mix(rock, sand, cover if p.z > -0.05 else 0)

    island.terrain(stones, paint, triangles=16000, rough=0.026, smooth=3, strata=0.007)

    _sea(island)

    # Groups of pillars, like the ruins in the game.
    _pillars(island, polar(5.0, 0.72), 8, 0.62)
    _pillars(island, polar(1.2, 0.74), 6, 0.48)
    _pillars(island, polar(3.05, 0.6), 5, 0.4)
    _pillars(island, Vector((0.12, -0.12, 0)), 4, 0.3)

    for angle, radius, height, lean in (
        (4.25, 0.72, 0.62, 0.22),
        (4.5, 0.9, 0.44, 0.26),
        (5.75, 0.76, 0.56, 0.24),
        (0.35, 0.86, 0.5, 0.26),
        (2.15, 0.78, 0.66, 0.22),
        (2.45, 0.92, 0.42, 0.26),
        (3.6, 0.84, 0.52, 0.24),
        (3.9, 0.3, 0.34, 0.12),
    ):
        _palm(island, polar(angle, radius), height, lean, angle)

    for angle, radius, size in (
        (4.72, 0.5, 0.13),
        (5.45, 0.88, 0.12),
        (0.75, 0.82, 0.14),
        (1.75, 0.6, 0.12),
        (3.3, 0.86, 0.13),
        (0.1, 0.42, 0.11),
    ):
        _urchin(island, polar(angle, radius), size)

    for angle, radius, size in (
        (4.6, 0.62, 0.07),
        (4.05, 0.62, 0.06),
        (5.3, 0.6, 0.08),
        (0.55, 0.6, 0.07),
        (1.6, 0.86, 0.06),
        (2.9, 0.42, 0.07),
        (5.95, 0.36, 0.06),
        (3.4, 0.15, 0.07),
    ):
        _bush(island, polar(angle, radius), size)
    return island


def _sea(island: Island) -> None:
    """A thick slab of water with foam where it meets the sand."""
    rings, sides = 9, 72
    verts: list[Vector] = []
    colors: list[Color] = []
    faces: list[tuple[int, ...]] = []
    for ring in range(rings):
        t = ring / (rings - 1)
        for s in range(sides):
            angle = s / sides * math.tau
            edge = 1.3 + fbm(polar(angle, 1.1), 1.3) * 0.22
            radius = 0.82 + (edge - 0.82) * t
            p = polar(angle, radius)
            p.z = 0.065 + math.sin(angle * 9 + t * 9) * 0.006 * t
            verts.append(p)
            wave = fbm(p, 4.5)
            shore = 1.0 + fbm(polar(angle, 1), 2.2) * 0.12
            color = mix(rgb("#74dcc4"), SEA, smoothstep(shore, shore + 0.16, radius))
            color = mix(color, SEA_DEEP, smoothstep(0.55, 1, t) * 0.45)
            foam = 1 - smoothstep(0.012, 0.05, abs(radius - shore - wave * 0.05))
            color = mix(color, FOAM, foam)
            color = mix(color, FOAM, smoothstep(0.93, 1, t) * 0.5)
            colors.append(color)
    # The outer edge falls away like a cut slab, thinner at the bottom.
    for radius_factor, z, shade in ((1.0, 0.015, 0.95), (0.95, -0.05, 0.6)):
        for s in range(sides):
            angle = s / sides * math.tau
            edge = 1.3 + fbm(polar(angle, 1.1), 1.3) * 0.22
            drip = fbm(polar(angle, 1), 5) * 0.05
            verts.append(polar(angle, edge * radius_factor, z + drip))
            colors.append(scale_color(mix(SEA, SEA_DEEP, 1 - shade), shade))
    for ring in range(rings + 1):
        for s in range(sides):
            a, b = ring * sides + s, ring * sides + (s + 1) % sides
            faces.append((a, a + sides, b + sides, b))
    island.add(Part(verts, faces, colors, "water", occlusion=0.7))


def _pillars(island: Island, center: Vector, count: int, height: float) -> None:
    rand = island.random
    turn = rand.uniform(0, 1)
    middle, _ = island.drop(center.x, center.y)
    for i in range(count):
        spot = center + polar(i * 2.4 + turn, 0.058 * math.sqrt(i) * 1.25)
        try:
            base, normal = island.drop(spot.x, spot.y)
        except ValueError:
            continue
        # Skip columns that would hang over the edge of a ledge.
        if normal.z < 0.75 or abs(base.z - middle.z) > 0.12:
            continue
        if any(not island.is_level(base, polar(k * math.pi / 2, 0.09)) for k in range(4)):
            continue
        tall = height * rand.uniform(0.45, 1) * (1 - i / count * 0.45)
        width = rand.uniform(0.04, 0.058)
        spin = Matrix.Rotation(turn + rand.uniform(-0.12, 0.12), 3, "Z")
        tilt = Matrix.Rotation(rand.uniform(-0.07, 0.07), 3, "X")
        slope = rand.uniform(-0.03, 0.03)
        verts, bevel = [], 0.22
        # Square columns with cut corners, sunk into the ground.
        corners = [
            (1, -1 + bevel),
            (1, 1 - bevel),
            (1 - bevel, 1),
            (-1 + bevel, 1),
            (-1, 1 - bevel),
            (-1, -1 + bevel),
            (-1 + bevel, -1),
            (1 - bevel, -1),
        ]
        for z, taper in ((-0.12, 1.06), (tall * 0.5, 1), (tall, 0.96), (tall + 0.012, 0.8)):
            for x, y in corners:
                lift = slope * x if z >= tall else 0
                local = Vector((x * width * taper, y * width * taper, z + lift))
                verts.append(base + tilt @ (spin @ local))
        n = len(corners)
        faces = [
            (r * n + s, r * n + (s + 1) % n, (r + 1) * n + (s + 1) % n, (r + 1) * n + s)
            for r in range(3)
            for s in range(n)
        ]
        faces.append(tuple(range(3 * n, 4 * n)))

        def color(p: Vector, normal: Vector, base: Vector = base, tall: float = tall) -> Color:
            rise = (p.z - base.z) / tall
            tone = mix(STONE_SHADE, STONE, smoothstep(0, 0.6, rise))
            tone = mix(tone, MOSS, smoothstep(0.05, 0.4, fbm(p, 6)) * 0.55)
            return tone if normal.z < 0.5 else mix(tone, rgb("#f7f1d8"), 0.6)

        island.flat(verts, faces, color)


def _palm(island: Island, spot: Vector, height: float, lean: float, angle: float) -> None:
    rand = island.random
    base, _ = island.drop(spot.x, spot.y)
    base -= UP * 0.04
    away = polar(angle + rand.uniform(-0.5, 0.5), 1)
    path = [
        base + UP * height * t + away * lean * height * 1.5 * t * t for t in steps(11)
    ]

    def bark(t: float, _: float, p: Vector) -> Color:
        band = 0.5 + 0.5 * math.sin(t * 62)
        return mix(mix(BARK_DARK, BARK, t * 0.6 + 0.4), BARK_DARK, band * 0.5)

    island.tube(
        path,
        lambda t, _: 0.027 * (1.5 - t * 0.8 + 0.5 * max(0, 0.15 - t) / 0.15),
        bark,
        sides=7,
    )
    crown = path[-1]
    count = rand.randint(8, 10)
    for i in range(count):
        _frond(
            island,
            crown,
            i / count * math.tau + rand.uniform(-0.2, 0.2),
            rand.uniform(0.26, 0.34) * (0.75 + height * 0.45),
            rand.uniform(0.1, 0.75),
        )


def _frond(island: Island, origin: Vector, angle: float, length: float, lift: float) -> None:
    """A stem that arches over, with broad leaflets hanging from both sides."""
    out = polar(angle, 1)
    side = UP.cross(out)
    segments = 9
    stem = [
        origin + out * length * t * (1 - 0.18 * t) + UP * length * (lift * t - 1.25 * t * t)
        for t in steps(segments + 1)
    ]
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    colors: list[Color] = []
    tone = island.random.uniform(0, 0.5)
    for i in range(segments):
        t = (i + 0.6) / segments
        ahead = stem[i + 1] - stem[i]
        width = length * 0.34 * math.sin(math.pi * min(1, t * 0.86 + 0.14)) ** 0.7
        for direction in (-1, 1):
            start = len(verts)
            tip = (
                stem[i]
                + ahead * 1.7
                + side * direction * width * 0.8
                - UP * width * 0.55
            )
            verts += [stem[i], stem[i + 1] + ahead * 0.12, tip]
            faces.append((start, start + 1, start + 2) if direction > 0 else (start + 1, start, start + 2))
            inner = mix(LEAF_DARK, LEAF, 0.35 + t * 0.5)
            outer = mix(LEAF, LEAF_LIGHT, tone + t * 0.45)
            colors += [inner, inner, outer]
    island.add(Part(verts, faces, colors, "leaf", occlusion=0.45))


def _urchin(island: Island, spot: Vector, size: float) -> None:
    rand = island.random
    base, normal = island.drop(spot.x, spot.y)
    for i in range(22):
        z = 1 - i / 22 * 0.95
        direction = polar(i * 2.39996, math.sqrt(1 - z * z), z)
        direction = (direction + normal * 0.25).normalized()
        long = size * rand.uniform(0.8, 1.15)
        island.tube(
            [base, base + direction * long * 0.55, base + direction * long],
            lambda t, _: size * (0.085 * (1 - t) + 0.004),
            lambda t, _, p: mix(URCHIN, URCHIN_TIP, t * t),
            sides=4,
            occlusion=0.7,
        )


def _bush(island: Island, spot: Vector, size: float) -> None:
    rand = island.random
    base, _ = island.drop(spot.x, spot.y)
    for i in range(4):
        center = base + polar(i * 2.1 + size * 50, size * (0.7 if i else 0), size * 0.2)
        radius = size * rand.uniform(0.6, 0.9)
        verts, faces = island.boulder(center, (radius, radius, radius * 0.85), 1.2, 16)
        island.flat(
            verts,
            faces,
            lambda p, n: mix(LEAF_DARK, LEAF_LIGHT, 0.25 + 0.6 * max(0, n.z)),
        )
