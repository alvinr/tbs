<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# src/cad: parts defined once, drawn in 3D and 2D

A system is one definition (`<name>_def.py`) and one set of sheets (`<name>_sheets.py`). The 3D viewer and the sheets both read the
definition. The pinhole disc holder (`disc_def.py`, `disc_sheets.py`) is the short example; the drum (`drum_def.py`, `drum_sheets_*.py`) the long one.

| File | Holds |
|---|---|
| `kernel.py` | the only file definitions reach build123d through: `box rod cone hexagon prism bar turned laid shift cut join`, and the queries |
| `kernel_tri.py` | a solid's triangles as arrays, for the sheets; apart from `kernel.py`, whose hash every web 3D model carries |
| `part.py` | `Part`, `Joint`, the fastener `CATALOG`, `build()` (drills every joint's holes), `tube` |
| `bought.py` | the parts the project buys, one shape each from the maker's drawing, found by `parts.py` key and set in place by `put()` |
| `tote_def.py` | the four totes in place with their friction pads, caps and breathers |
| `water_kit_def.py` | the water equipment in place: pumps, accumulators, filters, valves, line fittings, and the port box in the sealed end wall |
| `water_lines_def.py` | the water lines with their adapters, elbows and hoses |
| `hose_def.py` | the hoses at every pump, tank, filter, tap and tote cap: their curves, barbs, elbows and clamps |
| `water_clips_def.py` | the clips on those lines, on their blocks or washers |
| `scenery_def.py` | what the models show round the parts: a person for scale, bare walls and floor, the chemistry in the tray, the lock levers' turn arrows |
| `route.py` | `Route`: a pipe, hose or cable through its corner points at its real outside diameter and bend radius, `clamp()` for the clips that hold it; `tight()` lists bends short of room |
| `water_routes.py` | the water lines moved over so far: TAP-01 |
| `electrical_at.py`, `corridor_at.py`, `skid_at.py`, `electrical_routes.py`, `electrical_ac.py` | where the electrical parts, the corridor's plumbing and the pinhole-wall water panel stand, and the paths of the cables |
| `electrical_parts.py`, `water_parts.py` | those systems' parts as the neighbors' sheets need them: chosen by component, already fitted |
| `electrical_labels.py`, `water_labels.py`, `lighttrap_labels.py` | the 3D models' label tables |
| `clip_rule.py` | how far apart pipe and cable clips may stand |
| `ply_cut.py`, `grp_cut.py` | the plywood and grating cut plans: pieces, nesting and saw cuts |
| `sheet.py` | `Sheet`, `View`: true-scale sections and hidden-line elevations cut from the solids, dimensions, leaders, notes |
| `threads.py` | the threads on bought parts that are no catalog fastener: rod ends, clamp spindles, magnet studs, weld studs, press-fit nuts |
| `sheets.py` | runs a system's sheets, checks the labels and their leaders, compares the text with today's sheets, builds the side-by-side page |
| `viewer.py`, `assembly.py` | the web viewer, and the node tree its motions turn |
| `webmodel.py`, `<name>_web.py` | a 3D model put together from definitions alone, with its tags, scenes and labels; listed in `viewer.WEB`, all 11 of them |
| `container_parts.py` | every part in the container by the component it belongs to, for the models that show several systems |
| `clash.py` | which parts share space, on the solids themselves; uses the lists in `contact_rules.py`, and its own for welds, sleeves and the container |
| `fit_check.py` | every round part in a round hole: a pair that turns or slides has the gap its fit needs, and one with no gap has a reason not to move (about 1 min) |
| `sweep.py` | the hinged panel's full swing against the container and everything left in it for transport |
| `joint_check.py` | every bolt, screw and rivet on the solids: holds something, 1.5 diameters from an edge, long enough for its nut, not standing far out; a pointed screw with enough full thread in the wood, its tip 1mm or more inside it; 2mm of metal between a countersink and the next head or hole (about 40 s) |
| `hardware_check.py` | every bolt, screw and rivet, with washers and nut, against every part outside its own joint, the shelf also folded up; what is left between `clash.py` and `joint_check.py` (about 1 minute) |
| `weld_check.py` | every weld touches both parts it joins, all along, and every welded stud touches the container (about 1 minute) |
| `shop_sheets.py` | which sheets, or which views of a sheet, are black and white because a shop makes a part from them; `sheets.py` faults a sheet that is in no group or drawn the other way |
| `hole_check.py` | every hole of every part on the fab sheets: its center has a dimension, or a center line, across and up (film plane 1 min, all systems 3 min) |
| `cutout_check.py` | a list to judge by eye: every window, slot and notch of the flat made parts, with the sheets that give its size and its place; the made parts with no overall size on a black and white sheet; the drilled parts on none of `hole_check.py`'s sheets (8 min for all systems, up to 2.5 min or less for one, which then counts only that system's sheets) |
| `line_check.py` | every pipe, duct and cable: room for its real elbows and bends, tees on their ports, one-way valves in a straight, clips on a pipe, no more than 500mm between supports (about 20 s) |
| `contact_rules.py`, `swing_rules.py` | which contacts are meant, and which parts move, stay or come out for the swing; the old checks in `src/models` read them from here |
| `turn.py` | the drum's full turn in its housing: the least distance of every pair over all angles, with no angle step |
| `film_reach.py` | the film plane at each end of its travel and at its tilt and swing limits, against everything around it; passing closer than 1mm is a fault too |
| `image_light.py` | how much of the picture the pinhole lights at 13 film positions, traced through the real holder, panel and film frame; fails if any lights less than recorded; `--keep` stores the maps `generate_image_coverage.py` draws (decision 108) |
| `plate_bending.py` | the walkway's exterior plates in bending between two folds of the wall; `--between 246` for a wall that measures differently |
| `same_model.py` | compares such a model with the old one, part by part, scene by scene and label by label; every accepted difference is listed with its reason |
| `old/` | the old SketchUp scripts run in plain Ruby, for `same_model.py` and `clash.py --both` only; goes when those scripts do. `TBS_SWAPS=` (empty) leaves their parts as they draw them |

Run with the project `.venv` activated:

    python src/cad/sheets.py disc --out DIR --compare        # all sheets, faults, missing text, DIR/disc.html
    python src/cad/sheets.py disc --out DIR --only 3         # one sheet
    python src/cad/sheets.py disc drum --out DIR --jobs 0    # several systems in one queue, as many sheets at once as the machine takes
    python src/cad/same_model.py walkway                     # a model from definitions alone against the old one
    python src/cad/clash.py --only walkway shelf --both       # clashes of these systems, beside the same test on the old parts
    python src/cad/sweep.py --out DIR                         # the leaf's swing, about 3 minutes
    python src/cad/turn.py --out DIR                          # the drum's full turn, half a minute
    python src/cad/fit_check.py                              # gaps of every round fit and the flat slides, about a minute
    python src/cad/film_reach.py                             # the film plane's limits, about 3 minutes; --way adds every step on the way to them
    python src/cad/image_light.py                            # the light on the picture, about 4 minutes; `--csk 100` tries another countersink
    python src/cad/viewer.py lighttrap --out DIR --bundle three-bundle.js [--site]   # one 3D model; --site also refreshes docs/models3d

Systems: container disc drum electrical film ibc mini panel shelf spray vent walkway waterpanel.

## Defining a system

- Container coordinates in mm (X along the container, Yd from the pinhole wall, Z up from the floor), unless the system is an assembly of its own.
  Every size comes from `tbs_constants`; a size that exists only as a literal in today's generator is copied as a named constant at the top of the
  definition and reported.
- `Part(key, name, solid, mat, reg, color, make=…)`: `reg` is the `parts.py` key. `make` is `made`, `bought` (datasheet outer shape), `weld` or
  `context` (a neighbor). Everything cut, drilled or welded is in the solid; fillet welds are parts of their own.
- `Joint(name, spec, reg, at, d, through, grip, into=, under=, back=, hole=)`: `at` is where the head bears on the first part, `d` points from head to
  tip, `grip` runs to the far face of the last part in `through`. `under` and `back` list washers and the nut by catalog number. The holes in the
  parts are cut from the joint; never cut them by hand.
- `SWAP` says which parts of today's 3D models the definition replaces (see `disc_def.py`). `only` limits it to one model; `in` changes it for one.

## Drawing the sheets

- The new sheet must say everything today's sheet says: every view, dimension, callout, table and note. `--compare` lists words that went missing;
  explain any that stay missing. Notes go in `s.notes()`, which puts them across the bottom of the page.
- Views are cut or projected from the solids: `view(…, look=…)` then `see()` for an elevation, `cut(at)` for a section, `cut(at, beyond=True)` for a
  section with what stands behind it. Do not redraw a part's outline by hand. Hand-drawn additions are for what has no solid: threads end-on,
  arrows, break lines, zones, light paths.
- `look`: `top` from above (Yd up the page), `plan` with Yd down the page as today's plans draw it, `near` at the pinhole wall from inside (X runs right to
  left), `far` at the far wall, `left` toward the cargo doors, `right` toward the IBC end, `bottom`.
- Paper is ANSI C, 558.8 × 431.8mm; views have a stated true scale. Use a detail view instead of exaggerating thickness.
- `lead(x, z, px, py, text)`, `dh(x0, x1, py, text, ref=z)`, `dv(px, z0, z1, text, ref=x)`: the feature is in part mm, the label in paper mm.
- Leaders are as short as they can be while the label stays clear of the drawing. `sheets.py` checks it: over 40mm of paper, a leader is a label fault
  when a clear spot stands at half its length or nearer, and over 80mm, when one saves 20mm. A clear spot is off the drawing and off every other label,
  its line crosses no more than the present one does (each drawn line it crosses counts as 6mm), and labels side by side keep 6mm between them. A leader with no such spot is long because the drawing round its feature is full, and passes.
  Drawing a sheet moves the flagged labels to their clear spots and leaves all others where the sheet's code puts them; the check then runs on the result.
  `--as-placed` moves nothing, to show what the check finds. An exception goes in the Sheet class's `LEAD_KEEP`, as (sheet, start of the label): reason.
- A leader's tip touches what it names. A tip with nothing drawn within 1.2mm of paper (`TIP_REACH`), or off the sheet, is a label fault. An exception goes in `TIP_KEEP`: a label that names a gap, a bore or a hollow.
- No white box behind a label on a part: it reads as a slot cut in it. Drawing a sheet takes such boxes off; the part keeps its color under the label, and
  only its lines and hatching stop there. The label turns white on a dark part and black on a light one where its own color would be faint. `sheets.py` counts
  a white box on a part, a label on a part's lines and a faint label as faults. Labels on the page, a page tint or in an opening keep their boxes, and so do numbered balloons and outlined tags.
  Text never matches what is right behind it: a tag or balloon is measured against its own fill, any other label against the part or the page.
- A label stands wholly on a part or wholly off it. One that runs across a part's edge, or that something drawn later partly covers, is a label fault. In a narrow dimension,
  `shift=` on `dh`/`dv` moves the text along its line, in mm of paper.
- Wood, sheet-metal and self-drilling screws carry their real point (`POINT` in `part.py`, lengths read off the data sheets' drawings), inside the nominal length, in 3D and in section. Machine screws end flat.
- Threads follow the usual conventions: [ISO 6410-1](https://www.iso.org/standard/12750.html) ([preview with clauses 3.1 to 3.3](https://cdn.standards.iteh.ai/samples/12750/07f99becf07a454ab9fece84a0dce861/ISO-6410-1-1993.pdf))
  and the simplified and schematic forms of ASME Y14.6 as shown in the US Navy's [Blueprint Reading and Sketching](https://archive.org/download/MManuals/UsNavyBlueprintReadingSketching1994.pdf), page 4-3
  ([Y14.6](https://webstore.ansi.org/standards/asme/asmey142001r2025) itself is only sold, and was not read). `symbol()` in `sheet.py` draws them:
  - 5mm or wider on paper (`SCHEMATIC`): long thin lines at the crests, shorter thick ones at the roots, at the real pitch but 1.6mm apart at least (`THREAD_GAP`); where that leaves turns out, the notes say the threads are
    symbolic. Narrower: the outline and thin root lines, 0.7mm in on paper at least as ISO 6410-1 asks (`ROOT_GAP`); under 2.5mm, the outline alone. The size in each view decides, so two scales on a sheet can show two forms. Both limits are ours, not a standard's.
  - Only the threaded length, a full line where it ends (`THREAD` in `part.py`, `thread_min` in the catalog). Rivets have none; hex nuts are drawn whole.
  - The screw covers the hole's thread. Past its tip the hole shows its own: right through a tapped plate, bar, tube wall or flange; to its depth in a blind hole. A section without fasteners shows the tapped holes' threads.
  - A bought part with a thread has a row in `threads.py`. One whose name sounds threaded and has none is a fault on every sheet that cuts it.
  - A tapped plate is tapped through (`tap=0`). Blind on purpose, as a part or a bearing face stands behind: the film plane's J1 spacers, rack-back stops and X carriages. Blind in solid parts: shaft and axle ends, the stile plugs.
- Every section shows its fasteners; face views of single parts show bare holes. Every length carries `mm`. American spelling.
- Dimensions nest: on each side of a view the shortest stands inside and the longest outside. `sheets.py` checks it line by line; an exception goes in `NEST_KEEP` with its reason.
- Fabrication sheets are black and white (`MONO` on the sheet): white parts, black lines, blue only for center lines and titles. Parts that touch in a section get different hatching, plastics are cross-hatched, and welds have close strokes.
- Finish at 0 label faults, then look at every sheet: views that collide, labels far from their part, empty areas, unreadable text.
