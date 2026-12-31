<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Sync: alternative-process.md §7 reproduces Phases 0, 2, 4, 5 and the Top-Up in full with its changes merged in; when a step here changes, re-run the merge so the two stay identical. -->
# Operating Manual — TBS-001

> **Before you begin:** Read this manual end-to-end once before your first deployment. Each phase has a time estimate and a GO/NO-GO checkpoint. Do not proceed past a checkpoint unless all conditions are met.

## 1. Quick Reference
| Phase | What | Time |
|-------|------|------|
| 0 | Pre-departure (home/workshop) | ~2 hours |
| 1 | Site setup | ~1.5 hours |
| 2 | Load image plane (red light) | ~45 min |
| 3 | Exposure | ~30–45 min (baseline) |
| 4 | Development | ~20 min |
| 5 | Cleanup and close-down | ~30 min |
| **Total** | **First print, ideal conditions** | **~5–5.5 hours** |

Baseline exposure is **30–45 minutes** under direct full sun, ISO equivalent ~2–4. See the [Exposure Adjustment Table](#12-exposure-adjustment-table) for cloud cover and time-of-day corrections.

## 2. Chemistry

The sensitizer is iron-only: ferric ammonium oxalate (Part A) and potassium ferricyanide (Part B). No
compound in the process is classified as a carcinogen
([Chemistry and Toxicology §4](chemistry-toxicology-report.md)). Mix only these two reagents into the
sensitizer. The wash water is classified non-hazardous
([Wash-Water Classification](wash-water-classification.md)).

## 3. Phase 0 — Pre-Departure
**Time: ~2 hours. Complete the day before or morning of shoot day at your workshop/home.**
**Lighting: normal white light throughout this phase.**

### 0.1 Water System
Valve and pump tags are on the panel labels; the layout is in the [Plumbing Report](plumbing-report.md).

**Starting positions (before filling)**

- [ ] 0.1.1 — Check the **master pump switch** (EP fascia switch 4) is OFF.
- [ ] 0.1.2 — Check drain-pump switches **S-05** and **S-03** (near-upper side board) are OFF.
- [ ] 0.1.3 — Open the IBC-3 draw valve **BV-14**, on the near support board in the corridor.
- [ ] 0.1.4 — Close **BV-15** (IBC-4 draw, at the corridor mouth, beside BV-07); it opens only to pump out Waste (TU.17).
- [ ] 0.1.5 — Close the Blue fill valves **BV-16** (IBC-1) and **BV-17** (IBC-2), on the Blue valve station at the corridor front.
- [ ] 0.1.6 — Close the Blue draw valves **BV-12** (IBC-1) and **BV-13** (IBC-2), on the Blue valve station.
- [ ] 0.1.7 — Close **BV-01** and **BV-03** (pump suctions).
- [ ] 0.1.8 — Close **BV-02** and **BV-07** (drain-pump suctions).
- [ ] 0.1.9 — Close **BV-04** (TAP-01).
- [ ] 0.1.10 — Close **BV-06** (spray off).
- [ ] 0.1.11 — Check the X3 and X4 **dust caps** are on.
- [ ] 0.1.12 — Check the **outlet valve** at the foot of each of the 4 totes is shut and its cap is on.
- [ ] 0.1.13 — Confirm Brown IBC-3 and Waste IBC-4 are empty.

**Fill — before the container is lifted**

- [ ] 0.1.14 — Remove the X1 **dust cap**.
- [ ] 0.1.15 — Connect the **supply hose** to X1.
- [ ] 0.1.16 — Open **BV-16** (IBC-1 fill).
- [ ] 0.1.17 — Fill IBC-1 to <!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l --> L on the tote scale.
- [ ] 0.1.18 — Close **BV-16**.
- [ ] 0.1.19 — Open **BV-17** (IBC-2 fill).
- [ ] 0.1.20 — Fill IBC-2 to <!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l --> L (<!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l --> L, <!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal in all).
- [ ] 0.1.21 — Close **BV-17**.
- [ ] 0.1.22 — Disconnect the **hose**.
- [ ] 0.1.23 — Re-cap X1, cam levers vertical.

**Operating positions**

- [ ] 0.1.24 — Open **BV-12** and **BV-13** (Blue draw); both stay open so P-01 draws the two totes level.
- [ ] 0.1.25 — Open **BV-01** (P-01 suction).
- [ ] 0.1.26 — Open **BV-03** (P-02 suction).
- [ ] 0.1.27 — Set **BV-05** to Blue.
- [ ] 0.1.28 — Set **3W-DV-02** to Brown (IBC-3).

**Test**

- [ ] 0.1.29 — Open **BV-06** (spray on).
- [ ] 0.1.30 — Switch ON **P-01** (circuit C1).
- [ ] 0.1.31 — Run the **spray bar** for 60 seconds.
- [ ] 0.1.32 — Check the spray pattern is even across the full image-plane width.
- [ ] 0.1.33 — Check all pipe joints for drips.
- [ ] 0.1.34 — Tighten any weeping **fittings**.
- [ ] 0.1.35 — Switch **P-01** OFF.
- [ ] 0.1.36 — Close **BV-06**.
- [ ] 0.1.37 — Check the P-04 **suction pickup** is seated in the sump well.
- [ ] 0.1.38 — Check the P-04 **pickup strainer** sits face-down in the tray's pickup well, pushed fully into its coupling.

### 0.2 Chemistry — Part A (Ferric Ammonium Oxalate)
**Lighting: white light.**

> **⚠ Recipe not yet locked.** The [Sensitizer Trials](sensitizer-trials.md) set the strength tier; use **Standard (½-Ware)** until they do.

| Tier (per print) | Ferric ammonium oxalate (dry) | Part A water (warm) | mixed strength | For 50 prints |
|---|---|---|---|---|
| Lean (⅓-Ware) | <!-- BEGIN costing:om-amfe-g-lean -->194<!-- END costing:om-amfe-g-lean --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L | 10 g/100 ml | <!-- BEGIN costing:om-amfe-kg-lean -->9.7<!-- END costing:om-amfe-kg-lean --> kg |
| **Standard (½-Ware) — default** | **<!-- BEGIN costing:om-amfe-g-standard -->290<!-- END costing:om-amfe-g-standard --> g** | **~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L** | **15 g/100 ml** | **<!-- BEGIN costing:om-amfe-kg-standard -->14.5<!-- END costing:om-amfe-kg-standard --> kg** |
| Rich (full-Ware) | <!-- BEGIN costing:om-amfe-g-rich -->580<!-- END costing:om-amfe-g-rich --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L | 30 g/100 ml | <!-- BEGIN costing:om-amfe-kg-rich -->29<!-- END costing:om-amfe-kg-rich --> kg |

- [ ] 0.2.1 — Heat the water to 50–60°C (a kettle left 2 minutes after boiling).
- [ ] 0.2.2 — Weigh the ferric ammonium oxalate into a mixing jug.
- [ ] 0.2.3 — Pour the warm water over it.
- [ ] 0.2.4 — Stir until fully dissolved: clear pale yellow-green, not cloudy (3–5 minutes).
- [ ] 0.2.5 — Let it cool to room temperature.
- [ ] 0.2.6 — Pour it into a dark bottle and seal it.
- [ ] 0.2.7 — Label it **PART A — FERRIC AMMONIUM OXALATE (WARE)**.

### 0.3 Chemistry — Part B (Potassium Ferricyanide)
**Lighting: white light.**

| Tier (per print) | Potassium ferricyanide | Part B water |
|---|---|---|
| Lean (⅓-Ware) | <!-- BEGIN costing:om-ferri-g-lean -->64<!-- END costing:om-ferri-g-lean --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| **Standard (½-Ware) — default** | **<!-- BEGIN costing:om-ferri-g-standard -->96<!-- END costing:om-ferri-g-standard --> g** | **~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L** |
| Rich (full-Ware) | <!-- BEGIN costing:om-ferri-g-rich -->194<!-- END costing:om-ferri-g-rich --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |

- [ ] 0.3.1 — Weigh the potassium ferricyanide into a second jug.
- [ ] 0.3.2 — Add room-temperature water.
- [ ] 0.3.3 — Stir until fully dissolved (yellow-orange).
- [ ] 0.3.4 — Label it **PART B — POTASSIUM FERRICYANIDE**.

> **Storage:** Part A and Part B keep 6–8 weeks in sealed dark bottles. Mixed together, the working sensitizer lasts 4–6 hours, including its 2-hour chill (§2.4) — mix only what the session needs.

### 0.4 Equipment Checklist
Everything below is in the [Master Shopping List](master-shopping-list.md?system=print-tools,safety) (print-tools + safety).

**Chemistry and coating**
- [ ] 0.4.1 — Part A bottle, sealed and labeled
- [ ] 0.4.2 — Part B bottle, sealed and labeled
- [ ] 0.4.3 — 3 × 2-liter graduated mixing jugs
- [ ] 0.4.4 — Funnel, stirring rod, paper filters, a dark sealable container (≥3 L) for the mixed sensitizer and an ice chest with ice packs (sundries, bought locally)
- [ ] 0.4.5 — Digital scale (1 g resolution)
- [ ] 0.4.6 — 18" foam rollers + 2 roller trays (one set per coat)
- [ ] 0.4.7 — 4" foam brushes (edges)
- [ ] 0.4.8 — Spray bottle (low-humidity misting, §2.3)
- [ ] 0.4.9 — Pre-cut muslin, <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm, pre-washed twice in hot water with no detergent and fully dry
- [ ] 0.4.10 — Light-safe bag for the muslin

**Measurement**
- [ ] 0.4.11 — Digital thermometer-hygrometer
- [ ] 0.4.12 — pH test strips
- [ ] 0.4.13 — Timer
- [ ] 0.4.14 — Spirit level

**PPE and safety**
- [ ] 0.4.15 — Nitrile gloves (minimum 4 pairs)
- [ ] 0.4.16 — UV-blocking safety glasses
- [ ] 0.4.17 — Full-length chemical-resistant apron
- [ ] 0.4.18 — Red LED headlamp
- [ ] 0.4.19 — First aid kit in place
- [ ] 0.4.20 — ABC fire extinguisher in place
- [ ] 0.4.21 — Drinking water and sunscreen

**Repair and access**
- [ ] 0.4.22 — Black silicone sealant
- [ ] 0.4.23 — Gaffer tape
- [ ] 0.4.24 — Folding step stool
- [ ] 0.4.25 — Consumables restock: spare roller covers, brushes and gloves
- [ ] 0.4.26 — Driver with the pin-in Torx bit for the dark slide's transport screw
- [ ] 0.4.27 — 5mm hex key for the pinhole's four ring screws

### 0.5 Container Pre-Check (if accessible)
- [ ] 0.5.1 — Check the interior for water ingress.
- [ ] 0.5.2 — Check the image plane is free of condensation.
- [ ] 0.5.3 — Check the door perimeter seals are intact.
- [ ] 0.5.4 — Check the film plane moves freely at all four corners.
- [ ] 0.5.5 — Fit the near, far and right walkway gratings onto their bracket arms, each wall edge standing 10mm off the wall ([Walkway Report §2](walkway-report.md#2-system-specifications)).
- [ ] 0.5.6 — Secure each **grating** with its clips.
- [ ] 0.5.7 — Fit the **left walkway lift-out** onto its 5 floor-leg brackets.
- [ ] 0.5.8 — Lay fresh 6-mil black **LDPE liner** over the tray, lapping 50mm over the rims.

### 0.6 Transport Booking (when the container moves)
- [ ] 0.6.1 — Check the route against the state DOT size and weight limits ([Container Report §2](container-report.md)).
- [ ] 0.6.2 — Ask the hauler to put the sealed (rear) end over or near the trailer axle(s) ([Weight Distribution Report §6.3](weight-distribution-report.md)).
- [ ] 0.6.3 — Give the hauler the loaded haul weight, Blue full ([Transportation Options §1](container-transport-options.md)).
- [ ] 0.6.4 — Confirm the truck is rated for it.
- [ ] 0.6.5 — Tilt-bed only: confirm the bed tilt stays under ~25° while loading and unloading ([Transportation Options §3](container-transport-options.md)).

**GO/NO-GO checkpoint:** Water system tested and IBCs filled. Part A and Part B prepared and sealed. All equipment packed. Container interior inspected (if accessible).

## 4. Phase 1 — Site Setup
**Time: ~1.5 hours. Complete on arrival at site.**
**Lighting: normal white light / daylight.**

### 1.1 Site Selection
- [ ] 1.1.1 — Ground is level to within 5° (spirit level on the container floor after delivery).
- [ ] 1.1.2 — Nothing blocks the subject from the pinhole wall within 5m.
- [ ] 1.1.3 — The main subject stands at least <!-- BEGIN optics:op-min -->9m<!-- END optics:op-min --> from the pinhole wall, so it renders sharp from 5m away ([Subject Composition §8](subject-composition-report.md)).
- [ ] 1.1.4 — A shade structure can go over the container (trees, canopy, building shadow) - if conditions predicate it.
- [ ] 1.1.5 — A solar area with clear southern exposure, ~4m × 3m.
- [ ] 1.1.6 — Water source within 20m, or tanker access for the tote fill.
- [ ] 1.1.7 — Emergency vehicle access is not blocked.
- [ ] 1.1.8 — Check the forecast for lightning before departure.
- [ ] 1.1.9 — Check it again on site.

> **Lightning:** do not occupy the container in a thunderstorm — step out and well away until it passes.

### 1.2 Container Positioning
- [ ] 1.2.1 — Have the driver set the container with the **cargo doors at 90° to the subject** and the pinhole wall facing it.
- [ ] 1.2.2 — Check level.
- [ ] 1.2.3 — Correct up to 50mm with timber sleepers under the corner castings.
- [ ] 1.2.4 — Open the **cargo doors**.
- [ ] 1.2.5 — Inspect the interior (if not done in §0.5.1).

### 1.3 Mode Conversion — Transport to Operational
**Time: ~10 minutes. Single-person operation.**

The container arrives in transport mode: panel swung in and held by the two wall stays; the left film rails (TL + BL), the left walkway and the two apron strips stowed; the drum locked by its plunger.

![Cargo-door end — Transport vs Operational (56° panel swing)](assets/assembly-overview-plan.png)

- [ ] 1.3.1 — Swing both **cargo doors** right back against the side walls and secure them.
- [ ] 1.3.2 — Back off both **jam nuts**, then slack the bottom **wall-stay turnbuckle**.
- [ ] 1.3.3 — Pull the **cotter** and clevis pin at the bottom wall-anchor eye.
- [ ] 1.3.4 — Pull the **cotter** and clevis pin at the bottom panel eye and stow the **stay**.
- [ ] 1.3.5 — Release the 2 **ratchet straps** on the evaporative cooler (near-walkway stowage).
- [ ] 1.3.6 — Carry the **cooler** out through the door opening (~<!-- BEGIN fact:cooler_weight_kg -->7<!-- END fact:cooler_weight_kg --> kg / <!-- BEGIN fact:cooler_weight_lb -->16<!-- END fact:cooler_weight_lb --> lb, one person).
- [ ] 1.3.7 — Set the **cooler** on the ground beside the pinhole wall, below the Ø200mm cooler inlet.
- [ ] 1.3.8 — On the power panel: take off the **travel plate** (2 screws), holding the outlet in place, and screw the **cooler outlet's cover** on with the same 2 screws.
- [ ] 1.3.9 — Plug the **cooler's cord** into the outlet, out through the bottom of the cover, and close the cover.
- [ ] 1.3.10 — Pull the **gasketed end cap** out of the cooler inlet.
- [ ] 1.3.11 — Push the **flex duct's gasketed coupling** into the cooler inlet until it seats.
- [ ] 1.3.12 — Tighten the **hose clamp**.
- [ ] 1.3.13 — Fill the **cooler reservoir** (~18 L) from TAP-01 (open **BV-04**, then close it).
- [ ] 1.3.14 — Carry the three **solar panels** out through the door opening.
- [ ] 1.3.15 — Carry in all the equipment from the §0.4 checklist.
- [ ] 1.3.16 — Back off both **jam nuts**, then slack the top **wall-stay turnbuckle**.
- [ ] 1.3.17 — Pull the **cotter** and clevis pin at the top wall-anchor eye, with a hand on the **panel**: nothing else holds it now.
- [ ] 1.3.18 — Pull the **cotter** and clevis pin at the top panel eye and stow the **stay**.
- [ ] 1.3.19 — Swing the **panel** back ~56° to the door plane, assisted.
- [ ] 1.3.20 — Slow the **panel** by hand over the last few degrees and ease it onto the door-frame seal.
- [ ] 1.3.21 — Lift and turn both **1619A74 cam latches** to latch the panel to the door frame.
- [ ] 1.3.22 — Plug **fan B's coiled cord** into the box on the pinhole wall, beside the panel.
- [ ] 1.3.23 — Set each **apron strip** (near + far) onto its 45° base chamfer.
- [ ] 1.3.24 — Butt each **strip** up to the leaf lip.
- [ ] 1.3.25 — Close the two bottom **1590A13 draw latches** on each strip (from inside).
- [ ] 1.3.26 — Close the two **span draw latches** on each strip (from the door side).
- [ ] 1.3.27 — Check the EPDM seals at the chamfer, lip and strip ends are seated.
- [ ] 1.3.28 — Refit the **left walkway** and the door-end near-deck lift-out.
- [ ] 1.3.29 — Unhook the bungees and lift both **rail sections** off the far walkway grating.
- [ ] 1.3.30 — Lower each **left removable rail section** (BL, TL) into place — near end onto the two dowels in the saddle seat, far end resting on the L bracket.
- [ ] 1.3.31 — Hand-tighten each near-end **thumb screw** from the cargo-door side (through the saddle seat's side plate; TL from a step stool on the walkway).
- [ ] 1.3.32 — Hand-tighten each far-end **thumb screw** up through the L bracket's bottom leg (check the rail's tapped hole is lined up first; TL from a step stool on the walkway).
- [ ] 1.3.33 — Check the film plane is square and planar to datum.
- [ ] 1.3.34 — Lift the **drum-lock knob** and twist it into its rest notch (drum lock off).
- [ ] 1.3.35 — Do the dark-adaptation check (§1.4.5 to §1.4.7).
- [ ] 1.3.36 — From outside, take the **transport screw** out of the pinhole's dark slide and stow it. Leave the slide shut.

### 1.4 Light Trap — Revolving Drum Panel
- [ ] 1.4.1 — Check the **drum panel** is closed.
- [ ] 1.4.2 — Check both **1619A74 cam latches** are engaged.
- [ ] 1.4.3 — Check the EPDM perimeter gasket is seated, with no gaps or folds.
- [ ] 1.4.4 — Turn the **drum** one full revolution by hand: no binding (a light, even brush drag is normal).
- [ ] 1.4.5 — Step into the **drum** and turn it through to the interior.
- [ ] 1.4.6 — Wait 5 minutes for dark adaptation.
- [ ] 1.4.7 — Check no light is visible at any drum position.
- [ ] 1.4.8 — Mark any leak with chalk.
- [ ] 1.4.9 — Seal it with black silicone before proceeding.

> **Safety:** step into the opening and turn the drum 180° until the opening faces the other side. Keep hands clear of the opening edges as they pass the housing.

### 1.5 Solar Power System
> The EP fascia switches are numbered 1–4, left to right, in start-up order; shut down in reverse (4 → 1).

- [ ] 1.5.1 — Set the **solar panels** on south-facing ground or a roof rack, at 30° from horizontal.
- [ ] 1.5.2 — Plug each **panel's MC4 leads** into its pair of MC4 bulkheads on the exterior power panel, with the cables on the pinhole side of the **cooler**: longest pair to the panel farthest from the power panel.
- [ ] 1.5.3 — Check **fuses** A (exhaust fan) and B (intake fan) are seated, 10A each, and each fan's second 10A fuse, between the two **fan converters** at the top of the electrical panel.
- [ ] 1.5.4 — Check **fuses** C1 (corridor pumps) and C2 (tray-drain pump P-04) are seated.
- [ ] 1.5.5 — Check **fuses** D (red safelight) and F (white light) are seated.
- [ ] 1.5.6 — Check the **Circuit-E 40A ANL fuse** (below the EP fascia) is seated.
- [ ] 1.5.7 — Check both **E-stops** are released (turn the button to release it): the interior one below the fascia switch row, the exterior one on the power panel.
- [ ] 1.5.8 — Push the **contactor's knob** in until it latches. The contactor is above the inverter.
- [ ] 1.5.9 — Press the **interior E-stop**: the contactor's knob must pop up. If it does not, stop and find the fault.
- [ ] 1.5.10 — Turn the button to release it and wait 10 seconds.
- [ ] 1.5.11 — Push the **contactor's knob** in until it latches.
- [ ] 1.5.12 — Press the **exterior E-stop**: the contactor's knob must pop up. If it does not, stop and find the fault.
- [ ] 1.5.13 — Turn the button to release it and wait 10 seconds.
- [ ] 1.5.14 — Push the **contactor's knob** in until it latches.
- [ ] 1.5.15 — Check the label is beside each E-stop: "battery fire: switch 2 off and shore cord out".
- [ ] 1.5.16 — Close switch 1, the **main disconnect** (left end of the fascia switch row).
- [ ] 1.5.17 — Close switch 2, the **PV disconnect**.
- [ ] 1.5.18 — Read the battery voltage in the VictronConnect app: 12.6–13.2V.
- [ ] 1.5.19 — Below 12.0V: charge before proceeding.
- [ ] 1.5.20 — Close switch 3, the **Circuit-E disconnect** (cooler inverter).
- [ ] 1.5.21 — Leave switch 4, the **master pump switch**, OFF (it goes ON at 4.2.6).
- [ ] 1.5.22 — Check drain-pump switches **S-05** and **S-03** are OFF.
- [ ] 1.5.23 — Check the **main-panel bond lug** is tight.
- [ ] 1.5.24 — On timber sleepers over soil only: drive the 8-ft earth stake beside the power panel ([Electrical Report §7.3](electrical-report.md)).
- [ ] 1.5.25 — Clamp the **stake** to the main-panel earth terminal (or bond to a building ground or grounded water pipe instead).

> **E-stops:** either button cuts the battery off from every circuit. Solar and shore power go on charging the battery: in a battery fire, also turn switch 2 off and pull the shore cord. To reset, find the cause, turn the button to release it, then push the contactor's knob in until it latches.

> **Shore power:** plug the **GFCI on its short cord** into the site's outlet, press its TEST button (it must trip) and RESET, then run the outdoor extension cord from it to the shore inlet on the power panel (Victron IP65 charger). Never run an extension cord or generator into the wet interior. Leave it connected whenever available.

### 1.6 Ventilation and Cooling
- [ ] 1.6.1 — Switch ON the **exhaust fan** at the **FAN A switch** (EP fascia, small plate below switch 4).
- [ ] 1.6.2 — Switch ON the **intake fan** at the **FAN B switch** (same plate).
- [ ] 1.6.3 — Hold a tissue at each duct stub: it should deflect.
- [ ] 1.6.4 — Hot weather: switch ON the **evaporative cooler** (circuit E).
- [ ] 1.6.5 — Run it at least **30 minutes before entry** when it is above 30°C outside.
- [ ] 1.6.6 — Check the interior is below 35°C before loading.
- [ ] 1.6.7 — If using the **shade canopy**, erect it before solar noon.

> **Heat safety:** do not enter if the interior is above 40°C (thermometer hung inside).

### 1.7 Walkway and Tray (if not done in Phase 0)
- [ ] 1.7.1 — Fit the **walkway gratings** (§0.5.5).
- [ ] 1.7.2 — Lay the **LDPE liner** (§0.5.8).
- [ ] 1.7.3 — Hold the folded **chemistry prep shelf** and turn its **latch handle** a quarter turn, from down to level.
- [ ] 1.7.4 — Lower the **board** onto its two chain stays.
- [ ] 1.7.5 — Check both chains are taut and their quick-links closed.
- [ ] 1.7.6 — Check the **board** is level.
- [ ] 1.7.7 — Wipe the surface and clear the spill lip ([Chemistry Prep Shelves](chemistry-prep-shelves.md)).

### 1.8 Light-Leak Inspection
- [ ] 1.8.1 — Check both **drum-panel cam latches** are engaged.
- [ ] 1.8.2 — Enter through the **drum**.
- [ ] 1.8.3 — Switch OFF the **white light** (circuit F).
- [ ] 1.8.4 — Switch OFF the **safelight** (circuit D).
- [ ] 1.8.5 — Stand still **5 minutes** for dark adaptation.
- [ ] 1.8.6 — Stand where the film hangs and look at the **electrical panel**, fans and cooler running: no light may show past the five black hoods. If one does, press the hood back on or refit it.
- [ ] 1.8.7 — Inspect all seams, door perimeters and duct penetrations for light.
- [ ] 1.8.8 — Look at the **pinhole** with the sun on the wall outside: no light may show past the shut dark slide. If some does, check the slide stands on its stop and the felt behind it lies flat.
- [ ] 1.8.9 — Seal any leaks with black silicone or gaffer tape.
- [ ] 1.8.10 — Repeat the inspection.

**GO/NO-GO checkpoint:** All leaks sealed. Interior below 35°C. Battery above 12.4V. Blue supply flows evenly at the spray bar (§0.1.32).

### 1.9 Film Plane — Tilt, Swing and Focus
Corner depths are in the [Film Plane Mechanism Report §5](film-plane-mechanism-report.md).

**Limits.** Flat: no nearer the pinhole wall than <!-- BEGIN fact:fp_flat_min_mm -->330<!-- END fact:fp_flat_min_mm -->mm. Tilted and swung, the plane meets filter F3 or the solar rest rail (right side forward), or runs out of rail (left side forward), so swing no further than the table below.

**Order.** Start flat at mid-rail (1,181mm). Tilt and swing may be set, and taken out, in either order.

**Other depths.** The table holds only with the center of the plane at mid-rail. To stand further back, tilt and swing at mid-rail, then roll all four skates back by the same amount, stopping when the first is 50mm short of its rack-back stop. Nearer than mid-rail, keep the plane flat.

**Light to the corners.** Flat, the whole picture is lit with the film at <!-- BEGIN fact:fp_lit_full_mm -->1300<!-- END fact:fp_lit_full_mm -->mm or further back; nearer, the edges darken, and nearer than <!-- BEGIN fact:fp_lit_corner_mm -->1100<!-- END fact:fp_lit_corner_mm -->mm the corners go black. Tilted or swung at mid-rail, the edge toward the pinhole goes black, so roll the plane back as above: up to 30° of tilt or 12° of swing alone is then lit all over. Other positions are in the [Pinhole Disc Holder Report §4](pinhole-disc-holder-report.md#image-coverage).

<!-- BEGIN filmpose:side-limits-manual -->
| Tilt | Right side and top | Right side and bottom | Left side and top | Left side and bottom |
|---|---|---|---|---|
| 0° | 28° | 28° | 28° | 28° |
| 5° | 25° | 26° | 28° | 28° |
| 10° | 23° | 24° | 26° | 26° |
| 15° | 20° | 21° | 24° | 24° |
| 20° | 18° | 19° | 22° | 22° |
| 25° | 16° | 20° | 20° | 20° |
| 30° | 15° | 18° | 18° | 18° |
| 35° | 14° | 17° | 17° | 17° |
| 40° | 12° | 15° | 17° | 17° |

*Largest swing at each tilt, by which side and edge are toward the pinhole; plane centered at mid-rail (1,181mm).*
<!-- END filmpose:side-limits-manual -->

- [ ] 1.9.1 — Lay the **spray bar's pole and hose** by, out of the film plane's way.
- [ ] 1.9.2 — At each corner, roll the **skate** along its U-channel to the target depth (full focal length: back against the **rack-back stop**, [Film Plane Mechanism](film-plane-mechanism-report.md)).
- [ ] 1.9.3 — Release the three **slide levers** (X at BL, Z at BL and BR) — at tilt 0 the plane settles 1mm onto the bottom way stops — then slide the **Z and X cross-slides** to take up the arc.
- [ ] 1.9.4 — Throw the **rail brake** to lock the skate at BL and BR, and turn the TR **star knob** down until it stops (step stool; TL has none — it follows the plane).
  - **Pure tilt:** TL + TR to one depth, BL + BR to another.
  - **Pure swing:** TL + BL together, TR + BR together.
  - **Back focus:** all four by the same amount.
  - **Compound (limited):** tilt and swing together, inside the limits above.
- [ ] 1.9.5 — Check the three **rail brakes** are locked.
- [ ] 1.9.6 — Tighten the three **slide levers** firmly (they hold the plane's weight); lift and turn a handle to point it clear of the walkway if needed.

## 5. Phase 2 — Loading the Image Plane
**Time: ~45 minutes. Red safelight only (circuit D) — no white light, no daylight.**

### 2.1 Water Capacity — GO/NO-GO
**Before mounting the muslin.**

- [ ] 2.1.1 — Enter through the **drum**.
- [ ] 2.1.2 — Check IBC-3 and IBC-4 each have room for one print: level at or below 940 L on the tote scale.
- [ ] 2.1.3 — Either tote above 940 L: **NO-GO**. Pump it out (TU.11 onward) before printing.
- [ ] 2.1.4 — Check IBC-1 and IBC-2 each hold at least 90 L of Blue on the tote scale.
- [ ] 2.1.5 — Either below 90 L: **NO-GO**. Top up Blue (TU.1 onward) before printing.

### 2.2 Mounting the Muslin

![Muslin magnet layout — all four edges at 150mm, top first from the center out, then the sides, then the bottom](assets/film-plane-muslin-magnet-layout.png)

- [ ] 2.2.1 — Switch ON the **safelight** (circuit D pull chain, at the ceiling above the near walkway). **Red only.**
- [ ] 2.2.2 — Check the **receptive strip** lies flat along all four muslin edge lines, with no lifted ends.
- [ ] 2.2.3 — Set the **magnet box** within reach (<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> magnets).
- [ ] 2.2.4 — Take out the pre-cut muslin.
- [ ] 2.2.5 — **Top edge** first: lay it along the top strip and set a magnet, by its knob, every <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm, from the center out (<!-- BEGIN fact:magnet_count_long -->28<!-- END fact:magnet_count_long --> magnets).
- [ ] 2.2.6 — **Left edge** (<!-- BEGIN fact:magnet_count_side -->11<!-- END fact:magnet_count_side --> magnets), pulling the fabric taut outward.
- [ ] 2.2.7 — **Right edge** (<!-- BEGIN fact:magnet_count_side -->11<!-- END fact:magnet_count_side --> magnets), pulling the fabric taut outward.
- [ ] 2.2.8 — **Bottom edge** (<!-- BEGIN fact:magnet_count_long -->28<!-- END fact:magnet_count_long --> magnets), tensioning the fabric downward.
- [ ] 2.2.9 — From 2 meters, check for wrinkles or sags under the safelight.

### 2.3 Humidity Check — GO/NO-GO
**Before mixing.**

| Humidity | Action |
|----------|--------|
| Below 30% (typical Palm Springs) | Mist the muslin lightly with plain water 5 min before coating |
| 30–70% | Coat normally |
| Above 70% | **NO-GO** — do not mix; wait for the humidity to drop (the coat may not dry, risking fog) |

- [ ] 2.3.1 — Read the hygrometer.
- [ ] 2.3.2 — Above 70%: stop. Do not mix.
- [ ] 2.3.3 — Below 30%: mist the muslin lightly with plain water.

### 2.4 Mix the Working Sensitizer
**At the chemistry prep shelf, under the safelight.**

| For 1 print (<!-- BEGIN fact:image_area_m2 -->7.99<!-- END fact:image_area_m2 --> m², **2 coats**) | Volume |
|------------------------|--------|
| Part A | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| Part B | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| **Working sensitizer** | **~<!-- BEGIN fact:sensitizer_l_per_print -->1.9<!-- END fact:sensitizer_l_per_print --> L** |

- [ ] 2.4.1 — Put on nitrile gloves, UV-blocking glasses and the apron.
*Mix at least 2 hours before coating: the mix is chilled so potassium ferric oxalate crystallizes out, then filtered off, per Ware ([Ware, *Cyanomicon* pp219–222](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).*

- [ ] 2.4.2 — Pour equal volumes of Part A and Part B (from the chemistry prep shelf) into the dark sealable container.
- [ ] 2.4.3 — Stir gently (it turns yellow-green).
- [ ] 2.4.4 — Seal the container and set it in the ice chest, packed with ice packs, for at least 2 hours.
- [ ] 2.4.5 — Pour the chilled mix through a paper filter in the funnel into the roller tray; the green crystals stay in the filter.
- [ ] 2.4.6 — Seal the used filter and its crystals in a waste bag.

> **Mixed sensitizer:** once filtered, work quickly; coat straight away.

### 2.5 Applying the Sensitizer
**Aim to finish within 20 minutes.**

- [ ] 2.5.1 — Keep the gloves, glasses and apron on through coating.
- [ ] 2.5.2 — Load the **foam roller**.
- [ ] 2.5.3 — Roll the excess off on scrap card — evenly loaded, not dripping.
- [ ] 2.5.4 — **First coat:** roll horizontally, left to right, top to bottom, 50% overlap.
- [ ] 2.5.5 — **Second coat, while the first is still wet:** roll vertically, top to bottom.
- [ ] 2.5.6 — Brush the last 50mm of each edge with a foam brush.
- [ ] 2.5.7 — Lift the **roller** out of the tray (it skins over if left in sensitizer).
- [ ] 2.5.8 — Set the **tray** and **roller** aside for cleanup (§5.1.5) — never pour leftover sensitizer down a drain.

### 2.6 Tack-Drying
- [ ] 2.6.1 — Check **fans A and B** are running (circuits A and B).
- [ ] 2.6.2 — Wait **15–20 minutes** until the coat turns from glossy to matte.
- [ ] 2.6.3 — Touch a corner with a gloved fingertip: nothing transfers.
- [ ] 2.6.4 — Switch OFF **fans A and B** at their switches: they stay off for the exposure.
- [ ] 2.6.5 — Check the **white light** (circuit F) is OFF.
- [ ] 2.6.6 — Put on the **red LED headlamp** and switch it on.
- [ ] 2.6.7 — Switch OFF the **safelight** (circuit D): it stays off for the exposure.
- [ ] 2.6.8 — Leave through the **drum**. Take your phone and the headlamp out with you.

> **Do not proceed with a wet coat.**

## 6. Phase 3 — Exposure
**Time: ~30–45 minutes baseline. The shutter is a dark slide, worked from outside.**

### 3.1 Exposure Calculation
Baseline: **30–45 minutes** in direct sun, mid-morning to mid-afternoon, summer.

| Condition | Multiply baseline by |
|-----------|---------------------|
| Full direct sun | × 1.0 |
| Thin haze / milky sky | × 1.5 |
| Broken cloud (50% coverage) | × 2.0 |
| Heavy overcast | × 4.0 |
| Early morning / late afternoon (2h before/after sunset) | × 2.0 |
| Winter sun at mid-latitude | × 1.5 |

*Compound conditions multiply (thin haze + early morning: 1.5 × 2.0 = × 3.0).*

The baseline is for the film flat and racked fully back. With the film plane moved toward the pinhole, also multiply by:

<!-- BEGIN filmpose:focus-exposure -->
| Film position (pinhole to film) | f-number | Multiply baseline by |
|---|---|---|
| Racked fully back: 2,238mm | f/1041 | × 1.00 |
| 75% of that distance: 1,678mm | f/781 | × 0.56 |
| 50% of that distance: 1,119mm | f/520 | × 0.25 |
| 25% of that distance: 559mm | f/260 | × 0.06 |
<!-- END filmpose:focus-exposure -->

*Nearer than <!-- BEGIN fact:fp_lit_full_mm -->1300<!-- END fact:fp_lit_full_mm -->mm from the pinhole wall the edges get less light than this ([§1.9](#19-film-plane-tilt-swing-and-focus)). Moving the film forward also softens the image ([Subject Composition §6.5](subject-composition-report.md)).*

**Test strip (critical work):** coat a 200mm × full-height strip, expose in **5-minute steps** under a card mask, develop, and compare.

### 3.2 Opening the Shutter
- [ ] 3.2.1 — Check both **drum-panel cam latches** are engaged.
- [ ] 3.2.2 — Switch OFF the **evaporative cooler** at its own control: it stays off for the exposure.
- [ ] 3.2.3 — Set the timer.
- [ ] 3.2.4 — Lift the **dark slide** straight up by its hand slot, right out of its frame, and start the timer.
- [ ] 3.2.5 — Stand the **slide** somewhere clean and dry, out of the camera's view.

> **During exposure:** do not open any doors, stand in front of the pinhole wall, or let shadows cross the pinhole.

### 3.3 Monitoring During Exposure
- [ ] 3.3.1 — Stay outside until the **shutter** is closed: the lights, fans and cooler are all off.

### 3.4 Closing the Shutter
- [ ] 3.4.1 — At the calculated time, drop the **dark slide** back into its frame, hand slot up.
- [ ] 3.4.2 — Press the **slide** down until it stands on its stop and covers the whole opening.
- [ ] 3.4.3 — Hot weather: switch ON the **evaporative cooler** at its own control.

**GO/NO-GO checkpoint:** Shutter confirmed closed. Elapsed time within ± 2 min of target.

## 7. Phase 4 — Development
**Time: ~20 minutes.**
**Lighting: red safelight on entry; white light (Circuit F) once the first wash begins.**

### 4.1 Entering and Removing the Muslin
- [ ] 4.1.1 — Enter through the **drum** with the **red LED headlamp** on.
- [ ] 4.1.2 — Switch ON the **safelight** (circuit D). **Red only.**
- [ ] 4.1.3 — Switch ON **fans A and B** at their switches.
- [ ] 4.1.4 — Put on gloves (the unwashed print carries sensitizer).
- [ ] 4.1.5 — Lift off the **magnets** by their knobs — bottom edge, then the sides, then the top — supporting the fabric as it releases; drop them in the magnet box.
- [ ] 4.1.6 — Roll the **spray-bar gantry** to the **near (pinhole-wall) end** and park it.
- [ ] 4.1.7 — Feed the muslin face-up through the **far muslin-drop slot**.
- [ ] 4.1.8 — Draw it across the tray to the parked beam until it lies flat on the liner ([Processing Tray & Spray Bar §2.8 and §3.4](processing-tray-and-spray-bar.md)).

### 4.2 Development in Water
- [ ] 4.2.1 — Attach the **telescoping pole**: slide it over the arm tube until both buttons of the spring clip click out through its holes, then fasten the three **hook-and-loop straps** round the pole and the hose.
- [ ] 4.2.2 — Check **BV-01** and **BV-03** are open.
- [ ] 4.2.3 — Set **BV-05** to Brown.
- [ ] 4.2.4 — Set **3W-DV-02** to Brown.
- [ ] 4.2.5 — Open **BV-06**.
- [ ] 4.2.6 — Switch ON the **master pump switch** (P-02 and P-04 run).
- [ ] 4.2.7 — First print after a resupply (IBC-3 empty): use Blue instead — **BV-05** to Blue, run **P-01**, not P-02.
- [ ] 4.2.8 — **Pass 1:** traverse the **spray bar** across the whole surface with the pole (~50mm/s, ~44s a pass) for **6 minutes**. Far end: lean the pole back 30 to 40° toward you for the last 30mm. Near end: hold it upright or leaning away from the pinhole wall. With the bar within 900mm of that wall, never lean the pole back more than 20°: it would strike the pinhole carrier.
- [ ] 4.2.9 — Switch to **white light** (Circuit F).
- [ ] 4.2.10 — If the drain water is deep yellow, orange or green, set **3W-DV-02** to Waste.
- [ ] 4.2.11 — **Pass 2:** set **BV-05** to Blue.
- [ ] 4.2.12 — Switch to **P-01** (P-02 off).
- [ ] 4.2.13 — If **3W-DV-02** is on Waste and the drain water now runs clear to pale yellow, set it back to Brown.
- [ ] 4.2.14 — Traverse for ~6 minutes.
- [ ] 4.2.15 — **Pass 3:** keep **BV-05** on Blue and traverse ~6 more minutes.
- [ ] 4.2.16 — Close **BV-06**.
- [ ] 4.2.17 — Let **P-04** run ~30 seconds to clear the sump.
- [ ] 4.2.18 — Switch OFF the **master pump switch**.

> **Water past the near walkway:** if water stands on the tray beyond the near walkway, close **BV-06** until it clears, with P-04 running.

> **Visual check after pass 2:** blue shadows against white highlights. A faint image is underexposed — finish washing and drying first (pale prints darken as they dry); if still flat, re-expose at 1.5×.

#### Valve matrix

**P-04 drains throughout** all three passes:

| Valve / pump | Default | Pass 1 (Brown recycle) | Pass 2 (Blue) | Pass 3 (Blue final) | Stop |
|---|---|---|---|---|---|
| BV-01 (P-01 suction) | Open | Open | Open | Open | Open |
| BV-03 (P-02 suction) | Open | Open | Open | Open | Open |
| BV-05 (spray selector) | Blue | **Brown** | Blue | Blue | — |
| BV-06 (spray on/off) | Closed | **Open** | **Open** | **Open** | **Closed** |
| BV-04 (TAP-01 chemistry tap) | Closed | Closed | Closed | Closed | Closed |
| BV-02 / BV-07 (P-05 / P-03 drain suctions) | Closed | Closed | Closed | Closed | Closed |
| S-05 / S-03 (drain-pump switches) | Off | Off | Off | Off | Off |
| 3W-DV-02 (tray drain) | Brown | **Brown** | Brown | Brown | Brown |
| P-01 (Blue supply) | Off | Off | **On** | **On** | Off |
| P-02 (Brown pump) | Off | **On** | Off | Off | Off |
| P-04 (tray drain, C2) | Off | **On** | **On** | **On** | Off (after sump clear) |
| 3W-DV-01 (filter out) | Brown buffer | Brown | Brown | Brown | Brown |

#### Diverter decisions

**3W-DV-02 (tray drain)**

- **Brown (default):** all three passes.
- **Waste — any time the drain water is deep yellow, orange or green** (unwashed sensitizer), after a spill, or when a failed coat washes off. Clear to pale yellow goes to Brown.

**3W-DV-01 (filter output)** — draw ~50 ml at SV-01 and read the pH:

- **Brown buffer (default):** pH 6.5–7.5 and the water looks clean.
- **Waste:** pH below 6.5 or above 7.5, or visibly discolored after filtering.

**Correcting the Brown buffer pH** (SV-01 above pH 7.5, DV-01 on Brown):

- [ ] 4.2.19 — Dissolve citric acid in a separate container (10 g per liter of water). Never add dry acid to the tote.
- [ ] 4.2.20 — From the walkway, pull the cork from the IBC-3 dosing hole (bottle top, walkway edge), pour the solution in through a funnel tube and refit the cork.
- [ ] 4.2.21 — Stir.
- [ ] 4.2.22 — Retest at **SV-01**.
- [ ] 4.2.23 — Still above pH 7.5, or dosed below pH 6.5: set **DV-01** to Waste.

### 4.3 Drying
**White light or daylight.**

- [ ] 4.3.1 — Unscrew each far-end **thumb screw** (under the L bracket) until it drops clear of the rail; TL from a step stool on the walkway.
- [ ] 4.3.2 — Unscrew each near-end **thumb screw** (cargo-door side) until it clears the rail web; TL from a step stool on the walkway.
- [ ] 4.3.3 — Lift each **left removable rail section** straight up off its near-end dowels and the L bracket.
- [ ] 4.3.4 — Lay both **rail sections** on the far walkway grating, flat on their webs, side by side, clear of the purple X-slide at the left end.
- [ ] 4.3.5 — Bungee both **rail sections** to the grating: two cords across both, one near each end.
- [ ] 4.3.6 — Lift out the **left walkway** and the door-end near-deck section.
- [ ] 4.3.7 — Release the four **1590A13 draw latches** on each apron strip.
- [ ] 4.3.8 — Lift each **strip** off its chamfer.
- [ ] 4.3.9 — Stow both **strips** inside.
- [ ] 4.3.10 — Turn the **drum** until its opening faces the walkway.
- [ ] 4.3.11 — Twist the **drum-lock knob** (on the drum floor) out of its rest notch.
- [ ] 4.3.12 — Nudge the **drum** until the pin clicks into its receiver block.
- [ ] 4.3.13 — Tug the **drum** both ways: it must not move.
- [ ] 4.3.14 — Release both **1619A74 cam latches** on the panel.
- [ ] 4.3.15 — Swing the **panel** ~56° inboard, assisted.
- [ ] 4.3.16 — Slow the **panel** by hand and hold it where the top stay reaches: nothing stops the swing but you.
- [ ] 4.3.17 — Pin the top **stay** to the top wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] 4.3.18 — Turn the **turnbuckle** until the other jaw lines up with the top panel eye, then pin it: spacer washers, cotter in.
- [ ] 4.3.19 — Turn the top **turnbuckle** until the slack is out of both pins.
- [ ] 4.3.20 — Carry the muslin out through the door opening.
- [ ] 4.3.21 — Hang it to dry, horizontal if possible (poles or a rope line).
- [ ] 4.3.22 — Allow 20–60 minutes to dry.
- [ ] 4.3.23 — Allow ~30 more minutes after touch-dry for the final color.
- [ ] 4.3.24 — Before the next print, close the panel again: §1.3.16 to §1.3.35.

## 8. Extended Deployment — On-Site Water Top-Up (optional)
**Cargo doors stay closed.**

Use this for stays longer than one Blue fill (~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints; ~<!-- BEGIN fact:prints_max_fill -->17<!-- END fact:prints_max_fill --> with the totes topped up), then repeat Phases 2–4.

- [ ] TU.1 — Remove the X1 **dust cap**.
- [ ] TU.2 — Connect the **bowser/tanker hose** to X1.
- [ ] TU.3 — Open **BV-16** (IBC-1 fill).
- [ ] TU.4 — Fill (controlled at the bowser) and check the IBC-1 level.
- [ ] TU.5 — Close **BV-16**.
- [ ] TU.6 — Open **BV-17** (IBC-2 fill).
- [ ] TU.7 — Fill and check the IBC-2 level.
- [ ] TU.8 — Close **BV-17**.
- [ ] TU.9 — Shut off at the bowser.
- [ ] TU.10 — Disconnect and re-cap X1, cam levers vertical.
- [ ] TU.11 — Book the hauler (§5.4.11).
- [ ] TU.12 — Put on nitrile gloves.
- [ ] TU.13 — Remove the **dust cap** on **X3** (Brown) or **X4** (Waste).
- [ ] TU.14 — Connect the **hauler's hose**.
- [ ] TU.15 — Brown (X3): open **BV-02**.
- [ ] TU.16 — Waste (X4): open **BV-07**.
- [ ] TU.17 — Waste (X4): open **BV-15** (IBC-4 draw, at the corridor mouth, beside BV-07).
- [ ] TU.18 — Switch ON that pump's local switch (**S-05** or **S-03**) — one tote at a time.
- [ ] TU.19 — When the pump draws air (the dip tube leaves about 36 L in the tote), switch it OFF.
- [ ] TU.20 — Close **BV-02** / **BV-07**.
- [ ] TU.21 — Waste: close **BV-15**.
- [ ] TU.22 — Hold a **container** under the port to catch the water left in the pipe.
- [ ] TU.23 — Disconnect and re-cap the port, cam levers vertical.
- [ ] TU.24 — Pour what the container caught into the hauler's hose or a waste container.
- [ ] TU.25 — File the hauler's paperwork.
- [ ] TU.26 — Resume from [Phase 2](#5-phase-2-loading-the-image-plane).

> **Before transport:** return the totes to their transport fill states — Blue drained, Waste within its return-haul limit ([§5.5](#55-transport-mode-conversion-packing-up)).

## 9. Phase 5 — Cleanup and Close-Down
**Time: ~30 minutes. White light.**

### 5.1 After Each Print
- [ ] 5.1.1 — Put on nitrile gloves.
- [ ] 5.1.2 — Set **3W-DV-02** to **Waste**.
- [ ] 5.1.3 — Pour leftover working sensitizer into the tray.
- [ ] 5.1.4 — Run **P-04** to drain it.
- [ ] 5.1.5 — Rinse the **roller trays**, rollers and brushes in the tray right away.
- [ ] 5.1.6 — Park the **spray bar** at the **near (pinhole-wall) end** of its travel — empty, the beam's arch stands highest, and the near end has the most room under the walkway arms ([Processing Tray & Spray Bar §3.4](processing-tray-and-spray-bar.md)).
- [ ] 5.1.7 — Undo the three **hook-and-loop straps**, press in both buttons of the spring clip, pull the **telescoping pole** off the arm tube and stow it with its straps.
- [ ] 5.1.8 — Check **fans A and B** are running (circuits A and B).
- [ ] 5.1.9 — Ventilate at least **30 minutes** after development (longer when hot).

### 5.2 End of Day
- [ ] 5.2.1 — Seal Part A and Part B in their dark bottles (they keep 6–8 weeks).
- [ ] 5.2.2 — Switch OFF the **evaporative cooler** (circuit E).
- [ ] 5.2.3 — Switch OFF the **master pump switch** (switch 4, circuit C).
- [ ] 5.2.4 — Switch OFF **fans A and B** at their switches.
- [ ] 5.2.5 — Switch OFF the **safelight** (circuit D).
- [ ] 5.2.6 — Switch OFF the **white light** (circuit F).
- [ ] 5.2.7 — Open switch 2, the **PV disconnect**. Leave switch 1 (main) closed so the safelight works; shore charging does not need it.
- [ ] 5.2.8 — Leave the **shore charger** connected overnight if available.
- [ ] 5.2.9 — From outside, check the pinhole's **dark slide** stands on its stop and put its **transport screw** back in.

### 5.3 Securing the Container Overnight
- [ ] 5.3.1 — Lock the drum and bring the exterior equipment in: do §5.5.8 to §5.5.43 (drum locked facing the walkway; cooler, solar panels and shade canopy in; top stay on). The next session's §1.3 unlocks it (1.3.34).
- [ ] 5.3.2 — Close and latch the **cargo doors**.
- [ ] 5.3.3 — Next session: set up again from §5.6.

### 5.4 Wash-Water Disposal
Spent wash water leaves only through the X3/X4 ports (TU.11). Never discharge a tote to a storm drain, soil or waterway.

- [ ] 5.4.1 — Keep the **tote caps and valves** closed between pump-outs.

**Before the first deployment — one-time wash-water confirmation (T5), after the built system has run a full wash** ([Wash-Water Classification](wash-water-classification.md); method in [Sensitizer Trials §4.5](sensitizer-trials.md)):

- [ ] 5.4.2 — Order the accredited lab's sample kit for the five T5 analyses.
- [ ] 5.4.3 — Set up the IBC-4 pump-out (TU.12, TU.13, TU.16, TU.17), with a short hose into a waste container in place of the hauler's hose.
- [ ] 5.4.4 — Switch ON **S-03** and run off about 1 L into the waste container.
- [ ] 5.4.5 — Fill a clean polyethylene container from the hose.
- [ ] 5.4.6 — Switch OFF **S-03**.
- [ ] 5.4.7 — Close, disconnect and re-cap (TU.20 to TU.24).
- [ ] 5.4.8 — If IBC-3 will be pumped out, repeat at **X3** with **BV-02** and **S-05**.
- [ ] 5.4.9 — Fill, label, pack and ship the lab's bottles (Sensitizer Trials §4.5.2, steps 4–6).
- [ ] 5.4.10 — Wait for the lab report to pass (Sensitizer Trials §4.5.3) before the first deployment.

**Every disposal:**

- [ ] 5.4.11 — Book a liquid-waste hauler or a wastewater plant that accepts the water.
- [ ] 5.4.12 — Keep the hauler's paperwork with the disposal record.

### 5.5 Transport Mode Conversion (Packing Up)
**Time: ~10 minutes. Single-person operation.**

- [ ] 5.5.1 — Do the after-print and end-of-day steps (§5.1, §5.2).
- [ ] 5.5.2 — Stow all interior items.
- [ ] 5.5.3 — Return the **film-plane cross-slides** to datum.
- [ ] 5.5.4 — Set all four corners to matching depth, throw the three rail brakes (BL, BR, TR) and tighten the three slide levers.
- [ ] 5.5.5 — Remove any mounted muslin and stow it rolled; close the **magnet box** and stow it.
- [ ] 5.5.6 — Knock down the **demountable brace cage**.
- [ ] 5.5.7 — Fold up the **chemistry prep shelf** and turn its **latch handle** a quarter turn, until the handle and the cam behind it point down.
- [ ] 5.5.8 — Turn the **drum** until its opening faces the walkway.
- [ ] 5.5.9 — Twist the **drum-lock knob** (on the drum floor) out of its rest notch.
- [ ] 5.5.10 — Nudge the **drum** until the pin clicks into its receiver block.
- [ ] 5.5.11 — Tug the **drum** both ways: it must not move.
- [ ] 5.5.12 — Pull the **flex duct's coupling** out of the cooler inlet.
- [ ] 5.5.13 — Push the **gasketed end cap** into the cooler inlet until it sits flush.
- [ ] 5.5.14 — Drain the **cooler reservoir** completely.
- [ ] 5.5.15 — Unplug and stow the **cooler's cord**.
- [ ] 5.5.16 — Open switch 3, the **Circuit-E disconnect**.
- [ ] 5.5.17 — Unscrew each far-end **thumb screw** (under the L bracket) until it drops clear of the rail; TL from a step stool on the walkway.
- [ ] 5.5.18 — Unscrew each near-end **thumb screw** (cargo-door side) until it clears the rail web; TL from a step stool on the walkway.
- [ ] 5.5.19 — Lift each **left removable rail section** straight up off its near-end dowels and the L bracket.
- [ ] 5.5.20 — Lay both **rail sections** on the far walkway grating, flat on their webs, side by side, clear of the purple X-slide at the left end.
- [ ] 5.5.21 — Bungee both **rail sections** to the grating: two cords across both, one near each end.
- [ ] 5.5.22 — Lift out the **left walkway** and the door-end near-deck section.
- [ ] 5.5.23 — Release the four **1590A13 draw latches** on each apron strip.
- [ ] 5.5.24 — Lift each **strip** off its chamfer.
- [ ] 5.5.25 — Stow both **strips** strapped inside.
- [ ] 5.5.26 — Unplug **fan B's coiled cord** at the box on the pinhole wall, and tuck it behind the fan.
- [ ] 5.5.27 — Release both **1619A74 cam latches** on the panel.
- [ ] 5.5.28 — Swing the **panel** ~56° inboard, assisted.
- [ ] 5.5.29 — Slow the **panel** by hand and hold it where the top stay reaches: nothing stops the swing but you.
- [ ] 5.5.30 — Pin the top **stay** to the top wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] 5.5.31 — Turn the **turnbuckle** until the other jaw lines up with the top panel eye, then pin it: spacer washers, cotter in.
- [ ] 5.5.32 — Turn the top **turnbuckle** until the slack is out of both pins.
- [ ] 5.5.33 — Tighten both **jam nuts** on the top turnbuckle.
- [ ] 5.5.34 — Carry the **cooler** in (~<!-- BEGIN fact:cooler_weight_kg -->7<!-- END fact:cooler_weight_kg --> kg / <!-- BEGIN fact:cooler_weight_lb -->16<!-- END fact:cooler_weight_lb --> lb).
- [ ] 5.5.35 — Set it on its ply base on the near-walkway wide section, between the first two wide brackets: narrow side along the wall, back against the wall.
- [ ] 5.5.36 — Strap it down with the 2 ratchet straps, run along the wall to the bracket arm on each side.
- [ ] 5.5.37 — Check the anti-slide cleats.
- [ ] 5.5.38 — Stow the **flex duct** alongside.
- [ ] 5.5.39 — Unplug the six **solar leads** from the power panel and from the solar panels, and coil them. The PV disconnect must be open (5.2.7).
- [ ] 5.5.40 — Carry the three **solar panels** in and stand them on their long edge on the near walkway, in front of the filter skid, against the two **rest rails**, a **foam sheet** between each panel ([Walkway Sheet 1](walkway-report.md)).
- [ ] 5.5.41 — Set the two **end chocks** on the deck at each end of the stack.
- [ ] 5.5.42 — Strap the stack to the **rest rails** (2 straps) and down through the grating to the **cantilever arms** (2 straps).
- [ ] 5.5.43 — Take down the **shade canopy** and carry it in.
- [ ] 5.5.44 — For transport: take the 2 screws out of the **cooler outlet's cover** on the power panel, holding the outlet in place, and lift the cover off.
- [ ] 5.5.45 — Screw the **travel plate** on in its place, foam side in, with the same 2 screws, until the foam closes all round.
- [ ] 5.5.46 — Stow the **outlet's cover** inside.
- [ ] 5.5.47 — Pin the bottom **stay** to the bottom wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] 5.5.48 — Turn the **turnbuckle** until the other jaw lines up with the bottom panel eye, then pin it: spacer washers, cotter in.
- [ ] 5.5.49 — Turn the bottom **turnbuckle** until the slack is out of both pins.
- [ ] 5.5.50 — Tighten both **jam nuts** on the bottom turnbuckle.
- [ ] 5.5.51 — Close and latch the **cargo doors**.
- [ ] 5.5.52 — Switch off all circuits except the safelight standby.
- [ ] 5.5.53 — Pull each **battery strap** tight at its cam buckle, one round each pack.
- [ ] 5.5.54 — Check each tote sits square on its **friction pads**, 3 under each pallet runner ([IBC Stacking Report §4.4](ibc-stacking-report.md#44-friction-matting)).
- [ ] 5.5.55 — Check every **self-drilling screw** in the front-bar cleats is seated: 2 into the bar at each of the 16 cleats, 6 into the upright at each of the 8 corridor ends ([IBC Stacking Report §3.5](ibc-stacking-report.md#35-fastener-weld-schedule-fabrication)).
- [ ] 5.5.56 — Check each of the 4 **IBC tote straps** is hooked on its **end-wall D-ring** and its top-tier **front lash ring**, over the top tote ([IBC Stacking Report §4.2](ibc-stacking-report.md#42-ratchet-straps)).
- [ ] 5.5.57 — Tighten the 4 strap **ratchets** at the front rings until snug, no more, with an **edge protector** under each strap on the cage's front top rail.
- [ ] 5.5.58 — Re-check their tension after the first 50 km.
- [ ] 5.5.59 — Check **dust caps** are on X1, X3 and X4, cam levers vertical, inside the recess box.
- [ ] 5.5.60 — Check **BV-02** and **BV-07** are closed.
- [ ] 5.5.61 — Check **S-05** and **S-03** are OFF.

### 5.6 Operational Mode Conversion (Setting Up)
Follow [§1.3](#13-mode-conversion-transport-to-operational), then re-deploy the chemistry prep shelf (§1.7.3) and do the dark-adaptation check (§1.4.5 to §1.4.7).

## 10. Maintenance

Recurring upkeep between deployments. The design reason for each item is in the subsystem report cited.

### Water storage ([Water System Report §9](water-system-report.md))

| Task | Frequency | Procedure |
|------|-----------|-----------|
| Flush Brown IBC-3 | Every 5 prints | Rinse with clean water and inspect for sediment. The rinse goes out with the Brown pump-out (X3). The dip tube leaves the bottom ~30mm behind: drain that residue and its sediment through the IBC-3 clean-out into a container: take the cap off the bottom outlet, open its valve, then shut the valve and refit the cap. Both go out with the hauled wash water (§5.4). |
| Drain the IBC-4 clean-out | After a hauler pump-out, when sediment builds, or before long storage | Drain the residue below the dip tube's foot through the IBC-4 clean-out into a container: take the cap off the bottom outlet, open its valve, then shut the valve and refit the cap; it goes out with the hauled wash water (§5.4). |
| Drain and rinse the Blue IBCs | Annually, or before long storage | Prevents biofilm. |
| Inspect BV-14 (IBC-3 draw), BV-15 (IBC-4 draw), the Blue valve station (BV-12, BV-13, BV-16, BV-17), the four tote outlet valves (shut, caps, on) and every hose and its clamps | Before every transport | Check for leaks. |
| Look at the upper totes' four hoses where they pass under the cage rail | After the first move | Look for rubbing. Marked: replace the hose, and lower the corridor frame's top rails ([Build Checkpoints](build-checkpoints.md)). |
| Tote top caps and breathers | Monthly | Check each cap and breather is tight, and each breather is clean and not stuck shut. |

Wear nitrile gloves and eye protection when handling the wash tray, liner or filter cartridges: the
fine Prussian blue particles irritate skin and eyes.

### Plumbing and filter skid ([Plumbing Report §9](plumbing-report.md))

| Interval | Task |
|----------|------|
| Before each session | Verify all valve positions per §4.2 |
| Before each session | Run P-04 for 2 minutes to verify filter flow; draw a sample at SV-01 and check pH of filtered output |
| After each session | Run P-04 to evacuate residual tray water, with 3W-DV-02 set per §4.2 |
| Monthly | Inspect all pipe joints for leaks; tighten compression fittings if needed |
| Monthly | Check the four foot screws on each pump for tightness |
| Monthly | Inspect filter housing clamp bands and mounting machine screws (tee-nut joints) |
| Every ~40 prints | Replace F-03 (CTO carbon block) cartridge |
| When the pressure gauge before F-01 reads 12 PSI with P-04 running, or every ~50 prints | Replace F-01 (5μm sediment) cartridge |
| Every ~60 prints | Replace F-02 (KDF-55) cartridge |
| Quarterly | Check accumulator pre-charge pressure (should hold 30 PSI) |
| Quarterly | Inspect check valves CV-1 (X1 fill line) and CV-2 / CV-3 (the two waste legs, at the foot of the drain-riser spine) for proper seating |
| Annually | Inspect plywood panel for delamination or moisture damage; reseal if needed |
| When a far-left film-rail bracket comes off or goes back | Two people. Swing the far cargo door clear. One holds the outside plate from outside (it has the threads, there are no nuts); the other turns the four bolts from inside. Refit with fresh sealant and Loctite 243, 60 N·m |

**Filter replacement:** with the master pump switch off (P-04 stopped), set 3W-DV-02 to Waste so nothing flows to the filters. Place a bucket under the housing. Turn the sump
bowl counter-clockwise with the Big Blue wrench (included with the housing). Remove the spent
cartridge, inspect the housing interior, insert the new cartridge, re-seat the sump bowl and
hand-tighten plus ¼ turn. Return 3W-DV-02 to Brown; at the next wash, check the housing for leaks while P-04 runs. Bag spent cartridges
for disposal.

### Processing tray and spray bar ([Processing Tray & Spray Bar §6](processing-tray-and-spray-bar.md))

| Task | Frequency | Procedure |
|------|-----------|-----------|
| Tray wipe-down | After each session | Remove LDPE liner, wipe tray with damp cloth, inspect sump for debris |
| Sump pickup clean | Monthly | Open the snap clip beside the suction pipe's top elbow (above the near walkway) at its catch with a flat screwdriver, lift the pipe about 20mm, pull the strainer down out of its coupling, rinse the grille, push it back fully home, press the pipe down into the clip until it clicks shut |
| Spray nozzles | Monthly | Slide the figure-8 clamp off one manifold end, unfold it and flush the manifold with clean water; refold and re-clamp. Unscrew the nozzles and soak them in vinegar to clear mineral deposits. Screw them back in by hand until the collar meets the pipe, slot straight down |
| Spray-bar cheek bolts | Monthly | Check the spray-bar cheek through-bolts and cheek-to-wing bolts are tight (2 + 4 per carriage) |
| Wheel inspection | Quarterly | Check for flat spots, debris in tread, axle pin retention |
| Hose inspection | Quarterly | Check for kinks and abrasion; check the hose is pushed fully onto the center tee's top barb |
| Tray panel flange | Annually | Inspect silicone gasket, retighten flange bolts if needed |

For deep cleaning or nozzle service, lift out the right walkway grate and extract the beam through that opening.

### IBC frame and totes ([IBC Stacking Report §10](ibc-stacking-report.md))

| Interval | Task |
|----------|------|
| Every use | Visually inspect ratchet strap tension before transport |
| Every 10 prints | Inspect the tote top caps and outlet valves for drips; tighten or replace the top-cap gasket, or replace a dripping outlet valve |
| Every 10 prints | Check external camlock fittings for cross-threading; clean dust caps |
| Every 6 months | Inspect the front lash-ring and end-wall D-ring welds for cracking; check the 4 end-wall D-ring plates' through-bolts are tight (~90 N·m) and their exterior sealant intact; load-test straps |
| Every 6 months | Inspect lashing rings + ratchet straps for wear; re-tension straps |
| Annually | Inspect frame welds (all joints) for fatigue cracking |
| Annually | Touch up the frame's powder coat where chipped or rusted (7776830 flat-black aerosol) |
| Every 6 months | Inspect the friction pads (3 under each tote pallet runner) for tears, or pads crept out from under the runner |
| Annually | Check the self-drilling screws in the front-bar cleats are seated and tight: 2 into each bar end, 6 into the upright at each corridor end |
| As needed | To swap a tote, drain it, undo the clamps of its two hoses in the corridor and pull the hoses off |
| As needed | Tie the hose ends on top of the tote's cage. IBC-4's clamps are behind the rear panel: reach them from above, with IBC-2 off |
| As needed | Then take the tote's front bars, cleats and wall hangers off ([IBC Stacking Report §3.8](ibc-stacking-report.md#38-assembly-weld-sequence)) |
| Annually | Inspect the wall-hanger bolts and the upright floor-anchor bolts for loosening; re-torque to the [IBC Stacking Report §3.5](ibc-stacking-report.md#35-fastener-weld-schedule-fabrication) schedule |
| Annually | Flush all internal pipes with clean water; inspect for biofilm |
| As needed | Replace camlock gaskets if leaking |
| As needed | Clean IBC interiors between circuit changes: flush with clean water first, then bleach rinse + water flush. Never put bleach into a tote that still holds wash-water residue |

### Chemistry prep shelf ([Chemistry Prep Shelves §8](chemistry-prep-shelves.md))

| Interval | Task |
|----------|------|
| Monthly | Inspect the hinge, chain stays, quick-links, the four M8 eye bolts (two at the wall anchors, two in the board's front-corner tee-nuts), the wall-plate bolts and the cam latch for corrosion and tightness |

Deployment and stowing are in §1.7.3 and §5.5.7.

### Hinged panel and light trap ([Hinged Panel Report §9](hinged-panel-report.md))

| Interval | Task |
|----------|------|
| Every use | Dark-adaptation light seal check (5 min) — mark any light points with gaffer tape (§1.8) |
| Every 20 mode conversions | Inspect the EPDM cut seals at the swing boundaries (Yd180/2287) for wear |
| Every 6 months | Inspect EPDM perimeter gasket compression; replace if permanently deformed |
| Every 6 months | Inspect the drum foam end seals (top/bottom) for wear and adhesion, and the four strip brushes for flattened or missing bristles |
| Annually | Inspect the wall-stay turnbuckles, jaw pins, cotters and the four stay eyes (wall and panel); check there is no slack and the jam nuts are tight at the locked angle |
| Annually | Grease the 51118 pivot thrust bearing; the iglide journal bushings run dry — do **not** oil/grease them — wipe the post journal bands clean and check for free, smooth rotation |
| Annually | Check SKF 6215 bearings for roughness — sealed for life, replace only if failed |
| Annually | Check the left film rails seat square to datum on their near-end dowels and far L brackets, and all four thumb screws hold firm |
| Annually | Inspect the cam latches for clamp force; adjust the latching distance or replace the keeper |
| Every 2 years | Replace the drum foam end seals and renew their silicone bead |
| As needed | Re-apply flat black interior paint where scuffed or worn |

### Ventilation and cooling ([Ventilation Report §10](ventilation-report.md))

| Interval | Task |
|----------|------|
| Before each session | Inspect shade canopy for tears or collapsed frame sections |
| Monthly | Clean fan blades and baffle duct interiors (dust accumulation reduces airflow) |
| Monthly | Inspect Deutsch DT connectors at Fan B flex cable for corrosion |
| Every 6 months | Check cooler pad condition — replace if mineral buildup reduces airflow |
| Every 6 months | Inspect baffle duct welds for cracking or corrosion |
| Every 6 months | Tighten any loose screw at the wall end of each fan duct (8 per duct) |
| Annually | Replace evaporative cooler pads regardless of condition |
| Annually | Inspect shade cloth for UV degradation; replace if shade factor drops below 70% |

### Film plane mechanism ([Film Plane Mechanism Report §8](film-plane-mechanism-report.md))

| Interval | Task |
|----------|------|
| Before each session | Verify the three rail brakes and three slide levers are locked after repositioning |
| Monthly | Wipe the U-channel rails clean of grit — the acetal skate and UHMW pads run **dry** (no lubricant) |
| Monthly | Inspect the acetal rollers and UHMW slide pads for wear or embedded grit |
| Every 6 months | Check each corner rod end for play, its two jam nuts for tightness and its neoprene boot for tears — replace the boot if split, the rod end if it shows rust |
| Annually | Inspect the plain-6061 frame angle and corner L-brackets for pitting; replace on pitting |
| Annually | Verify rail mounting bolts for torque at all four rail positions |

### Muslin magnetic mount ([Film Clamp Mechanism Report §5](film-clamp-mechanism-report.md))

| Interval | Task |
|----------|------|
| After each session | Rinse the magnets and knobs in clean water and dry them (sensitizer residue); wipe the receptive strip |
| Before each session | Count the magnets (<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> + spares) and set aside any whose powder-coated case is chipped through to metal, or whose knob is loose |
| Monthly | Check the receptive strip is bonded flat on all four edges; re-press or replace any lifted length |
| Every 6 months | Verify the magnets hold the muslin taut under gravity at <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt |

### Electrical ([Electrical Report §9](electrical-report.md), [Electrical Safety Report §7](electrical-safety-report.md))

| Interval | Task |
|----------|------|
| Before each session | Check battery state of charge via Victron Connect app |
| Before each session | Verify all circuit fuses are intact on the Blue Sea 5026 fuse block, and the Circuit-E 40A ANL fuse |
| Before each session | Test safelight (Circuit D) and white light (Circuit F) switches |
| Before each session | Wet-zone connectors seated and dry; no liquid pooling at any connection |
| Before each cooling session | Trip-test the Circuit-E cooler-outlet GFCI; cord and outlet undamaged |
| Monthly | Check the ceiling trunk screws, the cable P-clips on their studs and the conduit routing for chafe |
| Monthly | Inspect the sealed AT connectors at the corridor pumps for corrosion |
| Monthly | Make the main panel dead first ([Electrical Report §7.7](electrical-report.md#panel-dead)). Terminals for corrosion/discoloration (heat); re-grease as needed; fuse and disconnect tight |
| Every 6 months | Clean solar panel surfaces; check MC4 connector seals |
| Every 6 months | Inspect EPDM gasket on external power panel for compression set |
| Annually | Test battery BMS function (charge/discharge cycle under monitoring) |
| Annually | Inspect the ground-stake connection and measure earth resistance *(only if the optional earth stake is deployed — §1.5.24)* |
| Annually | Check pull-cord switch mechanisms for wear |

Before opening the fuse box, taking the fascia off or changing the main fuse, make the main panel dead ([Electrical Report §7.7](electrical-report.md#panel-dead)): switch 1 or an E-stop alone leaves the battery side of the contactor live. Use insulated tools.

### Walkway ([Walkway Report §12](walkway-report.md))

| Interval | Task |
|----------|------|
| Before each session | Inspect all grating clips are seated; test left walkway lift-out for freedom of movement |
| Before each session | Check the 5 floor-leg foot-plate anchors are tight; posts standing square |
| Monthly | Inspect cantilever bracket bolts for tightness (3× M12 std, 4× M12 widened) |
| Monthly | Check the right-walkway cantilever-arm CJ end-plate bolts (M12×90) to the IBC uprights and the combined-plate bolts for tightness |
| Monthly | Inspect GRP grating panels for cracks, delamination, or a worn grit top |
| Quarterly | Inspect reinforcing plates (exterior) for corrosion — touch up paint if needed |
| Quarterly | Inspect the right walkway cantilever-rectangle welds + wall cleats for corrosion and bolt tightness |

### Pinhole disc holder ([Pinhole Disc Holder Report §10](pinhole-disc-holder-report.md))

| Interval | Task |
|----------|------|
| Each disc change | Inspect the neoprene washer for a clean, unbroken seat; replace if nicked or set |
| Every 6 months | Check the four ring screws are snug and free of rust, and the retaining ring seats flat |
| Every 6 months | Dark slide: brush out the frame's groove and its two drain gaps; replace the felt if worn, torn or loose; touch up bare paint |
| When the plates are unbolted | Inspect the 3/32in neoprene adapter gasket; cut a new one from the sheet if torn or compression-set |
| As needed | Store spare pinhole boards flat in a protective sleeve — the 0.05mm aluminum shim is easily creased |

## 11. Changing the Front-Board Carrier (Pinhole ↔ Lens)
Tool: a 5mm hex key, for the four ring screws ([Pinhole Disc Holder Report §7](pinhole-disc-holder-report.md)).

- [ ] FB.1 — From outside, check the **dark slide** is shut and stands on its stop, so the container stays dark.
- [ ] FB.2 — Unscrew the four **ring screws** with the 5mm hex key until they are free of the plate.
- [ ] FB.3 — Lift the **circular retaining ring** off.
- [ ] FB.4 — Remove the **carrier** from the Ø82 seat.
- [ ] FB.5 — Fit the new **carrier** (a pinhole board, or a lens board) into the seat, against the washer.
- [ ] FB.6 — Replace the **retaining ring** and tighten the four ring screws evenly with the 5mm hex key, until the ring is snug and flat.

## 12. Exposure Adjustment Table
*Full reference table for use in Phase 3.*

| Condition | Exposure | Note |
|-----------|----------|------|
| Baseline | 35 min | Direct full sun, summer, 10:00–14:00 (Ware formula) |
| Thin haze | 55 min | |
| Broken cloud | 70 min | |
| Heavy overcast | 140 min | |
| Early/late sun | 70 min | |
| Winter mid-latitude | 55 min | |
| Thin haze + early sun | 105 min | Multiply factors: 1.5 × 2.0 |

## 13. Troubleshooting

| Symptom | Likely cause | Action |
|---------|-------------|--------|
| Image very faint after full drying | Underexposure | Increase time by 50% |
| Image too dark / no highlight detail | Overexposure | Reduce time by 30% on next print |
| Streaks or tide-marks | Uneven coating or drips during development | Improve roller technique; ensure even wash flow |
| Soft or blurred image | Muslin slack at coating or during exposure | Re-tension: lift and re-seat the magnets along the slack edge; check frame is not vibrating in wind |
| Blue haze (fogging) in shadows | Light leak or sensitizer exposed to UV before loading | Re-inspect light trap and the dark slide's felt; check sensitizer storage |
| Uneven color — cool/warm zones | Humidity variation across coating | Ensure even pre-misting if in dry climate |


## 14. See Also
- [Electrical Report](electrical-report.md) — power system and circuits; [Hinged Panel Report](hinged-panel-report.md) — light trap; [Ventilation Report](ventilation-report.md) — cooling
- [Film Plane Mechanism](film-plane-mechanism-report.md) — image plane adjustment and setup
- [Pinhole Disc Holder (Front Board)](pinhole-disc-holder-report.md) — quick-change pinhole disc / lens swap procedure
- [Chemistry Shopping List](chemistry-shopping-list.md) — chemistry suppliers and quantities
- [Processing System](water-system-report.md) — water system circuit operation