<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Construction Sequence — TBS-001

<!-- brochure:skip -->
**Interactive 3D model** — the build in install order, one scene per phase (§9). It opens on Phase 5 with every step in place; **Next step** or the slider goes through the steps. Drag to orbit, scroll to zoom.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 build sequence, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=construction&amp;scene=Phase%205%20%E2%80%94%20Photo%20System&amp;step=last&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=construction&amp;scene=Phase%205%20%E2%80%94%20Photo%20System&amp;step=last" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

This report is the **build order of record** for TBS-001 — the sequence in which the camera
is assembled inside the container, why that order is forced, and the gate that must be met
before each phase begins. The install is **geometry-first**: the large fixed masses (the IBC
totes and their frame) go in first and set the datum everything else is measured from; the
precision optical system goes in last, once the real, as-built space is known. Later phases are
fabricated and ordered only after the **geometry is established**.

The sequence is checked in a **phased 3D construction model** (§9): one scene per phase, with a
button that brings in each step in order, so the order can be walked before any part is
bought or steel is cut.

---

## 2. Build Overview

| Phase | Name | Goal | To Be Completed               |
|-------|------|------|-------------------------------|
| **1** | Geometry set-out | Install the fixed masses that fix the datum | IBC frame + totes plumbed and square; hinge panel hung; left floor sub-plate laid |
| **2** | Re-measure | Capture the **as-built** space before committing hard structure | Measured clearances reconciled against the model; refactor the design based on available space |
| **3** | Framing | Fit the cantilevers, plumbing, film-plane top beams, tray, walkway, wall hole | Walkway + tray in; wall hole cut and blanked; perimeter structure loaded |
| **4** | Electrical | Panels, lights, and all wiring runs | Circuits A–F terminated + tested |
| **5** | Photo system | Pinhole mechanism, film-plane bottom beams, film plane, light trap, spray bar | Camera light-tight and operable |

---

## 3. Sequencing Principles

- **Geometry-first.** The IBC stack + frame are the heaviest, least-movable elements and
  define the corridor and walkway datums; everything downstream references them.
- **Measure twice (Phase 2).** Container internal dimensions vary unit-to-unit; the hard
  structure is cut to the **as-built** space, not the nominal model.
- **Work from the walls inward, optics last.** Structure and services are installed while the
  tray zone is open; the film plane / pinhole / light trap go in last to stay clean and true.
- **Seal every exterior wall penetration.** Each through-bolt in the container skin — the totes' end-wall
  D-ring plates (1.1) and wall hangers (1.7), the film-plane far-left flanges (1.9), the transport-stay
  anchors (1.10), the door frame's wall tabs (1.11),
  the cantilever wall plates (3.2, 3.3) and the film-plane wall-seat saddles (3.6, 5.2) — gets a Sikaflex-1a bead round
  the hole on the exterior skin before the outside plate goes on. After torquing, wipe Sikaflex primer (McMaster
  7442A31) on the zinc-plated head and washer, let it flash off, then run a second bead round them. Prime the
  galvanized cooler-inlet duct stub the same way before its bead. The painted skin takes the bead unprimed: Sika's
  polyurethane needs primer on galvanized steel, aluminum, stainless and plastic ([McMaster-Carr: polyurethane
  sealants](https://www.mcmaster.com/products/polyurethane/sealants-2~/)). The pinhole wall hole (3.10) needs no bead:
  the shutter's pipe is welded to the wall's cut edge all the way round. The external power panel box (4.1) is welded in too, but its
  flange crosses the corrugation: weld a steel closure into each valley, then run a Sikaflex-1a bead along every weld toe ([Electrical §5.4](electrical-report.md#54-external-power-panel)).
- **No trapped work.** Each step leaves access for the next (e.g. plumb before the walkway
  caps the corridor). Dependency conflicts surface in the §9 model, not on site.

---

## 4. Phase 1 — Geometry Set-Out

**Before this phase:** the container has passed [Checkpoint 1](build-checkpoints.md#2-checkpoint-1-before-paying-for-the-container) before
purchase and [Checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery) after delivery. Nothing that touches the container is cut before
Checkpoint 2. Parts are measured as they arrive ([Checkpoint 3](build-checkpoints.md#4-checkpoint-3-as-parts-arrive)).

**Goal:** install the fixed masses that establish the camera's internal datum.

| # | Step | Depends on | Status |
|---|------|-----------|:------:|
| 1.1 | Stand the finished **IBC frame** (shop-welded in one piece: 4 uprights, **top and bottom rings**, feet) on its floor sub-plate and bolt it down, with the **plumbing-panel backing**. At the same time bolt the four **end-wall D-ring plates**, the totes' tie-downs, to the end wall: two M12×100 each, heads outside through the backing plate, a crush sleeve on each, ~90 N·m. From 1.2 on the totes stand in front of them ([IBC Stacking §4.2](ibc-stacking-report.md#42-ratchet-straps)). Leave off the front-bar cleats and the wall hangers: they would close the way in for the totes. The rings are no wider than the uprights, so the totes slide past them (the spine P-clips go on with their pipes in 1.4) — *prime + seal the wall bolts (§3)* | — | ☐ |
| 1.2 | Install **IBC-3** (Brown, near column bottom) with its cap made up **on the ground**: the **draw dip tube**, hung from its adapter under the tapped **2in × ½in bushing**, the elbow and barb on each port, and the **draw and recycle hoses**, their free ends threaded out under the cage rail, folded back and tied on top of the cage; plus the **citric-acid dosing plug**. Lift it in, then cut the ties and drop the hose ends into the corridor — *the cap can't be reached once Blue IBC-1 is stacked* | 1.1 | ☐ |
| 1.3 | Fit **Blue IBC-1**’s cap with its **draw dip tube** while the tote is still on the ground: in place there is only <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm above it, and the tube is about 0.9m long. Put the elbows, barbs and **both hoses** (draw and X1 fill) on there too, thread their free ends under the cage rail, fold them back and tie them on top of the cage. Hook and mouse the near stack's **two straps** on their end-wall D-rings and lay them along the ceiling: the rings can't be reached once this tote is in. Stack it on IBC-3, lifting no more than about 30mm over its seat (the folded hose takes 23mm of the headroom), then cut the ties and drop the hose ends into the corridor | 1.2 | ☐ |
| 1.4 | Install the **panel equipment** (pumps/filters/valves) + **plumb the IBC corridor** (corridor lines only — *sump + supports → 3.2*; the tote hoses of 1.2 and 1.3 are pushed on their barbs and clamped as soon as the pipes stand; IBC-4's and IBC-2's in 1.6 and 1.7) + run the filter skid's **DV-01 recycle → IBC-3** and **waste → IBC-4** return lines + the in-frame end of the **DV-02 waste** line (through the rear panel, **CV-3**, up into the IBC-4 merge tee's bottom port) + run the **Cct-C corridor pump wiring** to the pinhole wall (*the electrical panel (EP) drop is connected in 4.4*); each run's P-clips go on as it is laid | 1.3 | ☐ |
| 1.5 | Install **Fan A** (exhaust) + run its **Cct-A cable** along the pinhole-wall trunk to **above the cable riser and leave it coiled there** with about 1.5m spare (it goes down the riser in 4.4) + the **far and far-upper pump-run support boards** and their riser P-clips — *before the far IBCs bury it* | 1.3 | ☐ |
| 1.6 | Install **IBC-4** (Waste, far column bottom) with its cap, dip tube, elbows, barbs and **both hoses** (draw and waste fill) made up on the ground as in 1.2. Push the hoses on their barbs and clamp them from on top of the tote: the barbs stand **behind the rear panel** — *they can't be reached once Blue IBC-2 is stacked* | 1.4, 1.5 | ☐ |
| 1.7 | Fit **Blue IBC-2**’s cap with its **draw dip tube** and **both hoses** on the ground, and hook the far stack's **two straps** on their end-wall D-rings, as in 1.3. Stack it on IBC-4, cut the ties, push the hoses on their barbs at the valve station (about 2m up, just inside the corridor mouth) and clamp them, then bolt on the **8 wall hangers**, screw the **8 corridor-end cleats** to the uprights (6 screws each) and fit the **retaining bars** to trap all four totes. Last, bring the four straps over the top totes to the front lash rings and ratchet them snug ([IBC Stacking §3.8](ibc-stacking-report.md#38-assembly-weld-sequence)) — *prime + seal the wall bolts (§3)* | 1.6 | ☐ |
| 1.8 | Find the floor cross-member under the door side of the **left-walkway floor-anchor sub-plate**, then set the plate, drill its 20 screw holes over the member and screw it down (its size and holes depend on the container; the swing-pivot floor plate and the Phase-3 floor-leg cantilevers bolt to it) | 1.7 | ☐ |
| 1.9 | Bolt the two **film-plane far-left flanges** (TL, BL) to the far wall before the pivot post goes in: once it stands, it blocks their bolts ([Film Plane §4.3](film-plane-mechanism-report.md#43-rail-mounting-and-transport), Sheet E8). Two people, with the far cargo door swung clear: one holds the ½in exterior plate from outside, bedded in sealant, while the other drives the four M12×55 from inside into its threads (Loctite 243, 60 N·m). Fill the open thread ends with sealant and wipe them flush, or the door won’t fold flat over them. *Check:* before torquing, both seats against the rail line ([Checkpoint 4](build-checkpoints.md#5-checkpoint-4-both-ends-laid-out)) — *prime + seal the wall bolts (§3)* | 1.3 | ☐ |
| 1.10 | Install the **hinge panel** (light-trap door — *excluding* the light-trap drum). Shop-assemble the pivot post, thrust bearing, hub and leaf frame as **one unit**, and fit the four **corner skins** to the leaf on the bench, before the drum bay's skins, in the order on Hinged Panel Sheet 20 (felt in the channels, three channels glued, rib, skin slid in sideways, last channel, rivets) (the hub can't be threaded onto the post in the container), and bring it in on the engine crane or gantry **before** the door frame: foot first, top leaning out about 10°, because the leaf top stands 8mm higher than the doorway. Stand it up about 300mm inside, slide it back onto the 1.8 sub-plate, plumb the post and bolt its floor plate. Then bolt the **roof bracket** to the post top, mark the container's top side rail through it, take it off, drill and set the 3 rivet nuts, and refit it on its shims ([Hinged Panel §5.5](hinged-panel-report.md#55-pivot-post-assembly), Sheet 18 Detail F). Bolt the two **transport-stay anchors** (top and bottom) to the pinhole wall, on the flats marked at [Checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery): four bolts each, with crush sleeves and a plate on both sides (Sheet 17). *Check:* the post is plumb both ways, and the panel swings freely to its transport stop and back — *prime + seal the wall bolts (§3)* | 1.8, 1.9 | ☐ |
| 1.11 | Fit the **fixed door frame** from outside, with the leaf swung in: tip its top in under the container's door header, walk the foot onto the sill and draw the header plate back against the header's inside face. Set 8 rivet nuts in the header and bolt the plate up; drive the 6 threshold screws into the door sill; bolt both fixed boxes to the stiles and fit the tie bolt; then find a corrugation flat behind each of the fixed left box's two wall tabs, drill through the side wall and fit the M12s with their sleeves and outside plates. Seal round the frame. Its size comes from the **measured doorway** ([Container Report §9](container-report.md#9-sourcing-containers-where-to-buy)); the cargo doors' inner face is not flat (lock rods, cam keepers, hinges, seals stand proud), so keep the seal face flat and plumb and confirm the frame clears the closed leaves by 10mm. *Check:* with the panel shut, the seal is squeezed evenly all round ([Hinged Panel §7](hinged-panel-report.md#7-fixed-door-frame), Sheet 19) — *prime + seal the wall bolts (§3)* | 1.10 | ☐ |

**Exit gate:** frame square, totes restrained, IBC plumbing pressure-checked, left sub-plate fixed, hinge panel swinging freely, door frame sealed. Next: [Checkpoint 4](build-checkpoints.md#5-checkpoint-4-both-ends-laid-out).

---

## 5. Phase 2 — Re-measure

**Goal:** capture the **actual** space remaining after the fixed masses are in, before any
hard structure is committed.

| # | Step | Depends on | Status |
|---|------|-----------|:------:|
| 2.1 | **Re-measure the actual space left**: work through [Checkpoint 4](build-checkpoints.md#5-checkpoint-4-both-ends-laid-out), reconcile against the model and note deltas | Phase 1 complete | ☐ |

**Exit gate:** as-built clearances confirmed; designs refined; any cut-lists adjusted to the measured space.

---

## 6. Phase 3 — Framing

**Goal:** fit the load-bearing perimeter structure, the processing tray, the remaining
plumbing, the film-plane top beams, the walkway, and the pinhole wall hole with its welded adapter.

| # | Step | Depends on | Status |
|---|------|-----------|:------:|
| 3.1 | Install the **pinhole-wall ply backing** (mounts the filter skid) | Phase 2 | ☐ |
| 3.2 | Install **cantilevers on the far + right walls**, the right end with its two **combined corner plates** (right walkway ↔ film-plane beams) — *prime + seal the wall bolts (§3)* | Phase 2 | ☐ |
| 3.3 | Install **cantilevers on the near wall** — *prime + seal the wall bolts (§3)* | 3.2 | ☐ |
| 3.4 | Lay the **under-grate ribbons** (sump line + skid ribbon legs — tray-sump→P-04 suction, DV-02 waste out to its 1.4 in-frame end, P-02→ACC-02 — + pipe support beams) **and install the pinhole filter skid** (F-1..F-3 + the pressure gauge + P-04/SV-02/DV-02 + ACC-02 + skid-side plumbing; mounts to the 3.1 backing; connects to the recycle→IBC-3 + waste returns from 1.4) — *span the space, so after the beams and both cantilever sets, before the grate*. Test-fit the walkway before gluing, to locate the grating pass-through holes. | 3.1, 3.2, 3.3 | ☐ |
| 3.5 | **Extend plumbing** to the pinhole-wall panel | 3.4 | ☐ |
| 3.6 | Install the **film-plane top beams** (TL, TR) before the tray is in the way: the TL stub screws to its far-left flange of 1.9; the other three ends stand on wall-seat saddles. **TR goes up with its skate on it,** put on at the bench: both ends of the rail are closed at the walls, and the skate can’t pass its two lips. Run the skate to the far wall, set its brake and bag it against dust until 5.3 — *prime + seal the wall bolts (§3)* | Phase 2, 1.9 | ☐ |
| 3.7 | Install the **processing tray** | 3.2, 3.6 | ☐ |
| 3.8 | Install the **left-walkway floor-leg cantilevers** (bolt onto the 1.8 sub-plate) | 1.8, 3.4 | ☐ |
| 3.9 | Install the **walkway** (grating on all cantilevers) | 3.3, 3.4, 3.8 | ☐ |
| 3.10 | **Cut the pinhole wall hole and weld on the wall adapter,** once the image center row of [Checkpoint 5](build-checkpoints.md#6-checkpoint-5-framing-complete) is settled and before any Phase 4 work. Weld on the **shutter** outside, paint, and close the hole with its dark slide (order of work below) | 3.6, 3.9 | ☐ |

**Step 3.10, order of work.** This is hot work beside finished plumbing. The nearest pipe, the BV-05 → BV-06 riser, stands 118mm from the
adapter's rim, the spray supply hose 140mm and the filter board 199mm. The near deck and the tray lie below.

1. **Take out:** the spray supply hose, off BV-06, and the three filter cartridges. Everything glued or bolted stays.
2. **Cover with welding blankets:** the BV-05 and BV-06 pipes and valves, the filter board with its pump and filters, the near deck, and the
   whole tray. Stand a sheet of steel between the adapter and the riser. Leave no gap over the open grating: sparks fall through it.
3. Open both cargo doors and run a fan. Keep the extinguisher at hand. One person only watches for fire, and stays half an hour after the
   last weld ([OSHA 1910.252](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252)).
4. Drill through the wall at the settled image center and mark the Ø<!-- BEGIN fact:pdh_wall_apt_mm -->276<!-- END fact:pdh_wall_apt_mm --> circle from it. Cut it with a jigsaw or nibbler, not a torch.
   Grind the paint off the wall 30mm past the adapter's rim, inside, and round the cut, outside.
5. Bring in the adapter with the shutter's pipe already welded to its back, the pipe cut to the fold depth of
   [Checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery). Pass the pipe out through the hole, set two of the four M6 holes level, and tack the
   adapter to the wall's center flat. Weld it in short runs on alternate sides, letting the riser side cool between runs.
6. From outside, weld the pipe to the edge of the wall cut, all the way round, in short runs. This weld is what keeps out rain and light. Grind
   it level where the wall's outer face meets the pipe's end, then prime and paint the wall that the frame will cover.
7. Weld the finished shutter frame to the pipe's end through its opening, the open side of the groove up
   ([Disc Holder Sheet 7](fab-pinhole-disc-holder.md)).
8. When it is cold, prime and paint inside and out, flat black inside the pipe and the groove: every weld and all ground or burnt steel. Keep paint out of the
   four M6 threads and the M5 nut. When the paint is dry, slide the felt in, drop in the **dark slide** and fit its transport screw. It keeps the hole closed until 5.1.
9. Take the covers off, look over the pipes and the tray for burns and grit, and refit the hose and the cartridges.

**Exit gate:** top beams up, walkway decked, tray sealed, perimeter proof-loaded, wall hole welded, painted and closed by the dark slide, [Checkpoint 5](build-checkpoints.md#6-checkpoint-5-framing-complete) complete, except the rows for Phase 5.

---

## 7. Phase 4 — Electrical

**Goal:** install the power panels, lighting, and all wiring runs.

| # | Step | Depends on | Status |
|---|------|-----------|:------:|
| 4.1 | Mount the **external power panel box** (the flanged wall-penetration box — its **E-stop** is fitted in 4.2). **This is hot work beside finished plumbing: take the same precautions as 3.10** (points 1–3 and 9 of its order of work, §6): hose and filter cartridges out, welding blankets over the pipes, filter board, deck and tray and anything else beside or below the box, doors open, extinguisher at hand and a fire watch. Weld its flange to the corrugation crests and a closure into each valley, then *seal every weld toe (§3)* ([Electrical §5.4](electrical-report.md#54-external-power-panel)) | Phase 3 | ☐ |
| 4.2 | Hang the **electrical panel’s back board** and what mounts on it: the fuse box, the battery-side fuses, the contactor, the inverter, the shore charger and the **batteries**. **Leave the batteries disconnected** until the exit gate’s continuity and insulation tests have passed. Fit the **outside E-stop**. Run the E-stop link and the fan switches’ cable down the shelf side before the fuse box goes on, then pull the other cables into the box and tighten its glands: the front of 4.3 covers them ([Electrical §7.1](electrical-report.md#71-main-panel-plywood-backboard-ip65-enclosure)) | 4.1 | ☐ |
| 4.3 | Fit the **front of the panel**: the two cross-members with the **solar charger** and the **fan converters**, then the fascia with the four **switches** (the **PV disconnect** is one), the fan switches and the **inside E-stop**. Wire the switches before the fascia goes on, and connect the solar and E-stop lines from the outside box ([Electrical §7.1](electrical-report.md#71-main-panel-plywood-backboard-ip65-enclosure)) | 4.2 | ☐ |
| 4.4 | **Connect the Cct-C corridor wiring to the EP** (the corridor run was pre-installed to the pinhole wall in 1.4 — this closes the EP drop) and take **Fan A's Cct-A cable** (coiled above the riser in 1.5) down the riser to its output fuse, at the top of the EP. Its converter was set to 12.8V on the bench at [Checkpoint 3](build-checkpoints.md#4-checkpoint-3-as-parts-arrive): **don’t connect the fan to one that wasn’t** | 4.3 | ☐ |
| 4.5 | **Hang the lights** | Phase 3 | ☐ |
| 4.6 | Install **Fan B** + its **Cct-B wiring** (to its own output fuse at the top of the EP; its converter was set to 12.8V at Checkpoint 3 too) + the **chem-prep shelf**; terminate the remaining circuit runs (Fan A + Cct-A were 1.5, pump Cct-C 1.4 + 4.4, lights 4.5) | 4.3, 4.4, 4.5 | ☐ |

**Exit gate:** every circuit terminated; continuity + insulation tested with the batteries still disconnected; then the batteries connected and both
E-stops verified ([Electrical Safety §7](electrical-safety-report.md#7-commissioning-checks)).

---

## 8. Phase 5 — Photo System

**Goal:** install the precision optical elements last, into the known as-built space.

| # | Step | Depends on | Status |
|---|------|-----------|:------:|
| 5.1 | Install the **pinhole mechanism** on the wall adapter of 3.10 (neoprene gasket + the two front plates and their four bolts + washer + carrier + ring), with the shutter's dark slide left shut | 3.10 | ☐ |
| 5.2 | Install the **film-plane bottom beams** (BL, BR) — *prime + seal the wall bolts (§3)*. **BR’s skate goes on at the bench too:** set its toggle brake with the skate at the rail’s far end, and strap the skate to the rail as well until the rail is down. **Lift out the left deck first:** its edge stands 2.1mm in front of the BL saddle's back-plate. Fit the BL saddle on its marks, then the BL stub on its far-left flange of 1.9; put the deck back before the BL removable section drops in. Bring BR in tilted 20–40°, far end high and low end at least 125mm off the pinhole wall, to pass the filter board's pipes; level it above the two combined corner plates of 3.2, then lower it onto them. Then do the [after-5.2 checks](build-checkpoints.md#61-during-construction-phase-5) | 1.9, 3.2, 5.1 | ☐ |
| 5.3 | Install the **film plane + carriages** (screen + frame; the beams are 3.6 and 5.2). Lift out the two left removable rail sections, slide each left skate on from the section’s open far end, and drop them back; the right skates are on their rails already. Then the cross-slides, rod ends and frame. Set each **rack-back stop** with its skate at FP_Y, then file its packer to the space left at the wall and bond the packing in ([Film Plane §4.3](film-plane-mechanism-report.md#43-rail-mounting-and-transport), Sheet F2 Detail S) | 3.6, 5.2 | ☐ |
| 5.4 | Install the **light-trap drum support cage** + axle beams + SKF 6215 bearings + mount plates + the **housing rivet ring** (4 rolled segments welded to the axle beams) + floor HDPE | Phase 1 (panel), 5.3 | ☐ |
| 5.5 | Hang the **light-trap HDPE skins** — rotating drum shell + fixed Ø800 housing panels (riveted to the rivet ring) + H-mullions | 5.4 | ☐ |
| 5.6 | Fit the **light-trap outer HDPE surround / bay** (walls + roof) + cage rivets + the EPDM beam-notch seals (×4) + the **pull-out corner apron** (fixed base + 2 removable strips + draw latches) | 5.5 | ☐ |
| 5.7 | Install the **spray bar** (over the processing tray; carriage build steps in [Processing Tray & Spray Bar §3.6](processing-tray-and-spray-bar.md)) | Phase 3 (tray) | ☐ |

**Exit gate:** plane travels through its full tilt/swing envelope; spray bar movement is free; camera confirmed light-tight.

---

## 9. Construction Model (3D, phased)

The build order is verified by a dedicated **phased 3D model** — the same component builders
as the Overview 3D model, staged by install order:

- **One scene per built phase** (Phases 1, 3, 4, 5) — the model shown at the end of that phase. Phase 2
  (re-measure) adds no geometry, so it has no scene; its state is the Phase-1 scene (what you measure).
- **Step by step within a scene** — **Next step** adds each step's parts in
  install order, so the assembly can be watched building up and the sequence checked for
  trapped work / access conflicts before the real build. Steps 1.8 and 1.9 come in on one click. Step 1.10 takes two, the pivot
  post with its roof bracket and then the panel, to show the post by itself; on site they are stood as one unit
  ([Hinged Panel §5.5](hinged-panel-report.md#55-pivot-post-assembly)).

The model is at the top of this page. It opens on Phase 5 with every step in place; the other phases open on their first step.
**Next step** or the slider brings in the next in install order (drag to orbit, scroll to zoom). Model-generation internals are documented in
[component-dependency-map.md](component-dependency-map.md) §3.1 (the `construction` model row).

## 10. See Also

- [Water System](water-system-report.md) · [Electrical](electrical-report.md) — the systems installed across the phases
- [IBC Stacking System](ibc-stacking-report.md) — the frame erected in Phase 1
- [Plywood Cut Sheets](plywood-cut-sheets.md) — the panel cut plan for the fit-out
