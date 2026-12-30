<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal tracker for the `research` branch — NOT published (not registered in publish.sh). -->
# Research — TBS-001

The tracker for work on the `research` branch (folder `tbs-research`). It holds that branch's open
questions, findings and follow-ups; `docs/TODO.md` stays the `tidy-up` branch's tracker. When a research
thread merges to `main`, move any follow-up actions into `docs/TODO.md` and delete them here.

---

## Open

- [x] **build123d in place of SketchUp: go past the PoC.** Decided 2026-12-24:
  - A part's Python definition is the source of truth; the 3D model and the 2D sheets are both generated from it.
  - The definition holds everything that is cut, drilled or welded. Bought parts keep their datasheet outer shape.
  - SketchUp is retired at the end. It stays in use until each model has been converted.
  - The self-hosted viewer replaces the Sketchfab embeds, starting with the hinged-panel report.
  - Nothing merges to `main` until the proof of concept works end to end.
  - One file imports build123d (`kernel.py`); `kernel_tri.py` reads its triangles for the sheets. The version is pinned in `cad/requirements.txt` and joined the
    project environment on 2026-12-29. No `bd_warehouse`, and no STEP exports for now.
- [x] **First conversion: the drum and its housing.** Built end to end (see *The drum trial*).
- [x] **Convert every system** (done 2026-12-24). All made parts are defined in `src/cad/`; 165 sheets and the made parts of all 11 models come
  from the definitions. The owner reviewed and approved all 11 web models on 2026-12-28 (`docs/build123d-decisions.md`, *3D models*). Today's sheets in `docs/assets/`, the other reports, SketchUp and Sketchfab are untouched; nothing is merged or published.
- [x] **Designs from the first answers built** (decisions 49 to 52): pivot corner, walkway brackets on the wall's flats with closer bolts, cooler turned.
- [x] **SketchUp re-send for them:** done 2026-12-25, eight models, no new interferences. The Sketchfab push runs from `tidy-up` after the merge.
- [x] **What to measure, and when:** `docs/build-checkpoints.md` holds every measuring task, from before the purchase to the first exposure.
- [ ] **Pinhole shutter** and the electrical box moved out of its light (decisions 157 to 159): designed and built into the drawings, 3D models, parts list, reports and manual on 2026-12-29 and 30. The owner approved
  every changed sheet and 3D model on 2026-12-30; it waits only for the merge. Still open: a full-sun test of the felt; a felt that is black, synthetic, adhesive-backed and rated for outdoors (no single listing found); quotes for the pipe offcut and
  the sheets; who makes the holes in the 0.05mm aluminum foil. When it merges, `tidy-up` can tick the shutter item in `docs/TODO.md` and correct the brochure's "still to be designed".
- [ ] **Make the drawings and checks fast again: write an improvement plan.** Requested 2026-12-30. The build123d drawings are clearer and more consistent,
  but making them is slow enough to hold up design changes. The goal is to change a part and see it in seconds, not minutes. To come back to; no plan or work yet.
  - **Measured 2026-12-30** (10-core Mac, 32GB, several jobs at once, so one sheet alone will be quicker): all 14 drawing sets took about 15 minutes, which is 2.2 hours of drawing time
    over 167 sheets. The slowest are electrical Sheet 2 (349s), the pinhole wall elevation (325s), and electrical Sheets 5 (312s) and 3 (253s).
    The fit, weld, hole and light checks took about 12 minutes, the 11 web models 2.5 minutes, and the commit checks take 1 to 4 minutes.
  - **After `main`'s one-queue redraw was merged in (2026-12-30):** all 167 sheets took 12 minutes 15 seconds, with nothing else running, and came out identical. The redraw before it took 15 minutes 10 seconds.
  - **Known cause:** the assembled container is stored under a hash of every source file, so any `.py` edit rebuilds it (about a minute) before a sheet can draw.
  - **Scope (2026-12-30):** the 2D side, meaning the sheet redraw and the checks that go with it, is what has to get faster. The web models' 2.5 minutes is acceptable.
  - **Too much is redrawn:** nothing works out which sheets a change affects. A 7mm move of one cable redrew every sheet, and only 8 of the first 165 came out different.
    `lint.py --cascade` can't narrow it: it lists every script that could read a changed constant, 151 of them for the main disconnect's position (`EP_MAIN_DX`).
  - **Work like `make`, on finer grain than files:** redraw a sheet only when something it shows has changed. Imports alone are too coarse. A change to the electrical cable routes
    reaches 11 of the 14 drawing sets by import, the hinged panel's among them (`panel_sheets_a` → `vent_def` → `shelf_def` → `electrical_def` → `electrical_at` → `electrical_routes`), and
    `tbs_constants.py` reaches all 14. **Test of success:** an electrical panel change redraws none of the hinged panel's fabrication sheets.
  - **First step:** time one sheet alone, stage by stage, before choosing what to change.
- [ ] **What the solar panels stand on** (decision 104): left open to revisit, nothing built. The drawn frame runs into the panels and nothing holds them
  down in wind. The choices, wind loads and parts are in `docs/build123d-decisions.md`, section 104; error E85 stays open with it.
- [ ] **At the merge:** point the container, tote and receipt measuring lists in `docs/TODO.md` at `docs/build-checkpoints.md`, which replaces them.
- [ ] **Answer the rest of the decisions** in `docs/build123d-decisions.md`, then fix its list of errors in today's drawings and models on `tidy-up`.
- [x] **Fan holes at the merge** (decision 32): `src/cad/vent_def.py` reads the shared `FAN_HOLES` (`4da61e7f4`).
- [x] **Copyright year** (owner, 2026-12-29): every visible credit reads "© 2026-2027": the 3D viewer, the site footer, the licensing page, the README, the title block of every sheet and the brochure.
  File headers stay as they are.
- [x] **Own viewer** (decision 46), 2026-12-29: all 11 models are packed in `docs/models3d/`, and the 11 pages that held a Sketchfab embed open them, checked in a local
  build. After the merge run `lint.py --verify-web`; rebuild any model it names with `viewer.py <model> --site`.
- [ ] **`bd_warehouse` behind our fastener layer** (decision 1): starts when a release accepts build123d 0.15. The layer stays the interface; its
  parts are replaced one by one.
- [ ] **After the merge:** move the bought parts and pipes from the 3D scripts to definitions, and the `src/cad` fastener catalog into the constants.
- [ ] **Drum questions the trial raised**, for `tidy-up` once decided (each is in today's 3D or parts list, not only in the trial):
  - The two brush holders at the opening edges sit on top of the opening-edge channels: same angle, 40° each side of the opening.
  - The opening-edge channels run the full drum height, so their inner legs cut into both caps and the rim-angle ends.
  - The shell → rim rivets (97525A425, grip 4.78–6.35mm) have 7.7mm to hold: the parts list counts the two ⅛in layers but not the
    1.3mm glue gap between cap and shell.
    97525A430 (grip 6.38–7.92mm, $15.64 per 100) covers it; the trial uses it.
  - The housing panels and bands are cut to meet at the H-mullion centerline, 1.5mm into the 3mm web at each edge.
  - The stile's outer corners stand 0.5mm into the curved shell.
  - Sheet 10 draws a corner post in a plane that has none, giving 81mm from housing to cage where the 3D has 30.2mm; draws the ring
    screw heads 5.5mm inside the ring; and runs the M8 × 20 cap screws 2.9mm longer than they are.
  - No sheet gives the M8 tap depth in the lower stub (the trial assumes 16mm).
  - The channel-support strips pass through the cage rails, H-mullions, panels and bands. Their rivets, the L-clips and the M8 end bolts
    have no drawn position, so the trial leaves those fasteners out.
  - H-mullion size, answered by the maker's drawing (`eng-specs/SGN-113_Eagle H-Divider Dimensions.jpg`): 34.9mm wide, 7.6mm deep, slot 4.8mm,
    web 5.1mm, flanges 1.4mm. The constants (slot 6mm, web and flange 3mm) are wrong; `tidy-up` owns the change. The panel → flange rivets
    then hold 7.6mm (0.300in), which 97525A430 covers, and 3/16in HDPE has 0.07mm of clearance in the slot.
  - Sheet 6 has the shaft circlip standing about 1.8mm past the shaft. The 90154A895 datasheet gives no outside diameter; its outline is
    wider than that all round. The trial draws 4.5mm and prints no figure.
    The DIN 471 table for a 75mm shaft gives a 7.0mm wide ring in the Ø72 groove, so about 5.5mm stands past Ø75 at its widest.
  - Light gets round the drum housing in every drum position by four gaps (decision 82, since built): a 48 × 87mm hole under each
    center-zone jamb (Z130–217); 30 × 13mm under each of the drum's side seals; 5mm at both ends of the four drum brushes; and up inside the
    two back cage posts, which are open at both ends. The drawings are corrected; the SketchUp files on this branch still have all four until they are rebuilt.
  - The light-trap model's steel scene means to hide the corner skins, but its name test looks for "corner" and the parts are "Corner skin".
    The web model hides them; the SketchUp generator still shows them.
- [ ] **Web models need a build environment.** `docs/models3d/*.bin` is built with build123d, which is not in the shared `.venv`.
  `lint.py` warns when one falls behind the definitions or the constants it is built from, so whoever changes a part has to rebuild its models with `viewer.py <model> --site`. `lint.py --verify-web` runs the same check alone, and a deploy stops on it.
- [x] Light-trap Sheet 1 drew three walls that are not on its section plane: redrawn on `tidy-up` in `dba27b29a` as a true section. The same
  commit cuts a 48mm gap in each rolled rim angle at the pull-handle stile. When `main` is next merged in, rebuild
  `docs/models3d/lighttrap.bin` and compare the drum trial's derived section with the new sheet.
- [x] `check_swing_sweep.py` skipped pipes, wires and elbows without saying so: fixed on `tidy-up` in `689350773`. It now reads them and
  fails on any in-scope part it cannot read. It reaches this branch when `main` is next merged in.
- [x] Wall-hanger Detail A (IBC frame Sheet 4): fixed on `tidy-up` in `defab2a3e`, now the true bolt-line section. It reaches this
  branch when `main` is next merged in.

## Retiring SketchUp and Sketchfab

**Goal:** archive SketchUp and Sketchfab and take them out of the project, with open-source parts in their place that a script can run from end to end.
The list comes from a search of the repo on 2026-12-25. Nothing here is removed yet.

### Before the merge

| Today | What it does | Replaced by | Left to do |
|---|---|---|---|
| 11 `models/*.skp` (80 MB) | The 3D models | `src/cad/*_def.py`, drawn by `viewer.py` | Done: all 11 build from definitions alone, with their scenes, labels and motions (`<name>_web.py`). `same_model.py` compares each with the old one and finds no difference without a recorded reason |
| Ruby scripts: 12 `generate_*_model.py` / `*_water_panel.py`, `tbs_draw.py`, `water_3d.py` | Draw every part as SketchUp Ruby | Definitions | Every part, neighbor and coordinate the definitions and sheets use now comes from `src/cad` or `tbs_constants.py`. Only the comparisons still read the scripts (`same_model.py`, `clash.py --both`). The lists of intended contacts and the pump panel's weight, which the tote frame's load check uses, now come from `src/cad` too, and the old checks read them from there |
| `src/cad/old/`: `backend.py`, `models.py`, `sketchup_standin.rb`, `old_model.py` and three more | Run those scripts in plain Ruby for their parts, tree, scenes and labels | Scenes, labels and motions kept with each model in `src/cad` | Done. The folder is there only for the comparisons and goes with the old scripts, and Ruby with it |
| `check_interference.py`, `check_pipe_supports.py`, `check_swing_sweep.py`, `check_film_plane_motion.py`, `check_spray_sweep.py`, `check_shirt_slots.py`, `rb_geometry.py` | Clash, support and motion checks, read from the `.rb` files or from the live model | `clash.py`, `joint_check.py` (bolts), `line_check.py` (bends, elbows, tees, one-way valves, clips, spans), `sweep.py`, `turn.py`, `film_reach.py`, `light_check.py`, on the true solids | Done: every rule of the old checks is in one of the new ones. See *The bolt and pipe rules, old and new* below |

### The bolt and pipe rules, old and new

The old bolt check tested boxes, and only against the steel it knew. It gave 90 flags, each with a written reason and none a real fault: most came from
plywood, tube and wall it did not count as something to bolt to. The new one follows each of 2,037 fasteners through the real parts. A line below can
stand for several of the same fastener.

| Rule | Old check | New check |
|---|---|---|
| Bolt holds nothing | 58 flags, none a fault | **1 line, a fault: six rivets over open tube ends (decision 110).** A second, a cover screw listed through the wrong grating piece, is fixed |
| Hole nearer than 1.5 diameters to an edge | 23 flags, none a fault | 39 lines, each explained in `joint_check.py`; none a fault |
| Bolt standing more than 25mm out | 9 flags, none a fault | 5 lines, all ending in a hollow rail, the door sill or a clip's block |
| Bolt too short for its nut | not tested | **4 lines, the 8 clevis screws (decision 111)** |
| Elbow without room | tested by the pipe's diameter; one known | **29 straights and a tee, by the elbow's real hub (decision 109)** |
| Pipe off an axis or 45°, tee off its ports, one-way valve in a bend, empty clip | 0 | 0 |
| Straight without support for 500mm | 4 tote-top pipes known | The same, 4 more tote-top pipes (503 to 585mm; the old check took the tote's box for its tank), and the loose solar cables and cooler duct outside |
| Pipe through a board without a hole | 0 | `clash.py` tests it on the same solids |

Each rule was also given a part made wrong on purpose, and reported it.

### At the merge

| Today | What it does | Replaced by |
|---|---|---|
| 11 Sketchfab embeds, one in each of 11 pages (`project-summary`, `engineering-diagrams` and nine reports) | 3D on the site | Done 2026-12-29: `docs/models3d/`, with `viewer.html`, `viewer.js` and one `.bin` a model |
| `strip_embeds()` in `generate_brochure.py`; the two publish gates in `publish.sh` | Drop embeds from the PDF; check the models before a deploy | Done for the viewer's embed and the `.bin` files (`lint.py --verify-web`). The older gate, `lint.py --verify-all`, still compares the SketchUp models and stops a deploy while any `.skp` is out of date |
| `dependencies.yml` `models:` (`uid`, `embed_files`, `source_hash`), `manifest.py`, `deps.py` | Sketchfab address, pages and a hash that shows a `.skp` is out of date | The same list with the `.bin` as the output and the hash taken from the definition; no `uid` |
| `lint.py`: send guard, interference-report gate, aggregate and one-owner checks, `part_views:` | Stop drift between Ruby, `.skp` and sheets | Most go: one definition feeds both. Keep the clash report, now from the solids |
| `src/requirements.txt` | Shared environment | Done 2026-12-29: reads in `src/cad/requirements.txt` |
| `docs/assets/`: the drawings | Every sheet on the site and in the brochure | Done 2026-12-29: the 165 sheets drawn by `sheets.py`. See the steps below |

**Putting the new sheets in place:**

1. **Done 2026-12-29: all 14 systems drawn into `docs/assets`,** and the 24 pictures an old script still makes redrawn with the new copyright year. To draw them again: `python src/cad/sheets.py <system> --out docs/assets` for `container disc drum electrical film ibc mini panel shelf spray vent walkway water
   waterpanel`. Every sheet must report 0 label faults. 148 files replace the old ones under the same names, so pages and links stay as they are.
2. **Done 2026-12-29: 17 sheets have no old version.** Each is in its set's report, after the set's last sheet there:
   - Electrical 10 to 14: the main panel's boards and fuse box, its fan converters and switches, the hoods over its lights, then two shop sheets of its holes.
   - Hinged panel 21 to 23: pivot post and hub, frame fittings and fixed boxes, apron.
   - Light trap 14: drum fittings. IBC stacking 6 and 7: the second is the X-port recess box. Ventilation 6 and 7: adapter plates, fan ducts.
   - Walkway 11 and 12: floor plates; arms, beams and posts. Support detail 4 and 5: pinhole backings; corridor boards.
     Walkway 11 and 12, Support detail 3 to 5 and Plywood 2 were signed off on 2026-12-28.
   All 17 are in `scripts/publish.sh`, `setup_docs.py`, `docs/all-diagrams.md` and `dependencies.yml`.
3. **Done 2026-12-29: `src/generators/dependencies.yml`** names `src/cad/<system>_sheets.py` as the script of each sheet it draws, and `lint.py --cascade` and the missing-cascade
   check follow imports into `src/cad`. A check that has to redraw such a sheet runs `src/cad/sheets.py` with the interpreter named in `TBS_CAD_PYTHON`, as it needs
   build123d; without one it reports the sheet instead of passing it. `scripts/regenerate_diagrams.sh`, which a release runs, does the same and skips the replaced scripts.
4. **Cut 2026-12-29.** Seven sheets keep an old script, as they hold no part geometry or show a rejected idea: Electrical Sheets 1 and 7, film plane E4 and F1, IBC frame Sheet 7,
   Plywood Cut Sheets 1 and Water System Sheet 1. The other sheets are out of `generate_electrical_diagram.py`, `generate_film_plane_mechanism.py`, `generate_ibc_frame_drawing.py`,
   `generate_plywood_cutsheets.py` and `generate_water_system.py`. Still to archive, as every sheet they draw is replaced (running one writes the old drawing over the new):
   `generate_assembly_overview.py`, `generate_assembly_fabrication.py`, `generate_floorplan_diagram.py`, `generate_floor_anchor_map.py`, `generate_line_of_sight.py`,
   `generate_pinhole_disc_holder.py`, `generate_lighttrap_diagram.py`, `generate_pinhole_wall_elevation.py`, `generate_ibc_plate_schedule.py`, `generate_ibc_stacking_diagram.py`,
   `generate_mini_tbs_diagram.py`, `generate_hingepanel_diagram.py`, `generate_shelf_diagram.py`, `generate_spray_bar_diagram.py`, `generate_tray_slope_diagram.py`,
   `generate_ventilation_diagram.py`, `generate_walkway_diagram.py`, `generate_walkway_sections.py`, `generate_grp_cutplan.py`, `generate_panel_layout.py` and `generate_support_detail.py`.
   `lint.py`'s support-board gate still reads that last one.
5. **Done 2026-12-29: second rivet row on the drum's two end brush holders** (decision 116, option A): 15 each through the inner flange, 97525A425 with a washer inside, midway between the
   channel's 16. In the definition, Light Trap Sheets 3, 4 and 7, `parts.py` and the hinged panel report. `light_check.py --region door` is dark at all 8 drum positions.
6. **Captions done 2026-12-29:** each follows the sheet it stands under. Then check the whole site with a local build.
7. **Done 2026-12-29: "louver" everywhere** (it stood the British way in 162 places), with the 14 `LOUVER_*` constants, and `editorial_lint.py`'s spelling gate holds it.
   The part names inside the old SketchUp scripts keep the old spelling, as a change there would alter the generated Ruby; they go with the scripts. `docs/TODO.md` has two lines left.

### After the merge

- Archive `sketchup_client.py`, `send_model.py`, `resend_models.py` and `push_sketchfab.py`, then the Ruby scripts, in `src/models/archive/`.
- Move the `.skp` files out of the repo. They stay in git's history; keep one copy outside it.
- Take the public Sketchfab models down once no page points at them, and cancel `SKETCHFAB_API_TOKEN`. Both need the owner's account and their go-ahead.
- `CLAUDE.md`, not edited yet: the whole *Generator ↔ 3D Model Sync* section (generated Ruby, `--send`, `resend_models.py`, the registry), the SketchUp column
  and notes under *Parallel branches*, and the `.skp` and `.rb` lines under *Repository Structure* and *License Headers* need rewriting.
- Skills, not edited yet: `skill_model_consistency.md` and `skill_plumbing_drawing.md` name SketchUp; `skill_fastener_convention.md` is written round `ruby_bolt`.
  `skill_label_placement.md`, principle 1, needs this added: "On a sheet drawn from `src/cad`, `sheets.py` enforces this. A leader over 40mm of paper is a
  label fault when a clear spot stands at half its length or nearer, and over 80mm, when one saves 20mm; the label is moved there when the sheet is drawn.
  One that has to stay is listed in the Sheet class's `LEAD_KEEP` with its reason. A tip with nothing drawn within 1.2mm of paper is a fault too;
  a label that names a gap, a bore or a hollow is listed in `TIP_KEEP`."
  Its principle 9 and checklist item 6 ask for an opaque white box on hatching or fill, which now is a fault: "On a part, no white box: it reads as a slot.
  Break the hatching round the label in the part's own color; white text on dark parts, dark text on light ones. `src/cad` sheets do this when drawn. A label stands wholly on a part or wholly off it: one that runs
  across a part's edge, or that something covers, is a fault."
- Also `README.md` (*The 3D SketchUp models*), `.gitignore`, and `component-dependency-map.md`.
- `film-plane-corner-rationale.md` needs rewriting: it argues for a U-joint and against a rod end, and the corner is a rod end (6960T25).

### Licenses of the replacements

Read from each installed package's own license files, 2026-12-25.

| Used for | Package | License |
|---|---|---|
| Solids | build123d 0.15.0 | Apache-2.0 |
| Geometry kernel under it | nanocct 8.0.2.2 | Apache-2.0, holding Open CASCADE under LGPL-2.1 with its exception, plus smaller permissive parts |
| Arrays, light test, sheets | numpy, scipy, matplotlib, PyYAML | BSD, BSD, Matplotlib (PSF style), MIT |
| Viewer on the site | three.js 0.188.0 | MIT; its notice is in the published `viewer.js` |
| Packing the viewer | esbuild 0.28.2 | MIT |

Only the viewer is published. The rest is installed by whoever runs the scripts, so the repo ships none of it.

---

## Findings

### build123d PoC: the water model (2026-12-24)

Code: `src/cad/`. It began as a spike and is now the conversion itself (`src/cad/README.md`). It is not yet registered in
`dependencies.yml` and changes no generator.
[build123d](https://github.com/build123d/build123d) is an Apache-2.0 Python CAD library on the Open Cascade kernel.

**How it works.** Every model generator draws through the primitives in `tbs_draw.py`. `backend.py` wraps those so each call
also records a solid. The water generators run unmodified and still emit a byte-identical `water.rb`.

| Measured on build123d 0.15.0 | Result |
|---|---|
| Parts built | 4,387 of 4,387; all valid, positive-volume solids |
| Position and size against the SketchUp Ruby | 3,772 boxes within 0.01mm; 611 differ for known reasons in the `.rb` reader (hexagons boxed as circles, padded gussets and boots, 16-sided pipes); 4 dome screw heads have no box to compare |
| Build time | about 1 s |
| STEP export | 2 s, 80 MB; names, tree and volume survive a re-import, but 1 solid (`Arm Tube (25 OD Al)`) then fails validation |
| GLB export | 2 s, 35 MB, with names and tree |
| Browser viewer | one 3.8 MB offline HTML file: the 5 scenes, tags, labels, part picking, section cut; 5 s to mesh |
| Exact interference, 6,013 box-overlapping pairs | 5 s; 837 are box-only false alarms |

**What it adds.** `hanger.py` builds one IBC wall hanger natively: hollow bar, drilled plates, the W5 fillet as a solid,
threaded M12 bolts placed by joints. Fit, weights and the 2D section all come off the same solids. The fit check reports
nothing as built and 10 overlaps when one bolt is moved 3mm.

**What counts against it.**

- **Exact interference is not useful on today's geometry.** 5,176 pairs truly overlap because the models draw bolts through
  undrilled plates, pipes as solid rods and contents inside tanks. Each part needs real holes and bores first.
- **`bd_warehouse` 0.4.0 (parametric catalog parts) requires build123d below 0.14** and silently downgrades it to 0.13.0. That
  version got a sphere intersection 8% low (11,960mm³; 0.15.0 gives 13,055, a Monte Carlo check 13,040 ± 98). Its
  [main branch](https://github.com/build123d/bd_warehouse) already allows 0.14 and up, so the next release should fit. For the drum it
  has ISO 10642, 4017 and 4026 screws, circlips and hole sizes, but no blind rivets, rivet nuts, 6215 bearing or McMaster numbers.
- **Not tried:** the construction, film-plane, mini-TBS and pinhole-holder models; in-model editing by hand.
- The kernel deadlocked in forked worker processes; `clash.py` uses spawned ones.
- The install is about 590 MB, so it stays out of the shared `.venv`.

### The light trap: moving parts (2026-12-24)

`lighttrap_b3d.py` builds the unmodified light-trap generator: 1,749 parts in 24 nested components, all valid, byte-identical Ruby,
1 s. `assembly.py` reads the tree and the Dynamic Component formulas out of that Ruby, so the motion (panel swing 0 to 56°, cargo
doors, drum in 90° steps, what is lifted out for transport) is not written down twice.

`sweep.py` checks the motion on exact solids. Each angle step is bounded by the distance just measured, so no angle is skipped.
It uses the defined parts and the defined container, takes about 3 minutes, and reports a post added in the path (11 touches).

| Motion | Pairs in reach | Result |
|---|---|---|
| Leaf swing against the container and what stays in it | 565 | clear of the corner castings since decision 87; closest 8.9mm at 56° (pivot hub to the wall bolts of the BL rail) |
| Leaf swing against the door end's fixed parts | 525 | only the pivot's bearing and two seals touch; closest steel 3.9mm at 0.8° (leaf stile to the fixed left ply) |
| Leaf standing swung, cargo doors shut | 0 | clear, more than 25mm |
| Drum, full turn (`turn.py`) | 148 within 5mm, of 36,115 | only the two bearings' own fits touch: stub shafts, retaining rings and end plate. Closest otherwise 3.0mm (drum-lock plunger to its receiver blocks; upper stub shaft's flange to the bearing ring), then 3.9mm (lower stub shaft to its mount plate). The old script's drum gave the same |

**What the drum's result rests on.** `turn.py` uses no angle step. Over a full turn every point of the drum passes every angle, so the closest two
parts ever come is the distance between their outlines in radius and height alone. The surfaces are cut into triangles that lie within 0.02mm
of the true surface. The range of radius and height each one fills gives a distance the parts can never come under; triangles are halved until that
bound is within 0.25mm of the closest points. Pairs within 5mm are then measured on the solids, with the drum turned to where the two closest points
line up. For every pair listed the bound and the measured distance agree within 0.15mm. The brushes, seals and gaskets are left out, as they are meant to touch. It takes half a
minute on 4 processes. With two blocks added (`--control`), it reports the one set 2mm into the shell and measures the other at 1.00mm.

`film_reach.py` sets the film plane at both ends of its travel, over the corridor pipes and at its tilt and swing limits, 16 poses: decisions 89, 90 and 92.

### Publishing the 3D models on the site (2026-12-24)

`viewer.py` writes a `web/` folder that a report page embeds with an iframe:
`<iframe src="viewer.html?m=lighttrap&scene=Labeled&embed">`. It has scenes, labels, tags, part names on click, a section cut, and a
button and slider for each motion. The files are static, so no server process is
needed beyond the site's own hosting. Tested in a local MkDocs build at desktop and phone width; not on GitHub Pages.
`viewer.py <model> --site` refreshes `docs/models3d/`, which `publish.sh` copies to the site.

| File | Size |
|---|---|
| `viewer.html` + `viewer.js`, shared by every model | 0.8 MB |
| `lighttrap.bin` | 0.45 MB |
| `water.bin` | 2.25 MB |

- The upload step goes away: a model would ship with the site, from the same commit as its report.
- Lost against Sketchfab: its public model pages, its lighting and materials, and VR.
- The SketchUp generator turns the drum only in its "Drum revolve" scene and draws the panel's own drum static. The viewer gives the
  panel's 35 rotor parts the same motion, so the Drum button works in every scene.
- The panel swing plays in the order of the operating manual (§5.5.8 to §5.5.50): drum turned to the walkway and locked, film rails out, walkway out, apron strips off, 56° swing,
  wall stays on, and the reverse for set-up. The SketchUp model switches all of these at half swing. The step list is written by hand
  in `lighttrap_web.py`.
- The cargo doors move only with the panel in transport, and the panel only with the doors open, because the deployed drum stands through
  the doorway. The SketchUp model lets both move freely.

### One source for 3D and 2D (2026-12-24)

`derive_sheet.py` cuts light-trap Sheet 1 (section on the drum axis) from the solids, removes hidden lines, and measures its
dimensions from named parts. The whole run takes a few seconds. Laid over the hand-drawn sheet in the same mm coordinates:

- The caps, shafts, bearings, stile and handle screws match to the drawn line. The four dimensions tried (Ø800, 1,873mm,
  2,117.35mm, 663.6mm) agree.
- The hand-drawn sheet has three walls that are not on that plane (see *Open*), and leaves out the cage rails, rim angles and
  end-retainer plate.

**What can come from the solids:** plans, elevations, sections, cutaways and the numbers on their dimensions.
**What stays authored:** which views to draw, where labels and dimensions go, notes, tolerances and weld callouts, and the P&ID and
wiring schematics.
**What must improve first:** the models draw tubes as solid bars and plates without holes, so a section fills in a hollow tube and a
fabrication sheet would have no holes to dimension. Those parts need real bores before their sheets can be derived.

The size of the problem: 37 generators and 41,903 lines of 2D code, with 1,241 drawing calls fed a literal number. The `part_views`
gate exists only because a part is drawn once in 3D and again on each sheet.

### The drum trial: one definition, everything else generated (2026-12-24)

`drum_def.py` holds 83 parts and 319 fasteners. A part is a finished solid with its material and parts-list key. A fastener is a
catalog number, a position, a direction and what it passes through; the holes are cut from it, so hole and fastener cannot disagree.

| Generated from it | Result |
|---|---|
| `drum_check.py` | All solids valid; fastener counts match the parts list, except the two rivet rows the stile gap changes (60 and 32, as `tidy-up` now has); grip and thread depth measured in the solids; overlaps with the drum at 0° and 180°; weights |
| `drum_sheets.py` | All 13 light-trap sheets, every view cut from the solids at a true scale; the flat patterns and hole positions are read back from the solids |
| `viewer.py lighttrap` | The light-trap web model with its drum, housing and cage taken from the definition (1.71 MB), in the SketchUp model's five scenes with its motions and callouts, plus three drum close-ups |

- **Fastener internals work without 3D threads.** The solids carry the holes. The sheet draws the thread, countersink, socket, tapped-hole
  end, rivet tail or rivet nut at the fastener's own position, from its catalog sizes. A bearing's races, ball and seals work the same way.
- **The kernel is confined.** The definition, checks and sheets call `kernel.py`, and only that file imports build123d. The older converter scripts in
  the folder still import it; they go when the SketchUp generators do, and `hanger.py` goes with them.
- **Three rules sit in the drawing layer, for every sheet.** Notes run across the page bottom, above the title block (a sheet cannot place
  them; one taller than ANSI C is reported). Sections show their fasteners in place and face views show the bare holes. Strip brushes
  are drawn as a solid backing with separate bristles.
- **Still written by hand:** which views to draw, label positions, notes. Rivet tails are schematic, as the datasheets give no set size.
- **Sheet content was compared with today's 13 sheets, text by text.** What differs is the scale (views are now to scale, so "schematic" and
  "exaggerated" are gone), rivet part numbers that were "pending", added units, and the Sheet 10, Sheet 9 and circlip corrections listed under *Open*.
- **`drum_draw.py` checks each sheet as it draws it:** overlapping labels, leaders through labels, labels on the drawing without backing, text off the page.
- **Not covered:** the mullion end clips, the support-strip fasteners, tolerances and surface finish. The overlap check
  tests two drum positions; `turn.py` covers the full turn.
- **Weight:** the drum comes to 44.8kg without its brushes and fasteners; the weight report says 55.0kg for the whole drum. Part of that is its stub shafts,
  taken as two 150mm bars (10.4kg) where the turned parts are 3.4kg.

**Run it** (`$OUT` is any folder outside the repo):

```bash
source .venv/bin/activate      # build123d is in requirements.txt
python3 src/cad/drum_check.py
python3 src/cad/drum_sheets.py --out $OUT
python3 src/cad/old/water_b3d.py --out $OUT --check
python3 src/cad/clash.py
# viewer.py also needs a three.js bundle
(cd $OUT && npm i --ignore-scripts three esbuild && echo 'export * as THREE from "three"; export {OrbitControls} from "three/examples/jsm/controls/OrbitControls.js";' > in.js \
  && node_modules/.bin/esbuild in.js --bundle --minify --format=iife --global-name=T3 --outfile=three-bundle.js)
python3 src/cad/viewer.py water --out $OUT --bundle $OUT/three-bundle.js      # or any other model
python3 src/cad/sweep.py --out $OUT          # about 3 minutes; --control adds a post it must report
python3 src/cad/film_reach.py                  # about 3 minutes
python3 src/cad/old/derive_sheet.py --out $OUT
python3 src/cad/image_light.py                 # about 4 minutes; after a change to the pinhole holder, wall cut, electrical panel or film frame
python3 src/cad/light_check.py                 # about 2 minutes; run it by hand after a change to the panel, drum, fans or wall openings
```
