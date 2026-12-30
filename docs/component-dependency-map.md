<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Component Dependency Map

> **Machine source of truth: `dependencies.yml`.** The structured
> `script → output-file` graph (which generator/model writes which PNG / `.skp` / `.rb`) lives there
> — validated by `lint.py` so it can't drift — and the per-constant cascade is **computed** from it
> (`python3 src/generators/lint.py --cascade <CONSTANT>`; enforced at commit time). This document is
> now the **human design rationale** that the YAML can't hold: §1 the component → constant registry,
> §2 the script legend, §3 the subsystem × diagram matrix, and §3.1 the per-model "what it builds and
> why" narrative. The old hand-maintained §4 cascade table was retired into the computed view above.

This document is the design-rationale companion for maintaining consistency across all TBS-001
engineering diagrams. When any component changes — position, dimension, or specification — consult:

1. **Section 1** to find the controlling constant in `tbs_constants.py`
2. **Section 2 / 3** for the subsystem ↔ diagram context
3. **`lint.py --cascade <CONSTANT>`** for the exact scripts to re-run and outputs to regenerate

All shared constants live in `tbs_constants.py`. Change a value there once; re-run the affected
scripts (the cascade command lists them); all diagrams update consistently.

---

## 1. Component Registry

Each subsystem lists its key physical parameters and the `tbs_constants.py` variable(s) that
control it. Scripts should import from `tbs_constants` rather than hardcoding these values.

### 1.1 Container Structure

| Parameter | Value | Constant |
|-----------|-------|----------|
| Interior length (long axis X) | <!-- BEGIN cdm:C_LEN -->5,893<!-- END cdm:C_LEN -->mm | `C_LEN` |
| Interior width (optical depth Y) | <!-- BEGIN cdm:C_WID -->2,362<!-- END cdm:C_WID -->mm | `C_WID` |
| Interior height Z | <!-- BEGIN cdm:C_HGT -->2,388<!-- END cdm:C_HGT -->mm | `C_HGT` |

*Components: corrugated steel long walls, short end walls (cargo door end / far end), roof,
bamboo floor, corner castings, corner posts, structural corrugation ribs.*

*Reports: [Container Basics](container-report.md) §4/§7/§8 (Orientation-B geometry, light-sealing + interior paint, structural modification).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), film plane mechanism (FPM), electrical wiring (ES), water system (WS), hinged panel (HP), lighttrap (LT), plate drawing (PD), schematic (SC), walkway (WK).*

### 1.2 Optical Aperture

| Parameter | Value | Constant |
|-----------|-------|----------|
| Pinhole X position (long axis) | <!-- BEGIN cdm:PH_X -->2,442<!-- END cdm:PH_X -->mm | `PH_X` |
| Pinhole center height | <!-- BEGIN cdm:PH_H -->1253.5<!-- END cdm:PH_H -->mm | `PH_H` |
| Pinhole diameter | Ø<!-- BEGIN cdm:PH_D -->2.15<!-- END cdm:PH_D -->mm | `PH_D` |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | `PH_FNO` |
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | `PH_F` (= `C_WID`) |

*Component: the pinhole is carried by the [pinhole disc holder](pinhole-disc-holder-report.md) front board
(§1.4 — Ø80 carrier, pinhole board or Copal lens board), which supersedes the retired standard Ø600
interchangeable pinhole/lens plate.*

*Reports: [Pinhole Report](pinhole-report.md) §3/§4/§5/§7 (wall frame, pinhole plate, lens plate, light sealing); [Optics Report](pinhole-optics-report.md) §5/§2 (optimal-diameter formulas, as-built f-number).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), film plane mechanism (FPM), pinhole disc holder (PDH), plate drawing (PD), schematic (SC).*

### 1.3 Film Plane Mechanism

| Parameter | Value | Constant |
|-----------|-------|----------|
| Film plane left edge X | <!-- BEGIN cdm:FP_X_L -->260<!-- END cdm:FP_X_L -->mm | `FP_X_L` |
| Film plane right edge X | <!-- BEGIN cdm:FP_X_R -->4,649<!-- END cdm:FP_X_R -->mm | `FP_X_R` |
| Film plane width | <!-- BEGIN cdm:FP_W -->4,389<!-- END cdm:FP_W -->mm | `FP_W` |
| Film plane height | <!-- BEGIN cdm:FP_H -->2,094<!-- END cdm:FP_H -->mm | `FP_H` |
| Nominal depth from pinhole wall | <!-- BEGIN cdm:FP_Y -->2,262<!-- END cdm:FP_Y -->mm | `FP_Y` |
| Minimum carriage depth | <!-- BEGIN cdm:FP_Y_MIN -->100<!-- END cdm:FP_Y_MIN -->mm | `FP_Y_MIN` |
| Left rail X | <!-- BEGIN cdm:RAIL_X_L -->260<!-- END cdm:RAIL_X_L -->mm | `RAIL_X_L` |
| Right rail X | <!-- BEGIN cdm:RAIL_X_R -->4,649<!-- END cdm:RAIL_X_R -->mm | `RAIL_X_R` |
| Rail span | <!-- BEGIN cdm:RAIL_SPAN -->4,389<!-- END cdm:RAIL_SPAN -->mm | `RAIL_SPAN` |
| Rail length (Y travel) | <!-- BEGIN cdm:RAIL_LEN -->2,200<!-- END cdm:RAIL_LEN -->mm | `RAIL_LEN` |
| Max tilt (single-axis, Option A) | ±<!-- BEGIN cdm:MAX_TILT_DEG -->40<!-- END cdm:MAX_TILT_DEG -->° | `MAX_TILT_DEG` |
| Max swing (single-axis, Option A) | ±<!-- BEGIN cdm:MAX_SWING_DEG -->28<!-- END cdm:MAX_SWING_DEG -->° | `MAX_SWING_DEG` |
| Cross-slide Z travel (tilt) | ~250mm | `XSLIDE_Z_TRAVEL` |
| Cross-slide X travel (swing) | ~263mm | `XSLIDE_X_TRAVEL` |
| Cross-slide stroke (spec) | <!-- BEGIN cdm:XSLIDE_STROKE -->300<!-- END cdm:XSLIDE_STROKE -->mm | `XSLIDE_STROKE` |
| Cross-slides total (2/corner) | <!-- BEGIN cdm:XSLIDE_N -->8<!-- END cdm:XSLIDE_N --> | `XSLIDE_N` |
| Rail-end joint top above the rail's bottom face (saddles, far-left flanges, coped TL / TR ends) | <!-- BEGIN cdm:FP_JOINT_TOP_H -->50<!-- END cdm:FP_JOINT_TOP_H -->mm | `FP_JOINT_TOP_H`, `FP_RAIL_COPE_D` |
| TL / TR end cope, from the wall's inner face | <!-- BEGIN cdm:FP_RAIL_COPE_YD -->36<!-- END cdm:FP_RAIL_COPE_YD -->mm | `FP_RAIL_COPE_YD` |
| Rail-end joints → container top side rail (assumed): under it / short of its face | <!-- BEGIN cdm:FP_JOINT_RAIL_CLR -->16<!-- END cdm:FP_JOINT_RAIL_CLR -->mm / <!-- BEGIN cdm:FP_COPE_RAIL_CLR -->6<!-- END cdm:FP_COPE_RAIL_CLR -->mm | `FP_JOINT_RAIL_CLR`, `FP_COPE_RAIL_CLR` (from `TOP_RAIL_Z0`, `TOP_RAIL_YD0`) |
| Far-left flange + exterior plate, seat under the stub | 135 × 100mm, 40 × 80mm | `FP_FAR_FLANGE_*`, `FP_FAR_BOLT_*`, `FP_STUB_SEAT_*`, `FP_STUB_GUSSET_H` |

*Components (a fixed-size rigid plane on slide-and-clamp corners): 2"×2"×1/8" **plain-6061
aluminum** angle frame (expendable) + corner L-brackets, 4× **3×1.5 6061 Al U-channel** depth rails
(Grainger 795M51, ceiling + floor), 4× **4-wheel acetal skates** (Ø32 load + Ø20 keeper rollers
on Ø10 304 axle pins), **8× 304 flat-bar cross-slides (Z tilt + X swing) on UHMW self-lube pads +
adjustable gibs** (the 2-axis corner stage that absorbs the rigid-rotation arc travel), 4× **super-swivel
rod ends** (McMaster-Carr 6960T25, booted), 12× cam-lever rail clamps, **single rigid ACM
backing panel**, <!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> threaded encased magnets
at <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm on a receptive strip (muslin mount, all four edges). The plane stays a fixed-size flat rectangle — it does not
stretch or twist; single-axis tilt/swing envelope (tilt ±40° / swing ±28°).*

*Reports: [Film Plane Mechanism](film-plane-mechanism-report.md) §4/§5/§7 (mechanism design, tilt/swing configurations, parts list); [Muslin Magnetic Mount](film-clamp-mechanism-report.md) §2/§3 (magnet layout, receptive strip, holding force).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), film plane mechanism (FPM), film plane distortion (FPD).*

### 1.4 Pinhole Disc Holder (Front Board)

| Parameter | Value | Constant |
|-----------|-------|----------|
| Pinhole X (holder centers here) | <!-- BEGIN cdm:PH_X -->2,442<!-- END cdm:PH_X -->mm | `PH_X` |
| Front plate Ø | Ø<!-- BEGIN cdm:PDH_PLATE_OD -->177.8<!-- END cdm:PDH_PLATE_OD --> | `PDH_PLATE_OD` |
| Standard pinhole Ø | Ø<!-- BEGIN cdm:PH_D -->2.15<!-- END cdm:PH_D --> | `PH_D` (Rayleigh optimum) |
| Wall-frame adapter Ø | Ø<!-- BEGIN cdm:PDH_ADAPT_OD -->340<!-- END cdm:PDH_ADAPT_OD --> | `PDH_ADAPT_OD` |
| Wall cut Ø | Ø<!-- BEGIN cdm:PDH_WALL_APT -->276<!-- END cdm:PDH_WALL_APT --> | `PDH_WALL_APT` |
| Shutter: dark slide, frame, pipe | slide <!-- BEGIN cdm:PSH_SLIDE_W -->322<!-- END cdm:PSH_SLIDE_W -->mm wide | `PSH_*` |

*Components: ICP-01 Ø7in front plate, two waterjet-cut 6061-T6 plates (ICP-01B 3/8in: straight Ø72 bore;
ICP-01A 1/4in: Ø82 through-hole = the carrier seat, 4× M6 taps @ Ø100; both 4× Ø7 mount @ Ø150) on a 3/32in
neoprene full-face gasket, neoprene light-seal washer (Ø82×Ø72×1/16in),
interchangeable ICP-02 Ø80 carrier (pinhole board with a 0.05mm aluminum shim, or a Copal/Compur 0/1/3 lens board), ICP-03 circular retaining ring
(Ø120 OD × Ø70 bore × 1/4in, waterjet), 4× M6 flanged socket head screws (flange Ø12.5, `PDH_RS_*`). No tilt/swing — the board is fixed. Outside the wall: the shutter (10in pipe, two-sheet frame, aluminum dark slide on felt, `PSH_*`), drawn from `src/cad/disc_def.py`.*

*Reports: [Pinhole Disc Holder (Front Board)](pinhole-disc-holder-report.md) §2/§3/§5/§6/§9 (mechanism overview, interchangeable discs, light sealing, wall mounting, parts list).*

*Diagrams: pinhole disc holder (PDH).*

### 1.5 Housed Revolving-Door Light Lock (rev 8)

| Parameter | Value | Constant |
|-----------|-------|----------|
| Light-lock center X (cargo door end wall) | <!-- BEGIN cdm:DRUM_CX -->-420<!-- END cdm:DRUM_CX -->mm | `DRUM_CX` |
| Fixed housing outer diameter | <!-- BEGIN cdm:DRUM_D -->800<!-- END cdm:DRUM_D -->mm | `DRUM_D` |
| Housing radius | 450mm | `DRUM_R` / `LT_HOUSING_R` |
| Housing rivet ring heel radius (rolled 1×1×1/8in steel angle, 4 segments) | <!-- BEGIN cdm:LT_HOUSING_RING_R -->395<!-- END cdm:LT_HOUSING_RING_R -->mm | `LT_HOUSING_RING_*` |
| Drum outer radius (rotating) | <!-- BEGIN cdm:LT_DRUM_OR -->379<!-- END cdm:LT_DRUM_OR -->mm | `LT_DRUM_OR` |
| Opening arc (each) | <!-- BEGIN cdm:LT_OPENING_DEG -->80<!-- END cdm:LT_OPENING_DEG -->° | `LT_OPENING_DEG` |
| Top Z (walkway-lifted) | <!-- BEGIN cdm:DRUM_H_LT -->2117.35<!-- END cdm:DRUM_H_LT -->mm | `DRUM_H_LT` |

*Components: fixed Ø800 aluminum housing with two 80° openings (exterior + interior-onto-walkway,
180° apart); single-opening C-shell rotating drum (Ø<!-- BEGIN fact:lt_drum_od_mm -->758<!-- END fact:lt_drum_od_mm -->, ~Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm --> bore, NO internal fins) — light-tight
by geometry; 8mm Al top/bottom caps, 75mm stub shafts (×2), 2× SKF 6215-2RS1 sealed bearings, drum↔housing
running-gap strip brushes (74405T126) in center-channel holders (8813T426) + top/bottom foam end seals on the housing bore, off-the-shelf 12″ round
pull handle (McMaster 1871A65), housing-to-panel neoprene compression strip. Replaces the failed Ø750 4-fin drum.*

*Reports: [Hinged Light-Trap Panel](hinged-panel-report.md) §3 (light lock: specification, bearings, seals, light path, fabrication blueprints); [Light Trap Selection](light-trap-selection.md) (requirements and the commercial comparison).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), hinged panel (HP), lighttrap (LT).*

### 1.6 Hinged Cargo-Door Panel

| Parameter | Value | Constant |
|-----------|-------|----------|
| Panel width | <!-- BEGIN cdm:C_WID -->2,362<!-- END cdm:C_WID -->mm | `C_WID` |
| Panel height | <!-- BEGIN cdm:C_HGT -->2,388<!-- END cdm:C_HGT -->mm | `C_HGT` |
| Panel thickness | 120mm | — (hardcoded in scripts) |
| Container cargo doorway (assumed, measure) | 2,292 × 2,340mm | `DOOR_OPENING_H`, `DOOR_OPENING_W` |
| Fixed door frame | 2,332mm wide; header plate Z2,261–2,362.6 | `DOOR_FRAME_*`, `HEADER_PLATE_*`, `DOOR_TAB_*`, `DOOR_TIE_*`, `DOOR_SILL_*` |

*Components: 2×2×0.120in steel frame, 1/8" HDPE plastic skins (both faces; 18mm-ply Fan-B mount band), 20mm EPDM compression
gasket in machined channel + 2× vertical cut seals (Yd180/2287), vertical **Ø89 (3.500in OD × 0.250in wall) pivot
post** (rev10 — the reused film far-left upright, on a thrust collar + top/bottom hub bearings;
structural sign-off) carrying the ~56° transport swing, 2× McMaster 1619A74 lift-and-turn cam latches,
top + bottom wall stays (transport lock), Ø800mm housed revolving-door light-lock aperture in the
B2 punch-out bay.*

*Reports: [Hinged Light-Trap Panel](hinged-panel-report.md) §2/§4/§5/§7/§8 (panel construction, Ø89 pivot swing + 1619A74 cam latches, rotating transport swing, fixed door frame, parts list).*

*Diagrams: assembly overview (AO), assembly fabrication (AF), hinged panel (HP), lighttrap (LT).*

### 1.7 Ventilation System

| Parameter | Value | Constant |
|-----------|-------|----------|
| Fan diameter (both fans) | <!-- BEGIN cdm:FAN_DIAM -->150<!-- END cdm:FAN_DIAM -->mm | `FAN_DIAM` |
| Panel fan body depth | <!-- BEGIN cdm:FAN_BODY_D -->51<!-- END cdm:FAN_BODY_D -->mm | `FAN_BODY_D` |
| Fan A center height AFF (below X1, in corridor) | <!-- BEGIN cdm:FAN_A_H -->2,153<!-- END cdm:FAN_A_H -->mm | `FAN_A_H` |
| Fan B center height AFF (low) | <!-- BEGIN cdm:FAN_B_H -->700<!-- END cdm:FAN_B_H -->mm | `FAN_B_H` |
| Fan A Yd position (above the X1 fill port, plumbing corridor) | <!-- BEGIN cdm:FAN_A_YD -->1,181<!-- END cdm:FAN_A_YD -->mm | `FAN_A_YD` |
| Fan B Yd position (near pinhole wall, near corner — rev9/B2 swap) | <!-- BEGIN cdm:FAN_B_YD -->416<!-- END cdm:FAN_B_YD -->mm | `FAN_B_YD` |
| Fan A baffle duct depth | <!-- BEGIN cdm:DUCT_DEPTH -->300<!-- END cdm:DUCT_DEPTH -->mm | `DUCT_DEPTH` |
| Fan B baffle duct depth | <!-- BEGIN cdm:FAN_B_DUCT_DEPTH -->225<!-- END cdm:FAN_B_DUCT_DEPTH -->mm | `FAN_B_DUCT_DEPTH` |
| Baffle duct height | <!-- BEGIN cdm:DUCT_HEIGHT -->200<!-- END cdm:DUCT_HEIGHT -->mm | `DUCT_HEIGHT` |
| Fan A shadow margin (from cone) | <!-- BEGIN cdm:FAN_A_MARGIN -->869<!-- END cdm:FAN_A_MARGIN -->mm | `FAN_A_MARGIN` |
| Fan B shadow margin (from cone) | <!-- BEGIN cdm:FAN_B_MARGIN -->1,784<!-- END cdm:FAN_B_MARGIN -->mm | `FAN_B_MARGIN` |

*Components: Fan A — 150mm compact axial panel fan, sealed end wall, exhaust, Circuit A,
in the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor directly **above the X1 fill port** — the only
full-height clear channel past the 1,000L direct-stack. Fan B —
identical fan, mounted on hinged panel (near corner zone by the pinhole wall,
 so its conduit runs along the pinhole wall near the pivot side), intake,
Circuit B, low position. Fan A mounts on interior face of a <!-- BEGIN fact:fan_a_duct_mm -->300<!-- END fact:fan_a_duct_mm -->mm deep light-safe baffle duct with 2 offset
steel baffles (65% height each, horizontal S-path); exterior face has a passive weatherproof louver grille.
Fan B's duct is <!-- BEGIN fact:fan_b_duct_mm -->225<!-- END fact:fan_b_duct_mm -->mm deep, on the panel's interior face — draws fresh air from the
open doorway during operation. Fan B swings with the panel about the pivot; a coiled cable from
its box on the pinhole wall is unplugged before the swing (Circuit B).*

*Report: [Ventilation & Cooling System](ventilation-report.md) — authoritative specification for fan system, baffle ducts, operating modes, and shade canopy.*

*Reports: [Ventilation & Cooling](ventilation-report.md) §4/§7/§8 (fans A/B + baffle ducts, operating modes, electrical integration); [Electrical](electrical-report.md) §7.2 (Circuits A/B ventilation fans).*

*Diagrams: lighttrap sheet 1 combined elevation (LT), lighttrap sheet 2 ventilation details (LT), electrical sheet 1 wiring (ES), floor plan (FP), assembly overview (AO).*

### 1.8 Evaporative Cooler (External)

| Parameter | Value | Constant |
|-----------|-------|----------|
| Duct penetration X | <!-- BEGIN cdm:EVAP_DUCT_X -->1,330<!-- END cdm:EVAP_DUCT_X -->mm | `EVAP_DUCT_X` |
| Duct penetration Z | <!-- BEGIN cdm:EVAP_DUCT_Z -->1,900<!-- END cdm:EVAP_DUCT_Z -->mm | `EVAP_DUCT_Z` |
| Duct diameter | <!-- BEGIN cdm:EVAP_DUCT_D -->200<!-- END cdm:EVAP_DUCT_D -->mm | `EVAP_DUCT_D` |
| Cooler body W×D×H | 508×254×711mm; stowed with its depth along X (`EVAP_STOW_L`/`_W`) | `EVAP_W`/`EVAP_D`/`EVAP_H` |
| Stow left edge X | <!-- BEGIN cdm:EVAP_STOW_X -->1,203<!-- END cdm:EVAP_STOW_X -->mm | `EVAP_STOW_X` |
| Inverter mount X / Z | 1910 / 1,180mm | `INVERTER_X`/`INVERTER_Z` |
| Inverter W×H×D | 120×235×72mm | `INVERTER_W`/`INVERTER_H`/`INVERTER_D` |

*Component: **Hessaire MC18M** evaporative cooler (120V AC, <!-- BEGIN fact:evap_cooler_w_ac -->82<!-- END fact:evap_cooler_w_ac -->W, 1,300 CFM run on low, 4.8 gal
reservoir), ground-placed outside on Circuit E. Powered by an **interior 12V→120V pure-sine
inverter (Victron Phoenix 12/375 GFCI)** wall-mounted below the EP; ~<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus -->W on the 12V bus. Cooled
air enters through a Ø200mm insulated flex duct to a wall penetration with light-safe baffle.
AC isolation/GFCI/equipotential-bonding: [Electrical §7.6](electrical-report.md#ac-safety).*

*Reports: [Ventilation & Cooling](ventilation-report.md) §5 (cooler spec + duct + stowage); [Electrical](electrical-report.md) §3/§5.4/§7.6 (Circuit E inverter, power panel AC outlet, AC safety).*

*Diagrams: lighttrap sheet 1 (LT), electrical sheet 1 wiring (ES), floor plan (FP), assembly overview (AO), assembly fabrication (AF).*

### 1.9 Electrical System

| Parameter | Value | Constant |
|-----------|-------|----------|
| Electrical panel left edge X | <!-- BEGIN cdm:EP_X -->1,829<!-- END cdm:EP_X -->mm | `EP_X` |
| Panel width | <!-- BEGIN cdm:EP_W -->400<!-- END cdm:EP_W -->mm | `EP_W` |
| Panel height range (fuse box bottom to panel top) | <!-- BEGIN cdm:EP_H_LO -->1,150<!-- END cdm:EP_H_LO -->–<!-- BEGIN cdm:EP_LIP_TOP_R -->1,820<!-- END cdm:EP_LIP_TOP_R -->mm | `EP_H_LO`, `EP_LIP_TOP_R` |
| Battery bank left edge X | <!-- BEGIN cdm:BA_X -->1,835<!-- END cdm:BA_X -->mm | `BA_X` |
| Battery bank width | <!-- BEGIN cdm:BA_W -->138<!-- END cdm:BA_W -->mm | `BA_W` |
| Battery pack 1 height range | <!-- BEGIN cdm:BA_H_LO -->160<!-- END cdm:BA_H_LO -->–<!-- BEGIN cdm:BA_H_HI -->373<!-- END cdm:BA_H_HI -->mm | `BA_H_LO`, `BA_H_HI` |

*Components: 3× 200W monocrystalline solar panels (roof-mounted), Victron SmartSolar MPPT 100/50,
1× 100Ah LiFePO4 battery (<!-- BEGIN fact:battery_usable_wh -->1,200<!-- END fact:battery_usable_wh -->Wh standard; 2nd pack ghosted = plug-in → 200Ah / 2,400Wh),
Victron Blue Smart IP65 shore charger, NEMA 5-15P weatherproof inlet, Blue Sea 5026 12-circuit
fuse block, IP65 enclosure (290×190×140mm). Battery protection chain: 200A MRBF terminal fuse →
ML-RBS remote contactor → m-Series main disconnect; external emergency E-stop on the power-panel
face opens the contactor (cuts every circuit from outside; both charge lines stay on the battery). 4 AWG ground wire + 8ft copper stake.*

*Circuits: A — safelight strip (overhead red LED); B — film plane mechanism motors;
C — water pumps P-01–P-05 (P-04 on the pinhole-wall filter skid, others in the IBC corridor); D — safelight (interior + drum); E — evaporative cooler; F — ventilation fans.*

*Reports: [Electrical](electrical-report.md) §4/§5/§7 (solar array, charge controller + battery + shore charger + external panel, wiring/enclosure/protection); [Electrical Safety](electrical-safety-report.md) §3/§5 (design controls, cascaded improvements).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), electrical wiring (ES).*

### 1.10 Pump Manifold (Plumbing Panel)

| Parameter | Value | Constant |
|-----------|-------|----------|
| Rear panel front face X | <!-- BEGIN cdm:CPANEL_X -->5,123<!-- END cdm:CPANEL_X -->mm | `CPANEL_X` (= `CPANEL_FRAME_X` + `IBC_BOX_DEPTH`) |
| Pump shirt front face X | <!-- BEGIN cdm:CPANEL_SHIRT_X -->5,069<!-- END cdm:CPANEL_SHIRT_X -->mm | `CPANEL_SHIRT_X` (2-ply chase in front of the rear panel) |
| Board width (Yd), both boards | <!-- BEGIN cdm:CPANEL_W -->165<!-- END cdm:CPANEL_W -->mm, from Yd <!-- BEGIN cdm:CPANEL_YD -->1096.8<!-- END cdm:CPANEL_YD --> | `CPANEL_W`, `CPANEL_YD` |
| Rear panel height | <!-- BEGIN cdm:CPANEL_H -->2,120<!-- END cdm:CPANEL_H -->mm, Z <!-- BEGIN cdm:CPANEL_Z0 -->71.44<!-- END cdm:CPANEL_Z0 -->–<!-- BEGIN cdm:CPANEL_Z1 -->2191.44<!-- END cdm:CPANEL_Z1 --> | `CPANEL_H`, `CPANEL_Z0`, `CPANEL_Z1` |
| Pump shirt height | <!-- BEGIN cdm:CPANEL_SHIRT_H -->1,575<!-- END cdm:CPANEL_SHIRT_H -->mm, Z <!-- BEGIN cdm:CPANEL_SHIRT_Z0 -->325<!-- END cdm:CPANEL_SHIRT_Z0 -->–<!-- BEGIN cdm:CPANEL_SHIRT_Z1 -->1,900<!-- END cdm:CPANEL_SHIRT_Z1 --> | `CPANEL_SHIRT_H`, `CPANEL_SHIRT_Z0`, `CPANEL_SHIRT_Z1` |
| Pump column axis X | <!-- BEGIN cdm:CPANEL_PUMP_CX -->5,003<!-- END cdm:CPANEL_PUMP_CX -->mm | `CPANEL_PUMP_CX` |
| Pump-zone front edge X | <!-- BEGIN cdm:PUMP_X -->4,946<!-- END cdm:PUMP_X -->mm | `PUMP_X` |
| Pump-zone width (X, elevation) | <!-- BEGIN cdm:PUMP_W -->114<!-- END cdm:PUMP_W -->mm | `PUMP_W` |
| Height range (ACC-01 foot → P-03 head) | Z <!-- BEGIN cdm:PUMP_H_LO -->355<!-- END cdm:PUMP_H_LO -->–<!-- BEGIN cdm:PUMP_H_HI -->1,950<!-- END cdm:PUMP_H_HI -->mm | `PUMP_H_LO`, `PUMP_H_HI` |
| Depth from pinhole wall | <!-- BEGIN cdm:PUMP_YD -->1,046<!-- END cdm:PUMP_YD -->mm | `PUMP_YD` (= `CORRIDOR_YD_NEAR`) |
| Protrusion from panel | <!-- BEGIN cdm:PUMP_D -->114<!-- END cdm:PUMP_D -->mm | `PUMP_D` |

*Components: 1/2" PVC header + isolation valves, 4× 12V pumps on plumbing panel (P-01 Blue spray bar supply,
P-02 Brown recycle via filter, P-03 waste evacuation, P-04 tray sump pickup),
two 0.75 L pressure accumulators — ACC-01 (corridor, damps the main filter loop) and ACC-02 (on the filter skid, damps the recycle-spray pump P-02), a two-port top cap per tote, a bottom outlet valve (2" NPS male) per tote, all four shut and capped (every tote drawn by dip tube through its cap; IBC-3 through BV-14, IBC-4 through BV-15; the IBC-3/IBC-4 outlets double as clean-outs),
the Blue valve station (X1 → CV-1 → fill tee → BV-16 / BV-17 → both Blue caps; dip tubes → BV-12 / BV-13 → draw tee → BV-01 → P-01; every tote vented by a bottle-top pressure/vacuum breather), Circuit C.
Mounted on the corridor plumbing panel in the IBC plumbing corridor: an 18mm exterior-ply rear panel recessed between the deep-box frame's rear uprights + an 18mm pump shirt in front of it (the Circuit C cables run in the chase between them); built by `generate_corridor_water_panel.py` `rear_panel()`, drawn in `panel-layout.png` and electrical Sheet 4.*

*Reports: [Plumbing](plumbing-report.md) §2.2/§2.3/§3/§6 (corridor pump zone P-01/P-02/P-03/P-05, accumulator ACC-01, valves, panel mounting); [Processing System](water-system-report.md) §7 (equipment layout).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), electrical wiring (ES), water system (WS).*

### 1.11 Water System — Blue Circuit

| Parameter | Value | Constant |
|-----------|-------|----------|
| IBC column left edge X | <!-- BEGIN cdm:IBC_COL_X -->4,693<!-- END cdm:IBC_COL_X -->mm | `IBC_COL_X` |
| IBC footprint width | <!-- BEGIN cdm:IBC_W -->1,200<!-- END cdm:IBC_W -->mm | `IBC_W` |
| IBC footprint depth | <!-- BEGIN cdm:IBC_D -->1,000<!-- END cdm:IBC_D -->mm | `IBC_D` |
| Single tote height (1,000L caged) | <!-- BEGIN cdm:IBC_H_1000 -->1,160<!-- END cdm:IBC_H_1000 -->mm | `IBC_H_1000` |
| Stacked height (2× 1,000L, direct-stack) | <!-- BEGIN cdm:IBC_H_STK_1000 -->2332.7<!-- END cdm:IBC_H_STK_1000 -->mm | `IBC_H_STK_1000` |
| Near-column front depth from pinhole wall | <!-- BEGIN cdm:BLUE_IBC_Y -->46<!-- END cdm:BLUE_IBC_Y -->mm | `BLUE_IBC_Y` |
| Far-column front depth from pinhole wall | <!-- BEGIN cdm:IBC_FAR_Y -->1,316<!-- END cdm:IBC_FAR_Y -->mm | `IBC_FAR_Y` |

*Components: **4× 1,000L caged IBC totes** (Basco reference, 1,200×1,000×1,160), **direct-stacked**
cage-on-cage in two columns (near: Brown developer + Blue #1; far: Waste + Blue #2) — Blue-on-top layout
kept. Held by a **restraint DEEP 4-LEG BOX** at the corridor mouth (2×2×0.120in steel SHS front + back upright pairs
450mm apart tied by rings + 2×1×0.120in front retaining bars ¼in proud of the uprights (back face 0.95mm off the tote), screwed into L-cleats + wall
joist-hangers + D-ring lashing + 4 floor feet) —
NOT a load-bearing platform; the totes carry their own stack load. 1/2" PVC Sch-40 blue supply pipe, spray bar
(¾" PVC), Blue fill = pressurized supply through each tote's **top cap** (X1, shared T), Brown/Waste drains pumped (X3/X4).
Legacy `IBC_H_600`=1010 / `IBC_H_STK`=2020 constants are the superseded "600L fill-level" values — kept only
for the few generators not yet repointed (overview Blue-trunk shelf, walkway/weight context imports).*

*Reports: [Processing System](water-system-report.md) §3/§4.1 (storage capacity, Blue clean-water supply); [IBC Stacking System](ibc-stacking-report.md) §2/§3 (tote spec/layout, restraint deep 4-leg box); [Plumbing](plumbing-report.md) §5.1 (Blue supply flow path).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), water system (WS).*

### 1.12 Water System — Brown Circuit

| Parameter | Value | Constant |
|-----------|-------|----------|
| Brown IBC front depth | <!-- BEGIN cdm:BROWN_IBC_Y -->46<!-- END cdm:BROWN_IBC_Y -->mm | `BROWN_IBC_Y` |
| IBC dimensions | same as Blue | `IBC_W`, `IBC_D`, `IBC_H_600` |

*Components: 1× 1,000L caged composite IBC (Y-stacked behind Blue stack, right end zone),
dip-tube draw through the top cap and shutoff BV-14 feeding P-02 and P-05 (bottom outlet capped as a clean-out),
3-stage Big Blue filter bank (5μm sediment → KDF-55 → carbon, wall-mounted on the filter skid), Shurflo P-04 (tray drain),
3-way diverter valves 3W-DV-01 and 3W-DV-02, SV-01 pH sample tap.
Filled through its top cap by the DV-01 recycle (P-04 tray-sump pickup → filters).*

*Reports: [Processing System](water-system-report.md) §4.2 (Brown used-water recycling); [Plumbing](plumbing-report.md) §2.1/§3.2/§3.4/§5.2 (filter skid + P-02, diverter valves, SV-01 pH sample tap, Brown flow path).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), water system (WS).*

### 1.13 Water System — Black Circuit (Waste)

| Parameter | Value | Constant |
|-----------|-------|----------|
| Waste IBC front depth | <!-- BEGIN cdm:WASTE_IBC_Y -->1,316<!-- END cdm:WASTE_IBC_Y -->mm | `WASTE_IBC_Y` |
| IBC far column start Y | <!-- BEGIN cdm:IBC_FAR_Y -->1,316<!-- END cdm:IBC_FAR_Y -->mm | `IBC_FAR_Y` |
| Waste IBC color code | Black | `C_WASTE_IBC` |

*Components: 1× 1,000L caged composite IBC tote (4th IBC in 2×2 stack, right end zone),
X4 pump-out drawn by a dip tube in the tote's top cap, through BV-15 at the corridor mouth to P-03, bottom outlet capped as a clean-out,
2" NPT bulkhead fittings for external drain/fill (X4), reinforcing plates for external ports,
P-03 waste evacuation pump (mounted in IBC plumbing corridor on X4 drain run). Filled through its top cap by the merged DV-01 reject / DV-02 waste line.*

*Reports: [Processing System](water-system-report.md) §4.3 (Black waste containment); [Plumbing](plumbing-report.md) §2.2/§5.3 (P-03 corridor waste pump, Black flow path); [IBC Stacking System](ibc-stacking-report.md) §6 (external bulkhead ports, X4 drain/fill).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO), assembly fabrication (AF), water system (WS).*

### 1.14 Equipment Zones

| Parameter | Value | Constant |
|-----------|-------|----------|
| Left end zone boundary (right edge) | X = <!-- BEGIN cdm:ZONE_L_END -->260<!-- END cdm:ZONE_L_END -->mm | `ZONE_L_END` |
| Right end zone boundary (left edge) | X = <!-- BEGIN cdm:ZONE_R_START -->4,649<!-- END cdm:ZONE_R_START -->mm | `ZONE_R_START` |
| Optical cone left at depth Y | `PH_X − (PH_X − FP_X_L) × Y / FP_Y` | `cone_left(y)` |
| Optical cone right at depth Y | `PH_X + (FP_X_R − PH_X) × Y / FP_Y` | `cone_right(y)` |

*Derived rule: any equipment with X < ZONE_L_END is shadow-free at all depths.
Any equipment with X > ZONE_R_START is shadow-free at all depths.
Equipment at pinhole wall face - always shadow-free.
Equipment in the IBC corridor is shadow-free.*

*Reports: [Equipment Layout](equipment-layout-report.md) §1/§2/§3 (shadow-free zone definitions + optical cone, equipment positions, floor-plan & line-of-sight diagrams).*

*Diagrams: floor plan (FP), line of sight (LOS), assembly overview (AO).*

### 1.15 Panel Swing Pivot

| Parameter | Value | Constant |
|-----------|-------|----------|
| Transport swing angle | <!-- BEGIN cdm:SWING_LOCK_DEG -->56<!-- END cdm:SWING_LOCK_DEG -->° | `SWING_LOCK_DEG` |
| Pivot post position | X=175mm, Yd=2,287mm | `PIVOT_X`, `PIVOT_YD` |
| Pivot post | 3.500in OD × 0.250in wall welded tube, Ø89 (reused film far-left upright) | `PIVOT_POST_OD`, `PIVOT_POST_T` |
| Lock mechanism | top + bottom wall stays (jaw-jaw turnbuckle pinned to an eye on the near bay beam and one on the near wall; pushes and pulls) | `LT_STAY_EYE_*`, `LT_STAY_PANEL_YD`, `LT_STAY_ANCHOR_*`, `LT_STAY_Z` |
| Swung door clearance | +<!-- BEGIN fact:swung_door_clearance_mm -->114<!-- END fact:swung_door_clearance_mm -->mm (bay front-right corner, to the closed doors' inner face) | `DOOR_HINGE_X`, `CARGO_DOOR_LEAF_T`, `CARGO_DOOR_INNER_X`; to the header plate: `SWUNG_HEADER_CLEARANCE_MM` |

*Components: Ø89 (3.500in OD × 0.250in wall) pivot post on a thrust collar + top/bottom hub bearings (51118 thrust +
2× Ø90 journal), 170×140mm × ¾in floor mount plate on the left floor-anchor sub-plate, bolted roof bracket to the container's top side rail (`PIVOT_ROOF_*`, `TOP_RAIL_*`),
drum support cage (2×2×0.120in steel SHS), top + bottom wall stays + 4-bolt wall anchor
plates.*

*Reports: [Hinged Light-Trap Panel](hinged-panel-report.md) §5/§8 swing-pivot row (rotating transport system + locking wall stays, swing-pivot hardware); [Equipment Layout](equipment-layout-report.md) §2.1/§4 (left-zone panel placement + transport-mode positions).*

*Diagrams: container floor plan (FP), assembly overview plan view (AO), hinged panel sheet 4 (HP).*

### 1.16 Processing Tray

| Parameter | Value | Constant |
|-----------|-------|----------|
| Tray left edge X | <!-- BEGIN cdm:PROC_TRAY_X_L -->280<!-- END cdm:PROC_TRAY_X_L -->mm | `PROC_TRAY_X_L` |
| Tray right edge X | <!-- BEGIN cdm:PROC_TRAY_X_R -->4,629<!-- END cdm:PROC_TRAY_X_R -->mm | `PROC_TRAY_X_R` |
| Tray width | <!-- BEGIN cdm:PROC_TRAY_W -->4,349<!-- END cdm:PROC_TRAY_W -->mm | `PROC_TRAY_W` |
| Tray depth | <!-- BEGIN cdm:PROC_TRAY_D -->2,200<!-- END cdm:PROC_TRAY_D -->mm | `PROC_TRAY_D` |
| Tray near edge Yd | <!-- BEGIN cdm:PROC_TRAY_YD_NEAR -->80<!-- END cdm:PROC_TRAY_YD_NEAR -->mm | `PROC_TRAY_YD_NEAR` |
| Tray far edge Yd | <!-- BEGIN cdm:PROC_TRAY_YD_FAR -->2,280<!-- END cdm:PROC_TRAY_YD_FAR -->mm | `PROC_TRAY_YD_FAR` |
| Rim height | <!-- BEGIN cdm:PROC_TRAY_RIM -->50<!-- END cdm:PROC_TRAY_RIM -->mm | `PROC_TRAY_RIM` |
| Floor fall (Yd only) | 1:200 (<!-- BEGIN cdm:PROC_TRAY_PITCH -->11<!-- END cdm:PROC_TRAY_PITCH -->mm fall) | `PROC_TRAY_PITCH` |
| Sump X | <!-- BEGIN cdm:PROC_TRAY_DRAIN_X -->2,386<!-- END cdm:PROC_TRAY_DRAIN_X -->mm | `PROC_TRAY_DRAIN_X` |
| Sump Yd | <!-- BEGIN cdm:PROC_TRAY_DRAIN_YD -->80<!-- END cdm:PROC_TRAY_DRAIN_YD -->mm | `PROC_TRAY_DRAIN_YD` |
| Pickup well (X × Yd) | <!-- BEGIN cdm:PROC_TRAY_SUMP_W -->180<!-- END cdm:PROC_TRAY_SUMP_W --> × <!-- BEGIN cdm:PROC_TRAY_SUMP_D -->100<!-- END cdm:PROC_TRAY_SUMP_D -->mm | `PROC_TRAY_SUMP_W/D` |
| Pressed well depth below the gutter | <!-- BEGIN cdm:PROC_TRAY_WELL_DEPTH -->6.4<!-- END cdm:PROC_TRAY_WELL_DEPTH -->mm | `PROC_TRAY_WELL_DEPTH` |
| Gutter offset (brake) | <!-- BEGIN cdm:PROC_TRAY_GUTTER_OFFSET -->4<!-- END cdm:PROC_TRAY_GUTTER_OFFSET -->mm | `PROC_TRAY_GUTTER_OFFSET` |
| Middle panel below the end panels | <!-- BEGIN cdm:PROC_TRAY_LAP_DROP -->3<!-- END cdm:PROC_TRAY_LAP_DROP -->mm | `PROC_TRAY_LAP_DROP` |
| Gutter fall | 1:<!-- BEGIN cdm:PROC_TRAY_GUTTER_FALL -->400<!-- END cdm:PROC_TRAY_GUTTER_FALL --> | `PROC_TRAY_GUTTER_FALL` |
| Pan panels | <!-- BEGIN cdm:PROC_TRAY_PANEL_N -->3<!-- END cdm:PROC_TRAY_PANEL_N --> × <!-- BEGIN cdm:PROC_TRAY_BLANK_W -->1,511<!-- END cdm:PROC_TRAY_BLANK_W -->mm blanks, <!-- BEGIN cdm:PROC_TRAY_SEAM_LAP -->42<!-- END cdm:PROC_TRAY_SEAM_LAP -->mm laps | `PROC_TRAY_PANEL_N`, `PROC_TRAY_BLANK_W`, `PROC_TRAY_SEAM_LAP` |

*Components: 16 ga 304 SS sheet, 3 panels from 60 × 120in sheets field-bolted at 2 shingle laps,
a brake-offset near-rim gutter on tapered HDPE gutter shims, a pressed pickup well in the middle panel, 5× tapered HDPE
slope shim strips, 2 loose gutter wheel bridges for the spray-bar carriages, ½" low-profile pickup strainer (Lifegard R441008) on ½" Sch-40
suction pipe, silicone seam sealant, M6×16 SS fasteners. No penetration of tray or container floor.
Permanently installed — no removal for transport mode conversion.*

*Reports: [Processing Tray & Spray Bar](processing-tray-and-spray-bar.md) §2/§5 (tray specification, HDPE shim slope, sump well, permanent installation, parts); [Processing System](water-system-report.md) §4.4 (processing tray & spray bar).*

*Diagrams: water system sheets 3-4 (WS), container floor plan (FP), assembly overview (AO), walkway sheet 2 (WK).*

### 1.17 Perimeter Walkway

| Parameter | Value | Constant |
|-----------|-------|----------|
| Walkway width | <!-- BEGIN cdm:WALKWAY_W -->300<!-- END cdm:WALKWAY_W -->mm | `WALKWAY_W` |
| Deck height | <!-- BEGIN cdm:WALKWAY_H -->140<!-- END cdm:WALKWAY_H -->mm | `WALKWAY_H` |
| Grate thickness (all sections) | <!-- BEGIN cdm:WALKWAY_GRATE_T -->25<!-- END cdm:WALKWAY_GRATE_T -->mm | `WALKWAY_GRATE_T` |
| Bracket vertical leg | <!-- BEGIN cdm:WALKWAY_BRACKET_H -->200<!-- END cdm:WALKWAY_BRACKET_H -->mm | `WALKWAY_BRACKET_H` |
| Bracket plate thickness | <!-- BEGIN cdm:WALKWAY_BRACKET_T -->7.94<!-- END cdm:WALKWAY_BRACKET_T -->mm | `WALKWAY_BRACKET_T` |
| Longest span between brackets | <!-- BEGIN cdm:WALKWAY_BRACKET_SPAN -->556<!-- END cdm:WALKWAY_BRACKET_SPAN -->mm | `WALKWAY_BRACKET_SPAN` (stations `WALKWAY_BRACKET_XS`) |
| Wall flat datum X (placeholder, measure the container) | <!-- BEGIN cdm:CONTAINER_FLAT_X -->2,442<!-- END cdm:CONTAINER_FLAT_X -->mm | `CONTAINER_FLAT_X` |
| Right-walkway L-angle grate bearer | 1×1×3/16in steel angle | prose — [walkway-report §4.4](walkway-report.md); no constant (#26) |
| Near walkway Yd | <!-- BEGIN cdm:WALKWAY_NEAR_YD -->0<!-- END cdm:WALKWAY_NEAR_YD -->mm | `WALKWAY_NEAR_YD` |
| Far walkway Yd | <!-- BEGIN cdm:WALKWAY_FAR_YD -->2,062<!-- END cdm:WALKWAY_FAR_YD -->mm | `WALKWAY_FAR_YD` |
| Left walkway X | <!-- BEGIN cdm:WALKWAY_LEFT_X -->280<!-- END cdm:WALKWAY_LEFT_X -->mm | `WALKWAY_LEFT_X` |
| Left walkway unsupported span | <!-- BEGIN cdm:WALKWAY_LEFT_SPAN -->1,762<!-- END cdm:WALKWAY_LEFT_SPAN -->mm | `WALKWAY_LEFT_SPAN` |
| Right walkway X | <!-- BEGIN cdm:WALKWAY_RIGHT_X -->4,329<!-- END cdm:WALKWAY_RIGHT_X -->mm | `WALKWAY_RIGHT_X` |

*Components: Near/far: 25mm grating on 8mm gusset brackets bolted to the corrugated wall's inner flats.

Right: cantilever rectangle — a closed 2×1×0.120in steel frame (2 long beams at X=4329/4574 +
2 end beams) picked up at mid-span by 2 arms cantilevering off the IBC corridor uprights (half-lapped
where the long beams cross), on wall cleats at the left corners and combined corner plates (shared with
the bottom film rail BR) at the right corners. No floor contact, no roof penetrations — clears IBC stack entirely.

Left: lift-out 25mm grating on 5 fixed floor-leg cantilever brackets (no wall brackets —
panel conflict); the grate lifts out before the panel swings to transport, the brackets stay
bolted to the floor outside the tray. 4 removable sections.*

*Reports: [Walkway](walkway-report.md) §3/§4/§5/§8 (near/far wall-cantilevered, right cantilever rectangle, left removable lift-out, grating spec).*

*Diagrams: walkway sheet 1 cross-section (WK), walkway sheet 2 plan view (WK), container floor plan (FP), hinged panel (HP).*

---

## 2. Script and Diagram Index

Every generator script, its output PNGs, and the subsystems it renders.

| Abbr | Generator script | PNG files produced | Subsystems drawn |
|------|-----------------|-------------------|-----------------|
| **FP** | `generate_floorplan_diagram.py` | `diagrams/container-floorplan.png` | 1, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 17 |
| **LOS** | `generate_line_of_sight.py` | `diagrams/line-of-sight.png` | 1, 2, 3, 5, 9, 10, 11, 12, 13, 14 |
| **AO** | `generate_assembly_overview.py` | `diagrams/assembly-overview.png`<br>`diagrams/assembly-overview-fp.png`<br>`diagrams/assembly-overview-plan.png` | 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| **AF** | `generate_assembly_fabrication.py` | `diagrams/assembly-fab-sheet1.png`<br>`diagrams/assembly-fab-sheet2.png` | 1, 2, 3, 5, 6, 8, 9, 10, 11, 12, 13 |
| **FPM** | `generate_film_plane_mechanism.py` | `diagrams/film-plane-e1.png`<br>`diagrams/film-plane-e3.png`<br>`diagrams/film-plane-e5.png`<br>`diagrams/film-plane-e7.png` | 1, 2, 3 |
| **FPD** | `generate_film_plane_distortion.py` | `diagrams/film-plane-distortion-r0.png` – `r5.png`<br>`diagrams/film-plane-distortion-summary.png` | 3 (optical simulation) |
| **ES** | `generate_electrical_diagram.py` | `diagrams/electrical-sheet1.png`<br>`diagrams/electrical-sheet2.png` | 1, 7, 8, 9, 10 |
| **WS** | `generate_water_system.py` | `diagrams/water-system-sheet1.png`<br>`diagrams/water-system-sheet2.png`<br>`diagrams/water-system-sheet3.png`<br>`diagrams/water-system-sheet4.png` | 1, 10, 11, 12, 13, 16 |
| **HP** | `generate_hingepanel_diagram.py` | `diagrams/hingepanel-sheet1.png`<br>`diagrams/hingepanel-sheet2.png`<br>`diagrams/hingepanel-sheet3.png`<br>`diagrams/hingepanel-sheet4.png` | 1, 5, 6, 17 |
| **LT** | `generate_ventilation_diagram.py` | `diagrams/ventilation-sheet1.png`<br>`diagrams/ventilation-sheet2.png` | 1, 5, 6, 7, 8 |
| **PDH** | `generate_pinhole_disc_holder.py` | `diagrams/pinhole-disc-holder-sheet1.png` … `sheet7.png` | 2, 4 |
| **WK** | `generate_walkway_diagram.py` | `diagrams/walkway-sheet1.png`<br>`diagrams/walkway-sheet2.png`<br>`diagrams/walkway-sheet3.png`<br>`diagrams/walkway-sheet4.png`<br>`diagrams/walkway-sheet5.png`<br>`diagrams/walkway-sheet6.png`<br>`diagrams/walkway-sheet7.png`<br>`diagrams/walkway-sheet8.png`<br>`diagrams/walkway-sheet9.png`<br>`diagrams/walkway-sheet10.png` | 1, 16, 17 |
| **SC** | `generate_portrait_viz.py` | `diagrams/portrait-camera-schematic.png`<br>`diagrams/portrait-scale-comparison.png` | 1, 2 (optical visualization) |

> **FPM / FPD — rigid-plane slide-and-clamp corners:** the film-plane mechanism sheets and optical-distortion renders show the **fixed-size rigid plane on slide-and-clamp corners** — **axis tilt/swing** about the plane center (foreshortening, not growth), tilt ±40° / swing ±28°, single rigid ACM backing, a 304 flat-bar Z/X cross-slide at each corner, and a single-axis envelope (FPD C0–C5). `generate_film_plane_mechanism.py` uses `rigid_corners3d`/`tilt_edge`/`swing_edge` (asin, not atan) and reads `MAX_TILT_DEG`/`MAX_SWING_DEG` from `tbs_constants.py`. Consistent with `film-plane-mechanism-report.md`, `master-shopping-list.md`, `project-cost-breakdown.md`, and `models/film-plane-mechanism.skp`.

---

## 3. Dependency Matrix

✓ = this subsystem is drawn in this diagram group. Re-run all ✓ scripts when the subsystem changes.

| Subsystem | FP | LOS | AO | AF | FPM | FPD | ES | WS | HP | LT | PDH | PD | SC | WK |
|-----------|:--:|:---:|:--:|:--:|:---:|:---:|:--:|:--:|:--:|:--:|:---:|:--:|:--:|:--:|
| **1** Container | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ |
| **2** Optical Aperture | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | | ✓ | ✓ | ✓ | |
| **3** Film Plane Mech | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | | | | |
| **4** Pinhole Disc Holder | | | | | | | | | | | ✓ | | | |
| **5** Light Trap Drum | ✓ | ✓ | ✓ | ✓ | | | | | ✓ | ✓ | | | | |
| **6** Hinged Panel | | | ✓ | ✓ | | | | | ✓ | ✓ | | | | |
| **7** Ventilation | ✓ | | ✓ | | | | ✓ | | | ✓ | | | | |
| **8** Evap Cooler | ✓ | | ✓ | ✓ | | | ✓ | | | ✓ | | | | |
| **9** Electrical | ✓ | ✓ | ✓ | ✓ | | | ✓ | | | | | | | |
| **10** Pump Manifold | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ | | | | | | |
| **11** Blue Water (IBCs) | ✓ | ✓ | ✓ | ✓ | | | | ✓ | | | | | | |
| **12** Brown Water (IBC) | ✓ | ✓ | ✓ | ✓ | | | | ✓ | | | | | | |
| **13** Black Water (waste IBC) | ✓ | ✓ | ✓ | ✓ | | | | ✓ | | | | | | |
| **14** Zones / Layout | ✓ | ✓ | ✓ | | | | | | | | | | | |
| **15** Panel Swing Pivot | ✓ | | ✓ | | | | | | ✓ | | | | | |
| **16** Processing Tray | ✓ | | ✓ | | | | | ✓ | | | | | | ✓ |
| **17** Perimeter Walkway | ✓ | | | | | | | | ✓ | | | | | ✓ |

---

### 3.1 SketchUp 3D models

Each subsystem is also built in the SketchUp 3D model(s). When a subsystem's
constants change, **re-run the model(s) that contain it** (in addition to the 2D
scripts) so the 3D models stay in sync with the drawings — see the Workflow below.

| Model | Script | Output | Subsystems contained |
|---|---|---|---|
| **overview** | `src/models/generate_sketchup_model.py` | `models/overview.skp` + `src/models/overview.rb` | **1–18 (all)** — built as 25 tagged components (incl. lighting/wiring, spray-bar plumbing, fans, water hookups, the **ground solar array** (`solar_array()` + `tilted_slab()` — shared with the electrical model on a `Solar Array` tag), the `Combined Plate` tag). Its `spray_bar()` **reuses the spray-bar model's builders** (`generate_spraybar_model.build_beam/build_carriages/build_feed_pole`), and `light_trap_drum()` + `light_trap_frame()` **reuse the light-trap model's `lt.drum()` + `lt.door_frame()`** (the door frame + top/bottom seal lips that block light) — so all stay in sync; rebuild overview whenever the spray-bar **or** light-trap model changes. Its `walkways()` includes the wall-cantilevered **gusset brackets** (`walkway_brackets()`: near & far long walls at <!-- BEGIN fact:container_rib_spacing_mm -->457<!-- END fact:container_rib_spacing_mm -->mm rib centers — standard 8mm/150mm-leg/300mm-arm with 3× M12, the five widened EP/battery-zone brackets 10mm/200mm-leg/500mm-arm with 4× M12, per Sheet E2) that carry the near/far decks, AND the **left floor-leg cantilever brackets** (foot + 2×2 post + arm to X580, 3 extended to X880 on the punch-out), added by **reusing the walkway model's shared `left_floor_cantilevers()`** (lazy import) so the support design can't drift between the two models. **NB:** `walkway_brackets()` is still a parallel copy of the walkway model's `_cantilever_parts()` — keep the two in sync (see [[project-walkway-bracket-duplication]]). **NB2:** `electrical()` now draws the **EP enclosure internals** (ghosted IP65 shell + MPPT + Blue Sea 5026 fuse stack A–G + +/− busbars + m-Series disconnect + disconnect→busbar link) as a **parallel copy of the electrical model's `power_core()`** — keep the two in sync. The **BR film-plane rail anchor** (combined corner plate, shared with the walkway right beam) is drawn ONCE on its own **`Combined Plate`** tag (`fp_combined_corner_plates()`) and included in BOTH the **Film Plane & Pinhole** and **Walkways** scenes — so it reads with either subsystem without duplicating/z-fighting; in the overview `walkways()` calls `right_walkway_cantilever(include_combined=False)` to omit it there, while walkway.skp keeps it inline. **Scenes:** Overview (all, labels off) + **Labeled** — same view with in-model `add_text` callouts on the major system components (`overview_labels()`: 10 anchored to each instance's bounds top-center + 6 **point-anchored** via `OVERVIEW_POINT_LABELS` for items not a single instance — **SOLAR ARRAY** (exterior), **FAN A** (IBC end), **FAN B** (door end) [the two live in one "Fans A & B" component spanning both ends], the **BATTERY BANK** [inside the Electrical component], and the **CCT-E INVERTER**; on a `Labels` tag shown only in this scene; see [[feedback-3d-model-labels]]). The leader format is `(Δx,Δy,Δz)` mm so wall-mounted callouts (pinhole, spray bar) pull OUT toward the viewer clear of the container — keep Δz modest so the label isn't clipped past the geometry-framed camera. Plus 6 grouped subsystem scenes (labels off). |
| **spray-bar** | `src/models/generate_spraybar_model.py` | `models/spraybar.skp` + `src/models/spraybar.rb` | Spray-bar gantry detail — beam (**spans the full tray width, `PROC_TRAY_X±30`, matching the 2D `generate_spray_bar_diagram.py`; bugfix 2026-06-06 — the 3D beam had used the narrower `PROC_OPEN_X` print zone**) + side-mounted ¾" LDPE manifold + 39 90° down-jet nozzles (100mm pitch, in the open zone), wheel carriages (two slotted wings per carriage, a wheel up through each, formed axle saddles, top/bottom beam clamp plates — geometry from `SPRAY_CARRIAGE_*` / `SPRAY_CLAMP_*`), feed pole + ball joint with a **single center feed** into the side manifold, **processing tray** (floor + rim + sump). The two carriages are on their own **Carriage L / Carriage R** tags, and the small tray-floor reference patch is on its own **Tray Ref** tag (shown only in the carriage-only scenes — the Combined / Processing-Tray scenes have the real tray, so the ref patch no longer doubles up under the beam). **7 scenes:** Beam, Carriage Assembly, **One Carriage** (Carriage L only — no beam/tray, with a perpendicular close-up camera — `cdir`/standoff, not zoom_extents), Pole & Ball Joint, Processing Tray, Combined, **Labeled** (`spraybar_labels()` — `add_text` callouts; beam/carriage/nozzles/pole/manifold point-anchored; see [[feedback-3d-model-labels]]). The scene loop takes an optional `[x,y,z,standoff]` close-up target. **NB: avoid `"` in label text** — an unescaped quote closes the emitted Ruby string and silently corrupts the whole rebuild (hangs the send). Reads `SPRAY_BAR_*` and `PROC_TRAY_*` constants. |
| **ibc-stack** | `src/models/generate_ibc_model.py` | `models/ibc-stack.skp` + `src/models/ibc-stack.rb` | **v2 (`ibc-reconfig-v2`) — REBUILT 2026-06-14:** this is **THE canonical IBC 3D model** (the Sketchfab embed in `ibc-stacking-report.md`). Because it reuses the `ov` builders it now carries the full v2 design — `cp.frame()` = restraint DEEP 4-LEG BOX + exterior wall backing plates (was `ov.ibc_rack()`, a single front portal; before that a load-bearing platform), `ov.equipment_panel()` pulled **forward** to the corridor mouth (film-safe, X>4649), and the corridor + pinhole-wall plumbing (`cp.plumbing()` / `cp.drains_ports()` / `pw.kit()`): every tote connects through its **top cap** (a dip-tube draw + one inflow — X1 fill into the Blue caps, DV-01 recycle into IBC-3, the waste merge into IBC-4) + pumped X3/X4 drains. Re-sent + **`.skp` saved 2026-06-14** (the `ibc_labels()` panel-equipment anchors were moved forward to X≈4814–4854 to track the panel; Sketchfab re-upload is the manual step). IBC tote stacking arrangement at the IBC end. Reuses Overview builders: `ov.ibc_stack()` (4× 1,000L totes), `cp.frame()` (v2 restraint deep 4-leg box), `ov.equipment_panel()` (pump/filter), `ov.water_plumbing()`, `ov.water_hookups()` (exterior wall). Container is a low-alpha ghost. 5 tags (Context / IBC Tanks / IBC Frame / Plumbing & Panel / **Walkway Cantilever**) + a `Labels` tag. The **Walkway Cantilever** component (`ov.ibc_cantilever_arms()` — the 2 right-walkway support arms + upright clamps + M12 bolts that attach to the corridor uprights, rev12; single-sourced with the overview/walkway models). **4 scenes** in the web model (`src/cad/ibc_web.py`): Overview, **IBC Frame** (the frame + the attached walkway cantilever arms on the `Walkway Cantilever` tag; the straps and their end-wall rings are on `Tote Straps`, off in this scene), Plumbing & Panel, **Labeled** (`ibc_labels()` — `add_text` callouts on the `Labels` tag, shown only in this scene; 19 callouts split by side. **Container/front side:** the near-column totes (BROWN developer + BLUE #1), the **SUMP PICKUP** riser, the **TO SPRAY BAR** Blue feed, **IBC FRAME**, and the **wet-end panel equipment** pulled out the front laid out as the panel reads — two pump columns (left ACC-01/P-04/P-01, right P-05/P-03/P-02) + three filters F1/F2/F3 below (pumps/filters/accumulator only, no pipes/valves). **Sealed-end side** (right-hand column): the far-column totes (WASTE + BLUE #2) plus the exterior bulkhead ports **X1** (fresh fill), **X3** (Brown drain-out), **X4** (Waste drain-out). Per the project rule every .skp gets a Labeled scene — see [[feedback-3d-model-labels]]). Rebuild whenever those `ov` builders or the IBC/plumbing constants change. |
| **walkway** | `src/models/generate_walkway_model.py` | `models/walkway.skp` + `src/models/walkway.rb` | Processing-tray **perimeter walkway + how it's held up**, separated so the structure reads apart from the decks. 6 tagged components: **Walkways** (near + widened + far + left removable decks + drum-exit punch-out + the **right walkway grate** — `ov.right_walkway_grate()`, moved onto this tag so the Right Cantilever scene reads as bare structure); **Right Cantilever** (the IBC-end cantilever frame — `ov.right_walkway_cantilever(include_grate=False)`: 2×1×0.120in steel frame — continuous inner long beam + outer long beam in 2 segments (open corridor bay ~170mm between the arms, so the ribbon pipes cross clear) + 2 end beams — + 2 center arms off the IBC corridor uprights (half-lapped at the long beams) + wall cleats at the left corners + combined corner plates at the right corners shared with the bottom film rail BR (`ov.fp_combined_corner_plate`), with a ghost of the IBC uprights + BR rail for context — the GRATE is on the Walkways tag, not here); **Cantilevers** (near/far wall-cantilevered gusset brackets carrying the near/far decks, with the **exterior** detail — reinforcing plate + through-bolts, hex heads outside; standard brackets 8mm/150mm-leg/300mm-arm with **3× M12** triangular, the five widened EP/battery-zone brackets (near, X 1155–2983) 10mm/200mm-leg/500mm-arm with **4× M12** rectangular — matching Sheet 7); **Left Support** (removable lift-out grate on **5 floor-leg cantilever brackets** bolted to bare floor outside the tray — foot + 2×2 post + arm Z75–115 to X580, 3 extended to X880 on the punch-out, passing 15mm over the spray bar; enabled by the +50mm walkway raise); **Processing Tray** (reuses `ov.processing_tray()`); plus a **Cantilever Types** tag/component — ONE of each unique wall-support bracket built side-by-side on the near wall by `cantilever_types()`: STANDARD + WIDENED cantilevers (reuse the extracted `_cantilever_parts()` helper that also builds the in-situ `cantilevers()`) and the **FLOOR-LEG CANTILEVER** (`_floor_cant_type_parts()`, the same bracket `left_support()` builds — the left removable walkway's support, **rev 2026-06-07**: a foot plate + 2×2×0.120in steel SHS post on bare floor outside the tray + an arm (Z75–115, 40mm deep) reaching the grate inner edge X580, extended to X880 on the 3 punch-out brackets, passing 15mm over the floor-level spray bar — enabled by the +50mm walkway raise. Geometry from `LEFT_WK_CANT_*` constants; matches 2D walkway Sheet 4 / Detail D). **PLUS the rev12 right-walkway support brackets** (catalog stations X6000/7000/8000): the **WALL CLEAT** (`ov._rwk_wall_cleat`, left corners), the **COMBINED CORNER PLATE** (`ov.fp_combined_corner_plate` with a `cx` override, right corners — shared with the BR film rail), and the **CENTER CANTILEVER ARM** (`_rwk_arm_type_parts`, off an IBC corridor upright). Shown only in the Cantilevers scene. Container is a low-alpha ghost so the exterior braces + bolt-throughs show. **7 scenes:** **Combined**, **Labeled** (`walkway_labels()` — `add_text` callouts on a `Labels` tag, decks/cantilevers/support point-anchored since they're paired/perimeter; camera pulls back `zoom(0.72)`; see [[feedback-3d-model-labels]]), **Walkway** (all decks), **Near/Far Cantilevers** (the brackets in situ), **Right Cantilever** (only the right walkway support — near/far/left `Walkways` tag off), **Left Support**, and **Cantilevers** (one of each unique bracket type isolated with the wall hidden + a per-scene close-up camera + type-spec callouts on the `Cantilever Types` tag, ordered left→right: the left removable walkway's **floor-leg cantilever** (2×2 post on bare floor + arm Z75–115 to X580, extended to X880 on the punch-out), the **standard** cantilever (8mm/150/300/3×M12), the **widened** cantilever (10mm/200/500/4×M12), and the three rev12 **right-walkway brackets** — wall cleat, combined corner plate, center cantilever arm — with the camera re-centered + pulled back to frame the full row). Reads `WALKWAY_*`, `PROC_TRAY_*`, `LEFT_WK_*`. The floor-leg cantilever design (rev 2026-06-07, with the +50mm walkway raise + panel/drum + film-plane-bottom raise) is fully propagated to both 3D models (re-sent), the 2D `generate_walkway_diagram.py` (Sheets 1/4/5/6/9), master-shopping-list, and project-cost-breakdown. |
| **film-plane-mechanism** | `src/models/generate_film_plane_mechanism_model.py` | `models/film-plane-mechanism.skp` + `src/models/film-plane-mechanism.rb` | The **built single-corner mechanism in fabrication detail** (renamed from `corner-gimbal` 2026-07; Sketchfab UID 572b4aaa…). One corner's full load path: 6061 angle frame → **304 SS corner plate** → **Belden SSNBUJ750x3/8KB U-joint** (input stub clamped to the X/swing slide by a **McMaster 4040N12 304 shaft support**; output stub to the plate by a countersunk cap screw) → **304 flat-bar X (swing) + Z (tilt) slides** → **acetal 4-wheel skate** (Ø32 wheels) → **6061-Al U-channel rail**. Both rail pairs 3×1.5 **web-vertical** (bottom = weight; top = guide, the SAME captured skate — keeper/capture rollers react the plane's tip-force, not gravity; 2026-08-10, reconciles the model to FP_H=2094); left rail = **transport drop-in** (stub + welded bridge ON TOP + flush locating pin + bottom support bridge + pinhole gusset), right = flanged wall-to-wall. Top rail dropped 44mm (local `PZ_HB_TOP`) for 25mm ceiling clearance; corner plate raised to 25mm walkway clearance. Reads `tbs_constants` geometry (`C_HGT`, `RAIL_OFF_BOT`, `CD/CW_*`). **3D detail companion to 2D Sheets 3/4/5/8/9** — this is now the SOLE dedicated film-plane 3D model (the older whole-plane `film-plane.skp` was retired 2026-07-20; `overview.skp` still carries the film-plane geometry inline at container scale). Scenes with per-part `add_text` labels. |
| **lighttrap** | `src/models/generate_lighttrap_model.py` | `models/lighttrap.skp` + `src/models/lighttrap.rb` | **Single interactive cargo-door-end model** (rev10 — the cargo panel + drum SWING 56° about a vertical Ø89 CHS pivot post; consolidates the former separate operating + transport models into one .skp via Dynamic Components). **Static parts:** ghosted container stub (ends at the door plane X=0 so the bay/drum/doors read as protruding beyond it), fixed RHS **door frame** (`door_frame()`), the **fixed pivot axle** (`axle()` — Ø89 CHS post + thrust collar + Ø220 thrust / Ø120 journal bearings), the two **FIXED panel strips** (`near_leaf()` Yd0–180 + `far_leaf()` at the pivot, each with perimeter EPDM + the vertical cut seal), the **removable left film-plane rails** on drop-in **saddles** (`_rail_saddle()`), **wall anchors** + stay eyes (`wall_anchors()`), and partial **processing tray**. **Two Dynamic Components** (click with SketchUp's Interact tool): **(1) Panel Swing** — the swinging assembly (the swinging center+corner panel leaves + `pivot_link()` hub + 2 cam latches (1619A74), B2 **punch-out bay** `bay()` offsetting the drum to X=−400, the **housed revolving-door light lock** Ø800 housing + C-shell drum [the rotor is **baked static** as `drum_rotor()` so the nested DC doesn't reset] + seals + pull handle, **Fan B**, the **drum support cage** `drum_frame()`, the stay hooks `frame_hooks()`, **plus a nested "Lift-out Walkways" child** — `liftout_walkways()` builds the amber removable left walkway + drum-exit punch-out + near door-end band at world coords, carrying `_hidden_formula = "PanelSwing!swing>0.5"` so the lift-out decks **disappear once the panel swings past half-open** (lifted out for transport) and reappear when closed; these were moved out of the static `context()`/`walkways_partial()` so they draw once) animates **RotZ 0↔56°** about the pivot (operating↔transport); **(2) Cargo Doors** — a parent DC whose `shut` attribute drives two leaf children's `RotZ` (`door_leaf_local()`), swinging both ISO leaves 0↔±180° (closed↔open). Fan B **reuses the Overview's shared `fan_duct()`**, and its **flexible connector** is shown: a **static** wall box (`fan_b_box()`, Cct B termination — stays put when the panel swings) plus an orange **curly coil cable** (`fan_b_cable()` → `ov.ruby_coil_cord`) that lives in a **third child DC ("Fan B Cable")** carrying `_hidden_formula = "PanelSwing!swing>0.5"`, so the coil is **shown only when the door is closed** (plugged box→fan) and **hides when the panel swings open** (unplugged for transport) — same soft-cord convention as the overview/electrical models. Reads `DRUM_*`, `PANEL_*`, `FAN_B_*`, `BAY_*`, `PIVOT_X`/`PIVOT_YD`, `SWING_LOCK_DEG`, `PANEL_CUT_YD`. **Requires the Dynamic Components extension** for the click behavior — it does **not** carry to Sketchfab web embeds (those render a static pose). Static parts + 2 DCs, **2 scenes**: the interactive swing scene + a **Labeled** scene (`lighttrap_labels()` / `LIGHTTRAP_LABELS` + `LIGHTTRAP_POINT_LABELS` — `add_text` callouts on a `Labels` tag, drum/Fan B point-anchored since they're nested in the Panel Swing DC; the camera pulls back `zoom(0.62)` so callouts have margin). Per the project rule, every new .skp gets a Labeled scene — see [[feedback-3d-model-labels]]. **Rebuild whenever those constants or the shared builders change.** |

| **electrical** | `src/models/generate_electrical_model.py` | `models/electrical.skp` + `src/models/electrical.rb` | **Power-system focused model** (the missing subsystem) — solar generation → storage → distribution → loads. A **ghosted IP65 enclosure with distinct internals** (`power_core()`: MPPT 100/50, Blue Sea 5026 fuse block, +/− busbars, m-Series rotary main disconnect) — this internals geometry is now **DUPLICATED into the overview's `ov.electrical()`** (keep the two in sync; the overview omits the battery main cables + circuit routing this model adds), the **battery** (`battery()`: 100Ah pack + ghosted 2nd + ML-RBS contactor + MRBF main fuse), the **external power panel** (`external_panel()`: MC4 PV ×3, NEMA shore inlet, **GFCI cooler outlet**, exterior E-stop), the **Circuit-E inverter** (`inverter()`, reuses `INVERTER_*`), the **ground solar array** (reuses **`ov.solar_array()`** + `ov.tilted_slab()` — 3×200W on a 30° tilt frame, exterior/door-end clear of the pinhole sightline, + PV run to the panel; now shared with the overview), and **`circuit_runs()`** — the 40×25 ceiling trunking spine + **7 color-coded circuits A–G** routed fuse-block→trunking→each load. `context()` is a full-length ghost container + faint ghost loads (Fan A/B, pump cluster, 3× LED, 3× safelight) that anchor the circuit runs. Reuses `ov` helpers (`ruby_box`/`ruby_cylinder`/`ruby_pipe_run`/**`ruby_coil_cord`**/`component`/`mm`/`hex_to_rgb`/`shared_mat_name`/colors) + the scene/camera/send scaffold. **Soft-vs-hard convention:** rigid conduit/wiring uses `ruby_pipe_run` (smooth orthogonal tube + elbows); FLEXIBLE connectors use the shared **`ruby_coil_cord`** helper (thin helical "curly cord", color still encodes the circuit) — applied to the PV lead (array→panel, via `ov.solar_array`), the Cct-E cooler cord, and the Fan B box→fan jumper in BOTH models; keep the two in sync. 8 tags (Context / Solar Array / Power Core / Battery / External Panel / Inverter / Circuit Runs / **Labels**). **5 scenes:** Combined, **Power Core** (enclosure internals + battery, per-scene zoom camera), **Distribution** (circuit runs + core + battery), **External Panel** (panel + solar, per-scene zoom), **Labeled** (`elec_labels()` — point-anchored `add_text` callouts on the Labels tag; see [[feedback-3d-model-labels]]). Reads `EP_*`, `BA_*`, `PWR_PANEL_*`, `INVERTER_*`, the new `SOLAR_*` + enclosure-internals constants (`ENCL_SHELL_D`/`MPPT_*`/`FUSEBLK_*`/`BUSBAR_*`/`DISCONNECT_*`/`CONTACTOR_*`/`MRBF_*`), and load positions (`FAN_A_*`/`FAN_B_*`/`EQPANEL_X`). Rebuild whenever those constants change. 3D companion to the 2D `generate_electrical_diagram.py` (Sheet 6 is the external power panel, folded in from the retired `generate_power_panel_diagram.py`). |

| **construction** | `src/models/generate_construction_model.py` | `models/construction.skp` + `src/models/construction.rb` | **Phased BUILD-ORDER validation model** (Sketchfab UID `dcc54fb3d02e46c3ab070dd49adc5d1e`; the embed in [construction-report.md](construction-report.md) §9). REUSES the Overview + panel + walkway builders (`ov`/`cp`/`pw`/`wm`/`em`) staged by install order — a single `STEPS` list (phase, step-id, tag, label, body-thunk) drives everything; a scene per phase shows the model built up cumulatively through that phase. **Four phases are click-to-build Dynamic Components** (`DC_PHASES = 1,3,4,5`; Phase 2 = re-measure, no geometry). With the Interact tool each phase scene opens showing only its **first (minimal) step**, with every prior phase drawn as an inert **ghosted static copy** (`P{n}-static` tags, `onclick=nil`); each click reveals the next sub-step in order. Prior-phase context is ghosted via `ov.muted(mute, alpha, force=True)` — the `force` mode makes the context's mute/alpha WIN over builders that hardcode their own (e.g. `ibc_stack(alpha=0.85)`), and `mute_hex` collapses ALL ghost colors to one `GHOST_HEX` gray so the faded context shares essentially ONE material (keeps the model under Sketchfab's ~100-material cap — full per-part ghosts blew it to 144). **Per-step granularity comes from builder splits that all default to byte-identical output, so overview.skp + water are untouched:** `ibc_stack(cols=near/far)`, `fans(which=A/B)`, `fan_wiring(which=A/B, a_to_ep=)`, `walkway_brackets(which=near/far)`, `film_plane_mechanism(part=beams/plane)`, `cp.frame(part=posts/rails)`, `cp.plumbing(part=corridor/sump)`, `pw.kit(part=skid/recycle/waste/brown_ribbon)`, `pw.panel_power(include_switch=, part=corridor/ep_link)`, `em.external_panel(include_estop=, include_disconnect=)` + `external_estop()`/`pv_disconnect()`. These splits encode the build order — cross-corridor lines (blue recycle, gray waste, brown-suction ribbon) and the purple Cct-C wiring + Fan A's Cct-A cable are **pre-run to the pinhole wall / EP drop in Phase 1**, connected in their later phases. The model builds **every Overview component EXCEPT four deliberate omissions** that would only obstruct the build view: the **container shell** (floor-only context, for orbit access), the **optical cone** (non-physical guidance geometry), the **solar array**, and the **evap cooler**. **Requires the Dynamic Components extension** for click behavior (Sketchfab web embeds render a static pose). Rebuild whenever any reused builder, the `STEPS` list, or the install order changes. **The build order of record is [construction-report.md](construction-report.md) §4–§8; `src/cad/construction_web.py` (the build123d model) follows it:** film-plane far-left flanges at 1.9, top beams at 3.6, bottom beams at 5.2, each right one with its skate already on it, the rest of the carriages and the rack-back stops at 5.3. This older script still puts all four beams in at one step, 3.8. Operational note: verifying a DC by setting its `step` via `eval_ruby` mutates the live model — always `--send` clean afterward (see [[reference_dc_step_walking_pollutes_live_model]]). |

*As more models are added, list them here with the subsystems each contains, so a
constants change re-runs only the affected models.*

---

## 4. Change Propagation Guide

When a constant in `tbs_constants.py` changes, re-run every script that reads it
**and re-run any SketchUp model that contains the affected subsystem**, then commit
the updated PNGs and `*.skp`/`*.rb` alongside the constant change.

> **This used to be a hand-maintained `constant → scripts` table — it is now COMPUTED, so it
> can't drift.** The machine source is **`dependencies.yml`** (the validated `script → output-file`
> graph; `deps.py` loads it, `lint.py` validates it). To see what a given constant change cascades to:
>
> ```bash
> python3 src/generators/lint.py --cascade <CONSTANT_NAME>   # e.g. PROC_TRAY_X_R
> ```
>
> It greps every script that reads the constant and lists the exact PNGs / `.skp` / `.rb` each writes.
> And the **pre-commit linter enforces it**: stage a `tbs_constants.py` change without the regenerated
> outputs and the *missing-cascade* check names the specific files you still need to regenerate + stage
> (see `drift-reduction-plan.md`). So you no longer read a table to find the cascade — the tooling computes it.

### Workflow

```
1. Edit tbs_constants.py
2. python3 tbs_constants.py          # verify no errors, check derived values in summary
2b. python3 src/generators/lint.py --cascade <CONSTANT>   # lists the exact scripts + outputs to re-run
3. python3 generate_<affected>.py    # for each affected 2D script the cascade named
4. Re-run affected SketchUp model(s) (§3.1):
     python3 src/models/generate_sketchup_model.py --save --send
   # regenerates overview.rb + re-sends to SketchUp; save the .skp
5. Visually inspect updated PNGs in docs/assets/ AND the SketchUp model
6. bash scripts/publish.sh --build           # verify zero MkDocs warnings
7. python3 src/generators/manifest.py --update   # refresh the model source_hash in dependencies.yml
8. git add src/generators/tbs_constants.py docs/assets/*.png models/*.skp src/generators/dependencies.yml && git commit -m "..."   # NOT the .rb (gitignored)
9. bash scripts/publish.sh                   # deploy
```

## 5. See Also

- [Dimension Audit](component-dimension-audit.md) — purchased-part vs datasheet reconciliation
- [Plywood Cut Sheets](plywood-cut-sheets.md) — a worked single-source example (cut dims from `tbs_constants`)
- [Engineering Overview](engineering-diagrams.md) — the systems these components build
