"""The campsite next to the countdown: a rocky outcrop with a fire and seats.

The outcrop continues below the screen. The website draws the flame itself.
"""

import math

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep
from mathutils import Matrix, Vector
from shapes import box, tuft

STONE = rgb("#8f7f96")
STONE_DARK = rgb("#4a3a58")
STONE_LIGHT = rgb("#c9b3b8")
ROCK = rgb("#75597f")
ROCK_DARK = rgb("#41305a")
GRASS = rgb("#8a8a4a")
GRASS_DARK = rgb("#4d5a45")
GRASS_LIGHT = rgb("#c9b45e")
SOIL = rgb("#8a5648")
WOOD = rgb("#8a4a33")
WOOD_DARK = rgb("#3b1f2b")
CUT = rgb("#f0c890")
EMBER = rgb("#ff8a3c")
LEATHER = rgb("#86431f")
LEATHER_DARK = rgb("#552616")
HOLLOW = rgb("#2a1210")
RED = rgb("#e8301a")
MUSTARD = rgb("#e29c24")
# A little larger than life, so that it reads at the size it has on the page.
PACK_SIZE = 1.35


def build() -> Island:
    island = Island("campfire", seed=5, lowest=-0.6)
    rand = island.random

    ground = [
        island.boulder((-0.25, 0, -1.0), (1.45, 1.05, 1.05), 0.9, 34),
        island.boulder((0.35, -0.1, -1.0), (0.95, 0.95, 1.0), 0.9, 28),
        island.boulder((-1.25, 0.1, -0.7), (0.7, 0.7, 0.5), 0.6, 22),
        island.boulder((-0.5, 0, -1.4), (1.6, 1.0, 0.9), 0.8, 26),
        island.boulder((0.7, -0.2, -1.3), (0.9, 0.8, 0.7), 0.5, 22),
        island.boulder((-1.7, 0.0, -1.5), (0.8, 0.7, 0.7), 0.5, 22),
    ]

    def paint_ground(p: Vector, n: Vector, curve: float) -> Color:
        grain = fbm(p, 4)
        rock = mix(ROCK, ROCK_DARK, smoothstep(-0.1, 0.4, grain) * 0.7)
        rock = mix(rock, STONE_LIGHT, smoothstep(0.08, 0.3, curve) * 0.35)
        near = math.hypot(p.x, p.y)
        grass = mix(GRASS, GRASS_DARK, smoothstep(-0.1, 0.35, fbm(p, 3)))
        # Worn soil around the fire, lit by it.
        grass = mix(grass, SOIL, 1 - smoothstep(0.55, 0.95, near + grain * 0.3))
        color = mix(rock, grass, smoothstep(0.5, 0.65, n.z + grain * 0.25))
        return mix(color, EMBER, (1 - smoothstep(0.3, 1.25, near)) * 0.55)

    island.terrain(ground, paint_ground, triangles=6000, smooth=6, voxel=0.03)

    level, _ = island.drop(0, 0)
    stones = [
        island.boulder(
            polar(i / 9 * math.tau + rand.uniform(-0.08, 0.08), 0.5, level.z + 0.05),
            (rand.uniform(0.15, 0.2), rand.uniform(0.15, 0.2), rand.uniform(0.13, 0.18)),
            0.8,
        )
        for i in range(9)
    ]

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        color = mix(STONE, STONE_DARK, smoothstep(-0.1, 0.4, fbm(p, 4)) * 0.7)
        color = mix(color, STONE_LIGHT, smoothstep(0.06, 0.28, curve) * 0.7)
        # Firelight on the inner faces.
        inward = -(p.x * n.x + p.y * n.y) / max(0.01, math.hypot(p.x, p.y))
        return mix(color, EMBER, smoothstep(0.1, 0.9, inward) * 0.75)

    island.terrain(stones, paint, triangles=3000, smooth=4, ground=False)

    for i in range(6):
        angle = i / 6 * math.tau + 0.3
        foot = polar(angle, 0.36, level.z + 0.03)
        head = polar(angle + math.pi, 0.06, level.z + 0.44 + 0.05 * (i % 2))
        _log(island, foot, head, 0.062, burnt=0.8)

    # Two seats and a backpack.
    _log(island, _on(island, -1.08, 0.1, 0.1), _on(island, -0.62, 0.48, 0.1), 0.115)
    _log(island, _on(island, 0.62, 0.42, 0.09), _on(island, 0.1, 0.72, 0.09), 0.1)
    _backpack(island, _on(island, -1.13, -0.34, 0.01))

    for i in range(18):
        spot = polar(i * 2.39996, 0.72 + (i % 5) * 0.14)
        try:
            tuft(island, spot, rand.uniform(0.07, 0.13), (GRASS_DARK, GRASS, GRASS_LIGHT), 6)
        except ValueError:
            continue
    return island


def _on(island: Island, x: float, y: float, lift: float) -> Vector:
    return island.drop(x, y)[0] + UP * lift


def _log(island: Island, foot: Vector, head: Vector, width: float, burnt: float = 0) -> None:
    def bark(t: float, a: float, p: Vector) -> Color:
        color = mix(WOOD, WOOD_DARK, smoothstep(-0.1, 0.3, fbm(p, 9)))
        return mix(color, WOOD_DARK, smoothstep(0.4, 1, t) * burnt)

    path = [foot.lerp(head, t / 5) for t in range(6)]
    island.tube(path, lambda t, a: width * (1 + 0.08 * math.cos(a * 3)), bark, sides=10)
    along = (head - foot).normalized()
    for end, sign in ((foot, -1), (head, 1)):
        if burnt and sign > 0:
            continue
        island.tube(
            [end + along * sign * 0.001, end + along * sign * 0.006],
            lambda t, _: width * 0.84,
            lambda t, _, p: CUT,
            sides=10,
            occlusion=0.4,
        )


def _backpack(island: Island, base: Vector) -> None:
    """The backpack from PEAK: an open sack with a red pocket and two red loops,
    on top of a rolled sleeping mat. Local coordinates: -Y is the front."""
    spin = Matrix.Rotation(0.3, 3, "Z")

    def at(x: float, y: float, z: float) -> Vector:
        return base + spin @ Vector((x, y, z)) * PACK_SIZE

    def cord(
        points: list[tuple[float, float, float]],
        width: float,
        color: Color,
        sides: int = 8,
    ) -> None:
        island.tube(
            [at(*p) for p in points],
            lambda t, _: width * PACK_SIZE,
            lambda t, a, p: color,
            sides=sides,
            occlusion=0.4,
        )

    # The sack, lofted from rounded rectangles: up the outside, over the rim and
    # down to a dark floor inside. Each ring is (height, width, depth, color).
    rings = [
        (0.085, 0.27, 0.17, LEATHER_DARK),
        (0.11, 0.32, 0.22, LEATHER),
        (0.19, 0.345, 0.24, LEATHER),
        (0.32, 0.32, 0.22, LEATHER),
        (0.415, 0.275, 0.19, LEATHER),
        (0.435, 0.285, 0.2, LEATHER),
        (0.432, 0.235, 0.155, LEATHER_DARK),
        (0.33, 0.21, 0.135, HOLLOW),
    ]
    sides = 24
    verts: list[Vector] = []
    colors: list[Color] = []
    for z, width, depth, color in rings:
        for i in range(sides):
            angle = i / sides * math.tau
            x, y = math.cos(angle), math.sin(angle)
            x = math.copysign(abs(x) ** 0.55, x) * width / 2
            y = math.copysign(abs(y) ** 0.55, y) * depth / 2
            verts.append(at(x, y, z))
            colors.append(color)
    faces: list[tuple[int, ...]] = []
    for ring in range(len(rings) - 1):
        for i in range(sides):
            a, b = ring * sides + i, ring * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(sides))[::-1])
    faces.append(tuple(range(len(verts) - sides, len(verts))))
    island.add(Part(verts, faces, colors, occlusion=0.5))

    # Red front pocket, with stitches.
    box(island, at(0, -0.125, 0.165), _sized(0.2, 0.055, 0.08), 0.3, lambda p, n: LEATHER)
    box(island, at(0, -0.135, 0.215), _sized(0.23, 0.065, 0.075), 0.3, lambda p, n: RED)
    for x in (-0.055, 0.055):
        cord([(x - 0.018, -0.172, 0.208), (x + 0.018, -0.172, 0.222)], 0.008, HOLLOW)
    cord(
        [(-0.018, -0.172, 0.207), (0, -0.172, 0.225), (0.018, -0.172, 0.207)],
        0.008,
        HOLLOW,
    )

    # The drawstring: two stitches, a toggle and its ends.
    for side in (-1, 1):
        cord(
            [(side * 0.1, -0.11, 0.37), (side * 0.055, -0.118, 0.35)],
            0.01,
            HOLLOW,
        )
        cord([(0, -0.122, 0.325), (side * 0.028, -0.125, 0.285)], 0.008, HOLLOW)
    cord([(-0.027, -0.124, 0.327), (0.027, -0.124, 0.327)], 0.017, MUSTARD)

    # Red loops on the sides.
    for side in (-1, 1):
        cord(
            [
                (side * x, -0.06, z)
                for x, z in (
                    (0.15, 0.345),
                    (0.22, 0.345),
                    (0.253, 0.32),
                    (0.253, 0.265),
                    (0.225, 0.238),
                    (0.155, 0.245),
                )
            ],
            0.022,
            RED,
        )

    # The hang loop at the back of the rim.
    cord(
        [
            (-0.045, 0.085, 0.425),
            (-0.035, 0.085, 0.485),
            (0, 0.085, 0.498),
            (0.035, 0.085, 0.485),
            (0.045, 0.085, 0.425),
        ],
        0.015,
        MUSTARD,
    )

    # The rolled sleeping mat, a strap around it and the spiral of each end.
    y, z, length, radius = -0.07, 0.072, 0.215, 0.078
    cord([(-length, y, z), (length, y, z)], radius, MUSTARD, sides=14)
    cord([(-0.028, y, z), (0.028, y, z)], radius + 0.007, HOLLOW, sides=14)
    for side in (-1, 1):
        x = side * (length + 0.002)
        coil = []
        for i in range(22):
            angle, reach = i * 0.55, radius * (0.82 - i * 0.033)
            coil.append((x, y + math.cos(angle) * reach, z + math.sin(angle) * reach))
        cord(coil, 0.007, LEATHER, sides=5)


def _sized(x: float, y: float, z: float) -> tuple[float, float, float]:
    return x * PACK_SIZE, y * PACK_SIZE, z * PACK_SIZE
