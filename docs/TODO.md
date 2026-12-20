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

**Done — film-plane cleanup** (2026-12-15 → 12-16; move off this list at the next update)
- [x] Pinhole centred on the image, X2442 / Z1253.5 (c142ec866)
- [x] TR rail brake: 2× DIN 2093 C disc springs, 304 seat + cup, F3 View C (c142ec866)
- [x] Fab lines: X/Z carriages, J1 spacers, lift-out brackets (c142ec866)
- [x] Rack-back: **option A** (UHMW hard stop at FP_Y on each rail, FP_Y = focus datum) — built 55ad16cae (3D, F2 Detail S, E7, BOM, report, manual 1.9.1); X centring dropped by decision (artistic device, set by eye)
- [x] M4 flat-heads split by grip: seat M4×8 92125A188, rack stop M4×10 92125A190 (198764614)
- [x] Cascade: film-plane-mechanism, walkway, lighttrap, water, ibc-stack, spraybar, electrical, construction, overview re-sent + saved + pushed (2026-12-16); film-plane motion check PASS; EP right lip relieved for the BV-05 handle swing (the pinhole re-centre moved the valve 12mm)

**Side batch — spray-bar review fixes (2026-12-16, rides the same cascade)**
- [x] Carriage clamp screws flipped: heads countersunk in the TOP plate, tapped BOTTOM plate (3D, Sheets 2/5/6/12, report, BOM)
- [x] Sheet 7 center feed: supply hose drawn down the arm, over the ball joint, onto the elbow (matches the 3D route; hand point + hose run now constants)
- [x] Spray-bar sheets on a white background like the other blueprints
- [x] Every blueprint on white: water-system, plywood cut-sheets, support detail (ae09e652b)
- [x] Tidy-labels pass on spray-bar Sheets 1–14
- [x] Beam-clearance dims: Sheet 2 '9mm SPRAY' → 9mm BEAM CLR; Sheet 1 tray drawn on its shims, its 27.5mm (container-floor datum) → 9mm BEAM CLR
- [x] Jet = Sheet 2's side tap (barb at 3 o'clock, sideways neck, orifice down), one SPRAY_JET_* set in 3D + Sheets 1/2/4/6/7; JET TIP 18.1mm and CARRIAGE CLR 2.65mm (bottom clamp plate) dims added
- [x] 40 jets at 104mm pitch (end jets 60mm in, 19mm clear of the fold-back tails; footprints reach 1mm / 25mm past the muslin edges)
- [ ] Jet wet footprint: coverage counts one pitch per jet, but a 90° cone from the 18mm orifice wets only ~36mm — confirm the 110B's real pattern at the bench (stripes between jets?)
- [x] Carriage option 2 (two-piece): 304 angle cheeks through-bolted across the beam over crush tubes, wings bolted to the cheeks; clamp plates + spacers retired; beam raised 6.35mm (top = the old carriage top) → beam 15.35mm, carriage underside (saddle hump) 6.82mm, jets 24.4mm above the floor; Sheet 12 redrawn
- [ ] Ball-joint flange screws drawn as #10 rounded Phillips heads in 3D (90415A129 head) — rides the cascade with the spray 3D flip

**Open — system 2 pile-1 follow-ups (2026-12-19, from the drawing pass)**
- [x] W1 / W2 / W4 / W9 → 3mm (the wall), report legs generated (2026-12-20).

**Open — system 2 pile-2 decisions (2026-12-19)**
- [x] Approved 2026-12-19, DONE in source (models not yet re-sent): BC front plate laps the upright + 2 self-drillers into the bar (bolts/backing plates/nylocs/anti-seize removed; W3 = 2 × 50.8mm, SF 43.7); front bar 2×¾×0.120 (SF 1.42 / 3.80 with mat); FA2/WF4b relief holes; friction mats modeled (19.05mm, ~50 kg; stack top 2,358mm, headroom 29.9mm).

- [x] Resolved 2026-12-19 (2a74a736f): ceiling clash → ¼in SBR friction pads 8634K14 (55.3mm headroom); CJ bolt M12×90 91280A737; grating 10mm off the walls (near/far shifted full depth, left/right 2342, arms 310/510, notch Yd1902–2052); inch machine-screw joints → M6; spray cheek angle + crush tube sourced.

- [x] (2026-12-20, code done — lands with the overview re-send) On the next overview re-send: chem_shelf() reads SHELF_STAY_RISE (not a typed 230); the 3D spill lip is on 3 edges, the report + Sheet 4 say 4 (back lip butting the hinge leaf) — fix with the lip-section decision.
- [ ] hingepanel-sheet2.png needs regenerating after the draw_legend fix (rides the next hingepanel regen).
- [ ] Overview flags 3 model label tips off their part (NEAR WALKWAY, NEAR LIFT-OUT, FAR WALKWAY — nearest part is the optical cone): check those label anchors. (The clash report is back on construction, 2026-12-20.)

- [ ] Confirm the real container's corner post doesn't occupy Yd 0–46 at the end wall (the end-wall D-ring plates sit there). (3028T31 off-axis pull — corridor 60°, side-gap 37° — accepted 2026-12-20: even at half the 2,000 lb rating the tie-down SF stays ≈1.9.)
- [ ] Confirm pack + price for sp-pivot-floor-bolts (91280A722) and source sp-pivot-weld-nut (DIN 929 M12); file the 93625A400 (18-8 M12 nyloc) drawing to confirm the 12mm DIN 985 height.

- [x] (2026-12-20) Re-sourced as 18-8 stainless: `bolt-m4x12` → 91287A113 ($11.36/100); M6 washers (`washer-m6-flat` + `pdh-mount-washers`, one shared pack) → 93475A250 ($6.19/100); `pdh-mount-bolts` → 91292A138 M6×25 SHCS ($14.03/50, Ø10 × 6 head = PDH_MOUNT_HEAD_D/H). Open: `bolt-m4x12` spec counts 4 bolts, qty field 24.
- [ ] Film-plane J5 (corner gusset → 6061 frame, 16× M6, 4 per corner) has no parts line and no nuts — choose length + grade.

**Open — systems 4–6 decisions (2026-12-20 blueprint pass)**
- [x] (2026-12-20) Corridor plumbing panel redrawn from the 3D (panel-layout, electrical Sheets 2/4, floorplan, assembly overview, IBC stacking): rear panel 165 × 2,140mm at X5123 + 165 × 1,575mm pump shirt at X5069 (CPANEL_*); EQPANEL_X/Z_LO/Z_HI/H/W retired (the electrical model's C1 endpoint now reads CPANEL_*).
- [x] (2026-12-20) Corridor pump mounting: the Shurflo 2088 has built-in rubber feet with 4 × Ø5 (0.188in) holes — pumps screw straight to the shirt (report, panel-layout notes, 3D comment).
- [ ] Source the pump-to-shirt screws: 4 per Shurflo 2088 × 4 pumps = 16, through the Ø5 feet into 18mm ply — e.g. #8 × 1in 18-8 SS pan-head wood screws; no parts line yet.
- [ ] PUMP_H_LO / PUMP_H_HI (1370–2270) are stale against the 3D pump column (ACC-01 base Z355 → P-03 ~Z1950); they still feed line-of-sight, weight-analysis and assembly-fab, and the dependency map §1.10 'Height range 900–1,400mm' row is stale too. Derive them from the 3D column.
- [ ] src/models/archive/generate_right_cantilever_study.py still reads k.EQPANEL_Z_HI (retired) — fails if run.
- [x] (2026-12-20) White LED: the tray-center run (X2454, moved off the corridor 2026-10-07) is back on the corridor — 2 tray runs (X600 / 2350) + 2 corridor runs bracketing the aisle (WHITE_LED_*); load, lumens and lux computed (91W / 7.6A, ~290 lux); led-channel 7 → 6. Note: nothing lights the tray beyond ~X2400 now.
- [x] (2026-12-20) Shelf spill lip = 3/16in HDPE × 15mm tall (SHELF_LIP_T/H, from the ll-hdpe-housing offcut), all 4 edges in 2D + 3D; shelf backing plates 8mm → 5/16in, cleat 6mm → ¼in (SHELF_BACKING_T / SHELF_CLEAT_T); 3D stay height reads SHELF_STAY_RISE.
- [x] (2026-12-20) Metric plate vs imperial stock: shelf plates → 5/16in / ¼in; film carriage plate → ¼in 6061 (not yet sourced, so the stock rule applies; axles stay 44/40mm, J1 → M8×20); pinhole adapter stays 6mm (machined).
- [x] (2026-12-20) Film plane: E8 View C now a computed 3.4mm X overlap (far-left bracket stack checked through tilt × swing: rotating parts ≥39mm); rail lip IS needed (nothing else stops the skate walking inboard off the bottom flange) — fabricated ¼in square 6061 bar on each bottom flange, M3 flat-heads from below (F2 Detail L, E5, 3D, parts); E5 note 6 + E6 gap note computed (121mm inboard, keeper gap 2.4 / web 5.7).
- [x] (2026-12-20) Far-left bracket bolts → option A: M12s fitted from INSIDE (head + washer on the flange, nut + split washer outside) — carriage plate stops 5mm short of the heads at FP_Y, head → Ø112 hub 8.1mm (was 1.6); E8, F10 note, 3D, parts, report.
- [ ] Container corrugation depth — DEFERRED until the container is bought (varies by manufacturer); the far-left bolts assume 30mm (at 25mm the bolt grip shortens; recheck the M12×75 length then).
- [ ] Skate roll reaction: the corner load acts 121mm inboard of the rail (~33 N·m per bottom corner) but every roller sits on the rail centerline, so only the 20mm roller contact width (~3 N·m) resists it — the carriage would tip ~8.7° until the keeper meets the top flange. Options: (a) offset keeper/load rollers (contact ~1.3 kN → steel cam followers); (b) vertical-axis guide rollers on the web + a top-flange lip; (c) rely on gib friction (not recommended). The choice may move the lip to the top flange.
- [ ] Confirm SKUs: carriage-plate bar 6061 ¼ × 3½in, 3 ft (4 × 173mm + kerfs = ~701mm); rail-lip bar ¼in square 6061, 4 × 8 ft (pieces 2,244mm; a 6 ft stick is too short); M8×20 J1 = 18-8 FLAT-HEAD (90° csk) hex-drive (not a hook bolt). M3×10 lip screw = 92125A130 (spec PDF not yet in eng-specs). Run check_film_plane_motion.py on the live model (passed at the 2026-12-20 re-send).
- [ ] Optional single-sourcing: SAFE_XS / LED_PANELS X positions (3D only, sheets repeat them); FP lift-out dowel offset 9mm (F2, F9 View D, 3D x + 9); alternate pinholes Ø1.5 / Ø3.0 constants. Electrical model comment '(D, G)' → (D, F) at its next re-send.

**Open — sourcing follow-ups**
- [ ] Tray pickup may draw air: the Boshart foot valve stands upright (Ø32 × 85.6mm, 50.8mm screen from ~Z5), but once the tray drains the water stands only to the gutter floor (~Z7.9) and the 6.4mm well — most of the screen is in air at the end of every drain. Pre-existing (the old well was ~1mm). Decide: a low-profile bottom-draw pickup (strainer plate in the well) vs accepting P-04 losing prime at the end of the drain. Current part: tray-foot-valve, US Plastic Corp 20155 (Boshart 17FVSS-050), $23.77 — owner looking for an alternative (2026-12-20). Waterra SS-13 checked 2026-12-20 — rejected (0.5 gpm inertial-pump valve, threads into 3/8 × 1/2in tubing, no strainer). P-04 is a self-priming diaphragm pump with integral checks, so the pickup needs only a ≥3.5 GPM low-profile strainer at the well floor, no foot valve.
- [ ] Gutter wheel bridge: the 3D sets its top on tray_floor_z (leg 7.1–7.5mm), Sheet 11 Detail B draws 7.0mm clear (= the offset) — sub-mm; align the 3D to tray_sheet_z at the next tray re-send.
- [ ] Tray pan sheet — OUTSTANDING (Metal Supermarkets site down, 2026-12-20): quote 3 × 304 16 ga 2B 72 × 120in sheets (est. $350–490 each; confirm a 72in-wide 16 ga 304 sheet is stocked) and the fab (pressed 6.4mm well, 24 seam holes, 7mm brake offset + rims with dog-ear corners, 2 gutter bridges; est. $500–900).
- [ ] Spray beam arch: bench-accept at receipt — on its two carriage stations, dry, manifold fitted, mid-span rise 1.5 ±1mm to a string line (check_spray_sweep.py margins assume the +1 limit).

**Active thread — manufacturing-ready blueprint pass** (order confirmed 2026-12-16)
1. Hinged panel + light trap — DONE 2026-12-19 (label tidy: HP 1/3/14/16/18 collisions fixed, HP 3 cap labels from stock, HP 19 anchor section now draws the M10 rivet nut + washer from constants; light-trap sheets 0 findings; HP 19/20 'DENSE' accepted — readable, no collisions): (1) drift fixed (Sheet 1 center-zone wording, LT 8 / parts bottom axle beam 50×40, stale rail saddles dropped, frame cuts whole mm); (2) new fab content — DONE: door frame HP Sheet 19 (09f7fbae3), LT cut list LT Sheet 13 (d1a17274b); LT cage to stock 2×2 / 2×1½ ×0.120in (9273eef57); door-frame top brush → 3×1 RHS seal landing, EPDM on all four edges (4ab4a0c60). corner-zone skins Sheet 20 — vertical rib only, floating U-channel edges, slotted rivets (owner pick 2026-12-16). frame weld callouts on Sheet 8 DONE (W1–W5 + schedule, 2026-12-18); door frame → 2×1×0.120in (owner pick 2026-12-17, done); pivot post → 3.500 × 0.250in welded tube, handle stile → 1.500 × 1.500 × 0.120in SS, rim angle → 1 × 1 × 1/8in Al 2× 84in (2026-12-17, done); metric → stock DONE 2026-12-17 (caps 5/16in, mount plates 1/2in, drum channel 9001K428, stub bar 8924K526); mount plates = one 7702N733 1/2 × 10in × 3 ft bar (2026-12-17); bolt flags 0 open (2026-12-17); cap/disc waterjet → Fab quotes; 2×2 cutting plan in parts (panel-rhs-frame); (3) label tidy all 30 sheets; (4) re-send — DONE 2026-12-17 (lighttrap, construction, overview; cheek bolt EDGE flags cleared; 3 advisory bolt flags remain: spray pole-flange screw edge 6 < 7mm, cheek nylocs FLOATING)
   2. IBC frame + walkway — IN PROGRESS (2026-12-20: welds, typed values, label pass done; hand label fixes with the owner) · 3. Processing tray + spray bar — IN PROGRESS (2026-12-20: tray re-plan to 3 panels / brake-offset gutter / pressed well / wheel bridges; clearance sweep; bench-measured arch) · 4. Film plane · 5. Electrical · 6. Optics/pinhole + chem shelf — consistency pass DONE 2026-12-20 (decisions above)
   Label overlaps to fix in each system's pass (tidy-labels + `--overflow --leader-cross`, 45 LEADER-X overall): 1 — HP 1 (Fan B louvre × ply band), HP 2, HP 3 ('1780mm operator' × C-shell, INT. HANDLE on hatching, WALKWAY DECK × 879mm), HP 11–15/18, HP 16 Detail D (EPDM × PULL-OUT strip); 2 — IBC 2 (too narrow: FRONT RETAINING, DEEP-BOX UPRIGHTS, PLYWOOD TABS, CJ), walkway 3 (LONG BEAM + notes overflow), walkway 5, line-of-sight (IBC labels stacked); 3 — tray-slope 1 (CENTER pickup × B); 4 — film-plane E3 (Flat/Swing 14°/28° on one spot); 5 — electrical 3 (pull-cord legend × Duct Z1900), panel-layout + spine view B (PUMP-MOUNT SHIRT × top-caps note), pinhole-wall elevation (EP × BAT, BATTERY BANK × 229mm); cross-system — assembly-fab 1 (balloons 4/5/8 over text), container floorplan (PANEL + DRUM swung × punch-out).

**Done — label tooling (2026-12-17; from the 48-commit "Tidy labels" review)**
- [x] Dimension label gap + end ticks in points (no `offset=`, 808 call sites); notes blocks wrap to their box at draw time; title block = sheet frame (sizes itself at draw time to span the sheet and drop below the content — a limit-widening fit was tried and rejected: it shrank drawings); `tidy_labels --overflow` checks OUTSIDE-FRAME / ON-TITLE-BLOCK / NOTES-OVERRUN / NOTES-ON-GEOM / ON-GEOMETRY / ARROW-X / DENSE; `--suggest` / `--apply` for leader labels; skills updated (density budget, P12). All 33 generators regenerated.
- [ ] Use it in each system's blueprint pass: `tidy_labels.py --overflow --leader-cross --apply <gen>` then crop-zoom. Baseline after the change (all generators): ON-GEOMETRY 279, LEADER-X 40, CROWDED 14, DENSE 12; OUTSIDE-FRAME / ON-TITLE-BLOCK / ARROW-X 0. Biggest: plywood cut-sheets 96 (Sheet 2: Sheet C/D labels collide — pre-existing), electrical 61, film plane 42, IBC stacking 22, hinged panel 15.

- [x] panel-u-channel firm: McMaster 9001K936 (6063, 3/16in slot × 0.41in leg — the 3.18mm skin floats with ~1.6mm play), 17 × 8 ft @ $18.77 = $319 (2026-12-17; was est. $120–200).
- [x] Corner-skin edge channel BONDED (option A, 2026-12-17): 9001K936 inner leg on the frame face with DP8010 (3 cartridges), skin 3.2mm off the face (HP_UCH_* / HP_SKIN_STANDOFF); Sheet 20 section + notes redrawn. Panel rivets → 97525A425 (grip 0.188–0.250in fits the 0.245in surround lap and 0.25in rib lap; 97525A435 didn't), 3 → 2 packs. DP8010 kept over VHB tape (confirmed 2026-12-17).
- [x] 3D corner zones modeled true (2026-12-17): corner_beams + corner_skins (HP_CORNER_BAYS) replace the 40mm blocks in lighttrap/overview/construction — 2×2 frame, skins 3.2mm off each face (63.5mm skin to skin), bonded 9001K936 channels, ribs; overview now draws the fixed left box (near_leaf). Transport swing 0 hits; closest corner part swung = X+102.7 (EPDM top seal still governs at X+66). Sheet 20 cut sizes corrected to the bay + slot overlap.
- [x] Corner interior-face clashes (2026-12-17): NOTCH — the interior stile-side channel stops HP_NOTCH_CLR (3mm) short of the Z1900 cam-latch bar + the 3 pivot hinge brackets and the interior skin is notched round each (HP_SKIN_NOTCHES; 3D + Sheet 20 note 6). Re-send lighttrap/construction/overview pending (with it: drop the now-unused PANEL_FAN_BAND_Z import in generate_sketchup_model.py + refresh interference-report.txt on the live overview).
- [x] Near corner skin bottom edge (2026-12-17): Option A — the exterior bottom channel bonds to the Fan-B ply face, the interior one to a 33 × 38mm cleat (2×4 ripped) along the ply's interior top edge, both with G/flex 650 (panel-gflex), not DP8010 (Sheet 13 Detail C, Sheet 20 note 7). Fan-B band = the 3D's X (exterior face flush at X0): now bare 18mm ply set INTO the near bay (415 × 890 cut, stile → jamb, on the bottom beam) on 6 welded flat tabs + M8 tee-nuts (Sheet 13 Detail B redrawn, Sheet 11), its HDPE skins dropped (Ventilation Sheet 3); the 40mm envelope + its beam/stile overlap are gone; the Fan B duct still mounts at the old X40 until the re-send: apply scratchpad electrical_fanb.patch (generate_electrical_model FAN_B_BAND_T 40 → PANEL_FAN_PLY_T) with the live interference report. Movable weight 274 → 268 kg. Re-send then also covers electrical.
- [x] Fan B CL stays at Yd416, 24mm toward the stile of the band CL (Yd439.8) — kept (2026-12-18). The band is bare painted ply, no HDPE skins (confirmed 2026-12-18); the louvre adapter-plate screws drop to #10 × 3/4in so they stay inside the 18mm ply.
- [x] Bolt-edge flags (2026-12-18): the Fan B tee-nuts were still modeled for the old 40mm band (barrel 3mm into the duct flange) — now flush-counterbored with a 10mm barrel (TEENUT_M8_*), 3D adapter screws at 3/4in; Box→frame bolt in its spacer sleeve sanctioned. Re-sent; 0 OPEN.
- [x] 2D corner thickness (2026-12-18): the swinging corners now draw true — 2×2 frame + floating skins, HP_CORNER_ENV_T 63.5mm skin to skin (HP_CORNER_X0/X1); PANEL_CORNER_T (40mm) now means only the fixed left box + ply. Hingepanel Sheets 2/3/4/12/16, assembly overview + fabrication, electrical Sheet 2; the far corner ends at the pivot (no fixed far strip, as the 3D); report zone table. EPDM perimeter seal width 40 → 38.1mm (McMaster 8694K97).
- [x] (2026-12-18) Stale in the assembly overview's operational view (seen 2026-12-18): 'Cam latches ×4 (Southco C2-33)' at Yd200/653/1709/2162 — the design is 2× McMaster 1619A74 at HP_LATCH_YD; the side elevation draws the container wall as a literal 40mm rectangle. — fixed: one marker at HP_LATCH_YD / HP_LATCH_FACE_X labelled from HP_LATCH_ZS; wall + door from WALL_T / CARGO_DOOR_LEAF_T.
- [x] (2026-12-18) Overview light_seal() draws a 4-sided perimeter EPDM; the lighttrap model and report have brush top + apron bottom — reconcile the overview/construction seal with the lighttrap. — resolved: EPDM on all four edges by design (top brush replaced by a 3×1 RHS seal landing under the frame top); overview strip moved from the ceiling to the panel top, all seals drawn at the closed gap HP_EPDM_GAP.
- [x] (2026-12-18) SKU: IBC side-board bracket screws (bracket-tek-screws, SP2) — McMaster 82° flat-head self-drilling screw for steel, 1/4in or #12, 3/4–1in long, #5 point (or rated for ≥0.31in metal), head ≤0.18in tall, 410 SS or corrosion-resistant coated; 32 needed. Est –45 until firm. — chosen: McMaster 92485A705 (1/4in × 3/4in flat-head thread-cutting Type F, 410 SS, $8.89/25 × 2); no flat-head SELF-DRILLER on the shortlist, so the post is drilled #1 first.
- [x] (2026-12-18) On the next corridor-model change (it needs a live interference report): `generate_corridor_water_panel.py` side-board bracket comment still says "CSK self-drilling screws, SP2" — SP2 is now the 92485A705 thread-cutting screw. — done with IBC_BAR_ZS.
- [x] (2026-12-18) Far-end drift (seen 2026-12-18): report §5 ('Two narrow strips stay fixed… the far strip'), §6 path #2 (far strip Yd2287–2362 'which carries the pivot', cut seal down each cut), the door-frame table 'cut-seal landings 2×', operating manual (cut seals at Yd180/2287), parts panel-epdm-gasket ('2× vertical cut seals at Yd180/2287') and HP Sheet 3 Detail D subtitle still describe a FIXED far strip; HP Sheet 1 still draws "FIXED FAR STRIP (Yd2287–2362)" + "CUT @ Yd2287" and labels both corners "40mm CORNER ZONE" (swinging corners are HP_CORNER_ENV_T 63.5). The 3D (lighttrap far_leaf, 2026-08-31) has none: the closed leaf's pivot edge seals on the far-wall EPDM + a pivot-corner seal. Reconcile the docs to the 3D (Sheets 4/8/9 already done). — RESOLVED the other way: the 3D left a full-height slot Yd2287–2324 at the door plane (a light path), so a FIXED FAR BOX (mirror of the left box, Yd2293–2362, HP_FAR_BOX_*) was added to the 3D + HP Sheets 1/2/4/8/9 + overview; the report now says "fixed far box".
- [x] (2026-12-18) Light-trap content drift (found by the 2026-12-18 label pass): LT Sheet 13 cut list still lists the drum opening-edge channel as '10×15×2 6063-T5' (Sheet 3: 1/2 × 1/2 × 1/8in) and the mount plate as 'Ø240 × 12' (1/2in = 12.7 elsewhere), with typed-in '2134 → rolled', 'R377.5', ring_deg = 93.3 and '@120' — derive from constants. Sheet 1 plan inset cites 'detail Sheets 2 & 6' (6 is machined parts). Sheet 8 note has an unbalanced ')'. Sheet 4 note 5 'supersedes the extrusion weld' (history). Sheet 9 note 2 shows the internal key '(ll-beam-notch-seal)'; Sheet 9 notes at fs 5 (< 7). — fixed: cut list from the constants (9001K428 1/2 × 1/2 × 1/8in channel, Ø240 × 1/2in plate, ring arc/length, rim R374.5 — the typed R377.5 was stale), Sheet 1 → Sheets 2 & 3, paren, history + internal key removed.
- [x] (2026-12-18) Hinged-panel content drift (found by the 2026-12-18 label pass): Sheet 2 cross-beam label 'Ø240/Ø130 revolve bearing' vs the SKF 6215 bearings on Sheet 1; Sheet 7 'Ø800 housing OUTER SKIN 5mm' — check against the housing spec; Sheet 6 notes say both 'extrusion-welded seams' and 'No extrusion-weld' (and use bullets, not numbers); Sheet 14 'NOTES' title lacks the colon. — fixed: Sheet 2 names the SKF 6215 + its ring; Sheet 6 notes numbered, caps "riveted, not extrusion-welded"; Sheet 7 skin 3/16in HDPE (LT_HOUSING_T 5 is right); Sheet 14 "NOTES:"; Sheet 1 corner zones read swinging 2½in + fixed box 40mm.
- [x] IBC content typed values (2026-12-20): RHS size, tote face width, D-ring clip size now read from constants; the rest of the 2026-12-18 list was already fixed. Walkway sheets next.
- [ ] Tray research record (TBS-RES-TRAY, the evaluated PP alternative): z_low / sump typed (20 / 150×20 vs PROC_TRAY_SUMP_W 180), fall drawn with PROC_TRAY_PITCH 10 (~1:220) under a '1:200' label, Sheet 2 leader says '12× M6' over 6 drawn bolts, lap seam typed — low priority (a research record, not a build sheet).
- [x] (2026-12-18) Plan-view handedness (2026-12-18): a plan seen from ABOVE with X (into the container) up the page needs Yd right→left. Hinged-panel Sheet 2 (and other X-up plans — Sheet 4, overview plan, stacking Sheets 3/5) may be drawn from below; audit each and flip where wrong. — DONE: 8 views flipped (HP S2 + S14, walkway S5 + S10 pieces, spray-bar S11, film-plane F9 View D + F10 A/B, pinhole-wall plan); one-side-of-a-pair captions named on IBC plates 1/4, walkway S8, spray-bar S10/S12. Open: ventilation S2 Fan A duct plan likely from below; spray-bar S6 Detail D "looking up" (add REFLECTED or mirror); film-plane E9 View B titled PLAN but is a face view; grp-cutplan swap=True transposes the asymmetric left/right pieces — check grit face.


**Parts-coverage audit (2026-12-18) — blueprints/3D vs parts.py; decide + fix (one re-send at the end)**
- [x] IBC / walkway / tray / spray — MISSING: M12 nylocs (BC-C 8 + BC-W 8 SS, CJ 4) + SS M12 flat washers (16–32) + 8 zinc for CJ (registry says nyloc 'NOT USED'); anti-seize (16 SS M12); SP1 = 16× 1/4-20 flat-head machine screw + 16 more tee-nuts (side boards); P-clip screws ~130× #10 × 3/4in pan-head (none registered); right-walkway beam-lock TEK ×4; thread-locker for FA2 (8) + WF4b (20); WF4b split washers ×20 uncounted; foot-valve 4880K61 adapter (4th?); walkway steel finish (none specified); sealant for the 89 exterior M12 wall bolts; HDPE-to-HDPE shim laminating (PL Premium won't bond). — DONE 2026-12-18: all registered as estimates with full specs (nyloc-m12-ss, washer-m12-ss 93475A290, nyloc-m12-zinc 94645A230, ibcf-antiseize, sp1-screws + tnut-quarter 12→16, pclip-screws #14 × 3/4in ×123, rwk-beam-tek, wall-bolt-sealant (81 bolts), walkway-paint, ll-dp8010 ×3 on the tray; thread-locker reuses fp-threadlocker; WF4b split washers counted; the foot-valve adapter is already pvc-adapter-half's 48th). The open tails are closed: DP8010 shim-to-floor bond + DP8010 gun (2026-12-18); the film plane's 24 installed wall bolts (16 saddle + 8 far-left bracket; the "28" counted the 4 spares) joined the shared sealant, 113 bolts, still 2 cartridges (2026-12-19).
- [x] IBC / walkway / tray / spray — QTY/SPEC: grating clips Sheet 10 = 54 vs registry 30 (~$270); WF3 = 12 bolts in 3D/plates vs 20 in report/registry/walkway_load.py:274 (nuts/washers 24, sleeves 73→65); right-walkway M12 set priced twice (~$53); wall-cleat bolt drawn M10 (r5) in 3D vs M12 spec; bolt-m12x65-ss spec stale (vertical BC-W); SP2 still '#14 TEK' in ibc-stacking-report:218, pump-support-brackets spec, Plate 6 + note, ibc_frame_cutlist.py:176; half-lap 'M5 flat-head from the top' vs report §3.4 '#14 TEK from below'; half-lap screw 316 (93395A313) vs '18-8' on Sheet 5 / walkway §10.1; spray feed hose 10ft vs ~4m needed; ibcf-rhs lumps 50×20 bars with 2×2 SHS; corridor-panel-fasteners carries a SPAX lag SKU for #10 wood screws; small text drift (tie pitch 300 vs 312, jet pitch 100 vs 104, ties gray vs UV-black, silicone 'gasket strip', bolt-m6x20 cites retired part, 'M12×65' wall-hanger comment = M12×70). ORPHAN: walkway-right-bearer 192in stick (~$107). — DONE 2026-12-18 except the grating clips: WF3 = 12 (3D) now in registry/report/walkway_load (derived, WF3_WALL_BOLTS), sleeves 65; RWK set priced once at the shared-pack rate; wall-cleat bolt modeled M12; BC bolt spec, SP2 text, half-lap 18-8 + §3.4, hose 20 ft, ibcf-rhs split, corridor-panel-fasteners, text drift fixed; 192in bearer stick deleted (60in → bracket-angle-stock, water). OPEN — grating clips: with every piece corner clipped the minimum is 32 (no intermediates) > 30; sharing one clip across each butt joint gives 30 at a 1,219mm (48in) pitch — owner decision (registry 32+, or shared joint clips + 48in pitch, or keep 610 = 54). — Grating clips DONE 2026-12-18: corners only, data-driven (WALKWAY_GRATE_CLIP_N = 4 × 9 clipped pieces = 36 — the far deck is 2 pieces at its seam, so 36 not 32), Sheet 10 + report + registry from the count. HDPE shim-to-floor bond → DP8010 (PL Premium dropped), DP8010 gun + nozzles registered.
- [x] (2026-12-18) Hinged panel / light trap — MISSING: bay-wall edge L-angles (2× 2094, 3D + HP S2; a 3D comment calls them retired); apron-base brush over the cage sill (3D + S8/9 text, no part — or drop it); door-frame M10 anchors ×14 (+ S8/9 draws 10 more on top/threshold vs S19/3D — pick one); fixed-box + strike doubler + bridge tab plate stock (~1 sheet 4mm); 12mm fixed-left ply (none registered; cut sheets carry an orphan 18mm 'Fan-B fixed side part'); pivot hub tube Ø112 × 1870; pivot thrust collar Ø150×25 (not on S10 either); 3 hinge-bracket blocks; LT bearing seat ring (6061 Ø240×38.7) + collar (A36 Ø240×32.7) stock; 2 stile end plugs; rim-angle→cap rivets ×30 (11.1mm grip — no pack covers it); drum opening-channel rivets ~32 (12.7mm grip — none); H-mullion L-clips ×8 + M8 nuts/washers; 1590A13 latch screws ~32–48 #6; stay wall bolts 8× M16×90 + nuts/washers/locks and pivot-plate 8× M12 (~×40) only as fab-lot prose; primer + paintable seam sealer (W5) for panel/door/swing; Fan-B screws/tee-nuts/flange bolts; holder-rivet backup washers (no SKU). — DONE 2026-12-18: all registered (estimates, full specs): door-frame-anchor-bolt/-washer/-rivnut (14 M10, stiles only), door-box-plate (8 ga), door-fixed-left-ply (12mm; the orphan 18mm Fan-B fixed side part removed from the cut sheets), sp-pivot-hub + sp-thrust-collar + sp-pivot-machining (split out of sp-pivot-post; collar now called out on HP Sheet 10), sp-hinge-bracket-stock, ll-ring-stock + ll-collar-stock, ll-stile-plug-stock, panel-bay-edge-angle (kept — drawn in 3D bay_wall_edge_l_strips + Sheet 2), apron-base brush + holder (ll-wiper-brush/-holder panel ×1), H-mullion L-clips from the ll-channel-strip offcuts + ll-mullion-bolt/-nut/-washer-m8, sp-pivot-plate-bolts (M12×40 91280A720), sp-stay-wall-bolt/-nut/-washer/-lock (M16×90), panel-primer + panel-seam-sealer, Fan-B Sheet 11 hardware in panel-fanb-band-fix, ll-holder-washers; rim/channel/H-mullion rivets = ll-rivets-long (0.375–0.500in grip, 130). panel-apron-latch-screws (#6 × 5/8in SS, 32). Open: apron-base holder (12.2mm) taller than the 10mm gap it closes — Sheet 16 doesn't detail the mount; L-clip → mullion fixing not drawn.
- [x] (2026-12-18) Hinged panel / light trap — QTY/SPEC: panel-surround-rivets 200 vs ~280–344 drawn (+ shared 97525A425 demand ~380–440 vs 300 bought); ll-holder-rivets 97447A015 grip 0.063–0.125 vs 4.45mm stack (97525A420 fits); ll-rivets-housing rationale stale; panel-u-channel 17 sticks/40m vs ~15m drawn (+ panel DP8010 ×3 oversized); lightlock DP8010 ×1 likely short (~2–3); EPDM rolls don't budget the 2 drum-side seal baffles (~+1 roll); sp-stay-spacer 8 vs 4; ll-hdpe-housing + ll-pp-drum 3 sheets vs 2 each (drum 1852-wide blank needs a seam S3 doesn't draw); panel-paint 1qt vs ~2–3qt + primer for the whole frame; ll-fasteners M10 CSK lengths/series (F2/F3 M10×35 can't reach through 38.7/32.7 seats as drawn; F7 91280A370 is hex not CSK; nylon 'shoulder' washers are flat); SKF 6215 ABEC-1 vs C3 on S5; 1619A74 tab hole Ø1.65in (spec says 11/16); S19 drills box-bolt holes in the LEFT stile only (far box needs the right too); rim radius 377.5/374/374.5. — DONE 2026-12-18: surround rivets 2 → 4 packs (358 drawn; shared 97525A425 436 of 500); ll-holder-rivets → 97525A420 + washers; ll-rivets-housing rationale (24 ring rivets; ll-rim-rivets merged); panel-u-channel 17 → 7 (≈15m) + panel DP8010 3 → 2; housing + drum HDPE 3 → 2 sheets each, drum seam drawn on LT Sheet 3 (extrusion-welded butt at mid-arc, 2× 926mm half-blanks, 309mm clear of the holder lines); sp-stay-spacer 8 → 4; panel-paint 1 → 2 qt + primer; ll-fasteners split (F2/F3 → M10×50 / M10×45 ISO 10642 10.9, F7 + nylon washers removed); SKF 6215 → C3; 1619A74 hole → Ø1.65in in the spec; HP S19 drills the right stile too; rim radius R374.5 from LT_CAP_OD. Open: lightlock DP8010 ×1 likely short (~2); EPDM roll for the 2 drum-side baffles not budgeted; brush-holder rivets — LT S4 inset says ONE per line vs ~72 in the registry.
- [x] (2026-12-18) Hinged panel / light trap — PART-NUMBER: HP S7 Detail B 97525A435 vs registry 97525A425; ll-fasteners part_no 91294A328 not in its spec; report §8 silicone 7587A3 vs Maxisil; report §8 stub '75mm round bar' vs 1045 Ø5in; report §3.4 'stainless' M10 vs black-oxide. ORPHANS: ll-fasteners F7 housing→panel M10 + nuts; 18mm Fan-B fixed side part; panel-b2-bay EPDM lip. UNSURE: HP S2 'doubled brush seal' labels (EPDM bulb elsewhere); report §2.2 'top brush', §2.4/2.5 stiffener grid; 3D 'Near bay rivet' ×8 vs S13 tabs; drum transport pin (light-trap-selection.md:78); LT S1 'Ø116 lower flange' + grub-screw count; Al ring isolation pad. — DONE 2026-12-18: HP S7 Detail B → 97525A425; report §8 silicone → Maxisil, stub bar → 8924K526, §3.4 seat screws black-oxide 10.9, §2.2 top brush → seal landing, §2.4/§2.5 grid → 4 vertical ribs (weights re-injected), HP S2 brush labels → EPDM cut seals, LT S1 lower stub flangeless + 4 grubs, sp-pivot-mounts + §5.5 all-welded brackets; F7 + panel-b2-bay EPDM lip removed; Al ring hard-anodized Type III + Tef-Gel (no pad). Open (unchanged, findings only): 3D 'Near bay rivet' ×8 conflicts with Sheet 13 (tabs + M8 — a 1/8in rivet can't grip 18mm ply) → delete from 3D; drum transport pin (light-trap-selection §4 'drum pinned for the move') has no part or drawing; upper retainer M10×25 vs the M10 ×16 tapped depth (needs ~20mm or M10×20).

- [ ] Design + draw the drum transport pin (where it engages drum↔housing/cage, how it's stored when not in use; owner wants a before/after proposal diagram) — part is an estimate until then (`ll-drum-transport-pin`, $25–60).
- [ ] Confirm the Eagle SGN-113 web/flange wall on receipt: the H-mullion L-clip rivets (97525A425, grip 4.78–6.35mm) assume clip 3.2 + web 3.0mm; a wall over ~3.1mm needs a longer-grip rivet. Detail B shows the web faces inside the slots — confirm where the clip leg lands at the mullion end (clear of the panel/band edges).

**Queued — parts simplification pass (requested 2026-12-18)**
- [ ] Too many one-off parts: go through `parts.py` by type (fasteners first — screws, bolts, rivets, rivnuts, washers; then stock bar/angle/tube, seals, adhesives) and collapse application-specific SKUs onto shared ones wherever one part can serve (same thread + a length that covers both grips, one rivet grip range, one EPDM/foam stock, one angle/tube size). For each merge: confirm fit against the datasheet, update every 2D/3D view + report, and buy whole shared packs. Start from `fastener-standardization.md` (the 2026-09 pass) and report the SKU count before/after.
  - [ ] Tag every stainless (304/316/18-8/17-4/410) part WET-ZONE (tray, spray bar + carriage, anything over the tray, wet-zone fasteners, processing-touched parts, machined/threaded/sliding parts) or DRY-ZONE (frames, walkway, door/panel structure, stays, brackets, film-plane structure away from the tray, dry fasteners); list dry-zone candidates that could move to mild steel with their cost delta for the owner to pick. Rationale: rust/iron contamination on cyanotype prints (ferricyanide → Prussian-blue spots) + coating fails at chips/holes/welds/bolted joints; chemistry is chloride-free so 304 suffices in the wet zone.
- [ ] Dry-zone mild-steel finish — decide Rust-Oleum paint (current, field-repairable) vs powder coat (batch lot charge ~$100–300, better wear/handling) per part group; decide during the parts simplification pass.
**Parked — waiting on the owner (sourcing / inspection)**
- [ ] Source: TR disc springs (DIN 2093 C 18×9.2×0.45, h0 0.6, 1.4310, ×2); X/Z carriage stock (304 rect bar 2 × 2½in 1 ft; 304 flat ⅝ × 2½in 1 ft); rail-brake seat parts (304 angle 1½ × ¾ × ⅛in, M4 rod; M4 flat-heads firmed 2026-12-16)
- [ ] Fab quotes: drum hub stubs (turning) + waterjet the 2 drum caps (Ø749 from the 5/16in plates) and the 2 Ø240 mount discs (from the 1/2in 10 × 10in plates) + the existing fab-estimate lines — see *Fab estimates* below
- [ ] Phase 1 fit-up: set out the fixed door frame from the ACTUAL cargo-door inner face (not flat — lock rods, keepers, hinges); shim/notch to keep the seal face flat + plumb; confirm the frame clears the closed leaves by 10mm (construction 1.9, HP Sheet 19 note 6)
- [ ] At receipt / fit-up: D-ring overall width (3028T31, drawing 2-9/16in vs brief 3-5/16in; modeled 84.1mm); uxcell axle-pin cotter-hole ≤3.55mm from tip; stay hook-jaw take-up (~1in spare at the 912mm stay); DIG 110B jet head size + spray pattern at the 24mm orifice height (stripes between jets?)

## 🗂️ Priority index (working order — update as items close)
Groups over the items below; each line names the item's section. P1 done (2026-12-07).

**P2 — 3D model + drawing defects** (in progress)
- [x] Taller corridor side boards (2026-12-08: far boards match the near pair; near and near-upper stay two pieces) — *Pipe clips on standoff blocks*
- [ ] Blue outlet cap dimensions — DEFERRED on Snyder (drawing request or measure)
- [ ] DC busbars (registered 2026-12-10; 2307 = 2303 + 2715 cover; model + Sheet 5 at the true 155 × 31.75mm, ribbon re-routed — re-send electrical): 150A bars sit under the 200A main fuse; shore-charger leads modeled 2026-12-11 (red up into slot 10, black onto neg-bus screw (0,3)); still pending — confirm the charger's factory lead gauge at install (7113K459 rings assume 12–10 AWG) — *EP / fuse block (2026-12-10)*
- [x] Inverter DC − return (done 2026-12-10: 8 AWG − return at Yd48 down the battery − lane, in cct_e_feed); route a 40A cable from the inverter to the (−) busbar, clear of the PV + battery risers — *EP / fuse block (2026-12-09)*
- [x] Tote-top hoses with unsupported spans — accepted as-is 2026-12-11 (stay on span_allowlist.txt) — *Unsupported spans*
- [x] Re-send the stale models after the EP rework — done 2026-12-11 (all 11 current) — *Model cascade*
- [x] X1 free span · BV-01/BV-03 through the side boards · spine-top X1 clipping · cables inside ply · construction apron ghosting · light-trap left-walkway cantilevers · draw_pipe_path 180° elbow · `--solids` model-wide pass · label leader rule on every model

- [x] Spray-arm joint (igus GFSM-10-AG-ES, built 2026-12-11): M10×1.5 18-8 SS jam nut = McMaster 90710A125 — *Spray bar*

**P3 — Parts + sourcing (desk work)**
- [ ] Phone/quote items, DEFERRED until ordering (2026-12-11): Belleville Springs S1892045 × 4 (fp-tr-brake-springs, 1.4310 TR brake disc springs — quote requested 2026-12-19, slow; record the price in parts.py when it arrives); ECMDI 8in gasketed end cap + 351924A price; Lenox Laser pinhole quote (SS-3/8-DISC ~2150/1500/3000µm); SK Grimes lens-board drilling
- [ ] Spec sheets: Cary breather (no sheet published — request with the order); spec-sheet audit of every part vs the models. 2026-12-09: 116 parts now link their eng-specs sheet; McMaster sheets are filed under the exact variant number, so a part can be on disk under a sibling number — 2026-12-09 peeked each family file and linked the ones whose dimensions match (7767T236, 7767T761, 8992K797, 8497K273, 8576K232, 6775T373, 14835A33, 74405T126). McMaster complete; 7467A36 + 1086N12 have no McMaster drawing (catalog spec recorded); Grainger 795M51, 2EYP1, 398ZW9; US Plastic 22136, 22365, 22210, 30754; Snyder 34700795; FM25W-KIT + the 3 cartridges; SKF 6215-2RS, 51118, igus JFM-9095-100; Blue Sea 5005 (MRBF fuse); Renogy 50in tilt mount; IP65 box B08282SQPT; MC4 bulkhead; HitLights LED strip; NEMA inlet; W5320 outlet
- [ ] Lighting relay + pull-switch parts on arrival: drill each 6515N11 cover to the 6969N11 neck nut (thread not on the drawing); cable sourced 2026-12-11 (Syston 5703-50WH 18/4, 5.0mm OD + 5602-SB-GY-50 18/2) — *Lighting (2026-12-09)*
- [x] Whole-pack pricing audit — done 2026-12-11: 19 single-system pack-sold parts now cost whole packs (+$110)
- [~] SKUs (2026-12-11): 31 candidate SKUs recorded from search listings (tools, safety, door hardware, paint, flashing, clips, fasteners) — confirm prices at order; still open: funnel + stirring-rod set (not found), Renogy 10 AWG MC4 extension, 40 ft RNG-EXTCB-40FT-10-US (pair or single, price, and whether it replaces the 11 ft Signature Solar run), interior matte-black latex; over-budget candidates: roller tray ~$19 vs $5, extinguisher $52 vs $40, edge sealer $26 vs $10, foam brushes 24-case $27
- [ ] Small adds: camlock dust-cap retaining chain (uncosted) · offcut shim blocks on the cut sheets

**P4 — Design explorations (start only on request)**
- [x] Externally mounted components inside the shipping envelope (X-ports + EP box done 2026-12-08; the rest parked by decision)
- [x] Solar-panel stowage + tie-downs (2026-12-08: on edge against two rest rails on the filter-skid ply, walkway Sheet 1; ACC-02 raised 50mm)
  - [x] 50in tilt mount fits the RSP200DC (1262 × 764mm, in the 550W range; rails along the long edges) — check the frame holes vs the bracket slots on the real parts; stowage kit firmed (2026-12-11).
- [x] parts.py zone tags + BOM zone filter — done 2026-12-11: 6 zones (pinhole-wall · left · right · far-walkway · center · whole-container), a Zones column in the master BOM, a cost-by-zone table, `parts.py --zone <zone>`
- [~] Cooler inlet (2026-12-08): fabricated two-turn light-trap baffle box on the pinhole wall's inside face (Ventilation Sheet 5, owned by em.cooler_inlet() like the fans) + gasketed push-in coupling on the flex + gasketed push-in end cap. Clears the 56° transport swing (check_swing_sweep.py).
  - [ ] Firm the 8in gasketed coupling + end cap SKUs/prices (ECMDI 351924A family) and size the box's seat ring to the coupling as bought.
  - [ ] Flex duct: F6IFD8X300 (silver jacket) is catalog-rated indoor-only; ThermoHose 1399 (outdoor, UV) is the candidate — confirm it is opaque in sun.
  - [ ] Commissioning light test: cooler running in sun, duct plugged in, cyanotype strip at the box outlet in the closed container for a session — expect no exposure.
- [x] Lockable cover over X1/X3/X4 — closed 2026-12-08: the ports sit in a recess box inside the envelope; no cover

**Deferred (needs parts / container / build):** BV-01 / BV-03 positive fixing (decide at construction, 2026-12-07) · tote measurements · container corrugation + floor-anchor sub-plates · physical validation tests · firm-at-build prices · blueprint leftovers (front-bar joint crush, right-walkway wall-cleat blank)

**Housekeeping:** brochure `#section-total` link → unpin fpdf2 · delete `.venv-py39` · remove dead legacy water branches (`_side_entry`, `BROWN_TAP`, …)

---

## Report restructure follow-ups (2026-12-14) — open items the cleanup couldn't settle without a decision or a constant/3D change
- [x] (2026-12-14, gated) IBC `ibc_frame_cutlist.py` is stale (feeds the report's cutlist block + frame Sheet 7): upright 2,268/2,284 vs 3D 2,260 (foot on the 8mm sub-plate); foot plate still 150×150 4×Ø12 (should be 150×100.8×12, 2×Ø14 at 100mm); "Wall joist hanger" row still Simpson U-pocket (now 4mm inside plate + 8mm L-cleat); missing the 8 wall-end L-cleats (16 total — parts.py says "confirm 8 vs 16"), the sub-plate, 12 side-panel L-brackets, 4 ribbon cross-beams.
- [x] (2026-12-14, gated) IBC `ibc_frame_load.service_loads()` hardcodes walkway-arm reach 325mm; constants give RWK_X_UP − RWK_X_L = 344mm (its own arm_notch_check uses 344) → §3.4 figures + Sheet 5 dim chain understate the moment.
- [x] (2026-12-14) IBC front feet: report says they reach ~25mm under the tray edge; generators/Plate 1 shift them +11mm (IBC_FRONT_FOOT_DX) to clear it — which is right?
- [x] (2026-12-14, cleat now from the plate face, 66 long) IBC 3D: the wall-end L-cleat (Yd 0–70) overlaps the 4mm inside plate in `tote_restraint`.
- [x] (2026-12-14, M12_CLR_D 13.5) Walkway plate holes: plate schedule (walkway_load.py) + tolerances say Ø13; Sheet 11 draws 14mm clearance — pick one.
- [x] (2026-12-14, comment → M12) `LEFT_WK_CANT_FOOT_BOLT_N` comment says M10 floor anchors; drawings + WF4b say M12.
- [x] (2026-12-14, removed) Operating manual 5.5.12 "Cap the other exterior ventilation duct stubs" — there are no exterior fan duct stubs (louvres only); reword.
- [x] (2026-12-14, gated — 4 boards) Plumbing: the 3D builds a 4th (far-upper) pump-support board (16 brackets); parts.py + Support Sheet 1 have 3 boards / 12 — decide; P-clip count 46 (report) vs 39 (Sheet 2) unverified.
- [x] (2026-12-14, Spray-bar Sheet 12) Spray bar: no fab drawing for the beam clamp plates + spacer blocks (Sheet 9 notes it).
- [x] (2026-12-15: SPRAY_CLAMP_* constants; ¼in plates, M5×50 flat-heads up into a TAPPED top plate (no nut — a top nut hit the walkway steel), split ½in-square 6061 spacers round the wing, holes ±26, csk Ø11; §3.6 rewritten) Spray-bar clamp conflicts found drawing Sheet 12: plate 3mm in 3D vs ¼in in parts/Sheet 2/report; the spacer passes through the carriage-plate wing in 3D (split it or notch the wing); bolt M5 (3D, Sheet 10) vs M6×20 (parts, Sheet 2 — too short for the ~51mm stack); Sheet 10 carriage plate holes ±31 vs 3D ±23.05 (38.1-wide plate); spacer stock (parts: 25mm from 3/16 sheet vs an 8×30×38 block; Ø5.5 in 8mm leaves 1.25mm walls); csk Ø9 vs ~Ø10.4 for an M5 flat head; report §3.6 'nuts top and bottom' + stale stack-up; no SPRAY_CLAMP_* constants (3D + 2D both use literals).
- [x] (2026-12-14, LT_HOUSING_RIVET_PITCH 150) Light trap: housing rivet pitch needs `LT_HOUSING_RIVET_PITCH` (150) in tbs_constants and `LT_HOUSING_RIVET_N` re-derived (stopgap constant in generate_lighttrap_diagram.py) — touches the 3D light-trap model.
- [x] (2026-12-14, 1,867 / 87mm facts; stay eye designed — 3/8in 304, Ø17, HP Sheet 18 Detail D) Light trap: drum clear height between cap inner faces is 1,867mm (not 1,883) → the "operator by 103mm" margin is 87mm; wall-anchor stay eye has no defined geometry (3D 30×55×30 block).
- [x] (2026-12-14) Sheet E9 (generate_film_plane_mechanism.py): "rubber faces on both parts" (magnets are powder-coated steel); View B "cut to the tray" (cut to the frame less 20mm a side).
- [x] (2026-12-14, parts:cost: + ratchet 0) Electrical raw $ in prose → costing placeholders: §5.1 ~$200/+$15, §5.2 ~$350/+$350, §5.4 ~$95, §6.2 ~$84/~$81/~$15 (channel figure stale for 4 runs), §8 ~$450.
- [x] (2026-12-14, facts magnet_n_long/_short, magnet_tape_len_m (new 'm' display), muslin_frame_inset_mm; film-clamp report placeholders) Possible new facts for the muslin mount: MAG_N_LONG, MAG_N_SHORT, MAG_TAPE_LEN, MUSLIN_FRAME_INSET (film-clamp + tray reports carry raw 28/11/12.1 m/20mm).
- [x] (2026-12-14, fixed in 3D + cut list) IBC 3D bugs (cut list + Plate 7/9 follow the 3D, so fixing the 3D makes the gate fail until the cut list follows): wall-end L-cleat starts at the wall face → overlaps the 4mm inside plate by 4mm (start at the plate face or make it 66 long); ribbon cross-beam spans RWK_X_L→RWK_X_R (245) straight through both hollow long beams — W6 implies it butts between them (143.4), and its top is 2.5mm above the ribbon pipes' bottom; front retaining bar drawn 50.8 tall vs IBC_FRONT_BAR_W 50.
- [x] (2026-12-14: 100mm kept; solid 20×35 bar; weight from the cut list ~137 kg) IBC decisions: keep the derived 100mm CJ end-plate lever (SF 29) or the conservative 65mm; the narrowed front bottom rail (20×35 solid bar) stock; frame weight ~123 kg (Sheet 7 note 7, §3.2) predates the added members (weight analysis).
- [x] (2026-12-14: 192in + 60in, $146.96) 1×1×3/16 angle stock: 16 support brackets + walkway bearer runs ≈ 5.2–6.2m vs one 20ft (6.1m) length — confirm or add a second length.
- [x] (2026-12-14) generate_walkway_sections.py:525 comment says the IBC front foot "extends UNDER the tray" (it clears the rim).
- [x] (2026-12-15: no clips — the lines rest on the braces) Ribbon pipe clips: the pipe tops sit flush under the walkway grating (Z115) and a loop clip (3225T27) needs ~3.4mm above the pipe — clip from below, or lower the ribbon slightly (pre-existing).
- [x] (2026-12-14, 60×205 in the fractional-mm cleanup) IBC wall-hanger plate height still derives from the frame tube size (204.8mm, docs say 205); deriving it from the bar would make it 204 — decide.
- [x] (2026-12-14, resend_models.py) Re-send after the IBC 3D fixes + rail-brake rename: overview, ibc-stack, film-plane-mechanism, water (construction re-sent 2026-12-14 — awaiting save); walkway + lighttrap carry only the rail-brake rename.
- [x] Open from the 2026-12-14 follow-ups — ALL CLOSED 2026-12-15 (E-stop DONE (rises under the drop, steps out in front); stay lug 10mm + 28° skew DONE; load basis explained — two stays share it, the check puts it all on one): bearer gap DONE 2026-12-15 (option B: braces cut 143, centered); ribbon clips DONE 2026-12-15 (none — the lines rest on the braces and the grating caps them; the 16-clip pack dropped, −$10); spray-bar clamp conflicts (separate item); motion check's 40 frame × far-wall flags — check_film_plane_motion.py now sweeps centred on the rails by default (--depth mid; --depth park = the parked pose) 2026-12-15, PASS at the 2026-12-15 re-send; light-trap housing rivets DONE 2026-12-15 (rolled 1×1×1/8 angle ring, 4 segments welded to the axle beams); HP Sheet 3 drum elevation DONE 2026-12-15 (from the constants: caps at their true Z, 87mm headroom, 1,867 clear); F7 note 1 DONE 2026-12-15; rod-end internal gaps nut × eye 6.5 / leg × eye 6.8 ACCEPTED 2026-12-15 (fixed gaps, they don't change with pose); IBC CJ plates DONE 2026-12-15 (Ø13.5, M12_CLR_D).
- [x] Fractional-mm leftovers (2026-12-14 audit, closed 2026-12-15): walkway half-lap depths DONE (6/19.4 tip, 9/16.4 post — SF 2.13) (RWK_HL_*), the ribbon brace DONE (143, centered in the 143.4 gap — RIBBON_SUP_L), tray halves 2,174.5 kept as REF (water-system sheets, 2026-12-15); the 399.2 ring rail is already cut 399 (cut list).
- [x] (2026-12-15: link rises to under the drop's foot, then steps out in front of it — a +X step crossed the Cct E AC riser) Interference: the E-stop parallel link line (interior → exterior E-stop) passes 5mm through the Fan A EP drop (down the pinhole wall) — `pipes through an electrical part=1` in `src/models/interference-report.txt`; re-route the link or offset the drop. Pre-existing (in the committed report before the 2026-12-14 re-send).
- [x] (2026-12-14, FP_UJ_INSET 26) Film plane: clevis base overhangs the gusset heel by 0.4mm — decide.
- [x] (2026-12-14, legs 48 + R12 → 12.1mm) Film plane rod-end corner: the clevis U leg tips come within 5.1mm of the X-carriage hanger at tilt −40° + swing −17° (true-shape sweep; < 10mm rule) — decide: round/chamfer the leg tips, or lengthen the rod-end shank set. The box-based motion check also over-reports corner plate ↔ eye (really 16.1mm) and clevis nuts ↔ eye (a fixed 6.5mm) — teach check_film_plane_motion.py true cylinder/hex shapes for rod-end parts.
- [x] (2026-12-14, TRUE_SHAPE table; clevis nut × eye 6.5mm, no rod-end flags) check_film_plane_motion.py: true cylinder/hex shapes for the rod-end parts (the 8 clevis-nut × eye 'clashes' are box artifacts — real gap a fixed 6.5mm).
- [x] (2026-12-15) Film plane Sheet F1: slim it to the corner fastener schedule (+ a short build-sequence list); drop the block 'exploded' diagram, the sheet index (= Appendix A index) and the bought-parts list (= master shopping list).
- [x] (2026-12-14, resend_models.py; all 11 current) Re-send all 9 stale models (overview, spraybar, ibc-stack, construction — re-sent 2026-12-14, awaiting save — walkway, film-plane-mechanism, lighttrap, electrical, water), then run check_film_plane_motion.py after the film-plane send; publish is blocked until then.
- [x] (2026-12-15) Left film-rail far-joint L bracket: lap under the removable shortened to 28mm (L 73mm, upright 40), far dowel dropped — the L carries the removable's end and ONE vertical M6 thumb screw (Ø38 knob, 96016A501) up through its bottom leg into the removable's bottom flange locates + secures it (near-end dowels locate); knob clears the transport swing 18.0mm (BL) / 26.5mm (TL); check_swing_sweep now tests the L + thumb screw.
- [x] (2026-12-15) Hub bottom radial bearing ~6mm from the left rail stubs: a drawing error (the iglide bushings were drawn Ø120 outside the hub; they are Ø95 × 100 pressed inside it). The real near-miss was the Ø116 hub tube at 8mm → hub Ø112 (machined), 10mm.
- [x] (2026-12-15) Hinged-panel 2D↔3D drift, 7 items decided + implemented: (1) panel height = the 3D (center Z217–2300, corners Z282–2300; Sheets 1/6/8/9 + report from constants), drum header = the cage back top rail, center bottom rail + separate sill dropped; (2) pull handle at Yd683 on a real 2×2 center-zone jamb (Yd649.2–700, welded to the cage post) — the 120mm massing blocks + slot L-strips retired, leaf top rail added; (3) Sheet 3 Details B/C redrawn to the 3D (brush, apron, B2, lip cleat — no seal lips); (4) Sheet 12 Detail B = 50×20×3 frame, brush on its exterior face, TOP only; (5) fixed left box a CLOSED 28×180×4 tube (3D + Sheets 8/9), bubble 12 on the cam latches; (6) Sheet 16 lip = downstand under the 40mm leaf (no lap; APRON_LIP_LAP retired); (7) Sheet 2 EPDM 40×20 in front of the panel.
- [x] DONE (2026-12-15): light-trap Q9 — Sheets 5–6 hub stack adopted (45mm ring / 38mm collar) WITHOUT dropping the cage: the stub flange shrinks to Ø116 and nests in the ring/collar bore (5mm running gap), so each hub is 32.5mm cap→bearing center. The cage limits are now the inputs (bottom Z140 unchanged — cantilevers clear; top Z2234, 15mm under the leaf top rail) and the drum derives: cap top Z2112.5, bottom-cap Z244.5, clear height 1,852mm, headroom 72mm (none of options A/B/C needed). Round 2 (2026-12-15): upper mount plate holed Ø100 for the retainer (ring 45→38.65mm), lower stub flangeless on a spigot + 4×M8 (collar 38→32.65mm) → clear height 1,873mm, headroom 93mm.
- [x] Transport-stay D-rings (2026-12-15): (a) DONE 2026-12-15: near lip cleat split (swinging cleat from the stile + fixed cleat under the box); (b) 3028T31 drawing shows 2-9/16in where the brief says 3-5/16in ring width — confirm on receipt (modeled 84.1mm); (c) hook-jaw stay take-up ≈1in spare at the 912mm stay — confirm at fit-up. CLOSED 2026-12-16: (b) + (c) are receipt / fit-up checks — moved to the running list's 'At receipt / fit-up' line.
- [x] Hinged-panel follow-ups (2026-12-15): DONE — leaf top rail is 2×1×0.120 on edge (HP_TOP_RAIL_D; sweep clears the TL rail-joint knob 30.7mm / L bracket 31.5mm), fixed left box bolted to the stile (5× M8 + spacer sleeves + weld nuts, HP_BOX_*), M10 frame anchors run outward, door frame at X−40..−20. Top brush now UNDER the frame top in an 8813T426 holder (flange 10.1mm / bristles 20.3mm clear of the closed door leaf; bristles 3.3mm outside the EPDM top strip); bottom door brush dropped (parts + costing). OPEN: (1) brush reach — CLOSED 2026-12-15: 3in McMaster 74405T157 ($3.94/ft) reaches past the panel top; (3) re-send lighttrap, overview, construction. CLOSED 2026-12-16: (3) lighttrap, overview, construction re-sent + saved + pushed in the 2026-12-16 cascade (c7486549e).
- [x] Spray-bar follow-ups (2026-12-15; carriage reconciled to Sheet 5 — Q3 wheels/axle + Q4 plate shape ANSWERED; Q1 clamp confirm (+ the clamp hole's 2.25mm ligament to the wing's inner edge) and Q2 manifold routing still OPEN; carriage now stops ~7mm short of each rim wall) — found doing the clamp: confirm the tapped-top-plate clamp + its 5.15mm far-end clearance to the walkway steel (<10), the Ø11 countersink (head 0.5mm recessed) and the upper spacer faced to fit; side LDPE manifold runs through the inboard carriage wing, spacers and screw line (3D + Sheet 2) — routing decision; Ø32 wheels pass through the carriage plate (Sheet 5 'slot', Sheet 10 none); Sheet 10 notched plate (bridge across the beam path) vs the 3D's two 38.1 wings + overhanging outer saddles; saddle bolts M6×20 (parts) vs Ø5.5 holes (drawings/report); carriage plate drawn 5mm vs 3/16in (4.76) stock; §3.7 hardware 0.35 kg (clamp plates alone ~0.54); walkway-sections '~30 / ≈28mm' carriage clearances measured to the beam top, not the top clamp plate; SKUs pending for spray-clamp-screw / spray-clamp-spacer. CLOSED 2026-12-16: superseded by the carriage redesign — the clamp plates, spacers, M5×50 screws and their clearances are retired (304 angle cheeks through-bolted, 7dcebb566); manifold stops 10mm short of each carriage; wheels pass through a slot in each 4.76mm wing (two wings, Sheets 5/10); saddle holes Ø6.6 for the M6×20; the beam top is now the carriage top, so the walkway-sections clearances are measured to the right part; new cheek SKUs are on the sourcing line.
- [x] Spray-bar review round 2 (2026-12-15) — DONE: clamp plates + wing share one 2-1/2in footprint (1/4 × 2-1/2in 304 bar — 2-1/4in is not made; 17.5mm past the open beam end, 10.5 / 11.5mm clear of the tray rims; axle pins head inboard); beam hollow, both ends OPEN (no end caps — fab gap closed); figure-8 clamp moved off the beam face (3D); manifold at the DripDepot 3552 size Ø23.9/Ø20.8 (tie loop 179mm; facts injected); fab Sheets 13 (axle saddle flat blank, acetal wheel, axle + cotter) and 14 (arm tube + turned adapter); pre-camber spec on Sheet 9; cotter pins in parts.py; arm tube 639mm (SPRAY_ARM_TUBE_L) cut from a 4 ft 9056K756 stick ($27.63, owner-quoted — confirm the 4 ft length at order); jet holes set by the 1/4in barb hole punch (spray-hole-punch) — no nozzle drawing; 3D arm rebuilt to Sheet 14 (adapter, jam nut, slit tube, Ruland collar; pinch bolt gone). OPEN: (a) uxcell clevis pin: confirm the cotter-hole CL is ≤3.55mm from the tip on receipt (Sheet 13); (b) (firmed 2026-12-15: clamp bar McMaster 8992K591 $27.66/ft; punch DIG 16-035R Home Depot $14.97; cotter pins McMaster 98338A175 zinc $4.98/100; arm tube 640mm); (c) live re-send of spraybar, overview, water, construction (manifest stale); (d) end-jet budget still 0.5mm (fold 25 + clamp 6 + tip 6.5 vs 38, all estimates). CLOSED 2026-12-16: (a) moved to 'At receipt / fit-up'; (c) re-sent in the 2026-12-16 cascade; (d) end jets now 60mm in from the fold, 19mm clear of the tail (40 jets at 104mm, 88235ca13).
- [x] Light-trap housing ring follow-ups (2026-12-15): rivet-tool access OK; pitch 116.3 vs nominal 150 = allowed deviation; bottom gap 11.6 OK; ring price est. (SKU pending); shell→cap joint: rim angle turned UNDER each cap, shell flush with the cap face (3D + Sheets 4/10).
- [x] Pre-existing CROWDED label overlaps — first pass DONE 2026-12-15 (hinged-panel 1/2/3/10/16, light-trap 4/10, IBC frame 2/4/6, walkway 3; the rest were tidy_labels leader-box false positives or already clear) — owner to inspect. Left: HP 1 Fan B louvre label over the ply band; HP 3 '1780mm operator' × C-shell text, INT. HANDLE on hatching, WALKWAY DECK × 879mm dim; HP 16 Detail D EPDM text × PULL-OUT strip; IBC 2 too narrow (FRONT RETAINING, DEEP-BOX UPRIGHTS, PLYWOOD TABS, CJ run onto the back upright); walkway 3 LONG BEAM over the beam + notes overflow; unreviewed flags on HP 11–15/18, walkway 5, panel-layout + spine views (spray-bar 6/11 tidied 2026-12-16, f0822f47f). CLOSED 2026-12-16: moved into the blueprint pass (per-system list on the running list).
- [x] (2026-12-15: CROWDED 226 → 15; opt-in --leader-cross LEADER-X, 45) tidy_labels.py --overflow: measure a leader()'s TEXT box only — the annotate bbox includes the whole leader line, so any leader passing near a label reads as CROWDED (most of the 2026-12-15 flags were this).
- [x] Real label overlaps left after the tidy_labels fix (2026-12-15): assembly-fab-sheet1 (DUCT Ø200 / ELEC PANEL / PUMP text under balloons 4/5/8); film-plane-e3 (Flat 0° / Swing 14° / Swing 28° on one spot); line-of-sight (Waste IBC-4 × Blue IBC #2, Blue IBC #1 + Brown × Brown IBC); pinhole-wall-elevation (EP X=1829 × BAT X=1835, BATTERY BANK × 229mm); panel-spine-view-b (PUMP-MOUNT SHIRT × top-caps note); electrical-sheet3 (pull-cord legend × Duct Z=1900mm); container-floorplan (PANEL + DRUM swung × DRUM-EXIT punch-out); tray-slope-sheet1 (CENTER pickup × B). Plus 45 LEADER-X (leader lines through other labels — `tidy_labels.py --overflow --leader-cross`). CLOSED 2026-12-16: moved into the blueprint pass (per-system list on the running list).

## 🎞️ Film-plane corner — must support tilt + swing (2026-12-11) — redesign DONE 2026-12-12 (motion check PASS, re-checked 2026-12-15); follow-ups below
The 2026-10-21 corner rebuild moved the X (purple) and Z (green) slide bars + the U-joint INBOARD behind the frame;
the rotating frame cuts both bars from ~9° swing / ~10° tilt. `python3 src/models/check_film_plane_motion.py`
(steps tilt ±40° × swing ±28° about each U-joint, worst + centred take-up) FAILS on main (566 pairs).
- [x] Principle (decided): keep the purple and green bars OUTSIDE the frame footprint (as the pre-10-21 version did).
- [x] Work through layout alternatives with the real part sizes (Belden 68.3mm U-joint FIXED; 4040N12 base ∥ stub;
      ¼×1½in 304 bars); depth shortfall → reduce focal length, not engineering.
- [x] Chosen (2026-12-12): fix 1 (narrow the film) + fix 2 (raise the film bottom), sized for full tilt AND swing
      together. U-joint on the 2in frame-leg centreline (FP_UJ_INSET 25, stub through the leg + corner plate) — the
      film window stays clear. Side band 56, purple gap 62, bottom raise 95 → frame 4186×1997; ways X 375 / Z 510 (rail-depth limit take-up 291 / 444).
      Motion check: centred 0; worst-case only the IBC retaining bars at 40°+28°. Image = muslin 4146×1957 (87 sq ft, 20mm inset).
- [x] Review 3D + 2D together; then save film-plane-mechanism.skp and re-send overview, construction, walkway,
      lighttrap, water (all reuse the corner) — done 2026-12-13.
- [x] Muslin cut to the frame (20mm inset, 2026-12-12); image size + FOV + area + chemistry derive from it.
- [x] Pose table + CLAUDE.md on the image size (2026-12-12).
- [ ] Pinhole X/Z re-centre on the image (X 375–4509, centre X2442 — unchanged by the 2026-12-13 clearance resize) once the frame is final.
- [x] BOM: cross-slide bar lengths (4× 510 + 4× 375), hanger plate, spin bushing, collar, locks, 17-4PH stubs.
- [x] BOM: X/Z carriages (304 bar + machining + J2), J1 spacer machining and the lift-out L-bracket fab added as est. fab lines, quote pending (2026-12-15).
- [x] J2 designed (2026-12-12): purple way TIG-welded to the Z carriage, F5.
- [x] Drawing reorg phase 3 (2026-12-12): fab dims only on F sheets; F1 = fab-pack cover; E5 Diagram B = how the corner pivots.
- [x] BR rail end: flange dropped — rail screwed down to the combined-plate seat (2× M8 flat-head, F2/F11) (2026-12-12).
- [x] Skate axles: tapped Ø10 304 axle, M6 flat-head flush in the plate, spacer + washer + DIN 471 circlip (F3, 3D, BOM) (2026-12-12).
- [x] ACM → frame: M4×6 A4 flat-head from the image side + 94674A603 flush press-fit nut (F8, BOM) (2026-12-12).
- [x] Film-plane corner SKUs all firm (spin bushing 2705T55, J1 spacer bar 8975K624) (2026-12-12). Circlip pliers 5449A79 if not on hand.
- [x] E5 Section B-B redrawn to the web-vertical top rail + skate (2026-12-12).
- [x] Bar fixings defined: X bar plain (J2 weld); Z bar 3× M6 flat-head into a 56mm J1 spacer; J1 = 4× M8 flat-head (F3/F4, 3D, BOM) (2026-12-12).
- [x] Left-rail bridges: 304, bolted with M6 flat-heads flush inside the channel (F10, E7, 3D, BOM) (2026-12-12).
- [x] Rail-to-seat fixing: 2× M8 flat-head down into every seat (F2/F9/F11, 3D, BOM) (2026-12-12).
- [x] Locks C2: 3 rail brakes (BL, BR, TR) + 3 M6 clamping levers (BL X, BL/BR Z); thumb screws + twist locks retired; manual 1.9 updated (2026-12-12). Lever SKU pending.
- [x] Corner joint → super-swivel rod end 6960T25 + boot + clevis U from 89825K87 tube, all four corners (3D, E5/E6/F1/F6/F7, new F12, BOM, E10) (2026-12-12).
- [x] Rod-end hardware SKUs firm: bolt 91247A723, locknut 97135A250, jam nut 92053A130, spacer 93441A473 (cut to 3/16in), clevis screw 92125A240, hanger screw 92125A212 (2026-12-13).
- [x] TR brake: 2× DIN 2093 C 18 × 9.2 × 0.45 stainless in series, 197 N at the stop (171–206 N over ±0.3mm); seat + Ø22/Ø18.4 cup + 304 pressure/thrust discs dimensioned on F3 View C, 3D + B-B to match (2026-12-15). Spring SKU pending.
- [x] (re-sent in the 2026-12-15 cascades) Next model send (no rush — names only): film-plane-mechanism, lighttrap, walkway, water, overview, construction carry the 'Cam-brake …' → 'Rail-brake toggle clamp …' part rename (2026-12-14); .rb already regenerated.
- [x] Transport STORAGE for the two removable left rail sections — DONE 2026-12-14: flat on the far walkway grating (X760–2842, two lanes under the film frame's bottom edge), bungeed to the grating (2× 3891T13 across both); manual 4.3.6–7 / 5.5.19–20 / 1.3.26. (~2.08m each, TL + BL): find a place + design the clips/cradle (the manual says "stow clipped to the near wall" — no location or hardware designed yet) (2026-12-13).
- [x] LEFT rails tool-free lift-out: dowels + 1590A13 latch (near), L bracket + dowels + thumb screw (far); 3D, manual, BOM (2026-12-13).
- [x] Lift-out 2D: E7, F2 (end details), F9 View D, F10 redrawn (2026-12-13).
- [x] Re-send the frame-resize + left-rail lift-out cascade — done 2026-12-13 (all 11 models current, pushed to Sketchfab).
- [ ] Rail-brake seat SKUs pending: 304 angle 1½ × ¾ × ⅛in (1 ft), M4 18-8 threaded rod (1 ft) (2026-12-13). M4 flat-heads firmed 2026-12-16: seat M4×8 92125A188, rack stop M4×10 92125A190.
- [x] E5 View A rail brake on the 3D/F3 geometry: spindle 11mm past the skate center (was drawn 44), seat-leg M4 screws shown (2026-12-15).
- [ ] Optional: ask Aurora for a stainless high-misalignment rod end (HXAM is ±20° — too little) to replace the zinc 6960T25.
- [x] TR keeper rollers vs far-saddle bolts: claim false (keepers under the top flange, M8 heads flush in the bottom). Rack-back hard stop at FP_Y built on all four rails (F2 Detail S, E7, 3D, BOM) — every corner stops on it first; X centring: none, by decision (set by eye) (2026-12-15).
- [x] Rebuild 3D + sheets + BOM; motion check PASS (2026-12-12).

## 📑 Parts spec-sheet audit + real-dimension impact (2026-11-27)
- [x] **Breather 4 psi vs tote collapse/bulge (2026-11-28):** closed 2026-12-04 — breathers changed to 4× Cary 26BX34 (2in NPS low profile, polypropylene, Viton), ordered preset 1.0 psi pressure / 0.5 psi vacuum, inside the ≤2 psi / ≤0.5 psi band from the 2026-11-26 vent research; no spare. Original item: the Cary 26WA46 breathers only exhale at 4.0 psi, so every fill pressurizes the tote toward 4 psi, and a pump draw-down pulls a vacuum until the (unpublished) vacuum setting opens. Research what a 1000L composite IBC (Schütz MX 1000) tolerates in pressure and vacuum — bottle bulge/collapse limits, the UN hydraulic test pressure — and whether the X1 fill pump can push against 4 psi. Pick a lower-setting vent if the margin is thin.
- [ ] **Spec sheets: Cary 26BX34 breather + 2in NPSL locknut (2026-11-28; vent changed 2026-12-04):** Cary publishes no spec sheet for the 26BX34 (checked 2026-12-04) — request the drawing from Cary when ordering (state the 1.0 psi preset on the order) and the drawing for the locknut (ibc-breather-locknut, firmed 2026-11-30 as McMaster 3185K117), and save both to eng-specs. From them confirm body height/Ø, flange/gasket Ø, thread gender and usable thread length (it must pass the bottle wall plus the locknut) and the vacuum setting; check the body fits the ~100mm under the upper pallet deck on IBC-3/IBC-4. Then firm both parts in parts.py and model the vent body (only the 2-1/2in hole is drawn).
- [x] **367G78 / UV100FP media temperature 0–70°F (2026-11-29):** Grainger's product page rates the 1in valve (BV-12 to BV-17) for media at 0–70°F; tote and wash water in a hot container can run above that. Accepted as is (2026-11-29); revisit if water temperatures run well above 70°F in service.
- [x] **Chemistry + toxicology report (2026-11-28):** done — [chemistry-toxicology-report.md](chemistry-toxicology-report.md). Its §9 lists what no source could verify.
- [x] **Dichromate goes in Part A, not Part B (2026-11-28):** closed 2026-11-29 — the design no longer uses dichromate; the [Alternative Process](alternative-process.md) §3/§7.3 puts it in Part A, per Ware.
- [x] **Ware's crystal filtration step (2026-11-28):** closed 2026-12-04 — adopted: the mixed sensitizer is chilled in a sealed dark container in an ice chest for ≥2 h and always filtered (Operating Manual §2.4); the container and ice chest are on-site sundries (§0.4.4). Original item: Ware's New Cyanotype cools the mixed solution ≥2 h and filters off ~15 g potassium ferric oxalate per 100 cc (Cyanomicon pp219–222); the project mixes A:B 3:1 with no filtration. Decide whether the recipe and manual adopt it (sensitizer trials).
- [x] **Chromium(VI) mist from the spray wash (2026-11-28):** closed 2026-11-29 — dichromate dropped from the design. For the Alternative Process it is a stated precondition (objective air data or supplied-air respirators, [alternative-process.md](alternative-process.md) §6.3).
- [x] **Manual chromium(VI) controls (2026-11-28):** closed 2026-11-29 — the manual carries no chromium steps; every control is in the [Alternative Process](alternative-process.md) §6–§7 procedure.
- [x] **Hauler waste profile: total cyanide and ammonium (2026-11-28):** closed 2026-12-03 — T5 now requests ammonia as nitrogen alongside total and free cyanide (sensitizer-trials §4.5.2–4.5.3); both results go on the hauler's waste profile (wash-water-classification §3).
- [x] **KDF-55 below its rated pH (2026-11-28):** closed 2026-12-04 — the Brown low limit is raised to pH 6.5 (`BROWN_PH_LO`), the bottom of KDF-55's rated range; DV-01 sends filtered water below 6.5 to Waste (Operating Manual §4.2, Water System Report §4.2). The cartridge spec sheet is still to be requested from the seller. Original item: the tote target pH 6–7.5 dips under KDF-55's 6.5–8.5 range, and no data covers its copper/zinc release there or its behavior with iron cyanides. Decide: raise the Brown low limit to 6.5, or test the effluent for Cu/Zn. No spec sheet found for the Aquaboon cartridge (B0DY1ZK47Z, checked 2026-12-04) — request the rated pH range from the seller.
- [x] **Dichromate residue at the clean-outs (2026-11-28):** closed 2026-11-29 — dichromate dropped from the design; the Alternative Process covers the clean-out residue (alternative-process.md §7.9, M.2).
- [ ] **Full-pack pricing audit (2026-11-27):** a part sold only in packs must be costed at the whole pack (round up) unless the same pack is genuinely shared with another system. Likely wrong in many places. A first scan (pack price written as `price / N`, part number used by one system only) found 18 per-unit lines, e.g. bolt-m8-wall 4 of 50 ($1.48 vs $18.51), bolt-m6-tray, shelf-hinge-screws, pdh-mount-bolts, bolt-m4x12, filter-machine-screws, bolt-m12x65-ss (16 of 5-packs, $31.84 vs $39.80); roughly +$250–300. Also sweep lines priced per unit without the `/ N` form, and packs shared under different keys. Fix each in `parts.py`, re-reconcile `costing.py` (lines + EXPECTED), inject.
- [ ] **Audit every purchasable part for a spec sheet:** go through `parts.py` and list each part that has no manufacturer datasheet or dimensioned drawing in `eng-specs/` (or a cited public spec page with dimensions). For each gap, record what is missing (overall dims, thread/port positions, weight) and where it might come from (manufacturer, supplier, measure at receipt). Known gaps: CPP HMFN1020M027 outlet adapter (no length published), a 2in NPS female × 1in male NPT 90° adapter (none found with a drawing), IBC tote outlet thread position, cap/vent heights.
- [ ] **Louvres → McMaster 5708N17:** Fan A done 2026-12-09 (25mm 5052 box frame, Sheet 2/4, 3D); Fan B done 2026-12-09 (3mm 5052 adapter plate, studs cut to 14mm, nuts in Ø14 × 12mm band pockets; duct tee-nuts moved to the flange top/bottom; band louvre opening; ventilation Sheet 3, hingepanel Sheets 1/11, 3D). Open: re-check the through-flow with the mesh filter's pressure drop (≥10 ACH, ventilation-report §7).
- [x] **EP cables above the fuse box hang in free air (2026-12-09):** fixed 2026-12-09 — Cct A/B/C/D/F leave the IP65 box through top glands and climb a 40×25 PVC wall riser trunk (X2034) behind the MPPT; the PV+ feed moved out of the IP65 box (drops right of it, crosses in front of the trunk). Introduced 2026-07-06 (3e1f10eb: the tall enclosure the risers climbed became the small IP65 box; 25f1ff94 lowered the EP, lengthening the free span to ~1.1m). Now gated: `check_interference.span_pass` + lint *no pipe/cable hanging in free air*.
- [ ] **Pull switches on arrival (2026-12-09):** 2× 6969N11, one per circuit (each wired single-circuit, so its pull sequence can't light the other circuit). Drill each 6515N11 cover to the switch's neck nut (thread not on the drawing); the 3 cord grips are 69915K47; source the thin 18/4 CL2 cable (5–6mm OD) + 18/2 jumper.
- [ ] **Inverter DC − return (2026-12-09):** the inverter's DC negative has no conductor in the 3D model (the 40A Cct E return belongs on the (−) busbar, not a 5026 #8 screw); route it from the inverter to the (−) busbar clear of the PV + battery risers.
- [x] **Tote-top hoses with unsupported spans (2026-12-09, span_allowlist.txt):** X1 fill → IBC-1 cap, Fill tee → IBC-2 cap (over the top totes, Z2346) and DV-01 recycle → IBC-3 cap, Waste merge → IBC-4 cap (in the gap between stacked totes, Z1108) run 560–660mm clear of any solid. Clip them to the tote cage / top bars or re-route, then drop them from the allowlist. — **Accepted as-is 2026-12-11.**
- [ ] **Placeholder audit (2026-12-08):** group A redrawn from drawings on file (MPPT, 981ASL channel, 4596K437 bushing, 6515N11 ears; the 5535K44 dust cap already was). E-stops resolved 2026-12-09 (McMaster 6741K41, interior on a steel plate). Still open: battery resolved 2026-12-09 (2× Renogy Mini side by side, manual on file); IBC sub-dimensions (the Graf 874720 sketch gives only L/B/H, Ø150 fill and Ø48 outlet; its details aren't to scale — its own Ø48 callout scales to ~80mm); the group B electrical/ventilation/water parts.
- [ ] **Impact analysis — real dimensions in 2D + 3D:** for each part whose modeled size is a placeholder or estimate, find every model (`dependencies.yml` / `lint.py --cascade`) and 2D sheet that draws it, and what moves when the real dimensions go in (clearances, pipe routes, clip positions, cut sheets). Rank by risk (e.g. anything near the film-plane envelope or the corridor mouth first).

## 🐍 Python environment (switched to Homebrew 3.14 venv, 2026-11-20)

- [ ] Brochure: fix the dangling internal link to `#section-total` (cost breakdown has three "Section total" headings), then unpin `fpdf2==2.8.4` in `requirements.txt` — fpdf2 ≥2.8.5 rejects the unresolved named destination.
- [x] `generate_grp_cutplan.py`, `generate_joint_options.py`, `generate_joint_study.py` fixed 2026-11-21: write to `DIAGRAMS_DIR`; the GRP cut plan now takes its piece outlines from the walkway 3D model and nests them automatically (still 2 panels).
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
  - [x] X1/X3/X4 (2026-12-08): welded 3mm mild-steel recess box, ports on one lane at a 160mm pitch (X3 Z1502 ·
    X4 Z1662 · X1 Z1822), cam levers vertical; Fan A raised to clear it (Z2153). Adapter length from the
    30619 (Banjo 200F) drawing; the upper spine end trimmed to X5755, CV-1 and its last clip moved 20–25mm inboard.
  - [x] EP box + interfaces (2026-12-08): recessed mild-steel pan welded into the pinhole wall — face plate 7mm
    inside the room, the deepest device (shore-inlet cover) 5mm inside the skin; closed interior cover hood (open
    bottom) over the wiring, about as deep as the old open wiring. Electrical Sheets 6/8/9 redrawn.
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

- [x] Process Comparison (research record, not a build part) — gum bichromate re-priced 2026-12-02, all firm: Bostick & Sullivan dichromate 1 kg $79.95; Chem-Impex dichromate 1 kg $142.41 / 25 kg $2,089.73 (alternatives); Jedwards G2200 gum arabic 25 kg $217.50 (food-grade bulk is quote-only everywhere); Natural Pigments 461-461K raw umber 1 kg $47.50.
- [~] Consolidate suppliers (2026-11-23). Duplicate names merged 2026-11-23 (~70 → 56: Metals Depot,
  US Plastic Corp, Amazon sellers, all local fabrication → "Local fab", generic hardware → Home Depot,
  stub-shaft stock → Metal Supermarkets). Remaining moves need a re-sourced SKU + price (each lands on
  an order we already place):
  - [x] Bearings Direct (SKF 6215-2RS1, 51118 thrust) — KEEP with Bearings Direct (owner, 2026-11-23)
  - [x] Canal Rubber → McMaster: EPDM foam 8694K88; drum-end seal 93375K29 + 93375K27 stacked (2026-11-23)
  - [x] Gordon Brush + Tanis Brush → McMaster 74405T126 + 8813T426 (2026-11-23; running gap widened to 16mm)
  - [x] Blue Sea → Powerwerx: MRBF 5187+5191, busbar 2312; inverter DC protection = Blue Sea 5005 + 40A ANL + 6006 (2026-11-23; ANL-40 ASIN pending)
  - [x] Inverter Service Center → Powerwerx BPC121531104R $175.95 (2026-11-23)
  - [~] buyDeutsch → Waytek Amphenol AT set done (2026-11-23, $42.07); AutomationDirect 4 AWG ground wire → Waytek still to source
  - [ ] Signature Solar (10 AWG PV extension) → Off Grid Stores — $30
  - [~] McNichols grating clips — KEEP (owner, 2026-11-23); Fibergrate edge-seal kit → American Grating still open
  - [x] Harfington (2× uxcell e-stop) → Amazon B07VMT4JBN — $31.38 (done 2026-11-24)
  - [x] Polycase (ZH-080804 enclosure) → Amazon B08282SQPT Gratury 290×190×140 stainless, $24.99 (done 2026-11-24)
  - [x] Central Coast Plastics (Dibond ACM) — KEEP (owner, 2026-11-24)
  - [~] Lowe's Hillman self-drillers → McMaster 90415A129 done (2026-11-23); misterworker foot valve — KEEP (owner).
        DripDepot pipe + end clamps (spray-retainer-clips, owner 2026-11-24) + tee — KEEP: Home Depot irrigation stops at 1/2in; the manifold is 3/4in.
        Center-feed tee now DripDepot 14683 (3/4 × 3/4 × 1/2 reducing). CountryMax silicone — KEEP (owner).
        Big Blue brackets → 3× FM25W-KIT, Fresh Water Systems $11.95 ea (2026-11-23).
  - [x] HitLights strip + LED Profiles channel — KEEP (owner, 2026-11-24): Super Bright LEDs stocks only 5m lengths
  - [x] Fasteners Plus turnbuckle → McMaster 2996T533 body + 3001T514/714 jaws + 2995T902 jam nuts (2026-11-23); spacer washers SKU pending
- [ ] Source SKUs for the 16 tool and safety parts added 2026-11-23 (`print-*`, `safety-*`, SKU pending).
- [x] Dropped 2026-11-21: the separate drum-exit GRP grating purchase (`walkway-drum-exit-grp`, costing $50–65) — the punch-out is integral to the left lift-out piece and nests on the 2 stock panels.

Spec'd 2026-11-20, priced as estimates in `parts.py` (generate the worklist to source them; see *Source the genuinely-open parts rows* below):

- [x] `drain-pump-switches` — S-05 / S-03 switch: McMaster 8002K71 IP68 SPST On-Off toggle, $18.01 ea (2026-12-08)
  - [x] Box: McMaster 3831N13 IP68 polycarbonate, $18.15 ea (2026-12-08)
  - [x] Glands: McMaster 7310K53 M20 IP68 cord grip, 2 per box, $4.42 ea (2026-12-08)
  - [ ] On arrival: confirm the MCB14-2 OD is round and 3.8–9.9mm (else 7310K33); cover ≤3.3mm at the switch; base center circle is a boss, not a hole
- [x] `pump-switches` — master pump switch: McMaster 8002K77 IP68 DPST On-Off toggle, $36.35 (2026-12-08)
- [x] S-05 / S-03 boxes drawn at the real 3831N13 size (90 × 90 × 90mm) with the 8002K71 toggle and 2 glands underneath, 3D + support detail; clash checks clean (2026-12-08)
- [x] Master pump switch in a McMaster 6515N11 IP67 box ($14.77) on the EP fascia, ears up/down, window through the box back + fascia for the terminals; drawn at real size in the electrical model + Sheet 5 (2026-12-08)
  - [ ] On arrival: 6515N11 and 3831N13 covers ≤3.3mm at the toggle
- [x] `camlock-dust-cap-2in` → McMaster 5535K44 ×3 (2026-11-30). Tether: retaining chain 2084T629 not yet costed.
- [x] `ibc-npt-bushing` → Charlotte PVC 08200 4400 ×8, `elbow-45-100` → Charlotte PVC023091000HD ×2, `ptfe-tape` → Harvey 178523 5-pack (2026-11-30).
- [x] (2026-12-07: closed — the lint gate "3D model label leaders via draw.leader_vec" passes on every model) **Held cascade — apply the label leader rule to every model:** route each model's label `add_text` through `draw.leader_vec()` (40% shorter, capped at `LEADER_MAX` 400mm) — overview, electrical, ibc-stack, lighttrap, mini-tbs, spraybar, walkway, film-plane-mechanism, pinhole-disc-holder (water done 2026-11-30); then a lint gate that every model label leader goes through it.
- [x] water.skp draws every pipe at its true OD; 1in lines, reducers and clips sized (2026-11-30).
- [x] **3W-DV-01 and 3W-DV-02 are fed into a SIDE port.** The SMC 639 connects the bottom port to one side or the other, so the feed must enter the bottom port and the two outlets leave the sides. Re-plumb both diverters (and check BV-05, a selector, which is correct as drawn). — done 2026-11-30.
- [x] ½in pipe count: water.skp draws ~47.5m of 21mm line (incl. the HDPE trunk) against `pvc-half` 8 sticks (~24m) — recount from the model. — done 2026-11-30.
- [x] ½in elbows are drawn with a 21mm bend; the real Sch40 ½in elbow is 12.7mm center to socket bottom (Charlotte G). Switch the ½in runs to the real size (moves many legs — a separate pass). — done 2026-11-30.
- [ ] BV-01 / BV-03 rest on their ply riser blocks, held only by the riser clips (no fastener on the valve, 2026-11-30). The SMC 250 panel bracket does not fit (its plate is normal to the −X handle stem, not the board); revisit with a stainless two-hole strap over each body if the valves need positive fixing.
- [x] (2026-11-30, derived from PVC40_OD) `PUMP_PIPE_OD` is 21; true ½in Sch40 OD is 21.3. Change it in the held cascade (it feeds every model).
- [x] Two far-board riser clips at X4984 (P-01 → ACC-01) sit 19mm off their pipe (pre-existing). — done 2026-11-30.
- [x] Pipe clips sized per pipe and firmed (McMaster 3225T27 / 3225T34 / 3225T251), 2026-11-30.
- [x] Clips drawn at the McMaster clamp drawings' size (3225T27 / 3225T34 / 3225T251), 2026-11-30.
- [x] Tray-sump suction hose drawn at its 1.29in OD (HYDROMAXX spec), 2026-11-30.
- [x] Tray-sump suction → ½in Sch40 on a Boshart 17FVSS-050 ½in 304SS foot valve (US Plastic 20155) + a braided flex jumper at P-04's suction; 1in hose coil + 1in clip pack retired, 2026-12-07.
- [x] `ibc-flex-clamp`: the hose is 1.29in OD, over the Apollo #12's 1¼in max — pick a larger SS hose clamp (#16/#20) that closes over hose + barb. — Everbilt 6720595 3/4–1-3/4in, 2026-11-30.
- [x] `check-valve-half` — CV-2 / CV-3: SMC Series 685 (US Plastic 22210, $11.07 ea; 2026-11-29; CV-1 → McMaster 4721K15 $81.62).
- [x] SMC valves modeled at drawing size in water.skp; the clash check covers diverters and check valves (2026-11-29).
- [x] 3W-DV-01 → the ½in SMC 639 on reducing bushings (2026-11-29).
- [x] 3W-DV-01 / SV-01 reducers firmed (2026-11-30): McMaster 4880K001 ×3 (DV-01 ports, ½in stub + male adapter) and 4880K083 ×2 (SV-01). Not drawn in water.skp.
- [x] `sv-spout` → McMaster 9173K31 ×2 and `pvc-female-adapter-half` → McMaster 4880K81 ×2 (SV-02), firmed 2026-11-30. Modeled at drawing size (2026-11-30).
- [x] SV-01/SV-02 → McMaster 3525N13 modeled at drawing size; in the valve clash check (2026-11-29).
- [x] `spray-manifold-clips` — RETIRED 2026-12-15: the manifold is held by 14 nylon ties (`spray-manifold-ties`), no clips.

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
- [x] **3D on the top-cap connections (2026-11-30):** every model now draws each tote's draw dip tube + cap inflow through its top cap (bushings, flex jumpers), breathers in the caps, no side entries / equalization tie / BV-08..11; walkway sections already skip the tote-fill lines. The legacy `_side_entry` / `BROWN_TAP` branches remain only behind `sump_on_skid=False` / `p02_on_corridor=False`, which no model uses (dead-code cleanup).
- [x] **2D on the top-cap connections (2026-11-30):** IBC stacking sheets 4–5 redrawn — the plan and end-wall elevation now project the tote runs, flex jumpers and valves straight from the live water model (`src/models/water_3d.py`, shared with the panel-layout sheets), with each cap's two lines labeled; plumbing-report Spine View A text and the dependency-map ibc-stack row corrected. Was: IBC stacking sheets 4–5 (`generate_ibc_stacking_diagram.py`: side-entry fills, VB1/VB2 outlet valves, the shared IBC-3 bottom tap, "1in HDPE SDR-11", the 8+2 bulkhead/equalization jumper note) and the plumbing-report §3 **Spine View A** paragraph ("shared IBC-3 bottom tap", "BV-01/03/02/06"). Redraw from the 3D.
- [ ] Remove the dead legacy branches (`_side_entry`, `BROWN_TAP`, `sump_on_skid=False`, `p02_on_corridor=False`) once nothing calls them.
- [ ] **Measure a purchased Basco tote (after purchase):** replace the IBC placeholders with measured values — pallet height (`IBC_PALLET_H`, 150mm worst case), bottle top height (`IBC_BOTTLE_TOP_Z`, from cap-under-rail), bottle footprint/inset (`IBC_BOTTLE_L/W`, Basco replacement-bottle figures), cage tube Ø / grid pitch / top-rail height (`IBC_CAGE_*`), top cap position, neck and cap height (`IBC_CAP_*`), outlet (tap) CL height (`IBC_VALVE_Z` 140mm is the Schütz figure), outlet recess and fitting (`IBC_OUTLET_*`), and the cap-to-upper-pallet gap on the bottom tier. Then re-check every tote-relative pipe and clearance.
- [x] **Vent choice (research 2026-11-26) — decided: Cary 26WA46 breathers in the caps (in the 3D models; their 4 psi exhale vs tote bulge is tracked under the spec-sheet audit).** spring pressure/vacuum vents, 2in male NPS, sealed in transport. Candidates: Cary 26BX34 low-profile P/V (~$145, preset ~1.5–2 psi / 0.5 psi vacuum, PP/Viton) or CPP HMVMN/20MM/027 dual-action vent ($33.95, FDA materials, confirm the 2 psi spring). Keep pressure ≤ ~2 psi (a 4–5 psi vent would bulge the bottle top on a full fill) and vacuum ≤ 0.5 psi. No published heights above the port; nothing found fits the bottom-tier cap-to-pallet gap — option: a flush 2in NPS × 3/4in reducing plug there with a hose up to a vent mounted higher.

**Graphic first (helps decide):** draw each tote's **top fill opening + cap** (a circle, DN150 / 6", top center) and a **tap-like outlet** (2" valve, bottom center, `IBC_VALVE_Z`) on the face set by the orientation above, in the 3D tote and on the IBC 2D sheets. Placeholder positions until a tote is measured.

## 🏷️ SketchUp file metadata — set Author on every .skp (2026-11-21)
- The .skp files carry an Author field that is currently unset. Set it on all 11 models from the generators (the same place name/description are force-stamped on `--send`), so it survives a regen. Check whether SketchUp persists it across save → reopen (name/description do not; see the Sketchfab notes) before relying on it.

## 🧹 Generated .rb files are transitory — clear out what's left (2026-11-21)
- Generated SketchUp `.rb` scripts are build artifacts: `src/models/*.rb` is gitignored and `dependencies.yml` `source_hash` is the drift tripwire. One `.rb` is still tracked: `src/models/archive/right-cantilever-study.rb` (a frozen historical study with no generator). Decide: delete it (git history keeps it) or keep it as an archived record; if deleted, drop the `archive/*.rb` exception note in `.gitignore`.
- The working tree also accumulates the untracked regenerated `src/models/*.rb` (several MB each); consider writing them to the scratch/temp area instead of `src/models/` so they never sit in the repo tree.

## 🚰 End-wall ports

- [x] **Energy model: tote pump-out assumes gravity drain that the design doesn't have.** `calculate_energy_budget.py` (`DRAIN_RESIDUAL_L = 120`, "gravity-drains through its low Z=200mm port") and Daily Consumption §6 assume each tote gravity-drains and the pump lifts only ~120 L. X3/X4 sit at 1,502/1,620mm, above the bottom-tier totes, so P-05/P-03 pump the whole contents (~622 L per tote over a run; 555/690 L with the dichromate option). The report's own "worst case" (~45 min/tote, ~94 Wh) is the real case. Fix: drive the volume from `COLLECTION_FILL_L` (and the dichromate split), drop the gravity wording, re-inject the energy blocks. Done 2026-11-20: pumped volume = RECOVERED_L (622 L per tote), 115 Wh per dump run.
- [x] (2026-12-08: closed — the ports now sit in a welded recess box inside the ISO envelope; decided no cover) Lockable steel cover box over the X1/X3/X4 end-wall ports — shields the dust caps from weather, tampering and transport knocks without putting a valve outside (decided 2026-11-20: no external ball valves; X3/X4 isolation is BV-02/BV-07 + caps). Design (stays inside the end-frame/corner-casting envelope), parts, cost.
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

- [x] **Corridor side boards — option one done (2026-11-18).** Every run off a corridor pump port turns one
  elbow radius out of the port (elbow on the port), the flex jumper moved to the first straight leg after
  the turn (`port_jumper()`), and the side-board risers sit on that turn plane: 5.5mm (near) / 4.5mm (far)
  blocks — the pump-column limit, accepted as enough (18mm is the default only where it fits).
- [x] (2026-11-19 — accepted as a face-only exception, `SPINE_FAR_FLUSH_OK`) **Spine +Yd face.** P-05 → X3 and
  P-03 → X4 (incl. the X5763 drop) sit on 6.5mm shims, not 18mm blocks — all 9 clips on that face.
- [ ] Add the offcut shim blocks (40×40mm, 18mm ply, 85 in water.skp; cut-to-depth for the wider
  standoffs) to `plywood-cut-sheets.md` as an offcut item.
- [x] (2026-11-19 — panel sheets now project the 3D routes/clips via `water_3d()`; low runs + notches drawn) 2D: panel-layout / pinhole-panel / spine views still draw the pipes flush on the ply (own lane
  constants) — move them out with the shim (fold into the spine-view redraw). pinhole-panel also needs the
  extended board's LOW runs (sump suction Z230, the 3 corridor drops, their clips) and the 2 corner notches
  drawn — the board is the right size now but its lower half is empty.
- [x] (2026-11-19) 2D: check every sheet that draws the Shurflo pumps against the 3D port reach (127mm across the
  1/2"-14 NPSM port tips = `PUMP_YD_SPAN`; 13.5mm stubs + a 16.5mm ½" FNPT×slip adapter to the turn elbow)
  and the new flex jumpers on both ends of the Blue equalization tie (water-system sheets, spine views).
- [x] (2026-12-05: the bend is now the angle between the legs, collinear legs merge into one straight piece, a projected reversal draws no elbow; panel-layout's workaround removed; IBC stacking 4–5, spine view A and walkway section 4 lose their broken/hooked runs) `tbs_drawing.draw_pipe_path` reads a COLLINEAR middle waypoint as a 180° turn (turn = π − angle), drawing a bogus elbow; panel-layout works around it by dropping collinear points. Fix the helper (skip collinear vertices) and re-render every sheet that uses it.
- [x] (2026-12-04: re-laid to the Renogy Core layout — + at the −X end on the wall-side edge, rising straight into the contactor; − at the +X end on the room-side edge, leaving sideways to its riser lane. Insets `BA_TERM_INSET` are an ESTIMATE from the Renogy Core Mini manual drawing — confirm on the delivered battery.) Battery terminals (electrical.skp / overview / construction): the + link and the − 2/0 cable leave the battery top 15mm apart as Ø22 cables (EP_X+40, Yd45 / Yd60), so they overlap ~7mm at the terminals. check_interference excuses it (both are at their run ends). Check against the real battery's terminal spacing and re-lay the leads.
- [x] **Unsupported water-pipe pass (2026-12-06):** every water run over 600mm without a clip in water.skp listed and triaged. Fixed: a one-piece floor-standing mouth spine board (flush clips; DV-02 waste lane 1194→1202, run straight at Z104 past it, P-02→ACC-02 through a hole in it) carries the DV-01 waste + ACC-01 Blue outlet crossings (one shared lane); the near pump-run board extends down to Z270 (notched round the ACC-01 Blue drop) so the P-02 suction, IBC-3 draw and P-05 inlet lower legs clip under BV-03; the X1 riser clamps to the rear panel's +X face; clips added on the SV-01→DV-01 riser (Z1200/1420) and the DV-02 feed → F1 riser + top run. Left by decision: the tote-top runs (supported by the totes; add supports at build if needed). The X2960 wall riser in the list was a run no longer built (P-02 is on the corridor).
- [x] **Water joint-reduction review (2026-12-07):** done — DV-02 waste straight at ribbon height (−4), DV-02 feed → F1 on the filter lane (−2), tray-sump hose step at the top of its rise (−1), ACC-02 in/out runs on the filter lane Yd104 (no port steps, no hump over the P-04 riser; drop to BV-05 at X2420; −8), black waste turn-ups merged in a low tee on the DV-01 lane at the foot of the drain-riser spine (one riser, high merge tee and the loop over the spine crossing gone; riser moved to X5443 so it turns straight into IBC-4, no run past the cap and back; −4; check_pipe_supports now flags overlapping fittings), drain-riser spine split into an upper X3/X4 piece and a lower near-side board with flush riser clips (one working face each, for assembly with the totes in). Closed — cantilever hump-overs (kept by decision), BV-03 in a board window (keep the stand-off for hand room), BV-01 inline (crosses the P-02 suction at Z814), corridor-drop lane steps (walkway end beam + SV-01 riser), P-05 inlet straight riser (P-01/P-02 suctions, BV-14), DV-01 quarter-turn (far-board lane, Mouth spine), DV-01 recycle crossing at X4866 (IBC-3 dip tube, tote cage), BV-15 riser at X5039 (−1 only, S-03 cables, reach), DV-02 single-elbow turn-up (drain-riser spine can't move: the X-port lane Yd1241 on its far face).
- [x] (2026-12-08: the far board is now the near board's size, Z270–1080, one cut for both; the far-upper board starts at Z1260 like the near-upper. Near and near-upper stay two pieces: the gap is open to the bottom IBCs for assembly and maintenance, and the longest unclipped riser there is 346mm) **Taller corridor side support boards (2026-11-27; near board done 2026-12-06 — down to Z270):** raise the corridor side-wall ply run-support boards (far `SB_FAR_Z` 400–1020, near `SB_NEAR_Z` 480–1020, near-upper `SB_NEAR_UP_Z`) so they back more of each riser's length and give more clip points. Check the new extents against the pump-column access, the valve handles (BV-01/02/03/07), the S-05/S-03 switches and the corridor frame, then add the clips, update the plywood cut sheet (still fitting the 4×8 sheet count) and re-run the interference check. Do this together with the deeper BV-01/BV-03 clip shims below.
- [x] **BV-01 and BV-03 drawn through the side panels (2026-11-27)** — DONE: both stand off the near board (`VALVE_STANDOFF_YD`, BV-03 on a short jog); live check 2026-12-04 shows no overlap. BV-02/BV-07/BV-14/BV-15 sit in routed board windows (`board_cutouts`). in water.skp both valve bodies pass into the corridor side-wall ply support boards, because the clip standoff puts the riser too close to the board for a valve body. Give those risers deeper shims on their clips (a thicker ply-offcut standoff block) so each valve body clears the board face. Then move the riser lanes in the generator, re-check with `check_interference.py` (it may not flag valve bodies against the boards, so do a manual bounds sweep too), and add the deeper blocks to the cut sheet.
- [x] **Option C2 — IBC-1/IBC-2 fill and draw through the top cap (DONE 2026-11-27):** top-tier outlets capped (Snyder GEM 2in NPS); X1 → CV-1 → fill tee → BV-16/BV-17 → both caps; dip tubes → BV-12/BV-13 → draw tee → BV-01 → P-01 (levels converge while drawing); each Blue cap vented by a drilled hole. P&ID sheet 1, water.skp, parts/costing, the water-system, plumbing and IBC-stacking reports and the operating manual all follow.
- [x] **Blue cap vent hole — transport seal (DONE 2026-11-27):** ½in (12.7mm) drilled vent, closed for transport by a rubber stopper (McMaster 9277K33, $15.86/10) — in `parts.py`, costing and the operating manual (§0.1, §1.3, §5.5). Size confirmed vs the 9277K33 drawing in `eng-specs/` (fits 0.5–0.656in ID, 1.000in long).
- [ ] **DEFERRED 2026-12-05 — Blue outlet cap dimensions (2026-11-27):** Snyder GEM 34700795 (2in NPS, EPDM, 1 lb) publishes no OD or height, so water.skp draws nothing on the capped top-tier outlets. Request a drawing from Snyder (800-625-7659) or measure at receipt, then model it.
- [x] (superseded 2026-11-30 — every line except the filter-skid inter-stage is now ½in, drawn at 21.3mm) **1in tote lines drawn at ½in in water.skp (2026-11-27):** every IBC 1in line (X1, the Blue cap fill and dip-tube lines, the IBC-3/IBC-4 lines) is modeled at the ½in pipe OD (21mm, `RP`), while the BOM sizes them 1in (2in×1in bushings, V100FP valves, 1in PVC, OD 33.4mm). Redraw them at 1in OD and re-check clearances (e.g. BV-12 sits 7.5mm off the frame upright).
- [x] (2026-12-07: shallower step out onto the far-upper board's face, 2 flush clips there + 1 on the spine riser tab) **X1 free span (2026-11-27):** X1 runs unsupported between the spine end and the Blue valve station (over the rear frame rail at Z2300). Add a clip (frame or ceiling) on that span.
- [x] (2026-12-07: X1 run moved to the upper spine's near face on three flush P-clips; the spine top rises over it; CV-1 keeps its top-edge notch, now drawn on the cut sheet) **Spine-top X1 run needs clipping (2026-11-26):** the X1 fill run (camlock → CV-1 → the rise to IBC-2's cap, X ≈ 5,200–5,833 at Z1,760, under Fan A) RESTS on the drain-riser spine's 18mm top edge with no hold-down. Find the part: a clip/strap that fixes a 1/2in (Ø21) PVC run to the top edge of 18mm ply (e.g. a one-hole strap or cushioned P-clip on a small block screwed into the edge), qty ~3 (either side of CV-1 + by the rise), and add it to parts.py + the 3D. Also decide whether the CV-1 seat notch (52 × 9mm) goes on the plywood cut sheet (the tee notch is gone).
- [x] (2026-12-04: drilled cable holes in the EP fascia + MPPT cross-member on each cable's crossing; P-04 branch onto the backing face; Cct C feed straight back through its hole; `ply:` allowlist entries removed) Electrical cables drawn INSIDE ply (EP access panel, MPPT cross-member, the Cct C branch on the skid)
  — ratcheted in `pipe_elbow_allowlist.txt` (`ply:` lines); fix in the electrical pass.

---

## ⏳ Light-trap parts-quote — pending research (2026-08-24)

- [~] **Brush + holder — KEEP AS-IS for now (2026-08-24: "drive to completed blueprints, optimize cost later").** Leave `ll-wiper-brush` (#4 3/16″ est) + `ll-wiper-holder` (Tanis Al est) + the current drawing (Sheets 4/6/7) unchanged — the design is complete; only the price is an estimate. **Cost-optimization candidate for later:** Grainger 18A417 brush + 18A320 holder (confirmed 1/8″ backing pair, 3/4″/19mm trim; only in 10-packs → $270+$259 for a 4-need — expensive as-is; a by-the-foot source would cut it). If adopted later, re-spec the drawing/constants to 1/8″ backing/19mm trim → cascade Sheets 4/6/7/10.
- [~] **Edge channel — KEEP AS-IS for now** (same "optimize later" call). `ll-edge-channel` stays est; candidate = McMaster 9001K723 (6063 Al confirmed, 3/64″ wall, $18.18/8 ft) + 8× L-clips still to source.

---

## 🛠 Tooling / infra

- [x] **Finish the left-rail-move (260) stale-value cleanup (2026-10 fab-tolerance sweep).** *DONE 2026-10-21.* Fixed the 3 named items — (a) the superseded bearer-beam/3-floor-leg comment block in `tbs_constants.py` rewritten to the current 5-floor-leg-cantilever design; (b) the drum-exit punch-out comment re-derived to the current values (reach 880 / 600mm punch-out over Yd 800–1560); (c) the spray-manifold end-X in `processing-tray-and-spray-bar.md` → the beam ends X=310 / X=4,599. Also swept the broader residue `check_consistency` CHECK A surfaced: `generate_walkway_diagram.py` (retired edge-beam header block → current cantilever; visible "TRAY RIM"/"FLOOR-LEG…" labels and `X=170/470/770/140` → `280/580/880/250`; stale inline `# NNN` comments), `generate_spray_bar_diagram.py` + `generate_floorplan_diagram.py` comments, and the stale `LEFT_WK_CANT_FOOT_X0 ≈147` comment (→110). Drawings were already correct (constant-driven); only comments + rendered labels were stale. *Left (ambiguous — not clearly left-rail residue): the Sheet-4 butt-joint "full-width edge beam (X=470)" + "X=470 bearer (Detail E)" refs, and walkway-report §post "sub-plate at X=140mm" (likely the sub-plate centre 0–280, i.e. current) — verify against the near/butt-joint geometry before touching.*
- [x] **Remove the 23 reserved/unused fab-part constants (2026-10 fab-tolerance audit).** *DONE 2026-10-21.* Audited all 23: **17 DROPPED** (genuinely dead — `CORNER_PLATE_BEND_R` already gone; plus `UJOINT_HUB_L`, `UJOINT_BOOT_LEN`, `CAM_CLAMP_BASE_W/D`, `CAM_CLAMP_HOLE_SP`, `CAM_CLAMP_N`, `BRACE_T`, `EP_RISE_X_P`, and five redundant aliases of still-used constants: `RWK_HL`→`RWK_HL_TIP`, `SPRAY_BAR_HOLE_SP`→`SPRAY_BAR_NOZZLE_PITCH`, `SPRAY_BAR_BORE`, `SPRAY_BAR_HOLE_DIA`, `LT_EDGE_CHAN_N/RIVET_PITCH/END_BOLT/T/W`→`LT_HBAR_*`). **6 were CHECK-E false positives** — actually consumed by the facts-injection system (`EVAP_CFM_RATED`, `IBC_CEILING_CLEARANCE_MM`, `BLUE_SUPPLY_GAL`, `COLLECTION_FILL_L`, `LOST_L` via `facts.yml constant:` refs) or the dependency-map injector (`XSLIDE_N` via `cdm:`); their `# reserved` annotation was removed (and the stale `# = 630/434` comments on `COLLECTION_FILL_L`/`LOST_L` fixed to the computed 622/465). **CHECK E was taught** to scan `facts.yml` + `component-dependency-map.md` so facts/cdm-wired constants are no longer mis-flagged. CHECK E now reports 0 dead.
- [x] **Tolerance/datum blocks — DONE 2026-10-14. Every tolerance/note block now renders via `draw_notes`.**
  Swept the hand-rolled `fig.add_axes` + `Rectangle` + text-loop pattern onto `tbs_drawing.draw_notes` (bold
  first-line title + bordered box): `generate_shelf_diagram.py` (`_tol_block`), `generate_pinhole_disc_holder.py`
  (`_tol_block`, PDH sheet 3), and `generate_electrical_diagram.py` (the power-box notes block, sheet 9). All
  output-equivalent (verified visually). **`generate_ibc_frame_drawing.py` was already compliant** — its
  `_datum_tol_block` already called `draw_notes` (the TODO over-listed it from a text-match). Gotcha captured for
  the future: `draw_notes` `pad_x`/`pad_y` default to `spacing`, which bleeds the border left of a fig-coord rect
  — pass small explicit pads (see the shelf/PDH fixes).
- [x] **Audit every sheet's page size — DONE 2026-10-14 (two passes).** Prompted by shelf-sheet4, where an
  `aspect="equal"` data axes was narrower than the figure, so a figure-coord block floated in the right margin
  *beyond* the title block. Fix pattern: size `figsize` so its aspect ≈ the data aspect (`xrange/yrange`) → the
  data axes fills the width → the title block (drawn on `ax`) spans the whole page; keep side blocks in **data**
  coords.
  - **Pass 1 (horizontal):** a harness ran every generator with `Figure.savefig` patched to compare each sheet's
    widest axes against the content x-union. 4 flags, all false positives (pinhole-panel, PDH sheet3/4 — title
    block on a dedicated full-width axes; film-joint-options — concept diagram, no title block). Shelf already fixed.
  - **Pass 2 (vertical — added after this pass MISSED a real one):** the horizontal check did **not** catch
    `electrical-sheet5`, where the true-scale panel elevation (BAT 1 bottoms at `BA_H_LO`=160) ran **into** the
    title block (bottom 7% of `ylim`). Found by eye, fixed (dropped the ylim floor). Then patched `title_block`
    to flag content dipping into the bottom title-block band: re-ran the whole set → electrical-sheet5 clears, plus
    4 **floor-background false positives** (lighttrap-sheet1, walkway-sections 3/4/5 — a ground/floor fill reaches
    the band but the white-filled title block sits cleanly below it; verified sheet3 + lighttrap by eye).
  - Canvas-edge clipping stays covered by `tidy_labels --overflow` (0.16 = zero genuine clips). No other sheet needs
    a page-size change. (Lesson: a title-block overlap can be **vertical** — content dropping into the band — not
    just a horizontal float.)
- [~] **Model-aggregation — Phases 0–3 DONE** (overview is now a thin aggregator; full history in [`model-aggregation-plan.md`](model-aggregation-plan.md)). Phase 3 (2026-10-10) added the `lint.py` ratchet gate `gate_overview_aggregation` locking overview to its sanctioned builder set, so it can never silently re-grow an owned builder and drift from its sub-model. **Remaining (optional polish, not blocking):** the two orphans `shelf` + `light_seal` are allowlisted as accepted (no sub-model home) — if a `context`/furniture owner is created, move them there and drop the allowlist entries (the ratchet flags the stale entries to keep the move honest).
- [x] **Label-overflow sweep — RESOLVED 2026-10-10.** The old `--overflow` measured each label vs its
  **axes data-box**, which over-reported badly: ~136 flags, but with `bbox_inches="tight"` (the house convention
  on most sheets) the canvas expands to include any margin label, so nearly all were deliberate margin captions
  that render fine. **Fixed the check to measure against the FIGURE CANVAS edge** (the real clip boundary) and
  skip tight saves entirely — the only save that can cut a label. Genuine clips found + fixed: **ibc_frame Sheet 1**
  (cut-list + datum/tolerance blocks off a full-bleed axis → widened the margin), **tray_slope + grp_cutplan**
  (edge scale/coordinate labels → gave the saves `bbox_inches="tight"`). Diagram set now reports **zero genuine
  canvas clips**. Remaining `--overflow` output is CROWDED advisories only (title-block labels deliberately close;
  bbox-whitespace over-reporting on multi-line labels — confirm on crop-zoom, not gating).
  - ✅ **spray_bar Sheet 7 `+192%` off-left FIXED (2026-09-28)** — it was a hidden DUPLICATE beam-section label
    on the nozzle panel; dropped it (beam is called out on ax_cf + dimensioned on ax_nz).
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

- [x] **`check_interference.py --bolts` — orientation/grip lint — DONE 2026-10-22.** The read-only pass flags
  every structural grip bolt EDGE (< 1.5·D to a member edge), FLOATING (pierces nothing), or PROJECT (shank past
  the grip). **Wired as a ratchet:** `--write` now appends the `--bolts` section to the committed
  `interference-report.txt`; a `_SANCTIONED_BOLT` baseline tags each flag `[OK <reason>]` or `[OPEN]`; and a
  `lint.py` advisory warns on any `[OPEN]`. Re-triaged against the live overview model (the 2026-08-17 list was
  stale — RWk J6 is already fixed at `RWK_J6_EP_H=190`): all 24 current flags are benign (fastener-type /
  precision-mechanism / non-structural-edge-member / drawn-D / AABB artifacts) and sanctioned with reasons; 0
  OPEN. **Deferred (nice-to-have, not blocking):** a `bolted_joint()` emitter so orientation is
  correct-by-construction (tracked in `skills/skill_fastener_convention.md`).

- [x] **Reconcile ALL 3D builders — the models are partial VIEWS of ONE design, not alternatives (2026-08-17, HARD PRINCIPLE) — DONE 2026-10-22.** The detection is complete (see the CHECK G note below); the principle is enforced by the `lint.py` emitter ratchet + geometry-equality harness + the new audit CHECK G. A design change must reflect in **every** model when they regenerate; the
  model must not drift. The GOOD pattern already exists — the IBC front bars are one shared builder
  (`generate_corridor_water_panel.py` `tote_restraint()`) that overview/ibc-stack/water all call, so the
  4-bar + cleat + M12×65 + hex-bolt changes flow to every model on regen. The DRIFT RISK is **dead/divergent
  re-implementations left lying around**. **PROGRESS 2026-08-17:** `ibc_rack()` (the OLD single-portal 2-bar+stub
  front-bar frame, X4734) was RELOCATED out of the live `generate_sketchup_model.py` into its sole consumer, the
  archived right-cantilever study — so the live module can no longer accidentally re-wire it (overview can't
  silently revert). **AUDIT DONE (2026-09-28):** swept every model builder — **no new/untracked duplicate
  emitters**; every multi-model component resolves to ONE shared builder the other models *call*, except the 5
  already-tracked clusters (2 live BLOCKED drifts = Fan-B band + tray sump foot [see the dedup item ↑], 2
  accepted = pinhole-wall representation + walkway-bracket LOD, 2 permanent Floor ghosts). The existing detection
  is two-tier in `lint.py`: the static `_cross_file_emitter_dups()` ratchet (name + `ruby_*` literal) **plus** a
  runtime geometry-equality harness (`_DUP_PAIRS`/`_record()`) for same-part-different-label copies (EP core,
  walkway bracket). **DONE 2026-10-22 — `check_consistency.py` CHECK G** (audit-side mirror of the commit ratchet,
  no reinvention): Layer 1 calls `lint._cross_file_emitter_dups()` + the `_EMITTER_DUP_ALLOW` allowlist, Layer 2
  runs the `_DUP_PAIRS` geometry-equality harness, Layer 3 is the name-alias net (`_EMITTER_ALIASES`) so a same-part
  copy under a DIFFERENT label can't slip the literal match. Running it unconditionally also **exposed + fixed** two
  latently-broken lint harnesses: `_record`'s `box` stub missing the new `mute` kwarg, and the **walkway-bracket
  `_DUP_PAIRS` pair retired** (the aggregation refactor made `walkway_brackets()` a single shared builder — no
  re-implementation to compare). EP-core geometry agrees; alias net exercised (context-floor group).

- [x] (2026-12-07: closed — every model's per-model pass is 0 OPEN, see below) **`--solids` larger sanctioning pass (model-wide, beyond the named categories).** The
  `check_interference.py --solids` sanctioned list currently covers only the categories triaged in the
  walkway/IBC/light-trap/fan/tray work (one-piece formed parts, compression seals, bearing fits, liquid
  contents, seated connections). Run model-wide it still surfaces **~164 OPEN in the film-plane corner
  gimbal alone** (U-rail↔depth-rail, cross-slides, gibs, UHMW pads, trolley/U-joint) plus a few other
  mechanisms — mostly intentional one-piece/bolted/bearing overlaps that just aren't classified yet. To
  make `--solids` report globally clean: walk each mechanism, butt/notch the genuine fused-seam defects,
  and extend `_SANCTIONED_SOLID` with the rest (each with a reason). Larger effort; do per-mechanism.
  - **PASS 2026-10-22 (overview, live):** sanctioned the UNAMBIGUOUS classes — welded frame joints
    (drum frame rails↔posts/rails/axle-beams/channel-support strips), one-piece parts (EP shroud,
    rear-panel bracket, formed channel strip), molded filter housings, bearing stub↔flange↔collar fits,
    welded wall-hanger L + RWk ribbon cross-beam + D-ring holder, telescoping arm/pole, continuous
    feed-hose. **110 → 56 OPEN (41 → 95 sanctioned).** RESIDUAL — **56 FLAGGED for a seat/slot-depth
    design review** (NOT sanctioned from geometry alone, per owner call): the Light-Trap HOUSING SKIN
    seats (~48: H-mullion↔arc/band/cap/skin/rim/edge-channel/wiper, cap↔rim-angle, arc↔rim-angle — incl.
    the 4,023/1,835/963/691 cm³ ones), the **film-plane 2×2 angle frame corners** (4, bolted — lap vs
    butt?), and the **carriage-plate↔clamp-spacer** stack (4, film-plane precision). Confirm each as
    as-designed → sanction, or fix the box-model → butt. No model geometry changed this pass.
  - **GROUP 1 (Light-Trap housing/drum) RESOLVED 2026-10-22.** Owner review found the 3D `--solids` numbers
    there are AABB over-counts — the LT is thin CONCENTRIC ARCS (housing Ø800, drum/rim Ø755) + slotted/seated
    skin, so bounding boxes over-count while surfaces seat or clear. Sanctioned the 17 housing/drum skin
    pair-types (each with its reason) and **fixed one genuine 2D bug the review surfaced** — RLT Sheet 4's
    shell→cap lap drew the shell ~50mm past the 25mm rim lip (now `LIP+125`, flush at `LT_LAP_H`).
    **56 → 8 OPEN (95 → 143 sanctioned).** Residual 8 = Group 2 (film-frame 2×2 corners) + Group 3
    (carriage↔clamp), still pending review.
  - **OVERVIEW set CLOSED 2026-10-27 (Groups 1–3 all resolved).** Group 2 = film-plane perimeter-frame
    corners — 45° mitered + TIG-welded (film-plane Sheet 17), box-model full-length-overlap artifact →
    sanctioned. Group 3 = spray-bar wheel-carriage — the beam clamp + spacer sandwiches the beam AND the
    carriage plate (SPRAY BAR Sheet 10), bolted stack → sanctioned. The review also fixed two real 2D
    drawing bugs (light-trap Sheet 4 shell overshoot, Sheet 10 beam-notch rivet) + added the beam-notch
    light-seal. **`--solids` is PER-ACTIVE-MODEL**, so this cleared the OVERVIEW doc only. **REMAINING — a
    per-sub-model pass:** ~~`lighttrap`~~ **CLOSED 2026-12-05 — 0 OPEN / 115 sanctioned** (the last 5 were
    real: a duplicate near opening-edge stile coincident with the leaf free-edge stile — removed — and the
    near/far bay top+bottom beams running 50mm into the stiles — now butt their faces). Still to do, each as
    its own `--solids` pass against that live doc: ~~overview~~ (re-check CLOSED 2026-12-05 — 0 OPEN / 169;
    the 25 new hits were sub-features of one valve/fitting, now matched by the same-tag `_COTS_SUBFEATURE`
    rule), ~~film-plane-mechanism~~ (CLOSED 2026-12-05 — 0 OPEN / 61; 106 of the 126 were the Corners,
    Movement and Shell scenes re-drawing the same rails — the check now skips pairs whose tags never share a
    scene; the rest were one formed channel's web/flanges + the 4040N12 clamp on its input stub),
    ~~ibc-stack~~ (CLOSED 2026-12-05 — 0 OPEN / 30, already covered by the existing classes), ~~walkway~~ (CLOSED
    2026-12-05 — 0 OPEN / 16), ~~spraybar~~ (CLOSED 2026-12-05 — 0 OPEN / 6), ~~electrical~~ (CLOSED 2026-12-05 — 0 OPEN / 5), ~~water~~ (CLOSED 2026-12-05 — 0 OPEN / 40), ~~construction~~ (CLOSED 2026-12-05 — 0 OPEN / 222: the BR rail end flange, the Chem Shelf hinge
    and the cam latch through the free-edge stile were real and are fixed — the latch now mounts on a bridge tab), ~~mini-tbs~~ (CLOSED 2026-12-05 — 0 OPEN: the junction
    walls' tops stopped under the top flaps), ~~pinhole-disc-holder~~ (CLOSED 2026-12-05 — 0 OPEN).
    **The per-sub-model `--solids` pass is COMPLETE: every model is 0 OPEN.**
  - **Film-plane blueprint Phase-0 triage (2026-09-05, `filmplane-bp`).** Ran `check_interference.py`
    against the live `film-plane-mechanism` model. **Pipe/solid OPEN = 0.** `--solids` = **165 OPEN**,
    dominated by U-channel **web↔flange self-overlap** (one-piece extrusion modeled as boxes — intentional),
    seated **rail↔frame** contacts, and **stub↔bore** fits — no fused-seam defect in the sample; matches the
    "mostly intentional, just unclassified" characterization above. The detail sheets (12–20) draw these as
    designed. Full `_SANCTIONED_SOLID` classification stays THIS separate task, not the blueprint.
    `--bolts` = **21 flags, none a genuine structural defect:** the frame-corner **7mm<9mm** (×8) is M6 into
    the purchased **McMaster 4040N12 shaft-support clamp** (catalog-fixed hole pattern, precision fit — NOT a
    1.5×D-in-steel structural grip; can't widen/move a bought part's hole), frame-corner "in Input stub 3/8"
    (4.8<9) is a worst-edge artifact (can't get 9mm edge in a 9.53mm stub), thumb-screw/rail-fixing PROJECT
    33mm is by-design (graspable), IBC wall bolt 18<21 is nominal-OK. **These precision/catalog bolts should
    be added to the `--bolts` `_MECH_KEYS` filter** (deferred — lint hygiene, not blueprint).
  - **Two bolt flags for ALVIN, outside the corner-mechanism sheet scope:** `Foot anchor M12 edge 5mm in
    Frame rail (Yd)` and `FP combined beam TEK screw 55mm past grip` (far-left combined beam, Sheet 11 area) —
    the TEK projection looks like a real drawn-length issue; worth a separate look, not part of Sheets 12–20.
  (Scoped out of the 2026-08-16 named-category pass.)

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
- [x] **Aug 2026 full re-price — SWEEP COMPLETE across all 6 systems (2026-08-01); CLOSED 2026-10-07.** The re-price is done: every system is firm-priced on its material drivers, prices were re-verified on each part touched through the autumn design work (lighting, conduit clips, fan-B/evap reconciliations), and the only remaining items are the **deliberate firm-at-build deferrals** below (fab quotes, steel-yard bulk, at-purchase confirms) — by the material-now/fab-later rule those are not open work, they firm at order. electrical / water / spray = 100% firm-priced; film / ibc-frame / shelf = material drivers firm, fab + bulk-steel deferred (rule below). Grand total settled **$25,874 / $30,346 / $36,874**. Notable moves: spray beam → single 16 ft 0.062in SS tube (no butt weld, sag-checked, −$394); corner L-plates $58.90 ea; U-joint boots, GHS labels, citric acid, pH buffers, zip ties, powerpole, blade fuses, ph-cal all firmed; wall-seat-saddle split into 8mm/10mm plate lines; bolt-m12x40 → 18-8 SS 92314A744. **Rule established** ([[feedback_material_now_fab_later]]): quote RAW MATERIAL now (the driver); defer fab (cut/bend/weld) to post-blueprint; bulk structural steel = steel-yard/freight quote, NOT online cut-to-size (which caps at 96in + overprices ~3×). **Deferred (owner-side, not blocked on me):**
  - **Fab quotes (post-blueprint):** film cross-slide assembly (¼in bar firm $134.73, + UHMW/gib/fab), the 2 wall-seat-saddle plate cuts + weld.
  - **Steel-yard bulk quotes:** `ibcf-rhs`/`ibcf-feet`/`ibcf-wall-backing` (2×2×⅛ A500 + A36 plate), `shelf-steel-shs` (1×1×⅛ A500 6 m). Estimates are realistic bulk figures.
  - **At-purchase confirms:** `shelf-folding-stays` + `shelf-transport-latch` (zinc chosen, estimates hold).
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
- [x] **Fastener standardization — DONE (decisions complete; residual is blueprint-gated / user-sourced).** All per-family decisions landed (M5 retired, M6 nut merge, M8/M10/M12/M4 settled → ~7 metric lengths from ~12); full record in `fastener-standardization.md`. Remaining itemization is blocked on blueprint dims (tracked in the BOM-gaps table) and the `SKU pending` rows are sourced at order by rule — nothing left to decide:
  - ~~**Tilt-swing board** fastener itemization~~ — **CLOSED (moot): the tilt-swing mechanism was RETIRED
    2026-09-21** (optically inert) and replaced by the pinhole disc holder; its off-registry fasteners
    (M8×1.0×80 / M12×45 / M16×55 / M6 set screws / dowels) went with it. The successor's fasteners — 4× M6
    mount bolts + 4× M6 thumb screws — are already itemized in `parts.py` (`front-board` system) and carry
    firm SKUs. See `fastener-standardization.md` §Front board.
  - ~~**M5 → flange bolt + nyloc**~~ — **CLOSED (superseded):** the chem-shelf ply-primary redesign retired M5
    by moving the ply attachment to **¼-20 pronged tee-nuts** (not a flange-bolt fold) — the flange-bolt
    prediction was overtaken. No M5 remains anywhere. Chem-shelf blueprint is fab-complete (datum/tolerance
    block added 2026-10-14). See `chem-shelf-blueprint-spec.md` + `fastener-standardization.md` §M5.
  - ~~**Filter bracket 244718 — confirm URL + price**~~ — **DONE:** `filter-skid-frame` carries the Fresh Water Systems URL + firm $10.50 (bracket-only Pentair 244718, 2026-09-07). Residual fastener itemization (M4 grubs, pivot M12 anchors) is **blueprint-gated** per the BOM-gaps table in `fastener-standardization.md`; the `SKU pending` rows are user-sourced / firm-at-build by project rule.
- [ ] **`pinhole-shim`** — Lenox SS-3/8-DISC laser-drilled pinhole; firm via RFQ once the optics drawing set is design-complete.

### Bucket 3 — ACTIONABLE ON BUILD
- [ ] **Ferric ammonium oxalate — chemistry sourcing lever, DEFERRED to construction (2026-10-14).** $4,026, the
  biggest single line (`amfe-rich/standard/lean` = $2,196+$1,098+$732 @ $64.20/kg; plus `ferri-rich` potassium
  ferricyanide $582). It's a **sourcing** lever — bulk/cheaper supplier, or trim the *rich* coat tier (even 15% ≈
  $600) — NOT a material swap or a design change, so it has no bearing on the design phase. Run the chemistry
  sourcing pass at order/construction time, then cascade through `parts.py` → `costing.py`.
- [ ] **Container corrugation depth — PARKED pending physical measurement (EARLY procurement gate, post-blueprints).** The design side is CLOSED and robust to the unknown: `CONTAINER_CORRUGATION_DEPTH=30` (conservative max of the 25–30mm ISO side-wall range), the IBC wall-hangers use **M12×70 partial-thread** sized for the 42–54mm worst-case grip, and the BOM already carries **2 shim washers per bolt** (`91166A290`) to pad the grip if the real wall measures shallower. **Gate action (do FIRST, before ordering any wall fastener / bracket plate):** once the actual container is on site, **measure the real side-wall corrugation peak-to-valley**; if <30mm, confirm the shim count and whether M12×70 can drop to a shorter partial-thread length; apply **A36** to the final bracket-plate specs. No desk work possible — needs the physical container.
- [ ] **Walkway grating.** American Grating is primary (~$830 public list, banded $830–$1,050 for freight/cut); get the **firm cut quote + SoCal freight** at build. **McNichols is a FIRM SHIPPED fallback: 2× 48″×144″ @ $796.77 = $1,593.54 + $456 freight = $2,049.98 shipped (firm 2026-07-24)** — ~2× the American estimate, and its 4′×12′ sheet would re-nest the cut plan if chosen.
- [ ] **Container** — `container-20ft` (±$1,500) + `container-delivery` (±$500), firm at purchase.
- [ ] **Fab estimates.** All `*-fabrication` lines (`tray-fabrication`, `ll-fabrication`, `ibcf-fabrication`, `sp-door-fab`) + `tray-ss-sheet`, the film-plane fab (skate carriage, 304 cross-slides, cam clamp), and the `sp-pivot-post` collar, and the **drum hub stubs** (`ll-stub-shafts`, light-trap Sheets 5–6: upper = one-piece turned 1045 Ø127 bar → Ø75 h6 seat + Ø116 flange with 6× M8 tapped on Ø95.5 + DIN 471 groove + M10 tapped end; lower = plain Ø75 h6 × 34.65 shaft with Ø30 spigot, 4× M8 tapped end face, 2× DIN 471 grooves — turning quote, added 2026-12-15) — quote to shops once the drawing set ships. ≈±$1,500.
- [ ] **Buy the film-plane U-joints (`fp-ujoint`).** Belden **SSNBUJ750x3/8KB** (Grainger **41D816**) — needle-bearing, 3/8" keyway + set screw, stainless, 45°, factory-booted. **$252.13 ea × 4 = $1,008.52**, + 8× 3/32×3/64 SS machine keys (`fp-ujoint-key`, ~$6–10 lot) + keyseat the 3/8" stubs. Firm-priced (2026-08-13); purchase at build. **Confirm the set-screw torque spec with Belden/Grainger** (datasheet gives static breaking 95 in-lb only). Supersedes the retired plain UJ-SS750x375 + separate 806VF1 boot.
- [ ] **IBC flex-connection `s60-reducer` interface (bench).** The sourced reducer (Charlotte `PVC021071300HD`, 2"×1" Sch-40) is **spigot×slip (solvent-weld)**, but the tote adapter (Granatan S60→2") outputs **2" MALE NPT** — a spigot×slip bushing is glue-only, so it needs a **2" MPT×socket transition** to mate (or swap to a **2"FNPT×1" reducer**). Verify/resolve the tote-adapter interface at the bench. (2026-07-29.)
- [x] **IBC flex-connection clamp size (bench).** `ibc-flex-clamp` is an Apollo **#12** (½"–1¼", `IDL0410PK`). The flex hose is cut from the 1"-ID / **1¼"-OD** tray-suction coil, so over a barb the OD approaches/*exceeds* the #12's 1¼" max — **verify the #12 closes and seals; step up to #16 if it bottoms out.** (2026-07-29.) — Everbilt 6720595 3/4–1-3/4in, 2026-11-30.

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
- [ ] **Wall corrugation — measure on the ACQUIRED container.** Rib pitch (457mm nominal; not in ISO 668 or a US standard), corrugation depth (30mm assumed — sets every wall-bolt grip) and the outer trough opening (the 100/120mm walkway reinforcing plates must bridge it). Cut every wall-bolt crush sleeve (walkway WF6 + IBC hangers + film-plane saddles/flanges + hinged-panel stay anchors, M16) to the measured hollow, and confirm each sleeve lands on a corrugation flat (the M16 stay sleeve is Ø34.9). Re-station the near/far walkway brackets and re-check the M12×70 length in walkway_load.py if they differ.
- [ ] **Floor-anchor sub-plates — finalize on the ACQUIRED container.** Plate dimensions, members spanned, and TEK count are container-dependent (§3.4a / §5.1a): on receipt, survey the cross-member stations + door-end sill + any forklift pockets, then cut each plate and drill its on-site TEK clearance holes to the surveyed steel. (IBC 619×270 (cut list)×8; walkway ~1900×350×8 continuous — both representative.)
- ✅ **3D models — floor-anchor sub-plate + shortened post (`FLOOR_PLATE_T`).** DONE 2026-10-12: `cp.frame()` + `walkway_model` carry the sub-plate (under the IBC feet + the continuous walkway sill→tray plate), feet/legs raised onto it, posts cut shorter by the plate thickness (frame top fixed), J6 backing-plate follows the raised ring. All **6 models re-sent → saved → pushed to Sketchfab → committed** (overview, walkway, ibc-stack, water, film-plane-mechanism, construction); `manifest.py --check` = all 11 current; `check_interference` = 0. (Residual `check_consistency` "FLOOR_PLATE_T only in 2D" on the ibc-frame pairing is the pre-existing shared-`cp.frame()`-module heuristic artifact, same as `IBC_FOOT_PLATE_T`/`IBC_FRAME_RHS`.)
- ✅ **Winged-TEK SKU URL backfill — DONE 2026-10-12.** `ibcf-floor-tek` + `walkway-floor-tek` (`F14C325FDC`, #14×3¼″ winged self-driller) now carry the Fasteners Plus product URL; parts-identity lint advisory cleared.
- ✅ **Walkway** — datums/tol box, plate schedule, per-bracket fab sheets, WF/WW weld marks. Sheet 3 cantilever plan leans on the cut-list/plate schedule (within GA convention). **Fix:** `walkway_sections` title blocks read "SHEET N OF 5" on sheets 1–5 but the set has 6 sheets → "OF 6".
- ✅ **Hinged panel + light lock** — both fab-grade; lighttrap carries true machine fits (H7/h6, DIN circlip/retaining grooves, datums). Hingepanel has no general-tol note block (acceptable — its only precision joint is COTS bearing/bushing); welds are glyph+prose not AWS symbols (house style).
- ✅ **Electrical** — install-ready: circuit IDs, AWG, OCPD ratings, device + fuse schedule, true-scale panel, fabricated power-box fully dimensioned (Sheets 8–9). Optional: conductor-ampacity column.
- ✅ **Optics/pinhole + chem-shelf** — PDH disc/holder fab-complete (CNC tol block, Ø82 H7 seat holds the optical axis); pinhole-wall elevation = GA (correct); chem-shelf fab-complete. Polish: PDH plate/disc thickness only in captions (no edge dim); 6061 carrier central bore Ø undimensioned; PDH Sheet 2 scale-note mislabel ("1:3" vs ~1:1.15); typo "Conatiner" in pinhole-wall.
- [x] **Water / tray / spray — GAP CLOSED 2026-10-10.** Added the three missing fully-dimensioned, monochrome, datum/tolerance-carrying fab sheets to `generate_spray_bar_diagram.py` (now 11 sheets): **Sheet 9** spray-beam + manifold full-length station layout (cut length 4,289, 43 nozzle stations @100mm, 7 feed-tees @550, carriage-clamp + ball-joint stations, Section A-A; correctly shows NO beam-wall drilling — the saddle-tees tap the external LDPE manifold), **Sheet 10** wheel-carriage plate (280×60×5 6061-T6, notch + 12-hole drilling, 2 req), **Sheet 11** processing-tray pan (304 SS 1.5mm, 2-panel 2,195×2,200, 50mm rim fold, pressed 180×100×20 sump, 12× M6×16 seam pattern, PLAN + exaggerated SECTION). Embedded in the report; registered everywhere; all gates green. Also **reconciled the 2026-08-11 cascade miss** that this exposed: the prose/parts "44 nozzles → 43", "4,399 → 4,289mm span", "2,175 → 2,195mm panel", sump "150 → 180mm", plus the stale `tbs_constants` inline comments. **Residual (COTS-pending, flagged in-code):** the carriage saddle-bolt + clamp-bolt spacings (Sheet 10) are chosen values — confirm vs the Boxonly saddle clamp catalog at order. **3D nozzle-span note — RESOLVED 2026-10-10 (no re-send):** `generate_spraybar_model.py` referenced `PROC_OPEN_X_L..R` for the nozzle span with a "stay in the open zone" comment, implying a 3D-vs-2D drift. Investigated: the open zone (580–4329) and the full beam (310–4599) are **concentric** (both centered on the film-plane center 2454.5), so the symmetric centering formula places the 43 nozzles at the **identical** stations (354.5…4554.5) either way — exactly matching 2D Sheet 9. Changed the span reference to the beam ends (`NXL,NXR = XL,XR`) + fixed the comment so the code intent matches the 2D; `manifest --check` confirms the `.rb` hash is unchanged (byte-identical geometry), so no `.skp` re-send / Sketchfab push was required.

- [~] **★ FINAL cross-cutting step — fastener standardization (LARGELY EXECUTED 2026-09-07, branch `part-reconcile`).** Full status + rationale live in **`fastener-standardization.md`** (target revised to metric families **6→5** — M5 retires, M10 KEPT). **Done this pass:** IBC J2/J7 spec reconciled to M12×65; M8 washer text/key/duty; **M12 wall bolts unified to one zinc length (×70)**; **5/16→1/4 ply-mount** (5/16 family retired); **#14 TEK unified** (90822A620); **optical-plate M12×40 itemized + socket→hex**; **TSB central M16→M8×1.0**. **Reversed on evidence:** M10 KEPT (thin light-trap hosts preclude M12 CSK); ⅛″ rivet consolidation INFEASIBLE (no grip spans both laps). **Remaining:**
  - ~~**M5 → flange bolt + nyloc**~~ — **CLOSED (superseded):** the chem-shelf retired M5 via ¼-20 pronged tee-nuts, not a flange-bolt fold (prediction overtaken); no M5 remains. Chem-shelf fab-complete (tol block added 2026-10-14).
  - ~~**TSB registry merge** / **tilt-swing A4/316→304 downgrades**~~ — **CLOSED (moot):** both were gated on a
    "TSB blueprint review" that no longer exists — the tilt-swing board was **RETIRED 2026-09-21**. The successor
    pinhole-disc-holder fasteners are already in the `parts.py` `front-board` system (4× M6 mount + 4× M6 thumb
    screws, firm SKUs); no registry merge or material downgrade is outstanding.
  - **BOM-gap itemization** (M4 grubs, M4 cam-mounts, M12 pivot anchors/hinge brackets) — each blocked on a length dim; itemize per the owning sheet, don't assume.
  - **#14 TEK washer + M8×1.0×50 central SKUs** — SKU-pending items to firm at order.

- [ ] **Walkway — RIGHT-walkway wall-cleat blank promotion (minor residual from Phase 1.2).** The wall-cleat
  blank (`_rwk_wall_cleat`: plate 90×8, shelf 90×55×10) is still a model-local literal; promote to
  `WALKWAY_CLEAT_*` constants if/when the cleat gets its own 1:1 cut sheet (the §10.5 plate schedule already
  lists it). *(The grate-clip pitch was resolved in Phase D — `WALKWAY_GRATE_CLIP_PITCH` = 610mm/24".)*
- [x] **IBC frame — joint-mark naming (J1–J9) revisit (2026-08-18).** DONE 2026-11-13 (docs/2D/BOM + 3D):
  `J1–J9` → descriptive part-grouped marks **FA1/FA2** (floor-anchor), **BC-C/BC-W** (bar-cleat corridor/wall),
  **WH** (wall-hanger), **CJ** (cantilever-arm joint), **RP1/RP2** (rear panel), **SP1/SP2** (side panel) — §3.5
  schedule relabeled + family legend added; cascaded through the IBC 2D drawings, plate-schedule, load-case,
  `parts.py`, `costing.py`, `master-shopping-list`, walkway cross-refs, **and the 3D model part-names
  (water/overview/ibc-stack/construction/walkway/film-plane-mechanism `.skp` re-sent + pushed to Sketchfab)**.
  Also resolved the latent film-plane `J1–J5` collision (IBC moved off `J`). Interference report + manifest
  refreshed, all gates green. See [[feedback_joint_mark_must_label_diagram]].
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
