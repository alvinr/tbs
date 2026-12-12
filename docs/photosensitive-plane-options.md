<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Photosensitive Options

---

## 1. Purpose and Summary

The materials that could form TBS-001's image, compared on the properties that decide the choice: speed,
spectral response, chemistry, handling and mounting. **Cyanotype (Mike Ware's New Cyanotype) on muslin is the
selected process** (§12). Per-print costs of the alternatives are in [Process Comparison](process-comparison.md);
the cyanotype procurement is the [Chemistry Shopping List](chemistry-shopping-list.md); coating, loading and
development are the [Operating Manual](operating-manual.md).

**Image:** <!-- BEGIN fact:film_plane_width_mm -->4,046<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,862<!-- END fact:film_plane_height_mm -->mm (<!-- BEGIN fact:film_plane_width_ftin -->13'3"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'1"<!-- END fact:film_plane_height_ftin -->), ~<!-- BEGIN fact:image_area_sqft -->81<!-- END fact:image_area_sqft --> sq ft (<!-- BEGIN fact:image_area_m2 -->7.53<!-- END fact:image_area_m2 --> m²), at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> (f = <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm, pinhole Ø <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm).

### 1.1 The Speed Problem

At f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> the Sunny-16 rule gives 46 seconds for ISO 100 film in full sun; every material scales from
that by its speed. The spread is enormous — **3,200:1 from the slowest (ISO 0.25) to the fastest practical
option (ISO 800 orthochromatic X-ray film)** — so the choice is first a decision about how long the subject
must hold still and the camera stay steady.

| Process | ISO equiv. | Exposure at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->, full sun | Basis |
|---|---|---|---|
| Gum bichromate (potassium dichromate) | **~0.25–0.5** | 2.6–5.1 hr | Calculated — lower bound |
| Cyanotype (Herschel) | **~1–2** | 38–77 min | Calculated — lower bound |
| **Cyanotype (Ware New Cyanotype) ★ selected** | **~2–4** | **~30–45 min** | Field baseline; no reciprocity failure |
| Salt print | **~1–3** | 26–77 min | Calculated — lower bound |
| Van Dyke Brown | **~2–6** | 13–38 min | Calculated — lower bound |
| Ilford Multigrade RC paper | **~6** | ~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min | Corrected (p = 0.85) |
| Liquid Light emulsion | **~6–12** | 18–41 min | Corrected (p = 0.85) |
| X-ray film (blue-sensitive) | **~50–200** | 40 sec–3 min | Corrected (p = 0.85) |
| X-ray film (orthochromatic) | **~200–800** | 8–40 sec | Corrected (p = 0.85) |
| Panchromatic sheet film | **~100–400** | 18 sec–2 min | Corrected (p = 0.85) |

*Calculated = Sunny-16 scaled by ISO. Developed-out silver-halide materials are corrected for reciprocity
failure (Schwarzschild, p = 0.85; [Pinhole Optics §8](pinhole-optics-report.md)). Iron and printing-out
processes have no published long-exposure exponent and are shown uncorrected — real times run longer, as
the Ware cyanotype's field baseline does against its calculated 19–38 min.*

### 1.2 Spectral Response — the Portrait Problem

None of the affordable processes record red. The historic processes (cyanotype, gum, salt, Van Dyke) see only
UV and blue: warm skin tones record darker than expected and green foliage goes near-black. Silver-gelatin
paper and orthochromatic film add green, which gives skin more natural represenation; only panchromatic film covers
the full visible spectrum (§2).

### 1.3 Recommendations

| Goal | Process | Reason |
|---|---|---|
| **TBS-001 selected process** | Cyanotype (Ware) | ~<!-- BEGIN costing:s73-pp-std -->$31<!-- END costing:s73-pp-std -->/print (Standard ½-Ware; <!-- BEGIN costing:s73-pp-range -->$24–53<!-- END costing:s73-pp-range --> by tier); ~30–45 min at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->; water development only — no silver, no fixer, no darkroom; archival; no reciprocity failure |
| **Best tonal rendering short of film** | Ilford Multigrade RC paper | ISO 6; blue + green sensitive; ~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min; seamed from four roll strips |
| **Shortest exposure** | Orthochromatic X-ray film | ISO 200–800; well under a minute; ~65 cut sheets to tile |
| **Most distinctive artifact** | Liquid Light on wood or cement board | Substrate texture shows through the image |
| **Ruled out at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->** | Gum bichromate | ISO 0.25–0.5 — hours-long exposures |

---

## 2. Process Comparison

| Process | Sees | Skin rendering | Darkroom / light | Home-made chemistry | Permanence | Development |
|---|---|---|---|---|---|---|
| **Cyanotype ★** | UV, short blue | Flat, dark | No darkroom; subdued light | Yes | Excellent (archival) | Water wash only |
| Gum bichromate | UV, short blue | Flat; warm pigment helps | No darkroom; subdued light | Yes | Good (pigment-dependent) | Water wash only |
| Salt print | UV, blue | Notably dark | Subdued light / red safelight | Yes | Moderate (gold toning for archival) | Printing-out; thiosulfate fix |
| Van Dyke Brown | UV, blue | Flat; better mid-tones | Subdued light / red safelight | Yes | Good | Water + thiosulfate fix |
| Ilford RC paper (rolls) | Blue, green | **Best short of film** | Red/amber safelight | No — commercial | Excellent | Developer / stop / fixer |
| Liquid Light | UV, blue (little green) | Graphic, high contrast | Red/amber safelight | Partly | Excellent | Developer / stop / fixer |
| X-ray film | Blue (+ green, ortho) | Pallid (blue); natural mid-tones (ortho) | Deep-red safelight | No | Excellent | Film developer + rapid fixer |
| Sheet film (panchromatic) | Full visible | Full fidelity | Total darkness | No | Excellent | B&W or C-41 / E-6 |

Per-print costs: cyanotype ~<!-- BEGIN costing:s73-pp-std -->$31<!-- END costing:s73-pp-std -->; the alternatives are costed over a 50-print run in
[Process Comparison](process-comparison.md).

### 2.1 Ranking for Outdoor Portraits

Sunlight is broadband: a material that cannot see red renders warm skin, red objects and autumn foliage dark, and
one that cannot see green compresses the mid-tones.

**By tonal fidelity:** panchromatic film → Ilford RC paper ≈ orthochromatic X-ray film → Van Dyke Brown → salt
print → Liquid Light → cyanotype → gum bichromate.

**By operability at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> (shorter is more reliable):** orthochromatic X-ray film → blue-sensitive X-ray film →
Liquid Light / Ilford RC → **cyanotype (Ware) ★** → Van Dyke Brown → salt print → Herschel cyanotype → gum
bichromate. (The iron and printing-out processes' calculated times are lower bounds, so they sit below the
measured cyanotype baseline.)

---

## 3. Cyanotype

**Darkroom for processing:** no. **Home-made chemistry:** yes.

### 3.1 Background

Invented by Sir John Herschel in 1842; used by Anna Atkins for the first photographically illustrated book
(1843). The iron-based chemistry contains no silver, needs no darkroom for processing, and develops in plain
water.

**Source:** [Herschel, J.F.W., "On the Action of the Rays of the Solar Spectrum on Vegetable Colors,"](https://doi.org/10.1098/rstl.1842.0013)
*Philosophical Transactions of the Royal Society of London*, 1842; Getty Conservation Institute,
[*Atlas of Analytical Signatures of Photographic Processes — Cyanotype*](https://www.getty.edu/publications-reports/item/2K7KZT), 2013.

### 3.2 Chemistry

**Mike Ware New Cyanotype (selected):** Part A ferric ammonium oxalate, Part B potassium ferricyanide — an
iron-only sensitizer with no carcinogenic additive ([Chemistry and Toxicology](chemistry-toxicology-report.md)).
Mixed immediately before coating, applied in subdued light, dried, exposed; developed in plain water, no fixer.
Speed ~ISO 2–4. Formula and quantities: [Chemistry Shopping List §2](chemistry-shopping-list.md); mixing:
[Operating Manual §0.2–0.3](operating-manual.md).

**Traditional Herschel (fallback):** ferric ammonium citrate (green) and potassium ferricyanide; simpler to
prepare, about half the speed (~ISO 1–2) ([Chemistry Shopping List §5](chemistry-shopping-list.md)).

**Source:** [Ware, M., *Cyanotype: The History, Science and Art of Photographic Printing in Prussian Blue*](https://openlibrary.org/search?q=Ware+Cyanotype+Prussian+Blue),
Science Museum, 1999; [New Cyanotype process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html).

### 3.3 Coverage on Muslin

About **120 ml/m² per coat** (sources range 100–180; [Sensitizer Trials T1](sensitizer-trials.md) measures it on
the project's pre-washed muslin). Double-coated for density, that is ~2.2 L of mixed sensitizer per <!-- BEGIN fact:image_area_m2 -->7.53<!-- END fact:image_area_m2 --> m²
print — fabric takes up several times what rod-coated paper does.

### 3.4 Substrate

**Unbleached cotton muslin** — it takes the sensitizer evenly, is cheap at bulk-roll scale, and is the substrate
The Great Picture used at far larger scale. Pre-washed to remove sizing. Alternatives: pre-washed cotton canvas
(heavier, more stable), heavyweight watercolor paper (seams at this size), Japanese tissue on a backing (fine
tonal range, fragile). Specification: [Chemistry Shopping List §4](chemistry-shopping-list.md).

### 3.5 Spectral Response and Rendering

**Sees:** UV (300–400nm) and short blue (400–450nm); the iron sensitizer falls to near zero by 500nm.
**Blind to:** green, yellow, orange, red. **Safelight:** yellow-green or red. **Speed:** ~ISO 2–4 (Ware),
~1–2 (Herschel) — strongly UV-dependent: haze, low sun or high latitude lengthen the exposure. Direct sun
supplies the UV, and the process's no-reciprocity response makes it the **most compatible process** with this
camera's exposure times.

| Subject | Rendered tone |
|---|---|
| Blue sky | Very bright — prone to overexposure |
| Green foliage | Very dark — near black |
| Warm skin | Dark to mid-gray; flat |
| Red objects | Black |
| Yellow / orange | Near-black |

**Portraits:** the warm content of skin does not register, so faces render flat and slightly mask-like — the look
of Anna Atkins-era cyanotypes. Blue sky overexposes; overcast or open shade gives even UV across the face.
**Contrast:** short scale — strong blues and clean whites, limited mid-tone separation. **Color:** Prussian blue
only; tannin toning gives warm olive-black. **Wet handling:** over-agitation in development can lift sensitizer
from poorly prepared fabric.

**Source:** [Ware, M., *Cyanotype*](https://openlibrary.org/search?q=Ware+Cyanotype+Prussian+Blue), 1999, Ch. 3 (spectral sensitivity); ISO figures: Ware (1999) and
[Renner, E., *Pinhole Photography*](https://openlibrary.org/search?q=Renner+Pinhole+Photography), 4th ed., 2009.

---

<!-- brochure:skip -->

## 4. Gum Bichromate

**Darkroom for processing:** no. **Home-made chemistry:** yes.

A pictorialist process (1850s–1890s): dichromate hardens gum arabic in proportion to UV exposure, and the
unexposed gum washes away, carrying any watercolor pigment — so the image can be any hue.

**Source:** [Crawford, W., *The Keepers of Light: A History and Working Guide to Early Photographic Processes*](https://openlibrary.org/search?q=Crawford+Keepers+of+Light),
Morgan & Morgan, 1979, pp. 143–167.

**Chemistry:** 15 g ammonium or potassium dichromate in 100 ml water (sensitizer); gum arabic syrup (binder);
watercolor pigment at 1–3%; combined before coating; developed in a warm-water wash, no fixer. Dichromate is a
carcinogen ([Alternative Process](alternative-process.md) covers what using it would require).

**Considerations:** low contrast — a strong image needs 4–8 registered coats, each dried, recoated and
re-exposed; at 14 ft, registration between coats is an engineering problem. Speed ~ISO 0.25–0.5 (ammonium
dichromate ~2–3× faster).


**Speed and spectral response:** sees UV and short blue; blind to green and longer. At f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> the calculated
exposure is 2.6–5.1 hr — longer once the light changes over a day. **Not viable in-camera at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->.** A pinhole for
f/292 (~8mm, with a much larger blur) would bring ISO 0.5 to ~11 minutes calculated; gum suits contact printing
from a negative made on a faster material.

| Subject | Rendered tone |
|---|---|
| Blue sky | Very bright — prone to overexposure |
| Green foliage | Very dark — near black |
| Warm skin | Dark to mid-gray; flat |
| Red objects | Black |
| Yellow / orange | Near-black |

**Rendering:** blue sky bright, foliage dark, warm skin flat — but the image color is the chosen pigment, so a warm
pigment restores warmth the exposure did not record. Low contrast per coat; 4–6 registered coats for a strong image.

**Source (speed):** [Crawford (1979)](https://openlibrary.org/search?q=Crawford+Keepers+of+Light); [alternativephotography.com](https://www.alternativephotography.com).

---

## 5. Salt Print

**Darkroom:** for sensitizing and loading. **Home-made chemistry:** yes.

Talbot's process (1834–1840), the first negative–positive photography. **Two baths:** 2% sodium chloride, then
10–15% silver nitrate brushed on in subdued light, forming silver chloride in the fiber. A **printing-out**
process — the image appears during exposure, with no developer. Fixed in 20–25% sodium thiosulfate and washed
30 minutes; gold toning before fixing improves permanence and cools the tone.

**Silver at this scale:** brushed at the muslin coverage (§3.3), one coat takes ~1.1 L of 12% silver nitrate —
~132 g, the process's cost driver. Silver nitrate stains skin and surfaces black: nitrile gloves and
ventilation are required.

**Substrate:** heavy cotton rag paper or unsized cotton/linen. Salting can be done in daylight; sensitizing and
loading are done in subdued light or under a red safelight.

**Source:** [Schaaf, L.J., *Out of the Shadows: Herschel, Talbot and the Invention of Photography*](https://openlibrary.org/search?q=Schaaf+Out+of+the+Shadows),
Yale University Press, 1992; [Reilly, J.M., *The Albumen and Salted Paper Book*](https://openlibrary.org/search?q=Reilly+Albumen+and+Salted+Paper),
Light Impressions, 1980.


**Speed and spectral response:** sees UV and blue to ~480nm (silver chloride's absorption edge); blind to green
and longer. ~ISO 1–3 — slow because, printing out, it has no development to amplify the image: 26–77 min
calculated at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->.

| Subject | Rendered tone |
|---|---|
| Blue sky | Very bright |
| Green foliage | Dark gray to near-black |
| Warm skin | Darker and flatter than it looks |
| Red objects | Black |
| Yellow / orange | Dark gray |

**Portraits:** the "ghostly" 1840s look; subjects hold absolutely still for the better part of an hour.
**Tone:** warm red-brown; gold toning shifts it to purple-black.

**Source (speed, spectrum):** [Reilly (1980)](https://openlibrary.org/search?q=Reilly+Albumen+and+Salted+Paper), Ch. 2; [Renner (2009)](https://openlibrary.org/search?q=Renner+Pinhole+Photography).

---

## 6. Van Dyke Brown

**Darkroom:** for loading. **Home-made chemistry:** yes.

An 1890s iron–silver process named for its warm brown tone. Ferric ammonium citrate absorbs UV and the
resulting ferrous iron reduces silver nitrate to metallic silver.

**Chemistry (standard Van Dyke):** 25 g ferric ammonium citrate (green), 2.5 g tartaric acid and 10 g silver
nitrate, each dissolved separately and combined to 100 ml. Coated in subdued light, dried, exposed; developed in
running water 3–5 minutes, fixed in sodium thiosulfate 2–5 minutes, washed 20 minutes. At the muslin coverage
(§3.3) one coat takes ~1.1 L — ~110 g of silver nitrate.

**Source:** [Crawford, W., *The Keepers of Light*](https://openlibrary.org/search?q=Crawford+Keepers+of+Light), 1979, pp. 133–141.


**Speed and spectral response:** sees UV and blue (300–480nm); blind to green and longer. ~ISO 2–6: 13–38 min calculated
at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> — the fastest of the iron/silver UV processes.

| Subject | Rendered tone |
|---|---|
| Blue sky | Very bright |
| Green foliage | Dark gray to near-black |
| Warm skin | Darker and flatter than it looks |
| Red objects | Black |
| Yellow / orange | Dark gray |

**Rendering:** blue sky bright, foliage dark, warm skin darker and flatter than it looks, red black — with a long
tonal scale and good mid-tone separation, which helps outdoor portraits. Warm red-brown image.

**Source (speed):** [Crawford (1979)](https://openlibrary.org/search?q=Crawford+Keepers+of+Light), p. 135; [Photrio](https://www.photrio.com) practitioner tests.

---

## 7. Silver-Gelatin Paper — Ilford Multigrade RC Rolls

**Darkroom:** for loading and development. **Chemistry:** commercial.

| Spec | Value |
|---|---|
| Max roll width | **127 cm (50")** |
| Roll length | 30.5 m (100 ft) |
| ISO equivalent | ~6 |
| Base | Resin-coated (RC) — waterproof, dimensionally stable |
| Contrast | Variable; ~Grade 2 unfiltered in-camera |

**Speed and spectral response:** a dual emulsion — one layer blue-sensitive (high contrast), one green-sensitive
(low contrast); unfiltered in-camera they expose together at ~Grade 2. Sees blue (400–500nm) and green
(500–565nm); blind to orange and red. ~ISO 6, the practitioner standard for in-camera use (development shifts it
~±½ stop): ~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min corrected (p = 0.85) at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->.

| Subject | Rendered tone |
|---|---|
| Blue sky | Bright — still prone to overexposure |
| Green foliage | Mid to light gray — recorded naturally |
| Warm skin | Natural mid-tone modeling; warm reds absent |
| Red objects | Dark gray to near-black |
| Yellow / orange | Mid-gray |

**Portraits:** green sensitivity gives natural mid-tone modeling on faces. Warm golden-hour
light flattens, since red does not register. A sky in frame goes white over a <!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min -->-minute exposure; a yellow or
orange filter over the pinhole balances it at the cost of a longer exposure. Long tonal scale — the most
photographic look short of film.

**Source:** [Ilford photographic paper](https://www.ilfordphoto.com/photographic-paper); ISO: [Renner (2009)](https://openlibrary.org/search?q=Renner+Pinhole+Photography).

**Coverage:** ⌈<!-- BEGIN fact:film_plane_width_mm -->4,046<!-- END fact:film_plane_width_mm --> / 1,270⌉ = **4 strips** <!-- BEGIN fact:film_plane_height_mm -->1,862<!-- END fact:film_plane_height_mm -->mm long, with **3 seams**. A 30.5 m roll yields
⌊30,500 / <!-- BEGIN fact:film_plane_height_mm -->1,862<!-- END fact:film_plane_height_mm -->⌋ = 16 strips — **4 images per roll**.

**Processing (per image):** developer (Dektol 1:2) 12–15 L, stop bath (1% acetic acid) 5 L, rapid fixer
15–20 L, in floor trays; the chemistry is reusable with replenishment.

**Seams:** accept them as a design feature, butt-join on the backing with black tape on the reverse, place them
in dark areas of the composition, or avoid them with a single coated emulsion (§8).

**Mounting:** cut and mount the strips under a red/amber safelight (Ilford 902; the container's red safelight —
[Electrical Report](electrical-report.md)), emulsion out, butt-joined or overlapped ~10mm on the film plane's
backing (§11).

---

## 8. Liquid Light Emulsion on a Custom Substrate

**Darkroom:** for coating, loading and development. **Chemistry:** commercial emulsion.

Rockland Colloid Liquid Light is a liquid silver-gelatin emulsion that coats almost any surface — wood, metal,
fabric, concrete, glass.

| Spec | Value |
|---|---|
| Coverage | ~1.5 sq ft per fl oz, single coat |
| Contrast | ~Grade 3 |
| ISO equivalent | ~6–12 (a sealed substrate reaches the upper end) |
| Processing | Silver-gelatin developer / stop / fixer |

**Source:** [Rockland Colloid product documentation](https://www.rockaloid.com/); [B&H Photo product page](https://www.bhphotovideo.com) (item ROLLE8).

**Coverage:** <!-- BEGIN fact:image_area_sqft -->81<!-- END fact:image_area_sqft --> sq ft ÷ 1.5 = **~66 oz** single coat, **~132 oz** double coat (~17 × 8 oz bottles).

**Substrates:** primed canvas (neutral), ACM panel (rigid, planar), sanded birch plywood (grain shows through),
reclaimed boards (strong texture), cement board (concrete texture). Porous surfaces are sealed first (diluted
gesso); the emulsion is warmed to 40–50°C, applied under a red/amber safelight in two passes, gelled, and exposed within 24 hours.
The image on wood or cement board is also an object — the substrate texture merges with the photograph.


**Speed and spectral response:** sees UV and blue, little green — a simpler silver bromide/chloride emulsion
without the dye sensitization that gives modern paper its green response. 18–41 min corrected at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->.

| Subject | Rendered tone |
|---|---|
| Blue sky | Very bright |
| Green foliage | Dark gray to near-black |
| Warm skin | Darker and flatter than it looks |
| Red objects | Black |
| Yellow / orange | Dark gray |

**Rendering:** graphic and high-contrast (~Grade 3); a compensating developer (Dektol 1:4 or Rodinal 1:50) pulls the contrast down.

---

## 9. X-Ray Film

**Darkroom:** for loading and development. **Chemistry:** commercial (film developer + rapid fixer).

| Spec | Value |
|---|---|
| Sizes | 14" × 17" (356 × 432mm) standard medical; industrial film larger |
| ISO equivalent | ~50–200 (blue-sensitive; direct-exposure industrial ~25–100); ~200–800 (orthochromatic) |
| Base | Polyester; dimensionally stable; blue-gray tint |
| Emulsion | Double-sided silver halide |

**Coverage:** tiling the active image with 14" × 17" sheets takes **~65 sheets**. **Limitation:** double-coated, delicate wet
sheets, tiled under a deep-red safelight (check the film's data sheet — orthochromatic film sees green): viable but
operationally complex. Processed in film developer (D-76, HC-110 or
X-ray developer) and rapid fixer, in floor trays.


**Speed and spectral response:** sees UV and blue (blue-sensitive type), plus green (orthochromatic type); blind
to red. Not all X-ray film is alike: medical green-sensitive film (e.g. Fujifilm HR-T, Agfa Curix Ortho) is
orthochromatic and fast; blue-sensitive and direct-exposure industrial film is slower. Corrected exposure at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->:
40 sec–3 min (blue-sensitive), **8–40 sec (orthochromatic)** — exposures of seconds remove the subject-movement and
vibration risk, the operational advantage.

| Subject | Blue-sensitive | Orthochromatic |
|---|---|---|
| Blue sky | Very bright | Bright — still prone to overexposure |
| Green foliage | Dark gray to near-black | Mid to light gray — recorded naturally |
| Warm skin | Darker and flatter than it looks | Natural mid-tone modeling; warm reds absent |
| Red objects | Black | Dark gray to near-black |
| Yellow / orange | Dark gray | Mid-gray |

**Rendering:** double emulsion causes halation at bright edges; high contrast (gamma ~2.5–3.5) compresses
highlights, so soft light suits portraits. Orthochromatic film's green sensitivity gives natural mid-tones.

**Source (speed):** [Renner (2009)](https://openlibrary.org/search?q=Renner+Pinhole+Photography) (X-ray film in pinhole cameras); [Photrio](https://www.photrio.com) practitioner threads.
Product speeds vary — verify against the data sheet of the film bought.

---

## 10. Sheet Film

Panchromatic film sees the full visible spectrum — the only material here with full tonal fidelity — and needs
total darkness. ~ISO 100–400: 18 sec–2 min corrected at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->.

| Subject | Rendered tone |
|---|---|
| Blue sky | Light gray — separates from clouds |
| Green foliage | Natural mid-gray |
| Warm skin | Natural, including warm tones |
| Red objects | Mid-gray |
| Yellow / orange | Light gray |

Included for completeness; not a candidate for the full image. Tiling the active image:

| Format | Sheets |
|---|---|
| 8 × 10 in | ~198 |
| 11 × 14 in | ~96 |
| 20 × 24 in | ~36 |

Hundreds of sheets handled and tiled in darkness, plus processing, put film out of reach at full scale. A single
sheet in lens mode is a different matter ([Lens Options §8](lens-options.md)).

<!-- brochure:endskip -->

---

## 11. Mounting on the Film Plane

Every material mounts on the **film plane's rigid ACM backing**, not the corrugated container wall — the plane is
a movable, flat rectangle ([Film Plane Report](film-plane-mechanism-report.md)). The muslin is held at its
edges by magnets ([Muslin Magnetic Mount](film-clamp-mechanism-report.md); [Operating Manual §2.2](operating-manual.md)).

| Material | Attachment |
|---|---|
| Fabric (muslin, canvas) | Edge magnets on a receptive strip, tensioned flat — wrinkles show in the image |
| Paper strips | Photo-safe double-sided tape to the backing; seams taped on the reverse |
| Liquid Light on ACM | Coated directly; no secondary mounting |
| Liquid Light on boards | Boards fixed to the backing |
| X-ray film sheets | Repositionable mounting adhesive on the backing |

---

## 12. Recommendation by Use Case

**Cyanotype is the selected process** because it is the only option that combines all of: no darkroom for
processing (develops in water in the [processing tray](processing-tray-and-spray-bar.md)), no silver and no fixer,
iron-only chemistry, archival permanence, no reciprocity failure — so its 30–45 minute exposure does not inflate —
and the lowest per-print cost. Its price is a UV/blue-only rendering (§3.5).

| Goal | Process | Reason |
|---|---|---|
| **TBS-001 — lowest cost, repeatable, no darkroom** | Cyanotype on muslin | ~<!-- BEGIN costing:s73-pp-std -->$31<!-- END costing:s73-pp-std -->/print; water development; iron-only; archival |
| **Most natural tones short of film** | Ilford RC paper | Blue + green sensitive; ~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min; four seamed strips; darkroom processing |
| **Shortest exposure** | Orthochromatic X-ray film | Seconds to under a minute; ~65 sheets to tile under a deep-red safelight |
| **Most distinctive object** | Liquid Light on wood or cement board | Substrate texture merges with the image |
| **Historic character** | Salt print or Van Dyke on cotton | Talbot-era warm tones; silver-heavy |

---

## 13. Source References

| Source | Relevance |
|---|---|
| [Herschel, J.F.W., *Phil. Trans. Royal Society*, 1842](https://doi.org/10.1098/rstl.1842.0013) | Original cyanotype chemistry |
| [Ware, M., *Cyanotype*, Science Museum, 1999](https://openlibrary.org/search?q=Ware+Cyanotype+Prussian+Blue); [New Cyanotype process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) | Improved formula; spectral sensitivity |
| [Getty Conservation Institute, *Atlas of Analytical Signatures of Photographic Processes*](https://www.getty.edu/publications-reports/item/2K7KZT) | Cyanotype analysis and stability |
| [Crawford, W., *The Keepers of Light*, Morgan & Morgan, 1979](https://openlibrary.org/search?q=Crawford+Keepers+of+Light) | Van Dyke, salt print, gum bichromate |
| [Reilly, J.M., *The Albumen and Salted Paper Book*, Light Impressions, 1980](https://openlibrary.org/search?q=Reilly+Albumen+and+Salted+Paper) | Salt print technical data |
| [Schaaf, L.J., *Out of the Shadows*, Yale University Press, 1992](https://openlibrary.org/search?q=Schaaf+Out+of+the+Shadows) | Talbot and the salt print |
| [Renner, E., *Pinhole Photography*, 4th ed., Focal Press, 2009](https://openlibrary.org/search?q=Renner+Pinhole+Photography) | In-camera ISO figures |
| [Rockland Colloid](https://www.rockaloid.com/) | Liquid Light coverage and substrates |
| [Ilford photographic paper](https://www.ilfordphoto.com/photographic-paper) | RC paper roll and sheet formats |
| [Stroebel et al., *Basic Photographic Materials and Processes*, 3rd ed., 2009](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes) | Reciprocity failure of silver-halide materials |
| ["The Great Picture," Wikipedia](https://en.wikipedia.org/wiki/The_Great_Picture) | Muslin substrate at very large scale |
