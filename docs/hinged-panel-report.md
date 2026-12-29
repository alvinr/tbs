<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Hinged Light-Trap Panel

<!-- brochure:skip -->
**Interactive 3D model** — the revolving light-trap drum, hinged stepped panel, Ø89 swing pivot, fixed door frame, and Fan B. Drag to orbit, scroll to zoom. **Animate** under *Panel Swing* plays the change to transport mode step by step.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 light trap, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=lighttrap&amp;scene=Overview&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=lighttrap&amp;scene=Overview" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

TBS-001 requires a light-tight seal at the cargo door end of the container that
simultaneously allows personnel access during operation without admitting daylight.
The hinged light-trap panel fills both roles: it seals the full cargo door opening as a rigid structural panel, and incorporates a revolving drum
light trap that permits operators to enter and exit the darkened interior at any
time without opening the panel or breaking the light seal. For emergency egress, or to load and unload equipment, the whole panel unlatches from the inside and swings open.

The body of the report covers what the panel and light lock are and why; the shop drawings for every fabricated part are in [Appendix A](#appendix-a-fabrication-drawings).

**Sheet 1 — Front Elevation: Panel Dimensions, Drum, Hinges, Latches (exterior view; interior-face hardware dashed)**

![TBS-001 Hinged Panel — Sheet 1: Front Elevation](assets/hingepanel-sheet1.png)

**Design goals:**

- 100% light exclusion — no straight-line optical path from exterior to interior
- Single-operator personnel access at any time during exposure
- Inward swing (into the container, about the Ø89 pivot) for full-width loading access (IBC totes, equipment) — the panel opens inward only; a frame stop takes the outward direction
- ~<!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° transport swing about the Ø89 pivot post — carries the B2 punch-out bay inboard of the ISO container doors (clears the closed doors' inner face by +<!-- BEGIN fact:swung_door_clearance_mm -->114<!-- END fact:swung_door_clearance_mm -->mm) + hardware
- Emergency egress operable from inside without tools
- Weatherproof for outdoor field deployment (seals against splash and rain)
- Single-person mode conversion (~10 minutes)

---

## 2. Panel Construction

### 2.1 Stepped Profile

The panel has three thickness zones to accommodate the revolving drum in the center
while keeping the corners flush with the container walls.

**Sheet 2 — Plan Cross-Section: Housed Revolving Door — Housing, Drum & Light-Tight Geometry**

![TBS-001 Hinged Panel — Sheet 2: Plan Cross-Section](assets/hingepanel-sheet2.png)

| Zone | Width (mm) | Thickness (mm) | Construction |
|------|-----------|----------------|--------------|
| Near corner | 653 | 62 (fixed box 40) | Fixed left box (Yd 0–173.6, does not swing): 4mm welded steel tube + 12mm ply, 40mm deep. Swinging bay: 2×2×0.120in steel frame with 1/8" HDPE skins floating in bonded 9001K936 channels off both faces, a 1"×1"×⅛" Al angle rib on each, 62mm skin to skin; below 1,225mm the bay is the bare **18mm-ply Fan-B mount band** |
| Center | 1,056 | 120 | 1/8" HDPE skin + 2×2×0.120in steel SHS frame + 1/8" HDPE skin |
| Far corner | 653 | 62 | 2×2×0.120in steel frame with 1/8" HDPE skins floating in bonded 9001K936 channels off both faces, a 1"×1"×⅛" Al angle rib on each, 62mm skin to skin |

The step between the corner and center zones houses the light-trap housing; the corner
zones are flush-faced panels that seal against the fixed door frame.

### 2.2 Frame

| Parameter | Value |
|-----------|-------|
| Frame material | 2×2×0.120in (50.8 × 3.05mm) steel SHS |
| Outer dimensions | <!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm wide. The panel is **not** floor-to-ceiling: the center zone runs Z<!-- BEGIN fact:hp_floor_gap_center_mm -->217<!-- END fact:hp_floor_gap_center_mm -->–<!-- BEGIN fact:hp_panel_top_mm -->2,300<!-- END fact:hp_panel_top_mm -->mm and the stepped corner zones Z<!-- BEGIN fact:hp_floor_gap_corner_mm -->282<!-- END fact:hp_floor_gap_corner_mm -->–<!-- BEGIN fact:hp_panel_top_mm -->2,300<!-- END fact:hp_panel_top_mm -->mm (the pivot-edge vertical and both fixed boxes stop at Z2,290mm, under the container's corner castings), in a room <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm high. The floor gap is closed by the pull-out apron and the top by the EPDM on the door frame's header plate (§6) |
| Frame members | Free-edge stile + pivot-edge vertical, a **top rail** between them (2×1×0.120in RHS standing on edge — 50.8mm tall × 25.4mm deep, exterior face flush, so the transport swing clears the left film-rail joint; it carries only the skins and ties the frame — no hinge or stay load — and the center jambs cut its free span to ~1,000mm; I ≈ 134,000mm⁴ vertical, 43,000mm⁴ lateral), two **center-zone jambs** (each butted and welded to a drum-cage back post's outboard face, so cage + frame are one weldment; both jambs and both back posts end at Z140 with a 1/8in cap welded over the open foot), and corner-zone bottom rails + top beams. The drum **header** and **sill** are the cage's own back top and bottom rails. Member schedule on Sheet 8 |
| Skin (each face) | **1/8" HDPE plastic sheet** (same material as the drum/housing), set in U-channels — black-pigmented, light-tight, moisture/chemical-proof. **Exception:** an 18mm exterior-grade plywood band on the Fan B corner (bottom up to 1,225mm) for rigid fan/duct mounting + screw retention |
| Interior finish | Black-pigmented sheet (HDPE) + flat-black touch-in — optically dead at visible wavelengths |
| Frame joints | Welded; the top rail butts between the verticals and the jambs butt under it |
| Steel finish | Painted, not powder-coated: Rust-Oleum Stops Rust Clean Metal Primer + 7776502 flat-black enamel after welding. The W5 stitch gaps are filled with Sikaflex-1a before priming, which a powder cure would destroy; the door frame and pivot are cut, match-drilled and fitted on site, so they are painted too |
| Panel weight (full panel: skins + Ø800 housing + B2 bay, excl. drum) | ~139 kg (first-principles: 96 kg framed skins + 22 kg housing + 21 kg B2 bay). See §2.4 for the movable breakdown |

The frame weldment is drawn on Sheets 8–9 and the plywood-band attachment on Sheet 13 ([Appendix A](#appendix-a-fabrication-drawings)).

### 2.3 Perimeter Seals

A closed-cell EPDM compression gasket, 1-1/2 × 3/4in (38.1 × 19.05mm, McMaster 8694K97), runs on the panel's exterior
face and compresses to a 15mm closed gap (21%) against the 2in seal-landing face of the fixed door frame
(2 × 1 × 0.120in RHS) when the two opening-edge cam latches engage. It seals all four edges:

- **Vertical edges:** on the frame stiles (§6, path #1).
- **Top edge:** on the frame's header plate, which hangs from the container's door header down past the panel top
  (§6, path #4).
- **Bottom edge:** on the pull-out corner apron, EPDM at every joint (§6, path #3).

The panel swings away from the landings (+X), so the strips lift straight off. Within about 250mm of the pivot,
the top strip slides sideways about 3mm per degree before it clears its compression.

The light trap's housing needs no gasket to the panel: it is riveted to it over a sealant bead and swings with it
(§6, path #5).

### 2.4 Movable-Panel Weight Breakdown

The transport scheme swings the panel + drum ~<!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° about the vertical Ø89 pivot, so
the **movable assembly** is everything that rotates about that pivot. The breakdown
below is first-principles from the geometry constants (reproducible via
`src/generators/generate_movable_panel_weight.py`); it isolates the swing zone
 and deducts the personnel opening from the center skins, so it
is slightly lower than the whole-panel figure carried in the
[Weight Distribution Report §3.2](weight-distribution-report.md).

<!-- BEGIN movable:table -->
| Group | Component | Construction | kg |
|-------|-----------|-------------|---:|
| **A · Skins + frame** | Fan ply band (18mm) | Fan B corner, 0.415m × 0.89m, set into the bay | 4.0 |
|  | HDPE corner skins (1/8") | near above band + far, 2 faces | 12.3 |
|  | Corner Al stiffener ribs | 1×1×1/8in 6061 angle, 4 vertical, 5.61m | 2.3 |
|  | Center RHS frame | 2×2×0.120in SHS, 11.1m total | 50.8 |
|  | Pivot-stile end plates (2) | 44.7mm square, 1/4in steel | 0.2 |
|  | HDPE center skins (1/8") | 2×1/8" HDPE + the slot strip, personnel opening deducted | 8.8 |
| | **A subtotal** | | **78.4** |
| **B · Housing** | HDPE housing shell | Ø800×3/16", two 80° openings | 12.5 |
|  | Steel flange/hub inserts | bolt inserts, isolation | 6.0 |
| | **B subtotal** | | **18.5** |
| **C · Drum** | HDPE C-shell | Ø758×1/8", one 80° opening | 10.6 |
|  | Al end caps (2) | Ø749×8mm 6061-T6 (bolted hubs) | 18.9 |
|  | Rim-angle arcs (2) | 25.4×25.4×3.175 rolled R374, 6061-T6 Al, 2 × 136° segments | 1.5 |
|  | Steel stub shafts (2) | Ø75×30 | 2.1 |
|  | SKF 6215 bearings (2) | sealed deep-groove | 2.6 |
|  | HDPE edge stiffeners (2) | ~0.30 kg/m | 1.1 |
|  | Grab rail + misc | interior pull rail, fasteners | 4.0 |
| | **C subtotal** | | **40.7** |
| **D · Bay** | Punch-out bay walls | 1/8" HDPE, 6.39m² (0.89m deep) | 19.3 |
| **E · Cage** | Cage posts + rails + top axle beam | 2×2×0.120in steel SHS, 16.9m | 77.5 |
|  | Bottom axle beam | 2×1-1/2×0.120in steel RHS, 0.96m | 3.8 |
|  | Bearing mount plates (2) | Ø240×12.7 steel | 9.0 |
| | **E subtotal** | | **90.3** |
| **F · Seals** | Perimeter EPDM gasket | 38.1 × 19.05mm, 9.0m | 0.9 |
|  | Drum wipers + felt/brush | top/bottom + opening edges | 2.0 |
| | **F subtotal** | | **2.9** |
| **G · Latches** | Cam latches (2) | ~0.5 kg each | 1.0 |
| **H · Pivot (rotating)** | Thrust + journal bearings | carry leaf at pivot | 8.0 |
|  | Pivot collar / hub | clamps to leaf | 5.0 |
| | **H subtotal** | | **13.0** |
| | **MOVABLE TOTAL (carried-rotating)** | | **≈264** |
| | *+ transport-only locks (stays + 4 saddles)* | engaged only when swung | +6 |

**By material:** steel 190 kg (72%), HDPE 65 kg (24%), plywood 4 kg (2%), EPDM/other 3 kg (1%), aluminum 2 kg (1%).

**Pivot loads.** The movable mass sits 1.14m from the swing axis (mass-weighted plan centroid), so it puts **3.0 kN·m** on the pivot post against the 3.6 kN·m the post is sized for, and **264 kg** on the thrust bearing against its 330 kg design load (§5.5). The hub reacts that moment through its two bushings as a 1.7 kN force pair. The post is fixed at its floor plate and pinned at the roof bracket (§5.5): standing, each end takes 1.3 kN of shear and the floor moment is negligible.

**Road loads.** Swung and stayed, the panel is checked with the [CTU Code](https://www.imo.org/en/OurWork/Safety/Pages/CTU-Code.aspx) road accelerations, 0.8 g along the container and 0.5 g across it, one at a time with gravity; the stays push or pull as each load needs. The post pulls the roof bracket with up to **2.4 kN** (1.7 kN away from the far wall, 1.7 kN along it), so each of its 3 M10 carries 0.6 kN of tension and 0.6 kN of shear (M10 Gr.8.8 proof load 34.8 kN). The assumed 3mm rail wall is the weak link: it starts to bend at about 9.8 kN (yield line, 4π·Fy·t²/4 with Fy 345 MPa), SF 5.8 with the whole pull on one nut. The floor plate sees up to 2.6 kN of shear and 0.48 kN·m; the moment loads each M12 to 2.7 kN (M12 Gr.8.8 proof load 50.6 kN).
<!-- END movable:table -->

**Free-edge stile joints.** The bottom beam and the top rail join the free-edge stile at its open ends. Braking on the road at 0.8 g with one stay carrying governs both: SF 4.4 at the bottom beam and 2.4 at the top rail, by [CIDECT Design Guide 3](https://res.cloudinary.com/engineering-com/image/upload/v1691093793/tips/CIDECT-Design_Guide_03_Ed02_mhxoam.pdf) (Table 5.1 and eq. 5.15, halved for an open end, 250 MPa). A finite-element limit-load sum of each joint gives at least 9. Swinging the panel and pulling the latches load them less.

**Pivot-edge stile joints.** The far bay's bottom beam joins this stile at its foot and carries most of the leaf there; the top rail joins it at its top. A 1/4in plate is let into each end, 3mm bevel weld all round, ground flush (W8, Sheet 14), so neither joint sits at an open end. Safety factors, by the same rule and by a finite-element limit-load sum that includes the hinge bracket at the foot (250 MPa; the sum is this project's own and nobody has checked it):

| Joint | Load | Rule | Finite-element sum |
|---|---|---|---|
| Bottom beam | Braking on the road, 0.8 g, one stay carrying alone | **1.77** | 3.25 |
| Bottom beam | The same, both stays carrying | 2.12 | not run |
| Bottom beam | Swinging the panel by hand | 2.79 | 4.25 |
| Top rail | Braking on the road, 0.8 g, one stay carrying alone | 2.68 | not run |

The rule gives **1.77 at the foot with one stay carrying alone, below the 2 wanted**; every other case is above 2.

All light-lock plastic — skins, drum, bay, housing — is one weld-compatible HDPE.

**Findings.** The two steel frames dominate: the **drum support cage** (group E) and the
**center RHS frame** that carries it are together about two-thirds of the movable mass.
Because the swing axis is **vertical**, this mass produces **no gravity overturning torque**
about the swing — it sets the pivot-post moment and thrust load above, the handling during
assembly (beyond a two-person lift — an engine crane or gantry hoist is required), and total
container payload.

### 2.5 Skin Material

The skins are black-pigmented 1/8" HDPE: light-tight, moisture- and chemical-proof in the
wet darkroom, and weld-sealed with the same material and process as the drum and housing.
Each corner skin is held by the aluminum U-channels bonded to the frame round its four edges, and floats in
them to absorb HDPE's higher thermal expansion: no fastener joins the skin to the frame. Black
polyester felt tape on each channel's outer leg
([JVCC FELT-065](https://www.findtape.com/JVCC-FELT-065-Polyester-Felt-Tape/p668/), 1.5mm) takes up the play,
so the skin slides but doesn't rattle. One
vertical 1"×1"×⅛" aluminum rib on its centerline keeps it flat. The rib stands on the bottom beam (in the near
corner on the Fan B band and its cleat) and carries the skin's weight through the one round-hole rivet near mid-height; its other
rivets run in 11mm slots, and the rib stops 2mm short of the beam above (Sheet 20). At 30K warmer or colder than
the day they are fitted, the skins still clear the channel webs by 0.8mm, stay at least 1.1mm inside the channels, and move 3.4mm of
the 3.9mm the slots allow. The skins go in on the bench, before the drum bay's: three channels are glued, the rib is stood
in the bay, the skin slides in sideways, and the last channel is glued over its edge (Sheet 20 gives the order). Light reaching the room round the skins' edges is under
0.01% of the image's own brightness, by a ray trace of the channel section in full sun. The one exception is the Fan B corner, which carries an **18mm plywood band** (bottom
up to 1,225mm) for rigid fan/duct mounting and screw retention. The band is bare exterior ply
set into the near corner bay, its exterior face flush with the frame's, on six flat tabs welded
to the stile and jamb. Its openings, pockets and pilot holes are on Sheet 11 and its tabs on
Sheet 13 ([Appendix A](#appendix-a-fabrication-drawings)). The near skins' bottom edge lands on
the band rather than on steel: the exterior channel bonds to the ply face and the interior one to
a cleat along the ply's top edge, both with a toughened epoxy
([West System G/flex 650](https://www.aircraftspruce.com/catalog/cspages/gflex3.php)) in place of DP8010
(Sheet 13 Detail C).

The band's plywood stock and cut nesting are single-sourced on the
[Plywood Cut Sheets](plywood-cut-sheets.md) — it is cut, with the corridor and pinhole-wall
panels, from the shared 18mm exterior sheets rather than a dedicated sheet.

### 2.6 HDPE Surround

The center-zone HDPE surround — the skin that wraps the Ø800 light-trap housing and the
forward B2 punch-out bay — is a 1/8" HDPE box of six pieces: the two
center-zone panel-face skins (carrying the personnel light-lock opening), the two bay
side walls, and the upper and lower floor/roof caps. The four walls are extrusion-welded
at their vertical corners into a box; the caps close its top and bottom. The caps are **plain plates (no
cut-out)**: each sits on the **outside** of the top/bottom frame beams and **blind-rivets to
them**. The Ø800 housing **outer skin** extends to the beam outer faces (see
Light-Trap Sheet 9), and its top/bottom edge **butts the
cap underside**, sealed by a **silicone caulk bead** (no weld, no neoprene). The
surround is fastened to the **drum cage** (2×2×0.120in SHS) by a **lapped, blind-riveted joint**
— the HDPE laps the cage posts/rails (front + side faces) and is set with 1/8" 18-8
stainless blind rivets on a regular pitch (on the roof and floor sheets the first rivet beside each front corner post stands
59mm from the corner, on the rail: the post's end is open), with a DP8010 sealant bead along the lap for
light-tightness. Because the **cage is welded to the panel's center-zone jambs** (one
weldment), riveting to the cage ties the surround to the panel structure — it is not a
floating skin. At each bay wall's **mouth edge** a 1 × 1 × 1/8in aluminum angle is an outside edge trim: the HDPE
lies flat on the front cage post's side face, the angle's upstand laps the skin's outer face, and its
post leg wraps round the post's front face, capping the skin's front edge. The post leg rivets to the
post's front face (6.2mm, McMaster [97525A425](https://www.mcmaster.com/97525A425/)); the upstand rivets through the HDPE and the
post's side wall, 12.7mm in from the mouth, with the longer [97525A435](https://www.mcmaster.com/97525A435/) (9.4mm; Sheets 2 and 6).
The same rivet family is used on the light-trap shell.

The exterior face skin lies on the cage's back posts, between the bay walls and under the roof cap, 1mm clear all round, with
its two top corners notched for the cage's side rails. The interior one lies on the frame between the corner skins' channels, on 42 of
the same rivets over a DP8010 bead: 17 down each center-zone jamb at 120mm and 8 into the cage's back top rail at 118mm (Sheet 6). The
leaf's own top rail stands 25mm behind this skin, so nothing fastens to it. The stack is 6.2mm, inside the rivet's 6.35mm limit.

A **slot strip** closes the 15mm between the corner beams and drum cage below and the leaf's top rail above, from one side stile to
the other. It is three pieces of the same HDPE on the exterior face, cut from the skin offcuts and butted over the two center-zone
jambs, with solid steel behind each 4mm joint. The outer two lap the corner beams; the center one stands on the roof cap. All three
rivet to the top rail and stop just under the top EPDM. The near one is notched in its lower edge round the transport eye on the
beam; the notch stays over the beam, so it lets no light in. The middle hole of each row is round and the rest are slots, so the HDPE can
grow; a black silicone bead behind the strip, along the roof cap and in the joints keeps the light out (Sheets 3 and 6).

The flat patterns and the join sections are Sheets 6–7 ([Appendix A](#appendix-a-fabrication-drawings)).
The housing cut geometry is shared with Light-Trap Sheet 2, so the surround↔housing
interface stays single-sourced.

---

## 3. Housed Revolving-Door Light Lock

The light lock is a **fixed cylindrical housing + single-opening C-shell drum** with no internal fins,
sized for a single operator and light-tight by geometry (§3.5). It is custom-built for the panel; the
commercial comparison is in [Light Trap Selection](light-trap-selection.md).

**Sheet 3 — Drum Vertical Section Elevation (Section A-A): Walking-height orientation confirmation + Details B & C (panel bottom & top light seals)**

![TBS-001 Hinged Panel — Sheet 3: Drum Elevation](assets/hingepanel-sheet3.png)

### 3.1 Housing and Drum

**Light-Trap Sheet 1 — General Arrangement.** Vertical section on the drum axis: housing, drum, bearings, stub shafts, caps, pull handle and the cage envelope, keyed to the assembly BOM.

![TBS-001 Light-Trap — Sheet 1: General Arrangement](assets/lighttrap-sheet1.png)

| Item | Specification |
|------|--------------|
| Fixed housing shell | 5mm (3/16in) UV-HDPE, Ø800mm OD, built as **two 100° arc panels that slide into 4 opening-edge Al H-mullions** ([Eagle SGN-113 H-divider](https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/)) + glued/riveted sill/header band pieces — **no welded seam**. The panels extend to the beam OUTER faces, set in the punch-out bay. The two axle beams cross at 90°/270°, so each panel is notched at its center (Light-Trap Sheet 2) and meets the beams only there; the panels' top and bottom rows **blind-rivet to a rolled steel rivet ring** behind the skin (SS blind rivets @ ~116mm — no bond; see *Housing rivet ring* below and Light-Trap Sheet 9) |
| Housing openings | Two, **80° arc each, 180° apart** (full height) — one facing the exterior, one facing the interior/walkway |
| Rotating drum | 1/8in HDPE C-shell, **Ø<!-- BEGIN fact:lt_drum_od_mm -->758<!-- END fact:lt_drum_od_mm -->mm OD** (~Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm -->mm bore), single **80° opening**, edge-stiffened, rotates inside the housing on a <!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm running gap. The 280° blank is wider than a 48in sheet, so it is cut as two half-blanks joined by an extrusion-welded butt seam at mid-arc, clear of the brush-holder lines, welded flat before rolling (Light-Trap Sheet 3) |
| Internal baffles | **None** — light-tightness is by the fixed-housing geometry (openings <90°, 180° apart; §3.5) |
| Drum/housing height | <!-- BEGIN fact:lt_drum_height_mm -->1,889<!-- END fact:lt_drum_height_mm -->mm drum, bottom-cap underside (<!-- BEGIN fact:lt_drum_z_bot_mm -->228.45<!-- END fact:lt_drum_z_bot_mm -->mm AFF) to top-cap top (<!-- BEGIN fact:lt_drum_cap_top_mm -->2,117<!-- END fact:lt_drum_cap_top_mm -->mm AFF), derived to fit inside the cage (Z140 bottom, Z2,234 top — 15mm under the leaf top rail); <!-- BEGIN fact:lt_drum_clear_height_mm -->1,873<!-- END fact:lt_drum_clear_height_mm -->mm standing clear height between the cap inner faces |
| Mounting | Carried with the panel: the panel bottom rides at the 217mm floor gap and the drum-cage underside clears the walkway posts and tray rim as it swings (§5.3). The operator steps up from the walkway deck into the drum |
| Weight | §2.4 groups B (fixed housing) and C (rotating drum) |
| Top cap | 5/16in (7.94mm) 6061-T651 aluminum disc, bolted stub-shaft hub (Ø116 steel flange, 6×M8 countersunk, nested in the bearing ring 5mm short of the bearing); the HDPE shell laps + SS-rivets + DP8010 to a rolled rim-angle riveted under the cap (gapped where the pull-handle stile meets the cap), and ends flush with the cap face (see Light-Trap Sheet 4) |
| Bottom cap | 5/16in (7.94mm) 6061-T651 aluminum disc, same lap-and-rivet shell joint as the top; carries the plain lower stub on a Ø30 spigot + 4×M8 countersunk into the stub's end face (no flange). Its flex under an operator (~2mm at center for 1kN, simply supported) is the same with or without a flange |
| Stub shafts (×2) | UPPER: Ø75mm steel stub and Ø116 × 15mm flange turned as ONE part from 1045 Ø127 (5in) bar (no weld — the h6 bearing seat stays true; R1 shoulder fillet), the flange bolting to the top cap (6×M8). LOWER: a plain Ø75 1045 shaft with no flange — the lower bearing carries radial load only; carry the drum in the upper + lower SKF 6215 bearings. The upper stub carries the hang (bearing sits above the cap on it, below the top axle beam); the lower is a short locating stub |
| Surface treatment | Interior: black-pigmented sheet + flat-black at welds; exterior: UV-stabilized sheet (no primer) |

**Light-Trap Sheet 10 — Combined top-end assembly.** A half-section showing the rotating shell-to-cap joint and the fixed housing-to-frame joint nested at one level, with the upper bearing and the running gap between them.

![TBS-001 Light-Trap — Sheet 10: Combined Top-End Assembly](assets/lighttrap-sheet10.png)

### 3.2 Bearings and Mounting

| Item | Specification |
|------|--------------|
| Bearings (×2) | [SKF 6215-2RS1](https://www.skf.com/group/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6215-2RS1) (75mm ID, 130mm OD, 25mm wide, sealed, C3 clearance): 68.9 kN basic dynamic, 49 kN static load rating, −40 to +120°C |
| Upper bearing mount | 6061-T6 aluminum top ring, hard-anodized (MIL-A-8625 Type III, ~50µm) to isolate it from the steel, 6 × M10×50 flat heads into the Ø240 × 1/2in steel mount plate welded across the frame top beam (the drum hangs from it); Tef-Gel barrier compound on the ring/plate face and the screws (Light-Trap Sheet 6) |
| Lower bearing mount | Bolted A36 steel floor collar, 8 × M10×45 flat heads into the Ø240 × 1/2in steel mount plate welded across the frame bottom beam (collar bolted, not welded) |
| Axial retention | INNER race: LOWER (floating) shaft — DIN 471 circlip each side. UPPER (located) shaft, which carries the drum's hanging weight — a drum-side DIN 471 circlip + a bolted END-RETAINER PLATE (Ø90×4 steel, central M10×25 hex-head screw into the shaft end) whose rim clamps the inner-race face, so the hang runs through a positive bolted member rather than a single circlip. OUTER race: upper bearing LOCATED (seats on a Ø122 machined shoulder, drum side, + a DIN 472 retaining ring, beam side); lower bearing FLOATING (plain Ø130 H7 bore, outer race free to slide) |

**Light-Trap Sheet 5 — Bearing hub and stub shaft (assembly).** How the parts stack at the top and bottom bearings, and how each race is retained axially.

![TBS-001 Light-Trap — Sheet 5: Bearing Hub & Stub-Shaft — Assembly](assets/lighttrap-sheet5.png)

### 3.3 Seals

| Item | Specification |
|------|--------------|
| Top + bottom end seals | 3/4in (19mm) black EPDM foam band — the panel's [McMaster 8694K97](https://www.mcmaster.com/8694K97/) strip slit to 1-1/4in wide, so the brushes end on it — PSA-bonded round the fixed bore at the drum's top and bottom as a **continuous ring**: the two 100° housing arcs plus an 80° arc across each opening on the sill (bottom) and header (top) band, 8 arcs in all + silicone bead. The rotating drum OD compresses it ~16%, closing the ends of the running gap. The ring also cuts the spaces above the top cap and below the bottom cap off both housing openings: each reaches only the drum bore, round the cap edge where the drum opening passes, and the bore never faces both openings at once (Light-Trap Sheets 7 and 12; part `ll-wiper-seal`) |
| Axle-beam notch penetration (×4) | 3/4in closed-cell EPDM foam (cut from the drum-end seal roll) wrapping each axle beam where it passes through the notched fixed housing skin — the notch leaves <!-- BEGIN fact:lt_beam_notch_gap -->12.1<!-- END fact:lt_beam_notch_gap -->mm each side of the beam, so the foam works at about a third compression — bedded with a DP8010/silicone bead: a **static** beam↔skin light-seal at the 4 penetrations (Light-Trap Sheets 2, 9 and 10; part `ll-beam-notch-seal`) |
| Drum-to-housing running gap | <!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm radial clearance, closed by **4 vertical strip brushes** ([McMaster 74405T126](https://www.mcmaster.com/74405T126/) — 5/16″ metal backing, 0.010″ black nylon, 17.5mm bristle), each in a **center-channel aluminum holder** ([McMaster 8813T426](https://www.mcmaster.com/8813T42-8813T426/), 0.480″ / 12.2mm tall, 1.25″ flange) whose flange is **DP8010-bonded + blind-riveted** (at 120mm) to the rotating drum OD. The two middle holders rivet through the shell onto backup washers, a row through each flange, half a pitch apart. The two end holders sit 16.5mm in from the drum's opening edges, their flanges tucked inside the edge U-channels, so one rivet row goes through channel, flange, HDPE and a 1/16in filler strip together; a second row, midway between those rivets, holds the inner flange to the shell onto backup washers. That puts the brushes 91.7° apart on the drum wall and 85° apart across the opening. The bond is the primary attachment (it spreads the load so nothing pulls through the soft HDPE); the rivets clamp during cure and back it up. The channel hangs into the gap, 3.8mm clear of the bore, and the bristles lay over onto the fixed housing bore. One continuous 8 ft piece per line, its bristles ending on the end-seal bands. Strip count set by the Light-Trap Sheet 7 light-path study (both spacings are under the 100° housing material arc, so a strip always seals each arc between the openings at every rotation) — see Light-Trap Sheets 3, 4 and 7 |
| Housing-to-panel gap (top/bottom caps) | The floor/roof caps are plain plates riveted to the outside of the top/bottom frame beams; the housing outer skin extends to the beam outer faces and its edge butts the cap underside, closed by a silicone caulk bead (Sheet 7 Detail A) |
| Weather | Sealed against splash and rain |

**Light-Trap Sheet 12 — Top-end seal detail.** The end seal from Sheet 7 drawn large and schematic (the gap is exaggerated): the foam band on the housing bore, compressed by the drum, closes the end of the running gap.

![TBS-001 Light-Trap — Sheet 12: Top-End Seal Detail (enlarged)](assets/lighttrap-sheet12.png)

**Light-Trap Sheet 13 — Cut list.** Every stock member of the light trap: cage posts and rails, axle beams, mount plates, rivet-ring segments, H-mullions and their ties, opening-edge channels and rim angles.

![TBS-001 Light-Trap — Sheet 13: Cut List](assets/lighttrap-sheet13.png)

**Light-Trap Sheet 14 — Small parts.** Handle stile, end plugs, receiver block, end-retainer plate, mullion tie, L-clip, jamb-edge channel and filler strip, each with its holes.

![TBS-001 Light-Trap — Sheet 14: Small Parts (fabrication)](assets/lighttrap-sheet14.png)

### 3.4 Drum Hardware

| Item | Specification |
|------|--------------|
| Entry handle | Off-the-shelf round pull handle ([McMaster 1871A65](https://www.mcmaster.com/1871A65/): a bent Ø0.5″ rod with a flat end tab each end, 12.13″ between the outer holes, 2.06″ high), interior face only, at 900mm height — **screwed through its two end tabs** (2× 1/4″-20 × 3/4″ screws per tab into **1/4″-20 rivet-nuts** set in the hollow RHS wall — a blind insert gives full thread engagement and can't strip the thin wall) to a steel **stile that spans and bolts to the two Al caps**. The stile is a 1.500 × 1.500 × 0.120in mild-steel RHS, primed and painted flat black (an open tube), so each end is fitted with a **solid tapped steel plug**, locked in the tube by **2× M6 flat-tip set screws** through the wall (anti-rotation); a single **M10×50 countersunk screw** is then driven from the cap's outside face (wrench-accessible), through the cap into the blind-tapped plug — sealed with DP8010 for light-tightness. The pull load lands in the structural caps (not the thin HDPE wall) via handle → tube → set screws → plug → cap screw → cap. No welds. Mount + plug detail on Light-Trap Sheet 11 |
| Seat screws | 6 × M10×50 (upper ring) + 8 × M10×45 (lower collar) ISO 10642 hex-drive flat heads, class 10.9 black-oxide alloy steel — head flush in the drum-side face (Ø11 clearance, 90° countersink Ø20.5 × 4.75mm deep), 11.35 / 12.35mm of thread in the tapped Ø240 × 1/2in (12.7mm) steel mount plates welded across the axle beams, tips inside the plate (Light-Trap Sheets 5 and 6) |
| Lap-joint fasteners | **Shell→cap** (rotating drum): rolled 25×25×3 6061-T6 Al rim-angle + **1/8" (Ø3.18mm) 18-8 SS blind rivets** @ ~60mm (drill Ø3.3 / #30) + 3M DP8010 structural bond (light-tight lap), stack 7.7mm with the adhesive bead → [McMaster 97525A430](https://www.mcmaster.com/97525A430/), which also rivets the panels into the housing H-mullions (7.6mm); the rim angle's flat leg → cap (11.1mm), the drum opening-edge channels and the H-mullion end clips take the long-grip [McMaster 97525A440](https://www.mcmaster.com/97525A440/). **Housing→frame**: the skin's top and bottom rows rivet to the rolled steel rivet ring (row below) — SS blind rivets @ ~116mm (no bond), grip 8.2mm (5mm HDPE + 1/8in ring leg, inside the 0.313–0.375in range of [McMaster 97525A435](https://www.mcmaster.com/97525A435/)); light-tightness is carried by the drum + running-gap wipers, so the skin edge is a structural fix, not a light seal. |
| Housing rivet ring | **1×1×1/8in A36 steel angle, rolled leg-in** so its heel sits on the housing bore, in four segments — one behind each 100° arc at the top and at the bottom, the ends stopping just short of the H-mullion flanges. The top segments hang under the top axle beam, the bottom segments sit on the bottom beam, and each is fillet-welded to its beam at mid-arc; the skin rivets through its upright leg. It sits above the drum's top cap and below its bottom cap, clear of the rotating drum and the running-gap seals, and stays inside the housing arcs, clear of both openings. Section, plan and dimensions on Light-Trap Sheet 9; rivet rows on the Sheet 2 cut sheet |
| Opening-edge H-mullions + ties | The housing's 4 opening edges are **Al H-mullions** ([Eagle SGN-113 H-divider](https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/)) — the two arc panels slide into one slot, the sill/header bands into the other (no welded seam); riveted right through both flanges + HDPE. (The **drum**'s 2 opening edges are finished with a riveted 6063-T5 Al U-channel, which also holds the end brush holders: Light-Trap Sheet 3.) Each mullion end is held by a short **Al angle tie** (1×1×1/8in, 8 in all) that lies on the nearest cage rail, on top of the bottom rails and under the top ones, and reaches in to the mullion: rivets into the rail, one M8 through an L-clip on the mullion. A push on an opening edge goes through the tie straight into the welded cage instead of through the plastic skin (Light-Trap Sheet 8, and Sheet 9 Detail C). |
| Drum lock | The drum is locked against rotation for every panel swing (the transport move and the overnight close-up) by a retractable spring plunger ([McMaster 97158A120](https://www.mcmaster.com/97158A120/): Ø8 pin, 8mm travel, Ø35 knob, 12mm M16×1.5 thread) screwed through the tapped **bottom cap**, its integral collar seated on the cap top and bedded in DP8010. It sits on the axle-beam line, 90° off the opening centerline. Twisted out of its rest notch, the pin drops 5mm into a **receiver block** (1 × 1-1/2in 1018 bar, [McMaster 8910K838](https://www.mcmaster.com/8910K838/)) fillet-welded on the bottom axle beam. There is one block each side of the hub, so the drum locks with its opening facing the walkway (the lock pose) or the exterior. In the rest notch the retracted pin clears the block by 3mm and the drum turns freely; the knob stands 63mm above the drum floor, near the wall. The plunger is captive, so there is no loose pin to lose, and a plunger left engaged stops the drum at once. The design torque, three times the swing-stop case for the drum's 3.5 kg·m unbalance, puts ~380 N on the pin: ~8 MPa shear, ~10 MPa bearing in the block. The sealed body adds no light path: the space under the cap reaches only the drum bore (round the cap edge), since the foam end-seal ring shuts it off both openings. Detail L on Light-Trap Sheet 8; the tapped hole is on Sheet 6. |

### 3.5 Light Path and Access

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
meets the standing-space requirement ([Light Trap Selection §2](light-trap-selection.md)); the opening itself is tighter than the nominal
≥700mm, which is accepted for occasional single-operator field use. Emergency egress remains the
whole panel swinging open.

**Light-Trap Sheet 7 — Seals and light-path verification.** The brush strips and foam end seals, the enter / transit / exit proof that no light path exists at any rotation, the strip-count study, and a plan of the foam end-seal ring: the brushes seal the running gap around its circumference, the foam rings seal its ends and the spaces beyond the caps.

![TBS-001 Light-Trap — Sheet 7: Seals & Light-Path Verification](assets/lighttrap-sheet7.png)

---

## 4. Hinges and Latches

### 4.1 Hinges

| Parameter | Value |
|-----------|-------|
| Type | Vertical **Ø89 pivot post (3.500in OD × 0.250in wall welded tube)** (shared with the film plane's far-left rail ends) on a thrust bearing + top/bottom hub bushings (§5.5) — **STRUCTURAL SIGN-OFF REQUIRED** |
| Quantity | 1 post (carries the full bay + housing + drum swing cantilever, ~3.6 kN·m, SF ≈ 3.1 against a 355 MPa yield) |
| Position | Far-left panel edge |
| Mounting | Post bolted to the floor sub-plate and, through a roof bracket, to the container's top side rail (§5.5); the swinging frame rotates on the hub (vertical axis ⇒ balanced at any angle, no gravity torque) |
| Swing | ~<!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° inboard to the transport position (locked by the top + bottom wall stays); swings clear of the door plane for personnel/equipment access |

Because the pivot axis is **vertical**, the assembly is balanced at any swing angle — no
gravity torque and no free-edge sag, so no swing-support caster is needed. The **pivot post
and its bearing + weld pattern require a structural engineer's sign-off** before fabrication.

### 4.2 Cam Latches

| Parameter | Value |
|-----------|-------|
| Model | McMaster 1619A74 lift-and-turn cam latch |
| Quantity | 2 (both on the opening/free edge — top + bottom) |
| Positions | 30mm onto the fixed strip from the swing cut (Yd 150); 500mm and 1,900mm from floor, for standing operation (the pivot edge is hinged and needs no latch — a frame stop takes the outward direction) |
| Mounting | Through a 6mm steel **bridge tab** welded via a stand-off bar to the leaf's free-edge stile; the tab reaches back over the cut onto the fixed left box (a closed 28 × 180 × 4mm welded plate tube that seals on the perimeter EPDM against the door-frame stile). The cam bears on a 4mm strike doubler behind the box's interior wall and draws the leaf outward onto its stop; released, it turns up into an 18 × 52mm vertical slot so the leaf swings clear (Sheet 12 Detail A) |
| Mounting face | **Interior** — deliberate safety design for emergency egress |
| Seal compression | Compresses EPDM perimeter gasket against fixed door frame |

**Emergency egress:** If the revolving drum jams and prevents normal egress, an
operator inside the container can release both interior-mounted cam latches
independently and push the panel open **inward** — it swings into the container about
the Ø89 pivot, clearing the door plane so the operator can step out. (The panel opens
**inward only**; a stop on the fixed frame takes the outward direction.)

### 4.3 Interior Pull Handle

A grab/pull handle is **screwed to the panel's steel frame on the interior face** — the
**near center-zone jamb** beside the drum aperture, at waist height — so a single operator can grip it and
swing the heavy panel (movable mass, §2.4) open from **inside** the container,
both for the emergency-egress swing (§4.2) and to initiate the transport rotation (§5). It
bolts to the steel frame, not the HDPE skin. This is the **panel-swing** handle — distinct
from the drum-rotation pull handle inside the revolving light lock (§3.4); the two handles serve different
mechanisms and are drawn on their own blueprints.

| Parameter | Value |
|-----------|-------|
| Type | McMaster 1871A65 round pull handle (bent Ø0.5″ rod, flat end tabs, 2.06″ high) — the **same off-the-shelf part as the interior drum handle** |
| Mounting | 4× M6 × 20 hex screws, 2 through each end tab, into **M6 twist-resistant rivet nuts** (Ø10 drill) set in the interior wall of the 2×2×0.120in SHS center-zone jamb — the swing load reacts into the **steel** frame, not the HDPE skin (rivnuts because the 3mm tube wall can't be tapped and there is no back-access to a nut) |
| Position | Interior face of the **swinging** panel, on the **near center-zone jamb** (grip at Yd<!-- BEGIN fact:hp_pull_handle_yd_mm -->683<!-- END fact:hp_pull_handle_yd_mm -->). The transport swing pivots on the **far** edge (§5), so this near-of-center jamb keeps the operator's leverage while landing the load on frame steel right beside the drum (rather than the unbacked HDPE skin) |
| Finish | **Matte-black powder-coat** — the interior must stay optically dead (stray-light control for the pinhole), so the handle is not left bare/reflective |

See the [Master Shopping List](master-shopping-list.md?system=panel) for the part; the handle is also shown dashed (hidden) on the
**Sheet 1** exterior elevation. The mounting detail is Sheet 5, and the cam-latch bridge tab and header plate are
Sheet 12 ([Appendix A](#appendix-a-fabrication-drawings)).

### 4.4 Emergency Egress — Path Clearance

The panel is the camera's egress route, and the left end zone it fronts is kept clear at
floor level. No fixed equipment stands in the path, so the open panel yields the **full container-width passage** —
several times any walk-through or emergency-egress minimum. All fixed interior equipment —
the electrical panel, battery, pumps, and water lines — sits inboard of the door-end swing
sweep, so nothing fouls the panel's inward swing or narrows the clear floor (the
[container floor plan](equipment-layout-report.md) carries the positions). The revolving
drum is the normal light-tight entry and exit; if it jams, the whole panel swings inward as
the backup (§4.2).

---

## 5. Rotating Transport System

For transport the entire swinging assembly — the panel center section, the B2
punch-out bay, and the housing + revolving drum — **revolves ~<!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° about a vertical Ø89mm CHS
pivot post** at the far panel edge. The swing carries
the bay's ~890mm exterior overhang from outside the cargo-door plane to inboard of it, so the ISO
doors close.

Two narrow fixed boxes stay at the door plane and do **not** swing: the fixed left box at the
opening edge and the fixed far box past the pivot. The cargo doors close outboard of both.

To let the swinging cage cross the film-plane rail line, the **two left film rails
(top-left + bottom-left) lift out of their drop-in saddles** and the **left walkway + door-end
near-deck section lift out** before the swing; all are re-seated to datum afterward.

### 5.1 Panel Positions

**Sheet 4 — Rotating transport + swing clearance: panel swings <!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° about the pivot (camera vs swung), removable left rails**

![TBS-001 Hinged Panel — Sheet 4: Rotating Transport + Swing Clearance](assets/hingepanel-sheet4.png)

| Position | Bay front-right corner X | Container doors clear? |
|----------|-------------------------|----------------------|
| Operational (0°) | −890mm (bay protrudes ~890mm outside the door plane) | No — the cargo doors stay open during operation |
| Transport (swung <!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->°) | +<!-- BEGIN fact:swung_door_clearance_mm -->114<!-- END fact:swung_door_clearance_mm -->mm to the closed doors' inner face (X−55; the bay corner stops at X+58.6). The nearest fixed part is the door frame's header plate, <!-- BEGIN fact:swung_header_clearance_mm -->78<!-- END fact:swung_header_clearance_mm -->mm from the bay's top corner | Yes — the swept frame is fully inboard of the closed doors and the door frame |

### 5.2 Locking

| State | Method |
|-------|--------|
| Operational (0°) | 2 × interior cam latches (§4, opening edge) compress the EPDM perimeter (all four edges) + cut seals against the door frame and its header plate |
| Transport (swung <!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->°) | Top + bottom **wall stays** — a turnbuckle pinned at one end to a fixed **eye** on the exterior face of the swinging frame's **near bay top / bottom beam** (2×2×0.120in steel SHS) and at the other to an anchor on the near wall. Pinned at both ends, each stay pushes as well as pulls, so either one alone holds the panel both ways. Fitted after the swing, taken off before swing-back. |
| Drum, for every swing | The drum-lock plunger in the bottom cap drops into its receiver block on the bottom axle beam, with the drum opening facing the walkway (§3.4). Engaged before every panel swing — the transport move and the overnight close-up — and released at the next set-up. |

> **The stays land on steel, not the skin.** Both panel eyes weld to the **near bay beams** of the swinging frame, *not* the 1/8" HDPE skin, whose bonded edge channel stops short of the weld, so no skin is cut. They stand at Yd300, inboard along the beams, clear of the fixed left box through the whole swing; the beams are welded steel into the free-edge stile and the drum cage.

The transport lock is drawn on **Sheet 17** — the general arrangement, the stay locations on the panel and the **near-wall anchor** locations on the wall; the **stay eyes** and the anchor plates are dimensioned on Sheet 18 ([Appendix A](#appendix-a-fabrication-drawings)). The wall is a single 1.6mm corrugated sheet, so each bolt crosses a ~28mm hollow; a **crush sleeve** (1-3/8in OD × 1/4in wall DOM steel tube, cut to the measured hollow) fills it so the 225 N·m preload (70.7 kN at 75% of proof load, K = 0.2) clamps plate, sleeve and sheet instead of folding the corrugation. The sleeve runs at 124 MPa (SF 2.02 on 250 MPa mild-steel yield) and bears on the sheet at SF 2.78 (Corten, 345 MPa yield). The 90mm length covers the 55mm grip plus washers, split-lock, nut and two threads, with spare length for corrugation-depth variation. Each stay is a jaw-jaw turnbuckle: a McMaster 2996T533 body (3/4in-10, 12in take-up) with a [3001T514](https://www.mcmaster.com/3001T514/) right-hand jaw at the panel and a [3001T714](https://www.mcmaster.com/3001T714/) left-hand jaw at the wall, screwed in place of its stub studs and locked by jam nuts. Each 5/8in jaw pin passes a Ø17mm eye with a 1/4in spacer washer each side. The stay runs 945mm (37.2in) pin to pin, 0.6° off square to the wall in plan and within 0.2° of level; the jaw-jaw assembly spans 27.2–39.2in, so each jaw keeps 54mm of thread in the body and 50mm of extension is left. The jam nuts matter: the load reverses on the road, and they stop the body working loose. Both ends are modeled in 3D.

**Stay eyes.** All four eyes are the same part, cut from one 12in bar: 3/8in (9.5mm) A36 mild steel, painted with the stays, 72 × 52mm with a 26mm-radius D-end and a Ø17 hole 40mm off the welded face (Sheet 18 Details B and D). Each lies horizontal, so the jaw pin stands vertical and the stay swings free in plan. On the wall the eye welds edge-on to the center of the inside plate with a 6mm E70 fillet all round. On the panel it welds to the exterior face of the beam with a 3mm fillet, the largest the 0.120in (3.05mm) beam wall can take ([AISC 360-16](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary.pdf) §J2.2b). There the stay stands 35° off the eye's axis, and the jaw ears still clear the beam by 16mm.

**What the stays carry.** The design load is a 0.8 g road-transport acceleration ([IMO/ILO/UNECE CTU Code](https://www.imo.org/en/OurWork/Safety/Pages/CTU-Code.aspx), longitudinal road value) on the movable mass at its 1.14m centroid arm ([§2.4](#24-movable-panel-weight-breakdown)), which puts 2.5 kN·m on the pivot. The stays act at a 1.51m arm. The checks give the whole load, 1.6 kN, to **one stay, pushing or pulling**, because two hand-set turnbuckles never share evenly and overnight only the top one is fitted (computed by `door_end_load.py`):

| Part | Check | Safety factor |
|------|-------|---------------|
| Stay in compression | Euler buckling, pinned ends, on the ¾-10 thread root over the full 945mm: 7.0 kN | 4.3 |
| Stay rod | Compression + bending from pin slack and bow | 12 |
| Turnbuckle | 5,200 lb (23 kN) rating ([McMaster 2996T533](https://www.mcmaster.com/2996T533/)) | 14 |
| Panel eye | Bending in its own plane, because the stay meets it at 35° (A36, Fy 250 MPa) | 20 |
| Panel eye weld, 3mm | Axial force, shear and that bending together | 8 |
| Beam wall | Plate on an HSS face, [AISC 360-16](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary.pdf) §K1 (Table K1.2, β = 0; A500 Grade B, Fy 317 MPa) | 6 |
| Wall sheet | One corrugation bending between floor and top rail at the lower anchor, 103 MPa on 345 MPa | 3.4 |

Checked to [AISC 360-16](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary.pdf) §D5 and §J7 with A36 properties (Fy 250 MPa, Fu 400 MPa, [ASTM A36](https://www.astm.org/a0036_a0036m-19.html)), each eye's pin bearing governs at 68 kN (tension rupture 133 kN, shear rupture 144 kN). The proportions meet §D5.2 (23.5mm of plate beyond the hole against 23.3mm required; 52mm wide against 50.9mm), and the bearing allowable (34 kN at Ω = 2.0) exceeds the turnbuckle's rating, so the eye is never the weak link. At the wall, push and pull take the same path: the preloaded plate pair stays clamped either way, and the sleeves carry the force across the hollow.

**Sheet 17 — Transport Lock: general arrangement + stay locations + near-wall anchor locations**

![TBS-001 Hinged Panel — Sheet 17: Transport Lock](assets/hingepanel-sheet17.png)

### 5.3 Floor Gap

The panel bottom rides at a **217mm floor gap** and the drum-cage underside at **Z140**, both
carried by the pivot post on its thrust bearing + hub bushings. The heights are set by the
**transport-swing clearance**: as the panel + drum swing across the container, the cage underside
must clear the tallest fixed obstacle in the swept path — the **left walkway's floor-leg
cantilever posts** (Z115), which stay bolted during the swing and stand taller than the
processing-tray rim (Z70–81 on the sloped floor). The cage clears the posts by **25mm** and the
tray rim by at least 59mm (the bottom axle beam uses a shallower section to win 10mm). The cage
limits (Z140 bottom, Z2,234 top) are the inputs; the drum is derived from them through the two
hub stacks (Light-Trap Sheet 5), which puts the bottom cap at Z<!-- BEGIN fact:lt_drum_z_bot_mm -->228.45<!-- END fact:lt_drum_z_bot_mm --> and leaves <!-- BEGIN fact:lt_drum_clear_height_mm -->1,873<!-- END fact:lt_drum_clear_height_mm -->mm clear between
the cap inner faces, clearing a <!-- BEGIN fact:lt_operator_height_mm -->1,780<!-- END fact:lt_operator_height_mm -->mm operator by <!-- BEGIN fact:lt_operator_headroom_mm -->93.02<!-- END fact:lt_operator_headroom_mm -->mm.

**Why the panel bottom is stepped (corner zones at 282mm).** The 217mm gap above is the *center*
zone, under the drum bay. The near/far **corner zones** of the panel bottom step **up** to **282mm**
(`PANEL_FLOOR_GAP_SIDE`) — a *separate* transport-swing clearance from the drum-cage gap. With the
walkway grate lifted out for transport, the panel corners swing over the **bare wall-cantilever
walkway-bracket legs**, which stand to ~200mm on the near/far side walls; the corner bottom is raised
to clear those legs with margin (≥50mm by design, 82mm as built — the swing is about the vertical
pivot, so any positive clearance over the leg top suffices). The center zone has **no** wall brackets
in its swept path, so it stays at the lower 217mm. The 65mm difference is `PANEL_BOTTOM_STEP`. (This
corner height sets the corner-zone apron height — it is the top of the removable pull-out strips
(Z282) — see §6.)

The swing is about a **vertical** pivot, so the cage underside stays at the same height throughout — this
is what makes the deep Ø800 housing transport-feasible without a slide; a floor-mounted housing
would have fouled the tray. The 217mm floor gap is closed in the operational position by the
**pull-out corner apron** (§6, **Sheet 16**). The clearance is drawn on **Sheet 15**
(transport-swing bottom-clearance section).

**Sheet 15 — Transport-Swing Bottom-Clearance Section (Yd–Z): drum-cage underside vs the fixed floor-leg posts + tray rim, walkway grate lifted out**

![TBS-001 Hinged Panel — Sheet 15: Bottom-Clearance Section](assets/hingepanel-sheet15.png)

The gap would otherwise be a straight light path, so it is closed by the **pull-out corner apron**
(Sheet 16; light path #3 in §6): a **fixed full-width base** (Z8–130, continuous across the door bottom, never moves; it stands on the 8mm left floor-anchor sub-plate, which runs under it from the door frame) plus
two **removable pull-out strips** at the corner zones (near Yd0–649, far Yd1713–2162 — each ends at a
center-zone jamb; Z130–282, 18mm exterior ply). The drum-bay center (jamb to jamb) has no pull-out — the fixed base closes Z8–130 and the
drum's own vertical cage seals the center Z130→217; the 10mm gap between the base top and the cage's bottom rail is closed by a 1in stainless-backed strip brush ([McMaster 74715T207](https://www.mcmaster.com/74715T207/)) in a side-flange aluminum holder ([McMaster 8813T54](https://www.mcmaster.com/8813T54/)) screwed to the base's interior face, its bristles sweeping the rail from jamb to jamb (Sheet 16 Detail G). The sub-plate starts 190mm from the near wall, so a 5/16 × 1in packer bar bedded in black sealant fills the 8mm under that end of the base; sealant alone fills the 5mm at the far end. Each strip locates in a 45° chamfer in the base at
the bottom (ext-low → int-high, so it gravity-seats exterior-down) and butts a ply **lip cleat** — a downstand
under the leaf, screwed up into the leaf's 2×2 bottom beam — at the top (this cleat is batten **B1**; the near one starts at the free-edge stile, and under the fixed left box a fixed cleat of the same section takes over); **1590A13 draw latches** hold the strip —
four per strip: two **bottom** latches on the interior face (one at each strip end) clamp it down onto the chamfer seat, and two **exterior span** latches (one at each strip end) bridge B1 and a second coplanar ply batten **B2**, 54mm tall (added to the strip's exterior face) to clamp the strip up to the leaf/lip — on the door side, so nothing projects into the darkroom and the film-plane beam (which an interior top latch fouled) stays clear (Sheet 16 Details D–F). The apron ply cuts from
the SYP sheets A–D ([Plywood Cut Sheets](plywood-cut-sheets.md)), so it buys no sheet of its own. In
operation the strips are latched in and seal; for the transport swing the draw latches are released and the strips lifted out —
they are simply **absent** while the leaf sweeps (no fold arc), and stow strapped flat inside the container.

**Pivot corner (Yd2162–2362).** No strip fits beside the pivot post, so two plates close it (Sheet 16 Detail H). One swings with the
leaf: 125mm wide on the lip cleat, which runs on to the pivot line, over an EPDM strip that wipes the fixed base, with a black HDPE lap behind its joint to
the strip. The other is fixed past the pivot line, on the base under the far box. EPDM closes the joint between them.

This sidesteps the clearance conflict a fixed apron hits: a fixed apron reaching the seal plane would sit
in the leaf's horizontal sweep and block it, whereas the removable strip is gone during the swing.

### 5.4 Transport Conversion Sequence

The swing carries the drum cage through the **film-plane rail line**, where the film-plane mechanism's
left edge sits, so the **two left film rails (TL + BL) must be struck before the swing**
and re-seated after (the tapered dowels return the film datum). The muslin screen must
be struck regardless — the fragile screen cannot travel mounted. The swing **clears the
door-end floor-leg posts**: the cage underside passes over the post tops (they stay bolted),
so **no floor-leg post is demounted**.

The conversion is a single-person operation. Every part that sits in the swing path is
designed to be removed by hand without tools: the left walkway + door-end near-deck lift out,
the left film rails release from their clamp bars and saddles, and the two pull-out apron
strips release from their draw latches and chamfer seats. Before the swing the drum is turned until its
opening faces the walkway and locked by its bottom-cap plunger (§3.4), and the muslin screen and its demountable brace cage (saddle/thumbscrew portals)
come down because the screen cannot travel mounted. The swing itself is assisted and balanced
about the vertical axis (no gravity torque), and the swung frame clears the closed ISO cargo
doors by +<!-- BEGIN fact:swung_door_clearance_mm -->114<!-- END fact:swung_door_clearance_mm --> mm. The step sequence is in the
[Operating Manual §5.5](operating-manual.md) (to transport) and §1.3 (to operational).

### 5.5 Pivot-Post Assembly

The whole movable assembly swings on a **fixed Ø89 post** (3.500in OD × 0.250in wall welded steel tube —
shared with the film plane's far-left rail ends). Its foot is welded to a 170 × 140mm floor mount plate cut from ¾in (19.05mm) A36 plate,
and a bolted **roof bracket** ties its top to the container. The post axis is only 75mm off the far wall, so the floor plate is
rectangular to stay clear of it. It bolts down with 4× M12×45 Gr.8.8 through the
**left floor-anchor sub-plate** into M12 hex weld nuts (McMaster 93337A700, pilot up in a Ø14.8 hole) welded under its holes; each nut sits in a
Ø24 × 18mm counterbore drilled in the floor ply before the plate is laid, so the bolt engages the full 10mm nut
and its tip stops in the counterbore, clear of the cross-member under the ply (Sheet 18 Detail E). The sub-plate is
 the same self-tapped strongback the five walkway legs use, run on
to the far wall (§5.2 of the [Walkway Report](walkway-report.md#52-floor-anchoring-sub-plate-strongback)),
because the container's cross-member stations aren't standardized. The post is a **structural positioning member** carrying the
~3.6 kN·m swing cantilever (σ ≈ 113 MPa, SF ≈ 3.1 against a 355 MPa yield); the loads at both its ends are in §2.4.

**Roof bracket.** The roof is a thin corrugated sheet that can't take a bolt, so the top of the post is held by the nearest
structure, the far **top side rail**. The rail stands inboard of the wall and leaves no room for a plate at the ceiling, so the
post stops short of it and the bracket reaches up: a ¾in cap bolted down onto the post end (3 × M12×45 into a tapped plug welded in
the tube) carrying a ½in ear that stands against the rail's inner face. Three M10×50 bolts, from the door-frame pack, hold the ear
to blind M10 rivet nuts in the rail, with flat washers as shims (Sheet 18 Detail F). The work is all from inside, with no hot work on the
container and no hole through its skin. The bracket holds the post top in plan only: it carries no weight and stays clear of the
roof sheet, so a flexing roof doesn't load the post.

The rail is **assumed**: a 60 × 60 × 3mm tube, outer face flush with the wall crests, with the roof sheet lying on top. A square
60 × 60mm tube with that arrangement is the section generally used ([US 12,703,564 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12703564),
background and Figs 1–2); the wall thickness and the exact position are not published there. Measure the rail's section, inner face
and underside on the container before the ear is welded to the cap.

**Assembly order.** The hub is a closed tube almost as tall as the post, and the room has no height to lower it over a
standing one. The post, the hub and the leaf frame go into the container as one unit, and the bolted bracket is what makes that possible: the
post's top end is no wider than the post until the unit is standing.

1. In the shop, weld the floor plate and the top plug to the post, and grind the plug flush.
2. Slide on the thrust collar and stand it on three equal spacers, 106mm long, on the floor plate: that sets its underside at Z133. Tack it,
   take the spacers out and weld its underside to the post, 5mm fillet all round. Put no weld on the top, where the bearing sits, and check that
   face square to the post after welding, within 0.1mm across the bearing. Polish the post's two bushing bands after this weld.
3. Slide on the 51118 bearing, then the hub with the leaf frame and drum cage already welded to it.
4. Strap the leaf frame to the post so the hub can't ride up. The leaf top (Z2300) stands 8mm higher than the doorway, so bring the unit in
   foot first with its top leaning out about 10°, on an engine crane or gantry (§2.4), before the door frame goes in. That passes a
   2,292mm header with about 15mm to spare. Stand it up about 300mm inside, then slide it back to the door.
5. Set the unit on the sub-plate, plumb the post and bolt the floor plate.
6. Bolt the bracket to the post, mark the rail through the ear, take the bracket off, drill and set the rivet nuts, then refit and shim it.
7. Swing the leaf in and fit the door frame from outside (§7).

The **moving hub** rides the post and swings with the frame: a **51118 single-direction
thrust bearing** at the base carries the ~330 kg vertical load, and **two iglide J journal
bushings** (JFM-9095-100, top + bottom) take the radial load and the overturning couple. The
hub ties to the panel through **three solid steel hinge brackets**, each saddle-cut to the hub tube and
fillet-welded to it and to the leaf's pivot-edge stile — hub, leaf frame and drum cage are one weldment,
with no bolts through the closed stile (Sheet 14). The hub is a 4-1/2in DOM tube turned to Ø112 and
bored Ø95 at each end for the bushings; it rests through the thrust bearing on a Ø150 × 25mm steel
thrust collar welded to the post (Sheets 10 and 21). The weld, a 5mm fillet all round the collar's underside, is 279mm long on a 3.5mm
throat: the 3.24 kN rests on it at 3.3 MPa, against 145 MPa allowed for an E70 fillet
([AISC 360-16](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary.pdf) Table J2.5, 0.6 × 482 MPa over a safety factor of 2). It ends 90mm above the floor plate's bolt heads. The pivot post,
its bearings, and the frame→hub bracket still require a **structural sign-off** before fab.
The hinge-bracket weldment is Sheet 14 and the floor mount plate and roof bracket Sheet 18 (Detail E: the floor-bolt section, weld nut + ply counterbore; Detail F: the roof bracket) ([Appendix A](#appendix-a-fabrication-drawings)).

**Sheet 10 — Pivot-Post Assembly (section on the swing axis)**

![TBS-001 Hinged Panel — Sheet 10: Pivot-Post Assembly](assets/hingepanel-sheet10.png)

---

## 6. Light Seal Design

The swinging panel seals against the fixed door frame in its operational (closed)
position. Five light ingress paths are sealed:

| # | Light path | Seal method |
|---|-----------|-------------|
| 1 | Panel perimeter (left/right) → door frame | 1-1/2 × 3/4in EPDM gasket (8694K97) on the panel's exterior face down each **vertical** edge, compressed to the 15mm closed gap by the 2 × McMaster 1619A74 lift-and-turn cam latches (opening edge, top + bottom) against the fixed door frame's stiles. Round the outside of the stiles, the 4mm gap to each corner post is sealed full height with black silicone. (The top edge is path #4, the bottom path #3.) |
| 2 | Swing cuts → fixed strips | The swinging center+corners separate from the two FIXED boxes (the left box, Yd0–173.6, and the far box past the pivot, Yd2293–2362) along vertical cuts. Both are the same 4mm welded steel tube, bolted to the door-frame stiles across the EPDM gap; the strips and spacers sit on the stile faces, 15mm in from the side walls. An EPDM **cut seal** runs the full panel height down each cut, compressed by the cam latches when the panel is latched at the door plane. The fixed left box and its ply end 6mm short of the swinging stile, which dips about 3mm toward them in the first degree of swing; the seal bulb spans the gap. At the pivot end the leaf's pivot-edge stile swings away from the far box, so the same 6mm gap holds. (Sheet 3, Detail D.) Behind each box and the apron's ends the side wall folds away; a full-width strip of the same foam stands on edge in each fold, from the floor to the corner casting (Z2,296mm), cut to the measured fold and bedded in black sealant (Sheet 19). |
| 3 | Panel bottom → 217mm floor gap | **Pull-out corner apron** (Sheet 16) — a **fixed full-width base** (Z8–130 on the floor-anchor sub-plate, continuous, never moves) + two **removable pull-out strips** at the corner zones (Z130–282, 18mm ext ply); the drum-bay center has no pull-out (the fixed base + the drum's own vertical cage seal it). Each strip locates in a 45° chamfer in the base and butts a ply **lip cleat B1** (a downstand under the leaf); **1590A13 draw latches** hold it — four per strip: two bottom latches (interior, one at each strip end) span the strip↔base joint (keeper on the fixed base) and draw the strip DOWN onto its chamfer seat, and two exterior **span latches** (one at each strip end) bridge B1 and a second coplanar batten **B2** on the strip's exterior face, drawing it UP to the leaf/lip on the door side (so nothing projects into the darkroom — this clears the film-plane beam that an interior top latch fouled); the chamfer also gravity-seats the strip; released, nothing passes through the strip or lip, so the strip slips out of the chamfer. EPDM at every joint, flat-black interior. **The strips are removable, not fixed** — the panel swings as a pure horizontal rotation about the vertical pivot (the leaf bottom sweeps sideways at the seal plane, it never lifts), so a fixed apron reaching that plane would block the swing; the pull-out strip is simply absent during the swing (no fold arc) and stows strapped inside. Sheet 16 Details A–F. |
| 4 | Panel top → door frame | The panel's EPDM top strip (on the leaf top rail, Z2262–2300) compresses on the **header plate**, a ¼ × 4in bar (Z2261–2362.6, face in the frame's landing plane) that covers the gap below the container's door header. The plate is bedded on the header in black polyurethane sealant (Sikaflex-1a, paintable), ends included, and welded light-tight to the stile tops. It clears the drum cage top (Z2234) by 27mm. (Sheet 3 Detail C, Sheet 12 Detail B.) The plate's two top corners are notched round the container's corner castings. Under each casting a pad of 3/8in closed-cell black foam, 50 × 130mm, runs from the notched plate back over the box and is pressed to 6mm by the box or the pivot-edge vertical, and black sealant fills the 5mm between notch and casting (Sheet 19; confirm the sizes at [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery)). The left box's top strip runs 8mm past the box, so it presses on the leaf's strip across the swing cut. Below the rail, the slot strip (§2.6, Sheet 6) closes the 15mm to the corner beams and the drum cage. |
| 5 | Light-trap housing → panel | No gasket: solid parts close it. The Ø800 housing is riveted to the panel over a sealant bead, its roof cap is closed with a silicone bead, and it swings with the panel, so the joint never opens. The outer seals (paths #1 to #4) close the gap between the panel and the door frame; the drum's own side, end and beam seals close the way through the light trap |

**Seal verification:** All five paths are verified light-tight by a dark-adaptation check
inside the container with all seals engaged, after every mode conversion
([Operating Manual §1.4 and §1.8](operating-manual.md)).

**Sheet 16 — Pull-Out Corner Apron: fixed full-width base + removable corner strips closing the floor gap (Section A + Details D–G: chamfer, leaf lip register, 1590A13 draw latch, apron brush)**

![TBS-001 Hinged Panel — Sheet 16: Pull-Out Corner Apron](assets/hingepanel-sheet16.png)

---

## 7. Fixed Door Frame

A fixed welded door frame stands in the container's cargo doorway and gives the swinging panel its seal faces. It carries no panel
weight: the pivot post does that.

The doorway is smaller than the room behind it. Published 20ft figures are 2,292 × 2,340mm ([OIA container specifications](https://www.oiaglobal.com/wp-content/uploads/2023/02/OIA-Ocean-Container-Specifications-1.pdf))
and 2,280 × 2,340mm ([SeaCube 20' standard](https://seacubecontainers.com/wp-content/uploads/SeaCube_SpecSheet_20_Standard_Dry.pdf)), against a 2,362mm wide, 2,388mm high interior here. A door header hangs about 100mm below the
ceiling and a corner post narrows each side. The frame is drawn for 2,292 × 2,340mm, and the panel, the drum and their
heights don't depend on it: the panel top (Z2300) sits just behind the header.

| Parameter | Value |
|-----------|-------|
| Members | One weldment: a 2,332mm threshold and two stiles in 2 × 1 × 0.120in (50.8 × 25.4 × 3.05mm) steel RHS, the same tube as the leaf top rail, and a ¼ × 4in flat-bar **header plate** across the stile tops (Sheet 19) |
| Position | X−40.4 to −15: one closed EPDM gap (15mm) exterior of the panel (X0), so the 3/4in perimeter EPDM compresses 21% between the frame and the panel's exterior face. Each stile stands 4mm off its corner post, the gap sealed with Sikaflex-1a. The frame clears the closed cargo-door leaves (inner face X−55) by 14.6mm; the leaves' inner face isn't flat (lock rods, keepers, hinges), so set the frame out from the actual door |
| Function | Seal landing for the swinging-panel perimeter EPDM (stiles and header plate) + cut seals |
| Header plate | Hangs below the container's door header, bolted to its inside face by 8 × M10×50 into blind rivet nuts, heads in the room and 17mm above the leaf top. Its room face is flush with the stiles, so the panel's top EPDM lands on it (§6 path #4, Sheet 12 Detail B). Both top corners are notched 114mm long from Z2,290mm up, round the container's corner castings (Sheet 19) |
| Threshold | 6 × #14 × 3½in self-drilling screws (90822A536) down through it into the container's door sill. They hold the foot of both stiles |
| Wall tabs | Two ¼ × 4in tabs, 152mm long, welded to the room face of the fixed left box at the cam-latch heights (Z500, Z1900), each through-bolted to the near side wall with 2 × M12×70 countersunk bolts (McMaster [91263A945](https://www.mcmaster.com/91263A945/)), a crush sleeve per bolt and an outside plate, sealed like every other wall bolt. The heads lie flush in the outside plate, because the cargo door folds back over it |
| Tie bolt | 1 × M10×50 through the header plate into a rivet nut in the fixed left box, at Yd150. It stops the latches twisting the box |
| Fixed boxes | The fixed left box bolts to the near stile across the 15mm EPDM gap: 5 × M8 through the stile and a 15mm spacer sleeve (cut from the 1in DOM sleeve stock, McMaster 7767T236 — the EPDM compression stop) into weld nuts inside the box wall (Sheet 8); the fixed far box bolts to the far stile the same way |
| Cut-seal landings | 2 × vertical EPDM landings (the swing cuts between the swinging panel and the fixed strips) |
| Bottom light seal | **Pull-out corner apron** — fixed full-width base (Z8–130, on the sub-plate) + 2 removable pull-out strips (corner zones, Z130–282) held by 1590A13 draw latches (4 per strip: 2 bottom interior clamping to the chamfer seat + 2 exterior span latches bridging battens B1↔B2, door-side, clamping up to the leaf/lip); removed + stowed inside for transport (see §6 path #3, Sheet 16) |

**What the fixings carry.** Only the cam latches load the frame: they pull the fixed left box into the room, taken as 1 kN per latch (an
assumption: the 1619A74 is hand-turned and has no published rating). Checked by `door_end_load.py`:

- **Tabs.** Each takes its latch's pull straight into the wall sheet, in its own plane. The two M12 clamp with 15 kN of friction, the sheet sees 26 MPa of bearing
  and the tab weld 3 MPa. The bolt line is set at install anywhere from X62 to X162, on whichever corrugation flat is there,
  inner or outer; if the measured wall has none in that band, lengthen the tab. Rivet nuts in the 1.6mm sheet would be strong enough too, but they need an
  inner flat, and those are a whole rib apart.
- **Tie bolt.** The latches pull about 130mm off the wall, which twists the box. The closed box carries that twist to its top, and the tie bolt
  takes it into the header plate as a 2.4 kN pull (147 MPa in the plate).
- **Movement.** The latch strike moves less than 2mm, about half of it wall and box flex and half twist. If the wall tabs gave no help at all it would be 5mm, with the box and
  stile below 30 MPa. The seal gap between box and stile doesn't change, because the spacers set it, and the latch's 10mm of adjustment takes up the rest.
- **Far side.** Nothing pulls on it. The header plate and the sill screws hold its stile top and bottom, and the far box stiffens it: a person leaning on it
  at mid-height (500 N) moves it 5mm at 31 MPa, and it springs back. It needs no wall tie.

**Measure before buying steel, or the container.** None of these is on a published drawing.

- **The header's depth.** Its inside face must stop at least 23mm outboard of the panel plane, or the plate has no room behind the
  panel's seal.
- **The doorway itself,** at several points: the frame leaves only 4mm each side.
- **The corner posts** carry no fixings, so their size and wall don't matter, but they must stop by the panel plane, where the fixed boxes start.
- **The door sill's thickness.** The screw's tip drills 5.3mm at most (4.5mm assumed); pre-drill a thicker sill.

**Order of work.** The plate hangs 39mm lower than the leaf top, so the post, hub and leaf unit (§5.5) goes in before the frame. The frame
then comes in from outside with the leaf swung in: tip its top in under the header, walk the foot onto the sill, and draw the plate
back against the header. It fits through because it is no wider than the doorway anywhere. Drive the sill screws, bolt the two fixed boxes to the stiles, fit the tie bolt, and
last drill the tabs' M12 holes through the side wall on the flat you find there.

---

## 8. Parts List

See the **[Master Shopping List, filtered to this report's systems](master-shopping-list.md?system=panel,lightlock,swing,door)** for the same parts with suppliers, current prices, and click-to-sort/filter.

### Cost Summary

| Assembly | Low estimate | High estimate |
|----------|------------|--------------|
| Panel structure (incl. B2 bay + pull handle) | <!-- BEGIN costing:hp-panel-low -->$2,714<!-- END costing:hp-panel-low --> | <!-- BEGIN costing:hp-panel-high -->$2,733<!-- END costing:hp-panel-high --> |
| Housing + drum (plastic skin) | <!-- BEGIN costing:hp-housing-low -->$4,611<!-- END costing:hp-housing-low --> | <!-- BEGIN costing:hp-housing-high -->$5,268<!-- END costing:hp-housing-high --> |
| Swing pivot hardware | <!-- BEGIN costing:hp-swing-low -->$2,214<!-- END costing:hp-swing-low --> | <!-- BEGIN costing:hp-swing-high -->$2,808<!-- END costing:hp-swing-high --> |
| Fixed door frame | <!-- BEGIN costing:hp-doorframe-low -->$995<!-- END costing:hp-doorframe-low --> | <!-- BEGIN costing:hp-doorframe-high -->$1,300<!-- END costing:hp-doorframe-high --> |
| **Total** | **<!-- BEGIN costing:hp-total-low -->$10,534<!-- END costing:hp-total-low -->** | **<!-- BEGIN costing:hp-total-high -->$12,109<!-- END costing:hp-total-high -->** |

### Light-Lock Raw Material Suppliers (US / SoCal)

| Item | Supplier | Part / Notes |
|------|----------|-------------|
| 5mm (3/16in) UV-HDPE sheet (housing, ~7 m²) + 1/8" HDPE sheet (drum, ~7 m²) | [TAP Plastics](https://www.tapplastics.com/) / Curbell Plastics (SoCal); or Online Metals plastics | Housing = 2 rolled arc panels (H-mullion joints, no weld), one per sheet; drum = two half-blanks extrusion-welded at mid-arc, then rolled |
| 5/16in 6061-T651 aluminum plate (2 caps, Ø749) | [Online Metals](https://www.onlinemetals.com/) / Industrial Metal Supply (SoCal) | Water-jet the cap discs + hub bolt circle |
| 1×1×1/8in 6061-T6 Al angle, 8 ft (rim rings, mullion ties + L-clips, corner-zone ribs: 6 sticks) | [Grainger 2EYP1](https://www.grainger.com/product/2EYP1) / Metal Supermarkets | Roll 2 sticks to R374.5 for the rim rings; store pickup (8 ft is oversize to ship) |
| 1/8" 18-8 SS blind rivets — [97525A430](https://www.mcmaster.com/97525A430/) (shell→cap, H-mullions) + [97525A435](https://www.mcmaster.com/97525A435/) (housing→frame) — + 3M Scotch-Weld DP8010 adhesive | [McMaster-Carr](https://www.mcmaster.com/); [3M DP8010](https://www.3m.com/3M/en_US/p/d/b40071180/) | Shell→cap ~31/cap @ ~60mm; housing→frame ~12/edge @ ~150mm; drill Ø3.3 (#30); DP8010 is the structural bond + light seal for HDPE (low surface energy) |
| SKF 6215-2RS1 bearing (×2) | Bearing World — Anaheim CA; or Applied Industrial Technologies | 75mm ID, sealed, C3 clearance |
| 1045 round bar Ø5in × 6in — both stub shafts | [McMaster-Carr 8924K526](https://www.mcmaster.com/8924K526/) / Metal Supermarkets | One length turns the upper stub + flange and the plain lower stub |
| Running-gap wiper — strip brush (4 lines × 8 ft) + center-channel Al holders (4 × 8 ft) | [McMaster 74405T126](https://www.mcmaster.com/74405T126/) / [McMaster 8813T426](https://www.mcmaster.com/8813T42-8813T426/) | 5/16″ backing, 0.010″ black nylon, 17.5mm bristle; brush slides into the holder, holder DP8010-bonded + riveted (backup washers) to the drum OD; one 8 ft piece per line |
| Drum-end foam seal, 3/4″ × 1″ (~5.0m) | [McMaster 8694K97](https://www.mcmaster.com/8694K97/) | Light-duty blended EPDM, adhesive back; one 25 ft roll slit from 1-1/2″ to 1″ (the 1/2″ offcut feeds the panel's 1/2″ strips) |
| Silicone bead sealant (light-trap seams) | [Maxisil black natural-stone silicone, 10.5 oz (Home Depot RDX1001bl)](https://www.homedepot.com/p/331895623) | Black, UV-stable, neutral-cure |
| Door-frame sealant (stile gaps, header-plate bed) | [Sikaflex-1a black, 10.1 fl oz (McMaster 6937T93)](https://www.mcmaster.com/6937T93/) | One-part polyurethane, paintable, bonds primed steel; the same product as the wall-bolt and W5 seam sealant |
| Round pull handle — 12″ (×1) | [McMaster-Carr 1871A65](https://www.mcmaster.com/1871A65/) | Off-the-shelf bent Ø0.5″ rod, flat end tabs with 2 × 1/4″ holes each (12.13″ outer holes); screws to the stile (interior face only) |
| Matte-black weld touch-in | Rust-Oleum Stops Rust flat black aerosol (SKU 7776830) ×2 (Home Depot / Lowe's) | The HDPE is black-pigmented; only the welds are painted |
| Plastic fabrication (rolling, hot-air / extrusion welding, fitting) | Local plastic shop | Estimate 16–22 hrs labor |

The priced line items are in the Master Shopping List above and the [Project Cost Breakdown](project-cost-breakdown.md) §7.

---

## 9. Maintenance

The panel's wear items are its elastomer seals (the EPDM perimeter gasket and the cut seals at
the swing boundaries, which flex on every mode conversion; the drum strip brushes and foam end seals, and their
silicone bead), the wall-stay turnbuckles and anchors, the cam-latch keepers (adjustable for
clamp force), and the flat-black interior paint. The 51118 pivot thrust bearing is a greased
bearing; the iglide J journal bushings are self-lubricating and run dry (no oil or grease on
the post journal bands); the SKF 6215 drum bearings are sealed for life.
The inspection and service schedule is in the [Operating Manual — Maintenance](operating-manual.md).

---

## 10. Source References

| Item | Source |
|------|--------|
| SKF 6215-2RS1 bearing specification | [SKF Product Catalog](https://www.skf.com/group/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6215-2RS1); ratings per [RS Components 764-3569](https://uk.rs-online.com/web/p/ball-bearings/7643569) — 68.9 kN dynamic (C), 49 kN static, −40 to +120°C, sealed |
| Lift-and-turn cam latch | [McMaster 1619A74](https://www.mcmaster.com/1619A74/) — adjustable lift-and-turn tight-hold cam latch, 150 lbf |
| Turnbuckle + jaw ends (wall stays) | [McMaster-Carr turnbuckles](https://www.mcmaster.com/turnbuckles/) — drop-forged jaw/eye turnbuckles for the transport lock |
| Pivot thrust bearing (51118) | [Motion — SKF 51118](https://www.motion.com/products/sku/00132858) — single-direction thrust ball bearing, Ø90 × 120 × 22mm, static Cₒ ≈190 kN, for the pivot base |
| Pivot journal bushings (JFM-9095-100) | [igus — iglide J JFM-9095-100](https://www.igus.com/iglide-ibh/flange-bearings/product-details/iglide-j-m?artnr=JFM-9095-100) — iglide J self-lubricating flange bushing, Ø90 ID × 95 OD × Ø103 flange × 100L, top + bottom post radial location |
| EPDM gasket material | [McMaster-Carr](https://www.mcmaster.com/epdm-rubber-sheets) — closed-cell EPDM, UV-stable |
| Drum-end foam seal | 3/4in × 1in black EPDM foam, adhesive back, slit from the panel's strip ([McMaster 8694K97](https://www.mcmaster.com/8694K97/)) |
| 3M Scotch-Weld DP8010 | [3M DP8010 datasheet](https://www.3m.com/3M/en_US/p/d/b40071180/) — structural acrylic for low-surface-energy plastics (HDPE): the drum shell-to-cap and brush-holder bonds |
| Revolving light-trap selection | [Light Trap Selection](light-trap-selection.md) — requirements and the commercial comparison |

---

## Appendix A. Fabrication Drawings

Shop drawings for every fabricated part: cut patterns, weldments, joints, hole patterns and fasteners, all driven from `tbs_constants.py` — the sheets, not this text, carry the exact geometry.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 5 | Interior pull handle mount | McMaster 1871A65 handle as bought on 4 × M6 rivet nuts in the 2×2 RHS center-zone jamb: section along the jamb + face view |
| 6 | HDPE surround | Flat-pattern cut sheets for the nine 1/8" HDPE pieces (two face skins, two bay side walls, floor and roof caps, three slot strips) |
| 7 | HDPE surround joins | Detail A: cap → frame and housing-skin butt with caulk bead; Detail B: surround → cage rivet lap (rivet, drill, pitch, DP8010) |
| 8 | Swinging-panel steel frame (interior) | Front elevation, zone widths, member schedule with cut lengths, corner and cage welds |
| 9 | Swinging-panel steel frame (exterior) | Mirror elevation from outside the door: the fastener/hardware face |
| 11 | Fan-B mount band | 18mm ply band: louver opening, nut pockets, adapter-plate pilots, duct tee-nuts, frame-tab tee-nut holes |
| 12 | Door-frame hardware | Detail A: cam-latch bridge tab, stand-off bar, strike doubler and release slot; Detail B: header plate bolted to the container's door header, with the top seal |
| 13 | Fan-B ply band → frame + near skin bottom edge | Detail B: flat tab welded to the stile / jamb, M8 into a captive tee-nut. Detail C: the near skins' bottom channels bonded to the ply face and its top cleat |
| 14 | Hub hinge brackets | Heights of the three brackets up the hub, bracket plate section and fillet welds to the hub and pivot-edge stile; the plate welded into each end of that stile |
| 18 | Pivot + transport-lock plates | Detail A: pivot floor mount plate; Detail B: transport-stay eye on a near bay beam; Detail C: near-wall anchor plate; Detail D: the stay eye; Detail E: floor-plate bolt section; Detail F: pivot roof bracket — outlines, hole patterns, thicknesses and welds |
| 21 | Pivot post and hub | Fixed post, hub tube with its bored lower end, thrust collar and the post's tapped end plug. The post's journal bands and the hub are on hold until their bushings are settled |
| 22 | Frame fittings and fixed boxes | The walls, plywood and bottom plate of the two fixed boxes, the wall tabs and their outside plates, the strike doubler, latch bridge tab, stand-off bar and Fan B's frame tabs |
| 23 | Corner apron | Every plywood piece of the apron and its HDPE backing, each hole in a table, and the 45° seat's two edges |
| Light-Trap 2 | Fixed housing | Developed flat: two 100° arc panels, the axle-beam notch in each, the H-mullion edges and the sill/header band pieces |
| Light-Trap 3 | Drum shell | C-shell flat pattern (single 80° opening) — cutting and rolling template — with the rivet line for the jamb-edge Al U-channels; detail: channel over the end brush-holder flange |
| Light-Trap 4 | Drum shell-to-cap joint | Rolled rim-angle lip, stainless blind-rivet pattern and DP8010 bond; inset: middle brush-holder mount |
| Light-Trap 6 | Machined components | End cap, upper Al bearing ring, lower steel collar and stub shaft with flange: fits, bolt patterns and materials |
| Light-Trap 8 | Drum support cage | Welded steel box cage carrying the bearings and housing: axle beams, Ø240×12 mount plates, H-mullion ties, welds |
| Light-Trap 9 | Housing → frame attachment | Housing skin riveted to the rolled steel rivet ring welded to the top and bottom axle beams (Section A–A + plan); Detail B: opening-edge H-mullion; Detail C: the tie and L-clip that hold each mullion end to the cage rail |
| Light-Trap 11 | Drum pull-handle mount | Stile end plugs, set screws and cap screws (View A); handle on the stile (View B) |
| Light-Trap 14 | Small parts | Handle stile, end plugs, receiver block, end-retainer plate, mullion tie, L-clip, jamb-edge channel and filler strip |

**Sheet 5 — Interior Pull Handle: mounting detail (handle on rivet-nuts in the RHS frame jamb)**

![TBS-001 Hinged Panel — Sheet 5: Pull Handle Mounting Detail](assets/hingepanel-sheet5.png)

**Sheet 6 — HDPE Surround Flat-Pattern Cut Sheets (9 pieces)**

![TBS-001 Hinged Panel — Sheet 6: HDPE Surround Cut Sheets](assets/hingepanel-sheet6.png)

**Sheet 7 — HDPE Surround: Housing Join & Frame Rivet Details**

![TBS-001 Hinged Panel — Sheet 7: Surround Join & Rivet Details](assets/hingepanel-sheet7.png)

**Sheet 8 — Steel Frame General Arrangement (interior front elevation): member sizes, weld schedule, corner detail**

![TBS-001 Hinged Panel — Sheet 8: Steel Frame GA (interior)](assets/hingepanel-sheet8.png)

**Sheet 9 — Steel Frame General Arrangement (exterior mirror): fastener/hardware face**

![TBS-001 Hinged Panel — Sheet 9: Steel Frame GA (exterior mirror)](assets/hingepanel-sheet9.png)

**Sheet 11 — Fan-B Mount Band: Fabrication (louver opening, nut pockets, adapter-plate pilots, duct tee-nuts, frame-tab tee-nut holes)**

![TBS-001 Hinged Panel — Sheet 11: Fan-B Mount Band Fabrication](assets/hingepanel-sheet11.png)

**Sheet 12 — Door-Frame Hardware: cam-latch keeper + header plate (two details)** — the transport lock is drawn on Sheet 17, its plates on Sheet 18.

![TBS-001 Hinged Panel — Sheet 12: Door-Frame Hardware](assets/hingepanel-sheet12.png)

**Sheet 13 — Fan-B Ply Band: frame tabs (Detail B) + the near skins' bottom edge on the band (Detail C)**

![TBS-001 Hinged Panel — Sheet 13: Fan-B Ply Band](assets/hingepanel-sheet13.png)

**Sheet 14 — Frame → Pivot-Post Connection: the 3 welded hinge brackets tying the moving hub to the leaf's pivot-edge stile**

![TBS-001 Hinged Panel — Sheet 14: Frame → Pivot-Post Connection](assets/hingepanel-sheet14.png)

**Sheet 18 — Pivot + Transport-Lock Plates: pivot floor mount plate, transport-stay eye on the panel, near-wall anchor plate, stay eye, floor-plate bolt, pivot roof bracket**

![TBS-001 Hinged Panel — Sheet 18: Pivot + Transport-Lock Plates](assets/hingepanel-sheet18.png)

**Sheet 19 — Fixed door frame: cut list, welds, header plate, M10 anchor + M8 box-bolt drilling, seals at the top corners and the side-wall folds**

![TBS-001 Hinged Panel — Sheet 19: Fixed Door Frame — Cut List + Drilling](assets/hingepanel-sheet19.png)

**Sheet 20 — Corner-zone skins: 1/8in HDPE both faces, edges floating in Al U-channel, one vertical Al angle rib per skin riveted through slots**

![TBS-001 Hinged Panel — Sheet 20: Corner-Zone Skins](assets/hingepanel-sheet20.png)

**Sheet 21 — Pivot post and hub**

![TBS-001 Hinged Panel — Sheet 21: Pivot Post and Hub (fabrication)](assets/hingepanel-sheet21.png)

**Sheet 22 — Frame fittings and fixed boxes**

![TBS-001 Hinged Panel — Sheet 22: Frame Fittings and Fixed Boxes (fabrication)](assets/hingepanel-sheet22.png)

**Sheet 23 — Corner apron: every plywood piece, its holes and its 45° seat**

![TBS-001 Hinged Panel — Sheet 23: Corner Apron — Every Plywood Piece (fabrication)](assets/hingepanel-sheet23.png)

**Light-Trap Sheet 2 — Housing cut sheet.**

![TBS-001 Light-Trap — Sheet 2: Housing Cylinder Cut Sheet](assets/lighttrap-sheet2.png)

**Light-Trap Sheet 3 — Drum shell cut sheet.**

![TBS-001 Light-Trap — Sheet 3: Drum — Cut](assets/lighttrap-sheet3.png)

**Light-Trap Sheet 4 — Drum shell-to-cap joint.**

![TBS-001 Light-Trap — Sheet 4: Drum — Secure](assets/lighttrap-sheet4.png)

**Light-Trap Sheet 6 — Machined components.**

![TBS-001 Light-Trap — Sheet 6: Machined Components — Bearing Seats & Stub-Shaft](assets/lighttrap-sheet6.png)

**Light-Trap Sheet 8 — Support frame general arrangement.**

![TBS-001 Light-Trap — Sheet 8: Support Frame General Arrangement](assets/lighttrap-sheet8.png)

**Light-Trap Sheet 9 — Housing-to-frame attachment.**

![TBS-001 Light-Trap — Sheet 9: Housing → Frame Attachment](assets/lighttrap-sheet9.png)

**Light-Trap Sheet 11 — Pull-handle mount.**

![TBS-001 Light-Trap — Sheet 11: Pull-Handle Mount](assets/lighttrap-sheet11.png)
