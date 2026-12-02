"""Export Hall A from hall-a.blend into loadable chunks for the browser.

Run:  blender -b blender/hall-a.blend -P blender/export_web.py -- web/expo26/hall-a

Writes (one file per chunk, as the map plan describes):
  shell.glb          hall-a_shell collection (floor, walls, ceiling)
  aNN/booth.glb      each booth collection, moved to its own origin (front-left floor corner, front facing -Y)
  nav.json           spawn point and walkable floor rectangle
  manifest.json      booth slots: position, rotation, size, model path, screen object name

Coordinates in nav.json and manifest.json are Blender floor coordinates (x across, y into the hall).
The page converts them: Three.js x = x, z = -y; Blender rotation about Z = Three.js rotation about Y.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

out_dir = sys.argv[-1]
os.makedirs(out_dir, exist_ok=True)
hall = bpy.data.collections["hall-a"]
SCREEN_SUFFIX = "_Screen"


def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_cameras=False, export_lights=False, export_animations=False, export_yup=True,
    )


def floor_rect(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# --- Shell
shell = list(bpy.data.collections["hall-a_shell"].objects)
export(shell, os.path.join(out_dir, "shell.glb"))

# --- Nav: spawn + walkable floor
spawn = bpy.data.objects["spawn"]
x0, y0, x1, y1 = floor_rect(bpy.data.objects["hall-a_floor"])
nav = {
    "spawn": {"at": [round(spawn.location.x, 3), round(spawn.location.y, 3)], "faces": "+y"},
    "floor": {"min": [x0, y0], "max": [x1, y1]},
    "eye": 1.62,
}
with open(os.path.join(out_dir, "nav.json"), "w") as f:
    json.dump(nav, f, indent=2)

# --- Booths
manifest = {"id": "hall-a", "event": "expo26", "units": "m", "coords": "blender-xy",
            "shell": "shell.glb", "nav": "nav.json", "booths": {}}
for coll in sorted(hall.children, key=lambda c: c.name):
    bid = coll.name
    if len(bid) != 3 or not bid[0].isalpha():
        continue  # only aNN booth collections
    objs = list(coll.objects)
    off = Vector(coll.instance_offset)
    # Which way the open front faces: towards the aisle (x = 0).
    side = -1 if off.x < 0 else 1
    # Booth-local frame: +X along the front (viewer's right), +Y = depth away from the aisle.
    # Left row: depth runs to -X world  -> rotate +90 deg.  Right row: depth to +X world -> -90 deg.
    rot_deg = 90 if side < 0 else -90
    to_world = Matrix.Translation(off) @ Matrix.Rotation(math.radians(rot_deg), 4, "Z")
    to_local = to_world.inverted()
    saved = {o.name: o.matrix_world.copy() for o in objs}
    for o in objs:
        o.matrix_world = to_local @ o.matrix_world
    os.makedirs(os.path.join(out_dir, bid), exist_ok=True)
    export(objs, os.path.join(out_dir, bid, "booth.glb"))
    # Size from the booth floor in local space
    fl = next(o for o in objs if o.name.endswith("_floor"))
    lx0, ly0, lx1, ly1 = floor_rect(fl)
    for o in objs:
        o.matrix_world = saved[o.name]
    manifest["booths"][bid] = {
        "at": [round(off.x, 3), round(off.y, 3)],
        "rotZ": rot_deg,
        "size": [round(lx1 - lx0, 3), round(ly1 - ly0, 3)],  # [width along aisle, depth]
        "model": f"{bid}/booth.glb",
        "screen": f"{bid}{SCREEN_SUFFIX}",
    }

with open(os.path.join(out_dir, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("exported", out_dir, list(manifest["booths"]))
