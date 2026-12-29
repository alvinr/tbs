<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Water Processing Report

<!-- brochure:skip -->
**Interactive 3D model** — the totes, both plumbing panels, the pipe runs, the tray and the spray bar. Drag to orbit, scroll to zoom.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 water system, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=water&amp;scene=Overview&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=water&amp;scene=Overview" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

The camera operates in remote locations with no municipal water or drainage. This report specifies a self-contained three-circuit water system that:

- Stores clean water for ~<!-- BEGIN fact:prints_no_recycle -->10<!-- END fact:prints_no_recycle --> full-size prints per resupply run on fresh Blue alone, or **~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints** with Brown wash-1 recycling (§3)
- Recycles used wash water through a three-stage filter train, extending usable supply by ~<!-- BEGIN fact:recycle_supply_gain_pct -->50<!-- END fact:recycle_supply_gain_pct -->%
- Holds all waste water in a closed IBC, pumped out through an end-wall port for off-site disposal
- Runs entirely on 12V DC from the solar/battery system

![Water System — Sheet 2: Equipment Layout](assets/water-system-sheet2.png)

**Three circuits:**

| Circuit | Purpose | Storage |
|---------|---------|---------|
| **Blue** — clean | Fresh water for processing | IBC-1 + IBC-2, top tier — <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l -->L working fill (<!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l -->L each) |
| **Brown** — used | Collected wash water, filtered into a buffer and reused for wash 1 | IBC-3, bottom tier |
| **Black** — waste | Rejected or heavily contaminated water, held for off-site disposal | IBC-4, bottom tier |

All four totes are identical 1,000L caged IBCs; the fills above are working levels, not tote sizes.

![Water System — Sheet 1: System Schematic](assets/water-system-sheet1.png)

---

## 2. Cyanotype Chemistry, Wash Water and Waste

### 2.1 Sensitizer

The sensitizer is [Ware's New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html): ferric ammonium oxalate and potassium ferricyanide at 3:1 by mass. The chemistry is iron-only, and no compound in it is classified as a carcinogen ([Chemistry and Toxicology §4](chemistry-toxicology-report.md)).

### 2.2 What is in the wash water

When a cyanotype print is washed, the water picks up:

| Compound | Source | Notes |
|----------|--------|-------|
| Ferric ammonium oxalate | Unexposed sensitizer | Water-soluble, pale yellow-green; low toxicity |
| Potassium ferricyanide | Unexposed sensitizer | Water-soluble, yellow-orange; an iron-cyanide complex, low acute toxicity |
| Prussian blue particles | Image pigment wash-off | Fine blue solid particles, ~1–10 micron |
| Iron(III) compounds | Oxidation products | Color the water blue-gray |

**pH:** Wash water starts slightly acidic to neutral (pH 6–7) and may drift alkaline as iron compounds accumulate. Alkaline conditions (pH >8) accelerate the slow breakdown of ferricyanide to ferrocyanide and trace cyanide ions, so the system holds the stored water below pH <!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> (sample taps and a dosing port, §4.2).

The wash-1 bath carries most of the dissolved sensitizer: it is the leaching wash, where the unexposed chemistry comes out of the muslin. Washes 2 and 3 rinse a print that has already been cleared.

**Source:** [Photrio — Cyanotype wash water composition](https://www.photrio.com/forum/threads/composition-of-cyanotype-wash-water.126234/) · [Ask MetaFilter — Disposing of cyanotyping water](https://ask.metafilter.com/374714/Disposing-of-cyanotyping-water)

### 2.3 Waste classification

The classification of the collected water, and its regulatory basis, is in the
[Wash-Water Classification](wash-water-classification.md) report. The collected water is **non-hazardous**, confirmed by a lab test on a tote sample after the built system has run, before the first deployment ([Sensitizer Trials](sensitizer-trials.md) T5, [Operating Manual §5.4](operating-manual.md)). Both totes therefore leave by the same route (§4.3).

### 2.4 What filtration can and cannot do

A sediment + heavy-metal + activated-carbon filter train will:
- Remove the Prussian blue particle load (sediment stage)
- Reduce dissolved iron, organics, and iron-complex color (KDF and carbon stages)
- Restore water to usable intermediate-wash quality for 1–3 passes

It will **not**:
- Restore water to fresh-water quality
- Remove dissolved iron salts fully
- Make the water safe for discharge to ground

**Reuse rule:** Recycled Brown water is used only for the **first wash**, where the unexposed sensitizer leaches out and the bath is dirtiest regardless of what it starts as. Washes 2 and 3 use Blue, so the print finishes in clean water and iron compounds are not re-deposited. After 3 recycle passes, Brown water goes to Black.

Iron compounds in the wash water react with copper and galvanized steel — the plumbing is PVC throughout ([Plumbing Report §4](plumbing-report.md)).

---

## 3. Water Volume Calculations

### Per-print water requirement

One wash floods the processing tray to <!-- BEGIN fact:tray_flood_depth_mm -->6<!-- END fact:tray_flood_depth_mm -->mm (¼") depth — **<!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal per wash**.

| Wash cycle | Water source | Volume | Drains to |
|-----------|-------------|--------|---------|
| Wash 1 — <!-- BEGIN energy:wash-min -->6<!-- END energy:wash-min --> min | Brown (recycled) | <!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal | Brown |
| Wash 2 — <!-- BEGIN energy:wash-min -->6<!-- END energy:wash-min --> min | Blue (clean) | <!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal | Brown |
| Wash 3 — <!-- BEGIN energy:wash-min -->6<!-- END energy:wash-min --> min | Blue (clean) | <!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal | Brown → Black after 3 recycles |
| **Total per print** | | **~<!-- BEGIN fact:blue_per_print_gal -->30<!-- END fact:blue_per_print_gal --> gal net Blue consumed** | |

### Storage capacity vs. print count

| Scenario | Blue washes per print | Prints from <!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal Blue |
|----------|----------------------|--------------------------|
| No recycling | 3 | ~<!-- BEGIN fact:prints_no_recycle -->10<!-- END fact:prints_no_recycle --> prints |
| With recycling (wash 1 from Brown) | 2 | **~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints** |

The first print after a resupply finds IBC-3 empty, so it runs wash 1 on Blue; that one extra Blue wash does not change the count.

**Water balance — recovered vs. consumed.** Of the <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l -->L Blue supply,
~<!-- BEGIN fact:recovered_l -->1,245<!-- END fact:recovered_l -->L is recovered into the collection totes (Brown + Waste,
~<!-- BEGIN fact:collection_fill_l -->622<!-- END fact:collection_fill_l -->L each) and ~<!-- BEGIN fact:lost_l -->465<!-- END fact:lost_l -->L (~<!-- BEGIN fact:loss_per_print_l -->31<!-- END fact:loss_per_print_l -->L per print) is open-process loss: water
**carried out in the wet prints** (each full-plane muslin sheet, ~<!-- BEGIN fact:image_area_m2 -->7.99<!-- END fact:image_area_m2 --> m², leaves saturated),
**evaporation** from the open spray-wash tray, and **unrecovered residual** (tray-surface film, the sump
dead-volume below the P-04 pickup, hose and manifold hold-up). The loss is why two collection totes
balance the supply — they are sized for the recovered fraction, not full throughput. The
[Weight Distribution Report §4.2](weight-distribution-report.md) uses the same recovered figure for the
exhausted-state transport mass.

#### Extending capacity

**Maximizing the initial load.** Filling both Blue totes toward their 1,000L limit buys ~1–2 more
prints, capping a single hauled load at ~<!-- BEGIN fact:prints_max_fill -->17<!-- END fact:prints_max_fill --> prints; the
max-fill transport case is validated in [Weight Distribution Report §4.4](weight-distribution-report.md).
The collection totes must rise in proportion to realize those prints.

**On-site top-up — extended deployment.** A deployment can run past the single-load ceiling through the
end-wall bulkhead ports, with no cargo-door access: **resupply Blue** from a bowser or tanker through
**X1**, and **discharge Brown/Waste** through **X3 / X4** to a holding tank. The totes then act as
**buffers, not caps** — print count is set by water logistics (bowser visits, disposal access). For
transport the totes return to their validated fill states. The procedure is in the
[Operating Manual](operating-manual.md).

**Cooling-water overhead (hot weather).** The evaporative cooler draws from the same Blue circuit (TAP-01
on the pinhole wall). One deployment uses about one reservoir (~18L; [Ventilation Report §5](ventilation-report.md)) —
less than one print's Blue draw and ~1% of the supply. It does not change the print count for a short
outing; a resupply spent entirely on hot, multi-print sessions yields one or two prints fewer. The
print counts above cover processing water only.

---

## 4. System Architecture

### 4.1 Blue System — Clean Water Supply

```
IBC-1 dip tube → BV-12 ──┐
                         ├──→ Draw tee → BV-01 → P-01 → ACC-01 → BV-05 → BV-06 → Spray bar → Processing tray
IBC-2 dip tube → BV-13 ──┘

X1 → CV-1 → Fill tee ──┬──→ BV-16 → IBC-1 top cap
                       └──→ BV-17 → IBC-2 top cap
```

- **Top-cap plumbing:** the Blue totes sit on the top tier, where a bottom-outlet line would have to cross the film plane's travel envelope on the walkway face. So both Blue totes fill and draw through their 6" top caps, and their bottom outlet valves stay shut and capped (2" NPS dust cap). Both 2" NPT cap ports carry a line, each through a 2" × 1/2" bushing, an elbow and a hose. The hoses run level over the cage rail to a **Blue valve station** at the corridor front. There the four valves sit at hand height, side by side, handles turned toward the operator
- **Draw:** a dip tube in each cap reaches to just above the bottle floor. It runs through its draw valve (**BV-12** IBC-1, **BV-13** IBC-2) into the draw tee. **BV-01** isolates the P-01 suction. With both draw valves open, P-01 draws from both totes at once. The fuller tote has more head, so it supplies more, and the two levels converge as the totes empty
- **Draw lift:** the dip tubes crest the cage rail about 1.0m above their own feet (the lowest level the pump can draw). That is within the Shurflo 2088's 9 ft (2.7m) self-priming lift ([2088-554-144 datasheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf))
- **P-01:** Shurflo 2088 12VDC diaphragm pump, self-priming: 3.5 GPM with an open outlet, 2.5 GPM against 10 PSI, shuts off at 45 PSI
- **ACC-01:** 0.75L pressure accumulator — smooths pump cycling and holds pressure when the pump is off
- **Check valves:** **CV-1** on the X1 fill — the one flow path with no on-board pump. The Shurflo 2088s carry an **integral check valve** ([2088-554-144 datasheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf)), so the pumped supply legs do not need an additional check valve. The two waste legs are the exception (§4.3)
- **Fill:** one external bulkhead (X1) takes a pressurized supply hose through CV-1 to the fill tee. The fill valves (**BV-16** IBC-1, **BV-17** IBC-2) send it into one cap at a time: fill IBC-1, then IBC-2
- **Venting:** every tote breathes through a passive 2" NPS pressure/vacuum vent (CPP HMVMN20MM027, opens at ~1.6 psi, ~0.02 psi vacuum) set in its bottle top beside the cap, so it takes no handling in service or for transport ([Plumbing Report §3.1](plumbing-report.md))

### 4.2 Brown System — Used Water Recycling

```
Processing tray sump (P-04 suction pickup)
        │
   P-04 (tray drain transfer pump)
        │
     SV-02 SAMPLE TAP (meter incoming pH → set DV-02 routing)
        │
   3W-DV-02 ────────────────────────────→ IBC-4 waste (heavy contamination)
        │
     PRESSURE GAUGE (change F-1 at 12 PSI)
        │
       F-1 (5-micron MPP sediment)
        │
       F-2 (KDF-55 heavy-metal)
        │
       F-3 (GAC carbon block)
        │
     SV-01 SAMPLE TAP (meter filtered pH)
        │
   3W-DV-01 ──→ pH 6.5–7.5, visually acceptable: IBC-3 (Brown buffer)
        │
        └──→ below pH 6.5, above 7.5 / discolored: IBC-4 (waste)

   IBC-3 (Brown buffer)
        │
       P-02 ──→ ACC-02 (pulsation damper) ──→ BV-05 ──→ BV-06 ──→ spray bar   (wash 1)
```

**Filter train:** three 4.5"×20" Big Blue housings in a bank high on the pinhole wall. Housings, plumbing, and cartridge replacement intervals are in [Plumbing Report §2.1](plumbing-report.md).

| Stage | Cartridge | Removes |
|-------|-----------|---------|
| F-1 | MPP 5-micron melt-blown polypropylene sediment | Gross sediment, fiber lint, Prussian blue particles |
| F-2 | KDF-55 heavy-metal removal | Dissolved iron compounds from ferricyanide wash water |
| F-3 | CTO coconut-shell activated carbon block | Residual organics, color |

**DV-02 — separating the drain.** DV-02 sits ahead of the filters, so any wash can go straight to IBC-4 without passing through the filter train or entering the recycle loop. It takes drain water heavily loaded by unwashed sensitizer, a failed coat or a spill.

**IBC-3 connections.** DV-01's recycle enters through IBC-3's top cap, so the returned water mixes in the tote before P-02 draws it again. P-02 and P-05 draw through a dip tube in the cap's second port, down the corridor's near support board through **BV-14**, to a tee at the foot of the P-02 riser. The bottom outlet sits under the film plane, so it carries no line: its valve is shut and capped, and opened only at maintenance as a clean-out, to drain the residue and settled sediment the dip tube leaves behind.

**pH management:** **SV-02** samples the incoming used water ahead of DV-02, and **SV-01** samples the filtered water before DV-01 returns it to IBC-3. The Brown buffer is held at pH <!-- BEGIN fact:brown_ph_lo -->6.5<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> so the ferricyanide stays stable (§2.2) and the KDF-55 stage (F-2) runs inside its rated pH 6.5–8.5 ([Chemistry and Toxicology §3.5](chemistry-toxicology-report.md)). A ½in corked citric-acid **dosing hole** in IBC-3's bottle top, at the walkway edge, corrects alkaline drift, and DV-01 sends out-of-range filtered water to IBC-4 instead of the buffer. The sampling and dosing procedure is in the [Operating Manual §4.2](operating-manual.md).

### 4.3 Black System — Waste Containment

```
FROM 3W-DV-01 (filtered water out of pH range)
FROM 3W-DV-02 (heavily contaminated drain water)
        │
   IBC-4 (waste)
        │
   P-03 → X4 (end-wall camlock)
        │
   Liquid-waste hauler or wastewater plant (§2.3)
```

- The merged waste enters IBC-4 through its top cap; P-03 draws through a dip tube in the second cap port and **BV-15**
- The DV-01 and DV-02 waste legs join at a tee at the foot of the drain-riser spine, and one riser carries the combined waste up into IBC-4. Each leg carries a check valve just before the tee — **CV-2** (DV-01) and **CV-3** (DV-02) — so one leg cannot back-feed the other and the IBC-4 riser cannot drain back through DV-01 into the filter train
- IBC-4 stays in the stacking frame. It is pumped out by **P-03**, through its dip tube and BV-15, then **X4** into the hauler's tanker, without opening the cargo doors. Brown (IBC-3) leaves the same way through **X3** by **P-05**
- **Disposal route:** both totes go to a liquid-waste hauler or a wastewater plant that accepts the water (non-hazardous, confirmed once, §2.3)

- Neither tote is ever discharged to a storm drain, soil or waterway. The totes are closed vessels with the only outlets at the X3/X4 camlocks, so all collected water leaves through a hauler's hose
- The IBC-4 cap and valve stay closed between pump-outs, because evaporation concentrates the waste and UV exposure drives the ferricyanide breakdown (§2.2)

### 4.4 Processing Tray and Spray Bar

The tray and the spray-bar gantry are specified in the [Processing Tray & Spray Bar Report](processing-tray-and-spray-bar.md). Their role in the water system:

- **Tray** — a permanent stainless steel tray on the optical-zone floor, sloped to a center pickup well. P-04 draws from the well through a ½" PVC pipe that rises through the walkway grate, so neither the tray floor nor the container floor is penetrated.
- **Spray bar** — a rolling gantry fed from BV-06 (spray on/off, above the selector BV-05) by a flexible hose; its <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> down-jet nozzles deliver either Blue (P-01) or Brown (P-02).
- **Liner** — a fresh 6-mil black LDPE sheet covers the tray each session, keeping prints off the stainless and simplifying cleanup.

---

## 5. Plumbing Specification

Pipe sizing, fittings, joints, and the PVC Sch-40 material choice are specified in the
[Plumbing Report §4](plumbing-report.md). Water lines are 1/2", matching the Shurflo 2088 ports;
only the filter-skid inter-stage stays 1", between the Big Blue 1" NPT ports.

---

## 6. Electrical — 12V DC Power

All five pumps are Shurflo 2088s drawing <!-- BEGIN fact:pump_current_a -->5.2<!-- END fact:pump_current_a -->A at 12V on Circuit C
([Electrical Report §7.3](electrical-report.md)). Per-print pump energy is budgeted in the
[Daily Consumption Report](daily-consumption-report.md).

**Continuous flow-through wash.** The supply pump (P-01 Blue or P-02 Brown) and the tray-drain pump P-04
run **concurrently**. The spray bar passes <!-- BEGIN fact:spray_flow_gpm -->2.46<!-- END fact:spray_flow_gpm --> GPM, and P-04 moves that much as long as its line to the filters pushes back with less than
about 12 PSI ([pump data sheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf)). The tray then holds a **shallow, stable flowing film** rather than a standing bath. If clogged filters slow P-04, the film rises: the level in the tray shows it. The two pumps are on separate fuses
(Circuit C1/C2) under one 2-pole master switch. Water per print is set by the flood volume (§3).

---

## 7. Equipment Layout

Sheet 2 (§1) is the water-system plan view. The four totes stand in a 2×2 stack in the
shadow-free right end zone ([Equipment Layout Report](equipment-layout-report.md); frame and stacking in the
[IBC Stacking Report](ibc-stacking-report.md)):

| Column | Top | Bottom |
|--------|-----|--------|
| Near | IBC-1 Blue | IBC-3 Brown |
| Far | IBC-2 Blue | IBC-4 Waste |

The <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor between the columns carries all supply and return lines.

**Equipment placement.** The corridor pumps (P-01, P-02, P-03, P-05) and ACC-01 mount on the **Corridor
Plumbing Panel** at the IBC front, so pump-to-tote lines are short and stay inside the corridor. P-04, the
filter bank, and the sample taps sit on the **Pinhole Wall filter skid**. The longest run is the Blue
supply from P-01 along the pinhole wall to BV-05 and the spray bar. The lines between the corridor and the
skid run as a flat ribbon under the right-walkway grate. Routing detail is in the
[Plumbing Report](plumbing-report.md) §7 and [Walkway Pipe Routing](walkway-routing-sections.md).

**Equipment mounts on the skid.** The skid ply sits hard on the wall's inner flats, so nothing may stand
proud of its back face. SV-02, 3W-DV-02 and ACC-02 each sit on an 18mm-ply offcut block that is glued and
screwed to the skid from the ply's back face before the skid is hung (2 × #8 × 2in flat heads, countersunk
flush). The blocks back the valves against their handles; the valves are held by the P-clips on their own
pipes beside them. Each accumulator is held by a worm-drive clamp with a smooth inner band (McMaster 45945K37, 127–165mm,
tightened from the front with a 7mm nut driver) round its body, threaded behind
its backing: ACC-02's through a 5 × 16mm slot across its cradle block on the skid, ACC-01's through two 12 × 16mm
slots in the corridor pump shirt, beside the bottom spacer blocks.

**External ports.** Three 2" NPT bulkheads with camlocks, stacked on the end-wall centerline, let the
system be filled and drained from a bowser or tanker without opening the cargo doors:

| Port | Function | Connects to |
|------|----------|-------------|
| X1 — Fill Blue | Fresh-water fill (pressurized supply) | Both Blue top caps, through the fill tee and BV-16 / BV-17 |
| X3 — Drain Brown | Used-water drain (P-05) | IBC-3 |
| X4 — Drain Waste | Waste drain (P-03) | IBC-4 |

X3 and X4 sit above the bottom-tier totes, so Brown and Waste leave only when P-05 / P-03 pump them.
The drain is pumped by design. The totes can never drain fully by gravity, so a pump is needed to finish
every drain; and how the totes are emptied on site is not known ahead of time, so the energy budget assumes
each pump runs for the full volume ([Daily Consumption Report](daily-consumption-report.md)). A gravity
assist would need the drain ports and their routing changed substantially, so it is not used. CV-1 stops backflow out of X1. Each port takes a tethered camlock dust
cap whenever no hose is connected.

Every tote fills through its top cap. The stacked totes leave only <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm of headroom
above the top-tier caps, so the cap fittings are low-profile and each line turns horizontal right above its port.

---

## 8. Parts List and Cost

Parts, suppliers, and current prices: the **[Master Shopping List, filtered to the water system](master-shopping-list.md?system=water)**.
The water-system budget, including the processing tray, spray bar, and IBC stacking frame, is in the
[Project Cost Breakdown §6](project-cost-breakdown.md).

---

## 9. Maintenance

The storage side needs little upkeep by design: the totes are closed, opaque vessels and the plumbing is PVC throughout. Three tasks recur: flushing sediment from the Brown buffer, rinsing the Blue totes against biofilm before long storage, and checking the IBC-4 valve and cap before transport. Filter cartridges, pipe joints, pumps and the accumulator are covered in the [Plumbing Report §9](plumbing-report.md). The intervals and procedures are in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 10. Hazards Designed For

1. **Ferricyanide breakdown.** Alkaline conditions plus UV can release trace cyanide ions from ferricyanide. The design holds every container below pH <!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> and keeps the totes closed and opaque. The risk is theoretical rather than acute at wash-water concentrations.

2. **Prussian blue particles.** Prussian blue is non-toxic, but the fine particles irritate skin and eyes. The F-1 sediment stage takes them out of the recycle loop.

3. **Citric-acid dosing.** Dry acid added to iron-rich water can react exothermically and bubble, so the dosing hole takes pre-dissolved solution, not dry acid.

4. **Closed handling.** In service the only outlets are the X3/X4 camlocks, so the collected water is never handled open; the IBC-3/IBC-4 bottom clean-outs open only at maintenance.

Personal protection and handling steps for each hazard are in the [Operating Manual](operating-manual.md).

---

## 11. Source References

- [Photrio — Composition of cyanotype wash water](https://www.photrio.com/forum/threads/composition-of-cyanotype-wash-water.126234/)
- [Ask MetaFilter — Disposing of cyanotyping water](https://ask.metafilter.com/374714/Disposing-of-cyanotyping-water)
- [Wash-Water Classification](wash-water-classification.md) — regulatory basis for the waste classification
- [Mike Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) — sensitizer recipe
- [Shurflo 2088-554-144 pump datasheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf) — flow, pressure, integral check valve

Suppliers and part links are in the [Master Shopping List](master-shopping-list.md?system=water).
