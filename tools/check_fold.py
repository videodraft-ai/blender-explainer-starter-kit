"""Run inside Blender to check both tab and ridge contacts at every frame."""
import sys

if "--help" in sys.argv[1:]:
    print("Usage: blender -b blender/paper-fold.blend --python tools/check_fold.py")
    sys.exit(0)

import bpy
from mathutils import Vector

scene = bpy.context.scene
length = scene["Panel length"]
distance = scene["Tab distance"]
max_error = 0
for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    apex = scene.objects["Central paper crease"].matrix_world.translation
    for side, label in [(-1, "Left"), (1, "Right")]:
        page = scene.objects[f"{label} page pivot"].matrix_world
        panel = scene.objects[f"{label} folding panel hinge"].matrix_world
        tab = page @ Vector((side * distance, 0, 0))
        upper = panel @ Vector((-side * length, 0, 0))
        max_error = max(max_error, (tab - panel.translation).length, (upper - apex).length)
if max_error > 1e-4:
    raise ValueError(f"Fold contact error is {max_error:.6f} scene units.")
print(f"Checked {scene.frame_end - scene.frame_start + 1} frames. Max contact error {max_error:.8f}.")
