<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Weight Distribution Analysis

## 1. Purpose

This report gives the weight of TBS-001 and how it is distributed:

- Total weight of the container with all equipment installed (dry)
- Total weight with all liquids added (camera ready)
- Weight distribution (front-back, left-right) for the four states: dry, loaded transport, camera ready and materials exhausted
- Center-of-gravity (CG) position and migration between states
- ISO container gross weight compliance verification

The analysis is essential for transport planning, trailer axle placement,
structural assessment, and understanding how the system's weight distribution
changes during a photographic session.

---

## 2. Container Baseline

| Parameter | Value | Source |
|-----------|-------|--------|
| Container type | 20 ft standard ISO | ISO 668 |
| Tare weight (empty container) | <!-- BEGIN weight:wt-tare-kg -->2,350<!-- END weight:wt-tare-kg --> kg (<!-- BEGIN weight:wt-tare-lb -->5,180<!-- END weight:wt-tare-lb --> lbs) | [Hapag-Lloyd 20' Standard](https://www.hapag-lloyd.com/en/products/fleet/container/20-foot-standard.html) |
| Max gross weight | <!-- BEGIN weight:wt-gross-kg -->30,480<!-- END weight:wt-gross-kg --> kg (<!-- BEGIN weight:wt-gross-lb -->67,200<!-- END weight:wt-gross-lb --> lbs) | [Hapag-Lloyd 20' Standard](https://www.hapag-lloyd.com/en/products/fleet/container/20-foot-standard.html); ISO 668 |
| Max payload | <!-- BEGIN weight:wt-payload-kg -->28,130<!-- END weight:wt-payload-kg --> kg (<!-- BEGIN weight:wt-payload-lb -->62,020<!-- END weight:wt-payload-lb --> lbs) | Gross − tare |
| Interior dimensions | 5,893 × 2,362 × 2,388mm | ISO 668 |

---

## 3. Component Weight Inventory

All weights are calculated from first principles (material density × volume)
unless a specific report value is cited. Material densities used:
mild steel 7,850 kg/m³, 304 SS 7,930 kg/m³, aluminum 2,700 kg/m³,
exterior plywood 600 kg/m³, HDPE (all light-lock plastic skin) 950 kg/m³,
water 1,000 kg/m³.

### 3.1 Container

| Component | Weight (kg) | Position | Calculation Basis |
|-----------|------------|----------|-------------------|
| Container shell (excl. doors) | <!-- BEGIN weight:wt-c-container-shell -->2,070<!-- END weight:wt-c-container-shell --> | Full footprint | Hapag-Lloyd 20ft standard tare (<!-- BEGIN weight:wt-tare-kg -->2,350<!-- END weight:wt-tare-kg --> kg) minus doors (280 kg) |
| Cargo door — near leaf | <!-- BEGIN weight:wt-c-cargo-door-near -->140<!-- END weight:wt-c-cargo-door-near --> | Closed: X=−100 to −40 / Open: along near wall | ISO door leaf, ~140 kg each |
| Cargo door — far leaf | <!-- BEGIN weight:wt-c-cargo-door-far -->140<!-- END weight:wt-c-cargo-door-far --> | Closed: X=−100 to −40 / Open: along far wall | ISO door leaf, ~140 kg each |

### 3.2 Structural Components

| Component | Weight (kg) | X Range (mm) | Yd Range (mm) | Calculation Basis |
|-----------|------------|-------------|---------------|-------------------|
| Hinged panel (incl. Ø800 housing + punch-out bay) | <!-- BEGIN weight:wt-c-hinged-panel -->139<!-- END weight:wt-c-hinged-panel --> | 0–80 (deployed); swung ~56° about the pivot (transport) | 0–2,362 | Framed panel: 1/8" HDPE plastic skins + 18mm-ply Fan-B mount band + HDPE-skinned 6061 Al stiffener-grid (1×1×1/8in) corner cores + 2×2×0.120in steel SHS center + bolted 5mm (3/16in) HDPE Ø800 housing + 1/8"-HDPE punch-out bay (first-principles). The Ø89 pivot post + bearings + cage are counted under "Swing pivot + cage hardware". See [Hinged Panel Report §2.4–2.5](hinged-panel-report.md) for the full movable-assembly breakdown |
| Light-trap drum (rotating) | <!-- BEGIN weight:wt-c-light-trap-drum -->55<!-- END weight:wt-c-light-trap-drum --> | 0–40 (deployed); swung ~56° about the pivot (transport) | 653–1,709 | Ø<!-- BEGIN fact:lt_drum_od_mm -->758<!-- END fact:lt_drum_od_mm --> C-shell, 1/8" HDPE plastic skin, no fins (suspended with panel) + 2× 8mm 6061-T6 Al end caps + rolled rim-angles + steel Ø75 stub shafts + 2× SKF 6215 bearings + the interior 40×40×5 SS pull-handle stile (bolts to the caps → rotates with the drum) + plugs + pull handle |
| Processing tray | <!-- BEGIN weight:wt-c-processing-tray -->124<!-- END weight:wt-c-processing-tray --> | 280–4,629 | 80–2,280 | 304 SS 1.5mm, 3 lapped panels ([Processing Tray Report](processing-tray-and-spray-bar.md)) |
| Near walkway | <!-- BEGIN weight:wt-c-near-walkway -->79<!-- END weight:wt-c-near-walkway --> | 580–4,629 | 0–300 | 10 brackets @ ~2.7 kg + 12.7 kg/m² GRP grating |
| Far walkway | <!-- BEGIN weight:wt-c-far-walkway -->79<!-- END weight:wt-c-far-walkway --> | 580–4,629 | 2,062–2,362 | Same as near walkway |
| Right walkway | <!-- BEGIN weight:wt-c-right-walkway -->45<!-- END weight:wt-c-right-walkway --> | 4,329–4,629 | 0–2,362 | Cantilever-rectangle: closed frame (2 long + 2 end beams) + 2 center cantilever arms off the IBC uprights (2×1×0.120in steel) + wall cleats + combined corner plates (shared with the BR film rail) + GRP grating |
| Left walkway | <!-- BEGIN weight:wt-c-left-walkway -->36<!-- END weight:wt-c-left-walkway --> | 280–580 | 0–2,362 | Removable lift-out: GRP grating + 5 floor-leg cantilever brackets (2×2 or 4×2in post + arm on bare floor outside the tray) + drum-exit punch-out (deeper grating) |
| Swing pivot + cage hardware | <!-- BEGIN weight:wt-c-swing-pivot-cage-hardware -->109<!-- END weight:wt-c-swing-pivot-cage-hardware --> | 0–400 | 700–2,287 | Rotation transport hardware: pivot bearings + collar + wall stays + rail saddles (estimates) + the welded 2×2×0.120in RHS drum support cage, taken member by member from the [Hinged Panel Report §2.4](hinged-panel-report.md#24-movable-panel-weight-breakdown) breakdown |
| Container mods | <!-- BEGIN weight:wt-c-container-mods -->65<!-- END weight:wt-c-container-mods --> | Distributed | Distributed | Light seal foam + reinforcement plates (estimate) |
| Film depth rails | <!-- BEGIN weight:wt-c-film-depth-rails -->18<!-- END weight:wt-c-film-depth-rails --> | 260–4,649 | 0–2,362 | 4× 6061-T6 Al U-channel 76×38×5mm (Grainger 795M51), fixed film-plane depth rails running wall to wall along the optical axis ([Film Plane Mechanism Report](film-plane-mechanism-report.md)) |
| Chem-prep shelf (fold-down, stowed) | <!-- BEGIN weight:wt-c-chem-prep-shelf-stowed -->6<!-- END weight:wt-c-chem-prep-shelf-stowed --> | 1,180–1,780 | 0–22 | Wall-hinged fold-down: 18mm UV-coated white ply (ply-primary, no steel/Al frame) + HDPE spill lip + continuous piano hinge + 2 stays ≈ 7 kg. Modeled **stowed** (folded up vs the pinhole wall) in all states; the ~25 kg deployed mixing load is a transient prep case (film plane parked) — see [Chemistry Prep Shelves §3](chemistry-prep-shelves.md) |
| **Structure subtotal** | **<!-- BEGIN weight:wt-cat-structure -->755<!-- END weight:wt-cat-structure -->** | | | |

### 3.3 Equipment

| Component | Weight (kg) | X Range (mm) | Yd Range (mm) | Calculation Basis |
|-----------|------------|-------------|---------------|-------------------|
| Electrical panel | <!-- BEGIN weight:wt-c-electrical-panel -->18<!-- END weight:wt-c-electrical-panel --> | 1,910–2,210 | 0–150 | Wall-mount distribution panel |
| Battery bank | <!-- BEGIN weight:wt-c-battery-bank -->10<!-- END weight:wt-c-battery-bank --> | 1,540–2,220 | 0–150 | 1× 100Ah LiFePO4 (standard build; the optional 2nd pack adds the same again) |
| Solar controller | <!-- BEGIN weight:wt-c-solar-controller -->2<!-- END weight:wt-c-solar-controller --> | 1,700–1,800 | 0–100 | MPPT charge controller |
| Plumbing — Corridor panel | <!-- BEGIN weight:wt-c-plumbing-corridor-panel -->49<!-- END weight:wt-c-plumbing-corridor-panel --> | 4,760–4,874 | 1,046–1,160 | Corridor plumbing panel from `plumbing_panel_mass.py`: plywood boards + 4× Shurflo 2088 (P-01/P-02/P-03/P-05, 2.18 kg each) + ACC-01 + water-filled pipe, fittings, valves and clips |
| Plumbing — Pinhole Wall panel | <!-- BEGIN weight:wt-c-plumbing-pinhole-wall-panel -->8<!-- END weight:wt-c-plumbing-pinhole-wall-panel --> | 3,300–4,016 | 12–196 | P-04 (tray-drain) + 3-stage Big Blue filter (dry); on the pinhole wall — est. |
| Film plane carriage | <!-- BEGIN weight:wt-c-film-plane-carriage -->56<!-- END weight:wt-c-film-plane-carriage --> | 260–4,649 | 2,212–2,312 | **3mm Dibond ACM backing sheet ≈36 kg (3.80 kg/m² × the FP_W×FP_H face — moves with the plane)** + plain 6061 Al angle frame (50.8×50.8×3.175mm; EXPENDABLE — kept aluminum for weight + cost, replace on pitting) + 58 nylon muslin clamps + 4 acetal skate carriages |
| Pinhole disc holder | <!-- BEGIN weight:wt-c-pinhole-disc-holder -->7<!-- END weight:wt-c-pinhole-disc-holder --> | 2,287–2,597 | -36–30 | Ø180×18mm Al front plate + Ø80 carrier + retaining ring + 4 thumb screws, on the steel wall adapter with the shutter's pipe, frame and dark slide (pinhole wall) |
| Fans (A+B) | <!-- BEGIN weight:wt-c-fans -->4<!-- END weight:wt-c-fans --> | End walls | Near corners | 2× 150mm axial panel fans |
| Baffle ducts | <!-- BEGIN weight:wt-c-baffle-ducts -->6<!-- END weight:wt-c-baffle-ducts --> | Distributed | Distributed | 2× galvanized steel baffle ducts |
| Blue IBC-1 (tote) | <!-- BEGIN weight:wt-c-blue-ibc-1-tote -->65<!-- END weight:wt-c-blue-ibc-1-tote --> | 4,693–5,893 | 46–1,046 | 1,000L caged composite tare (top tier, near) |
| Blue IBC-2 (tote) | <!-- BEGIN weight:wt-c-blue-ibc-2-tote -->65<!-- END weight:wt-c-blue-ibc-2-tote --> | 4,693–5,893 | 1,316–2,316 | 1,000L caged composite tare (top tier, far) |
| Brown IBC-3 (tote) | <!-- BEGIN weight:wt-c-brown-ibc-3-tote -->65<!-- END weight:wt-c-brown-ibc-3-tote --> | 4,693–5,893 | 46–1,046 | 1,000L caged composite tare (bottom tier, near) |
| Waste IBC-4 (tote) | <!-- BEGIN weight:wt-c-waste-ibc-4-tote -->65<!-- END weight:wt-c-waste-ibc-4-tote --> | 4,693–5,893 | 1,316–2,316 | 1,000L caged composite tare (bottom tier, far) |
| IBC restraint frame | <!-- BEGIN weight:wt-c-ibc-restraint-frame -->145<!-- END weight:wt-c-ibc-restraint-frame --> | 4,673–5,123 | 1,046–1,316 | 2×2×0.120in steel restraint-only deep 4-leg box (totes direct-stack cage-on-cage): 4 full-height uprights (front pair X4673 + back pair X5123) + top/bottom rings + 4 floor flange feet + **8 front retaining bars (2/tote face — doubled for the loaded-transport case)** + **8 identical 2-bolt wall joist hangers (through-bolted to 8 exterior backing plates, 16 penetrations)** + rear-panel brackets + **24 ¼in SBR friction pads** ([IBC Stacking Report](ibc-stacking-report.md)) |
| **Equipment subtotal** | **<!-- BEGIN weight:wt-cat-equipment -->565<!-- END weight:wt-cat-equipment -->** | | | |

### 3.4 Dry Weight Summary

| Category | Weight (kg) | % of Dry Total |
|----------|------------|---------------|
| Container (shell + doors) | <!-- BEGIN weight:wt-cat-container -->2,350<!-- END weight:wt-cat-container --> | <!-- BEGIN weight:wt-pct-container -->64.0<!-- END weight:wt-pct-container -->% |
| Structure | <!-- BEGIN weight:wt-cat-structure -->755<!-- END weight:wt-cat-structure --> | <!-- BEGIN weight:wt-pct-structure -->20.6<!-- END weight:wt-pct-structure -->% |
| Equipment | <!-- BEGIN weight:wt-cat-equipment -->565<!-- END weight:wt-cat-equipment --> | <!-- BEGIN weight:wt-pct-equipment -->15.4<!-- END weight:wt-pct-equipment -->% |
| **Total dry** | **<!-- BEGIN weight:wt-total-dry -->3,670<!-- END weight:wt-total-dry -->** | **100%** |

**Grating weight assumption:** 1" (25mm) molded GRP (fiberglass) grating, vinyl-ester resin with
a grit top, weighs ≈12.7 kg/m² (McNichols MS-S-100, 2.60 lb/sf) over the 4.14 m² of deck. GRP is
specified for corrosion immunity in the wet photo-chemistry environment. 1" is the thinnest molded
grating made, so the deck sits at 140mm (115mm support arm + 25mm grate).

---

## 4. Liquid States

### 4.1 Camera Ready (Full Blue IBCs)

All wash water loaded in the two top-tier Blue IBCs. Bottom-tier Brown and
Waste IBCs are empty. Processing tray is empty (water is pumped to the tray
during processing, not pre-loaded).

| Liquid | Volume (L) | Weight (kg) | Position | Tier |
|--------|-----------|------------|----------|------|
| Blue IBC-1 water | 900 | 900 | X=4,693–5,893, Yd=46–1,046 | Top (Z=1,310–2,113) |
| Blue IBC-2 water | 900 | 900 | X=4,693–5,893, Yd=1,316–2,316 | Top (Z=1,310–2,113) |
| **Total liquid** | **1,800** | **1,800** | | |

**Total loaded weight: <!-- BEGIN weight:wt-total-loaded -->5,470<!-- END weight:wt-total-loaded --> kg** (<!-- BEGIN weight:wt-total-dry -->3,670<!-- END weight:wt-total-dry --> dry + 1,800 liquid)

### 4.2 Materials Exhausted (Ready for Resupply)

After a full session, wash water has been consumed and redistributed.
Blue IBCs are empty; Brown (recycled) and Waste IBCs hold the ~<!-- BEGIN fact:recovered_l -->1,245<!-- END fact:recovered_l -->L
recovered (~<!-- BEGIN fact:collection_fill_l -->622<!-- END fact:collection_fill_l -->L each). The processing tray has been drained; the other
~<!-- BEGIN fact:lost_l -->465<!-- END fact:lost_l -->L was lost to the open process (evaporation, wet-print carryout,
unrecovered residual — see [water-system report §3](water-system-report.md)).

| Liquid | Volume (L) | Weight (kg) | Position | Tier |
|--------|-----------|------------|----------|------|
| Brown IBC-3 water | 630 | 630 | X=4,693–5,893, Yd=46–1,046 | Bottom (Z=150–712) |
| Waste IBC-4 water | 630 | 630 | X=4,693–5,893, Yd=1,316–2,316 | Bottom (Z=150–712) |
| Processing tray | — | 0 | Drained | — |
| **Total liquid** | **1,260** | **1,260** | | |

**Total exhausted weight: <!-- BEGIN weight:wt-total-exhausted -->4,930<!-- END weight:wt-total-exhausted --> kg** (<!-- BEGIN weight:wt-total-dry -->3,670<!-- END weight:wt-total-dry --> dry + 1,260 liquid)

### 4.3 State Comparison

| State | Total (kg) | X_cg (mm) | Yd_cg (mm) | Z_cg (mm) | Front/Rear | Near/Far |
|-------|-----------|-----------|------------|-----------|------------|----------|
| Dry (Transport) | <!-- BEGIN weight:wt-dry-total -->3,670<!-- END weight:wt-dry-total --> | <!-- BEGIN weight:wt-dry-x -->2,747<!-- END weight:wt-dry-x --> | <!-- BEGIN weight:wt-dry-yd -->1,209<!-- END weight:wt-dry-yd --> | <!-- BEGIN weight:wt-dry-z -->1,076<!-- END weight:wt-dry-z --> | <!-- BEGIN weight:wt-dry-fr -->53.1<!-- END weight:wt-dry-fr -->/<!-- BEGIN weight:wt-dry-rr -->46.9<!-- END weight:wt-dry-rr -->% | <!-- BEGIN weight:wt-dry-nr -->48.3<!-- END weight:wt-dry-nr -->/<!-- BEGIN weight:wt-dry-fa -->51.7<!-- END weight:wt-dry-fa -->% |
| Loaded Transport (Blue full) | <!-- BEGIN weight:wt-loadedtx-total -->5,470<!-- END weight:wt-loadedtx-total --> | <!-- BEGIN weight:wt-loadedtx-x -->3,584<!-- END weight:wt-loadedtx-x --> | <!-- BEGIN weight:wt-loadedtx-yd -->1,200<!-- END weight:wt-loadedtx-yd --> | <!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z --> | <!-- BEGIN weight:wt-loadedtx-fr -->35.6<!-- END weight:wt-loadedtx-fr -->/<!-- BEGIN weight:wt-loadedtx-rr -->64.4<!-- END weight:wt-loadedtx-rr -->% | <!-- BEGIN weight:wt-loadedtx-nr -->48.8<!-- END weight:wt-loadedtx-nr -->/<!-- BEGIN weight:wt-loadedtx-fa -->51.2<!-- END weight:wt-loadedtx-fa -->% |
| Camera Ready (Deployed) | <!-- BEGIN weight:wt-ready-total -->5,470<!-- END weight:wt-ready-total --> | <!-- BEGIN weight:wt-ready-x -->3,584<!-- END weight:wt-ready-x --> | <!-- BEGIN weight:wt-ready-yd -->1,187<!-- END weight:wt-ready-yd --> | <!-- BEGIN weight:wt-ready-z -->1,300<!-- END weight:wt-ready-z --> | <!-- BEGIN weight:wt-ready-fr -->35.6<!-- END weight:wt-ready-fr -->/<!-- BEGIN weight:wt-ready-rr -->64.4<!-- END weight:wt-ready-rr -->% | <!-- BEGIN weight:wt-ready-nr -->50.0<!-- END weight:wt-ready-nr -->/<!-- BEGIN weight:wt-ready-fa -->50.0<!-- END weight:wt-ready-fa -->% |
| Materials Exhausted (Transport) | <!-- BEGIN weight:wt-exhausted-total -->4,930<!-- END weight:wt-exhausted-total --> | <!-- BEGIN weight:wt-exhausted-x -->3,397<!-- END weight:wt-exhausted-x --> | <!-- BEGIN weight:wt-exhausted-yd -->1,202<!-- END weight:wt-exhausted-yd --> | <!-- BEGIN weight:wt-exhausted-z -->920<!-- END weight:wt-exhausted-z --> | <!-- BEGIN weight:wt-exhausted-fr -->39.5<!-- END weight:wt-exhausted-fr -->/<!-- BEGIN weight:wt-exhausted-rr -->60.5<!-- END weight:wt-exhausted-rr -->% | <!-- BEGIN weight:wt-exhausted-nr -->48.7<!-- END weight:wt-exhausted-nr -->/<!-- BEGIN weight:wt-exhausted-fa -->51.3<!-- END weight:wt-exhausted-fa -->% |

**Loaded Transport** is the camera-ready water load (full top-tier Blue IBCs,
1,800 kg) carried in the *transport* configuration — panel swung in, cargo doors
closed. The water sits in the **top** tier, so its vertical CG is **Z=<!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z -->mm —
<!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm higher** than the exhausted state (<!-- BEGIN weight:wt-exhausted-z -->920<!-- END weight:wt-exhausted-z -->mm), making it the **highest-CG
transport case** that governs road-transport stability (tie-down and cornering).
The exhausted (return) state is both lighter — **<!-- BEGIN weight:wt-total-exhausted -->4,930<!-- END weight:wt-total-exhausted --> kg**, since ~<!-- BEGIN fact:lost_l -->465<!-- END fact:lost_l --> kg of the
processed water is lost to the open process rather than recovered — and lower-CG,
so it is never the governing case. Even at the loaded worst case the static sideways
tip threshold is **~41°** (½-width 1,181mm ÷ Z_cg <!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z -->mm), so the deliberate
Blue-on-top layout stays comfortably stable.

### 4.4 Optional Max-Blue-Fill Transport Case

The standard load fills each Blue tote to 900L (1,800L). The totes are 1,000L vessels, so the
[water-system report §3](water-system-report.md) notes they can be topped further — to
**~1,900L** (~950L per tote) — for one more print (~15). Re-running the weight model confirms even
that heavier load stays well within transport limits:

| Loaded Transport | Gross mass | Z_cg | Static tip threshold |
|------------------|-----------:|-----:|---------------------:|
| Standard Blue fill (1,800L) | <!-- BEGIN weight:wt-fill-std-total -->5,470<!-- END weight:wt-fill-std-total --> kg | <!-- BEGIN weight:wt-fill-std-z -->1,301<!-- END weight:wt-fill-std-z -->mm | <!-- BEGIN weight:wt-fill-std-tip -->42.2<!-- END weight:wt-fill-std-tip -->° |
| **Max Blue fill (1,900L)** | **<!-- BEGIN weight:wt-fill-max-total -->5,570<!-- END weight:wt-fill-max-total --> kg** | **<!-- BEGIN weight:wt-fill-max-z -->1,318<!-- END weight:wt-fill-max-z -->mm** | **<!-- BEGIN weight:wt-fill-max-tip -->41.9<!-- END weight:wt-fill-max-tip -->°** |

The extra ~100 kg sits in the top tier, raising the worst-case vertical CG only <!-- BEGIN weight:wt-fill-dz -->17<!-- END weight:wt-fill-dz -->mm and lowering
the static sideways tip threshold to <!-- BEGIN weight:wt-fill-max-tip -->41.9<!-- END weight:wt-fill-max-tip -->° — still far above any rollover concern. Gross
weight stays far inside the <!-- BEGIN weight:wt-gross-kg -->30,480<!-- END weight:wt-gross-kg --> kg maximum gross. The
optional max-Blue-fill top-up is therefore transport-validated.

---

## 5. Weight Distribution Diagrams

### 5.1 Summary Comparison

Side-by-side comparison of the states with CG positions and a summary table.
The dry state is nearly balanced; the camera-ready/loaded states shift the CG rearward by ~<!-- BEGIN weight:wt-cg-shift -->835<!-- END weight:wt-cg-shift -->mm (the lighter exhausted return state by ~<!-- BEGIN weight:wt-cg-shift-ex -->650<!-- END weight:wt-cg-shift-ex -->mm).

![TBS-001 — Weight Analysis: Summary Comparison](assets/weight-analysis-sheet1.png)

### 5.2 Dry Weight (Configured for Transport)

All dry components shown at actual footprint positions, color-coded by
category. The hinged panel is swung ~56° about the pivot (transport position),
shifting its mass toward the far/pivot side. The right end zone (IBC stack area)
is the densest zone.

![TBS-001 — Weight Analysis: Dry — Transport](assets/weight-analysis-sheet2.png)

### 5.3 Camera Ready (Panel Deployed)

Weight distribution with full Blue IBCs (top tier) and hinged panel
deployed to its operational position at the cargo door end.
CG marker shows the loaded center of gravity at X=<!-- BEGIN weight:wt-ready-x -->3,584<!-- END weight:wt-ready-x -->, Yd=<!-- BEGIN weight:wt-ready-yd -->1,187<!-- END weight:wt-ready-yd -->.
Quadrant weights show the rear-heavy bias from the IBC stack.

![TBS-001 — Weight Analysis: Camera Ready](assets/weight-analysis-sheet3.png)

### 5.4 Materials Exhausted (Configured for Transport)

Water has migrated from top-tier Blue IBCs to bottom-tier Brown/Waste IBCs, and ~<!-- BEGIN fact:lost_l -->465<!-- END fact:lost_l --> kg of it has
been lost to the open process (evaporation, wet-print carryout, unrecovered residual — see
[water-system report §3](water-system-report.md)), so only ~<!-- BEGIN fact:recovered_l -->1,245<!-- END fact:recovered_l --> kg is recovered. The hinged panel
is swung ~56° about the pivot to its transport position. Total mass therefore drops to **<!-- BEGIN weight:wt-total-exhausted -->4,930<!-- END weight:wt-total-exhausted --> kg**
(~<!-- BEGIN weight:wt-mass-drop -->540<!-- END weight:wt-mass-drop --> kg below the loaded state), and the vertical CG drops by <!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm (Z: <!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z --> → <!-- BEGIN weight:wt-exhausted-z -->920<!-- END weight:wt-exhausted-z -->mm) as the
remaining water settles in the bottom tier. This is the lightest, lowest-CG transport state — never
the governing case.

![TBS-001 — Weight Analysis: Materials Exhausted](assets/weight-analysis-sheet4.png)

### 5.5 Loaded Transport (Full Blue IBCs)

The camera-ready water load (1,800 kg in the top-tier Blue IBCs) carried in
transport configuration — panel swung in, cargo doors closed. The water is in
the **top** tier, raising the vertical CG to **Z=<!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z -->mm** (+<!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm vs the lighter
exhausted state at <!-- BEGIN weight:wt-exhausted-z -->920<!-- END weight:wt-exhausted-z -->mm). This is the worst-case transport vertical CG.

![TBS-001 — Weight Analysis: Loaded Transport](assets/weight-analysis-sheet5.png)

---

## 6. Analysis and Findings

### 6.1 ISO Gross Weight Compliance

All four states are well within the <!-- BEGIN weight:wt-gross-kg -->30,480<!-- END weight:wt-gross-kg --> kg maximum gross weight:

| State | Total (kg) | Margin (kg) | Utilization |
|-------|-----------|------------|-------------|
| Dry | <!-- BEGIN weight:wt-dry-total -->3,670<!-- END weight:wt-dry-total --> | <!-- BEGIN weight:wt-iso-dry-margin -->26,810<!-- END weight:wt-iso-dry-margin --> | <!-- BEGIN weight:wt-iso-dry-util -->12.0<!-- END weight:wt-iso-dry-util -->% |
| Camera Ready | <!-- BEGIN weight:wt-ready-total -->5,470<!-- END weight:wt-ready-total --> | <!-- BEGIN weight:wt-iso-ready-margin -->25,010<!-- END weight:wt-iso-ready-margin --> | <!-- BEGIN weight:wt-iso-ready-util -->17.9<!-- END weight:wt-iso-ready-util -->% |
| Materials Exhausted | <!-- BEGIN weight:wt-exhausted-total -->4,930<!-- END weight:wt-exhausted-total --> | <!-- BEGIN weight:wt-iso-exhausted-margin -->25,550<!-- END weight:wt-iso-exhausted-margin --> | <!-- BEGIN weight:wt-iso-exhausted-util -->16.2<!-- END weight:wt-iso-exhausted-util -->% |
| Loaded Transport | <!-- BEGIN weight:wt-loadedtx-total -->5,470<!-- END weight:wt-loadedtx-total --> | <!-- BEGIN weight:wt-iso-loadedtx-margin -->25,010<!-- END weight:wt-iso-loadedtx-margin --> | <!-- BEGIN weight:wt-iso-loadedtx-util -->17.9<!-- END weight:wt-iso-loadedtx-util -->% |

The container never reaches a fifth of its rated gross in any state.
There is no structural concern from a gross weight perspective.

### 6.2 Left-Right Balance (Near/Far)

The near/far split stays close to balanced in all states (<!-- BEGIN weight:wt-near-lo -->48.3<!-- END weight:wt-near-lo -->–<!-- BEGIN weight:wt-near-hi -->50.0<!-- END weight:wt-near-hi -->% near). The
transport states lean slightly far (up to ~<!-- BEGIN weight:wt-far-hi -->51.7<!-- END weight:wt-far-hi -->% far) because the swung panel + drum carry
their mass toward the far/pivot side. This is by
design: equipment on the pinhole wall (near side) is lightweight (electrical
panel, battery, and solar controller totaling ~<!-- BEGIN weight:wt-near-elec -->30<!-- END weight:wt-near-elec --> kg), the pump manifold is on the Corridor Plumbing Panel
centered in the IBC corridor, and the IBC stack is centered
across the container width. The film plane carriage contributes ~<!-- BEGIN weight:wt-comp-film -->56<!-- END weight:wt-comp-film --> kg to
the far side; the near (pinhole-wall) side carries only the light pinhole disc
holder (~1.5 kg), so this lateral offset is taken up by the IBC stack and corridor
plumbing rather than a near-side counterweight board.

### 6.3 Front-Rear Balance

The dry/transport state has a front-biased split (<!-- BEGIN weight:wt-dry-fr -->53.1<!-- END weight:wt-dry-fr -->/<!-- BEGIN weight:wt-dry-rr -->46.9<!-- END weight:wt-dry-rr -->%), with CG at
X=<!-- BEGIN weight:wt-dry-x -->2,747<!-- END weight:wt-dry-x -->mm. This front bias comes from the cargo doors (<!-- BEGIN weight:wt-doors-total -->280<!-- END weight:wt-doors-total --> kg total) being
in their closed position at X≈−70mm, pulling the CG toward the cargo door
end. The hinged panel is also swung ~56° about the pivot, keeping its mass
in the front (door-end) half.

When liquids are added and the panel and doors are deployed (camera ready),
the CG shifts rearward to X=<!-- BEGIN weight:wt-ready-x -->3,584<!-- END weight:wt-ready-x -->mm (~<!-- BEGIN weight:wt-cg-shift -->835<!-- END weight:wt-cg-shift -->mm past the dry CG). The doors
swing open flat against the side walls (X=0–1,221mm), redistributing
<!-- BEGIN weight:wt-doors-total -->280<!-- END weight:wt-doors-total --> kg from X≈−70 to X≈610, while 1,800 kg of water loads in the IBC stack
zone (X=4,693–5,893mm). This creates a <!-- BEGIN weight:wt-ready-fr -->35.6<!-- END weight:wt-ready-fr -->/<!-- BEGIN weight:wt-ready-rr -->64.4<!-- END weight:wt-ready-rr -->% front/rear split — the heavy
1,000L totes sit at the sealed end.

**Transport implication:** When loaded for transport (materials exhausted,
doors closed), the container's CG is at <!-- BEGIN weight:wt-cg-lengthpct -->57.6<!-- END weight:wt-cg-lengthpct -->% of the length from the cargo
door end, so the load balances on a trailer with the rear (sealed) end over or
near the trailer axle(s).

### 6.4 Vertical CG and Self-Stabilizing Design

The most significant finding is the **vertical CG migration** between states:

- **Loaded (top-tier water):** Z_cg = <!-- BEGIN weight:wt-loadedtx-z -->1,301<!-- END weight:wt-loadedtx-z -->mm (1,800 kg of water in top-tier IBCs)
- **Materials Exhausted:** Z_cg = <!-- BEGIN weight:wt-exhausted-z -->920<!-- END weight:wt-exhausted-z -->mm (<!-- BEGIN fact:recovered_l -->1,245<!-- END fact:recovered_l --> kg of recovered water in bottom-tier IBCs)
- **ΔZ = −<!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm** (CG drops ~<!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm during a session)

This is an inherent self-stabilizing feature of the 2×2 IBC stack design.
1,800 kg of clean water is loaded into the top-tier Blue IBCs and processed during a
session; ~<!-- BEGIN fact:recovered_l -->1,245<!-- END fact:recovered_l --> kg is recovered into the bottom-tier Brown/Waste IBCs and ~<!-- BEGIN fact:lost_l -->465<!-- END fact:lost_l --> kg is
lost to the open process, so total mass drops from <!-- BEGIN weight:wt-total-loaded -->5,470<!-- END weight:wt-total-loaded --> to **<!-- BEGIN weight:wt-total-exhausted -->4,930<!-- END weight:wt-total-exhausted --> kg**. The water that
remains migrates from the top tier to the bottom tier, dropping the center of gravity by
<!-- BEGIN weight:wt-mig-dz -->381<!-- END weight:wt-mig-dz -->mm and improving stability through the session.

### 6.5 Walkway Weight Sensitivity

The walkway system contributes <!-- BEGIN weight:wt-walkway-total -->239<!-- END weight:wt-walkway-total --> kg (<!-- BEGIN weight:wt-walkway-pct -->6.5<!-- END weight:wt-walkway-pct -->% of dry weight), making it the
largest structural subsystem. The deck grating —
1" (25mm) molded GRP (fiberglass) at ≈12.7 kg/m² — is the largest single line in the
walkway; GRP is specified for corrosion immunity in the wet photo-chemistry
environment. The GRP is vinyl-ester resin with a grit
top for slip resistance; the 25mm (1") grate sets the 140mm deck height (the
spray-bar carriage clearance beneath it is set by the Ø32-wheel /
1½in-square SS beam — see the [Processing Tray & Spray Bar](processing-tray-and-spray-bar.md) report).

---

## 7. Source References

1. [ISO 668:2020](https://www.iso.org/standard/76912.html) — Series 1 freight containers: Classification, dimensions and ratings
2. [Hapag-Lloyd Container Specification](https://www.hapag-lloyd.com/en/products/fleet/container/20-foot-standard.html) — 20ft Standard Dry Container
3. [McNICHOLS — Fiberglass Grating](https://www.mcnichols.com/fiberglass-grating) / [Grating Pacific — Molded FRP](https://gratingpacific.com/product/molded-fiberglass-grating/) — Molded GRP (fiberglass) grating, vinyl-ester, weight tables
4. [Schütz Ecobulk MX 1000L](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/) — 1,000L caged composite IBC tote specifications (~65 kg tare; all four positions standardize on this size — a 600L caged tote does not exist)
5. [Processing Tray & Spray Bar](processing-tray-and-spray-bar.md) — processing tray weight; [Water System Report](water-system-report.md) — IBC fills and water loss
6. [Hinged Panel Report §2.4](hinged-panel-report.md) — movable panel, drum and cage weight breakdown
