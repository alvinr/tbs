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

**Side batch — spray-bar review fixes (2026-12-16, rides the same cascade)**
- [ ] Jet wet footprint: coverage counts one pitch per jet, but a 90° cone from the 18mm orifice wets only ~36mm — confirm the 110B's real pattern at the bench (stripes between jets?)

**Open — system 2 pile-2 decisions (2026-12-19)**


- [ ] File the 93625A400 (18-8 M12 nyloc) drawing to confirm the 12mm DIN 985 height. (Pivot floor bolts 91280A722 + weld nut 93337A700 sourced 2026-12-20; the weld nut's 1.4mm pilot needs the sub-plate holes drilled Ø14.8.)


**Open — systems 4–6 decisions (2026-12-20 blueprint pass)**
- [ ] Skate guides: quote the guide-bracket + lip fab. At assembly: open any 98089A344 shim whose ID won't pass the Ø12 pin (12.2mm drill), and check its 18mm OD doesn't rub the 6001 seal (turn to Ø16 if it does).
- [ ] Bottom-lip contact if the roll couple reverses (transport shock) is 438 MPa vs ~461 MPa yield onset (margin 1.05) — watch for lip marking after the first transport.
- [ ] Optional single-sourcing: SAFE_XS safelight X positions (3D only, sheets repeat them); FP lift-out dowel offset 9mm (F2, F9 View D, 3D x + 9); alternate pinholes Ø1.5 / Ø3.0 constants.

**Open — screws consolidation follow-ups (2026-12-21)**
- [ ] Ceiling fixings (2026-12-21): verify the new SKUs — cushioned zinc loop clamp 1/2in ID (conduit-support-clips), M5 × 16 + M4 × 12 CD weld studs, M5 serrated flange nuts, M4 zinc nuts + washers — and book the CD stud-welder day. Seven cable P-clips drawn on the PV / E-stop runs past the power panel (Yd 32–70) and several on the EP backboard runs (Yd 32–49) stand 20–60mm off their backing: re-route those runs onto the surface or add standoffs.
- [x] Toggle-clamp seat ledge left uncut at 1½in → M4 tap edge 2.1D (8ace6737e).
- [x] Pinhole-wall flush backs (cd4dd2479): filter M6×50 + counterbored tee-nuts, P-04 #8 × 1in, shelf hinge M6×16, cleat M8×16.
- [x] Shelf cleat M8×16: two 91166A270 washers under each head → tip ≥0.74mm inside the plate at worst case, 0.8d engaged (b6d15eb6a).
- [ ] SV-02 / DV-02 / accumulator M6×25 panel screws go through bracket + 18mm ply into back tee-nuts: if any sit on the skid ply, check their tips (~4mm proud?).
- [ ] At order: confirm part numbers + prices for the four new short-screw SKUs (M6×50 zinc pan, #8 × 1in zinc FH wood, M6×16 18-8 hex, M8×16 8.8 zinc hex — estimates).
- [x] Film-plane 3D ACM on the image side of the frame leg, matching F8/E9 (34a04f8a3). Purchased-part gaps 6 → 2 (d9b3833a5); left: datasheet PDFs for spray-al-plate (6061-T6 3/16in sheet) and mppt-100-50 (Victron SmartSolar 100/50).

**Open — systems 2–3 blueprint follow-ups (2026-12-21)**
- [x] IBC frame Sheets 4 and 7 split → Sheets 4 (bar ends), 7 (cut list), 8 (lash rings + corridor brackets, new), 9 (datums, tolerances, W1, fab notes, new); 0 label findings (2e59fadcb).
- [x] Support detail Sheet 3 (new): all 44 P-clip screw holes ordinate-dimensioned from each board's datum, from support_board_specs (64637ec48).
- [x] Support-board P-clip screw edge distances (998686144 + the corridor patch, lands with the water / construction / overview / ibc-stack re-send): every clip screw is now ≥ SB_CLIP_SCREW_EDGE_MIN (19mm) from its board's edges and windows, checked in support_board_specs. Far-upper draw IBC-1 clip flipped (+X, 51.6mm; it shares one shim block with the fill IBC-1 clip beside it); the far-upper board stands to Z2210 so the two X1 crossing clips sit 21.5mm under its top (the crossing itself unchanged); near-lower BV-14 upper clip slid 4mm down (Z1061, 19mm under the top).
- [x] Far-lower slit clips (P-01 → ACC-01 drop, Z500 / Z700): removed — no P-clip can get edge distance beside the 34mm slit (the screw is fixed 22.2mm off the pipe CL); the 394mm drop is held by its P-01 OUT and ACC-01 IN elbows, under the 500mm unsupported-span limit (2026-12-22).
- [ ] Solids inside a plywood backing — first run of the new check_interference ply pass (2026-12-22, offline; re-check against the live report after the next --write, where notches/windows clear):
  - [x] Pinhole-wall ply: filters F1–F3 inside the backing face — Option A built (25mm standoff + 9mm ear, PWP_FILTER_YD derived = 147; ACC-02 lane follows; sump pickup decoupled onto PROC_TRAY_PICKUP_YD).
  - [x] Corridor rear panel: bottom now ON the back bottom frame rail (CPANEL_Z0 = sub-plate + foot plate + 2in RHS = Z71.4; cut 2,140 → 2,120); the drain-riser upper spine starts at the panel's back face (SPINE_X0 = X5141), not through it.
  - [x] Rear-panel brackets vs the lower spine: the spine starts just behind the brackets' upstands (X5146.8) and its two cleats (bridging to the panel) moved clear of the bracket heights (lower cleat Z350 → 295).
  - [x] Near support board: bottom edge notched round the IBC-3 draw tee (SB_NEAR_TEE_NOTCH, X4800–4870 × Z270–325).
- [x] Tray mass derived from the 3-panel pan: 124 kg empty / 181 kg operating (was typed 114 / 171); dry 3,629 kg, loaded 5,429 kg (09929eda8).
- [x] Walkway + IBC plates to imperial stock (7a5a677ff): SFs unchanged, GRP ears unchanged (grate wall gap held at 10mm).
- [x] Remaining IBC plates to imperial (be8b7fab1): hanger 3/16in, wall + end-wall backing 5/16in, BR rail + beam seats ½in (grown downward; rail datum unchanged); L-cleat 65mm. None had a spec sheet (mm-quoted estimates, cut from plate).
- [x] Near 4 widened bracket vs the plywood lip / EP backing: offline-only artifact — the live construction report (7764fa8d9) shows 0 parts inside a walkway cantilever.

**Open — sourcing follow-ups**
- [ ] Sourcing after the one-part split: confirm `inverter-dc-protection` (BOJACK ANL-40 ASIN), `led-connectors` (Super Bright LEDs 8mm strip connector SKU), `cd-stud-nut-m4` + `cd-stud-washer-m4` (zinc M4 packs); check whether `led-channel` (981ASL) includes its diffuser and whether `sp-stay-jam-nut` (2995T902) covers both thread hands; decide whether `switch-loop-jumper` can be cut from the 18/4 roll instead of a 50 ft 18/2 roll.
- [ ] Quote the imperial re-specs at Metal Supermarkets (2026-12-22): `wall-seat-saddle-8mm` (now 5/16 × 24 × 22in A36 plate), `wall-seat-saddle-10mm` (now 3/8 × 24 × 7in A36), `ibcf-wall-backing` (5/16 × 2-1/2in × 6 ft A36 bar) — order lines in each row's dims.
- [x] `ibcf-endwall-plate` re-quoted: Metal Supermarkets 1 × 1-1/2in × 3 ft $116.93 (2026-12-22).
- [ ] Quote `ibcf-front-rail` (3/4 × 1-1/2in A36, 1 ft) and `ibcf-bar-packer` (1/4 × 2in A36, 2 ft) at Metal Supermarkets (est. $20–40 / $10–20).
- [ ] Re-check `bolt-m12x100` (McMaster 91280A770, 10-pack): $18.64 is the 2026-08 price.
- [ ] Pinhole holder sourcing: plate stock + gasket firm 2026-12-22 (`pdh-plate-stock` $105.21, `pdh-ring-stock` $100.31, `wall-frame-adapter` $71.76, `pdh-gasket` McMaster 1370N342 $9.23); still to quote the waterjet job (`pdh-waterjet`) and `wall-frame-adapter-fab` (cut + tap + weld).
- [ ] At fit-up: measure the pinhole's inboard distance with the holder bolted up — the 24.5mm datum assumes the 3/32in gasket clamps ~15% (`PDH_GASKET_SET`); a few tenths either way is optically irrelevant but sets `PH_INBOARD`.
- [x] Filter standoff blocks: ONE 18mm ply offcut (FILTER_STANDOFF_T = EQPANEL_T; the standoff only sets the sump-wrench gap) — filter center Yd147 → 140, wrench gap 37 → 30mm, M6 × 50 → × 45 (tip 1.8mm inside the ply back, 10.3mm in the tee-nut) (2026-12-22).
- [ ] FM25W-KIT bracket (filter-skid-frame): no published drawing — measure the bracket span / ear height at receipt and set FILTER_BRACKET_W / FILTER_EAR_H / FILTER_STANDOFF_H (nominal 200 / 40 / 55).
- [ ] Quote the ¼ × 4in A36 flat bar, 9 ft (door-header-plate + the 2 wall tabs; Metal Supermarkets, est. $50–90).
- [ ] At receipt: 90031A201 wood-screw finish (zinc?), 5708N17 louvre stud nuts included?
- [ ] At fit-up: check the drum-end foam ring where it laps the H-mullion inner flanges (local compression ~45%; the original 100° arcs lap the same way).
- [ ] Drum-lock plunger 97158A120: confirm the scaled collar Ø23 × 2 / neck Ø16 / knob length at receipt (block 8910K838 = drawing 8910K839, confirmed).
- [ ] Tray pickup may draw air: the Boshart foot valve stands upright (Ø32 × 85.6mm, 50.8mm screen from ~Z5), but once the tray drains the water stands only to the gutter floor (~Z7.9) and the 6.4mm well — most of the screen is in air at the end of every drain. Pre-existing (the old well was ~1mm). Decide: a low-profile bottom-draw pickup (strainer plate in the well) vs accepting P-04 losing prime at the end of the drain. Current part: tray-foot-valve, US Plastic Corp 20155 (Boshart 17FVSS-050), $23.77 — owner looking for an alternative (2026-12-20). Waterra SS-13 checked 2026-12-20 — rejected (0.5 gpm inertial-pump valve, threads into 3/8 × 1/2in tubing, no strainer). P-04 is a self-priming diaphragm pump with integral checks, so the pickup needs only a ≥3.5 GPM low-profile strainer at the well floor, no foot valve.
- [ ] Tray pan sheet — OUTSTANDING (Metal Supermarkets site down, 2026-12-20): quote 3 × 304 16 ga 2B 72 × 120in sheets (est. $350–490 each; confirm a 72in-wide 16 ga 304 sheet is stocked) and the fab (pressed 6.4mm well, 24 seam holes, 7mm brake offset + rims with dog-ear corners, 2 gutter bridges; est. $500–900).
- [ ] Spray beam arch: bench-accept at receipt — on its two carriage stations, dry, manifold fitted, mid-span rise 1.5 ±1mm to a string line (check_spray_sweep.py margins assume the +1 limit).

**Active thread — manufacturing-ready blueprint pass** (order confirmed 2026-12-16)
1. Hinged panel + light trap — DONE 2026-12-19 (label tidy: HP 1/3/14/16/18 collisions fixed, HP 3 cap labels from stock, HP 19 anchor section now draws the M10 rivet nut + washer from constants; light-trap sheets 0 findings; HP 19/20 'DENSE' accepted — readable, no collisions): (1) drift fixed (Sheet 1 center-zone wording, LT 8 / parts bottom axle beam 50×40, stale rail saddles dropped, frame cuts whole mm); (2) new fab content — DONE: door frame HP Sheet 19 (09f7fbae3), LT cut list LT Sheet 13 (d1a17274b); LT cage to stock 2×2 / 2×1½ ×0.120in (9273eef57); door-frame top brush → 3×1 RHS seal landing, EPDM on all four edges (4ab4a0c60). corner-zone skins Sheet 20 — vertical rib only, floating U-channel edges, slotted rivets (owner pick 2026-12-16). frame weld callouts on Sheet 8 DONE (W1–W5 + schedule, 2026-12-18); door frame → 2×1×0.120in (owner pick 2026-12-17, done); pivot post → 3.500 × 0.250in welded tube, handle stile → 1.500 × 1.500 × 0.120in SS, rim angle → 1 × 1 × 1/8in Al 2× 84in (2026-12-17, done); metric → stock DONE 2026-12-17 (caps 5/16in, mount plates 1/2in, drum channel 9001K428, stub bar 8924K526); mount plates = one 7702N733 1/2 × 10in × 3 ft bar (2026-12-17); bolt flags 0 open (2026-12-17); cap/disc waterjet → Fab quotes; 2×2 cutting plan in parts (panel-rhs-frame); (3) label tidy all 30 sheets; (4) re-send — DONE 2026-12-17 (lighttrap, construction, overview; cheek bolt EDGE flags cleared; 3 advisory bolt flags remain: spray pole-flange screw edge 6 < 7mm, cheek nylocs FLOATING)
   2. IBC frame + walkway — label + drift pass DONE 2026-12-21 (follow-ups below; hand label fixes with the owner) · 3. Processing tray + spray bar — label + drift pass DONE 2026-12-21; IN PROGRESS (2026-12-20: tray re-plan to 3 panels / brake-offset gutter / pressed well / wheel bridges; clearance sweep; bench-measured arch) · 4. Film plane · 5. Electrical · 6. Optics/pinhole + chem shelf — consistency pass DONE 2026-12-20 (decisions above)
   Label overlaps still open (systems 2, 3, 5 and cross-system cleared 2026-12-21 on fx-blueprint): 1 — HP 2, HP 11–15/18 (see item 1). (Film-plane E3 cleared c98e03cf2.)

**Done — label tooling (2026-12-17; from the 48-commit "Tidy labels" review)**
- [ ] Use it in each system's blueprint pass: `tidy_labels.py --overflow --leader-cross --apply <gen>` then crop-zoom. Baseline after the change (all generators): ON-GEOMETRY 279, LEADER-X 40, CROWDED 14, DENSE 12; OUTSIDE-FRAME / ON-TITLE-BLOCK / ARROW-X 0. Biggest: plywood cut-sheets 96 (Sheet 2: Sheet C/D labels collide — pre-existing), electrical 61, film plane 42, IBC stacking 22, hinged panel 15.

- [ ] Tray research record (TBS-RES-TRAY, the evaluated PP alternative): z_low / sump typed (20 / 150×20 vs PROC_TRAY_SUMP_W 180), fall drawn with PROC_TRAY_PITCH 10 (~1:220) under a '1:200' label, Sheet 2 leader says '12× M6' over 6 drawn bolts, lap seam typed — low priority (a research record, not a build sheet).

**Parts-coverage audit (2026-12-18) — blueprints/3D vs parts.py; decide + fix (one re-send at the end)**

- [ ] Source the drum-lock plunger (ll-drum-lock-plunger): stainless lock-out indexing plunger, Ø10 pin, ≥12mm travel, M16×1.5 ~16mm thread, rest notch, knob ≤Ø25 + jam nut. Confirm travel + thread length against the datasheet — LT_TLOCK_TRAVEL and the body length set the receiver-block height.
- [ ] Confirm the Eagle SGN-113 web/flange wall on receipt: the H-mullion L-clip rivets (97525A425, grip 4.78–6.35mm) assume clip 3.2 + web 3.0mm; a wall over ~3.1mm needs a longer-grip rivet. Detail B shows the web faces inside the slots — confirm where the clip leg lands at the mullion end (clear of the panel/band edges).

**Parts simplification pass — decided 2026-12-21 (proposal: 16 decisions; applied on fx-reg / fx-lt / fx-ibc / fx-fp)**
- [x] Applied: M5 washer + nyloc from the spray 18-8 packs; all seven 1×1×⅛ Al angle sticks = Grainger 2EYP1 8 ft; door-frame seal Sikaflex-1a; chem-shelf edges G/flex; one Clean Metal Primer + 7776502 flat black; one powder-coat batch (walkway, film saddles, IBC frame if it fits); drum-end seal one 8694K97 roll; stay anchor plates ½in A36; stay eyes + handle stile mild steel; door-box sleeves from the DOM stock; end-wall bar 3 ft + the IBC front rail cut from it. Film-plane structure stays stainless (owner). Project-wide metric → imperial plate burn order: no (owner).
- [x] Bay mouth-edge angles 1 × 1 × ⅛in (2EYP1, 2 more sticks): HDPE riveted to the angle only ½in in (stack 0.250in, top of 97525A425's range; Ø8 tail clearance in the post wall), post leg riveted to the post front face; stale 20mm rows removed (c63a203d9).
- [x] Bay edge angle in 3D overlapped the cage post (Yd 700–703): the angle is now an outside edge trim — HDPE flat on the post, the upstand lapping the skin's outer face, the post leg capping the skin edge — so the 3D and Sheet 2 agree (de1b6184d).
- [x] Axle-beam notch widened to ±5.34° (derived; 12.1mm a side, ¾in 8694K97 at 36% compression, asserted 25–50%); 8694K88 retired (c63a203d9).
- [ ] Bulk quote (MetalsDepot or a local yard) for all 2×2, 2×1, 2×¾ ×0.120 tube (IBC frame, hinged panel, door frame, walkway); re-plan the cuts to its stick length. The IBC tube is carried at the panel's retail $/ft meanwhile (+$1,231–1,291; the old $1.50–2.50/ft was never a price).
- [ ] Galvanized M-clip quote (Fibergrate / US Plastic) to replace the 36 stainless M2 grating clips ($405.72).
- [ ] Powder coater quote for the one flat-black batch; confirm the IBC subassemblies fit the oven (else paint the frame).
- [ ] At order: re-check Grainger 2EYP1 $12.20 (2026-07-29; 8 ft is pickup-only; now 9 sticks incl. 2 for the bay mouth edges); confirm the Clean Metal Primer quart's model no.; source ½ × 6in A36 3 ft (stay plates), 3/8 × 2½in A36 1 ft (stay eyes), 1.5 × 1.5 × 0.120in mild RHS 76in (handle stile).
- [ ] Chem-shelf HDPE spill lip: specify its fixing (18-8 screws from an existing pack, or G/flex after flame-treating).
- [ ] M10 rivet nuts: one SKU if both walls measure in one grip range — see *When the container arrives* item 2.
**Parked — waiting on the owner (sourcing / inspection)**
- [ ] Fab quotes: drum hub stubs (turning) + waterjet the 2 drum caps (Ø749 from the 5/16in plates) and the 2 Ø240 mount discs (from the 1/2in 10 × 10in plates) + the existing fab-estimate lines — see *Fab estimates* below
- [ ] At receipt / fit-up: D-ring overall width (3028T31, drawing 2-9/16in vs brief 3-5/16in; modeled 84.1mm); uxcell axle-pin cotter-hole ≤3.55mm from tip; stay hook-jaw take-up (~1in spare at the 912mm stay); DIG 110B jet head size + spray pattern at the 24mm orifice height (stripes between jets?)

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

**Other parts drawn into the assumed top side rails (Yd 0–30 / 2332+, above Z2328)** — the ends of the top tote straps on both walls (Yd 25 and Yd 2337 at Z2334, about 5mm in; the triangle-band corners at the cage edge, flagged by `check_interference.py` rail pass). (Done 2026-12-21: the ceiling trunk moved onto the near rail's face, the riser stops under it, the filter heads dropped 20mm to Z2320, the skid ply and its clip shim block stop under the rail.)

## 🗂️ Priority index (working order — update as items close)
Groups over the items below; each line names the item's section. P1 done (2026-12-07).

**P2 — 3D model + drawing defects** (in progress)
- [ ] Blue outlet cap dimensions — DEFERRED on Snyder (drawing request or measure)
- [ ] DC busbars (registered 2026-12-10; 2307 = 2303 + 2715 cover; model + Sheet 5 at the true 155 × 31.75mm, ribbon re-routed — re-send electrical): 150A bars sit under the 200A main fuse; shore-charger leads modeled 2026-12-11 (red up into slot 10, black onto neg-bus screw (0,3)); still pending — confirm the charger's factory lead gauge at install (7113K459 rings assume 12–10 AWG) — *EP / fuse block (2026-12-10)*

**P3 — Parts + sourcing (desk work)**
- [ ] Phone/quote items, DEFERRED until ordering (2026-12-11): Belleville Springs S1892045 × 4 (fp-tr-brake-springs, 1.4310 TR brake disc springs — quote requested 2026-12-19, slow; record the price in parts.py when it arrives); ECMDI 8in gasketed end cap + 351924A price; Lenox Laser pinhole quote (SS-3/8-DISC ~2150/1500/3000µm); SK Grimes lens-board drilling
- [ ] Spec sheets: Cary breather (no sheet published — request with the order); spec-sheet audit of every part vs the models. 2026-12-09: 116 parts now link their eng-specs sheet; McMaster sheets are filed under the exact variant number, so a part can be on disk under a sibling number — 2026-12-09 peeked each family file and linked the ones whose dimensions match (7767T236, 7767T761, 8992K797, 8497K273, 8576K232, 6775T373, 14835A33, 74405T126). McMaster complete; 7467A36 + 1086N12 have no McMaster drawing (catalog spec recorded); Grainger 795M51, 2EYP1, 398ZW9; US Plastic 22136, 22365, 22210, 30754; Snyder 34700795; FM25W-KIT + the 3 cartridges; SKF 6215-2RS, 51118, igus JFM-9095-100; Blue Sea 5005 (MRBF fuse); Renogy 50in tilt mount; IP65 box B08282SQPT; MC4 bulkhead; HitLights LED strip; NEMA inlet; W5320 outlet
- [ ] Lighting relay + pull-switch parts on arrival: drill each 6515N11 cover to the 6969N11 neck nut (thread not on the drawing); cable sourced 2026-12-11 (Syston 5703-50WH 18/4, 5.0mm OD + 5602-SB-GY-50 18/2) — *Lighting (2026-12-09)*
- [~] SKUs (2026-12-11): 31 candidate SKUs recorded from search listings (tools, safety, door hardware, paint, flashing, clips, fasteners) — confirm prices at order; still open: funnel + stirring-rod set (not found), Renogy 10 AWG MC4 extension, 40 ft RNG-EXTCB-40FT-10-US (pair or single, price, and whether it replaces the 11 ft Signature Solar run), interior matte-black latex; over-budget candidates: roller tray ~$19 vs $5, extinguisher $52 vs $40, edge sealer $26 vs $10, foam brushes 24-case $27
- [ ] Small adds: camlock dust-cap retaining chain (uncosted) · offcut shim blocks on the cut sheets

**P4 — Design explorations (start only on request)**
- [~] Cooler inlet (2026-12-08): fabricated two-turn light-trap baffle box on the pinhole wall's inside face (Ventilation Sheet 5, owned by em.cooler_inlet() like the fans) + gasketed push-in coupling on the flex + gasketed push-in end cap. Clears the 56° transport swing (check_swing_sweep.py). Wall fixing drawn 2026-12-21: flanged back plate on 2 welded tapped wall bars (4× M8), Ø8in stub sealed to the hole from outside.
  - [ ] Re-send overview with the cooler-box wall fixing (generate_electrical_model.cooler_inlet; held by the routing gate).
  - [ ] Firm the 8in gasketed coupling + end cap SKUs/prices (ECMDI 351924A family). With the coupling in hand, confirm it seats in the Ø8in stub, and the stub's real OD against the Ø210 wall hole (`EVAP_WALL_HOLE_D`; may need ~216 for the bead) before the hole is cut.
  - [ ] Flex duct: F6IFD8X300 (silver jacket) is catalog-rated indoor-only; ThermoHose 1399 (outdoor, UV) is the candidate — confirm it is opaque in sun.
  - [ ] Commissioning light test: cooler running in sun, duct plugged in, cyanotype strip at the box outlet in the closed container for a session — expect no exposure.

**Deferred (needs parts / container / build):** BV-01 / BV-03 positive fixing (decide at construction, 2026-12-07) · tote measurements · container measurements (see *When the container arrives: measure and adjust*) · physical validation tests · firm-at-build prices · blueprint leftovers (front-bar joint crush, right-walkway wall-cleat blank)

**Housekeeping:** brochure `#section-total` link → unpin fpdf2 · delete `.venv-py39` · remove dead legacy water branches (`_side_entry`, `BROWN_TAP`, …)

---

## 🎞️ Film-plane corner — must support tilt + swing (2026-12-11) — redesign DONE 2026-12-12 (motion check PASS, re-checked 2026-12-15); follow-ups below
The 2026-10-21 corner rebuild moved the X (purple) and Z (green) slide bars + the U-joint INBOARD behind the frame;
the rotating frame cuts both bars from ~9° swing / ~10° tilt. `python3 src/models/check_film_plane_motion.py`
(steps tilt ±40° × swing ±28° about each U-joint, worst + centred take-up) FAILS on main (566 pairs).
- [ ] Pinhole X/Z re-centre on the image (X 375–4509, centre X2442 — unchanged by the 2026-12-13 clearance resize) once the frame is final.
- [ ] Rail-brake seat SKUs pending: 304 angle 1½ × ¾ × ⅛in (1 ft), M4 18-8 threaded rod (1 ft) (2026-12-13). M4 flat-heads firmed: seat + rack stop M4×8 92125A188.
- [ ] Optional: ask Aurora for a stainless high-misalignment rod end (HXAM is ±20° — too little) to replace the zinc 6960T25.

## 📑 Parts spec-sheet audit + real-dimension impact (2026-11-27)
- [ ] **Spec sheets: Cary 26BX34 breather + 2in NPSL locknut (2026-11-28; vent changed 2026-12-04):** Cary publishes no spec sheet for the 26BX34 (checked 2026-12-04) — request the drawing from Cary when ordering (state the 1.0 psi preset on the order) and the drawing for the locknut (ibc-breather-locknut, firmed 2026-11-30 as McMaster 3185K117), and save both to eng-specs. From them confirm body height/Ø, flange/gasket Ø, thread gender and usable thread length (it must pass the bottle wall plus the locknut) and the vacuum setting; check the body fits the ~100mm under the upper pallet deck on IBC-3/IBC-4. Then firm both parts in parts.py and model the vent body (only the 2-1/2in hole is drawn).
- [ ] **Full-pack pricing audit (2026-11-27):** a part sold only in packs must be costed at the whole pack (round up) unless the same pack is genuinely shared with another system. Likely wrong in many places. A first scan (pack price written as `price / N`, part number used by one system only) found 18 per-unit lines, e.g. bolt-m8-wall 4 of 50 ($1.48 vs $18.51), bolt-m6-tray, shelf-hinge-screws, pdh-mount-bolts, bolt-m4x12, filter-machine-screws, bolt-m12x65-ss (16 of 5-packs, $31.84 vs $39.80); roughly +$250–300. Also sweep lines priced per unit without the `/ N` form, and packs shared under different keys. Fix each in `parts.py`, re-reconcile `costing.py` (lines + EXPECTED), inject.
- [ ] **Audit every purchasable part for a spec sheet:** go through `parts.py` and list each part that has no manufacturer datasheet or dimensioned drawing in `eng-specs/` (or a cited public spec page with dimensions). For each gap, record what is missing (overall dims, thread/port positions, weight) and where it might come from (manufacturer, supplier, measure at receipt). Known gaps: CPP HMFN1020M027 outlet adapter (no length published), a 2in NPS female × 1in male NPT 90° adapter (none found with a drawing), IBC tote outlet thread position, cap/vent heights.
- [ ] **Louvres → McMaster 5708N17:** Fan A done 2026-12-09 (25mm 5052 box frame, Sheet 2/4, 3D); Fan B done 2026-12-09 (3mm 5052 adapter plate, studs cut to 14mm, nuts in Ø14 × 12mm band pockets; duct tee-nuts moved to the flange top/bottom; band louvre opening; ventilation Sheet 3, hingepanel Sheets 1/11, 3D). Open: re-check the through-flow with the mesh filter's pressure drop (≥10 ACH, ventilation-report §7).
- [ ] **Pull switches on arrival (2026-12-09):** 2× 6969N11, one per circuit (each wired single-circuit, so its pull sequence can't light the other circuit). Drill each 6515N11 cover to the switch's neck nut (thread not on the drawing); the 3 cord grips are 69915K47; source the thin 18/4 CL2 cable (5–6mm OD) + 18/2 jumper.
- [ ] **Inverter DC − return (2026-12-09):** the inverter's DC negative has no conductor in the 3D model (the 40A Cct E return belongs on the (−) busbar, not a 5026 #8 screw); route it from the inverter to the (−) busbar clear of the PV + battery risers.
- [ ] **Placeholder audit (2026-12-08):** group A redrawn from drawings on file (MPPT, 981ASL channel, 4596K437 bushing, 6515N11 ears; the 5535K44 dust cap already was). E-stops resolved 2026-12-09 (McMaster 6741K41, interior on a steel plate). Still open: battery resolved 2026-12-09 (2× Renogy Mini side by side, manual on file); IBC sub-dimensions (the Graf 874720 sketch gives only L/B/H, Ø150 fill and Ø48 outlet; its details aren't to scale — its own Ø48 callout scales to ~80mm); the group B electrical/ventilation/water parts.
- [ ] **Impact analysis — real dimensions in 2D + 3D:** for each part whose modeled size is a placeholder or estimate, find every model (`dependencies.yml` / `lint.py --cascade`) and 2D sheet that draws it, and what moves when the real dimensions go in (clearances, pipe routes, clip positions, cut sheets). Rank by risk (e.g. anything near the film-plane envelope or the corridor mouth first).

## 🐍 Python environment (switched to Homebrew 3.14 venv, 2026-11-20)

- [ ] Brochure: fix the dangling internal link to `#section-total` (cost breakdown has three "Section total" headings), then unpin `fpdf2==2.8.4` in `requirements.txt` — fpdf2 ≥2.8.5 rejects the unresolved named destination.
- [ ] Delete the fallback `.venv-py39` once the 3.14 venv has run a few sessions cleanly.

## 📦 Shipping envelope (2026-11-24)

- [ ] Explore bringing every externally mounted component inside the container envelope, so the
  container ships at standard ISO dimensions (no protrusions to declare or protect). Inventory what
  sits outside today (external power panel box, end-wall camlock ports X1/X3/X4 + dust caps, fan
  hoods/louvres and duct stubs, cooler wall stub, exterior stay/hanger backing plates, PV disconnect,
  solar mounts) and for each: recess, make removable for transport, or relocate inside.
  - Audit (2026-12-08, every model part vs the ISO 6058 × 2438 × 2591 envelope, transport positions from the reports):
    past the envelope in transport = the EP box + its interfaces (+24 to +69mm, near wall), the X-ports (done),
    ~34 exterior wall backing plates + bolt heads (+8 to +20mm, both side walls), the transport-stay outside
    plate (+14 to +20mm), the Fan A grille (+5mm) and the cooler duct stub (+7mm). Deployed-only (fine): light-trap
    bay/drum/cage, Fan B, cooler + flex duct, solar array (separate stowage item).
  - Parked by decision (2026-12-08): the wall backing plates + bolt heads, the transport-stay plate, the Fan A
    grille (+5mm) and the cooler duct stub (+7mm).

## 📏 Measure a supplied IBC tote (2026-11-24)

- [ ] Measure one tote when the totes arrive. Neither the Schütz datasheet nor ULINE H-3886 publishes these:
  - outlet valve: type, size and thread (S60×6 coarse vs 2" NPS), thread (face, centering and 140mm CL height now confirmed by Schütz, 2026-11-25);
  - cage: tube diameter and the horizontal/vertical bar spacing on the corridor and walkway faces;
  - top fill cap: size and position;
  - pallet base height.
- [ ] Then check the tote vents (BV-08 to BV-11), the X1 side entries and the planned tote-valve tee against the measurements.
- [ ] Improved IBC tote graphic (fill cap + outlet): see "Use the totes' own openings" below.

## ☀️ Solar panels — transport stowage + tie-downs (2026-11-24)

- [ ] Choose where the three solar panels ride inside the container in transport and add tie-downs for them (anchor points + straps), in the 3D model, the right report and the BOM. The manual carries them out in §1.3.12 and back in at §5.5.36 ("stow them") — add the location and the tie-down step once decided.

## 🛒 Parts to source (SKU + price)

- [~] Consolidate suppliers (2026-11-23). Duplicate names merged 2026-11-23 (~70 → 56: Metals Depot,
  US Plastic Corp, Amazon sellers, all local fabrication → "Local fab", generic hardware → Home Depot,
  stub-shaft stock → Metal Supermarkets). Remaining moves need a re-sourced SKU + price (each lands on
  an order we already place):
  - [~] buyDeutsch → Waytek Amphenol AT set done (2026-11-23, $42.07); AutomationDirect 4 AWG ground wire → Waytek still to source
  - [ ] Signature Solar (10 AWG PV extension) → Off Grid Stores — $30
  - [~] McNichols grating clips — KEEP (owner, 2026-11-23); Fibergrate edge-seal kit → American Grating still open
  - [~] Lowe's Hillman self-drillers → McMaster 90415A129 done (2026-11-23); misterworker foot valve — KEEP (owner).
        DripDepot pipe + end clamps (spray-retainer-clips, owner 2026-11-24) + tee — KEEP: Home Depot irrigation stops at 1/2in; the manifold is 3/4in.
        Center-feed tee now DripDepot 14683 (3/4 × 3/4 × 1/2 reducing). CountryMax silicone — KEEP (owner).
        Big Blue brackets → 3× FM25W-KIT, Fresh Water Systems $11.95 ea (2026-11-23).
- [ ] Source SKUs for the 16 tool and safety parts added 2026-11-23 (`print-*`, `safety-*`, SKU pending).

Spec'd 2026-11-20, priced as estimates in `parts.py` (generate the worklist to source them; see *Source the genuinely-open parts rows* below):

- [ ] BV-01 / BV-03 rest on their ply riser blocks, held only by the riser clips (no fastener on the valve, 2026-11-30). The SMC 250 panel bracket does not fit (its plate is normal to the −X handle stem, not the board); revisit with a stainless two-hole strap over each body if the valves need positive fixing.

## 🛢️ Use the totes' own openings — no tote-wall penetrations (2026-11-24) — DECIDED 2026-11-25, 3D DONE 2026-11-30
Deferred until after the editorial review: it reworks the water system and plumbing (fragile). Supersedes the 2026-11-21 "connect through the DN50 valve" note.

**Today's design (`generate_corridor_water_panel.py`, water.skp):** about 13 flanged cuts through the tote walls, all on the **corridor face** except the vents:
- IBC-1: X1 fill side-entry (`_side_entry`, high), P-01 suction side-entry, Blue equalization end (low), vent BV-08 (walkway face).
- IBC-2: X1 fill side-entry, Blue equalization end, vent BV-09.
- IBC-3: shared bottom tap → P-02 / P-05 (`BROWN_TAP`), DV-02 return side-entry (guarded `if not sump_on_skid`, marked obsolete), vent BV-10.
- IBC-4: waste-merge side-entry (`MERGE4`), X4 bottom pickup → P-03 (`_bottom_pickup`), vent BV-11.
- The totes' own outlet valves are NOT modeled in 3D; only `IBC_VALVE_Z` (140mm, Schütz-confirmed 2026-11-25) on the 2D IBC frame drawing, which puts the valve on the corridor face (Schütz: it is on the 1,000mm walkway face).

**Orientation:** each tote's 1,219mm (48"/1,200) side runs along X; the 1,016mm (40"/1,000) side runs along Yd. So the **corridor face is the long (1,200) side**; the walkway face (X 4,674) and the end-wall face (X 5,893, flush to the wall, no access) are the short (1,000) sides. The totes cannot turn 90°: 2 × 1,219 + corridor > the 2,362mm width.
- Valve on a **1,200 side** → it faces the corridor (current assumption) or, rotated 180°, the near/far wall (no access). Works.
- Valve on a **1,000 side** → it faces the walkway (X 4,674) or the end wall (no access). Only the walkway face works: every tote connection would leave on the walkway face at the tote's Yd center (Yd ≈ 538 / 1,824) and route round to the corridor panel. Big re-route.
- **Unknown until a tote is measured** (see "Measure a supplied IBC tote"). The Schütz datasheet and ULINE H-3886 don't say.

**Feasibility, per tote (one bottom valve + one top cap each):**
- **Blue IBC-1/IBC-2: feasible, and simpler.** The X1 fill now has a pressurized supply (2026-11-24), so it can fill from the bottom through the valves. One Blue manifold joins both valves: X1 (via CV-1) in, P-01 suction out. The shared manifold also does the equalization, so the separate equalization tie goes. Removes 5 cuts.
- **Waste IBC-4: feasible.** A tee at the valve takes the waste merge in and the P-03 pump-out. They never run at the same time. Removes 2 cuts.
- **Brown IBC-3: feasible with a trade-off.** A tee at the valve takes the DV-01/DV-02 return in and the P-02/P-05 suction. While the spray loop runs, the return short-circuits across the tee to P-02 without mixing in the tote, which weakens IBC-3's pH buffering. Mitigation to evaluate: return through the top cap instead. Removes 1–2 cuts.
- **Vents: the hard part.** A vent must be above the water, so only the top cap can replace the 4 side vents. Top-tier caps have about 52mm to the ceiling minus the cage rail; bottom-tier caps sit under the upper tote's pallet. Neither is reachable by hand. Options: (a) a low-profile vented cap (pressure/vacuum relief) in the DN150/6" opening, passive, so BV-08..11 and their manual steps go; (b) keep the 4 small vent cuts (3/4"). Needs the cap-to-ceiling / cap-to-pallet clearance measured.
- Net: about 13 cuts → 0 (vented caps) or 4 (vent cuts only).

**What changes if adopted:** P&ID sheet 1; corridor water model (drop `_side_entry` / `_bottom_pickup` / `BROWN_TAP` / equalization; add a valve adapter + tee per tote); the X1 route; parts (an adapter per tote for the valve thread: S60×6 coarse on Schütz, 2" NPS male on ULINE H-3886; ULINE H-12033 2" NPS → 2" camlock is a candidate; maybe the 8× S60×6 adapters already listed); BV-08..11 if vented caps are used; the plumbing, water-system and IBC reports; operating-manual §0.1 / TU / §5.5 (the DN50 valves become the fill/draw valves); re-send water, overview, IBC stack and construction.

**Done 2026-11-24 (interim):** reports, parts (8× `ibc-tote-bulkhead` replace the S60 adapters + reducers), IBC frame sheet 1 and IBC stacking sheets 4–5 now describe the wall-penetration design; the manual only checks the tote outlet valves are closed.
**Still stale on IBC stacking sheets 4–5 (found 2026-11-24):** they show Blue outlet valves VB1/VB2/VB3 and V1–V4 and "1\" HDPE SDR-11" pipe; the 3D model has P-01 suction from IBC-1 via BV-01 and 1" PVC. Redraw with this work.

**Research log (2026-11-24, branch `ibc-and-pivot-redesign`):**
- **Valve face — CONFIRMED by Schütz (2026-11-25) for the standard MX 1000: the outlet is on the 1,000mm face, centered on it; the standard DN50 outlet valve's centerline is 140mm above the floor for both pallet types.** With the totes' 1,219 side along X, the 1,000mm faces are the walkway face (X 4,674) and the sealed end wall (no access), so all native-port connections leave on the walkway side. `IBC_VALVE_Z` (185mm, unsourced) should become 140mm. Earlier: a top-view product photo (owner, 2026-11-24) showed the outlet surround on a short edge; no published source (datasheet, ULINE H-3886, Greif GC 275H, six tote guides) states it.
- **Valve:** 2" (50mm) at the bottom; ball or butterfly. Thread varies: S60×6 coarse (European-style, Schütz), 2" NPT male (ibcrecyclingdetroit.com sizing guide; S60×6 → 2" NPT adapter listed), 2" NPS male (ULINE H-3886), BSP on imports. Height and protrusion: not published.
- **Dimension research (2026-11-26):** Schütz MX 1000 overall = 1,200 × 1,000 × 1,160mm, same height on steel and plastic pallets ([Schütz spec sheet 4034296](https://rekubik.de/media/92/e9/62/1743487360/1000l-IBC-SCHUETZ-ECOBULK-MX-EX-EV-leitfaehig-4034296.pdf), [MX275 spec](https://www.biospectra.us/media/ns5pdceb/1000l_tote-mx275-specs.pdf)); Basco 275-gal tote 47.24 × 39.37 × 45.67in = 1,200 × 1,000 × 1,160, 2in NPS outlet ([Basco](https://bascousa.com/275-gallon-hdpe-ibc-tote-2-inch-ball-valve-un-rated.html)); ULINE H-3886 = 48 × 40 × 46in = the model's 1,219 × 1,016 × 1,168 envelope. Replacement bottles: Basco 45.75 × 38 × 39.75in = 1,162 × 965 × 1,010mm ([Basco bottle](https://bascousa.com/275-gallon-natural-ibc-replacement-bottle-un-rated.html)); a UK generic 1,188 × 975 × 1,030mm. Fill opening Ø150 centered in plan ([Graf drawing](https://garantia.com/_files/Files_All_General/Documents/Dimension_drawing/Massskizze_1000L_Container.pdf)). Schütz top frame = perimeter rail + bent-over vertical stubs (no full cross bars in its drawings; Graf shows two bars across the 1,000mm direction). NOT published anywhere: cage tube size/pitch, bottle-top height, neck/cap height, pallet height, outlet CL height (140mm is from the Schütz reply, not a document). Decide: keep the US envelope or switch to metric 1,200 × 1,000 × 1,160.
- **Fill opening:** 6" (150mm) screw cap, coarse buttress thread, EPDM gasket 150 OD × 125 ID × 3mm (ibcrecyclingdetroit.com). Cap height: not published.
- **Cage:** 25mm (1") tube (matches `IBC_CAGE_TUBE_D`); mesh 4" × 8" (100 × 200mm) (ibcrecyclingdetroit.com).
- **Pallet height:** 150–160mm (ibcrecyclingdetroit.com) vs `IBC_PALLET_H` = 168 — check on a supplied tote.
- **Decided 2026-11-24:** each tote valve connects by a short flex hose led out of the corridor (the design already uses flex jumpers). Brown IBC-3 return: owner reviewing the diagrams (P&ID sheet 1, IBC stacking sheet 5).
- **Decided 2026-11-25 (P&ID sheet 1 redesign):** vents BV-08..BV-11 go — each tote gets a vented top cap. IBC-3's recycle return enters through its top cap (a 6" cap with 2" NPT ports, e.g. [Cary two-plug cap](https://www.thecarycompany.com/6-inch-blue-top-fill-port-cap-two-2-inch-npt-plugs-for-ibc-totes)); its outlet is draw-only. Open: the clearance between IBC-3's cap and IBC-1's pallet underside (measure on a supplied tote). Also decided: IBC-4's waste merge enters through its top cap (outlet = P-03 pump-out only); Blue = top-filled like IBC-3/4 (X1 → CV-1 → tee → both top caps); outlets → BV-12/BV-13 → shared manifold → BV-01 → P-01 (draw only, self-leveling; no 3W-DV-03); 52mm top-tier cap-to-ceiling clearance to confirm on a measured tote; totes ordered with a threaded outlet (no factory valve) so each outlet takes our own ball valve. Outlet thread = 2in NPS male (tote spec, 2026-11-26).
- [ ] Remove the dead legacy branches (`_side_entry`, `BROWN_TAP`, `sump_on_skid=False`, `p02_on_corridor=False`) once nothing calls them.
- [ ] **Measure a purchased Basco tote (after purchase):** replace the IBC placeholders with measured values — pallet height (`IBC_PALLET_H`, 150mm worst case), bottle top height (`IBC_BOTTLE_TOP_Z`, from cap-under-rail), bottle footprint/inset (`IBC_BOTTLE_L/W`, Basco replacement-bottle figures), cage tube Ø / grid pitch / top-rail height (`IBC_CAGE_*`), top cap position, neck and cap height (`IBC_CAP_*`), outlet (tap) CL height (`IBC_VALVE_Z` 140mm is the Schütz figure), outlet recess and fitting (`IBC_OUTLET_*`), and the cap-to-upper-pallet gap on the bottom tier. Then re-check every tote-relative pipe and clearance.

**Graphic first (helps decide):** draw each tote's **top fill opening + cap** (a circle, DN150 / 6", top center) and a **tap-like outlet** (2" valve, bottom center, `IBC_VALVE_Z`) on the face set by the orientation above, in the 3D tote and on the IBC 2D sheets. Placeholder positions until a tote is measured.

## 🏷️ SketchUp file metadata — set Author on every .skp (2026-11-21)
- The .skp files carry an Author field that is currently unset. Set it on all 11 models from the generators (the same place name/description are force-stamped on `--send`), so it survives a regen. Check whether SketchUp persists it across save → reopen (name/description do not; see the Sketchfab notes) before relying on it.

## 🧹 Generated .rb files are transitory — clear out what's left (2026-11-21)
- Generated SketchUp `.rb` scripts are build artifacts: `src/models/*.rb` is gitignored and `dependencies.yml` `source_hash` is the drift tripwire. One `.rb` is still tracked: `src/models/archive/right-cantilever-study.rb` (a frozen historical study with no generator). Decide: delete it (git history keeps it) or keep it as an archived record; if deleted, drop the `archive/*.rb` exception note in `.gitignore`.
- The working tree also accumulates the untracked regenerated `src/models/*.rb` (several MB each); consider writing them to the scratch/temp area instead of `src/models/` so they never sit in the repo tree.

## 🚰 End-wall ports

- [ ] Confirm the 2" camlock dust-cap SKU (registry `camlock-dust-cap-2in`, SKU pending, $6–15 ea est).

## 🏷️ parts.py — tag each part with a layout ZONE, add a zone filter to the BOM page (2026-11-18)

Surfaced by the `equipment-layout-report.md` editorial pass: the report assigns every system to a
shadow-free **zone** (left end / pinhole wall / optical / right end), but the parts registry carries no
zone field, so the Master Shopping List can't be filtered by *where a part physically lives* the way it
is already filtered by system. New requirement:

- [ ] **Add a `zone` field to the `Part` dataclass in `parts.py`** (e.g. `left` / `pinhole-wall` /
  `optical` / `right` / `exterior`, plus a neutral value for container-wide / fastener-stock items),
  and populate it per part. Reconcile against the `equipment-layout-report.md` §1 zone table so the
  two can't disagree.
- [ ] **Add a zone filter to the Master Shopping List page** — the same mechanism as the existing
  `?system=…` deep-link + on-page chip bar (`scripts/publish.sh` tablesort JS), so a reader can filter
  the by-type BOM to **left / right / center (optical) / pinhole-wall** parts. Likely a second chip row
  (or a combined system+zone filter); bump the JS `?v=`.
- [ ] Decide whether the by-type BOM gains a **Zone** column (so the tag is visible, not just a filter
  key) — mirrors the existing System grouping.

---

## 🪵 Pipe clips on standoff blocks — follow-ups (2026-11-18)

Every water-pipe P-clip now sits on a ply-offcut block with the pipe >= 18mm off its face
(`clip_on_block()`, enforced in the generator + lint). Open:

- [ ] Add the offcut shim blocks (40×40mm, 18mm ply, 85 in water.skp; cut-to-depth for the wider
  standoffs) to `plywood-cut-sheets.md` as an offcut item.
- [ ] **DEFERRED 2026-12-05 — Blue outlet cap dimensions (2026-11-27):** Snyder GEM 34700795 (2in NPS, EPDM, 1 lb) publishes no OD or height, so water.skp draws nothing on the capped top-tier outlets. Request a drawing from Snyder (800-625-7659) or measure at receipt, then model it.

---

## ⏳ Light-trap parts-quote — pending research (2026-08-24)

- [~] **Brush + holder — KEEP AS-IS for now (2026-08-24: "drive to completed blueprints, optimize cost later").** Leave `ll-wiper-brush` (#4 3/16″ est) + `ll-wiper-holder` (Tanis Al est) + the current drawing (Sheets 4/6/7) unchanged — the design is complete; only the price is an estimate. **Cost-optimization candidate for later:** Grainger 18A417 brush + 18A320 holder (confirmed 1/8″ backing pair, 3/4″/19mm trim; only in 10-packs → $270+$259 for a 4-need — expensive as-is; a by-the-foot source would cut it). If adopted later, re-spec the drawing/constants to 1/8″ backing/19mm trim → cascade Sheets 4/6/7/10.
- [~] **Edge channel — KEEP AS-IS for now** (same "optimize later" call). `ll-edge-channel` stays est; candidate = McMaster 9001K723 (6063 Al confirmed, 3/64″ wall, $18.18/8 ft) + 8× L-clips still to source.

---

## 🛠 Tooling / infra

- [ ] **Fastener catalog follow-ups (2026-12-22)** — every 3D ruby_bolt / ruby_flat_head now names its part (tbs_constants.FASTENERS, lint ratchet *fastener-no-spec* = 0). Open:
  - [x] `bolt-m12x75` (91280A734): the A734 drawing is in eng-specs (M12×75, 19 × 7.5mm head, 30mm min thread); every bolt-m12x75 row and FASTENERS["91280A734"] read it (2026-12-22).
  - [x] Wall bolts drawn short: the 3D side walls are now the 30mm corrugation (WALL_T = CONTAINER_CORRUGATION_DEPTH) and the end walls the 36mm end-wall trapezium (END_WALL_T = CONTAINER_END_CORRUGATION_DEPTH), so the M12 wall bolts read their real grip (2026-12-22).
  - [x] M12×30 foot bolts past the 5/16in sub-plate (IBC FA2 6.9mm, walkway WF4b 11.6mm): kept M12×30 into the existing Ø14 × 15mm floor-ply relief (2026-12-22); shorter bolts would leave ~3 threads in the plate. Far-left film-plane wall bolts stay M12×75 (~10mm tail past the nut, sanctioned in the bolts check).
  - [x] Cooler box flange M8×20: one washer under each head (confirmed 2026-12-22); spec text fixed.
  - [ ] 2D sections still draw most fastener heads/nuts from their own constants or literals (only the tray seam section reads the catalog) — convert as each sheet is next edited.
  - [ ] Rivet nuts, weld nuts, tee-nuts, CD studs and P-clip screws are drawn by their own constants, not the catalog (95105A207, the CD studs and nuts have no drawing on file).

- [~] **Model-aggregation — Phases 0–3 DONE** (overview is now a thin aggregator; full history in [`model-aggregation-plan.md`](model-aggregation-plan.md)). Phase 3 (2026-10-10) added the `lint.py` ratchet gate `gate_overview_aggregation` locking overview to its sanctioned builder set, so it can never silently re-grow an owned builder and drift from its sub-model. **Remaining (optional polish, not blocking):** the two orphans `shelf` + `light_seal` are allowlisted as accepted (no sub-model home) — if a `context`/furniture owner is created, move them there and drop the allowlist entries (the ratchet flags the stale entries to keep the move honest).
- [~] **3D single-owner dedup pass (2026-08-18) — cleaned the cross-file duplicate emitters.** Built the
  `lint.py` ratchet gate (no NEW cross-file duplicate emitter) and consolidated each cluster to a single owning
  builder: **electrical** (em owns cable trunking, inverter box, master switch), **Fan B box** (lighttrap),
  **processing tray** (overview `processing_tray(alpha=)`), **walkway Far/Near** (wm `far_deck()`/`near_removable_deck()`),
  and (2026-10-01) **Fan-B mount band** → `lt.fan_b_mount_panel(alpha)` (lighttrap swings it, overview draws it
  static) + **tray sump strainer foot** → `cp.sump_strainer_foot()` (cp owns, pw calls). Both dropped from
  `_EMITTER_DUP_ALLOW`; the Fan-B band extent was resolved by the swinging-panel reconciliation (473×943, bottom
  at the floor-gap line 282 — single-sourced across 2D + 3D). **REMAINING (accepted, no action):**
  The 3rd finding is accepted:
  - **Pinhole wall (mini_tbs)** — ACCEPTED as-is: mini_tbs is a scale toy (BOX_W×BOX_H), pw a real wall section;
    different representations (like the context floors). No action unless mini_tbs is retired.
  (The 2 `Floor`/`Floor (context)` ghosts are permanent allowlist — featureless per-model context.)
  - **(2026-10-09) within-file dedup** — the film-plane captured-skate carriage (rollers/axles/keepers/carriage
    plate/retainer bolts/cam-brake) was duplicated between `corner()` (install) and the `movement()` demo; the
    demo copy had drifted (missing the axles/keepers/brake). Extracted to `corner_skate_parts()`, now shared by
    both — `corner()` output byte-identical, Movement scene completed.

- [~] **Solid-joint seam audit + butt-vs-weld convention (3D readability).** Overlapping same-color solid
  members render with NO seam line, so distinct parts read as one fused piece (found 2026-08-14 at the IBC
  retaining-bar → corridor-upright joint — the bar ran *through* the post). **TOOLING DONE (2026-08-16):**
  `check_interference.py --solids` lists SAME-color solid↔solid interpenetrations (3-axis overlap, so butts
  don't flag) above a volume threshold, sorted, each tagged `weld` or `BUTT?` (bolted/cleated). Convention
  codified in `skills/skill_model_consistency.md` (§Readability seam audits). **REMAINING — triage + fix:**
  the pass reports ~60 on the water model (33 `BUTT?`); most `BUTT?` are actually welds (foot-plate↔post,
  filter cap↔port = molded). **PROGRESS 2026-08-17:** **RWk J6 backing plate ↔ frame rail** — FIXED (see the
  J6 item above; the plate now butts the rail top). **RWk end beam ↔ long beams** — already butts (right_walkway_
  cantilever lines 950–953). **REMAINING:** the RWk **long-beam ENDS ↔ wall-cleat back-plates** (the inner/outer
  beams run to Yd0/C_WID and poke ~8mm into the 8mm cleat back-plate) — inset each beam end by the plate thickness
  so it butts. Readability only (not a real clash); do it when **overview/walkway** is open (can't verify against
  the live ibc-stack). Also on ibc-stack `--solids`: **9 OPEN are by-design** (filter cap↔port ×6 molded, bar↔
  D-ring holder, the two-leg welded L-cleats) — pending a **sanction list** in check_interference so they stop
  flagging. Run against the **overview** model (has all structural members) for the full list. (2026-08-14.)

- [~] **Pipe-through-surface seam audit (3D readability) — same class as the beam fix above.** A pipe
  passing *through* a surface (plywood panel, wall, plate) shows NO seam/butt line — reads as fused into the
  panel. **TOOLING DONE (2026-08-16):** `check_interference.py --pipes` flags pipes whose centerline crosses
  the FULL thickness of a panel/wall/plate slab and emerges the far side. On the water model it finds 13
  penetrations: **pump-mount ply shirt** (suction entries + Cct-C power branches), **rear panel (18mm ply)**
  (DV merges, X-port drains, suction), **drain-riser backing spine**, **processing tray floor** (sump→P-04
  drain). **REMAINING — fix each:** either (a) draw a short collar/grommet ring at the face, or (b) split the
  pipe so each side butts it. Each fix = generator edit + re-send (single-writer). (2026-08-15.)

## ⚡ Parts firm-up tracker — buckets by when they're actionable

### Bucket 1 — ACTIONABLE NOW
- [ ] **Master-BOM SKU backfill.** Branded rows that don't yet carry a registry `part_no` — the supplier paste-check; each SKU auto-appears in the master on the next `--inject`. **2026-11-07:** firmed the M12×30 foot/leg bolt (`ibcf-foot-bolt` + `walkway-leg-bolt`, McMaster **91280A716** $21.12/25 → $0.85 ea; panel... ibc-frame +$5, walkway +$7, grand total +$12) + the light-trap fastener-lot F4 set screw (**91390A139**) + F5 rivet-nut (**95105A143**). The remaining `SKU pending` rows are all **fab/machined** items (pinhole discs/plates/anodize, pivot-post hub, front-board, shutter) → shop quotes, tracked under *Fab estimates*, not catalog SKUs.
### Cost-reduction opportunities (grounding — analysis 2026-07-31)
Ranked by saving potential, analogous to the SS→ALU depth-rail switch (`fp-u-channel` $2,173→$328). Each
needs a dedicated follow-up to model + cascade before committing. Cost by system for context: chemistry
$5,466 · film $4,216–4,572 · container $2,300–4,300 · electrical $3,431–3,496 · water $3,370 · walkway
$1,979–2,825 · lightlock $2,046–2,516 · tray $1,583–2,271.
- The top-ranked lever — **ferric ammonium oxalate** ($4,026) — is a *sourcing* move (bulk supplier /
  trim the rich coat tier), not a design change, so it has **no design-phase impact → deferred to Bucket 3
  (construction)**, 2026-10-14. The remaining desk-doable levers here are all material swaps already captured
  above or in Bucket 2.

### Bucket 2 — ACTIONABLE WHEN BLUEPRINTS FINALIZED (v1.0)
- [ ] **Front-bar J2/J7 joint — crush through the hollow bar (design review at quote time, 2026-08-17).**
  Each L-cleat runs 1 HORIZONTAL M12×65 through the L's vertical leg + the bar's 50mm web (both 3mm web walls),
  with a 40×50×8 backing plate on the far web. The backing plate stops the far wall dishing under the nut, but
  torquing a bolt through both walls can still draw the 50mm web together (crush) — resolve before fab: add an
  internal spacer/crush-sleeve at each bolt. Decide with the fabricator at quote; then reconcile the spacer part
  through Detail B / parts.py / the 3D. **Do NOT "restore M12×40"** — the single horizontal M12×65 through the
  tall web is the confirmed design of record (the 2× M12×40 vertical joint left only ~3mm edge; reverting
  reintroduces that defect — see fastener-standardization.md).
- [ ] **`pinhole-shim`** — Lenox SS-3/8-DISC laser-drilled pinhole; firm via RFQ once the optics drawing set is design-complete.

### Bucket 3 — ACTIONABLE ON BUILD
- [ ] **Ferric ammonium oxalate — chemistry sourcing lever, DEFERRED to construction (2026-10-14).** $4,026, the
  biggest single line (`amfe-rich/standard/lean` = $2,196+$1,098+$732 @ $64.20/kg; plus `ferri-rich` potassium
  ferricyanide $582). It's a **sourcing** lever — bulk/cheaper supplier, or trim the *rich* coat tier (even 15% ≈
  $600) — NOT a material swap or a design change, so it has no bearing on the design phase. Run the chemistry
  sourcing pass at order/construction time, then cascade through `parts.py` → `costing.py`.
- [ ] **Walkway grating.** American Grating is primary (~$830 public list, banded $830–$1,050 for freight/cut); get the **firm cut quote + SoCal freight** at build. **McNichols is a FIRM SHIPPED fallback: 2× 48″×144″ @ $796.77 = $1,593.54 + $456 freight = $2,049.98 shipped (firm 2026-07-24)** — ~2× the American estimate, and its 4′×12′ sheet would re-nest the cut plan if chosen.
- [ ] **Container** — `container-20ft` (±$1,500) + `container-delivery` (±$500), firm at purchase.
- [ ] **Fab estimates.** All `*-fabrication` lines (`tray-fabrication`, `ll-fabrication`, `ibcf-fabrication`, `sp-door-fab`) + `tray-ss-sheet`, the film-plane fab (skate carriage, 304 cross-slides, cam clamp), and the `sp-pivot-post` collar, and the **drum hub stubs** (`ll-stub-shafts`, light-trap Sheets 5–6: upper = one-piece turned 1045 Ø127 bar → Ø75 h6 seat + Ø116 flange with 6× M8 tapped on Ø95.5 + DIN 471 groove + M10 tapped end; lower = plain Ø75 h6 × 34.65 shaft with Ø30 spigot, 4× M8 tapped end face, 2× DIN 471 grooves — turning quote, added 2026-12-15) — quote to shops once the drawing set ships. ≈±$1,500.
- [ ] **Buy the film-plane U-joints (`fp-ujoint`).** Belden **SSNBUJ750x3/8KB** (Grainger **41D816**) — needle-bearing, 3/8" keyway + set screw, stainless, 45°, factory-booted. **$252.13 ea × 4 = $1,008.52**, + 8× 3/32×3/64 SS machine keys (`fp-ujoint-key`, ~$6–10 lot) + keyseat the 3/8" stubs. Firm-priced (2026-08-13); purchase at build. **Confirm the set-screw torque spec with Belden/Grainger** (datasheet gives static breaking 95 in-lb only). Supersedes the retired plain UJ-SS750x375 + separate 806VF1 boot.
- [ ] **IBC flex-connection `s60-reducer` interface (bench).** The sourced reducer (Charlotte `PVC021071300HD`, 2"×1" Sch-40) is **spigot×slip (solvent-weld)**, but the tote adapter (Granatan S60→2") outputs **2" MALE NPT** — a spigot×slip bushing is glue-only, so it needs a **2" MPT×socket transition** to mate (or swap to a **2"FNPT×1" reducer**). Verify/resolve the tote-adapter interface at the bench. (2026-07-29.)

---

## ★ MAJOR MILESTONE — manufacturing-ready blueprints (ALL drawing sets) — OPEN

_the call (2026-07-16): the current 2D sets are arrangement-faithful schematics (true-proportion +
topologically correct, reconciled to the 3D) but NOT manufacturing blueprints. The milestone is a
**definitive, dimensionally-correct, shippable-to-a-fabricator drawing package for EVERY subsystem** —
precise hole positions, tolerances, fastener callouts, datums, section views, material/finish, driven
parametrically from `tbs_constants` so they can't drift. Do the **film-plane corner mechanism FIRST** (below)
as the template, then roll the same standard out across all sets (film plane, water/tray/spray, IBC frame,
walkway, hinged panel, light lock, electrical, optics, …)._

**► Blueprint-readiness audit — ALL systems reviewed 2026-10-10 (7-way parallel).** Result: **6 of 7 subsystems are manufacturing-ready blueprints; water/tray/spray is the one genuine gap.**
- ✅ **Film-plane** (template) — fab Sheets 13–18 fab-grade, datum/tol scheme Sheet 9, fastener schedule Sheet 12. Polish: sparse explicit hole-Ø drill callouts; rail/saddle (13/18) outside the Sheet-9 tol block.
- ✅ **IBC frame + plate schedule** — cut list, datums/tol, weld map+schedule, 1:1 plate details, fully-dimensioned cantilever arm. Stacking set = GA (correct). J1 mark on Sheet 1. **DONE 2026-10-12:** floor anchoring adopted the **sub-plate (strongback) standard** — feet/legs bolt to a shared steel plate self-tapped into the cross-members (container cross-members aren't standardized; ISO 1496-1). J1→J1a/J1b (IBC) + WF4→WF4a/WF4b (walkway) across §3.4a/§5.1a + parts/costing + blueprint-specs + the new `floor-anchor-map` 2-sheet diagram; cost cascaded.
- ✅ **3D models — floor-anchor sub-plate + shortened post (`FLOOR_PLATE_T`).** DONE 2026-10-12: `cp.frame()` + `walkway_model` carry the sub-plate (under the IBC feet + the continuous walkway sill→tray plate), feet/legs raised onto it, posts cut shorter by the plate thickness (frame top fixed), J6 backing-plate follows the raised ring. All **6 models re-sent → saved → pushed to Sketchfab → committed** (overview, walkway, ibc-stack, water, film-plane-mechanism, construction); `manifest.py --check` = all 11 current; `check_interference` = 0. (Residual `check_consistency` "FLOOR_PLATE_T only in 2D" on the ibc-frame pairing is the pre-existing shared-`cp.frame()`-module heuristic artifact, same as `IBC_FOOT_PLATE_T`/`IBC_FRAME_RHS`.)
- ✅ **Winged-TEK SKU URL backfill — DONE 2026-10-12.** `ibcf-floor-tek` + `walkway-floor-tek` (`F14C325FDC`, #14×3¼″ winged self-driller) now carry the Fasteners Plus product URL; parts-identity lint advisory cleared.
- ✅ **Walkway** — datums/tol box, plate schedule, per-bracket fab sheets, WF/WW weld marks. Sheet 3 cantilever plan leans on the cut-list/plate schedule (within GA convention). **Fix:** `walkway_sections` title blocks read "SHEET N OF 5" on sheets 1–5 but the set has 6 sheets → "OF 6".
- ✅ **Hinged panel + light lock** — both fab-grade; lighttrap carries true machine fits (H7/h6, DIN circlip/retaining grooves, datums). Hingepanel has no general-tol note block (acceptable — its only precision joint is COTS bearing/bushing); welds are glyph+prose not AWS symbols (house style).
- ✅ **Electrical** — install-ready: circuit IDs, AWG, OCPD ratings, device + fuse schedule, true-scale panel, fabricated power-box fully dimensioned (Sheets 8–9). Optional: conductor-ampacity column.
- ✅ **Optics/pinhole + chem-shelf** — PDH disc/holder fab-complete (CNC tol block, Ø82 H7 seat holds the optical axis); pinhole-wall elevation = GA (correct); chem-shelf fab-complete. Polish: PDH plate/disc thickness only in captions (no edge dim); 6061 carrier central bore Ø undimensioned; PDH Sheet 2 scale-note mislabel ("1:3" vs ~1:1.15); typo "Conatiner" in pinhole-wall.

- [~] **★ FINAL cross-cutting step — fastener standardization (LARGELY EXECUTED 2026-09-07, branch `part-reconcile`).** Full status + rationale live in **`fastener-standardization.md`** (target revised to metric families **6→5** — M5 retires, M10 KEPT). **Done this pass:** IBC J2/J7 spec reconciled to M12×65; M8 washer text/key/duty; **M12 wall bolts unified to one zinc length (×70)**; **5/16→1/4 ply-mount** (5/16 family retired); **#14 TEK unified** (90822A620); **optical-plate M12×40 itemized + socket→hex**; **TSB central M16→M8×1.0**. **Reversed on evidence:** M10 KEPT (thin light-trap hosts preclude M12 CSK); ⅛″ rivet consolidation INFEASIBLE (no grip spans both laps). **Remaining:**
  - ~~**M5 → flange bolt + nyloc**~~ — **CLOSED (superseded):** the chem-shelf retired M5 via ¼-20 pronged tee-nuts, not a flange-bolt fold (prediction overtaken); no M5 remains. Chem-shelf fab-complete (tol block added 2026-10-14).
  - ~~**TSB registry merge** / **tilt-swing A4/316→304 downgrades**~~ — **CLOSED (moot):** both were gated on a
    "TSB blueprint review" that no longer exists — the tilt-swing board was **RETIRED 2026-09-21**. The successor
    pinhole-disc-holder fasteners are already in the `parts.py` `front-board` system (4× M6 mount + 4× M6 star
    knobs, firm SKUs); no registry merge or material downgrade is outstanding.
  - **BOM-gap itemization** (M4 grubs, M4 cam-mounts, M12 pivot anchors/hinge brackets) — each blocked on a length dim; itemize per the owning sheet, don't assume.
  - **#14 TEK washer + M8×1.0×50 central SKUs** — SKU-pending items to firm at order.

- [ ] **Walkway — RIGHT-walkway wall-cleat blank promotion (minor residual from Phase 1.2).** The wall-cleat
  blank (`_rwk_wall_cleat`: plate 90×8, shelf 90×55×10) is still a model-local literal; promote to
  `WALKWAY_CLEAT_*` constants if/when the cleat gets its own 1:1 cut sheet (the §10.5 plate schedule already
  lists it). *(The grate-clip pitch was resolved in Phase D — `WALKWAY_GRATE_CLIP_PITCH` = 610mm/24".)*
- [~] **Water — sump-pickup rerouted AROUND the pinhole wall (2026-10-02).** `skid_plumbing()` Leg 1
  redone: riser up at X2386 → to the wall at deck level → vertical rise to Z230 (clears the Near-5/6
  cantilever wall-plates, top Z200) → +X along the wall to the P-04 climb; standard P-clips in the
  cantilever gaps, driven by one `wall_run_z` param. `water.skp` re-sent + Sketchfab-pushed; interference
  clean. Shared-builder cascade re-sent + Sketchfab-pushed + committed: **water · overview · ibc-stack ·
  construction** (all 4 that call `skid_plumbing()`). Stale Phase-1 prose reconciled in
  `water-system-report.md` + `processing-tray-and-spray-bar.md` §2.3 to the around-the-wall routing.
  **REMAINING:** (c) optionally revisit the BV-05 −150 nudge + the ACC-02→BV-05 hump-over now the suction
  no longer crosses the face.

## Scheduled
- [ ] **Source the genuinely-open parts rows** — the `parts-worklist.csv` default now carries only the
  actionable rows (identity / source-price); the bare **PRICE-VERIFY** sweep is **DEFERRED to near-
  fabrication** (2026-10-02 call: accept the current estimates, re-price everything closer to build —
  see the Bucket-1 re-price item + the `parts.py` reminder). Currently open: **1 IDENTIFY** (`pdh-washer`
  neoprene seal) + **3 SOURCE-PRICE** (`spray-retainer-clips`, `cooler-power-cable`, `water-powerpole`) —
  `interior-ventilation` was **retired** 2026-10-02 (vestigial double-count). The SKU↔supplier flags were false positives (Grainger SKUs share McMaster's format)
  and are resolved — the worklist now carries the lint's URL exemption.
  Workflow: `build_parts_worklist.py` generates `src/generators/parts-worklist.csv` from the registry — a
  temporary, gitignored sourcing aid (2026-12-02), not a source of record → fill its new_* cols (merges on
  re-run) → `apply_parts_csv.py src/generators/parts-worklist.csv` writes them into `parts.py` (the record) →
  `parts.py --inject` + `costing.py --inject` + `lint.py`. Regenerate it freely; it is never committed.
  **Near-fab re-price:** `build_parts_worklist.py --all` regenerates the full ~113-row price-verify sweep;
  fill at the owner's own cadence from logged-in supplier sessions.

## Physical validation tests (deferred — after parts are ordered / on hand)
Cheap physical checks run once the materials, parts or bath are in hand. Nothing downstream is
finalized until they pass.
- [ ] **Muslin magnet pull test** (film-clamp-mechanism-report §3.3) — with the first McMaster 5819K127
  magnets and a length of 1086N12 receptive sheet: bond a 2in strip to an ACM offcut, lay one layer of
  muslin over it, pull each magnet straight off with a spring scale, dry and with the muslin wetted.
  Pass = every reading ≥7 N (1.6 lbf). Wide margin → also test the 32mm 5819K118 (9 lbf, smaller border);
  fail → stronger magnet or a steel receiver strip. The magnet choice is provisional until this passes.
- [ ] **UHMW pad coupon soak** — confirm virgin UHMW-PE survives the wash. It is the one
  medium-confidence item in the Option-B film-plane slide (UHMW pads on 316 flat-bar ways):
  compatibility charts list citric acid explicitly, but potassium ferricyanide is only *inferred*
  from the mild-oxidizer class. Soak a scrap ~24 h in the real bath; check for swelling, softening,
  discoloration, and mass change. Fallback if it fails: acetal copolymer (POM-C) pads.
- [ ] **Muslin soak test** — validate the muslin (cyanotype substrate) in the wash: dimensional
  stability when wet, adhesion to the ACM backing sheet, and whether it holds under the perimeter
  magnets. (Paired with the UHMW test — same bath, same session.)

## Before the first deployment (after the build, once the real system has run)
- [ ] **T5 — wash-water check** ([Sensitizer Trials §4.5](sensitizer-trials.md); Operating Manual §5.4) — after
  the built system has run a full wash, sample the totes and send them to an accredited lab for the five
  analyses (fish bioassay, total and free cyanide, ammonia as nitrogen, Title 22 metals, pH). The cyanide
  and ammonia results go on the hauler's waste profile. A bench run on washed muslin can preview it before
  the build (optional).
- [ ] **Lab quotes for T5.** Get quotes from a California ELAP-accredited lab for the five analyses; confirm
  the sample volume each needs. Once quoted, add the cost to `costing.py`.
