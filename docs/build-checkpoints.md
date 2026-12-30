<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->

<style>
@page { size: landscape; margin: 10mm; }
.md-typeset table:not([class]) { table-layout: fixed; width: 100%; display: table; }
.md-typeset table:not([class]) th, .md-typeset table:not([class]) td { min-width: 0; padding: .4em .6em; overflow-wrap: anywhere; }
.md-typeset table:not([class]) th:first-child { width: 2.2em; }
.md-typeset table:not([class]) th:nth-child(5) { width: 12%; }
.md-typeset table:not([class]) th:nth-child(6) { width: 30%; }
@media print { .md-typeset table:not([class]) { font-size: 8pt; } .md-typeset tr { break-inside: avoid; } }
</style>

# Build Checkpoints: What to Measure, and When

## 1. Purpose

The design is drawn on nominal container sizes. A real container differs, and so do the parts that arrive. This page
lists what to measure at each point in the build, and what changes if a measurement doesn't match. Print it and tick it on site.

| # | Checkpoint | When | What it unlocks |
|:-:|---|---|---|
| 1 | [Before paying](#2-checkpoint-1-before-paying-for-the-container) | At the seller’s yard | Buying the container |
| 2 | [After delivery](#3-checkpoint-2-after-delivery) | Before cutting or ordering anything that touches the container | Fabrication quotes, wall and floor fixings, construction Phase 1 |
| 3 | [As parts arrive](#4-checkpoint-3-as-parts-arrive) | Before each part is fitted | Fitting that part |
| 4 | [Both ends laid out](#5-checkpoint-4-both-ends-laid-out) | Construction Phase 2 | Cutting the Phase 3 parts |
| 5 | [Framing complete](#6-checkpoint-5-framing-complete) | End of construction Phase 3, its image center row before step 3.10; its last rows after steps 5.2 to 5.7 | Electrical and the photo system |
| 6 | [Before the first exposure](#7-checkpoint-6-before-the-first-exposure) | End of construction Phase 5 | The first print |

**Reading the tables.** X runs along the container from the light-trap panel’s plane, 55mm inside the closed cargo
doors, toward the end wall. A minus sign means toward the doors. Heights (Z) are from the floor. Names in `CAPITALS` are the
design constants to change; [§8](#8-how-to-adjust) says how.
**No action set yet** means the design has no agreed answer: stop and decide before cutting.

---

## 2. Checkpoint 1: Before Paying for the Container

Go or no-go. The light-trap door is built round these sizes, and no seller lists them
([Container Report §9](container-report.md#9-sourcing-containers-where-to-buy)).

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Cargo doorway, clear height and width | Doors open; at both sides and mid-width, at the top, middle and bottom | <!-- BEGIN fact:door_opening_h_mm -->2,292<!-- END fact:door_opening_h_mm --> × <!-- BEGIN fact:door_opening_w_mm -->2,340<!-- END fact:door_opening_w_mm -->mm; works down to about 2,250mm high | | Lower than about 2,250mm: look for another container. Otherwise set `DOOR_OPENING_H` / `DOOR_OPENING_W`; the door frame waits ([Hinged Panel §7](hinged-panel-report.md#7-fixed-door-frame), Sheet 19) |
| ☐ | Door header, inside face | How far it stands into the room from the inner face of the closed doors | No further in than X<!-- BEGIN fact:door_header_x_max_mm -->-22.25<!-- END fact:door_header_x_max_mm -->mm | | Further in: the header plate is shimmed or moved. Decide before paying |
| ☐ | Door header, wall thickness | Ultrasonic gauge, or at a drain hole or cut edge | 3.8–7.9mm, the grip of rivet nut 95105A207 | | Up to 3.8mm: use rivet nut 95105A199 |
| ☐ | Rear corner posts, inboard edge | Both posts, full height, from the inner face of the closed doors | Stops by X<!-- BEGIN fact:door_post_x_max_mm -->0<!-- END fact:door_post_x_max_mm -->, the panel plane | | Further in: notch the near and far fixed boxes round the post |
| ☐ | Door sill, thickness and level | Thickness at an edge; level against the floor at both ends | <!-- BEGIN fact:door_sill_t_mm -->4.5<!-- END fact:door_sill_t_mm -->mm; the threshold screws drill <!-- BEGIN fact:door_sill_screw_drill_max_mm -->5.3<!-- END fact:door_sill_screw_drill_max_mm -->mm at most | | Thicker: pre-drill. Not level with the floor: shim the threshold |
| ☐ | Top side rails, both walls | Inner face in from the wall; underside above the floor; wall thickness | <!-- BEGIN fact:top_rail_near_yd1_mm -->30<!-- END fact:top_rail_near_yd1_mm -->mm in, underside <!-- BEGIN fact:top_rail_z0_mm -->2,328<!-- END fact:top_rail_z0_mm -->mm up, <!-- BEGIN fact:container_top_rail_t_mm -->3<!-- END fact:container_top_rail_t_mm -->mm wall | | Changes parts, not the choice of container. Record it; checkpoint 2 uses it |

**Go** if the doorway is tall enough and every other row matches or has a fix.

---

## 3. Checkpoint 2: After Delivery

Measure with the container standing where it will be fitted out, on level supports. Nothing that touches the walls, floor or roof is
cut or ordered before this. The fabrication quotes wait for it too.

### 3.1 Side Walls

Measure both walls. Their folds may not line up with each other.

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Position of the inner flats, pinhole wall | Mark every flat along the wall at floor level and at pinhole height; measure each center from the end wall and from the door end | One flat centered at X<!-- BEGIN fact:container_flat_x_mm -->2,442<!-- END fact:container_flat_x_mm -->mm, on the pinhole | | Set `CONTAINER_FLAT_X`. Moves the walkway bracket stations, then everything in the row on wall fixings below |
| ☐ | Position of the inner flats, film-plane wall | Same marks on the opposite wall; compare the two | Lined up with the pinhole wall | | **No action set yet.** One position serves both walls today |
| ☐ | Corrugation pitch, both walls | Over ten folds, divided by ten | <!-- BEGIN fact:container_corr_pitch_mm -->278<!-- END fact:container_corr_pitch_mm -->mm | | Set `CONTAINER_CORR_PITCH`, re-station the brackets and re-run `walkway_load.py` ([Walkway §3.1](walkway-report.md#31-cantilever-bracket-design)) |
| ☐ | Corrugation depth, both walls | Straightedge across the inner flats, depth gauge to the outer sheet, several places | <!-- BEGIN fact:container_corrugation_depth_mm -->30<!-- END fact:container_corrugation_depth_mm -->mm | | Set `CONTAINER_CORRUGATION_DEPTH`. Every crush sleeve is cut to the real hollow, and the cable riser's two acetal sleeves at X2034 too (its M5 × 40 studs take a hollow up to 29mm; deeper needs a longer stud); recount the shim washers on the M12 × 75mm wall bolts; re-cut the cooler inlet stub |
| ☐ | Width of the inner and outer flats | Between the bend lines | Inner <!-- BEGIN fact:container_corr_crest_mm -->72<!-- END fact:container_corr_crest_mm -->mm, outer <!-- BEGIN fact:container_corr_valley_mm -->70<!-- END fact:container_corr_valley_mm -->mm | | Set `CONTAINER_CORR_CREST` / `CONTAINER_CORR_VALLEY`. Narrower: recheck that each sleeve still sits on flat sheet. **Before the outside plates are cut:** with the outer flats more than 206mm apart, run `plate_bending.py --between` with the measured distance; every plate must keep a safety factor of 2 |
| ☐ | Flats under the other wall fixings | At the stay anchors, the panel’s two wall tabs (X62–162mm), the cooler box, the busbars, the film-rail wall seats, the right walkway’s wall cleats and its corner plates | Drawn as designed; several miss a flat | | Move each to the nearest flat or give it a sleeve cut for the ridge. **Stay anchors first.** No flat for the tabs: lengthen `DOOR_TAB_L` |
| ☐ | Folds beside the hinged panel, both walls | Trace the corrugation over X0–40mm at the floor, mid-height and under the corner casting | Foam strip at X14–33mm, up to 24mm deep | | Cut the strips to the trace; if a flat falls there, sealant alone may do. (hinged panel Sheet 19) |
| ☐ | Folds at the pinhole | Trace the corrugation at pinhole height, Z<!-- BEGIN fact:ph_h_mm -->1253.5<!-- END fact:ph_h_mm -->mm, 200mm each side. Depth of the folds there, at the top, bottom and both sides of a Ø<!-- BEGIN fact:pdh_wall_apt_mm -->276<!-- END fact:pdh_wall_apt_mm --> circle | <!-- BEGIN fact:container_corrugation_depth_mm -->30<!-- END fact:container_corrugation_depth_mm -->mm deep; the adapter touches the wall on its center flat only | | The shutter's pipe is cut to this depth, so that its end stands level with the wall's outer face (disc holder Sheet 7). **Measure before the pipe is cut** |
| ☐ | Outer face to the line of the corner castings, pinhole wall | String line along the wall between the castings at pinhole height; gap to the wall's outer face at the pinhole | <!-- BEGIN fact:psh_skin_to_casting_mm -->8<!-- END fact:psh_skin_to_casting_mm -->mm; the shutter's frame needs <!-- BEGIN fact:psh_proud_mm -->6.22<!-- END fact:psh_proud_mm -->mm, the head of its transport screw about 1.2mm more | | Less: the frame is bolted on and comes off for transport. **No drawing for that yet** |
| ☐ | Flats behind the chemistry shelf's hinge plate and chain-anchor bar | Mark the inner flats over X1,170–1,790mm, at Z1,002–1,062mm (hinge plate) and Z1,315–1,395mm (bar) | Two flats, centered at X1,330 and X1,608mm | | Set `SHELF_FLATS_X`. The welds go on the flats where they are; each piece needs two flats, and no eye bolt more than 150mm past the nearer one. Otherwise move the shelf along the wall |
| ☐ | Hollows behind the chemistry shelf's corner eye bolts | Depth of the hollow at the two front-corner eye bolts with the board held up against the wall, X1,199–1,221mm and X1,739–1,761mm, Z1,264–1,306mm | The eyes need 27mm; 1.9mm to spare on the drawn folds | | **Before the chain-anchor bar is welded.** Less than 27mm: move both eye bolts along the board to the deepest part of the hollow |
| ☐ | Chemistry shelf's transport latch: its steel angle | **After the anchor bar is welded, before the angle is:** shelf folded up, latch closed; mark and tack the angle where the cam lies on the board's edge, then fold the shelf down and up past the open latch | Cam 12mm over the edge; the front lip passes the angle with 3mm to spare | | Lip touches: grind the tack off and set the angle higher or further out. The cam must still lie at least 8mm over the edge |
| ☐ | Folds at the power panel | Trace over X1,528–1,868mm at the flange’s top and bottom edges | Closures cut to the drawn folds | | Cut the 3mm closures to the trace; if a side flange stands over a valley, add a third strip |
| ☐ | Folds at the clip studs and pull switches | Pinhole-wall flats over X380–2,240mm; roof flats over X1,070–1,220mm | Studs on inner flats | | Shift each clip or drop onto a flat; nudge `PULL_SW_X`. Before the stud-welding day ([Electrical §7.3](electrical-report.md#73-wiring-construction)) |
| ☐ | Folds behind the pipe-clip blocks on the bare wall | Mark each flat at the blocks: X1,000–1,360mm (TAP-01 riser), X2,240–2,560mm (BV-05 riser, tray sump, ACC-02 run) and X1,330–3,554mm at the fresh trunk | Studs on inner flats at 278mm spacing | | Shift each clip along its pipe onto a flat; the two risers stand between flats, so mark the flats each long back layer reaches (TAP-01: X1,052 and 1,330mm; BV-05: X2,407–2,477mm) and drill its holes to suit. Before the stud-welding day ([Plumbing §4.3](plumbing-report.md#43-pump-run-supports)) |
| ☐ | Cargo doors folded right back | Swing both leaves flat against the side walls; at the top, middle and bottom, the gap from the wall’s outer flats to the leaf’s inside face, with its rods, keepers and hinges; how far along the wall the free edge reaches | 18mm gap; free edge at X1,057mm | | The outside plates are 9.5mm thick with flush bolts, so they need more than 10mm. On the far door, measure at the two film-rail brackets **before their ½in (12.7mm) tapped plates are cut**: 5mm is spare as drawn. Less: thinner plate and shorter thread, or move the plate that touches. Edge past X1,200mm: move the cooler opening |
| ☐ | Door hold-back fixing | Where and how each folded leaf is held to the side wall | Not drawn | | Keep it clear of the bracket plates at X599–1,227mm; add it to the drawings |
| ☐ | Transport-stay plate to the power panel | On the marked-out wall: the stay’s inside plate edge to the panel’s cover hood | 32mm | | Under 10mm: move the panel one fold and re-check the cooler box |

### 3.2 Ends, Roof and Floor

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | End-wall corrugation depth and folds | Behind Fan A and at the four lashing plates | <!-- BEGIN fact:container_end_corrugation_depth_mm -->36<!-- END fact:container_end_corrugation_depth_mm -->mm deep | | Set `CONTAINER_END_CORRUGATION_DEPTH`; the end-wall sleeves follow. Fan A’s box screws go on the middle ridge |
| ☐ | End-wall corner posts | How far each reaches from the side wall | Clear of the first 46mm from each side wall | | Move the lashing plates inboard |
| ☐ | Closed-door inner face | Doors closed: rods, keepers, hinges and seals, over the whole face | Leaves at X<!-- BEGIN fact:cargo_door_inner_x_mm -->-55<!-- END fact:cargo_door_inner_x_mm -->mm; frame at X<!-- BEGIN fact:door_frame_x0_mm -->-40.4<!-- END fact:door_frame_x0_mm -->mm | | Set the frame out from the real face, shim or notch, keeping 10mm to the leaves ([Hinged Panel §7](hinged-panel-report.md#7-fixed-door-frame)) |
| ☐ | Top side rails, both walls: section, inner face, underside | At X175–335mm and X4,550–4,700mm on each wall | <!-- BEGIN fact:container_top_rail_mm -->60<!-- END fact:container_top_rail_mm --> × <!-- BEGIN fact:container_top_rail_mm -->60<!-- END fact:container_top_rail_mm --> × <!-- BEGIN fact:container_top_rail_t_mm -->3<!-- END fact:container_top_rail_t_mm -->mm; the film-rail joints take an underside down to Z<!-- BEGIN fact:fp_top_rail_z_min_mm -->2,317<!-- END fact:fp_top_rail_z_min_mm -->mm and a face up to <!-- BEGIN fact:fp_top_rail_in_max_mm -->31<!-- END fact:fp_top_rail_in_max_mm -->mm in | | Set `CONTAINER_TOP_RAIL`, `CONTAINER_TOP_RAIL_T`, `TOP_RAIL_YD0`, `TOP_RAIL_Z0`. Underside lower: cut `FP_JOINT_TOP_H` down, not below 47mm. Face further in: move the rack-back stop forward ([Film Plane §4.3](film-plane-mechanism-report.md#43-rail-mounting-and-transport)). The pivot roof bracket, top cross-slides, cable trunk and filter heads wait The film goes fully back only if the rail stands no more than 6mm in from the wall, or its underside is at Z2,348mm or higher: decision 89 |
| ☐ | Roof sheet: fold depth, thickness, on or between the rails | Beside the pivot post and over the film rails | <!-- BEGIN fact:container_roof_corr_depth_mm -->20<!-- END fact:container_roof_corr_depth_mm -->mm deep, <!-- BEGIN fact:container_roof_sheet_t_mm -->2<!-- END fact:container_roof_sheet_t_mm -->mm thick | | Set `CONTAINER_ROOF_CORR_DEPTH` / `CONTAINER_ROOF_SHEET_T`; recheck the roof bracket and the top rail brake |
| ☐ | Top corner castings, sealed end | Floor to each casting’s underside; how far it reaches in from the side wall and the end wall | Underside at Z2,296mm; 124mm from the side wall, 123mm from the end wall | | The upper totes’ cages reach Z2,333mm there, so one corner of each is cut off (IBC Stacking Sheet 4). Set `CONTAINER_CAST_H`, `CONTAINER_CAST_W` or `CONTAINER_CAST_L`; the rail cuts and the corner tube follow |
| ☐ | Top corner castings, cargo-door end | Floor to each casting’s underside; how far it reaches in from the side wall and past the panel plane | Underside at Z2,296mm; 124mm from the side wall; to X68mm | | Built to clear these sizes (decision 87): the fixed boxes and the pivot-edge vertical stop at Z2,290mm, the header plate is notched 114mm long. Set `HP_CAST_Z0` and `HP_CAST_YD` before those parts are cut; then order the foam pads (`door-casting-foam`) |
| ☐ | Interior height | Floor to ceiling at both ends and mid-length, near both walls | <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm | | Set `C_HGT`. The pivot post, top film rails, tote clearance and drum headroom follow |
| ☐ | Interior width | Wall flat to wall flat at both ends and mid-length, low and high | <!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm | | Set `C_WID`. Film-rail lengths and the focal length follow |
| ☐ | Interior length | Panel plane to end wall, along both walls, low and high | <!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm -->mm | | Set `C_LEN`. The tote frame moves with the end wall; checkpoint 4 checks what is left |
| ☐ | Diagonals | Both floor diagonals, and both at the door end | Square | | **No action set yet.** |
| ☐ | Floor level and flatness | Water or laser level on a 500mm grid; closer under the tray and the tote frame | Level and flat | | Under the frame: shim the feet ([IBC §3.7](ibc-stacking-report.md#37-datum-tolerance-scheme)). Under the tray: checkpoint 4 sets the shims |
| ☐ | Floor cross-members, sill, forklift pockets | Underneath, or from the floor-screw lines: each member’s position and width | Nominal spacing | | Set `CONTAINER_MEMBER_PITCH`, `CONTAINER_MEMBER_W`, `CONTAINER_MEMBER_H`, `CONTAINER_MEMBER_T`. Size each floor plate and count its screws from the real steel ([Walkway §5.2](walkway-report.md#52-floor-anchoring-sub-plate-strongback)) |
| ☐ | Cross-member under the walkway floor plate | Center of each member from the door end of the floor, over the first 300mm | One at <!-- BEGIN fact:floor_plate_member_x_mm -->95<!-- END fact:floor_plate_member_x_mm -->mm; it holds as far in as 187mm | | Find it first; then set the plate, set `FLOOR_PLATE_MEMBER_X` and drill the plate’s 20 holes over it ([Walkway §5.2](walkway-report.md#52-floor-anchoring-sub-plate-strongback)). Between 100 and 187mm, move the screws beside the feet. Further in, or none: run the plate 14.5mm on to the door sill and screw it there |
| ☐ | Factory floor screws | At the door sill and the first two cross-members, wall to wall: each screw there, and tight. Stand on the sheet’s door edge and look for movement | All present and tight; the sheet does not lift | | Missing or loose: fit a #14 × 3½in self-drilling screw (90822A536) from above beside each one, head sunk in the ply, before the floor plate and the tray go in |

---

## 4. Checkpoint 3: As Parts Arrive

**Before buying the totes,** measure the pallet and cage of one at the seller’s. Measure the height of the cage’s top corners too: the two upper totes must pass under the container’s corner castings. Measure the cage’s top rail and corner post as well: the corner is cut off to the sizes on IBC Stacking Sheet 4 and the clamps are picked to fit the rail. If the real casting clears the cage, cut nothing and buy no tube or clamps. It must be no more than <!-- BEGIN fact:ibc_tote_max_l_mm -->1,200<!-- END fact:ibc_tote_max_l_mm -->mm long and <!-- BEGIN fact:ibc_tote_max_w_mm -->1,013<!-- END fact:ibc_tote_max_w_mm -->mm
wide. A listing that says 48 × 40in may be a rounded 1,200 × 1,000mm tote, which fits, or a true 1,219 × 1,016mm one, which does not.

Measure each part before fitting it. These sizes are estimated or missing from the maker’s datasheet.

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | IBC tote: pallet length and width | Longest and widest points of the pallet and the cage, all four totes | 1,200 × 1,000mm | | Up to <!-- BEGIN fact:ibc_tote_max_l_mm -->1,200<!-- END fact:ibc_tote_max_l_mm --> × <!-- BEGIN fact:ibc_tote_max_w_mm -->1,013<!-- END fact:ibc_tote_max_w_mm -->mm fits. Larger: do not fit it; exchange the tote |
| ☐ | IBC tote: pallet, bottle top, cage | Pallet height; bottle top above the floor; cage tube and top-rail height | Pallet <!-- BEGIN fact:ibc_pallet_h_mm -->150<!-- END fact:ibc_pallet_h_mm -->mm; tote <!-- BEGIN fact:ibc_h_1000_mm -->1,160<!-- END fact:ibc_h_1000_mm -->mm overall | | Set `IBC_PALLET_H`, `IBC_H_1000` and the `IBC_CAGE_*` sizes; recheck every pipe that starts at a tote |
| ☐ | IBC tote: top cap and the gap over it | Cap position, height and ports; the gap under the upper pallet | <!-- BEGIN fact:ibc_stack_cap_clear_mm -->50<!-- END fact:ibc_stack_cap_clear_mm -->mm gap | | Set the `IBC_CAP_*` sizes and `IBC_STACK_CAP_CLEAR`; the cap plumbing (construction 1.2, 1.6) waits |
| ☐ | Tote cap: its two ports’ thread | Screw a bushing in by hand: NPT (tapered) tightens, a straight thread (NPS) stays loose | 2in NPT | | The data sheet on file names straight-thread plugs. Straight: **No action set yet.** |
| ☐ | Tote cap bushings (McMaster 4596K437) | **Before any is tapped:** turn one over. Is the underside solid all round the hole, about 28mm across? | Solid | | Solid: tap the four draw ports’ bushings ½in NPT from below, 13.6mm deep, at least 5mm left between the two threads. Hollow: don’t tap; use a ½in tank fitting in a cap without the 2in port |
| ☐ | X-port bulkhead fittings (Banjo TF200, three) | **Before the recess box’s back plate is cut:** the diameter of the fitting’s thread | 3in (76.2mm) holes | | The maker’s drawing gives no hole size; 3in is from suppliers’ listings. Thread larger, or loose by more than 2mm: set `XPORT_BULK_HOLE_D` to the thread plus 1mm, then cut to IBC Stacking Sheet 7 |
| ☐ | IBC tote: outlet valve | Shuts tight; thread; height; recess | 2in NPS male, <!-- BEGIN fact:ibc_valve_z_mm -->140<!-- END fact:ibc_valve_z_mm -->mm up | | Set `IBC_VALVE_Z` and the `IBC_OUTLET_*` sizes. Not NPS: change the outlet cap |
| ☐ | IBC tote: outlet dust cap (CPP 2BC20N024) | Cap screwed on, valve shut: cap diameter and length; how far the cap stands out past the pallet’s front edge | No size published; not drawn yet | | Past the pallet edge: check the gap to the film plane’s corners, racked, tilted and swung, before the film plane is first moved. Then draw the cap at its real size |
| ☐ | Swivel elbow for the hoses (Shurflo 244-3366) | Buy **one first**. Nut: diameter and height; the port’s face to the center of the outlet; the outlet’s thread | Assumed: nut Ø32 × 16mm, 13mm to the center, ½in NPT male | | Nut up to Ø38mm: fits as drawn, buy the other twelve. Ø44mm touches a pipe at P-03 and at P-05. Set `SWIVEL_ASSUMED`. **If it can’t be used:** a threaded elbow, [Spears 408-005](https://maxx-supply.com/408-005-1-2-fpt-x-fpt-90-degree-elbow-pvc-sch-40/), fits the pumps and ACC-01, but only if one passes a water test on a pump first |
| ☐ | Upper totes’ hoses under the cage rail | Totes in place and full: the gap over and under each hose where it passes between the cage rail and the corridor frame’s top rail | 2.4mm over, 2.7mm under | | Touching: the hose gives a little, but may rub on the road. Look at it after the first move; if it is marked, lower the frame’s top rails 5mm (needs its own check) |
| ☐ | Spray bar center tee | **Before the manifold goes on:** body diameter; how far the top barb stands above the pipe's center | Ø<!-- BEGIN fact:spray_feed_tee_d_mm -->30<!-- END fact:spray_feed_tee_d_mm -->; 36mm | | At Ø<!-- BEGIN fact:spray_feed_tee_d_mm -->30<!-- END fact:spray_feed_tee_d_mm --> the body lies on the beam and the pipe bows about 3mm off it at the center, between the ties <!-- BEGIN fact:spray_manifold_tie_x0_mm -->208<!-- END fact:spray_manifold_tie_x0_mm -->mm each side. Up to Ø24 the pipe stays straight. Set `SPRAY_FEED_TEE_D` and `SPRAY_FEED_TEE_BRANCH`: they set how far the pipe bows and where the hose starts |
| ☐ | Spray bar feed hose | **Before its ties are fixed:** hose on the tee, held to the arm <!-- BEGIN fact:spray_feed_hose_tie_mm -->440<!-- END fact:spray_feed_hose_tie_mm -->mm up. Roll the bar over its whole travel and lean the arm from 40° back to 15° away | <!-- BEGIN fact:spray_feed_hose_loop_mm -->480<!-- END fact:spray_feed_hose_loop_mm -->mm loose below the first tie; no kink; clear of both decks | | Kinks or rubs: move the first tie, then set `SPRAY_FEED_HOSE_TIE_S` and `SPRAY_FEED_HOSE_LOOP_L` |
| ☐ | Pool pole | **Before the arm tube is drilled:** outside, bore, size of its clip holes and how far they stand from its lower end | Ø<!-- BEGIN fact:spray_pole_od_mm -->31.75<!-- END fact:spray_pole_od_mm --> outside, Ø<!-- BEGIN fact:spray_pole_bore_mm -->28.6<!-- END fact:spray_pole_bore_mm --> bore, Ø<!-- BEGIN fact:spray_pole_clip_hole_d_mm -->6.6<!-- END fact:spray_pole_clip_hole_d_mm --> holes <!-- BEGIN fact:spray_pole_clip_in_mm -->50<!-- END fact:spray_pole_clip_in_mm -->mm in: all assumed | | Set `SPRAY_POLE_OD`, `SPRAY_POLE_BORE` and the `SPRAY_POLE_CLIP_*` sizes, then buy the clip. The arm tube is 25.4mm: a looser bore needs a sleeve, a tighter one another pole |
| ☐ | Spray jets (DripWorks MSBL180-10), **before the manifold is cut** | One pack in a 1m offcut of the pipe, on the real pump, slots down, <!-- BEGIN fact:spray_jet_tip_rise_mm -->34.4<!-- END fact:spray_jet_tip_rise_mm -->mm above dry paper and again 3mm higher, <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm apart. Try the hole punch first, then a Ø<!-- BEGIN fact:spray_jet_hole_d_mm -->4<!-- END fact:spray_jet_hole_d_mm --> drill. Measure the jet from the pipe wall to its slot, and one jet's flow in a jug. Look past the end jet: that is the print's edge | No dry strip between jets; no drip at the thread; no mist; slot 8mm from the wall; 0.23 L a minute each with all 40 on | | Loose thread: a smaller hole. Mist: close BV-06 a little. A pale strip at the end jet: **no action set yet**. Other sizes: set `SPRAY_JET_*` |
| ☐ | Spray bar figure-8 clamp | Wall round each pipe | <!-- BEGIN fact:spray_manifold_clip_wall_mm -->3<!-- END fact:spray_manifold_clip_wall_mm -->mm, so the pipe stands that far off the beam | | Set `SPRAY_MANIFOLD_CLIP_WALL`. A gentle bow is fine; if it is worse, thin or notch the clamp |
| ☐ | Spray beam arch | On its two carriage stations, dry, pipe fitted: rise at mid-span to a string line | <!-- BEGIN fact:spray_beam_bench_rise_mm -->1.5<!-- END fact:spray_beam_bench_rise_mm -->mm ±<!-- BEGIN fact:spray_beam_camber_tol_mm -->1<!-- END fact:spray_beam_camber_tol_mm -->mm | | Re-set the arch before fitting ([Tray & Spray Bar §3.7](processing-tray-and-spray-bar.md#37-structural-analysis)) |
| ☐ | Tray gutter bolt, trial stack | Bolt, washer, nut, two sheets, silicone, shim and floor, clamped on the bench | M6 × 16mm; ends below the floor | | Try M6 × 12mm with a pocket in the shim; if it won’t close, a low-profile fastener or rivet |
| ☐ | Tray pickup strainer | Grille diameter and thickness; spigot diameter and length | Sizes in `LG_R441008` | | Set `LG_R441008`; recheck the 3mm gap over the well floor |
| ☐ | Snap clip over the tray sump | **Before the suction pipe is glued:** the #14 screw through the clip's foot, its head clear under the pipe; clip shut on a pipe offcut, pull up by hand. **With the pipe in:** open the catch, lift the pipe at the elbow, take the strainer out and put it back | Pipe rises 20mm without force; the clip clicks shut; grille 3mm over the well floor | | Screw too wide for the slot: use a #10 × 3/4in. Pipe too low or high: plane the ledge or shim the clip's foot |
| ☐ | Pinhole shim | Thickness of the stock, micrometer; the hole's diameter, at right angles twice | 0.05mm, 0.1mm at most; Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | | Thicker than 0.1mm: don't use it, it dims the edges of the picture |
| ☐ | Pinhole distance from the wall | Holder bolted up on its gasket: wall face to shim | <!-- BEGIN fact:ph_inboard_mm -->24.5<!-- END fact:ph_inboard_mm -->mm | | Set `PDH_GASKET_SET`; the focal length follows |
| ☐ | Filter bracket and housing | Bracket span, ear and standoff; overall housing length | Bracket <!-- BEGIN fact:filter_bracket_w_mm -->200<!-- END fact:filter_bracket_w_mm --> / <!-- BEGIN fact:filter_ear_h_mm -->40<!-- END fact:filter_ear_h_mm --> / <!-- BEGIN fact:filter_standoff_h_mm -->55<!-- END fact:filter_standoff_h_mm -->mm; housing <!-- BEGIN fact:bb_h_mm -->594<!-- END fact:bb_h_mm -->mm | | Set `FILTER_BRACKET_W`, `FILTER_EAR_H`, `FILTER_STANDOFF_H`, `BB_H`; keep <!-- BEGIN fact:pwp_filter_rail_clr_mm -->8<!-- END fact:pwp_filter_rail_clr_mm -->mm under the top side rail |
| ☐ | Cooler duct coupling | Length, and its fit in the inlet stub | <!-- BEGIN fact:evap_coupling_l_mm -->108<!-- END fact:evap_coupling_l_mm -->mm long | | Set `EVAP_COUPLING_L`. Too tight or loose in the stub: **No action set yet.** |
| ☐ | Electrical box back plate | Is there one; thickness; distance off the box back and sides | <!-- BEGIN fact:ip65_plate_t_mm -->2<!-- END fact:ip65_plate_t_mm -->mm thick, face <!-- BEGIN fact:ip65_plate_yd_mm -->35.8<!-- END fact:ip65_plate_yd_mm -->mm off the wall, <!-- BEGIN fact:ip65_plate_inset_mm -->5<!-- END fact:ip65_plate_inset_mm -->mm in from the sides | | Set `IP65_PLATE_T`, `IP65_PLATE_YD`, `IP65_PLATE_INSET`. An inset plate may push both busbars lower. Before drilling |
| ☐ | Electrical box door | Which side its hinges are on, mounted wide; does it open fully with the box in its place | Hinges not known. The box stands 13mm from the shelf-side lip; the shore charger's 120V cable runs down that lip, 44mm in front of the door's edge | | Hinged on the pinhole side, the door's free edge passes the shore charger's cable by about 1mm as drawn: lay the flat cable against the lip. Hinged on the shelf side, the lip stops it part open: turn the box over, or the door comes off. Before the box is drilled |
| ☐ | Battery switches (Blue Sea m-Series) | Thickness of the front flange at a screw hole; is the hole flat; how far the studs reach behind the panel | <!-- BEGIN fact:m6006_flange_t_mm -->12<!-- END fact:m6006_flange_t_mm -->mm; studs <!-- BEGIN fact:m6006_stud_reach_mm -->33<!-- END fact:m6006_stud_reach_mm -->mm behind the fascia's front | | Set `M6006_FLANGE_T`, `M6006_STUD_YD`. Flange under 8mm: 3/4in screws; over 14mm: 1-1/4in. Before drilling the fascia |
| ☐ | Cable glands | Body and nut, across and high, all three sizes | Sizes in `GLAND_SIZE` | | Set `GLAND_SIZE`; before drilling the box, recheck the nuts (the tightest are 0.8mm apart) and the 5mm between bodies that the pliers need |
| ☐ | Cooler outlet's cover (Leviton 5981-UCL) | **Before the power panel's face plate is cut:** outside size and depth; the holes it is held by | 137 × 141 × 78mm; on the outlet's own two screws, 83mm apart | | Set `PP_DUPLEX_COVER` and `PP_DUPLEX_COVER_D`; it must miss the shore inlet's cover (15mm) and the E-stop's button |
| ☐ | Cooler outlet's screws | Length of the two #6-32 screws that come with the outlet or its cover | Long enough for the travel plate: at least 19mm | | Shorter: buy two #6-32 × 1in |
| ☐ | Solar plugs and cable | Diameter and length of an MC4 plug; cable across its jacket | Plug Ø19 × 45mm; cable Ø6.9 | | Set `PV_PLUG_D`, `PV_PLUG_L`, `PV_CABLE_OD`. The plugs must clear the hood (90mm deep); the hood's Ø11 hole and its grommet must suit the cable |
| ☐ | Solar busbars (Blue Sea 2314) | On the bench with one ring end on every screw used: height with the cover on, hole spacing | 32mm high; holes 90.5mm apart; ring ends 0.7mm apart | | Set `PV_BUS_H`, `PV_BUS_MOUNT` before the face plate is drilled |
| ☐ | Solar charger (Victron 100/50) | Thickness of its feet, width of its slots; the slots' and terminals' places | Feet <!-- BEGIN fact:mppt_foot_t_mm -->3<!-- END fact:mppt_foot_t_mm -->mm; slots 8mm wide, 176 × 71.5mm apart | | Set `MPPT_FOOT_T`, `MPPT_SCREWS`, `MPPT_TERM_DX`. The #14 screw (Ø6.2, head Ø12.1) must pass a slot and its head must cover it; if not, a washer under the head |
| ☐ | Victron's answers on the solar charger | May it hang above a sealed lithium battery; is the 100mm below it measured from the charger or from the terminal cover | Yes; from the charger | | The manual says never directly above a battery, because of gas. A no, or 100mm from the cover: **No action set yet.** |
| ☐ | Solar charger's ground | Meter, charger off: ground screw to its aluminum sheet, and to the container | Under 1Ω both | | Scrape the sheet bare under the charger's feet |
| ☐ | Inverter's ground | Look for the screw lug on the end with the battery terminals. Meter, switch 3 off: lug to the inverter's case, and to the container | Lug there, under 1Ω both | | No lug: **No action set yet.** Over 1Ω: remake the end that reads high |
| ☐ | #14 screws in plywood | **Before the boards are drilled:** drill Ø4.4mm (11/64in) in an offcut of the 18mm plywood and drive one #14 × ¾in sheet-metal screw. Does the wood split, does the screw go right home, does it hold | Goes home, holds, no split | | Published sizes disagree: 5/32in (4.0mm) for a #14 [wood screw in hardwood](https://www.engineeringtoolbox.com/amp/wood-screws-holes-d_1519.html), 0.228in (5.8mm) for a sheet-metal screw in [resin-impregnated plywood](https://host.engineersedge.com/hardware/pilot_hole_sizes_in_plywood_15671.htm) (from a search result). Splits or won't go home: try 4.8mm, then 5.2mm. Turns without holding: 4.0mm. Then set `SMS14_PILOT_D` |
| ☐ | Battery contactor | Foot thickness; do M6 screws pass its holes | <!-- BEGIN fact:contactor_foot_t_mm -->6<!-- END fact:contactor_foot_t_mm -->mm; M6 | | Set `CONTACTOR_FOOT_T`. Holes too small for M6: **No action set yet.** |
| ☐ | E-stop buttons (McMaster 8382K265) | Which contacts close when pressed; the thickest wire a terminal takes, and whether it takes two; how far the locking lever stands over the hole's center | 1 push-to-make + 1 push-to-break; two 14 AWG wires on each interior terminal; lever <!-- BEGIN fact:estop_body_up_mm -->23.2<!-- END fact:estop_body_up_mm -->mm up | | Two wires don't fit: join them and take one to the terminal. Set `ESTOP_BODY_UP` |
| ☐ | Fan converters (Victron Orion-Tr 12/12-9) | **Before a fan is connected:** turn the voltage screw until a meter on the output reads 12.8V. Measure the mounting holes, the terminals' order and the light's place | 12.8V; holes 98 × 84mm apart, scaled off the maker's photo | | The fans' limit is 13.2V. Drill to the unit |
| ☐ | Lights on the electrical panel's units | On each unit, **before its hood is cut**: where every light sits, from the case's edges. Solar charger, both fan converters, inverter, shore charger | Solar charger: 32mm and 23mm in from the lower corner, 7mm apart. Converters: 12.6mm and 23.9mm. Inverter: 118 and 129mm from its terminal side, 65mm off the board. Shore charger: all behind the 132 × 185mm screen | | Set `MPPT_LED`, `FAN_CONV_LED`, `INV_LED_DX`, `INV_LED_YD`, then cut the hoods to suit. Trim the solar charger's hood to its rounded corner |
| ☐ | Heat at the hoods | After an hour of strong sun, and an hour of shore charging: thermometer on the solar charger's case beside its hood, and on the shore charger with and without its screen | Under 93°C at the tape; the shore charger no hotter with the screen | | **No action set yet.** |
| ☐ | Panel lights, dark | Everything running, room dark: look from where the film hangs, square, tilted and swung | No light shows | | Make the hood taller or deeper |
| ☐ | Fans on their converters (Orion OD172SAP-12HHB) | On the bench, before fitting: start each fan ten times on its own converter, from a stop; read the running current | Starts every time; 4.2A | | Orion gives no starting current; the converter gives 12.5A for 10 seconds. A fan that doesn't start: **No action set yet.** |
| ☐ | Fan switches (McMaster 8002K71) | With each converter live and its fan off the line: flip the switch ten times and read the converter's output each time | 12.8V when on, 0V when off, every time | | The converter's signal current is far below what the switch is rated for. One that misses: use a switch with gold-plated contacts |
| ☐ | Battery contactor's own wires | Length of the tail; do the red and black wires reach the 4-fuse block above it | About 400mm needed | | Too short: extend with 12 AWG wire inside the sleeve |
| ☐ | Fuse blocks on the backboard (Blue Sea 5005, 5045) | Thickness of the base at its screw holes | 10.5mm and 12.4mm | | Set `ANL_BASE_T`, `FUSE4_EAR_H`. Under 7.5mm: the 1in screws would come through the board, take 3/4in |
| ☐ | Battery posts and main fuse | Post height above or below the battery top; height of the fuse holder with its cap on | Level with the top; under the 18mm shelf slot | | Recheck the gap between the fuse and the shelf (5mm) and the slot over it |
| ☐ | Busbar flange | Thickness and hole diameter | <!-- BEGIN fact:busbar_flange_t_mm -->6.4<!-- END fact:busbar_flange_t_mm -->mm | | Set `BUSBAR_FLANGE_T`. Over 6.5mm: M5 × 20mm screws |
| ☐ | Relay socket | How far its face stands proud of the tab | <!-- BEGIN fact:relay_packer_n_n -->5<!-- END fact:relay_packer_n_n --> washers under each tab | | Set `RELAY_PACKER_N` |
| ☐ | Felt in the corner skins' channels (FELT-065) | **Before any channel is glued:** stick a hand's length of felt in an offcut of channel and slide an offcut of skin along it and in and out; then turn it upside down and shake it | Slides by hand; doesn't rattle or fall out | | Drags: use a 1mm felt. Loose: **No action set yet.** |
| ☐ | Chemistry shelf's cam latch (4955N11): its cam | Whether the longest cam goes on its square pointing the same way as the handle; the drawing shows them opposite | It goes on in four directions | | **Before the angle is cut.** It doesn't: turn the whole latch in its hole, so that the cam points down when the handle points up, and change manual steps 1.7.3 and 5.5.7 |
| ☐ | Chemistry shelf's cam latch (4955N11): its hole | Shape and size of the threaded body; the drawing doesn't show the hole completely | M16 body, 14.3mm across its flats | | **Before the angle is drilled.** Cut the hole to the real body, 0.2mm larger; set `CAM_LATCH` |
| ☐ | Grating clip | Crown thickness, hole size, outside length and width | <!-- BEGIN fact:walkway_clip_crown_t_mm -->3<!-- END fact:walkway_clip_crown_t_mm -->mm crown, Ø24 across | | Set `WALKWAY_CLIP_CROWN_T`; recheck the reach of the M6 × 40mm screw. At the right walkway’s corridor edge the film carriage passes 7.8mm beside two clips, the center section's (Yd 1276) and the far section's (Yd 1311): from its screw toward the corridor, neither may reach further than 18mm |
| ☐ | Pipe cover plate | **Before choosing its screws:** thickness at all four corners | 6.35mm (6.1 to 8.5mm may arrive) | | Over <!-- BEGIN fact:rwk_cover_t_max_mm -->7.2<!-- END fact:rwk_cover_t_max_mm -->mm: return it, the film carriage passes over its edge |
| ☐ | 45° elbows (Spears 417-005, 427-005) and 90° elbows | Outside diameter of every hub: all 19 of the 45° elbows and ten 90° ones | Ø27.8 | | Use the smallest under the cover. Up to Ø<!-- BEGIN fact:rwk_hub_free_mm -->27.9<!-- END fact:rwk_hub_free_mm -->: as it is. Up to Ø<!-- BEGIN fact:rwk_hub_max_mm -->29.4<!-- END fact:rwk_hub_max_mm -->: sand the top flat, at most <!-- BEGIN fact:rwk_hub_sand_mm -->1.5<!-- END fact:rwk_hub_sand_mm -->mm. Larger: exchange it ([Plumbing Report §7.1](plumbing-report.md#71-corridor-pinhole-wall-ribbon-under-the-right-walkway)) |
| ☐ | Grating and rubber at the pipe opening | Grating thickness, and the rubber strip’s, beside the opening | 25 + 3.2mm: the cover’s underside 28.2mm above the arm | | Change the rubber’s thickness to keep the 28.2mm. Lower: the cover presses on the elbows. Higher: it comes closer to the film carriage |
| ☐ | Pipe step over the walkway arm, dry | Pushed together, cover laid on its rubber | 0.3mm feeler passes over every elbow; lower pipes on the support bar | | Trim the plugs, sand the hubs. Do not glue until it passes |

---

## 5. Checkpoint 4: Both Ends Laid Out

Construction Phase 1 fixes both ends: the tote frame at the end wall, the pivot post and panel at the doors. Everything in
Phase 3 fits between them. Measure from what stands there, not from the drawings
([Construction Report §5](construction-report.md#5-phase-2-re-measure)).

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Tote frame, front uprights | Front face of both corridor uprights from the panel plane, top and bottom; plumb both ways | Bar face X<!-- BEGIN fact:ibc_front_bar_x_mm -->4666.65<!-- END fact:ibc_front_bar_x_mm -->mm; plumb within 2mm over the height | | Re-shim the feet for plumb. Off position: **No action set yet.** The right walkway’s arms, beams and grating wait |
| ☐ | Corridor width | Between the uprights, top, middle and bottom | <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm, +2 / −0mm | | Set `CORRIDOR_W` before cutting pipe or the center grating. Narrower: **No action set yet.** |
| ☐ | Front feet to the tray’s right end | Inboard edge of both front feet from the panel plane | <!-- BEGIN fact:ibc_foot_tray_gap_mm -->5<!-- END fact:ibc_foot_tray_gap_mm -->mm clear of the tray, which ends at X<!-- BEGIN fact:proc_tray_x_r_mm -->4,629<!-- END fact:proc_tray_x_r_mm -->mm | | The feet move with the frame. Less than <!-- BEGIN fact:ibc_foot_tray_gap_mm -->5<!-- END fact:ibc_foot_tray_gap_mm -->mm: **No action set yet.** |
| ☐ | Frame to the right film-rail line | From the front bars, at both walls, low and high | Rail line <!-- BEGIN fact:fp_rail_x_r_trim_mm -->25<!-- END fact:fp_rail_x_r_trim_mm -->mm inboard of X<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->mm | | Set `FP_RAIL_X_R_TRIM`; the right rails, wall seats and combined corner plates follow |
| ☐ | Pivot post | Center from the pinhole wall and from the panel plane, floor and top; plumb both ways | X<!-- BEGIN fact:pivot_x_mm -->175<!-- END fact:pivot_x_mm -->mm, <!-- BEGIN fact:pivot_yd_mm -->2,287<!-- END fact:pivot_yd_mm -->mm from the pinhole wall | | Plumb it at the roof bracket’s shims. Off position: set `PIVOT_X` and re-run the swing check before any left-end part is cut |
| ☐ | Panel closed | Seal gap all round; gap to the closed cargo doors | Seal squeezed evenly; frame 10mm or more off the leaves | | Shim the door frame ([Hinged Panel §7](hinged-panel-report.md#7-fixed-door-frame)) |
| ☐ | Panel swung for transport | Swing to the stop. Angle; nearest point to the doors, the header plate and the pinhole wall | <!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->°; <!-- BEGIN fact:swung_door_clearance_mm -->114<!-- END fact:swung_door_clearance_mm -->mm to the doors, <!-- BEGIN fact:swung_header_clearance_mm -->78<!-- END fact:swung_header_clearance_mm -->mm to the header plate | | Re-run the swing check with the measured post; the left walkway, left rails and tray wait |
| ☐ | Transport stays | Pin to pin, top and bottom, panel swung | Hinged Panel Sheet 17 | | Take it up on the turnbuckles. Beyond their range: **No action set yet.** |
| ☐ | Far-left flanges | Seat position and height, top and bottom, against the rail line | Rail line X<!-- BEGIN fact:rail_x_l_mm -->260<!-- END fact:rail_x_l_mm -->mm; rail centers Z<!-- BEGIN fact:fp_rail_zc_bot_mm -->270<!-- END fact:fp_rail_zc_bot_mm --> and Z<!-- BEGIN fact:fp_rail_zc_top_mm -->2,300<!-- END fact:fp_rail_zc_top_mm -->mm | | **No action set yet.** The flanges are already bolted to the wall |
| ☐ | Clear length between the two ends | Pivot floor plate to front feet, at the floor, along both walls | Tray X<!-- BEGIN fact:proc_tray_x_l_mm -->280<!-- END fact:proc_tray_x_l_mm -->–<!-- BEGIN fact:proc_tray_x_r_mm -->4,629<!-- END fact:proc_tray_x_r_mm -->mm | | Set the tray’s end positions before the sheets are bent. Shorter than the tray needs: **No action set yet.** |
| ☐ | Wall-to-wall width at each rail and at the right walkway | Flat to flat at the four rail heights and along both long beams | <!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm | | Cut each rail and each long beam to its own measured width |
| ☐ | Floor height over the tray | Level on a 500mm grid, from the pickup well | Shims rise <!-- BEGIN fact:proc_tray_shim_h_mm -->11<!-- END fact:proc_tray_shim_h_mm -->mm to the far rim; tray floor <!-- BEGIN fact:proc_tray_floor_z_low_mm -->20<!-- END fact:proc_tray_floor_z_low_mm -->mm up at the near rim | | Plane each shim to the measured floor so the tray falls to the near rim and lies level across ([Tray & Spray Bar §2.2](processing-tray-and-spray-bar.md#22-slope-support-tapered-hdpe-shim-strips)) |

**Waiting for this checkpoint:** the film-rail cuts, right wall seats and combined corner plates; the right walkway’s arms, beams and end
beams; the left walkway frame; all grating cuts; the tray sheets and shims; the spray beam and its pipe.

---

## 6. Checkpoint 5: Framing Complete

Before the electrical work and the photo system go in ([Construction Report §6](construction-report.md#6-phase-3-framing)).

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Deck level | All four walkways, and across each joint | Z<!-- BEGIN fact:walkway_h_mm -->140<!-- END fact:walkway_h_mm -->mm ±2mm | | **No action set yet.** The limit is in [Walkway §10.3](walkway-report.md#103-datums-tolerances) |
| ☐ | Top film rails: height and level | TL and TR at both walls | Centers Z<!-- BEGIN fact:fp_rail_zc_top_mm -->2,300<!-- END fact:fp_rail_zc_top_mm -->mm | | **No action set yet.** |
| ☐ | Top film rails: parallel and square | TL to TR at both walls; both diagonals | X<!-- BEGIN fact:rail_x_l_mm -->260<!-- END fact:rail_x_l_mm -->mm to <!-- BEGIN fact:fp_rail_x_r_trim_mm -->25<!-- END fact:fp_rail_x_r_trim_mm -->mm inboard of X<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->mm | | **No action set yet.** |
| ☐ | Image center, **before the wall hole is cut** (step 3.10) | The marked pinhole position against the two top rails and the seats already up for the bottom ones: BL’s far flange (step 1.9) and BR’s two corner plates (step 3.2). Across: halfway between the left and right rail lines, <!-- BEGIN fact:ph_rail_dx_mm -->2,182<!-- END fact:ph_rail_dx_mm -->mm from each. Up: <!-- BEGIN fact:ph_under_top_rail_mm -->1046.5<!-- END fact:ph_under_top_rail_mm -->mm below the top rails’ centers, <!-- BEGIN fact:ph_over_bot_seat_mm -->1021.5<!-- END fact:ph_over_bot_seat_mm -->mm above the bottom rails’ seats. Mark the BL near saddle on the pinhole wall at the same time: level with BL’s far seat, straight below TL | X<!-- BEGIN fact:pinhole_x_mm -->2,442<!-- END fact:pinhole_x_mm -->mm, Z<!-- BEGIN fact:ph_h_mm -->1253.5<!-- END fact:ph_h_mm -->mm | | **No action set yet.** Settle it before the wall hole is cut |
| ☐ | Tray fall | Water poured at the far rim; level across the width | Falls <!-- BEGIN fact:proc_tray_shim_h_mm -->11<!-- END fact:proc_tray_shim_h_mm -->mm to the near rim; level across | | Correct the shims before they are bonded ([Tray & Spray Bar §2.2](processing-tray-and-spray-bar.md#22-slope-support-tapered-hdpe-shim-strips)) |
| ☐ | Tray joins as weirs | Shims set but not bonded, laps bolted on 1mm spacers and taped underneath against leaks: pour 1 L at each end of the gutter and wait five minutes | No water stands behind either join; the end gutter shim is <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm higher than the middle one, ±0.3mm | | Plane the end shim’s last 60mm, or raise the end shims, until the gutter falls right to the lap’s edge ([Tray & Spray Bar §2.6](processing-tray-and-spray-bar.md#26-permanent-installation)) |

### 6.1 During Construction Phase 5

These rows measure parts that go in with the photo system ([Construction Report §8](construction-report.md#8-phase-5-photo-system)).

**After step 5.2, before the carriages go on:**

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Bottom film rails: height and level | BL and BR at both walls | Centers Z<!-- BEGIN fact:fp_rail_zc_bot_mm -->270<!-- END fact:fp_rail_zc_bot_mm -->mm | | **No action set yet.** |
| ☐ | Bottom film rails: parallel and square | BL to BR at both walls; both diagonals | X<!-- BEGIN fact:rail_x_l_mm -->260<!-- END fact:rail_x_l_mm -->mm to <!-- BEGIN fact:fp_rail_x_r_trim_mm -->25<!-- END fact:fp_rail_x_r_trim_mm -->mm inboard of X<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->mm | | **No action set yet.** |
| ☐ | Bottom rails true to the top ones | Plumb line from TL down to BL and from TR down to BR, at both walls | Straight below: the same X at all four | | **No action set yet.** Settle it before the carriages go on |
| ☐ | Image center, again | The pinhole against all four rails. Across: halfway between the left and right rail lines, <!-- BEGIN fact:ph_rail_dx_mm -->2,182<!-- END fact:ph_rail_dx_mm -->mm from each. Up: <!-- BEGIN fact:ph_under_top_rail_mm -->1046.5<!-- END fact:ph_under_top_rail_mm -->mm below the top rails’ centers, <!-- BEGIN fact:ph_over_bot_seat_mm -->1021.5<!-- END fact:ph_over_bot_seat_mm -->mm above the bottom rails’ seats | X<!-- BEGIN fact:pinhole_x_mm -->2,442<!-- END fact:pinhole_x_mm -->mm, Z<!-- BEGIN fact:ph_h_mm -->1253.5<!-- END fact:ph_h_mm -->mm | | The hole is cut, so correct it on the film side only: **no action set yet** |

**During step 5.3, with the film plane in:**

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Rack-back stops | Pinhole wall face to each of the four stops | <!-- BEGIN fact:fp_y_mm -->2,262<!-- END fact:fp_y_mm -->mm film-plane depth, equal at all four | | All off by the same amount: set `FP_Y`; the focal length and exposure tables follow. Unequal: **no action set yet** |
| ☐ | Rack-back stops: packing | At each of the four, the carriage plate on the stop at FP_Y: the space between the block's back and the steel at the wall, at both ends of the block | 7.9mm at BL, TL and BR, 1.6mm at TR | | File the 1/16in packer until the stack just slides in, then bond it. More space: a thicker packer. Never move the stop's face |

**After step 5.4, with the drum cage in:**

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Light-trap cage clearances | Cage bottom over the left walkway frame and tray rim, through the full swing | Cage bottom Z<!-- BEGIN fact:lt_cage_bot_mm -->140<!-- END fact:lt_cage_bot_mm -->mm | | Re-run the swing check with the measured heights |

**After step 5.7, with the spray bar in:**

| ☐ | Measure | Where and how | Drawn as | Measured | If it differs |
|:-:|---|---|---|---|---|
| ☐ | Tray drain against the spray bar | Spray bar on, P-04 running through its filters: watch the level in the tray for six minutes, and time 15 gal through the bar | The level settles; 15 gal in about 6 minutes | | Level keeps rising: clean the filters, or close BV-06 a little and wash longer. Another time: correct `SPRAY_FLOW_GPM` and the wash passes in the [Operating Manual §4.2](operating-manual.md) |
| ☐ | Spray beam clearance | Roll the beam end to end under all the walkway arms | Beam <!-- BEGIN fact:spray_beam_clr_mm -->15.35<!-- END fact:spray_beam_clr_mm -->mm off the tray floor; at least 5.1mm below the right walkway beams ([Walkway §4.1](walkway-report.md#41-the-cantilever-rectangle)) | | Recheck the beam arch (checkpoint 3) and the tray shims first. If both are right: **no action set yet** |

---

## 7. Checkpoint 6: Before the First Exposure

These checks are written up elsewhere. Do them there and tick them here.

| ☐ | Check | Procedure |
|:-:|---|---|
| ☐ | Bare container is light-tight | [Container Report §7.1](container-report.md#71-light-seal-inspection-and-remediation) |
| ☐ | Finished camera is light-tight, fans and cooler duct fitted | [Operating Manual §1.8](operating-manual.md#18-light-leak-inspection) |
| ☐ | Both fans together move at least 10 air changes per hour | Close the doors, fit the louver filters, run both fans. Tape a 200 × 200mm cardboard tunnel, 600mm long, over fan A’s room side and read an airspeed meter at nine points across its open end. The average must be at least 1.75 m/s: that is 147 CFM, 10 changes of the container’s 25 m³ ([Ventilation Report §7](ventilation-report.md)) |
| ☐ | Film plane travels through its full tilt and swing | [Operating Manual §1.9](operating-manual.md#19-film-plane-tilt-swing-and-focus) |
| ☐ | Rod-end boots clear the clevis screws | Swing the film plane slowly to 28° each way. At each corner, look at the rubber boot and the ends of the two M6 × 25mm screws beside it: 1.1mm between them as drawn. If a boot touches, note the angle and stay short of it until the screws are changed |
| ☐ | Safelight does not fog the coat | Coat a scrap of muslin, cover half, leave it 60 minutes under the safelight with the battery charging, wash it: both halves must look the same |
| ☐ | Heat during an exposure | Cooler and fans off, container closed for 40 minutes on a hot day: read the thermometer before and after: below 40°C. Hotter: run the cooler before going in |
| ☐ | Evaporative cooler has its own off switch | Look at the unit when it arrives: the exposure steps switch it off there. If it has none, unplug it at the power panel instead |
| ☐ | Totes fill and pumps, pipes and spray bar run without leaks | [Operating Manual §0.1](operating-manual.md#01-water-system) |
| ☐ | Electrician checks the 120V wiring: shore inlet to charger, and inverter to cooler outlet | Before either line is first switched on: cable and boxes against the local code, grounds, the solid wire in the two inlets' wells (their maker lists stranded wire), and that each GFCI trips ([Electrical §7.6](electrical-report.md#ac-safety)) |
| ☐ | Electrical commissioning, both E-stops included | [Electrical Safety §7](electrical-safety-report.md#7-commissioning-checks) |

---

## 8. How to Adjust

1. Write the measurement in the table, with the date.
2. Change the named constant in `src/generators/tbs_constants.py`.
3. Run `python3 src/generators/lint.py --cascade <CONSTANT>`. It lists every drawing and 3D model the constant reaches.
4. Regenerate all of them, and the values in the reports.
5. Run the clash checks: `check_interference.py`, `check_swing_sweep.py`, `check_film_plane_motion.py` and `check_spray_sweep.py` in
   `src/models/`. Re-run `walkway_load.py` if a bracket or span moved.
6. Update the parts list if a size, length or count changed.
7. Release the parts that were waiting.

---

## 9. See Also

- [Construction Report](construction-report.md): the build order these checkpoints sit between
- [Container Report §9](container-report.md#9-sourcing-containers-where-to-buy): choosing and inspecting a container
- [ISO 13920](https://www.iso.org/standard/23282.html): general tolerances for the welded frames
