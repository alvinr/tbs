<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Muslin Magnetic Mount — Mechanism Design

## 1. Purpose

The photosensitive muslin must be held taut against the [film plane's](film-plane-mechanism-report.md) ACM
backing through exposures of 30–45 minutes, at any tilt up to ±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° and any swing up to
±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°. Loading and unloading happen under the red safelight, so the mount must be easy to place by feel.

The muslin is cut to <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm and lies on the ACM backing
<!-- BEGIN fact:muslin_frame_inset_mm -->20<!-- END fact:muslin_frame_inset_mm -->mm inside the film-plane frame edge on every side. It is held on the ACM face: a **magnet-receptive
strip** is bonded to the ACM under each muslin edge, and **threaded encased magnets**, each with a knob,
press the muslin onto it.

---

## 2. Layout

<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> magnets at <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm pitch hold **all four edges**, each magnet centered 19mm in from the muslin edge.
Nothing wraps the frame edge, so the bottom edge, beside the walkway, is held like the others.

| Edge | Length | Magnets |
|------|--------|---------|
| Top | <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm -->mm | <!-- BEGIN fact:magnet_n_long -->28<!-- END fact:magnet_n_long --> |
| Bottom | <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm -->mm | <!-- BEGIN fact:magnet_n_long -->28<!-- END fact:magnet_n_long --> |
| Left | <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm | <!-- BEGIN fact:magnet_n_short -->11<!-- END fact:magnet_n_short --> (corners counted on top and bottom) |
| Right | <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm | <!-- BEGIN fact:magnet_n_short -->11<!-- END fact:magnet_n_short --> |
| **Total** | | **<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count -->** |

The mounting sequence is [Operating Manual §2.2](operating-manual.md).

---

## 3. Mechanism

![Muslin magnetic mount — Sheet E9](assets/film-plane-e9.png)

### 3.1 Receptive Strip

A rubber sheet loaded with iron oxide, 0.76mm thick with an adhesive back
([McMaster 1086N12](https://www.mcmaster.com/1086N12/)), is cut with scissors into <!-- BEGIN fact:magnet_strip_mm -->50<!-- END fact:magnet_strip_mm -->mm strips (6 per foot
of sheet) and bonded to the ACM under the four muslin edges, about <!-- BEGIN fact:magnet_tape_len_m -->12.1<!-- END fact:magnet_tape_len_m --> m in all, wide enough to seat the
42mm magnet face. Each strip runs 6mm outboard of the muslin edge
to allow for placement. The sheet has a smooth black rubber face and no exposed metal, so nothing ferrous
touches the sensitizer. It is rated for indoor use from 0 to 160 °F, which covers the container interior.

### 3.2 Magnets

The magnets are threaded encased ceramic discs: a C8 ceramic magnet in a **powder-coated steel case**,
42mm across and 9mm thick, with an M6 stud on the back
([McMaster 5819K127](https://www.mcmaster.com/5819K127/), 21 lbf on bare iron in direct contact). The
powder coat is a polymer skin, so no bare metal touches the sensitizer; a plated finish (nickel, chrome or
zinc) would leave bare metal in the wet, mildly acidic sensitizer, and cadmium plating is toxic. Ceramic
magnets resist corrosion, and the case protects them from chipping. The stud faces the pinhole and takes a
two-arm **knob** ([McMaster 65035K26](https://www.mcmaster.com/65035K26/), M6 blind thread 12mm deep), so
each magnet is placed and lifted by feel under the safelight. Magnet and knob stand 28mm proud of the
muslin, inside the frame upstand. Eight spares are carried, in a divided box.

### 3.3 Holding Force

The load is the muslin's weight while the sensitizer is wet, carried mainly by the top edge when the
plane is upright:

| Quantity | Value | Basis |
|---|---|---|
| Muslin area | 8.0 m² | <!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm |
| Dry muslin | ~1.2 kg | ~150 g/m², medium-weight cotton (assumed) |
| Wet sensitizer | ~1.9 kg | ~0.24 kg/m², double-coated ([Photosensitive Plane Options §3](photosensitive-plane-options.md)) |
| Weight, wet | ~31 N | |
| Per top-edge magnet (<!-- BEGIN fact:magnet_n_long -->28<!-- END fact:magnet_n_long -->) | ~1.1 N of shear | |
| Pull needed, friction ≈ 0.5 (assumed), safety factor 3 | **≥ 7 N (1.6 lbf)** per magnet | |

The side and bottom magnets add to this, and at the <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt the load is shared across all four edges.
The magnets' 21 lbf rating is on bare iron in direct contact; on a thin iron-oxide sheet, through a layer
of muslin, the pull is a fraction of it, which is why the 42mm size is chosen over the 32mm (9 lbf).
The required pull is confirmed by test; until it passes, the magnet choice is provisional.

> **⚠ Pull test — at the physical-validation stage**, once the first magnets and receptive sheet are
> on hand.
> 1. Bond a <!-- BEGIN fact:magnet_strip_mm -->50<!-- END fact:magnet_strip_mm -->mm strip to an ACM offcut, as on the film plane.
> 2. Lay one layer of muslin over it and set a magnet on top.
> 3. Pull each magnet straight off with a spring scale (with a hook on the knob or stud), dry and then
>    with the muslin wetted.
> 4. **Pass:** every reading ≥ 7 N (1.6 lbf).
>
> If they pass with a wide margin, the 32mm magnet ([McMaster 5819K118](https://www.mcmaster.com/5819K118/),
> 9 lbf) is a cheaper alternative with a smaller print border; test it the same way. If they fail, the
> design needs a stronger magnet or a steel receiver strip.

### 3.4 Coating Around the Magnets

The sensitizer is applied with the muslin mounted ([Operating Manual §2.5](operating-manual.md)), so each
magnet leaves an uncoated, unexposed disc in the outer ~40mm of the muslin. That border is accepted
as part of the print; the edge brushing works around the magnets, and the image inside it is unaffected.

---

## 4. Parts List

See the **[Master Shopping List, filtered to the muslin mount](master-shopping-list.md?system=clamp)** for the
parts with suppliers, prices and SKUs.

**Muslin mount cost:** <!-- BEGIN costing:clamp-system-low -->$677<!-- END costing:clamp-system-low --> (<!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> magnets plus 8 spares, a knob for each, and 2 ft of receptive sheet).

---

## 5. Maintenance

The magnets and knobs are rinsed and dried after each session, since they sit in the sensitizer; a magnet
whose powder coat chips through to metal is replaced. The receptive strip is a long-life part, checked for lifted
lengths. The schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 6. Source References

1. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — the rigid film plane and its ACM backing that the mount sits on.
2. [McMaster 1086N12 — magnet-receptive sheet](https://www.mcmaster.com/1086N12/) — rubber + iron oxide, adhesive back, 0.03in thick, indoor, 0–160 °F.
3. [McMaster 5819K127 — threaded encased ceramic disc magnet, 42mm, M6](https://www.mcmaster.com/5819K127/) — powder-coated steel case, C8, 21 lbf max pull on bare iron, 120 °F max.
4. [McMaster 5819K118 — threaded encased ceramic disc magnet, 32mm, M6](https://www.mcmaster.com/5819K118/) — 9 lbf; the cheaper alternative if the pull test allows.
5. [McMaster 65035K26 — two-arm knob, M6 × 1](https://www.mcmaster.com/65035K26/) — 29mm span, 19mm long, blind thread 12mm deep.
6. [Photosensitive Plane Options §3](photosensitive-plane-options.md) — sensitizer volume per square meter.
