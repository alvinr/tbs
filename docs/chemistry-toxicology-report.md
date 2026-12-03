<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Chemistry and Toxicology

## 1. Purpose

This report covers every compound the process uses: what it is, how it changes from the bottle to the hauled
waste, and how toxic each form is. No compound in the design's chemistry is classified as a carcinogen (§4).
The report also covers ammonium dichromate, the one carcinogen it documents. It belongs to the
[Alternative Process](alternative-process.md) (added contrast), which the design leaves out, and every
section on it is marked **Alternative Process only**. Each finding is sourced from a toxicological profile, regulation,
safety data sheet or peer-reviewed paper (§10). Values computed here from sourced figures and the project's own
masses are marked **derived**. Points no fetched source supports are listed in §9 rather than filled in.

The regulatory classification of the collected wash water is in
[Wash-Water Classification](wash-water-classification.md). The steps an operator takes are in the
[Operating Manual](operating-manual.md). This report is the hazard basis both of them draw on, and the Alternative Process draws on it too.

| Compound | Where it is used | Form handled |
|---|---|---|
| Ferric ammonium oxalate | Sensitizer Part A | Powder; warm solution |
| Potassium ferricyanide | Sensitizer Part B | Powder; solution |
| Ammonium dichromate | **Alternative Process only**: contrast additive; not used in the design | Powder; solution |
| Ferric ammonium citrate | Fallback for Part A (Herschel formula) | Powder; solution |
| Citric acid | pH correction of the Brown tote | Powder; 10 g/L solution |
| Acetic acid (vinegar, ~5%) | Soaking the spray nozzles | Solution |
| Prussian blue, ferrocyanide, oxalate, free cyanide; chromium(III) (Alternative Process only) | Formed in the process | In the print, the wash water, the sludge and the filters |
| Copper, zinc | Released by the KDF-55 filter stage | In the recycled water |

---

## 2. Process Chemistry

### 2.1 Light Exposure

Light reduces the iron(III) oxalate to iron(II), and the oxalate it gives up leaves as carbon dioxide
([Ware, *Cyanomicon* p78](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)):

> light + 2Fe³⁺ + C₂O₄²⁻ → 2Fe²⁺ + 2CO₂

This is the ferrioxalate actinometer reaction. Its quantum yield is 1.25–0.9 from 250 to 500nm
([IUPAC 2004, entry L31](https://kgroup.du.edu/resources/IUPAC-Actinometers04.pdf)), largely independent of pH
([Cyanomicon p335](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). In the coated layer the ferricyanide absorbs much of the light, so the useful band is near-UV
and violet, 320–410nm (p331).

The iron(II) reacts with ferricyanide to form Prussian blue, iron(III) hexacyanoferrate(II), the image pigment
(p80). With a long exposure and excess iron(III), some Prussian blue is reduced further to colorless Prussian
white, which re-oxidizes to blue in air (pp80–81, 341–342). The pinhole exposures are long, so this applies here.

**Dichromate (Alternative Process only).** Ware adds ammonium dichromate to the **Part A** iron(III) oxalate solution, before the
ferricyanide ([Ware, New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html); [Cyanomicon p222](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). It is a strong oxidizer that stops impurities forming Prussian blue in the stored sensitizer, which
gives a shelf life of years, and it raises the contrast (p226). Dissolved iron(II) reduces chromium(VI) to
chromium(III) at 3 Fe(II) per Cr(VI) in under 5 minutes, even in the presence of oxygen
([Palmer & Puls, EPA 1994](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils), p3).
Any iron(II) the light makes is therefore a reductant for the dichromate. Light also drives the reduction of
chromium(VI) by iron(III) with oxalate or citrate ([Tzou et al. 2003](https://pubmed.ncbi.nlm.nih.gov/14674529/);
[Marinho et al. 2016](https://repositorio-aberto.up.pt/handle/10216/106023)). How much chromium leaves the
print as chromium(VI) and how much as chromium(III) has not been measured. The waste limits count chromium as
the element in either state ([Alternative Process §4.1](alternative-process.md)).

### 2.2 Wash water

Washing removes the unexposed sensitizer until no yellow stain remains ([Cyanomicon p229](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). The wash water
therefore carries:

- unexposed ferric ammonium oxalate and potassium ferricyanide;
- the reaction products: free oxalate, ferrocyanide, and ammonium and potassium ions (pp334, 339–340);
- suspended Prussian blue, which accumulates in the baths (p229);
- under the Alternative Process only, chromium(VI) and chromium(III);
- citrate, from the pH correction.

Prussian blue degrades at pH 7 and above ([Doveri et al. 2023](https://pubmed.ncbi.nlm.nih.gov/37257303/)), and
alkaline or hard water degrades the image ([Ware](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html)).
This is why the Brown buffer is held at pH <!-- BEGIN fact:brown_ph_lo -->6<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> ([Water System Report §2.2](water-system-report.md)).

### 2.3 Mass balance per print (derived)

The masses are the project's sensitizer tiers ([Operating Manual §0.2–0.3](operating-manual.md)). The fractions
come from the molecular formulas:

- nitrogen is 9.82% and oxalate 61.7% of (NH₄)₃[Fe(C₂O₄)₃]·3H₂O;
- cyanide is 47.4% of K₃[Fe(CN)₆];
- chromium is 41.3% of (NH₄)₂Cr₂O₇ (Alternative Process only).

Each concentration assumes the whole load leaves the print and is spread over the
~<!-- BEGIN fact:recovered_per_print_l -->83<!-- END fact:recovered_per_print_l --> L recovered per print. That
makes them **upper bounds**: some iron and cyanide stays in the image, and some oxalate leaves as CO₂.

<!-- BEGIN costing:ct-mass-balance -->
| Per print | Lean | Standard (default) | Rich |
|---|---|---|---|
| Ferric ammonium oxalate | 222 g | 334 g | 668 g |
| Potassium ferricyanide | 74 g | 112 g | 222 g |
| Ammonium nitrogen → in the recovered water | 22 g → 263 mg/L | 33 g → 395 mg/L | 66 g → 790 mg/L |
| Oxalate → in the recovered water | 137 g → 1.6 g/L | 206 g → 2.5 g/L | 412 g → 5.0 g/L |
| Complexed (iron-bound) cyanide → in the recovered water | 35 g → 423 mg/L | 53 g → 640 mg/L | 105 g → 1,268 mg/L |
| Chromium (Alternative Process only) → in the recovered water | [Alternative Process §4](alternative-process.md) | | |
<!-- END costing:ct-mass-balance -->

Three comparisons put these figures in scale:

- **Ammonia.** The ammonium nitrogen is far above EPA's freshwater ammonia criteria of 17 mg/L acute and
  1.9 mg/L chronic, both at pH 7 ([EPA 2013](https://www.epa.gov/wqc/aquatic-life-criteria-ammonia)). The
  criteria apply to surface waters, not to a sewer, but the collected water must never reach a storm drain or
  the ground.
- **Cyanide in drinking water.** The complexed cyanide is bound to iron and is not free cyanide. Freeing about
  0.03% of the standard tier's 640 mg/L would reach the 0.2 mg/L drinking-water limit for free cyanide
  ([40 CFR 141.62](https://www.law.cornell.edu/cfr/text/40/141.62)).
- **Cyanide tests.** A laboratory "total cyanide" test counts the iron-bound cyanide; an "available cyanide"
  test does not ([EPA Method OIA-1677-09 §17.2](https://19january2021snapshot.epa.gov/sites/static/files/2015-08/documents/method_oia-1677-09_2010.pdf)).

---

## 3. Transformations in Storage and Treatment

### 3.1 Iron cyanides: light releases free cyanide

Iron-cyanide complexes barely dissociate in the dark but break down in light, releasing free cyanide:

- Ultraviolet light photolyzes ferrocyanide to free cyanide at a rate independent of pH from 4 to 12, and set
  mainly by light intensity ([Kuhn & Young 2005](https://pubmed.ncbi.nlm.nih.gov/16018892/)).
- In sunlit mine drainage, "environmentally significant concentrations of free cyanide were produced in a matter
  of minutes" ([Johnson et al., USGS 2002](https://pubmed.ncbi.nlm.nih.gov/11918005/)). EPA and ATSDR describe
  the same release in clear water exposed to light
  ([EPA 440/5-84-028](https://webarchive.library.unt.edu/eot2008/20090509151412/http://epa.gov/waterscience/criteria/library/ambientwqc/cyanide85.pdf);
  [ATSDR cyanide profile §6.3.2.2](https://www.atsdr.cdc.gov/toxprofiles/tp8-c6.pdf)).
- Visible blue and white light also degrade ferricyanide ([Murton et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11837904/)).
- In the dark, above pH 5, the complexes decompose "only very slowly, if at all". Ordinary tungsten or
  fluorescent light, and a lower pH, "greatly accelerated" it (Kruse & Thibault 1973, as summarized in
  [EFSA 2018 §3.1.5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7009536/)).

Below pH 7, more than 99% of free cyanide is volatile hydrogen cyanide ([ATSDR §6.3.2.2](https://www.atsdr.cdc.gov/toxprofiles/tp8-c6.pdf)). So whatever free cyanide
forms in water at the project's pH can leave as a gas.

What this means for the system:

- **Wash tray.** It is the one place where wash water carrying iron cyanides is lit, and only by the
  container's own lighting, never sunlight: the first wash, which carries most of the dissolved sensitizer,
  runs under the red safelight, and the later washes under the white LEDs
  ([Operating Manual §4.2](operating-manual.md)). The white LEDs give off almost no ultraviolet, the band the
  sunlight findings above rest on. No source gives a rate for visible light over a wash of a few minutes, so
  the tray is where free cyanide could form and hydrogen cyanide could escape, not where it is shown to.
- **Totes.** They are opaque, which keeps the stored water in the dark regime, so little free cyanide forms
  in storage. They are not sealed: each breathes through a pressure/vacuum vent that pushes headspace air out
  into the container as the tote fills ([Plumbing Report §3.1](plumbing-report.md)). Whatever hydrogen cyanide
  does form in a tote can leave that way. No source measures it.
- **Citric acid.** Dosing lowers the pH, and lower pH speeds decomposition. No data was found for citric acid at
  the dosing strength (§9).

**Hydrogen cyanide in the air.** Ware reports a perceptible hydrogen cyanide odor only from exposing
ferricyanide on its own for hours. He states that cyanotype with ferric ammonium oxalate or citrate releases no
significant amount during exposure and processing ([Cyanomicon pp83, 256](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). That is an expert judgment without a
cited measurement. No source measures hydrogen cyanide in the air over a cyanotype wash.

### 3.2 Prussian blue

Prussian blue is insoluble and is not absorbed when swallowed
([Radiogardase label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2008/021626s007lbl.pdf)). It releases
about 20 µg of cyanide per gram at pH 5–7, rising to 135 µg/g at pH 1, over 24 hours at 37°C
([Yang et al. 2007](https://pubmed.ncbi.nlm.nih.gov/17924254/);
[Mohammad et al. 2015](https://pubmed.ncbi.nlm.nih.gov/25608705/)). It is unstable at pH 7 and above ([Doveri
2023](https://pubmed.ncbi.nlm.nih.gov/37257303/)), and it dissolves in oxalic acid, re-forming in light
([PubChem 2724251](https://pubchem.ncbi.nlm.nih.gov/compound/2724251)). Heated to around 200°C it gives off
hydrogen cyanide and cyanogen ([Cyanomicon p109](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).

### 3.3 Chromium (Alternative Process only)

- **Speciation.** At the tote pH, chromium(VI) is the monomer HCrO₄⁻/CrO₄²⁻, which crosses over at pH 6.51.
  Dichromate becomes significant only above 1 mM, and the project's 11–44 mg/L is 0.2–0.8 mM ([Palmer & Puls p2](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils)).
- **Reduction.** Iron(II) reduces chromium(VI) quickly (§2.1); the reduction stays near complete from pH 3
  to 9 ([Chen et al. 2015](https://pubmed.ncbi.nlm.nih.gov/26114267/)). Organic reductants such as cotton,
  oxalate and citrate are slow at neutral pH: "many weeks may be required" ([Palmer & Puls pp3–4](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils)).
- **Precipitation.** Between pH 5 and 12, chromium(III) precipitates as Cr(OH)₃ or the mixed
  iron-chromium hydroxide, and the dissolved chromium(III) stays below 0.05 mg/L ([Palmer & Puls p2](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils)). The
  clean-out sludge is therefore expected to hold chromium(III) solids. Any unreduced chromium(VI) stays
  dissolved in the water.
- **No re-oxidation.** Only dissolved oxygen and manganese dioxide are known to re-oxidize chromium(III).
  Oxygen does so negligibly, even at pH 12.5 over 24 days ([Palmer & Puls p4](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils)), and no manganese dioxide is in
  the circuit.
- **Light.** Rate studies of chromium(VI) "must exclude light to prevent photoreduction" ([Palmer & Puls p9](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils)). In
  the dark tote, light-driven reduction stops.

### 3.4 Oxalate, citrate and ammonium

- **Iron citrate photochemistry.** Iron(III) citrate and oxalate complexes photoreact "on time scales of
  minutes in sunlight". They form iron(II), superoxide, hydrogen peroxide and hydroxyl radicals
  ([Faust & Zepp 1993](https://www.osti.gov/biblio/5220020)). Citric acid dosed into a tote that holds
  dissolved iron(III) therefore makes a light-sensitive mixture; the opaque tote keeps it dark.
- **Ammonium.** The pKa of ammonium is 9.25 ([PubChem 222](https://pubchem.ncbi.nlm.nih.gov/compound/222)). At
  pH <!-- BEGIN fact:brown_ph_lo -->6<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi -->, the Brown buffer range, only 0.06–1.75% is free ammonia (derived), so the Brown tote gives off negligible
  ammonia. The fraction rises steeply above pH 8; water above the buffer range goes to IBC-4, whose headspace vents into the container through its breather as it fills.

### 3.5 Filter train

| Stage | Effect on the process chemistry | Evidence |
|---|---|---|
| F-01, 5µm sediment | Captures Prussian blue particles | [Water System Report §2.4](water-system-report.md) |
| F-02, KDF-55 (copper-zinc) | Its makers claim "heavy metals" removal; no study of chromium(VI) or iron-cyanide behavior exists. Its rated pH range is 6.5–8.5, and part of the Brown buffer target of pH <!-- BEGIN fact:brown_ph_lo -->6<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> lies below it | [Kymera technical bulletin](https://kdf.kymerainternational.com/hubfs/Kymera_KDF_POE_TechnicalBulletin.pdf); [Water Technology 2014](https://www.watertechonline.com/process-medium) |
| F-03, activated carbon | Adsorbs chromium(VI) and reduces it to chromium(III), at about 17–22 mg Cr per gram, with capacity falling at pH 7 as Cr₂O₃ coats the carbon. Granular carbon removed 50–86% of the cyanide from ferrocyanide solutions at pH 6 | [Fang et al. 2021](https://pubmed.ncbi.nlm.nih.gov/34810313/); [Fisher & Vreugdenhil 2022](https://pubmed.ncbi.nlm.nih.gov/36555811/); [Dash et al. 2008](https://pubmed.ncbi.nlm.nih.gov/17706348/) |

The spent carbon and the sediment cartridge therefore carry iron cyanides. Under the Alternative Process they
also carry chromium, mostly chromium(III) ([Alternative Process §5](alternative-process.md)).

---

## 4. Toxicology Profiles

| Compound | Classification | Key effects | Limits |
|---|---|---|---|
| **Ammonium dichromate** (chromium(VI); Alternative Process only) | Danger. H272, H301, H312, H314, H317, H330, H334, H340, H350, H360FD, H372, H410 ([EU CLP via PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/24600)). IARC Group 1, NTP known, ACGIH A1 ([Wako SDS](https://labchem-wako.fujifilm.com/sds/W01W0101-0306JGHEEN.pdf)) | Lung cancer by inhalation; skin and respiratory sensitizer; chrome ulcers; nasal septum perforation; kidney and liver damage; reproductive toxicant. Oral LD50 48 mg/kg (rat) | OSHA PEL 5 µg/m³, action level 2.5 µg/m³ ([29 CFR 1910.1026](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026); [Cal/OSHA 5206](https://www.dir.ca.gov/title8/5206.html)). NIOSH REL 0.2 µg/m³ ([NPG](https://www.cdc.gov/niosh/npg/npgd0138.html)) |
| **Chromium(III)** (Alternative Process only) | Much less toxic; an essential nutrient ([ATSDR](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=61&toxid=17)) | Few of the chromium(VI) effects | OSHA PEL 0.5 mg/m³ ([ATSDR §1.9](https://www.atsdr.cdc.gov/toxprofiles/tp7-c1.pdf)) |
| **Potassium ferricyanide** | Warning. H319, H411, EUH032: "contact with acids liberates very toxic gas" ([Fisher SDS](https://deca.upc.edu/en/laboratories/latem/security/reactius-quimics/potassium-hexacyanoferrate-iii-fisher-scientific.pdf)) | Eye irritant; low toxicity unless heated or strongly acidified. Oral LD50 2,970 mg/kg (mouse) | Cyanide OELs 1–5 mg/m³ applied in EU SDSs |
| **Potassium ferrocyanide** | Aquatic hazard only (H411/H412) ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/9605257)) | Kidney is the target organ; LD50 1,600–3,200 mg/kg (rat) ([EFSA 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC7009536/)) | ADI 0.03 mg/kg/day as ferrocyanide |
| **Prussian blue** | Most notifiers: not classified ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/2724251)) | Not absorbed orally; constipation ([FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2008/021626s007lbl.pdf)) | None found |
| **Hydrogen cyanide** (formed) | Highly toxic gas; asphyxiant | CNS, heart, thyroid, blood | OSHA PEL 10 ppm; NIOSH short-term limit 4.7 ppm; IDLH 50 ppm ([NPG](https://www.cdc.gov/niosh/npg/npgd0333.html)). Free cyanide in drinking water 0.2 mg/L; in fresh water 5.2 µg/L (4-day average) and 22 µg/L (1-hour) ([EPA 1984](https://webarchive.library.unt.edu/eot2008/20090509151412/http://epa.gov/waterscience/criteria/library/ambientwqc/cyanide85.pdf)) |
| **Ferric ammonium oxalate** | Warning. H302, H312 ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/26580)); H315, H319, H335 ([Wako SDS](https://labchem-wako.fujifilm.com/sds/W01W0109-0082JGHEEN.pdf)) | Oxalate: calcium oxalate in the kidney, hypocalcemia; irritant | As oxalic acid, below |
| **Oxalic acid / oxalate** | Corrosive | Kidney injury; as little as 5 g swallowed has killed ([Dassanayake 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3527234/)); chronic skin contact with its solutions has caused finger gangrene ([HSDB](https://pubchem.ncbi.nlm.nih.gov/source/hsdb/1100)) | OSHA PEL 1 mg/m³; NIOSH 1 mg/m³, short-term limit 2 mg/m³ ([NPG](https://www.cdc.gov/niosh/npg/npgd0474.html)) |
| **Ferric ammonium citrate** | H315, H319 ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/118984355)); GRAS ([21 CFR 184.1296](https://www.law.cornell.edu/cfr/text/21/184.1296)) | Low | None |
| **Citric acid** | H319 ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/311)); GRAS ([21 CFR 184.1033](https://www.law.cornell.edu/cfr/text/21/184.1033)) | Eye irritant | None |
| **Acetic acid, 5%** | Below the EU skin and eye concentration limits (≥10%) for acetic acid ([Carl Roth SDS 7332](https://teaching.ch.ntu.edu.tw/gclab/eng/wp-content/uploads/sds-64-19-7.pdf), specific concentration limits); one supplier labels it H314 ([Alliance Chemical](https://docs.alliancechemical.com/sds/5-acetic-acid-food-grade)) | Eye and skin irritant; releases chlorine with bleach | None |
| **Copper, zinc** (from KDF) | — | Gastrointestinal upset at high intake ([ATSDR copper](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=205&toxid=37), [zinc](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=301&toxid=54)) | Secondary drinking-water standards: zinc 5 mg/L, copper 1.0 mg/L ([EPA](https://www.epa.gov/sdwa/secondary-drinking-water-standards-guidance-nuisance-chemicals)); copper action level 1.3 mg/L ([EPA](https://www.epa.gov/dwreginfo/lead-and-copper-rule)) |

### 4.1 Chromium(VI): the controlling hazard of the Alternative Process

Chromium(VI) is the only carcinogen this report covers, and the only compound whose exposure limits are measured
in micrograms. It enters the process only with the [Alternative Process](alternative-process.md). None of the
design's compounds in the table above carries a carcinogenicity classification.

- **Classification.** IARC, NTP and EPA all class chromium(VI) compounds as human carcinogens
  ([ATSDR](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=61&toxid=17)). EPA's 2024 IRIS assessment
  classes them "carcinogenic to humans" by inhalation and "likely" carcinogenic by mouth, by a mutagenic mode of
  action. It sets an inhalation unit risk of 0.018 per µg/m³ and an oral reference dose of
  9×10⁻⁴ mg/kg-day ([EPA IRIS](https://iris.epa.gov/ChemicalLanding/&substance_nmbr=144)).
- **California.** Chromium(VI) is on the Proposition 65 list for cancer and for reproductive harm. The safe-harbor
  levels are 0.001 µg/day inhaled ([27 CCR 25705](https://www.law.cornell.edu/regulations/california/27-CCR-25705))
  and 8.2 µg/day by mouth ([27 CCR 25805](https://www.law.cornell.edu/regulations/california/27-CCR-25805);
  [OEHHA](https://www.p65warnings.ca.gov/sites/default/files/downloads/factsheets/chromium6_fact_sheet.pdf)).
  California's drinking-water limit for chromium(VI) has been 10 µg/L since 2024-10-01
  ([State Water Board](https://www.waterboards.ca.gov/drinking_water/certlic/drinkingwater/Chromium6.html)).
- **Sensitization.** Sensitization dermatitis is the most common form of chromium toxicity. Once someone is
  sensitized, very low later exposure brings the rash back
  ([NJDOH fact sheet](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf);
  [NIOSH HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf)).
- **Skin contact.** The air limits do not cover skin contact. NJDOH: "When skin contact also occurs, you may be
  overexposed, even though air levels are less than the limits listed above." Bathing volunteers in 22 mg/L
  chromium(VI) for 3 hours produced no measurable systemic uptake
  ([Corbett et al. 1997](https://pubmed.ncbi.nlm.nih.gov/9185011/)). The sensitizer itself, at 0.1–0.4%, is
  50–200× that concentration.
- **Oxidizer.** Ammonium dichromate burns violently in contact with finely divided organics such as paper and
  wood. It decomposes at 170°C, auto-ignites at 190–225°C, and its containers may explode in a fire ([NJDOH p4](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)).
  The container's plywood and the muslin are both such fuels.

**Cyanotype on fabric.** NIOSH's evaluation of an artist printing cyanotype on quilt fabric with a dichromate
bath describes this workflow closely
([HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf);
[Lucas 1992](https://hero.epa.gov/hero/index.cfm/reference/details/reference_id/1237280)):

- The artist wore rubber gloves throughout and still became sensitized.
- Symptoms returned 18 months after she stopped, whenever she hand-stitched the treated fabric.
- The air and fabric samples were below detection, but the bench, the exposure boards and the vent ductwork still
  tested positive for chromium(VI).
- NIOSH recommended stopping the dichromate.

Ware calls a dichromate bath "particularly inadvisable for prints on fabrics, which may come into contact with
human skin" ([Cyanomicon p110](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).

### 4.2 Iron cyanides and oxalate

The intact iron cyanides are of low toxicity. The ferricyanide complex does not break down to cyanide when
swallowed ([Fisher SDS §10](https://deca.upc.edu/en/laboratories/latem/security/reactius-quimics/potassium-hexacyanoferrate-iii-fisher-scientific.pdf)), and intact ferricyanide is roughly four orders of magnitude less acutely toxic to
fish than free cyanide ([Fisher SDS §12](https://deca.upc.edu/en/laboratories/latem/security/reactius-quimics/potassium-hexacyanoferrate-iii-fisher-scientific.pdf); [EPA 1984](https://webarchive.library.unt.edu/eot2008/20090509151412/http://epa.gov/waterscience/criteria/library/ambientwqc/cyanide85.pdf)). The hazard is the free cyanide that light, heat or strong acid
releases (§3.1).

Oxalate is the main toxic concern of the design's chemistry. It is a kidney toxicant if swallowed, and an irritant
on the skin. The concentrated sensitizer holds well over a lethal oral dose of oxalate per print, while the
diluted wash water does not (§2.3; [Cyanomicon pp250, 255](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)).

---

## 5. Exposure by Task

| Task | Compounds | Route | What the sources require |
|---|---|---|---|
| Weighing dichromate powder (Alternative Process only) | Chromium(VI) dust | Inhalation, skin | Local exhaust ventilation ([Wako SDS §7](https://labchem-wako.fujifilm.com/sds/W01W0101-0306JGHEEN.pdf)). NIOSH and [NJDOH](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf) call for supplied-air respirators above 0.2 µg/m³. Handling the powder can be avoided by keeping a stock solution (Ware: 20% w/v) |
| Weighing other powders | Oxalate, ferricyanide, citric acid dusts | Inhalation, eyes | Avoid making dust; eye protection (ICSC via [PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/26250); [Wako SDS](https://labchem-wako.fujifilm.com/sds/W01W0109-0082JGHEEN.pdf)) |
| Mixing and coating with roller and brush | Sensitizer solution | Skin, eyes (splash) | Ware's minimum: safety glasses, a smock and gloves ([Cyanomicon p248](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). Alternative Process: nitrile, neoprene or natural rubber gloves give more than 8 hours against dichromate solution ([NJDOH p6](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)); goggles, plus a face shield for corrosives ([NJDOH](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)) |
| Exposure | CO₂; possible hydrogen cyanide | Inhalation | None measured; Ware judges it insignificant for oxalate cyanotype (§3.1) |
| Spray-bar wash | Wash water as droplets and mist | Inhalation, skin, eyes | No exposure limit applies to the design's wash water. Alternative Process: OSHA's chromium(VI) standard covers "dusts, fumes, or mists", and exempts an activity only with objective data showing below 0.5 µg/m³ ([1910.1026(a)(4)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)). No such data exists for this wash |
| Tote sampling, dosing, pump-out | Wash water | Skin, eyes | Gloves and eye protection; eyewash on hand ([NIOSH NPG](https://www.cdc.gov/niosh/npg/)) |
| Filter changes, clean-out sludge | Iron cyanides; chromium-laden carbon and sediment (Alternative Process only) | Skin; dust when dry | Alternative Process: sealed, impermeable bags or containers for chromium(VI) waste and contaminated PPE ([1910.1026(h)(2)(iii), (j)(3)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)); wet methods or a HEPA vacuum, never dry sweeping ([1910.1026(j)(2)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026); [NJDOH](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf)) |
| Handling finished fabric prints (Alternative Process only) | Residual chromium | Skin | Sensitization from stitching treated fabric ([HETA 81-171-880](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf)) |
| Nozzle soak | Acetic acid; iron-cyanide residue | Skin, eyes | Gloves and goggles; never with bleach ([Alliance SDS](https://docs.alliancechemical.com/sds/5-acetic-acid-food-grade)) |

For the Alternative Process, OSHA's standard is written as duties an employer owes employees. Whether it binds an artist working alone, or
volunteers, is a legal question the text does not answer ([1910.1026(a)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026)). It remains the reference for what
controls chromium(VI) requires.

---

## 6. Findings That Affect the Project

1. **No carcinogen in the design.** None of the design's compounds carries a carcinogenicity classification
   (§4). Chromium(VI) is the one carcinogen documented here, and it enters only with the
   [Alternative Process](alternative-process.md). Its findings (where the dichromate goes, the chromium(VI)
   spray mist, sensitization through the finished fabric, chromium-bearing filters and sludge) are carried in
   that report.
2. **Light is what frees cyanide.** The opaque totes are a chemical control as well as a convenience; their breathers are the one path by which gas formed in storage reaches the container air.
   Free cyanide forms where the wash water sees light (the wash tray), and leaves as hydrogen cyanide at the
   project's pH.
3. **The collected water carries hundreds of mg/L of iron-bound cyanide and ammonium nitrogen** (§2.3). Both
   belong on the hauler's waste profile. The one-time wash-water check on the tote sample before the first deployment
   ([Sensitizer Trials](sensitizer-trials.md) T5, [Operating Manual §5.4](operating-manual.md)) reports total and free
   cyanide and ammonia as nitrogen.
4. **KDF-55 runs below its rated pH.** The Brown buffer target of pH <!-- BEGIN fact:brown_ph_lo -->6<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> overlaps the bottom of KDF-55's rated range,
   and no data covers its copper and zinc release at that pH.
5. **Spent filters and sludge carry iron cyanides** (§3.5).

---

## 7. Hazards Not Present

- **Ammonia gas from the Brown tote:** negligible at pH <!-- BEGIN fact:brown_ph_lo -->6<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> (§3.4).
- **Chromium(III) re-oxidizing to chromium(VI) in storage (Alternative Process):** no oxidant in the circuit is known to do it (§3.3).
- **Free cyanide from swallowed ferricyanide:** the complex does not break down ([Fisher SDS §10](https://deca.upc.edu/en/laboratories/latem/security/reactius-quimics/potassium-hexacyanoferrate-iii-fisher-scientific.pdf)).

---

## 8. Scope

The muslin, PVC and tote plastics are outside this report. No source was found on dust from dried sensitizer on
fabric.

---

## 9. Not Verified

These points have no fetched source and are not relied on above:

- the IARC Monograph 100C chapter text (the IARC site refuses automated access; Group 1 is confirmed through
  ATSDR and the SDS), and IARC's group for chromium(III);
- the decomposition equation for ammonium dichromate;
- the kinetics in Hug et al. 1997, Buerge & Hug 1997 and Fendorf & Li 1996, and the sunlight photolysis rates for
  iron cyanides in Rader et al. 1993 and Meeussen et al. 1992 (publisher-blocked);
- how KDF-55 behaves with chromium(VI) and with iron cyanides, and how much copper and zinc it releases at
  pH 6–6.5;
- whether activated carbon catalyzes cyanide release;
- hydrogen cyanide release from ferricyanide with citric acid at 10 g/L;
- how much hydrogen cyanide and ammonia the tote breathers release into the container air;
- glove-maker permeation data for dichromate solutions;
- the particle size of Prussian blue in the wash water;
- wastewater-plant acceptance limits for iron cyanides;
- how RCRA classifies the spent cartridges and sludge;
- an LD50 for ferric ammonium oxalate.

---

## 10. Source References

**Chromium (Alternative Process)**
- [OSHA — 29 CFR 1910.1026, Chromium (VI)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026) — PEL, action level, PPE, hygiene, waste containers
- [Cal/OSHA — 8 CCR 5206](https://www.dir.ca.gov/title8/5206.html) — California chromium(VI) standard
- [NIOSH Pocket Guide — Chromic acid and chromates](https://www.cdc.gov/niosh/npg/npgd0138.html) — REL 0.2 µg/m³, symptoms, respirators
- [PubChem 24600 — Ammonium dichromate](https://pubchem.ncbi.nlm.nih.gov/compound/24600) — EU CLP harmonized classification
- [FUJIFILM Wako — Ammonium dichromate SDS](https://labchem-wako.fujifilm.com/sds/W01W0101-0306JGHEEN.pdf) — GHS categories, LD50, ACGIH TLV
- [NJDOH — Ammonium dichromate fact sheet](https://nj.gov/health/eoh/rtkweb/documents/fs/0097.pdf) — gloves, fire and oxidizer hazards, clean-up
- [ATSDR — Chromium Public Health Statement](https://www.atsdr.cdc.gov/toxprofiles/tp7-c1.pdf) and [ToxFAQs](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=61&toxid=17) — health effects, chromium(III) contrast
- [EPA IRIS — Hexavalent chromium (2024)](https://iris.epa.gov/ChemicalLanding/&substance_nmbr=144) — cancer descriptors, unit risk, RfD
- [California State Water Board — Chromium-6](https://www.waterboards.ca.gov/drinking_water/certlic/drinkingwater/Chromium6.html) — 10 µg/L MCL
- [OEHHA — Chromium (hexavalent) fact sheet](https://www.p65warnings.ca.gov/sites/default/files/downloads/factsheets/chromium6_fact_sheet.pdf); [27 CCR 25705](https://www.law.cornell.edu/regulations/california/27-CCR-25705); [27 CCR 25805](https://www.law.cornell.edu/regulations/california/27-CCR-25805) — Proposition 65 listing and safe harbors
- [Palmer & Puls, EPA/540/5-94/505](https://www.epa.gov/remedytech/natural-attenuation-hexavalent-chromium-groundwater-and-soils) — speciation, Fe(II) reduction, precipitation, re-oxidation
- [Chen et al. 2015, Water Sci Technol](https://pubmed.ncbi.nlm.nih.gov/26114267/) — Fe(II) reduction vs pH
- [Tzou et al. 2003, J Environ Qual](https://pubmed.ncbi.nlm.nih.gov/14674529/) — light-catalyzed chromium(VI) reduction
- [Marinho et al. 2016, Appl Catal B](https://repositorio-aberto.up.pt/handle/10216/106023) — Fe(III)/citrate solar reduction of chromium(VI)
- [Fang et al. 2021, Water Sci Technol](https://pubmed.ncbi.nlm.nih.gov/34810313/); [Fisher & Vreugdenhil 2022, Int J Mol Sci](https://pubmed.ncbi.nlm.nih.gov/36555811/) — activated carbon and chromium(VI)
- [Corbett et al. 1997, J Expo Anal Environ Epidemiol](https://pubmed.ncbi.nlm.nih.gov/9185011/) — dermal uptake at 22 mg/L
- [NIOSH HETA 81-171-880 — Cyanotype printing in an artist's workshop](https://www.cdc.gov/niosh/hhe/reports/pdfs/81-171-880.pdf); [Lucas 1992](https://hero.epa.gov/hero/index.cfm/reference/details/reference_id/1237280) — the fabric-cyanotype sensitization case

**Iron cyanides**
- [Fisher Scientific — Potassium ferricyanide SDS](https://deca.upc.edu/en/laboratories/latem/security/reactius-quimics/potassium-hexacyanoferrate-iii-fisher-scientific.pdf) — classification, EUH032, LD50, aquatic toxicity
- [PubChem 26250](https://pubchem.ncbi.nlm.nih.gov/compound/26250), [9605257](https://pubchem.ncbi.nlm.nih.gov/compound/9605257), [2724251](https://pubchem.ncbi.nlm.nih.gov/compound/2724251) — ferricyanide, ferrocyanide, Prussian blue
- [Kuhn & Young 2005, Chemosphere](https://pubmed.ncbi.nlm.nih.gov/16018892/) — UV photolysis of ferrocyanide
- [Johnson et al. 2002, Environ Sci Technol](https://pubmed.ncbi.nlm.nih.gov/11918005/) — sunlight release in minutes
- [Murton et al. 2025, Dalton Trans](https://pmc.ncbi.nlm.nih.gov/articles/PMC11837904/) — visible-light degradation of ferricyanide
- [ATSDR — Cyanide, Chapter 6](https://www.atsdr.cdc.gov/toxprofiles/tp8-c6.pdf) — photodissociation, HCN fraction vs pH
- [EPA 440/5-84-028 — Ambient Water Quality Criteria for Cyanide](https://webarchive.library.unt.edu/eot2008/20090509151412/http://epa.gov/waterscience/criteria/library/ambientwqc/cyanide85.pdf) — aquatic criteria, free vs total cyanide
- [EFSA 2018 — Ferrocyanides re-evaluation](https://pmc.ncbi.nlm.nih.gov/articles/PMC7009536/) — dark stability, ferrocyanide toxicology
- [FDA — Radiogardase label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2008/021626s007lbl.pdf); [Yang et al. 2007](https://pubmed.ncbi.nlm.nih.gov/17924254/); [Mohammad et al. 2015](https://pubmed.ncbi.nlm.nih.gov/25608705/); [Doveri et al. 2023](https://pubmed.ncbi.nlm.nih.gov/37257303/) — Prussian blue
- [NIOSH Pocket Guide — Hydrogen cyanide](https://www.cdc.gov/niosh/npg/npgd0333.html) — PEL, REL, IDLH
- [40 CFR 141.62](https://www.law.cornell.edu/cfr/text/40/141.62) — free cyanide MCL
- [EPA Method OIA-1677-09](https://19january2021snapshot.epa.gov/sites/static/files/2015-08/documents/method_oia-1677-09_2010.pdf) — available cyanide excludes iron cyanides
- [Dash et al. 2008, J Hazard Mater](https://pubmed.ncbi.nlm.nih.gov/17706348/) — activated carbon and ferrocyanide

**Oxalate, citrate and the rest**
- [Ware — The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) and [*Cyanomicon* (2020)](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf) — recipe, photochemistry, safety and disposal notes
- [IUPAC 2004 — Chemical actinometry](https://kgroup.du.edu/resources/IUPAC-Actinometers04.pdf) — ferrioxalate quantum yield
- [Faust & Zepp 1993](https://www.osti.gov/biblio/5220020) — iron(III) polycarboxylate photochemistry
- [PubChem 26580](https://pubchem.ncbi.nlm.nih.gov/compound/26580); [FUJIFILM Wako — Ammonium iron(III) oxalate SDS](https://labchem-wako.fujifilm.com/sds/W01W0109-0082JGHEEN.pdf); [NOAA CAMEO](https://cameochemicals.noaa.gov/chemical/3463) — ferric ammonium oxalate
- [NIOSH Pocket Guide — Oxalic acid](https://www.cdc.gov/niosh/npg/npgd0474.html); [Dassanayake & Gnanathasan 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3527234/); [HSDB — Oxalic acid](https://pubchem.ncbi.nlm.nih.gov/source/hsdb/1100) — oxalate toxicology
- [PubChem 222 — Ammonia](https://pubchem.ncbi.nlm.nih.gov/compound/222); [EPA — Aquatic life criteria for ammonia](https://www.epa.gov/wqc/aquatic-life-criteria-ammonia)
- [PubChem 118984355](https://pubchem.ncbi.nlm.nih.gov/compound/118984355); [21 CFR 184.1296](https://www.law.cornell.edu/cfr/text/21/184.1296) — ferric ammonium citrate
- [PubChem 311](https://pubchem.ncbi.nlm.nih.gov/compound/311); [21 CFR 184.1033](https://www.law.cornell.edu/cfr/text/21/184.1033) — citric acid
- [Alliance Chemical — 5% acetic acid SDS](https://docs.alliancechemical.com/sds/5-acetic-acid-food-grade) — vinegar
- [Carl Roth — Acetic acid SDS, art. 7332](https://teaching.ch.ntu.edu.tw/gclab/eng/wp-content/uploads/sds-64-19-7.pdf) — EU specific concentration limits for skin and eye classification
- [Kymera — KDF 55/85 technical bulletin](https://kdf.kymerainternational.com/hubfs/Kymera_KDF_POE_TechnicalBulletin.pdf); [Water Technology 2014](https://www.watertechonline.com/process-medium) — KDF-55
- [EPA — Secondary drinking water standards](https://www.epa.gov/sdwa/secondary-drinking-water-standards-guidance-nuisance-chemicals); [EPA — Lead and Copper Rule](https://www.epa.gov/dwreginfo/lead-and-copper-rule); ATSDR ToxFAQs [copper](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=205&toxid=37), [zinc](https://wwwn.cdc.gov/TSP/ToxFAQs/ToxFAQsDetails.aspx?faqid=301&toxid=54)
