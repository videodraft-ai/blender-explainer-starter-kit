"""Build a skinned original blocking character and three example FK poses."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Workshop Character | Pose Lab"
collection = bpy.data.collections.new("Workshop Character")
scene.collection.children.link(collection)


def move_to_rig_collection(obj):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)


def shader(name, rgba, roughness):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgba, 1)
    material.use_nodes = True
    surface = material.node_tree.nodes["Principled BSDF"]
    surface.inputs["Base Color"].default_value = (*rgba, 1)
    surface.inputs["Roughness"].default_value = roughness
    return material


skin = shader("Warm skin", (0.50, 0.245, 0.132), 0.57)
cloth = shader("Ochre cotton overshirt", (0.62, 0.283, 0.083), 0.73)
collar = shader("Undyed canvas", (0.78, 0.71, 0.56), 0.76)
denim = shader("Petrol trousers", (0.035, 0.12, 0.138), 0.81)
leather = shader("Dark boot leather", (0.070, 0.033, 0.024), 0.57)
hair = shader("Chestnut hair", (0.078, 0.041, 0.022), 0.66)
pupil = shader("Deep brown iris", (0.044, 0.022, 0.015), 0.4)
black = shader("Graphite soles and shirt buttons", (0.032, 0.040, 0.045), 0.68)
linen = shader("Teal set", (0.09, 0.22, 0.23), 0.74)

armature = bpy.data.armatures.new("Workshop Skeleton")
rig = bpy.data.objects.new("Workshop Rig", armature)
collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
rig.show_in_front = True
armature.display_type = "STICK"

bpy.ops.object.mode_set(mode="EDIT")
bones = armature.edit_bones


def make_bone(name, head, tail, parent=None):
    bone = bones.new(name)
    bone.head = head
    bone.tail = tail
    if parent:
        bone.parent = bones[parent]
    return bone


make_bone("root", (0, 0, 0), (0, 0, 0.18))
make_bone("hips", (0, 0, 0.88), (0, 0, 1.00), "root")
make_bone("spine", (0, 0, 1.00), (0, 0, 1.34), "hips")
make_bone("neck", (0, 0, 1.34), (0, 0, 1.47), "spine")
make_bone("head", (0, 0, 1.47), (0, 0, 1.71), "neck")

limb_points = {}
for side, suffix in [(1, ".L"), (-1, ".R")]:
    shoulder = (side * 0.203, 0, 1.35)
    elbow = (side * 0.307, -0.01, 1.105)
    wrist = (side * 0.352, -0.039, 0.885)
    fingertip = (side * 0.365, -0.060, 0.761)
    hip = (side * 0.104, 0, 0.94)
    knee = (side * 0.11, -0.022, 0.548)
    ankle = (side * 0.114, 0.013, 0.16)
    toe = (side * 0.114, -0.157, 0.078)
    limb_points[suffix] = (shoulder, elbow, wrist, fingertip, hip, knee, ankle, toe)
    make_bone("upper_arm" + suffix, shoulder, elbow, "spine")
    make_bone("forearm" + suffix, elbow, wrist, "upper_arm" + suffix)
    make_bone("hand" + suffix, wrist, fingertip, "forearm" + suffix)
    make_bone("thigh" + suffix, hip, knee, "hips")
    make_bone("shin" + suffix, knee, ankle, "thigh" + suffix)
    make_bone("foot" + suffix, ankle, toe, "shin" + suffix)

bpy.ops.object.mode_set(mode="OBJECT")


def bind(obj, name, material, bone):
    obj.name = name
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = True
    if bone:
        move_to_rig_collection(obj)
        binding = obj.vertex_groups.new(name=bone)
        binding.add(list(range(len(obj.data.vertices))), 1, "REPLACE")
        modifier = obj.modifiers.new("Workshop skin weights", "ARMATURE")
        modifier.object = rig
        obj.parent = rig
    return obj


def oval(name, location, size, material, bone=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=location)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return bind(obj, name, material, bone)


def limb(name, point_a, point_b, radius, material, bone):
    a, b = Vector(point_a), Vector(point_b)
    segment = oval(name, (a + b) / 2, (radius[0], radius[1], (a - b).length * 0.59),
                   material, bone)
    segment.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return segment


oval("Hips", (0, 0, 0.952), (0.183, 0.101, 0.145), denim, "hips")
oval("Overshirt torso", (0, 0, 1.208), (0.213, 0.112, 0.241), cloth, "spine")
oval("Canvas collar", (0, -0.011, 1.391), (0.098, 0.076, 0.04), collar, "spine")
oval("Neck", (0, 0, 1.438), (0.064, 0.055, 0.085), skin, "neck")
oval("Head", (0, -0.011, 1.588), (0.114, 0.098, 0.152), skin, "head")
oval("Hair cap", (0, 0.010, 1.675), (0.119, 0.100, 0.090), hair, "head")
sweep = oval("Hair part", (-0.032, -0.043, 1.708), (0.091, 0.064, 0.042), hair, "head")
sweep.rotation_euler.y = -0.25
oval("Nose", (0, -0.106, 1.584), (0.022, 0.026, 0.032), skin, "head")
oval("Mouth", (0, -0.099, 1.544), (0.031, 0.009, 0.006), leather, "head")
for side in [-1, 1]:
    oval("Ear", (side * 0.107, -0.015, 1.593), (0.025, 0.022, 0.037), skin, "head")
    oval("Eye", (side * 0.043, -0.101, 1.612), (0.022, 0.010, 0.012), collar, "head")
    oval("Iris", (side * 0.043, -0.109, 1.612), (0.008, 0.005, 0.009), pupil, "head")
    brow = oval("Brow", (side * 0.046, -0.100, 1.638), (0.026, 0.007, 0.006), hair, "head")
    brow.rotation_euler.y = side * 0.12
for z in [1.115, 1.167, 1.218, 1.269, 1.321]:
    oval("Overshirt button", (0, -0.11, z), (0.008, 0.005, 0.008), black, "spine")

for suffix, points in limb_points.items():
    shoulder, elbow, wrist, fingertip, hip, knee, ankle, toe = points
    side = 1 if suffix == ".L" else -1
    limb("Shoulder sleeve" + suffix, shoulder, elbow, (0.065, 0.066), cloth, "upper_arm" + suffix)
    limb("Forearm sleeve" + suffix, elbow, wrist, (0.047, 0.047), cloth, "forearm" + suffix)
    oval("Rolled cuff" + suffix, wrist, (0.049, 0.045, 0.033), collar, "forearm" + suffix)
    limb("Palm and fingers" + suffix, wrist, fingertip, (0.034, 0.023), skin, "hand" + suffix)
    oval("Thumb" + suffix, (wrist[0] - side * 0.026, -0.06, 0.812),
         (0.017, 0.019, 0.035), skin, "hand" + suffix)
    limb("Upper trouser leg" + suffix, hip, knee, (0.091, 0.083), denim, "thigh" + suffix)
    limb("Lower trouser leg" + suffix, knee, ankle, (0.069, 0.066), denim, "shin" + suffix)
    oval("Boot" + suffix, (toe[0], -0.061, 0.111), (0.072, 0.147, 0.080), leather, "foot" + suffix)
    oval("Sole" + suffix, (toe[0], -0.070, 0.049), (0.075, 0.149, 0.032), black, "foot" + suffix)

gesture = {
    1: {},
    25: {"head": (0.01, 0.12, -0.045), "upper_arm.R": (-0.68, -0.1, 0.28),
         "forearm.R": (-0.54, 0.1, 0.21)},
    55: {"head": (0.025, 0.20, -0.08), "upper_arm.R": (-1.03, -0.18, 0.38),
         "forearm.R": (-0.65, 0.16, 0.17), "hand.R": (-0.12, 0.15, 0.20)},
    90: {},
}
for frame, pose in gesture.items():
    for name in ["head", "upper_arm.R", "forearm.R", "hand.R"]:
        bone = rig.pose.bones[name]
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = pose.get(name, (0, 0, 0))
        bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0.017))
bpy.context.object.name = "Pose test ground"
bpy.context.object.data.materials.append(linen)


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


bpy.ops.object.camera_add(location=(2.18, -4.85, 2.18))
scene.camera = bpy.context.object
aim(scene.camera, (0, 0, 0.90))
scene.camera.data.lens = 53

for name, location, energy, size, color in [
    ("Face key", (-3, -4, 5), 400, 4, (1.0, 0.83, 0.69)),
    ("Soft lift", (3, -1, 2), 140, 3, (0.68, 0.83, 1.0)),
    ("Back edge", (1, 2, 4), 340, 2.6, (1.0, 0.87, 0.66)),
]:
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size, light.color = energy, size, color
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = location
    aim(obj, (0, 0, 0.95))

scene.world = bpy.data.worlds.new("Ambient fill")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.27
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_end = 90
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.filepath = "//frames/character_"
scene.frame_set(25)
scene.unit_settings.system = "METRIC"
scene.timeline_markers.new("Rest", frame=1)
scene.timeline_markers.new("Begin gesture", frame=25)
scene.timeline_markers.new("Held gesture", frame=55)
scene.timeline_markers.new("Return to rest", frame=90)
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
bpy.context.preferences.filepaths.save_version = 0
output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
output.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
