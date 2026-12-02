# Hall A browser test

Gray-box viewer for Hall A. Walking controls come from the Room One test (answernewsonline-sudo/exibitions).

## Run it
- Online (from this branch): see the link in the project thread, or open `web/index.html` through any static host.
- Locally: `cd web && python3 -m http.server 8000`, then open http://localhost:8000/ (or `npx serve web`).
  Opening the file directly (file://) does not work: the page fetches JSON and .glb files.

## What it tests
- Floor plan: shell and six booth slots from `expo26/hall-a/manifest.json`.
- Navigation: drag to look, click or tap the floor to walk, WASD/arrows, Q/E turn, Shift faster, wheel to step,
  `[` `]` or "Next booth" to jump between booth screens, Esc to step back.
- Collisions: hall walls from `nav.json`; booth walls and counters once a booth is loaded; a booth that is not
  loaded blocks walking as one box.
- Loading by distance: a booth's `booth.glb` loads within 9 m; at most 4 full booths stay in memory. The mini-map
  shows loaded booths (blue), the load radius and you (orange). Timings are listed under it.
- Screens: each booth's `aNN_Screen` shows a canvas texture. Click it to stand in front; tabs and Back work.
- Deep links: `index.html#a03` opens straight at booth a03's screen.

## Files
| Path | Made by |
| --- | --- |
| `expo26/hall-a/shell.glb`, `aNN/booth.glb`, `nav.json`, `manifest.json` | `blender/export_web.py` from `blender/hall-a.blend` |
| `expo26/exhibitors.json` | hand-written placeholder content |

Re-export after editing the .blend:
`blender -b blender/hall-a.blend -P blender/export_web.py -- web/expo26/hall-a`

Not in this test yet (see the plan doc): lod1 models (a translucent box stands in), KTX2/Draco compression,
baked lighting, device quality tiers, real exhibitor content and video.
