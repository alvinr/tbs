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
| Material | 16-gauge (1.5mm) 304 stainless steel, 2B mill finish | Chemically inert to ferricyanide wash water; resists pitting from citric acid pH adjustment. 2B (not #4 brushed) — the brush is a cosmetic upcharge unneeded for a drain pan ([tray research](tray-research.md)) |
| Overall footprint | 4,349 × 2,200mm (2 panels, field-bolted) | Fits inside film plane rails (X=<!-- BEGIN fact:film_plane_left_x_mm -->260<!-- END fact:film_plane_left_x_mm -->–<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->) with 20mm clearance per side |
| Panel size (each) | 2,195 × 2,200mm | Two equal panels (4,349mm tray + a 41mm lap, halved to whole mm), joined at the midpoint by a 41mm shingle-oriented lap (silicone-sealed, 12× M6×16). Each panel fits through the cargo door opening (2,340 × 2,280mm) |
| Rim height | 50mm (all four sides) | Contains 6mm flood depth with margin; constrained to ≤75mm by film plane carriage clearance |
| Floor-to-rim height | 50mm | Tray sits on tapered HDPE shim strips on the container floor |
| Fall | 1:200 **Yd-only** (10mm over 2,200mm, far rim → near rim); level across X | Level-across-X keeps the full-width spray beam level so it clears the walkway arms; lateral drainage is off the surface via the near-rim gutter |
| Near-rim gutter + center pickup | full-width gutter falls 1:200 inward to a 180 × 100mm × 20mm center pickup well (X=2,386) | Self-draining to one pickup; well bottom rests on the container floor (Z0) |
| Weight (empty) | ~114 kg (2 panels × ~57 kg) | 304 SS, 1.5mm × 4.78 m² per panel × 7.93 kg/m² per mm |
| Weight (operating, 6mm flood) | ~171 kg | Tray + ~57 kg water (6mm over the 4,349 × 2,200mm tray ≈ 57 L) |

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
| Spacing | ~1,000mm apart across tray width (X direction) |
| Profile | Tapered: ~20mm at near rim (drain end — raised so the 20mm sump well bottom rests on the container floor) → ~30mm at far rim |
| Attachment | Construction adhesive (Loctite PL Premium or equivalent) to container floor |
| Function | Creates the Yd-axis slope; the surface is **level across X** (no crown) — lateral drainage is via the near-rim gutter to the center pickup |

### 2.3 Sump Well and Pickup

Instead of a through-floor drain fitting, the near-rim gutter drains to a shallow pickup well
pressed into the floor at the **center** low point. P-04 draws from the well via a suction pickup
that rises through the walkway grate, turns to the pinhole wall at deck level, rises up the wall
clear of the walkway cantilever brackets, and runs along the pinhole wall to P-04 on the filter
skid — no penetration of the tray or container floor.

![Water System — Sheet 4: Drain Cross-Section](assets/water-system-sheet4.png)

| Parameter | Value |
|-----------|-------|
| Sump dimensions | 180mm (X) × 100mm (Yd) × 20mm deep |
| Pickup location | near-rim gutter low point, **X=2,386 (center)** |
| Forming | Pressed/stamped into tray panel during fabrication |
| Pickup | Boshart 17FVSS-050 ½" 304 stainless foot valve with strainer screen, standing upright in the well on a ½" male adapter ([datasheet](https://www.usplastic.com/catalog/item.aspx?itemid=144696)) |
| Pickup height | Screen end 3mm above the sump floor |
| Suction line | ½" PVC Sch-40 — rises through the walkway grate, turns to the pinhole wall, up the wall clear of the cantilever brackets, then along the wall → a braided ½" flex jumper → P-04 on the filter skid |
| Pump | P-04 (Shurflo 2088, 12V DC, 3.5 GPM, 45 PSI, self-priming) |
| Discharge | P-04 → SV-02 → 3W-DV-02 → filter train → IBC-3 (Brown buffer), or straight to IBC-4 (Waste) ([Water System Report §4.2](water-system-report.md)) |

**Why sump pickup instead of a through-floor drain:**

1. **No penetration** — eliminates leak risk from a bulkhead fitting seal
2. **No under-tray clearance needed** — tray sits flat on shim strips
3. **Simpler fabrication** — pressed sump is cheaper and more reliable than a welded bulkhead union
4. **Easier to protect** — no exposed plumbing beneath the tray during transport
5. **Field-serviceable** — pickup tube lifts out for cleaning; no tools required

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

The processing tray is permanently installed. The two panels are positioned between the film plane
rails and joined at the center seam by a **41mm lap** (bolt row 20mm in from the over-panel edge) — the uphill panel laps *over* the
downhill one (shingle-oriented) so water sheets down over the step without damming on the
sloped floor — bedded in silicone and bolted with 12× M6×16 + serrated flange nuts on the
underside, with a silicone bead along the top lap edge. The P-04 suction pickup sits in the
center pickup well permanently. The 50mm rim height is below all transport-mode clearance
envelopes, so no removal is required for mode conversion.

![Processing Tray — Sheet 8: Center-seam shingle-lap joint detail](assets/spray-bar-sheet8.png)

### 2.7 Why This Slope + Drainage Design

The drainage geometry is set by one requirement chain:

1. **The spray nozzles cover the full print width.** They are 90° down-jets firing *down* onto the
   print, and the walkway grate sits *above* the beam — so there is no reason to stop the jets at
   the open zone. The beam therefore spans the full tray width (X=292.5–4,615.5), and the jets run the
   manifold between its two carriages, reaching past both muslin edges (§3.3).
2. **A full-width beam that rides the tray floor must stay level across X.** The beam is rigid and
   its wheels ride the floor. If the floor slopes across X (a dual-axis fall to one corner), the
   beam's far end rides up ~24mm into the *level* walkway support arms. So the surface **falls in Yd
   only** and is **level across X** — the beam stays level and clears the arms.
3. **Lateral drainage is handled off the surface.** A Yd-only surface would strand water along the
   near rim, so a **near-rim gutter** collects it and **falls 1:200 inward to a single center
   pickup** — self-draining (no squeegee), with gravity running toward the operator on the wash
   sweep, within the same 20mm vertical budget as the sump well.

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
joint, through a 90° barbed elbow into a single barbed tee. The 3/4" bore is far larger than the 3.5 GPM flow demands, so pressure holds
uniform end-to-end (~0.1 PSI drop across the full span) from that one feed — no multi-point
distribution is needed. Water exits through <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> barbed 90° down-jets that side-tap the
manifold and spray straight down, at <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch between the carriages.

![Sheet 2 — Cross Section: Beam Assembly](assets/spray-bar-sheet2.png)

**Design constraints:**

- Carriage top must clear walkway grating underside — no contact during travel
- Wheels must fit within the 50mm tray rim height, rolling on the tray floor beneath walkways
- Single-operator use — push/pull from the near walkway via telescoping pole through a 30mm slit
- Must travel 2,200mm (tray depth, near rim to far rim)
- Tray rim walls provide lateral guidance — no separate guide rails required
- Must accommodate a flexible water connection that follows the bar as it moves

### 3.2 Assembly Components

| Component | Specification | Qty | Purpose |
|-----------|--------------|-----|---------|
| Beam | 304 SS 1½×1½×0.062in square tube, <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm long (single 17ft4in length, no weld), open at both ends; <!-- BEGIN fact:spray_beam_camber_mm -->12<!-- END fact:spray_beam_camber_mm -->mm pre-camber | 1 | Full-width structural beam; carries the side manifold |
| Side spray manifold | 3/4" LDPE irrigation poly pipe, DripDepot 3552 (OD <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm, ID <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm), cut <!-- BEGIN fact:spray_manifold_cut_mm -->4,246<!-- END fact:spray_manifold_cut_mm -->mm | 1 | Water distribution; tied to the beam's inboard side face, ending <!-- BEGIN fact:spray_manifold_end_in_mm -->73.5<!-- END fact:spray_manifold_end_in_mm -->mm in from each beam end |
| 90° down-jets | DIG 110B barbed jet: barb into the manifold's outboard side at 3 o'clock, body projecting sideways, orifice pointing straight down (90° cone) | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> | Side-tapped into the manifold, spray straight down (100mm pitch) |
| Jet hole punch | DIG Deluxe Hole Punch 16-035R (Home Depot) — for 1/4in barbed drip fittings | 1 | Sets the jet holes in the manifold — no nozzle drawing exists, so the hole is the tool's (Sheets 7, 9) |
| Center-feed inlet | 3/4 × 3/4 × 1/2" PVC reducing barbed tee (DripDepot 14683), spliced into the manifold at the beam center, branch level | 1 | Single feed point at the beam center (the over-bored manifold needs no multi-point distribution) |
| Feed elbow | 1/2 × 1/2" barbed 90° elbow + a 40mm stub of the 1/2" supply hose | 1 | Turns the supply hose, coming down from the arm, into the tee branch |
| Figure-8 end clamps | DripDepot 1533, for the 3/4" LDPE fold-back closure | 2 | Hold the fold-back shut at each manifold end |
| Manifold ties | UV-black nylon cable ties, 11in (280mm) | <!-- BEGIN fact:spray_manifold_ties -->14<!-- END fact:spray_manifold_ties --> | Hold the manifold to the beam, every <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm |
| [Acetal (Delrin) roller wheels](https://www.mcmaster.com/products/acetal-round-stock/) | Ø32 × 20mm wide, Ø10 plain bore, flat tread | 4 | Low-profile, roll on tray floor beneath walkway grating (2 per carriage, 200mm Yd spacing) |
| [Axle pins (4-pack)](https://www.amazon.com/uxcell-Single-Hole-Clevis-Pins/dp/B0816MQ5T6) | 10mm × 60mm 304 SS axle pin, flat head | 4 (1 pack) | Wheel spindles |
| Cotter pins | Zinc-plated steel 1/8 × 3/4in (McMaster 98338A175 — cheap, replace if rusted), through the Ø3.2 hole at each axle-pin tip, outside the saddle (Sheet 13) | 4 | Retain the axle pins |
| Axle saddles | Formed 304 SS 1/8 × 1/2in flat bar, a hump under the axle and a foot each side, from a <!-- BEGIN fact:spray_saddle_blank_mm -->56.6<!-- END fact:spray_saddle_blank_mm -->mm blank (Sheet 13) | 8 (2 per wheel) | Hold each axle up against the underside of its wing |
| Saddle bolts | M6 × 20mm 304 hex bolt + M6 nyloc nut | 16 (2 per saddle) | Heads under the saddle feet, nuts on the wing top |
| Carriage wings | 6061-T6 3/16in sheet, <!-- BEGIN fact:spray_clamp_plate_w_mm -->63.5<!-- END fact:spray_clamp_plate_w_mm --> × 104mm (the clamp-bar width), 24 × 36mm wheel slot | 4 (2 per carriage) | One each side of the beam; each carries a wheel; captured in the beam-clamp stack |
| Beam clamp plates | 304 SS 1/4 × 2-1/2in bar, <!-- BEGIN fact:spray_clamp_plate_w_mm -->63.5<!-- END fact:spray_clamp_plate_w_mm --> × 65 × 6.35mm, the same footprint as the wing: top plate countersunk, bottom plate tapped M5 | 4 (2 per carriage) | Sandwich the beam and the carriage wings at each carriage |
| Spacer blocks | 6061-T6 1/2in square bar, a 12mm lower + 21mm upper block per screw, flush with the clamp-plate edges | 16 | Hold the wing at its height beside the beam; lower + wing + upper = the beam height |
| Clamp screws | M5 × 50mm 18-8 SS flat head, down through the top plate into the tapped bottom plate (no nut) | 8 (4 per carriage) | Draw the clamp plates together |
| Ball joint | igus igubal GFSM-10-AG-ES: 38mm square 4-hole flange, igumid G housing, M10 stainless ball stud, 40° pivot | 1 | Multi-axis arm articulation on beam top face |
| Self-drilling screws | #10 × 1in 18-8 SS, into the 1.6mm (0.062in) beam top wall (no internal access for nuts) | 4 | Fasten the ball-joint flange to the beam (26mm square pattern) |
| Arm tube | 6061-T6 AL round tube, 1in OD × 0.065in wall (25.4 × 1.65mm), <!-- BEGIN fact:spray_arm_tube_l_mm -->640<!-- END fact:spray_arm_tube_l_mm -->mm cut from a 4 ft stick (the rest a spare arm), slit at the bottom (Sheet 14) | 1 | Vertical arm from ball joint to pole |
| Arm adapter | Turned 6061-T6 AL: M10 female bore (onto the stud + M10 jam nut) → Ø22 male spigot (Sheet 14) | 1 | Reduces the M10 stud to the Ø22.1 tube bore |
| Clamp collar | 25mm/1" bore clamp-style shaft collar (SS), integral clamp screw | 1 | Pinches the slit arm-tube bottom onto the adapter spigot |
| Push pole | Telescoping aluminum pool pole, 1.2–2.4 m | 1 | Operator controls bar position from walkway |
| Flexible hose | 1/2" reinforced braided PVC, ~4 m coiled | 1 | Connects BV-06 to the manifold center inlet |
| Zip ties | Nylon, 200mm | ~6 | Secure flex hose to arm tube |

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
| Second moment of area (I) | 51,300mm⁴ |
| Cross-sectional area | 241mm² |
| Linear mass (beam only) | 1.93 kg/m |
| Beam mass (<!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm) | 8.3 kg |
| Bending stiffness (EI) | 9.9×10⁹ N·mm² |
| Pre-camber | <!-- BEGIN fact:spray_beam_camber_mm -->12<!-- END fact:spray_beam_camber_mm -->mm ±<!-- BEGIN fact:spray_beam_camber_tol_mm -->2<!-- END fact:spray_beam_camber_tol_mm -->mm up at mid-span, parabolic (offsets the wet self-weight sag, L/384, so the beam runs flat under load; Sheet 9) |

**Sourcing:** A **single 17 ft 4 in (5,283mm)** length of 304-SS 1½×1½×0.062in square tube (Metals Depot) spans the full-width <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm beam with margin — **no butt weld, no splice** (§3.8).

**Spray nozzles:**

| Property | Value |
|----------|-------|
| Nozzle type | 90° down-jet, barbed inlet (DIG 110B) |
| Number of nozzles | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> |
| Nozzle spacing | <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm center-to-center, symmetric about the beam center; the end jets <!-- BEGIN fact:spray_nozzle_end_inset_mm -->60<!-- END fact:spray_nozzle_end_inset_mm -->mm in from each manifold end (X=<!-- BEGIN fact:spray_nozzle_x_l_mm -->426<!-- END fact:spray_nozzle_x_l_mm --> and X=<!-- BEGIN fact:spray_nozzle_x_r_mm -->4,482<!-- END fact:spray_nozzle_x_r_mm -->), clear of the fold-back tails |
| Spray pattern | 90° cone, directed straight down |
| Manifold OD / ID | <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm / <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm, wall <!-- BEGIN fact:spray_manifold_wall_mm -->1.55<!-- END fact:spray_manifold_wall_mm -->mm (3/4" LDPE, DripDepot 3552) |
| Manifold mounting | <!-- BEGIN fact:spray_manifold_ties -->14<!-- END fact:spray_manifold_ties --> nylon cable ties round the beam and the manifold, every <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm, each midway between two jets |

The <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> barbed jets plus the single center feed tee tap directly into the side
manifold and grip it by their barb ridges. Each jet enters the manifold's outboard side at 3 o'clock, projects sideways and sprays straight down from an orifice about 18mm above the tray floor (Sheet 7); each jet hole is made with the 1/4in barb hole punch (no nozzle drawing exists,
so the hole is set by the tool). Because the manifold is external, no beam-wall
drilling is needed. Nylon cable ties hold it to the beam: one pair 100mm either side of the beam center,
clear of the feed tee and the ball-joint flange, then every <!-- BEGIN fact:spray_manifold_tie_pitch_mm -->312<!-- END fact:spray_manifold_tie_pitch_mm -->mm out to
the end jets (Sheet 9). Each tie wraps the beam and the manifold together, a <!-- BEGIN fact:spray_manifold_tie_loop_mm -->179<!-- END fact:spray_manifold_tie_loop_mm -->mm loop, so an 11in tie;
the head sits on the beam's outboard face, clear of the jets below and the walkway above. Under a tie the
beam bottom clears the floor by 7.7mm instead of 9mm.

**Coverage at the muslin edges.** The jets sit at <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch, an even count so none lands on the center
feed tee, and each jet is counted as wetting one pitch-wide footprint. The left end jet (X=<!-- BEGIN fact:spray_nozzle_x_l_mm -->426<!-- END fact:spray_nozzle_x_l_mm -->) wets to
<!-- BEGIN fact:spray_nozzle_edge_l_mm -->1<!-- END fact:spray_nozzle_edge_l_mm -->mm past the muslin's left edge (X=375); the right end jet (X=<!-- BEGIN fact:spray_nozzle_x_r_mm -->4,482<!-- END fact:spray_nozzle_x_r_mm -->) wets to
<!-- BEGIN fact:spray_nozzle_edge_r_mm -->25<!-- END fact:spray_nozzle_edge_r_mm -->mm past its right edge (X=4,509). Both edges get the same single-jet
coverage as the print between jets.

**Beam and manifold ends:**

The SS tube is left open at both ends — no end caps. The side 3/4" LDPE manifold stops
<!-- BEGIN fact:spray_manifold_end_in_mm -->73.5<!-- END fact:spray_manifold_end_in_mm -->mm in from each beam end, <!-- BEGIN fact:spray_manifold_end_clr_mm -->10<!-- END fact:spray_manifold_end_clr_mm -->mm clear of the carriage
wing, so it never passes through a wing, spacer block or clamp plate (Sheet 4, Detail A). It ends in a fold-back
closure: the pipe folds 180° back on itself, level and away from the beam, and a figure-8 clamp (DripDepot 1533)
holds both legs. A downward fold would hit the tray floor and an upward one the walkway arms. The end jet sits
inboard of the clamp and the tail, which run on the same outboard side as the jets. DripDepot publishes no dimensions for the clamp, so check at fit-up that the fold and clamp
fit inside the <!-- BEGIN fact:spray_nozzle_end_inset_mm -->60<!-- END fact:spray_nozzle_end_inset_mm -->mm to the end jet.

![Sheet 4 — Detail A: Manifold End](assets/spray-bar-sheet4.png)

- **Feed point (1, at the beam center):** A single 3/4 × 3/4 × 1/2" reducing barbed tee is spliced into the
  manifold at the beam center, its 1/2" branch level and pointing away from the beam. A 90° barbed elbow on a
  40mm stub of the supply hose turns the hose, coming down from the arm, into that branch (Sheet 7). The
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
| Bottom clamp plate (under beam, 1/4″) | 22.65–29 |
| Beam bottom | 29 |
| Lower spacer block | 29–41 |
| Wheel axle centerline | 36 |
| Carriage wing (resting on the axle top) | 41–45.76 |
| Upper spacer block | 45.76–66.76 |
| Wheel top | 52 |
| Beam top | 67.1 |
| Top clamp plate (1/4″) — the carriage top | 67.1–73.45 |
| Walkway arm and right long-beam underside | 89.6 |
| Walkway grating bottom | 115 |
| Walkway grating top (deck surface) | 140 |

(Full stack-up — clamp plates, carriage plate, side manifold/nozzle — is drawn on Sheet 2; the poly manifold is side-mounted per §3.3.)

**Clearances:**

| Interface | Gap | Notes |
|-----------|-----|-------|
| Beam bottom → tray floor | 9mm | Spray gap; pre-camber offsets the self-weight sag so the beam runs flat under load (§3.3) |
| Carriage top (top clamp plate) → walkway arm / right long-beam underside | 16mm at the near rim, 5mm at the far rim | The floor rises 11mm toward the far rim; nothing stands above the top plate. See §2.5 and [Walkway Routing Sections](walkway-routing-sections.md) §H-H |

**Axle retention:** Each wheel axle (10mm SS axle pin) runs under its wing and bears on the wing's
underside, so the wheel load goes straight into the wing. Two saddles, one each side of the wheel, hold
it there: each is a strap formed from 1/8" (3.18mm) × 1/2" (12.7mm) 304 SS flat bar that cradles the axle
with 1mm clearance and has a flat foot each side, bolted up through the feet and the wing with two M6 bolts
(heads under the feet, nyloc nuts on the wing top). The 1/2" strap clears the wheel face by 2mm. All eight
saddles are cut from one 2 ft (610mm) length of flat bar (~58mm developed each).

**Clearance over the laid muslin.** The wheels run on the bare tray floor at the beam ends, outboard of the muslin: each wheel's inboard face sits 41mm (left) and 65mm (right) clear of the muslin's side edges. The beam body sits 9mm above the floor (wheel radius 16 − bracket drop 7, constant across the traverse), so it clears the 0.5mm muslin by about 8.5mm. The beam therefore parks at the pinhole-wall end while the muslin is drawn in through the far drop slot, then rolls back over it to wash, with no lift mechanism. The loading steps are in the [Operating Manual §4.1](operating-manual.md).

### 3.5 Carriage Design

Each carriage is a notched fork: two flat aluminum wings, one each side of the beam, 2mm off its faces
(Sheet 5). Each wing carries one wheel, which pokes up through a slot in the wing; the axle runs under the
wing and bears on its underside (§3.4). The wings are captured in the beam-clamp stack, so the beam stays at
its design height.

- **Wings:** 3/16in (4.76mm) 6061-T6 sheet, <!-- BEGIN fact:spray_clamp_plate_w_mm -->63.5<!-- END fact:spray_clamp_plate_w_mm -->mm along the beam × 104mm across it — cut to the 2-1/2in
  clamp-bar width, so the wing, the clamp plates and the spacer blocks share one footprint, every outer edge flush.
  The footprint's outboard edge is flush with the open beam end and its inboard edge sits where the manifold end needs it. The wheel and axle sit on the wing's centerline, midway
  between the beam-clamp screws, so the slot and saddle holes are symmetric about it.
- **Wheel slot:** 24 × 36mm, the wheel's 20 × 32mm plan footprint plus 2mm all round.
- **Beam clamp:** A bottom clamp plate (under the beam) and a top clamp
  plate (over the beam) are drawn together by four screws, two each side of the
  beam. At each screw the wing sits between a lower and an upper aluminum spacer block,
  so the plates grip the beam and the wings together. Each screw is 6.5mm in from the plate's end
  and side edges (both sides), half a 1/2in block, so the blocks centered on the screws sit flush with the plate edges.
- **Ball joint mount:** The ball joint flange is fastened to the beam top face with #10 self-drilling screws,
  keeping the socket housing below grating level.

**Lateral guidance:** The tray rim walls (50mm high) act as
lateral guides. The wheel carriages roll between the tray rim and the walkway support
structure. The 200mm wheel spacing in Yd prevents significant skew.

### 3.6 Carriage Fabrication

Each carriage is built from two wings, each carrying a wheel-and-axle unit held by two formed
saddles. The beam is then sandwiched between a top and bottom clamp plate screwed through the
wings. Two identical carriages are required (left end and right end of beam). The assembled stack is
Sheet 2 (§3.1).

**Carriage wings (4 required, identical).** 3/16in 6061-T6 sheet cut to <!-- BEGIN fact:spray_clamp_plate_w_mm -->63.5<!-- END fact:spray_clamp_plate_w_mm --> × 104mm (the clamp-bar width), with a 24 × 36mm
wheel slot, four Ø6.6mm holes for the axle-saddle bolts and two Ø5.5mm holes for the beam-clamp screws,
all located from the beam-side edge and the outboard edge. The wing rests on the axle tops; the beam-clamp
screws pass through it, capturing it between the lower and upper spacer blocks. The wing drawing is Sheet 10
in [Appendix A](#appendix-a-fabrication-drawings).

**Wheel units (1 per wing, 4 total).** Each axle is held up against the wing underside by two formed
1/8 × 1/2in 304 SS saddles, one each side of the wheel, each bolted up through its feet and the wing with
2× M6 (heads under the saddle feet, nyloc nuts on the wing top). The saddle cradles the 10mm axle pin with 1mm clearance; a
cotter pin through the hole at the pin's tip retains it; the pin goes in head inboard, so the cotter end faces the
tray rim (the head there would leave under 10mm). The saddle flat blank (<!-- BEGIN fact:spray_saddle_blank_mm -->56.6<!-- END fact:spray_saddle_blank_mm -->mm), the acetal wheel and the axle +
cotter are drawn on Sheet 13 in [Appendix A](#appendix-a-fabrication-drawings).

![Sheet 5 — Detail C: Wheel Attachment](assets/spray-bar-sheet5.png)

![Sheet 6 — Detail D: Wheel Plan](assets/spray-bar-sheet6.png)

**Beam attachment.** A top and bottom clamp plate sandwich the SHS vertically, flush with the wings and the
open beam end. Four M5 flat-head screws per carriage, two each side of the beam, pass down through the
countersunk top plate, an upper spacer block, the carriage wing and a lower spacer block, and
thread into the tapped bottom plate, so they are driven from above with the bar on the tray. There is
no nut: at the far rim the top plate passes 5mm under the walkway arms, so nothing may stand above it,
and the screw tips stay inside the bottom plate. The clamp plate and spacer block drawing is Sheet 12 in
[Appendix A](#appendix-a-fabrication-drawings).

**Clamp stack-up (per screw).** The plates bear on the beam, so the grip is plate + beam + plate =
6.35 + 38.1 + 6.35 = 50.8mm. Beside the beam, the lower spacer (12mm, beam bottom to the wing underside),
the 4.76mm wing and the upper spacer (21mm nominal, cut 22mm and faced at assembly so the three equal the
measured beam height) fill the same 38.1mm, so the wing is clamped with the beam. The M5 × 50mm flat head sits in an
Ø11 × 90° countersink with its Ø10 head 0.5mm below the bottom-plate underside, so its tip ends
50.8 − 0.5 − 50 = 0.3mm under the top-plate surface with 6.05mm of thread in the 6.35mm plate (1.2
screw diameters). Medium-strength threadlocker holds it against vibration.

**Friction clamp (no positive lock).** The clamp holds the beam by friction alone, by choice. The spacer stack
(12 + 4.76 + 21 = <!-- BEGIN fact:spray_clamp_stack_mm -->37.76<!-- END fact:spray_clamp_stack_mm -->mm nominal) is
<!-- BEGIN fact:spray_clamp_stack_gap_mm -->0.34<!-- END fact:spray_clamp_stack_gap_mm -->mm shorter than the 38.1mm beam
(faced at assembly to 0–0.1mm short), so the four M5 screws into the tapped bottom plate squeeze the beam between the
plates. At ~3 kN preload per screw and μ ≈ 0.3 on two faces, the clamp holds ≈
<!-- BEGIN fact:spray_clamp_hold_kn -->7.2<!-- END fact:spray_clamp_hold_kn --> kN along the beam, far above the push
needed to roll the bar; the beam's side walls, now under the full plate width, carry the clamp load at ≈
<!-- BEGIN fact:spray_clamp_wall_mpa -->60<!-- END fact:spray_clamp_wall_mpa --> MPa. There is no positive stop, so the
clamp screws are re-torqued at set-up and checked periodically ([Operating Manual — Maintenance](operating-manual.md#10-maintenance)).
If the beam is ever seen to slip, add one M5 flat head per carriage down through the top plate into an M5 rivnut set in
the beam's top wall.

**Fabrication and acceptance requirements:**

1. **Wheel spacing** — 200mm center-to-center in Yd on each carriage.
2. **Saddle nuts** — nyloc, tightened to 4 N·m. **Clamp screws** — threadlocker, tightened evenly until the beam and wings are gripped.
3. **Flat stance** — standing on a flat surface, both wheels of a carriage touch at once; shim before final torque if not.
4. **Clearance and tracking** — on the tray floor, the top clamp plate clears the walkway arms, every wheel rolls freely, and the bar runs its full travel straight between the rim walls without binding.

**Build steps** (two identical carriages, one at each end of the beam):

**Carriage wings (×4), Sheet 10 ([Appendix A](#appendix-a-fabrication-drawings))**

1. Cut four <!-- BEGIN fact:spray_clamp_plate_w_mm -->63.5<!-- END fact:spray_clamp_plate_w_mm --> × 104mm blanks from the 3/16in sheet.
2. Mark the wheel slot and the six holes from the two datum edges (the beam-side edge and the outboard edge).
3. Drill the slot corners and cut out the 24 × 36mm slot; drill the four Ø6.6mm saddle holes and the two Ø5.5mm clamp holes on a drill press.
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

**Beam attachment, Sheet 2**

1. Set the bottom clamp plate under the beam, outer edge flush with the beam end.
2. Stand a lower spacer block on the bottom plate at each screw hole, and set a wing on the lower blocks each side of the beam, 2mm off the beam face, its clamp holes over the spacer holes.
3. Set an upper spacer block on the wing at each hole. Check with a straightedge that each upper block sits flush with or just under the beam top; face it if proud.
4. Lay the top clamp plate on, pass the four M5 flat-head screws down through the top plate, spacers and wing with threadlocker, and tighten them evenly into the tapped bottom plate until the beam is gripped.
5. Set the bar on the tray floor and push it through its full travel: the top clamp plate must clear the walkway arms, every wheel must roll, and the bar must track straight without binding.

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

**Deflection — δ = 5wL⁴ / 384EI, E = 193,000 MPa (304 SS), I = 51,300mm⁴:**

| Condition | w (N/m) | δ center (mm) | Span ratio |
|-----------|---------|---------------|------------|
| Dry (beam only) | 18.93 | 9.3 | L/471 |
| Dry (beam + manifold) | 19.91 | 9.8 | L/447 |
| Wet (beam + manifold + water) | 23.25 | 11.4 | L/384 |

The 1½in-square SS section has a bending stiffness of EI ≈ 9.9×10⁹ N·mm²; its raw wet
deflection is ~11mm (L/384).
This is a beam-flatness matter only — it does not affect the **carriage-to-grate
clearance** (deflection is zero at the supports, where the ~30mm clearance is measured),
and the sagged midspan beam bottom still clears the thin wash film.

**Pre-camber (required):** Fabricate the beam with **<!-- BEGIN fact:spray_beam_camber_mm -->12<!-- END fact:spray_beam_camber_mm -->mm ±<!-- BEGIN fact:spray_beam_camber_tol_mm -->2<!-- END fact:spray_beam_camber_tol_mm -->mm upward pre-camber**, parabolic, at midspan
so it deflects to flat under full water load. Method: cold-set the single length over its full span in the
fabrication jig, ends supported and midspan raised, top face up, until it holds the <!-- BEGIN fact:spray_beam_camber_mm -->12<!-- END fact:spray_beam_camber_mm -->mm rise, measured at the bottom
face to a string line end to end (Sheet 9, pre-camber detail). With ~9mm beam-to-floor
clearance at the supports and the camber applied, the beam runs level under load.

**Weight summary:**

| Component | Mass (kg) |
|-----------|-----------|
| Beam (1½×1½×0.062in 304 SS × <!-- BEGIN fact:spray_beam_tube_mm -->4,323<!-- END fact:spray_beam_tube_mm -->mm) | 8.3 |
| LDPE manifold (OD <!-- BEGIN fact:spray_manifold_od_mm -->23.9<!-- END fact:spray_manifold_od_mm -->mm × <!-- BEGIN fact:spray_manifold_cut_mm -->4,246<!-- END fact:spray_manifold_cut_mm -->mm cut) | 0.42 |
| Water in manifold | <!-- BEGIN fact:spray_manifold_water_l -->1.42<!-- END fact:spray_manifold_water_l --> |
| Carriage wings (4×) | 0.25 |
| Wheel assemblies (4× Ø32 wheel + axle + 8 saddle clamps) | 0.45 |
| Nozzles (<!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count -->×) + feed tee, elbow and fittings | 0.50 |
| Hardware (bolts, ties, clamp plates, cotter pins) | 0.60 |
| **Dry total** | **~10.5 kg** |
| **Wet total (operating)** | **~11.9 kg** |

Per wheel load (wet): 11.9 / 4 ≈ 3.0 kg — well within a small solid acetal wheel's rating.
The assembly mass is carried into the walkway/CG budget in [Weight Distribution](weight-distribution-report.md).

### 3.8 Beam — Single Length, No Splice

The beam is a **single 17 ft 4 in (5,283mm) length** of 1½×1½×0.062in 304-SS square tube — it
spans the full 4,288mm width with margin, so there is **no butt weld and no splice**. A joint at
mid-span would sit at the point of maximum bending moment. The **~12mm pre-camber**
is set over the full length in the fabrication jig.

---

## 4. Water Feed and Operator Control

The supply feed to the bar, and the pole and arm the operator drives it with from the walkway.

### 4.1 Flow Analysis

| Parameter | Value |
|-----------|-------|
| Supply pump | P-01 (Blue) or P-02 (Brown) — Shurflo 2088, 3.5 GPM at 45 PSI |
| Pipe bore (LDPE) | <!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm ID = <!-- BEGIN fact:spray_manifold_bore_mm2 -->339.8<!-- END fact:spray_manifold_bore_mm2 -->mm² |
| Feed point (manifold) | 1 (beam center) — single center feed into the over-bored manifold |
| Spray nozzles | <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> × 90° down-jets (DIG 110B) |
| Flow per nozzle | 0.08 GPM (0.31 L/min) |

Feeding the over-bored 3/4" manifold at a single center point from the ball joint keeps the
supply pressure uniform along the pipe: the manifold bore is over-sized relative to the jet
barbs, so it acts as a low-loss plenum and each of the <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> nozzles sees nearly the same
flow regardless of its distance from the inlet, with no multi-point feeding needed. The
<!-- BEGIN fact:spray_manifold_id_mm -->20.8<!-- END fact:spray_manifold_id_mm -->mm bore provides adequate flow capacity at 3.5 GPM. Each jet delivers a **90° cone directed
straight down** — chosen over a flat-fan/180° pattern so the wash lands on the print rather
than spraying sideways (180°) or up and away (360°), which wastes water and wets the container.
The jets sit at <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm pitch
(<!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> between the carriages) for edge-to-edge coverage across the print, the end jets reaching past both muslin edges (§3.3); the traverse sweeps the other axis.

### 4.2 Water Connection

BV-06 (1/2" ball valve, spray-bar on/off) is mounted on the pinhole wall, at waist height from the walkway deck,
directly above the Blue/Brown selector BV-05. A 1/2" PVC riser runs up from BV-05 to BV-06. A 4 m length of 1/2"
reinforced braided PVC hose runs from BV-06 down the arm, over the beam top and down into a 90° barbed elbow,
which turns it into the branch of the center tee at the ball joint. The hose coils when the bar is near the pinhole wall and extends as the bar is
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
       90° barbed elbow → center tee (single feed)
                   │
      over-bored 3/4" manifold bore
                   │
       spray nozzles (104mm pitch)
```

### 4.3 Walkway Slit

The operator controls the spray bar position from the near walkway using a telescoping
aluminum pool pole (1.2–2.4 m). The pole passes through a 30mm wide slit cut into the
walkway grating at the beam centerline. A matching slit is cut into the far
walkway grating at the same X position. The slit positions are shown on the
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
stud to the telescoping pole. Because the M10 stud is too small to pinch inside the Ø22.1 tube bore, a **turned aluminum adapter** reduces the M10 stud to a **Ø22 spigot**, turned to a slip fit on the measured tube bore (threaded onto the stud, locked with an M10 jam nut); the tube bottom is **slit ~30mm** and a **25mm clamp-style shaft collar** pinches the tube onto the spigot — rotationally adjustable, and it lifts off for transport. The
1/2" flexible hose is zip-tied to the arm tube at ~200mm intervals.

---

## 5. Parts List

See the **[Master Shopping List, filtered to this report's systems](master-shopping-list.md?system=tray,spray)** for the same parts with suppliers, current prices, and click-to-sort/filter.

### Cost Summary

| Subsystem | Cost Range |
|-----------|-----------|
| Processing tray | <!-- BEGIN costing:tray-low -->$1,429<!-- END costing:tray-low -->–<!-- BEGIN costing:tray-high -->$2,077<!-- END costing:tray-high --> |
| Spray bar assembly | <!-- BEGIN costing:spray-low -->$616<!-- END costing:spray-low -->–<!-- BEGIN costing:spray-high -->$646<!-- END costing:spray-high --> |
| **Total** | **<!-- BEGIN costing:tray-spray-total-low -->$2,045<!-- END costing:tray-spray-total-low -->–<!-- BEGIN costing:tray-spray-total-high -->$2,723<!-- END costing:tray-spray-total-high -->** |

---

## 6. Maintenance

The assembly is built for tool-free cleaning: the liner is replaced each session (§2.4), the sump
pickup tube lifts out of its well (§2.3), and the beam extracts through the right walkway grate:
the grate lifts out and the beam comes up through that opening, so the gantry needs no in-tray
lift-out or quick-release. The spray setup, wash passes and Brown recycling passes are in the
[Operating Manual — Phase 4](operating-manual.md#42-development-in-water); the cleaning and inspection
schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 7. Source References

- [Shurflo 2088 Series datasheet](https://www.shurflo.com/products/2088-series) — SHURflo / Pentair. Performance curves, priming capability, electrical specifications.
- [304 stainless steel rectangular tube](https://www.onlinemetals.com/en/buy/stainless-steel/stainless-steel-rectangle-tube-304) — Online Metals / Metal Supermarkets catalog (spray-bar beam). Mechanical properties per [ASTM A554](https://www.astm.org/a0554-21.html). Aluminum plate/pole per [6061-T6](https://www.onlinemetals.com/en/buy/aluminum) ([ASTM B221](https://www.astm.org/b0221-21.html)).
- [304 stainless steel sheet](https://www.onlinemetals.com/en/buy/stainless-steel/304-stainless-steel-sheet) — AK Steel Product Data Bulletin. Chemical resistance, mechanical properties per [ASTM A240](https://www.astm.org/a0240_a0240m-22a.html).
- [HDPE chemical resistance](https://www.cpchem.com/what-we-do/solutions/polyethylene/polyethylene-resources) — Chevron Phillips Chemical Company. Flat bar available from [McMaster-Carr (catalog #8619K)](https://www.mcmaster.com/8619K).
- **Cyanotype chemistry** — Ware, Mike. [*Cyanotype: The History, Science & Art of Photographic Printing in Prussian Blue*](https://www.mikeware.co.uk/mikeware/Cyanotype_Monograph.html) (2014). Wash water composition and pH requirements.

---

## Appendix A. Fabrication Drawings

Shop drawings for the fabricated parts: cut lengths, station layouts, profiles and hole coordinates. The assemblies and details they fit into are Sheets 1–8, in the body.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 9 | Spray beam + manifold | Beam and manifold cut lengths, manifold ends, nozzle and tie stations, feed tee, carriage-clamp and ball-joint stations, datums and tolerances |
| 10 | Wheel-carriage wing (4 req) | 3/16in 6061-T6 sheet: wheel slot and the 6-hole drilling (axle saddles + beam clamp) |
| 11 | Processing-tray pan | 304 SS 1.5mm, 2 panels: rim fold, pressed sump well, center-seam bolt pattern |
| 12 | Beam clamp plates (4 req) + spacer blocks (16 req) | 304 SS 1/4in plate cut from the 2-1/2in bar (the wing width): 4-hole pattern, countersunk top plates, tapped bottom plates; 6061-T6 lower and upper spacer blocks |
| 13 | Carriage small parts | Axle saddle (8 req): formed section + flat blank with bend lines and holes; acetal wheel (4 req): turning; axle pin + cotter: the cotter-hole limit |
| 14 | Spray arm | Arm tube: OD, slit, cut length (open); turned arm adapter: body, spigot, M10 thread; assembly on the ball stud |

![Spray Beam + Manifold — Sheet 9: full-length station layout (cut lengths, manifold ends, nozzle + tie stations, carriage-clamp + ball-joint stations)](assets/spray-bar-sheet9.png)

![Wheel-Carriage Wing — Sheet 10: fabrication (3/16in 6061-T6, 4 req; wheel slot + 6-hole drilling)](assets/spray-bar-sheet10.png)

![Processing-Tray Pan — Sheet 11: fabrication (304 SS 1.5mm, 2-panel; rim fold, pressed sump, seam-bolt pattern)](assets/spray-bar-sheet11.png)

![Beam Clamp Plates + Spacer Blocks — Sheet 12: fabrication (304 SS 1/4in plates, 4 req; 6061-T6 spacers, 16 req)](assets/spray-bar-sheet12.png)

![Carriage Small Parts — Sheet 13: axle saddle (formed + flat blank), acetal wheel, axle + cotter pin](assets/spray-bar-sheet13.png)

![Spray Arm — Sheet 14: arm tube (cut + slit) and turned arm adapter](assets/spray-bar-sheet14.png)
