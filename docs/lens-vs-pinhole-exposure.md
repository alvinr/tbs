<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Lens vs Pinhole Exposure

---

## 1. Purpose

Why fitting a lens in place of the pinhole cuts the exposure from tens of minutes to about a second, worked
from first principles: how much light each collects, and how reciprocity failure compounds the difference.
The case is a **portrait at 3.4 m** with a lens at **f/16**. The lens fits the same mount as the
pinhole: a Copal/Compur lens board in the [Pinhole Disc Holder](pinhole-disc-holder-report.md) carrier,
swapped in with a 5mm hex key. Lens choice and image coverage are in [Lens Options](lens-options.md).

**Camera:** Orientation B, f = <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm, pinhole Ø <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm (f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->).

**Worked example:** ISO 6 silver-gelatin paper, full sun — the clearest derivation, because it carries both
effects. TBS-001's cyanotype has no reciprocity failure, so only the light-collection factor applies to it (§4.3).

---

## 2. Result

<!-- BEGIN optics:lvp-result -->
| | Pinhole f/1041 | Lens f/16 at 3.4 m | Lens advantage |
|---|---|---|---|
| Silver-gelatin paper (ISO 6) | ~37 min | 0.46 sec | **~4,896×** (light × reciprocity) |
| Cyanotype on muslin (TBS-001) | ~30–45 min | ~1.2–1.8 sec | **~1,539×** (light only) |
<!-- END optics:lvp-result -->

---

## 3. How Much Light Reaches a Point on the Image

### 3.1 The Pinhole Selects

A pinhole does not focus light; it *selects* it. Light reaches an image point P only along the straight
line from the scene through the hole; the wall blocks every other ray. The light at P is proportional to
the area of the hole:

```
A_pinhole = π × (d/2)² = π × 1.075² = 3.63mm²
```

Every photon on the <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> sq ft image has passed through that opening.

**Source:** [Born, M. & Wolf, E., *Principles of Optics*](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics), 7th ed., 1999 — image irradiance and aperture stops;
[Hecht, E., *Optics*](https://openlibrary.org/search?q=Hecht+Optics), 5th ed., 2017, §5.1.

### 3.2 The Lens Concentrates

A lens *bends* every ray that crosses its aperture so that all of them converge on the same image point.
It routes the light collected over its whole aperture, D = f_L / N, to each point:

```
A_lens = π × (D/2)²
```

The lens sits where the pinhole was, <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm from the film plane. Focused on a subject at <!-- BEGIN optics:lvp-lens -->u = 3.4 m, its focal length is f_L = 1 / (1/2,237.5 + 1/3400) = 1,349mm, so at f/16 its aperture is
84.3mm across and 5,587mm² in area — 1,539× the pinhole's. (Focused at infinity the
same lens would be 2,237.5mm, aperture 139.8mm.)<!-- END optics:lvp-lens -->

**Source:** [Smith, W.J., *Modern Optical Engineering*](https://openlibrary.org/search?q=Smith+Modern+Optical+Engineering), 4th ed., 2008, §2.1 —
image irradiance E = (π/4) × L / N² × cos⁴θ.

### 3.3 The Ratio — Working f-Number

Image irradiance goes as 1 / N², where N is the **working** f-number: image distance over aperture. The
pinhole's image distance is fixed at f, so its working f-number is always f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->. A lens focused <!-- BEGIN optics:lvp-ratio -->close works at N × (1 + M), with magnification M = f / u = 0.658 here:

```
Lens f/16 working f-number  = 16 × (1 + 0.658) = f/26.5        (bellows factor (1 + M)² = 2.75×)
Light ratio, portrait       = (1,041 / 26.5)² ≈ 1,539×
Light ratio, at infinity    = (1,041 / 16)² ≈ 4,231×
```

At the portrait distance the lens delivers **~1,539× more light** to each image point; focused at
infinity, 4,231×.<!-- END optics:lvp-ratio -->

**Source:** [Stroebel, L., *View Camera Technique*](https://openlibrary.org/search?q=Stroebel+View+Camera+Technique), 7th ed., 1999, Ch. 6 — f-number exposure and the
bellows factor.

---

## 4. Reciprocity — the Second Factor

### 4.1 What It Is

Exposure is supposed to equal illuminance × time. Silver-halide materials break this at long exposures
(beyond about 1 second): each further second adds less density than the last.

```
H = E × t^p          t_actual = t_calculated^(1/p)
```

p = 1 is perfect reciprocity; silver-gelatin RC paper runs p ≈ 0.85, so t_actual = t^1.176.

**Source:** [Schwarzschild, K., "On the Deviation from the Reciprocity Law in Photography,"](https://ui.adsabs.harvard.edu/abs/1900ApJ....11...89S)
*The Astrophysical Journal*, Vol. 11, 1900, pp. 89–91; applied to modern materials:
[Stroebel et al., *Basic Photographic Materials and Processes*](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes), 3rd ed., 2009, Ch. 8. p is
emulsion-specific and should be tested.

### 4.2 How the Two Factors Combine

| | Pinhole f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | Lens f/16 |
|---|---|---|
| Calculated exposure (ISO 6, full sun, 3.4 m) | <!-- BEGIN fact:paper_exposure_calc_min -->11.8<!-- END fact:paper_exposure_calc_min --> min | 0.47 sec |
| Reciprocity penalty | ×<!-- BEGIN fact:paper_reciprocity_factor -->3.18<!-- END fact:paper_reciprocity_factor --> | none — too brief |
| Working exposure | **<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min** | **0.47 sec** |

```
<!-- BEGIN optics:lvp-practical -->Practical ratio = 1,539 (light) × 3.18 (reciprocity) ≈ 4,896<!-- END optics:lvp-practical -->
```

The reciprocity factor applies only to the pinhole's own long exposure — once, never compounded onto the
light ratio. The lens escapes both penalties at once.

### 4.3 The Camera as Built

TBS-001's cyanotype is iron-based and shows no reciprocity failure, so its ~30–45 min pinhole baseline is
not inflated. Only the light factor applies: a lens at f/16 on a 3.4 m portrait needs about
<!-- BEGIN optics:lvp-cyan -->**1.2–1.8 seconds**<!-- END optics:lvp-cyan -->.

---

## 5. The f-Number as Shorthand

N = f / D, so image illuminance scales as 1 / N². One stop is a factor of √2 in diameter, 2 in area, and 2
in exposure time: f/1, 1.4, 2, 2.8, 4, 5.6, 8, 11, 16. <!-- BEGIN optics:lvp-stops -->The pinhole sits 12.0 stops beyond f/16 at
infinity (2^12.0 ≈ 4,231), and 10.6 stops beyond the lens's working f/27 at the
portrait distance.<!-- END optics:lvp-stops -->

**Source:** [Adams, A., *The Negative*](https://openlibrary.org/search?q=Ansel+Adams+The+Negative), 1981, Ch. 4 — stops as doublings of exposure.

---

## 6. A Pinhole Is Not a Very Small Lens

A lens forms an image by **refraction**: curved surfaces bend each ray to its convergence point. A pinhole
forms one by **blocking**: it admits only the rays already aimed at the right point and redirects nothing.

| Property | Pinhole | Lens |
|---|---|---|
| Light collection | Area of the hole | Area of the full aperture |
| Image formation | Geometric selection | Refraction and convergence |
| Chromatic aberration | None — nothing refracts (diffraction blur does vary with wavelength) | Present in single-element lenses |
| Geometric distortion | None — exact perspective projection | Depends on design |
| Depth of field | Very deep, no focus plane; near subjects soften ([Subject Composition](subject-composition-report.md)) | Finite sharp zone set by aperture and focus |
| Resolution limit | Pinhole size + diffraction | Diffraction + aberrations |
| Shutter | Not needed — cap the pinhole | Needed — exposures are seconds or less |

**Source:** [Hecht, E., *Optics*](https://openlibrary.org/search?q=Hecht+Optics), 5th ed., 2017, §10.2.8;
[Young, M., "Pinhole Optics,"](https://doi.org/10.1364/AO.10.002763) *Applied Optics*, Vol. 10, No. 12, 1971,
pp. 2763–2767.

---

## 7. Exposure Table
 <!-- BEGIN optics:lvp-table-intro -->ISO 6 silver-gelatin paper, Sunny-16 full sun, portrait at 3.4 m (M = 0.658). Lens times include the
bellows factor (2.75×) and the reciprocity correction (p = 0.85) where the calculated time exceeds 1 second.<!-- END optics:lvp-table-intro -->

<!-- BEGIN optics:lvp-table -->
| Lens aperture | Working f-number | Light vs pinhole | Calculated | Corrected | Subject movement |
|---|---|---|---|---|---|
| f/8 | f/13 | 6,155× | 0.11 sec | **0.11 sec** | Requires a mechanical shutter |
| f/11 | f/18 | 3,256× | 0.22 sec | **0.22 sec** | Requires a mechanical shutter |
| f/16 | f/27 | 1,539× | 0.46 sec | **0.46 sec** | Requires a mechanical shutter |
| f/22 | f/36 | 814× | 0.87 sec | **0.87 sec** | Hand shutter (card/hat) just possible |
| f/32 | f/53 | 385× | 1.8 sec | **2.0 sec** | Hand-operated shutter |
| f/45 | f/75 | 195× | 3.6 sec | **4.5 sec** | Comfortable hand operation |
| f/64 | f/106 | 96× | 7.3 sec | **10.4 sec** | Subject holds still reliably |
| f/90 | f/149 | 49× | 14.5 sec | **23.2 sec** | Subject holds still |
| f/128 | f/212 | 24× | 29.3 sec | **53.2 sec** | Manageable; subject briefed |
| f/180 | f/298 | 12× | 58.0 sec | **2.0 min** | Challenging; needs a stillness aid |
| f/256 | f/424 | 6× | 2.0 min | **4.5 min** | Borderline practical |
| f/512 | f/849 | 2× | 7.8 min | **23.2 min** | Near-pinhole conditions |
| **Pinhole** | **f/1041** | **1×** | **705 sec** | **~37 min** | **No subject movement possible** |
<!-- END optics:lvp-table -->

### 7.1 Faster Materials

Orthochromatic X-ray film at ~ISO 400 is 67× faster than ISO 6 paper. Calculated times scale with
ISO; the correction (p = 0.85, illustrative — film has its own exponent) applies beyond 1 second:

<!-- BEGIN optics:lvp-xray -->
| Aperture | Calculated at ISO 400 | Corrected |
|---|---|---|
| f/8 | 2 ms | — |
| f/32 | 27 ms | — |
| f/64 | 0.11 sec | — |
| f/128 | 0.44 sec | — |
| f/256 | 1.8 sec | ~1.9 sec |
| Pinhole f/1041 | 10.6 sec | ~16 sec |

Even the pinhole alone on X-ray film needs only ~16 seconds — the speed of the material, not the
optics.
<!-- END optics:lvp-xray -->

---

## 8. Practical Implications

### 8.1 The <!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min -->-Minute Problem

At <!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> minutes per paper exposure, everything is hard:

- A subject cannot stand still that long
- Wind moves foliage, clouds move, shadows rotate
- Temperature drifts during the exposure
- A cloud mid-exposure costs more than its own duration (reciprocity), so the exposure must be extended
  or restarted
- One test image per session, weather permitting

### 8.2 The f/32–f/64 Range with a Lens

At f/32–f/64 a paper exposure runs <!-- BEGIN optics:lvp-f32-64 -->2.0 sec to 10.4 sec<!-- END optics:lvp-f32-64 -->:

- Dozens of images per session
- Subject movement stops being the limit — posing, composition and light take over
- Cloud cover costs seconds, not tens of minutes
- Reciprocity failure is small, so exposure is predictable and repeatable

The trade-off is coverage: a lens fills only a central circle about 300–600mm across, out of the
<!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm -->mm-wide active image ([Lens Options](lens-options.md)).

### 8.3 Two Cameras in One Box

- **Pinhole mode:** the full <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> sq ft image, uniformly soft, long exposures. For
  scenes that do not move — landscape, architecture, long-duration light painting.
- **Lens mode:** a sharp central medallion (Ø 300–600mm) in seconds. For portraits and anything that
  moves; the rest of the plane stays dark.

The [Pinhole Disc Holder](pinhole-disc-holder-report.md) carrier switches between them: four screws and one 5mm hex key.

---

## 9. Source References

| Source | Relevance |
|---|---|
| [Born, M. & Wolf, E., *Principles of Optics*, 7th ed., Cambridge UP, 1999](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics) | Image irradiance, aperture theory |
| [Hecht, E., *Optics*, 5th ed., Pearson, 2017, §5.1, §10.2](https://openlibrary.org/search?q=Hecht+Optics) | Radiometry, pinhole model |
| [Smith, W.J., *Modern Optical Engineering*, 4th ed., McGraw-Hill, 2008, §2.1](https://openlibrary.org/search?q=Smith+Modern+Optical+Engineering) | E = (π/4)L(1/N²)cos⁴θ |
| [Young, M., "Pinhole Optics," *Applied Optics*, Vol. 10, No. 12, 1971, pp. 2763–2767](https://doi.org/10.1364/AO.10.002763) | Peer-reviewed pinhole analysis |
| [Schwarzschild, K., "On the Deviation from the Reciprocity Law in Photography," *ApJ*, Vol. 11, 1900](https://ui.adsabs.harvard.edu/abs/1900ApJ....11...89S) | Reciprocity failure law |
| [Stroebel et al., *Basic Photographic Materials and Processes*, 3rd ed., Focal Press, 2009, Ch. 8](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes) | Schwarzschild p for modern emulsions |
| [Stroebel, L., *View Camera Technique*, 7th ed., Focal Press, 1999, Ch. 6](https://openlibrary.org/search?q=Stroebel+View+Camera+Technique) | f-number exposure, bellows factor |
| [Adams, A., *The Negative*, New York Graphic Society, 1981, Ch. 4](https://openlibrary.org/search?q=Ansel+Adams+The+Negative) | Stops as doublings of exposure |
