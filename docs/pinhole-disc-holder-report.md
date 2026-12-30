<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Pinhole Disc Holder (Front Board)

<!-- brochure:skip -->
**Interactive 3D model** — the two-plate front plate on its gasket, neoprene washer, interchangeable carrier, retaining ring and its screws, with the shutter outside the wall. Drag to orbit, scroll to zoom; press **Animate**, or double-click the ring, to pull the retaining ring + its screws out along the optical axis and reveal the interchangeable carrier and the seat plate's four tapped holes (again to re-seat). In the *Shutter from outside* scene, double-click the transport screw, then the dark slide, to lift it out.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 pinhole disc holder, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=pinhole-disc-holder&amp;scene=Assembled&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=pinhole-disc-holder&amp;scene=Assembled" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

The front board carries the pinhole in the scene-facing long side wall of the container. This report specifies a simple **quick-change disc/lens-board holder**: an interchangeable **Ø80 carrier** is clamped against a neoprene light-seal washer by a circular retaining ring held with four screws. Carriers swap from inside the camera — a pinhole board (any diameter), or a **large-format lens board** taking a Copal/Compur 0, 1 or 3 shutter — with one 5mm hex key, so one compact holder serves as both the pinhole and the lens mount.

There is **no tilt or swing**. A pinhole is a point aperture: the image is a central projection *through the pinhole point*, determined only by the pinhole's position and the film plane, and is completely independent of the orientation of the plate that holds it. Tilting a pinhole board therefore does nothing to the image (it only moves the pinhole point by the small pivot offset). All perspective and keystone control lives in the **film-plane mechanism** (the rear standard), where tilting the *film* plane genuinely changes the projection.

The body of the report covers what the holder is and why; the shop drawings for the front plates, retaining ring, carrier, gasket, wall-frame adapter, lens board and shutter are in the [Fabrication Drawings](fab-pinhole-disc-holder.md).

---

## 2. Mechanism Overview

The holder is a compact front board mounted to the wall-frame adapter with a small bolt pattern (the adapter is part of this design, so it carries the matching pattern). Every metal part is a **waterjet-cut flat part from imperial 6061-T6 plate** — there is no lathe or milling work; the only operations after cutting are tapping four holes, deburring and black anodizing. Six elements:

- **ICP-01 Front plate** — two **Ø7in (Ø177.8)** plates bolted together to the wall-frame adapter (**4× M6 @ Ø150**):
  - **ICP-01B aperture plate**, **3/8in** 6061-T6, against the adapter: a straight **Ø72 light bore** and four Ø7 clearance holes for the ends of the ring screws.
  - **ICP-01A seat plate**, **1/4in** 6061-T6, on the camera side: its **Ø82 through-hole is the carrier seat** (the aperture plate's face is the seat floor), 6.35mm deep, which locates the carrier and reacts the weight of a lens; four M6 taps on a Ø100 circle (9mm clear of the seat wall) for the ring screws.
- **Adapter gasket** — a full-face **3/32in neoprene** gasket (Ø7in × Ø125) between the aperture plate and the adapter: the light and weather seal of that joint (§5).
- **Light-seal washer** — Ø82 OD × Ø72 ID × 1/16in neoprene. The carrier presses against it, sealing the aperture under the clamp.
- **Interchangeable carrier (ICP-02)** — **Ø80 × 5mm** 6061 disc: either a pinhole carrier or a **large-format lens board** drilled for a Copal/Compur 0, 1 or 3 shutter (see §3). Every carrier shares this one envelope, so the retaining ring seats them all identically.
- **Circular retaining ring (ICP-03)** — Ø120 OD × Ø70 bore × **1/4in** 6061-T6, cut from the same plate as the seat plate. The Ø70 bore is smaller than the carrier so the ring clamps its rim; it clears the light path.
- **Four ring screws** — M6 × 16mm flanged socket head, black-oxide alloy steel class 12.9, head Ø10, flange Ø12.5, 6mm high ([McMaster 92235A238](https://www.mcmaster.com/92235A238/)), on the Ø100 circle, into the seat plate's taps (each screw's end runs 3mm into the aperture plate's clearance hole). The flange bears on 2.75mm of the ring all round its Ø7 hole. The heads stand inside the camera but clear of the light: their inner edges are 74° off the axis, further out than the carrier lets light through (§4). They take a **5mm hex key**. At least 14.5mm of each is threaded; the plain part under the flange sits inside the ring. Black oxide suits dry places and rusts when wet, so keep water and chemistry off the ring.

**Quick-change:** the carrier is retained only by the ring and its four screws, so a carrier swap needs one 5mm hex key and leaves the wall mount alone (§7). The ring and its screws are on the inside: with the dark slide shut, a pinhole can be changed in the dark with the muslin loaded, and the screws and the seal stay out of the weather.

**Option, if the pinhole is changed often:** fit four thumb screws instead, M6 × 16mm stainless with a black plastic head, Ø26 × 7.8mm ([McMaster 96016A576](https://www.mcmaster.com/96016A576/)). They fit the same holes, need no tool, and shade none of the picture either: their inner edges are 68° off the axis.

![Pinhole Disc Holder — Sheet 1: General Arrangement](assets/pinhole-disc-holder-sheet1.png)

---

## 3. Interchangeable Carriers — Pinhole & Large-Format Lens

Every carrier is a **Ø80 × 5mm** disc, clamped by the retaining ring, so the camera's front optic changes without disturbing the wall mount.

### Pinhole boards

| Board | Aperture | Effect |
|-------|----------|--------|
| **Standard pinhole** | Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Within 2% of the Rayleigh optimum (<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm) for the <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm focal length — sharpest pinhole image (f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->) |
| **Sharper pinhole** | Ø1.5mm | Finer detail, ~2× dimmer (longer exposure) |
| **Brighter pinhole** | Ø3.0mm | ~2× brighter (shorter exposure), softer image |

**Not decided: who makes the holes.** The shim stock is chosen ([McMaster 9708K52](https://www.mcmaster.com/9708K52/)). The three holes can be drilled in it by a laser shop or by the owner; no process or price is settled.

The pinhole is **Ø<!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm**, within 2% of the Rayleigh optimum d = 1.9·√(f·λ) = Ø<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm at λ = 550nm, giving f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->. The focal length runs from the pinhole, in the shim on the carrier's camera face 24.5mm inboard of the wall, to the film racked fully back to the far rail limit. The shim is a Ø20 disc of **0.05mm (0.002in) full-hard aluminum**, bonded to the carrier; §4 says why it is that thin. The carrier bore behind it is a 120° countersink opening to Ø20 on the scene face. The corners of the racked-back film stand 46° off the axis, well inside it; §4 gives what is lit when the film comes forward.

### Large-format lens boards

The same Ø80 carrier accepts a lens board drilled for a standard large-format shutter, converting the camera to a lens optic (sharp, fast, controllable aperture). The Ø72 light aperture clears the shutter barrel of the whole Copal/Compur range:

| Shutter | Lens-board hole | Fits (Ø80 carrier / Ø72 aperture)? |
|---------|-----------------|-------------------------------------|
| Copal / Compur **0** | 34.6mm | ✅ |
| Copal / Compur **1** | 41.6mm | ✅ |
| Copal / Compur **3** | 65.0mm | ✅ (Ø65 barrel < Ø72 aperture; ~7.5mm rim on the Ø80 board) |

Board-hole diameters per [lensnotes.com](https://lensnotes.com/photography/lens-board/) (Copal 3 = 65.0mm, matching Compur 3) and the [Intrepid Camera Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) for 0/1 (§11). How a Copal/Compur shutter mounts in the lens board is drawn on **Sheet 4**; the board itself (drill one hole to suit) is Sheet 5 in the [Fabrication Drawings](fab-pinhole-disc-holder.md).

![Pinhole Disc Holder — Sheet 4: Copal/Compur Lens Mount](assets/pinhole-disc-holder-sheet4.png)

**Room for a lens.** With the dark slide shut (§6.1), a lens can stand up to <!-- BEGIN fact:psh_lens_room_mm -->52<!-- END fact:psh_lens_room_mm -->mm outward from its board. A longer one needs the slide left out and its own cap or shutter closed.

**Carrying a lens's weight.** A large-format lens is cantilevered forward of the board, so the retention is designed to react its weight and tipping moment: the board seats **6mm deep** in the Ø82 counterbore (which takes the shear and the moment against its wall — not the clamp), and the Ø120 × 6mm ring is drawn down by **four M6 screws** for axial clamp force. For a heavy, permanently-mounted Copal 3 lens the screws are simply run down firm; the seat, not the screws, carries the load.

---

## 4. Optical Specification

| Parameter | Value | Note |
|-----------|-------|------|
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | Pinhole (24.5mm inboard of the wall) to the film, racked fully back to the far rail limit |
| Standard pinhole Ø | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Within 2% of the Rayleigh optimum (<!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm), λ=550nm |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | f / d |

The image is a central projection through the pinhole point. Tilt and swing are provided by the **film-plane (rear standard) mechanism** — see the [Film Plane Mechanism Report](film-plane-mechanism-report.md); the resulting distortions are rendered in [Distortion Renders](distortion-renders.md).

### Image coverage

The holder passes full light to 60° off the axis all round, half at 63°, and none past 65.5°. The racked-back film's corners, at 46°, lie well inside that, but a film rolled forward, or tilted or swung at mid-rail, reaches past it. Depths are from the pinhole wall, and the black figures include what the camera's other parts shade:

- **Flat:** the whole picture gets full light with the film at <!-- BEGIN fact:fp_lit_full_mm -->1300<!-- END fact:fp_lit_full_mm -->mm or further back. Nearer, the edges darken; nearer than <!-- BEGIN fact:fp_lit_corner_mm -->1100<!-- END fact:fp_lit_corner_mm -->mm the corners go black.
- **Tilted or swung at mid-rail:** the edge toward the pinhole goes black (3% of the picture at 20° tilt, 9% at 40°; 9% at 12° swing, 20% at 28°).
- **Tilted or swung, then rolled fully back:** the whole picture is lit up to 30° tilt or 12° swing alone. At 40° tilt 0.1% goes black, at 20° swing 5%.
- **Fully forward:** 83% of the picture gets no light.

**What makes the black.** One part of the holder does: the carrier, whose 120° countersink stands in the light from 61° and shuts all of it off at 65.5°. The aperture plate's bore begins at 65.5° and the open shutter at 67.5°, both behind the carrier's edge, and the ring screws shade nothing.

No other part of the camera shades more than 0.1% of the picture in any position traced. The electrical panel, on the wall to the left of the pinhole, comes nearest: its main switch's knob and its side lip each touch the edge of the light, and its equipment box is placed to stay out of it ([Electrical Report §7.1](electrical-report.md)). Fully forward, a spray pipe shades 0.1%. Light also falls off naturally toward the edges, as it does from any pinhole.

![Image Coverage — light on the picture by film position](assets/image-coverage.png)

The maps are traced through the parts as built by `src/cad/image_light.py`.

### Why the shim is 0.05mm thick

Seen at an angle, a hole through a thick sheet is part covered by its own edge. The light a Ø2.15 hole loses that way, in % of what an infinitely thin sheet would pass:

| Shim thickness | At 46° (racked-back corners) | At 60° (edge of full light) | At 65° (edge of any light) |
|---|---|---|---|
| **0.05mm (fitted)** | 3% | 5% | 6% |
| 0.1mm (about a drinks can's wall, ref 10) | 6% | 10% | 13% |
| 0.25mm | 15% | 25% | 31% |
| 0.5mm | 30% | 50% | 61% |

Accept 0.1mm at most. No thickness in the table limits the angle of view: even 0.5mm passes some light out to 77°, further than the carrier does. The figures are geometry: the overlap of two circles, shifted by the thickness times the tangent of the angle.

---

## 5. Light Sealing

The neoprene washer, seated on the floor of the Ø82 seat (the aperture plate's face), seals the carrier-to-plate joint. Without it, light through the aperture could leak around the carrier's perimeter — the Ø80 carrier sits in the Ø82 seat with a ~1mm radial gap all round — into the camera. Every carrier is a **Ø80 × 5mm** disc (§3), so it fills the 6.35mm seat and stands ~0.25mm proud on the 1/16in washer; tightening the ring screws draws the retaining ring flat, pressing the carrier rim and compressing the washer against the seat floor to block the perimeter path. It is a single static compression seal. The straight Ø72 bore of the aperture plate forms the light path behind the carrier; light up to 50° off the axis, past the racked-back film's corners at 46°, passes it, the gasket bore, the adapter's Ø120 aperture and the open shutter with margin, so no taper is needed. The carrier is the only opening. The plate-to-adapter joint is sealed by the full-face 3/32in neoprene gasket, which also blocks light along the bolt holes (Sheet 5).

---

## 6. Wall Mounting

The pinhole wall (the scene-facing long side wall) is corrugated steel, so the front plate cannot seat on it directly. A flat steel **wall-frame adapter** — **Ø<!-- BEGIN fact:pdh_adapt_od_mm -->340<!-- END fact:pdh_adapt_od_mm --> × 1/4in A36**, welded to the corrugation's inner flat at the pinhole — presents the machined flat datum; every alignment reference starts from its face. It carries **4× M6 tapped holes on the Ø150 circle** (matching the plates), a **Ø120 aperture** (wider than the light the holder passes), and sits over a **Ø<!-- BEGIN fact:pdh_wall_apt_mm -->276<!-- END fact:pdh_wall_apt_mm -->mm aperture** cut through the corrugation for the shutter's pipe (§6.1). The two-plate front plate bolts to it over the gasket with **4× M6×25 zinc pan-head screws** at Ø150, each with a flat washer under the head, leaving 5.1–5.5mm of thread (gasket free to clamped) in the 1/4in adapter. The through-wall stack (weld, bolts, apertures, light path) is on **Sheet 3**; the adapter's shop drawing is Sheet 5 in the [Fabrication Drawings](fab-pinhole-disc-holder.md). The adapter goes on at the end of construction Phase 3, with the shutter outside it, whose dark slide keeps the hole closed until the holder is fitted ([Construction Report §6](construction-report.md#6-phase-3-framing)).

![Pinhole Disc Holder — Sheet 3: Container-Wall Section](assets/pinhole-disc-holder-sheet3.png)

### 6.1 Shutter

The shutter is a **dark slide**: a black aluminum plate that drops into a shallow steel frame on the outside of the wall and lifts right out for the
exposure. It covers the whole pinhole plate, so it works the same with a pinhole board or a lens board fitted.

- **Pipe.** A short length of 10in Schedule 10 steel pipe runs from the back of the adapter to the outer face of the wall. The wall is corrugated, so
  neither the adapter nor the frame could seal against it directly. The pipe gives both a flat, round end, wherever the folds fall. It is welded to
  the adapter inside, and all round to the edge of the wall cut. A smaller pipe would cut off the edges of the picture when the film is rolled forward.
- **Frame.** Two 16ga steel sheets with 1/8in spacers between them on three sides make a groove, open at the top. The frame is welded to the pipe's end.
- **Dark slide.** 0.080in 5052 aluminum, with a hand slot above the frame. It drops in until it stands on the bottom spacer, and is out when raised <!-- BEGIN fact:psh_lift_mm -->337<!-- END fact:psh_lift_mm -->mm.
- **Felt.** 1/16in black synthetic felt behind the slide, squeezed as the slide goes in, stops light at all four sides. Two gaps beside the bottom
  spacer drain rain.
- **Transport screw.** One M5 security screw holds the slide shut on the road and overnight. It goes through the top of the frame, above
  the opening, into a nut welded outside the pipe, so nothing of it stands in the light. It comes out on shooting days.

The frame stands <!-- BEGIN fact:psh_proud_mm -->6.22<!-- END fact:psh_proud_mm -->mm out from the wall's outer face, inside the line of the corner castings, so nothing sticks out on the truck. That line and the depth of the
folds are measured on the container before the pipe is cut ([Build Checkpoints §3.1](build-checkpoints.md#31-side-walls)). The felt's light seal has not been tested:
check it in full sun before the first exposure ([Operating Manual §1.8](operating-manual.md#18-light-leak-inspection)).

Open, the shutter takes no light from the racked-back film. Its effect on a film rolled forward is in the coverage figures of §4.

![Pinhole Disc Holder — Sheet 6: Shutter](assets/pinhole-disc-holder-sheet6.png)

The shop drawing is Sheet 7 in the [Fabrication Drawings](fab-pinhole-disc-holder.md).

---

## 7. Quick-Change

The holder is designed for a carrier swap with one tool, a 5mm hex key. The four M6 ring screws are the only fasteners between the carrier and the outside world: releasing them frees the retaining ring, and the carrier (pinhole board or lens board) lifts straight out of the Ø82 seat. The new carrier drops onto the washer in the same seat, and the ring, drawn down evenly by the screws, re-clamps it. The carrier-swap steps are an operating task ([Operating Manual — Changing the Front-Board Carrier](operating-manual.md#11-changing-the-front-board-carrier-pinhole-lens)). The whole front board can also be unbolted from the wall-frame adapter (4× M6) if the plates need service.

---

## 8. Fabrication Tolerances

| Feature | Nominal | Tolerance | Importance |
|---------|---------|-----------|------------|
| Seat-plate carrier hole Ø82 | Ø82.0 | +0.2/0.0 | Locates the Ø80 carrier (1mm radial gap) and reacts a lens's weight/moment |
| Carrier seat depth | 6.35mm (1/4in plate) | stock plate tolerance | Positive location + moment reaction for a lens board |
| Light bore Ø72 | Ø72.0 | +0.2/0.0 | Clearance only — clears a Copal 3 shutter barrel (Ø65), must not vignette |
| Ring-screw PCD Ø100 | Ø100.0 | ±0.2mm positional | Even clamp of the retaining ring; taps 9mm clear of the Ø82 seat wall |
| Retaining-ring bore Ø70 | Ø70.0 | ±0.15mm | Clamps the carrier rim without fouling the light path |
| Mount bolts M6 PCD | Ø150.0 | ±0.15mm positional | Must match the wall-frame adapter; drill the two plates as a pair |

Waterjet accuracy (±0.15mm) is ample: no fit on the holder is tighter than the carrier's 1mm radial clearance. The tolerances are carried as a **shop block on Sheets 2, 5 and 7** ([Fabrication Drawings](fab-pinhole-disc-holder.md)): profile and bore tolerances, PCD positional tolerances, mill-flat stock plate (no facing), deburred edges, datum scheme (A = the aperture plate's camera face, the seat floor; B = Ø82 seat axis), and black anodize after deburring.

---

## 9. Parts List

See the **[Master Shopping List, filtered to the front-board system](master-shopping-list.md?system=front-board)** for the same parts with suppliers, current prices, and click-to-sort/filter.

---

## 10. Service Items

The neoprene washer is the holder's main wearing part: it seals only while its seat is clean and unbroken, and it is a replaceable consumable once nicked or compression-set. The plate-to-adapter gasket is static and long-lived; cut a new one from the sheet whenever the plates are unbolted and it is torn or compression-set. The light seal also depends on the ring screws holding the retaining ring flat. The screws are black-oxide steel, which rusts when wet: replace any that rust. The felt behind the dark slide wears as the slide passes over it and holds grit: replace it when it is worn, torn or loose. Keep the frame's groove and its two drain gaps clear. The 0.05mm aluminum shim on a pinhole board is easily creased, so spare boards need flat, sleeved storage. The inspection schedule is an operating task ([Operating Manual — Maintenance](operating-manual.md)).

---

## 11. Source References

1. [Lenox Laser Precision Pinholes](https://lenoxlaser.com/blog/pinholes-and-apertures/) — Laser-drilled pinholes, one way to have the holes made.
2. [Intrepid Camera — Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) — Large-format lens data and the Copal/Compur 0/1 lens-board hole diameters (34.6 / 41.6mm).
3. [lensnotes.com — Lens Boards](https://lensnotes.com/photography/lens-board/) — Standard board sizes + the full Copal/Compur shutter-hole set; Copal 3 = 65.0mm (matching Compur 3), the value adopted here over Intrepid's 61.5.
4. [S.K. Grimes — Lens Board Mountings](https://skgrimes.com/lens-board-mountings/) — how a Copal/Compur shutter mounts to a lens board (front flange + rear retaining ring); the Sheet 4 mount.
5. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — Rear standard (film-plane) tilt and swing.
6. [Pinhole Wall & Front-Board Mount](pinhole-report.md) — the wall aperture and wall-frame adapter interface; pinhole optics are in the [Pinhole Optics Report](pinhole-optics-report.md).
7. [McMaster-Carr 92235A238](https://www.mcmaster.com/92235A238/) — flanged socket head screws, M6 × 16mm, for the retaining ring; [96016A576](https://www.mcmaster.com/96016A576/) — plastic-head thumb screws, M6 × 16mm stainless, the option for frequent changes.
8. [McMaster-Carr — Neoprene Rubber Sheet](https://www.mcmaster.com/products/neoprene-rubber/) — Light-seal washer and adapter-gasket stock.
9. [McMaster-Carr 9708K52](https://www.mcmaster.com/9708K52/) — aluminum shim stock, 0.002in full hard, for the pinhole shims.
10. [Alustory — Lightweight packaging](https://alustory.international-aluminium.org/packaging/lightweight/) — wall thickness of a drinks can, the everyday comparison for the thickest shim to accept.
