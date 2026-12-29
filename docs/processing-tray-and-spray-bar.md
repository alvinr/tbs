<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Processing Tray & Spray Bar Assembly

## 1. Purpose

Cyanotype prints on muslin substrate (<!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm) require a controlled flood wash
to remove unexposed sensitizer chemistry after UV exposure. The processing tray provides
the containment surface and the spray bar delivers even water distribution across the
full print width. Together they form the print washing subsystem of the
[water system](water-system-report.md).

The body of the report covers what the tray and spray bar are and why; the shop drawings for every fabricated part are in [Appendix A](#appendix-a-fabrication-drawings).

**Design goals:**

- Flood the entire print surface uniformly in a single pass (~44 seconds)
- Contain all wash water within a sealed tray — no penetration of the container floor
- Drain water to a sump for pump-out and recycling via the Brown circuit
- Single-operator use from the walkway — no stepping on the print surface
- Permanently installed — no removal required for transport mode conversion

<!-- brochure:skip -->
**Interactive 3D model** — the processing tray, spray-bar gantry, carriages, feed manifold, and push pole. Drag to orbit, scroll to zoom.

<div class="sketchfab-embed-wrapper">
  <div style="position:relative;width:100%;padding-bottom:56.25%;">
    <iframe title="TBS-001 Spraybar Model" frameborder="0" allowfullscreen mozallowfullscreen="true" webkitallowfullscreen="true" allow="autoplay; fullscreen; xr-spatial-tracking" execution-while-out-of-viewport execution-while-not-rendered web-share src="https://sketchfab.com/models/18fb381fbf48459cac25dcaa23958387/embed" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"></iframe>
  </div>
  <p style="font-size: 13px; font-weight: normal; margin: 5px; color: #4A4A4A;"><a href="https://sketchfab.com/3d-models/tbs-001-spraybar-model-18fb381fbf48459cac25dcaa23958387?utm_medium=embed&utm_campaign=share-popup&utm_content=18fb381fbf48459cac25dcaa23958387" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">TBS-001 Spraybar Model</a> by <a href="https://sketchfab.com/alvin91403?utm_medium=embed&utm_campaign=share-popup&utm_content=18fb381fbf48459cac25dcaa23958387" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">alvin91403</a> on <a href="https://sketchfab.com?utm_medium=embed&utm_campaign=share-popup&utm_content=18fb381fbf48459cac25dcaa23958387" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">Sketchfab</a></p>
</div>
<!-- brochure:endskip -->

---

## 2. Processing Tray

### 2.1 Specification

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Material | 16 ga (0.0598in, 1.5mm) 316 or 304 stainless steel, whichever quotes cheaper, 2B mill finish, from 60 × 120in sheets | Chemically inert to ferricyanide wash water; resists pitting from citric acid pH adjustment. The wash carries no chloride, so 304 is enough; 316's molybdenum adds crevice resistance at the bolted laps, so it is taken when it is the cheaper sheet. 2B (not #4 brushed) — the brush is a cosmetic upcharge unneeded for a drain pan ([tray research](tray-research.md)) |
| Overall footprint | 4,349 × 2,200mm (3 panels, field-bolted) | Fits inside film plane rails (X=<!-- BEGIN fact:film_plane_left_x_mm -->260<!-- END fact:film_plane_left_x_mm -->–<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->) with 20mm clearance per side |
| Panel size | <!-- BEGIN fact:tray_blank_w_mm -->1,511<!-- END fact:tray_blank_w_mm --> × 2,300mm flat blank, all three | Each panel is cut from one 60 × 120in sheet (the 120in length runs across the near and far rims); 72in-wide 16 ga is rarely stocked, and no stock sheet is wide enough for a two-panel pan. The blanks are all the same width, so the two end panels, whose blanks also fold the side rim, are <!-- BEGIN fact:tray_panel_w_end_mm -->1,461<!-- END fact:tray_panel_w_end_mm -->mm on the floor and the middle one the full blank width. Two <!-- BEGIN fact:tray_seam_lap_mm -->42<!-- END fact:tray_seam_lap_mm -->mm shingle laps (silicone-bedded, 12× M6×16 each), both clear of the pickup well. In the gutter the water runs toward the well, so each end panel laps over the middle one; on the floor the fall runs along the seams (§2.6). Each panel fits through the cargo door opening (2,340 × 2,280mm) |
| Rim height | 50mm (all four sides) | Contains 6mm flood depth with margin; constrained to ≤75mm by film plane carriage clearance |
| Floor-to-rim height | 50mm | Tray sits on tapered HDPE shim strips on the container floor |
| Fall | 1:200 **Yd-only** (10mm over 2,200mm, far rim → near rim); level across X | Level-across-X keeps the full-width spray beam level so it clears the walkway arms; lateral drainage is off the surface via the near-rim gutter |
| Near-rim gutter + center pickup | <!-- BEGIN fact:proc_tray_gutter_w_mm -->100<!-- END fact:proc_tray_gutter_w_mm -->mm gutter along the near rim (<!-- BEGIN fact:proc_tray_gutter_w_end_mm -->97.5<!-- END fact:proc_tray_gutter_w_end_mm -->mm on the two end panels, whose step nests outside the middle panel's at the laps): a <!-- BEGIN fact:tray_gutter_offset_mm -->4<!-- END fact:tray_gutter_offset_mm -->mm press-brake offset in each panel, falling 1:<!-- BEGIN fact:tray_gutter_fall_ratio -->400<!-- END fact:tray_gutter_fall_ratio --> on a tapered HDPE gutter shim from each tray end (Z<!-- BEGIN fact:tray_gutter_z_end_mm -->16.5<!-- END fact:tray_gutter_z_end_mm -->) to the pickup (Z<!-- BEGIN fact:tray_gutter_z_center_mm -->7.89<!-- END fact:tray_gutter_z_center_mm -->, X=2,386), with a <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm step down at each seam, where a 180 × 100mm well is pressed <!-- BEGIN fact:tray_well_depth_mm -->6.4<!-- END fact:tray_well_depth_mm -->mm deeper | Self-draining to one pickup; well bottom rests on the container floor (Z0). The sheet follows the gutter, so the floor edge beside it dips toward the pickup and blends back to the Yd slope within 500mm |
| Weight (empty) | ~<!-- BEGIN fact:tray_pan_kg -->124<!-- END fact:tray_pan_kg --> kg (3 panels) | Stainless, 1.5mm × <!-- BEGIN fact:tray_pan_area_m2 -->10.43<!-- END fact:tray_pan_area_m2 --> m² of flat blank (two end panels + the middle, rims included) × 7.93 kg/m² per mm; shims, gutter bridges and seam bolts excluded |
| Weight (operating, 6mm flood) | ~<!-- BEGIN fact:tray_operating_kg -->181<!-- END fact:tray_operating_kg --> kg | Tray + ~<!-- BEGIN fact:tray_flood_l -->57<!-- END fact:tray_flood_l --> kg water (6mm over the 4,349 × 2,200mm tray ≈ <!-- BEGIN fact:tray_flood_l -->57<!-- END fact:tray_flood_l --> L) |

The pan fabrication drawing is Sheet 11 in [Appendix A](#appendix-a-fabrication-drawings).

### 2.2 Slope Support — Tapered HDPE Shim Strips

The tray's 1:200 **Yd-only** slope (far rim → near rim, level across X) is achieved by tapered
HDPE shim strips bonded to the container floor beneath the tray. No risers, no under-tray plumbing —
the tray sits directly on the shims; the surface sheets to the near-rim gutter, which falls inward to
the single center pickup.

![Water System — Sheet 3: Drainage Plan](assets/water-system-sheet3.png)

| Parameter | Value |
|-----------|-------|
| Material | HDPE flat bar, 50mm wide |
| Quantity | 5 strips running full tray depth |
| Spacing | Evenly spread, <!-- BEGIN fact:proc_tray_shim_pitch_mm -->1074.75<!-- END fact:proc_tray_shim_pitch_mm -->mm apart across the tray (X), the outer two flush with the tray's side bend lines; all clear of the two seams (Tray Slope Sheet 1) |
| Profile | Tapered: ~20mm at near rim (drain end — the floor's near edge sits 20mm above the container floor so the gutter and its pressed well fit below it) → ~30mm at far rim; the near ends of the strips are cut down to follow the floor edge's dip beside the gutter. The strip under the middle panel is <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm thinner all along (§2.6) |
| Construction | 3/4" + 1/2" HDPE strips laminated with 3M DP8010 structural acrylic (an HDPE-rated adhesive — construction adhesive does not bond HDPE to HDPE), then taper-cut |
| Attachment | Bonded to the container floor with the same 3M DP8010 (abraded HDPE + cleaned floor, weighted flat to cure) — one adhesive for the lamination and the floor bond |
| Function | Creates the Yd-axis slope; the surface is **level across X** (no crown) — lateral drainage is via the near-rim gutter to the center pickup |
| Gutter shims | 100mm strips of ½in HDPE under the gutter, planed from 15mm at the tray ends to 6.4mm at the pickup, with a <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm step at each seam (±0.3mm); the outer 920mm at each end stands on a bonded ⅛in strip. The gutter falls 1:<!-- BEGIN fact:tray_gutter_fall_ratio -->400<!-- END fact:tray_gutter_fall_ratio -->; bonded with the same DP8010 |

### 2.3 Sump Well and Pickup

Instead of a through-floor drain fitting, the near-rim gutter drains to a shallow pickup well
pressed into the middle panel at the gutter's **center** low point. P-04 draws from the well via a suction pickup
that rises through the walkway grate, turns to the pinhole wall at deck level, rises up the wall
clear of the walkway cantilever brackets, and runs along the pinhole wall to P-04 on the filter
skid — no penetration of the tray or container floor.

![Water System — Sheet 4: Drain Cross-Section](assets/water-system-sheet4.png)

| Parameter | Value |
|-----------|-------|
| Well dimensions | 180mm (X) × 100mm (Yd), pressed <!-- BEGIN fact:tray_well_depth_mm -->6.4<!-- END fact:tray_well_depth_mm -->mm below the gutter floor, bottom on the container floor |
| Pickup location | near-rim gutter low point, **X=2,386 (center)** |
| Forming | Pressed into the middle panel during fabrication |
| Pickup | [Lifegard R441008](https://lifegardaquatics.com/) ½" low-profile strainer, face-down 3mm off the well floor, its spigot pushed into a ½" slip coupling on the suction pipe end, so P-04 draws the well down to ~3mm. P-04 self-primes, so there is no foot valve. Size to measure at receipt (no drawing published). |
| Pickup height | Screen end 3mm above the sump floor |
| Suction line | ½" PVC Sch-40 — rises through the walkway grate, turns to the pinhole wall, up the wall clear of the cantilever brackets, then along the wall → a hose → P-04 on the filter skid |
| Pump | P-04 (Shurflo 2088, 12V DC, self-priming; 3.5 GPM with an open outlet, shuts off at 45 PSI) |
| Discharge | P-04 → SV-02 → 3W-DV-02 → filter train → IBC-3 (Brown buffer), or straight to IBC-4 (Waste) ([Water System Report §4.2](water-system-report.md)) |

**Why sump pickup instead of a through-floor drain:**

1. **No penetration** — eliminates leak risk from a bulkhead fitting seal
2. **No under-tray clearance needed** — tray sits flat on shim strips
3. **Simpler fabrication** — a pressed well is cheaper and more reliable than a welded bulkhead union
4. **Easier to protect** — no exposed plumbing beneath the tray during transport
5. **Field-serviceable** — the strainer comes out for cleaning: open the snap clip beside the suction pipe's top elbow at its catch, lift the pipe about 20mm and pull the strainer down out of its coupling. The clip is a [Spears CLIC-005](https://parts.spearsmfg.com/sourcebook/PIPETECH_PIPE_TID_T.pdf) standing open side up on a plywood ledge, so the pipe lifts straight out; shut, its working load is 250 N at 73°F by the maker's table, against the 14 to 55 N that bending the pipe up takes (calculated). The nylon is good for -40 to 230°F. The pipe itself is glued and stays

### 2.4 Containment Liner

A fresh 6-mil black LDPE sheet is laid over the tray surface before each session. The
liner prevents direct stainless-to-print contact (avoiding metallic marks on wet
cyanotype) and simplifies cleanup. The liner overlaps the tray rims by 50mm and is cut or
folded around the sump pickup tube ([Operating Manual §0.5](operating-manual.md)).

### 2.5 Clearance Verification

| Constraint | Clearance | Status |
|------------|-----------|--------|
| Film plane carriage blocks | 90mm above tray rim (140 − 50) | Clear |
| Film plane rails at X=<!-- BEGIN fact:film_plane_left_x_mm -->260<!-- END fact:film_plane_left_x_mm --> and X=<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm --> | 20mm gap between tray edge and rail | Clear |
| Spray-bar carriage (rides on the raised/sloped tray floor beneath the walkway grating) | ~30mm at the worst (far-left) carriage — Ø32 wheels + 1½in-square SS beam, (see [Walkway Routing Sections](walkway-routing-sections.md) §H-H) | Clear |
| IBCs (X=4,693+, right end zone) | Tray ends — 64mm gap | Clear |
| Tray-sump suction pipe | Routes exterior to the tray basin (up the walkway grate + pinhole wall) | Clear |

### 2.6 Permanent Installation

The processing tray is permanently installed. The three panels are positioned between the film plane
rails, the middle panel first, and each end panel laps **<!-- BEGIN fact:tray_seam_lap_mm -->42<!-- END fact:tray_seam_lap_mm -->mm** over it (bolt row 20mm in from the over-panel edge) —
on the floor the fall runs along the seams. In the gutter each lap is a weir: the end panels, floor and gutter, lie <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm
higher than the middle one, so the water runs over the lap and drops 2.5mm off its edge, and the metal never rises on the water's way (Tray Slope Sheet 4).
The other 0.5mm is there for building errors: the end panel, which has no joggle, bends down by it onto the lap over its last <!-- BEGIN fact:proc_tray_lap_climb_mm -->60<!-- END fact:proc_tray_lap_climb_mm -->mm, where the shim is planed as much.
The silicone bed is 1.0mm ±0.3mm, set with 1mm spacers. The end panel's gutter step is bent one sheet and the bed nearer the rim, so the two steps nest.
While the spray jets run, the water stands about 4mm deep at the laps and 5.5mm at the well (a plain-channel sum, not a test), so it covers a strip of floor beside the gutter, up to about 100mm wide near the pickup; it drains when they stop. Before the
shims are bonded, 1 L poured at each end of the gutter has to leave nothing behind either lap ([Build Checkpoints](build-checkpoints.md)). Each lap is bedded in silicone and bolted with 12× M6×16 (head up) + a washer and nyloc on the underside, all 316 — one
bolt in the gutter floor, eleven along the floor — with a silicone bead along the top lap edge, tooled to slope down from the edge and never stand above it. The over-panel's rim is
notched over each lap so the under-panel's rim runs through; the corners are folded dog-ears, so the pan has no weld.
A loose 16 ga stainless **gutter wheel bridge** (pan-sheet offcut) sits over the gutter at each tray end, on the carriage wheel track: its top
laps onto the floor past the gutter offset and its one leg stands in the gutter against the near rim, so the spray-bar
wheels cross the gutter level and the gutter water runs underneath. The P-04 suction pickup sits in the
center pickup well permanently. The 50mm rim height is below all transport-mode clearance
envelopes, so no removal is required for mode conversion.

![Processing Tray — Sheet 8: Seam shingle-lap joint detail](assets/spray-bar-sheet8.png)

### 2.7 Why This Slope + Drainage Design

The drainage geometry is set by one requirement chain:

1. **The spray nozzles cover the full print width.** They are half-circle jets firing *down* onto the
   print, and the walkway grate sits *above* the beam — so there is no reason to stop the jets at
   the open zone. The beam therefore spans the full tray width (X=292.5–4,615.5), and the jets run the
   manifold between its two carriages, reaching past both muslin edges (§3.3).
2. **A full-width beam that rides the tray floor must stay level across X.** The beam is rigid and
   its wheels ride the floor. If the floor slopes across X (a dual-axis fall to one corner), the
   beam's far end rides up ~24mm into the *level* walkway support arms. So the surface **falls in Yd
   only** and is **level across X** — the beam stays level and clears the arms.
3. **Lateral drainage is handled off the surface.** A Yd-only surface would strand water along the
   near rim, so a **near-rim gutter** collects it and **falls 1:<!-- BEGIN fact:tray_gutter_fall_ratio -->400<!-- END fact:tray_gutter_fall_ratio --> inward to a single center
   pickup** — self-draining (no squeegee), with gravity running toward the operator on the wash
   sweep, within the 20mm the floor's near edge stands above the container floor. The gutter is a constant
   press-brake offset; its fall comes from a tapered shim, and the gentler 1:400 leaves room for a pressed well under
   the low point.

The result is edge-to-edge direct spray, effortless single-pickup drainage, and a walkway whose
support arms the beam clears — see the sections below.

![Tray drainage — Plan: Yd fall + gutter to center pickup](assets/tray-slope-sheet1.png)

![Tray drainage — Section A-A: surface fall into the gutter](assets/tray-slope-sheet2.png)

![Tray drainage — Section B-B: gutter to center pickup + beam clearance](assets/tray-slope-sheet3.png)

![Tray drainage — Details: near-rim fall-off + gutter inward slope](assets/tray-slope-sheet4.png)

### 2.8 Muslin Fit

The muslin is cut to the **active image**: <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm, 20mm inside the <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm --> × <!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm film-plane frame on every side, held by magnets **inboard on the ACM face**. It still washes flat in the tray: it sits 50mm or more inside each side rim and the far rim, and its near edge clears the near-rim **sump well** (Yd 80–180), so no edge drapes a rim or sags into the sump.

---

## 3. Spray Bar Assembly — Gantry Design

### 3.1 Design Concept

The spray bar delivers wash water evenly across the processing tray — recycled Brown for the
first wash, clean Blue for the rest. The operator slides the bar along the tray, flooding the print surface progressively.

![Sheet 1 — Gantry Elevation](assets/spray-bar-sheet1.png)

The beam spans <!-- BEGIN fact:spray_beam_span_mm -->4,288<!-- END fact:spray_beam_span_mm -->mm between the inner edges of the left and right walkways, extending under the walkway grating at each end. At each end, a
two-wheel carriage rolls on the processing tray floor beneath the grating. A 3/4" LDPE irrigation poly pipe tied to the beam's inboard side face serves as the
spray manifold; it stops short of each carriage. The supply hose feeds it at its center, by the ball
joint, through a 90° barbed elbow into a single barbed tee. The 3/4" bore is far larger than the flow demands, so pressure holds
uniform end-to-end (~0.1 PSI drop across the full span) from that one feed — no multi-point
distribution is needed. Water exits through <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> half-circle jets screwed into the side of the
manifold with their slots down, at <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch between the carriages.

![Sheet 2 — Cross Section: Beam Assembly](assets/spray-bar-sheet2.png)

**Design constraints:**

- Carriage top must clear walkway grating underside — no contact during travel
- Wheels must fit within the 50mm tray rim height, rolling on the tray floor beneath walkways
- Single-operator use — push/pull from the near walkway via telescoping pole through a <!-- BEGIN fact:spray_bar_slit_w_mm -->48<!-- END fact:spray_bar_slit_w_mm -->mm slit
- Must travel 2,200mm (tray depth, near rim to far rim)
- Tray rim walls provide lateral guidance — no separate guide rails required
- Must accommodate a flexible water connection that follows the bar as it moves

### 3.2 Assembly Components

| Component | Specification | Qty | Purpose |
|-----------|--------------|-----|---------|
| Beam | 304 SS 1½×1½×0.062in square tube, <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm long (single 17ft4in length, no weld), open at both ends; <!-- BEGIN fact:spray_beam_camber_mm -->10<!-- END fact:spray_beam_camber_mm -->mm pre-camber | 1 | Full-width structural beam; carries the side manifold |
| Side spray manifold | 3/4" LDPE irrigation poly pipe, DripDepot 3552 (OD <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm, ID <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm), cut <!-- BEGIN fact:spray_manifold_cut_mm -->4,246<!-- END fact:spray_manifold_cut_mm -->mm | 1 | Water distribution; tied to the beam's inboard side face, ending <!-- BEGIN fact:spray_manifold_end_in_mm -->73.5<!-- END fact:spray_manifold_end_in_mm -->mm in from each beam end |
| Half-circle jets | [DripWorks MSBL180-10](https://www.dripworks.com/mini-jet-black-10-pack) "Mini-Jet, Black, 180°", one piece: 10-32 thread into the manifold's outboard side at 3 o'clock, slot straight down | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> | Screwed into the manifold by hand until the collar meets the pipe (<!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch) |
| Jet hole punch | DIG Deluxe Hole Punch 16-035R (Home Depot) — for 1/4in barbed drip fittings | 1 | Tried first for the jet holes. If its hole doesn't hold the 10-32 thread, drill Ø<!-- BEGIN fact:spray_jet_hole_d_mm -->4<!-- END fact:spray_jet_hole_d_mm -->. The bench test settles which ([Build Checkpoints §4](build-checkpoints.md#4-checkpoint-3-as-parts-arrive)) |
| Center-feed inlet | 3/4 × 3/4 × 1/2" PVC reducing barbed tee (DripDepot 14683), spliced into the manifold at the beam center, branch up | 1 | Single feed point at the beam center (the over-bored manifold needs no multi-point distribution) |
| Figure-8 end clamps | DripDepot 1533, for the 3/4" LDPE fold-back closure | 2 | Hold the fold-back shut at each manifold end |
| Manifold ties | UV-black nylon cable ties, 11in (280mm) | <!-- BEGIN fact:spray_manifold_ties -->16<!-- END fact:spray_manifold_ties --> | Hold the manifold to the beam, every <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm, plus one at each end between the end jet and the fold-back clamp |
| [Acetal (Delrin) roller wheels](https://www.mcmaster.com/products/acetal-round-stock/) | Ø32 × 20mm wide, Ø10 plain bore, flat tread | 4 | Low-profile, roll on tray floor beneath walkway grating (2 per carriage, 200mm Yd spacing) |
| [Axle pins (4-pack)](https://www.amazon.com/uxcell-Single-Hole-Clevis-Pins/dp/B0816MQ5T6) | 10mm × 60mm 304 SS axle pin, flat head | 4 (1 pack) | Wheel spindles |
| Cotter pins | Zinc-plated steel 1/8 × 3/4in (McMaster 98338A175 — cheap, replace if rusted), through the Ø3.2 hole at each axle-pin tip, outside the saddle (Sheet 13) | 4 | Retain the axle pins |
| Axle saddles | Formed 304 SS 1/8 × 1/2in flat bar, a hump under the axle and a foot each side, from a <!-- BEGIN fact:spray_saddle_blank_mm -->56.6<!-- END fact:spray_saddle_blank_mm -->mm blank (Sheet 13) | 8 (2 per wheel) | Hold each axle up against the underside of its wing |
| Saddle bolts | M6 × 20mm 304 hex bolt + M6 nyloc nut | 16 (2 per saddle) | Heads under the saddle feet, nuts on the wing top |
| Carriage wings | 6061-T6 0.190in sheet, <!-- BEGIN fact:spray_carriage_foot_w_mm -->63.5<!-- END fact:spray_carriage_foot_w_mm --> × 106mm, 24 × 36mm wheel slot | 4 (2 per carriage) | One each side of the beam; each carries a wheel; captured in the beam-clamp stack |
| Carriage cheeks | 304 SS angle 1 × 1 × 1/8in, cut to <!-- BEGIN fact:spray_carriage_foot_w_mm -->63.5<!-- END fact:spray_carriage_foot_w_mm -->mm: vertical leg on the beam face, horizontal leg on the wing top | 4 (one per wing) | Hold each wing to the beam; nothing under the beam |
| Cheek through-bolts | M5 × 55mm 18-8 hex, washers + nyloc, through both cheeks and both beam walls over a 304 crush tube (5/16in OD × 34.8mm) | 4 (2 per carriage) | Clamp the cheek pair across the beam; the tube stops the 1.6mm walls crushing |
| Cheek-to-wing bolts | M5 × 16mm 18-8 flat head, countersunk flush in the wing's underside, nyloc on the cheek leg | 8 (2 per wing) | Fix each wing to its cheek |
| Ball joint | igus igubal GFSM-10-AG-ES: 38mm square 4-hole flange, igumid G housing, M10 stainless ball stud, 40° pivot | 1 | Multi-axis arm articulation on beam top face |
| Self-drilling screws | #10 × 1in 18-8 SS, into the 1.6mm (0.062in) beam top wall (no internal access for nuts) | 4 | Fasten the ball-joint flange to the beam (26mm square pattern) |
| Arm tube | 6061-T6 AL round tube, 1in OD × 0.065in wall (25.4 × 1.65mm), <!-- BEGIN fact:spray_arm_tube_l_mm -->640<!-- END fact:spray_arm_tube_l_mm -->mm cut from a 4 ft stick (the rest a spare arm), a cross hole at each end (Sheet 14) | 1 | Vertical arm from ball joint to pole |
| Arm adapter | Turned 6061-T6 AL: M10 female bore (onto the stud + M10 jam nut) → Ø22 male spigot (Sheet 14) | 1 | Reduces the M10 stud to the Ø22.1 tube bore |
| Spring pin | Slotted spring pin 5 × 24mm, 18-8 stainless, inside the tube's outside | 1 | Holds the arm tube on the adapter spigot |
| Push pole | Telescoping aluminum pool pole, 1.2–2.4 m, with its own grip; sizes assumed until it is measured | 1 | Operator controls bar position from walkway |
| Pole spring clip | Double-button spring clip, stainless; sized once the pole is in hand | 1 | Holds the arm tube in the pole's lower end; pressed in to take the pole off |
| Flexible hose | 1/2" ID × 3/4" OD reinforced braided PVC, one continuous <!-- BEGIN fact:spray_bar_hose_m -->5.1<!-- END fact:spray_bar_hose_m --> m run (bought as a 20 ft coil) | 1 | Connects BV-06 to the manifold center inlet |
| Cable ties | UV-black nylon, 200mm | 2 | Hold the hose to the arm tube |
| Hose straps | Hook-and-loop, 1/2 × 8in, reusable | 3 | Hold the hose to the pole; undone to take the pole off |

### 3.3 Beam / Spray Pipe

The structural beam carries a 3/4" LDPE irrigation poly manifold tied to its inboard side face. A 304 SS
square tube (1½×1½×0.062in) is <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm long — the full tray width (X=292.5 to X=4,615.5), its open ends flush with the
carriages' outboard edges, 10.5mm and 11.5mm off the tray rims.

**Beam properties:**

| Property | Value |
|----------|-------|
| Material | 304 stainless steel |
| Section | 1½×1½×0.062in (38×38×1.6mm) square tube |
| Internal bore | ~35×35mm |
| Length | <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm (X=292.5 to X=4,615.5, the full tray width; ends flush with the carriages) |
| Second moment of area (I) | <!-- BEGIN fact:spray_beam_i_mm4 -->51259<!-- END fact:spray_beam_i_mm4 -->mm⁴ |
| Cross-sectional area | 230mm² |
| Linear mass (beam only) | 1.83 kg/m |
| Beam mass (<!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm) | 7.9 kg |
| Bending stiffness (EI) | 9.9×10⁹ N·mm² |
| Pre-camber | cold-set <!-- BEGIN fact:spray_beam_camber_mm -->10<!-- END fact:spray_beam_camber_mm -->mm up at mid-span, parabolic — accepted by BENCH measurement: on its two carriage stations, dry, manifold fitted, <!-- BEGIN fact:spray_beam_bench_rise_mm -->1.5<!-- END fact:spray_beam_bench_rise_mm -->mm ±<!-- BEGIN fact:spray_beam_camber_tol_mm -->1<!-- END fact:spray_beam_camber_tol_mm -->mm rise to a string line, so the water takes it flat (Sheet 9) |

**Sourcing:** A **single 17 ft 4 in (5,283mm)** length of 304-SS 1½×1½×0.062in square tube (Metals Depot) spans the full-width <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm beam with margin — **no butt weld, no splice** (§3.8).

**Spray nozzles:**

| Property | Value |
|----------|-------|
| Nozzle type | Half-circle jet, 10-32 threaded inlet ([DripWorks MSBL180-10](https://www.dripworks.com/mini-jet-black-10-pack)): 4.8 GPH at 15 PSI, works from 5 to 30 PSI |
| Number of nozzles | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> |
| Nozzle spacing | <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm center-to-center, symmetric about the beam center; the end jets <!-- BEGIN fact:spray_nozzle_end_inset_mm -->60<!-- END fact:spray_nozzle_end_inset_mm -->mm in from each manifold end (X=<!-- BEGIN fact:spray_nozzle_x_l_mm -->426<!-- END fact:spray_nozzle_x_l_mm --> and X=<!-- BEGIN fact:spray_nozzle_x_r_mm -->4,482<!-- END fact:spray_nozzle_x_r_mm -->), clear of the fold-back tails |
| Spray pattern | A flat half circle, slot straight down: a thin line of water along the bar |
| Manifold OD / ID | <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm / <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm, wall <!-- BEGIN fact:spray_manifold_wall_mm -->1.55<!-- END fact:spray_manifold_wall_mm -->mm (3/4" LDPE, DripDepot 3552) |
| Manifold mounting | <!-- BEGIN fact:spray_manifold_ties -->16<!-- END fact:spray_manifold_ties --> nylon cable ties round the beam and the manifold: 12 at <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm; one <!-- BEGIN fact:spray_manifold_tie_x0_mm -->208<!-- END fact:spray_manifold_tie_x0_mm -->mm each side of the beam's center, which leaves the pipe free to bow 3mm off the beam round the thicker feed tee; and 2 end ties, one between each end jet and its clamp. All but the end ties sit midway between two jets |

The <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> jets and the single center feed tee go directly into the side
manifold. Each jet's threaded tail goes in at 3 o'clock until its collar meets the pipe. Its slot then sits <!-- BEGIN fact:spray_jet_tip_rise_mm -->34.4<!-- END fact:spray_jet_tip_rise_mm -->mm above the tray floor and faces straight down (Sheet 7).
The maker publishes no drawing: the jet's sizes are taken from its photo, and the hole starts at Ø<!-- BEGIN fact:spray_jet_hole_d_mm -->4<!-- END fact:spray_jet_hole_d_mm -->, the usual drill for a 10-32 thread, until the bench test settles it. Because the manifold is external, no beam-wall
drilling is needed. Nylon cable ties hold it to the beam: one pair <!-- BEGIN fact:spray_manifold_tie_x0_mm -->208<!-- END fact:spray_manifold_tie_x0_mm -->mm (two jet pitches) either side of the beam center,
which leaves the pipe free to bow 3mm off the beam round the fatter feed tee, the next pair 208mm further out, then every <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm out to
the end jets (Sheet 9). One more tie at each end, <!-- BEGIN fact:spray_manifold_tie_end_mm -->45<!-- END fact:spray_manifold_tie_end_mm -->mm in from the fold, holds the pipe between the end jet and the clamp. Each tie wraps the beam and the manifold together, a <!-- BEGIN fact:spray_manifold_tie_loop_mm -->179<!-- END fact:spray_manifold_tie_loop_mm -->mm loop (<!-- BEGIN fact:spray_manifold_tie_loop_end_mm -->184<!-- END fact:spray_manifold_tie_loop_end_mm -->mm at the two end ties, where the pipe stands off the beam), so an 11in tie;
the head sits on the beam's outboard face, clear of the jets below and the walkway above. Under a tie the
beam bottom clears the floor by 14.05mm instead of <!-- BEGIN fact:spray_beam_clr_mm -->15.35<!-- END fact:spray_beam_clr_mm -->mm.

**Coverage.** Each jet throws a half circle along the bar, so its water lands past the jets on either side and no strip between them stays dry. If a jet spreads its water evenly round the half circle, the floor gets between 0.8 and 1.3 of the average
(worked out for all <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> jets at the slot's height). An even count puts no jet on the center feed tee.
The traverse sweeps the other axis.

**At the muslin's edges** there are jets on one side only. The end jets stand <!-- BEGIN fact:spray_nozzle_in_l_mm -->51<!-- END fact:spray_nozzle_in_l_mm -->mm inside the left edge (X=375) and <!-- BEGIN fact:spray_nozzle_in_r_mm -->27<!-- END fact:spray_nozzle_in_r_mm -->mm inside the right one (X=4,509). The left edge itself gets about 0.4 of the average, and the full
range is reached some 26mm in; the right edge gets about 0.7. The end jets can't go further out: the pipe's fold-back tail is beside them. It stops their flattest spray, which would land outside the muslin.

**Beam and manifold ends:**

The SS tube is left open at both ends — no end caps. The side 3/4" LDPE manifold stops
<!-- BEGIN fact:spray_manifold_end_in_mm -->73.5<!-- END fact:spray_manifold_end_in_mm -->mm in from each beam end, <!-- BEGIN fact:spray_manifold_end_clr_mm -->10<!-- END fact:spray_manifold_end_clr_mm -->mm clear of the carriage
wing, so it never passes through a wing or cheek (Sheet 4, Detail A). It ends in a fold-back
closure: the pipe folds 180° back on itself, level and away from the beam, and a figure-8 clamp (DripDepot 1533)
holds both legs. A downward fold would hit the tray floor and an upward one the walkway arms. The end jet sits
inboard of the clamp and the tail, which run on the same outboard side as the jets. The clamp's wall holds the pipe about 3mm off the beam there, and the pipe takes that up in a gentle bow over its
last 80mm. DripDepot publishes no dimensions for the clamp, so check at fit-up that the bow stays gentle and that the fold and clamp
fit inside the <!-- BEGIN fact:spray_nozzle_end_inset_mm -->60<!-- END fact:spray_nozzle_end_inset_mm -->mm to the end jet.

![Sheet 4 — Detail A: Manifold End](assets/spray-bar-sheet4.png)

- **Feed point (1, at the beam center):** A single 3/4 × 3/4 × 1/2" reducing barbed tee is spliced into the
  manifold at the beam center, its 1/2" branch pointing up. The supply hose pushes straight down onto it (Sheet 7). The
  over-bored 3/4" manifold distributes the supply evenly along the pipe with no multi-point feeding needed.
- **Both ends (X=366 and X=4,542):** LDPE fold-back with a figure-8 clamp — fully sealed.

The full-length station layout (beam and manifold cut lengths, manifold ends, nozzle and tie stations, carriage-clamp and ball-joint stations) is Sheet 9 in [Appendix A](#appendix-a-fabrication-drawings).

### 3.4 Wheel Carriage Assemblies

Each end of the beam is supported by a wheel carriage that rolls on the processing tray
floor beneath the walkway grating. Two carriages (left and right), each carrying two
wheels spaced 200mm apart in the Yd direction for stability against tipping.

**Wheel specification:**

| Property | Value |
|----------|-------|
| Type | Fixed (non-swivel) acetal (Delrin) wheel |
| Diameter | 32mm |
| Width | 20mm |
| Bore | 10mm |
| Load rating | Light-duty — actual load ~3.0 kg per wheel wet (a solid acetal wheel carries this easily) |
| Tread profile | Flat (rolls on the stainless tray floor, raised on the shim ramp) |
| Material | Solid acetal (Delrin), plain bore — corrosion-immune, self-lubricating on the 304 SS axle (no carbon-steel bearings for the wet wash) |

**Vertical geometry (all dimensions mm above finished floor):**

| Reference point | Z (mm AFF) |
|-----------------|------------|
| Container floor | 0 |
| Raised tray floor (near/low rim, on the shim ramp) — the wheels roll here | 20 |
| Axle-saddle hump — the carriage's lowest part | 26.82 |
| Beam bottom | 35.35 |
| Wheel axle centerline | 36 |
| Carriage wing (resting on the axle top) | 41–45.76 |
| Cheek angle (on the wing top, up the beam face) | 45.76–71.16 |
| Cheek through-bolt centerline | 60.05 |
| Wheel top | 52 |
| Beam top — the carriage top | 73.45 |
| Walkway arm and right long-beam underside | 89.6 |
| Walkway grating bottom | 115 |
| Walkway grating top (deck surface) | 140 |

(Full stack-up — cheeks, carriage wing, side manifold and jets — is drawn on Sheet 2; the poly manifold is side-mounted per §3.3.)

**Clearances:**

| Interface | Gap | Notes |
|-----------|-----|-------|
| Beam bottom → tray floor | <!-- BEGIN fact:spray_beam_clr_mm -->15.35<!-- END fact:spray_beam_clr_mm -->mm | Pre-camber offsets the self-weight sag so the beam runs flat under load (§3.3) |
| Carriage underside (axle-saddle hump) → tray floor | <!-- BEGIN fact:spray_carriage_bottom_clr_mm -->6.82<!-- END fact:spray_carriage_bottom_clr_mm -->mm | Nothing of the carriage sits under the beam |
| Jet slot → tray floor | <!-- BEGIN fact:spray_jet_tip_rise_mm -->34.4<!-- END fact:spray_jet_tip_rise_mm -->mm | At the tray's ends, on the wheel track; <!-- BEGIN fact:tray_lap_drop_mm -->3<!-- END fact:tray_lap_drop_mm -->mm more over the middle panel. Slot straight down (Sheet 7) |
| Beam + manifold top → walkway arms / right long beams, in service (full manifold, mid-span <!-- BEGIN sweep:wet_rise_mm -->+1.0<!-- END sweep:wet_rise_mm -->mm at the bench limit) | <!-- BEGIN sweep:wet_min_mm -->3.8<!-- END sweep:wet_min_mm -->mm minimum | At the far end of travel, where the floor is highest: the <!-- BEGIN sweep:wet_min_what -->manifold tie under the cantilever far 7 arm<!-- END sweep:wet_min_what -->. See §2.5 and [Walkway Routing Sections](walkway-routing-sections.md) §H-H |
| The same, empty, parked at the near (pinhole) end (mid-span <!-- BEGIN sweep:dry_park_rise_mm -->+2.5<!-- END sweep:dry_park_rise_mm -->mm) | <!-- BEGIN sweep:dry_park_min_mm -->7.4<!-- END sweep:dry_park_min_mm -->mm minimum | The <!-- BEGIN sweep:dry_park_min_what -->spray beam under the cantilever near 6 (transition) arm<!-- END sweep:dry_park_min_what -->; run empty to the far end it would still clear by <!-- BEGIN sweep:dry_full_min_mm -->2.9<!-- END sweep:dry_full_min_mm -->mm |
| Carriage → near / far rim at the end of travel | <!-- BEGIN sweep:rim_mm -->0.9<!-- END sweep:rim_mm -->mm | The rims are the travel stops: <!-- BEGIN sweep:travel_mm -->1,944<!-- END sweep:travel_mm -->mm of stroke |

The walkway clearances come from `src/models/check_spray_sweep.py`, which rolls the spray bar on its wheels through the
whole travel (the 1:200 floor, the gutter bridges, the seam laps) with the beam's arch at the bench limit, and checks
every leaf part against the walkway, rims and plumbing. Re-run it after any change to the tray floor, the walkway soffit
or the beam.

**Axle retention:** Each wheel axle (10mm SS axle pin) runs under its wing and bears on the wing's
underside, so the wheel load goes straight into the wing. Two saddles, one each side of the wheel, hold
it there: each is a strap formed from 1/8" (3.18mm) × 1/2" (12.7mm) 304 SS flat bar that cradles the axle
with 1mm clearance and has a flat foot each side, bolted up through the feet and the wing with two M6 bolts
(heads under the feet, nyloc nuts on the wing top). The 1/2" strap clears the wheel face by 2mm. All eight
saddles are cut from one 2 ft (610mm) length of flat bar (~58mm developed each).

**Clearance over the laid muslin.** The wheels run on the bare tray floor at the beam ends, outboard of the muslin: each wheel's inboard face sits 41mm (left) and 65mm (right) clear of the muslin's side edges. The beam body sits <!-- BEGIN fact:spray_beam_clr_mm -->15.35<!-- END fact:spray_beam_clr_mm -->mm above the floor (constant across the traverse), so it clears the 0.5mm muslin by about 14.9mm. The beam therefore parks at the pinhole-wall end while the muslin is drawn in through the far drop slot, then rolls back over it to wash, with no lift mechanism. The loading steps are in the [Operating Manual §4.1](operating-manual.md).

### 3.5 Carriage Design

Each carriage is a notched fork: two flat aluminum wings, one each side of the beam (Sheet 5). Each wing
carries one wheel, which pokes up through a slot in the wing; the axle runs under the wing and bears on its
underside (§3.4). Each wing is bolted to a 304 angle cheek whose vertical leg sits on the beam face; the two
cheeks are through-bolted to each other across the beam, so the beam stays at its design height with nothing
under it.

- **Wings:** 0.190in (4.83mm) 6061-T6 sheet, <!-- BEGIN fact:spray_carriage_foot_w_mm -->63.5<!-- END fact:spray_carriage_foot_w_mm -->mm along the beam × 106mm across it, the inner edge on the beam face,
  flush with the cheek's beam-side face. The wing and cheek share one footprint, every outer edge flush: the outboard
  edge is flush with the open beam end and the inboard edge sits where the manifold end needs it. The wheel and axle
  sit on the wing's centerline, so the slot and saddle holes are symmetric about it. A <!-- BEGIN fact:spray_wing_notch_w_mm -->16<!-- END fact:spray_wing_notch_w_mm --> × <!-- BEGIN fact:spray_wing_notch_d_mm -->3<!-- END fact:spray_wing_notch_d_mm -->mm notch in the inboard edge clears the axle pin's head.
- **Wheel slot:** 24 × 36mm, the wheel's 20 × 32mm plan footprint plus 2mm all round.
- **Cheeks:** One 304 angle (1 × 1 × 1/8in) per wing, cut to the footprint. The horizontal leg lies on the wing
  top and is bolted to it (2× M5 flat heads, countersunk flush in the wing's underside, nyloc on the leg top); the vertical leg sits on the beam face. The
  two cheeks of a carriage are clamped across the beam by 2× M5 through-bolts, each over a 304 crush tube
  inside the hollow beam so the 1.6mm walls are not crushed. The bolts sit mid the vertical leg's flat,
  12.7mm in from each end of the cheek.
- **Ball joint mount:** The ball joint flange is fastened to the beam top face with #10 self-drilling screws,
  keeping the socket housing below grating level.

**Lateral guidance:** The tray rim walls (50mm high) act as
lateral guides. The wheel carriages roll between the tray rim and the walkway support
structure. The 200mm wheel spacing in Yd prevents significant skew.

### 3.6 Carriage Fabrication

Each carriage is built from two wings, each carrying a wheel-and-axle unit held by two formed
saddles and bolted to a 304 angle cheek. The cheek pair is then through-bolted across the beam. Two identical carriages are required (left end and right end of beam). The assembled stack is
Sheet 2 (§3.1).

**Carriage wings (4 required, 2 of each hand).** 0.190in 6061-T6 sheet cut to <!-- BEGIN fact:spray_carriage_foot_w_mm -->63.5<!-- END fact:spray_carriage_foot_w_mm --> × 106mm, with a 24 × 36mm
wheel slot, four Ø6.6mm holes for the axle-saddle bolts and two Ø5.5mm holes for the cheek bolts,
all located from the beam-side edge and the outboard edge. The wing rests on the axle tops; its cheek is
bolted down onto it. The wing drawing is Sheet 10
in [Appendix A](#appendix-a-fabrication-drawings).

**Wheel units (1 per wing, 4 total).** Each axle is held up against the wing underside by two formed
1/8 × 1/2in 304 SS saddles, one each side of the wheel, each bolted up through its feet and the wing with
2× M6 (heads under the saddle feet, nyloc nuts on the wing top). The saddle cradles the 10mm axle pin with 1mm clearance; a
cotter pin through the hole at the pin's tip retains it; the pin goes in head inboard, so the cotter end faces the
tray rim (the head there would leave under 10mm). The saddle flat blank (<!-- BEGIN fact:spray_saddle_blank_mm -->56.6<!-- END fact:spray_saddle_blank_mm -->mm), the acetal wheel and the axle +
cotter are drawn on Sheet 13 in [Appendix A](#appendix-a-fabrication-drawings).

![Sheet 5 — Detail C: Wheel Attachment](assets/spray-bar-sheet5.png)

![Sheet 6 — Detail D: Wheel Plan](assets/spray-bar-sheet6.png)

**Beam attachment.** Each wing's cheek sits on the beam face, its horizontal leg bolted down onto the wing. The
two cheeks of a carriage are match-drilled with the beam at the station and joined by 2× M5 × 55mm hex
through-bolts (washers, nyloc), each passing through a 304 crush tube inside the hollow beam: the tube takes
the clamp load, so the bolts lock the beam positively and the 1.6mm walls cannot cave. The beam top is the
carriage's highest point; the cheeks stop 2.3mm below it. The cheek and crush-tube drawing is Sheet 12 in
[Appendix A](#appendix-a-fabrication-drawings).

**Fabrication and acceptance requirements:**

1. **Wheel spacing** — 200mm center-to-center in Yd on each carriage.
2. **Saddle nuts** — nyloc, tightened to 4 N·m. **Cheek bolts** — nyloc, snug on the crush tubes (not crushed).
3. **Flat stance** — standing on a flat surface, both wheels of a carriage touch at once; shim before final torque if not.
4. **Clearance and tracking** — on the tray floor, the beam top clears the walkway arms, every wheel rolls freely, and the bar runs its full travel straight between the rim walls without binding.

**Build steps** (two identical carriages, one at each end of the beam):

**Carriage wings (×4), Sheet 10 ([Appendix A](#appendix-a-fabrication-drawings))**

1. Cut four <!-- BEGIN fact:spray_carriage_foot_w_mm -->63.5<!-- END fact:spray_carriage_foot_w_mm --> × 106mm blanks from the 0.190in sheet.
2. Mark the wheel slot and the six holes from the two datum edges (the beam-side edge and the outboard edge).
3. Drill the slot corners and cut out the 24 × 36mm slot; notch the inboard edge <!-- BEGIN fact:spray_wing_notch_w_mm -->16<!-- END fact:spray_wing_notch_w_mm --> × <!-- BEGIN fact:spray_wing_notch_d_mm -->3<!-- END fact:spray_wing_notch_d_mm -->mm on the wheel center line, two wings of each hand; drill the four Ø6.6mm saddle holes and the two Ø5.5mm cheek-bolt holes on a drill press.
4. Deburr the edges, slot and holes.

**Wheel units (×4), Sheet 6**

1. Set the acetal wheel up into the wing's slot from below and push the 10mm SS axle pin through its bore, under the wing; fit a cotter pin through the hole at the pin's tip and bend the legs back (Sheet 13).
2. Set a saddle under the axle on each side of the wheel, feet against the wing underside.
3. Pass 2× M6 bolts up through each saddle's feet and the wing, heads under the feet; fit nyloc nuts on the wing top, finger-tight.
4. Spin the wheel by hand: it should turn freely with no side wobble.

**Carriage pair (×2), Sheet 5**

1. Lay the near and far wings of one carriage flat on the bench, wheels down, beam-side edges facing each other.
2. Check the 200mm wheel spacing, then tighten the nyloc nuts to 4 N·m.
3. Stand the pair on a flat surface and check all wheels touch; shim before final torque if not.

**Cheeks (×4), Sheet 12**

1. Cut four 63.5mm lengths of the 1 × 1 × 1/8in 304 angle and deburr; drill the two Ø5.5mm wing-bolt holes in each horizontal leg.
2. Cut four crush tubes, 34.8mm, from the 5/16in 304 tube and deburr.
3. Bolt each cheek to its wing: 2× M5 × 16mm flat heads up through the countersunk wing and the leg, heads flush under the wing, nyloc on the leg top.

**Beam attachment, Sheet 2**

1. Set a carriage pair on the beam at its station, the cheeks' vertical legs on the beam faces, outer edges flush with the beam end; clamp them.
2. Drill Ø5.5mm through cheek, both beam walls and cheek in one pass at both bolt positions.
3. Slide a crush tube in from the open beam end to each hole, locate it with the bolt, and fit 2× M5 × 55mm hex through-bolts with washers and nyloc nuts; snug them.
4. Set the bar on the tray floor and push it through its full travel: the beam top must clear the walkway arms, every wheel must roll, and the bar must track straight without binding.

### 3.7 Structural Analysis

**Loading (simply supported, uniform distributed load across <!-- BEGIN fact:spray_beam_span_mm -->4,288<!-- END fact:spray_beam_span_mm -->mm span):**

| Component | Linear mass (kg/m) | Linear weight (N/m) |
|-----------|-------------------|---------------------|
| Beam (304 SS, 1½×1½×0.062in square) | 1.93 | 18.93 |
| LDPE side manifold (OD <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm, ID <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm, wall <!-- BEGIN fact:spray_manifold_wall_mm -->1.55<!-- END fact:spray_manifold_wall_mm -->mm) | 0.100 | 0.98 |
| Water in manifold (<!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm ID bore) | 0.340 | 3.34 |
| **Total UDL** | **2.370** | **23.25** |

Water volume in the manifold: the <!-- BEGIN fact:spray_manifold_bore_mm2 -->339.8<!-- END fact:spray_manifold_bore_mm2 -->mm² bore × <!-- BEGIN fact:spray_manifold_apex_l_mm -->4,176<!-- END fact:spray_manifold_apex_l_mm -->mm (fold apex to fold apex) = <!-- BEGIN fact:spray_manifold_water_l -->1.42<!-- END fact:spray_manifold_water_l --> L, carried
in the LDPE manifold, not the beam. The deflection below conservatively spreads the manifold and its water over the
full beam span.

**Deflection — δ = 5wL⁴ / 384EI over the 4,288mm station span, E = 193,000 MPa (304 SS), I = <!-- BEGIN fact:spray_beam_i_mm4 -->51259<!-- END fact:spray_beam_i_mm4 -->mm⁴:**

| Condition | δ center (mm) |
|-----------|---------------|
| Dry (beam only) | <!-- BEGIN fact:spray_beam_sag_beam_mm -->8<!-- END fact:spray_beam_sag_beam_mm --> |
| Dry (beam + manifold) | <!-- BEGIN fact:spray_beam_sag_dry_mm -->8.4<!-- END fact:spray_beam_sag_dry_mm --> |
| Wet (beam + manifold + water) | <!-- BEGIN fact:spray_beam_sag_wet_mm -->9.9<!-- END fact:spray_beam_sag_wet_mm --> |

The loads are the tube section at 7,930 kg/m³, the LDPE manifold at 920 kg/m³ and the water in its bore, all spread over
the full span (conservative); the jets, ties and feed tee are left out.
This is a beam-flatness matter at the supports — deflection is zero there — but at mid-span the arch sets how close the
beam comes to the walkway arms (§3.4, clearances).

**Pre-camber (required):** cold-set the single length with a <!-- BEGIN fact:spray_beam_camber_mm -->10<!-- END fact:spray_beam_camber_mm -->mm upward arch, parabolic, at mid-span (the
wet sag), in the fabrication jig with the ends supported and mid-span raised, top face up. **Accept it on the bench:**
rest the beam on its two carriage stations, dry, with the manifold fitted, and measure the mid-span rise at the bottom
face to a string line end to end: <!-- BEGIN fact:spray_beam_bench_rise_mm -->1.5<!-- END fact:spray_beam_bench_rise_mm -->mm ±<!-- BEGIN fact:spray_beam_camber_tol_mm -->1<!-- END fact:spray_beam_camber_tol_mm -->mm (what is left of the set after the dry sag). Filled, the
manifold water takes it to flat. Empty, the beam parks at the near (pinhole) end of the tray, where the floor is lowest.
With <!-- BEGIN fact:spray_beam_clr_mm -->15.35<!-- END fact:spray_beam_clr_mm -->mm beam-to-floor clearance at the supports, the beam runs level under load.

**Weight summary:**

| Component | Mass (kg) |
|-----------|-----------|
| Beam (1½×1½×0.062in 304 SS × <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm) | 8.3 |
| LDPE manifold (OD <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm × <!-- BEGIN fact:spray_manifold_cut_mm -->4,246<!-- END fact:spray_manifold_cut_mm -->mm cut) | 0.42 |
| Water in manifold | <!-- BEGIN fact:spray_manifold_water_l -->1.42<!-- END fact:spray_manifold_water_l --> |
| Carriage wings (4×) | 0.25 |
| Wheel assemblies (4× Ø32 wheel + axle + 8 saddle clamps) | 0.45 |
| Nozzles (<!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count -->×) + feed tee, elbow and fittings | 0.50 |
| Hardware (bolts, ties, cheeks, cotter pins) | 0.60 |
| **Dry total** | **~10.5 kg** |
| **Wet total (operating)** | **~11.9 kg** |

Per wheel load (wet): 11.9 / 4 ≈ 3.0 kg — well within a small solid acetal wheel's rating.
The assembly mass is carried into the walkway/CG budget in [Weight Distribution](weight-distribution-report.md).

### 3.8 Beam — Single Length, No Splice

The beam is a **single 17 ft 4 in (5,283mm) length** of 1½×1½×0.062in 304-SS square tube — it
spans the full 4,288mm width with margin, so there is **no butt weld and no splice**. A joint at
mid-span would sit at the point of maximum bending moment. The **<!-- BEGIN fact:spray_beam_camber_mm -->10<!-- END fact:spray_beam_camber_mm -->mm pre-camber**
is set over the full length in the fabrication jig.

---

## 4. Water Feed and Operator Control

The supply feed to the bar, and the pole and arm the operator drives it with from the walkway.

### 4.1 Flow Analysis

| Parameter | Value |
|-----------|-------|
| Supply pump | P-01 (Blue) or P-02 (Brown) — Shurflo 2088: 3.5 GPM with an open outlet, 2.54 at 10 PSI, 2.11 at 20 PSI, off at 45 PSI ([pump data sheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf)) |
| Pipe bore (LDPE) | <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm ID = <!-- BEGIN fact:spray_manifold_bore_mm2 -->339.8<!-- END fact:spray_manifold_bore_mm2 -->mm² |
| Feed point (manifold) | 1 (beam center) — single center feed into the over-bored manifold |
| Spray nozzles | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> half-circle jets (MSBL180-10) |
| Flow with all jets open | <!-- BEGIN fact:spray_flow_gpm -->2.46<!-- END fact:spray_flow_gpm --> GPM (9.3 L/min) at about <!-- BEGIN fact:spray_jet_psi -->9<!-- END fact:spray_jet_psi --> PSI at the jets |
| Flow per nozzle | 0.06 GPM (0.23 L/min) |
| Time for one wash | <!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal takes about 6 minutes |

Feeding the over-bored 3/4" manifold at a single center point from the ball joint keeps the
supply pressure uniform along the pipe: the manifold bore is over-sized relative to the jet
slots, so it acts as a low-loss plenum and each of the <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> nozzles sees nearly the same
flow regardless of its distance from the inlet, with no multi-point feeding needed. The
<!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm bore provides adequate flow capacity. The flow is where the jets' demand meets the pump's curve, with 3 PSI allowed for the hose and fittings (an estimate). Nine PSI is
inside the jet's 5 to 30 PSI range. Each jet lies on its side with its **half circle facing down**, so the flat ends of its fan run along the bar, inside the tray.
Standing upright, the same jet would spray over the rims and wet the container.
The jets sit at <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch
(<!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> between the carriages) for edge-to-edge coverage across the print, the end jets reaching past both muslin edges (§3.3); the traverse sweeps the other axis.

### 4.2 Water Connection

BV-06 (1/2" ball valve, spray-bar on/off) is mounted on the pinhole wall, at waist height from the walkway deck,
directly above the Blue/Brown selector BV-05. A 1/2" PVC riser runs up from BV-05 to BV-06. A 4 m length of 1/2"
reinforced braided PVC hose runs from BV-06 to the pole, down behind the pole and the arm, and straight onto the top barb
of the center tee beside the ball joint. It lies on the far side of the arm, in line with the walkway slit, so it takes no width in the slit.
The first tie is <!-- BEGIN fact:spray_feed_hose_tie_mm -->440<!-- END fact:spray_feed_hose_tie_mm -->mm up the arm, with <!-- BEGIN fact:spray_feed_hose_loop_mm -->480<!-- END fact:spray_feed_hose_loop_mm -->mm of hose loose below it: enough for the arm to lean 40° toward the pinhole wall
or 15° away from it. The curve is worked out, not measured; the real hose is tried before the ties are fixed
([Build Checkpoints §4](build-checkpoints.md#4-checkpoint-3-as-parts-arrive)). The hose coils when the bar is near the pinhole wall and extends as the bar is
pushed toward the far wall. The hose trails along the near tray rim, staying clear of
the print surface.

![Sheet 7 — Detail B: Manifold Feed & Nozzle Connections](assets/spray-bar-sheet7.png)

**Supply path:**

```
P-01 → ACC-01 (Blue)      P-02 → ACC-02 (Brown)
        │                         │
        └──────────┬──────────────┘
                   │  rigid 1/2" PVC along the pinhole wall
                 BV-05  (Blue/Brown selector)
                   │
                 BV-06  (spray on/off)
                   │
          coiled flexible hose (4 m)
                   │
       center tee, branch up (single feed)
                   │
      over-bored 3/4" manifold bore
                   │
       spray nozzles (104mm pitch)
```

### 4.3 Walkway Slit

The operator controls the spray bar position from the near walkway using a telescoping
aluminum pool pole (1.2–2.4 m). The arm passes through a <!-- BEGIN fact:spray_bar_slit_w_mm -->48<!-- END fact:spray_bar_slit_w_mm -->mm wide slit cut into the
walkway grating at the beam centerline. A matching slit is cut into the far
walkway grating at the same X position. At the far end the arm must lean 30 to 40° back toward the operator for the last
30mm of travel, or it meets the uncut deck behind the slit. With the bar within 900mm of the pinhole wall, a pole
leaning back more than 20° would strike the pinhole carrier. The slit positions are shown on the
[walkway plan view](all-diagrams.md#12-perimeter-walkway).

![Sheet 3 — Plan View: Walkways & Slit Positions](assets/spray-bar-sheet3.png)

### 4.4 Ball Joint and Arm

An igus igubal GFSM-10-AG-ES flange ball joint ([datasheet](https://www.igus.com/product/igubal_GFSM?artnr=GFSM-10-AG-ES)) on the
beam top face provides multi-axis articulation (40° pivot) between the beam and the operator's pole. Its 38mm square
flange matches the 1.5in beam top; four #10 stainless self-drilling screws on a 26mm square fix it into the 1.6mm beam
top wall — at mid-span there is no internal access for nuts. The housing is igumid G polymer and the M10
ball stud is stainless, so nothing corrodes in the spray and nothing needs grease. Nothing overhangs the ball, so the
arm articulates freely in every direction. The joint is rated 600 N in compression but only 70 N (140 N short-term) in
tension along the stud, so the bar is eased along with the pole, not yanked.

A 1in OD × 0.065in wall (25.4 × 1.65mm) aluminum round tube, <!-- BEGIN fact:spray_arm_tube_l_mm -->640<!-- END fact:spray_arm_tube_l_mm -->mm long (Sheet 14), connects from the ball joint
stud to the telescoping pole. Because the M10 stud is too small to pinch inside the Ø22.1 tube bore, a **turned aluminum adapter** reduces the M10 stud to a **Ø22 spigot**, turned to a slip fit on the measured tube bore (threaded onto the stud, locked with an M10 jam nut); a **5 × 24mm stainless spring pin** through both holds it. The pin's ends stay inside the tube's outside, so nothing stands out in the walkway slit.

The arm tube's upper end slides <!-- BEGIN fact:spray_pole_lap_mm -->100<!-- END fact:spray_pole_lap_mm -->mm into the pool pole's lower end. A spring clip inside the tube holds it there, its two buttons
out through both. The operator holds the pole by its own grip. Two cable ties hold the hose to the arm tube and stay on. Three reusable
hook-and-loop straps hold it to the pole, so the pole comes off without cutting anything. No size for the pole is confirmed: poles sold for
pools are commonly 1-1/4in outside. It is measured before the arm tube is drilled
([Build Checkpoints §4](build-checkpoints.md#4-checkpoint-3-as-parts-arrive)).

---

## 5. Parts List

See the **[Master Shopping List, filtered to this report's systems](master-shopping-list.md?system=tray,spray)** for the same parts with suppliers, current prices, and click-to-sort/filter.

### Cost Summary

| Subsystem | Cost Range |
|-----------|-----------|
| Processing tray | <!-- BEGIN costing:tray-low -->$2,905<!-- END costing:tray-low -->–<!-- BEGIN costing:tray-high -->$3,741<!-- END costing:tray-high --> |
| Spray bar assembly | <!-- BEGIN costing:spray-low -->$586<!-- END costing:spray-low -->–<!-- BEGIN costing:spray-high -->$611<!-- END costing:spray-high --> |
| **Total** | **<!-- BEGIN costing:tray-spray-total-low -->$3,491<!-- END costing:tray-spray-total-low -->–<!-- BEGIN costing:tray-spray-total-high -->$4,352<!-- END costing:tray-spray-total-high -->** |

---

## 6. Maintenance

The assembly is built for easy cleaning: the liner is replaced each session (§2.4), the sump
strainer comes out with one snap clip opened (§2.3), and the beam extracts through the right walkway grate:
the grate lifts out and the beam comes up through that opening, so the gantry needs no in-tray
lift-out or quick-release. The spray setup, wash passes and Brown recycling passes are in the
[Operating Manual — Phase 4](operating-manual.md#42-development-in-water); the cleaning and inspection
schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 7. Source References

- [Shurflo 2088 Series datasheet](https://www.shurflo.com/products/2088-series) — SHURflo / Pentair. Performance curves, priming capability, electrical specifications.
- [304 stainless steel rectangular tube](https://www.onlinemetals.com/en/buy/stainless-steel/stainless-steel-rectangle-tube-304) — Online Metals / Metal Supermarkets catalog (spray-bar beam). Mechanical properties per [ASTM A554](https://www.astm.org/a0554-21.html). Aluminum plate/pole per [6061-T6](https://www.onlinemetals.com/en/buy/aluminum) ([ASTM B221](https://www.astm.org/b0221-21.html)).
- [AZoM — Grade 316 stainless steel](https://www.azom.com/article.aspx?articleid=863) — the alternative pan alloy: 2–3% molybdenum for pitting and crevice resistance.
- [304 stainless steel sheet](https://www.onlinemetals.com/en/buy/stainless-steel/304-stainless-steel-sheet) — AK Steel Product Data Bulletin. Chemical resistance, mechanical properties per [ASTM A240](https://www.astm.org/a0240_a0240m-22a.html).
- [HDPE chemical resistance](https://www.cpchem.com/what-we-do/solutions/polyethylene/polyethylene-resources) — Chevron Phillips Chemical Company. Flat bar available from [McMaster-Carr (catalog #8619K)](https://www.mcmaster.com/8619K).
- **Cyanotype chemistry** — Ware, Mike. [*Cyanotype: The History, Science & Art of Photographic Printing in Prussian Blue*](https://www.mikeware.co.uk/mikeware/Cyanotype_Monograph.html) (2014). Wash water composition and pH requirements.

---

## Appendix A. Fabrication Drawings

Shop drawings for the fabricated parts: cut lengths, station layouts, profiles and hole coordinates. The assemblies and details they fit into are Sheets 1–8, in the body.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 9 | Spray beam + manifold | Beam and manifold cut lengths, manifold ends, nozzle and tie stations, feed tee, carriage-clamp and ball-joint stations, datums and tolerances |
| 10 | Wheel-carriage wing (4 req) | 0.190in 6061-T6 sheet: wheel slot and the 6-hole drilling (axle saddles + beam clamp) |
| 11 | Processing-tray pan | 16 ga 316/304 SS, 3 panels from 60 × 120in sheets: blanks, gutter offset, rim folds + dog-ear corners, pressed well, seam bolt patterns, gutter wheel bridges |
| 12 | Carriage cheeks (4 req) + crush tubes (4 req) | 304 SS angle 1 × 1 × 1/8in cut to the wing width, 2 through-bolt + 2 wing-bolt holes; 304 tube 5/16in, 34.8mm |
| 13 | Carriage small parts | Axle saddle (8 req): formed section + flat blank with bend lines and holes; acetal wheel (4 req): turning; axle pin + cotter: the cotter-hole limit |
| 14 | Spray arm | Arm tube: OD, cut length, pin and clip holes; turned arm adapter: body, spigot, M10 thread, pin hole; assembly on the ball stud; pole joint |

![Spray Beam + Manifold — Sheet 9: full-length station layout (cut lengths, manifold ends, nozzle + tie stations, carriage-clamp + ball-joint stations)](assets/spray-bar-sheet9.png)

![Wheel-Carriage Wing — Sheet 10: fabrication (0.190in 6061-T6, 4 req; wheel slot + 6-hole drilling)](assets/spray-bar-sheet10.png)

![Processing-Tray Pan — Sheet 11: fabrication (316/304 SS 1.5mm, 3 panels, 2 bolted laps; rim fold, gutter offset, pressed pickup well, seam-bolt pattern)](assets/spray-bar-sheet11.png)

![Carriage Cheeks + Crush Tubes — Sheet 12: fabrication (304 SS angle, 4 req; 304 tube, 4 req)](assets/spray-bar-sheet12.png)

![Carriage Small Parts — Sheet 13: axle saddle (formed + flat blank), acetal wheel, axle + cotter pin](assets/spray-bar-sheet13.png)

![Spray Arm — Sheet 14: arm tube (cut + cross holes), turned arm adapter and pole joint](assets/spray-bar-sheet14.png)
