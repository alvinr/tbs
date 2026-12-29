<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal tracker — NOT published (not registered in publish.sh). -->
# TODO & Actions — TBS-001

The **single record** of OUTSTANDING actions — open `[ ]` and in-progress `[~]` only.
Add new items as they arise; tick to `[x]` and delete once done (this file is pruned to
outstanding work, not a history log). Detailed sub-trackers are linked where the detail is extensive.

---

## 🧭 Working now — running list (read this first; update it every time we branch off)

Rule: a side issue found mid-task goes on this list as **parked**, then we return to the **active thread**.
Close an item here when it lands (commit hash), and move the next queued thread up.

**Active (2026-12-23)**
- [ ] **External pinhole shutter: design the plate + mechanism** (`aperture-dark-slide`; added 2026-12-26). Operating Manual §3.2 and §3.4 already work a sliding shutter from an exterior handle, with a closed stop, but nothing designs it: the only part is a $15 to $30 "dark slide / cap" with no size, and no drawing or model shows it. To settle: slide or flap; light seal on the corrugated outside face over the Ø150 wall cut; clear of the pinhole's field of view when open; opens without shaking the camera; positive open and closed stops; weather cover and lock; stays inside the shipping envelope or comes off for transport; whether it also covers a fitted lens. Then cascade: 3D builder (+ overview, construction), a 2D sheet, `parts.py` + costs, Pinhole Report §5, manual steps.
- [ ] **Far walkway: does it need to be deeper to hang the muslin?** (added 2026-12-28) It feels narrow. The deck is 300mm deep (`WALKWAY_W`, inner edge Yd2052), and with the film plane racked fully back its face is at Yd2262, so only about 210mm of deck is left to stand on (Operating Manual §2.2). To settle: how much deeper, and whether racking the film to another depth for hanging would do instead. A deeper deck touches the wall arms (the near side's 510mm widened arm is a starting point), the muslin-drop band and its two notches (Yd1902–2052), the spray-bar slit and reach, the open tray area, the grate cut plan and the weight.
- [ ] **Near walkway, left end: fill the gap between the left walkway and the near walkway?** (added 2026-12-28) The decks meet at X580, but the inside corner is open tray: about 440mm between the near deck (inner edge Yd310) and the drum-exit punch-out (starts Yd749, reaches X880), and on toward X1265, where the near deck widens to 500mm (Walkway Sheet 1). To settle: how much of that corner to fill. Any fill must lift out for transport (the panel swing sweeps it), clear the spray bar, and leave the tray reachable.
- [ ] **Proposal brochure:** review the draft's balance (artistic vs engineering); image 4 (systems view) on hold (draft: `generate_proposal_images.py … systems`). After a design change that shows in the 3D pictures, re-run that script by hand with fresh model exports: the cascade does not list it.
- [ ] **Muslin: wash-test one 90in bolt before buying the run** (`muslin`, Marshall Dry Goods, 18 × 15 yd at $74.25). Each 15 yd bolt must still give three 4,134mm pieces after two hot washes, so shrinkage under about 9% in length (`MUSLIN_SHRINK` assumes 7%; one supplier's similar cloth is listed at 11%). At two pieces a bolt the run needs 25 bolts (+$520). The listing showed 5 bolts in stock, shipping extra: ask about 18, or a longer roll.
- [ ] **Gum bichromate cost disagrees between reports:** the cost breakdown §10.3 (quoted in the Funding Proposal §5) says ~$103 a print; Process Comparison §1 says ~$52 for a single coat. Settle one basis for all the alternative processes.
- [ ] **Waste-water collection is TBC in the budget** (`costing.py` `WASTE_COLLECTION`; Funding Proposal Level 2 and the cost breakdown's per-deployment table). Get a licensed hauler's quote for one IBC-4 pickup, then price it and drop the "before waste collection" wording.
- [ ] **After `research` merges to main: update the proposal brochure.** That branch revises the 2D drawings and the 3D models. Re-export the models, re-run `generate_proposal_images.py`, re-check the chosen drawings and every figure caption in `docs/proposal-brochure.md`, then rebuild `--edition proposal`.
- [ ] **Fabrication drawings: one page per system** (added 2026-12-29; start after `research` merges to main). A *Fabrication Drawings* section in the Construction menu, with a page each for the film plane, hinged panel, light trap, IBC frame, walkway, tray and spray bar, shelves, ventilation, plumbing and electrical. Each page holds only what a shop needs to make the parts (black and white part sheets, weld and assembly sheets, cut list), in build order, so one page or PDF can be handed over. The reports keep the drawings that explain the design; their fabrication appendices (74 pictures) link to the new pages instead of repeating the sheets. `all-diagrams.md` stays as the index the gallery check in `lint.py` reads, moved to the Appendix menu. Check how the engineering brochure reads with the appendices moved. Do the IBC frame first and get it approved before the rest.
- [ ] Subject-composition diagrams (`generate_portrait_viz.py`): they label the rail span (4,389mm) as the active film plane; the image is 4,134 × 1,933mm, centered on `PH_X`. Fix and regenerate both PNGs.
- [ ] Light-trap build: dry-fit the drum channel over shell + holder flange + strip and test one rivet on an offcut before gluing.

**Owner sourcing — open**
- [ ] `tray-ss-sheet`: firm quote, 3 × 16 ga 2B **60 × 120in**, 316 or 304 whichever is cheaper (Online Metals 60 × 120in $438.25 so far; Metal Supermarkets 48 × 60in $482.49, Industrial Metal Supply 48 × 120in $585.65; True Steel quoting 72in). Plus the tray fab (pressed 6.4mm well, 24 seam holes, 7mm brake offset + rims with dog-ear corners, 2 gutter bridges; est. $500–900) — on the fab RFQ.
- [ ] Alternatives to the McMaster premiums: `panel-epdm-gasket` / `ll-wiper-seal` (8694K97), `dp8010-applicator` (7467A41), `bolt-m12x75` (91280A734), `ll-drum-lock-plunger` (97158A120).
- [ ] `ibc-outlet-cap` (CPP 2BC20N024) + `ibc-tote-1000l`: when buying the totes, confirm each has an outlet valve that shuts tight and ends in 2in NPS male (not buttress or BSPP); measure the cap at receipt, then model it.
- [ ] Compare the remaining Metal Supermarkets lines at Online Metals (~$1.3k: A36 flat bar, plate, 8 / 11 ga sheet, angle, 2 × 1-1/2 and 1-1/2 × 1-1/2 × 0.120in tube) — owner, or ≤5 page loads a day (bot check).
- [ ] Quote at Metal Supermarkets: `wall-seat-saddle-8mm` (5/16 × 24 × 22in A36), `wall-seat-saddle-10mm` (3/8 × 24 × 7in A36), `ibcf-wall-backing` (5/16 × 2-1/2in × 6 ft), `ibcf-front-rail` (3/4 × 1-1/2in, 1 ft), `ibcf-bar-packer` (1/4 × 2in, 2 ft).
- [ ] SKUs still blank: `conduit-support-clips` (cushioned zinc loop clamp, 1/2in ID), `cd-weld-stud-m5` / `cd-weld-stud-m4` (M5 × 16, M4 × 12 CD studs; book the stud-welder day), `acc-band-clamp` (#72 worm-drive, 2 used), `inverter-dc-protection` (BOJACK ANL-40 ASIN), `led-connectors` (Super Bright LEDs 8mm strip connector).
- [ ] File the 93625A400 (18-8 M12 nyloc) drawing to confirm the 12mm DIN 985 height.
- [ ] Bulk / galvanized options, only if wanted: galvanized M-clips (Fibergrate / US Plastic) vs the 36 stainless Fibergrate 710200 (2 × 25-pack, $325.98).
- [ ] At order: re-check Grainger 2EYP1 $12.20 (8 ft, pickup-only; 9 sticks); confirm the Clean Metal Primer quart's model no.; source ½ × 6in A36 3 ft (stay plates), 3/8 × 2½in A36 1 ft (stay eyes), 1.5 × 1.5 × 0.120in mild RHS 76in (handle stile).

**At receipt / fit-up (parts in hand)**
- [ ] Test-fit one CPP HMVMN20MM027 breather + 3185K117 locknut (thread quoted for BSP and NPS) before cutting the four bottle-top holes; confirm the sealing washer is included.
- [ ] Fibergrate 710200 clip: measure the crown thickness (`WALKWAY_CLIP_CROWN_T`, est. 3mm — the M6 × 40 reach asserts) and the hole size (no drawing published).
- [ ] Lifegard R441008 strainer: measure grille Ø / thickness and spigot OD + length, set `LG_R441008` (photo estimate Ø45 × 6mm grille, Ø21.3 × 19mm spigot); re-check the 3mm face gap in the pickup well.
- [ ] FM25W-KIT bracket (`filter-skid-frame`): measure span / ear height, set `FILTER_BRACKET_W` / `FILTER_EAR_H` / `FILTER_STANDOFF_H` (nominal 200 / 40 / 55).
- [ ] Pinhole inboard distance with the holder bolted up — the 24.5mm datum assumes the 3/32in gasket clamps ~15% (`PDH_GASKET_SET`); sets `PH_INBOARD`.
- [ ] Drum-lock plunger 97158A120: confirm the scaled collar Ø23 × 2 / neck Ø16 / knob length.
- [ ] Drum-end foam ring where it laps the H-mullion inner flanges (local compression ~45%).
- [ ] Spray beam arch: bench-accept on its two carriage stations, dry, manifold fitted — mid-span rise 1.5 ±1mm to a string line (check_spray_sweep margins assume the +1 limit).
- [ ] 90031A201 wood-screw finish (zinc?); 5708N17 louvre stud nuts included?
- [ ] KSM SS6001-2RS guide rollers (`fp-guide-bearing`): confirm 440C.
- [ ] Shore charger's factory lead gauge (the 7113K459 ring terminals assume 12–10 AWG).
- [ ] Skate guides: open any 98089A344 shim whose ID won't pass the Ø12 pin (12.2mm drill); check its 18mm OD doesn't rub the 6001 seal (turn to Ø16 if it does).
- [ ] Re-send the SketchUp models changed by the clash fixes (2026-12-24): `python3 src/models/resend_models.py --stale`.
- [ ] Measure on receipt: the spray feed tee body (DripDepot 14683, modeled Ø30 est.) sets how far the manifold bows off the beam (3mm).
- [ ] **Light-trap drawing/data errors (reported from `research`, each verified here 2026-12-24):**
  - [ ] Pull-handle stile corners stand 0.5mm into the curved shell.
  - [ ] Sheet 10: draws a corner post where the section has none (81mm; 30.2mm to the cage rail); ring screw heads 5.5mm inside the ring; M8 × 20 cap screws drawn 22.9mm long.
  - [ ] Lower stub: no sheet gives the M8 tap depth in its end face.
  - [ ] Sheet 6 circlip "~1.8mm past Ø75" has no source: the 90154A895 datasheet gives no OD.
  - [ ] Light-trap model steel scene: the tag test looks for "corner", the parts are "Corner skin", so the skins stay visible.
- [ ] **H-mullion slot fit.** The SGN-113 slot is 4.83mm for a nominal 3/16in (4.76mm) sheet: slide a housing HDPE offcut into a mullion before cutting the panels, and ease the edges if it binds.
- [ ] D-ring overall width (3028T31, drawing 2-9/16in vs brief 3-5/16in; modeled 84.1mm); uxcell axle-pin cotter hole ≤3.55mm from the tip; DIG 110B jet head size + pattern at the 24mm orifice height.
- [ ] Lighting relay + pull switches: drill each 6515N11 cover to the 6969N11 neck nut (thread not on the drawing); 3 cord grips 69915K47; the D → F jumper cut from the Syston 5703-50WH 18/4 roll (2 of 4 conductors).

## 📐 When the container arrives: measure and adjust

Everything drawn against an ASSUMED container dimension. Items 1–3 decide whether a container suits: measure them **before paying**. Measure the rest before cutting the part named. Change the constant, run `lint.py --cascade <CONSTANT>`, then regenerate and re-check what it lists.

- [ ] **1. Cargo doorway, clear height × width.** Sets `DOOR_OPENING_H/_W` (2,292 × 2,340 assumed; works down to about 2,250 high). If it differs: re-cut the frame stiles, threshold and header plate (Hinged Panel Sheet 19). Below about 2,250: the panel top and drum must come down, so look for another container.
- [ ] **2. Door header: how far out its inside face stands, and its wall thickness.** Checks `DOOR_HEADER_X_MAX` (at least 22.25mm outboard of the panel plane) and the 95105A207 rivet-nut grip (3.8–7.9mm wall). If the face is further in: shim or move the header plate. If the wall is thinner: change the rivet nut (95105A199 takes up to 3.8mm). Measure the top side rail's wall at the same visit: if both walls fall in one grip range (≤3.8mm → 95105A199, 3.8–7.9mm → 95105A207), buy that one M10 rivet nut as 2 × 10-packs and retire the other (approved 2026-12-21).
- [ ] **3. Rear corner posts: inboard edge; door sill: thickness and height.** No fixing goes into the posts, so their wall and section no longer matter. What still does: the post must stop by X0 (`DOOR_POST_X_MAX`), where the fixed boxes start, and leave the 2,340 doorway width (item 1). If it runs further in: notch the near and far boxes round it. The sill takes the 6 threshold screws (`DOOR_SILL_T` 4.5mm assumed; the 90822A536 tip drills 5.3mm at most): pre-drill a thicker one, and shim the threshold if the sill is not level with the floor.
- [ ] **4. Cargo-door inner face, doors closed.** Not flat (lock rods, keepers, hinges, seals). Checks `DOOR_FRAME_X0` (−40.4). At fit-up, set the fixed frame out from the real face, shim or notch so the seal face is flat and plumb, and keep 10mm to the closed leaves (construction 1.9, HP Sheet 19 note 7).
- [ ] **5. Top side rails, both walls: section, wall thickness, inner face, underside.** Sets `CONTAINER_TOP_RAIL`, `CONTAINER_TOP_RAIL_T`, `TOP_RAIL_YD0`, `TOP_RAIL_Z0` (60 × 60 × 3mm; inner face 30mm inboard of the wall; underside Z2328; all assumed). Measure at X≈175–335 and X≈4,550–4,700 on each wall, BEFORE:
  - welding the pivot roof bracket's ear to its cap: re-set the ear and shims (HP Sheet 18 Detail F); rivet nut 95105A199 up to 3.8mm wall, 95105A207 above;
  - cutting the **film-plane top rail ends**, saddles and far-left flanges (film-plane Sheets E8, F2 Detail K, F9, F10). The joints take an underside down to Z2317 (`FP_TOP_RAIL_Z_MIN`) and an inner face up to 31mm inboard of the wall (`FP_TOP_RAIL_IN_MAX`). Rail higher or further out: no change. Underside lower: cut `FP_JOINT_TOP_H` down with it, but not below 47mm (the rack-back stop's screws). Face further in: the cope can't follow it past the far keeper at FP_Y, so the rack-back stop has to move forward;
  - cutting the TL / TR **cross-slide stack**: see the hold below;
  - fixing the **ceiling cable trunk** to the near rail's inner face (Yd30, trunk Z2343–2383, screws at mid-face Z2358; `CEIL_TRUNK_*`) and confirming the filter heads clear its underside (`PWP_FILTER_RAIL_CLR`, 8mm) and the skid ply stops under it (`PWP_PANEL_H`).
- [ ] **6. Roof sheet: corrugation depth and thickness, and whether it lies on or between the rails.** Sets `CONTAINER_ROOF_CORR_DEPTH`, `CONTAINER_ROOF_SHEET_T` (20mm, 2mm). Checks the pivot roof bracket's ear top and the 50mm over the TR rail brake (`FP_RAIL_CEIL_CLR`).
- [ ] **7. Side-wall corrugation: rib pitch, depth, trough opening.** Sets `CONTAINER_CORRUGATION_DEPTH` (30mm, the maximum of the 25–30mm range) and `WALL_SLEEVE_L`; pitch 457mm nominal (not in ISO 668 or a US standard). Do this before ordering any wall fastener or plate. If the depth differs: cut every crush sleeve to the measured hollow (walkway WF6, IBC hangers, film-plane saddles and flanges, door-frame wall tabs, M16 stay anchors) and set the shim-washer count on the M12×75s (2 per bolt are in the BOM; the far-left flanges have none, so recheck their grip at 25mm). Find a flat for the two door-frame tabs between X62 and X162 (`DOOR_TAB_BOLT_X_RANGE`); if there is none, lengthen the tabs (`DOOR_TAB_L`). If the pitch differs: re-station the near / far walkway brackets, confirm each sleeve lands on a flat (the M16 sleeve is Ø34.9) and that the 100 / 120mm plates bridge the trough; re-run `walkway_load.py`; the cooler box's 2 wall bars (`EVAP_WALL_BAR_L` 350mm) must stay ≥ one pitch + one inner flat. Cooler box: find the corrugation phase behind X820–1170 and locate the 4 M8 taps over a recess, ≥40mm apart (Ventilation Sheet 5); if the depth differs, re-cut the inlet stub to end 2mm inside the outer crests (`EVAP_STUB_L`).
- [ ] **8. End-wall corrugation depth and the end-wall corner posts.** Sets `CONTAINER_END_CORRUGATION_DEPTH` (36mm) and `IBC_ENDWALL_SLEEVE_L`. The post must not occupy Yd 0–46, where the end-wall D-ring plates sit; if it does, move the plates inboard.
- [ ] **9. Interior height, floor to ceiling, and interior width, at both ends.** Sets `C_HGT` (2,388) and `C_WID` (2,362). If the height differs: the pivot post length, film top rails (`FP_RAIL_ZC_TOP`), IBC stack clearance (55mm) and drum headroom all follow. If the width differs: rail cut lengths and the focal length follow.
- [ ] **10. Floor cross-members, door-end sill, forklift pockets.** Sets the floor-anchor sub-plate sizes, the members they span and the TEK count (walkway §3.4a, IBC §5.1a; IBC 619 × 270 × 8 and walkway ~1,900 × 350 × 8 are representative). Survey the stations, then cut each plate and drill its TEK holes to the real steel (construction 1.8).
- [ ] **11. CD stud positions: the pinhole wall's inner-flat X phase and the roof flats over the pull switches.** Every wall cable clip and the riser's two upper fixings sit on CD-welded studs on an inner flat (`CONTAINER_CORR_*`, 278mm pitch assumed); mark the flats along X 380–2240 (Fan B drop, AC line, loop, riser) and shift each drop or clip onto one. The two pull-switch boxes (X1150–1250, Yd89–141, `PULL_SW_X/_YD`) need a roof flat under each ear pair: measure the roof corrugation over X1150–1250 and nudge `PULL_SW_X` if a trough falls there. Before the stud-welding day (electrical §6 fixings).

- [ ] **Film-plane top corners vs the top side rail, racked fully back — DECIDED 2026-12-21: measure first (item 5), and do not cut the top cross-slide stacks or the two top carriage plates until then.** At FP_Y the TL and TR X carriages and hangers reach Yd 2348.8 at up to Z2361, 17mm past the assumed rail face (Yd 2332) and 33mm above its underside; the carriage plate's top corner reaches 3mm past it and the far keeper passes about 2mm off its corner. The two top corners would stop about 17mm short of FP_Y. If the measured rail is as assumed, choose: (b) move the rack-back stop forward about 22mm (focal length 2,237.5 → about 2,215mm, −1%); (c) lower the top cross-slide stack about 40mm and notch the two carriage plates, keeping FP_Y.

**EP parts, on arrival (2026-12-21)** — measure before drilling the IP65 back plate or fixing the relays:
- [ ] **Gratury IP65 box back plate:** does it have one, its thickness, inset from the walls and standoff off the box back. Sets `IP65_PLATE_YD/_T/_INSET` (25 / 2 / 5mm assumed). The (+) busbar's top edge (Z1354.25) reaches the box's outer top (Z1355), so a real inset plate may force both bars, and the cables that land on them, lower.
- [ ] **Busbar flange thickness and mounting-hole Ø** (2301 + 2303; the drawings scale ~6.4mm and Ø5.6). Sets `BUSBAR_FLANGE_T`. M5×16 fits up to 6.5mm (2 threads past the nyloc); thicker → M5×20, if the plate standoff leaves room behind it.
- [ ] **Relay socket offset:** how far the 8228K14 socket face stands proud of the 9672K112's tab face (~5mm from the datasheets). Sets `RELAY_PACKER_N` (5 M5 washers under each tab).
- [ ] **Power-panel valley closures:** cut the 3mm closures to the measured corrugation profile (item 7) at the panel's position (X1250–1590); the phase there sets how many valleys the flange's top and bottom runs bridge, and whether either side flange lands off a crest.

**Other parts drawn into the assumed top side rails (Yd 0–30 / 2332+, above Z2328)** — the ends of the top tote straps on both walls (Yd 25 and Yd 2337 at Z2334, about 5mm in; the triangle-band corners at the cage edge, flagged by `check_interference.py` rail pass).

**Quotes that wait for the container** (its measurements set some of the parts)
- [ ] **Fab RFQ — one package** (owner 2026-12-23; deferred 2026-12-24 until the container is purchased): all 37 local-fab lots + machining, powder coat (one flat-black batch; confirm the IBC subassemblies fit the oven, else paint the frame), anodize and waterjet to 2–3 shops together (~$3.6k low–high spread). Includes every `*-fabrication` line (`tray-fabrication`, `ll-fabrication`, `ibcf-fabrication`, `sp-door-fab`), the film-plane fab (skate carriage, cross-slides, cam clamp), `sp-pivot-post` collar, `pdh-waterjet` + `wall-frame-adapter-fab`, the skate guide-bracket + lip fab, waterjet of the 2 drum caps (Ø749 from the 5/16in plates) + the 2 Ø240 mount discs (from the 1/2 × 12 × 24in plate), and the **drum hub stubs** (`ll-stub-shafts`, light-trap Sheets 5–6: upper one-piece turned 1045 Ø127 → Ø75 h6 seat + Ø116 flange, 6× M8 on Ø95.5, DIN 471 groove, M10 tapped end; lower plain Ø75 h6 × 34.65 with Ø30 spigot, 4× M8 tapped end face, 2× DIN 471 grooves).

## 📏 Measure a supplied IBC tote (after purchase)

Neither the Schütz datasheet nor ULINE H-3886 publishes these; replace the placeholders and re-check every tote-relative pipe and clearance:
- [ ] Pallet height (`IBC_PALLET_H`, 150mm worst case), bottle-top height (`IBC_BOTTLE_TOP_Z`), bottle footprint / inset (`IBC_BOTTLE_L/W`), cage tube Ø / grid pitch / top-rail height (`IBC_CAGE_*`).
- [ ] Top cap position, neck and cap height (`IBC_CAP_*`), and the cap-to-upper-pallet gap on the bottom tier (`IBC_STACK_CAP_CLEAR`, 50mm placeholder) — the breather head stands 39.8mm proud.
- [ ] Outlet: type, size and thread (spec says 2in NPS male), CL height (`IBC_VALVE_Z` 140mm is the Schütz figure), recess and fitting (`IBC_OUTLET_*`).
- [ ] IBC sub-dimensions in general: the Graf 874720 sketch gives only L/B/H, Ø150 fill and Ø48 outlet (its details aren't to scale).

## 🗂️ Priority index (working order — update as items close)

**P3 — Parts + sourcing (desk work)**
- [ ] Phone/quote items, DEFERRED until ordering: Belleville Springs S1892045 × 4 (`fp-tr-brake-springs`, quote requested 2026-12-19); ECMDI 8in gasketed coupling + end cap (351924A family); Lenox Laser pinhole carriers (`pdh-pinhole-discs`, SS-3/8-DISC Ø2.15 / Ø1.5 / Ø3.0); SK Grimes lens-board drilling.
- [~] SKUs (2026-12-11): 31 candidate SKUs from search listings (tools, safety, door hardware, paint, flashing, clips, fasteners) — confirm on vendor pages at order. Still open: `print-funnel-rod` (not found), `print-consumables-restock`, interior matte-black latex; over-budget candidates: roller tray ~$19 vs $5, extinguisher $52 vs $40, edge sealer $26 vs $10, foam brushes 24-case $27.
- [ ] Supplier consolidation leftovers: `ground-wire-4awg` AutomationDirect MTW4GYL-1 → Waytek; `walkway-grp-sealant` Fibergrate edge-seal kit → American Grating.
- [ ] Small adds: camlock dust-cap retaining chain (uncosted) · the offcut shim blocks (40 × 40mm, 18mm ply; cut-to-depth for wider standoffs) on `plywood-cut-sheets.md`.

**P4 — Design explorations (start only on request)**
- [~] Cooler inlet (2026-12-08): two-turn light-trap baffle box on the pinhole wall's inside face (Ventilation Sheet 5, em.cooler_inlet()) + gasketed push-in coupling + end cap; clears the 56° swing; wall fixing drawn 2026-12-21.
  - [ ] Firm the 8in gasketed coupling + end cap SKUs/prices (ECMDI 351924A family). With the coupling in hand, confirm it seats in the Ø8in stub, and the stub's real OD against the Ø210 wall hole (`EVAP_WALL_HOLE_D`; may need ~216 for the bead) before the hole is cut.
  - [ ] Flex duct: F6IFD8X300 (silver jacket) is indoor-only; ThermoHose 1399 (outdoor, UV) is the candidate — confirm it is opaque in sun.
  - [ ] Commissioning light test: cooler running in sun, duct plugged in, cyanotype strip at the box outlet in the closed container for a session — expect no exposure.
- [ ] **Solar array ground frame** (`solar-mount-frame`; to revisit, reported from `research` 2026-12-26): the part's "ground base" has no sizes, the drawn posts run 20 to 35mm into the panels, and nothing holds the panels down in wind (about 25kg of lift per panel in a 45mph gust). Proposal on file: the three Renogy tilt kits on two 8 ft aluminum angles with six 50 lb sandbags; see decision 104 in `docs/build123d-decisions.md` on the `research` branch. If adopted: parts, costs, Electrical drawings + model, and a manual step for the bags and wind limit.
- [ ] Optional: ask Aurora for a stainless high-misalignment rod end (HXAM is ±20° — too little) to replace the zinc 6960T25.
- [ ] Optional: louvres (McMaster 5708N17) — re-check the through-flow with the mesh filter's pressure drop (≥10 ACH, ventilation-report §7).

**Deferred (needs parts / container / build):** BV-01 / BV-03 positive fixing — they rest on their ply riser blocks held only by the riser clips (the SMC 250 bracket doesn't fit; a stainless two-hole strap over each body if needed; decide at construction) · container measurements (above) · tote measurements (above) · physical validation tests (below) · firm-at-build prices · blueprint leftovers (below)

---

## 📑 Parts spec sheets + real dimensions

- [ ] **Audit every purchasable part for a spec sheet:** list each `parts.py` part with no manufacturer datasheet or dimensioned drawing in `eng-specs/` (or a cited public page with dimensions), what is missing (overall dims, thread/port positions, weight) and where it might come from. The parts drawn in 3D are complete (purchased-part gaps 0, 2026-12-23).
- [ ] **Full-pack pricing scan:** the named examples are whole-pack now (e.g. `bolt-m4x12`, `bolt-m6-tray`); a full scan for per-unit lines of a pack used by one system (price written as `price / N` with qty < N) remains.
- [ ] **Placeholders still open:** the group B electrical / ventilation / water parts drawn at estimated size.
- [ ] **Impact analysis — real dimensions in 2D + 3D:** for each part whose modeled size is a placeholder or estimate, find every model (`dependencies.yml` / `lint.py --cascade`) and 2D sheet that draws it and what moves when the real dimensions go in (clearances, pipe routes, clip positions, cut sheets). Rank by risk (anything near the film-plane envelope or the corridor mouth first).

## 📦 Shipping envelope (2026-11-24)

- [ ] Explore bringing every externally mounted component inside the container envelope, so the container ships at standard ISO dimensions. Past the envelope in transport (audit 2026-12-08, ISO 6058 × 2438 × 2591): the EP box + its interfaces (+24 to +69mm, near wall). Parked by decision (2026-12-08): ~34 exterior wall backing plates + bolt heads (+8 to +20mm), the transport-stay outside plate (+14 to +20mm), the Fan A grille (+5mm) and the cooler duct stub (+7mm). Deployed-only (fine): light-trap bay/drum/cage, Fan B, cooler + flex duct, solar array.

## 🏷️ parts.py — layout ZONE tag + zone filter on the BOM page (2026-11-18)

- [ ] **Add a `zone` field to the `Part` dataclass** (`left` / `pinhole-wall` / `optical` / `right` / `exterior`, plus a neutral value for container-wide / fastener-stock items), populated per part and reconciled against the `equipment-layout-report.md` §1 zone table.
- [ ] **Add a zone filter to the Master Shopping List page** — the same mechanism as the `?system=…` deep-link + chip bar (`scripts/publish.sh` tablesort JS); bump the JS `?v=`.
- [ ] Decide whether the by-type BOM gains a **Zone** column.

## 🛠 Tooling / infra

- [ ] **SketchUp Author metadata:** set Author on all 11 `.skp` from the generators (where name/description are stamped on `--send`); check SketchUp persists it across save → reopen first (name/description do not).
- [ ] **Generated `.rb` leftovers:** `src/models/archive/right-cantilever-study.rb` is still tracked (a frozen study with no generator) — delete it (git keeps it) or keep it as an archived record; consider writing the regenerated `src/models/*.rb` to a temp area instead of the repo tree.
- [ ] **Fastener catalog follow-ups:** 2D sections still draw most fastener heads/nuts from their own constants (only the tray seam section reads the catalog) — convert as each sheet is next edited; rivet nuts, weld nuts, tee-nuts, CD studs and P-clip screws are drawn from their own constants, not the catalog (95105A207, the CD studs and nuts have no drawing on file).
- [ ] **Overview orphan:** `shelf` is the one allowlisted overview builder with no sub-model home — move it if a context/furniture owner is created (the aggregation ratchet flags the stale entry).
- [~] **Solid-joint seam audit (3D readability):** `check_interference.py --solids` lists same-color solid interpenetrations (`weld` / `BUTT?`). Remaining: the RWk long-beam ends poke ~8mm into the 8mm wall-cleat back-plates — inset each by the plate thickness so it butts; a sanction list for the by-design ones (filter cap↔port ×6 molded, bar↔D-ring holder, the welded L-cleats). Run against overview for the full list.
- [~] **Pipe-through-surface seam audit (3D readability):** `check_interference.py --pipes` finds 13 pipes crossing a panel/wall/plate's full thickness (pump-mount ply shirt, rear panel, drain-riser spine, tray floor). Fix each: a collar/grommet ring at the face, or split the pipe so each side butts.

## ⏳ Light-trap parts — optimize later (2026-08-24)

- [~] **Brush + holder — KEEP AS-IS for now** ("drive to completed blueprints, optimize cost later"). Candidate later: Grainger 18A417 brush + 18A320 holder (1/8in backing, 19mm trim; 10-packs only, $270 + $259 for 4 — a by-the-foot source would cut it). If adopted, re-spec to 1/8in backing / 19mm trim → Sheets 4/6/7/10.
- [~] **Edge channel — KEEP AS-IS for now.** `ll-edge-channel` stays est.; candidate McMaster 9001K723 (6063 Al, 3/64in wall, $18.18 / 8 ft) + 8 L-clips to source.

## ⚡ Parts firm-up — by when actionable

**On build**
- [ ] **Ferric ammonium oxalate — chemistry sourcing lever** ($4,026, the biggest single line; plus `ferri-rich` $582): bulk / cheaper supplier, or trim the *rich* coat tier. Run at order time, then cascade `parts.py` → `costing.py`.
- [ ] **Walkway grating:** American Grating primary (~$830 list, banded $830–$1,050); get the firm cut quote + SoCal freight. McNichols firm shipped fallback: 2× 48 × 144in, $2,049.98 shipped (2026-07-24) — its 4 × 12 ft sheet would re-nest the cut plan.
- [ ] **Container** — `container-20ft` (±$1,500) + `container-delivery` (±$500), firm at purchase.
- [ ] **Film-plane U-joints (`fp-ujoint`):** Belden SSNBUJ750x3/8KB (Grainger 41D816), $252.13 × 4 + 8× 3/32 × 3/64 SS keys (`fp-ujoint-key`) + keyseat the 3/8in stubs. Confirm the set-screw torque spec with Belden/Grainger (datasheet gives static breaking 95 in-lb only).

## Blueprint leftovers

- [ ] **Right-walkway wall-cleat blank:** `_rwk_wall_cleat` (plate 90 × 8, shelf 90 × 55 × 10) is a model-local literal — promote to `WALKWAY_CLEAT_*` if the cleat gets its own 1:1 cut sheet.
- [ ] **Fastener BOM gaps:** M4 grubs, M4 cam-mounts, M12 pivot anchors / hinge brackets — each blocked on a length; itemize per the owning sheet.
- [ ] Optional: revisit the BV-05 −150 nudge + the ACC-02 → BV-05 hump-over now the sump suction no longer crosses the pinhole-wall face.

## Scheduled

- [ ] **Source the genuinely-open parts rows** — `build_parts_worklist.py` → fill `parts-worklist.csv` (gitignored, temporary) → `apply_parts_csv.py` → `parts.py --inject` + `costing.py --inject` + `lint.py`. The bare price-verify sweep is deferred to near-fabrication (`build_parts_worklist.py --all`, ~113 rows, at the owner's cadence from logged-in supplier sessions).

## Physical validation tests (after parts are on hand)

Cheap physical checks once the materials, parts or bath are in hand. Nothing downstream is finalized until they pass.
- [ ] Jet wet footprint: coverage counts one pitch per jet, but a 90° cone from the 18mm orifice wets only ~36mm — confirm the 110B's real pattern at the bench (stripes between jets?).
- [ ] **After the first transport:** bottom-lip contact if the roll couple reverses (transport shock) is 438 MPa vs ~461 MPa yield onset (margin 1.05) — watch for lip marking.
- [ ] **Muslin magnet pull test** (film-clamp-mechanism-report §3.3) — with the first 5819K127 magnets and a length of 1086N12 receptive sheet: bond a 2in strip to an ACM offcut, lay one layer of muslin over it, pull each magnet straight off with a spring scale, dry and wetted. Pass = every reading ≥7 N (1.6 lbf). Wide margin → also test the 32mm 5819K118; fail → stronger magnet or a steel receiver strip (Total Element 43mm N52 is the backup).
- [ ] **UHMW pad coupon soak** — soak a scrap ~24 h in the real bath; check for swelling, softening, discoloration and mass change (potassium ferricyanide compatibility is only inferred). Fallback: acetal copolymer (POM-C) pads.
- [ ] **Muslin soak test** — dimensional stability when wet, adhesion to the ACM backing, and whether it holds under the perimeter magnets (same bath, same session as the UHMW test).

## Before the first deployment (after the build, once the real system has run)

- [ ] **T5 — wash-water check** ([Sensitizer Trials §4.5](sensitizer-trials.md); Operating Manual §5.4) — after a full wash, sample the totes and send them to an accredited lab for the five analyses (fish bioassay, total and free cyanide, ammonia as nitrogen, Title 22 metals, pH). The cyanide and ammonia results go on the hauler's waste profile. A bench run on washed muslin can preview it (optional).
- [ ] **Lab quotes for T5** from a California ELAP-accredited lab; confirm each analysis's sample volume; add the cost to `costing.py`.
