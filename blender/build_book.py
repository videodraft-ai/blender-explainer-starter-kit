"""Build an editable pop-up spread with dimensioned paper-fold geometry."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

TAU = math.tau
PAGE_WIDTH = 3.56
PAGE_DEPTH = 5.0
TAB_DISTANCE = 1.48
PANEL_LENGTH = 1.92
PANEL_DEPTH = 2.94
HINGE_Z = 0.33
FRAME_END = 360

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Paper Fold | Four Cameras"


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


def move_to(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)
    return obj


def material(name, hex_rgb, roughness=0.5, grain=0.0, metallic=0.0):
    rgb = tuple(int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
    linear = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*linear, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*linear, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if grain:
        noise = mat.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 155
        noise.inputs["Detail"].default_value = 2
        bump = mat.node_tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = 0.013
        mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        mat.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def finish(obj, name, mat, coll):
    obj.name = name
    obj.data.materials.append(mat)
    return move_to(obj, coll)


def box(name, loc, dimensions, mat, coll, bevel=0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(obj, name, mat, coll)
    obj.parent = parent
    obj.location = loc
    if bevel:
        mod = obj.modifiers.new("Rounded stock edge", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        bpy.ops.object.modifier_add(type="WEIGHTED_NORMAL")
    return obj


def label(name, body, loc, size, mat, coll, parent=None):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.00025
    curve.align_x = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    obj.data.materials.append(mat)
    coll.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    return obj


def empty(name, coll):
    obj = bpy.data.objects.new(name, None)
    coll.objects.link(obj)
    obj.empty_display_size = 0.3
    return obj


def rounded_cylinder(name, loc, radius, depth, mat, coll):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=depth, location=loc)
    obj = finish(bpy.context.object, name, mat, coll)
    bevel = obj.modifiers.new("Edge highlight", "BEVEL")
    bevel.width = 0.05
    bevel.segments = 3
    bpy.ops.object.modifier_add(type="WEIGHTED_NORMAL")
    return obj


book = group("01 | Editable book and linkage")
stage = group("02 | Tabletop and props")
studio = group("03 | Cameras and studio lights")

cloth = material("Juniper bookcloth", "214B50", 0.77, 0.29)
paper = material("Ivory uncoated sheet", "F9E8C6", 0.66, 0.13)
edge = material("Warm edge stock", "BFA983", 0.78, 0.23)
ink = material("Printed juniper ink", "294A50", 0.77)
teal = material("Fold panel | peacock", "39A69C", 0.58, 0.16)
orange = material("Fold panel | vermilion", "E67947", 0.57, 0.16)
yellow = material("Attachment tabs | ochre", "F6B242", 0.53, 0.13)
cream = material("Cream print", "FFF1CF", 0.6)
desk = material("Petrol seamless", "28424B", 0.56, 0.13)
brass = material("Brass details", "B68C49", 0.4, metallic=0.6)
pencil = material("Desaturated vermilion lacquer", "943C37", 0.42)

roots = {}
panels = {}
for side, name in [(-1, "Left"), (1, "Right")]:
    hinge = empty(f"{name} page pivot", book)
    hinge.location.z = HINGE_Z
    roots[side] = hinge
    box(f"{name} bookcloth board", (side * 1.84, 0, -0.23), (3.67, 5.22, 0.15), cloth, book, 0.058, hinge)
    box(f"{name} page block", (side * 1.795, 0, -0.104), (3.54, 5.00, 0.13), edge, book, 0.025, hinge)
    box(f"{name} face sheet", (side * 1.795, 0, -0.014), (3.54, 5.00, 0.028), paper, book, 0.012, hinge)
    for layer in range(4):
        z = -0.157 + 0.027 * layer
        box(f"{name} fore-edge signature {layer + 1}", (side * 3.56, 0, z),
            (0.009, 4.89, 0.006), paper, book, 0, hinge)
        for y in (-2.50, 2.50):
            box(f"{name} head and tail signature", (side * 1.79, y, z),
                (3.48, 0.005, 0.006), paper, book, 0, hinge)
    box(f"{name} yellow glued tab", (side * TAB_DISTANCE, 0, 0.010),
        (0.27, PANEL_DEPTH + 0.12, 0.020), yellow, book, 0.006, hinge)
    for y in (-2.22, 1.95):
        box(f"{name} print rule", (side * 1.82, y, 0.002),
            (2.92, 0.012, 0.002), ink, book, 0, hinge)
    label(f"{name} folio", "01  /  THE FOLD" if side < 0 else "02  /  THE RISE",
          (side * 1.82, -2.11, 0.004), 0.172, ink, book, hinge)
    label(f"{name} figure note", "PAPER MECHANISMS", (side * 1.82, 2.06, 0.004),
          0.17, ink, book, hinge)

    panel = empty(f"{name} folding panel hinge", book)
    panels[side] = panel
    panel_mat = orange if side < 0 else teal
    box(f"{name} folding panel", (-side * PANEL_LENGTH / 2, 0, 0.007),
        (PANEL_LENGTH, PANEL_DEPTH, 0.025), panel_mat, book, 0.007, panel)
    for y in (-1.29, 1.29):
        box(f"{name} panel printed edge", (-side * PANEL_LENGTH / 2, y, 0.020),
            (PANEL_LENGTH - 0.16, 0.016, 0.002), cream, book, 0, panel)
    label(f"{name} panel identifier", "PANEL A" if side < 0 else "PANEL B",
          (-side * PANEL_LENGTH / 2, -0.08, 0.021), 0.21, cream, book, panel)

ridge = box("Central paper crease", (0, 0, HINGE_Z), (0.025, PANEL_DEPTH, 0.024), cream, book, 0.005)
spine = box("Flexible cloth spine", (0, 0, HINGE_Z - 0.22), (0.24, 5.22, 0.15), cloth, book, 0.063)
curve = [(8 + 4 * math.sin(TAU * i / 128), 4 - 4 * math.cos(TAU * i / 128) - 0.01)
         for i in range(33)]
profile = [(-40, -0.01), *curve, (12, 23)]
vertices = [(x, y, z) for y, z in profile for x in (-40, 40)]
faces = [(i, i + 1, i + 3, i + 2) for i in range(0, len(vertices) - 2, 2)]
sweep_mesh = bpy.data.meshes.new("Cyclorama")
sweep_mesh.from_pydata(vertices, [], faces)
sweep = bpy.data.objects.new("Seamless studio sweep", sweep_mesh)
stage.objects.link(sweep)
sweep.data.materials.append(desk)
for polygon in sweep_mesh.polygons:
    polygon.use_smooth = True
for i, (x, y, a) in enumerate([(-4.7, 2.0, 0.27), (4.75, 2.48, -0.24)]):
    prop = box(f"Workshop card {i + 1}", (x, y, 0.025), (1.22, 1.78, 0.064), paper, stage)
    prop.rotation_euler.z = a
    label("Workshop imprint", "FOLD LAB", (0, -0.12, 0.048), 0.18, ink, stage, prop)
    box("Specimen swatch", (0, 0.3, 0.037), (0.71, 0.28, 0.015),
        orange if i == 0 else teal, stage, 0.01, prop)
rounded_cylinder("Pattern weight", (4.68, 2.60, 0.17), 0.32, 0.22, brass, stage)
pen = box("Bookbinder pencil", (3.8, -3.4, 0.07), (2.62, 0.13, 0.13), pencil, stage, 0.024)
pen.rotation_euler.z = -0.21
box("Pencil ferrule", (1.18, 0, 0), (0.20, 0.142, 0.142), brass, stage, 0.02, pen)


def fold(degrees):
    half_angle = math.radians(degrees) / 2
    spread = TAB_DISTANCE * math.sin(half_angle)
    height = HINGE_Z + TAB_DISTANCE * math.cos(half_angle)
    apex = height + math.sqrt(PANEL_LENGTH ** 2 - spread ** 2)
    return half_angle, spread, height, apex


def opening(frame):
    keys = [(1, 32), (84, 92), (95, 95), (188, 147), (205, 150), (279, 178), (315, 179), (360, 169)]
    for (a, first), (b, last) in zip(keys, keys[1:]):
        if frame <= b:
            progress = (frame - a) / (b - a)
            eased = progress ** 2 * (3 - 2 * progress)
            return first + (last - first) * eased
    return keys[-1][1]


for frame in range(1, FRAME_END + 1):
    half_angle, spread, height, apex = fold(opening(frame))
    for side in (-1, 1):
        hinge, panel = roots[side], panels[side]
        hinge.rotation_euler.y = side * (half_angle - math.pi / 2)
        hinge.keyframe_insert(data_path="rotation_euler", frame=frame, index=1)
        panel.location = (side * spread, 0, height)
        panel.rotation_euler.y = side * math.atan2(apex - height, spread)
        panel.keyframe_insert(data_path="location", frame=frame)
        panel.keyframe_insert(data_path="rotation_euler", frame=frame, index=1)
    ridge.location.z = apex
    ridge.keyframe_insert(data_path="location", frame=frame, index=2)


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def camera(name, span, lens, positions):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    studio.objects.link(cam)
    data.sensor_fit = "HORIZONTAL"
    data.lens = lens
    for frame, pos, target in zip(span, *positions):
        cam.location = pos
        aim(cam, target)
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    scene.timeline_markers.new(name, frame=span[0]).camera = cam
    return cam


scene.camera = camera("01 | Open on the action", (1, 84), 47,
                      ([(7.3, -8.5, 7.1), (6.0, -8.9, 7.9)], [(0, 0, 1.64), (0, 0, 1.65)]))
camera("02 | Follow the glued tabs", (85, 188), 52,
       ([(4.9, -7.4, 4.5), (3.45, -7.1, 4.05)], [(0, -0.16, 1.4), (0, -0.38, 1.15)]))
camera("03 | See the linkage from the side", (189, 279), 49,
       ([(0.50, -8.0, 3.48), (-1.15, -8.7, 4.15)], [(0, -0.12, 1.14), (0, -0.11, 1.22)]))
camera("04 | Reveal the spread", (280, 360), 43,
       ([(6.0, -10.3, 8.95), (4.4, -10.7, 9.1)], [(0, 0, 0.68), (0, 0, 0.65)]))


def area(name, pos, color, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.color = color
    data.energy = power
    data.shape = "DISK"
    data.size = size
    light = bpy.data.objects.new(name, data)
    studio.objects.link(light)
    light.location = pos
    aim(light, (0, 0, 0.8))


area("Warm broad key", (-6, -4, 9), (1.0, 0.88, 0.73), 2150, 7)
area("Cool fill", (6, -1, 5), (0.69, 0.87, 1.0), 870, 6)
area("Warm paper rim", (1, 6, 7), (1.0, 0.83, 0.68), 1650, 5)
scene.world = bpy.data.worlds.new("Soft studio ambient")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.23, 0.30, 0.37, 1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.26
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.fps_base = 1
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.render.filepath = "//frames/paper_"
scene.frame_end = FRAME_END
scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
scene["Guide"] = "The sheet hinges drive glued tabs and two constant-length panels. See the example beat sheet."
scene["Tab distance"] = TAB_DISTANCE
scene["Panel length"] = PANEL_LENGTH
scene["Hinge height"] = HINGE_Z
bpy.context.preferences.filepaths.save_version = 0
scene.frame_set(1)

for area_ui in bpy.context.screen.areas:
    if area_ui.type == "VIEW_3D":
        area_ui.spaces.active.region_3d.view_perspective = "CAMERA"

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
output.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
