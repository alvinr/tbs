<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Alternative Process — Added Contrast (Ammonium Dichromate)

> **Not part of the TBS-001 design.** The design's chemistry is iron-only and carcinogen-free, and its wash
> water is non-hazardous. This page documents the one variant that adds a carcinogen, and every change needed
> to run it safely, should it ever be chosen. The design is left able to run it: nothing in the camera has to
> be rebuilt.

## 1. Introduction — The Hazard

Mike Ware's New Cyanotype formula includes a trace of **ammonium dichromate**: 0.1 g per 100 ml of sensitizer.
Its added as a preservative, which gives the sensitizer a shelf life of years, and it also **raises the
contrast**. He notes that it "does introduce a toxic substance into the working environment", and that it may
be left out to satisfy safety rules, at the cost of contrast and shelf life
([Ware, *Cyanomicon* pp222, 226](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). TBS-001 leaves it out to avoid potential carcinogens.
This page describes how the full formula can be used: the operating changes and the safety measures it requires.

The dichromate brings chromium(VI) into the process. The hazard basis is in [Chemistry and Toxicology](chemistry-toxicology-report.md):

- **Carcinogen.** Chromium(VI) compounds are human carcinogens to IARC, NTP and EPA. Chromium(VI) is on
  California's Proposition 65 list for cancer and for reproductive harm (§4.1 there). It is the only
  carcinogen the toxicology report documents, and the only compound whose air limits are in micrograms:
  OSHA's limit is 5 µg/m³, and NIOSH's is 0.2 µg/m³ (§4 there).
- **Sensitizer.** Sensitization dermatitis is the most common form of chromium toxicity. Once someone is
  sensitized, very low later exposure brings the rash back (§4.1 there).
- **A documented cyanotype case.** NIOSH evaluated an artist making cyanotypes on fabric with a dichromate bath (a dip after exposure, not
  Ware's addition to the sensitizer). She
  became sensitized despite wearing rubber gloves throughout. Her symptoms returned 18 months after she
  stopped, whenever she stitched the treated fabric. The workshop surfaces still tested positive for
  chromium(VI), and NIOSH recommended stopping the dichromate
  ([HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf)). TBS-001 prints on muslin.
- **Mist from the spray wash.** The spray bar turns chromium-bearing wash water into droplets and mist. OSHA's
  chromium(VI) standard covers "dusts, fumes, or mists". It exempts an activity only on objective data showing
  it stays below 0.5 µg/m³, and no such data exists for this wash (§5 there).
- **Hazardous waste.** The chromium makes the collected wash water a federal hazardous waste (§4 below). It
  then needs an EPA ID number, a licensed transporter and a manifest.
- **Oxidizer.** Ammonium dichromate burns violently in contact with finely divided organics such as paper and
  wood, and its containers may explode in a fire (§4.1 there). The container's plywood and the muslin are such
  fuels.

These are the reasons the design leaves the dichromate out. The rest of this page sets out what running it
requires, in full.

---

## 2. What Changes

| Area | TBS-001 design | Alternative Process | Detail |
|---|---|---|---|
| Sensitizer | Iron-only, Parts A + B | Dichromate added to **Part A** | §3 |
| Before the first print | Sensitizer trials T1–T5 | Plus trials A1–A2, a spray-mist air assessment, an EPA ID number and a hazardous-waste transporter | §7.1, §8 |
| Personal protection | Gloves, UV glasses, apron | Plus goggles, face shield, chemical-resistant clothing and a ventilated weighing station | §6 |
| Wash routing | All three passes drain to Brown through the filters | Pass 1 drains straight to IBC-4 through 3W-DV-02 | §5 |
| Wash-water class | Non-hazardous | Hazardous (D007); Brown hazardous until measured | §4 |
| Disposal | Liquid-waste hauler or wastewater plant | Licensed hazardous-waste transporter, on a manifest | §4.4 |
| Spent filters, sludge, wipes, PPE | Bagged for disposal | Sealed, impermeable bags; hazardous-waste determination | §6.6 |
| Finished print | Safe to handle | Carries residual chromium; handled with gloves | §6.4 |
| Cost | Iron reagents only | Plus the dichromate and the items in §9 | §9 |

The hardware is unchanged. 3W-DV-02 already sends any wash straight to IBC-4, ahead of the filters. The totes
are opaque, vent only through their breathers, and empty only through the X3/X4 camlocks. Both totes are 1,000 L and hold a full
run on either split (§5) ([Water System Report §4](water-system-report.md)).

---

## 3. Chemistry

**What it is for.** Ware adds the dichromate as a strong oxidizer that stops impurities forming Prussian blue
in the stored sensitizer. It also tends to raise the contrast "significantly" ([*Cyanomicon* p226](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). The
contrast step per dose is not mapped for the project's muslin; trial A1 does that (§8).

**Where it goes.** Ware dissolves it in the warm **Part A** (ferric ammonium oxalate) solution, before the
ferricyanide is added
([Ware, New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html); [*Cyanomicon* p222](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).

**Dose.** Ware's 0.1 g per 100 ml is 0.1% of the working sensitizer; more is added for more contrast. Over the
~<!-- BEGIN fact:sensitizer_l_per_print -->1.9<!-- END fact:sensitizer_l_per_print --> L of working sensitizer per print, 0.1–0.4% is
**<!-- BEGIN fact:dichromate_g_lo -->1.9<!-- END fact:dichromate_g_lo -->–<!-- BEGIN fact:dichromate_g_hi -->7.6<!-- END fact:dichromate_g_hi --> g of ammonium dichromate per print**. All of it goes into the
print's Part A.

**Stock solution.** Ware offers a 20% w/v stock as an alternative to weighing the solid each time: 2 g made up
to 10 ml ([New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html)). At that strength the per-print dose is
**<!-- BEGIN fact:dichromate_stock_ml_lo -->10<!-- END fact:dichromate_stock_ml_lo -->–<!-- BEGIN fact:dichromate_stock_ml_hi -->38<!-- END fact:dichromate_stock_ml_hi --> ml of stock** (derived). Making one stock batch
replaces weighing powder for every print, so the powder is handled once per batch, not per print (§6.1).

**What happens to the chromium.** Light makes iron(II), and iron(II) reduces chromium(VI) to chromium(III)
within minutes. Light also drives the reduction directly, with oxalate or citrate. How much chromium leaves
the print as chromium(VI) and how much as chromium(III) has not been measured. At the tote pH, chromium(III)
precipitates into the sludge; any unreduced chromium(VI) stays dissolved
([Chemistry and Toxicology](chemistry-toxicology-report.md) §2.1, §3.3). The waste limits count chromium as the element in either state (§4).

**Shelf life.** Ware states that his sensitizer, with dichromate added, lasts five years at least ([New
Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html)). The project's diluted Part A has not been tested for that, so the
[Operating Manual](operating-manual.md) storage note (6–8 weeks) still applies.

---

## 4. Waste Classification — Hazardous (D007)

### 4.1 The rules

The federal toxicity characteristic ([40 CFR 261.24](https://www.law.cornell.edu/cfr/text/40/261.24)) lists
chromium among its eight metals. A waste with less than 0.5% filterable solids is its own extract after
filtering, so filtered wash water is compared directly against the limit. California
([22 CCR 66261.24](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24)) adds its own soluble
(STLC) and total (TTLC) limits.

| Rule | Chromium limit | Test |
|------|----------------|------|
| Federal toxicity characteristic, D007 (40 CFR 261.24) | 5.0 mg/L | Filtered liquid compared directly |
| California, federal list (22 CCR 66261.24(a)(1)) | 5.0 mg/L | As federal |
| California soluble limit, STLC (22 CCR 66261.24(a)(2)) | 5 mg/L, chromium(VI) and total chromium | Waste Extraction Test; element basis |
| California total limit, TTLC (22 CCR 66261.24(a)(2)) | 500 mg/kg chromium(VI); 2,500 mg/kg total | Not controlling for a dilute liquid |

### 4.2 The classification

It follows from four facts: the dose, where it goes, the dilution, and the limit.

1. **Dose.** <!-- BEGIN fact:dichromate_g_lo -->1.9<!-- END fact:dichromate_g_lo -->–<!-- BEGIN fact:dichromate_g_hi -->7.6<!-- END fact:dichromate_g_hi --> g of dichromate per print (§3). Chromium is 41.3% of
   (NH₄)₂Cr₂O₇ by mass, so each print carries **<!-- BEGIN fact:cr_g_lo -->0.78<!-- END fact:cr_g_lo -->–<!-- BEGIN fact:cr_g_hi -->3.14<!-- END fact:cr_g_hi --> g of chromium**.
2. **Where it goes.** The wash exists to remove the soluble, unexposed sensitizer, and dichromate is fully
   water-soluble, so the classification takes all of it into the wash water. Part of the chromium(VI) may be
   reduced to chromium(III) during exposure. That does not change the result: both limits count chromium as
   the element, whatever its oxidation state.
3. **Dilution.** Each print sends ~<!-- BEGIN fact:recovered_per_print_l -->83<!-- END fact:recovered_per_print_l --> L of water to the collection totes
   ([Water System Report §3](water-system-report.md)). Spread over all of it, the chromium is
   **<!-- BEGIN fact:cr_waste_mg_l_lo -->9.4<!-- END fact:cr_waste_mg_l_lo -->–<!-- BEGIN fact:cr_waste_mg_l_hi -->37.8<!-- END fact:cr_waste_mg_l_hi --> mg/L**. A single all-Blue print on its own
   (~<!-- BEGIN fact:first_print_recovered_l -->139<!-- END fact:first_print_recovered_l --> L recovered) reaches <!-- BEGIN fact:cr_first_print_mg_l -->5.6<!-- END fact:cr_first_print_mg_l --> mg/L. Evaporation, which
   would concentrate it further, is not credited.
4. **Limit.** That is **<!-- BEGIN fact:cr_limit_x_lo -->1.9<!-- END fact:cr_limit_x_lo -->–<!-- BEGIN fact:cr_limit_x_hi -->7.6<!-- END fact:cr_limit_x_hi -->× the 5 mg/L limit**: a federal D007 hazardous
   waste, and so a California hazardous waste too. For it to pass at the lowest dose, less than
   <!-- BEGIN fact:cr_washout_breakeven_pct -->53<!-- END fact:cr_washout_breakeven_pct -->% of the chromium would have to leave the print in the wash. No source supports
   that much retention on the print, so the classification rests on this calculation, not on testing each batch.

**Where the chromium sits.** Wash 1 is the leaching wash and carries most of it, which is why pass 1 goes
straight to IBC-4 (§5). IBC-4 is therefore hazardous (D007). How much chromium washes 2 and 3 carry into
IBC-3 (Brown) is not known, so Brown is **hazardous until measured**. Trial A2 decides it (§8): below 5 mg/L,
Brown takes the non-hazardous route; at or above it, both totes are hazardous.

### 4.3 Generator category

A hazardous waste ships on a manifest with a licensed transporter, and the generator needs an EPA ID number.
The [federal generator category](https://www.epa.gov/hwgenerators/categories-hazardous-waste-generators) is set
by the hazardous waste generated in a calendar month
([40 CFR 262.13](https://www.law.cornell.edu/cfr/text/40/262.13)). The whole collected water counts, not just
the chromium in it. That is an inference: the hazardous waste is the liquid that fails the limit, and none of
the 262.13(c) exclusions fits stored wastewater, but no rule text states it for a dilute wastewater. At
~1 kg/L:

| Hazardous fraction | kg per print | Over 100 kg (very-small ceiling) | 1,000 kg (large-quantity threshold) |
|---|---|---|---|
| IBC-4 only (Brown measured below the limit) | ~<!-- BEGIN fact:wash1_to_waste_l -->46<!-- END fact:wash1_to_waste_l --> | <!-- BEGIN fact:prints_sqg_month_w1 -->3<!-- END fact:prints_sqg_month_w1 --> prints a month | <!-- BEGIN fact:prints_lqg_month_w1 -->22<!-- END fact:prints_lqg_month_w1 --> prints a month |
| Both totes (Brown not measured, or above the limit) | ~<!-- BEGIN fact:recovered_per_print_l -->83<!-- END fact:recovered_per_print_l --> | <!-- BEGIN fact:prints_sqg_month -->2<!-- END fact:prints_sqg_month --> prints a month | <!-- BEGIN fact:prints_lqg_month -->13<!-- END fact:prints_lqg_month --> prints a month |

A full resupply run is ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints, so separating wash 1 keeps a run inside one month
below the large-quantity threshold, provided Brown measures below the limit. Federal rules also allow one
planned "episodic event" per calendar year without changing category, with 30 days' notice and 60 days to ship
([40 CFR 262.232](https://www.law.cornell.edu/cfr/text/40/262.232)). California's adoption of that rule has not
been confirmed.

### 4.4 Disposal route

| Tote | Route |
|---|---|
| IBC-4 (Waste, via X4) | Licensed hazardous-waste transporter, on a manifest (D007) |
| IBC-3 (Brown, via X3) | The same until trial A2 and a tote sample show it below 5 mg/L; then the [design's non-hazardous route](water-system-report.md) |

Once a tote has received Alternative Process wash water, it stays on the hazardous route until it is pumped
out. The transporter's waste profile carries total chromium and chromium(VI), plus the total and free cyanide
and the ammonium the design's own profile carries ([Chemistry and Toxicology](chemistry-toxicology-report.md) §6).

---

## 5. Water-System Routing

**Separating wash 1.** Pass 1, the leaching wash, carries most of the chromium. 3W-DV-02 sends it straight to
IBC-4, ahead of the filter train, so the most concentrated water never enters the filters or the recycle loop.
Passes 2 and 3 drain to Brown as usual. The hazardous fraction is ~<!-- BEGIN fact:wash1_to_waste_l -->46<!-- END fact:wash1_to_waste_l --> L per print. Over a
resupply run the collected total is unchanged, but the split shifts toward Waste:
~<!-- BEGIN fact:waste_fill_cr_l -->690<!-- END fact:waste_fill_cr_l --> L in IBC-4 and ~<!-- BEGIN fact:brown_fill_cr_l -->555<!-- END fact:brown_fill_cr_l --> L in IBC-3, both within the 1,000 L totes.

**The filters are not credited with chromium.** No filter stage is relied on to remove it. KDF-55 has no study
of chromium(VI). Activated carbon adsorbs chromium(VI) and reduces it to chromium(III), so the carbon and
sediment cartridges accumulate chromium from passes 2 and 3 ([Chemistry and Toxicology](chemistry-toxicology-report.md) §3.5). Spent cartridges are handled as in
§6.6.

**Brown recycle.** Pass 1 sprays recycled Brown. Under the Alternative Process that Brown may carry chromium
from earlier passes 2–3 until trial A2 measures it, so the spray-mist control (§6.3) covers pass 1 as well as
passes 2 and 3.

---

## 6. Hazards and Controls

The sourced requirements for each task are in [Chemistry and Toxicology](chemistry-toxicology-report.md) §5 (exposure by task) and §4.1 (chromium(VI)). That
includes the OSHA, NIOSH, New Jersey and supplier sources, and the open question of whether OSHA's standard
binds an artist working alone. This section lists the controls the procedure (§7) applies.

### 6.1 Weighing the powder

- Weigh only to make the stock solution (§3), in a ventilated enclosure, so no powder reaches the air.
- Clean up with wet methods or a HEPA vacuum only.

### 6.2 Skin and eyes

- Nitrile, neoprene or natural-rubber gloves, goggles and a face shield.
- Chemical-resistant clothing: Tychem for solutions, Tyvek for the solid
  ([NJDOH p6](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)).
- An eyewash on hand.
- Wash hands and face before eating, drinking or using the toilet
  ([1910.1026(i)(3)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)).

### 6.3 Spray-wash mist — a precondition

The spray bar makes mist from water carrying an estimated <!-- BEGIN fact:cr_waste_mg_l_lo -->9.4<!-- END fact:cr_waste_mg_l_lo -->–<!-- BEGIN fact:cr_waste_mg_l_hi -->37.8<!-- END fact:cr_waste_mg_l_hi --> mg/L
chromium. No air measurement of this wash exists. **The Alternative Process is not run until one of these is
in place:**

- **Objective air data.** Personal breathing-zone sampling during a full dichromate wash
  ([1910.1026(d)(2)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)), showing the wash stays below 0.5 µg/m³ under all expected conditions
  ([1910.1026(a)(4)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)). The NIOSH limit, 0.2 µg/m³, is lower still.
- **Respiratory protection.** Above NIOSH's limit, NIOSH specifies a supplied-air or self-contained
  respirator for the whole wash ([NIOSH NPG](https://www.cdc.gov/niosh/npg/npgd0138.html)).

### 6.4 Fabric and sensitization

- In the NIOSH case, sensitization came through gloves and from handling the finished fabric
  ([HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf)). Ware calls a dichromate bath "particularly inadvisable for prints on fabrics, which may
  come into contact with human skin" ([*Cyanomicon* p110](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).
- Handle the wet and the dried print with gloves. Label the finished print as made with dichromate, so
  anyone who handles, frames or stitches it knows.
- NIOSH recommended washing treated fabrics in hot water and cleaning surfaces with hot soapy water. A board
  that tested positive was clean after 5 minutes under hot tap water ([HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf)). What a hot wash does to
  the cyanotype image has not been tested.

### 6.5 Oxidizer storage

- Keep the dry dichromate, the stock and the Part A bottle sealed, labeled, and away from wood, paper, fabric
  and other combustibles ([Chemistry and Toxicology](chemistry-toxicology-report.md) §4.1).
- Keep the ABC extinguisher in place ([Operating Manual §0.4](operating-manual.md)).

### 6.6 Waste materials and clean-up

- Seal contaminated wipes, gloves, liners, spent cartridges and clean-out sludge in impermeable bags or
  containers ([Chemistry and Toxicology](chemistry-toxicology-report.md) §5).
- Clean spills promptly, by wet methods; never wash them into a drain
  ([NJDOH](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)).
- How RCRA classifies the spent cartridges and sludge is not established ([Chemistry and Toxicology](chemistry-toxicology-report.md) §9). Hold them for a
  hazardous-waste determination by the transporter or an accredited lab.

---

## 7. Procedure

Each phase below is **complete**: it reproduces every Operating Manual step for that phase, in order, with
the Alternative Process changes merged in, so it is followed on its own from top to bottom. A step marked
**◆** differs from the manual or is added. Step numbers carry an **A** prefix so they are never confused
with the manual's. Phases 1 and 3 are unchanged and are followed from the
[Operating Manual](operating-manual.md) as written.

The phases are generated from the Operating Manual, so they always match it: only the ◆ changes are
kept separately. Edit the manual, never these phases directly.

### 7.1 Before the first Alternative Process print (once)

- [ ] P.1 — Complete trials A1 and A2 (§8).
- [ ] P.2 — Put the spray-mist control in place: objective air data or respiratory protection (§6.3).
- [ ] P.3 — Obtain an EPA ID number (§4.3).
- [ ] P.4 — Contract a licensed hazardous-waste transporter.
- [ ] P.5 — Give it the waste profile (§4.4).
- [ ] P.6 — Buy the dichromate and the added protection in §9.
- [ ] P.7 — Set aside a sealed, labeled store for the dichromate, away from combustibles (§6.5).

### 7.2 Phase 0 — Pre-Departure

<!-- BEGIN altproc:phase0 -->
**Time: ~2 hours. Complete the day before or morning of shoot day at your workshop/home.**
**Lighting: normal white light throughout this phase.**

#### A0.1 Water System
Valve and pump tags are on the panel labels; the layout is in the [Plumbing Report](plumbing-report.md).

**Starting positions (before filling)**

- [ ] A0.1.1 — Check the **master pump switch** (EP fascia switch 4) is OFF.
- [ ] A0.1.2 — Check drain-pump switches **S-05** and **S-03** (near-upper side board) are OFF.
- [ ] A0.1.3 — Open the IBC-3 draw valve **BV-14**, on the near support board in the corridor.
- [ ] A0.1.4 — Close **BV-15** (IBC-4 draw, at the corridor mouth, beside BV-07); it opens only to pump out Waste (ATU.17).
- [ ] A0.1.5 — Close the Blue fill valves **BV-16** (IBC-1) and **BV-17** (IBC-2), on the Blue valve station at the corridor front.
- [ ] A0.1.6 — Close the Blue draw valves **BV-12** (IBC-1) and **BV-13** (IBC-2), on the Blue valve station.
- [ ] A0.1.7 — Close **BV-01** and **BV-03** (pump suctions).
- [ ] A0.1.8 — Close **BV-02** and **BV-07** (drain-pump suctions).
- [ ] A0.1.9 — Close **BV-04** (TAP-01).
- [ ] A0.1.10 — Close **BV-06** (spray off).
- [ ] A0.1.11 — Check the X3 and X4 **dust caps** are on.
- [ ] A0.1.12 — Check the **outlet valve** at the foot of each of the 4 totes is shut and its cap is on.
- [ ] A0.1.13 — Confirm Brown IBC-3 and Waste IBC-4 are empty.

**Fill — before the container is lifted**

- [ ] A0.1.14 — Remove the X1 **dust cap**.
- [ ] A0.1.15 — Connect the **supply hose** to X1.
- [ ] A0.1.16 — Open **BV-16** (IBC-1 fill).
- [ ] A0.1.17 — Fill IBC-1 to <!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l --> L on the tote scale.
- [ ] A0.1.18 — Close **BV-16**.
- [ ] A0.1.19 — Open **BV-17** (IBC-2 fill).
- [ ] A0.1.20 — Fill IBC-2 to <!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l --> L (<!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l --> L, <!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal in all).
- [ ] A0.1.21 — Close **BV-17**.
- [ ] A0.1.22 — Disconnect the **hose**.
- [ ] A0.1.23 — Re-cap X1, cam levers vertical.

**Operating positions**

- [ ] A0.1.24 — Open **BV-12** and **BV-13** (Blue draw); both stay open so P-01 draws the two totes level.
- [ ] A0.1.25 — Open **BV-01** (P-01 suction).
- [ ] A0.1.26 — Open **BV-03** (P-02 suction).
- [ ] A0.1.27 — Set **BV-05** to Blue.
- [ ] A0.1.28 — Set **3W-DV-02** to Brown (IBC-3).

**Test**

- [ ] A0.1.29 — Open **BV-06** (spray on).
- [ ] A0.1.30 — Switch ON **P-01** (circuit C1).
- [ ] A0.1.31 — Run the **spray bar** for 60 seconds.
- [ ] A0.1.32 — Check the spray pattern is even across the full image-plane width.
- [ ] A0.1.33 — Check all pipe joints for drips.
- [ ] A0.1.34 — Tighten any weeping **fittings**.
- [ ] A0.1.35 — Switch **P-01** OFF.
- [ ] A0.1.36 — Close **BV-06**.
- [ ] A0.1.37 — Check the P-04 **suction pickup** is seated in the sump well.
- [ ] A0.1.38 — Check the P-04 **pickup strainer** sits face-down in the tray's pickup well, pushed fully into its coupling.

#### Stock solution (only when a new batch is needed)
- [ ] S.1 — Put on gloves, goggles, face shield and chemical-resistant clothing (§6.2). ◆
- [ ] S.2 — At the ventilated weighing station, weigh 20 g of ammonium dichromate per 100 ml of stock. ◆
- [ ] S.3 — Dissolve it in distilled water. ◆
- [ ] S.4 — Make it up to the final volume (20% w/v). ◆
- [ ] S.5 — Bottle it and label it **AMMONIUM DICHROMATE 20% — CARCINOGEN — OXIDIZER**. ◆
- [ ] S.6 — Wet-wipe the scale and bench. ◆
- [ ] S.7 — Seal the wipes and gloves in a bag (§6.6). ◆
#### A0.2 Chemistry — Part A (Ferric Ammonium Oxalate)
**Lighting: white light.**

> **⚠ Recipe not yet locked.** The [Sensitizer Trials](sensitizer-trials.md) set the strength tier; use **Standard (½-Ware)** until they do.

| Tier (per print) | Ferric ammonium oxalate (dry) | Part A water (warm) | mixed strength | For 50 prints |
|---|---|---|---|---|
| Lean (⅓-Ware) | <!-- BEGIN costing:om-amfe-g-lean -->194<!-- END costing:om-amfe-g-lean --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L | 10 g/100 ml | <!-- BEGIN costing:om-amfe-kg-lean -->9.7<!-- END costing:om-amfe-kg-lean --> kg |
| **Standard (½-Ware) — default** | **<!-- BEGIN costing:om-amfe-g-standard -->290<!-- END costing:om-amfe-g-standard --> g** | **~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L** | **15 g/100 ml** | **<!-- BEGIN costing:om-amfe-kg-standard -->14.5<!-- END costing:om-amfe-kg-standard --> kg** |
| Rich (full-Ware) | <!-- BEGIN costing:om-amfe-g-rich -->580<!-- END costing:om-amfe-g-rich --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L | 30 g/100 ml | <!-- BEGIN costing:om-amfe-kg-rich -->29<!-- END costing:om-amfe-kg-rich --> kg |

- [ ] A0.2.1 — Heat the water to 50–60°C (a kettle left 2 minutes after boiling).
- [ ] A0.2.2 — Put on gloves, goggles and face shield (§6.2). ◆
- [ ] A0.2.3 — Weigh the ferric ammonium oxalate into a mixing jug.
- [ ] A0.2.4 — Pour the warm water over it.
- [ ] A0.2.5 — Stir until fully dissolved: clear pale yellow-green, not cloudy (3–5 minutes).
- [ ] A0.2.6 — Measure <!-- BEGIN fact:dichromate_stock_ml_lo -->10<!-- END fact:dichromate_stock_ml_lo -->–<!-- BEGIN fact:dichromate_stock_ml_hi -->38<!-- END fact:dichromate_stock_ml_hi --> ml of the 20% dichromate stock per print (the A1 dose). ◆
- [ ] A0.2.7 — Add it to the warm Part A jug. ◆
- [ ] A0.2.8 — Stir until dissolved. ◆
- [ ] A0.2.9 — Let it cool to room temperature.
- [ ] A0.2.10 — Pour it into a dark bottle and seal it.
- [ ] A0.2.11 — Label it **PART A — FERRIC AMMONIUM OXALATE + DICHROMATE — CARCINOGEN**. ◆
- [ ] A0.2.12 — Store it sealed, away from combustibles (§6.5). ◆

#### A0.3 Chemistry — Part B (Potassium Ferricyanide)
**Lighting: white light.**

| Tier (per print) | Potassium ferricyanide | Part B water |
|---|---|---|
| Lean (⅓-Ware) | <!-- BEGIN costing:om-ferri-g-lean -->64<!-- END costing:om-ferri-g-lean --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| **Standard (½-Ware) — default** | **<!-- BEGIN costing:om-ferri-g-standard -->96<!-- END costing:om-ferri-g-standard --> g** | **~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L** |
| Rich (full-Ware) | <!-- BEGIN costing:om-ferri-g-rich -->194<!-- END costing:om-ferri-g-rich --> g | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |

- [ ] A0.3.1 — Weigh the potassium ferricyanide into a second jug.
- [ ] A0.3.2 — Add room-temperature water.
- [ ] A0.3.3 — Stir until fully dissolved (yellow-orange).
- [ ] A0.3.4 — Label it **PART B — POTASSIUM FERRICYANIDE**.

> **Storage:** Part A and Part B keep 6–8 weeks in sealed dark bottles. Mixed together, the working sensitizer lasts 4–6 hours, including its 2-hour chill (A2.4) — mix only what the session needs.

#### A0.4 Equipment Checklist
Everything below is in the [Master Shopping List](master-shopping-list.md?system=print-tools,safety) (print-tools + safety).

**Chemistry and coating**
- [ ] A0.4.1 — Part A bottle (with dichromate), sealed and labeled ◆
- [ ] A0.4.2 — Part B bottle, sealed and labeled
- [ ] A0.4.3 — 3 × 2-liter graduated mixing jugs
- [ ] A0.4.4 — Funnel, stirring rod, paper filters, a dark sealable container (≥3 L) for the mixed sensitizer and an ice chest with ice packs (sundries, bought locally)
- [ ] A0.4.5 — Digital scale (1 g resolution)
- [ ] A0.4.6 — 18" foam rollers + 2 roller trays (one set per coat)
- [ ] A0.4.7 — 4" foam brushes (edges)
- [ ] A0.4.8 — Spray bottle (low-humidity misting, A2.3)
- [ ] A0.4.9 — Pre-cut muslin, <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm, pre-washed twice in hot water with no detergent and fully dry
- [ ] A0.4.10 — Light-safe bag for the muslin

**Measurement**
- [ ] A0.4.11 — Digital thermometer-hygrometer
- [ ] A0.4.12 — pH test strips
- [ ] A0.4.13 — Timer
- [ ] A0.4.14 — Spirit level

**PPE and safety**
- [ ] A0.4.15 — Nitrile gloves (minimum 4 pairs)
- [ ] A0.4.16 — UV-blocking safety glasses
- [ ] A0.4.17 — Full-length chemical-resistant apron
- [ ] A0.4.18 — Goggles and face shield ◆
- [ ] A0.4.19 — Chemical-resistant clothing (Tychem) ◆
- [ ] A0.4.20 — Spare nitrile or neoprene gloves ◆
- [ ] A0.4.21 — Eyewash bottle ◆
- [ ] A0.4.22 — Sealable waste bags ◆
- [ ] A0.4.23 — The spray-mist control: air-sampling setup or supplied-air respirator (P.2) ◆
- [ ] A0.4.24 — Red LED headlamp
- [ ] A0.4.25 — First aid kit in place
- [ ] A0.4.26 — ABC fire extinguisher in place
- [ ] A0.4.27 — Drinking water and sunscreen

**Repair and access**
- [ ] A0.4.28 — Black silicone sealant
- [ ] A0.4.29 — Gaffer tape
- [ ] A0.4.30 — Folding step stool
- [ ] A0.4.31 — Consumables restock: spare roller covers, brushes and gloves
- [ ] A0.4.32 — Driver with the pin-in Torx bit for the dark slide's transport screw
- [ ] A0.4.33 — 5mm hex key for the pinhole's four ring screws

#### A0.5 Container Pre-Check (if accessible)
- [ ] A0.5.1 — Check the interior for water ingress.
- [ ] A0.5.2 — Check the image plane is free of condensation.
- [ ] A0.5.3 — Check the door perimeter seals are intact.
- [ ] A0.5.4 — Check the film plane moves freely at all four corners.
- [ ] A0.5.5 — Fit the near, far and right walkway gratings onto their bracket arms, each wall edge standing 10mm off the wall ([Walkway Report §2](walkway-report.md#2-system-specifications)).
- [ ] A0.5.6 — Secure each **grating** with its clips.
- [ ] A0.5.7 — Fit the **left walkway lift-out** onto its 5 floor-leg brackets.
- [ ] A0.5.8 — Lay fresh 6-mil black **LDPE liner** over the tray, lapping 50mm over the rims.

#### A0.6 Transport Booking (when the container moves)
- [ ] A0.6.1 — Check the route against the state DOT size and weight limits ([Container Report §2](container-report.md)).
- [ ] A0.6.2 — Ask the hauler to put the sealed (rear) end over or near the trailer axle(s) ([Weight Distribution Report §6.3](weight-distribution-report.md)).
- [ ] A0.6.3 — Give the hauler the loaded haul weight, Blue full ([Transportation Options §1](container-transport-options.md)).
- [ ] A0.6.4 — Confirm the truck is rated for it.
- [ ] A0.6.5 — Tilt-bed only: confirm the bed tilt stays under ~25° while loading and unloading ([Transportation Options §3](container-transport-options.md)).

**GO/NO-GO checkpoint:** Water system tested and IBCs filled. Part A and Part B prepared and sealed. All equipment packed. Container interior inspected (if accessible).
<!-- END altproc:phase0 -->

### 7.3 Phase 1 — Site Setup

Unchanged: follow [Operating Manual Phase 1](operating-manual.md#4-phase-1-site-setup).

### 7.4 Phase 2 — Loading the Image Plane

<!-- BEGIN altproc:phase2 -->
**Time: ~45 minutes. Red safelight only (circuit D) — no white light, no daylight.**

#### A2.1 Water Capacity — GO/NO-GO
**Before mounting the muslin.**

- [ ] A2.1.1 — Enter through the **drum**.
- [ ] A2.1.2 — Check IBC-3 and IBC-4 each have room for one print: level at or below 940 L on the tote scale.
- [ ] A2.1.3 — Either tote above 940 L: **NO-GO**. Pump it out (ATU.11 onward) before printing.
- [ ] A2.1.4 — Check IBC-1 and IBC-2 each hold at least 90 L of Blue on the tote scale.
- [ ] A2.1.5 — Either below 90 L: **NO-GO**. Top up Blue (ATU.1 onward) before printing.

#### A2.2 Mounting the Muslin

![Muslin magnet layout — all four edges at 150mm, top first from the center out, then the sides, then the bottom](assets/film-plane-muslin-magnet-layout.png)

- [ ] A2.2.1 — Switch ON the **safelight** (circuit D pull chain, at the ceiling above the near walkway). **Red only.**
- [ ] A2.2.2 — Check the **receptive strip** lies flat along all four muslin edge lines, with no lifted ends.
- [ ] A2.2.3 — Set the **magnet box** within reach (<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> magnets).
- [ ] A2.2.4 — Take out the pre-cut muslin.
- [ ] A2.2.5 — **Top edge** first: lay it along the top strip and set a magnet, by its knob, every <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm, from the center out (<!-- BEGIN fact:magnet_count_long -->28<!-- END fact:magnet_count_long --> magnets).
- [ ] A2.2.6 — **Left edge** (<!-- BEGIN fact:magnet_count_side -->11<!-- END fact:magnet_count_side --> magnets), pulling the fabric taut outward.
- [ ] A2.2.7 — **Right edge** (<!-- BEGIN fact:magnet_count_side -->11<!-- END fact:magnet_count_side --> magnets), pulling the fabric taut outward.
- [ ] A2.2.8 — **Bottom edge** (<!-- BEGIN fact:magnet_count_long -->28<!-- END fact:magnet_count_long --> magnets), tensioning the fabric downward.
- [ ] A2.2.9 — From 2 meters, check for wrinkles or sags under the safelight.

#### A2.3 Humidity Check — GO/NO-GO
**Before mixing.**

| Humidity | Action |
|----------|--------|
| Below 30% (typical Palm Springs) | Mist the muslin lightly with plain water 5 min before coating |
| 30–70% | Coat normally |
| Above 70% | **NO-GO** — do not mix; wait for the humidity to drop (the coat may not dry, risking fog) |

- [ ] A2.3.1 — Read the hygrometer.
- [ ] A2.3.2 — Above 70%: stop. Do not mix.
- [ ] A2.3.3 — Below 30%: mist the muslin lightly with plain water.

#### A2.4 Mix the Working Sensitizer
**At the chemistry prep shelf, under the safelight.**

| For 1 print (<!-- BEGIN fact:image_area_m2 -->7.99<!-- END fact:image_area_m2 --> m², **2 coats**) | Volume |
|------------------------|--------|
| Part A | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| Part B | ~<!-- BEGIN fact:sensitizer_part_l -->0.95<!-- END fact:sensitizer_part_l --> L |
| **Working sensitizer** | **~<!-- BEGIN fact:sensitizer_l_per_print -->1.9<!-- END fact:sensitizer_l_per_print --> L** |

- [ ] A2.4.1 — Put on gloves, goggles, face shield and chemical-resistant clothing. ◆
*Mix at least 2 hours before coating: the mix is chilled so potassium ferric oxalate crystallizes out, then filtered off, per Ware ([Ware, *Cyanomicon* pp219–222](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).*

- [ ] A2.4.2 — Pour equal volumes of Part A and Part B (from the chemistry prep shelf) into the dark sealable container.
- [ ] A2.4.3 — Stir gently (it turns yellow-green).
- [ ] A2.4.4 — Seal the container and set it in the ice chest, packed with ice packs, for at least 2 hours.
- [ ] A2.4.5 — Pour the chilled mix through a paper filter in the funnel into the roller tray; the green crystals stay in the filter.
- [ ] A2.4.6 — Put the used filter and its crystals with the chromium waste (§6.6). ◆

> **Mixed sensitizer:** once filtered, work quickly; coat straight away.

#### A2.5 Applying the Sensitizer
**Aim to finish within 20 minutes.**

- [ ] A2.5.1 — Keep the gloves, goggles, face shield and chemical-resistant clothing on through coating. ◆
- [ ] A2.5.2 — Load the **foam roller**.
- [ ] A2.5.3 — Roll the excess off on scrap card — evenly loaded, not dripping.
- [ ] A2.5.4 — **First coat:** roll horizontally, left to right, top to bottom, 50% overlap.
- [ ] A2.5.5 — **Second coat, while the first is still wet:** roll vertically, top to bottom.
- [ ] A2.5.6 — Brush the last 50mm of each edge with a foam brush.
- [ ] A2.5.7 — Lift the **roller** out of the tray (it skins over if left in sensitizer).
- [ ] A2.5.8 — Set the **tray** and **roller** aside for cleanup (A5.1.5) — never pour leftover sensitizer down a drain.
- [ ] A2.5.9 — Wet-wipe any drips on the chemistry prep shelf and walkway. ◆
- [ ] A2.5.10 — Seal the wipes in a waste bag. ◆

#### A2.6 Tack-Drying
- [ ] A2.6.1 — Check **fans A and B** are running (circuits A and B).
- [ ] A2.6.2 — Wait **15–20 minutes** until the coat turns from glossy to matte.
- [ ] A2.6.3 — Touch a corner with a gloved fingertip: nothing transfers.
- [ ] A2.6.4 — Switch OFF **fans A and B** at their switches: they stay off for the exposure.
- [ ] A2.6.5 — Check the **white light** (circuit F) is OFF.
- [ ] A2.6.6 — Put on the **red LED headlamp** and switch it on.
- [ ] A2.6.7 — Switch OFF the **safelight** (circuit D): it stays off for the exposure.
- [ ] A2.6.8 — Leave through the **drum**. Take your phone and the headlamp out with you.

> **Do not proceed with a wet coat.**
<!-- END altproc:phase2 -->

### 7.5 Phase 3 — Exposure

Unchanged: follow [Operating Manual Phase 3](operating-manual.md#6-phase-3-exposure).

### 7.6 Phase 4 — Development

<!-- BEGIN altproc:phase4 -->
**Time: ~20 minutes.**
**Lighting: red safelight on entry; white light (Circuit F) once the first wash begins.**

#### A4.1 Entering and Removing the Muslin
- [ ] A4.1.1 — Enter through the **drum** with the **red LED headlamp** on.
- [ ] A4.1.2 — Switch ON the **safelight** (circuit D). **Red only.**
- [ ] A4.1.3 — Switch ON **fans A and B** at their switches.
- [ ] A4.1.4 — Put on gloves and goggles (the unwashed print carries chromium(VI)). ◆
- [ ] A4.1.5 — Lift off the **magnets** by their knobs — bottom edge, then the sides, then the top — supporting the fabric as it releases; drop them in the magnet box.
- [ ] A4.1.6 — Roll the **spray-bar gantry** to the **near (pinhole-wall) end** and park it.
- [ ] A4.1.7 — Feed the muslin face-up through the **far muslin-drop slot**.
- [ ] A4.1.8 — Draw it across the tray to the parked beam until it lies flat on the liner ([Processing Tray & Spray Bar §2.8 and §3.4](processing-tray-and-spray-bar.md)).

#### A4.2 Development in Water
- [ ] A4.2.1 — Attach the **telescoping pole**: slide it over the arm tube until both buttons of the spring clip click out through its holes, then fasten the three **hook-and-loop straps** round the pole and the hose.
- [ ] A4.2.2 — Check **BV-01** and **BV-03** are open.
- [ ] A4.2.3 — Set **BV-05** to Brown.
- [ ] A4.2.4 — Set **3W-DV-02** to **Waste** (pass 1 always drains to IBC-4). ◆
- [ ] A4.2.5 — Open **BV-06**.
- [ ] A4.2.6 — Put the spray-mist control in place (P.2). ◆
- [ ] A4.2.7 — Switch ON the **master pump switch** (P-02 and P-04 run).
- [ ] A4.2.8 — First print after a resupply (IBC-3 empty): use Blue instead — **BV-05** to Blue, run **P-01**, not P-02.
- [ ] A4.2.9 — **Pass 1:** traverse the **spray bar** across the whole surface with the pole (~50mm/s, ~44s a pass) for **6 minutes**. Far end: lean the pole back 30 to 40° toward you for the last 30mm. Near end: hold it upright or leaning away from the pinhole wall. With the bar within 900mm of that wall, never lean the pole back more than 20°: it would strike the pinhole carrier.
- [ ] A4.2.10 — Switch to **white light** (Circuit F).
- [ ] A4.2.11 — If the drain water is deep yellow, orange or green, set **3W-DV-02** to Waste.
- [ ] A4.2.12 — **Pass 2:** set **BV-05** to Blue.
- [ ] A4.2.13 — Switch to **P-01** (P-02 off).
- [ ] A4.2.14 — Set **3W-DV-02** back to Brown for passes 2 and 3. ◆
- [ ] A4.2.15 — Traverse for ~6 minutes.
- [ ] A4.2.16 — **Pass 3:** keep **BV-05** on Blue and traverse ~6 more minutes.
- [ ] A4.2.17 — Close **BV-06**.
- [ ] A4.2.18 — Let **P-04** run ~30 seconds to clear the sump.
- [ ] A4.2.19 — Switch OFF the **master pump switch**.

> **Water past the near walkway:** if water stands on the tray beyond the near walkway, close **BV-06** until it clears, with P-04 running.

> **Visual check after pass 2:** blue shadows against white highlights. A faint image is underexposed — finish washing and drying first (pale prints darken as they dry); if still flat, re-expose at 1.5×.

**Valve matrix**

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
| 3W-DV-02 (tray drain) | Brown | **Waste** ◆ | Brown | Brown | Brown |
| P-01 (Blue supply) | Off | Off | **On** | **On** | Off |
| P-02 (Brown pump) | Off | **On** | Off | Off | Off |
| P-04 (tray drain, C2) | Off | **On** | **On** | **On** | Off (after sump clear) |
| 3W-DV-01 (filter out) | Brown buffer | Brown | Brown | Brown | Brown |

**Diverter decisions**

**3W-DV-02 (tray drain)**

- **Waste — pass 1:** always ◆
- **Brown:** passes 2 and 3.
- **Waste — any time the drain water is deep yellow, orange or green** (unwashed sensitizer), after a spill, or when a failed coat washes off. Clear to pale yellow goes to Brown.

**3W-DV-01 (filter output)** — draw ~50 ml at SV-01 and read the pH:

- **Brown buffer (default):** pH 6.5–7.5 and the water looks clean.
- **Waste:** pH below 6.5 or above 7.5, or visibly discolored after filtering.

**Correcting the Brown buffer pH** (SV-01 above pH 7.5, DV-01 on Brown):

- [ ] A4.2.20 — Dissolve citric acid in a separate container (10 g per liter of water). Never add dry acid to the tote.
- [ ] A4.2.21 — From the walkway, pull the cork from the IBC-3 dosing hole (bottle top, walkway edge), pour the solution in through a funnel tube and refit the cork.
- [ ] A4.2.22 — Stir.
- [ ] A4.2.23 — Retest at **SV-01**.
- [ ] A4.2.24 — Still above pH 7.5, or dosed below pH 6.5: set **DV-01** to Waste.

#### A4.3 Drying
**White light or daylight.**

- [ ] A4.3.1 — Unscrew each far-end **thumb screw** (under the L bracket) until it drops clear of the rail; TL from a step stool on the walkway.
- [ ] A4.3.2 — Unscrew each near-end **thumb screw** (cargo-door side) until it clears the rail web; TL from a step stool on the walkway.
- [ ] A4.3.3 — Lift each **left removable rail section** straight up off its near-end dowels and the L bracket.
- [ ] A4.3.4 — Lay both **rail sections** on the far walkway grating, flat on their webs, side by side, clear of the purple X-slide at the left end.
- [ ] A4.3.5 — Bungee both **rail sections** to the grating: two cords across both, one near each end.
- [ ] A4.3.6 — Lift out the **left walkway** and the door-end near-deck section.
- [ ] A4.3.7 — Release the four **1590A13 draw latches** on each apron strip.
- [ ] A4.3.8 — Lift each **strip** off its chamfer.
- [ ] A4.3.9 — Stow both **strips** inside.
- [ ] A4.3.10 — Turn the **drum** until its opening faces the walkway.
- [ ] A4.3.11 — Twist the **drum-lock knob** (on the drum floor) out of its rest notch.
- [ ] A4.3.12 — Nudge the **drum** until the pin clicks into its receiver block.
- [ ] A4.3.13 — Tug the **drum** both ways: it must not move.
- [ ] A4.3.14 — Release both **1619A74 cam latches** on the panel.
- [ ] A4.3.15 — Swing the **panel** ~56° inboard, assisted.
- [ ] A4.3.16 — Slow the **panel** by hand and hold it where the top stay reaches: nothing stops the swing but you.
- [ ] A4.3.17 — Pin the top **stay** to the top wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] A4.3.18 — Turn the **turnbuckle** until the other jaw lines up with the top panel eye, then pin it: spacer washers, cotter in.
- [ ] A4.3.19 — Turn the top **turnbuckle** until the slack is out of both pins.
- [ ] A4.3.20 — Carry the muslin out through the door opening, wearing gloves. ◆
- [ ] A4.3.21 — Hang it to dry, horizontal if possible (poles or a rope line).
- [ ] A4.3.22 — Hang it where no one will brush against it. ◆
- [ ] A4.3.23 — Once dry, label it as made with dichromate (§6.4). ◆
- [ ] A4.3.24 — Allow 20–60 minutes to dry.
- [ ] A4.3.25 — Allow ~30 more minutes after touch-dry for the final color.
- [ ] A4.3.26 — Before the next print, close the panel again: Operating Manual §1.3.16 to §1.3.35.
<!-- END altproc:phase4 -->

### 7.7 Extended Deployment — On-Site Water Top-Up (optional)

<!-- BEGIN altproc:topup -->
**Cargo doors stay closed.**

Use this for stays longer than one Blue fill (~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints; ~<!-- BEGIN fact:prints_max_fill -->17<!-- END fact:prints_max_fill --> with the totes topped up), then repeat Phases 2–4.

- [ ] ATU.1 — Remove the X1 **dust cap**.
- [ ] ATU.2 — Connect the **bowser/tanker hose** to X1.
- [ ] ATU.3 — Open **BV-16** (IBC-1 fill).
- [ ] ATU.4 — Fill (controlled at the bowser) and check the IBC-1 level.
- [ ] ATU.5 — Close **BV-16**.
- [ ] ATU.6 — Open **BV-17** (IBC-2 fill).
- [ ] ATU.7 — Fill and check the IBC-2 level.
- [ ] ATU.8 — Close **BV-17**.
- [ ] ATU.9 — Shut off at the bowser.
- [ ] ATU.10 — Disconnect and re-cap X1, cam levers vertical.
- [ ] ATU.11 — Book the hazardous-waste transporter (§4.4). ◆
- [ ] ATU.12 — Put on nitrile gloves and goggles. ◆
- [ ] ATU.13 — Remove the **dust cap** on **X3** (Brown) or **X4** (Waste).
- [ ] ATU.14 — Connect the **hauler's hose**.
- [ ] ATU.15 — Brown (X3): open **BV-02**.
- [ ] ATU.16 — Waste (X4): open **BV-07**.
- [ ] ATU.17 — Waste (X4): open **BV-15** (IBC-4 draw, at the corridor mouth, beside BV-07).
- [ ] ATU.18 — Switch ON that pump's local switch (**S-05** or **S-03**) — one tote at a time.
- [ ] ATU.19 — When the pump draws air (the dip tube leaves about 36 L in the tote), switch it OFF.
- [ ] ATU.20 — Close **BV-02** / **BV-07**.
- [ ] ATU.21 — Waste: close **BV-15**.
- [ ] ATU.22 — Hold a **container** under the port to catch the water left in the pipe.
- [ ] ATU.23 — Disconnect and re-cap the port, cam levers vertical.
- [ ] ATU.24 — Pour what the container caught into the hauler's hose or a waste container.
- [ ] ATU.25 — Sign the manifest and keep a copy. ◆
- [ ] ATU.26 — Resume from Phase 2 (§7.4). ◆

> **Before transport:** return the totes to their transport fill states — Blue drained, Waste within its return-haul limit (A5.5).
<!-- END altproc:topup -->

### 7.8 Phase 5 — Cleanup and Close-Down

<!-- BEGIN altproc:phase5 -->
**Time: ~30 minutes. White light.**

#### A5.1 After Each Print
- [ ] A5.1.1 — Put on nitrile gloves.
- [ ] A5.1.2 — Set **3W-DV-02** to **Waste**.
- [ ] A5.1.3 — Pour leftover working sensitizer into the tray.
- [ ] A5.1.4 — Run **P-04** to drain it.
- [ ] A5.1.5 — Rinse the **roller trays**, rollers and brushes in the tray right away.
- [ ] A5.1.6 — Wet-wipe the roller trays, shelf and spray-bar handle. ◆
- [ ] A5.1.7 — Seal the wipes, gloves and any spent liner in a waste bag (§6.6). ◆
- [ ] A5.1.8 — Wash hands and face (§6.2). ◆
- [ ] A5.1.9 — Park the **spray bar** at the **near (pinhole-wall) end** of its travel — empty, the beam's arch stands highest, and the near end has the most room under the walkway arms ([Processing Tray & Spray Bar §3.4](processing-tray-and-spray-bar.md)).
- [ ] A5.1.10 — Undo the three **hook-and-loop straps**, press in both buttons of the spring clip, pull the **telescoping pole** off the arm tube and stow it with its straps.
- [ ] A5.1.11 — Check **fans A and B** are running (circuits A and B).
- [ ] A5.1.12 — Ventilate at least **30 minutes** after development (longer when hot).

#### A5.2 End of Day
- [ ] A5.2.1 — Seal Part A and Part B in their dark bottles, away from combustibles (§6.5). ◆
- [ ] A5.2.2 — Switch OFF the **evaporative cooler** (circuit E).
- [ ] A5.2.3 — Switch OFF the **master pump switch** (switch 4, circuit C).
- [ ] A5.2.4 — Switch OFF **fans A and B** at their switches.
- [ ] A5.2.5 — Switch OFF the **safelight** (circuit D).
- [ ] A5.2.6 — Switch OFF the **white light** (circuit F).
- [ ] A5.2.7 — Open switch 2, the **PV disconnect**. Leave switch 1 (main) closed so the safelight works; shore charging does not need it.
- [ ] A5.2.8 — Leave the **shore charger** connected overnight if available.
- [ ] A5.2.9 — From outside, check the pinhole's **dark slide** stands on its stop and put its **transport screw** back in.

#### A5.3 Securing the Container Overnight
- [ ] A5.3.1 — Lock the drum and bring the exterior equipment in: do A5.5.8 to A5.5.43 (drum locked facing the walkway; cooler, solar panels and shade canopy in; top stay on). The next session's Operating Manual §1.3 unlocks it (Operating Manual §1.3.34).
- [ ] A5.3.2 — Close and latch the **cargo doors**.
- [ ] A5.3.3 — Next session: set up again from A5.6.

#### A5.4 Wash-Water Disposal
Spent wash water leaves only through the X3/X4 ports (ATU.11). Never discharge a tote to a storm drain, soil or waterway.

- [ ] A5.4.1 — Keep the **tote caps and valves** closed between pump-outs.
- [ ] A5.4.2 — Book the licensed hazardous-waste transporter for IBC-4, and for IBC-3 until trial A2 clears it (§4.4). ◆
- [ ] A5.4.3 — Keep a tote that has received Alternative Process water on the hazardous route until it is pumped out. ◆
- [ ] A5.4.4 — Keep each manifest with the disposal record. ◆
- [ ] A5.4.5 — Log the hazardous kilograms each month; they set the generator category (§4.3). ◆

**Before IBC-3 first leaves on the non-hazardous route** (once trial A2 has cleared Brown, after a run of dichromate prints): ◆

- [ ] A5.4.6 — Draw an IBC-3 sample at X3 as [Operating Manual §5.4.3–5.4.8](operating-manual.md), with **BV-02** and **S-05**. ◆
- [ ] A5.4.7 — Ship it for total chromium, as [Sensitizer Trials §4.5.2](sensitizer-trials.md). ◆
- [ ] A5.4.8 — Below 5 mg/L: IBC-3 takes the non-hazardous route. At or above it: IBC-3 stays hazardous. ◆
- [ ] A5.4.9 — Repeat these three steps if the dose or the wash sequence changes. ◆

#### A5.5 Transport Mode Conversion (Packing Up)
**Time: ~10 minutes. Single-person operation.**

- [ ] A5.5.1 — Do the after-print and end-of-day steps (A5.1, A5.2).
- [ ] A5.5.2 — Stow all interior items.
- [ ] A5.5.3 — Return the **film-plane cross-slides** to datum.
- [ ] A5.5.4 — Set all four corners to matching depth, throw the three rail brakes (BL, BR, TR) and tighten the three slide levers.
- [ ] A5.5.5 — Remove any mounted muslin and stow it rolled; close the **magnet box** and stow it.
- [ ] A5.5.6 — Knock down the **demountable brace cage**.
- [ ] A5.5.7 — Fold up the **chemistry prep shelf** and turn its **latch handle** a quarter turn, until the handle and the cam behind it point down.
- [ ] A5.5.8 — Turn the **drum** until its opening faces the walkway.
- [ ] A5.5.9 — Twist the **drum-lock knob** (on the drum floor) out of its rest notch.
- [ ] A5.5.10 — Nudge the **drum** until the pin clicks into its receiver block.
- [ ] A5.5.11 — Tug the **drum** both ways: it must not move.
- [ ] A5.5.12 — Pull the **flex duct's coupling** out of the cooler inlet.
- [ ] A5.5.13 — Push the **gasketed end cap** into the cooler inlet until it sits flush.
- [ ] A5.5.14 — Drain the **cooler reservoir** completely.
- [ ] A5.5.15 — Unplug and stow the **cooler's cord**.
- [ ] A5.5.16 — Open switch 3, the **Circuit-E disconnect**.
- [ ] A5.5.17 — Unscrew each far-end **thumb screw** (under the L bracket) until it drops clear of the rail; TL from a step stool on the walkway.
- [ ] A5.5.18 — Unscrew each near-end **thumb screw** (cargo-door side) until it clears the rail web; TL from a step stool on the walkway.
- [ ] A5.5.19 — Lift each **left removable rail section** straight up off its near-end dowels and the L bracket.
- [ ] A5.5.20 — Lay both **rail sections** on the far walkway grating, flat on their webs, side by side, clear of the purple X-slide at the left end.
- [ ] A5.5.21 — Bungee both **rail sections** to the grating: two cords across both, one near each end.
- [ ] A5.5.22 — Lift out the **left walkway** and the door-end near-deck section.
- [ ] A5.5.23 — Release the four **1590A13 draw latches** on each apron strip.
- [ ] A5.5.24 — Lift each **strip** off its chamfer.
- [ ] A5.5.25 — Stow both **strips** strapped inside.
- [ ] A5.5.26 — Unplug **fan B's coiled cord** at the box on the pinhole wall, and tuck it behind the fan.
- [ ] A5.5.27 — Release both **1619A74 cam latches** on the panel.
- [ ] A5.5.28 — Swing the **panel** ~56° inboard, assisted.
- [ ] A5.5.29 — Slow the **panel** by hand and hold it where the top stay reaches: nothing stops the swing but you.
- [ ] A5.5.30 — Pin the top **stay** to the top wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] A5.5.31 — Turn the **turnbuckle** until the other jaw lines up with the top panel eye, then pin it: spacer washers, cotter in.
- [ ] A5.5.32 — Turn the top **turnbuckle** until the slack is out of both pins.
- [ ] A5.5.33 — Tighten both **jam nuts** on the top turnbuckle.
- [ ] A5.5.34 — Carry the **cooler** in (~<!-- BEGIN fact:cooler_weight_kg -->7<!-- END fact:cooler_weight_kg --> kg / <!-- BEGIN fact:cooler_weight_lb -->16<!-- END fact:cooler_weight_lb --> lb).
- [ ] A5.5.35 — Set it on its ply base on the near-walkway wide section, between the first two wide brackets: narrow side along the wall, back against the wall.
- [ ] A5.5.36 — Strap it down with the 2 ratchet straps, run along the wall to the bracket arm on each side.
- [ ] A5.5.37 — Check the anti-slide cleats.
- [ ] A5.5.38 — Stow the **flex duct** alongside.
- [ ] A5.5.39 — Unplug the six **solar leads** from the power panel and from the solar panels, and coil them. The PV disconnect must be open (A5.2.7).
- [ ] A5.5.40 — Carry the three **solar panels** in and stand them on their long edge on the near walkway, in front of the filter skid, against the two **rest rails**, a **foam sheet** between each panel ([Walkway Sheet 1](walkway-report.md)).
- [ ] A5.5.41 — Set the two **end chocks** on the deck at each end of the stack.
- [ ] A5.5.42 — Strap the stack to the **rest rails** (2 straps) and down through the grating to the **cantilever arms** (2 straps).
- [ ] A5.5.43 — Take down the **shade canopy** and carry it in.
- [ ] A5.5.44 — For transport: take the 2 screws out of the **cooler outlet's cover** on the power panel, holding the outlet in place, and lift the cover off.
- [ ] A5.5.45 — Screw the **travel plate** on in its place, foam side in, with the same 2 screws, until the foam closes all round.
- [ ] A5.5.46 — Stow the **outlet's cover** inside.
- [ ] A5.5.47 — Pin the bottom **stay** to the bottom wall-anchor eye: a spacer washer each side of the eye, cotter in.
- [ ] A5.5.48 — Turn the **turnbuckle** until the other jaw lines up with the bottom panel eye, then pin it: spacer washers, cotter in.
- [ ] A5.5.49 — Turn the bottom **turnbuckle** until the slack is out of both pins.
- [ ] A5.5.50 — Tighten both **jam nuts** on the bottom turnbuckle.
- [ ] A5.5.51 — Close and latch the **cargo doors**.
- [ ] A5.5.52 — Switch off all circuits except the safelight standby.
- [ ] A5.5.53 — Pull each **battery strap** tight at its cam buckle, one round each pack.
- [ ] A5.5.54 — Check each tote sits square on its **friction pads**, 3 under each pallet runner ([IBC Stacking Report §4.4](ibc-stacking-report.md#44-friction-matting)).
- [ ] A5.5.55 — Check every **self-drilling screw** in the front-bar cleats is seated: 2 into the bar at each of the 16 cleats, 6 into the upright at each of the 8 corridor ends ([IBC Stacking Report §3.5](ibc-stacking-report.md#35-fastener-weld-schedule-fabrication)).
- [ ] A5.5.56 — Check each of the 4 **IBC tote straps** is hooked on its **end-wall D-ring** and its top-tier **front lash ring**, over the top tote ([IBC Stacking Report §4.2](ibc-stacking-report.md#42-ratchet-straps)).
- [ ] A5.5.57 — Tighten the 4 strap **ratchets** at the front rings until snug, no more, with an **edge protector** under each strap on the cage's front top rail.
- [ ] A5.5.58 — Re-check their tension after the first 50 km.
- [ ] A5.5.59 — Check **dust caps** are on X1, X3 and X4, cam levers vertical, inside the recess box.
- [ ] A5.5.60 — Check **BV-02** and **BV-07** are closed.
- [ ] A5.5.61 — Check **S-05** and **S-03** are OFF.

#### A5.6 Operational Mode Conversion (Setting Up)
Follow [Operating Manual §1.3](operating-manual.md#13-mode-conversion-transport-to-operational), then re-deploy the chemistry prep shelf (Operating Manual §1.7.3) and do the dark-adaptation check (Operating Manual §1.4.5 to §1.4.7).
<!-- END altproc:phase5 -->

### 7.9 Maintenance

Follow the [Operating Manual](operating-manual.md#10-maintenance) maintenance tables, with these changes:

- [ ] M.1 — **Filter replacement:** seal each spent cartridge in an impermeable bag and hold it for the hazardous-waste determination (§6.6). ◆
- [ ] M.2 — **Tote clean-outs:** collect the IBC-3 and IBC-4 residue in a closed container for the same determination; chromium(III) settles there (§3). ◆
- [ ] M.3 — Clean surfaces with wet methods or a HEPA vacuum only (§6.1). ◆

### 7.10 Returning to the iron-only design

- [ ] R.1 — Set **3W-DV-02** to Waste.
- [ ] R.2 — Wash down the tray, spray bar, chemistry prep shelf and roller trays with hot water (§6.4).
- [ ] R.3 — Drain the wash-down to IBC-4 with P-04.
- [ ] R.4 — Replace the LDPE liner; seal the old one in a waste bag.
- [ ] R.5 — Replace F-01, F-02 and F-03 per M.1.
- [ ] R.6 — Pump out IBC-4 and IBC-3 on the hazardous route (A5.4.2).
- [ ] R.7 — Seal any leftover stock and dichromate Part A for the transporter.
- [ ] R.8 — Resume the Operating Manual as written.

Replacing the cartridges keeps chromium held on the media out of the non-hazardous route. That is a
precaution: no source measures what the spent media release.

---

## 8. Trials

These run alongside the [Sensitizer Trials](sensitizer-trials.md), at the same bench scale: one wash floods
~<!-- BEGIN fact:wash_l_per_m2 -->7.1<!-- END fact:wash_l_per_m2 --> L per m² of image area, so 1 m² pieces washed in three baths of that volume give the
full-scale concentrations. Follow the T5 bench procedure and sample shipping there
([Sensitizer Trials §4.5.1–4.5.2](sensitizer-trials.md)), with the dichromate dose recorded. The one-time
check on the real IBC-3 is an operating step (A5.4.6–A5.4.9).

### 8.1 A1 — Contrast Level

**Goal:** map the contrast the dichromate gives on the production muslin.
- Vary the dichromate **0.1% / 0.2% / 0.4%** of the working volume on otherwise identical coats, at the T2 tier.
- Expose and develop a step tablet and read it as in [Sensitizer Trials §3](sensitizer-trials.md).
- **Output:** the contrast step per dose, and the dose used in production.

### 8.2 A2 — Chromium Split Between Washes

**Goal:** find how much chromium washes 2 and 3 carry, which decides whether Brown can leave the hazardous
route, and check the classification's assumption that all the dichromate washes out.
- **Sample:** one 1 m² piece coated at the **highest dose in use** (from A1). Bath 1 goes to IBC-4 in operation,
  so it is analyzed on its own. Baths 2 and 3 are analyzed **separately and as a proportional mix**, since that
  mix is what reaches Brown.
- **Request:** total chromium on the filtered water (federal D007 and California STLC, both 5 mg/L), and
  chromium(VI). Add a chromium(VI) wipe or bulk sample of the washed, dried piece, which shows what the finished
  print carries, as in [HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf).
- **Pass (Brown non-hazardous):** the bath 2+3 mix is **below 5 mg/L with margin** (target ≤ 2.5 mg/L). In
  full-scale terms, washes 2–3 may carry at most ~<!-- BEGIN fact:brown_cr_max_g -->0.47<!-- END fact:brown_cr_max_g --> g of chromium per print (5 mg/L over the
  ~<!-- BEGIN fact:brown_in_l_per_print -->93<!-- END fact:brown_in_l_per_print --> L they send to Brown). That is <!-- BEGIN fact:brown_cr_max_pct_lo -->60<!-- END fact:brown_cr_max_pct_lo -->% of the chromium at a
  0.1% dose, but only <!-- BEGIN fact:brown_cr_max_pct_hi -->15<!-- END fact:brown_cr_max_pct_hi -->% at 0.4%.
- **Mass balance:** the chromium in baths 1–3 together, compared with the dichromate applied, gives the
  washout fraction. The D007 classification holds as long as more than <!-- BEGIN fact:cr_washout_breakeven_pct -->53<!-- END fact:cr_washout_breakeven_pct -->% washes out.
- **Output:** the Brown route under the Alternative Process, and the measured washout fraction.

**Sample handling** follows [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3), at a
California [ELAP](https://www.waterboards.ca.gov/drinking_water/certlic/labs/)-accredited lab:

| Analysis | Container | Preservation | Max hold |
|----------|-----------|--------------|----------|
| Total chromium | Plastic or glass | Nitric acid to pH < 2 (may be added at the lab, ≥ 24 h before analysis) | 6 months |
| Chromium(VI) | Plastic or glass | Cool ≤ 6 °C; ammonium sulfate buffer to pH 9.3–9.7 | 28 days |

---

## 9. Cost

| Item | Cost | Source |
|---|---|---|
| [Ammonium dichromate](https://artcraftchemicals.com/products/ammonium-bi-dichromate-part-1022) | ~<!-- BEGIN costing:alt-dichromate-run -->$25<!-- END costing:alt-dichromate-run --> per 50-print run (~<!-- BEGIN costing:alt-dichromate-pp -->$0.50<!-- END costing:alt-dichromate-pp --> a print) | Artcraft Chemicals, $33.66 per 0.5 lb |
| Goggles, face shield, chemical-resistant clothing, eyewash, sealable waste bags | Not priced | — |
| Ventilated weighing enclosure | Not priced | — |
| Spray-mist control: breathing-zone air sampling, or supplied-air respirators | Not priced; quote before choosing | — |
| Trials A1–A2 lab analyses | Not priced; quote with the T5 lab | — |
| Hazardous-waste transport and disposal, EPA ID number | Not priced; quote from the transporter | — |

None of these is in the project budget. The design's
[Cost Breakdown](project-cost-breakdown.md) carries the iron-only chemistry only.

---

## 10. Source References

1. [Mike Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) — dichromate dose, Part A addition, 20% stock, shelf life
2. [Mike Ware — *Cyanomicon* (2020)](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf) — dichromate as preservative and contrast agent (pp222, 226); fabric warning (p110)
3. [Chemistry and Toxicology](chemistry-toxicology-report.md) — the hazard basis: chromium chemistry, toxicology, exposure limits and task controls
4. [NIOSH HETA 81-171-880 — Cyanotype printing in an artist's workshop](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf) — the fabric-cyanotype sensitization case
5. [OSHA — 29 CFR 1910.1026, Chromium (VI)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026) — objective-data exemption, monitoring, hygiene
6. [NIOSH Pocket Guide — Chromic acid and chromates](https://www.cdc.gov/niosh/npg/npgd0138.html) — REL 0.2 µg/m³, respirators, eyewash
7. [NJDOH — Ammonium dichromate fact sheet](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf) — protective clothing, spills
8. [EPA — 40 CFR 261.24, Toxicity Characteristic](https://www.law.cornell.edu/cfr/text/40/261.24) — chromium (D007) 5.0 mg/L; a waste with under 0.5% solids is its own extract
9. [California — 22 CCR 66261.24, Characteristic of Toxicity](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24) — STLC/TTLC for chromium(VI) and total chromium
10. [EPA — 40 CFR 262.13, Generator category determination](https://www.law.cornell.edu/cfr/text/40/262.13) — monthly counting basis and exclusions
11. [EPA — Categories of Hazardous Waste Generators](https://www.epa.gov/hwgenerators/categories-hazardous-waste-generators) — VSQG / SQG / LQG monthly thresholds
12. [EPA — 40 CFR 262.232, Episodic generation](https://www.law.cornell.edu/cfr/text/40/262.232) — one planned event per year, 60 days to ship
13. [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3) — containers, preservation and holding times for chromium
14. [California ELAP](https://www.waterboards.ca.gov/drinking_water/certlic/labs/) — environmental laboratory accreditation
