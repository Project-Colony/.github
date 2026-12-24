"""Models and renders the colony behind the organisation page's drawing.

    blender --background --python tools/scene.py -- tools/render [percent]

Writes colony.webp and sky.webp. Everything is generated from numbers: no model,
texture or picture is loaded. The rings and the camera come from orbits.py, which
draw.py uses too, so the lights it draws land on the projectors.
"""

import math
import os
import pathlib
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from orbits import CX, CY, EYE, HEIGHT, LENS, ORBITS, QUAY, STATIONS, UNIT, WIDTH, girders, point, project, spread  # noqa: E402

rng = random.Random(7)
# Where the light of every program is on the picture.
LIGHTS = [project(*point(ring, a, LENS))[:2] for ring, first in enumerate(STATIONS) for a in spread(ring, *first)]


def behind(at, wide, above, below):
    """Whether a place of the scene is seen near a program, whose logo is above its
    light and whose name is under it."""
    x, y, _ = project(*at)
    return any(abs(x - u) < wide and v - above < y < v + below for u, v in LIGHTS)


def material(name, colour, metal=0.0, rough=0.6, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*colour, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if glow:
        p.inputs["Emission Color"].default_value = (*colour, 1)
        p.inputs["Emission Strength"].default_value = glow

    n, link = m.node_tree.nodes, m.node_tree.links
    # Years of dust and sun: the colour is not the same everywhere.
    wear, tone = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    wear.inputs["Scale"].default_value, wear.inputs["Detail"].default_value = 60, 6
    for stop, at, k in zip(tone.color_ramp.elements, (0.36, 0.62), (0.45, 1.12)):
        stop.position, stop.color = at, (*(c * k for c in colour), 1)
    link.new(wear.outputs["Fac"], tone.inputs["Fac"])
    link.new(tone.outputs["Color"], p.inputs["Base Color"])
    # Dust hangs between the near and the far side of a ring.
    away, much, dust, mixer = (n.new(k) for k in ("ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeEmission", "ShaderNodeMixShader"))
    for key, value in (("From Min", EYE - 2.5), ("From Max", EYE + 3.5), ("To Min", 0.0), ("To Max", 0.30)):
        much.inputs[key].default_value = value
    dust.inputs["Color"].default_value = (0.115, 0.062, 0.036, 1)
    link.new(away.outputs["View Z Depth"], much.inputs["Value"])
    link.new(much.outputs["Result"], mixer.inputs["Fac"])
    link.new(p.outputs["BSDF"], mixer.inputs[1])
    link.new(dust.outputs["Emission"], mixer.inputs[2])
    link.new(mixer.outputs["Shader"], n["Material Output"].inputs["Surface"])
    return m


class Boxes:
    """Many oriented boxes in one mesh, one material for each."""

    CORNERS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, centre, axes, half, mat):
        n = len(self.v)
        a, b, c = (axis * h for axis, h in zip(axes, half))
        self.v += [centre + a * x + b * y + c * z for x, y, z in self.CORNERS]
        self.f += [tuple(n + i for i in face) for face in self.FACES]
        self.m += [mat] * 6

    def build(self, name, materials, matrix):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        for m in materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", self.m)
        mesh.validate()
        thing = bpy.data.objects.new(name, mesh)
        thing.matrix_world = matrix
        bpy.context.collection.objects.link(thing)
        return thing


HULL, PLATE, RUST, DARK, GOLD, LAMP, RAIL, SAIL = range(8)


def frame(radius, angle):
    out = Vector((math.cos(angle), math.sin(angle), 0))
    along = Vector((-math.sin(angle), math.cos(angle), 0))
    return out * radius, (out, along, Vector((0, 0, 1)))


def truss(b, radius, start, end, size, thick=0.0085):
    """Bare girders: four rails, posts and slanted struts."""
    step = 0.115 / radius
    count = max(1, round((end - start) / step))
    step = (end - start) / count
    for i in range(count):
        at, (out, along, up) = frame(radius, start + (i + 0.5) * step)
        run = radius * step / 2
        for o in (-1, 1):
            for u in (-1, 1):
                b.add(at + out * size * o + up * size * u, (out, along, up), (thick, run * 1.03, thick), RAIL)
        turn = 1 if i % 2 else -1
        for u in (-1, 1):
            slant = (out * size + along * run * turn).normalized()
            b.add(at + up * size * u, (slant, up.cross(slant), up), (math.hypot(size, run), thick * 0.6, thick * 0.6), RAIL)
        for o in (-1, 1):
            slant = (up * size + along * run * turn).normalized()
            b.add(at + out * size * o, (slant, out.cross(slant), out), (math.hypot(size, run), thick * 0.6, thick * 0.6), RAIL)


def deck(b, radius, start, end, size, fine):
    """An armoured quay: blocks of different widths, covered with long slabs that
    leave trenches full of machinery and lit windows between them."""
    blocks, a = [], start
    while a < end - 0.02:
        long_ = min(rng.uniform(1.4, 4.4) * size / radius, end - a)
        blocks.append((a, a + long_, rng.choice((0.70, 0.86, 1.0, 1.0, 1.18, 1.40)), rng.uniform(0.75, 1.25)))
        a += long_ + 0.07 * size / radius
    for n, (a, z, swell, tall) in enumerate(blocks):
        if n in (0, len(blocks) - 1):
            swell *= 0.60
        wide, tall = size * swell, size * 0.36 * tall
        parts = max(2, round(radius * (z - a) / 0.030))
        step, run = (z - a) / parts, radius * (z - a) / parts / 2
        spots = [frame(radius, a + (i + 0.5) * step) for i in range(parts)]
        rusty = rng.random() < 0.20
        for at, axes in spots:
            b.add(at, axes, (wide, run * 1.04, tall), HULL)
        for face in (-1, 1):
            edge = -wide
            while edge < wide - 0.006:
                strip = min(rng.choice((0.10, 0.16, 0.24, 0.34, 0.48)) * wide * 2, wide - edge)
                middle, slab = edge + strip / 2, rng.random() < 0.68
                i = 0
                while slab and i < parts:
                    piece = min(rng.randint(3, 14), parts - i)
                    high = rng.choice((0.004, 0.007, 0.011, 0.016)) * (1.5 if fine else 1.1)
                    pick = rng.random()
                    tone = RUST if (rusty and pick < 0.45) or pick < 0.045 else HULL if pick < 0.24 else PLATE
                    for k, (at, axes) in enumerate(spots[i : i + piece]):
                        out, along, up = axes
                        last = k == piece - 1
                        b.add(at + out * middle + up * face * (tall + high) - along * (run * 0.14 if last else 0), axes, (strip / 2 - 0.0018, run * (0.88 if last else 1.03), high), tone)
                    i += piece
                if not slab:
                    lit = rng.random() < 0.5
                    for at, axes in spots:
                        out, along, up = axes
                        for _ in range(3):
                            w, h = strip * rng.uniform(0.08, 0.3), rng.uniform(0.003, 0.020) * (1.4 if fine else 1)
                            b.add(at + out * (middle + rng.uniform(-0.3, 0.3) * strip) + along * rng.uniform(-0.5, 0.5) * run + up * face * (tall + h), axes, (w, run * rng.uniform(0.2, 0.7), h), rng.choice((DARK, DARK, HULL, PLATE)))
                        lit ^= rng.random() < 0.14
                        if lit:
                            b.add(at + out * middle + up * face * (tall + 0.008), axes, (0.0042, 0.0036, 0.004), LAMP)
                if rng.random() < 0.30:
                    at, axes = rng.choice(spots)
                    tower = rng.uniform(0.15, 0.62) * size
                    for k in range(3):
                        b.add(at + axes[0] * middle + axes[2] * face * (tall + tower * (k + 0.5) / 3), axes, (0.017 - 0.004 * k, 0.017 - 0.004 * k, tower / 5.4), PLATE if k else HULL)
                    b.add(at + axes[0] * middle + axes[2] * face * (tall + tower), axes, (0.003, 0.003, tower * 0.4), GOLD)
                edge += strip
        for side in (-1, 1):
            reach, lit = 0.012, [True, False, True]
            for i, (at, axes) in enumerate(spots):
                out, along, up = axes
                if i % 5 == 0:
                    reach = rng.choice((0.006, 0.012, 0.020, 0.034)) * (1.3 if fine else 1)
                b.add(at + out * side * (wide + reach), axes, (reach, run * (0.95 if i % 5 < 4 else 0.55), tall * 0.62), HULL if i % 5 < 4 else DARK)
                for floor, level in enumerate((-0.35, 0.0, 0.35)):
                    lit[floor] ^= rng.random() < 0.10
                    if lit[floor]:
                        b.add(at + out * side * (wide + reach * 2) + up * tall * level, axes, (0.0022, 0.0045, 0.0030), LAMP)
                if rng.random() < 0.035:
                    spike = rng.uniform(0.35, 0.95) * size
                    b.add(at + out * side * (wide + spike), axes, (spike, 0.0040, 0.0040), GOLD)


def sails(b, radius, angle):
    """Thin panels on both sides of the girders, turned to the sun."""
    for k in range(-2, 3):
        at, (out, along, up) = frame(radius, angle + k * 0.030)
        for side in (-1, 1):
            root = at + out * side * 0.10
            b.add(root + out * side * 0.15, (out, along, up), (0.15, 0.046, 0.002), SAIL)
            b.add(root + out * side * 0.15, (out, along, up), (0.155, 0.0035, 0.006), PLATE)
            for step in range(6):
                b.add(root + out * side * 0.06 * step, (out, along, up), (0.0025, 0.047, 0.004), PLATE)


def tilt(lean, turn):
    return Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X")


def finished(b, index, radius, size, places):
    """A quay for each program, tied to the next one by girders. On the big ring the
    girders carry sails, except behind a program."""
    gaps = []
    for here, there in zip(places, places[1:] + [places[0] - math.tau]):
        middle, half = (here + there) / 2, rng.uniform(0.10, 0.20) / radius
        if index == 2 and not behind(point(index, middle), 90, 125, 80):
            half = 0.075
            sails(b, radius, middle)
        # A quay can end up to 0.02 radians short of its place, so the girders reach into it.
        truss(b, radius, middle - half - 0.02, middle + half, size * 0.40)
        gaps.append((middle - half, middle + half))
    for (end, _), (_, start) in zip(gaps, gaps[1:] + [(0, gaps[0][1] - math.tau)]):
        deck(b, radius, start, end, size, index == 2)


def unfinished(b, index, radius, size, places):
    """A quay for each program, and girders that start from it and stop in space."""
    for a in places:
        deck(b, radius, a - QUAY, a + QUAY, size, False)
    for start, stop, _ in girders():
        truss(b, radius, stop, start, size * 0.42)


def ring(index, mats):
    radius, lean, turn = ORBITS[index]
    size = (0.100, 0.135, 0.185, 0.085)[index]
    b, places, place = Boxes(), spread(index, *STATIONS[index]), tilt(lean, turn)
    (finished if index < 3 else unfinished)(b, index, radius, size, places)
    # No lit window behind a name, so that it stays easy to read.
    b.m = [DARK if m == LAMP and behind(place @ b.v[f[0]], 64, -14, 46) else m for m, f in zip(b.m, b.f)]
    for a in places:
        projector(b, index, a, mats)
    b.build(f"ring {index}", mats, place)


def projector(b, index, angle, mats):
    """A turret on a round pad with lamps on its edge. Its lens is lit once the program
    is released."""
    at, (out, along, up) = frame(ORBITS[index][0], angle)
    for k in range(18):
        way = math.tau * k / 18
        b.add(at + (out * math.cos(way) + along * math.sin(way)) * 0.165 + up * 0.119, (out, along, up), (0.0045, 0.0045, 0.004), LAMP)
    turn = tilt(*ORBITS[index][1:]).to_euler()
    for wide, tip, low, high, mat in ((0.180, 0.180, -0.02, 0.118, DARK), (0.130, 0.110, 0.118, 0.150, HULL), (0.100, 0.080, 0.150, LENS - 0.012, DARK), (0.092, 0.092, LENS - 0.012, LENS, GOLD), (0.055, 0.055, LENS, LENS + 0.004, LAMP)):
        bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=wide, radius2=tip, depth=high - low, location=point(index, angle, (low + high) / 2), rotation=turn)
        bpy.context.object.data.materials.append(mats[mat])


def hoop(mats):
    """A bare girder that passes between the two inner rings and ties them together."""
    b = Boxes()
    truss(b, 2.70, 0, math.tau, 0.040, 0.0075)
    b.build("hoop", mats, tilt(63, 40))


def lanterns(index, gold, glass):
    """Ribbed garden domes, in rows beside some of the projectors, where they hide
    neither a logo nor a name."""
    radius, lean, turn = ORBITS[index]
    place = tilt(lean, turn)
    rows = [[a - away / radius for away in (0.34, 0.58, 0.78)] for a in spread(index, *STATIONS[index])]
    rows = [row for row in rows if not any(behind(point(index, a), 32, 80, 14) or behind(point(index, a), 64, -14, 50) for a in row)]
    rng.shuffle(rows)
    for row in rows[: (1, 3, 6, 0)[index]]:
        for k, a in enumerate(row[: rng.choice((2, 3))]):
            r = (0.125 - 0.02 * k) * (0.55 + 0.22 * index)
            at = place @ (frame(radius, a)[0] + Vector((0, 0, 0.10 + r * 0.5)))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.93, location=at, segments=32, ring_count=16)
            bpy.context.object.data.materials.append(glass)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=14, ring_count=7)
            bpy.context.object.data.materials.append(gold)
            cage = bpy.context.object.modifiers.new("ribs", "WIREFRAME")
            cage.thickness = r * 0.09


def planet():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.74, location=(0, 0, 0), segments=128, ring_count=64)
    ball = bpy.context.object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("planet")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.55

    def noise(scale, detail, warp):
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Distortion"].default_value = scale, detail, warp
        link.new(n["Texture Coordinate"].outputs["Object"], t.inputs["Vector"])
        return t

    def ramp(source, stops):
        r = n.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = stops[0]
        r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = stops[-1]
        for at, colour in stops[1:-1]:
            r.color_ramp.elements.new(at).color = colour
        link.new(source, r.inputs["Fac"])
        return r

    n.new("ShaderNodeTexCoord").name = "Texture Coordinate"
    land = ramp(noise(2.3, 9, 0.5).outputs["Fac"], [(0.0, (0.004, 0.035, 0.09, 1)), (0.50, (0.012, 0.11, 0.22, 1)), (0.535, (0.16, 0.15, 0.07, 1)), (1.0, (0.30, 0.22, 0.12, 1))])
    cloud = ramp(noise(3.4, 12, 1.6).outputs["Fac"], [(0.50, (0, 0, 0, 1)), (0.68, (1, 1, 1, 1))])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    link.new(cloud.outputs["Color"], mix.inputs["Factor"])
    link.new(land.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (0.85, 0.90, 0.95, 1)
    link.new(mix.outputs[2], p.inputs["Base Color"])
    ball.data.materials.append(m)
    # A thin shell of air, bright at the edge.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.772, location=(0, 0, 0), segments=128, ring_count=64)
    bpy.ops.object.shade_smooth()
    air = bpy.data.materials.new("air")
    air.use_nodes = True
    n, link = air.node_tree.nodes, air.node_tree.links
    n.clear()
    out, glass, haze, mixer, face = (n.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    haze.inputs["Color"].default_value = (0.25, 0.60, 1.0, 1)
    face.inputs["Blend"].default_value = 0.22
    link.new(face.outputs["Facing"], mixer.inputs["Fac"])
    link.new(glass.outputs[0], mixer.inputs[1])
    link.new(haze.outputs[0], mixer.inputs[2])
    link.new(mixer.outputs[0], out.inputs["Surface"])
    bpy.context.object.data.materials.append(air)


def group(name, things):
    """A collection that lights can be aimed at."""
    out = bpy.data.collections.new(name)
    for thing in things:
        out.objects.link(thing)
    return out


def light(on, shade, name, energy, colour, towards, angle=0.01):
    """A sun that shines on one group only, in the shadow of another."""
    lamp = bpy.data.lights.new(name, "SUN")
    lamp.energy, lamp.color, lamp.angle = energy, colour, angle
    thing = bpy.data.objects.new(name, lamp)
    thing.rotation_euler = Vector(towards).to_track_quat("-Z", "Y").to_euler()
    thing.light_linking.receiver_collection, thing.light_linking.blocker_collection = on, shade
    bpy.context.collection.objects.link(thing)


def lamp(at, energy, colour, size, on):
    """A small light that shines on one group only."""
    bulb = bpy.data.lights.new("lamp", "POINT")
    bulb.energy, bulb.color, bulb.shadow_soft_size = energy, colour, size
    thing = bpy.data.objects.new("lamp", bulb)
    thing.location = at
    thing.light_linking.receiver_collection = thing.light_linking.blocker_collection = on
    bpy.context.collection.objects.link(thing)


def blur(a, sigma):
    """A Gaussian blur of a height by width by channels array."""
    h, w = a.shape[:2]
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    keep = np.exp(-2 * (math.pi * sigma) ** 2 * (fx**2 + fy**2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * keep, s=(h, w), axes=(0, 1))


def save(name, pixels, folder, quality):
    h, w = pixels.shape[:2]
    out = bpy.data.images.new(name, w, h, alpha=pixels.shape[2] == 4)
    full = np.ones((h, w, 4), np.float32)
    full[..., : pixels.shape[2]] = np.clip(pixels, 0, 1)
    out.pixels.foreach_set(full.ravel())
    out.filepath_raw, out.file_format = str(folder / f"{name}.webp"), "WEBP"
    out.save(quality=quality)


def bloom(folder, percent):
    """Lets the windows, the domes and the lit edge of the planet glow."""
    shot = bpy.data.images.load(str(folder / "colony.png"))
    w, h = shot.size
    a = np.empty(w * h * 4, np.float32)
    shot.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    solid = a[..., :3] * a[..., 3:]
    hot = np.clip(solid - 0.62, 0, None) * np.array([1.0, 0.80, 0.54])
    k = percent / 100
    glow = blur(hot, 2.2 * k) * 1.5 + blur(hot, 8 * k) * 1.5 + blur(hot, 30 * k) * 1.6
    alpha = np.clip(a[..., 3:] + (1 - a[..., 3:]) * np.clip(glow.max(axis=2, keepdims=True) * 1.6, 0, 1), 0, 1)
    save("colony", np.concatenate([(solid + glow) / np.maximum(alpha, 1e-4), alpha], axis=2), folder, 84)


def sky(folder):
    """Dust between the stars, lit from the side by the sun, cold where it does not reach."""
    h, w = HEIGHT, WIDTH
    noise = np.random.default_rng(3)
    row, column = np.mgrid[0:h, 0:w]
    x, y = column / w, row / h  # y grows upwards, like the pixels of a Blender image

    def cloud(first, octaves, stretch, swirl=0):
        total = np.zeros((h, w))
        for o in range(octaves):
            grain = blur(noise.standard_normal((h, w, 1)), first / 2**o)[..., 0]
            total += grain / (grain.std() + 1e-9) * stretch**o
        if swirl:
            dx, dy = (cloud(first * 0.8, 3, 0.5) * swirl for _ in range(2))
            total = total[(row + dy).astype(int) % h, (column + dx).astype(int) % w]
        return total / total.std()

    band = np.exp(-((((y - 0.52) - 0.62 * (x - 0.5)) / 0.34) ** 2))
    calm = 1 - 0.55 * np.exp(-(((x - 0.5) / 0.40) ** 2) - ((y - 0.42) / 0.36) ** 2)  # behind the rings
    sun = np.exp(-np.hypot((x - 1.0) * w / h, y - 1.0) / 0.42)
    grain = cloud(120, 8, 0.58, 18)
    side = grain - np.roll(grain, (-14, -18), (0, 1))  # what faces the sun
    dust = np.clip(grain * 0.32 + 0.50, 0, None) ** 1.5 * np.clip(1 + 0.75 * side, 0.15, 2.2)
    heart = np.exp(-(((x - 0.52) / 0.22) ** 2) - ((y - 0.45) / 0.17) ** 2)  # warmth behind the planet
    warm = dust * calm * (0.050 + 0.085 * band + 0.36 * sun) + 0.42 * sun**2 + 0.17 * heart * np.clip(1.2 + 0.6 * np.roll(grain, 210, 1), 0.2, 2.4)
    cold = np.clip(cloud(150, 7, 0.58, 26) * 0.36 + 0.15, 0, None) ** 1.5 * calm * (1.15 - band)
    out = np.array([0.011, 0.013, 0.023]) + warm[..., None] * np.array([1.0, 0.54, 0.31]) + cold[..., None] * np.array([0.016, 0.050, 0.078])
    save("sky", 1 - np.exp(-out * 1.5) + noise.uniform(-0.004, 0.004, (h, w, 1)), folder, 90)


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    folder, percent = pathlib.Path(args[0]).resolve(), int(args[1]) if len(args) > 1 else 180
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = [
        material("hull", (0.17, 0.165, 0.165), 0.5, 0.50), material("plate", (0.38, 0.365, 0.32), 0.35, 0.42),
        material("rust", (0.19, 0.075, 0.028), 0.3, 0.60), material("dark", (0.040, 0.040, 0.045), 0.6, 0.45),
        material("gold", (0.90, 0.55, 0.20), 1.0, 0.22), material("lamp", (1.0, 0.52, 0.19), glow=30),
        material("rail", (0.34, 0.34, 0.345), 0.40, 0.42), material("sail", (0.08, 0.15, 0.30), 0.6, 0.24),
    ]
    glass = material("garden", (0.85, 0.42, 0.10), 0.1, 0.25, glow=0.30)
    unlit = mats[:LAMP] + [material("unlit", (0.62, 0.26, 0.10), glow=0.8)] + mats[LAMP + 1 :]
    planet()
    globe = group("globe", bpy.data.objects)
    hoop(mats)
    for i in range(len(ORBITS)):
        ring(i, mats if i < 3 else unlit)
        lanterns(i, mats[GOLD], glass)
        if i == 0:
            near = group("near", bpy.data.objects)  # what casts a shadow on the planet
    rings = group("rings", set(bpy.data.objects) - set(globe.objects))
    light(globe, near, "sun", 13.0, (1.0, 0.86, 0.70), (-0.84, -0.50, 0.16))
    light(globe, near, "front", 0.55, (1.0, 0.84, 0.70), (-0.45, -0.45, -1.0), 0.8)
    light(globe, near, "cold", 0.42, (0.38, 0.62, 1.0), (0.80, 0.35, -0.35), 0.9)
    # The same sun for the rings, stronger, low over the side we see, so that every slab
    # throws a long shadow; then what comes back from the dust, and the cold of the sky.
    light(rings, None, "key", 19.0, (1.0, 0.82, 0.46), (-0.85, -0.48, -0.03))
    light(rings, rings, "rim", 2.4, (1.0, 0.58, 0.34), (0.55, 0.60, 0.35), 0.3)
    light(rings, rings, "fill", 0.65, (0.50, 0.64, 1.0), (0.35, 0.15, -1.0), 0.9)
    # The big ring keeps the sun from parts of the outer one, so it has work lights.
    light(group("outer", [bpy.data.objects["ring 3"]]), None, "work", 3.0, (1.0, 0.76, 0.52), (-0.80, -0.20, -0.60), 0.3)
    # The blue of the planet on what faces it, and the pool of light around each lit lens.
    lamp((0, 0, 0), 130.0, (0.22, 0.55, 1.0), 0.7, rings)
    for i, first in enumerate(STATIONS[:3]):
        for a in spread(i, *first):
            lamp(point(i, a, LENS + 0.20), 0.9, (1.0, 0.56, 0.28), 0.05, rings)
    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.010, 0.013, 0.022, 1)

    view = bpy.data.cameras.new("view")
    view.angle = 2 * math.atan(WIDTH / UNIT / 2 / EYE)
    view.shift_x, view.shift_y = (WIDTH / 2 - CX) / WIDTH, (CY - HEIGHT / 2) / WIDTH
    eye = bpy.data.objects.new("view", view)
    eye.location = (0, 0, EYE)
    bpy.context.collection.objects.link(eye)
    scene.camera = eye

    r = scene.render
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "CYCLES", WIDTH, HEIGHT, percent
    r.film_transparent = True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    r.filepath = str(folder / "colony.png")
    scene.cycles.samples, scene.cycles.use_denoising = 256, True
    scene.view_settings.view_transform, scene.view_settings.look = "AgX", "AgX - Medium High Contrast"
    cards = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            cards.compute_device_type = backend
            cards.refresh_devices()
        except TypeError:
            continue
        if any(d.type == backend for d in cards.devices):
            for d in cards.devices:
                d.use = d.type == backend
            scene.cycles.device = "GPU"
            break
    bpy.ops.render.render(write_still=True)
    bloom(folder, percent)
    (folder / "colony.png").unlink()
    sky(folder)


main()
sys.stdout.flush()
os._exit(0)  # Blender can hang when it closes after a GPU render
