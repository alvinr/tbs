<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Lens Options

---

## 1. Purpose

What a lens in place of the pinhole would give TBS-001 — focus, exposure, depth of field, sharpness and
coverage — and which lenses fit. The lens mounts in the same holder as the pinhole: a Copal/Compur lens board
in the [Pinhole Disc Holder](pinhole-disc-holder-report.md) carrier. Focus is set by the film plane's depth
travel ([Film Plane Report](film-plane-mechanism-report.md)). Why the exposure drops is derived in
[Lens vs Pinhole Exposure](lens-vs-pinhole-exposure.md).

**Camera:** f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm (pinhole to far wall), pinhole Ø <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm (f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number -->); active image <!-- BEGIN fact:film_plane_width_mm -->4,389<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm -->mm
(<!-- BEGIN fact:film_plane_width_ftin -->14'5"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'10"<!-- END fact:film_plane_height_ftin -->). Cyanotype baseline (Ware New Cyanotype on muslin, full sun): ~30–45 min.

---

## 2. The Fundamental Problem: Coverage

**No commercial photographic lens covers the active image.** Its diagonal is 4,863mm (6,358mm for the
full <!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm --> × <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm wall); the largest format lenses commonly cover is 8 × 10 in (325mm diagonal), ~15× smaller.
A lens therefore decides *which part* of the image receives sharp light:

| Approach | Image area covered | Quality | Availability |
|---|---|---|---|
| Long large-format / process lens | Central circle, Ø ~300–500mm | Excellent within the circle | Used market |
| Telescope objective | Central circle, Ø ~100–250mm | Very good on axis | New and used |
| Custom single-element optic | Ø ~300–500mm | Moderate — significant aberrations | Custom fabrication |
| Large Fresnel lens | Up to ~600mm square per element | Low — soft, chromatic | Commercial (lighting/solar) |
| Hybrid: lens + pinhole | Sharp center + soft full plane | Intentionally mixed | DIY |

---

## 3. Focus, Magnification and Extension

### 3.1 Focus Distance

The lens sits where the pinhole is. With the film plane at the far wall (image distance d_i = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm), the thin-lens
equation 1/f_L = 1/d_i + 1/d_o gives the nearest sharp subject for each focal length:

| Lens focal length (f_L) | Nearest sharp subject (film plane at the far wall) |
|---|---|
| 1,200mm | 2.5 m |
| 1,314mm | 3.0 m |
| 1,400mm | 3.5 m |
| 1,500mm | 4.2 m |
| 1,593mm | 5.0 m |
| 1,800mm | 7.8 m |
| 2,000mm | 13.9 m |
| <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm | ∞ |

**For portraits at 3–5 m the lens focal length is ~1,200–1,600mm.** Bringing the film plane toward the lens
shortens d_i and focuses farther away, so a lens can focus anywhere from its row above out to infinity.

### 3.2 Focusing with the Film Plane

The film plane's depth travel is the focusing control. Its sensitivity is Δd_o / Δd_i = −(d_o / d_i)²: at a 3.4 m
portrait with a 1,200mm lens, moving the film plane 1mm moves the focus about 3.4mm. To focus the
1,200mm lens at 3.4 m, the film plane sits 1,855mm from the lens — 483mm nearer than the far wall,
within its travel.

### 3.3 Magnification

The lens does not change the geometry: M = d_i / d_o, as for the pinhole
([Subject Composition §6](subject-composition-report.md)). Because focusing moves the film plane, a lens
renders the same subject slightly smaller — at 3.4 m, M = 0.545 with the 1,200mm lens against
0.688 for the pinhole.

### 3.4 Extension (Bellows) Factor

At portrait distance the working f-number is N × (1 + M), and the exposure rises by (1 + M)²:

| Subject distance | Lens | Image distance | Magnification M | Exposure factor (1+M)² | Stops |
|---|---|---|---|---|---|
| 3.0 m | 1,200mm | 2,000mm | 0.667 | 2.78× | +1.5 |
| 3.4 m | 1,200mm | 1,855mm | 0.545 | 2.39× | +1.3 |
| 5.0 m | 1,200mm | 1,579mm | 0.316 | 1.73× | +0.8 |
| 7.6 m | 1,200mm | 1,425mm | 0.187 | 1.41× | +0.5 |
| 3.5 m | 1,400mm | 2,338mm | 0.670 | 2.79× | +1.5 |

**Source:** [Stroebel, L., *View Camera Technique*](https://openlibrary.org/search?q=Stroebel+View+Camera+Technique), 7th ed., 1999, Ch. 6.

---

## 4. Exposure

A lens cuts the cyanotype exposure from 30–45 minutes to seconds. Cyanotype has no reciprocity failure, so the
time scales directly with the working f-number squared from the f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number --> baseline:
t = (30–45 min) × (N_working / 1087)². For the 1,200mm lens at 3.4 m (×1.55 extension):

| Aperture | Working f-number | Cyanotype (Ware, ISO ~2–4) | Practical description |
|---|---|---|---|
| f/18 | f/28 | **1.2–1.8 sec** | Needs the Copal shutter |
| f/22 | f/34 | **1.8–2.6 sec** | Shutter, or a fast hand cap |
| f/32 | f/49 | **3.7–5.6 sec** | Hand-operated cap |
| f/45 | f/70 | **7.4–11.1 sec** | Comfortable hand timing |
| f/64 | f/99 | **14.9–22.4 sec** | Subject holds still reliably |
| f/128 | f/198 | **1.0–1.5 min** | Manageable; subject briefed |
| f/256 | f/396 | **4.0–6.0 min** | Long; approaching pinhole territory |
| Pinhole | f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number --> | **~30–45 min** | No subject movement possible |

At f/32–f/64 a subject holds still for the few seconds needed. The silver-gelatin comparison, with reciprocity
failure, is in [Lens vs Pinhole Exposure §7](lens-vs-pinhole-exposure.md).

---

## 5. Depth of Field

A pinhole has no plane of focus: sharpness falls off gradually with subject distance
([Subject Composition §5](subject-composition-report.md)). A lens has a defined sharp zone, set by aperture.
For the 1,200mm lens focused at 3.4 m, with the circle of confusion c = 1.45mm — what a viewer 5 m from the print
resolves, the same criterion as Subject Composition — and hyperfocal distance H = f_L² / (N × c):

| Aperture | Near limit | Far limit | Depth (5 m viewing) | Portrait suitability |
|---|---|---|---|---|
| f/18 | 3.27 m | 3.54 m | **0.27 m** | Single subject, precise placement |
| f/22 | 3.24 m | 3.57 m | **0.33 m** | Single portrait |
| f/32 | 3.17 m | 3.66 m | **0.49 m** | Single portrait, some latitude |
| f/45 | 3.09 m | 3.78 m | **0.69 m** | Two people at similar depth |
| f/64 | 2.98 m | 3.96 m | **0.99 m** | **Small group** |
| f/128 | 2.65 m | 4.75 m | **2.10 m** | Group in depth; near-pinhole exposure |

**Working aperture for portraits: f/32–f/64** — the depth for one to a few people, at exposures a subject can
hold. From a 10 m viewing distance (c ≈ 2.9mm) the depth roughly doubles. f/18–f/22 suits a single, precisely
placed subject: the shallow zone throws the background well out of focus — dramatic, but unforgiving of focus error.

**Source:** [Hecht, E., *Optics*](https://openlibrary.org/search?q=Hecht+Optics), 5th ed., 2017, §6.

---

## 6. Sharpness

Two-point resolution limits for a portrait at 3.4 m. The pinhole value is Young's measured curve for a near
subject ([Subject Composition §3](subject-composition-report.md)); the lens values are diffraction limits,
1.22 λ N_working — the ceiling a perfect lens reaches. "On the subject" divides by each system's magnification.

| System at 3.4 m | Working f-number | Two-point limit on image | lp/mm | Finest detail on the subject |
|---|---|---|---|---|
| Pinhole | f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number --> | 2.53mm | 0.20 | 3.7mm |
| Lens f/18 (diffraction limit) | f/28 | 0.019mm | 27 | 0.03mm (108× finer) |
| Lens f/32 (diffraction limit) | f/49 | 0.033mm | 15 | 0.06mm (61× finer) |
| Lens f/64 (diffraction limit) | f/99 | 0.066mm | 8 | 0.12mm (30× finer) |
| Lens f/128 (diffraction limit) | f/198 | 0.133mm | 4 | 0.24mm (15× finer) |
| Lens f/256 (diffraction limit) | f/396 | 0.265mm | 2 | 0.49mm (8× finer) |

Real lenses fall short of the diffraction limit through aberrations: a good large-format lens near f/22–f/32
resolves perhaps 15–25 lp/mm on the image, still far beyond the pinhole's <!-- BEGIN fact:pinhole_resolution_lpmm -->0.58<!-- END fact:pinhole_resolution_lpmm --> lp/mm at infinity. Within its image
circle a lens renders individual hairs, fabric texture and skin pores; outside the circle there is no image at all
(§9).

---

## 7. Lens Options

### 7.1 Long Large-Format and Process Lenses

Process lenses (Rodenstock Apo-Ronar, Schneider Apo-Artar, Nikkor process lenses) were made for the graphic-arts
trade: flat field, low distortion, high resolution at reproduction ratios that coincide with this camera's
portrait range.

| Lens | Focal length | Max aperture | Coverage | Mount | Typical used price |
|---|---|---|---|---|---|
| **Nikon Nikkor-T\*ED 1200mm** | 1,200mm (telephoto) | **f/18** | Ø ~200–310mm at ∞ | **Copal No. 3** | $600–$1,500 (indicative) |
| Schneider Apo-Artar 1205mm | 1,205mm | f/14 | 38° at 1:1 | Barrel | spec + price to verify |
| Schneider Apo-Artar 890 / 1065mm | 890 / 1,065mm | f/14 | 40° at 1:1 | Barrel | spec + price to verify |
| Rodenstock Apo-Ronar (long focal lengths) | up to ~1,200mm | ~f/14 | — | Barrel | spec + price to verify |

The **Nikkor-T\*ED 1200mm** is the natural fit: it is built into a Copal No. 3 shutter, so it drops into the disc
holder's Copal 3 lens board with no adapter, and the shutter times the second-scale exposures (§4). Its coverage
grows with extension — about Ø 479mm at the 3.4 m portrait (11% of the active width).
Being a telephoto, its image distance is measured from its rear principal point, not the shutter, so focus is
found at the film plane, not by tape measure. The barrel-mounted Apo-Artars need a Copal 3–to–barrel adapter
plate and an external shutter or cap.

**What the image looks like:** a sharp circular medallion about 479mm across in the center of the muslin;
the remaining ~3,910mm of the active width receives no image. The portrait is composed inside the
medallion.

**Source:** [Nikkor — Wikipedia (large-format lens table)](https://en.wikipedia.org/wiki/Nikkor);
[Schneider Kreuznach — Wikipedia](https://en.wikipedia.org/wiki/Schneider_Kreuznach).

### 7.2 Telescope Objectives

Refractor objectives are made as high-quality achromatic and apochromatic doublets and triplets, 80–200mm
aperture, 500–2,000mm focal length. They form sharp star images — the hardest on-axis test — and work well as
camera lenses on axis.

| Optic (spec to verify) | Focal length | Aperture | f-number | Image circle | Price (approx.) |
|---|---|---|---|---|---|
| Sky-Watcher 120mm ED doublet | ~1,000mm | 120mm | ~f/8 | ~100–150mm | ~$700 |
| William Optics GT102 | ~714mm | 102mm | ~f/7 | ~80–100mm | ~$900 |
| Explore Scientific ED127 | ~952mm | 127mm | ~f/7.5 | ~120–150mm | ~$800 |
| Custom 150mm f/10 doublet | 1,500mm | 150mm | f/10 | ~200–250mm | ~$500–$2,000 |

A 1,500mm objective focuses no nearer than 4.2 m (film plane at the far wall) — a full-length
portrait. Its ~200–250mm circle is a small medallion (0.4% of the active area) of very high quality.
Objectives come from astronomy retailers (OPT Telescopes, High Point Scientific, Agena Astro) and need a custom
flange plate on the carrier, plus a cap or external shutter.

### 7.3 Fresnel Lens

Large Fresnel lenses — flat acrylic sheets with concentric prism rings — are the only cheap elements big enough
to cover a large patch of the plane.

| Source / product | Aperture | Focal length | Price |
|---|---|---|---|
| Edmund Optics / Anchor Optics (acrylic) | 280 × 280mm | 500–2,500mm | $40–$200 |
| Solar / magnifier Fresnel | 600 × 600mm | 700–1,500mm | $30–$80 |
| Fresnel Technologies surplus acrylic | up to 1,200 × 900mm | Custom | $200–$500 |

A 600 × 600mm Fresnel at 1,400mm focuses from 3.5 m and covers about a 600mm square; two side by side cover
~27% of the active width. Wide open it is about f/2.3 — far too aberrant — so it is masked to ~f/8.
A full-plane Fresnel does not exist.

**Optical character:**

1. **Chromatic aberration — severe.** No color correction: blue focuses short of red by ~f_L / V (V ≈ 57 for
   acrylic) — ~25mm at 1,400mm. Edges carry a color halo.
2. **Zone diffraction.** The ring structure puts soft halos around specular highlights (eyes, jewelry).
3. **Edge quality.** Best on axis, softening quickly outward.
4. **Scatter and flare.** The stepped surface veils the image and lowers contrast.

The result is soft, glowing and impressionistic — reminiscent of Pictorialist soft-focus portraiture. Whether that
is wanted is an artistic call, and it is the cheapest experiment on this list.

### 7.4 Custom Single-Element Optic

A biconvex or plano-convex crown-glass lens of ~1,400mm focal length can be made by specialist optical shops.

- Equal-radius biconvex, n = 1.52: R = 2(n − 1) f = 2 × 0.52 × 1,400 = **1,456mm** per surface
- Aperture: 87.5mm at f/16, 175mm at f/8; a 200–300mm blank is practical and covers a ~300–500mm circle
- Cost: approximately $2,000–$8,000 depending on surface specification (optical shops such as Optical Surfaces Ltd)

**Aberrations:** strong spherical aberration wide open — stop down to f/22–f/32 for acceptable portraits; the same
~25mm-class chromatic focus shift as the Fresnel unless made as a cemented achromat (~2–3× the cost).

---

## 8. Materials for the Lens Image

The pinhole's <!-- BEGIN fact:image_area_sqft -->99<!-- END fact:image_area_sqft --> sq ft image forces a material that can be coated or tiled at mural scale — hence cyanotype on
muslin. A lens projects a cone that lands as one circle about 479mm across (Nikkor-T\*ED 1200mm at 3.4 m, §7.1).
That fits on **a single standard sheet**, so the materials ruled out for the full plane on cost, seams and handling
come back into play — from silver-gelatin RC paper through X-ray film to sheet film. Their specifications, spectral
response and costs are in [Photosensitive Plane Options](photosensitive-plane-options.md).

### 8.1 Cut-Sheet Sizes Against the Image Circle

Each material comes as **cut sheets** — single flat pieces in standard sizes — and the same size can be either
**RC paper** (a positive print, straight from the camera) or **sheet film** (a negative, printed afterward).
X-ray film is sold in its own cut-sheet sizes.

| Size | Dimensions | Diagonal | Available as | Against the ~479mm circle |
|---|---|---|---|---|
| 8 × 10 in | 203 × 254mm | 325mm | RC paper · sheet film | **Whole sheet inside the circle** |
| 11 × 14 in | 279 × 356mm | 452mm | RC paper · sheet film | **Whole sheet inside the circle** |
| 14 × 17 in | 356 × 432mm | 560mm | X-ray film | Circle sits inside the sheet; corners stay blank |
| 16 × 20 in | 406 × 508mm | 650mm | RC paper · sheet film (special order) | Circle sits inside the sheet; corners stay blank |
| 20 × 24 in | 508 × 610mm | 794mm | RC paper · sheet film (special order) | Circle sits inside the sheet; corners stay blank |

**11 × 14 in** is the largest standard size wholly inside the circle, in either RC paper or sheet film. Larger
sheets record a round image with blank corners, which can itself be the composition. The sheet is held at the
center of the film plane, on the optical axis. Sizes and sources: [Photosensitive Plane Options
§5, §7, §8](photosensitive-plane-options.md); [Ilford photographic paper](https://www.ilfordphoto.com/photographic-paper).

### 8.2 Exposure at the Lens Aperture

Sunny-16 scaled to the working f-number (×1.55 extension at 3.4 m); reciprocity correction (p = 0.85) on silver
materials beyond 1 second. Speeds are the materials report's figures.

| Material | ISO | f/18 (working f/28) | f/64 (working f/99) |
|---|---|---|---|
| Cyanotype on muslin (the TBS-001 process) | ~2–4 | 1.2–1.8 sec | 15–22 sec |
| Silver-gelatin RC paper (Ilford Multigrade RC) ([Photosensitive Plane Options §5](photosensitive-plane-options.md)) | ~6 | 0.5 sec | 8.8 sec |
| Blue-sensitive X-ray film ([Photosensitive Plane Options §7](photosensitive-plane-options.md)) | ~100 | 1/33 sec | 1/3 sec |
| Orthochromatic X-ray film ([Photosensitive Plane Options §7](photosensitive-plane-options.md)) | ~400 | 1/132 sec | 1/10 sec |
| Sheet film (e.g. Ilford HP5 Plus, ISO 400) ([Photosensitive Plane Options §8](photosensitive-plane-options.md)) | ~400 | 1/132 sec | 1/10 sec |

Every one of them is a hand-holdable or shutter-timed exposure — the faster materials need the Copal shutter even
at f/64.

### 8.3 What Changes in Practice

- **Processing:** silver materials need developer, stop and fixer under safelight, not the cyanotype water wash.
  A single sheet fits standard trays; the container's red safelight ([Electrical Report](electrical-report.md))
  covers loading. This chemistry is not part of the TBS-001 cyanotype supply list.
- **Focus:** RC paper and orthochromatic film respond to blue–green and panchromatic film to the full visible
  spectrum, so focusing by eye on the film plane is close to the working focus — easier than cyanotype's UV (§11).
- **Tone and detail:** a silver-gelatin print or negative records the lens's full resolution (§6) with a continuous
  tonal scale; a cyanotype on muslin softens it through the weave.

---

## 9. Coverage and Illumination

### 9.1 Coverage Is Set by the Lens, Not the Geometry

An ideal lens images a flat subject plane onto a flat image plane: a wall at 3.4 m is sharp everywhere on the
flat muslin. What limits a real lens is its **image circle** and its **off-axis aberrations** (field curvature,
astigmatism), which grow quickly at this camera's 86° × 48° field. That is why every option above is a central
medallion.

### 9.2 Illumination Falloff — cos⁴

Off-axis light falls as cos⁴ of the angle from the axis — longer path, foreshortened aperture and oblique
incidence ([Young (1972)](https://doi.org/10.1119/1.1986624), Fig. 5). It applies to the pinhole and any lens
alike:

| Image position | Angle from axis | cos⁴ | Light vs center | Stops darker |
|---|---|---|---|---|
| Center | 0.0° | 1.000 | 100% | 0.0 |
| Mid-height edge | 24.1° | 0.694 | 69% | 0.5 |
| Mid-width edge | 43.2° | 0.283 | 28% | 1.8 |
| Corner | 46.1° | 0.231 | 23% | 2.1 |

The corners of the active image get 23% of the center's light — **2.1 stops** — against 3.0 stops at the corners of the
full wall. Every TBS-001 exposure, pinhole included, carries this natural vignette: either the center runs
slightly over so the corners reach density, or the darker corners frame a centered subject. A film plane curved
about the pinhole would reduce cos⁴ to cos (Young 1972); the TBS-001 plane is flat and rigid by design
([Film Plane Report](film-plane-mechanism-report.md)).

---

## 10. Distortion

**Pinhole:** none — the pinhole is the only image-forming device with no distortion over a very wide field
([Young (1972)](https://doi.org/10.1119/1.1986624)).

| Lens type | Distortion | Magnitude | Practical appearance |
|---|---|---|---|
| Large-format / process lens | Essentially none | <0.1% | Indistinguishable from the pinhole |
| Telescope objective | Very low | 0.1–0.3% | Negligible in portraits |
| Symmetric biconvex singlet | Low | 0.2–0.5% | Negligible |
| Fresnel lens | Barrel at the edges | 1–5% at the margins | Visible, not severe |
| Plano-convex singlet (offset stop) | Barrel or pincushion | 1–3% | Visible |

Within a 300–600mm circle even 1% barrel distortion moves the edge by only ~2–3mm — visible in architecture,
invisible in a portrait.

---

## 11. Chromatic Aberration

**Pinhole:** some — its optimum depends on wavelength — but Young measured the effect on resolution to be
small, because a pinhole 10–20% off its optimum loses little ([Young (1972)](https://doi.org/10.1119/1.1986624)).

| Lens type | Longitudinal CA (1,400mm) | Lateral CA | On the image | Remedy |
|---|---|---|---|---|
| Crown-glass singlet | ~25mm | Significant | Color fringing at edges | Achromatic doublet |
| Achromatic doublet | ~1–3mm | Minimal | Very slight fringing | Apochromat |
| Apochromatic triplet (telescope APO) | <0.5mm | Negligible | Invisible in practice | — |
| Process lens | <0.3mm | Negligible | Invisible | — |

**Cyanotype focuses in the UV.** The process responds to UV and blue, not green
([Photosensitive Plane Options](photosensitive-plane-options.md)); a lens focused by eye is focused for green,
and its UV focus lies elsewhere — far off for a singlet or Fresnel, slightly off even for an apochromat corrected
across the visible. Find the working focus with a test strip at bracketed film-plane depths (§3.2), not by eye.

---

## 12. Hybrid Approaches

### 12.1 Sequential Exposure — Sharp Portrait over a Pinhole Scene

Two exposures on the same muslin: the lens for ~2–7 seconds with the subject present, then the pinhole carrier
(swapped in about 30 seconds) for 30–45 minutes after the subject has left. A sharp portrait sits as a ghost inside
the soft, long-exposed scene.

### 12.2 Central Lens with a Pinhole Array

A lens in the center of the pinhole wall plus further pinholes across it (each needs its own light-tight aperture
in the wall), each projecting a complete soft image of the whole scene. The overlapping offset images surround a
sharp central medallion — an image no other camera makes.

### 12.3 Grid of Lenses

Several lenses (e.g. six 200mm elements in a 3 × 2 grid, each focused at a different distance), each covering a
~300mm circle. Six circles cover 6 × π × 150² ≈ 424,115mm² — 4.6% of the 9,190,566mm² active image — spread across its width:
a grid of sharp windows over a dark or pinhole ground.

---

## 13. Summary and Recommendation

### 13.1 What Changes with a Lens

| | Pinhole | Nikkor-T\*ED 1200mm | Telescope objective | Fresnel lens |
|---|---|---|---|---|
| Coverage | ~<!-- BEGIN fact:image_area_sqft -->99<!-- END fact:image_area_sqft --> sq ft (active) | Ø ~479mm circle | Ø ~200–250mm circle | ~600mm square |
| Sharpness | <!-- BEGIN fact:pinhole_resolution_lpmm -->0.58<!-- END fact:pinhole_resolution_lpmm --> lp/mm at ∞ | 15–25+ lp/mm | 20–40 lp/mm on axis | 2–8 lp/mm |
| Depth of field | Deep, no focus plane; near subjects soften | f/32: **0.49 m** at 3.4 m | Similar at the same f-number | Shallow, soft |
| Cyanotype exposure, wide open | ~30–45 min | 1.2–1.8 sec (f/18, 3.4 m) | 0.37–0.55 sec (f/10, 4.2 m) | 0.27–0.41 sec (f/8, 3.5 m) |
| Distortion | None | <0.1% | ~0.2% | 1–3% |
| Chromatic aberration | Small | Negligible (visible) | Negligible (APO, visible) | Severe |
| Mount | Pinhole carrier | Copal 3 board as-is | Custom flange plate | Custom frame |
| Shutter | Cap | Built-in Copal 3 | Cap / external | Cap / external |
| Cost (lens only) | — | $600–$1,500 | $700–$4,500 | $30–$200 |

### 13.2 Recommendation

**Primary: Nikon Nikkor-T\*ED 1200mm f/18** on the disc holder's Copal 3 lens board.

- Fits the existing carrier with no adapter; its Copal 3 shutter times the exposure
- Focused at 3.4 m with the film plane ~1,855mm from the lens; f/18 → working f/28 → 1.2–1.8 sec cyanotype
- Ø ~479mm sharp medallion; flat field and low distortion
- Focus with a UV test strip, not by eye (§11)

**Cheapest experiment: a 600 × 600mm acrylic Fresnel at ~1,400mm** ($30–$120), masked to ~f/8 — soft, chromatic,
glowing; a quick test of the look.

**Finest detail in the smallest area: a 150mm apochromatic telescope objective at 1,200–1,500mm** ($800–$2,000),
on a custom flange plate.

### 13.3 The Trade-Off

| | Pinhole | Lens |
|---|---|---|
| Image area | ~<!-- BEGIN fact:image_area_sqft -->99<!-- END fact:image_area_sqft --> sq ft (active) | 0.4–3% of it, as a central circle or square |
| Subject holds still for | ~30–45 min | ~1–30 seconds (f/18–f/64) |
| Geometry | Perfect perspective, deep focus | Sharp zone, controllable depth |
| Background | Soft but rendered | Sharp at small apertures, or thrown out of focus |
| Character | Documentary, impressionistic | Conventional photographic |
| Materials | Cyanotype on muslin (mural scale) | Cyanotype, RC paper, X-ray film or sheet film — one sheet (§8) |
| Cost to try | Built | $30 (Fresnel) to $1,500 (Nikkor) |

The pinhole gives the whole image, slowly; a lens gives a sharp central circle, quickly. The
[Pinhole Disc Holder](pinhole-disc-holder-report.md) carrier already switches between them in about 30 seconds,
so the camera is built as a pinhole camera with every lens option left open.

---

## 14. Source References

| Source | Relevance |
|---|---|
| [Hecht, E., *Optics*, 5th ed., Pearson, 2017, §6](https://openlibrary.org/search?q=Hecht+Optics) | Thin-lens equation, aberrations, depth of field |
| [Born, M. & Wolf, E., *Principles of Optics*, 7th ed., Cambridge UP, 1999](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics) | Airy disk, diffraction limits |
| [Young, M., "Pinhole Imagery," *American Journal of Physics*, Vol. 40, 1972, pp. 715–720](https://doi.org/10.1119/1.1986624) | Pinhole resolution, distortion, chromatic aberration, cos⁴ falloff, curved film plane |
| [Stroebel, L., *View Camera Technique*, 7th ed., Focal Press, 1999](https://openlibrary.org/search?q=Stroebel+View+Camera+Technique) | Extension (bellows) factor, large-format practice |
| [Nikkor — Wikipedia](https://en.wikipedia.org/wiki/Nikkor) | Nikkor-T\*ED 1200mm f/18, Copal No. 3, coverage |
| [Schneider Kreuznach — Wikipedia](https://en.wikipedia.org/wiki/Schneider_Kreuznach) | Apo-Artar focal lengths, apertures, coverage; Apo-Symmar range |
| [Intrepid Camera — Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) | Copal/Compur 0/1/3 lens-board hole diameters — the carrier spec |
| [Renner, E., *Pinhole Photography*, 4th ed., Focal Press, 2009](https://openlibrary.org/search?q=Renner+Pinhole+Photography) | Pinhole-to-lens comparison |
| [Edmund Optics](https://www.edmundoptics.com/) | Fresnel lens specifications |
| [Ray, S., *Applied Photographic Optics*, 3rd ed., Focal Press, 2002](https://openlibrary.org/search?q=Ray+Applied+Photographic+Optics) | Field curvature, cos⁴ falloff, large-format lens design |
