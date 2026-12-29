<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Pinhole Disc Holder (Front Board)

## 1. Purpose

The front board carries the pinhole in the scene-facing long side wall of the container. This report specifies a simple **quick-change disc/lens-board holder**: an interchangeable **Ø80 carrier** is clamped against a neoprene light-seal washer by a circular retaining ring held with four star knobs. Carriers swap in seconds — a pinhole board (any diameter), or a **large-format lens board** taking a Copal/Compur 0, 1 or 3 shutter — with no tools beyond fingers, so one compact holder serves as both the pinhole and the lens mount.

There is **no tilt or swing**. A pinhole is a point aperture: the image is a central projection *through the pinhole point*, determined only by the pinhole's position and the film plane, and is completely independent of the orientation of the plate that holds it. Tilting a pinhole board therefore does nothing to the image (it only moves the pinhole point by the small pivot offset). All perspective and keystone control lives in the **film-plane mechanism** (the rear standard), where tilting the *film* plane genuinely changes the projection.

The body of the report covers what the holder is and why; the shop drawings for the front plates, retaining ring, carrier, gasket, wall-frame adapter and lens board are in [Appendix A](#appendix-a-fabrication-drawings).

---

## 2. Mechanism Overview

The holder is a compact front board mounted to the wall-frame adapter with a small bolt pattern (the adapter is part of this design, so it carries the matching pattern). Every metal part is a **waterjet-cut flat part from imperial 6061-T6 plate** — there is no lathe or milling work; the only operations after cutting are tapping four holes, deburring and black anodizing. Six elements:

- **ICP-01 Front plate** — two **Ø7in (Ø177.8)** plates bolted together to the wall-frame adapter (**4× M6 @ Ø150**):
  - **ICP-01B aperture plate**, **3/8in** 6061-T6, against the adapter: a straight **Ø72 light bore** and four Ø7 clearance holes for the star-knob studs.
  - **ICP-01A seat plate**, **1/4in** 6061-T6, on the camera side: its **Ø82 through-hole is the carrier seat** (the aperture plate's face is the seat floor), 6.35mm deep, which locates the carrier and reacts the weight of a lens; four M6 taps on a Ø100 circle (9mm clear of the seat wall) for the star knobs.
- **Adapter gasket** — a full-face **3/32in neoprene** gasket (Ø7in × Ø125) between the aperture plate and the adapter: the light and weather seal of that joint (§5).
- **Light-seal washer** — Ø82 OD × Ø72 ID × 1/16in neoprene. The carrier presses against it, sealing the aperture under the clamp.
- **Interchangeable carrier (ICP-02)** — **Ø80 × 5mm** 6061 disc: either a pinhole carrier or a **large-format lens board** drilled for a Copal/Compur 0, 1 or 3 shutter (see §3). Every carrier shares this one envelope, so the retaining ring seats them all identically.
- **Circular retaining ring (ICP-03)** — Ø120 OD × Ø70 bore × **1/4in** 6061-T6, cut from the same plate as the seat plate. The Ø70 bore is smaller than the carrier so the ring clamps its rim; it clears the light path.
- **Four star knobs** — Ø32 on an M6 × 16mm stainless stud ([McMaster 2907T56](https://www.mcmaster.com/2907T56/), the film plane's rail-brake knob), on the Ø100 circle, into the seat plate's taps (each stud's tail runs 3mm into the aperture plate's clearance hole). They stand inside the camera, outside the light to the racked-back film: its corners stand 46° off the axis, the knobs' inner edges 52°. They shade the diagonals of a film rolled well forward (§4).

**Quick-change:** the carrier is retained only by the ring and four hand-turned star knobs, so a carrier swap takes about 30 seconds with no tools (§7).

**Interactive 3D model** — the two-plate front plate on its gasket, neoprene washer, interchangeable carrier, retaining ring and star knobs. Drag to orbit, scroll to zoom; **click the ring** to pull the retaining ring + star knobs out along the optical axis and reveal the interchangeable carrier and the seat plate's four tapped holes (click again to re-seat).

<!-- brochure:skip -->
<div class="sketchfab-embed-wrapper">
  <div style="position:relative;width:100%;padding-bottom:56.25%;">
    <iframe title="TBS-001 Pinhole Disc Holder" frameborder="0" allowfullscreen mozallowfullscreen="true" webkitallowfullscreen="true" allow="autoplay; fullscreen; xr-spatial-tracking" execution-while-out-of-viewport execution-while-not-rendered web-share src="https://sketchfab.com/models/4ce663d3fe3e4a2e99c0643dad5bfffe/embed" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"></iframe>
  </div>
  <p style="font-size: 13px; font-weight: normal; margin: 5px; color: #4A4A4A;"><a href="https://sketchfab.com/3d-models/tbs-001-pinhole-disc-holder-4ce663d3fe3e4a2e99c0643dad5bfffe?utm_medium=embed&utm_campaign=share-popup&utm_content=4ce663d3fe3e4a2e99c0643dad5bfffe" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">TBS-001 Pinhole Disc Holder</a> by <a href="https://sketchfab.com/alvin91403?utm_medium=embed&utm_campaign=share-popup&utm_content=4ce663d3fe3e4a2e99c0643dad5bfffe" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">alvin91403</a> on <a href="https://sketchfab.com?utm_medium=embed&utm_campaign=share-popup&utm_content=4ce663d3fe3e4a2e99c0643dad5bfffe" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">Sketchfab</a></p>
</div>
<!-- brochure:endskip -->

![Pinhole Disc Holder — Sheet 1: General Arrangement](assets/pinhole-disc-holder-sheet1.png)

---

## 3. Interchangeable Carriers — Pinhole & Large-Format Lens

Every carrier is a **Ø80 × 5mm** disc, clamped by the retaining ring, so the camera's front optic changes in seconds.

### Pinhole boards

| Board | Aperture | Effect |
|-------|----------|--------|
| **Standard pinhole** | Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Within 2% of the Rayleigh optimum (<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm) for the <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm focal length — sharpest pinhole image (f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->) |
| **Sharper pinhole** | Ø1.5mm | Finer detail, ~2× dimmer (longer exposure) |
| **Brighter pinhole** | Ø3.0mm | ~2× brighter (shorter exposure), softer image |

The pinhole is **Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm**, within 2% of the Rayleigh optimum d = 1.9·√(f·λ) = Ø<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm at λ = 550nm, giving f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->. The focal length runs from the pinhole, in the shim on the carrier's camera face 24.5mm inboard of the wall, to the film racked fully back to the far rail limit. The carrier bore behind the shim is a 120° countersink opening to Ø20 on the scene face. The corners of the racked-back film stand 46° off the axis, well inside it; §4 gives what is lit when the film comes forward.

### Large-format lens boards

The same Ø80 carrier accepts a lens board drilled for a standard large-format shutter, converting the camera to a lens optic (sharp, fast, controllable aperture). The Ø72 light aperture clears the shutter barrel of the whole Copal/Compur range:

| Shutter | Lens-board hole | Fits (Ø80 carrier / Ø72 aperture)? |
|---------|-----------------|-------------------------------------|
| Copal / Compur **0** | 34.6mm | ✅ |
| Copal / Compur **1** | 41.6mm | ✅ |
| Copal / Compur **3** | 65.0mm | ✅ (Ø65 barrel < Ø72 aperture; ~7.5mm rim on the Ø80 board) |

Board-hole diameters per [lensnotes.com](https://lensnotes.com/photography/lens-board/) (Copal 3 = 65.0mm, matching Compur 3) and the [Intrepid Camera Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) for 0/1 (§11). How a Copal/Compur shutter mounts in the lens board is drawn on **Sheet 4**; the board itself (drill one hole to suit) is Sheet 5 in [Appendix A](#appendix-a-fabrication-drawings).

![Pinhole Disc Holder — Sheet 4: Copal/Compur Lens Mount](assets/pinhole-disc-holder-sheet4.png)

**Carrying a lens's weight.** A large-format lens is cantilevered forward of the board, so the retention is designed to react its weight and tipping moment: the board seats **6mm deep** in the Ø82 counterbore (which takes the shear and the moment against its wall — not the clamp), and the Ø120 × 6mm ring is drawn down by **four M6 star knobs** for axial clamp force. For a heavy, permanently-mounted Copal 3 lens the knobs are simply run down firm; the seat, not the knobs, carries the load.

---

## 4. Optical Specification

| Parameter | Value | Note |
|-----------|-------|------|
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | Pinhole (24.5mm inboard of the wall) to the film, racked fully back to the far rail limit |
| Standard pinhole Ø | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Within 2% of the Rayleigh optimum (<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm), λ=550nm |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | f / d |

The image is a central projection through the pinhole point. Tilt and swing are provided by the **film-plane (rear standard) mechanism** — see the [Film Plane Mechanism Report](film-plane-mechanism-report.md); the resulting distortions are rendered in [Distortion Renders](distortion-renders.md).

### Image coverage

The holder passes full light to about 54° off the axis on the diagonals through the star knobs and 58° or more elsewhere. The racked-back film lies well inside that, but a film rolled forward, or tilted or swung at mid-rail, reaches past it. Depths are from the pinhole wall:

- **Flat:** the whole picture gets full light with the film at <!-- BEGIN fact:fp_lit_full_mm -->1370<!-- END fact:fp_lit_full_mm -->mm or further back. Nearer, the edges darken; nearer than <!-- BEGIN fact:fp_lit_corner_mm -->1170<!-- END fact:fp_lit_corner_mm -->mm the corners go black.
- **Tilted or swung at mid-rail:** the edge toward the pinhole goes black (7% of the picture at 20° tilt, 14% at 12° swing).
- **Tilted or swung, then rolled fully back:** the whole picture is lit up to 30° tilt or 12° swing alone. At 40° tilt 1% goes black, at 20° swing 8%.

What makes the black areas depends on the direction. To the sides it is the edge of the cut in the container wall, from 62° off the axis. On the diagonals it is the star knobs, from 55°. Above and below it is the pinhole carrier, from about 65°; the aperture plate behind it would stop the light 1° later, so a wider countersink would gain almost nothing. Light also falls off naturally toward the edges, as it does from any pinhole.

![Image Coverage — light on the picture by film position](assets/image-coverage.png)

The maps are traced through the parts as built by `src/cad/image_light.py`.

---

## 5. Light Sealing

The neoprene washer, seated on the floor of the Ø82 seat (the aperture plate's face), seals the carrier-to-plate joint. Without it, light through the aperture could leak around the carrier's perimeter — the Ø80 carrier sits in the Ø82 seat with a ~1mm radial gap all round — into the camera. Every carrier is a **Ø80 × 5mm** disc (§3), so it fills the 6.35mm seat and stands ~0.25mm proud on the 1/16in washer; tightening the star knobs draws the retaining ring flat, pressing the carrier rim and compressing the washer against the seat floor to block the perimeter path. It is a single static compression seal. The straight Ø72 bore of the aperture plate forms the light path behind the carrier; light up to 50° off the axis, past the racked-back film's corners at 46°, passes it, the gasket bore, the adapter's Ø120 aperture and the Ø150 wall cut with margin, so no taper is needed. The carrier is the only opening. The plate-to-adapter joint is sealed by the full-face 3/32in neoprene gasket, which also blocks light along the bolt holes (Sheet 5).

---

## 6. Wall Mounting

The pinhole wall (the scene-facing long side wall) is corrugated steel, so the front plate cannot seat on it directly. A flat steel **wall-frame adapter** — **Ø240 × 1/4in A36**, welded to the interior crests of the corrugation — presents the machined flat datum; every alignment reference starts from its face. It carries **4× M6 tapped holes on the Ø150 circle** (matching the plates), a **Ø120 aperture** (wider than the light the holder passes), and sits over a **Ø<!-- BEGIN fact:pdh_wall_apt_mm -->170<!-- END fact:pdh_wall_apt_mm -->mm aperture** cut through the corrugation, whose edge stands 7mm outside the M6 holes and leaves 35mm of wall behind the adapter's rim all round. The two-plate front plate bolts to it over the gasket with **4× M6×25 zinc pan-head screws** at Ø150, each with a flat washer under the head, leaving 5.1–5.5mm of thread (gasket free to clamped) in the 1/4in adapter. The through-wall stack (weld, bolts, apertures, light path) is on **Sheet 3**; the adapter's shop drawing is Sheet 5 in [Appendix A](#appendix-a-fabrication-drawings). The adapter goes on at the end of construction Phase 3, with a blank plate over it until the holder is fitted ([Construction Report §6](construction-report.md#6-phase-3-framing)).

![Pinhole Disc Holder — Sheet 3: Container-Wall Section](assets/pinhole-disc-holder-sheet3.png)

---

## 7. Quick-Change

The holder is designed for a tool-free carrier swap. The four M6 star knobs are the only fasteners between the carrier and the outside world: releasing them frees the retaining ring, and the carrier (pinhole board or lens board) lifts straight out of the Ø82 seat. The new carrier drops onto the washer in the same seat, and the ring, drawn down evenly by the knobs, re-clamps it. A swap takes about 30 seconds; the carrier-swap steps are an operating task ([Operating Manual — Changing the Front-Board Carrier](operating-manual.md#11-changing-the-front-board-carrier-pinhole-lens)). The whole front board can also be unbolted from the wall-frame adapter (4× M6) if the plates need service.

---

## 8. Fabrication Tolerances

| Feature | Nominal | Tolerance | Importance |
|---------|---------|-----------|------------|
| Seat-plate carrier hole Ø82 | Ø82.0 | +0.2/0.0 | Locates the Ø80 carrier (1mm radial gap) and reacts a lens's weight/moment |
| Carrier seat depth | 6.35mm (1/4in plate) | stock plate tolerance | Positive location + moment reaction for a lens board |
| Light bore Ø72 | Ø72.0 | +0.2/0.0 | Clearance only — clears a Copal 3 shutter barrel (Ø65), must not vignette |
| Star-knob PCD Ø100 | Ø100.0 | ±0.2mm positional | Even clamp of the retaining ring; taps 9mm clear of the Ø82 seat wall |
| Retaining-ring bore Ø70 | Ø70.0 | ±0.15mm | Clamps the carrier rim without fouling the light path |
| Mount bolts M6 PCD | Ø150.0 | ±0.15mm positional | Must match the wall-frame adapter; drill the two plates as a pair |

Waterjet accuracy (±0.15mm) is ample: no fit on the holder is tighter than the carrier's 1mm radial clearance. The tolerances are carried as a **shop block on Sheets 2 and 5** ([Appendix A](#appendix-a-fabrication-drawings)): profile and bore tolerances, PCD positional tolerances, mill-flat stock plate (no facing), deburred edges, datum scheme (A = the aperture plate's camera face, the seat floor; B = Ø82 seat axis), and black anodize after deburring.

---

## 9. Parts List

See the **[Master Shopping List, filtered to the front-board system](master-shopping-list.md?system=front-board)** for the same parts with suppliers, current prices, and click-to-sort/filter.

---

## 10. Service Items

The neoprene washer is the holder's main wearing part: it seals only while its seat is clean and unbroken, and it is a replaceable consumable once nicked or compression-set. The plate-to-adapter gasket is static and long-lived; cut a new one from the sheet whenever the plates are unbolted and it is torn or compression-set. The light seal also depends on the star knobs holding the retaining ring flat. The SS-302 shim on a pinhole board is easily creased, so spare boards need flat, sleeved storage. The inspection schedule is an operating task ([Operating Manual — Maintenance](operating-manual.md)).

---

## 11. Source References

1. [Lenox Laser Precision Pinholes](https://lenoxlaser.com/blog/pinholes-and-apertures/) — Pinhole board fabrication (the standard Rayleigh pinhole and alternates, SS-302 shim).
2. [Intrepid Camera — Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) — Large-format lens data and the Copal/Compur 0/1 lens-board hole diameters (34.6 / 41.6mm).
3. [lensnotes.com — Lens Boards](https://lensnotes.com/photography/lens-board/) — Standard board sizes + the full Copal/Compur shutter-hole set; Copal 3 = 65.0mm (matching Compur 3), the value adopted here over Intrepid's 61.5.
4. [S.K. Grimes — Lens Board Mountings](https://skgrimes.com/lens-board-mountings/) — how a Copal/Compur shutter mounts to a lens board (front flange + rear retaining ring); the Sheet 4 mount.
5. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — Rear standard (film-plane) tilt and swing.
6. [Pinhole Wall & Front-Board Mount](pinhole-report.md) — the wall aperture and wall-frame adapter interface; pinhole optics are in the [Pinhole Optics Report](pinhole-optics-report.md).
7. [McMaster-Carr 2907T56](https://www.mcmaster.com/2907T56/) — DIN 6336 star knobs, M6 × 16mm stainless stud, for the retaining ring.
8. [McMaster-Carr — Neoprene Rubber Sheet](https://www.mcmaster.com/products/neoprene-rubber/) — Light-seal washer and adapter-gasket stock.

---

## Appendix A. Fabrication Drawings

Shop drawings for the waterjet holder parts, the gasket, the wall-frame adapter and the lens board.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 2 | Seat plate (ICP-01A), aperture plate (ICP-01B), retaining ring (ICP-03), carrier (ICP-02) | Ø7in × 1/4in seat plate: Ø82 seat hole, 4× M6 tap on Ø100, 4× Ø7 on Ø150; Ø7in × 3/8in aperture plate: Ø72 bore, 4× Ø7 on Ø100 and Ø150; Ø120 × 1/4in ring: Ø70 bore, Ø7 clearance holes; Ø80 carrier: pinhole bore and countersink; tolerance block |
| 5 | Wall-frame adapter, lens board, gasket + washer | Ø240 × 1/4in A36 adapter: Ø120 aperture, 4× M6 tap on Ø150; Ø80 × 5mm lens board: Copal 0 / 1 / 3 hole options (drill one); 3/32in neoprene gasket Ø7in × Ø125 and 1/16in washer Ø82 × Ø72; tolerance block |

![Pinhole Disc Holder — Sheet 2: Fabrication](assets/pinhole-disc-holder-sheet2.png)

![Pinhole Disc Holder — Sheet 5: Fabrication — Wall-Frame Adapter, Lens Board & Gaskets](assets/pinhole-disc-holder-sheet5.png)
