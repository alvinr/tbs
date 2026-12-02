<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Sensitizer Trials — Cyanotype Coating Solution

## 1. Purpose

**Status: OPEN — trials required before the chemistry bulk order is finalized.**

The per-print cyanotype sensitizer recipe is **not yet pinned down**, and the unknowns
have a large effect on the chemistry budget and the number of prints a given order
yields. This page lists the trials needed to lock the [operating manual](operating-manual.md)
§0.2 / §0.3 / §2.4 recipe and the [master shopping list](master-shopping-list.md) /
[cost breakdown](project-cost-breakdown.md) quantities.

**All of these trials run before the container is built:** T1–T3 and T5 on the bench, and T4 in the
[TBS-002 proof-of-concept](mini-tbs/mini-tbs-poc.md) camera, modified to take muslin in place of its
watercolor paper (§4.4). They converge the recipe cheaply before
kilograms of chemistry are mixed. Checks that need the built container are operating steps, in the
[Operating Manual](operating-manual.md): the first-print test strip (§3.1) and the wash-water
confirmation before the first disposal (§5.4).

---

## 2. Why It Matters

The active image plane is **<!-- BEGIN fact:film_plane_width_mm -->4,389<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm --> mm = <!-- BEGIN fact:image_area_m2 -->9.19<!-- END fact:image_area_m2 --> m²** and is coated **two wet-on-wet
coats** ([Operating Manual §2.5](operating-manual.md)). The per-print chemistry therefore scales as
`coverage (ml/m²) × 2 coats × <!-- BEGIN fact:image_area_m2 -->9.19<!-- END fact:image_area_m2 --> m² × concentration`. Two of those terms are estimates:

- **Coverage (muslin absorption):** sourced at **~120 ml/m²/coat** for cotton
  ([AlternativePhotography / Ruth Brown](https://www.alternativephotography.com/cyanotypes-on-fabric-preparing-the-fabric/):
  medium cotton 140 ml/m of 114 cm = ~123 ml/m²; cross-checked against
  [Jacquard](https://www.dickblick.com/products/jacquard-cyanotype-sensitizer-set/):
  ~473 ml over ~50 8×10 fabric prints = ~183 ml/m²) — but **not yet measured on our
  actual pre-washed muslin.** Plausible range ~100–180 ml/m²/coat.
- **Concentration:** [Ware New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html)
  is **30 g ferric ammonium oxalate : 10 g potassium ferricyanide per 100 ml** — but that
  strength is for **rod-coated paper** (29 ml/m²). Applied at fabric volumes it over-deposits
  ~8× the paper chemistry density, so fabric work runs **Ware's 3:1 ratio at a diluted
  strength.** How dilute (and still give adequate Dmax) is the open question.

**Impact:** these two unknowns set the chemistry order size directly. For the 50-print run the
ferric ammonium oxalate order swings **~3× across the concentration tiers** (Lean ⅓-Ware → Rich full-Ware), and
coverage is still unmeasured on our muslin, so the real yield could sit further off still. The
per-tier masses and their cost band live in the [operating-manual §0.2 table](operating-manual.md)
and the [cost breakdown](project-cost-breakdown.md); the trials below pin which tier applies
before the bulk order commits.

---

## 3. Test Method

T2, T3 and T4 (and the dichromate contrast trial, [Alternative Process §8 A1](alternative-process.md))
measure the same two things on a coated test strip, read the same way.

### 3.1 Step-Tablet Exposure

1. Coat a muslin strip at least 50 × 200mm, pre-washed and coated as in production (T1 coverage, two
   wet-on-wet coats), and let it dry in the dark.
2. Lay the [step tablet](#appendix-a-test-materials) on the strip, emulsion side down, with an
   uncovered area of at least 25 × 25mm beside it, and hold both flat under clear glass.
3. Expose in full sun. Every strip in a comparison gets the same exposure, in the same session.
4. Wash in three baths of clean water, 5 minutes each with gentle agitation. That matches the three
   5-minute passes of production development ([Operating Manual §4.2](operating-manual.md)).
5. Dry in room light or shade, as production prints dry ([Operating Manual §4.3](operating-manual.md)),
   and read the strip no sooner than 30 minutes after it is touch-dry, once the final color has developed.
6. Label each strip on the back with tier, coat count and exposure time.

The tablet steps down 0.15 density per step, so the strip records the material's whole tonal range in
one exposure. The uncovered area gives the maximum density (Dmax).

### 3.2 Reading Density

Read every strip of a comparison with the same method.

- **Reflection densitometer (preferred, if one is available):** read the uncovered area and each
  step, using the red channel. The cyanotype image is blue, and absorbs red.
- **Flatbed scan (otherwise):**
  1. Scan the dry strips together with the [Q-13 gray scale](#appendix-a-test-materials) in one
     pass: 48-bit color, 600 dpi, all automatic correction and color management off.
  2. In an image editor, take the mean red-channel value of each gray-scale patch (20 patches,
     0.0 to 1.90 density in 0.10 steps). That pairs each red value with a known density.
  3. Take the mean red value of the uncovered area and of each strip step, and convert each to
     density by linear interpolation between the bracketing gray-scale patches.
  4. A value darker than the gray scale's 1.90 patch is recorded as "≥ 1.90".

### 3.3 Results Recorded

- **Dmax:** the density of the uncovered area.
- **Dmin:** the density of a step that reads the same as unexposed, washed muslin.
- **Separated steps:** the number of tablet steps reading between Dmax − 0.05 and Dmin + 0.05.
  More separated steps means more tonal separation.

---

## 4. Trials

### 4.1 T1 — Muslin Absorption / Coverage Rate
**Goal:** measure ml/m² per coat on the actual substrate.
- Pre-wash the production muslin twice (remove sizing, per [Chemistry Shopping List §4](chemistry-shopping-list.md)).
- Mount a **1 m² test piece.** Weigh the sensitizer container before and after a single
  controlled brush/roller coat; mass ÷ density (~1.05 g/ml) = ml applied.
- Repeat for the **second wet-on-wet coat** and record the combined ml/m².
- **Output:** confirmed coverage (used in place of the ~120 ml/m²/coat estimate).

### 4.2 T2 — Concentration vs Density (the Cost Driver)
**Goal:** find the **leanest** strength that still gives full shadow density, to avoid
wasting chemistry.
- Mix three strengths at Ware's fixed 3:1 ratio: **Lean ⅓-Ware (10 g ferric ammonium oxalate/100 ml),
  Standard ½-Ware (15 g/100 ml), Rich full-Ware (30 g/100 ml).**
- Coat a strip at each strength and expose all three together to the step tablet
  ([§3.1](#31-step-tablet-exposure)). Set the exposure once, on a first Standard strip: the time at
  which its uncovered area turns gray-bronze, the sign of full exposure.
- Read Dmax and the separated steps on each strip ([§3.2](#32-reading-density),
  [§3.3](#33-results-recorded)).
- **Pass:** the leanest tier whose Dmax is within **0.1** of the Rich tier's, with no fewer
  separated steps than the Rich tier.
- **Output:** the production concentration tier → fixes the per-print ferric ammonium oxalate and potassium ferricyanide.

### 4.3 T3 — Single vs Double Coat
**Goal:** confirm two wet-on-wet coats are needed (vs one) for even density on muslin.
- Coat one 1 m² piece with one coat and one with two wet-on-wet coats, at the chosen strength.
- Expose both uncovered in full sun at the T2 exposure, then wash and dry them as in [§3.1](#31-step-tablet-exposure).
- Read density at nine points on each piece (a 3 × 3 grid, 100mm in from the edges), as in
  [§3.2](#32-reading-density).
- **Pass:** a coat count whose nine readings span no more than **0.1**, with a mean Dmax within 0.1 of
  the T2 strip at that tier. Use one coat only if it passes.
- **Output:** confirm or revise the ×2 coat assumption (halves/doubles the per-print volume).

### 4.4 T4 — Exposure Calibration at the Locked Recipe
**Goal:** baseline exposure time in full sun once T1–T3 fix the recipe (feeds [Operating Manual §3.1](operating-manual.md)).

> **TBS-002 modified for this trial.** [TBS-002](mini-tbs/mini-tbs-poc.md) is built for watercolor
> paper. T4 uses it with the production muslin instead, because the trial calibrates the muslin. Only
> the substrate changes; the camera, pinhole and mounting are as built:
>
> - Cut pre-washed production muslin to the 10 × 14 in print size, in place of the paper
>   ([TBS-002 §9.8](mini-tbs/mini-tbs-poc.md)).
> - Pin it dry to the film-plane panel as the paper is pinned ([TBS-002 §9.3, §9.8](mini-tbs/mini-tbs-poc.md)).
>   Add pins along the edges as needed to hold the thinner fabric taut and flat.
> - Coat it in place at the locked recipe: the T2 tier, the T1 coverage and the T3 coat count. Do not
>   use TBS-002's paper recipe.
> - The camera exposes one piece per load, so each exposure time is a separate piece.

- Aim the camera at an even, sunlit subject.
- Expose a series of pieces in steps of 1.4× (half a stop), from half to twice the TBS-002 starting
  time ([TBS-002 §8](mini-tbs/mini-tbs-poc.md)): five pieces. Wash and dry them as in [§3.1](#31-step-tablet-exposure).
- Read the density of each piece, as in [§3.2](#32-reading-density). The TBS-002 baseline is the
  shortest time whose density is within 0.1 of the longest exposure's.
- Scale it to TBS-001 by the square of the f-number ratio: × (1087 / 576)² ≈ 3.6, for f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number -->
  against TBS-002's f/576. Cyanotype needs no reciprocity correction, so the scaling is direct
  ([TBS-002 §8](mini-tbs/mini-tbs-poc.md)).
- **Output:** the TBS-001 baseline exposure for [Operating Manual §3.1](operating-manual.md). The
  manual's test strip confirms it on the first print.

### 4.5 T5 — Wash-Water Check (One-Time)

[Wash-Water Classification](wash-water-classification.md) classifies the collected wash water as
non-hazardous. Part of that rests on a one-time measurement. It runs first as a **bench test alongside
T1**, on a 1 m² muslin piece, so the disposal route is known before the container is built. A
one-time confirmation on the real totes, before the first disposal, is an operating step
([Operating Manual §5.4](operating-manual.md)).

The work here is making the wash water and getting samples of it to an accredited lab. The lab runs
the analyses; this project reads the lab report against the pass criteria.

**Goal:** confirm the wash water is not hazardous under the criteria the classification
(§3 there) does not settle from composition alone.

#### 4.5.1 Bench Procedure

One full-plane wash floods ~<!-- BEGIN fact:wash_l_per_m2 -->6.2<!-- END fact:wash_l_per_m2 --> L per m² of image
area. Coating a 1 m² piece at the production coverage and washing it in three successive baths of
that volume gives wash water at the **same concentrations as full scale**, so the bench results
compare directly against the limits.

1. Coat a 1 m² piece of pre-washed production muslin at the T1 coverage (two wet-on-wet coats)
   and let it dry. Use the T2 tier in use.
2. Expose the piece to full sun for the baseline exposure time, uncovered. A full exposure is the
   realistic case: it converts sensitizer to image.
3. Wash in **three separate baths** of ~<!-- BEGIN fact:wash_l_per_m2 -->6.2<!-- END fact:wash_l_per_m2 --> L each, 5 minutes each, with
   gentle agitation, in clean polyethylene tubs. Keep each bath's water separate.
4. Record the bath volumes and the sensitizer mass applied (weighed, as in T1).

#### 4.5.2 Collecting and Shipping the Samples

1. **Before the bench run:** choose a lab accredited by California's
   [Environmental Laboratory Accreditation Program](https://www.waterboards.ca.gov/drinking_water/certlic/labs/)
   (ELAP) for all four analyses in §4.5.3. Ask for the sample volume each analysis needs and order its
   sample kit: bottles with any preservative already added, a cooler, and a chain-of-custody form. The fish
   bioassay needs the most volume; if the three baths don't cover the total, scale the coated area up.
2. **Book the shipment** so the samples reach the lab within the shortest hold time in the table
   below, and on a day the lab receives samples.
3. **Make the composite:** stir each bath, then pour the same volume from each into one clean
   polyethylene container (the baths are the same volume, so equal parts is "in proportion"). This
   mixture is the collected water (both totes, before any recycling).
4. **Fill the lab's bottles** from the composite, one set per analysis, to the fill line, and cap them.
   Wear nitrile gloves; the cyanide bottles hold sodium hydroxide.
5. **Label** each bottle with the sample ID, date and time, and analysis, and fill in the
   chain-of-custody form: the analyses in §4.5.3, and a note that the sample contains potassium
   ferricyanide, a complexed cyanide and an oxidizer.
6. **Pack** the bottles upright in the cooler with ice packs, so they stay at or below 6 °C, with the
   chain-of-custody form in a sealed bag inside. Ship overnight.

Containers, preservation and holding times follow [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3):

| Analysis | Container | Preservation | Max hold |
|----------|-----------|--------------|----------|
| Metals | Plastic or glass | Nitric acid to pH < 2 (may be added at the lab, ≥ 24 h before analysis) | 6 months |
| Cyanide, total and free | Plastic or glass | Cool ≤ 6 °C; NaOH to pH > 10; reducing agent if an oxidizer is present | 14 days |
| Fish bioassay | Per the lab | Cool, unpreserved | Per the lab |

#### 4.5.3 Lab Analyses and Pass Criteria

- **Analyses the lab runs:**
  - **96-hour acute fish bioassay**, California criterion: hazardous if LC50 < 500 mg/L
    ([22 CCR 66261.24(a)(6)](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24)).
    The method is the Department of Fish and Game's *Static Acute Bioassay Procedures for Hazardous
    Waste Samples* (1988), incorporated by reference in
    [22 CCR 66260.11](https://www.law.cornell.edu/regulations/california/22-CCR-66260.11).
  - **Total and free cyanide.** Tell the lab the matrix contains potassium ferricyanide: it is a
    complexed cyanide, and an oxidizer.
  - **Title 22 metals panel** (STLC metals) on the filtered sample, which covers anything picked up
    from the tray or water supply. Filtering through a 0.6–0.8 µm glass-fiber filter is how a liquid
    waste with less than 0.5% solids is tested
    ([EPA Method 1311 §2.1](https://www.epa.gov/sites/default/files/2015-12/documents/1311.pdf)).
  - **pH**, for the corrosivity characteristic.
- **Pass, read from the lab report:** LC50 ≥ 500 mg/L, no listed metal at or above its STLC, and pH between 2 and 12.5. The
  cyanide result goes on the waste profile.
- **Output:** the non-hazardous classification on record for the liquid-waste hauler or wastewater
  plant. A failure means the water is hazardous; the classification and the disposal route are then revised.

---

## 5. Acceptance and Sign-Off

A tier is "locked" when T2 passes (Dmax within 0.1 of the Rich tier, no lost steps) on the production muslin, T3 confirms the
coat count, and T1 fixes the coverage. On sign-off, cascade the numbers into
[Operating Manual](operating-manual.md) §0.2/§0.3/§2.4, the [Master Shopping List](master-shopping-list.md) and the
[Cost Breakdown](project-cost-breakdown.md), and
mark this page **CLOSED** with the chosen values recorded.

The wash-water check closes separately, on the T5 bench lab result. Its result goes into the [Wash-Water Classification](wash-water-classification.md) report
and the manual's disposal steps ([Operating Manual §5.4](operating-manual.md)).

---

## 6. Source References

1. [AlternativePhotography — Cyanotypes on Fabric: Preparing the Fabric (Ruth Brown)](https://www.alternativephotography.com/cyanotypes-on-fabric-preparing-the-fabric/) — fabric coverage rate (~123 ml/m² on medium cotton).
2. [Jacquard Cyanotype Sensitizer Set (Dick Blick)](https://www.dickblick.com/products/jacquard-cyanotype-sensitizer-set/) — coverage cross-check (~183 ml/m² over ~50 8×10 fabric prints).
3. [Mike Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) — ferric ammonium oxalate sensitizer chemistry and the 3:1 ratio.
4. [California — 22 CCR 66261.24, Characteristic of Toxicity](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24) — STLC limits and the 96-hour LC50 < 500 mg/L fish-toxicity criterion (T5).
5. [California — 22 CCR 66260.11, References](https://www.law.cornell.edu/regulations/california/22-CCR-66260.11) — incorporates the Department of Fish and Game *Static Acute Bioassay Procedures for Hazardous Waste Samples* (1988).
6. [EPA SW-846 Method 1311 (TCLP)](https://www.epa.gov/sites/default/files/2015-12/documents/1311.pdf) — §2.1: a waste under 0.5% solids, filtered through a 0.6–0.8 µm glass-fiber filter, is its own extract.
7. [40 CFR 136.3 Table II](https://www.law.cornell.edu/cfr/text/40/136.3) — containers, preservation and holding times for metals and cyanide.
8. [California ELAP](https://www.waterboards.ca.gov/drinking_water/certlic/labs/) — the state's environmental laboratory accreditation program.
9. [Stouffer — Transmission Step Tablets](http://www.stouffer.net/TransPage.htm) — T2115: 21 steps, 0.15 density per step, Dmax 3.05, ½ × 5 in.
10. [Kodak — Color Separation Guides and Gray Scales](https://www.kodak.com/en/motion/page/color-separation-guides-and-gray-scales) — Q-13: 20 steps in 0.10 density increments, 0.0 to 1.90.

---

## Appendix A. Test Materials

| Item | Specification | Qty | Used in |
|------|---------------|-----|---------|
| Step tablet, [Stouffer T2115](http://www.stouffer.net/TransPage.htm) | 21-step transmission, 0.15 density per step to 3.05, ½ × 5 in | 1 | T2, T3, Alternative Process A1 |
| Reflection gray scale, [Kodak/Tiffen Q-13](https://www.kodak.com/en/motion/page/color-separation-guides-and-gray-scales) | 20 steps, 0.10 density per step, 0.0–1.90 | 1 | Flatbed reading ([§3.2](#32-reading-density)) |
| Reflection densitometer | Red-channel reading | — | Borrowed if available; not purchased |
| Flatbed scanner | 48-bit color, 600 dpi, corrections off | — | Assumed available; not purchased |
| Clear glass sheet | ≥ 100 × 250mm (picture-frame glass), to hold the tablet flat | 1 | On hand; not purchased |

The tablet and gray scale are in the [Master Shopping List](master-shopping-list.md?system=print-tools)
(print-tools), with their prices.
