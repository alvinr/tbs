<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Film Plane — Mechanism Design

## 1. Purpose

The photosensitive film plane sits against one of the container's 20ft long-side walls, opposite the pinhole wall. This report describes a **view-camera-style moveable film plane** — a mechanism with **four corner carriages** (TL, TR, BL, BR) driven in **coordinated pairs**, carrying a **fixed-size rigid** plane that changes only its angle — allowing tilt, swing, and limited combined movements comparable to a large-format view camera's rear standard.

The body of the report covers what the mechanism is and why; the shop drawings for every fabricated part are in [Appendix A](#appendix-a-fabrication-drawings).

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
| Pinhole position | X = <!-- BEGIN fact:pinhole_x_mm -->2,442<!-- END fact:pinhole_x_mm -->mm on one 20ft long-side wall, centered on the active film plane | |
| Nominal film plane | Opposite 20ft long-side wall | flush to wall |
| Wall corrugation | <!-- BEGIN fact:container_corr_pitch_mm -->278<!-- END fact:container_corr_pitch_mm -->mm pitch along length | Rail mounting points |

---

## 3. Movement Axes

The four-corner mechanism provides tilt, swing and back focus. Corners are labeled TL (top-left), TR (top-right), BL (bottom-left), BR (bottom-right) — where left/right refers to the rail span direction and top/bottom to the height direction.

| Axis | Corners Controlled | Max Travel | Effect |
|------|--------------------|-----------|--------|
| **Tilt (top)** | TL + TR together | 100–2,262mm | Perspective convergence, keystone |
| **Tilt (bottom)** | BL + BR together | 100–2,262mm | Perspective convergence, keystone |
| **Swing (left)** | TL + BL together | 100–2,262mm | Left-right perspective skew |
| **Swing (right)** | TR + BR together | 100–2,262mm | Left-right perspective skew |
| **Compound (limited)** | Tilt + swing together | 100–2,262mm | Combined tilt+swing within the limits in §5; the plane twists a few degrees in its own plane, taken up by the rod-end balls |
| **Back focus** | All 4 together | <!-- BEGIN fact:fp_flat_min_mm -->330<!-- END fact:fp_flat_min_mm -->–2,262mm (the battery stops the flat plane) | Uniform magnification change |

**Maximum tilt angle** (single-axis): **<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°** — set by the cross-slide Z travel (245mm); the depth rails alone would allow ~65°.

**Maximum swing angle** (single-axis): **<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°** — rail-depth limited ≈ 28.7°.

Swing is the binding limit because the plane is <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm -->mm wide — the same depth travel over a wider span sweeps the corner further along the rail. Combined tilt+swing is further limited — see §5.

Because the plane is a **fixed-size rigid rectangle**, its physical height stays **<!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm at every angle** — it does not grow. Corner **cross-slides** absorb the rigid-rotation arc travel instead, so a single rigid backing panel suffices.

![Sheet E4 — Movement specification table + bill of materials](assets/film-plane-e4.png)

---

## 4. Mechanism Design

> **Note:** The drawings and the [distortion renders](distortion-renders.md) show **axis tilt/swing**: the rigid plane rotates about its center and **foreshortens** (it never grows), illustrated about the mid-rail position (the film back-focuses anywhere along the rail; flat at the far wall is the longest focal length). The renders and the §5 pose table are generated from the same poses. The interactive 3D model `models/film-plane-mechanism.skp` also reflects this.

### 4.1 Four-Corner Frame

Each corner of the film plane frame rides on its own carriage assembly, driven in coordinated pairs, not independently:

![Sheet E2 — Four-Corner Frame Front Elevation](assets/film-plane-e2.png)

- **4 depth rails** — 3×1½" (76×38mm) **6061-T6 aluminum U-channel** — its yield exceeds annealed 304 so strength holds, the ~1mm sag over 2.36m is optically irrelevant at f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number -->, and flatness is carried by the ACM backing — one at each corner, running wall-to-wall (<!-- BEGIN fact:container_width_mm -->2,362<!-- END fact:container_width_mm -->mm) along the optical axis. An acetal skate rides inside each; sliding it sets that corner's **depth** (focus / back-focus). The **right** rails are permanently fixed to their wall seats; each **left** rail has a removable section that lifts out for transport (§4.3). Every rail, removable section and stub included, is cut from one 8 ft stick with no length splice, so the skate rolls on an unbroken channel. Each rail carries two **¼in square 6061 lip bars**, one on the bottom flange at its toe and one hanging under the top flange, fixed with M3 flat-heads through the flange, heads flush on its outer face (Sheet F2 Detail L). They are the faces the skate's guide rollers bear on, so they are match-drilled at assembly with the guides in place, setting 0.1–0.2mm of guide play.
- **4 acetal skates** — a 4-wheel skate per corner: **Ø32 acetal load rollers** gravity-seated on the channel's bottom flange plus **Ø28.6 (1⅛in) acetal keeper rollers** captive 2.4mm under the top flange, all bored Ø10.5 +0.1/0 to turn on **Ø10 304 axles** at a 60mm pitch, carrying the corner's **¼in 6061-T6 carriage plate** (Sheet F3). The film-corner load acts about 121mm inboard of the rail, which makes a couple of about 33 N·m about the rail at each bottom corner. Two **guide rollers** take it: 6001-2RS 440C ball bearings (12 × 28 × 8mm) on vertical Ø12 pins in a milled 6061 C bracket off the carriage plate, at the skate center between the roller pairs. The bottom guide runs 2mm above the bottom flange and the top guide 0.5mm under the top flange, each between the web and that flange's lip. The gravity couple pushes the bottom guide onto the web and the top guide onto the top lip, about 600 N each over a 55mm arm. The contact on the 6061 is about 324 MPa on the web and 374 MPa on the top lip (Johnson line contact), against about 461 MPa onset of yield. A reversed couple, for example a transport shock, uses the other two faces. The acetal rollers carry only the weight, as before. The keepers are large enough that their row sits low and their axles clear the top lip by 3.3mm. On uplift the top guide, 0.5mm under the top flange, is the first stop, not the keepers. Its outer ring takes the load axially: a 2 g transport shock lifts a bottom corner with about 270 N, against the bearing's roughly 940 N static axial capacity. The keepers, 2.4mm under the flange, are the backstop. The figures are computed and checked in `fp_corner_load.py` (C5); assembly is on Sheet F3 Detail G.
- **Six locks for the whole plane** — a rigid plane has six degrees of freedom, so it needs six locks, not four per corner. **Rail brakes** lock the skate to the U-channel at **BL, BR and TR**; TL has none and follows the plane. BL and BR are toggle clamps (5128A63) on a seat angle, pinching the top flange against the load rollers; the angle's 1½in ledge leg is left uncut, so the clamp's M4 taps keep twice their diameter to its edge. TR has only 50mm to the ceiling, so it is a star knob (2907T56) turned down until its hub bottoms on a 6mm tapped ledge. Two DIN 2093 series C disc springs (18 × 9.2 × 0.45mm, stainless) stacked in series in a welded cup sit between the stud and the UHMW pad. At the stop they hold the pad at <!-- BEGIN fact:fp_tr_brake_force -->197<!-- END fact:fp_tr_brake_force --> N, the toggle's force and within the acetal keeper roller's contact limit. Series C springs are nearly flat near full deflection, so ±0.3mm of stack-up only moves the load between 171 and 206 N (Sheet F3 View C; load per [DIN 2093 / EN 16983](https://fasten.it/en/norms/norm/din_2093)). Three **M6 clamping levers**, all at the bottom within reach, lock the cross-slides: **X at BL, Z at BL and BR**. Each stud is cut to 10.5mm so it passes a hole in the slide pad and grips the bar itself (Sheets F4 and F5). There are no leadscrews and no twist locks. The two Z levers hold the plane's weight (about half the moving mass each, §4.4) by friction; a lever tightened by hand grips about 825 N (safety factor about 3), which a finger-tight thumb screw cannot. The locks hold for the exposure and for transport.
- **8 corner cross-slides** — a **Z (tilt)** slide plus an **X (swing)** slide at each corner, each a **304 stainless flat bar (¼"×1½")** captured on **UHMW self-lube pads** with an adjustable brass **gib** (two M6 set screws each). The carriages that ride them are cut from stock 304 bar and keep its delivered section — the X carriage from 2 × 2in square bar, the Z carriage from ¾ × 2½in flat bar — so only their slots, the hanger notch and the taps are machined (Sheet F5). The pad strip is ⅛in ±0.3mm thick, so each X carriage's slot is milled to its own bar and two pads, measured, plus 0.10 to 0.20mm. The Z slide (530mm) and X slide (390mm) absorb the in-plane travel that a **rigid** rotation forces on each corner anywhere inside the rail-depth tilt + swing limit (§5); the bar length = that travel + the carriage + its rest offset. Both slides run **outside** the frame's swept footprint (the frame turns about each corner's rod end), so the film plane stays a **fixed-size flat rectangle** instead of stretching; the gib drag holds the gravity-loaded vertical axis while the lever is set.
- **Film plane frame** — welded 2"×2"×1/8" plain-6061 aluminum angle, kept as an **expendable part** (bare 6061 corrodes slowly in the splash-not-immersed cyanotype zone, so the angle is replaced when it pits; the ACM backing carries the flatness), a **FIXED-SIZE rigid rectangle, <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm -->mm × <!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm**. Each corner connects to its cross-slide stack through a **super-swivel rod end** (§4.2), which supplies the two angular degrees of freedom (tilt + swing) while the cross-slides supply the translation, so the rigid plane tilts and swings without the frame ever changing size.

![Sheet E1 — Plan view](assets/film-plane-e1.png)

The plan view shows the full swing range. Both side rails give the same range, so the plane can swing equally either way.

![Sheet E3 — Elevations](assets/film-plane-e3.png)

The side elevation shows the full tilt range. The top and bottom rails give the same range, so the plane can tilt equally either way.

### 4.2 Corner Mechanism — Rod End + Cross-Slides

The film plane is a **fixed-size rigid rectangle**; tilt and swing are a true **rigid-body rotation** of that rectangle. A rigid rotation moves each corner along an arc — partly along its depth rail and partly *across* it (in X and Z). The **2-axis cross-slide** absorbs that across-rail travel, and a **super-swivel rod end** (McMaster 6960T25) at each corner takes up the angular change so nothing binds. The ½in bolt through the rod end's ball lies on the **tilt** axis, so tilt turns freely on it; the ball tips up to ±32.5° in its housing for **swing**, which never exceeds 28° inside the rail limit. The rod end is made to carry load while it articulates (16,200 lb static rating, PTFE-lined, no lubrication). A neoprene boot keeps the cyanotype splash off its zinc plating.

Sheet E5 is the master hardware drawing for one corner: the skate in its channel, the carriage, the rail brake and the cross-slide stack.

![Sheet E5 — Hardware detail](assets/film-plane-e5.png)

Each corner connects through a **304 stainless corner gusset** — a flat ¼" L-plate lying on the frame back, bolted to both 6061 frame members. A **clevis U**, cut from 2 × 2in 304 square tube, bolts to the gusset; the rod end's ball sits between its legs on the bolt, and its ½-20 shank passes through a Ø13 hole in the hanger plate on the **X (swing) slide**, clamped by a jam nut each side (sliding the shank before tightening sets each corner's depth for plane flatness) — so the corner is *carried by* the slide **through** the rod end. The gusset is steel because the joint funnels the whole corner load into a few bolts. The **Z carriage** is a C: two 3mm lips hook behind the green bar's edges so it can't lift off the bar, and the J1 spacer is a plain ¾ × 1in bar, narrower than the gap between the lips, so they run past where the bar is screwed down. Sheet E6 details this connection square-on and in section.

![Sheet E6 — Frame + ACM ↔ rod end ↔ X-slide connection detail](assets/film-plane-e6.png)

### 4.3 Rail Mounting and Transport

Each of the **8 rail ends** anchors to the container:

- **4 wall-seat saddles** — a back-plate, a horizontal seat the rail end rests on, an upstand it butts against and a triangular gusset, **through-bolted with a 4-bolt pattern to an exterior wall plate** (Sheet F9). The two left saddles sit behind the folded cargo door, so their bolts are M12×70 countersunk ([91263A945](https://www.mcmaster.com/91263A945/)), flush in the exterior plate. They carry TR at both walls and the left rails at the pinhole wall.
- **2 combined corner plates** — at each bottom-right corner (near and far) the film plane and the right walkway terminate at the same wall station, so a single **3/8in combined corner plate** seats both: the **bottom film rail (BR) on a 52mm, ½in-thick rail seat**, 8mm narrower on the carriage's side so the BR carriage plate passes it with 7.8mm to spare, and the **right walkway long beam on a welded L-cleat seat** (Sheet F11), bolted through the wall with a shared interior/exterior plate pair. The plate is single-sourced in the walkway generator (`fp_combined_corner_plate`) and reused by both the film-plane and walkway 3D models; see [Walkway Report](walkway-report.md) §4.3.
- **2 far-left flanges** — the two far-left (rear) rail ends stand beside the Ø89 pivot post, where a full saddle would not fit. Each stub sits on a **gusseted seat welded to a flange**, screwed down with two M8 flat-heads, and the flange is bolted to the far wall with **4× M12×55** ([91280A727](https://www.mcmaster.com/91280A727/)) driven from inside into a **½in exterior plate tapped M12**. There are no nuts, so nothing stands behind the folded cargo door. Each bolt has 10.5mm of thread in the plate and ends 2.2mm inside its outer face, with a split and a flat washer under the head and Loctite 243. Torque is 60 N·m, not the 90 N·m of the nutted wall bolts: the plate’s threads carry it with a safety factor of 1.6 (`fp_corner_load.py`), and the 25kN clamp is over 30 times the working load. Putting the plate on or taking it off needs two people, one outside holding it with the door swung clear. The stub is a cantilever off the wall and the post carries none of it. The governing case is the skate standing at the removable/stub cut with half the moving mass under a 2 g shock: the weakest point, the aluminum rail flange under the screw head, keeps a safety factor of 1.7, and the welds, bolts and wall sheet keep more than 3. Both flanges go on the wall **before** the hinged panel's pivot-post unit, which then stands in front of their bolts. TL and BL are the same part.

**Clear of the container's top side rails.** Along the top of both side walls the container's own rail stands about 30mm inboard of the wall, so nothing at the end of a top film rail can rise beside the wall. The top flange and upper web of TL and TR are coped off at each wall (Sheet F2 Detail K), and every plate, upstand and bolt stops at the same height, 50mm above the rail's bottom face (Sheets E8, F9, F10). The bottom saddle and flange are identical parts, so there is one set of drawings; the bottom rails are not coped. The container rail is an assumed 60 × 60mm section, so **measure it before cutting**. The joints take an underside up to 11mm lower than assumed. They take almost nothing further inboard, because the cope can't start any closer to the pinhole: the top flange still has to back the far keeper roller with the plane racked fully back.

**Finish.** The saddles and far-left flange brackets (A36) are welded and drilled in the shop, then powder-coated flat black in the same batch as the walkway steel and the IBC frame ([Walkway Report §10](walkway-report.md#10-fabrication-schedules)); the dowel and tapped holes are masked. Their exterior wall plates are painted with the container (Clean Metal Primer + flat-black enamel).

The container shell carries the lateral rigidity, so no cross-cage is needed. The wall is one 1.6mm corrugated sheet, so every wall through-bolt carries a steel **crush sleeve** (1in OD × 0.188in wall) that fills the corrugation hollow behind the exterior plate; without it the bolt preload would collapse the corrugation. Each sleeve is cut to the hollow measured on the purchased container (the shared detail and check are in [Walkway §3.1](walkway-report.md#31-cantilever-bracket-design)). The saddles cost ~110mm of carriage travel at each end, which the design does not need.

**Right vs left.** The **right** rails (TR + BR) are **permanently fixed**: each rail end sits on its seat and two M8 flat-heads screw it down. Their skates go on at the bench, before the rail goes up: the gap between the two lips is 53mm, the skate’s rollers stand 63mm high, and the walls close both ends. TR’s skate waits at the far wall with its brake on, bagged against dust; BR’s is held by its brake and a strap while the rail comes in tilted ([Construction Report](construction-report.md) steps 3.6 and 5.2). Each **left** rail (TL + BL) is split near the pivot post: a fixed **stub** (about 220mm) stays screwed to its seat on the far wall, and the **removable section** (about 2,120mm) lifts out with no tools so the hinge panel can swing for transport. Its skate slides on from the open end at the cut, with the section lifted out. Its near end drops onto two Ø8 dowels in the saddle seat, which locate the section; its far end rests on a 304 L bracket bolted under the stub. Each end is held by one M6 thumb screw threaded into a tap in the rail. At the near end the screw goes in from the cargo-door side through a side plate welded to the saddle seat and its upstand, its knob <!-- BEGIN fact:fp_lift_thumb_room_mm -->21<!-- END fact:fp_lift_thumb_room_mm -->mm clear of the wall bolt beside it so a gloved hand can turn it; at the far end it comes up through the L bracket's bottom leg into the rail's bottom flange, where you can see the hole line up. The far end has no dowel.

![Sheet E7 — Rail mounting and the left-rail transport lift-out](assets/film-plane-e7.png)

![Sheet E8 — Far-left (rear) rail bracket → far-wall attachment, clear of the container top side rail](assets/film-plane-e8.png)

**Transport.** The light lock is offset and exits through the hinge-panel punch-out bay rather than rotating within the rail span. For transport the panel + drum **swing ~56°** about the pivot and the drum cage sweeps through the left rail line, so the **two left removable rail sections and the muslin screen come out first**; the rail sections stow on the far walkway grating, and re-seat to the film datum on their near-end dowels and far L brackets on re-deployment. See [Hinged Panel Report](hinged-panel-report.md) §5.4 for the conversion sequence and the [Operating Manual](operating-manual.md) for the steps.

### 4.4 Cross-Slide Load Case

The cross-slide travel and load follow from the rotation geometry and the moving mass (Sheet E10):

- **Travel** — the Z (tilt) and X (swing) strokes = (half-dimension) × (1 − cos angle), rotating about the plane center: Z = (FP_H/2)(1 − cos 40°) = **245 mm** and X = (FP_W/2)(1 − cos 28°) = **257 mm**, matching `XSLIDE_Z_TRAVEL` / `XSLIDE_X_TRAVEL` exactly.
- **Load** — the ~56 kg moving plane (frame, ACM, magnets, wet muslin, corner gussets) hangs on the two **bottom** corners: only the bottom Z levers hold Z, so each bottom corner carries half the weight and the top corners carry none. The governing case is the horizontal X (swing) slide in bending at full extension (the Z slide takes gravity axially). **The cross-slide bars are mounted deep** — the 38.1 mm dimension in the load direction — which gives the safety factor shown on Sheet E10; mounted flat the bar would fail. The **J2 weld** (X bar → Z carriage) is a **6 mm fillet all round**.

![Sheet E10 — Corner load case: cross-slide travel + bending safety factor](assets/film-plane-e10.png)

### 4.5 Positioning

Each corner is positioned by hand: the acetal skate rolls along its U-channel to the target depth, the Z and X cross-slides take up the rotation arc, then the three **rail brakes** (BL, BR, TR) lock the skates and the three **slide levers** (BL X, BL Z, BR Z) lock the cross-slides. The gib drag holds the vertical (Z) axis while the levers are set; with six locks set the twist needs none. The X take-up is not centered by any mechanism: the split between the left and right X carriages is set by eye, because the camera is an artistic device, not a measuring instrument.

**Rack-back stop and focus datum.** Each rail carries a hard stop at its far end: a ¼in 6061 block across the channel, cut from ¼ × 1in bar and trimmed to 15mm tall, held to the web with 2× M3 flat-heads and faced with UHMW toward the pinhole (Sheet F2 Detail S, Sheet E7). The space behind the block is packed out to the steel at the wall, so a push on the stop goes into the wall and not into the screws: a second ¼in piece and a 1/16in packer at BL, TL and BR, the packer alone at TR, where the seat's upstand stands closer. The packer is filed to fit once the rail is in, so the stop's face stays at FP_Y. One stop takes about 2,000N, limited by the plastic face (21MPa, a typical figure for UHMW, not from its data sheet). Its face sits at the carriage plate's far edge with the plane racked to FP_Y, so pushing all four corners back until the plates touch the stops sets the film at the far rail limit FP_Y, the full <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm focal length. That makes FP_Y the repeatable focus datum. At FP_Y the far load roller and the far keeper both reach past the stop face, so the block sits in the band between them, about 1mm above the web centerline: the load roller passes beneath it and the keeper above, each with 1.7mm to spare. It is also clear of the TR brake cup and the flush far-seat M8 heads, and the wall bolts at the rail ends stand beside it (the carriage plate stops 7mm short of the far-left bolt heads). At every corner the carriage plate meets the stop before anything else touches; the next-nearest part is the BR X carriage, 3.2mm short of the far corner plate.

The setting procedure is in [Operating Manual §1.9](operating-manual.md#19-film-plane-tilt-swing-and-focus).

**Named movement modes:**
- **Pure tilt**: the two top corners (TL + TR) move together to one depth; the two bottom corners (BL + BR) together to another.
- **Pure swing**: TL and BL move together; TR and BR move together.
- **Back focus**: all four corners move by the same amount.
- **Compound (limited)**: all four sit at a coordinated set of depths — the rigid plane stays flat (no twist).

The three rail brakes and three slide levers fix the plane completely, so a set position holds through the exposure and through transport.

### 4.6 Fixed-Size Plane — No Variable Geometry

Because the plane is a **fixed-size rigid rectangle**, its physical dimensions never change: the along-plane height stays **<!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm at every tilt angle**. The arc travel that the rotation forces on each corner is taken up entirely by the **cross-slides** (≈245mm Z at max tilt, ≈257mm X at max swing), not by the frame.

**Rigid backing:** the backing is **four full-height 3mm ACM (aluminum composite) strips** covering the <!-- BEGIN fact:film_frame_width_mm -->4,174<!-- END fact:film_frame_width_mm -->mm × <!-- BEGIN fact:film_frame_height_mm -->1,973<!-- END fact:film_frame_height_mm -->mm frame, butt-seamed and battened behind, bolted to the angle frame with M4 × 12 flat heads, flush in the image face, through clearance holes in the ⅛in frame leg into locknuts behind it. Nothing is tapped into the thin aluminum, so the backing can come off and go back on without wearing out a thread. The back of the board carries 16 blind relief holes, Ø8 × 2mm deep, one at each corner-bracket screw (J5): those tips stand 1mm past the frame leg. The board's image side stays whole over them, under the magnet strip (Sheet F8 D). The backing simply rotates with the rigid plane.

---

## 5. Tilt / Swing Configurations

The plane stays flat at all times, so it is always a single tilt **or** swing (or a limited combination). Corner depths below are about the **mid-rail center (1,181mm)** — add the focus offset to reposition the whole plane. Film height is **constant**.

<!-- BEGIN filmpose:pose-table -->
| Config | Name | TL | TR | BL | BR | Tilt | Swing | In-plane twist |
|--------|------|----|----|----|----|------|-------|----------------|
| C0 | Flat | 1181 | 1181 | 1181 | 1181 | 0° | 0° | +0.0° |
| C1 | Mild tilt | 995 | 995 | 1364 | 1364 | 11° | 0° | +0.0° |
| C2 | Strong tilt | 667 | 667 | 1677 | 1677 | 31.5° | 0° | +0.0° |
| C3 | Max tilt | 546 | 546 | 1789 | 1789 | 40° | 0° | +0.0° |
| C4 | Mild swing | 944 | 1418 | 944 | 1418 | 0° | 6.6° | +0.0° |
| C5 | Strong swing | 474 | 1883 | 474 | 1883 | 0° | 20° | +0.0° |
| C6 | Max swing | 209 | 2144 | 209 | 2144 | 0° | 28° | +0.0° |
| C7 | Max tilt + swing | 110 | 969 | 1363 | 2222 | 40° | 17° | -7.6° |
| C8 | Max swing + tilt | 103 | 2036 | 314 | 2248 | 7° | 28° | -0.2° |

*Skate depths in mm from the pinhole wall, about the mid-rail center (1,181mm): the depth of each corner joint for the rigid plane turned about its center. A combined pose (C7, C8) also turns the plane a few degrees in its own plane so every corner moves inward on its cross-slides; the spinning rod-end balls allow it. Combined poses stay inside the rail-depth limit (§5). Rail positions: left X=260mm, right X=4,649mm.*
<!-- END filmpose:pose-table -->

**Combined tilt+swing limit of the rails alone:** the plane is centered at mid-rail and turns as a rigid body, so at a combined setting one corner's skate runs out of rail first. At full <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt the swing is limited to <!-- BEGIN fact:film_plane_max_swing_at_full_tilt -->17<!-- END fact:film_plane_max_swing_at_full_tilt -->°; at full <!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing the tilt is limited to <!-- BEGIN fact:film_plane_max_tilt_at_full_swing -->7<!-- END fact:film_plane_max_tilt_at_full_swing -->°. Inside this range every corner moves inward on its cross-slides, the rod-end ball stays inside its ±32.5° cone, and the motion check (`check_film_plane_motion.py`) passes at every corner. A combined setting also turns the plane a few degrees in its own plane; each corner's rod-end ball turns to allow it.

<!-- BEGIN filmpose:combined-limit -->
| Tilt | Max swing | | Swing | Max tilt |
|---|---|---|---|---|
| 0° | 28° | | 28° | 7° |
| 10° | 26.5° | | 25° | 13.5° |
| 20° | 22° | | 20° | 25.5° |
| 30° | 18.5° | | 15° | 40° |
| 40° | 17° | | 10° | 40° |

*Plane centered at mid-rail (1,181mm), corners following the corner joints exactly (incl. the in-plane twist). Rail travel 100–2,262mm sets the limit; the rod end's ball cone (swing ≤ 28° of ±32.5°) never binds.*
<!-- END filmpose:combined-limit -->

**Largest swing at each tilt — set by the equipment round the plane:** with the right side toward the pinhole, a combined setting brings the film to something before the rails run out: filter F3 when the top is forward, the solar panels' rest rail when the bottom is. With the left side toward it nothing is in the way, and the rails set the limit. The limits below are 1° inside the last pose that touches nothing, from a sweep of every 5° of tilt against every whole degree of swing on the 3D solids; where the rails stop the plane first, they are the rail limit. C7 and C8 need the left side toward the pinhole.

**Order and depth:** tilt and swing may be set and undone in either order. The limits hold only with the plane's center at mid-rail. From there the tilted and swung plane may roll back, all four skates by the same amount, until the first is 50mm short of its rack-back stop; right at the stop a tilted corner's rod end touches the far wall. Nearer than mid-rail the plane stays flat.

<!-- BEGIN filmpose:side-limits -->
| Tilt | Right side and top | Right side and bottom | Left side and top | Left side and bottom |
|---|---|---|---|---|
| 0° | 28° | 28° | 28° | 28° |
| 5° | 25° | 26° | 28° | 28° |
| 10° | 23° | 24° | 26° | 26° |
| 15° | 20° | 21° | 24° | 24° |
| 20° | 18° | 19° | 22° | 22° |
| 25° | 16° | 20° | 20° | 20° |
| 30° | 15° | 18° | 18° | 18° |
| 35° | 14° | 17° | 17° | 17° |
| 40° | 12° | 15° | 17° | 17° |

*Largest swing at each tilt, by which side and edge are toward the pinhole; plane centered at mid-rail (1,181mm).*
<!-- END filmpose:side-limits -->

The plane also stops short of the front end of its rails when flat: the lower frame angle would meet the buckle on battery 1's strap, so a flat plane comes no nearer than <!-- BEGIN fact:fp_flat_min_mm -->330<!-- END fact:fp_flat_min_mm -->mm from the pinhole wall, 17mm short of it. The spray bar's pole and hose are laid by before the plane is moved.

How much of the picture is lit depends on where the plane stands. Flat, all of it is from <!-- BEGIN fact:fp_lit_full_mm -->1370<!-- END fact:fp_lit_full_mm -->mm back; tilted or swung at mid-rail, the edge toward the pinhole is not. The [Image Coverage sheet](pinhole-disc-holder-report.md#image-coverage) shows each position.

---

## 6. Optical Distortion Summary

The rigid plane on a checker grid at D = 8 m, in seven poses (R0–R6): flat at the far wall and at mid-rail, a mild and the maximum tilt, a mild and the maximum swing, and tilt + swing together at the rail-depth limit. The plane stays flat in every pose; at the combined pose it also turns a few degrees in its own plane, so the image sits slightly rotated against the film edges.

![Distortion summary](assets/film-plane-distortion-summary.png)

The projection geometry and every render are in [Film Plane Distortion](distortion-renders.md).

---

## 7. Muslin Magnetic Mount

The muslin is cut to the **washable tray area** (<!-- BEGIN fact:muslin_cut_width_mm -->4,134<!-- END fact:muslin_cut_width_mm --> × <!-- BEGIN fact:muslin_cut_height_mm -->1,933<!-- END fact:muslin_cut_height_mm -->mm), smaller than this frame, so it lies on the ACM inside the frame and is held there: a magnet-receptive strip bonded to the ACM under each muslin edge, and <!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> threaded encased magnets pressing the muslin onto it, on all four edges. The tray, not the frame, sets the muslin size ([Processing Tray report §2.8](processing-tray-and-spray-bar.md)).

See [Muslin Magnetic Mount — Mechanism Design](film-clamp-mechanism-report.md) for the specification, parts list and drawing (Sheet E9).

---

## 8. Maintenance

The mechanism runs **dry**: the acetal skates and UHMW slide pads take no lubricant, so grit on the rails — not lubrication — is the wear driver. The wear and expendable parts are the acetal rollers, the UHMW pads, the rod-end boots and the plain-6061 frame angle (bare 6061 pits sooner than anodized); the rail brakes and slide levers hold a set position through transport. The recurring inspection schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 9. Parts List and Sourcing

See the **[Master Shopping List, filtered to the film-plane system](master-shopping-list.md?system=film)** for every film-plane part with suppliers, current prices, and click-to-sort/filter.

**Estimated materials total (incl. wall-seat saddles): ~<!-- BEGIN costing:film-total -->$4,640<!-- END costing:film-total -->**
*Excludes fasteners and fabrication labor.*

*Quantities: 8 rail ends = 4 wall-seat saddles (BL-near, TL-near, TR-near, TR-far) + 2 combined corner plates (BR, carried in the walkway BoM) + 2 far-left flange brackets. Each saddle: 1 back-plate + 1 exterior plate + 1 seat + 1 upstand + 1 gusset (5/16in plate; the seat 3/8in) + 4× M12 through-bolts; the two left saddles add a side plate and two dowels, and their seat and upstand are 56mm wide instead of 48mm: the extra 8mm, on the cargo-door side, is the ledge the side plate's 5mm fillet weld stands on. Hold-downs: the BR and TR rail ends and the left stubs are screwed down to their seats with 2× M8 flat-head, countersunk flush in the rail's bottom flange; the left removable sections sit on dowels with a thumb screw at each end.*

**Local SoCal metal sourcing:**

- **Metal Supermarkets** — Anaheim (714-630-8463), Van Nuys (818-988-1301), San Diego (619-280-7600). Cut-to-length 304 flat bar and aluminum angle on-site, no minimum order.
- **Grimco** — City of Industry, CA. Sign-industry ACM panel supplier, large sheet stock.
- **McMaster-Carr** — 304 shaft supports, acetal rollers, 304 axle rod, the rod ends and the toggle rail brakes; ships nationally.
- **Grainger** — the 3×1½" 6061-T6 U-channel depth rails (795M51, 8 ft sticks cut to the wall-to-wall length); branches throughout LA, Orange County and San Diego, same-day pickup.

---

## 10. Source References

1. [Grainger 795M51 Aluminum U-Channel](https://www.grainger.com/product/795M51) — 3×1½" (76×38mm) 6061-T6 Al U-channel, the depth rail the acetal skate runs in.
2. [McMaster-Carr 6960T25 Super-Swivel Ball Joint Rod End](https://www.mcmaster.com/6960T25/) — ½-20 male, ½in bore, 65° ball swivel, PTFE liner, 16,200 lb static.
3. [Pinhole Disc Holder (Front Board) Report](pinhole-disc-holder-report.md) — Quick-change pinhole disc holder in the pinhole wall (fixed board; all movement is in the film plane).
4. [Equipment Layout Report](equipment-layout-report.md) — Rail positions and shadow-free zone verification.

---

## Appendix A. Fabrication Drawings

Shop drawings for every fabricated part: cut lengths, profiles, hole coordinates, welds and fasteners. F1 is the assembly cover; F2–F12 are single-part drawings. The rail brakes and the rod end are purchased parts, drawn in their assemblies on Sheets E5 and E6.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| F1 | Corner assembly | Corner build sequence and the full corner fastener schedule |
| F2 | Depth rail | 3×1½" 6061-T6 U-channel (Grainger 795M51) cut list — 6 pieces from 4 sticks — with the dowel, tapped and countersunk holes and the top rails' end cope |
| F3 | Acetal skate + rail-brake seats | Tapped Ø10 axles (M6 flat-head flush in the plate, circlip on the free end), the 6061 carriage-plate hole coordinates, the 304 rail-brake seats and TR spring cup, and the TR disc-spring load curve |
| F4 | Cross-slide parts | Z (tilt) and X (swing) 304 flat bars, brass gib, UHMW pads, J1 spacer |
| F5 | X + Z carriages | Notched X block, open-U Z block, slots, J2 weld, lever tapping |
| F6 | Hanger plate | ⅜in 304 plate with the Ø13 rod-end shank hole |
| F7 | Corner gusset | Laser-cut ¼" 304 flat L-plate profile and drilling — the clevis mount |
| F8 | Frame weldment | 2×2×⅛" 6061 angle frame, the 4 corner welds, member section with ACM backing |
| F9 | Wall-seat saddle (ICP-11) | A36 weldment (back-plate, seat, upstand, gusset), exterior plate, and the left seat with dowels + welded side plate |
| F10 | Left-rail lift-out hardware | 304 L bracket (thumb screw), far flange with its stub seat, tapped exterior plate |
| F11 | BR combined corner plate | Plate, walkway shelf + upstand, tapped BR rail seat, exterior plate |
| F12 | Corner clevis U | 36mm ring of 2×2×0.18in 304 tube with one wall cut off — bolt hole and base screws |

![Sheet F1 — Corner build sequence + fastener schedule](assets/film-plane-f1.png)

![Sheet F2 — Depth rail: 3×1½" 6061-T6 U-channel cut list (6 pieces) + dowel, tapped and countersunk holes](assets/film-plane-f2.png)

![Sheet F3 — Acetal skate: tapped Ø10 axles + 6061 carriage-plate hole coordinates](assets/film-plane-f3.png)

![Sheet F4 — Cross-slide stack: Z + X 304 flat bars, deep-mount section, gib, stroke](assets/film-plane-f4.png)

![Sheet F5 — X + Z carriages: notched X block, open-U Z block, J2 weld](assets/film-plane-f5.png)

![Sheet F6 — X-carriage hanger plate](assets/film-plane-f6.png)

![Sheet F7 — Corner gusset: laser-cut ¼" 304 flat L-plate drilling layout — the clevis mount](assets/film-plane-f7.png)

![Sheet F8 — Frame weldment: 2×2×⅛" 6061 angle frame, the 4 corner welds, member section + ACM backing](assets/film-plane-f8.png)

![Sheet F9 — Wall-seat saddle (ICP-11): A36 weldment, exterior plate, left seat with dowels + side plate](assets/film-plane-f9.png)

![Sheet F10 — Left-rail lift-out hardware: 304 L bracket, far flange](assets/film-plane-f10.png)

![Sheet F11 — BR combined corner plate: film rail + walkway right beam](assets/film-plane-f11.png)

![Sheet F12 — Corner clevis U: 2×2×0.18in 304 tube ring, bolt hole + base screws](assets/film-plane-f12.png)
