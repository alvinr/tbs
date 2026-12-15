<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
---
name: mechanism-kinematics
description: How to design and check anything that MOVES (film-plane corners, swing panels, spray arms) — joint degree-of-freedom accounting, angle limits at the combined worst pose, swept-clearance checking, and sizing clearances with the motion check before building. Read before designing or changing a moving joint, slide or pivot.
metadata:
  type: reference
---

## Purpose

A static clash audit only checks the parked pose. Moving assemblies fail in ways a parked model never shows.
The film-plane corner shows three of them:

- The 2026-10-21 rebuild put the slide bars behind the frame. The frame cut through them as soon as it tilted.
- The U-joint locked the in-plane twist, so combined tilt and swing bound.
- At 40° + 28° the joint bent 47°, past its 45° rating.

All three were findable at design time. Work through this skill **before** drawing the part, not after.

## 1. Account for every degree of freedom (DOF)

For each joint between two bodies, write down which of the 6 DOF it **allows** and which it **locks**:

| Joint | Allows | Locks |
|---|---|---|
| Hinge / pin | 1 rotation | everything else |
| U-joint (cardan cross) | 2 rotations, about the pins | **twist about the shaft**, all translations |
| U-joint + stub spinning in a bushing | 3 rotations | translations |
| Ball joint / rod end | 3 rotations, but only **±15–30°** typical | translations |
| Linear slide | 1 translation | everything else |

Then chain the joints from the fixed world to the moving body. Sum what the chain allows and compare it with what the motion needs:

- **Fewer DOF than the motion needs:** the mechanism binds. That was the twist problem.
- **More DOF than the motion needs:** something must hold the extra ones (gib drag, clamps, gravity). Say what holds each one.

## 2. Combined motions are not the sum of single motions

Rotations don't add. Tilt + swing together is **not** "tilt's move plus swing's move":

- A rigid plane at combined tilt and swing needs an **in-plane twist** (about 8° at 40° + 28° on the film plane). Without it, two diagonal corners must travel *outward*.
- Corner travel becomes **uneven**: one diagonal pair does nearly all of it (344mm X / 455mm Z on the film plane, against about 240mm for either single axis).
- Joint bend combines as **acos(cos t · cos s)**: 40° + 28° gives 47°, not 40°.

So always evaluate the **combined worst pose**, not each axis alone. Decide with the user whether full combined range is required. If it isn't, publish the combined limit (for example cos t · cos s ≥ cos(joint rating)).

## 3. Check joint ratings at the worst pose, from the datasheet

- Angle: does the joint's max angle cover the combined bend? Check whether the vendor's angle is **total cone or ± from straight**. Rod ends usually quote total.
- Load: side (radial) and axial ratings, not just torque. A U-joint datasheet often gives torque only, so ask the vendor.
- Length: the joint's length comes out of the depth budget. On the film plane, a shortfall is paid in **focal length**, not engineering (see the corner-depth memory).
- Validate against `eng-specs/` first (`ls eng-specs | grep <part>`). Render a PDF with `/opt/homebrew/bin/pdftoppm -png -r 110 <pdf> <out>` and read the dimensions off it.

## 4. Nothing that stays put may sit in the moving body's sweep

The moving body turns about its pivot. Any part that does not turn with it must be outside the swept volume:

- **Rotates with the body:** frame, corner plate, output yoke.
- **Translates only:** input yoke, stub, bushing, hanger, X carriage. These ride the slides.
- **Fixed:** ways, carriage plate, rails, saddles, walls.

Compact parts **near the pivot** are usually safe, because the sweep is small there. **Long parts behind the body** (bars, ways) are not, because points far from the pivot sweep through them.

## 5. Gate it with the motion check, then size from it

- `python3 src/models/check_film_plane_motion.py` reads the live model and steps tilt × swing (both together) about each corner's U-joint. It runs two cases: **worst** (joint doesn't slide) and **centred** (joint takes up evenly), using an oriented-box test with a 0.5mm tolerance. Round and hex parts listed in its `TRUE_SHAPE` table (the rod-end housing, ball, races, spacers, bolt, shank, nuts, and the R-ended clevis legs) are tested as true cylinders, hex prisms and profile prisms instead, because a box around a round part reports clashes that aren't there. It exits 1 on any clash. `--clearance N` also lists each corner's N closest true-shape pairs.
- New part names must join the right group regex in that script (FRAME / JOINT / ZCAR / FIXED). Parts that touch by design go in `DESIGNED`.
- **Size clearances offline before building.** Build part boxes straight from the generator's shared builder (`corner_slide_parts`), take the fixed parts from a `--dump` of the live model, and search each clearance downward until clashes appear. Clearances interact: the side band and the edge gap meet at the corner, so search them **jointly**. Then confirm on the live model. The live check is finer than a coarse offline step, so add about 3mm.
- Re-run `check_interference.py` (static, parked pose) as well. A bore fit such as stub-in-bushing goes in its allow-list with a reason.

## 6. Make the click demos honest

A dynamic-component (DC) demo must keep joints connected. A split U-joint shows this:

- The output yoke goes in the rotating group, turning about the **joint centre**.
- The input-side parts go in a group that **translates** by the corner's computed displacement.

A joint that visibly comes apart in the demo means the DOF split is wrong.

## 7. Show it before building

For any moving-joint proposal, follow the before/after rule in CLAUDE.md:

- One panel per option, drawn from inside.
- Per-corner travel arrows. Mark outward / impossible moves in red.
- Joint bend angles.

The user decides from pictures; a table of DOF alone is too easy to misread.
