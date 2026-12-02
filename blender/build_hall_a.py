"""Rebuild Hall A as a gray-box that matches the map plan.

Run:  blender -b blender/hall-0.blend -P blender/build_hall_a.py -- blender/hall-a.blend

Conventions (see the map and level plan doc):
- 1 Blender unit = 1 m. Every object keeps scale 1; sizes live in the mesh.
- Hall origin = centre of the entrance, floor level. X across, +Y into the hall, Z up.
- One hall only. Booth details live on each booth's <id>_Screen mesh (interactive screen).
- Booth module 3 m x 3 m, walls 2.5 m. Collections named by ID: hall-a_shell, a01..a06, hall-a_nav.
- Each booth collection's instance offset = its front-left floor corner (the booth origin).
"""
import sys
import bpy
import bmesh
from math import radians
from mathutils import Vector

out = sys.argv[-1]

HALL_W, HALL_D, HALL_H = 18.0, 21.0, 7.0   # m
WALL_T = 0.2                               # hall wall thickness
AISLE = 3.0                                # main aisle width, also the entrance gap
DOOR_H = 4.0                               # entrance height
BOOTH_H, BOOTH_T = 2.5, 0.1                # booth wall height and thickness

# Booth slots: id -> (side, y_start, length along aisle). side -1 = left row, +1 = right row.
BOOTHS = {
    "a01": (-1, 3.0, 3.0),
    "a02": (-1, 6.0, 3.0),
    "a03": (-1, 12.0, 6.0),
    "a04": (+1, 3.0, 3.0),
    "a05": (+1, 6.0, 6.0),
    "a06": (+1, 15.0, 3.0),
}
BOOTH_DEPTH = 3.0


def clear_collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        return
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)


def new_collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def box(name, lo, hi, coll):
    """Axis-aligned box from corner lo to corner hi (metres). Origin at its centre, scale 1."""
    lo, hi = Vector(lo), Vector(hi)
    size, centre = hi - lo, (lo + hi) / 2
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size.x, v.co.y * size.y, v.co.z * size.z))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = centre
    coll.objects.link(ob)
    return ob


scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = "METERS"

# Remove the first-draft collections; keep the user's "Collection" (lights, camera, emitter) as a preview set.
for name in ["hall-a_shell", "booth-a01", "booth-a02", "booth-a03", "booth-a04", "hall-a", "hall-a_nav"] + list(BOOTHS):
    clear_collection(name)

root = new_collection("hall-a", scene.collection)
shell = new_collection("hall-a_shell", root)

# --- Shell: floor, ceiling, four walls with an entrance gap in the front wall
hw = HALL_W / 2
box("hall-a_floor", (-hw, 0, -0.1), (hw, HALL_D, 0), shell)
box("hall-a_ceiling", (-hw, 0, HALL_H), (hw, HALL_D, HALL_H + 0.1), shell)
box("hall-a_wall_back", (-hw - WALL_T, HALL_D, 0), (hw + WALL_T, HALL_D + WALL_T, HALL_H), shell)
box("hall-a_wall_left", (-hw - WALL_T, 0, 0), (-hw, HALL_D, HALL_H), shell)
box("hall-a_wall_right", (hw, 0, 0), (hw + WALL_T, HALL_D, HALL_H), shell)
box("hall-a_wall_front_l", (-hw - WALL_T, -WALL_T, 0), (-AISLE / 2, 0, HALL_H), shell)
box("hall-a_wall_front_r", (AISLE / 2, -WALL_T, 0), (hw + WALL_T, 0, HALL_H), shell)
box("hall-a_wall_front_top", (-AISLE / 2, -WALL_T, DOOR_H), (AISLE / 2, 0, HALL_H), shell)

# --- Booths: floor plate, back wall, two side walls, info counter. Open front faces the aisle.
for bid, (side, y0, length) in BOOTHS.items():
    c = new_collection(bid, root)
    front_x = side * AISLE / 2                    # -1.5 (left row) or +1.5 (right row)
    back_x = front_x + side * BOOTH_DEPTH         # -4.5 or +4.5
    xa, xb = sorted((front_x, back_x))
    y1 = y0 + length
    box(f"{bid}_floor", (xa, y0, 0), (xb, y1, 0.05), c)
    bx = (back_x - side * BOOTH_T, back_x) if side < 0 else (back_x - BOOTH_T, back_x)
    box(f"{bid}_wall_back", (min(bx), y0, 0), (max(bx), y1, BOOTH_H), c)
    box(f"{bid}_wall_side_a", (xa, y0, 0), (xb, y0 + BOOTH_T, BOOTH_H), c)
    box(f"{bid}_wall_side_b", (xa, y1 - BOOTH_T, 0), (xb, y1, BOOTH_H), c)
    # Interactive screen on the inner face of the back wall: 1.6 m x 0.9 m (16:9), bottom edge 1.1 m up.
    # The page draws the exhibitor's content onto this mesh. Thin box, 3 cm proud of the wall.
    cy = y0 + length / 2
    wall_face = back_x - side * BOOTH_T          # inner face of the back wall
    sx = (wall_face, wall_face - side * 0.03)
    box(f"{bid}_Screen", (min(sx), cy - 0.8, 1.1), (max(sx), cy + 0.8, 2.0), c)
    # Low counter 1 m in from the front (a prop, not clickable).
    cx = front_x + side * 1.0
    box(f"{bid}_counter", (cx - 0.25, cy - 0.6, 0.05), (cx + 0.25, cy + 0.6, 1.05), c)
    # Booth origin = front-left floor corner as seen from the aisle (left row: low y; right row: high y).
    # Standing in the aisle facing a left-row booth (looking -X), your left hand points to -Y.
    c.instance_offset = (front_x, y0 if side < 0 else y1, 0)

# --- Nav: spawn point 1 m inside the entrance, facing into the hall (+Y)
nav = new_collection("hall-a_nav", root)
spawn = bpy.data.objects.new("spawn", None)
spawn.empty_display_type = "SINGLE_ARROW"
spawn.location = (0, 1, 0)
spawn.rotation_euler = (radians(-90), 0, 0)   # arrow points +Y
nav.objects.link(spawn)

# --- Preview set (not exported): move the user's lights, emitter and camera inside the hall
prev = bpy.data.collections.get("Collection")
if prev:
    prev.name = "preview"
    lights = sorted([o for o in prev.objects if o.type == "LIGHT"], key=lambda o: o.name)
    spots = [(-6, 4), (6, 4), (-6, 17), (6, 17)]
    for o, (x, y) in zip(lights, spots):
        o.location = (x, y, HALL_H - 1)
        o.scale = (1, 1, 1)
    em = prev.objects.get("emitter")
    if em:
        em.name = "ceiling_light"
        em.location = (0, HALL_D / 2, HALL_H - 0.05)
        em.rotation_euler = (radians(180), 0, 0)  # face down
        em.scale = (1, 1, 1)
        em.data.transform(__import__("mathutils").Matrix.Diagonal((3.0, 3.0, 1.0, 1.0)))  # 6 m x 6 m panel
    cam = prev.objects.get("Camera")
    if cam:
        cam.location = (0, 1, 1.6)
        cam.rotation_euler = (radians(90), 0, 0)  # eye height, looking into the hall
        scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=out)
print("saved", out)
