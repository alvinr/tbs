<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Funding Proposal Outline
## The Big Shoebox: A Deployable Room-Scale Camera

*Proposal outline for arts non-profits, MFA/BFA thesis boards, and artist residency programs.*
*Target funders: NEA, Puffin Foundation, Aperture Foundation, CERF+, Headlands Center for the Arts, Skowhegan School of Painting and Sculpture, university equipment grants.*

<!-- brochure:skip -->
📄 **[Project Brochure (PDF)](assets/tbs-proposal-brochure.pdf)** — the short illustrated version to download and send with an application.
<!-- brochure:endskip -->

---

## 1. The Hook
A standard shipping container sits in a field. Inside, an <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft -->-square-foot cyanotype image is forming. The image will be <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> wide and <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> tall. The people who made it will wade into the image to develop it.

The container is a camera.

Not a reference to a camera. Not a metaphor. A working, optically precise, transportable pinhole camera. The largest portable one we have found that makes cyanotypes, and the only one with a film plane that tilts and swings. Built to produce full-contact-scale cyanotype photographs of whatever landscape, cityscape, or architectural space it is placed in front of.

**The Big Shoebox Project** is the design, fabrication, and operation of that camera.

Artists have built room-sized cameras before, in a hangar, in delivery trucks and in shipping containers. [Section 3](#where-it-stands-among-room-sized-cameras) compares them.

## 2. Project Overview

### What
TBS-001 is a 20-foot ISO shipping container converted into a functional large-format pinhole camera. The pinhole (about <!-- BEGIN fact:pinhole_diameter_in -->0.085<!-- END fact:pinhole_diameter_in --> in / <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm, precision laser-drilled, stainless steel) sits at one face of the container. The image plane — a stretched cotton muslin surface spanning roughly <!-- BEGIN fact:film_plane_width_feet -->14<!-- END fact:film_plane_width_feet --> × <!-- BEGIN fact:film_plane_height_feet -->6<!-- END fact:film_plane_height_feet --> feet (the active <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm film zone) — sits on the other face. Every exposure produces a latent cyanotype image on approximately <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> square feet of fabric, developed in plain water.

![TBS-001 Container Floor Plan](assets/container-floorplan.png)

### How
The optical specification follows the Lord Rayleigh formula for optimal pinhole diameter, yielding an f-number of f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> and a baseline exposure of approximately 30–45 minutes in direct sunlight using the *Mike Ware New Cyanotype formula* on cotton muslin. Every design decision — aperture, image plane materials, exposure calculation, process chemistry — traces to a peer-reviewed source or manufacturer datasheet. The full technical documentation is publicly available at [thebigshoebox.org](https://thebigshoebox.org/).

It travels on a commercial hire truck (no CDL required) and runs off-grid: a self-contained water system good for ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> full-size prints between resupply runs, powered on 12V DC by a 100Ah LiFePO4 battery (a second is optional) and a 600W solar array — solar-positive in sun, so it keeps running indefinitely.

### Why Now
The history of large-format photography is a history of increasing precision in decreasing size. The view camera shrank from room to studio to field. The Big Shoebox inverts that trajectory: it scales a camera back up to architectural dimensions, not as spectacle, but as instrument. The container is not incidental to the work — it is the camera body. The constraint of the container's interior geometry is the optical specification. Site, transport, and access become compositional decisions.

## 3. Technical Innovation
The project pairs a fixed, quick-change pinhole front board with a fully articulated film plane — the rear standard of a view camera, operating at pinhole focal lengths. No camera of this type is known to exist.

### Where It Stands Among Room-Sized Cameras
<!-- BEGIN camera-comparison -->
| Camera | Camera and optics | Process | What it makes | Largest picture | Mobile |
|---|---|---|---|---|---|
| [The Great Picture](https://en.wikipedia.org/wiki/The_Great_Picture) (2006) | Aircraft hangar, pinhole | Silver gelatin on muslin | One unique negative | 111 × 32 ft | No |
| [Vera Lutter](https://bombmagazine.org/articles/vera-lutter/), Frankfurt Airport (2001) | Rented shipping container, pinhole | Silver gelatin paper | Unique paper negatives | 14 × 7 ft, in three sheets | Set up at each site |
| [Cameratruck](https://www.npr.org/sections/pictureshow/2009/11/the_worlds_largest_camera_is_o.html) (2009) | Delivery truck, [surplus lenses](https://gizmodo.com/cameratruck-takes-shots-3000x-the-size-of-35mm-5166683) | Photographic paper | Paper negatives | 8 × 4 ft sheets | Yes |
| [Liminal Camera](https://massmoca.org/event/liminal-camera/) (2011) | 20-foot container on a truck, pinhole | Silver gelatin paper | Paper negatives | 12 × 6 ft | Yes |
| [Container Camera](https://www.japancamerahunter.com/2019/07/camera-geekery-brendan-barrys-shipping-container-camera/), Brendan Barry (2019) | Shipping container, lens | Paper negative, contact-printed | Positive prints | Not stated | Set up in a city park |
| **The Big Shoebox** | **20-foot container, pinhole, film plane that tilts and swings** | **Cyanotype on muslin: iron salts, no silver** | **Unique negatives in Prussian blue, each on one piece of cloth** | **<!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin -->** | **Yes** |

Two things set The Big Shoebox apart. The others that name their process use silver; it uses iron and develops in water. It is also the only one described with a film plane that tilts and swings, which changes the perspective of the picture as it is being made.

Lutter's container pictures are larger overall, assembled from three sheets of paper side by side. The Big Shoebox records on a single piece of fabric.
<!-- END camera-comparison -->

### Front Board: Quick-Change Pinhole Disc Holder
The interchangeable pinhole disc is clamped against a neoprene light-seal washer by a circular retaining ring on four screws, so a disc swaps from inside the camera with one 5mm hex key — a different pinhole diameter (from the Rayleigh optimum Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm to sharper or brighter apertures), or a large-format **lens board** (Copal/Compur 0/1/3) on the same Ø80 carrier to run the instrument as a lens optic.

**Why the board is fixed:** a pinhole is a point aperture. The image is a central projection *through the pinhole point*, determined only by the pinhole's position and the film plane — it is completely independent of the orientation of the plate that holds it. Tilting a pinhole board therefore does nothing to the image. All perspective and geometric control is provided by the film plane.

### Film Plane: Rigid Plane on Four Corners (±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt, ±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing)
Four corners, each on its own depth rail, allow the fixed-size rigid image plane to be tilted and swung — including limited combined tilt-and-swing — about its center. Each corner rides a skate inside an aluminum U-channel depth rail (slid by hand and clamped to set focus); a 2-axis cross-slide plus a ball-joint rod end at each corner absorb the rigid-rotation arc travel and supply the angular change, so the plane rotates without stretching or twisting.

**Effect:** Scheimpflug-equivalent movements at pinhole focal lengths — not to adjust focus (pinholes have infinite depth of field) but to control perspective, convergence, and geometric projection. Because the front board contributes nothing optically, the film plane alone produces the full range of projections, from an undistorted reference frame to combined tilt-and-swing projections where no lines remain parallel.

![Film-plane distortion renders — all configurations](assets/film-plane-distortion-summary.png)

These projections are modeled and documented in the [distortion renders](distortion-renders.md), produced from a ray-tracing projection model derived from first principles.

### Design Rigor
All specifications are citable. Optical derivations reference Rayleigh (1891), Smith's *Modern Optical Engineering*, and the Schwarzschild reciprocity failure model. Mechanical specifications reference SKF bearing datasheets, McMaster-Carr part numbers, and manufacturer tolerance standards. The full documentation — technical reports, 2D and 3D engineering drawings for each mechanism, Python source for all optical simulations — is open and free to reuse.

## 4. Artistic Vision
The pinhole camera's defining property is infinite depth of field: near and far are equally sharp. Every element of a scene from a blade of grass at three feet, to a mountain at thirty miles, is always recorded with the same clarity. This is not a limitation to work around. It is the medium's fundamental statement about attention: everything matters equally.

The film-plane movements add a second layer. They allow the photographer to place the image precisely on the print surface, to compress or expand perspective, to make the geometry of the scene converge or diverge. But unlike a view camera's Scheimpflug movements, which are used to adjust focus, these movements have no focus to adjust. They are purely compositional.

The third layer is time. Exposure times will be between 30-45 minutes. Anything that will be captured needs to be still, any movement will be rendered as a blur or simply not register.

**The result:** a camera with infinite depth of field and view-camera-level geometric control, which modifies time and operates at a scale where the print becomes an environment. Viewers do not stand in front of the image. They enter it. A cyanotype print <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> wide on fabric can be stretched across a gallery wall, suspended from a ceiling, or laid on the ground. The scale changes the relationship between image and the viewer.

The cyanotype process connects the work to the deepest history of photography. Anna Atkins made the first photographic book in 1843 using the cyanotype process — iron salts exposed to UV, developed in plain water. The blue-white palette of cyanotype — Prussian blue base, white highlights — is one of the most immediately recognizable photographic aesthetics. Working at this scale in this process is a deliberate claim about what photography was before the silver-gelatin era standardized it.

The camera is deployable. It comes to the subject. A landscape that could never be brought to a studio is instead surrounded by the camera. The field, the parking structure, the salt flat, the housing development, each becomes not just the subject but the site of the printing, developed there in plain water and hung to dry in the same air that made the exposure.

The last layer of control is the exposure itself. At f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> a
frame takes 30 to 45 minutes in full sun. The photographer now can use time as an additional compositional tool. In a landscape, clouds drift and leaves flutter across the exposure, so moving water and sky go glassy and milky, smeared smooth. A city is stranger still: traffic and pedestrians move too fast to register and simply vanish, leaving the street deserted. Only what holds still records sharply, and where someone paused, a faint ghost remains. It is the same effect that placed the first human being in a photograph: the man who stood long enough to have his boots shined on Daguerre's otherwise-empty Boulevard du Temple in 1838.

## 5. Process and Sustainability

### Chemistry
Cyanotype uses the **Mike Ware New Cyanotype formula** — ferric ammonium oxalate and potassium ferricyanide. Neither requires DEA registration or hazmat shipping, and no compound in the process is classified as a carcinogen. The collected wash water is non-hazardous and leaves through a liquid-waste hauler. Development is plain cold water. The chemistry is mixed on-site; the substrate (unbleached cotton muslin) is coated by brush or roller in two wet-on-wet coats, dried, and loaded in darkness. The Ware formula is 4–8× more UV-sensitive than the classical Herschel formula, reducing baseline exposure from ~2 hours to ~30–45 minutes in full sun.

Per-print cost: approximately <!-- BEGIN costing:fund-perprint -->$50<!-- END costing:fund-perprint --> (chemistry + fabric + water) at the Standard sensitizer strength — ranging <!-- BEGIN costing:fund-perprint-range -->$42–74<!-- END costing:fund-perprint-range --> by tier, to be pinned by post-build sensitizer trials. A 50-print run costs approximately <!-- BEGIN costing:fund-50run -->$2,510<!-- END costing:fund-50run -->. By comparison, the next cheapest alternative, gum bichromate, costs ~<!-- BEGIN costing:alt-gum-pp -->$52<!-- END costing:alt-gum-pp --> per print for a single coat, but full density takes four coats or more, ~<!-- BEGIN costing:alt-gum4-pp -->$127<!-- END costing:alt-gum4-pp --> per print. It also depends on bulk dichromate as its primary sensitizer, with full hazmat handling and disposal.

### Water System
A self-contained three-circuit water system — Blue (wash), Brown (recycle), and Black (waste) — provides off-grid processing capability. Four 1,000L IBC totes in a 2×2 stack, 12V DC pumps, check valves on all external lines, and a 3-stage filtration skid. Capacity: ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> full prints between resupply. Water recycling: the three-stage filter train extends usable supply by approximately <!-- BEGIN fact:recycle_supply_gain_pct -->50<!-- END fact:recycle_supply_gain_pct -->%. Power: 12V DC from a 100Ah LiFePO4 battery (expandable to 200Ah with an optional second pack; ~2–3 prints per charge), with a 600W solar array for field recharging — the system is solar-positive in sun, so it runs indefinitely — plus shore-power input for overnight top-up.

The system was designed for remote deployments: no municipal water or power connection required.

### Transportation
The container moves by commercial hire tilt-bed truck. No CDL is required for the operator (the trucking company provides the driver). No oversize or overweight permit is required for an empty 20ft standard container on Interstate highways. Local deployment: $300–$500 per move. Short regional haul (30–100 miles): $500–$1,200.

## 6. Budget and Use of Funds
All figures are drawn from the [full cost breakdown](project-cost-breakdown.md). Per-item procurement details with supplier URLs are in the [master shopping list](master-shopping-list.md). Three funding levels are presented to allow partial or phased support.

### Level 1 — Core Build (~<!-- BEGIN costing:fund-l1-total -->$49,128<!-- END costing:fund-l1-total -->, Standard scenario)
Everything required to operate the camera for a first deployment. Figures are the Standard (Mid) column of the [cost breakdown](project-cost-breakdown.md); Low–High scenarios span ~<!-- BEGIN costing:fund-scenario-span -->$40,000–$59,000<!-- END costing:fund-scenario-span -->.

<!-- BEGIN costing:funding-level1 -->
| Item | Cost |
|------|------|
| 20ft container (Cargo Worthy grade) + delivery | $3,300 |
| Interior conversion (light-seal, paint, ventilation, door) | $235 |
| Pinhole plate (0.05mm aluminum shim, interchangeable frame) | $395 |
| Film plane mechanism (4-corner U-channel + acetal skate + ball-joint rod end) | $5,006 |
| Pinhole disc holder (front board) | $399 |
| Housed revolving-door light trap (plastic-skin Ø800 housing + C-shell drum, bearings, seals, fabrication) | $4,939 |
| Processing water system (tray, spray bar, 3-stage filtration, IBC stacking frame) | $10,906 |
| Power & electrical (600W solar · LiFePO4 · MPPT · distribution · protection · lighting) | $5,279 |
| Ventilation & cooling (2 fans · evap cooler + 12V→120V inverter · light-safe ducting) | $1,235 |
| Perimeter walkway (4 sections + drum-exit punch-out) | $3,779 |
| Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays + door frame) | $3,657 |
| Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle) | $2,724 |
| Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + tap trunk extension) | $294 |
| Cyanotype chemistry + muslin substrate (50-print run, Standard tier) | $2,510 |
| Contingency (10%) | ~$4,470 |
| **Level 1 total** | **~$49,128** |
<!-- END costing:funding-level1 -->

### Level 2 — Three Public Deployments (+<!-- BEGIN costing:fund-l2-total -->$3,075–8,250<!-- END costing:fund-l2-total -->)
Transport, permits, and water for the three public deployments. One fill of the clean-water tanks (~<!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal / <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l -->L) covers about <!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints.

<!-- BEGIN costing:funding-level2 -->
| Item | One deployment | 3 deployments |
|------|------|------|
| Commercial transport (short haul, 30–100 miles, round trip) | $1,000–2,400 | $3,000–7,200 |
| Location permit (public land, non-commercial art use) | $0–300 | $0–900 |
| Water resupply (one fill of the clean-water tanks) | $25–50 | $75–150 |
| Waste-water collection (licensed hauler, one pickup) | TBC | TBC |
| **Level 2 total, before waste collection** | **~$1,025–2,750** | **~$3,075–8,250** |
<!-- END costing:funding-level2 -->

### Level 3 — Documentation (+$2,000–5,000)
Video documentation, process photography, and initial publication:

| Item | Cost |
|------|------|
| Videography (1–2 deployment days) | $1,000–2,500 |
| Photography (behind-the-scenes, prints) | $500–1,000 |
| Publication design (zine or catalog, print run) | $500–1,500 |
| **Level 3 total** | **~$2,000–5,000** |

**Combined (Levels 1+2+3):** ~<!-- BEGIN costing:fund-combined -->$54,203–62,378<!-- END costing:fund-combined --> for a complete first-year program with three public deployments, 50-print edition, and full documentation. Waste-water collection is still to be confirmed (TBC) and is not in this total.

## 7. Securing the Funding
The funding is still to be secured. It will come from three sources:

- **Artistic grants.** Foundations, public arts agencies and residency programs, for the build and for the public program around it: the deployments, the workshops and the exhibition.
- **Sponsorship and donations, corporate or individual.** A supporter can back the whole project or one part of it: a system of the camera, a single deployment, the print edition. Materials, equipment and services count as well as money, because every item given comes straight off the budget.
- **Self-funding.** My own money carries the early steps and covers the gaps between the other two.

### Recognition
Walk into any art museum and the people who paid for it are named on the wall. The container has walls too, and they travel. Sponsors and donors will be named on the outside of the camera, where everyone who visits it, or passes it on the Interstate, can read who made it possible.

It's a thank-you, not an advertisement: a name or a logo, with no sales message.

### Nonprofit Status
Setting up a 501(c)(3) nonprofit to receive and manage the funds is in progress. Many grant programs are open only to organizations with that status, and it makes contributions tax-deductible for the people who give them ([IRS, 501(c)(3) requirements](https://www.irs.gov/charities-non-profits/charitable-organizations/exemption-requirements-501c3-organizations)).

Naming a sponsor fits that status. The IRS counts a name or logo shown in thanks as recognition, not as the sale of advertising ([IRS, advertising or sponsorship](https://www.irs.gov/charities-non-profits/advertising-or-qualified-sponsorship-payments)).

### If the Money Arrives in Stages
The three funding levels are in the order they're needed. Level 1 builds the camera, and nothing else can happen without it. Level 2 can be funded one deployment at a time, and Level 3 can follow at any point. The twelve-month timeline starts when Level 1 is secured.

## 8. Timeline
A 12-month build and deployment program:

| Month | Milestone |
|-------|-----------|
| 1–2 | Container acquisition, delivery, initial light-sealing |
| 2–4 | Interior conversion: paint, backing panels, ventilation, door seals |
| 4–5 | Mechanism fabrication: film plane, pinhole disc holder, water system |
| 5–6 | Fit-out, calibration, test exposures (dark frame verification) |
| 6 | First public deployment — test shoot, process documentation |
| 7–9 | Second and third deployments (target: distinct landscape/urban/architectural) |
| 9–11 | Print edition: 50 cyanotype prints on fabric, archival storage |
| 11–12 | Exhibition (prints + documentation + open documentation site) |

## 9. Dissemination and Impact

### Public Deployments (minimum 3 in funding period)
Each deployment is a public event. The container is placed on-site; visitors can observe or participate in the coating, exposure, and development process. Invitations extended to local schools, photography programs, and community organizations at each site.

### Archival Print Edition
50 cyanotype prints on cotton muslin, each approximately <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin -->. Numbered, signed, with full exposure metadata. Available for acquisition by institutions and private collectors.

### Open Documentation Site
All design files, optical derivations, engineering drawings, and Python simulation source code are published openly at [thebigshoebox.org](https://thebigshoebox.org/) under the GNU AGPLv3 open-source license. Any institution or practitioner who wants to build a similar camera has everything required to do so — without starting from scratch.

This is intentional. The project is as much a contribution to the field as it is a body of work. The license lets others modify this design and requires them to share their changes, contributing back to improve the body of knowledge for all.

### Educational Programming
- Workshops at each deployment site: optics, cyanotype chemistry, large-format process
- Open submission to alternative process photography publications (*Photovision*, *VIEW Camera*, *Pictorial*)
- Public lecture/presentation at host institution or adjacent MFA program

A **bench-scale proof-of-concept** (TBS-002 "Mini-TBS", ~1:4) doubles as a teaching model — it demonstrates the pinhole → film-plane geometry at desktop scale for workshops and public sessions:

![TBS-002 Mini-TBS — bench-scale proof-of-concept / teaching model (~1:4)](assets/mini-tbs-sheet1.png)

## 10. Artist Statement / Bio
Photography taught me patience before anything else. As a teenager I would drop film at the post office and wait, two weeks, sometimes three, before I knew whether the image I had imagined, had indeed materialized. That interval, between exposure and knowledge, was the first version of what this project is. Like the slow food movement today, this was slow silver photography.

At Nottingham Trent University I encountered my first pinhole camera, the first unit of my BA in Photography was to build and create images with one. I understood immediately that something both maddening and transformative was possible with it. I graduated with a First in Photography in 1998, my dissertation, *Deeds of War*, was acquired by the NTU library, and my photographs were selected for exhibition by the Royal Photographic Society.

Through the late 1990s I worked as a photojournalist with the International Committee of the Red Cross/Crescent, documenting people inside conflicts the world turned their back on. It was there I encountered Alistair Thain's large-format photographs made in Sarajevo during the siege, and understood that the gravity of a slow process is not a constraint. It was the point. That work was about witness, about making visible what others could not, or would not, see. It put a thought deep in the back of my mind. Why hadn't I taken the 5×4 camera I'd built into that same environment?

My practice since has moved between classical portraiture and abstract color in found industrial spaces — shot on film, in darkrooms I have built. The through-line: a fascination with applying old processes to the contemporary world, to see what they can still reveal. The Big Shoebox Project is where that becomes architecture, a camera built to make a single image in 45 minutes of sun, to stretch time, distort it, and make it visible. This is contemporary analog slow photography.

## 11. Appendix

### Camera Specification Summary
| Parameter | Value |
|-----------|-------|
| Container | 20ft ISO standard (6,058 × 2,438 × 2,591mm exterior) |
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm |
| Image plane (active) | <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm (~<!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin -->) |
| Container interior | 5,893 × 2,388mm (~19'4" × 7'10") |
| Image area | ~<!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> sq ft |
| Optimal pinhole | Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm (Rayleigh formula, λ=550nm) |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> |
| Baseline exposure | ~30–45 min (Ware New Cyanotype on muslin, f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->, full sun — no reciprocity correction) |
| Film plane movement | ±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt, ±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing, rigid plane on four corner rails |
| Front board | Fixed quick-change disc holder — interchangeable Ø80 carrier (pinhole board or Copal/Compur lens board) |
| Process | Cyanotype (Ware formula) on cotton muslin |
| Water system | Self-contained, ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints per resupply, off-grid capable |
| Transport | Commercial hire tilt-bed, no CDL required |

### Full Documentation
All technical reports, fabrication drawings, optical simulations, and shopping lists:
**[thebigshoebox.org](https://thebigshoebox.org/)**

### Sample Optical Renders
The [distortion renders](distortion-renders.md) demonstrate the range of optical projections available from the film-plane movement system — from an undistorted reference frame to combined tilt-and-swing projections where no lines remain parallel. These are not post-processing effects. They are the direct optical output of the camera's film-plane movements, modeled from first principles and replicable in the physical instrument.

## See Also

- [Cost Breakdown](project-cost-breakdown.md) — the full project budget
- [Cost Analysis](cost-analysis-report.md) — scenario cost modeling
- [Distortion Renders](distortion-renders.md) — sample optical output
- [Technical Blueprints](engineering-diagrams.md) - blueprints and designs
