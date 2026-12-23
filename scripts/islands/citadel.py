"""Citadel: a ruined brick tower, cut open to show the climb.

A spiral stair winds around the central pillar, past broken floors and golden
scout statues, to a platform with a star above its archway.
"""

import math

from lib import UP, Color, Island, Part, fbm, mix, polar, rgb, smoothstep, steps
from mathutils import Vector
from shapes import box, tuft
from volcanic import pool

BRICK = rgb("#a8694c")
BRICK_LIGHT = rgb("#d99a6c")
BRICK_DARK = rgb("#553038")
COOL = rgb("#5f7480")
STONE = rgb("#8b8794")
STONE_LIGHT = rgb("#c3bcbb")
STONE_DARK = rgb("#3f3d54")
GOLD = rgb("#f0b23c")
GOLD_LIGHT = rgb("#ffe48a")
GOLD_DARK = rgb("#a35f22")
LAMP = rgb("#ffc860")
GRASS = rgb("#66705f")
STAR = rgb("#3f8fd0")
STAR_LIGHT = rgb("#d6f4ff")
STAR_DARK = rgb("#1b3f86")

WALL = 0.82
HEIGHT = 1.4
FLOORS = (0.49, 0.92)
# The opening faces the camera when the island is not turned.
FRONT = -math.pi / 2


def build() -> Island:
    island = Island("citadel", seed=97)
    rand = island.random

    stones = [island.boulder((0, 0, -0.16), (1.18, 1.14, 0.3), 0.6, 30)]
    for i in range(7):
        angle = i / 7 * math.tau + rand.uniform(-0.2, 0.2)
        stones.append(
            island.boulder(
                polar(angle, rand.uniform(0.5, 0.72), rand.uniform(-0.44, -0.3)),
                (0.44, 0.44, rand.uniform(0.28, 0.42)),
            )
        )
    stones.append(island.boulder((0.04, 0, -0.78), (0.42, 0.42, 0.46)))
    for i in range(10):
        angle = i / 10 * math.tau + 0.2
        size = rand.uniform(0.1, 0.18)
        stones.append(island.boulder(polar(angle, 1.03, -0.02), (size, size, size), 0.7, 16))

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        rock = mix(STONE, STONE_DARK, smoothstep(-0.2, 0.4, fbm(p, 2.4)) * 0.8)
        rock = mix(rock, STONE_LIGHT, smoothstep(0.08, 0.3, curve) * 0.5)
        rock = mix(rock, STONE_DARK, smoothstep(-0.2, -1, p.z) * 0.6)
        top = mix(GRASS, STONE_DARK, smoothstep(-0.1, 0.4, fbm(p, 3)) * 0.6)
        return mix(rock, top, smoothstep(0.55, 0.7, n.z + fbm(p, 5) * 0.3) if p.z > -0.1 else 0)

    island.terrain(stones, paint, triangles=9000, rough=0.022, smooth=6)
    level = island.drop(0.3, 0)[0].z

    _wall(island, level)
    _pillar(island, level)
    _floor(island, level + 0.015, 0.0, WALL - 0.04, 0.0)
    for i, z in enumerate(FLOORS):
        _floor(island, level + z, 0.42 if i == 0 else 0.5, WALL - 0.02, 1.32 if i == 0 else 1.6)
    _summit(island, level + HEIGHT)

    # The crucible of lava, and the statues on every floor.
    _crucible(island, Vector((-0.3, -0.52, level + 0.02)))
    for angle, radius, z, size, tilt in (
        (FRONT + 0.75, 0.62, 0.02, 0.27, 0),
        (FRONT + math.pi + 0.9, 0.62, FLOORS[0] + 0.02, 0.24, 0),
        (FRONT + math.pi - 0.1, 0.64, FLOORS[0] + 0.02, 0.24, 0),
        (FRONT + math.pi - 1.1, 0.62, FLOORS[0] + 0.02, 0.24, 0.35),
        (FRONT + math.pi + 0.5, 0.66, FLOORS[1] + 0.02, 0.22, 0),
        (FRONT + math.pi - 0.7, 0.66, FLOORS[1] + 0.02, 0.22, 0),
    ):
        _statue(island, polar(angle, radius, level + z), size, angle + math.pi, tilt)

    for angle, top, bottom in ((FRONT + 1.5, 1.24, 0.54), (FRONT - 1.62, 1.14, 0.3)):
        _chain(island, polar(angle, WALL - 0.16, level + top), polar(angle, WALL - 0.2, level + bottom))
    _star_stones(island, level)

    greens = (STONE_DARK, GRASS, STONE_LIGHT)
    for i in range(20):
        tuft(island, polar(i * 2.39996, 0.96 + (i % 3) * 0.06), 0.08, greens, 6)
    # Fallen bricks around the opening.
    for i in range(26):
        spot = polar(FRONT + rand.uniform(-1.3, 1.3), rand.uniform(0.86, 1.08))
        try:
            base, _ = island.drop(spot.x, spot.y)
        except ValueError:
            continue
        _brick(island, base + UP * 0.02, (0.08, 0.12, 0.06), rand.uniform(0, 3), rand.uniform(-0.4, 0.4))
    return island


def _brick(
    island: Island,
    center: Vector,
    size: tuple[float, float, float],
    turn: float,
    tilt: float = 0,
    cool: float = 0,
) -> None:
    tone = island.random.uniform(0, 0.7)
    base = mix(mix(BRICK, BRICK_LIGHT, tone), BRICK_DARK, island.random.uniform(0, 0.5))
    base = mix(base, COOL, cool)

    def color(p: Vector, n: Vector) -> Color:
        return mix(base, BRICK_LIGHT, 0.45) if n.z > 0.5 else base

    box(island, center, size, turn, color, tilt)


def _wall_top(angle: float) -> float:
    """Height of the ruined wall. It is lowest at the opening in front."""
    gap = abs(math.remainder(angle - FRONT, math.tau))
    ruin = fbm(polar(angle, 1), 2.4) * 0.28
    return HEIGHT * smoothstep(0.62, 1.75, gap + ruin * 0.6) + 0.1 + ruin * 0.3


def _wall(island: Island, level: float) -> None:
    rand = island.random
    courses = 17
    tall = HEIGHT / courses
    windows = [(FRONT + math.pi + turn, z) for turn in (-1.15, -0.35, 0.45, 1.25) for z in (0.31, 0.74, 1.14)]
    for course in range(courses):
        z = tall * (course + 0.5)
        count = 40
        for i in range(count):
            angle = (i + course % 2 * 0.5) / count * math.tau
            if z > _wall_top(angle):
                continue
            if any(
                abs(math.remainder(angle - a, math.tau)) < 0.1 and abs(z - w) < 0.12
                for a, w in windows
            ):
                continue
            taper = WALL + 0.05 * (1 - z / HEIGHT) ** 2
            _brick(
                island,
                polar(angle, taper + rand.uniform(-0.008, 0.012), level + z),
                (0.11, taper * math.tau / count * 0.96, tall * 0.94),
                angle,
                cool=0.55 * smoothstep(0.0, 0.35, fbm(polar(angle, 1, z), 1.6)),
            )
    # Battlements where the wall still has its full height.
    for i in range(18):
        angle = i / 18 * math.tau
        if _wall_top(angle) < HEIGHT:
            continue
        _brick(island, polar(angle, WALL + 0.02, level + HEIGHT + 0.06), (0.14, 0.16, 0.13), angle)
    for angle, z in windows:
        if z + 0.14 > _wall_top(angle):
            continue
        center = polar(angle, WALL, level + z)
        box(island, center, (0.03, 0.13, 0.2), angle, lambda p, n: LAMP, layer="glow")
        for offset in (-1, 1):
            post = center + polar(angle + math.pi / 2, offset * 0.078)
            box(island, post, (0.16, 0.026, 0.25), angle, _gold)
        box(island, center + UP * 0.125, (0.17, 0.19, 0.03), angle, _gold)
        box(island, center - UP * 0.125, (0.2, 0.19, 0.03), angle, _gold)


def _gold(p: Vector, n: Vector) -> Color:
    return mix(mix(GOLD, GOLD_DARK, smoothstep(0.2, -0.8, n.z)), GOLD_LIGHT, smoothstep(0.3, 0.9, n.z))


def _pillar(island: Island, level: float) -> None:
    """The hollow center with a stair that climbs around it."""
    courses = 18
    tall = HEIGHT / courses
    island.tube(
        [Vector((0, 0, level)), Vector((0, 0, level + HEIGHT))],
        lambda t, _: 0.17,
        lambda t, _, p: BRICK_DARK,
        sides=14,
    )
    for course in range(courses):
        for i in range(10):
            angle = (i + course % 2 * 0.5) / 10 * math.tau
            _brick(
                island,
                polar(angle, 0.17, level + tall * (course + 0.5)),
                (0.07, 0.108, tall * 0.94),
                angle,
                cool=0.3,
            )
    treads = 52
    for i in range(treads):
        t = i / treads
        # Two steps are missing, as in the game.
        if i in (19, 20, 36):
            continue
        angle = FRONT - 0.7 + t * math.tau * 2.35
        _brick(
            island,
            polar(angle, 0.31, level + 0.03 + t * (HEIGHT - 0.03)),
            (0.23, 0.12, 0.05),
            angle,
            cool=0.15,
        )


def _floor(island: Island, z: float, inner: float, outer: float, missing: float) -> None:
    """A ring of flagstones with a golden edge. missing is half the open angle."""
    rand = island.random
    count = 34
    for i in range(count):
        angle = i / count * math.tau
        gap = abs(math.remainder(angle - FRONT, math.tau))
        if gap < missing + rand.uniform(-0.1, 0.12):
            continue
        rows = 3
        for row in range(rows):
            if missing and row == 0 and rand.random() < 0.16:
                continue
            deep = (outer - inner) / rows
            radius = inner + deep * (row + 0.5)
            _brick(
                island,
                polar(angle, radius, z),
                (deep * 0.96, radius * math.tau / count * 0.96, 0.06),
                angle,
                cool=0.45,
            )
    if not missing:
        return
    path = [
        polar(FRONT + missing + 0.1 + t * (math.tau - 2 * missing - 0.2), inner - 0.005, z + 0.01)
        for t in steps(40)
    ]
    island.tube(path, lambda t, _: 0.02, lambda t, a, p: mix(GOLD, GOLD_LIGHT, 0.4), sides=6)


def _summit(island: Island, z: float) -> None:
    """The platform on top, with statues around an archway and its star."""
    for radius, count in ((0.08, 5), (0.22, 13), (0.36, 20)):
        for i in range(count):
            angle = i / count * math.tau
            _brick(
                island,
                polar(angle, radius, z),
                (0.135, radius * math.tau / count * 0.97, 0.08),
                angle,
                cool=0.2,
            )
    path = [polar(a * math.tau, 0.435, z) for a in steps(41)]
    island.tube(path, lambda t, _: 0.026, lambda t, a, p: mix(GOLD, GOLD_LIGHT, 0.4), sides=6)

    top = z + 0.04
    for x in (-0.15, 0.15):
        box(island, Vector((x, 0.1, top + 0.13)), (0.07, 0.08, 0.26), 0, _gold)
    arch = [
        Vector((-0.15 * math.cos(t * math.pi), 0.1, top + 0.26 + 0.13 * math.sin(t * math.pi)))
        for t in steps(13)
    ]
    island.tube(arch, lambda t, _: 0.038, lambda t, a, p: mix(GOLD, GOLD_LIGHT, 0.3), sides=8)
    _star(island, Vector((0, 0.1, top + 0.53)), 0.12)
    for angle in (FRONT - 0.95, FRONT + 0.95, math.pi - 0.45, 0.45):
        _statue(island, polar(angle, 0.34, top), 0.21, angle, 0)


def _star(island: Island, center: Vector, size: float) -> None:
    rim = []
    for i in range(10):
        angle = math.pi / 2 + i / 10 * math.tau
        reach = size if i % 2 == 0 else size * 0.45
        rim.append(center + Vector((math.cos(angle) * reach, 0, math.sin(angle) * reach)))
    verts = [*rim, center + Vector((0, 0.04, 0)), center - Vector((0, 0.04, 0))]
    faces = []
    for i in range(10):
        faces += [(10, i, (i + 1) % 10), (11, (i + 1) % 10, i)]
    island.flat(verts, faces, lambda p, n: mix(LAMP, GOLD_LIGHT, 0.5), "glow", 0)


def _statue(island: Island, foot: Vector, size: float, facing: float, tilt: float) -> None:
    """A golden scout: pedestal, body, big round head and hat."""
    lean = polar(facing + math.pi / 2, math.sin(tilt)) + UP * math.cos(tilt)

    def color(t: float, angle: float, p: Vector) -> Color:
        return mix(mix(GOLD_DARK, GOLD, 0.35 + t), GOLD_LIGHT, smoothstep(0.55, 1, t) * 0.5)

    # radius, height: the outline is turned around the axis like on a lathe.
    outline = (
        (0.3, 0.0), (0.3, 0.1), (0.2, 0.11), (0.17, 0.2), (0.2, 0.36), (0.13, 0.48),
        (0.12, 0.5), (0.21, 0.56), (0.24, 0.66), (0.22, 0.76), (0.32, 0.79), (0.3, 0.82),
        (0.17, 0.84), (0.13, 0.95), (0.02, 1.0),
    )  # fmt: skip
    path = [foot + lean * height * size for _, height in outline]
    widths = [radius * size for radius, _ in outline]
    last = len(outline) - 1
    island.tube(path, lambda t, _: widths[round(t * last)], color, sides=10)
    for side in (-1, 1):
        shoulder = foot + lean * size * 0.43 + polar(facing + side * math.pi / 2, size * 0.14)
        hand = foot + lean * size * 0.24 + polar(facing + side * 0.9, size * 0.24)
        island.tube(
            [shoulder, shoulder.lerp(hand, 0.5) - lean * size * 0.02, hand],
            lambda t, _: size * 0.05,
            color,
            sides=6,
        )


def _crucible(island: Island, foot: Vector) -> None:
    outline = ((0.1, 0), (0.12, 0.02), (0.05, 0.05), (0.06, 0.08), (0.15, 0.13), (0.17, 0.18), (0.14, 0.18), (0.13, 0.15))
    path = [foot + UP * height for _, height in outline]
    last = len(outline) - 1
    island.tube(
        path,
        lambda t, _: outline[round(t * last)][0],
        lambda t, a, p: mix(GOLD_DARK, GOLD_LIGHT, t),
        sides=16,
    )
    before = len(island.parts)
    pool(island, foot.z + 0.17, lambda a: 0.142, rings=2, sides=16)
    for part in island.parts[before:]:
        part.verts = [v + Vector((foot.x, foot.y, 0)) for v in part.verts]


def _chain(island: Island, top: Vector, bottom: Vector) -> None:
    """Links that turn by a quarter each time."""
    count = round((top - bottom).length / 0.05)
    for i in range(count):
        center = top.lerp(bottom, (i + 0.5) / count)
        side = polar(i * math.pi / 2 + 0.4, 0.02)
        ring = [
            center + side * math.cos(t * math.tau) + UP * 0.034 * math.sin(t * math.tau)
            for t in steps(9)
        ]
        island.tube(ring, lambda t, _: 0.0075, lambda t, a, p: GOLD, sides=4, occlusion=0.5)


def _star_stones(island: Island, level: float) -> None:
    """Petrifying stones: deep blue, with specks like a night sky."""
    stones = [
        island.boulder(polar(angle, radius, level + z), (size, size, size * 0.8), 0.7, 16)
        for angle, radius, z, size in (
            (FRONT + math.pi - 0.5, WALL - 0.13, 0.72, 0.13),
            (FRONT + math.pi + 1.3, WALL - 0.12, 0.3, 0.14),
            (FRONT - 1.25, WALL - 0.12, 0.2, 0.13),
            (FRONT + math.pi + 0.2, WALL + 0.09, 0.7, 0.14),
            (FRONT + math.pi - 1.2, WALL + 0.1, 0.34, 0.15),
            (FRONT + math.pi + 1.0, WALL + 0.09, 0.98, 0.12),
        )
    ]

    def paint(p: Vector, n: Vector, curve: float) -> Color:
        color = mix(STAR, STAR_DARK, smoothstep(-0.25, 0.3, fbm(p, 4)))
        color = mix(color, STAR_LIGHT, smoothstep(0.06, 0.24, curve) * 0.5)
        return mix(color, STAR_LIGHT, smoothstep(0.34, 0.42, fbm(p, 24)))

    island.terrain(
        stones, paint, triangles=4200, voxel=0.014, rough=0.012, smooth=3, ground=False, occlusion=0.5
    )
