<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Wash-Water Classification

## 1. Purpose

The cyanotype wash water collected in the totes leaves the camera by a liquid-waste hauler or a
wastewater plant, so it has to be classified before it can be disposed of. This report gives the
classification and the rules it rests on. What the wash water contains is in the
[Water System Report §2](water-system-report.md); how each compound behaves and its toxicology are in
[Chemistry and Toxicology](chemistry-toxicology-report.md). Water from the Alternative Process
(dichromate) is classified separately, in [Alternative Process §4](alternative-process.md).

---

## 2. The Rules

A waste is hazardous if it shows any of the characteristics below. Ignitability does not apply: the
wash water is water with no alcohol or other flammable liquid.

| Characteristic | Rule | Hazardous if |
|----------------|------|--------------|
| Toxicity, federal | [40 CFR 261.24](https://www.law.cornell.edu/cfr/text/40/261.24) | Any of eight listed metals (or listed organic compounds) at or above its limit. A waste with less than 0.5% filterable solids is its own extract after filtering, so the filtered water is compared directly. |
| Toxicity, California | [22 CCR 66261.24](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24) | The federal list, plus soluble (STLC) and total (TTLC) limits for a longer list of metals, plus a fish-toxicity criterion: 96-hour LC50 below 500 mg/L. |
| Corrosivity | [40 CFR 261.22](https://www.law.cornell.edu/cfr/text/40/261.22) | Aqueous, with pH at or below 2 or at or above 12.5. |
| Reactivity | [40 CFR 261.23(a)(5)](https://www.law.cornell.edu/cfr/text/40/261.23) | A cyanide-bearing waste that, at pH between 2 and 12.5, can generate toxic gas in a quantity that presents a danger. |

---

## 3. Classification — Non-Hazardous, Confirmed by Test

| Characteristic | Result | Basis |
|----------------|--------|-------|
| Metals (federal and California lists) | Not present | The sensitizer is ferric ammonium oxalate and potassium ferricyanide ([Ware](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html)): iron, potassium, carbon, hydrogen, nitrogen and oxygen. None is a listed metal. |
| Fish toxicity (California) | Not settled by composition | Measured. |
| Corrosivity | Not expected | The Brown buffer is held at pH <!-- BEGIN fact:brown_ph_lo -->6.5<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi -->; filtered water outside that range goes to IBC-4 ([Water System Report §4.2](water-system-report.md)). Measured. |
| Reactivity (cyanide) | Not settled by composition | Ferricyanide is a tightly bound iron-cyanide complex, not free cyanide. It barely breaks down in the dark, and the totes are opaque ([Chemistry and Toxicology §3.1](chemistry-toxicology-report.md)). Measured. |

The collected water is classified **non-hazardous**: both totes go to a liquid-waste hauler or a
wastewater plant that accepts it. The criteria composition does not settle are measured once, by an
accredited lab, on the collected water in the totes after the built system has run and **before the
first deployment** ([Sensitizer Trials §4.5](sensitizer-trials.md), T5; [Operating Manual §5.4](operating-manual.md)).
A bench test on washed muslin can preview the result before the build.

The same lab report gives total and free cyanide and ammonia as nitrogen. Both go on the hauler's waste
profile: the collected water carries hundreds of mg/L of iron-bound cyanide and ammonium nitrogen
([Chemistry and Toxicology §2.3](chemistry-toxicology-report.md)).

A failure means the water is hazardous; the classification and the disposal route are then revised.

---

## 4. Source References

1. [EPA — 40 CFR 261.24, Toxicity Characteristic](https://www.law.cornell.edu/cfr/text/40/261.24) — the eight listed metals; a waste with under 0.5% solids is its own extract.
2. [EPA — 40 CFR 261.22, Corrosivity](https://www.law.cornell.edu/cfr/text/40/261.22) — aqueous waste at pH ≤ 2 or ≥ 12.5.
3. [EPA — 40 CFR 261.23, Reactivity](https://www.law.cornell.edu/cfr/text/40/261.23) — (a)(5): cyanide- or sulfide-bearing waste that can generate toxic gas at pH 2–12.5.
4. [California — 22 CCR 66261.24, Characteristic of Toxicity](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24) — STLC/TTLC metal limits; fish-toxicity criterion.
5. [Mike Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) — the sensitizer's compounds.
