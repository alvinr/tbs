<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Muslin Magnetic Mount — Mechanism Design

## 1. Purpose

The photosensitive muslin must be held taut against the [film plane's](film-plane-mechanism-report.md) ACM
backing through exposures of 30–45 minutes, at any tilt up to ±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° and any swing up to
±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°. Loading and unloading happen under the red safelight, so the mount must be easy to place by feel.

The muslin is cut to the processing tray, <!-- BEGIN fact:muslin_cut_width_mm -->4,249<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->2,000<!-- END fact:muslin_cut_height_mm -->mm, so it lies on the ACM about
47–70mm inside the film-plane frame on every side and cannot be gripped at the frame edge. It is held
on the ACM face instead: a **magnet-receptive strip** is bonded to the ACM under each muslin edge, and
**disc magnets** press the muslin onto it.

---

## 2. Layout

<!-- BEGIN fact:magnet_count -->82<!-- END fact:magnet_count --> magnets at <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm pitch hold **all four edges**, each magnet 13mm in from the muslin edge.
Nothing wraps the frame edge, so the bottom edge, beside the walkway, is held like the others.

| Edge | Length | Magnets |
|------|--------|---------|
| Top | <!-- BEGIN fact:muslin_cut_width_mm -->4,249<!-- END fact:muslin_cut_width_mm -->mm | 29 |
| Bottom | <!-- BEGIN fact:muslin_cut_width_mm -->4,249<!-- END fact:muslin_cut_width_mm -->mm | 29 |
| Left | <!-- BEGIN fact:muslin_cut_height_mm -->2,000<!-- END fact:muslin_cut_height_mm -->mm | 12 (corners counted on top and bottom) |
| Right | <!-- BEGIN fact:muslin_cut_height_mm -->2,000<!-- END fact:muslin_cut_height_mm -->mm | 12 |
| **Total** | | **<!-- BEGIN fact:magnet_count -->82<!-- END fact:magnet_count -->** |

The mounting sequence is [Operating Manual §2.2](operating-manual.md).

---

## 3. Mechanism

![Muslin magnetic mount — Sheet 6](assets/film-plane-sheet6.png)

### 3.1 Receptive Strip

A rubber sheet loaded with iron oxide, 0.76mm thick with an adhesive back
([McMaster 1086N12](https://www.mcmaster.com/1086N12/)), is cut with scissors into 1in strips and bonded to
the ACM under the four muslin edges, about 12.5 m in all. Each strip runs 6mm outboard of the muslin edge
to allow for placement. The sheet has a smooth black rubber face and no exposed metal, so nothing ferrous
touches the sensitizer. It is rated for indoor use from 0 to 160 °F, which covers the container interior.

### 3.2 Magnets

The magnets are 1in × 1/8in N52 neodymium discs, magnetized through the thickness, **powder-coated**.
The powder coat is a polymer skin, so no metal touches the sensitizer and the coat grips the fabric; a
plated finish (nickel, chrome or zinc) would leave bare metal in the wet, mildly acidic sensitizer, and
cadmium plating is toxic. The equivalent nickel-plated disc is rated 16 lbf on thick steel
([McMaster 5862K107](https://www.mcmaster.com/5862K107/)). Each magnet stands about 3.3mm proud of the
muslin. Eight spares are carried. The magnets are stored in a divided box, because loose discs snap
together.

### 3.3 Holding Force

The load is the muslin's weight while the sensitizer is wet, carried mainly by the top edge when the
plane is upright:

| Quantity | Value | Basis |
|---|---|---|
| Muslin area | 8.5 m² | <!-- BEGIN fact:muslin_cut_width_mm -->4,249<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->2,000<!-- END fact:muslin_cut_height_mm -->mm |
| Dry muslin | ~1.3 kg | ~150 g/m², medium-weight cotton (assumed) |
| Wet sensitizer | ~2.0 kg | ~0.24 kg/m², double-coated ([Photosensitive Plane Options §3](photosensitive-plane-options.md)) |
| Weight, wet | ~32 N | |
| Per top-edge magnet (29) | ~1.1 N of shear | |
| Pull needed, friction ≈ 0.5 (assumed), safety factor 3 | **≥ 7 N (1.6 lbf)** per magnet | |

The side and bottom magnets add to this, and at the 40° tilt the load is shared across all four edges.
The magnets' 16 lbf rating is on thick steel; on a thin iron-oxide sheet, through a layer of muslin, the
pull is a fraction of it. **Before buying the full set, pull-test a few magnets on a sample strip** with a
spring scale. If they hold well above 7 N, the thinner 1/16in disc
([McMaster 5862K154](https://www.mcmaster.com/5862K154/), 8 lbf) is a cheaper alternative.

### 3.4 Coating Around the Magnets

The sensitizer is applied with the muslin mounted ([Operating Manual §2.5](operating-manual.md)), so each
magnet leaves a small uncoated, unexposed disc in the outer ~26mm of the muslin. That border is accepted
as part of the print; the edge brushing works around the magnets, and the image inside it is unaffected.

---

## 4. Parts List

See the **[Master Shopping List, filtered to the muslin mount](master-shopping-list.md?system=clamp)** for the
parts with suppliers, prices and SKUs.

**Muslin mount cost:** <!-- BEGIN costing:clamp-system-low -->$473<!-- END costing:clamp-system-low --> (90 magnets and 2 ft of receptive sheet).

---

## 5. Maintenance

The magnets are rinsed and dried after each session, since they sit in the sensitizer; a disc whose
powder coat chips through to metal is replaced. The receptive strip is a long-life part, checked for lifted
lengths. The schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 6. Source References

1. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — the rigid film plane and its ACM backing that the mount sits on.
2. [McMaster 1086N12 — magnet-receptive sheet](https://www.mcmaster.com/1086N12/) — rubber + iron oxide, adhesive back, 0.03in thick, indoor, 0–160 °F.
3. [McMaster 5862K107 — N52 disc magnet, 1in × 1/8in](https://www.mcmaster.com/5862K107/) — 16 lbf max pull (nickel-plated equivalent of the powder-coated disc).
4. [McMaster 5862K154 — N52 disc magnet, 1in × 1/16in](https://www.mcmaster.com/5862K154/) — 8 lbf; the cheaper alternative if the pull test allows.
5. [Photosensitive Plane Options §3](photosensitive-plane-options.md) — sensitizer volume per square meter.
