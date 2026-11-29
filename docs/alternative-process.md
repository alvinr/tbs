<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Alternative Process — Added Contrast (Ammonium Dichromate)

> **Not part of the TBS-001 design.** The design's chemistry is iron-only and carcinogen-free, and its wash
> water is non-hazardous. This page documents the one variant that adds a carcinogen, and every change needed
> to run it safely, should it ever be chosen. The design is left able to run it: nothing in the camera has to
> be rebuilt.

## 1. Introduction — The Hazard

Mike Ware's New Cyanotype formula includes a trace of **ammonium dichromate**: 0.1 g per 100 ml of sensitizer.
He adds it as a preservative, which gives the sensitizer a shelf life of years, and it also raises the
contrast. He notes that it "does introduce a toxic substance into the working environment", and that it may
be left out to satisfy safety rules, at the cost of contrast and shelf life
([Ware, *Cyanomicon* pp222, 226](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). TBS-001 leaves it out.
The document deacribes how the full formula cna be used, operating changes and safety required.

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
are closed and opaque, with their only outlets at the X3/X4 camlocks. Both totes are 1,000 L and hold a full
run on either split (§5) ([Water System Report §4](water-system-report.md)).

---

## 3. Chemistry

**What it is for.** Ware adds the dichromate as a strong oxidizer that stops impurities forming Prussian blue
in the stored sensitizer. It also tends to raise the contrast "significantly" (*Cyanomicon* p226). The
contrast step per dose is not mapped for the project's muslin; trial A1 does that (§8).

**Where it goes.** Ware dissolves it in the warm **Part A** (ammonium iron(III) oxalate) solution, before the
ferricyanide is added
([Ware, New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html); *Cyanomicon* p222).

**Dose.** Ware's 0.1 g per 100 ml is 0.1% of the working sensitizer; more is added for more contrast. Over the
~<!-- BEGIN fact:sensitizer_l_per_print -->2.2<!-- END fact:sensitizer_l_per_print --> L of working sensitizer per print, 0.1–0.4% is
**<!-- BEGIN fact:dichromate_g_lo -->2.2<!-- END fact:dichromate_g_lo -->–<!-- BEGIN fact:dichromate_g_hi -->8.8<!-- END fact:dichromate_g_hi --> g of ammonium dichromate per print**. All of it goes into the
print's Part A.

**Stock solution.** Ware offers a 20% w/v stock as an alternative to weighing the solid each time: 2 g made up
to 10 ml (New Cyanotype). At that strength the per-print dose is
**<!-- BEGIN fact:dichromate_stock_ml_lo -->11<!-- END fact:dichromate_stock_ml_lo -->–<!-- BEGIN fact:dichromate_stock_ml_hi -->44<!-- END fact:dichromate_stock_ml_hi --> ml of stock** (derived). Making one stock batch
replaces weighing powder for every print, so the powder is handled once per batch, not per print (§6.1).

**What happens to the chromium.** Light makes iron(II), and iron(II) reduces chromium(VI) to chromium(III)
within minutes. Light also drives the reduction directly, with oxalate or citrate. How much chromium leaves
the print as chromium(VI) and how much as chromium(III) has not been measured. At the tote pH, chromium(III)
precipitates into the sludge; any unreduced chromium(VI) stays dissolved
([Chemistry and Toxicology](chemistry-toxicology-report.md) §2.1, §3.3). The waste limits count chromium as the element in either state (§4).

**Shelf life.** Ware states that his sensitizer, with dichromate added, lasts five years at least (New
Cyanotype). The project's diluted Part A has not been tested for that, so the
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

1. **Dose.** <!-- BEGIN fact:dichromate_g_lo -->2.2<!-- END fact:dichromate_g_lo -->–<!-- BEGIN fact:dichromate_g_hi -->8.8<!-- END fact:dichromate_g_hi --> g of dichromate per print (§3). Chromium is 41.3% of
   (NH₄)₂Cr₂O₇ by mass, so each print carries **<!-- BEGIN fact:cr_g_lo -->0.91<!-- END fact:cr_g_lo -->–<!-- BEGIN fact:cr_g_hi -->3.63<!-- END fact:cr_g_hi --> g of chromium**.
2. **Where it goes.** The wash exists to remove the soluble, unexposed sensitizer, and dichromate is fully
   water-soluble, so the classification takes all of it into the wash water. Part of the chromium(VI) may be
   reduced to chromium(III) during exposure. That does not change the result: both limits count chromium as
   the element, whatever its oxidation state.
3. **Dilution.** Each print sends ~<!-- BEGIN fact:recovered_per_print_l -->83<!-- END fact:recovered_per_print_l --> L of water to the collection totes
   ([Water System Report §3](water-system-report.md)). Spread over all of it, the chromium is
   **<!-- BEGIN fact:cr_waste_mg_l_lo -->11<!-- END fact:cr_waste_mg_l_lo -->–<!-- BEGIN fact:cr_waste_mg_l_hi -->43.7<!-- END fact:cr_waste_mg_l_hi --> mg/L**. A single all-Blue print on its own
   (~<!-- BEGIN fact:first_print_recovered_l -->139<!-- END fact:first_print_recovered_l --> L recovered) reaches <!-- BEGIN fact:cr_first_print_mg_l -->6.5<!-- END fact:cr_first_print_mg_l --> mg/L. Evaporation, which
   would concentrate it further, is not credited.
4. **Limit.** That is **<!-- BEGIN fact:cr_limit_x_lo -->2.2<!-- END fact:cr_limit_x_lo -->–<!-- BEGIN fact:cr_limit_x_hi -->8.7<!-- END fact:cr_limit_x_hi -->× the 5 mg/L limit**: a federal D007 hazardous
   waste, and so a California hazardous waste too. For it to pass at the lowest dose, less than
   <!-- BEGIN fact:cr_washout_breakeven_pct -->45<!-- END fact:cr_washout_breakeven_pct -->% of the chromium would have to leave the print in the wash. No source supports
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

The controls below come from OSHA's chromium(VI) standard
([29 CFR 1910.1026](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)), NIOSH, the
New Jersey fact sheet and the supplier's safety data sheet, as summarized in [Chemistry and Toxicology](chemistry-toxicology-report.md) §5. OSHA's standard is
written as duties an employer owes employees. Whether it binds an artist working alone, or volunteers, is a
legal question its text does not answer (1910.1026(a)). It is used here as the reference for what controlling
chromium(VI) requires.

### 6.1 Weighing the powder

- Weigh only to make the stock solution (§3), with local exhaust ventilation
  ([Wako SDS](https://labchem-wako.fujifilm.com/sds/W01W0101-0306JGHEEN.pdf) §7).
- NIOSH and NJDOH call for a supplied-air respirator wherever the air may exceed 0.2 µg/m³
  ([NIOSH NPG](https://www.cdc.gov/niosh/npg/npgd0138.html);
  [NJDOH](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)). Weighing in a ventilated enclosure keeps
  the powder from the air in the first place.
- Clean up with wet methods or a HEPA vacuum, never dry sweeping or compressed air (1910.1026(j)(2); NJDOH).

### 6.2 Skin and eyes

- Gloves of nitrile, neoprene or natural rubber; NJDOH gives these more than 8 hours against dichromate
  solution. Chemical-resistant clothing (Tychem for solutions, Tyvek for the solid) (NJDOH p6).
- Goggles, plus a face shield for corrosive or toxic liquids (NJDOH).
- An eyewash and quick drench on hand (NIOSH NPG).
- Wash hands and face at the end of the work and before eating, drinking or using the toilet; no eating or
  drinking where skin contact with chromium(VI) can occur (1910.1026(i)(3), (i)(5)).
- The air limits do not cover skin contact: NJDOH warns of overexposure through the skin even below them.

### 6.3 Spray-wash mist — a precondition

The spray bar makes mist from water carrying an estimated <!-- BEGIN fact:cr_waste_mg_l_lo -->11<!-- END fact:cr_waste_mg_l_lo -->–<!-- BEGIN fact:cr_waste_mg_l_hi -->43.7<!-- END fact:cr_waste_mg_l_hi --> mg/L
chromium. No air measurement of this wash exists. **The Alternative Process is not run until one of these is
in place:**

- **Objective air data.** Personal breathing-zone sampling during a full dichromate wash
  (1910.1026(d)(2)(i)), showing the wash stays below 0.5 µg/m³ under all expected conditions
  (1910.1026(a)(4)). The NIOSH limit, 0.2 µg/m³, is lower still.
- **Respiratory protection.** Above NIOSH's limit, NIOSH specifies a supplied-air or self-contained
  respirator for the whole wash (NIOSH NPG).

### 6.4 Fabric and sensitization

- In the NIOSH case, sensitization came through gloves and from handling the finished fabric
  (HETA 81-171-880). Ware calls a dichromate bath "particularly inadvisable for prints on fabrics, which may
  come into contact with human skin" (*Cyanomicon* p110).
- Handle the wet and the dried print with gloves. Label the finished print as made with dichromate, so
  anyone who handles, frames or stitches it knows.
- NIOSH recommended washing treated fabrics in hot water and cleaning surfaces with hot soapy water. A board
  that tested positive was clean after 5 minutes under hot tap water (HETA 81-171-880). What a hot wash does to
  the cyanotype image has not been tested.

### 6.5 Oxidizer storage

- Keep the dry dichromate, the stock and the Part A bottle sealed, labeled, and away from wood, paper, fabric
  and other combustibles. It decomposes at 170°C and auto-ignites at 190–225°C (NJDOH p4).
- Keep the ABC extinguisher in place (Operating Manual §0.4).

### 6.6 Waste materials and clean-up

- Collect contaminated wipes, gloves, liners, spent cartridges and clean-out sludge in sealed, impermeable
  bags or containers (1910.1026(h)(2)(iii), (j)(3)(i)).
- Keep surfaces as free of chromium(VI) as practicable, and clean spills promptly (1910.1026(j)(1)). NJDOH:
  "DO NOT wash into sewer."
- How RCRA classifies the spent cartridges and sludge is not established ([Chemistry and Toxicology](chemistry-toxicology-report.md) §9). They are held for a
  hazardous-waste determination by the transporter or an accredited lab before disposal.

---

## 7. Procedure

Follow the [Operating Manual](operating-manual.md) throughout, with the changes below at the steps named. **Replaces**
means do this step instead of the manual's; **after** means add it after the manual's step.

### 7.1 Before the first Alternative Process print (once)

- [ ] AP.1 — Complete trials A1 and A2 (§8).
- [ ] AP.2 — Put the spray-mist control in place: objective air data or respiratory protection (§6.3).
- [ ] AP.3 — Obtain an EPA ID number (§4.3).
- [ ] AP.4 — Contract a licensed hazardous-waste transporter.
- [ ] AP.5 — Give it the waste profile (§4.4).
- [ ] AP.6 — Buy the dichromate and the added protection in §9.
- [ ] AP.7 — Set aside a sealed, labeled store for the dichromate, away from combustibles (§6.5).

### 7.2 Phase 0 — Stock solution (once per batch)

- [ ] AP.8 — Put on gloves, goggles, face shield and chemical-resistant clothing (§6.2).
- [ ] AP.9 — At the ventilated weighing station, weigh 20 g of ammonium dichromate per 100 ml of stock.
- [ ] AP.10 — Dissolve it in distilled water.
- [ ] AP.11 — Make it up to the final volume (20% w/v).
- [ ] AP.12 — Bottle it and label it **AMMONIUM DICHROMATE 20% — CARCINOGEN — OXIDIZER**.
- [ ] AP.13 — Wet-wipe the scale and bench.
- [ ] AP.14 — Seal the wipes and gloves in a bag (§6.6).

### 7.3 Phase 0 — Part A (Operating Manual §0.2)

- [ ] AP.15 — **Before 0.2.2:** put on gloves, goggles and face shield.
- [ ] AP.16 — **After 0.2.4:** measure <!-- BEGIN fact:dichromate_stock_ml_lo -->11<!-- END fact:dichromate_stock_ml_lo -->–<!-- BEGIN fact:dichromate_stock_ml_hi -->44<!-- END fact:dichromate_stock_ml_hi --> ml of stock per print (the A1 dose).
- [ ] AP.17 — Add it to the warm Part A jug.
- [ ] AP.18 — Stir until dissolved.
- [ ] AP.19 — **Replaces 0.2.7:** label the bottle **PART A — FERRIC AMMONIUM OXALATE + DICHROMATE — CARCINOGEN**.
- [ ] AP.20 — **After 0.2.7:** store it per §6.5.
- [ ] AP.21 — **After 0.4.17:** pack goggles, face shield, chemical-resistant clothing, spare gloves, an eyewash bottle, sealable waste bags and the spray-mist control (AP.2).

Part B (§0.3) is unchanged.

### 7.4 Phase 2 — Mixing and coating (Operating Manual §2.4–2.5)

- [ ] AP.22 — **Replaces 2.4.1:** put on gloves, goggles, face shield and chemical-resistant clothing.
- [ ] AP.23 — **After 2.5.8:** wet-wipe any drips on the chemistry prep shelf and walkway.
- [ ] AP.24 — Seal the wipes in a waste bag.

### 7.5 Phase 4 — Development (Operating Manual §4.1–4.3)

- [ ] AP.25 — **Replaces 4.1.3:** put on gloves and goggles (the unwashed print carries chromium(VI)).
- [ ] AP.26 — **Replaces 4.2.4:** set **3W-DV-02** to **Waste**.
- [ ] AP.27 — **Before 4.2.6:** put the spray-mist control in place (AP.2).
- [ ] AP.28 — **Replaces 4.2.13:** set **3W-DV-02** back to Brown for passes 2 and 3.
- [ ] AP.29 — **Replaces 4.3.16:** carry the muslin out wearing gloves.
- [ ] AP.30 — **After 4.3.17:** hang it where no one will brush against it.
- [ ] AP.31 — Once dry, label it as made with dichromate (§6.4).

The first print after a resupply (4.2.7) runs pass 1 on Blue; it still drains to Waste. In the valve matrix,
3W-DV-02 reads **Waste** for pass 1 and Brown for passes 2 and 3.

### 7.6 Phase 5 — Cleanup and disposal (Operating Manual §5)

- [ ] AP.32 — **After 5.1.5:** wet-wipe the roller trays, shelf and spray-bar handle.
- [ ] AP.33 — Seal the wipes, gloves and any spent liner in a waste bag (§6.6).
- [ ] AP.34 — Wash hands and face (§6.2).
- [ ] AP.35 — **Replaces 5.4.2:** book the hazardous-waste transporter for IBC-4, and for IBC-3 until A2 clears it (§4.4).
- [ ] AP.36 — **Replaces 5.4.3:** keep each manifest with the disposal record.
- [ ] AP.37 — **After 5.4.3:** log the hazardous kilograms each month; they set the generator category (§4.3).
- [ ] AP.38 — **Replaces TU.11:** book the hazardous-waste transporter (§4.4).
- [ ] AP.39 — **Replaces TU.23:** sign the manifest and keep a copy.

### 7.7 Maintenance (Operating Manual §10)

- [ ] AP.40 — **Filter replacement:** seal each spent cartridge in an impermeable bag and hold it for the hazardous-waste determination (§6.6).
- [ ] AP.41 — **Tote clean-outs:** collect the IBC-3 and IBC-4 residue in a closed container for the same determination; chromium(III) settles there (§3).
- [ ] AP.42 — Clean surfaces with wet methods or a HEPA vacuum only (§6.1).

### 7.8 Returning to the iron-only design

- [ ] AP.43 — Set **3W-DV-02** to Waste.
- [ ] AP.44 — Wash down the tray, spray bar, chemistry prep shelf and roller trays with hot water (§6.4).
- [ ] AP.45 — Drain the wash-down to IBC-4 with P-04.
- [ ] AP.46 — Replace the LDPE liner; seal the old one in a waste bag.
- [ ] AP.47 — Replace F-01, F-02 and F-03 per AP.40.
- [ ] AP.48 — Pump out IBC-4 and IBC-3 on the hazardous route (AP.35).
- [ ] AP.49 — Seal any leftover stock and dichromate Part A for the transporter.
- [ ] AP.50 — Resume the Operating Manual as written.

Replacing the cartridges keeps chromium held on the media out of the non-hazardous route. That is a
precaution: no source measures what the spent media release.

---

## 8. Trials

These run alongside the [Sensitizer Trials](sensitizer-trials.md), at the same bench scale: one wash floods
~<!-- BEGIN fact:wash_l_per_m2 -->6.2<!-- END fact:wash_l_per_m2 --> L per m² of image area, so 1 m² pieces washed in three baths of that volume give the
full-scale concentrations. Follow the T5 bench procedure there, with the dichromate dose recorded.

### A1 — Contrast level

**Goal:** map the contrast the dichromate gives on the production muslin.
- Vary the dichromate **0.1% / 0.2% / 0.4%** of the working volume on otherwise identical coats, at the T2 tier.
- Expose and develop a step wedge.
- **Output:** the contrast step per dose, and the dose used in production.

### A2 — Chromium split between washes

**Goal:** find how much chromium washes 2 and 3 carry, which decides whether Brown can leave the hazardous
route, and check the classification's assumption that all the dichromate washes out.
- **Sample:** one 1 m² piece coated at the **highest dose in use** (from A1). Bath 1 goes to IBC-4 in operation,
  so it is analyzed on its own. Baths 2 and 3 are analyzed **separately and as a proportional mix**, since that
  mix is what reaches Brown.
- **Analyses:** total chromium on the filtered water (federal D007 and California STLC, both 5 mg/L), plus
  chromium(VI). Filtering through a 0.6–0.8 µm glass-fiber filter is how a liquid waste with less than 0.5%
  solids is tested ([EPA Method 1311 §2.1](https://www.epa.gov/sites/default/files/2015-12/documents/1311.pdf)).
  A chromium(VI) wipe or bulk sample of the washed, dried piece shows what the finished print carries, as in
  HETA 81-171-880.
- **Pass (Brown non-hazardous):** the bath 2+3 mix is **below 5 mg/L with margin** (target ≤ 2.5 mg/L). In
  full-scale terms, washes 2–3 may carry at most ~<!-- BEGIN fact:brown_cr_max_g -->0.47<!-- END fact:brown_cr_max_g --> g of chromium per print (5 mg/L over the
  ~<!-- BEGIN fact:brown_in_l_per_print -->93<!-- END fact:brown_in_l_per_print --> L they send to Brown). That is <!-- BEGIN fact:brown_cr_max_pct_lo -->52<!-- END fact:brown_cr_max_pct_lo -->% of the chromium at a
  0.1% dose, but only <!-- BEGIN fact:brown_cr_max_pct_hi -->13<!-- END fact:brown_cr_max_pct_hi -->% at 0.4%.
- **Mass balance:** the chromium in baths 1–3 together, compared with the dichromate applied, gives the
  washout fraction. The D007 classification holds as long as more than <!-- BEGIN fact:cr_washout_breakeven_pct -->45<!-- END fact:cr_washout_breakeven_pct -->% washes out.
- **Confirmation:** after a run of dichromate prints, sample IBC-3 once for total chromium. Re-test if the dose
  or the wash sequence changes.
- **Output:** the Brown route under the Alternative Process, and the measured washout fraction.

**Sample handling** follows [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3), at a
California [ELAP](https://www.waterboards.ca.gov/drinking_water/certlic/labs/)-accredited lab:

| Analysis | Container | Preservation | Max hold |
|----------|-----------|--------------|----------|
| Total chromium | Plastic or glass | Nitric acid to pH < 2 (may be added at the lab, ≥ 24 h before analysis) | 6 months |
| Chromium(VI) | Plastic or glass | Cool ≤ 6 °C; ammonium sulfate buffer to pH 9.3–9.7 (EPA 218.6) | 28 days |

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

- [Mike Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) — dichromate dose, Part A addition, 20% stock, shelf life
- [Mike Ware — *Cyanomicon* (2020)](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf) — dichromate as preservative and contrast agent (pp222, 226); fabric warning (p110)
- [Chemistry and Toxicology](chemistry-toxicology-report.md) — the hazard basis: chromium chemistry, toxicology, exposure limits and task controls
- [NIOSH HETA 81-171-880 — Cyanotype printing in an artist's workshop](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf) — the fabric-cyanotype sensitization case
- [OSHA — 29 CFR 1910.1026, Chromium (VI)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026) — scope and objective-data exemption, monitoring, PPE, hygiene, housekeeping, waste containers
- [NIOSH Pocket Guide — Chromic acid and chromates](https://www.cdc.gov/niosh/npg/npgd0138.html) — REL 0.2 µg/m³, respirators, eyewash
- [NJDOH — Ammonium dichromate fact sheet](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf) — gloves, clothing, eye protection, fire and oxidizer hazards, clean-up
- [FUJIFILM Wako — Ammonium dichromate SDS](https://labchem-wako.fujifilm.com/sds/W01W0101-0306JGHEEN.pdf) — local exhaust ventilation
- [EPA — 40 CFR 261.24, Toxicity Characteristic](https://www.law.cornell.edu/cfr/text/40/261.24) — chromium (D007) 5.0 mg/L; a waste with under 0.5% solids is its own extract
- [California — 22 CCR 66261.24, Characteristic of Toxicity](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24) — STLC/TTLC for chromium(VI) and total chromium
- [EPA — 40 CFR 262.13, Generator category determination](https://www.law.cornell.edu/cfr/text/40/262.13) — monthly counting basis and exclusions
- [EPA — Categories of Hazardous Waste Generators](https://www.epa.gov/hwgenerators/categories-hazardous-waste-generators) — VSQG / SQG / LQG monthly thresholds
- [EPA — 40 CFR 262.232, Episodic generation](https://www.law.cornell.edu/cfr/text/40/262.232) — one planned event per year, 60 days to ship
- [EPA SW-846 Method 1311 (TCLP)](https://www.epa.gov/sites/default/files/2015-12/documents/1311.pdf) — §2.1: filtering a liquid waste under 0.5% solids
- [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3) — containers, preservation and holding times for chromium
- [California ELAP](https://www.waterboards.ca.gov/drinking_water/certlic/labs/) — environmental laboratory accreditation
