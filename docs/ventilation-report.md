<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Ventilation & Cooling

## 1. Purpose

TBS-001 requires active ventilation and cooling to maintain safe operator working conditions and acceptable chemistry coating temperatures inside a sealed steel container. This report consolidates the complete ventilation and cooling specification: thermal analysis, fan system, evaporative cooler, light-safe duct penetrations, shade canopy, and operating modes.

The body of the report covers what the ventilation and cooling system is and why; the shop drawings for every fabricated part are in [Appendix A](#appendix-a-fabrication-drawings).

All ventilation and cooling components run at 12V DC from the solar/battery power system. See [Electrical Report](electrical-report.md) for circuit assignments and wiring.

---

## 2. Thermal Problem

Using a Palm Springs summer deployment as a reference point (ambient 40–45°C, direct irradiance 1,000 W/m²), a 20ft ISO steel container in direct sun reaches interior temperatures of 65–75°C without intervention. Two constraints drive the cooling design:

| Constraint | Limit | Source |
|-----------|-------|--------|
| Operator safety | Interior < 40°C | OSHA heat illness prevention guidelines |
| Chemistry coating | Interior < 35°C | Cyanotype sensitizer application window |

Without any mitigation, the container is unusable in summer daytime. The system uses three complementary strategies to bring the interior within working range.

---

## 3. Cooling Strategy

| Method | Interior ΔT | Cost | Power | Required? |
|--------|------------|------|-------|-----------|
| 70% shade cloth canopy over container | −15 to −20°C | ~<!-- BEGIN costing:vent-shade -->$236<!-- END costing:vent-shade --> | None | **Yes — always** |
| Scheduling (shoot before 09:00 / after 18:00 in summer) | −10 to −15°C effective | $0 | None | Recommended |
| Evaporative cooler (swamp cooler) — 120V AC via 12V inverter | −10 to −15°C additional | ~<!-- BEGIN costing:vent-cooler-inverter -->$242<!-- END costing:vent-cooler-inverter --> (cooler + inverter) | <!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus -->W on 12V bus | **Yes — in temperatures above 30°C ambient** |

Combined (shade canopy + cooler + scheduling): interior temperature reaches 25–32°C — within operator working range.

> **Why evaporative cooling works in hot climates (e.g. Palm Springs):** Evaporative (swamp) cooling is most effective when ambient relative humidity is low. Palm Springs in summer averages 10–18% RH — optimal for this technology. At 15% RH and 42°C ambient, an evaporative cooler can reduce temperature by 15–18°C, bringing 42°C down to 24–27°C after the shade canopy's contribution. At the same conditions, a standard 9,000 BTU mini-split uses 900W vs. the evaporative cooler's ~<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus -->W on the 12V bus (<!-- BEGIN fact:evap_cooler_w_ac -->82<!-- END fact:evap_cooler_w_ac -->W AC through the inverter) — a ~9× power saving.

---

## 4. Ventilation Fans

For operator comfort during processing in warm conditions, but also to ensure there is fresh air exchange within the space.

Longitudinal section showing the cross-flow ventilation path: Fan B intake at the cargo door panel (low position), diagonal airflow up through the container volume, Fan A exhaust at the sealed end wall (high, in the plumbing corridor above the X1 fill port). Evaporative cooler intake duct on the pinhole wall.

**Sheet 1 — Container Ventilation Section**

![TBS-001 Ventilation — Sheet 1: Container Longitudinal Section](assets/ventilation-sheet1.png)


| Parameter | Specification |
|-----------|---------|
| Fan | Orion OD172SAP-12HHB, 12V DC (rated 10–13.2V), 172×150×51mm (6in frame) — [datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf) |
| Airflow per fan | 290 CFM free air; both fans working through their ducts: 150–169 CFM, estimated (§7) |
| Power draw (each) | 50.4W (4.20A at 12V), no speed control; <!-- BEGIN energy:fan-w -->57.9<!-- END energy:fan-w -->W on the 12V bus through its converter |
| Max static pressure | 0.95in H₂O |
| Noise (each) | 56 dBA |
| Supply | One Victron Orion-Tr 12/12-9 converter per fan, set to 12.8V (§8) |
| Fuses | 10A at the fuse block, 10A after the converter |
| Cost  | ~<!-- BEGIN costing:vent-fans -->$186<!-- END costing:vent-fans --> |

### 4.1 Fan Positions

| Fan | Location | Mounting | Function |
|-----|----------|----------|----------|
| Fan B (intake) | Hinged panel, near corner zone by the pinhole wall | Baffle duct + fan on the interior face of the panel's 18mm plywood band (§4.3) | Fresh air intake — draws cooler air near floor level |
| Fan A (exhaust) | Sealed end wall, in the plumbing corridor above the X-port recess box | Baffle duct + fan on the interior face of the wall penetration (§4.2) | Exhaust warm, humid air during processing and drying |

Both fans are 12V DC **Orion OD172SAP-12HHB axial fans** (172×150×51mm). Each sits at the inner mouth of its baffle duct, <!-- BEGIN fact:fan_a_duct_mm -->300<!-- END fact:fan_a_duct_mm -->mm deep for Fan A and <!-- BEGIN fact:fan_b_duct_mm -->225<!-- END fact:fan_b_duct_mm -->mm for Fan B, so duct and fan project into the container (Sheet 2); only the louver is outside. Cross-flow ventilation runs diagonally: **low intake at the cargo door end → high exhaust at the sealed end** — fresh air enters near the floor, sweeps the working volume, and warm air discharges high.

> **Why this layout:** The intake sits on the cargo door panel (low) and the exhaust on the sealed end wall (high). With the v1,000L direct-stack the totes reach Z=<!-- BEGIN fact:ibc_stack_height_mm -->2,333<!-- END fact:ibc_stack_height_mm -->mm against the end wall in both flanking columns, leaving only the **<!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor** clear full-height. Fan A is therefore placed in that corridor — the only channel where its <!-- BEGIN fact:fan_a_duct_mm -->300<!-- END fact:fan_a_duct_mm -->mm baffle duct projects into clear space rather than into a tote — while preserving the diagonal low-in / high-out flow.

### 4.2 Fan A — Sealed End Wall Exhaust

Fan A serves a wall penetration in the sealed end wall, in the plumbing corridor directly above the X-port recess box; the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm corridor between the two 1,000L tote columns is the only full-height clear channel at this end. Its <!-- BEGIN fact:fan_a_duct_mm -->300<!-- END fact:fan_a_duct_mm -->mm baffle duct projects into the clear corridor; the X1 fill run, the P-03 → X4 drain and the drain-riser spine all pass under it. The fan sits on an adapter plate at the inside end of a light-safe baffle duct (see §4.4) screwed to the interior face of the wall by its bracket, four #12 × 3/4in drilling screws. A weatherproof louver with a mesh filter (McMaster 5708N17) on the exterior face protects the penetration from rain and debris. Because a flat louver cannot seat against the corrugated side wall, it mounts on a **25mm-deep 1/8in 5052 aluminum box frame** (a hat section). The frame's 380mm square back flange is fixed with #12 × 3/4in self-drilling screws to the corrugation **crests** from outside and sealed with a silicone/flashing bead over the valleys; the corrugated wall can't be cleanly bolted through, so there is no through-bolt. The louver's six studs pass through the 340mm square face, with their nuts and the mesh filter inside the box. See Sheet 2 for the assembly and Sheet 4 ([Appendix A](#appendix-a-fabrication-drawings)) for the frame. The fan, duct, and louver are permanently installed — no removal is required for mode conversion or transport.

**Wiring:** Fan A's wire run routes from the fuse block along the ceiling cable trunking to the sealed end wall, then drops down the plumbing corridor to the fan. The entire run is inside the container — no flex cable or weatherproof connectors are needed.

### 4.3 Fan B — Panel-Mounted Intake

Fan B is mounted low on the swinging hinged panel, so it travels with the panel during mode conversion (the ~56° transport swing about the pivot). The fan and baffle duct are interior-mounted (same as Fan A). The duct is <!-- BEGIN fact:fan_b_duct_mm -->225<!-- END fact:fan_b_duct_mm -->mm deep, shorter than Fan A's, so that the film's left edge and its slides pass the fan in every position the rails allow. A weatherproof louver (McMaster 5708N17, as on Fan A) on the panel exterior face is the only external component. During operation, the cargo doors are open (personnel access is via the revolving light trap drum), so fresh outside air is drawn in through the louver near floor level.

**Sheet 3 — Fan B Mount (plywood panel, tee-nut fixing)**
Fan B is on the swinging cargo-door (hinge) panel, so it cannot use Fan A's steel-wall fixing (an L-bracket wrapping the hole edge + Tek self-drilling screws). Instead the baffle duct's mounting flange bolts to the interior face of the panel's **18mm exterior plywood band** with **2× M8 from the interior into captive tee-nuts** set in the ply at the flange's top and bottom, clear of the louver's studs. As on Fan A, the fan sits inside at the duct's interior mouth and only the louver is on the exterior. The panel is too thin (24mm) for the louver's studs to take nuts behind it, so the louver bolts on the bench to a **1/8in 5052 adapter plate**, with its studs cut to 14mm. Its nuts drop into pockets routed into the band, and the plate screws to the ply at its four corners. The louver therefore comes off from outside without disturbing the duct. The band's louver opening, pockets and pilot holes are dimensioned on [hinged-panel Sheet 11](hinged-panel-report.md).

![TBS-001 Ventilation — Sheet 3: Fan B Mount (plywood panel, tee-nut fixing)](assets/ventilation-sheet3.png)

**Wiring:** Fan B's wire run routes from the fuse block along the ceiling cable trunking, then down the pinhole wall to a box beside the panel, level with the fan. A coiled cable (16 AWG, 2-conductor) with Deutsch DT 2-pin weatherproof connectors at each end runs from the box along the wall toward the door and out to the fan, clear of the film's left edge. Unplug it at the box before the panel swings to transport.

### 4.4 Light-Safe Baffle Ducts

Both fan penetrations include L-shaped offset baffles inside a duct stub to prevent light ingress while allowing unrestricted airflow:

- **Construction:** Black sheet metal, L-shaped offset — two flat baffle plates, each the **full 200mm duct height** (welded to the duct top and bottom so no light passes over or under them) × 125mm wide, set one against each side wall so each leaves a **75mm airflow gap** on the opposite side; air winds left↔right on a horizontal S-path while the overlap blocks the line of sight, inside a duct stub <!-- BEGIN fact:fan_a_duct_mm -->300<!-- END fact:fan_a_duct_mm -->mm deep (Fan A) or <!-- BEGIN fact:fan_b_duct_mm -->225<!-- END fact:fan_b_duct_mm -->mm (Fan B). The plates stand at one third and two thirds of the depth
- **Light path:** No straight line of sight from exterior to interior at any incidence angle — the full-height plates block top/bottom, the left/right offset blocks the center (horizontal S-path)
- **Airflow resistance:** The two 75 × 200mm gaps are the largest single loss on each fan's path (air through them at ~4.5 m/s). The gap width sets the light-tightness, so the gaps cannot simply be widened; §7 gives the airflow

**Sheet 2 — Fan & Baffle Duct Assembly**
Detail views of the L-shaped light-safe baffle duct construction for the 6" ventilation fans. Shows offset baffle geometry, duct stub dimensions, and light path verification. (The 8" cooler inlet's baffle box is on Sheet 5, [Appendix A](#appendix-a-fabrication-drawings).)

![TBS-001 Ventilation — Sheet 2: Fan & Baffle Duct Assembly](assets/ventilation-sheet2.png)

At the wall end the duct walls turn out 12mm into a lip that lies on the wall bracket (Fan A) or mounting flange (Fan B), each a 260 × 260mm plate of 3/16in (4.76mm) 6061-T6 aluminum. Eight M4 × 8 pan-head screws per fan, two a side, go through the lip into threads tapped right through the plate. Four washers under each head leave 4mm of thread in the plate, with the tip 0.8mm short of the wall face, so the plate still lies flat; a sealant bead behind the lip keeps the light out. The lip is cut away at the corners, for Fan A's drilling screws, and at Fan B's two M8 bolts. Each duct is screwed to its plate on the bench, before the plate goes up (Sheets 2 and 3).

On both fans the duct walls turn out into a 30mm mouth flange, 260 × 260mm outside; a **3/16in (4.76mm) 6061-T6 aluminum adapter plate** (Ø150 bore) bolts to it with 4× M5 and nuts, and the fan screws to the plate through the four Ø4.3 holes in its 3mm front flange (4× M4 into tapped holes, [datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf) pattern: all four on a Ø162 circle, two on the horizontal centerline and two offset to one side; the plate's tap positions are dimensioned on Sheet 2). The fan body is identical for both fans and the ducts differ only in depth, but the **mounting substrate differs** — Fan A bolts to the steel container end wall, while Fan B bolts to the swinging cargo-door panel's plywood band (see Sheet 3, §4.3). Both fans and ducts are fully interior-mounted — only the weatherproof louver is on the exterior face.

---

## 5. Evaporative Cooler

### 5.1 Specification

| Parameter | Specification |
|-----------|--------------|
| Model | **Hessaire MC18M** (120V AC) on a dedicated 12V→120V pure-sine inverter (Victron Phoenix 12/375 GFCI). Sizing justified in the [dimension audit](component-dimension-audit.md). |
| Dimensions | 508 × 254 × 711mm (20 × 10 × 28 in) |
| Weight | ~<!-- BEGIN fact:cooler_weight_kg -->7<!-- END fact:cooler_weight_kg --> kg (<!-- BEGIN fact:cooler_weight_lb -->16<!-- END fact:cooler_weight_lb --> lb) dry |
| Power draw | <!-- BEGIN fact:evap_cooler_w_ac -->82<!-- END fact:evap_cooler_w_ac -->W AC → **~<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus -->W on the 12V bus** (÷0.88 inverter efficiency) |
| Airflow | <!-- BEGIN fact:cooler_cfm_rated -->1,300<!-- END fact:cooler_cfm_rated --> CFM rated — **run on LOW** to match the Ø200 light-safe duct |
| Water consumption | ~4.8 gal tank; ~3 L/hour evaporated |
| Circuit | E — inverter DC feed 40A / 8 AWG; AC output GFCI-protected ([Electrical §7.6](electrical-report.md#ac-safety)) |
| Water source | Onboard 4.8 gal reservoir, topped up from the Blue circuit IBC tote |

### 5.2 Light-Safe Cooler Intake

The cooler sits on the ground outside the container, adjacent to the pinhole wall. A Ø200mm flexible insulated duct rises vertically from the cooler outlet, turns through a 90° elbow, and plugs into a fabricated **light-trap baffle box** on the wall's inside face (Sheet 5, [Appendix A](#appendix-a-fabrication-drawings)): the flex is clamped onto a gasketed 8in push-in coupling, which pushes from outside into the box's Ø8in inlet stub and pulls straight back out. The stub is a short length of galvanized 8in duct seam-sealed into the box's back plate: it runs from the coupling's gasket seat, 20mm inside the box, through the Ø210mm wall hole to 2mm inside the outer corrugation crests, and a bead of [Sikaflex-1a polyurethane](https://www.mcmaster.com/6937T93/) closes the stub-to-hole gap from outside. The light seal is at the hole, so no outside light reaches the corrugation recesses behind the box. The back plate runs 25mm past the lid and the floor as two bolting flanges. Each flange bolts with 2× M8 × 20 class 8.8 bolts into a horizontal 5/16 × 1in steel bar stitch-welded to the wall's inner flats. Each bar is 350mm long, one corrugation pitch plus one inner flat, so it spans a whole inner flat wherever the corrugation falls; it is tapped where it bridges a recess, so the bolt tail stands in the recess. The bars set the box 8mm off the wall, and its front stays 180mm out. Inside the box the air hits a baffle hung from the lid, runs down the back channel, under the baffle and up the front channel, and leaves through a slot in the top — two 180° turns, so no straight path lets light through, and the cool air enters high and sinks through the room. The box is sized to stay clear of the hinged panel's transport swing. Nothing projects past the wall skin, so the container keeps its ISO shipping envelope. Power (Circuit E) is **120V AC** from the interior inverter, presented at a **GFCI-fed weatherproof outlet (in-use cover)** on the external power panel — the same flush-mount panel that carries the solar and shore power inputs. A 1.5m outdoor SJOOW cord connects the panel outlet to the cooler; both the cord and flex duct are disconnected and stowed inside the container for transport. The AC isolation/GFCI/equipotential-bonding design is in [Electrical Report §7.6](electrical-report.md#ac-safety); the full wire path is in [Electrical Report §7.3](electrical-report.md#73-wiring-construction).

This arrangement requires no permanent external mounting — the cooler is simply placed, connected (duct + power), and removed each session.

| Parameter | Value |
|-----------|-------|
| Duct size | 200mm (8") — sized for ~300 CFM at low velocity |
| Penetration location | Pinhole wall at X=1,330mm, Z=1,900mm: past the free edge of the near cargo door (X1,057mm) when it is folded right back, so door and duct are both in place |
| Flexible duct | Ø200mm insulated flex, ~1.2m length, aluminum foil jacket |
| Elbow | Ø200mm (8") 90° galvanized elbow — vertical riser to horizontal wall entry |
| Light path | Two 180° turns inside the box (baffle hung from the lid) — no line of sight from the inlet to the top outlet |
| Wall inlet | Light-trap baffle box on the inside face, 290 × 600 × 172mm, 1mm galvanized, matte black inside; Ø8in galvanized stub (57mm) seam-sealed into its back plate, sealed to the Ø210mm wall hole from outside ([Sheet 5](#appendix-a-fabrication-drawings)) |
| Wall fixing | 290 × 650mm back plate (25mm flanges above and below the box) on 2 welded 5/16 × 1in × 350mm steel wall bars, tapped M8; 4× M8 × 20 class 8.8 zinc + washers |
| Duct connection | Gasketed 8in push-in coupling (EPDM lip seal) on the flex end, band-clamped to the flex; pushes into the inlet stub from outside and seals at its gasket seat |
| Exterior closure | Gasketed 8in push-in end cap, pushed into the inlet from outside — sits within the wall thickness, nothing projects |

### 5.3 Transport Stowage

The cooler is stowed inside the container for transport; the stowage and securing procedure is in the [Operating Manual §5.5](operating-manual.md).

Walkway Sheet 1 shows the stowage position: the teal rectangle on the near walkway's widened section, held by two ratchet straps to the bracket arms.

![TBS-001 Walkway — Sheet 1: Plan View](assets/walkway-sheet1.png)

| Parameter | Value |
|-----------|-------|
| Stowage zone | Near walkway wide section, X=1,203–1,457mm, narrow side along the wall |
| Base plate | 18mm plywood, 350 × 500mm (load distribution; the 500mm runs out from the wall, the depth of the wide deck) |
| Securing | 2 × 25mm ratchet straps to cantilever bracket arms |
| Hinged panel | The cooler goes in after the panel is swung and parked, and comes out before it swings back; no part of the parked panel touches it |

---

## 6. Shade Canopy

| Parameter | Specification |
|-----------|--------------|
| Material | 70% shade cloth, 20 × 10 ft |
| Frame | 1" EMT conduit + fittings |
| Installation | Erected over the container before solar noon |
| Temperature reduction | −15 to −20°C interior |
| Power requirement | None |
| Approximate cost | ~<!-- BEGIN costing:vent-shade -->$236<!-- END costing:vent-shade --> (70% cloth ~$30 + 1" EMT frame ~$131 + fittings) |

The shade canopy is the most effective single mitigation — it eliminates direct solar irradiance on the container roof and walls, reducing the primary heat source before any active cooling is applied. It is required at all deployments regardless of season.

---

## 7. Operating Modes

The table sets the fan, cooler and shade duty for each phase of a session. The fans have no speed control, so they are either on or off. A cooling month is one whose average high is above 22°C (see [Daily Consumption §7](daily-consumption-report.md)); the switching steps are in [Operating Manual §1.6, §2.6, §4.1 and §5.2](operating-manual.md).

| Mode | Intake (Fan B) | Exhaust (Fan A) | Evap cooler | Shade |
|------|---------------|----------------|-------------|-------|
| Pre-cooling (before entry) | ON | ON | ON in a cooling month (30 min minimum) | Erected |
| Loading / coating (safelight) | ON | ON | ON in a cooling month | Erected |
| Exposure | OFF | OFF | OFF, at its own control | Erected |
| Development / washing | ON | ON | ON in a cooling month | Erected |
| Post-session ventilation | ON | ON | OFF | — |

**Forced ventilation for darkroom chemistry:** Cyanotype chemistry uses ferric ammonium oxalate and potassium ferricyanide, which give off low-level fumes during mixing and application, so the fans run whenever chemistry is handled. Fan B (intake) and Fan A (exhaust) work in series, so the fresh-air exchange is their operating point on the [datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf) fan curve against both paths' losses (the baffle gaps, the 8in louvers and the fan bores). The **estimate is 150–169 CFM**, or **10.2–11.5 air changes per hour** in the container's ~25 m³ free-air volume: the low end takes each duct's two baffles as one Z-shaped bend, the high end as two separate openings ([ASHRAE fitting loss tables](https://xp20.ashrae.org/SupplementalFiles/PHVAC9/Fitting_Loss_Coefficients.pdf), fittings 3-10, 3-11 and 6-8). The louver and its mesh filter have no published loss, so theirs is assumed. The recommended rate for darkroom dilution ventilation is **≥10 air changes per hour**, 147 CFM here ([Kodak / darkroom-safety guidance](https://nontoxic-print.com/safety-of-darkroom-photography/), which also gives an equivalent **170 CFM** per processor), so the estimate meets it with little to spare, and the airflow is measured with both fans running before the first exposure ([Build Checkpoints §7](build-checkpoints.md#7-checkpoint-6-before-the-first-exposure)). The evaporative cooler brings in more outside air, but only in the months it runs (average high above 22°C), so it does not count toward this figure.

**Gases from the wash water:** the wash tray and the tote breathers can release hydrogen cyanide and ammonia into the container air. Both are expected at very low levels: Ware judges the hydrogen cyanide from oxalate cyanotype insignificant, and at the Brown buffer pH under 2% of the ammonium is free ammonia. The totes vent as they fill, during development, when the fans are already running. Neither gas has been measured in the container ([Chemistry and Toxicology §3.1, §3.4, §9](chemistry-toxicology-report.md)).

---

## 8. Electrical Integration

| Circuit | Device | Fuse | Wire gauge | Run length |
|---------|--------|------|-----------|-----------|
| A | Ventilation fan — exhaust (6", sealed end wall, corridor above X1) | 10A, and 10A after the converter | 12 AWG | ~2.5m |
| B | Ventilation fan — intake (6", panel-mounted, low) | 10A, and 10A after the converter | 12 AWG, then 16 AWG coiled cord | ~8m + flex connector |
| E | Evaporative cooler (inverter DC feed) | 40A | 8 AWG | ~1m |

**Fan supply.** The fans are rated 10–13.2V ([datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf)), but the battery is charged at up to 14.6V. Each fan therefore runs from its own isolated converter, a Victron Orion-Tr 12/12-9, set to 12.8V before a fan is connected ([datasheet](https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN.pdf)). One converter failing stops one fan, not both. A small switch on the converter's on/off terminals turns the fan on and off, and a 10A fuse on the output protects the thinner coiled cord: a shorted converter gives up to 32A. The wiring is in [Electrical Report §7.3](electrical-report.md#73-wiring-construction).

All circuits originate from the Blue Sea 5026 fuse block in the main electrical enclosure. See [Electrical Report](electrical-report.md) §10 for full wiring specification.

---

## 9. Parts List

The ventilation & cooling **Bill of Materials** lives in the single-source parts registry, rendered as the
[**Master Shopping List, filtered to the ventilation system**](master-shopping-list.md?system=ventilation) —
suppliers, current prices, and click-to-sort/filter. The strategy-level cost band (fans · evaporative cooler +
inverter · light-safe baffle-duct fab · shade canopy) is line 5b of the [Project Cost Breakdown](project-cost-breakdown.md) summary.

---

## 10. Maintenance

The system's wear items are the evaporative cooler pads (mineral buildup reduces airflow), the
fan blades, baffle-duct interiors and louver mesh filters (dust reduces airflow), the Deutsch DT
connectors on the Fan B flex cable (exposed to corrosion), and the shade cloth (UV degradation
lowers its shade factor below the 70% the thermal analysis assumes). For transport the cooler
reservoir drains and the cooler inlet takes its gasketed end cap; the fan penetrations stay closed
by their weatherproof louvers, so no water travels in the cooler and no rain enters the ducts.
Session checks are in [Operating Manual §1.6](operating-manual.md), transport preparation in
§5.4–5.5, and the recurring schedule in the Maintenance section.

---

## 11. Source References

1. [Orion Fans OD172SAP-12HHB datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf) — 172×150×51mm 12V DC axial fan: airflow, static pressure, fan curve, current draw and mounting-hole pattern.
2. [Hessaire MC18M](https://hessaire.com/mobile-cooling/1300-cfm-mobile-cooler) — 120V AC evaporative cooler (<!-- BEGIN fact:cooler_cfm_rated -->1,300<!-- END fact:cooler_cfm_rated --> CFM, <!-- BEGIN fact:evap_cooler_w_ac -->82<!-- END fact:evap_cooler_w_ac -->W) specifications. Driven by a [Victron Phoenix 12/375 GFCI inverter](https://www.victronenergy.com/inverters/phoenix-inverter-vedirect-250va-800va).
3. [OSHA Heat Illness Prevention](https://www.osha.gov/heat-exposure) — Workplace heat exposure guidelines and permissible limits.
4. [Electrical Report](electrical-report.md) — Circuit assignments (A, B, E), wiring specification, and fuse block layout.
5. [Hinged Panel Report](hinged-panel-report.md) — Panel corner zone construction and Fan B mounting.
6. [Equipment Layout Report](equipment-layout-report.md) — Evaporative cooler position and transport stowage specification.
7. [Operating Manual](operating-manual.md) — Ventilation and cooling operational procedures (Phase 1.6) and maintenance schedule.
8. [Darkroom ventilation safety](https://nontoxic-print.com/safety-of-darkroom-photography/) — Kodak's recommended darkroom dilution-ventilation rate: ≥10 air changes per hour, or 170 CFM per processor/work station.

---

## Appendix A. Fabrication Drawings

Shop drawings for the fabricated parts: the Fan-A louver frame, the cooler-inlet baffle box, the fan and louver adapter plates, and the two fan ducts with their baffles and wall plates. Sheets 2 and 3 show the ducts assembled.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 4 | Fan-A louver box frame | 1/8in 5052-H32 aluminum hat section, 25mm deep: 380mm square back flange with 4× #12 drilling-screw corner holes, 340mm square face with the six 1/4in louver-stud holes and the 197 × 159mm face opening (the louver's 7¾ × 6¼in opening, to whole mm) |
| 5 | Cooler-inlet light-trap baffle box | 290 × 600 × 172mm box in 1mm galvanized sheet: section and front view (75mm back channel, 80mm gap under the lid-hung baffle, top slot), the flanged back plate on its 2 welded wall bars and 4 M8 bolts, the Ø8in inlet stub and its outside seal, and the cut list |
| 6 | Fan and louver adapter plates | The fan plate, two alike: bore, four taps for the fan and four countersunk corner holes. Fan B's louver plate: opening, six stud holes and four corner holes |
| 7 | Fan ducts, their baffles and wall plates | Each duct's walls with folds, holes and baffle lines, the four baffles, Fan A's wall bracket with its rolled lip, and Fan B's mounting flange |

![TBS-001 Ventilation — Sheet 4: Fan-A Louver Box Frame (fab blueprint)](assets/ventilation-sheet4.png)

![TBS-001 Ventilation — Sheet 5: Cooler-Inlet Light-Trap Baffle Box (fab blueprint)](assets/ventilation-sheet5.png)

![TBS-001 Ventilation — Sheet 6: Fan and Louver Adapter Plates (fabrication)](assets/ventilation-sheet6.png)

![TBS-001 Ventilation — Sheet 7: Fan Ducts, Their Baffles and Wall Plates (fabrication)](assets/ventilation-sheet7.png)
