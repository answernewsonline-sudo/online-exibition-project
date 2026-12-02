# Blender files

| File | What it is |
| --- | --- |
| `hall-0.blend` | First gray-box draft (sizes doubled: default plane is 2 m, scaled by 18 = 36 m). Kept for comparison. |
| `hall-a.blend` | Hall A gray-box matching the map plan. Made by `build_hall_a.py` from `hall-0.blend`. |
| `export_web.py` | Exports Hall A for the browser into `web/expo26/hall-a/` (see `web/README.md`). |
| `build_hall_a.py` | Rebuilds `hall-a.blend`: `blender -b blender/hall-0.blend -P blender/build_hall_a.py -- blender/hall-a.blend` |

Hall A conventions (one hall only; exhibitor details are shown on each booth's screen):
- 1 unit = 1 m, every object at scale 1 (sizes are in the mesh, not in Scale).
- Origin = centre of the entrance at floor level. X across, +Y into the hall, Z up. After glTF export (+Y up) Blender +Y becomes Three.js -Z.
- Hall 18 x 21 m, walls 7 m, entrance gap 3 x 4 m. Main aisle x -1.5..1.5.
- Collections: `hall-a_shell` (floor, walls, ceiling), `a01`..`a06` (one per booth), `hall-a_nav` (`spawn`), `preview` (lights, camera, ceiling light; not exported).
- Booth objects: `<id>_floor`, `<id>_wall_back`, `<id>_wall_side_a/b`, `<id>_Screen` (interactive screen, 1.6 x 0.9 m on the back wall, bottom at 1.1 m), `<id>_counter` (prop).
- Each booth collection's Instance Offset = its front-left floor corner (Object Properties > Collection > Instancing).

Previews: `docs/hall-a-top.png` (plan view, ceiling hidden), `docs/hall-a-eye.png` (from the spawn point).
