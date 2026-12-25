<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal: decisions for the build123d conversion on the `research` branch — NOT published. -->
# build123d conversion — decisions for review

Answer each with **Y** (take the recommendation) or **N** plus a word on what you want instead, on its `Answer:` line.
Nothing here has been applied beyond what its *Now* line says.

**Status:** in progress (started 2026-12-24). The summary of what is done is at the end.

## Decisions

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 1 | Use the `bd_warehouse` parts library? | No. Keep the project's own catalog | |
| 2 | Close the gap between the pinhole adapter and the corrugated wall? | Yes: add a closure to the design (tidy-up) | |
| 3 | What thickness and size is the pinhole shim? | Set it from the shim you buy; drawn Ø20 × 0.1mm until then | |
| 4 | Spray carriage: relieve the wing for the axle head? | Yes: notch the wing's inboard edge | |
| 5 | Tray gutter bolts: shorten them and pocket the shim? | Yes, after a trial stack-up: M6×12 with a pocket in the gutter shim | |
| 6 | Tray end panels: bend the gutter step nearer the rim? | Yes: about 2.5mm nearer on the two end panels | |
| 7 | Spray bar center tee: make room for it? | Measure the real tee first | |
| 8 | Figure-8 end clamp: accept the pipe standing 3mm off the beam there? | Yes, and check it at fit-up | |
| 9 | How does a tray end panel climb onto the lap? | Let the sheet flex over about 60mm | |
| 10 | Where do the five tray slope shims go? | Evenly spaced, 1,074.75mm apart | |
| 11 | IBC frame welds W1, W2, W9: change "fillet all around" where the faces are flush? | Yes: call a flush (flare-groove) weld there | |
| 12 | IBC rear-panel bracket weld (W7): chamfer the plywood? | Yes: a small chamfer | |
| 13 | IBC side-panel tee-nut (SP1): move the hole in? | Yes: at least 10mm from the board end | |
| 14 | Walkway arm's rear backing plate: chamfer it over the weld? | Yes: chamfer its lower edge | |
| 15 | Close the light gap at the hinged panel's pivot corner? | Yes: a small plate with a seal on the leaf, after a swing check | |
| 16 | Hinged panel center-zone face skins: trim the outside one and add both to 3D? | Yes | |
| 17 | Pivot post: move the thrust collar up 3mm to Z133? | Yes | |
| 18 | Drum bay floor and roof caps: cut 968.4mm wide, not 1056mm? | Yes | |
| 19 | Transport-stay anchor plates: open the M16 holes from Ø16 to Ø17.5? | Yes | |
| 20 | Film plane BR rail seat: move it under the rail? | Yes: center it at X4624 | |
| 21 | Film plane slide levers: give the stud a hole in its pad? | Yes, with the stud cut to just touch the bar | |
| 22 | Film plane corner bracket screws (J5): M6×8 instead of M6×10? | Yes, after checking the thread left in the press nut | |
| 23 | Light-trap model: leave the far-left rail bracket in place when the rail lifts out? | Yes | |
| 24 | Show the muslin magnets, knobs and strips in 3D? | Yes | |
| 25 | Walkway deck ends: add wall brackets where the grating overhangs? | Yes: brackets near both ends and at about X950 | |
| 26 | Transition brackets: follow Sheet 8's clip positions and widen the plate? | Yes | |
| 27 | Near-upper support board: move three pipe clips onto their pipes? | Yes | |
| 28 | Support boards: move the back-post bracket holes in from the edge? | Yes: move the holes in, using a longer landing leg | |
| 29 | Apron pull-out strips: cut the blanks 170mm high, not 155mm? | Yes | |
| 30 | Left walkway floor posts: smaller weld or wider foot? | Yes: widen the foot | |

## Details

### 1. `bd_warehouse` parts library

- **Problem:** the released package (0.4.0, on PyPI) accepts build123d 0.12 up to but not including 0.14; this project is pinned to 0.15.0.
  Its main branch on GitHub already accepts 0.14 up to 1.0, so it should work with 0.15.0, but that code is unreleased and has not been run here.
- **Choices:** (a) wait for its next release; (b) pin to one commit of its main branch now; (c) move build123d back below 0.14.
- **What it holds:** 31 of the 42 fasteners in `tbs_constants.FASTENERS` (metric hex, flat-head and pan-head screws, plain nuts, flat washers) and 4 of
  the 9 the drum added. Missing, on its main branch too: nylon-insert locknuts, split washers, weld nuts, self-drilling, wood and sheet-metal
  screws, blind rivets, rivet nuts, and any ball bearing over a 10mm bore. Nothing found says they are planned.
- **Recommendation:** none of these. It covers only the parts the project's catalog already describes in one line each, so waiting does not close the gap.
  Its size tables are still worth reading when a standard part needs checking.
- **Now:** not used. Fastener sizes come from the project's own catalog.

### 2. The pinhole adapter does not close against the wall

- **Problem:** drawn at true size, the Ø240 adapter touches the wall only on the inner flat, which is 72mm wide. The Ø150 cut removes that flat at pinhole height,
  so the two sides of the adapter stand up to 30mm off the wall, and daylight and rain can come in around it. Today's Sheet 3 draws the wall with its axial scale stretched and
  its folds shrunk, which hides this. No report describes a seal there.
- **Choices:** (a) weld two formed closure strips from the adapter's rim to the corrugation; (b) use a square adapter wide enough to reach the next inner flats
  (about 350mm) with foam or sealant in the folds; (c) measure the real container first, then choose.
- **Recommendation:** (a), after measuring where the folds fall at the pinhole. It keeps the adapter and everything bolted to it unchanged.
- **Now:** drawn as designed, with the gap showing in the plan view on the new Sheet 3.

### 3. Pinhole shim size

- **Problem:** the parts registry and report call for an SS-302 shim bonded to the carrier but give neither its thickness nor its outside size.
- **Choices:** (a) take both from the supplier's part; (b) set them now.
- **Recommendation:** (a), and add them to `tbs_constants.py`.
- **Now:** drawn Ø20 × 0.1mm. Nothing else depends on it.

### 4. Spray carriage: relieve the wing for the axle head

- **Problem:** At all four wheels the axle pin's Ø14 head sits partly under the wing edge that rests on the axle, so the two overlap (23.6mm³ each).
- **Choices:** (a) notch the wing edge; (b) shorten the wing about 2mm; (c) a longer pin, so the head clears.
- **Recommendation:** (a): one small cut, and no other part changes.
- **Now:** drawn as designed, overlap included.

### 5. Tray gutter bolts: shorten them and pocket the shim

- **Problem:** In the gutter the M6×16 seam bolts end about 4mm below the container floor, and their nut and washer sit inside the shim, which has no pocket.
- **Choices:** (a) M6×12 plus a pocket in the shim; (b) a low-profile fastener or rivet at those two bolts.
- **Recommendation:** (a) if the washer and nut fit the height there: it is tight, so check it with real parts first. Otherwise (b).
- **Now:** drawn as designed on Spray Bar Sheet 8, where it shows.

### 6. Tray end panels: bend the gutter step nearer the rim

- **Problem:** All three panels are bent at 100mm, but the end panels lie on top of the middle one, so the steps collide at each seam.
- **Choices:** (a) bend the end panels' step about 2.5mm nearer the rim; (b) leave it and let the sheet be forced.
- **Recommendation:** (a): it costs nothing when the panels are folded.
- **Now:** drawn as designed.

### 7. Spray bar center tee: make room for it

- **Problem:** The center feed tee, at an estimated Ø30 body, runs 3mm into the beam.
- **Choices:** (a) bow the pipe out around the tee; (b) a spacer between beam and pipe; (c) measure the tee, then choose.
- **Recommendation:** (c): the 3mm comes from an estimated size.
- **Now:** drawn with the estimated tee.

### 8. Figure-8 end clamp: accept the pipe standing 3mm off the beam there

- **Problem:** The clamp's wall holds the pipe about 3mm off the beam at each end. The clamp size is an estimate.
- **Choices:** (a) accept a gentle bow over the last 80mm; (b) thin or notch the clamp.
- **Recommendation:** (a): the pipe is flexible.
- **Now:** drawn with the bow.

### 9. How does a tray end panel climb onto the lap

- **Problem:** No drawing says how the end panel rises onto the middle one at the seam.
- **Choices:** (a) let the 1.5mm sheet flex; (b) fold a small joggle.
- **Recommendation:** (a): the rise is one sheet thickness plus the silicone.
- **Now:** drawn as (a).

### 10. Where do the five tray slope shims go

- **Problem:** Nothing gives their positions along the tray.
- **Choices:** (a) evenly spaced; (b) placed under the seams and wheel tracks.
- **Recommendation:** (a), unless you want support right under the wheel tracks.
- **Now:** drawn as (a).

### 11. IBC frame welds W1, W2, W9: change "fillet all around" where the faces are flush

- **Problem:** Where a rail and an upright share the same face there is no corner for a fillet to sit in.
- **Choices:** (a) keep the wording; (b) call a fillet where there is a corner and a flush weld where there is none.
- **Recommendation:** (b): the welder will ask otherwise.
- **Now:** drawn as (b); the notes keep today's words.

### 12. IBC rear-panel bracket weld (W7): chamfer the plywood

- **Problem:** The 4mm fillet on the bracket's upstand side runs into the corner of the plywood.
- **Choices:** (a) chamfer the ply; (b) weld only the other edge.
- **Recommendation:** (a): it keeps the weld as calculated.
- **Now:** drawn as designed.

### 13. IBC side-panel tee-nut (SP1): move the hole in

- **Problem:** The hole is 7.9mm from the end of the board, so the tee-nut's Ø19 flange hangs over the edge by about 1.6mm and meets the bracket.
- **Choices:** (a) move the hole in; (b) notch the board and bracket.
- **Recommendation:** (a).
- **Now:** drawn as designed on IBC Frame Sheet 8.

### 14. Walkway arm's rear backing plate: chamfer it over the weld

- **Problem:** The plate rests on the bottom rail where the 3mm W1 fillet is, so it cannot sit down flat.
- **Choices:** (a) chamfer the plate; (b) shorten it; (c) leave that weld edge off.
- **Recommendation:** (a).
- **Now:** drawn as designed.

### 15. Close the light gap at the hinged panel's pivot corner

- **Problem:** About 125 × 152mm is open at the pivot corner: the far pull-out strip stops at Yd 2162, the fixed base stops at Z130 and the leaf starts at Z282. Sheet 16 shows a "pivot-corner leaf Z0–282" there, but no such part exists.
- **Choices:** (a) a small plate with a seal on the leaf or the fixed frame; (b) a longer strip notched round the post; (c) a brush.
- **Recommendation:** (a) on the leaf, once its swing past the post is checked. **This one lets light into the camera, so it comes first.**
- **Now:** the new Sheet 16 says no part is drawn there.

### 16. Hinged panel center-zone face skins: trim the outside one and add both to 3D

- **Problem:** Sheet 6 and the report have two 1056 × 2083mm skins that no 3D model shows. In place, the outside one runs into the bay walls, roof cap, corner channels, cage posts and top seal.
- **Choices:** (a) trim and notch it between the bay walls; (b) stand it off; (c) leave it out.
- **Recommendation:** (a), then show both in 3D.
- **Now:** on the sheets only.

### 17. Pivot post: move the thrust collar up 3mm to Z133

- **Problem:** The collar's top is at Z155 but the thrust bearing's underside is at Z158, so the panel's weight has 3mm of air under it.
- **Choices:** (a) collar at Z133; (b) a 3mm shim ring.
- **Recommendation:** (a): it is welded or clamped where you set it, so it costs nothing.
- **Now:** drawn as designed.

### 18. Drum bay floor and roof caps: cut 968.4mm wide, not 1056mm

- **Problem:** Sheet 6 cuts them 1056mm wide; the 3D model has 968.4mm, which is the width across the two bay walls.
- **Choices:** (a) 968.4mm; (b) 1056mm.
- **Recommendation:** (a): the wider one would stick out past the walls.
- **Now:** drawn 968.4mm on the new Sheet 6.

### 19. Transport-stay anchor plates: open the M16 holes from Ø16 to Ø17.5

- **Problem:** Sheet 18 Detail C calls Ø16 holes for M16 bolts, which leaves no clearance.
- **Choices:** (a) Ø17.5; (b) Ø18.
- **Recommendation:** (a): the normal clearance hole.
- **Now:** drawn as designed.

### 20. Film plane BR rail seat: move it under the rail

- **Problem:** The seat is centered at X4649 but the rail was moved to X4624. The screws land 5mm from the seat's edge and the rail overhangs it by 14mm.
- **Choices:** (a) move the seat to X4624; (b) widen it.
- **Recommendation:** (a): the seat was simply left behind.
- **Now:** drawn as designed on F11.

### 21. Film plane slide levers: give the stud a hole in its pad

- **Problem:** The M6×16 lever stud passes through the 3.2mm plastic pad, which has no hole on any sheet, and on into the bar.
- **Choices:** (a) a hole in the pad and a stud cut to touch the bar; (b) a shorter stud that presses the pad.
- **Recommendation:** (a). The Z lever also touches the spacer beside it: check that at the same time.
- **Now:** drawn as designed.

### 22. Film plane corner bracket screws (J5): M6×8 instead of M6×10

- **Problem:** The 16 screw tips stand 1.0mm past the frame into the backing board.
- **Choices:** (a) M6×8; (b) relief holes in the board.
- **Recommendation:** (a).
- **Now:** drawn as designed.

### 23. Light-trap model: leave the far-left rail bracket in place when the rail lifts out

- **Problem:** The model lifts the wall bracket out with the removable rail, but E7, E8 and F10 screw the fixed stub to it, so the stub is left floating.
- **Choices:** (a) keep the bracket and stub in place; (b) leave the motion as it is.
- **Recommendation:** (a).
- **Now:** unchanged from today.

### 24. Show the muslin magnets, knobs and strips in 3D

- **Problem:** They are defined and drawn on the sheets, but today's 3D models leave them out.
- **Choices:** (a) add them; (b) sheets only.
- **Recommendation:** (a): it is a one-line change.
- **Now:** left out, to match today.

### 25. Walkway deck ends: add wall brackets where the grating overhangs

- **Problem:** 12 of the 36 deck clips have no steel under them, and the near and far deck ends overhang 228mm and 322mm. The project's own limit is 100mm. The near panel X950–1265 and the lift-out piece X580–950 rest on one bracket each. **People stand here, so it ranks with the light gap.**
- **Choices:** (a) add brackets near the ends and at about X950; (b) move the seams onto existing brackets and shorten the ends; (c) accept it after a load check.
- **Recommendation:** (a): it meets the limit without recutting the grating plan.
- **Now:** drawn as designed, clips included.

### 26. Transition brackets: follow Sheet 8's clip positions and widen the plate

- **Problem:** Sheet 8, Sheet 10 and the 3D model each place the clips differently; in 3D two of them overlap at the wall corner. On the 40mm plate the tapped holes sit right at its edge.
- **Choices:** (a) Sheet 8's positions on a wider plate; (b) keep the 40mm plate and move the clips to its middle.
- **Recommendation:** (a).
- **Now:** new drawings and 3D follow Sheet 8, on the 40mm plate.

### 27. Near-upper support board: move three pipe clips onto their pipes

- **Problem:** Two "P-05 inlet" clips are at Z1300 but the pipe runs at Z1250. The P-03 suction clip (X4964) sits on the flexible jumper instead of rigid pipe.
- **Choices:** (a) move the two to Z1250 and slide the third toward the walkway; (b) leave them.
- **Recommendation:** (a).
- **Now:** drawn where the 3D model has them, so the misses show.

### 28. Support boards: move the back-post bracket holes in from the edge

- **Problem:** The holes are 3.3mm from the board edge at the back posts (7.9mm at the front), so an Ø8 tee-nut hole breaks out of the ply. Same cause as decision 13.
- **Choices:** (a) longer landing leg with the hole further in; (b) through bolts and washers instead of tee-nuts.
- **Recommendation:** (a), and settle it together with decision 13.
- **Now:** drawn as designed.

### 29. Apron pull-out strips: cut the blanks 170mm high, not 155mm

- **Problem:** The strip with its bottom chamfer is 170mm high, but the plywood blank is 155mm, so the piece would come out 15mm short.
- **Choices:** (a) 170mm blank; (b) a shorter strip.
- **Recommendation:** (a): the cut layout has room to check, and the strip has to fill its gap.
- **Now:** cut sheets keep today's 155mm.

### 30. Left walkway floor posts: smaller weld or wider foot

- **Problem:** A 5mm weld all round does not fit. The 50.8mm post on a 60mm foot leaves 4.6mm each side, and nothing on the tray side.
- **Choices:** (a) widen the foot; (b) a smaller weld on the sides that have a ledge.
- **Recommendation:** (a), if the foot stays clear of the tray; otherwise (b).
- **Now:** drawn as designed.

## Errors found in today's drawings and models

Found while converting. None is fixed here: the fixes belong on `tidy-up`.

| # | Where | What is wrong |
|---|---|---|
| E1 | `walkway` model, "Cantilevers" scene | The combined corner plate's beam seat ignores the display offset, so it draws as a 2.3m bar out to X6874. The real corners are right |
| E2 | `walkway` and `overview` labels | "TRANSITION PLATE ×2 (40×500.475×4.762499999999999mm)": unrounded number |
| E3 | `film-plane-mechanism` and `overview` labels | "Film plane 4174 x 1985": the frame is 4174 × 1973mm |
| E4 | `electrical` model, Cct C2 feed | Two cable bends have a 3.5mm radius on a cable drawn 12mm thick, so they cannot be bent as drawn |
| E5 | `water` model, all scenes | The camera asks for a parallel view 52 units tall where a 52° lens was probably meant; the web viewer sizes the view to the parts instead |
| E6 | `pinhole-report.md`, wall aperture section | Says the Ø150 cut clears "the front board's Ø110 scene-side taper bore": the board now has a straight Ø72 bore |
| E7 | Spray Bar Sheet 3; `generate_spray_bar_diagram.py` | Walkway slits are drawn 220 and 218mm long. The decks stand 10mm off the wall and the near one is 500mm wide there, so they are 430 and 228mm. The walkway model has no slit at all |
| E8 | `generate_pinhole_water_panel.py:213` | Tray seam bolts are measured from the wrong panel edge (X1719 / 3190); the drawings and the constant give X1721 / 3188 |
| E9 | Spray bar in the 3D models | The bar sits about 5.5mm low: its wheels are at Z20 but the tray floor at mid-tray is Z25 to 26 |
| E10 | `processing-tray-and-spray-bar.md:265`; `tbs_constants.py:3543` comment | Jet height given as about 18mm; the report's own table and the constant give 24.4mm |
| E11 | `parts.py:748` | Slope shims listed 2,200mm long, 20→30mm. The gutter takes the first 100mm, so 2,100mm fits. The 3D models draw one slab instead of five strips |
| E12 | Spray Bar Sheet 2 (`generate_spray_bar_diagram.py:900`) | Hose drawn Ø16; the constant is Ø19.05. The collar and adapter also differ from the constants |
| E13 | Spray Bar Sheet 1 | Titled as seen from the film plane but drawn mirrored |
| E14 | `generate_spraybar_model.py:305` | "DRAIN SUMP" label points at X4550; the well is at X2386 |
| E15 | Spray Bar Sheet 2 and the 3D models | The M5 washers on the cheek bolts, in the parts list and on Sheet 12, are missing |
| E16 | `generate_tray_slope_diagram.py:111`, `:113` | Bridge material says 304; Sheet 11 says 316/304 |
| E17 | `ibc-frame-load-case.png` | Out of date: shows ¾in bars, 705 N·m and SF 1.42; its own script now gives 1,063 N·m and SF 2.15, as the report says. Re-running it fixes this |
| E18 | `ibc-stacking-report.md:148` | Says the bar is limited to ¾in depth; it is 1in |
| E19 | `ibc-stacking-report.md:192` | Lists one flat washer under the end-wall bolt head; `parts.py:2352` has 1 plus 2 shims |
| E20 | `generate_pinhole_water_panel.py:87` | Draws the walkway cantilever arms a second time in the water model |
| E21 | `generate_ibc_frame_drawing.py:118`; `generate_corridor_water_panel.py:333` | The lash ring is drawn with guessed sizes, though its drawing is on file and the constants have the real ones |
| E22 | `generate_ibc_frame_drawing.py:1069`, Sheet 9 note 3 | Say the bar is flush with the uprights; it stands ¼in proud |
| E23 | `generate_ibc_frame_drawing.py:862`, `:1039` | The 500.8mm overall depth is labeled "450mm FRAME DEPTH" |
| E24 | IBC Frame Sheets 2, 3, 5 | Leave out the split washer that the walkway-arm note calls for |
| E25 | IBC Frame Sheet 7 | Prints "152.39999999999998×101.6 mm" |
| E26 | IBC Plate Schedule | Prints "7.9375 mm"; Plate 8 leaves out the split washer, so its bolt tail reads 9.4mm instead of 6.9mm; Plate 3 is 60mm wide but is said to share the 63.5mm stock |
| E27 | `generate_ibc_stacking_diagram.py:379`, `:532` | The front elevation is mirrored against Sheets 1, 3 and 5; a note cites Sheet 7 where the lash rings are on Sheet 8 |
| E28 | `tbs_constants.py:1841`, `:2283` comments | Say 1512kg and 11; the values are 907 and 12 |
| E29 | `parts.py:690` | Backing plate given as 60 × 205mm; it is 63.5 × 205.8mm |
| E30 | Walkway model label | Prints "40×500.475×4.762499999999999mm" for the transition plate; the size needs rounding |
| E31 | Hinged Panel Sheet 11 (`generate_hingepanel_diagram.py:2303`, `:2379`) | **A part cut from it comes out mirrored:** titled as seen from outside, but drawn from inside, and the louvre opening is off center |
| E32 | Hinged Panel Sheet 20 (`:3929`) | Exterior elevations are mirrored the same way |
| E33 | Hinged Panel Sheet 20 note 3 | Says the skin grows both ways from mid-height; the near rib's fixed rivet is 150mm above the middle |
| E34 | Hinged Panel Sheet 5 (`:1528`, `:1534`) | Handle "centered on the jamb" is 8.4mm off center; "pan-head screws (ISO 4017 hex head)" contradicts itself |
| E35 | `generate_hingepanel_diagram.py:3583`; `generate_lighttrap_model.py:995` | Stay eye called 304; Sheet 18 note 5 and `parts.py:1964` say A36 |
| E36 | Hinged Panel Sheet 15 | Tray rim given as Z70 throughout; it is Z81 at the far side, so the clearance there is 59mm, not 70mm. It still clears |
| E37 | Hinged Panel Sheet 3 (`:976`) | "113.6mm core" for the center zone; skin to skin it is about 57mm |
| E38 | Hinged Panel Sheet 16 (`:3109`) | Lip screws "@ ~150mm" are at 116 and 126mm; the fixed box's 4mm bottom plate is in the text and parts list but in no 3D model |
| E39 | `hinged-panel-report.md:273`, `:353`, `:503` | Entry handle screws given as 1/4in-20 in one place and M6 × 20 in another; "full 10mm nut" is 8.6mm |
| E40 | `tbs_constants.py:738`, `:2779`; `parts.py:2060` | 653 / 1709 do not match the jamb faces (649.2 / 1712.8); the stile is 50mm against 50.8mm stock; box plate is 8 gauge (about 4.2mm) where the drawings use 4mm |
| E41 | `generate_film_plane_mechanism_model.py:100` | Uses the muslin top (2252) where the frame top (2240) belongs, so the top corners sit 12mm high in every model. Probably the cause of the wrong "1985" label |
| E42 | `generate_film_plane_mechanism_model.py:1148`, `:162`, `:1097` | Tilt pivot still at the retired U-joint's center (0.85mm off); rod-end spacers Ø13 instead of Ø18.26; whole-plane skates have two wheels 40mm apart instead of four at 60mm. The old joint names also remain in labels |
| E43 | Film Plane E1 to E3 (`generate_film_plane_mechanism.py:112`, `:133`) | Use the untrimmed right rail (X4649, now 4624); E3 centers the pinhole at half height instead of 1,253.5mm |
| E44 | Film Plane E2, E5, E7 (`:679`, `:1518`, `:1659`) | 5,893mm labeled WIDTH (it is the length); subtitle says "spin bearing"; the left rail is captioned from the cargo-door side but drawn from the film side |
| E45 | Film Plane E9 and the magnet layout | The first top magnet is 19mm in on one and 42mm in on the other |
| E46 | Film Plane F9, F11 | F11 calls a 6mm fillet all round that would foul the rail and beam (F10 says none on top); F9's bottom fillet has no ledge to sit on |
| E47 | Support Detail Sheets 1 and 3 (`generate_support_detail.py`) | **Holes marked from Sheet 3 land on the wrong side:** the two near boards are titled as seen from the corridor but drawn mirrored |
| E48 | Plywood Cut Sheet 2 | **Windows cut in the wrong place:** pieces laid at 90° have their windows mirrored instead of turned (near-lower and near-upper boards) |
| E49 | Right walkway | The cleat screw heads (Z115 to 119) sit inside the grating, and the near end beam cuts into its wall-cleat plate |
| E50 | Walkway Section H-H | Shows "30.6mm CLEAR" to the grating but leaves out the bracket arms, where the spray beam has only 5.1mm |
| E51 | `generate_walkway_model.py:505`, `:516`; Walkway Sheet 5 | Floor-leg post drawn 50.8 × 60mm; the stock is 2 × 2in. Its M12 bolts are drawn Ø8 |
| E52 | Water and construction models | The water model draws all 16 wall brackets twice; construction draws the combined corner plates twice |
| E53 | Walkway 3D models | The decks have no spray-bar slits and no far seam |
| E54 | `walkway-report.md` §3.3 | Slit table is out of date: 420 / 218mm deep; the design gives 430 / 228mm |
| E55 | Walkway Sheets 3, 4, 8, 9 | Sheet 9 cuts the near slit the full deck depth; Sheet 4 starts the post at the wrong plate; Sheet 3 gives all three pipe slots as 32mm (one is 38mm); Sheet 8 draws the grating at 34.2mm pitch (38.1mm) |
| E56 | Walkway Sheets 2, 4, 6, 7 and the sections | The tray is drawn on one continuous support (it has five strips); the spray beam is drawn end-on though it runs along the sheet; clear air 68.9 / 68.2mm holds at the tray ends, not where the section is cut |
| E57 | Walkway Sections B-B, D-D, E-E | B-B shows four straight pipes where three already rise, and leaves out the near deck; D-D names the wrong tote (it is IBC-4); E-E says it shows every run but leaves out the X1 fill |
| E58 | Walkway sections, blue pipe | Drawn at X4469; the model has X4476.5, which leaves 5mm to the brown P-02 pipe |

## What is done

- **3D:** all 11 models open in the web viewer with their SketchUp scenes, tags, labels, cameras and click motions, read from each model's own generated script.
  Every part SketchUp draws is there as a solid; none fails or is missing. Labels no longer overlap, and repeats are shown once.
