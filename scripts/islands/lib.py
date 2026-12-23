"""Small modelling toolkit used by build.py to generate the biome islands.

An island is a list of parts. Each part has vertices, faces and one color per
vertex, and belongs to a layer. Every layer becomes one node in the .glb, so the
website can give it its own material and movement:

    solid  rock, trunks and other rigid things
    leaf   foliage that sways in the wind (drawn double sided)
    petal  like leaf, but lit softly as one mass of blossom
    water  the sea
    lava   molten rock; the website paints its moving surface
    glow   rock with hot cracks, lamps and other things that shine
"""

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

Color = tuple[float, float, float]
UP = Vector((0, 0, 1))


def rgb(value: str) -> Color:
    """Convert an sRGB hex string to linear color, which is what glTF stores."""
    channels = (int(value[i : i + 2], 16) / 255 for i in (1, 3, 5))
    r, g, b = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    )
    return r, g, b


def mix(a: Color, b: Color, t: float) -> Color:
    t = min(1.0, max(0.0, t))
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
    )


def scale_color(color: Color, amount: float) -> Color:
    return color[0] * amount, color[1] * amount, color[2] * amount


def smoothstep(low: float, high: float, value: float) -> float:
    t = min(1.0, max(0.0, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def fbm(point: Vector, frequency: float, octaves: int = 3) -> float:
    """Layered noise, roughly in the range -1 to 1."""
    total, amplitude = 0.0, 0.6
    for _ in range(octaves):
        total += noise.noise(point * frequency) * amplitude
        frequency *= 2.1
        amplitude *= 0.5
    return total


def polar(angle: float, radius: float, z: float = 0) -> Vector:
    return Vector((math.cos(angle) * radius, math.sin(angle) * radius, z))


def steps(count: int) -> list[float]:
    """Evenly spaced values from 0 to 1."""
    return [i / (count - 1) for i in range(count)]


@dataclass
class Part:
    verts: list[Vector]
    faces: list[tuple[int, ...]]
    colors: list[Color]
    layer: str = "solid"
    # How strongly baked shadow darkens this part.
    occlusion: float = 1.0


@dataclass
class Island:
    name: str
    seed: int
    parts: list[Part] = field(default_factory=list)
    ground: BVHTree | None = None
    # Ground below this height is the underside, where nothing can stand.
    lowest: float = -0.05

    def __post_init__(self) -> None:
        self.random = random.Random(self.seed)
        noise.seed_set(self.seed)

    def add(self, part: Part) -> Part:
        self.parts.append(part)
        return part

    def drop(self, x: float, y: float, top: float = 5) -> tuple[Vector, Vector]:
        """Find the ground below a point. Returns the position and the normal."""
        assert self.ground, "Build the terrain first"
        position, normal, _, _ = self.ground.ray_cast(Vector((x, y, top)), -UP)
        if position is None or normal is None or position.z < self.lowest:
            raise ValueError(f"No ground at {x:.2f}, {y:.2f}")
        return position, normal

    def settle(self, x: float, y: float) -> Vector:
        """Like drop, but a point past the edge slides inward to the ground."""
        for step in range(12):
            try:
                return self.drop(x * (1 - step * 0.04), y * (1 - step * 0.04))[0]
            except ValueError:
                continue
        raise ValueError(f"No ground near {x:.2f}, {y:.2f}")

    def is_level(self, base: Vector, offset: Vector) -> bool:
        """Whether the ground next to a point is at about the same height."""
        try:
            near, _ = self.drop(base.x + offset.x, base.y + offset.y, base.z + 0.3)
        except ValueError:
            return False
        return abs(near.z - base.z) < 0.1

    def wall(self, axis: Vector, angle: float, z: float) -> Vector | None:
        """Find the rock surface around a vertical axis, from the outside."""
        assert self.ground, "Build the terrain first"
        out = polar(angle, 1)
        start = Vector((axis.x, axis.y, z)) + out * 2
        return self.ground.ray_cast(start, -out, 2)[0]

    # -- Terrain -----------------------------------------------------------

    def boulder(
        self,
        center: Sequence[float],
        size: Sequence[float],
        flat_top: float = 0.6,
        points: int = 18,
    ) -> tuple[list[Vector], list[tuple[int, ...]]]:
        """A chunky convex stone with a flattened top, so that sand can settle."""
        mesh = bmesh.new()
        turn = Matrix.Rotation(self.random.uniform(0, math.tau), 3, "Z")
        for i in range(points):
            # Fibonacci sphere with jitter: even coverage, irregular faces.
            z = 1 - 2 * (i + 0.5) / points
            angle = i * 2.39996 + self.random.uniform(-0.35, 0.35)
            point = polar(angle, math.sqrt(1 - z * z), z)
            point *= self.random.uniform(0.86, 1.14)
            point.z = min(point.z, flat_top + self.random.uniform(-0.05, 0.05))
            point = turn @ point
            mesh.verts.new(
                Vector(center) + Vector(p * s for p, s in zip(point, size, strict=True))
            )
        hull = bmesh.ops.convex_hull(mesh, input=mesh.verts)
        loose = {g for g in hull["geom_interior"] if isinstance(g, bmesh.types.BMVert)}
        bmesh.ops.delete(mesh, geom=list(loose), context="VERTS")
        mesh.verts.index_update()
        verts = [v.co.copy() for v in mesh.verts]
        faces = [tuple(v.index for v in f.verts) for f in mesh.faces]
        mesh.free()
        return verts, faces

    def terrain(
        self,
        boulders: list[tuple[list[Vector], list[tuple[int, ...]]]],
        paint: Callable[[Vector, Vector, float], Color],
        triangles: int,
        voxel: float = 0.022,
        rough: float = 0.02,
        smooth: int = 5,
        strata: float = 0.0,
        layer: str = "solid",
        ground: bool = True,
        occlusion: float = 1.0,
    ) -> Part:
        """Fuse boulders into one sculpted surface and paint it.

        paint receives the position, the normal and the curvature, which is
        positive on worn outer edges and negative in the gaps between stones. Set
        ground to False for extra rocks that nothing should stand on.
        """
        verts: list[Vector] = []
        faces: list[tuple[int, ...]] = []
        for stone_verts, stone_faces in boulders:
            offset = len(verts)
            verts += stone_verts
            faces += [tuple(i + offset for i in f) for f in stone_faces]

        data = bpy.data.meshes.new("terrain")
        data.from_pydata(verts, [], faces)
        obj = bpy.data.objects.new("terrain", data)
        bpy.context.scene.collection.objects.link(obj)

        remesh = obj.modifiers.new("remesh", "REMESH")
        remesh.mode = "VOXEL"
        remesh.voxel_size = voxel
        soften = obj.modifiers.new("smooth", "SMOOTH")
        soften.iterations = smooth
        soften.factor = 0.5
        surface = _evaluate(obj)

        for v in surface.vertices:
            side = 1 - abs(v.normal.z)
            layers = math.sin(v.co.z * 34 + fbm(v.co, 1.6) * 5) * strata * side
            v.co += v.normal * (fbm(v.co, 3.2) * rough * 1.6 + layers)
        obj.data = surface
        obj.modifiers.clear()

        count = sum(len(p.vertices) - 2 for p in surface.polygons)
        decimate = obj.modifiers.new("decimate", "DECIMATE")
        decimate.ratio = min(1, triangles / count)
        final = _evaluate(obj)

        neighbors: list[list[int]] = [[] for _ in final.vertices]
        for edge in final.edges:
            a, b = edge.vertices
            neighbors[a].append(b)
            neighbors[b].append(a)
        colors = []
        for v in final.vertices:
            curve = 0.0
            for other in neighbors[v.index]:
                step = final.vertices[other].co - v.co
                curve -= step.normalized().dot(v.normal)
            curve /= max(1, len(neighbors[v.index]))
            colors.append(paint(v.co, v.normal, curve))

        part = Part(
            [v.co.copy() for v in final.vertices],
            [tuple(p.vertices) for p in final.polygons],
            colors,
            layer,
            occlusion,
        )
        if ground:
            self.ground = BVHTree.FromPolygons(part.verts, part.faces)
        bpy.data.objects.remove(obj)
        return self.add(part)

    # -- Shapes ------------------------------------------------------------

    def tube(
        self,
        path: Sequence[Vector],
        radius: Callable[[float, float], float],
        color: Callable[[float, float, Vector], Color],
        sides: int = 8,
        layer: str = "solid",
        occlusion: float = 1.0,
    ) -> Part:
        """Sweep a ring along a path.

        radius receives (progress, angle); color receives (progress, angle, point).
        """
        verts: list[Vector] = []
        colors: list[Color] = []
        faces: list[tuple[int, ...]] = []
        side_axis: Vector | None = None
        for i, point in enumerate(path):
            ahead = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            ahead.normalize()
            if side_axis is None:
                side_axis = ahead.cross(Vector((0.31, 0.95, 0.05))).normalized()
            # Carry the frame along the path so that the tube does not twist.
            side_axis = (side_axis - ahead * side_axis.dot(ahead)).normalized()
            other = ahead.cross(side_axis)
            t = i / (len(path) - 1)
            for s in range(sides):
                angle = s / sides * math.tau
                r = radius(t, angle)
                out = side_axis * math.cos(angle) + other * math.sin(angle)
                position = point + out * r
                verts.append(position)
                colors.append(color(t, angle, position))
        for i in range(len(path) - 1):
            for s in range(sides):
                a, b = i * sides + s, i * sides + (s + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        for ring, flip in ((0, True), (len(path) - 1, False)):
            loop = tuple(ring * sides + s for s in range(sides))
            faces.append(loop[::-1] if flip else loop)
        return self.add(Part(verts, faces, colors, layer, occlusion))

    def flat(
        self,
        verts: list[Vector],
        faces: list[tuple[int, ...]],
        color: Callable[[Vector, Vector], Color],
        layer: str = "solid",
        occlusion: float = 1.0,
    ) -> Part:
        """Add a hard-edged shape: every face gets its own vertices."""
        out = Part([], [], [], layer, occlusion)
        for face in faces:
            points = [verts[i] for i in face]
            normal = (points[1] - points[0]).cross(points[2] - points[0])
            if normal.length:
                normal.normalize()
            start = len(out.verts)
            out.verts += [p.copy() for p in points]
            out.colors += [color(p, normal) for p in points]
            out.faces.append(tuple(range(start, start + len(points))))
        return self.add(out)

    # -- Output ------------------------------------------------------------

    def bake_occlusion(self, rays: int = 40, reach: float = 0.55) -> None:
        """Darken creases and covered ground so the shapes sit on each other."""
        verts: list[Vector] = []
        faces: list[tuple[int, ...]] = []
        for part in self.parts:
            if part.layer in ("water", "lava"):
                continue
            offset = len(verts)
            verts += part.verts
            faces += [tuple(i + offset for i in f) for f in part.faces]
        tree = BVHTree.FromPolygons(verts, faces)
        directions = [
            polar(i * 2.39996, math.sqrt(1 - z * z), z)
            for i in range(rays)
            for z in [1 - (i + 0.5) / rays]
        ]
        for part in self.parts:
            if not part.occlusion:
                continue
            data = bpy.data.meshes.new("normals")
            data.from_pydata(part.verts, [], part.faces)
            for i, v in enumerate(data.vertices):
                normal = v.normal
                if part.layer in ("leaf", "petal"):
                    normal = UP
                spin = normal.to_track_quat("Z", "X")
                start = v.co + normal * 0.012
                hit = 0.0
                for direction in directions:
                    distance = tree.ray_cast(start, spin @ direction, reach)[3]
                    if distance is not None:
                        hit += 1 - distance / reach
                shade = min(1, hit / rays * 1.35) * part.occlusion
                r, g, b = part.colors[i]
                # Keep some red and blue in the dark: shadows stay colorful.
                part.colors[i] = (
                    r * (1 - shade * 0.8),
                    g * (1 - shade * 0.88),
                    b * (1 - shade * 0.74),
                )
            bpy.data.meshes.remove(data)

    def export(self, path: str) -> int:
        self.bake_occlusion()
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj)
        triangles = 0
        for layer in sorted({p.layer for p in self.parts}):
            verts: list[Vector] = []
            faces: list[tuple[int, ...]] = []
            colors: list[float] = []
            for part in (p for p in self.parts if p.layer == layer):
                offset = len(verts)
                verts += part.verts
                faces += [tuple(i + offset for i in f) for f in part.faces]
                for color in part.colors:
                    colors += (*color, 1.0)
            data = bpy.data.meshes.new(layer)
            data.from_pydata(verts, [], faces)
            data.shade_smooth()
            if layer in ("solid", "glow"):
                data.set_sharp_from_angle(angle=math.radians(48))
            attribute = data.color_attributes.new("Color", "BYTE_COLOR", "POINT")
            attribute.data.foreach_set("color", colors)
            data.color_attributes.active_color = attribute
            obj = bpy.data.objects.new(layer, data)
            bpy.context.scene.collection.objects.link(obj)
            triangles += sum(len(f) - 2 for f in faces)
        bpy.ops.export_scene.gltf(
            filepath=path,
            export_format="GLB",
            export_materials="NONE",
            export_vertex_color="ACTIVE",
            export_active_vertex_color_when_no_material=True,
            export_all_vertex_colors=False,
            export_animations=False,
            export_texcoords=False,
        )
        return triangles


def _evaluate(obj: bpy.types.Object) -> bpy.types.Mesh:
    graph = bpy.context.evaluated_depsgraph_get()
    graph.update()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(graph))
