"""Shapes that more than one island uses."""

import math
from collections.abc import Callable

from lib import UP, Color, Island, Part, mix, polar
from mathutils import Matrix, Vector

Palette = tuple[Color, Color, Color]


def box(
    island: Island,
    center: Vector,
    size: tuple[float, float, float],
    turn: float,
    color: Callable[[Vector, Vector], Color],
    tilt: float = 0.0,
    layer: str = "solid",
) -> None:
    """A block with a slightly smaller top, turned around the vertical axis."""
    spin = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")
    x, y, z = (s / 2 for s in size)
    verts = [
        center + spin @ Vector((sx * x * k, sy * y * k, sz * z))
        for sz, k in ((-1, 1.0), (1, 0.94))
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    faces = [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    island.flat(verts, faces, color, layer, 0 if layer == "glow" else 1)


def skirts(
    island: Island,
    base: Vector,
    width: float,
    height: float,
    layers: int,
    palette: Palette,
    tip: Color | None = None,
) -> None:
    """A conifer crown: stacked skirts of drooping shingles.

    tip colors the outer ends, for example with snow.
    """
    dark, middle, light = palette
    rand = island.random
    island.tube(
        [base + UP * height * 0.12, base + UP * height * 0.98],
        lambda t, _: width * 0.5 * (1 - t) + 0.004,
        lambda t, _, p: dark,
        sides=9,
    )
    for layer in range(layers):
        t = layer / layers
        spread = width * (1 - t) ** 0.85
        top = base + UP * height * (t + 0.26)
        count = max(7, round(20 * (1 - t * 0.6)))
        verts: list[Vector] = []
        faces: list[tuple[int, ...]] = []
        colors: list[Color] = []
        for row, (reach, sink) in enumerate(((1.0, 0.3), (0.72, 0.16))):
            for i in range(count):
                angle = (i + row * 0.5 + rand.uniform(-0.2, 0.2)) / count * math.tau
                reach_here = spread * reach * rand.uniform(0.82, 1.12)
                half = math.pi / count * 1.25
                droop = height * sink * rand.uniform(0.85, 1.2)
                start = len(verts)
                verts += [
                    top + polar(angle, spread * 0.1),
                    top + polar(angle - half, reach_here * 0.62, -droop * 0.5),
                    top + polar(angle, reach_here, -droop * 1.1),
                    top + polar(angle + half, reach_here * 0.62, -droop * 0.5),
                    top + polar(angle, reach_here * 0.64, -droop * 0.34),
                ]
                faces += [
                    (start, start + 1, start + 4),
                    (start + 1, start + 2, start + 4),
                    (start + 2, start + 3, start + 4),
                    (start + 3, start, start + 4),
                ]
                tone = rand.uniform(-0.1, 0.25) + t * 0.25
                edge = tip or mix(middle, light, 0.35 + tone)
                colors += [
                    dark,
                    mix(dark, middle, 0.7),
                    edge,
                    mix(dark, middle, 0.7),
                    mix(middle, light, tone),
                ]
        island.add(Part(verts, faces, colors, "leaf", occlusion=0.4))


def tuft(
    island: Island, spot: Vector, size: float, palette: Palette, blades: int = 8
) -> None:
    """A small fern or a clump of grass, only where the ground is flat enough."""
    dark, middle, light = palette
    rand = island.random
    try:
        base, normal = island.drop(spot.x, spot.y)
    except ValueError:
        return
    if normal.z < 0.7:
        return
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    colors: list[Color] = []
    for i in range(blades):
        angle = i / blades * math.tau + rand.uniform(-0.2, 0.2)
        out = polar(angle, size * rand.uniform(0.8, 1.2))
        side = UP.cross(out) * 0.2
        start = len(verts)
        bend = base + out * 0.55 + UP * size * 0.65
        verts += [base, bend + side, base + out + UP * size * 0.35, bend - side]
        faces += [(start, start + 1, start + 2), (start, start + 2, start + 3)]
        colors += [dark, middle, light, middle]
    island.add(Part(verts, faces, colors, "leaf", occlusion=0.4))
