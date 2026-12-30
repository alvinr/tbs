<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Pinhole Wall & Front-Board Mount

<!-- brochure:skip -->
**Interactive 3D model** — the pinhole disc holder that bolts to the adapter. Drag to orbit, scroll to zoom; press **Animate**, or double-click the ring, to pull the retaining ring off and show the carrier. In the *Shutter from outside* scene, double-click the transport screw, then the dark slide, to lift it out.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 pinhole disc holder, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=pinhole-disc-holder&amp;scene=Assembled&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=pinhole-disc-holder&amp;scene=Assembled" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

The pinhole wall is the scene-facing long side wall of the container — the plane that carries the camera's aperture. The optical axis runs across the container's width to the film plane on the opposite long wall. This report covers the **wall interface**: the aperture cut through the container wall, the flat **wall-frame adapter** that the front board bolts to, and the **shutter** that closes the aperture from outside. The front board itself — the interchangeable pinhole/lens mount — is the [Pinhole Disc Holder](pinhole-disc-holder-report.md); the pinhole optics are in the [Pinhole Optics Report](pinhole-optics-report.md).

> The disc holder takes either a pinhole board or a large-format lens board (Copal/Compur 0/1/3). Focus for a lens is set at the **film plane** (the rear standard's depth rail), so the front board needs no focus tube.

---

## 2. Wall Aperture

The pinhole wall is corrugated ISO container steel. A **Ø<!-- BEGIN fact:pdh_wall_apt_mm -->222<!-- END fact:pdh_wall_apt_mm -->mm aperture** is cut through the corrugation on the optical axis (pinhole center: X = <!-- BEGIN fact:pinhole_x_mm -->2,442<!-- END fact:pinhole_x_mm -->mm on the long axis). The shutter's pipe passes through it and is welded to its edge all round (§5). The front board's Ø72 bore and the adapter's Ø120 aperture are both narrower.

---

## 3. Wall-Frame Adapter

Corrugated steel cannot seat a machined plate, so a flat **Ø<!-- BEGIN fact:pdh_adapt_od_mm -->290<!-- END fact:pdh_adapt_od_mm --> × 1/4in A36 steel adapter** is welded to the corrugation's inner flat at the pinhole, concentric with the aperture, with the shutter's pipe welded to its back. Its machined face is the optical datum. It carries:

- **4× M6 tapped holes on a Ø150 circle** for the Ø7in front plate (the disc holder's mount pattern),
- a **Ø120 aperture**, wider than the light the holder passes, and
- the flat face the front plate's neoprene gasket seals against.

The hole is cut and the adapter welded on at the end of construction Phase 3, once the image center is settled on the built rails and before
any electrics go in ([Construction Report §6](construction-report.md#6-phase-3-framing), step 3.10). The shutter goes on in the same step, and its dark slide then keeps the hole closed until the front
board goes on in Phase 5.

The adapter is drawn with the through-wall section on Disc Holder Sheet 3:

![Pinhole Disc Holder — Sheet 3: Container-Wall Section](assets/pinhole-disc-holder-sheet3.png)

---

## 4. Front Board (the mount)

The interchangeable pinhole/lens mount is the **[Pinhole Disc Holder](pinhole-disc-holder-report.md)**: a Ø7in two-plate front plate (waterjet-cut 6061) that bolts to the adapter and clamps an interchangeable **Ø80 carrier** (a pinhole board, or a Copal/Compur lens board) with a retaining ring and four star knobs. A carrier swap takes about 30 seconds without tools. The mechanism, drawings, tolerances and parts are in that report.

---

## 5. Sealing & Light Integrity

Four joints keep light out:

- **Adapter → container wall:** the adapter touches the corrugated wall only on one flat, so its own weld cannot seal it. The shutter's pipe does: welded to the adapter all round inside, and to the edge of the wall cut all round outside. No light or rain gets past it.
- **Front plate → adapter:** a full-face **3/32in black neoprene gasket** (Ø7in × Ø125, with the four bolt holes), so it also blocks light along the tapped holes, compressed by the 4× M6 mount bolts.
- **Carrier → front plate:** the neoprene washer under the carrier ([Disc Holder §5](pinhole-disc-holder-report.md)).
- **Dark slide → shutter frame:** black felt behind the slide.

The carrier is the only intended opening. Between exposures, during loading and in transport the **dark slide** covers it from outside. It drops into a frame on the outer face of the wall and lifts right out for the exposure ([Disc Holder §6.1](pinhole-disc-holder-report.md#61-shutter)):

![Pinhole Disc Holder — Sheet 6: Shutter](assets/pinhole-disc-holder-sheet6.png)

---

## 6. Parts

The adapter plate and the shutter are in the **[Master Shopping List, filtered to the optics system](master-shopping-list.md?system=optics)**; the front board's parts are under the [front-board system](master-shopping-list.md?system=front-board).

---

## 7. See Also

- [Pinhole Disc Holder (Front Board)](pinhole-disc-holder-report.md) — the interchangeable pinhole/lens mount (Ø80 carrier, retaining ring, star knobs) that bolts to the adapter.
- [Pinhole Optics Report](pinhole-optics-report.md) — pinhole diameter, f-number, exposure.
- [Lens Options](lens-options.md) — large-format lens choices and coverage.
- [Film Plane Mechanism](film-plane-mechanism-report.md) — the rear standard, where focus (for a lens) and all perspective movements live.

---

## 8. Source References

1. [Intrepid Camera — Large-Format Lens Explorer](https://intrepidcamera.co.uk/blogs/guides/the-large-format-lens-explorer) — Copal/Compur lens-board hole sizes for the carrier.
