<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Pinhole Optics Report

---

## 1. Purpose

The optics that set TBS-001's pinhole size, f-number, exposure and resolution: the formulas, their
sources, and the numbers they give for this camera (§2). The scaling tables (§11) run the same formulas
from 8 × 10 in to 40 × 7 ft, which shows why a container-width focal length works.

The pinhole hardware is the [Pinhole Report](pinhole-report.md); the camera orientation is the
[Container Report §4](container-report.md); the sensitized surface is the
[Photosensitive Plane Options](photosensitive-plane-options.md) report.

---

## 2. TBS-001 Optical Design

In Orientation B the focal length is the container's interior **width**, not the image diagonal. The camera
stays shallow, and the wider angle that comes with it is what keeps the exposure short.

| Parameter | TBS-001 value | Formula / source |
|-----------|---------------|------------------|
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | Pinhole to the film racked fully back: the far rail limit, less the 24.5mm the pinhole sits inboard of the wall |
| Pinhole | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Rayleigh optimum d = 1.9√(fλ) = <!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm at λ = 550nm; within 2% (§5) |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | f / d (§6) |
| Maximum image plane | <!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm --> × <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm | The whole interior long wall |
| Active image | <!-- BEGIN fact:film_plane_width_mm -->4,146<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,957<!-- END fact:film_plane_height_mm -->mm (~<!-- BEGIN fact:image_area_sqft -->87<!-- END fact:image_area_sqft --> sq ft) | The film plane ([Film Plane Report](film-plane-mechanism-report.md)) |
| Field of view (active image) | <!-- BEGIN fact:fov_h_deg -->86<!-- END fact:fov_h_deg -->° H × <!-- BEGIN fact:fov_v_deg -->47<!-- END fact:fov_v_deg -->° V | 2 × arctan(w / 2f) (§10) |
| Resolution limit | <!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm (two-point) — sharp to the eye from <!-- BEGIN fact:pinhole_sharp_view_m -->3<!-- END fact:pinhole_sharp_view_m --> m | Young's measured optimum at φ = fλ/s² = <!-- BEGIN fact:pinhole_phi -->1.06<!-- END fact:pinhole_phi --> (§9) |
| Exposure, cyanotype on muslin | ~30–45 min, full sun | Ware New Cyanotype; no reciprocity correction (§7, §8) |
| Exposure, silver-gelatin RC paper (comparison) | ~<!-- BEGIN fact:paper_exposure_calc_min -->11.8<!-- END fact:paper_exposure_calc_min --> min calculated, ~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min corrected | Sunny-16 scaled, ISO 6, p = 0.85 (§7, §8) |

---

## 3. How a Pinhole Forms an Image

Light travels in straight lines. Each point in the scene sends a narrow cone of light through the hole,
landing as a small spot on the opposite wall; because every scene point lands in a different place, an
image forms — inverted and reversed, but geometrically faithful. There is no lens: the pinhole does not
bend or focus light.

**Plain language:** think of every point in the scene as a flashlight aimed every way at once. The pinhole
passes only the one beam from each that points straight through it, and the far wall collects those
beams into a picture.

**Source:** [Young, M., "Pinhole Optics,"](https://doi.org/10.1364/AO.10.002763) *Applied Optics*, Vol. 10, No. 12, 1971, pp. 2763–2767.
DOI: [10.1364/AO.10.002763](https://doi.org/10.1364/AO.10.002763). Young describes the pinhole as "a useful
and practical device which offers freedom from distortion and virtually infinite depth of field."

---

## 4. What Limits Sharpness

Two effects pull in opposite directions, and the best pinhole balances them.

### 4.1 Geometric Blur (Hole Too Large)

Each scene point projects a spot roughly the size of the hole, so neighboring points overlap. A smaller
hole tightens the spot. **Geometric blur diameter ≈ d**, the pinhole diameter.

### 4.2 Diffraction (Hole Too Small)

Light is also a wave, and a wave spreads as it passes a small opening. The smaller the hole, the wider the
spread, so below a certain size a smaller pinhole makes the image *blurrier*. The spread is the Airy disk:

```
B_diffraction = 2.44 × λ × f / d
```

- `λ` = wavelength (0.00055mm for green light, 550nm)
- `f` = focal length, pinhole to image plane (mm)
- `d` = pinhole diameter (mm)

**Source:** [Born, M. & Wolf, E., *Principles of Optics*](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics), 7th ed., Cambridge University Press, 1999, §8.5
(Fraunhofer diffraction at a circular aperture).

---

## 5. Optimal Pinhole Diameter

### 5.1 Rayleigh Formula

Lord Rayleigh used Fresnel-zone analysis to find the hole size that balances the two blurs:

```
d = 1.9 × √(f × λ)
```

**Source:** [Lord Rayleigh (J.W. Strutt), "On Pin-hole Photography,"](https://www.tandfonline.com/loi/tphm18) *Philosophical Magazine*, Series 5,
Vol. 31, 1891, pp. 87–99. [Taylor & Francis — Philosophical Magazine, Ser. 5](https://www.tandfonline.com/loi/tphm18).

### 5.2 Quadrature Minimum

Adding the two blurs in quadrature and minimizing the total gives a slightly smaller hole:

```
B_total = √(d² + (2.44 × λ × f / d)²)      dB/dd = 0  →  d = √(2.44 × f × λ) = 1.56 × √(f × λ)
```

### 5.3 Which to Use

| Formula | Coefficient | Approach | Tends to favor |
|---------|-------------|----------|----------------|
| Rayleigh | 1.9 | Fresnel-zone analysis | Slightly larger hole, more light |
| Quadrature minimum | 1.56 | Minimize the combined blur | Slightly smaller hole |
| Practical range | 1.2–2.0 | Various | All usable |

Young measured the best resolution at f = s²/λ (s = radius), i.e. d = 2√(fλ), and found 10–20% either
side costs little ([Young (1972)](https://doi.org/10.1119/1.1986624)). The Rayleigh size sits at φ = fλ/s² = 1.11, inside that band.

At TBS-001's focal length the Rayleigh value is <!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm and the quadrature value <!-- BEGIN fact:pinhole_quadrature_mm -->1.73<!-- END fact:pinhole_quadrature_mm -->mm. The pinhole is
**<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm**, within 2% of the Rayleigh value, at φ = <!-- BEGIN fact:pinhole_phi -->1.06<!-- END fact:pinhole_phi -->, also inside Young's band. The
difference is small next to the blur from the muslin weave and the coating.

**Source:** [Renner, E., *Pinhole Photography: Rediscovering a Historic Technique*](https://openlibrary.org/search?q=Renner+Pinhole+Photography), 4th ed., Focal Press,
2009 — the range of coefficients in use and their practical effect.

---

## 6. F-Number

The f-number is the focal length over the aperture diameter:

```
f-number = f / d
```

A lower f-number admits more light and shortens the exposure. A camera lens runs f/1.4–f/22; the pinholes
in this report run about f/400–f/2,500 — 18–110× the f-number of f/22, so roughly 340–13,000× less light.
Exposure scales with the square of the f-number (the aperture's area):

```
t₂ = t₁ × (f-number₂ / f-number₁)²
```

**Source:** [Hecht, E., *Optics*](https://openlibrary.org/search?q=Hecht+Optics), 5th ed., Pearson Education, 2017, Ch. 5 (stops and apertures).

---

## 7. Exposure Time

### 7.1 Sunny-16 Baseline

In bright sun, a correct exposure at f/16 is about 1/ISO seconds — 1/100 s for ISO 100 film.

**Source:** [Peterson, B., *Understanding Exposure*](https://openlibrary.org/search?q=Peterson+Understanding+Exposure), 4th ed., Amphoto Books, 2016.

### 7.2 Scaling to a Pinhole

```
t_film (seconds) = (1/100) × (f-number / 16)²        ISO 100 film, bright sun
```

**Worked example — f/1000** (close to TBS-001's f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->):

```
t_film = (1/100) × (1000 / 16)² ≈ 39 seconds
```

### 7.3 Silver-Gelatin Paper

Enlarging paper (e.g., Ilford Multigrade RC) has an effective daylight speed of about ISO 6:

```
t_paper = t_film × (100 / 6) ≈ 39 s × 16.7 ≈ 11 min
```

At that length the paper suffers reciprocity failure (§8): the corrected exposure is about
**34 min** (3.1×).

**Source:** [Stroebel, L., Compton, J., Current, I., Zakia, R.](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes), *Basic Photographic Materials and Processes*,
3rd ed., Focal Press, 2009, Ch. 8.

### 7.4 Cyanotype (Mike Ware New Cyanotype)

TBS-001 exposes cotton muslin sensitized with the **Mike Ware New Cyanotype** formula. Its effective speed
is about **ISO 2–4**, and as an iron-based process it shows no Schwarzschild reciprocity failure (§8):

```
t_cyanotype = t_film × (100 / ISO)  =  39 s × 25–50  ≈  16 min – 33 min   (no correction)
```

In the field the baseline at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> is **~30–45 minutes** in full sun, the longer end
reflecting real UV and sky below ideal Sunny-16. With no reciprocity penalty, that lands close to the
corrected paper exposure despite paper's higher nominal speed — which is what makes a <!-- BEGIN fact:image_area_sqft -->87<!-- END fact:image_area_sqft --> sq ft exposure
practical in one session.

**Source:** [Ware, M., *Cyanotype: the History, Science and Art of Photographic Printing in Prussian Blue*](https://openlibrary.org/search?q=Ware+Cyanotype+Prussian+Blue),
1999; [New Cyanotype process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html).

---

## 8. Reciprocity Failure

### 8.1 What It Is

The reciprocity law says any light intensity × time with the same product gives the same result
(H = I × t). Silver-halide materials break this law at long exposures — **reciprocity failure**, or the
**Schwarzschild effect** — and need more exposure than the calculation predicts.

**Plain language:** the longer the exposure, the less efficiently paper collects light. A calculated
30 minutes can need well over an hour.

**Source:** [Schwarzschild, K., "On the Deviation from the Reciprocity Law in Photography,"](https://ui.adsabs.harvard.edu/abs/1900ApJ....11...89S) *The
Astrophysical Journal*, Vol. 11, 1900, pp. 89–91. [NASA ADS](https://ui.adsabs.harvard.edu/abs/1900ApJ....11...89S)

### 8.2 Schwarzschild Law

```
H = E × t^p          t_corrected = t_calculated^(1/p)
```

- `H` = effective exposure; `E` = illuminance; `t` = time (seconds)
- `p` = Schwarzschild exponent: 1.0 is ideal; silver-gelatin paper at long exposures runs ~0.75–0.90

With p = 0.85 (a representative RC-paper value), t_corrected = t^1.176, so the multiplier grows with time:

| Calculated exposure | Multiplier (p = 0.85) | Corrected exposure |
|---------------------|-----------------------|--------------------|
| 10 sec | 1.50× | 15 sec |
| 30 sec | 1.82× | 55 sec |
| 1 min | 2.06× | 2 min 4 sec |
| 2 min | 2.33× | 4 min 39 sec |
| 5 min | 2.74× | 14 min |
| 10 min | 3.09× | 31 min |
| 20 min | 3.49× | 1 hr 10 min |
| 35 min | 3.86× | 2 hr 15 min |
| 1 hr | 4.24× | 4 hr 15 min |
| 2 hr | 4.79× | 9 hr 35 min |

> **Caveat:** p varies by product and lot and cannot be predicted reliably. p = 0.85 is a starting
> estimate; a paper lot must be tested at the working exposure range before a large-format exposure.
> **Source:** [Stroebel et al. (2009)](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes), Ch. 8.

### 8.3 By Process

| Process | Reciprocity failure | Notes |
|---------|---------------------|-------|
| Silver-gelatin RC paper | Moderate | p ≈ 0.80–0.90; test required |
| Silver-gelatin FB paper | Moderate to severe | Generally worse than RC at long exposures |
| Cyanotype | None in practice | Iron-based; response stays close to linear at long exposures |
| Digital (CMOS sensor) | None | Linear at any exposure |

---

## 9. Resolution and Viewing Distance

### 9.1 Resolution Limit

For a lens, the finest resolvable separation is the Airy radius, r = 1.22 λf / d. A pinhole is not
diffraction-limited in that simple sense: near its optimum it sits between the ray-optics shadow (limit
1.5 × the radius s) and the far-field Airy spot. Young measured it directly, in units of s against the
normalized focal length φ = fλ / s²:

```
Measured two-point resolution limit ≈ 0.8 × s     at φ ≈ 1      (1.5 s below φ ≈ 0.6; 0.61 λf/s above φ ≈ 1.3)
```

A Rayleigh-sized pinhole (d = 1.9√(fλ)) sits at φ = 1.11, and TBS-001's at φ = <!-- BEGIN fact:pinhole_phi -->1.06<!-- END fact:pinhole_phi -->. Both are near the optimum,
so the resolution limit is ≈ 0.8 × d/2 = 0.4 d — for TBS-001, **<!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm**. As line pairs, lp/mm ≈ 1 / (2 × limit) = 1 / (0.8 d) — <!-- BEGIN fact:pinhole_resolution_lpmm -->0.58<!-- END fact:pinhole_resolution_lpmm --> lp/mm.

**Source:** [Young, M., "Pinhole Imagery,"](https://doi.org/10.1119/1.1986624) *American Journal of Physics*, Vol. 40, 1972,
pp. 715–720, Fig. 7 (measured with 160–760µm pinholes).

### 9.2 What the Eye Needs

Normal (20/20) vision resolves about 1 arcminute per line — 30 line pairs per degree. A print viewed from
distance D (mm) therefore looks sharp when its resolution is at least:

```
Required lp/mm ≈ 1,719 / D          (1,719 = 3,438 arcmin per radian ÷ 2 arcmin per line pair)
```

| Viewing distance | Required resolution |
|------------------|---------------------|
| 25 cm (reading) | 6.9 lp/mm |
| 1 m (close inspection) | 1.7 lp/mm |
| 3 m (gallery) | 0.57 lp/mm |
| 5 m | 0.34 lp/mm |
| 10 m | 0.17 lp/mm |

**Source:** [Visual acuity — Wikipedia](https://en.wikipedia.org/wiki/Visual_acuity) (20/20 = 1 arcminute
minimum angle of resolution).

### 9.3 Adequacy

| Format | Resolution (lp/mm) | Sharp to the eye from |
|--------|--------------------|-----------------------|
| 8 × 10 in | 1.56 | 1.1 m |
| 16 × 20 in | 1.10 | 1.6 m |
| 4 × 5 ft | 0.64 | 2.7 m |
| 10 × 7 ft | 0.46 | 3.7 m |
| 20 × 7 ft | 0.35 | 4.9 m |
| 40 × 7 ft | 0.25 | 6.8 m |
| **TBS-001 (active image)** | **<!-- BEGIN fact:pinhole_resolution_lpmm -->0.58<!-- END fact:pinhole_resolution_lpmm -->** | **<!-- BEGIN fact:pinhole_sharp_view_m -->3<!-- END fact:pinhole_sharp_view_m --> m** |

The pinhole's resolution is not the constraint for large-format work: a mural-sized print is viewed
from several meters, where its resolution already exceeds what the eye can see. The practical limits are
pinhole edge quality, vibration during the exposure, and coating evenness.

---

## 10. Field of View

```
Angle of view (horizontal) = 2 × arctan(image_width / (2 × f))
```

When the focal length equals the image diagonal, the diagonal angle is about 53°, close to normal human
vision — the "normal" perspective. A shorter focal length is wide-angle; a longer one is telephoto.

A normal focal length needs a camera as deep as the image diagonal — about 21 ft for a 20 × 7 ft image.
A shorter focal length gives a wide-angle view from a manageable structure, with a smaller pinhole, a
lower f-number and a shorter exposure (Table 4). TBS-001 is that trade at its limit: the container's width
is the focal length.

---

## 11. Scaling Tables

**Basis:** focal length = image diagonal (the "normal" ~53° diagonal view) in Tables 1–3; Table 4 varies
it. "Bright sun" = Sunny-16; overcast is ~3–4 stops less light (4–8× longer). Corrected paper times use
p = 0.85 (§8) and are estimates to verify by test. Cyanotype has no correction: it scales with the square
of the f-number from the f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> baseline (§7.4). d = pinhole diameter; lp/mm = line pairs
per millimeter; paper = silver-gelatin enlarging paper (~ISO 6).

### Table 1: Small and Medium Format (8 × 10 in to 30 × 40 in)

Conventional large-format photography through oversized darkroom work; a single sheet of paper covers
each size.

| Format | Dimensions (mm) | Focal length (mm) | Rayleigh d | Quadrature d | f-number | Resolution (lp/mm) |
|--------|-----------------|-------------------|------------|--------------|----------|--------------------|
| 8 × 10 in | 203 × 254 | 325 | **0.80mm** | 0.66mm | f/405 | 1.56 |
| 11 × 14 in | 279 × 356 | 452 | **0.95mm** | 0.78mm | f/477 | 1.32 |
| 16 × 20 in | 406 × 508 | 650 | **1.14mm** | 0.93mm | f/572 | 1.10 |
| 20 × 24 in | 508 × 610 | 794 | **1.26mm** | 1.03mm | f/632 | 0.99 |
| 24 × 30 in | 610 × 762 | 976 | **1.39mm** | 1.14mm | f/701 | 0.90 |
| 30 × 40 in | 762 × 1,016 | 1,270 | **1.59mm** | 1.30mm | f/800 | 0.79 |

| Format | f-number | ISO 100 film, bright sun | Paper, calculated | Paper, corrected (p = 0.85) |
|--------|----------|--------------------------|-------------------|-----------------------------|
| 8 × 10 in | f/405 | 6 sec | 1 min 47 sec | **4 min 3 sec** |
| 11 × 14 in | f/477 | 9 sec | 2 min 28 sec | **5 min 58 sec** |
| 16 × 20 in | f/572 | 13 sec | 3 min 33 sec | **9 min 9 sec** |
| 20 × 24 in | f/632 | 16 sec | 4 min 20 sec | **12 min** |
| 24 × 30 in | f/701 | 19 sec | 5 min 20 sec | **15 min** |
| 30 × 40 in | f/800 | 25 sec | 6 min 56 sec | **20 min** |

### Table 2: Large Format (4 × 5 ft to 10 × 7 ft)

No single sheet covers the image plane: it takes multiple panels or a continuous coated substrate
(TBS-001: sensitized muslin). Reciprocity failure becomes a major design factor for paper.

| Format | Dimensions (mm) | Focal length (mm) | Rayleigh d | Quadrature d | f-number | Resolution (lp/mm) |
|--------|-----------------|-------------------|------------|--------------|----------|--------------------|
| 4 × 5 ft | 1,219 × 1,524 | 1,952 (6.4 ft) | **1.97mm** | 1.62mm | f/991 | 0.63 |
| 5 × 7 ft | 1,524 × 2,134 | 2,622 (8.6 ft) | **2.28mm** | 1.87mm | f/1149 | 0.55 |
| 8 × 7 ft | 2,438 × 2,134 | 3,240 (10.6 ft) | **2.54mm** | 2.08mm | f/1277 | 0.49 |
| 10 × 7 ft | 3,048 × 2,134 | 3,721 (12.2 ft) | **2.72mm** | 2.23mm | f/1369 | 0.46 |

| Format | f-number | ISO 100 film, bright sun | Paper, calculated | Paper, corrected (p = 0.85) |
|--------|----------|--------------------------|-------------------|-----------------------------|
| 4 × 5 ft | f/991 | 38 sec | 11 min | **33 min** |
| 5 × 7 ft | f/1149 | 52 sec | 14 min | **47 min** |
| 8 × 7 ft | f/1277 | 1 min 4 sec | 18 min | **1 hr 1 min** |
| 10 × 7 ft | f/1369 | 1 min 13 sec | 20 min | **1 hr 11 min** |

### Table 3: Very Large Format (20 × 7 ft to 40 × 7 ft)

At this scale a diagonal focal length needs an impractically deep camera (Table 4).

| Format | Dimensions (mm) | Focal length (mm) | Rayleigh d | Quadrature d | f-number | Resolution (lp/mm) |
|--------|-----------------|-------------------|------------|--------------|----------|--------------------|
| 20 × 7 ft | 6,096 × 2,134 | 6,459 (21.2 ft) | **3.58mm** | 2.94mm | f/1804 | 0.35 |
| 30 × 7 ft | 9,144 × 2,134 | 9,390 (30.8 ft) | **4.32mm** | 3.55mm | f/2175 | 0.29 |
| 40 × 7 ft | 12,192 × 2,134 | 12,377 (40.6 ft) | **4.96mm** | 4.07mm | f/2497 | 0.25 |

| Format | f-number | ISO 100 film, bright sun | Paper, calculated | Paper, corrected (p = 0.85) |
|--------|----------|--------------------------|-------------------|-----------------------------|
| 20 × 7 ft | f/1804 | 2 min 7 sec | 35 min | **2 hr 16 min** |
| 30 × 7 ft | f/2175 | 3 min 5 sec | 51 min | **3 hr 32 min** |
| 40 × 7 ft | f/2497 | 4 min 4 sec | 1 hr 8 min | **4 hr 53 min** |

> **40 × 7 ft at f/2497:** a ~4 hr 53 min corrected paper exposure is beyond a
> single outdoor session. The options are a shorter focal length (lower f-number), a process without
> reciprocity failure (cyanotype), or digital capture.

### Table 4: Focal Length Trade-Off at 20 × 7 ft

The same 20 × 7 ft (6,096 × 2,134mm) image plane at four focal lengths:

| Focal length | Camera depth | Angle of view (horizontal) | Rayleigh d | f-number | Paper, calculated | Paper, corrected |
|--------------|--------------|----------------------------|------------|----------|-------------------|------------------|
| 6,459mm (21.2 ft) | ~21.2 ft | 51° (normal) | 3.58mm | f/1804 | 35 min | **2 hr 16 min** |
| 4,572mm (15.0 ft) | ~15.0 ft | 67° (wide) | 3.01mm | f/1517 | 25 min | **1 hr 31 min** |
| 3,048mm (10.0 ft) | ~10.0 ft | 90° (ultra-wide) | 2.46mm | f/1239 | 17 min | **56 min** |
| 2,134mm (7.0 ft) | ~7.0 ft | 110° (extreme wide) | 2.06mm | f/1037 | 12 min | **37 min** |

**Key point:** a 7 ft focal length instead of 21 ft cuts the corrected paper exposure from
~2 hr 16 min to ~37 min (~3.7×) and the camera depth from ~21 ft to
~7 ft. The cost is a much wider, more stretched perspective (110° horizontal against
51°).

---

## 12. Source References

| # | Source | Link |
|---|--------|------|
| 1 | Rayleigh, J.W.S., "On Pin-hole Photography," *Philosophical Magazine*, Ser. 5, Vol. 31, 1891, pp. 87–99 | [tandfonline.com](https://www.tandfonline.com/loi/tphm18) |
| 2 | Young, M., "Pinhole Optics," *Applied Optics*, Vol. 10, No. 12, 1971, pp. 2763–2767 | [doi.org/10.1364/AO.10.002763](https://doi.org/10.1364/AO.10.002763) |
| 2a | Young, M., "Pinhole Imagery," *American Journal of Physics*, Vol. 40, 1972, pp. 715–720 — measured resolution limit | [doi.org/10.1119/1.1986624](https://doi.org/10.1119/1.1986624) |
| 3 | Born, M. & Wolf, E., *Principles of Optics*, 7th ed., Cambridge University Press, 1999 | [catalog](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics) |
| 4 | Hecht, E., *Optics*, 5th ed., Pearson Education, 2017 | [catalog](https://openlibrary.org/search?q=Hecht+Optics) |
| 5 | Schwarzschild, K., "On the Deviation from the Reciprocity Law in Photography," *The Astrophysical Journal*, Vol. 11, 1900, pp. 89–91 | [NASA ADS](https://ui.adsabs.harvard.edu/abs/1900ApJ....11...89S) |
| 6 | Stroebel, L., Compton, J., Current, I., Zakia, R., *Basic Photographic Materials and Processes*, 3rd ed., Focal Press, 2009 | [catalog](https://openlibrary.org/search?q=Basic+Photographic+Materials+and+Processes) |
| 7 | Renner, E., *Pinhole Photography: Rediscovering a Historic Technique*, 4th ed., Focal Press, 2009 | [catalog](https://openlibrary.org/search?q=Renner+Pinhole+Photography) |
| 8 | Peterson, B., *Understanding Exposure*, 4th ed., Amphoto Books, 2016 | [catalog](https://openlibrary.org/search?q=Peterson+Understanding+Exposure) |
| 9 | Ware, M., *Cyanotype: the History, Science and Art of Photographic Printing in Prussian Blue*, 1999; New Cyanotype process | [mikeware.co.uk](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html) |
| 10 | Visual acuity (20/20 = 1 arcminute minimum angle of resolution) | [Wikipedia](https://en.wikipedia.org/wiki/Visual_acuity) |

---

## 13. Quick-Reference Formulas

| Quantity | Formula | Units |
|----------|---------|-------|
| Optimal pinhole (Rayleigh) | d = 1.9 × √(f × 0.00055) | mm |
| Optimal pinhole (quadrature minimum) | d = 1.56 × √(f × 0.00055) | mm |
| f-number | N = f / d | — |
| Exposure, ISO 100 film, bright sun | t = (N / 16)² / 100 | seconds |
| Exposure, silver-gelatin paper (~ISO 6) | t = above × 16.7 | seconds |
| Reciprocity-corrected (silver gelatin) | t_corrected = t^(1/0.85) | seconds |
| Exposure, cyanotype (ISO ~2–4) | t = film time × 25–50, no correction | seconds |
| Resolution limit, Rayleigh-sized pinhole (Young, measured) | ≈ 0.4 × d (two-point); lp/mm ≈ 1 / (0.8 d) | mm |
| Resolution the eye needs at distance D | R ≈ 1,719 / D | lp/mm (D in mm) |
| Airy disk radius | r = 1.22 × 0.00055 × f / d | mm |
| Angle of view (horizontal) | θ = 2 × arctan(width / (2 × f)) | degrees |

---

## 14. Glossary

**Airy disk:** the circular spot of light formed when light diffracts through a small circular aperture,
named for the astronomer George Airy, who described it in 1835.

**Diffraction:** the spreading of a wave as it passes a small opening or an edge. The smaller the opening,
the more it spreads.

**f-number (f-stop):** focal length over aperture diameter. Lower = more light = shorter exposure. A pinhole
at f/1600 admits 10,000× less light than a lens at f/16.

**Focal length:** the distance from the pinhole to the image plane — in a pinhole camera, the depth of the
box.

**Fresnel zones:** concentric rings on a wavefront that alternately reinforce and cancel in a diffraction
pattern. Rayleigh sized the pinhole by how much of them it admits.

**Reciprocity failure:** the breakdown of "double the time = double the exposure" at long exposures, where
silver-halide materials need disproportionately more time.

**Resolution (lp/mm):** how much fine detail is captured — the number of black-and-white line pairs per
millimeter that can just be told apart.

**Schwarzschild exponent (p):** how severe a material's reciprocity failure is. p = 1.0 is none; typical
photographic paper is 0.80–0.90.
