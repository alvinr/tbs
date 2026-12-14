<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Film Plane — Mechanism Design

## 1. Purpose

The photosensitive film plane sits against one of the container's 20ft long-side walls, opposite the pinhole wall. This report describes a **view-camera-style moveable film plane** — a mechanism with **four corner carriages** (TL, TR, BL, BR) driven in **coordinated pairs**, carrying a **fixed-size rigid** plane that changes only its angle — allowing tilt, swing, and limited combined movements comparable to a large-format view camera's rear standard.

**System context — container floor plan:**
The floor plan below shows the film plane rail positions in the context of the complete TBS-001 interior, including left end zone (light trap), processing tray and perimeter walkway in the optical zone, and right end zone (4× IBCs in 2×2 stack, pump manifold on the Corridor Plumbing Panel and the filter skid on the Pinhole Wall Plumbing Panel).

![TBS-001 Container Floor Plan — All Systems](assets/container-floorplan.png)

<!-- brochure:skip -->
**Interactive 3D model** — the fixed-size rigid film plane on its four slide-and-clamp corner carriages, shown against a ghost of the perimeter walkway and the IBC frame. Drag to orbit, scroll to zoom; the **Movement** and **whole-plane** scenes let you click a corner — or the whole frame — to cycle it through a tilt or swing, and the per-corner detail scenes show each 6061 Al U-channel depth rail, acetal skate, Z/X cross-slide, and the rod-end corner joint.

<div class="sketchfab-embed-wrapper">
  <div style="position:relative;width:100%;padding-bottom:56.25%;">
    <iframe title="TBS-001 Articulated Film Plane Model" frameborder="0" allowfullscreen mozallowfullscreen="true" webkitallowfullscreen="true" allow="autoplay; fullscreen; xr-spatial-tracking" execution-while-out-of-viewport execution-while-not-rendered web-share src="https://sketchfab.com/models/572b4aaa2d394de1b8852160d7cdcfc3/embed" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"></iframe>
  </div>
  <p style="font-size: 13px; font-weight: normal; margin: 5px; color: #4A4A4A;"><a href="https://sketchfab.com/3d-models/tbs-001-articulated-film-plane-model-572b4aaa2d394de1b8852160d7cdcfc3?utm_medium=embed&utm_campaign=share-popup&utm_content=572b4aaa2d394de1b8852160d7cdcfc3" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">TBS-001 Articulated Film Plane Model</a> by <a href="https://sketchfab.com/alvin91403?utm_medium=embed&utm_campaign=share-popup&utm_content=572b4aaa2d394de1b8852160d7cdcfc3" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">alvin91403</a> on <a href="https://sketchfab.com?utm_medium=embed&utm_campaign=share-popup&utm_content=572b4aaa2d394de1b8852160d7cdcfc3" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">Sketchfab</a></p>
</div>
<!-- brochure:endskip -->

---

## 2. Container Reference Geometry

| Dimension | Value | Notes |
|-----------|-------|-------|
| Interior length | <!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm -->mm (19 ft 4 in) | Film plane spans this direction |
| Interior width | <!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm (7 ft 9 in) | Optical axis runs across it |
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | Pinhole (24.5mm inboard of the pinhole wall) to the film, racked fully back to the far rail limit |
| Interior height | <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm (7 ft 10 in) | |
| Film plane height | <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm (6 ft 10 in) | |
| Pinhole position | X = <!-- BEGIN fact:pinhole_x_mm -->2,454<!-- END fact:pinhole_x_mm -->mm on one 20ft long-side wall, centered on the active film plane | |
| Nominal film plane | Opposite 20ft long-side wall | flush to wall |
| Structural ribs | Every <!-- BEGIN fact:container_rib_spacing_mm -->457<!-- END fact:container_rib_spacing_mm -->mm (18 in) along length | Rail mounting points |

---

## 3. Movement Axes

The four-corner mechanism provides tilt, swing and back focus. Corners are labeled TL (top-left), TR (top-right), BL (bottom-left), BR (bottom-right) — where left/right refers to the rail span direction and top/bottom to the height direction.

| Axis | Corners Controlled | Max Travel | Effect |
|------|--------------------|-----------|--------|
| **Tilt (top)** | TL + TR together | 100–2,262mm | Perspective convergence, keystone |
| **Tilt (bottom)** | BL + BR together | 100–2,262mm | Perspective convergence, keystone |
| **Swing (left)** | TL + BL together | 100–2,262mm | Left-right perspective skew |
| **Swing (right)** | TR + BR together | 100–2,262mm | Left-right perspective skew |
| **Compound (limited)** | Tilt + swing together | 100–2,262mm | Combined tilt+swing within the rail-depth limit (below); the plane twists a few degrees in its own plane, taken up by the spinning input stubs |
| **Back focus** | All 4 together | 100–2,262mm | Uniform magnification change |

**Maximum tilt angle** (single-axis): **<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°** — set by the cross-slide Z travel (245mm); the depth rails alone would allow ~65°.

**Maximum swing angle** (single-axis): **<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°** — rail-depth limited ≈ 28.7°.

Swing is the binding limit because the plane is <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm -->mm wide — the same depth travel over a wider span sweeps the corner further along the rail. Combined tilt+swing is further limited — see §5.

Because the plane is a **fixed-size rigid rectangle**, its physical height stays **<!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm at every angle** — it does not grow. Corner **cross-slides** absorb the rigid-rotation arc travel instead, so a single rigid backing panel suffices.

![Sheet E4 — Movement specification table + bill of materials (Option A rigid plane)](assets/film-plane-e4.png)

---

## 4. Mechanism Design

> **Note:** The drawings and the [distortion renders](distortion-renders.md) show **axis tilt/swing**: the rigid plane rotates about its center and **foreshortens** (it never grows), illustrated about the mid-rail position (the film back-focuses anywhere along the rail; flat at the far wall is the longest focal length). The renders and the §5 pose table are generated from the same poses. The interactive 3D model `models/film-plane-mechanism.skp` also reflects this.

### 4.1 Four-Corner Frame

Each corner of the film plane frame rides on its own carriage assembly - driven in coordinated pairs, not independently:

![Sheet E2 — Four-Corner Frame Front Elevation](assets/film-plane-e2.png)

- **4 depth rails** — 3×1½" (76×38mm) **6061-T6 aluminum U-channel** — its yield exceeds annealed 304 so strength holds, the ~1mm sag over 2.36m is optically irrelevant at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->, and flatness is carried by the ACM backing — one at each corner, running wall-to-wall (<!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm) along the optical axis. An acetal skate rides inside each; sliding it sets that corner's **depth** (focus / back-focus). The **right** rails are permanently flanged to their wall seats; each **left** rail has a removable section that lifts out for transport. Every rail, removable section and stub included, is cut from one 8 ft stick with no length splice, so the skate rolls on an unbroken channel.
- **4 acetal skates** — a 4-wheel skate per corner: **Ø32 acetal load rollers** gravity-seated on the channel's bottom flange plus **Ø20 keeper rollers** captive under the top flange, all on **Ø10 304 axles**, carrying the corner's carriage plate.
- **Six locks for the whole plane** — a rigid plane has six degrees of freedom, so it needs six locks, not four per corner. **Rail brakes** lock the skate to the U-channel at **BL, BR and TR**; TL has none and follows the plane. BL and BR are toggle clamps (5128A63) on a seat angle, pinching the top flange against the load rollers. TR has only 50mm to the ceiling, so it is a star knob (2907T56) turned down to a stop, with disc springs holding its pad at about 200 N — the toggle's force, and within the acetal keeper roller's contact limit. Three **M6 clamping levers**, all at the bottom within reach, lock the cross-slides: **X at BL, Z at BL and BR**. There are no leadscrews and no twist locks. The two Z levers hold the plane's weight (263 N each) by friction; a lever tightened by hand grips about 825 N (safety factor about 3), which a finger-tight thumb screw cannot. The locks hold for the exposure and for transport.
- **8 corner cross-slides** — a **Z (tilt)** slide plus an **X (swing)** slide at each corner, each a **304 stainless flat bar (¼"×1½")** captured on **UHMW self-lube pads** with an adjustable brass-tip **gib**. The Z slide (530mm) and X slide (390mm) absorb the in-plane travel that a **rigid** rotation forces on each corner — up to 444mm in Z and 291mm in X anywhere inside the rail-depth tilt + swing limit (§5); the bar length = that travel + the carriage + its rest offset. Both slides run **outside** the frame's swept footprint (the frame turns about each U-joint), so the film plane stays a **fixed-size flat rectangle** instead of stretching; the gib drag holds the gravity-loaded vertical axis while the clamp is set.
- **Film plane frame** — welded 2"×2"×1/8" plain-6061 aluminum angle, kept as an **expendable part** (bare 6061 corrodes slowly in the splash-not-immersed cyanotype zone, so the angle is replaced when it pits; the ACM backing carries the flatness), a **FIXED-SIZE rigid rectangle, <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm -->mm × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm** (rail span × film-plane height). Each corner connects to its cross-slide stack through a **single universal joint** (Belden SSNBUJ750x3/8KB, stainless, with an integral factory boot). The U-joint supplies the two angular degrees of freedom (tilt + swing) while the cross-slides supply the translation. The joint bolts to the frame through a **304 stainless corner gusset** (a flat ¼" L-plate, detailed below) and to the X-slide carriage on 3/8" 304 stub shafts held in McMaster 4040N12 supports (see Sheet E5). Together they let the rigid plane tilt and swing without the frame ever changing size. The following diagrams show the range of movements of the film plane.

![Sheet E1 — Plan view](assets/film-plane-e1.png)

The plan view shows the full swing range. Both side rails give the same range, so the plane can swing equally either way.

![Sheet E3 — Elevations](assets/film-plane-e3.png)

The side elevation shows the full tilt range. The top and bottom rails give the same range, so the plane can tilt equally either way.

### 4.2 Mechanism Components
Sheet E5 is the master hardware drawing; the sections below cover each part.

![Sheet E5 — Hardware detail](assets/film-plane-e5.png)

### 4.3 Why a Rod End + Cross-Slides

The film plane is a **fixed-size rigid rectangle**; tilt and swing are a true **rigid-body rotation** of that rectangle. A rigid rotation moves each corner along an arc — partly along its depth rail and partly *across* it (in X and Z). The **2-axis cross-slide** absorbs that across-rail travel, and a **super-swivel rod end** (McMaster 6960T25) at each corner takes up the angular change so nothing binds. The ½in bolt through the rod end's ball lies on the **tilt** axis, so tilt turns freely on it; the ball tips up to ±32.5° in its housing for **swing**, which never exceeds 28° inside the rail limit. The rod end is a part made to carry load while it articulates (16,200 lb static rating, PTFE-lined, no lubrication) — a power-transmission universal joint was the earlier choice and was retired for this reason. A neoprene boot keeps the cyanotype splash off its zinc plating.

Each corner connects through a **304 stainless corner gusset** — a flat ¼" L-plate lying on the frame back, bolted to both 6061 frame members. A **clevis U**, cut from 2 × 2in 304 square tube, bolts to the gusset; the rod end's ball sits between its legs on the bolt, and its ½-20 shank passes through a Ø13 hole in the hanger plate on the **X (swing) slide**, clamped by a jam nut each side (sliding the shank before tightening sets each corner's depth for plane flatness) — so the corner is *carried by* the slide **through** the rod end. The gusset is steel because the joint funnels the whole corner load into a few bolts. The **Z carriage** is a C: two 3mm lips hook behind the green bar's edges so it can't lift off the bar, and the J1 spacer is a plain ¾ × 1in bar, narrower than the gap between the lips, so they run past where the bar is screwed down. Sheet E6 details this connection square-on and in section; Sheet F12 is the clevis.

![Sheet E6 — Frame + ACM ↔ rod end ↔ X-slide connection detail](assets/film-plane-e6.png)

Sheet E7 shows how the depth rails mount: the right rails run fixed wall to wall, and each left rail splits into a fixed stub and a removable section that lifts out for transport.

![Sheet E7 — Rail mounting and the left-rail transport lift-out](assets/film-plane-e7.png)

### 4.4 Cross-Slide Load Case

The cross-slide travel and load follow from the rotation geometry and the moving mass (Sheet E10):

- **Travel** — the Z (tilt) and X (swing) strokes = (half-dimension) × (1 − cos angle), rotating about the plane center: Z = (FP_H/2)(1 − cos 40°) = **245 mm** and X = (FP_W/2)(1 − cos 28°) = **257 mm**, matching `XSLIDE_Z_TRAVEL` / `XSLIDE_X_TRAVEL` exactly.
- **Load** — the ~56 kg moving plane (frame, ACM, magnets, wet muslin, corner gussets) hangs on the two **bottom** corners: with the C2 locks only the bottom Z levers hold Z, so each bottom corner carries **W/2 ≈ 277 N** and the top corners carry no weight. The governing case is the horizontal X (swing) slide in bending at full extension (the Z slide takes gravity axially). **The cross-slide bars are mounted deep** — the 38.1 mm dimension in the load direction — giving **safety factor ≈ 4.6 (2.3 at 2×)**, deflection ≈ 0.3 mm; mounted flat the bar would fail. The **J2 weld** (X bar → Z carriage) is a **6 mm fillet all round**: SF ≈ 5.3, 2.7 at 2× (Sheet E10, C4).

![Sheet E10 — Corner load case: cross-slide travel + bending safety factor](assets/film-plane-e10.png)

- **Rear-corner attachment** — the two far-left (rear) rail ends land at the Ø89 pivot post, which carries their weight (the stub is anchored to it). Each is tied to the far wall by a **flange + exterior backing plate + 4× M12×75** (the 50mm grip is too long for the M12×70 used elsewhere) — the rail END butts the flange's inner face — with the bolt gauge narrowed so the bolts clear the post, and the bracket kept below the roof-mount plate (a full saddle would foul it). No seat/gusset: it's a lateral tie, not a load-bearing seat.

![Sheet E8 — Far-left (rear) rail bracket → pivot-post + far-wall attachment](assets/film-plane-e8.png)

### 4.5 Positioning

Each corner is positioned by hand: the acetal skate rolls along its U-channel to the target depth, the Z and X cross-slides take up the rotation arc, then the three **rail brakes** (BL, BR, TR) lock the skates and the three **slide levers** (BL X, BL Z, BR Z) lock the cross-slides. The gib drag holds the vertical (Z) axis while the levers are set; with six locks set the twist needs none.

The setting procedure is in [Operating Manual §1.9](operating-manual.md#19-film-plane-tilt-swing-and-focus).

**Named movement modes:**
- **Pure tilt**: the two top corners (TL + TR) move together to one depth; the two bottom corners (BL + BR) together to another.
- **Pure swing**: TL and BL move together; TR and BR move together.
- **Back focus**: all four corners move by the same amount.
- **Compound (limited)**: all four sit at a coordinated set of depths — the rigid plane stays flat (no twist).

The three rail brakes and three slide levers fix the plane completely, so a set position holds through the exposure and through transport.

### 4.6 Fixed-Size Plane — No Variable Geometry

Because the plane is a **fixed-size rigid rectangle**, its physical dimensions never change: the along-plane height stays **<!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm at every tilt angle**. The arc travel that the rotation forces on each corner is taken up entirely by the **cross-slides** (≈245mm Z at max tilt, ≈257mm X at max swing), not by the frame.

**Single rigid backing panel:** the backing is **one flat ACM (aluminum composite) sheet, <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm -->mm × <!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm**, bonded to the rear of the angle frame — the panel simply rotates with the rigid plane.

### 4.7 Fabrication Detail Sheets

Sheets F1–F12 take each corner-mechanism part to shop-buildable detail — cut lengths, section profiles, hole coordinates, weld schedules, and the corner fastener schedule. (The rail brakes and the rod end are purchased parts detailed in-assembly on Sheets E5 and E6, so they get no standalone sheet.)

The color assembly/mechanism views come first; the monochrome single-part dimensional layouts close the set (Sheets F4–F9 are the pure single-part fab sheets).

- **Sheet F1 — Corner assembly:** the exploded build sequence and the full corner fastener schedule.
- **Sheet F2 — Depth rail:** 3×1½" 6061-T6 U-channel (Grainger 795M51) cut list — 6 pieces from 4 sticks, with the dowel, tapped and countersunk screw holes.
- **Sheet F3 — Acetal skate:** the tapped Ø10 axles (M6 flat-head flush in the plate, circlip on the free end) + the 6061 carriage-plate hole coordinates.
- **Sheet F4 — Cross-slide parts:** the Z (tilt) and X (swing) 304 flat bars, the brass gib, the UHMW pads and the J1 spacer.
- **Sheet F7 — Corner gusset:** the laser-cut ¼" 304 flat L-plate profile + drilling layout with hole coordinates — the U-joint mount (lies flat on the frame back, bolts to both frame members).
- **Sheet F8 — Frame weldment:** the 2×2×⅛" 6061 angle frame to scale, the 4 corner welds (the only joints), and the member section with ACM backing.
- **Sheet F5 — X + Z carriages:** the notched X block and open-U Z block, slots, J2 weld and lever tapping.
- **Sheet F6 — Hanger plate:** the 3/8in 304 plate with the spin-bushing bore.
- **Sheet F9 — Wall-seat saddle (ICP-11):** the A36 weldment (back-plate, seat, upstand, gusset), exterior plate, and the left drop-in seat variant (dowels + welded side gusset).
- **Sheet F10 — Left-rail lift-out hardware:** the 304 L bracket (dowels + thumb screw), the far flange and exterior plate.
- **Sheet F11 — BR combined corner plate:** plate, walkway shelf + upstand, the tapped BR rail seat, exterior plate.
- **Sheet F12 — Corner clevis U:** a 36mm ring of 2×2×0.18in 304 tube with one wall cut off — the bolt hole and base screws.

![Sheet F1 — Corner assembly (exploded) + fastener schedule](assets/film-plane-f1.png)

![Sheet F2 — Depth rail: 3×1½" 6061-T6 U-channel cut list (6 pieces) + dowel, nut and screw holes](assets/film-plane-f2.png)

![Sheet F3 — Acetal skate: tapped Ø10 axles + 6061 carriage-plate hole coordinates](assets/film-plane-f3.png)

![Sheet F4 — Cross-slide stack: Z + X 304 flat bars, deep-mount section, gib, stroke](assets/film-plane-f4.png)

![Sheet F5 — X + Z carriages: notched X block, open-U Z block, J2 weld](assets/film-plane-f5.png)

![Sheet F6 — X-carriage hanger plate](assets/film-plane-f6.png)

![Sheet F7 — Corner gusset: laser-cut ¼" 304 flat L-plate drilling layout — the clevis mount](assets/film-plane-f7.png)

![Sheet F8 — Frame weldment: 2×2×⅛" 6061 angle frame, the 4 corner welds, member section + ACM backing](assets/film-plane-f8.png)

![Sheet F9 — Wall-seat saddle (ICP-11): A36 weldment front + side, exterior plate](assets/film-plane-f9.png)

![Sheet F10 — Left-rail lift-out hardware: 304 L bracket, far flange](assets/film-plane-f10.png)

![Sheet F11 — BR combined corner plate: film rail + walkway right beam](assets/film-plane-f11.png)

![Sheet F12 — Corner clevis U: 2×2×0.18in 304 tube ring, bolt hole + base screws](assets/film-plane-f12.png)

---

## 5. Tilt / Swing Configurations

The plane stays flat at all times, so it is always a single tilt **or** swing (or a limited combination). Corner depths below are about the **mid-rail center (1,181mm)** — add the focus offset to reposition the whole plane. Film height is **constant**.

<!-- BEGIN filmpose:pose-table -->
| Config | Name | TL | TR | BL | BR | Tilt | Swing | In-plane twist |
|--------|------|----|----|----|----|------|-------|----------------|
| C0 | Flat | 1181 | 1181 | 1181 | 1181 | 0° | 0° | +0.0° |
| C1 | Mild tilt | 994 | 994 | 1364 | 1364 | 11° | 0° | +0.0° |
| C2 | Strong tilt | 666 | 666 | 1677 | 1677 | 31.5° | 0° | +0.0° |
| C3 | Max tilt | 546 | 546 | 1789 | 1789 | 40° | 0° | +0.0° |
| C4 | Mild swing | 944 | 1418 | 944 | 1418 | 0° | 6.6° | +0.0° |
| C5 | Strong swing | 473 | 1884 | 473 | 1884 | 0° | 20° | +0.0° |
| C6 | Max swing | 208 | 2144 | 208 | 2144 | 0° | 28° | +0.0° |
| C7 | Max tilt + swing | 109 | 969 | 1363 | 2223 | 40° | 17° | -7.6° |
| C8 | Max swing + tilt | 102 | 2037 | 314 | 2248 | 7° | 28° | -0.2° |

*Skate depths in mm from the pinhole wall, about the mid-rail center (1,181mm): the depth of each corner joint for the rigid plane turned about its center. A combined pose (C7, C8) also turns the plane a few degrees in its own plane so every corner moves inward on its cross-slides; the spinning rod-end balls allow it. Combined poses stay inside the rail-depth limit (§5). Rail positions: left X=260mm, right X=4,649mm.*
<!-- END filmpose:pose-table -->

**Combined tilt+swing limit — set by rail depth:** the plane is centered at mid-rail and turns as a rigid body, so at a combined setting one corner's skate runs out of rail first. At full <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt the swing is limited to <!-- BEGIN fact:film_plane_max_swing_at_full_tilt -->17<!-- END fact:film_plane_max_swing_at_full_tilt -->°; at full <!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing the tilt is limited to <!-- BEGIN fact:film_plane_max_tilt_at_full_swing -->7<!-- END fact:film_plane_max_tilt_at_full_swing -->°. Inside this range every corner moves inward on its cross-slides, the U-joint bend stays below its <!-- BEGIN fact:ujoint_max_angle -->45<!-- END fact:ujoint_max_angle -->° rating, and the motion check (`check_film_plane_motion.py`) passes at every corner. A combined setting also turns the plane a few degrees in its own plane; each corner's U-joint input stub turns in its spin bushing to allow it.

<!-- BEGIN filmpose:combined-limit -->
| Tilt | Max swing | | Swing | Max tilt |
|---|---|---|---|---|
| 0° | 28° | | 28° | 7° |
| 10° | 26.5° | | 25° | 13° |
| 20° | 22° | | 20° | 25.5° |
| 30° | 18.5° | | 15° | 40° |
| 40° | 17° | | 10° | 40° |

*Plane centered at mid-rail (1,181mm), corners following the corner joints exactly (incl. the in-plane twist). Rail travel 100–2,262mm sets the limit; the rod end's ball cone (swing ≤ 28° of ±32.5°) never binds.*
<!-- END filmpose:combined-limit -->

---

## 6. Optical Distortion Summary

The rigid plane on a checker grid at D = 8 m, in seven poses (R0–R6): flat at the far wall and at mid-rail, a mild and the maximum tilt, a mild and the maximum swing, and tilt + swing together at the rail-depth limit. The plane stays flat in every pose; at the combined pose it also turns a few degrees in its own plane, so the image sits slightly rotated against the film edges.

![Distortion summary](assets/film-plane-distortion-summary.png)

The projection geometry and every render are in [Film Plane Distortion](distortion-renders.md).

---

## 7. Parts List

See the **[Master Shopping List, filtered to the film-plane system](master-shopping-list.md?system=film)** for the same parts with suppliers, current prices, and click-to-sort/filter.

*The wall-seat saddle design (ICP-11–14) is described below; all film-plane hardware is in the Master Shopping List linked above.*

### 7.1 Wall-Seat Saddles

Each of the **8 rail ends** anchors to the container — **4 of them** with a standalone **IBC-style wall-seat saddle** (a back-plate + horizontal seat the rail end rests on + triangular gusset, dims reused from the IBC frame wall seats, **through-bolted with a 4-bolt pattern to an exterior wall plate**), and **the 2 bottom-right ends (BR, near + far)** with a **combined corner plate shared with the right walkway** (see below), and **the 2 far-left ends** on the pivot post (the rear-corner attachment, §4.4). The container shell carries the lateral rigidity, so no cross-cage is needed. The wall is one 1.6mm corrugated sheet, so every wall through-bolt (M12×70 on the saddles, M12×75 on the far-left flanges) carries a steel **crush sleeve** (1in OD × 0.188in wall) that fills the corrugation hollow behind the exterior plate; without it the bolt preload would collapse the corrugation. Each sleeve is cut to the hollow measured on the purchased container (the shared detail and check are in [Walkway §3.1](walkway-report.md#31-cantilever-bracket-design)). The saddles cost ~110mm of carriage travel at each end, which the design does not need. The rails run the full width **saddle-to-saddle** (Yd 0 → C_WID).

**Right vs left.** The **right** rails (TR + BR) are **permanently bolted** into place. Each **left** rail (TL + BL) is split near the pivot post: a fixed **stub** (about 272mm) stays anchored at the pivot post and far wall, and the **removable section** (about 2,090mm) lifts out with no tools so the hinge panel can swing for transport. At each end the rail drops onto two Ø8 dowels and an M6 thumb screw threads into a tap in the rail. At the near end the screw goes in from the cargo-door side through a triangular side gusset welded to the saddle seat and its upstand (Sheet F9 View D); at the far end it comes up through the bottom leg of a 304 L bracket under the stub, where you can see the hole line up (Sheets E7, F10).

**Combined corner plate.** At each bottom-right corner (near and far) the film plane and the right walkway terminate at the same wall station, so a single **10mm combined corner plate** seats both — the **bottom film rail (BR) on a 150mm seat** and the **right walkway long beam on a 70mm seat** — bolted through the wall with a shared interior/exterior plate pair. The BR rail has **no separate wall-seat saddle** at these corners and no end flange: its end butts the plate and two M8 flat-heads screw it down to the seat (Sheet F11). The plate is single-sourced in the overview generator (`fp_combined_corner_plate`) and reused by both the film-plane and walkway 3D models; the film-plane model draws the combined plate at the BR corners. See [Walkway Report](walkway-report.md) §4.3.

**Transport mode.** The light lock is offset and exits through the hinge-panel punch-out bay rather than rotating within the rail span. For *transport*, the panel + drum **SWING ~56°** about the pivot and the drum cage sweeps through X = 260, so the **two left film rails (TL + BL) and the muslin screen are struck first** — the removable sections are unscrewed from their saddle seats (two M8 flat-heads each) and lifted off the stubs, and re-seat to the film datum on re-deployment — see [Hinged Panel Report](hinged-panel-report.md) §5.4 for the conversion sequence.

*Quantities: 8 rail ends = 4 standalone saddles (BL-near, TL-near, TR-near, TR-far) + 2 combined corner plates (BR, carried in the walkway BoM) + 2 far-left flange brackets on the pivot post. Each saddle: 1 back-plate + 1 exterior plate + 1 seat + 1 gusset (8mm plate) + 4× M12 through-bolts. Hold-downs: every seated rail end is screwed DOWN to its seat with 2× M8 flat-head, countersunk flush in the rail's bottom flange (BR, TR, and the left removables' near ends).*

### 7.2 Muslin Magnetic Mount

The muslin is cut to the **washable tray area** (<!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm), smaller than this frame, so it lies on the ACM inside the frame and is held there: a magnet-receptive strip bonded to the ACM under each muslin edge, and <!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> threaded encased magnets pressing the muslin onto it, on all four edges. The tray, not the frame, sets the muslin size ([Processing Tray report §2.8](processing-tray-and-spray-bar.md)).

See [Muslin Magnetic Mount — Mechanism Design](film-clamp-mechanism-report.md) for the specification, parts list and drawing (Sheet E9).

**Estimated materials total (incl. wall-seat saddles): ~<!-- BEGIN costing:film-total -->$3,616<!-- END costing:film-total -->**
*Excludes fasteners and fabrication labor.*

### 7.3 Local SoCal Metal Sourcing

- **Metal Supermarkets** — Anaheim (714-630-8463), Van Nuys (818-988-1301), San Diego (619-280-7600). Cut-to-length 304 flat bar and aluminum angle on-site, no minimum order.
- **Grimco** — City of Industry, CA. Sign-industry ACM panel supplier, large sheet stock.
- **McMaster-Carr** — 304 shaft supports, acetal rollers, 304 axle rod and the toggle rail brakes; ships nationally.
- **Grainger** — the 3×1½" 6061-T6 U-channel depth rails (795M51, 8 ft sticks cut to the wall-to-wall length) and the Belden U-joints; branches throughout LA, Orange County and San Diego, same-day pickup.

---

## 8. Maintenance

The mechanism runs **dry**: the acetal skates and UHMW slide pads take no lubricant, so grit on the rails — not lubrication — is the wear driver. The wear and expendable parts are the acetal rollers, the UHMW pads, the U-joint boots and the plain-6061 frame angle (bare 6061 pits sooner than anodized); the rail brakes and slide levers hold a set position through transport. The recurring inspection schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 9. Source References

1. [Grainger 795M51 Aluminum U-Channel](https://www.grainger.com/product/795M51) — 3×1½" (76×38mm) 6061-T6 Al U-channel, the depth rail the acetal skate runs in.
2. [McMaster-Carr 6960T25 Super-Swivel Ball Joint Rod End](https://www.mcmaster.com/6960T25/) — ½-20 male, ½in bore, 65° ball swivel, PTFE liner, 16,200 lb static.
3. [Pinhole Disc Holder (Front Board) Report](pinhole-disc-holder-report.md) — Quick-change pinhole disc holder in the pinhole wall (fixed board; all movement is in the film plane).
4. [Equipment Layout Report](equipment-layout-report.md) — Rail positions and shadow-free zone verification.
