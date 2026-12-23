"""Renders the shelf artwork (cabinet, spines, covers, decorations) with Blender. See art/README.md.

blender -b --factory-startup -P art/render.py -- <assets dir> <output dir> <quality 0-1> <job> [<job> ...]
Jobs: cabinet-wide cabinet-tall spine:<colour> cover:<colour> plant candle book-stack
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ASSETS, OUT, QUALITY, *JOBS = sys.argv[sys.argv.index("--") + 1 :]
QUALITY = float(QUALITY)

# ── Dimensions in metres. The tallest book is H; the site scales everything from it. ──
H = 0.24
DEPTH = 0.22
SIDE = 0.026  # thickness of the side panels
FLOORS = (0.369, 0.060)  # top surface of each shelf, upper first
ROOM = 0.285  # clear height above each shelf
BOARD = 0.024
TOP = 0.712
WIDTHS = {"wide": 1.056, "tall": 0.468}
BOOK_Y = 0.03  # how far behind the front edge the spines stand
MARGIN = 0.07  # room around the cabinet for its shadow on the wall
EYE = Vector((0, -3.0, 0.50))

COLOURS = {
    "oxblood": "#7a1c1c", "forest": "#25482f", "navy": "#1d3357", "ochre": "#a35a17",
    "plum": "#54274a", "teal": "#15504f", "tan": "#94693c", "red": "#8a2618",
}


def linear(hex_colour):
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels] + [1]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 28  # the denoiser does the rest
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = scene.world = bpy.data.worlds.new("world")
    world.use_nodes = True
    env = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(f"{ASSETS}/brown_photostudio_02.hdr")
    background = world.node_tree.nodes["Background"]
    background.inputs["Strength"].default_value = 0.35
    world.node_tree.links.new(env.outputs[0], background.inputs[0])
    return scene


def area_light(location, target, size, watts, colour):
    data = bpy.data.lights.new("light", "AREA")
    data.size, data.energy, data.color = size, watts, colour
    light = bpy.data.objects.new("light", data)
    light.location = location
    light.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(light)


def lamp(centre, power=1):
    """A warm lamp from the upper left, and a weak cool fill from the right."""
    x, y, z = centre
    area_light((x - 0.9, y - 1.3, z + 0.9), centre, 0.35, 26 * power, (1, 0.82, 0.62))
    area_light((x + 1.4, y - 1.5, z + 0.2), centre, 1.2, 5 * power, (0.80, 0.88, 1))


def material(name, texture, scale, tint=None, rotate=0, bump=1.0, gold=None, rough=(0.3, 0.7), dim=1.0):
    """A scanned texture. `tint` recolours it; `gold` is a mask image stamped on top in gold leaf."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    coords = nodes.new("ShaderNodeUVMap")
    coords.uv_map = "metres"
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / scale,) * 3
    mapping.inputs["Rotation"].default_value[2] = rotate
    links.new(coords.outputs[0], mapping.inputs[0])

    def image(kind, data=True):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(f"{ASSETS}/{texture}/{kind}.jpg", check_existing=True)
        if data:
            node.image.colorspace_settings.name = "Non-Color"
        links.new(mapping.outputs[0], node.inputs[0])
        return node

    def mix(a, b, factor, blend="MIX"):
        node = nodes.new("ShaderNodeMix")
        node.data_type, node.blend_type = "RGBA", blend
        for socket, value in ((0, factor), (6, a), (7, b)):
            if isinstance(value, bpy.types.NodeSocket):
                links.new(value, node.inputs[socket])
            else:
                node.inputs[socket].default_value = value
        return node.outputs[2]

    colour = image("diff", data=False).outputs[0]
    if tint:
        grey = nodes.new("ShaderNodeRGBToBW")
        links.new(colour, grey.inputs[0])
        ramp = nodes.new("ShaderNodeMapRange")
        links.new(grey.outputs[0], ramp.inputs[0])
        for i, v in enumerate((0.2, 0.55, 0.45, 1.3), 1):
            ramp.inputs[i].default_value = v
        # wear: large soft blotches, as on a handled binding
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 28
        links.new(coords.outputs[0], noise.inputs[0])
        wear = nodes.new("ShaderNodeMapRange")
        links.new(noise.outputs[0], wear.inputs[0])
        for i, v in enumerate((0.3, 0.7, 0.86, 1.1), 1):
            wear.inputs[i].default_value = v
        colour = mix(mix(tint, ramp.outputs[0], 1, "MULTIPLY"), wear.outputs[0], 1, "MULTIPLY")
    elif dim != 1:
        colour = mix(colour, (dim, dim, dim, 1), 1, "MULTIPLY")

    ramp = nodes.new("ShaderNodeMapRange")
    links.new(image("rough").outputs[0], ramp.inputs[0])
    ramp.inputs[3].default_value, ramp.inputs[4].default_value = rough
    roughness = ramp.outputs[0]

    if gold:
        stamp = nodes.new("ShaderNodeTexImage")
        stamp.image = gold
        uv = nodes.new("ShaderNodeUVMap")
        uv.uv_map = "face"
        links.new(uv.outputs[0], stamp.inputs[0])
        rub = nodes.new("ShaderNodeTexNoise")  # leaf worn away in places
        rub.inputs["Scale"].default_value = 260
        links.new(coords.outputs[0], rub.inputs[0])
        worn = nodes.new("ShaderNodeMapRange")
        links.new(rub.outputs[0], worn.inputs[0])
        for i, v in enumerate((0.32, 0.5, 0.35, 1), 1):
            worn.inputs[i].default_value = v
        leaf = nodes.new("ShaderNodeMath")
        leaf.operation = "MULTIPLY"
        links.new(stamp.outputs[0], leaf.inputs[0])
        links.new(worn.outputs[0], leaf.inputs[1])
        colour = mix(colour, (0.80, 0.52, 0.19, 1), leaf.outputs[0])
        links.new(leaf.outputs[0], bsdf.inputs["Metallic"])
        roughness = mix(roughness, (0.36,) * 3 + (1,), leaf.outputs[0])

    normal = nodes.new("ShaderNodeNormalMap")
    normal.uv_map = "metres"
    normal.inputs[0].default_value = bump
    links.new(image("nor").outputs[0], normal.inputs[1])
    links.new(normal.outputs[0], bsdf.inputs["Normal"])
    links.new(colour, bsdf.inputs["Base Color"])
    links.new(roughness, bsdf.inputs["Roughness"])
    return mat


def add_mesh(name, verts, faces, mat, metres, face_uv=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for layer_name, uvs in (("metres", metres), ("face", face_uv)):
        if uvs is None:
            continue
        layer = mesh.uv_layers.new(name=layer_name)
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs(loop) if callable(uvs) else uvs[loop.vertex_index]
    mesh.materials.append(mat)
    if smooth:
        mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def box(name, low, high, mat, grain="x", bevel=0.0015, offset=(0, 0)):
    """A board whose grain runs along `grain`; textures are mapped in metres on every side."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    corners = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    obj = add_mesh(name, corners, faces, mat, [(0, 0)] * 8)
    layer = obj.data.uv_layers["metres"]
    along = "xyz".index(grain)
    for poly in obj.data.polygons:
        axes = [a for a in range(3) if abs(poly.normal[a]) < 0.5]
        axes.sort(key=lambda a: a != along)
        for i in poly.loop_indices:
            co = obj.data.vertices[obj.data.loops[i].vertex_index].co
            layer.data[i].uv = (co[axes[1]] + offset[0], co[axes[0]] + offset[1])
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
    return obj


def cabinet(width, catcher=False):
    half = width / 2
    wood = material("wood", "wood_table_001", 0.55, rough=(0.25, 0.6), dim=1.25)
    back = material("back", "wood_table_001", 0.5, rough=(0.5, 0.85), dim=0.7)
    parts = [
        box("back", (-half + 0.005, DEPTH - 0.012, 0.01), (half - 0.005, DEPTH, TOP - 0.01), back, "z"),
        box("left", (-half, 0, 0.0), (-half + SIDE, DEPTH, TOP - 0.03), wood, "z", offset=(0.13, 0.1)),
        box("right", (half - SIDE, 0, 0.0), (half, DEPTH, TOP - 0.03), wood, "z", offset=(0.31, 0.4)),
        box("top", (-half, 0.001, FLOORS[0] + ROOM), (half, DEPTH, TOP - 0.03), wood, "x", offset=(0.2, 0.2)),
        box("crown1", (-half - 0.008, -0.010, TOP - 0.036), (half + 0.008, DEPTH, TOP - 0.016), wood, "x", 0.006, (0.4, 0)),
        box("crown2", (-half - 0.018, -0.022, TOP - 0.017), (half + 0.018, DEPTH, TOP), wood, "x", 0.003, (0.05, 0.3)),
        box("plinth", (-half - 0.010, -0.014, -0.002), (half + 0.010, DEPTH, 0.030), wood, "x", 0.004, (0.45, 0.1)),
    ]
    for i, floor in enumerate(FLOORS):
        low = floor - BOARD if i == 0 else 0.02
        parts.append(
            box(f"shelf{i}", (-half + SIDE, 0.002, low), (half - SIDE, DEPTH, floor), wood, "x", 0.002, (0.1 + i * 0.17, i * 0.3))
        )
    for part in parts:
        part.is_shadow_catcher = catcher
    return parts


def shoot(scene, name, low, high, plane_y, px_per_metre, meta=None):
    """Renders the part of the plane y=plane_y between low and high (x, z), seen from EYE."""
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = EYE
    cam.rotation_euler = (math.pi / 2, 0, 0)
    distance = plane_y - EYE.y
    (x0, z0), (x1, z1) = low, high
    width, height = x1 - x0, z1 - z0
    biggest = max(width, height)
    cam.data.sensor_width = 36
    cam.data.lens = 36 * distance / biggest
    cam.data.shift_x = ((x0 + x1) / 2 - EYE.x) / biggest
    cam.data.shift_y = ((z0 + z1) / 2 - EYE.z) / biggest
    scale = px_per_metre * (QUALITY if QUALITY < 1 else 1)
    scene.render.resolution_x = round(width * scale)
    scene.render.resolution_y = round(height * scale)
    scene.render.filepath = f"{OUT}/{name}.png"
    bpy.context.view_layer.update()
    if meta is not None:
        project = lambda p: [round(v, 4) for v in world_to_camera_view(scene, cam, Vector(p))[:2]]
        json.dump({k: project(v) for k, v in meta.items()}, open(f"{OUT}/{name}.json", "w"), indent=1)
    bpy.ops.render.render(write_still=True)


# ── Gold tooling: masks drawn in numpy ──
def mask_image(name, array):
    height, width = array.shape
    image = bpy.data.images.new(name, width, height)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((height, width, 4), np.float32)
    pixels[..., :3] = np.clip(array, 0, 1)[..., None]
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image


def flower(xx, zz, cx, cz, r):
    """A small fleuron: four petals, a dot in the middle and dots between."""
    dx, dz = (xx - cx) / r, (zz - cz) / r
    radius, angle = np.hypot(dx, dz), np.arctan2(dz, dx)
    petals = (radius < np.abs(np.cos(2 * angle)) ** 0.6) & (radius > 0.26)
    dots = np.hypot(np.abs(dx) - 0.62, np.abs(dz) - 0.62) < 0.13
    return (petals | dots | (radius < 0.17)).astype(np.float32)


BANDS = (0.09, 0.665, 0.79, 0.915)  # raised bands, measured from the top


def spine_mask(w, h):
    ny, nx = 2400, 600
    xx, zz = np.meshgrid(np.linspace(0, w, nx), np.linspace(h, 0, ny))  # zz = distance from the top
    xx, zz = xx, h - zz[::1]
    zz = h - zz
    zz = np.linspace(h, 0, ny)[:, None] * np.ones((1, nx))
    m = np.zeros((ny, nx), np.float32)
    for band in BANDS:
        for off in (-0.0062, 0.0062):
            m[np.abs(zz - band * h - off) < 0.00055] = 1
    for edge in (0.004, h - 0.004):
        m[np.abs(zz - edge) < 0.0006] = 1
    # an inner frame around the title panel
    top, bottom = BANDS[0] * h + 0.0095, BANDS[1] * h - 0.0095
    inside = (zz > top) & (zz < bottom) & (xx > w * 0.15) & (xx < w * 0.85)
    inner = (zz > top + 0.0005) & (zz < bottom - 0.0005) & (xx > w * 0.15 + 0.0005) & (xx < w * 0.85 - 0.0005)
    m[inside & ~inner] = 0.9
    for a, b in ((1, 2), (2, 3)):
        m = np.maximum(m, flower(xx, zz, w / 2, (BANDS[a] + BANDS[b]) / 2 * h, min(0.0072, w * 0.14, h * 0.032)))
    return m


def spine(colour, w=0.052, h=0.225, name="spine"):
    """A rounded leather spine with raised bands, centred on x, standing on z=0, front at y=0."""
    nx, nz = 80, 700
    depth = w * 0.24
    verts, metres, face = [], [], []
    for j in range(nz + 1):
        z = h * j / nz
        from_top = h - z
        rib = sum(math.exp(-(((from_top - b * h) / 0.0027) ** 4)) for b in BANDS) * 0.0017
        cap = 0.0035 * (max(0, 1 - z / 0.0035) ** 2 + max(0, 1 - from_top / 0.0035) ** 2)
        for i in range(nx + 1):
            t = -1 + 2 * i / nx
            y = depth * (1 - math.sqrt(max(0, 1 - (t * 0.97) ** 2)))
            groove = 0.0012 * math.exp(-(((abs(t) - 0.93) / 0.035) ** 2))  # the joint beside each board
            verts.append((t * w / 2, y - rib * (1 - t**8) + cap + groove, z))
            metres.append((t * w / 2 + 0.07, z))
            face.append(((t + 1) / 2, z / h))
    faces = [
        (a, a + 1, a + nx + 2, a + nx + 1) for j in range(nz) for i in range(nx) for a in (j * (nx + 1) + i,)
    ]
    mat = material(
        name, "leather_white", 0.12, linear(COLOURS[colour]), bump=2.4, gold=mask_image(name, spine_mask(w, h)), rough=(0.32, 0.62)
    )
    return add_mesh(name, verts, faces, mat, metres, face, smooth=True)


def cover(colour, w=0.70, h=1.0):
    ny, nx = 1500, 1050
    xx, zz = np.meshgrid(np.linspace(0, w, nx), np.linspace(0, h, ny))
    m = np.zeros((ny, nx), np.float32)
    left, right = 0.095, w - 0.05  # the frame sits right of the hinge
    for inset, line in ((0, 0.0035), (0.012, 0.0014), (0.052, 0.0016)):
        x0, x1, z0, z1 = left + inset, right - inset, 0.05 + inset, h - 0.05 - inset
        outer = (xx > x0) & (xx < x1) & (zz > z0) & (zz < z1)
        inner = (xx > x0 + line) & (xx < x1 - line) & (zz > z0 + line) & (zz < z1 - line)
        m[outer & ~inner] = 1
    for x in (left + 0.032, right - 0.032):
        for z in (0.082, h - 0.082):
            m = np.maximum(m, flower(xx, zz, x, z, 0.017))
    # repeating dots between the frames
    for x in np.linspace(left + 0.075, right - 0.075, 15):
        for z in (0.082, h - 0.082):
            m[np.hypot(xx - x, zz - z) < 0.0038] = 1
    for z in np.linspace(0.125, h - 0.125, 24):
        for x in (left + 0.032, right - 0.032):
            m[np.hypot(xx - x, zz - z) < 0.0038] = 1

    gx, gz = 210, 300
    verts, metres, face = [], [], []
    for j in range(gz + 1):
        for i in range(gx + 1):
            x, z = w * i / gx, h * j / gz
            edge = min(w - x, z, h - z)
            y = 0.012 * max(0, 1 - edge / 0.014) ** 2.2
            y += 0.011 * math.exp(-(((x - 0.055) / 0.013) ** 2))  # hinge groove
            verts.append((x - w / 2, y, z))
            metres.append((x, z))
            face.append((x / w, z / h))
    faces = [
        (a, a + 1, a + gx + 2, a + gx + 1) for j in range(gz) for i in range(gx) for a in (j * (gx + 1) + i,)
    ]
    mat = material(
        "cover", "leather_white", 0.42, linear(COLOURS[colour]), bump=2.6, gold=mask_image("cover", m), rough=(0.34, 0.62)
    )
    # noise scales are in metres; the cover is drawn about 3x life size
    for node in mat.node_tree.nodes:
        if node.type == "TEX_NOISE":
            node.inputs["Scale"].default_value *= 0.3
    return add_mesh("cover", verts, faces, mat, metres, face, smooth=True)


def append(path, names):
    with bpy.data.libraries.load(path) as (source, target):
        target.objects = [n for n in source.objects if n in names]
    for obj in target.objects:
        bpy.context.collection.objects.link(obj)
    return target.objects


def place(objects, x, y, z, scale, turn=0):
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    for obj in objects:
        obj.parent = root
    root.location, root.scale = (x, y, z), (scale,) * 3
    root.rotation_euler[2] = turn


def decor_scene(floors):
    # only a floor and a back catch shadows, so nothing but the object's own shadow is in the picture
    plain = bpy.data.materials.new("plain")
    for low, high in [((-2, DEPTH - 0.012, -1), (2, DEPTH, 2))] + [((-2, 0.002, f - 0.02), (2, DEPTH, f)) for f in floors]:
        box("catcher", low, high, plain, bevel=0).is_shadow_catcher = True
    lamp((0, 0, 0.36), 0.95)


for job in JOBS:
    kind, _, option = job.partition(":")
    scene = reset()
    if kind.startswith("cabinet"):
        width = WIDTHS[kind.split("-")[1]]
        cabinet(width)
        wall = box("wall", (-3, DEPTH + 0.002, -2), (3, DEPTH + 0.02, 3), material("w", "beige_wall_001", 1), bevel=0)
        wall.is_shadow_catcher = True
        lamp((0, 0, 0.36), 2.1)
        half = width / 2 + MARGIN
        inner = width / 2 - SIDE
        meta = {f"floor{i}": (inner, BOOK_Y, f) for i, f in enumerate(FLOORS)}
        meta |= {f"front{i}": (inner, 0, f) for i, f in enumerate(FLOORS)}
        meta |= {"left": (-width / 2, 0, 0), "top": (0, 0, TOP), "bottom": (0, 0, 0)}
        shoot(scene, kind, (-half, -MARGIN), (half, TOP + MARGIN), BOOK_Y, 1700 if width > 0.6 else 2200, meta)
    elif kind == "spine":
        spine(option)
        EYE.z = 0.16
        area_light((-0.45, -0.75, 0.55), (0, 0, 0.12), 0.25, 9, (1, 0.84, 0.66))
        area_light((0.8, -0.8, 0.2), (0, 0, 0.12), 0.5, 1.5, (0.8, 0.88, 1))
        shoot(scene, f"spine-{option}", (-0.026, 0), (0.026, 0.225), 0.004, 6400)
        EYE.z = 0.50
    elif kind == "cover":
        cover(option)
        area_light((-1.3, -1.7, 1.9), (0, 0, 0.5), 0.8, 75, (1, 0.86, 0.70))
        area_light((1.6, -1.8, 0.6), (0, 0, 0.5), 1.5, 14, (0.8, 0.88, 1))
        shoot(scene, f"cover-{option}", (-0.35, 0), (0.35, 1.0), 0, 1000)
    elif kind == "plant":
        decor_scene(FLOORS[:1])
        names = [f"potted_plant_02_{p}" for p in ("dirt", "leaves", "pot")]
        place(append(f"{ASSETS}/potted_plant_02/potted_plant_02.blend", names), 0.36, 0.09, FLOORS[0], 0.225, 0.5)
        shoot(scene, "plant", (0.24, FLOORS[0] - 0.02), (0.48, FLOORS[0] + 0.25), BOOK_Y, 2700, {"foot": (0.36, BOOK_Y, FLOORS[0])})
    elif kind == "candle":
        decor_scene(FLOORS[1:])
        (stick,) = append(f"{ASSETS}/brass_candleholders/brass_candleholders.blend", ["brass_candleholder_01"])
        stick.location = (0, 0, 0)
        place([stick], -0.40, 0.08, FLOORS[1], 0.62)
        flame = bpy.data.lights.new("flame", "POINT")
        flame.energy, flame.color, flame.shadow_soft_size = 0.35, (1, 0.55, 0.2), 0.006
        glow = bpy.data.objects.new("flame", flame)
        glow.location = (-0.40, 0.07, FLOORS[1] + 0.366 * 0.62 + 0.004)
        bpy.context.collection.objects.link(glow)
        shoot(scene, "candle", (-0.49, FLOORS[1] - 0.02), (-0.31, FLOORS[1] + 0.26), BOOK_Y, 2700, {"foot": (-0.40, BOOK_Y, FLOORS[1])})
    elif kind == "book-stack":
        decor_scene(FLOORS[:1])
        z = FLOORS[0]
        paper = bpy.data.materials.new("paper")
        paper.use_nodes = True
        paper.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.5, 0.33, 1)
        for i, (colour, thick, length, dx, turn) in enumerate(
            (("navy", 0.036, 0.172, 0, 0.02), ("oxblood", 0.030, 0.180, 0.004, -0.05), ("teal", 0.026, 0.158, -0.005, 0.07))
        ):
            back = spine(colour, thick, length, f"stack{i}")
            back.rotation_euler = (0, math.pi / 2, 0)
            back.location = (-length / 2, 0, thick / 2)
            leather = back.data.materials[0]
            parts = [back]
            for low in (0, thick - 0.003):
                parts.append(box("board", (-length / 2, thick * 0.2, low), (length / 2, 0.115, low + 0.003), leather, "x", 0.001))
            parts.append(box("pages", (-length / 2 + 0.004, 0.01, 0.003), (length / 2 - 0.004, 0.111, thick - 0.003), paper, "x", 0))
            place(parts, -0.38 + dx, BOOK_Y + 0.012, z, 1, turn)
            z += thick
        shoot(scene, "book-stack", (-0.49, FLOORS[0] - 0.02), (-0.25, FLOORS[0] + 0.13), BOOK_Y, 2700, {"foot": (-0.38, BOOK_Y, FLOORS[0])})
    print("DONE", job, flush=True)
