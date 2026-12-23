"""Roots: giant red trunks, shelf mushrooms, shaggy firs and mossy mounds."""

import math

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from shapes import skirts, tuft

BARK = rgb("#b8492a")
BARK_LIGHT = rgb("#ee8247")
BARK_DARK = rgb("#4d1f28")
MOSS = rgb("#6f9a34")
MOSS_LIGHT = rgb("#b3c24a")
MOSS_DARK = rgb("#2f5a35")
ROCK = rgb("#7d6d82")
ROCK_DARK = rgb("#43344f")
ROCK_LIGHT = rgb("#a895a2")
SOIL = rgb("#5a3038")
FIR = rgb("#1f5b58")
FIR_LIGHT = rgb("#5f9d72")
FIR_DARK = rgb("#152f45")
SHELF = rgb("#f0cfa4")
SHELF_LIGHT = rgb("#fff0cf")
SHELF_DARK = rgb("#b5735c")
PALE = rgb("#ecc995")
PALE_DARK = rgb("#a9774f")
LICHEN = rgb("#e2b83a")
VINE = rgb("#4c6b32")
FIRS = (FIR_DARK, FIR, FIR_LIGHT)


def build() -> Island:
    island = Island("roots", seed=23)
    rand = island.random

    stones = [island.boulder((0, 0, -0.14), (1.2, 1.14, 0.36), 0.8, 28)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.74), rand.uniform(-0.42, -0.28)),
                (0.44, 0.44, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((-0.08, 0.04, -0.72), (0.44, 0.42, 0.46)))
    # Rolling mounds, highest around the great tree.
    for angle, radius, size, height in (
        (0.6, 0.62, 0.44, 0.3),
        (1.9, 0.5, 0.5, 0.42),
        (3.2, 0.62, 0.42, 0.24),
        (4.3, 0.7, 0.38, 0.16),
        (5.4, 0.62, 0.46, 0.26),
    ):
        stones.append(
            island.boulder(polar(angle, radius, 0.02), (size, size, height), 0.9, 26)
        )
    stones.append(island.boulder((0, 0, 0.1), (0.62, 0.6, 0.38), 0.85, 28))
    for angle, radius, size in (
        (4.85, 0.86, 0.17),
        (4.6, 0.98, 0.11),
        (2.6, 0.92, 0.2),
        (0.1, 0.98, 0.16),
        (3.7, 0.9, 0.14),
        (1.2, 0.95, 0.15),
    ):
        stones.append(
            island.boulder(polar(angle, radius, 0.13), (size, size * 0.85, size))
        )

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        rock = mix(ROCK, ROCK_DARK, smoothstep(-0.1, 0.4, grain) * 0.7)
        rock = mix(rock, SOIL, smoothstep(-0.25, 0.3, fbm(p, 2)) * 0.6)
        rock = mix(rock, ROCK_DARK, smoothstep(0.0, -0.9, p.z) * 0.7)
        rock = mix(rock, ROCK_LIGHT, smoothstep(0.08, 0.3, curve) * 0.6)
        moss = mix(MOSS, MOSS_LIGHT, smoothstep(-0.1, 0.45, fbm(p, 2.2)))
        # The dark flecks that the game paints on its moss.
        moss = mix(moss, MOSS_DARK, smoothstep(0.14, 0.24, fbm(p, 10)) * 0.75)
        cover = smoothstep(0.42, 0.56, n.z + grain * 0.3)
        return mix(rock, moss, cover if p.z > -0.12 else 0)

    island.terrain(stones, paint, triangles=13000, rough=0.024, smooth=6)

    great = _trunk(island, Vector((0.02, 0.06, 0)), 1.36, 0.2, 0.05, 1.0)
    _roots(island, great[0], 9)
    skirts(island, great[-1] - UP * 0.32, 0.54, 0.66, 6, FIRS)
    _shelves(island, great, 0.2, 11)
    _branches(island, great, 0.17, 6, 0.34)

    trees = []
    for angle, radius, height, width in (
        (0.35, 0.74, 1.12, 0.075),
        (1.45, 0.72, 1.36, 0.09),
        (2.55, 0.66, 0.98, 0.07),
        (3.55, 0.74, 1.22, 0.08),
        (5.75, 0.78, 0.84, 0.062),
    ):
        path = _trunk(island, polar(angle, radius), height, width, 0.04, 0.8)
        skirts(island, path[-1] - UP * 0.26, width * 3.6, 0.5, 5, FIRS)
        _branches(island, path, width * 0.9, 4, 0.2)
        _shelves(island, path, width, 3)
        trees.append(path)

    _pale_tree(island, polar(4.55, 0.6))
    _fallen_log(island)

    _vine(island, great[7], trees[0][8])
    _vine(island, great[8], trees[3][9])
    _vine(island, trees[1][8], trees[2][8])

    for i in range(26):
        angle = i * 2.39996
        tuft(
            island,
            polar(angle, 0.42 + (i % 7) * 0.085),
            rand.uniform(0.07, 0.12),
            (MOSS_DARK, MOSS, MOSS_LIGHT),
        )

    # Roots that hang out of the broken underside.
    for i in range(9):
        angle = i / 9 * math.tau + rand.uniform(-0.2, 0.2)
        start = polar(angle, rand.uniform(0.5, 0.92), -0.3)
        length = rand.uniform(0.3, 0.6)
        path = [
            start
            + UP * -length * t
            + polar(angle + t * 2, 0.07 * math.sin(t * 5))
            for t in steps(9)
        ]
        island.tube(
            path,
            lambda t, _: 0.026 * (1 - t) + 0.004,
            lambda t, _, p: mix(BARK_DARK, BARK, t * 0.7),
            sides=5,
        )
    return island


def _bark(t: float, angle: float, p: Vector) -> Color:
    """Long vertical streaks, darker near the ground."""
    streak = fbm(Vector((p.x * 9, p.y * 9, p.z * 1.4)), 1.6)
    color = mix(BARK, BARK_LIGHT, smoothstep(-0.05, 0.4, streak))
    color = mix(color, BARK_DARK, smoothstep(0.02, 0.42, -streak) * 0.85)
    return mix(color, BARK_DARK, smoothstep(0.7, 1, t) * 0.5)


def _trunk(
    island: Island, spot: Vector, height: float, width: float, lean: float, flare: float
) -> list[Vector]:
    rand = island.random
    base, _ = island.drop(spot.x, spot.y)
    base -= UP * 0.08
    away = polar(rand.uniform(0, math.tau), 1)
    path = [
        base + UP * height * t + away * lean * math.sin(t * 2.6) for t in steps(15)
    ]
    turn = rand.uniform(0, math.tau)

    def radius(t: float, angle: float) -> float:
        spread = flare * 1.25 * math.exp(-t * 11)
        # Buttresses at the base fade into shallow grooves higher up.
        ribs = math.cos(angle * 5 + turn) * (0.06 + 0.3 * math.exp(-t * 7))
        return width * (1 - t * 0.42) * (1 + spread) * (1 + ribs)

    island.tube(path, radius, _bark, sides=30 if width > 0.12 else 15)
    return path


def _roots(island: Island, base: Vector, count: int) -> None:
    """Thick roots that follow the ground and spill over the edge."""
    rand = island.random
    for i in range(count):
        angle = i / count * math.tau + rand.uniform(-0.18, 0.18)
        length = rand.uniform(0.75, 1.12)
        bend = rand.uniform(-0.7, 0.7)
        path = [base + polar(angle, 0.1, 0.36)]
        for t in steps(13):
            spot = polar(angle + bend * t * t, 0.24 + length * t)
            try:
                ground, _ = island.drop(base.x + spot.x, base.y + spot.y)
                z = ground.z + 0.012 + 0.05 * max(0, math.sin(t * 9 + i)) * (1 - t)
            except ValueError:
                z = path[-1].z - 0.09
            path.append(Vector((base.x + spot.x, base.y + spot.y, z)))
        # Smooth the path so that roots flow over the stones.
        for _ in range(2):
            path = [
                path[0],
                *(
                    (path[j - 1] + path[j] * 2 + path[j + 1]) / 4
                    for j in range(1, len(path) - 1)
                ),
                path[-1],
            ]
        thick = rand.uniform(0.055, 0.08)
        island.tube(
            path,
            lambda t, _, thick=thick: thick * (1 - t) ** 0.8 + 0.006,
            _bark,
            sides=8,
        )


def _shelves(island: Island, path: list[Vector], width: float, count: int) -> None:
    """Shelf mushrooms that spiral up a trunk like steps."""
    rand = island.random
    turn = rand.uniform(0, math.tau)
    for i in range(count):
        t = 0.16 + i / count * 0.52
        center = path[round(t * (len(path) - 1))].copy()
        center.z = path[0].z + (path[-1].z - path[0].z) * t
        angle = turn + i * 1.25
        size = max(0.045, width * rand.uniform(0.6, 0.85))
        for step in range(2):
            out = polar(angle, 1)
            hub = center + out * width * 0.82 + UP * step * size * -0.4
            reach = size * (1 - step * 0.28)
            verts = [hub + UP * size * 0.22, hub - UP * size * 0.3]
            n = 11
            for ring_z, ring_r in ((0.17, 0.9), (0.03, 1.0), (-0.13, 0.86)):
                for k in range(n):
                    around = angle - 1.75 + k / (n - 1) * 3.5
                    wobble = 1 + 0.09 * math.sin(k * 2.3 + i)
                    verts.append(hub + polar(around, reach * ring_r * wobble, size * ring_z))
            faces: list[tuple[int, ...]] = []
            for k in range(n - 1):
                a, b, c = 2 + k, 2 + n + k, 2 + 2 * n + k
                faces += [(0, a, a + 1), (a, b, b + 1, a + 1), (b, c, c + 1, b + 1), (c, 1, c + 1)]

            colors = [mix(SHELF, SHELF_DARK, 0.7), SHELF_DARK]
            colors += [SHELF] * n + [SHELF_LIGHT] * n + [SHELF_DARK] * n
            island.add(Part(verts, faces, colors, "leaf", occlusion=0.5))


def _branches(island: Island, path: list[Vector], width: float, count: int, long: float) -> None:
    """Bare, crooked branches. Some carry a strand of yellow lichen."""
    rand = island.random
    for i in range(count):
        t = rand.uniform(0.42, 0.72)
        start = path[round(t * (len(path) - 1))]
        angle = i / count * math.tau + rand.uniform(-0.5, 0.5)
        reach = long * rand.uniform(0.7, 1.2)
        points = [
            start
            + polar(angle + 0.5 * math.sin(s * 3), width * 0.5 + reach * s)
            + UP * reach * (0.35 * s * s - 0.12 * math.sin(s * 6))
            for s in steps(7)
        ]
        island.tube(
            points,
            lambda s, _: width * 0.17 * (1 - s) + 0.004,
            lambda s, _, p: mix(BARK_DARK, BARK, 0.35),
            sides=5,
        )
        if i % 2:
            continue
        for s in (3, 4, 5):
            top = points[s]
            drop = reach * rand.uniform(0.25, 0.5)
            side = polar(angle, 0.014)
            verts = [top - side, top + side, top + side * 0.5 - UP * drop * 0.6, top - UP * drop]
            island.add(
                Part(
                    verts,
                    [(0, 1, 2), (0, 2, 3)],
                    [MOSS, MOSS, LICHEN, LICHEN],
                    "leaf",
                    occlusion=0.2,
                )
            )


def _pale_tree(island: Island, spot: Vector) -> None:
    """A stripped, pale trunk that ends in a splintered stump."""
    base, _ = island.drop(spot.x, spot.y)
    base -= UP * 0.05
    path = [base + UP * 0.72 * t + Vector((0.05 * t, 0, 0)) for t in steps(9)]

    def color(t: float, angle: float, p: Vector) -> Color:
        streak = fbm(Vector((p.x * 14, p.y * 14, p.z * 1.2)), 1.7)
        return mix(PALE, PALE_DARK, smoothstep(0.0, 0.35, streak) * 0.8)

    island.tube(
        path,
        lambda t, a: 0.06 * (1 - 0.2 * t + 0.7 * math.exp(-t * 14)) * (1 + 0.06 * math.cos(a * 6)),
        color,
        sides=14,
    )
    for i in range(7):
        angle = i / 7 * math.tau
        foot = path[-1] + polar(angle, 0.034, -0.02)
        tall = island.random.uniform(0.06, 0.17)
        island.tube(
            [foot, foot + UP * tall],
            lambda t, _: 0.02 * (1 - t) + 0.001,
            lambda t, _, p: mix(PALE, SHELF_LIGHT, t),
            sides=4,
        )


def _fallen_log(island: Island) -> None:
    start, _ = island.drop(0.5, -0.78)
    end, _ = island.drop(-0.02, -0.88)
    start += UP * 0.075
    end += UP * 0.075
    path = [start.lerp(end, t) for t in steps(9)]

    def color(t: float, angle: float, p: Vector) -> Color:
        return mix(_bark(t * 0.6, angle, p), MOSS, smoothstep(-0.05, 0.2, fbm(p, 5)) * 0.7)

    island.tube(
        path, lambda t, a: 0.075 * (1 + 0.07 * math.cos(a * 5)), color, sides=14
    )
    along = (end - start).normalized()
    for point, sign in ((start, -1), (end, 1)):
        island.tube(
            [point + along * sign * 0.001, point + along * sign * 0.006],
            lambda t, _: 0.062,
            lambda t, _, p: PALE,
            sides=14,
        )


def _vine(island: Island, start: Vector, end: Vector) -> None:
    rand = island.random
    sag = (end - start).length * 0.3
    path = [start.lerp(end, t) - UP * sag * 4 * t * (1 - t) for t in steps(19)]
    island.tube(path, lambda t, _: 0.0085, lambda t, _, p: VINE, sides=5)
    for point in path[2:-2]:
        for _ in range(2):
            out = polar(rand.uniform(0, math.tau), 0.05)
            side = UP.cross(out) * 0.42
            verts = [point, point + out * 0.6 + side, point + out - UP * 0.03, point + out * 0.6 - side]
            island.add(
                Part(
                    verts,
                    [(0, 1, 2), (0, 2, 3)],
                    [MOSS_DARK, MOSS, MOSS_LIGHT, MOSS],
                    "leaf",
                    occlusion=0.2,
                )
            )
