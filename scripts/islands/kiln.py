"""The Kiln: the inside of a tall volcano, cut open to show the climb.

Rock bridges cross the shaft above a pool of lava, and hot rocks glow in the walls.
"""

import math

from lib import UP, Color, Island, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from volcanic import EMBER, HOT, crack, fall, hot_rocks, pool

OUTSIDE = rgb("#6e3034")
OUTSIDE_DARK = rgb("#2b1018")
INSIDE = rgb("#c4502c")
INSIDE_LIGHT = rgb("#ee8a45")
INSIDE_DARK = rgb("#6b1f1e")
ASH = rgb("#8d5a4c")
LAKE = 0.03
TOP = 1.86
# The opening faces the camera when the island is not turned.
FRONT = -math.pi / 2


def _shell(z: float) -> float:
    """Middle of the wall: wide at the foot, narrow at the crater."""
    t = min(1, max(0, z / TOP))
    return 0.93 - 0.44 * t**0.8


def _opening(z: float) -> float:
    """Half of the cut-away angle. It closes toward the crater."""
    return 1.12 - 0.5 * smoothstep(0.5, TOP, z)


def build() -> Island:
    island = Island("kiln", seed=71)
    rand = island.random

    stones = [island.boulder((0, 0, -0.26), (1.16, 1.12, 0.3), 0.75, 28)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.72), rand.uniform(-0.5, -0.38)),
                (0.43, 0.43, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0, 0, -0.86), (0.42, 0.42, 0.44)))

    stones.append(_wall(island))
    # Ledges to climb on, inside the shaft and outside it.
    for i in range(34):
        z = 0.18 + i / 34 * 1.5
        angle = FRONT + math.pi + math.sin(i * 2.4) * 1.75
        size = rand.uniform(0.07, 0.125)
        stones.append(
            island.boulder(polar(angle, _shell(z) - 0.1, z), (size, size, size * 0.75), 0.5, 14)
        )
    for i in range(22):
        z = 0.02 + (i / 22) ** 1.5 * 1.3
        angle = FRONT + math.pi + math.sin(i * 1.9) * 1.9
        size = rand.uniform(0.1, 0.19)
        stones.append(
            island.boulder(polar(angle, _shell(z) + 0.08, z), (size, size, size * 0.8), 0.55, 14)
        )
    # The long platform from the entrance to the middle, and stones in the lava.
    for y, size in ((-1.04, 0.2), (-0.84, 0.18), (-0.64, 0.17), (-0.44, 0.17), (-0.24, 0.19)):
        stones.append(
            island.boulder((0.03 * math.sin(y * 9), y, LAKE + 0.01), (size, 0.17, 0.1), 0.6, 16)
        )
    for x, y, size in ((-0.42, -0.2, 0.11), (0.4, -0.1, 0.12), (0.3, 0.3, 0.12), (-0.28, 0.34, 0.13)):
        stones.append(island.boulder((x, y, LAKE), (size, size, 0.12), 0.7, 14))
    for i in range(13):
        angle = FRONT + (i / 12 - 0.5) * 2.1
        if abs(angle - FRONT) < 0.16 or abs(angle - FRONT - 0.62) < 0.16:
            continue
        size = rand.uniform(0.11, 0.16)
        stones.append(island.boulder(polar(angle, 1.03, 0), (size, size, size * 1.1), 0.7, 14))
    # Bridges from wall to wall.
    for angle, z, bend, width in (
        (0.35, 0.56, 0.1, 0.075),
        (2.2, 0.98, -0.06, 0.07),
        (1.1, 1.36, 0.08, 0.062),
    ):
        a = polar(angle, _shell(z) - 0.02, z - 0.03)
        b = polar(angle + 2.5, _shell(z) - 0.02, z + bend)
        for t in steps(13):
            point = a.lerp(b, t) + UP * 0.07 * math.sin(t * math.pi)
            thick = width * (1.35 - 0.6 * math.sin(t * math.pi)) * rand.uniform(0.9, 1.15)
            stones.append(island.boulder(point, (thick * 1.2, thick * 1.2, thick), 0.7, 12))

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        radius = math.hypot(p.x, p.y)
        inward = -(p.x * n.x + p.y * n.y) / max(0.01, radius)
        within = 1 - smoothstep(-0.07, 0.04, radius - _shell(p.z))
        within = max(within, smoothstep(0.1, 0.6, inward) * 0.6) if p.z > -0.05 else 0
        lines = crack(p, 6.5)
        outer = mix(OUTSIDE, OUTSIDE_DARK, smoothstep(-0.2, 0.4, fbm(p, 2.4)) * 0.7)
        outer = mix(outer, ASH, smoothstep(0.5, 0.75, n.z + fbm(p, 5) * 0.4) * 0.7)
        outer = mix(outer, ASH, smoothstep(0.08, 0.3, curve) * 0.4)
        outer = mix(outer, OUTSIDE_DARK, smoothstep(-0.3, -1.1, p.z) * 0.5)
        inner = mix(INSIDE, INSIDE_DARK, smoothstep(-0.1, 0.4, fbm(p, 2.8)) * 0.6)
        inner = mix(inner, INSIDE_LIGHT, smoothstep(0.05, 0.25, curve) * 0.55)
        color = mix(outer, inner, within)
        color = mix(color, OUTSIDE_DARK, lines * 0.6)
        # Light from the lava fades on the way up the shaft.
        glow = (1 - smoothstep(LAKE, 0.95, p.z)) * within
        glow *= 0.45 + 0.55 * smoothstep(0.4, -0.5, n.z)
        color = mix(color, EMBER, glow * 0.8)
        return mix(color, HOT, (1 - smoothstep(LAKE, LAKE + 0.13, p.z)) * within * 0.7)

    island.terrain(
        stones, paint, triangles=22000, rough=0.018, smooth=3, voxel=0.02, occlusion=0.75
    )

    pool(island, LAKE, lambda a: 0.98)
    fall(island, FRONT + 0.62, 0.13, (1.03, LAKE + 0.012), 0.85, 0.17)

    spots = []
    for i, (turn, z) in enumerate(
        ((0.7, 0.42), (-0.9, 0.62), (0.15, 0.86), (1.15, 1.02), (-0.5, 1.2), (0.55, 1.46), (-1.4, 0.3))
    ):
        size = 0.1 if i % 2 else 0.085
        spots.append((polar(FRONT + math.pi + turn, _shell(z) - 0.1, z), size))
    for turn, z in ((-0.6, 0.5), (0.8, 0.9), (0.1, 1.3), (1.5, 0.36), (-1.4, 1.0)):
        spots.append((polar(FRONT + math.pi + turn, _shell(z) + 0.1, z), 0.095))
    hot_rocks(island, spots)
    return island


def _wall(island: Island) -> tuple[list[Vector], list[tuple[int, ...]]]:
    """The mountain itself: a thick cone with a ragged opening in front."""
    rows, columns = 26, 72
    verts: list[Vector] = []
    for side in (1, -1):
        for row in range(rows):
            t = row / (rows - 1)
            for column in range(columns):
                across = column / (columns - 1) * 2 - 1
                crater = TOP + fbm(polar(across * 3, 1), 2.5) * 0.22
                z = -0.14 + (crater + 0.14) * t
                ragged = fbm(Vector((math.copysign(3, across), z * 2.6, 0)), 1.5) * 0.3
                half = math.pi - _opening(z) - ragged * abs(across) ** 6
                angle = FRONT + math.pi + across * half
                thick = 0.085 - 0.02 * t
                folds = fbm(polar(angle, 1, z * 0.5), 2.6) * 0.09
                radius = _shell(z) + side * thick + folds * (1 if side > 0 else 0.5)
                # The foot of the mountain spreads out.
                radius += 0.12 * max(0, 0.3 - t) if side > 0 else 0
                verts.append(polar(angle, radius, z))
    inner = rows * columns
    faces: list[tuple[int, ...]] = []
    for row in range(rows - 1):
        for column in range(columns - 1):
            a = row * columns + column
            faces.append((a, a + 1, a + columns + 1, a + columns))
            b = a + inner
            faces.append((b, b + columns, b + columns + 1, b + 1))
    for column in range(columns - 1):
        a, top = column, (rows - 1) * columns + column
        faces.append((a, a + inner, a + inner + 1, a + 1))
        faces.append((top, top + 1, top + inner + 1, top + inner))
    for row in range(rows - 1):
        a, end = row * columns, row * columns + columns - 1
        faces.append((a, a + columns, a + columns + inner, a + inner))
        faces.append((end, end + inner, end + columns + inner, end + columns))
    return verts, faces
