<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Chemistry Prep Shelf

## 1. Purpose

Cyanotype processing requires a clean, stable work surface for:

- Mixing sensitizer chemistry (ferric ammonium oxalate + potassium ferricyanide)
- Measuring and dispensing solutions (graduated cylinders, digital scale)
- Staging materials (bottles, pH meter, gloves, timer)
- Post-exposure citric acid wash preparation

The shelf is a counter-height surface for mixing the chemistry before it is applied. It folds up for transport and during exposures. Water tap TAP-01, on the pinhole wall left of the shelf,
supplies filtered Blue water for mixing and wash-down. Its riser tops at the stowed-shelf height
and the spout reaches over the board; ball valve BV-04 on the ¾" branch shuts it off from the
prep position.

The body of the report covers what the shelf is and why; the shop drawings for the board, wall plates and hinge are in [Appendix A](#appendix-a-fabrication-drawings).

---

## 2. Location and Spatial Constraints

The shelf is in the **widened near walkway**, hinged on the
pinhole wall left of the battery bank. Deployed, it reaches 244 mm into the walkway; folded
up, the walkway is clear.

![Chemistry Prep Shelf — Sheet 1: Plan View](assets/shelf-sheet1.png)

### 2.1 Film-Plane Swing and Optical Cone

**Film-plane swing.** The shelf is down only while mixing, with the film plane parked, and
folded flat whenever the plane tilts or swings, so it places no limit on the swing.

**Optical cone.** Even deployed, the shelf is clear of the optical cone. Its right edge
sits left of the cone's left boundary at the shelf's deepest point (Yd 244):

    cone_left(244) = PH_X + (FP_X_L − PH_X) × (244 − PH_INBOARD) / (FP_Y − PH_INBOARD)
                   = 2,442 + (260 − 2,442) × 219.9 / 2,237.5
                   = 2,442 − 214 = 2,228 mm

The shelf right edge (X 1,780) is **448 mm** left of the cone, so it cannot vignette at any
film-plane position.

### 2.2 Spatial Constraints

| Constraint | Value |
|-----------|-------|
| Deployed footprint | 225 mm deep board hinged on the pinhole wall; front edge 244 mm from the wall |
| Stowed (transport) | Vertical against the wall, outer face 42.5 mm off it |
| Work surface height | 935 mm above the 140 mm walkway deck |
| Walkway (widened) | <!-- BEGIN fact:walkway_near_wide_w_mm -->500<!-- END fact:walkway_near_wide_w_mm --> mm deep — ~261 mm to the deck edge when deployed, full clear when stowed |
| Evap cooler (stow) | Slides under the deployed shelf |
| Optical cone | 448 mm clear |

---

## 3. Design Specification

### 3.1 Shelf Board

| Parameter | Value |
|-----------|-------|
| Width (X) | 600 mm |
| Depth (Yd, deployed) | 225 mm |
| Work surface height | 935 mm above the walkway deck |
| Thickness | 18 mm UV-coated white ply — **ply-primary (no steel frame)** |
| Work surface area | 600 × 225 = 0.135 m² |

**Work surface:** 18 mm UV-coated white plywood ([Home Depot BPI6WUV2I](https://www.homedepot.com/p/302874373)):
resistant to cyanotype solutions and pH 3–4 citric acid, non-absorbent, wipe-clean, and white so the
chemistry is easy to see. The plywood is the whole structure (no frame); every attachment lands in a
**pronged M6 tee-nut in the ply underside**, the project's ply-mount standard.

**Spill lip:** HDPE standing 15 mm proud of the work surface closes all four sides. HDPE is inert in the splash zone, but
no glue bonds it, so screws hold every lip. The front and both ends are 3/16in × 33 mm strips (offcuts of the light-trap housing
sheet) on the board's edge faces, underside flush, each fixed sideways into the ply edge with #6 × 5/8in rounded-head screws
(McMaster 91070A252) at up to 150 mm. The front strip's outer two screws are 55 mm in from its ends, about 20 mm beside the
corner eye bolts' tee-nuts; on the end strips and the back lip it is 25 mm. The back lip can't sit on an edge, because it butts the hinge leaf ~38 mm in. It is a
½in × 15 mm HDPE strip (an offcut of the tray's ½in shim sheet) standing on the top, screwed up through the ply
with #8 × 1-1/4in flat heads (McMaster 90031A201) on a bead of Sikaflex-1a, which seals the joint.

### 3.2 Fold-Down Mechanism

![Chemistry Prep Shelf — Sheet 2: Section (fold-down mechanism)](assets/shelf-sheet2.png)

**Piano hinge:** a 304 SS extra-clearance continuous hinge runs the full 600 mm back edge. The pin line stands 19.4 mm off the wall (backing plate, cleat and half the knuckle), so the deployed board's front edge is <!-- BEGIN fact:shelf_front_yd_mm -->244.37<!-- END fact:shelf_front_yd_mm --> mm from the wall. The knuckle sits on the board's top back corner: the shelf leaf lies on the board's top face and screws (M6 × 16 18-8 hex) into a row of ply
tee-nuts; the wall leaf hangs DOWN from the knuckle and takes the same screws into a ¼in steel cleat tapped M6 (cleat top edge on the pin line), their tips ending inside Ø7 relief holes in the backing plate, so nothing stands behind it. The hinge is supplied **blank**: both leaves are drilled 4× at the same 150 mm pitch, so hinge, tee-nuts and cleat align, 8 screws in all: the shelf leaf
25 mm off the pin line, the wall leaf 30 mm, so that its screw heads clear the board's back edge. The wide hinge leaf puts the tee-nut row
**25 mm** in from the board edge; a 1 in-open hinge would leave only ~7 mm of ply. The pinhole wall is
corrugated, so the cleat (M8×16 bolts over two washers, tips inside the plate's wall face) and both chain anchors (M8 eye bolts) screw into **two flat 5/16in steel pieces
welded to the wall crests and tapped M8**: a plate behind the hinge and one 620 × 80 mm bar across both eye bolts, which stand over hollows, giving flat anchors with nothing loose behind the wall. The welds are 3 mm fillets on the top and bottom edges, 40 mm long on each of the two wall flats both pieces cross (measured after delivery: [Build Checkpoints §3.1](build-checkpoints.md#31-side-walls)).
The board swings between horizontal (deployed) and vertical (stowed), the hinge opening flat as it folds up; the chains slacken. Sheet 3 details the stack-up.

**Stays:** two **304 SS chains** run from M8 eye bolts 280 mm above the hinge, clear of the folded board, to an **M8 eye
bolt** (4843T13, into an M8 tee-nut) in each front corner. The bolt comes with 32 mm of thread: the front pair is cut to 18 mm, flush with the
board's underside, and the wall pair to 7 mm, so its tip stays inside the anchor bar. Deployed, they carry the front edge in tension; quick-links at the ends
set the length, and with it the level. Each stay takes about 230 mm of chain, so one 3 ft length makes both.

**Transport latch:** a small [L-handle cam latch](https://www.mcmaster.com/4955N11/) (4955N11) holds the folded board against the wall. It sits in the lower leg of a
60 mm piece of 2-1/2in steel angle welded under the chain-anchor bar, at X1,410 mm, its handle toward the room. Handle down, its cam lies 12 mm over the
board's edge, on a strip of 1.5 mm felt under the board; a quarter turn puts the cam level and the board folds past it with 3 mm to spare (Sheets 3 and 5).

![Chemistry Prep Shelf — Sheet 3: Hinge + stay + transport latch](assets/shelf-sheet3.png)

### 3.3 Load Rating

Design load **25 kg** (bottles, cylinders, roller tray, scale), carried by the **2 chain stays**
(front edge, tension) and the **piano hinge** (back edge). Computed in
[`chem_shelf_load.py`](https://github.com/alvinr/tbs/blob/main/src/generators/chem_shelf_load.py):

<!-- BEGIN chem-shelf-load -->
| Element | Demand | Capacity | SF |
|---|---|---|---|
| Board bending (18mm ply, 600 wide, 225mm span, 25kg UDL) | 7.3 N·m | 324 N·m (assumed 10 MPa) | **44** |
| Board midspan deflection | 0.02 mm (L/11930) | — | — |
| Chain stay tension (per chain, 51° from horizontal) | 83 N | 5,338 N (WLL) | **64** |
| Front-corner eyebolt (M8 collar 4843T13, 39° off its axis, 30% of in-line rating) | 83 N | 1,201 N | **14** |
| Wall eyebolt (the same, 51° off its axis, 10% of in-line rating assumed) | 83 N | 400 N | **4.8** |
| Chain-anchor bar, bending between the outer eye and the nearer wall flat (142mm) | 9 MPa | 250 MPa (yield) | **28** |
| Wall flat behind the bar's top weld, one chain pulling | 40 MPa | 250 MPa (yield, grade assumed) | **6** |
| Transport latch's angle, 300 N pulled at the folded board (assumed) | 97 MPa | 250 MPa (yield) | **2.6** |
| Weld of that angle to the bar, 3 mm fillet above and below | 56 N/mm | 611 N/mm | **11** |
| Front-corner tee-nut pull-out (M8 4-prong, 18mm ply) | 65 N | 1,300 N (assumed) | **20** |
<!-- END chem-shelf-load -->

Every element clears with a large margin; the wall eyebolts are the governing element, on a deliberately low assumption.
The chain and eyebolt capacities are McMaster ratings; the wall pair is pulled further off its axis than 45°, where we have no rating, so it is taken at a tenth. The plywood bending allowance (10 MPa) and the
tee-nut pull-out (1,300 N) are conservative assumptions: the shelf carries only a mixing load, and at
margins of 44 and 20 a capacity several times lower would still clear.

### 3.4 Leveling

Each chain sets its own front corner, so the board is leveled at install by choosing the link each
quick-link engages.

---

## 4. Transport Mode

The shelf folds UP against the pinhole wall and latches. The front-corner eye bolts stand off the board's top face, so each needs a corrugation valley behind it.

| Check | Status |
|-------|--------|
| Walkway clearance | Folded up, the board stands <!-- BEGIN fact:shelf_fold_yd_mm -->42.5<!-- END fact:shelf_fold_yd_mm --> mm off the wall (outer face) — walkway clear ✓ |
| Film-plane clearance | Folded flat — never in the swing envelope ✓ |
| Overhead clearance | Stowed top at Z1,310 (the front lip) — well below the ceiling-corner cable trunking ✓ |
| Evap stow | Evap tucks below the folded board ✓ |
| Vibration | Board latched flat against the wall; no loose span ✓ |

---

## 5. Operator Access

The operator stands on the widened walkway at the shelf midpoint, facing the wall. The surface,
935 mm above the deck, sits 21 mm above the 36in (914 mm) US kitchen-counter standard
([Bob Vila](https://www.bobvila.com/articles/standard-countertop-height/)), a
comfortable standing height for bench work, and its full depth is in reach; the tap, left of the shelf,
fills containers on the board.

Deployed, the board and its lip leave ~261 mm to the edge of the 500 mm walkway deck: room to work but not to pass. That is
acceptable because the shelf is down only while mixing.

---

## 6. Assembly Sequence

1. Cut the 18 mm ply board to 600 × 225; seal the cut edges with G/flex epoxy (about 1 fl oz, the surplus of the hinged panel's kit); screw the 3/16in HDPE edge strips to the front and both end edges (#6 × 5/8in, sideways into the ply), then the ½in back lip onto the top against the hinge leaf (#8 × 1-1/4in up through the ply, on a Sikaflex-1a bead).
2. Set the pronged tee-nuts into the ply underside — the hinge screw row along the back edge + one at each front corner.
3. Weld the 5/16in hinge-backing plate and the chain-anchor bar to the same two pinhole-wall crests with 3 mm fillets, top and bottom only, 40 mm on each crest (Sheet 5). Don't weld all round, which can burn through or warp the wall sheet; tap them M8 and drill the hinge plate's four Ø7 relief holes; bolt the ¼in hinge cleat on (M8×16 + two washers into the tapped plate).
4. Bolt on the piano hinge: wall leaf to the cleat, shelf leaf into the back-edge tee-nut row (M6 × 16 hex screws on both).
5. Cut the thread of two M8 eye bolts (4843T13) to 18 mm and of the other two to 7 mm; touch up the cut ends with zinc paint. Thread an 18 mm one into each front-corner M8 tee-nut, flush with the ply underside.
6. Screw an eye bolt, its thread cut to 7 mm, into each end of the anchor bar, 280 mm above the hinge; hang a chain (quick-links) from each wall eye to the shelf eye.
7. Deploy; choose the chain link each quick-link engages so the board sits level on a spirit level, then close the quick-links.
8. Fit the cam latch (4955N11) in the steel angle: file the hole to the latch's own shape, fit the longest of its three cams on the square, pointing the same way as the handle. Fold the shelf up, close the latch, hold the angle against the anchor bar with the cam on the board's edge and tack it. Fold the shelf down and up past the open latch, take the latch out, weld the angle (Sheet 5) and refit it. Stick 30 mm of the panel's felt tape under the board where the cam lands (Sheet 4).
9. Verify: deployed level + rigid under load; folded-up clear of the evap stow and walkway.

---

## 7. Parts List

See the **[Master Shopping List, filtered to the shelf system](master-shopping-list.md?system=shelf)** for the same parts with suppliers, current prices, and click-to-sort/filter.

*TAP-01 and BV-04 are carried in the water-system BOM; the shelf system adds only the ~1.3 m
blue-trunk extension that reaches them.*

---

## 8. Maintenance

The shelf has no consumables: the ply surface wipes clean, the hinge, chains and quick-links are
stainless (the eyebolts are plain and galvanized steel, acceptable for splash exposure), and the chain links set the level (§3.4). The deploy, stow and inspection steps are in
the [Operating Manual](operating-manual.md).

---

## 9. Source References

1. [McMaster-Carr 14835A33](https://www.mcmaster.com/14835A33/) — 304 SS extra-clearance continuous hinge, 3in open, 1½in leaf.
2. [McMaster-Carr 4955N11](https://www.mcmaster.com/4955N11/) — miniature L-handle cam latch (transport latch).
3. [Home Depot BPI6WUV2I](https://www.homedepot.com/p/302874373) — 18 mm UV-coated white plywood (work surface).
4. [Walkway System Report](walkway-report.md) — walkway deck height and the widened near-walkway section.
5. [Equipment Layout Report](equipment-layout-report.md) — optical cone clearance and pinhole-wall zones.
6. [Bob Vila — Standard Countertop Height](https://www.bobvila.com/articles/standard-countertop-height/) — 36in standard (34.5in base cabinet + 1.5in top).

---

## Appendix A. Fabrication Drawings

Shop drawings for the fabricated shelf parts: cut sizes, hole positions, tapping and tolerances.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 4 | Shelf board | 18 mm UV-coated ply cut, hinge-row and front-corner tee-nut positions, HDPE spill lip, tolerances and datums |
| 5 | Wall plates, hinge cleat, latch angle, piano hinge | 5/16in hinge-backing plate and chain-anchor bar (tapped M8), ¼in hinge cleat, the transport latch's angle, and the drilling of both leaves of the blank 14835A33 hinge |

![Chemistry Prep Shelf — Sheet 4: Board fabrication (cut + tee-nut drill)](assets/shelf-sheet4.png)

![Chemistry Prep Shelf — Sheet 5: Wall plate + anchor bar + hinge cleat + latch angle + piano hinge drilling](assets/shelf-sheet5.png)
