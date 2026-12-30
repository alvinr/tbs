<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Container Selection & Construction Report

---

## 1. Why a Shipping Container

A shipping container is the closest off-the-shelf structure to a purpose-built large-format pinhole camera that exists commercially. It is:

- **Light-tight by design** — constructed from continuous welded steel panels to protect cargo
- **Structurally rigid** — engineered to stack 8 units high at sea under full load
- **Dimensionally standardized** — every unit conforms to ISO 668, meaning camera dimensions are repeatable and predictable
- **Portable and hauled commercially** — designed from the ground up to move on standard ISO container chassis trucks
- **Available in large quantities across the US** — thousands of depots hold inventory; pricing is well-established

**Source (dimensions):** ISO 668:2020, "Series 1 freight containers — Classification, dimensions and ratings." Available from the International Organization for Standardization. Confirmed via: [CHS Container Group USA Dimensions Guide](https://chs-containergroup.com/us/shipping-container-dimensions/), verified April 2026.

**Source (construction):** Hapag-Lloyd Container Specification Document: [hapag-lloyd.com Container Specification PDF](https://www.hapag-lloyd.com/content/dam/website/downloads/press_and_media/publications/15211_Container_Specification_engl_Gesamt_web.pdf)

---

## 2. US Roadway Transport — Legal Limits Without Permit

The following federal limits govern load dimensions on US Interstate highways without special permits.

| Dimension | Federal Limit | Source |
|-----------|--------------|--------|
| Width | **8 ft 6 in (102 in)** | FHWA Federal Size Regulations |
| Height | **13 ft 6 in (162 in)** | FHWA Federal Size Regulations |
| Semi-trailer length | 53 ft | FHWA Federal Size Regulations |
| Gross vehicle weight | 80,000 lbs | FHWA |

**Source:** Federal Highway Administration, "Federal Size Regulations for Commercial Motor Vehicles," FHWA Freight Management and Operations. [ops.fhwa.dot.gov/freight/publications/size_regs_final_rpt/](https://ops.fhwa.dot.gov/freight/publications/size_regs_final_rpt/)

> **Important:** The limits above apply to Interstate highways. Individual states may set lower limits on non-Interstate roads, published in the state DOT databases.

### Container Compliance with Legal Limits

| Container Type | Exterior Width | Exterior Height | Height on Chassis (~4 ft) | Permit Required? |
|---------------|--------------|-----------------|--------------------------|-----------------|
| 20 ft Standard | 8 ft 0 in | **8 ft 6 in** | ~12 ft 6 in | **No** ✓ |
| 40 ft Standard | 8 ft 0 in | **8 ft 6 in** | ~12 ft 6 in | **No** ✓ |
| 40 ft High Cube | 8 ft 0 in | **9 ft 6 in** | ~13 ft 6 in | **Borderline** ⚠ |

> **High Cube Warning:** A 9'6" container on a standard ISO chassis (~48" deck height) reaches 13'6" — exactly the federal limit. Some states enforce 13'0" off the Interstate, so any route off it risks a permit. **For the no-permit requirement of this project, standard 8'6" containers are the recommended selection.**

---

## 3. Container Condition Grades

Used containers are sold in four grades. The minimum acceptable grade for a pinhole camera is **Wind & Watertight WWT** — the container will be modified to ensure it is fully light-tight before deployment.

| Grade | Description | Suitability |
|-------|-------------|-------------|
| **One-Trip** | Used once as cargo, essentially new | Ideal — no existing holes or damage |
| **Cargo Worthy (CW)** | Certified to marine surveyor standard; passes CSC inspection | Excellent — structurally certified |
| **Wind & Watertight (WWT)** | No holes; seals intact; doors work; may have dents/rust | Acceptable minimum |
| **As-Is** | No guarantee; may have holes, floor rot, compromised seals | **Not acceptable** — holes create light leaks |

**Source:** CARU Containers FAQ, "What is the difference between Cargo Worthy (CW), Wind & Water Tight (WWT) and As-Is containers?" [carucontainers.com](https://www.carucontainers.com/en-us/faq/what-is-the-difference-between-cargoworthy-cwo-wind-and-water-tight-wwt-and)

**Recommendation:** Purchase CW or One-Trip grade. Budget a one-time light-seal inspection (§7.1) regardless of grade — even certified containers can develop seam gaps under the corrugated roof.

---

## 4. The Critical Geometry Decision — Camera Orientation

This is the most important design choice. A shipping container can be oriented in two ways as a pinhole camera:

### Orientation A: End-to-End (Pinhole on short wall → Image on short wall)

```
SIDE VIEW:
[PINHOLE]━━━━━━ focal length = container length ━━━━━━[IMAGE PLANE]
   8'×8'                    19 ft or 39 ft                    8'×8'
```

- Focal length = container interior length (19'4" for 20 ft; 39'5" for 40 ft)
- Image plane = one short end wall (interior ~7'9" wide × 7'10" tall)
- Field of view = approximately 22° horizontal (very narrow/telephoto)
- Result: small image (under 8' wide), very long exposures

### Orientation B: Side-to-Side (Pinhole on long wall → Image on long wall)

```
TOP VIEW:
[LONG WALL = IMAGE PLANE]
          ↑
 7'9" focal length
          ↑
[LONG WALL = PINHOLE]

Container doors (for loading) are on the SHORT ENDS — completely separate from the optical path.
```

- Focal length ≈ container interior width (7'9" = <!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm for both 20 ft and 40 ft); the pinhole sits 24.5mm inboard of the wall, so f = <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm
- Maximum image plane = the whole interior of one long wall
- Maximum image width = container interior length (~19'4" for 20 ft; ~39'5" for 40 ft)
- Field of view = <!-- BEGIN optics:ct-wall-fov -->106° horizontal across the full 20 ft wall (139° for 40 ft)<!-- END optics:ct-wall-fov -->; TBS-001's active image
  (§5) spans <!-- BEGIN fact:fov_h_deg -->85<!-- END fact:fov_h_deg -->° × <!-- BEGIN fact:fov_v_deg -->47<!-- END fact:fov_v_deg -->°
- Result: large panoramic image, practical exposure times

**TBS-001 uses Orientation B.** The container length sets the *maximum* image width — the full long wall.
The active image is smaller: <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> (<!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm), inset from the wall ends by the
light-trap and IBC end zones (§5). The access doors stay on the short ends, clear of the optical path.

---

## 5. Container Interior Layout — Top Elevation

The floor plan below shows the container interior from above (top-down view) with all
major systems in their installed positions. The layout ensures the central span (the active film-plane width) is a clear optical zone.

![TBS-001 — Container Floor Plan (Top Elevation)](assets/container-floorplan.png)

| Zone | Contents |
|------|----------|
| Left end zone | Light trap drum, hinged panel |
| Right end zone | IBC totes (×4, 2×2 stack), pump manifold (equip panel), filter skid |
| Pinhole wall | Full-length wall: electrical panel, battery bank, evap duct penetration (cooler external) |
| Optical zone | Clear — no equipment; optical cone from pinhole traverses this central span unobstructed |
| Cargo door end | Hinged panel with integrated revolving light-trap drum |
| Pinhole aperture | Aperture Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm at Y_depth=0 |
| Film plane | Sensitized muslin over the active <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm -->mm × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm image |

See [Engineering Diagrams](engineering-diagrams.md) §3 for the full floor plan drawing,
and §13 for the optical line-of-sight clearance analysis.

---

## 6. Container Proposals

TBS-001 is **Proposal 1**, the 20 ft standard container. The other three are kept as the comparison
that chose it.

### Comparative Summary of Proposals

| | Proposal 1 | Proposal 2 | Proposal 3 | Proposal 4 |
|-|-----------|-----------|-----------|-----------|
| Container | 20 ft standard | 40 ft standard | 40 ft standard | Two 20 ft |
| Orientation | Side-to-side | Side-to-side | End-to-end | Side-to-side + darkroom |
| Image plane (maximum, full wall) | 19'4" × 7'10" | 39'5" × 7'10" | 7'9" × 7'10" | 19'4" × 7'10" |
| Focal length | <!-- BEGIN optics:ct-f-ftin -->7 ft 4 in<!-- END optics:ct-f-ftin --> (<!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm) | <!-- BEGIN optics:ct-f-ftin -->7 ft 4 in<!-- END optics:ct-f-ftin --> (<!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm) | 39'5" (12,013mm) | <!-- BEGIN optics:ct-f-ftin -->7 ft 4 in<!-- END optics:ct-f-ftin --> (<!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm) |
| Optimal pinhole | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | 4.87mm | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm |
| F-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | f/2467 | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> |
| Horizontal FOV | <!-- BEGIN optics:ct-wall-fov-h -->106°<!-- END optics:ct-wall-fov-h --> | <!-- BEGIN optics:ct-wall-fov-h -->106°<!-- END optics:ct-wall-fov-h -->–<!-- BEGIN optics:ct-fov-40 -->139°<!-- END optics:ct-fov-40 --> | 11° | <!-- BEGIN optics:ct-wall-fov-h -->106°<!-- END optics:ct-wall-fov-h --> |
| RC paper exp. (Schwarzschild-corrected) | **~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min** | **~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min** | ~4 hr 45 min | **~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min** |
| Cyanotype on muslin exp. (Ware New Cyanotype, no correction) | **~30–45 min** | **~30–45 min** | ~2.5–4 hr | **~30–45 min** |
| Transport permit | None | None | None | None (2 loads) |
| Purchase price range | $1,800–$3,800 | $2,200–$5,700 | $2,200–$5,700 | $3,600–$7,600 |
| Darkroom included | No | No | No | **Yes** |

### Proposal 1 — 20-foot Standard Container (The Entry Camera)

**Recommended for:** First build, testing, budget-conscious projects, single-operator deployments.

#### Container Specifications

| Spec | Value | Source |
|------|-------|--------|
| Exterior dimensions | 20 ft L × 8 ft W × 8 ft 6 in H | ISO 668; [eveoncontainers.com](https://www.eveoncontainers.com/en-US/resources/shipping-container-dimensions) |
| Interior dimensions | 19 ft 4 in L × 7 ft 9 in W × 7 ft 10 in H | ISO 668 |
| Tare weight (empty) | approx. 5,180 lbs (2,350 kg) | [Hapag-Lloyd 20' Standard](https://www.hapag-lloyd.com/en/products/fleet/container/20-foot-standard.html) |
| Steel wall thickness | 1.6mm corrugated Corten steel | Standard ISO construction |
| Floor | 28mm laminated bamboo or hardwood | Standard ISO construction |
| Door type | Double swing on one short end | ISO standard |
| Min. purchase grade | WWT (Wind & Watertight) | — |

#### Estimated Purchase Cost

| Condition | Approx. Price (2026 US market, indicative) | Source |
|-----------|-------------------------------|--------|
| As-Is | $800–$1,500 | Not recommended |
| WWT | **$1,500–$3,000** | [containermgt.com](https://www.containermgt.com/how-much-does-a-shipping-container-cost) |
| Cargo Worthy | $2,000–$3,500 | Ibid. |
| One-Trip | $3,500–$5,000 | Ibid. |
| Delivery (short haul) | $300–$800 | Ibid. |

#### Camera Optics (Orientation B)

| Parameter | Value | Formula |
|-----------|-------|---------|
| Maximum image plane | 19 ft 4 in × 7 ft 10 in (5,893mm × 2,388mm) | The whole interior long wall |
| TBS-001 active image | <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> (<!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm) | Inset by the end zones (§5) |
| Focal length | <!-- BEGIN optics:ct-f-ftin -->7 ft 4 in<!-- END optics:ct-f-ftin --> = **<!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm** | Pinhole to the film racked fully back (the far rail limit), less the 24.5mm pinhole inset |
| Pinhole | **<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm** | Rayleigh optimum d = 1.9 × √(f × 0.00055) = <!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm |
| Quadrature-minimum pinhole | <!-- BEGIN fact:pinhole_quadrature_mm -->1.73<!-- END fact:pinhole_quadrature_mm -->mm | d = 1.56 × √(f × 0.00055) |
| Design pinhole range | **1.8–2.2mm** | Sweet spot |
| F-number (at <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm) | **f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->** | f/d |
| Horizontal field of view (full wall) | **<!-- BEGIN optics:ct-wall-fov-h -->106°<!-- END optics:ct-wall-fov-h -->** | 2 × arctan(wall length / 2f) |
| Vertical field of view (full wall) | **<!-- BEGIN optics:ct-wall-fov-v -->56°<!-- END optics:ct-wall-fov-v -->** | 2 × arctan(wall height / 2f) |
| Field of view, TBS-001 active image | **<!-- BEGIN fact:fov_h_deg -->85<!-- END fact:fov_h_deg -->° × <!-- BEGIN fact:fov_v_deg -->47<!-- END fact:fov_v_deg -->°** | 2 × arctan(half-width / f), <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm at <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm |
| Resolution | **<!-- BEGIN fact:pinhole_resolution_lpmm -->0.58<!-- END fact:pinhole_resolution_lpmm --> lp/mm** (<!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm two-point limit) | Measured, [Young (1972)](https://doi.org/10.1119/1.1986624); [Pinhole Optics §9](pinhole-optics-report.md) |

#### Exposure Times (Bright Sunlight, Sunny-16 conditions)

| Medium | ISO equiv. | Calculated | Corrected (p=0.85) |
|--------|-----------|-----------|-------------------|
| ISO 100 film | 100 | <!-- BEGIN optics:ct-film -->**42 sec** | ~1 min 22 sec<!-- END optics:ct-film --> |
| Silver gelatin RC paper | ~6 | **<!-- BEGIN fact:paper_exposure_calc_min -->11.8<!-- END fact:paper_exposure_calc_min --> min** | **~<!-- BEGIN fact:paper_exposure_min -->37<!-- END fact:paper_exposure_min --> min** |
| Cyanotype on muslin (Ware New Cyanotype) — **selected process** | ~2–4 | **~30–45 min** | no reciprocity failure (iron process) |

> Reciprocity corrections for film and silver-gelatin paper per Schwarzschild law, p = 0.85; actual correction must be verified empirically with the specific lot used. **Cyanotype — the selected TBS-001 process — is iron-based and exhibits no Schwarzschild reciprocity failure, so its ~30–45 min baseline (Mike Ware New Cyanotype on muslin, f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->, full sun) needs no correction** (see [Pinhole Optics Report](pinhole-optics-report.md)). Sources: Stroebel et al., *Basic Photographic Materials and Processes*, 3rd ed., Focal Press, 2009; Schwarzschild, K., *The Astrophysical Journal*, Vol. 11, 1900.

#### Transport Compliance

| Check | Result |
|-------|--------|
| Width (8 ft 0 in) | ✅ Under 8 ft 6 in federal limit |
| Height on chassis (8'6" + ~4') = 12'6" | ✅ Under 13'6" federal limit |
| Length (20 ft) | ✅ Under 53 ft |
| Gross weight at 80,000 lbs GVW | ✅ Empty container (~5,180 lbs) leaves ample margin |
| Permit required | **None on Interstate highways** |

---

<!-- brochure:skip -->

### Proposal 2 — 40-foot Standard Container (Panoramic option)

**Recommended for:** Full-scale production use, multiple image formats, maximum creative flexibility.

The 40-foot container has the same width as Proposal 1, so the same focal length, f-number and exposure times. Its image plane is far wider — up to 39'5". This allows the image width to be chosen by masking the image plane: from the 20'×7' target up to the full 39'×7.8' panoramic format.

#### Container Specifications

| Spec | Value | Source |
|------|-------|--------|
| Exterior dimensions | 40 ft L × 8 ft W × 8 ft 6 in H | ISO 668 |
| Interior dimensions | **39 ft 5 in L × 7 ft 9 in W × 7 ft 10 in H** | ISO 668 |
| Tare weight (empty) | approx. 8,160 lbs (3,700 kg) | Hapag-Lloyd Container Spec |
| Door type | Double swing on one short end | ISO standard |
| Min. purchase grade | WWT | — |

#### Estimated Purchase Cost

| Condition | Approx. Price | Source |
|-----------|--------------|--------|
| WWT | **$1,700–$4,500** | [containermgt.com](https://www.containermgt.com/how-much-does-a-shipping-container-cost) |
| Cargo Worthy | $2,500–$5,000 | Ibid. |
| One-Trip | $4,000–$6,500 | Ibid. |
| Delivery (short haul) | $500–$1,200 | Ibid. |

#### Camera Optics (Orientation B)

| Parameter | Value |
|-----------|-------|
| Image plane dimensions (full) | 39 ft 5 in × 7 ft 10 in |
| Image plane (masked to target) | **20 ft × 7 ft** (mask the rest) |
| Focal length | **<!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm** (same interior width as 20 ft container) |
| Rayleigh optimal pinhole | **<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm** (identical to Proposal 1) |
| F-number | **f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->** (identical) |
| Horizontal FOV (full 39' width) | **138°** — extreme panoramic |
| Horizontal FOV (masked to 20') | **103°** — same as Proposal 1 |
| Exposure times | **Identical to Proposal 1** |

> **Creative note on 138° FOV:** At full 39' width the horizontal angle of view is 138°, and the edges stretch — straight lines curve. That is a property of flat-plane projection at extreme angles, not a defect, and some photographers prize it. At 102° (masked to 20'), distortion is present but moderate. At 70° (masked to ~14' width), the image appears visually "normal."

#### Transport Compliance

Identical to Proposal 1 — standard 8'6" height is within federal limits on a container chassis. A 40-foot container uses a longer chassis; total rig length (tractor + chassis) is typically 58–65 ft, within legal limits for semi-trailer combinations.

---

### Proposal 3 — 40-foot Standard Container (Telephoto/Portrait Orientation)

**For reference only — long exposures make this impractical for most applications.**

This is Orientation A: pinhole on one short end, image on the opposite short end. The container's 39-foot interior becomes the focal length, producing a telephoto effect.

#### Camera Optics (Orientation A)

| Parameter | Value |
|-----------|-------|
| Image plane | 7 ft 9 in × 7 ft 10 in (2,362mm × 2,388mm) |
| Focal length | **39 ft 5 in = 12,013mm** |
| Rayleigh optimal pinhole | **4.87mm** |
| F-number | **f/2467** |
| Horizontal FOV | **11°** (narrow, telephoto) |
| Calculated paper exposure (bright sun) | **1 hr 6 min** |
| Corrected paper exposure (p=0.85) | **~4 hr 45 min** |
| Cyanotype exposure (Ware New Cyanotype, no correction) | **<!-- BEGIN optics:ct-orient-a-cyan -->~2.8–4.2 hr<!-- END optics:ct-orient-a-cyan -->** |

**Verdict:** at f/2467 a corrected paper exposure runs ~5 hours, and a cyanotype <!-- BEGIN optics:ct-orient-a-cyan -->~2.8–4.2 hr<!-- END optics:ct-orient-a-cyan --> (scaled from the f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> baseline). That is not practical in a single outdoor session. It becomes viable with digital capture (CMOS sensor, which has no reciprocity failure) or with very fast emulsions. Noted here for completeness.

---

### Proposal 4 — Dual 20-foot Containers: Camera + Darkroom

**Recommended for:** Permanent or semi-permanent installations; on-site processing without a separate facility.

Two 20-foot standard containers are positioned end-to-end or side-by-side on site:

- **Container A (Camera):** Configured exactly as Proposal 1 — pinhole camera with <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm focal length and ~19' × 7.8' image plane.
- **Container B (Darkroom):** Outfitted as a field darkroom for developing and fixing the large-format prints on-site. Equipped with processing trays/tanks, chemistry storage, ventilation, safelighting, and wash station with plumbed water.

#### Advantages

- Self-contained: no external darkroom facility needed
- Modular: both units transport independently on standard trucks
- Processing can begin immediately after exposure
- Container B provides secure, climate-controlled storage for chemistry and materials
- Combined footprint: 20' × 16' side-by-side, or 40' × 8' end-to-end

#### Cost

Add the cost of a second 20-foot container (WWT, $1,500–$3,000) plus darkroom fit-out materials.

---

<!-- brochure:endskip -->

## 7. Container Preparation

The container itself needs two things before any equipment goes in: it must be light-tight, and its
interior must not reflect. Everything installed after that is owned by its subsystem report (§7.3).

### 7.1 Light-Seal Inspection and Remediation

The container must be confirmed fully light-tight before any modification:

1. Seal all doors and vents (use weatherstripping temporarily)
2. Wait 15 minutes for eyes to dark-adapt
3. Stand inside in complete darkness for 5 minutes
4. Mark any pinpoints of light with chalk — these are leaks

**Common leak locations:** door seal perimeters (most common), corner post welds, roof panel seams, and
any previous holes (conduit, signage hardware, drain plugs).

**Remediation materials:** D-profile weatherstripping foam tape (1" × 3/8") for door seals, black silicone
for weld seam gaps, 6-mil black polyethylene sheet (Visqueen) over persistent seams, and 2" black Gorilla
Tape for secondary sealing.

> **Precedent:** "The Great Picture" (2006) used 24,000 sq ft of 6-mil black Visqueen, 1,300 gallons of foam gap filler, and 1.5 miles of 2" black Gorilla Tape to light-seal a 160'×45'×80' aircraft hangar. A container uses the same materials at a fraction of the scale.
> **Source:** [The Great Picture — Wikipedia](https://en.wikipedia.org/wiki/The_Great_Picture)

### 7.2 Interior Paint

All interior surfaces are matte black so stray light cannot reflect onto the image.

**Material:** flat/matte black latex paint, 0% sheen (Sherwin-Williams, Benjamin Moore, Rust-Oleum).

| Surface | Coverage (20 ft container) | Notes |
|---------|----------------------------|-------|
| Two long walls | ~315 sq ft | Primer + 2 coats |
| Two short walls | ~130 sq ft | Primer + 2 coats |
| Ceiling | ~155 sq ft | Primer + 2 coats |
| Floor | ~155 sq ft | Consider a non-reflective rubber mat instead |
| **Total** | **~755 sq ft** | ~3 gallons flat black |

### 7.3 Where Each Installed System Is Specified

| System | What it does to the container | Owning report |
|--------|-------------------------------|---------------|
| Pinhole | Wall aperture + welded wall-frame adapter on the pinhole wall, shutter outside it | [Pinhole Report](pinhole-report.md) |
| Film plane | A rigid, movable plane on rails by the far wall — nothing is fixed to the corrugated wall | [Film Plane Report](film-plane-mechanism-report.md) |
| Access + light trap | Hinged panel with a revolving drum light lock at the cargo-door end | [Hinged Panel Report](hinged-panel-report.md), [Light Trap Selection](light-trap-selection.md) |
| Ventilation | Fan A through the sealed end wall, Fan B on the hinged panel, each behind a light-trap baffle duct | [Ventilation Report](ventilation-report.md) |
| Electrical | Panel, battery and the external power-panel penetration on the pinhole wall | [Electrical Report](electrical-report.md) |
| Wall attachments | Through-bolts on the inner flats of the corrugation (<!-- BEGIN fact:container_corr_pitch_mm -->278<!-- END fact:container_corr_pitch_mm -->mm pitch), each with a crush sleeve | [Walkway Report](walkway-report.md) |

The side walls are corrugated 25–30mm deep, so nothing that needs a flat surface is mounted to them directly.

---

## 8. Structural Considerations for Container Modification

Shipping containers are engineered to carry loads at the **eight corner castings** — the steel fittings at each corner. All primary structural force flows through the four vertical corner posts. The corrugated walls, roof, and floor are not the primary structure.

**What this means for modifications:**
- Cutting holes in the walls (for the pinhole, vents, power penetration) does **not** significantly weaken the container structure, provided no corner posts are cut
- Maximum single hole size in a non-structural corrugated panel: manufacturer guidance varies; for circular holes, up to 4 inches diameter is conservative and well within established practice for container conversions
- Larger openings (doors, windows) require steel reinforcement framing welded around the perimeter of the opening

**For our camera:** the pinhole aperture, the fan and power penetrations are small openings that need no
reinforcing frame. Anything bolted through the wall goes through at the ribs, not the flat web between them (§7.3).

**Source:** Container conversion engineering — cutting non-structural wall panels while preserving the corner posts — is a well-documented practice. Structural performance requirements for freight containers are defined by [ISO 1496-1](https://www.iso.org/standard/57051.html) (Series 1 freight containers — Specification and testing), consistent with the corner-casting load paths detailed in the [Hapag-Lloyd Container Specification](https://www.hapag-lloyd.com/content/dam/website/downloads/press_and_media/publications/15211_Container_Specification_engl_Gesamt_web.pdf).

---

## 9. Sourcing Containers — Where to Buy

### Online Marketplaces

| Vendor | Notes | URL |
|--------|-------|-----|
| Boxhub | Online purchase, nationwide delivery, grade-verified | [boxhub.com](https://www.boxhub.com) |
| Container Management | Price comparison across depots | [containermgt.com](https://www.containermgt.com) |
| IronPlanet / Ritchie Bros. | Auction-based; inspect before bidding | [ironplanet.com](https://www.ironplanet.com) |

### Container Depots (Direct Purchase)

Major shipping lines maintain container depots near ports in every major US city. Purchasing directly from a depot (Maersk, MSC, CMA CGM authorized depots) is often cheaper than a reseller.

### Condition Inspection Before Purchase

Before purchasing WWT grade, request:
1. Interior photographs (4 walls, ceiling, floor)
2. Door seal photographs (gasket condition)
3. Roof inspection (rust, previous patching)
4. CSC plate (if CW grade — confirms inspection date and max stack weight)

**Measure the cargo doorway before paying.** The light-trap door is built around it, and the sizes below aren't on a seller's
listing ([Hinged Panel §7](hinged-panel-report.md#7-fixed-door-frame)):

- **Clear opening:** at least 2,250mm high and 2,340mm wide. Published 20ft doorways are 2,292 × 2,340mm ([OIA container specifications](https://www.oiaglobal.com/wp-content/uploads/2023/02/OIA-Ocean-Container-Specifications-1.pdf)) and 2,280 × 2,340mm ([SeaCube 20' standard](https://seacubecontainers.com/wp-content/uploads/SeaCube_SpecSheet_20_Standard_Dry.pdf)).
- **Door header:** how far its inside face stands into the room. It must stop at least 23mm outboard of the light-trap panel, which sits 55mm inside the closed doors.
- **Corner posts:** how far their inboard edges run into the room. They must stop 55mm inside the closed doors, where the light-trap panel starts.
- **Header and door sill:** the thickness of their steel. The frame's rivet nuts take a 3.8–7.9mm header, its self-drilling screws a sill up to 5.3mm.
- **Top side rails**, along the top of both side walls: how far the inner face stands in from the wall, and the height of the underside above the floor. The film rails' top ends and the pivot post's roof bracket fit beside them ([Film Plane §4.3](film-plane-mechanism-report.md#43-rail-mounting-and-transport)). They are drawn for 30mm in and 2,328mm up; other sizes change those parts, not the choice of container.

Take [Build Checkpoints §2](build-checkpoints.md#2-checkpoint-1-before-paying-for-the-container) to the yard and fill it in there; §3 lists what to measure after delivery.

A field inspection visit is strongly preferred for any unit over $2,500.

---

## 10. Container Acceptance Sequence

The order that avoids modifying a container that fails the light-seal inspection:

1. **Acquire container** — CW or WWT grade, inspect before accepting delivery (§3, §9)
2. **Light-seal inspection** — dark-adaptation test; mark all leaks (§7.1)
3. **Seal all existing leaks** — weatherstripping, silicone, Visqueen, Gorilla Tape
4. **Re-inspect** — repeat the test until there is zero light ingress
5. **Interior preparation** — clean, prime and paint matte black (§7.2)

The build from there — frame, tanks, plumbing, panel, electrical, film plane — is the
[Construction Report](construction-report.md).

---

## 11. Source References

| Source | Relevance | URL |
|--------|-----------|-----|
| ISO 668:2020 | Container dimensions standard | via [chs-containergroup.com](https://chs-containergroup.com/us/shipping-container-dimensions/) |
| Hapag-Lloyd Container Specification | Industry-standard dimension and weight specs | [hapag-lloyd.com PDF](https://www.hapag-lloyd.com/content/dam/website/downloads/press_and_media/publications/15211_Container_Specification_engl_Gesamt_web.pdf) |
| FHWA Federal Size Regulations for CMVs | US permit-free transport dimensions | [ops.fhwa.dot.gov](https://ops.fhwa.dot.gov/freight/publications/size_regs_final_rpt/) |
| containermgt.com 2026 pricing | Container cost data | [containermgt.com](https://www.containermgt.com/how-much-does-a-shipping-container-cost) |
| CARU Containers FAQ | Container condition grade definitions | [carucontainers.com](https://www.carucontainers.com/en-us/faq/what-is-the-difference-between-cargoworthy-cwo-wind-and-water-tight-wwt-and) |
| The Great Picture (Wikipedia) | Light-sealing precedent, materials list | [en.wikipedia.org/wiki/The_Great_Picture](https://en.wikipedia.org/wiki/The_Great_Picture) |
| Lenox Laser | Precision pinhole fabrication | [lenoxlaser.com](https://lenoxlaser.com/blog/pinholes-and-apertures/) |
| OSHA Table Z-1 | Ventilation requirements for darkroom chemistry | [osha.gov](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1000TableZ1) |
| All optical formulas | Pinhole size, f-number, exposure | [Pinhole Optics Report](pinhole-optics-report.md) |
