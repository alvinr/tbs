<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Container Optics — Depth of Field, Magnification & Subject Distance

---

## 1. Purpose

How sharp a subject renders, how large it lands on the image, and how close it can stand — for TBS-001's
20 ft container in Orientation B. The pinhole formulas and exposure are the
[Pinhole Optics Report](pinhole-optics-report.md); the orientation choice is the
[Container Report §4](container-report.md).

| Parameter | Value | Source |
|-----------|-------|--------|
| Focal length (f) | **<!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm** | Container interior width less the 24.5mm pinhole inset |
| Pinhole (d) | **<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm** | Rayleigh, d = 1.9 × √(fλ) ([Pinhole Optics §5](pinhole-optics-report.md)) |
| f-number (N) | **f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number -->** | N = f / d |
| Active image | <!-- BEGIN fact:film_plane_width_mm -->4,389<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm -->mm (<!-- BEGIN fact:film_plane_width_ftin -->14'5"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'10"<!-- END fact:film_plane_height_ftin -->) | The film plane |
| Wavelength (λ) | 0.00055mm (550nm) | Green-light reference |

---

## 2. Why a Pinhole's Depth of Field Is Not Infinite

"Infinite depth of field" is a useful shorthand, but incomplete. A pinhole has no lens and so no plane of
focus — every subject distance forms an image — but how *sharp* that image is depends on distance.

A point at distance u does not land as a point. Its light passes through the whole width of the pinhole,
so it lands as a disk — the **blur circle** — and the nearer the subject, the more its rays diverge
across the hole and the bigger that disk.

**Source:** Young, M., "Pinhole Optics," *Applied Optics*, Vol. 10, No. 12, 1971.
DOI: [10.1364/AO.10.002763](https://doi.org/10.1364/AO.10.002763)

---

## 3. The Blur Formula

By similar triangles, the blur circle at subject distance u is:

```
B = d × (1 + f / u)
```

- `B` = blur circle diameter on the image plane (mm)
- `d` = pinhole diameter (mm)
- `f` = focal length, pinhole to image plane (mm)
- `u` = subject distance, subject to pinhole (mm)

**Source:** Young (1971).

### 3.1 What It Says

1. **u → ∞:** B → d. The blur never drops below the pinhole diameter — 2.15mm here.
2. **u → 0:** B → ∞. Very close subjects blur heavily.
3. **u = f:** B = **2d**, twice the pinhole diameter.
4. **The pinhole is always soft** by lens standards. A 2.15mm blur would ruin a 4 × 5 in print; on a
   14 ft print it disappears once the viewer stands back (§5).

### 3.2 Diffraction on Top

Diffraction adds its own spread at every distance:

```
B_diffraction = 2.44 × λ × f / d = 2.44 × 0.00055 × 2337.5 / 2.15 = 1.46mm
```

The Rayleigh pinhole balances the two, so the total blur at infinity is about:

```
B_total = √(d² + B_diffraction²) = √(2.15² + 1.46²) = 2.60mm
```

That is the camera's **minimum blur**. At finite distances the geometric term grows and dominates, so
B = d × (1 + f/u) is a good working estimate beyond ~5 m.

---

## 4. Blur at Every Distance

| Subject distance (u) | Blur circle (B) | B / d | Visibility |
|---|---|---|---|
| 0.5 m | **12.2mm** | 5.67× | Visible smear from any viewing distance |
| 1 m | **7.2mm** | 3.34× | Visibly soft from any viewing distance |
| 2 m | **4.7mm** | 2.17× | Soft; resolvable to a viewer within ~16 m |
| 3 m | **3.8mm** | 1.78× | Resolvable to a viewer within ~13 m |
| 5 m | **3.2mm** | 1.47× | Resolvable to a viewer within ~11 m |
| 10 m | **2.7mm** | 1.23× | Resolvable to a viewer within ~9 m |
| 20 m | **2.4mm** | 1.12× | Within 10% of the minimum |
| 50 m | **2.3mm** | 1.05× | Indistinguishable from infinity |
| 100 m | **2.2mm** | 1.02× | Indistinguishable from infinity |
| ∞ | **2.15mm** | 1.00× | Geometric minimum |

*B = 2.15 × (1 + 2337.5 / u), u in mm. "Resolvable" uses 1 arcminute visual acuity (§5): a viewer at D
resolves a feature of D / 3,438.*

---

## 5. Depth of Field

### 5.1 Definition for a Pinhole

For a lens, depth of field (DoF) is the range of distances whose blur stays under an acceptable circle of
confusion, c. A pinhole's blur is never below d, so:

- **Far limit:** always infinity (B → d)
- **Near limit:** the nearest distance where B ≤ c

```
u_near = d × f / (c − d)        valid only when c > d
```

If c ≤ d, no distance qualifies.

### 5.2 Choosing c: the Viewing Distance

c is set by how far the viewer stands from the print, not by the camera. The eye resolves about
1 arcminute (1/3,438 rad), so a viewer at distance D resolves features of D / 3,438:

| Viewing distance | Smallest resolvable feature = c | Near DoF limit |
|---|---|---|
| 1 m | 0.29mm | c < d — **never sharp to this viewer** |
| 3 m | 0.87mm | c < d — **never sharp to this viewer** |
| 5 m | 1.45mm | c < d — **never sharp to this viewer** |
| 8 m | 2.33mm | u_near = 2.15×2337.5/(2.33−2.15) = **28.4 m** |
| 10 m | 2.91mm | u_near = 2.15×2337.5/(2.91−2.15) = **6.6 m** |
| 15 m | 4.36mm | u_near = 2.15×2337.5/(4.36−2.15) = **2.3 m** |
| 20 m | 5.82mm | u_near = 2.15×2337.5/(5.82−2.15) = **1.4 m** |

**Reading this table:** a viewer 10 m from the print resolves 2.91mm. The minimum blur is 2.15mm, so
subjects at least 6.6 m from the camera look as sharp as infinity to that viewer; nearer ones look
softer. Closer than ~7.4 m, a viewer can see the pinhole's blur at any subject distance.

### 5.3 Rule of Thumb

Pinhole practice holds that **subjects closer than 3–10× the focal length look noticeably soft.** For
f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm:

- **3 × f = 7.0 m (23 ft):** softness starts to show
- **10 × f = 23.4 m (77 ft):** indistinguishable from infinity (B within 10% of d)

**Source:** Stinson Photography, "Pinhole Pro and the Optics of Pinhole Cameras," 2018.
[stinsonphotography.wordpress.com](https://stinsonphotography.wordpress.com/2018/07/16/pinhole-pro-and-the-optics-of-pinhole-cameras/)

### 5.4 Zones

| Zone | Subject distance | Sharpness |
|------|------------------|-----------|
| 1 | 0–2 m | Severe blur; impressionistic |
| 2 | 2–7 m | Noticeably soft; painterly |
| 3 | 7–23 m | Slightly soft; detail present |
| 4 | 23 m–∞ | **Effectively sharp** |

> **For this project:** a subject beyond ~23 m renders effectively sharp. For a fixed outdoor camera —
> landscape and architecture — buildings, horizons and skylines all fall in Zone 4, so "infinite depth of
> field" holds for most real use.

---

## 6. Magnification

### 6.1 The Formula

The lateral magnification is purely geometric:

```
M = f / u
```

The image is **inverted** (upside down and mirror-reversed); |M| gives the size ratio.

| Subject distance (u) | Magnification (M) | Image vs subject |
|---|---|---|
| 0.5 m | 4.67× | 4.67× larger |
| 1 m | 2.34× | 2.34× larger |
| **2.34 m (= f)** | 1× | **1:1 — life-size** |
| 3 m | 0.779× | 78% of subject size |
| 5 m | 0.468× | 47% of subject size |
| 10 m | 0.234× | 23% of subject size |
| 20 m | 0.117× | 12% of subject size |
| 50 m | 0.0467× | 4.7% of subject size |
| 100 m | 0.0234× | 2.3% of subject size |

### 6.2 What Fits in the Frame

The active image is <!-- BEGIN fact:film_plane_width_mm -->4,389<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm -->mm. The slice of the world it captures at distance u is:

```
Scene width = image width × (u / f)        Scene height = image height × (u / f)
```

| Subject distance | Scene width in frame | Scene height in frame |
|---|---|---|
| 2 m | 3.8 m (12 ft) | 1.8 m (6 ft) |
| 5 m | 9.4 m (31 ft) | 4.5 m (15 ft) |
| 10 m | 18.8 m (62 ft) | 9.0 m (29 ft) |
| 20 m | 37.6 m (123 ft) | 17.9 m (59 ft) |
| 50 m | 93.9 m (308 ft) | 44.8 m (147 ft) |
| 100 m | 187.8 m (616 ft) | 89.6 m (294 ft) |

**Example — a 15 m building at 50 m:** image height = 15,000 × (2337.5 / 50,000) = **701mm**,
33% of the image height.

**Example — a 1.8 m person at 5 m:** image height = 1,800 × (2337.5 / 5,000) = **842mm**,
40% of the image height.

### 6.3 The 1:1 Point

At u = f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm (about **7 ft 8 in**) subjects project life-size: a person standing 7'8" from the pinhole
appears life-size on the far interior wall. Nearer than that, subjects are **magnified**; an object against
the outside of the wall approaches macro scale.

---

## 7. Minimum Subject Distance

"Minimum distance" has four useful meanings, each with a different answer.

### 7.1 Physical

The subject is outside the wall, so the physical minimum is the wall itself. The side wall's corrugation
is up to 30mm deep, so a subject can come within
~50mm of the pinhole — M ≈ 47×, an extreme macro regime whose image is a vast, blurred field of
light.

### 7.2 Recognizable Image

- **2 m:** B = 4.7mm, M = 1.17×. A soft but recognizable image of a person or object.
- **1 m:** B = 7.2mm, M = 2.34×. Heavily soft; impressionistic but recognizable.

**Practical minimum for a recognizable image: ~1–2 m.**

### 7.3 Acceptable Sharpness

The DoF near limit (§5.2), set by how close the viewer stands:

| Viewing distance | Max acceptable c | Minimum subject distance |
|---|---|---|
| 5 m (gallery) | 1.45mm | c < d — **none qualifies** |
| 8 m (large gallery) | 2.33mm | **28.4 m (93 ft)** |
| 10 m (outdoor display) | 2.91mm | **6.6 m (22 ft)** |
| 15 m (across a plaza) | 4.36mm | **2.3 m (7.5 ft)** |

A print examined from 5 m never looks lens-sharp: the pinhole's blur is always bigger than that viewer can
resolve. A print seen from 15 m or more looks sharp for any subject from 2.3 m out.

### 7.4 Fitting the Frame

A subject of height h fills the <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm -->mm image height when h × f / u ≤ 2,094, i.e. u ≥ h × f / 2,094:

| Subject | Height | Minimum distance to fit |
|---|---|---|
| Person | 1.8 m | **2.01 m (6.6 ft)** |
| Truck or bus | 4.5 m | **5.02 m (16.5 ft)** |
| Building | 10 m | **11.16 m (36.6 ft)** |

---

## 8. Minimum Distance Summary

| Criterion | Minimum distance | Notes |
|-----------|------------------|-------|
| Physical | ~50mm (2 in) | Subject against the exterior wall |
| Recognizable image | **~1 m (3.3 ft)** | Heavily soft but identifiable |
| Person fits in frame (1.8 m) | **2.0 m (6.6 ft)** | Image ≤ active height |
| Acceptable sharpness, 10 m viewing | **6.6 m (21.7 ft)** | B ≤ 2.91mm |
| Acceptable sharpness, 8 m viewing | **28.4 m (93.2 ft)** | B ≤ 2.33mm |
| Sharp by any standard (B ≤ 1.1d) | **~23 m (77 ft)** | Blur within 10% of minimum |

**Operating minimum:** for a primary subject meant to read sharp from a normal 5–10 m viewing distance,
place it **at least 7–10 m from the pinhole wall**. Nearer subjects are a deliberate soft foreground.

---

## 9. The Other Container Proposals

The 20 ft and 40 ft containers share the same width (<!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm), so
**Proposals 1, 2 and 4 have identical depth of field, magnification and minimum distances.** Only
Proposal 3 (end-to-end, f = 12,013mm) differs ([Container Report §6](container-report.md)).

| Parameter | Proposals 1, 2, 4 (f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm) | Proposal 3 (f = 12,013mm) |
|-----------|-------------------------------|---------------------------|
| Pinhole diameter | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | 4.87mm |
| f-number | f/<!-- BEGIN fact:f_number -->1087<!-- END fact:f_number --> | f/2467 |
| Minimum blur (at ∞) | **2.15mm** | **4.87mm** |
| 1:1 magnification distance | **2.34 m** | **12.0 m** |
| Near DoF (c = 3mm) | **5.9 m** | Not achievable (3 < 4.87) |
| Near DoF (c = 6mm) | **1.3 m** | **51.8 m** |
| Near DoF (c = 10mm) | **0.64 m** | **11.4 m** |
| "All sharp" distance (10 × f) | **~23 m** | **~120 m** |

With a 4.87mm minimum blur, Proposal 3's subjects must be beyond ~120 m to come within 10% of
it: close and mid-range subjects render far softer than in Proposals 1 and 2.

---

## 10. Visual Summary

```
TBS-001 — DEPTH OF FIELD ZONES (f = 2337.5mm, d = 2.15mm)

Distance from pinhole:
│
0 m ──── PHYSICAL MINIMUM (subject at the wall)
│          Blur: extreme; Magnification: extreme
│
1 m ──── Recognizable image
│          Blur: 7.2mm; Magnification: 2.3×
│
2.0 m ── Person (1.8 m) fits the frame
│          Blur: 4.7mm; Magnification: 1.17×
│
2.34 m ─ 1:1 MAGNIFICATION (life-size)
│          Blur: 4.3mm; Magnification: 1.0×
│
6.6 m ── MINIMUM SHARP DISTANCE (10 m viewing, 2.91mm c)
│          Blur: 2.9mm; Magnification: 0.35×
│
23 m ─── "EFFECTIVELY SHARP" BEGINS
│          Blur: 2.4mm (10% above minimum)
│
∞ ────── Maximum sharpness
           Blur: 2.15mm (geometric minimum)
```

---

## 11. Source References

| Source | Application |
|--------|-------------|
| Young, M., "Pinhole Optics," *Applied Optics*, Vol. 10, No. 12, 1971. DOI: [10.1364/AO.10.002763](https://doi.org/10.1364/AO.10.002763) | Blur geometry; depth of field in pinhole cameras |
| Rayleigh, J.W.S., *Philosophical Magazine* Ser. 5, Vol. 31, 1891. [Taylor & Francis](https://www.tandfonline.com/loi/tphm18) | Pinhole diameter, d = 2.15mm |
| Born, M. & Wolf, E., *Principles of Optics*, 7th ed., Cambridge UP, 1999. [Library catalog](https://openlibrary.org/search?q=Born+Wolf+Principles+of+Optics) | Airy-disk diffraction spread |
| Stinson Photography, "Pinhole Pro and the Optics of Pinhole Cameras," 2018. [stinsonphotography.wordpress.com](https://stinsonphotography.wordpress.com/2018/07/16/pinhole-pro-and-the-optics-of-pinhole-cameras/) | 3–10 × focal length rule of thumb |
| [Photrio — circle of confusion and hyperfocal distance of a pinhole camera](https://www.photrio.com/forum/threads/circle-of-confusion-and-hyperfocal-distance-of-a-pinhole-camera.15715/) | Practitioner CoC discussion |
| [Visual acuity — Wikipedia](https://en.wikipedia.org/wiki/Visual_acuity) | 1 arcminute resolution of normal vision |
