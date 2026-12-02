<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Revolving Light Trap — Selection & Specification

## 1. Purpose

Personnel access during operation is via a revolving light trap drum built into the panel. Operators can enter or exit at any time without opening the full panel or admitting daylight — for example, between coating of the photosensitive material, or while the exposure is being made.

The cargo door end of TBS-001 is sealed by a stepped hinged panel (<!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm wide × <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm tall). Its thick center zone permanently houses the Ø800mm revolving-door light lock; the thinner corner zones sit flush with the container walls. When closed, the panel is light-sealed at its perimeter by an EPDM compression gasket against a fixed welded door frame. The panel's frame, skins, thickness zones, pivot, and latches are specified in the [Hinged Panel Report](hinged-panel-report.md).

In operation the housing sits in a punch-out bay that offsets the drum clear of the film-plane rail, which stays continuous. For transport the panel and drum swing ~56° about a vertical CHS pivot post, carrying the bay inboard of the door plane so the cargo doors close (clearing the swung frame by +<!-- BEGIN fact:swung_door_clearance_mm -->29<!-- END fact:swung_door_clearance_mm -->mm). The two left film rails lift out first so the drum cage can cross the rail plane, then re-seat to the film datum; the housing and drum ride high enough with the panel to pass over the processing-tray rim and walkway brackets. Mode conversion is single-person and assisted (~10 minutes). See the [Hinged Panel Report](hinged-panel-report.md) §4–5 for the swing-mechanism specification.

**Sheet 1 — Front Elevation (1:20): Panel Dimensions, Drum, Hinges, Latches (interior face)**
![TBS-001 Hinged Panel — Sheet 1: Front Elevation](assets/hingepanel-sheet1.png)

**Sheet 2 — Plan Cross-Section: Housed Revolving Door — Housing, Drum & Light-Tight Geometry**
![TBS-001 Hinged Panel — Sheet 2: Plan Cross-Section](assets/hingepanel-sheet2.png)

**Sheet 3 — Drum Vertical Section Elevation (Section A-A): Walking-height orientation confirmation**
![TBS-001 Hinged Panel — Sheet 3: Drum Elevation](assets/hingepanel-sheet3.png)

All sheets also appear in the [All Diagrams](all-diagrams.md).

---

## 2. Requirements

| Requirement | Value |
|-------------|-------|
| Clear passage diameter | ≥ 700mm (minimum comfortable single-person access) |
| Clear passage height | ≥ 1,900mm (full headroom) |
| Light exclusion | 100% — no straight-line optical path from exterior to interior |
| Durability | Repeated field deployment, transport vibration, outdoor exposure |
| Operability | Single operator, no tools required to enter/exit |
| Mounting | Flush-mounted into 120mm center zone of stepped panel — no permanent wall surround |
| Weatherproofing | Drum top and bottom sealed against rain ingress during setup |

---

## 3. Options Evaluated

### 3.1 Commercial Revolving Darkroom Door

| Parameter | Value |
|-----------|-------|
| Product | [Regal Arkay revolving darkroom door](https://www.adorama.com/dkd2w28.html), two-way: ABS drum with steel reinforcement and a solid floor |
| Sizes | For 28in (711mm) and 36in (914mm) wall openings; the 36in, 48in three-way and 54in models are listed as no longer available ([Adorama](https://www.adorama.com/dkd2w36.html)) |
| Mounting | Into a framed opening in a fixed interior wall |
| Shipping weight | 203 lb (92 kg) crated, 28in model |

**Assessment — not selected.** It is a darkroom fitting for a permanent interior wall:

- **Mounting.** It sits in a framed opening in a fixed wall. The TBS-001 light lock rides on a panel that swings ~56° for transport, so the drum needs its own bearings and cage; the custom design carries both.
- **Weather.** It is an interior product with no stated splash or rain protection.
- **Fit.** Its drum and floor are sized to its own frame, not to the 120mm center zone of the stepped panel.
- **Supply.** Most sizes are no longer listed.

### 3.2 Custom Fabrication — Selected

A custom housing and drum are built to the panel: the clear bore, the panel interface, the bearings, the
seals and the drum height are all set by the design (§4). The skin is HDPE: a 5mm (3/16in) UV-stabilized
fixed housing and a 1/8in revolving drum. Plastic suits this skin for three reasons:

1. **Weight.** The plastic skin keeps the housing and drum to ~60 kg ([Hinged Panel Report §2.4](hinged-panel-report.md),
   groups B and C); the steel shafts, bearings and handle set the floor. The whole assembly swings ~56° about
   the pivot post for transport, so a light shell keeps the cantilever moment on the post small.
2. **No galvanic couple.** Plastic against steel needs only nylon washers at the shaft, and has no
   outdoor-corrosion risk at the frame and bearing interfaces.
3. **Cost and fabrication.** HDPE sheet is inexpensive, and hot-air or extrusion welding a Ø800mm cylinder
   is simpler work than metal seam welding.

The cylinder, stiffened along its openings, stands without a surrounding wall frame and hangs from the
cage's mount plates (§4.2). UV-stabilized HDPE needs no primer. Its thermal expansion is taken up by the
<!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm running gap between drum and housing. Black-pigmented sheet with flat-black
touch-in at the welds does not reflect visible light.

Estimated cost <!-- BEGIN costing:hp-housing-low -->$3,384<!-- END costing:hp-housing-low -->–<!-- BEGIN costing:hp-housing-high -->$4,220<!-- END costing:hp-housing-high --> from a local plastics shop, 2–3 weeks.

---

## 4. Specification — Custom Housed Revolving Door

The light lock is a **fixed housing + single-opening C-shell drum** (no internal fins) — light-tight by geometry (see §5).

### 4.1 Housing + Drum Body

| Item | Specification |
|------|--------------|
| Fixed housing shell | 5mm (3/16in) UV-HDPE, Ø800mm OD, built as **two 100° arc panels that slide into 4 opening-edge Al H-mullions** ([Eagle SGN-113 H-divider](https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/)) + glued/riveted sill/header band pieces — **no welded seam**. The panels extend to the beam OUTER faces and **blind-rivet directly to the integrated support frame** (SS blind rivets @ ~150mm — no rim-angle, no bond; see §8 Sheet 9), set in the punch-out bay. The two axle beams cross at 90°/270°, so each panel is notched at its center (Sheet 2) |
| Housing openings | Two, **80° arc each, 180° apart** (full height) — one facing the exterior, one facing the interior/walkway |
| Rotating drum | 1/8in HDPE C-shell, **Ø<!-- BEGIN fact:lt_drum_od_mm -->758<!-- END fact:lt_drum_od_mm -->mm OD** (~Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm -->mm bore), single **80° opening**, edge-stiffened, rotates inside the housing on a <!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm running gap |
| Internal baffles | **None** — light-tightness is by the fixed-housing geometry (openings <90°, 180° apart; see §5) |
| Drum/housing height | 1,883mm interior clear (2,100mm to cap top AFF; cage/beam top 2,217mm) |
| Top cap | 8mm 6061-T6 aluminum disc, bolted stub-shaft hub (4×M10 flange); the HDPE shell laps + SS-rivets + DP8010 to a rolled rim-angle on the cap (see §8 Sheet 4) |
| Bottom cap | 8mm 6061-T6 aluminum disc, matching the top — bolted stub-shaft hub, same lap-and-rivet shell joint |
| Stub shafts (×2) | 75mm Ø × 75mm steel, bolted to the aluminum cap hubs (nylon-isolated); carry the drum in the upper + lower SKF 6215 bearings. The upper stub carries the hang (bearing sits above the cap on it, below the top axle beam); the lower is a short locating stub |
| Surface treatment | Interior: black-pigmented sheet + flat-black at welds; exterior: UV-stabilized sheet (no primer) |

### 4.2 Bearings and Mounting

| Item | Specification |
|------|--------------|
| Bearings (×2) | [SKF 6215-2RS1](https://www.skf.com/group/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6215-2RS1) (75mm ID, 130mm OD, 25mm wide, sealed, C3 clearance): 68.9 kN basic dynamic, 49 kN static load rating, −40 to +120°C |
| Upper bearing mount | Isolated aluminum top ring, 6×M10 into the Ø240×12 steel mount plate welded across the frame top beam (the drum hangs from it) |
| Lower bearing mount | Bolted steel floor collar, 8×M10 into the Ø240×12 steel mount plate welded across the frame bottom beam (collar bolted, not welded) |
| Axial retention | INNER race: LOWER (floating) shaft — DIN 471 circlip each side. UPPER (located) shaft, which carries the drum's hanging weight — a drum-side DIN 471 circlip + a bolted END-RETAINER PLATE (Ø90×4 steel, central M10 CSK screw into the shaft end) whose rim clamps the inner-race face, so the hang runs through a positive bolted member rather than a single circlip. OUTER race: upper bearing LOCATED (seats on a Ø122 machined shoulder, drum side, + a DIN 472 retaining ring, beam side); lower bearing FLOATING (plain Ø130 H7 bore, outer race free to slide) |

### 4.3 Seals

| Item | Specification |
|------|--------------|
| Top + bottom end seals | 3/4in (19mm) black closed-cell foam band — 1/2in + 1/4in strips stacked — 1in wide, PSA-bonded to the fixed housing bore at the drum's top and bottom (4 arcs) + silicone bead; the rotating drum OD compresses it ~16%, closing the ends of the running gap (Sheet 12; part `ll-wiper-seal`) |
| Axle-beam notch penetration (×4) | Closed-cell EPDM foam gasket wrapping each axle beam where it passes through the notched fixed housing skin, bedded with a DP8010/silicone bead — a **static** beam↔skin light-seal at the 4 penetrations (Sheets 2/9/10; part `ll-beam-notch-seal`) |
| Drum-to-housing running gap | <!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm radial clearance, closed by **4 vertical strip brushes** ([McMaster 74405T126](https://www.mcmaster.com/74405T12-74405T126/) — 5/16″ metal backing, 0.010″ black nylon, 17.5mm bristle), each in a **center-channel aluminum holder** ([McMaster 8813T426](https://www.mcmaster.com/8813T42-8813T426/), 0.480″ / 12.2mm tall, 1.25″ flange) whose flange is **DP8010-bonded + blind-riveted** either side of the channel (backup washers on the inside face) to the rotating drum OD at 93° spacing. The bond is the primary attachment (it spreads the load so nothing pulls through the soft HDPE); the rivets clamp during cure and back it up. The channel hangs into the gap, 3.8mm clear of the bore, and the bristles lay over onto the fixed housing bore. One continuous 8 ft piece per line, stopping short of the end-seal bands. Strip count set by the Sheet 7 light-path study (93° ≤ the 100° housing material arc, so a strip always seals each arc between the openings at every rotation) — see §8 Sheets 4 & 7 |

### 4.4 Hardware

| Item | Specification |
|------|--------------|
| Entry handle | Off-the-shelf 12″ (308mm) round pull handle ([McMaster 1871A65](https://www.mcmaster.com/1871A65/), Ø0.5″ bar, 2.06″ standoff), interior face only, at 900mm height — **bolted at both feet** (1/4″ screws into **1/4″-20 rivet-nuts** set in the hollow RHS wall — a blind insert gives full thread engagement and can't strip the thin wall) to a steel **stile that spans and bolts to the two Al caps**. The stile is a 40×40×5 SS RHS (an open tube), so each end is fitted with a **solid tapped steel plug**, locked in the tube by **2× grub (set) screws** through the wall (anti-rotation + retention); a single **M10 countersunk bolt** is then driven from the cap's outside face (wrench-accessible), through the cap into the tapped plug — sealed with DP8010 for light-tightness. The pull load lands in the structural caps (not the thin HDPE wall) via handle → tube → grub screws → plug → cap bolt → cap. No welds. Mount + plug detail on §8 Sheet 11 |
| Panel bolts | 8 × M10 countersunk flat-head bolts (lower collar) + 6 × M10 (upper ring), stainless — flush in the ring/collar underside, tapped into the Ø240×12 steel mount plates (welded across the axle beams) |
| Lap-joint fasteners | **Shell→cap** (rotating drum): rolled 25×25×3 6061-T6 Al rim-angle + **1/8" (Ø3.18mm) 18-8 SS blind rivets** @ ~60mm (drill Ø3.3 / #30) + 3M DP8010 structural bond (light-tight lap), grip 6.2mm → [McMaster 97525A425](https://www.mcmaster.com/97525A425/). **Housing→frame**: the skin fixes DIRECTLY to the outer beam faces — SS blind rivets @ ~150mm (no rim-angle, no bond), grip 8.0mm → [McMaster 97525A435](https://www.mcmaster.com/97525A435/); light-tightness is carried by the drum + running-gap wipers, so the skin edge is a structural fix, not a light seal. |
| Opening-edge H-mullions + support strips | The housing's 4 opening edges are **Al H-mullions** ([Eagle SGN-113 H-divider](https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/), ~$38/12 ft) — the two arc panels slide into one slot, the sill/header bands into the other (no welded seam); riveted thru the flange + HDPE. (The **drum**'s 2 opening edges keep a riveted 6063-T5 Al U-channel.) The 4 H-mullion ends bolt (1× M8/end via L-clip) to **4 formed-Al support strips** — one across each opening (top + bottom), rail-to-rail; each strip blind-rivets to the frame beams (§8 Sheets 8/9). |

### 4.5 Raw Material Suppliers (US / SoCal)

| Item | Supplier | Part / Notes |
|------|----------|-------------|
| 5mm (3/16in) UV-HDPE sheet (housing, ~7 m²) + 1/8" HDPE sheet (drum, ~7 m²) | [TAP Plastics](https://www.tapplastics.com/) / Curbell Plastics (SoCal); or Online Metals plastics | Housing = 2 rolled arc panels (H-mullion joints, no weld); drum = rolled + extrusion-welded C-shell |
| 8mm 6061-T6 aluminum plate (2 caps, Ø755) + 25×25×3 6061-T6 Al angle (2 rim rings) | [Online Metals](https://www.onlinemetals.com/) / Industrial Metal Supply (SoCal) | Water-jet the cap discs + hub bolt circle; roll the angle to R427 |
| 1/8" 18-8 SS blind rivets — [97525A425](https://www.mcmaster.com/97525A425/) (shell→cap, $13.83/100) + [97525A435](https://www.mcmaster.com/97525A435/) (housing→frame, $14.59/100) — + 3M Scotch-Weld DP8010 adhesive | [McMaster-Carr](https://www.mcmaster.com/); [3M DP8010](https://www.3m.com/3M/en_US/p/d/b40071180/) | ~35/cap + ~26/edge @ ~60mm pitch, drill Ø3.3 (#30); DP8010 is the structural bond + light seal for HDPE (low surface energy) |
| SKF 6215-2RS1 bearing (×2) | Bearing World — Anaheim CA; or Applied Industrial Technologies | 75mm ID, sealed, C3 clearance |
| 75mm × 75mm steel stub shaft (×2) | Pacific Coast Steel or any steel service center | 75mm Ø solid round bar, cut to length |
| Running-gap wiper — strip brush (4 lines × 8 ft) + center-channel Al holders (4 × 8 ft) | [McMaster 74405T126](https://www.mcmaster.com/74405T12-74405T126/) / [McMaster 8813T426](https://www.mcmaster.com/8813T42-8813T426/) | 5/16″ backing, 0.010″ black nylon, 17.5mm bristle; brush slides into the holder, holder DP8010-bonded + riveted (backup washers) to the drum OD; one 8 ft piece per line |
| Drum-end foam seal, 1/2″ + 1/4″ stacked × 1″ (~2.8m) | [McMaster 93375K29](https://www.mcmaster.com/93375K29/) + [93375K27](https://www.mcmaster.com/93375K27/) | Black closed-cell, soft, acrylic adhesive back, −70 to 200°F; 10 ft each |
| Silicone bead sealant | McMaster-Carr #7587A3 or equivalent | Black, UV-stable |
| Round pull handle — 12″ (×1) | [McMaster-Carr 1871A65](https://www.mcmaster.com/1871A65/) ($6.43) | Off-the-shelf Ø0.5″ bar, 12.13″, 1/4″ through-hole feet; bolts to the stile (interior face only) |
| Matte-black interior finish | Black-pigmented sheet; rattle-can / local shop | Touch-in at welds |
| Plastic fabrication (rolling, hot-air / extrusion welding, fitting) | Local plastic shop | Estimate 16–22 hrs labor |

**Total custom housing + drum estimate: <!-- BEGIN costing:hp-housing-low -->$3,384<!-- END costing:hp-housing-low -->–<!-- BEGIN costing:hp-housing-high -->$4,220<!-- END costing:hp-housing-high -->** — priced line-item BOM in the [Project Cost Breakdown](project-cost-breakdown.md) §7 and [Hinged Panel Report](hinged-panel-report.md) §8.2.

---

## 5. Light Path Verification

The fixed-housing geometry eliminates any straight-line path from exterior to
interior **at every rotation angle**, and the open bore fits a single operator.

**Light-tightness.** The housing has two openings, each **80° of arc and 180°
apart**; the drum has a single **80° opening**. Because each opening is narrower
than 90° and the two housing openings are 180° apart, the drum opening can never
align with both housing openings simultaneously. So the housing's solid wall always
covers whichever opening the drum opening is not facing — daylight entering the bore
through the exterior opening is blocked by the drum's solid wall before reaching the
interior opening. **Enter:** exterior open, interior covered → light into the bore,
no exit. **Transit:** both housing openings covered → fully sealed. **Exit:**
exterior covered → no daylight enters.

**Access.** The whole **~Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm -->mm bore** is clear standing
space and the 80° opening gives a **~<!-- BEGIN fact:lt_passage_mm -->483<!-- END fact:lt_passage_mm -->mm passage** (sideways entry). The Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm --> bore
meets the §2 standing-space intent; the opening itself is tighter than the nominal
≥700mm, which is accepted for occasional single-operator field use. Emergency egress remains the
whole panel swinging open.

See **Sheet 5** of the hinged-panel drawings (enter / transit / exit verification)
and [Hinged Panel Report](hinged-panel-report.md) §3.3 / §3.6.

---

## 6. Comparison Summary

| | Regal Arkay two-way | **Custom (selected)** |
|---|---|---|
| Clear opening | For 28in or 36in wall openings | **Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm -->mm bore / ~<!-- BEGIN fact:lt_passage_mm -->483<!-- END fact:lt_passage_mm -->mm passage** |
| Mounting | Framed opening in a fixed wall | **Hangs from the panel's cage, swings with the panel** |
| Weather | Interior product | **Foam end seals + silicone bead** |
| Transport | Static installation | **Sealed bearings, drum pinned for the move** |
| Supply | Most sizes no longer listed | **Local plastics shop, 2–3 weeks** |
| Cost (USD) | Not listed | **<!-- BEGIN costing:hp-housing-low -->$3,384<!-- END costing:hp-housing-low -->–<!-- BEGIN costing:hp-housing-high -->$4,220<!-- END costing:hp-housing-high -->** |

Custom fabrication is the only option that fits the swinging panel and survives transport.

---

## 7. Integration Notes

- The drum is installed into the hinged panel before the panel is hung. The panel and drum together ([Hinged Panel Report §2.4](hinged-panel-report.md), [Weight Distribution §3.2](weight-distribution-report.md)) are beyond a two-person lift, so hanging needs an engine crane or gantry hoist. The pivot post and its bearings are installed separately.
- The lower bearing collar bolts to the bottom mount plate with 8 × M10 and the upper bearing ring to the top mount plate with 6 × M10 (§4.2). Both come apart with standard hex keys for maintenance.
- The drum turns freely in both directions. The exterior face has no handle: the operator pushes the bare drum wall to enter. The interior pull handle (§4.4) pulls the drum closed and gives a brace on exit; it mounts on a stile between the caps, so no fastener passes through the drum wall.
- The red safelight (Circuit D, [Electrical Report](electrical-report.md)) lights the drum interior during loading.
- **Egress.** The two panel cam latches (McMaster 1619A74) are on the interior face at the opening edge. If the drum jams, an operator inside releases them and swings the whole panel open ([Hinged Panel Report §4](hinged-panel-report.md)).
- **Transport.** The panel and drum swing ~56° about the pivot post with the drum pinned against rotation; the parts in the swing path come out first ([Hinged Panel Report §4–5](hinged-panel-report.md); steps in [Operating Manual §5.5](operating-manual.md)).

---

## 8. Fabrication Blueprints

These sheets are the fabrication source of record for the revolving assembly: a plastics and metal shop
builds the housing, drum, end caps, bearing hubs, seals and support cage from them. Every dimension is
driven from `tbs_constants.py`; the sheets, not this text, carry the exact geometry and fastener patterns.

**Sheet 1 — General Arrangement.** Vertical section on the drum axis: housing, drum, bearings, stub shafts, caps, pull handle and the cage envelope, keyed to the assembly BOM.

![TBS-001 Light-Trap — Sheet 1: General Arrangement](assets/lighttrap-sheet1.png)

**Sheet 2 — Housing cut sheet.** The fixed housing developed flat: two 100° arc panels, the axle-beam notch in each, the H-mullion edges and the sill/header band pieces.

![TBS-001 Light-Trap — Sheet 2: Housing Cylinder Cut Sheet](assets/lighttrap-sheet2.png)

**Sheet 3 — Drum shell cut sheet.** The C-shell as a developed flat pattern (single 80° opening), the plastics shop's cutting and rolling template, with the rivet line for the jamb-edge Al U-channels.

![TBS-001 Light-Trap — Sheet 3: Drum — Cut](assets/lighttrap-sheet3.png)

**Sheet 4 — Drum shell-to-cap joint.** The rolled rim-angle lip, the stainless blind-rivet pattern and the DP8010 bond that makes the joint light-tight; the inset shows the brush-holder mount.

![TBS-001 Light-Trap — Sheet 4: Drum — Secure](assets/lighttrap-sheet4.png)

**Sheet 5 — Bearing hub and stub shaft (assembly).** How the parts stack at the top and bottom bearings, and how each race is retained axially (§4.2).

![TBS-001 Light-Trap — Sheet 5: Bearing Hub & Stub-Shaft — Assembly](assets/lighttrap-sheet5.png)

**Sheet 6 — Machined components.** Single-part drawings of the end cap, the upper Al bearing ring, the lower steel collar and the stub shaft with its flange: fits, bolt patterns and materials.

![TBS-001 Light-Trap — Sheet 6: Machined Components — Bearing Seats & Stub-Shaft](assets/lighttrap-sheet6.png)

**Sheet 7 — Seals and light-path verification.** The brush strips and foam end seals, the enter / transit / exit proof that no light path exists at any rotation, and the strip-count study: the brushes seal the running gap around its circumference, the foam bands seal its ends.

![TBS-001 Light-Trap — Sheet 7: Seals & Light-Path Verification](assets/lighttrap-sheet7.png)

**Sheet 8 — Support frame general arrangement.** The welded steel cage that carries the bearings and the housing, with the axle beams and the four Al support strips across the openings.

![TBS-001 Light-Trap — Sheet 8: Support Frame General Arrangement](assets/lighttrap-sheet8.png)

**Sheet 9 — Housing-to-frame attachment.** The housing skin riveted directly to the top and bottom frame beams, and Detail B: the H-mullion that caps each opening edge and ties to the support strips.

![TBS-001 Light-Trap — Sheet 9: Housing → Frame Attachment](assets/lighttrap-sheet9.png)

**Sheet 10 — Combined top-end assembly.** A half-section showing the rotating shell-to-cap joint and the fixed housing-to-frame joint nested at one level, with the upper bearing and the running gap between them.

![TBS-001 Light-Trap — Sheet 10: Combined Top-End Assembly](assets/lighttrap-sheet10.png)

**Sheet 11 — Pull-handle mount.** The stile's tapped end plugs, grub screws and cap bolts (View A), and the handle on the stile (View B): the pull load goes into the caps, not the HDPE wall.

![TBS-001 Light-Trap — Sheet 11: Pull-Handle Mount](assets/lighttrap-sheet11.png)

**Sheet 12 — Top-end seal detail.** The end seal from Sheet 7 drawn large and schematic (the gap is exaggerated): the foam band on the housing bore, compressed by the drum, closes the end of the running gap.

![TBS-001 Light-Trap — Sheet 12: Top-End Seal Detail (enlarged)](assets/lighttrap-sheet12.png)

---

## 9. Source References

1. [Regal Arkay revolving darkroom door, two-way, 28in (Adorama)](https://www.adorama.com/dkd2w28.html) and [36in](https://www.adorama.com/dkd2w36.html) — the commercial option in §3.1.
2. [SKF 6215-2RS1 datasheet](https://www.skf.com/group/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6215-2RS1) — sealed deep-groove ball bearing: dimensions, load ratings, temperature range.
3. [Hinged Panel Report](hinged-panel-report.md) — Panel construction, pivot, latch, and swing-mechanism specification.
4. [Equipment Layout Report](equipment-layout-report.md) — Panel transport mode and swing clearance analysis.
5. [Electrical Report](electrical-report.md) — Circuit D safelight specification for drum interior.
6. [3M Scotch-Weld DP8010 datasheet](https://www.3m.com/3M/en_US/p/d/b40071180/) — Structural acrylic adhesive for low-surface-energy plastics (HDPE), used for the shell-to-cap bond and the brush-holder bond.
