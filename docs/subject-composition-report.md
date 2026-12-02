<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Subject Composition — Depth of Field, Magnification & Subject Distance

---

## 1. Purpose

Where to place a subject: how sharp it renders, how large it lands on the image, and how close it can
stand — for TBS-001's fixed geometry. The operator applies it at site setup
([Operating Manual §4, step 1.1.3](operating-manual.md)). The pinhole formulas and exposure are the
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
focus — every subject distance forms an image — but how *sharp* that image is depends on distance. A point
does not land as a point but as a small spot, and the nearer the subject, the bigger the spot.

**Source:** [Young, M., "Pinhole Imagery,"](https://doi.org/10.1119/1.1986624) *American Journal of Physics*, Vol. 40, 1972,
pp. 715–720.

---

## 3. The Resolution Limit

### 3.1 Young's Measured Curve

Young measures sharpness as the **two-point resolution limit** — the smallest separation at which two
points still read as two — in units of the pinhole radius s, against the normalized focal length
φ = fλ / s². Two regimes bound it:

- **Large pinhole (ray optics):** each point images as the pinhole's own shadow; resolution limit = 1.5 s.
- **Small pinhole (far-field diffraction):** resolution limit = 0.61 λf / s.

His measurements follow 1.5 s up to φ ≈ 0.6, then **fall below the pinhole radius to ≈ 0.8 s at
φ ≈ 1**, where the pinhole acts as a single-zone Fresnel zone plate and focuses the light slightly, then
rise along the diffraction line. A pinhole within 10–20% of φ = 1 performs near that optimum.

TBS-001: s = 1.075mm, s²/λ = 2,101mm, so **φ = <!-- BEGIN fact:pinhole_phi -->1.11<!-- END fact:pinhole_phi -->** — within Young's tolerance. For a distant subject the
resolution limit is 0.8 × 1.075 = **<!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm**.

**Source:** [Young (1972)](https://doi.org/10.1119/1.1986624), Fig. 7 and text.

### 3.2 Near Subjects

Young's curve is for a subject at infinity. A subject at distance u is handled by the Fresnel-zone
substitution f → uf / (u + f) in φ, and the image-plane spot scaled by (1 + f/u):

```
Resolution limit at u  =  (1 + f/u) × s × R(φ_u)        φ_u = [u·f / (u + f)] × λ / s²
```

It reproduces both of Young's limits: the ray-optics shadow grows as (1 + f/u), and the far-field spot does
not depend on u. As the subject comes closer, φ_u drops below 1, the pinhole leaves its optimum and moves
toward the shadow regime — so near subjects soften faster than distance alone predicts.

---

## 4. Resolution at Every Distance

A viewer resolves about 1 arcminute ([Pinhole Optics §9.2](pinhole-optics-report.md)): a feature of
D / 3,438 at distance D. Any viewer nearer than the last column can see the softness; farther away, the
image reads sharp.

| Subject distance (u) | Resolution limit | vs ∞ | Sharp to viewers beyond |
|---|---|---|---|
| 0.5 m | **9.15mm** | 10.6× | 31.5 m |
| 1 m | **5.38mm** | 6.3× | 18.5 m |
| 2 m | **3.50mm** | 4.1× | 12.0 m |
| 3 m | **2.78mm** | 3.2× | 9.6 m |
| 5 m | **1.93mm** | 2.2× | 6.6 m |
| 7 m | **1.56mm** | 1.8× | 5.4 m |
| 10 m | **1.29mm** | 1.5× | 4.4 m |
| 20 m | **0.97mm** | 1.1× | 3.3 m |
| 50 m | **0.90mm** | 1.0× | 3.1 m |
| 100 m | **0.88mm** | 1.0× | 3.0 m |
| ∞ | **<!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm** | 1.0× | <!-- BEGIN fact:pinhole_sharp_view_m -->3<!-- END fact:pinhole_sharp_view_m --> m |

*Resolution limit per §3.2 with R(φ) from [Young (1972)](https://doi.org/10.1119/1.1986624), Fig. 7; f = 2337.5mm, s = 1.075mm, λ = 550nm.*

---

## 5. Depth of Field

### 5.1 Definition for a Pinhole

For a lens, depth of field (DoF) is the range of distances whose blur stays under an acceptable circle of
confusion, c. A pinhole's resolution limit never drops below its value at infinity (<!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm), so:

- **Far limit:** always infinity
- **Near limit:** the nearest distance whose resolution limit is ≤ c

If c is below <!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm, no distance qualifies.

### 5.2 Choosing c: the Viewing Distance

c is set by how far the viewer stands from the print: c = D / 3,438.

| Viewing distance | c | Nearest sharp subject |
|---|---|---|
| 2 m | 0.58mm | **never sharp to this viewer** (c < <!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm) |
| 3 m | 0.87mm | only very distant subjects (beyond ~160 m) |
| 4 m | 1.16mm | **12.4 m (41 ft)** |
| 5 m | 1.45mm | **8.0 m (26 ft)** |
| 8 m | 2.33mm | **3.8 m (13 ft)** |
| 10 m | 2.91mm | **2.8 m (9 ft)** |
| 15 m | 4.36mm | **1.4 m (4 ft)** |
| 20 m | 5.82mm | **0.9 m (3 ft)** |

**Reading this table:** from 5 m a viewer resolves 1.45mm, so subjects from ~8 m out read as sharp as
infinity. Nearer than ~<!-- BEGIN fact:pinhole_sharp_view_m -->3<!-- END fact:pinhole_sharp_view_m --> m, a viewer sees the pinhole's softness at any subject distance.

### 5.3 Rule of Thumb

Pinhole practice holds that **subjects closer than 3–10× the focal length look noticeably soft**, and Young's
curve agrees. For f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm:

- **3 × f = 7.0 m:** resolution limit 1.56mm — 1.8× its best; softness shows
- **10 × f = 23.4 m:** 0.95mm — within 10% of its best

**Source:** [Stinson Photography, "Pinhole Pro and the Optics of Pinhole Cameras,"](https://stinsonphotography.wordpress.com/2018/07/16/pinhole-pro-and-the-optics-of-pinhole-cameras/) 2018.

### 5.4 Zones

| Zone | Subject distance | Resolution limit vs ∞ | Sharpness |
|------|------------------|-----------------------|-----------|
| 1 | 0–2 m | over 4× | Severe blur; impressionistic |
| 2 | 2–6 m | 2–4× | Noticeably soft; painterly |
| 3 | 6–23 m | 1.1–2× | Slightly soft; detail present |
| 4 | 23 m–∞ | within 10% | **Effectively sharp** |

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

![Subject size at scale — a 1.78 m person at 2, 5, 8 and 12 m on the active image](assets/portrait-scale-comparison.png)

### 6.3 The 1:1 Point

At u = f = <!-- BEGIN fact:focal_length_mm -->2,338<!-- END fact:focal_length_mm -->mm (about **7 ft 8 in**) subjects project life-size: a person standing 7'8" from the pinhole
appears life-size on the far interior wall. Nearer than that, subjects are **magnified**; an object against
the outside of the wall approaches macro scale.

### 6.4 Field of View

The angle the camera takes in is set by the active image and the focal length:

```
Field of view = 2 × atan((image size / 2) / f)
```

- **Horizontal:** **<!-- BEGIN fact:fov_h_deg -->86<!-- END fact:fov_h_deg -->°**, across the <!-- BEGIN fact:film_plane_width_mm -->4,389<!-- END fact:film_plane_width_mm -->mm width.
- **Vertical:** **<!-- BEGIN fact:fov_v_deg -->48<!-- END fact:fov_v_deg -->°**, across the <!-- BEGIN fact:film_plane_height_mm -->2,094<!-- END fact:film_plane_height_mm -->mm height.

The pinhole sits on the long wall at the center of the active image, so the field is centered on it.

![Top-down schematic — the camera and subjects at 2, 5, 8 and 12 m](assets/portrait-camera-schematic.png)

### 6.5 Film-Plane Position and Movements

The figures above assume the film flat at the far wall. The film plane can also move, which changes the
framing:

- **Position: a zoom.** In M = f / u, f is the distance from the pinhole to the film. Racking the plane
  forward along its rails shortens f, so the same subject lands smaller on the film and the frame takes in a
  wider view, like a shorter lens. At mid-rail the image is about half the size it is at the far wall
  ([Film Plane Distortion](distortion-renders.md), renders R0 and R1). The pinhole stays 2.15mm, so the
  f-number falls with f and the exposure shortens with the square of the distance. The hole is sized for
  the far wall, so nearer film is also softer: Young's curve (§3.1) gives a coarser limit on the film,
  on an image that is itself smaller. The table gives both; the exposure multipliers are also in the
  [Operating Manual §3.1](operating-manual.md).

<!-- BEGIN filmpose:focus-sharpness -->
| Pinhole to film | f-number | Exposure | Resolution limit on the film | Sharp to a viewer from | Scene detail vs far wall |
|---|---|---|---|---|---|
| 2,338mm (far wall) | f/1087 | × 1.00 | 0.86mm | 3.0 m | 1× (reference) |
| 1,753mm (75% of the far-wall distance) | f/815 | × 0.56 | 1.17mm | 4.0 m | 1.8× coarser |
| 1,169mm (50% of the far-wall distance) | f/544 | × 0.25 | 1.61mm | 5.5 m | 3.7× coarser |
| 584mm (25% of the far-wall distance) | f/272 | × 0.06 | 1.61mm | 5.5 m | 7.5× coarser |
<!-- END filmpose:focus-sharpness -->

*Scene detail compares the smallest resolvable detail in the scene with the far-wall case: the limit on
the film divided by the image scale.*

- **Tilt and swing: perspective.** Tilting the plane (up to ±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°) or swinging it (up to
  ±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°) puts one edge of the film nearer the pinhole than the other. The near edge compresses the image
  and the far edge stretches it, giving keystone top to bottom (tilt) or left to right (swing). It can
  correct converging verticals on a tall subject, or exaggerate them for effect. The projection geometry and
  renders of each pose are in [Film Plane Distortion](distortion-renders.md).

---

## 7. Minimum Subject Distance

"Minimum distance" has four useful meanings, each with a different answer.

### 7.1 Physical

The subject is outside the wall, so the physical minimum is the wall itself. The side wall's corrugation
is up to 30mm deep, so a subject can come within
~50mm of the pinhole — M ≈ 47×, an extreme macro regime whose image is a vast, blurred field of
light.

### 7.2 Recognizable Image

- **2 m:** resolution limit 3.5mm, M = 1.17×. A soft but recognizable image of a person or object.
- **1 m:** 5.4mm, M = 2.34×. Heavily soft; impressionistic but recognizable.

**Practical minimum for a recognizable image: ~1–2 m.**

### 7.3 Acceptable Sharpness

The DoF near limit (§5.2), set by how close the viewer stands:

| Viewing distance | Max acceptable c | Minimum subject distance |
|---|---|---|
| 3 m (close inspection) | 0.87mm | only very distant subjects |
| 5 m (gallery) | 1.45mm | **8.0 m (26 ft)** |
| 8 m (large gallery) | 2.33mm | **3.8 m (13 ft)** |
| 10 m (outdoor display) | 2.91mm | **2.8 m (9 ft)** |
| 15 m (across a plaza) | 4.36mm | **1.4 m (4.5 ft)** |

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
| Sharp to a viewer at 8 m | **3.8 m (13 ft)** | Resolution limit ≤ 2.33mm |
| Sharp to a viewer at 5 m | **8.0 m (26 ft)** | Resolution limit ≤ 1.45mm |
| Sharp by any standard | **~23 m (77 ft)** | Within 10% of the best |

**Operating minimum:** for a primary subject meant to read sharp from a normal 5 m gallery viewing distance,
place it **at least 8 m from the pinhole wall** (~4 m if the print is seen from 8 m or more).
Nearer subjects are a deliberate soft foreground.

---

## 9. Visual Summary

```
TBS-001 — SHARPNESS BY SUBJECT DISTANCE (f = 2337.5mm, d = 2.15mm; resolution limit per §3.2)

Distance from pinhole:
│
0 m ──── PHYSICAL MINIMUM (subject at the wall)
│
1 m ──── Recognizable image              resolution limit 5.4mm
│
2.0 m ── Person (1.8 m) fits the frame   3.5mm
│
2.34 m ─ 1:1 MAGNIFICATION (life-size)  3.2mm
│
3.8 m ── Sharp to a viewer at 8 m       2.33mm
│
8.0 m ── Sharp to a viewer at 5 m       1.45mm
│
23 m ─── EFFECTIVELY SHARP (within 10%)  0.95mm
│
∞ ────── Best                            0.86mm — sharp to viewers beyond 3.0 m
```

---

## 10. Source References

| Source | Application |
|--------|-------------|
| [Young, M., "Pinhole Imagery," *American Journal of Physics*, Vol. 40, 1972, pp. 715–720](https://doi.org/10.1119/1.1986624) | Measured resolution limit vs normalized focal length (Fig. 7); the model in §3 |
| [Young, M., "Pinhole Optics," *Applied Optics*, Vol. 10, No. 12, 1971](https://doi.org/10.1364/AO.10.002763) | The underlying experiments (Young 1972, Ref. 2) |
| Rayleigh, J.W.S., *Philosophical Magazine* Ser. 5, Vol. 31, 1891. [Taylor & Francis](https://www.tandfonline.com/loi/tphm18) | Pinhole diameter, d = 2.15mm |
| Stinson Photography, "Pinhole Pro and the Optics of Pinhole Cameras," 2018. [stinsonphotography.wordpress.com](https://stinsonphotography.wordpress.com/2018/07/16/pinhole-pro-and-the-optics-of-pinhole-cameras/) | 3–10 × focal length rule of thumb |
| [Photrio — circle of confusion and hyperfocal distance of a pinhole camera](https://www.photrio.com/forum/threads/circle-of-confusion-and-hyperfocal-distance-of-a-pinhole-camera.15715/) | Practitioner CoC discussion |
| [Visual acuity — Wikipedia](https://en.wikipedia.org/wiki/Visual_acuity) | 1 arcminute resolution of normal vision |
