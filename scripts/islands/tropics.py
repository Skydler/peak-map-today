"""Tropics: dark overhanging rocks, looping vines and bright green moss."""

import math

from lib import UP, Color, Island, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from shapes import skirts, tuft

ROCK = rgb("#5f6f63")
ROCK_DARK = rgb("#26393a")
ROCK_LIGHT = rgb("#a3ab8c")
MOSS = rgb("#2fa868")
MOSS_LIGHT = rgb("#8fdc78")
MOSS_DARK = rgb("#12614f")
VINE = rgb("#a59a45")
VINE_LIGHT = rgb("#d8cb70")
VINE_DARK = rgb("#4f4a2b")
LEAF = rgb("#1f6f55")
LEAF_LIGHT = rgb("#4fae6d")
LEAF_DARK = rgb("#0d3b3f")
BARK = rgb("#6b5140")
PETAL = rgb("#ff7a45")
PETAL_LIGHT = rgb("#ffd070")


def build() -> Island:
    island = Island("tropics", seed=31)
    rand = island.random

    stones = [island.boulder((0, 0, -0.12), (1.18, 1.12, 0.34), 0.75, 28)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.72), rand.uniform(-0.42, -0.28)),
                (0.43, 0.43, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0.06, 0, -0.76), (0.42, 0.42, 0.48)))
    # Two leaning stacks that meet in an arch. The stones widen toward the top.
    for center, size in (
        ((-0.46, 0.08, 0.3), (0.4, 0.42, 0.36)),
        ((-0.4, 0.04, 0.66), (0.3, 0.32, 0.32)),
        ((-0.46, 0.0, 0.98), (0.4, 0.38, 0.27)),
        ((-0.3, 0.04, 1.32), (0.46, 0.42, 0.28)),
        ((0.02, 0.06, 1.5), (0.44, 0.36, 0.24)),
        ((-0.3, 0.1, 1.78), (0.3, 0.3, 0.24)),
        ((0.52, 0.12, 0.24), (0.38, 0.36, 0.34)),
        ((0.58, 0.1, 0.62), (0.27, 0.27, 0.32)),
        ((0.48, 0.12, 0.98), (0.36, 0.34, 0.27)),
        ((0.34, 0.08, 1.28), (0.34, 0.32, 0.24)),
        ((0.74, 0.02, 1.06), (0.25, 0.26, 0.18)),
        ((-0.8, -0.16, 1.02), (0.24, 0.24, 0.17)),
        ((0.02, 0.66, 0.24), (0.34, 0.3, 0.28)),
        ((-0.2, -0.74, 0.12), (0.26, 0.22, 0.18)),
        ((0.42, -0.72, 0.1), (0.2, 0.18, 0.15)),
        ((0.92, -0.3, 0.1), (0.17, 0.16, 0.16)),
    ):
        stones.append(island.boulder(center, size, rand.uniform(0.45, 0.65), 20))

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 5)
        rock = mix(ROCK, ROCK_DARK, smoothstep(-0.25, 0.4, fbm(p, 2.2)) * 0.75)
        rock = mix(rock, ROCK_DARK, smoothstep(0, 0.45, grain) * 0.5)
        rock = mix(rock, ROCK_DARK, smoothstep(-0.1, -0.9, n.z) * 0.6)
        rock = mix(rock, ROCK_LIGHT, smoothstep(0.08, 0.3, curve) * 0.5)
        moss = mix(MOSS, MOSS_LIGHT, smoothstep(-0.15, 0.4, fbm(p, 2.6)))
        moss = mix(moss, MOSS_DARK, smoothstep(0.1, 0.3, fbm(p, 8)) * 0.6)
        cover = smoothstep(0.55, 0.68, n.z + grain * 0.32)
        return mix(rock, moss, cover if p.z > -0.1 else 0)

    island.terrain(stones, paint, triangles=16000, rough=0.026, smooth=4)

    # Vines that wind up both stacks.
    _wrap(island, Vector((-0.42, 0.04, 0)), 0.1, 1.5, 1.7, 0.4, 0.024)
    _wrap(island, Vector((0.52, 0.1, 0)), 0.15, 1.15, -1.5, 2.6, 0.021)
    # Loops that spring out of the ground like a roller coaster.
    for start, end, height, loop, width in (
        ((-0.95, -0.5), (0.0, -0.95), 0.42, 0.13, 0.027),
        ((0.15, -0.86), (0.98, -0.12), 0.62, 0.17, 0.03),
        ((0.9, 0.42), (0.1, 0.95), 0.5, 0.15, 0.026),
        ((-0.98, 0.3), (-0.35, 0.92), 0.6, 0.14, 0.026),
        ((-0.7, -0.75), (0.5, -0.8), 0.26, 0.2, 0.021),
    ):
        _loop(island, start, end, height, loop, width)

    for angle, radius, height in (
        (4.0, 0.9, 0.42),
        (5.5, 0.95, 0.5),
        (0.6, 0.98, 0.38),
        (1.5, 0.92, 0.5),
        (2.7, 0.96, 0.44),
        (3.0, 0.42, 0.14),
        (0.35, 0.58, 0.24),
    ):
        _umbrella(island, polar(angle, radius), height)

    greens = (MOSS_DARK, MOSS, MOSS_LIGHT)
    for i in range(44):
        spot = polar(i * 2.39996, 0.22 + (i % 9) * 0.095)
        tuft(island, spot, rand.uniform(0.07, 0.14), greens, 9)
    for i in range(16):
        _flower(island, polar(i * 2.39996 + 1, 0.3 + (i % 6) * 0.13))
    return island


def _vine_color(t: float, angle: float, p: Vector) -> Color:
    color = mix(VINE, VINE_LIGHT, smoothstep(-0.1, 0.35, fbm(p, 7)))
    return mix(color, VINE_DARK, smoothstep(0.05, 0.3, fbm(p, 12)) * 0.8)


def _wrap(
    island: Island, axis: Vector, low: float, high: float, turns: float, start: float, width: float
) -> None:
    path = []
    reach = 0.4
    for t in steps(54):
        angle = start + t * turns * math.tau
        hit = island.wall(axis, angle, low + (high - low) * t)
        if hit:
            distance = (Vector((hit.x, hit.y, 0)) - Vector((axis.x, axis.y, 0))).length
            # Follow the rock loosely, so that the vine hangs across the gaps.
            reach += (min(distance, 0.62) + 0.02 - reach) * 0.55
        path.append(axis + polar(angle, reach, low + (high - low) * t))
    island.tube(path, lambda t, _: width * (1 - 0.5 * t), _vine_color, sides=7)


def _loop(
    island: Island,
    start: tuple[float, float],
    end: tuple[float, float],
    height: float,
    loop: float,
    width: float,
) -> None:
    a = island.settle(*start)
    b = island.settle(*end)
    along = (b - a).normalized()
    side = along.cross(UP)
    path = []
    for t in steps(48):
        turn = smoothstep(0.22, 0.78, t) * math.tau
        point = a.lerp(b, t) + UP * height * math.sin(t * math.pi) ** 0.8
        point += along * math.sin(turn) * loop * 1.5 - UP * (1 - math.cos(turn)) * loop * 0.55
        point += side * math.sin(t * math.pi * 2) * loop * 0.7
        path.append(point - UP * 0.05 * (1 - math.sin(t * math.pi)))
    island.tube(
        path, lambda t, _: width * (1 - 0.35 * abs(t - 0.4)), _vine_color, sides=8
    )


def _umbrella(island: Island, spot: Vector, height: float) -> None:
    """Small trees with a flat, shaggy crown."""
    rand = island.random
    base = island.settle(spot.x, spot.y)
    lean = polar(rand.uniform(0, math.tau), height * 0.22)
    path = [base + UP * (height * t - 0.03) + lean * t * t for t in steps(7)]
    island.tube(path, lambda t, _: 0.02 * (1.3 - t * 0.7), lambda t, _, p: BARK, sides=6)
    for offset, size in ((0.0, 1.0), (2.2, 0.62), (4.4, 0.55)):
        crown = path[-1] + polar(offset, 0.1 if size < 1 else 0, -0.05 * (1 - size))
        skirts(
            island,
            crown - UP * 0.055,
            0.24 * size * (0.6 + height),
            0.15 * size,
            2,
            (LEAF_DARK, LEAF, LEAF_LIGHT),
        )


def _flower(island: Island, spot: Vector) -> None:
    try:
        base, normal = island.drop(spot.x, spot.y)
    except ValueError:
        return
    if normal.z < 0.7:
        return
    center = base + UP * 0.045
    verts, faces = [center], []
    for i in range(5):
        angle = i / 5 * math.tau
        n = len(verts)
        verts += [
            center + polar(angle - 0.5, 0.026, 0.012),
            center + polar(angle, 0.046, 0.02),
            center + polar(angle + 0.5, 0.026, 0.012),
        ]
        faces += [(0, n, n + 1), (0, n + 1, n + 2)]
    island.flat(
        verts,
        faces,
        lambda p, n: PETAL_LIGHT if (p - center).length < 0.01 else PETAL,
        "leaf",
        0.2,
    )
