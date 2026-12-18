<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Release Log — The Big Shoebox Project (TBS-001)

Version history for the project. Each tagged [GitHub release](https://github.com/alvinr/tbs/releases)
has a dated section below summarizing what changed since the previous release. Versioning is
informal `MAJOR.MINOR` — this is a design + documentation repository, not shipped software.

## How releases work — the gate

Between releases, **jot every notable change under [Unreleased]** as it lands (one bullet per
change). That running list is the source we curate from. **Cutting a release is gated on this
file** — a release must not ship without a changelog entry:

1. Make sure **[Unreleased]** captures everything since the last tag.
2. Promote it: rename `## [Unreleased]` → `## [X.Y] — YYYY-MM-DD` and start a fresh empty
   **[Unreleased]** above it.
3. Commit, tag, and create the GitHub release from that section's notes.

**`bash scripts/release.sh X.Y`** automates steps 2–3 (promote → regenerate version-stamped diagrams →
commit → **publish the site + brochure** → tag → `gh release create`) and **refuses to proceed if
[Unreleased] is empty**, which is what enforces the gate. Cutting a release always deploys, so there
is no separate publish step to run afterward.

---

## [Unreleased]

- The transport-stay D-ring (McMaster 3028T31) is drawn and modeled as the bought part: a 3/8in rod bent into a D (straight leg, two sides, semicircular top; 3-5/16 × 2-11/16in) through a 2 × 15/16in weld-on clip — hinged panel Sheet 18 Detail B face view + section and the 3D rings share one centerline (`tbs_drawing.d_ring_path`). It was a squared U of boxes. Clip height and corner radius are scaled from the McMaster drawing (confirm at receipt).
- Hinged panel Sheet 17 now locates the transport-lock hardware in both directions: the D-ring heights print whole mm at the beam CL (≈Z307 / ≈Z2209, were half-2in fractions), the ring's position along the beam is dimensioned from the free-edge stile face (≈120mm), and a new Detail C gives the near-wall anchor plates at X1712 (plate CL from the door-end frame) and Z310 / Z2210, 30mm clear of the EP backboard. The anchor X was computed only inside the 3D model; it is now `LT_STAY_ANCHOR_X` in tbs_constants (the model asserts the EP clamp still governs). Detail A's D-ring is drawn closed (its straight bar).
- Every 2D drawing: short dimensions now draw their arrows OUTSIDE the witness lines (ASME Y14.5 / ISO 129) instead of two heads merging into an X, and every dimension's arrow tips now land exactly on its witness lines (they stopped 2pt short). One change in `tbs_drawing` (`draw_dim_h` / `draw_dim_v`, new `dim_arrows`) decides at draw time from the span on the page; 117 dimensions on 51 sheets switch to outside arrows, all 128 dimensioned PNGs re-render. Clashes the new arrows created were moved apart on light-trap 4/6/8, film-plane F2/F3/F9/F10, electrical 9 and IBC frame 5.
- Both interior pull handles are drawn and modeled as the McMaster 1871A65 actually is: a bent Ø½in rod with a flat 0.27in end tab each end, each tab held by 2 ¼"-20 screws into rivnuts (4 per handle, not 2). Hinged panel Sheet 5 is redrawn as a section along the jamb plus a face view of the bought part (the old view read as a fabricated bracket); hinged panel Sheets 1/3, light-trap Sheets 1/11 and the 3D handles share one profile. The screws are ¼"-20 × ¾in (McMaster 90272A540) so they reach through tab + skin into the rivnut — taken from the 100-pack already bought for the shelf hinges. Hinged panel Sheet 7's page is widened so the title block spans its labels.
- Pivot floor/roof mount plates are now ¾in (19.05mm) low-carbon steel, cut from 2× McMaster 9143K797 ¾ × 7 × 6in bar ($54.59 each, firm) — 20mm plate isn't stocked metric in the US (3D, HP Sheets 10/18, film-plane E8, report). The near-wall anchor plates stay 12mm, now S355 (EN 10025-2, stronger than A36), firm at Online Metals $312.55. The 2 × 2 × 0.120in order is firm and split by length for ordering: 4 × 240in at $304.86 + 1 × 120in at $175.53 (Metal Supermarkets).
- Inch stock is now drawn inch-first across the light-trap and hinged-panel sets (drum caps 5/16in, bearing plates ½in, axle beams and cage RHS, rim and housing angle, drum channel, handle stile, door-frame RHS): `fmt_stock` / `fmt_tube` / new `fmt_shape` print the order size with the mm in brackets. New `lint.py` gate *purchased inch stock labelled inch-first* (per-file ratchet, `check_dims.py --inch` lists every case) stops a new label printing an inch-stock constant as bare mm; 64 older cases in five other generators are baselined.
- Fixed-box bolt hardware firm (McMaster): M8×60 Class 8.8 hex 91280A550 (25-pack $12.62), washers 91455A130 (100-pack $8.80), square weld nuts 93975A740 (100-pack $18.12) and 18-8 stainless spacers 92871A847 (5 × $7.11). The spacer is 16mm OD, so the design sleeve grows from Ø14 to Ø16 (3D + Sheet 19).
- Hinged panel Sheet 18 follows the inch-stock drawing convention: the D-ring catalog sizes, 2 × 2 × 0.120in bay beam, ⅜in ring rod, 3½in pivot tube and 1⅜in crush sleeve now read inch first with the mm in brackets (no bare fractional mm); the pivot-post labels on Sheets 1, 10 and 14 match. The parts list's pivot mount plate now reads 170 × 140 × 20 with a 120 × 90 bolt pattern (it still said 200 × 140 / 140 × 90).
- Left walkway wording: only the GRATE lifts out for the panel transport swing; the 5 floor-leg cantilever brackets stay bolted down. Hinged panel Sheet 15, walkway Sheets 1/2/4 and the floor plan said "lift-out" of the whole walkway (implying the brackets came out too) and now say so explicitly; the component map no longer claims the left walkway has no brackets or floor contact.
- Film-plane rack-back hard stop: a UHMW-faced 6061 block bolted into the far end of each rail's channel stops the carriage plates at FP_Y, so racking fully back is now the repeatable focus datum (Sheet F2 Detail S, E7, 3D, BOM +$40–75 est.). X centering of the plane stays set by eye, by decision.
- The swing pivot post is now 3.500in OD × 0.250in wall welded steel tube (Metal Supermarkets, $368.23 for 96in): the same Ø89 OD, so the bushings, hub and plates are unchanged; safety factor ≈ 3.1 at the 3.6 kN·m cantilever. One 2,380mm cut, taken to the measured floor-to-ceiling height at install. The light-trap handle stile is 1.500 × 1.500 × 0.120in stainless RHS. The drum rim angle is 1 × 1 × 1/8in 6061-T6 (2× 84in lengths — a rolled 280° ring needs ~2,050mm with roller allowance). Firm Metal Supermarkets prices: rim angle 2× $56.46; door-frame sticks 288in $294.45 + 180in $212.47 (two BOM lines so the order is exact). The handle stile is one 1,874mm cut from a 76in length ($99.73 firm); the drum caps are 5/16in 6061-T651 plate ($884.76, material only), the bearing mount plates 1/2in A36 (McMaster 1388K331), the drum opening-edge channel 1/2 × 1/2 × 1/8in (McMaster 9001K428), the housing rivet ring 10 ft of 1 × 1 × 1/8in ($52.79) and the bottom axle beam 36in of 2 × 1-1/2 × 0.120in ($81.91); both drum stubs turn from one 6in length of Ø5in 1045 bar (McMaster 8924K526, $137.85). Both bearing mount discs come from one 1/2 × 10in × 3 ft steel bar (McMaster 7702N733, $208.90), and the swing-leaf frame and drum cage share one 2 × 2 × 0.120in order with a cutting plan (4 × 240in + 1 × 120in; the supplier max is 240in). Light-trap Sheet 13 lists it. Owner quotes firm the door frame + leaf top rail (2×1×0.120in, a 288in + a 180in stick) — together +$571 mid.
- The fixed door frame is now 2 × 1 × 0.120in steel RHS (the leaf top-rail tube, one order): 1in deep, so it sits X−45.4..−20; the top brush holder is set from the panel's top seal so it keeps its 10mm clearance to the closed cargo doors, and the fixed-box bolts grow to M8×60. Phase 1 construction now sets the frame out from the actual cargo-door inner face, which is not flat.
- Hinged panel: new fab sheets — Sheet 19 fixed door frame (cut list, corner welds, M10 anchor + M8 box-bolt drilling, nine 1/4"-20 brush-holder rivnuts from the existing packs) and Sheet 20 corner-zone skins (1/8in HDPE both faces, edges floating in Al U-channel, one vertical Al angle rib per skin riveted through slots for HDPE expansion; horizontal ribs dropped). Light trap Sheet 13: a cut list for every stock member.
- Light-trap cage sized to stock: posts, rails and top axle beam are 2 × 2 × 0.120in SHS (50.8 × 50.8 × 3.05mm) and the bottom axle beam 2 × 1-1/2 × 0.120in RHS (50.8 × 38.1mm), labelled in inches with mm in brackets (new `fmt_tube`); cut lengths stay in mm. The drum grows 1.1mm and operator headroom rises to 94.3mm.
- Hinged panel / light trap blueprint pass, drift fixes: the stale drop-in rail saddles are gone (the left film rails lift out onto L brackets; −$80–130), the light-trap bottom axle beam is called out as 50×40×3 RHS (it was listed as 50×50), the steel-frame member schedule cuts to whole mm (±0.5mm), and Sheet 1's center-zone note is corrected.
- The interior electrical panel's right plywood lip gets a 6mm × 120mm relief in its front edge at the BV-05 selector, so the valve handle clears it after the pinhole re-centre moved the valve 12mm; all nine affected 3D models re-sent and pushed.
- Spray-bar carriages redesigned with nothing under the beam: each wing bolts to a 304 angle cheek, and the cheek pair is through-bolted across the beam over crush tubes (positive lock; the top/bottom clamp plates, spacers and friction clamp are retired; Sheet 12 is now the cheek + crush-tube fab sheet). The beam rises 6.35mm so its top sits where the old top plate was, so the beam now clears the floor by 15.35mm, the carriage underside by 6.8mm and the jets by 24.4mm, with the walkway clearance unchanged.
- Spray bar: 40 jets at 104mm pitch (was 42 at 100mm), so the side-tap end jets clear the manifold's fold-back tails and the spray still reaches both muslin edges.
- Spray-bar jets are drawn one way everywhere: the barb enters the manifold's outboard side at 3 o'clock, the jet projects sideways and sprays straight down from about 18mm above the tray floor (3D, Sheets 1, 2, 4, 6 and the redrawn Sheet 7 nozzle section). Sheet 2 also dimensions the carriage underside (bottom clamp plate 2.65mm above the floor) beside the 9mm beam clearance.
- All engineering sheets now print on white (water system, plywood cut-sheets and support detail joined the spray bar), and the spray-bar set got a label tidy: notes boxes re-wrapped and moved off the drawings and title blocks, crowded dimensions moved or backed, and the Sheet 7 nozzle panel shows the whole beam.
- Spray-bar carriage clamp screws now drop in from above: the M5 flat heads sit countersunk in the top clamp plate and thread into a tapped bottom plate (3D, Sheets 2, 5, 6 and 12, report, BOM). Sheet 7 draws the supply hose down the arm and over the ball joint onto the feed elbow, as the 3D routes it, and the spray-bar sheets now print on white like the other blueprints.
- Film-plane M4 flat-heads split by grip: the rail-brake seat screws are M4 × 8 (McMaster 92125A188, so the tip stays inside the 6mm carriage plate) and the rack-back stop screws M4 × 10 (92125A190), both 18-8 and firm (+$11–13).
- Film-plane TR rail brake resolved: 2× DIN 2093 series C 18 × 9.2 × 0.45mm stainless disc springs in series hold the pad at 197 N at the knob's stop (171–206 N over ±0.3mm stack-up); the 304 seat, Ø22 spring cup and pressure/thrust discs are dimensioned on Sheet F3 View C with the load curve, the 3D and Section B-B match, E5 View A draws the toggle brake where the 3D has it, and the BOM gains fab lines for the X/Z carriages, J1 spacers and lift-out brackets (+$488–950 est.). The TR keeper-roller clash was checked and is not real; the missing rack-back stop and the unconstrained X centering are drawn up as options for a decision.
- Light-trap drum hubs (owner, round 2): the upper Ø240×12 mount plate gets a Ø100 centre hole so the end-retainer + its M10 head sit in it (14.65mm under the beam), and the upper ring drops to just the DIN 472 groove + a 4mm land above the bearing (45→38.65mm); the lower stub loses its flange — a plain Ø75 1045 shaft on a Ø30 spigot + 4×M8 into its end face (radial load only), the collar trimmed to end at the bearing face (38→32.65mm), 5mm running gaps kept. Cage unchanged (Z140–2234): drum caps now Z229.65 / 2118.85, drum 1,889mm, clear height 1,852→1,873mm, operator headroom 72→93mm. 3D + light-trap Sheets 1/5/6/8/10 + hinged-panel drum views + report + parts (10× M8 hub screws: 6 upper + 4 lower).
- Light-trap drum hub (owner decision): the Sheets 5–6 stack is the design — 45mm upper Al ring / 38mm lower steel collar; the stub flange shrinks Ø160→Ø116 and nests in the ring/collar bore 5mm short of the bearing (6×M8 CSK on Ø95.5, was 4×M10 on Ø120), which removes the lower flange↔bearing/collar overlap and the end-retainer buried in the upper mount plate. The cage is now the input (bottom Z140, top Z2234 — 15mm under the leaf top rail) and the drum derives from it: cap top 2100→2112.5, bottom-cap underside 217→244.5, drum 1,883→1,868mm, clear height 1,867→1,852mm, operator headroom 87→72mm; the panel floor gap (217) no longer drives the drum. 3D + light-trap Sheets 1/5/6/8/10 + hinged-panel drum views + report + parts updated.
- Hinged panel 2D↔3D drift resolved (7 owner decisions): the panel now stops at Z2300 with its bottom at Z217 (center) / Z282 (corners) on every view (HP Sheets 1/6/8/9, report §2.2); the drum header is the cage's back top rail; a real 2×2 center-zone jamb (welded to each cage back post) replaces the 120mm massing blocks in the 3D and carries the interior pull handle at Yd683; a leaf top rail joins the stiles; Sheet 3 Details B/C and Sheet 12 Detail B redrawn to the 3D (pull-out apron + door-frame top brush on the frame's exterior face, no seal lips, top brush only); the fixed left box is a closed 28×180×4mm tube; Sheet 16 lip cleat sits under the 40mm leaf (no lap); Sheet 2 perimeter EPDM 40×20 in front of the panel. Pull-out strips end at the jambs (649.2 / 449.2 wide); frame RHS 4→3 × 6m. The cargo-door frame moved 20mm out (X−40..−20, `DOOR_FRAME_X0`) so the 40×20 perimeter EPDM compresses between its face and the panel; the top brush moves with it (3D + HP Sheets 2/3/12/16). Leaf top rail is 2×1×0.120 on edge (clears the left film-rail joint in the transport swing); the fixed left box bolts to the door-frame stile through spacer sleeves across the EPDM zone; the M10 frame anchors run outward into the container steel. The door-frame top brush hangs UNDER the frame top in an 8813T426 holder (clears the closed cargo doors); the bottom door brush is retired (pull-out apron). Transport stays now hook (McMaster 3022T875 316 SS hook end) onto weld-on D-rings (3028T31) on the near bay top + bottom beams instead of the skewed stile lugs, which fouled the fixed left box in the swing; the fixed left box + ply end 6mm short of the free-edge stile (it dips ~3mm in the first degree of swing); `check_swing_sweep.py` now also tests the light trap's own fixed parts.
- Drift safeguards: (1) literal-geometry ratchet gate (per-file count of drawing calls with typed-in numbers may only go down; src/generators/ratchet_baselines.json, `lint.py --ratchet-baseline`); (2) part → views registry (dependencies.yml `part_views:`) + gate — a change to a registered 3D builder or sheet must regenerate every registered view; (3) purchased parts drawn in 3D need a modeled_const + eng-specs datasheet (gap count ratchet, gate); (4) one-sided 3D/2D change warning + `check_interference.py --offline <model>` (advisory, matches the live report on construction); (5) the one-change-every-view rule in CLAUDE.md + skill_model_consistency.md. Spray-bar Sheets 2–8 were missing from dependencies.yml.
- Hinged-panel + light-trap drawings swept onto constants (typed-in geometry 30→22% / 146→113): ~70 new HP_/LT_/APRON_/PIVOT_ constants the 3D reads too; drawn drift fixed — drum clear height + pivot post position (HP 1, 2), door frame + drum offset + real handle (HP 3), drum centre + pivot Ø (HP 4), 2in frame (HP 5, 13), sill + strike plates (HP 8, 9), thrust stack order (HP 10), hub extent (HP 14), threshold/strip/latch sizes (HP 16); shell blank 1,883 + jamb rivet line (LT 3), mount plate Ø240 + beam depths + welds (LT 5), flange 15 + rim-rivet circle (LT 6), bottom beam 50×40 (LT 8), handle stile plug/bolts (LT 1, 11), bristle 17.5 (LT 4); housing rivet-row Z constants now used. Open design questions listed in TODO.
- Spray bar (owner review): saddle bolts reversed (nyloc on the wing top); the manifold ends 10mm short of each carriage (figure-8 fold; 42 jets at 100mm, end jets still cover the muslin edges by 21/45mm); 14 UV nylon ties replace the cushion clamps; a ½×½ barbed 90° elbow joins the supply hose to the feed tee; clamp spacer blocks flush with the plate edges (screws half a block in, plates 65mm). Spray −$20.
- Spray bar (owner review, round 2): the beam-clamp plates and the carriage wings now share one footprint — 1/4 × 2-1/2in 304 bar (63.5mm, the standard width — 2-1/4in is not made) used as purchased, the wing cut to the same width, every edge flush; the beam tube now runs out to the carriages' outboard edges (4,323mm, open ends 10.5/11.5mm off the tray rims; axle pins go in head inboard) and the clamp is a recorded friction clamp (≈7.2 kN hold; screw check added to the manual's monthly maintenance); the beam is an open-ended hollow tube (end caps gone, 3D + sheets + report); the manifold drawn at its true DripDepot 3552 size Ø23.9/Ø20.8 (tie loop 179mm, manifold water 1.42 L, wet sag 11.4mm); the figure-8 end clamp no longer sits inside the beam face; new fab Sheets 13 (axle saddle flat blank, acetal wheel, axle + cotter pin) and 14 (arm tube + turned adapter), pre-camber spec on Sheet 9; cotter pins added; the arm is 639mm (one constant drives the 3D and Sheets 7/14), cut from a 4 ft stick (9056K756, the spare is a second arm) and the 3D arm now matches Sheet 14 (turned adapter, jam nut, slit tube, clamp collar — the old pinch bolt is gone); the jet holes are set by a 1/4in barb hole punch (no nozzle drawing exists). Spray +$38/+$49/+$59.
- Spray-bar carriage reconciled to Sheet 5 (the 3D and Sheets 2/10/12 had drifted): two 3/16in 6061 wings per carriage either side of the beam, each wheel up through a 24×36 slot, the Ø10×60 axle under the wing in two formed 1/2in 304 saddles (2× M6 each), wheel/axle/wing on one station 19mm from the beam end; SPRAY_CARRIAGE_* constants drive the 3D and Sheets 1/2/5/6/9/10/12; Sheet 10 is now the wing fab drawing; report §3.2–3.7. Clamp spacers 12/21 (faced); no cost change.
- Sheet layout convention: drawing on top, notes below, title block at the bottom (skill_diagram_structure.md). IBC frame Sheets 1–2 moved their notes from above the drawing to below it.
- tidy_labels.py --overflow measures a label's TEXT box only (a leader's box used to include its whole line, so any leader passing near a label read as CROWDED): 226 → 15 flags, all real overlaps; new opt-in --leader-cross flags a leader line running through another label (LEADER-X).
- Pivot hub: OD 116 → 112mm (machined; 8.5mm wall over the Ø95 bushing bore) so the moving hub keeps 10mm to the left rail stubs (was 8). The iglide JFM-9095-100 bushings are now drawn true — Ø95 × 100, pressed inside the hub, one at each end (PIVOT_HUB_Z, PIVOT_BUSH_L/OD) — they were Ø120 rings outside it; the 51118 thrust bearing at its 120 × 22mm. Bushing force pair 1.7 → 1.8 kN (bushing centers now the true sleeves). Hinged-panel Sheets 10 and 14, report §2.4.
- Left film-rail cut moved again, 2104 → 2132 (stub ~220mm): the top-left far-joint L + knob sat inside the transport-swung panel corner (the skin reaches Z2300); now everything left behind clears by ≥10mm. check_swing_sweep: a reverse test (fixed-part points swept back against the moving boxes) catches small parts buried inside a big moving solid, and the erased panel corners/seals are no longer counted as moving. Top hinge bracket lowered to Z1970 so all three sit on the hub tube, clear of the top bearing.
- Left film-rail far joint: the L bracket's lap under the removable is 28mm (L 73mm) so the transport-swung panel clears it; the far dowel is gone — one vertical M6 thumb screw up through the L into the removable's bottom flange locates and secures the far end (near-end dowels locate). 3D, Sheets E7/F1/F2/F10, parts, operating manual (1.3.27, 4.3.5, 5.5.17), film-plane report.
- Right-walkway half-lap hold-down: M5×25 flat-head down from the top, countersunk flush in the long beam's top wall, into an M5 tap in the solid arm — replaces the #14 TEK from below, which gripped only the beam's top wall (the half-lap notch removes the tube's bottom wall) and poked into the grating. IBC frame Sheet 5 (View A, plan, corrected detail), walkway 3D, parts (McMaster 93395A313, $9.73/25).
- Hinged-panel pivot corner fixed: the 3 hinge brackets ran 57mm into the fixed pivot post in 3D. They now run from the leaf's pivot-edge stile to the Ø116 hub tube (67mm on the pivot line, the hub end saddle-cut, 70mm tall at Z300/1180/2000); the stile moved flush with the door plane (X0–50) so the far bay-wall beams butt it full-face, and stops at the leaf bottom (Z282) clear of the walkway foot plates. Single-sourced (HP_STILE_*, HP_HINGE_BRKT_*, PIVOT_HUB_OD, PANEL_Z_TOP); 3D + hinged-panel Sheets 10 and 14 (true-shape plan detail).
- Left film-rail cut moved 2090 → 2104 (LEFT_CUT_YD, now in tbs_constants): the transport-swung far bay-wall bottom beam clipped the stub end by 1.7mm; now ≥10mm through the whole swing. Far-joint L bracket upright trimmed to 40mm. check_swing_sweep now tests the stubs across the full width (it skipped every BL/TL part and looked only near the pinhole wall). Film-plane Sheets F2, F10, E7.
- Label tidy (first pass on the CROWDED flags): hinged-panel Sheets 1/2/3/10/16, light-trap 4/10, IBC frame 2/4/6, walkway 3. IBC frame Sheet 7 regenerated for the 143mm ribbon braces.
- Light-trap drum shell → cap joint: the rim angle sits UNDER each cap (flat leg riveted into the cap, lip toward the interior) and the shell ends flush with the cap face, so nothing stands proud of the drum ends; Sheets 4 and 10 drew the lip and shell 25mm above the cap, and the 3D lip had no flat leg.
- Spray-bar beam clamp resolved (Sheet 12 conflicts): SPRAY_CLAMP_* constants drive the 3D and Sheets 2/5/6/9/10/12; ¼in plates, 4× M5×50 flat-heads per carriage up into a tapped top plate (a top nut fouled the walkway steel at the far end of travel), spacers split round the carriage-plate wing from ½in-square 6061 bar, holes ±26, csk Ø11; §3.6 stack-up and tables rewritten. +$13–26.
- Light-trap housing: a rolled 1×1×1/8in A36 angle ring (4 segments, R395, welded to the axle beams) behind the skin so every housing rivet lands on steel — between the axle beams they gripped nothing. 3D, Sheets 2/8/9/10, hinged-panel report, construction steps, weight (+3 kg). +$85–195.
- check_film_plane_motion.py sweeps the plane centred on its rails by default (`--depth mid`), the pose the rail-depth combined limit is defined at; `--depth park` keeps the racked-back check.
- Hinged-panel Sheet 3 (drum elevation) drawn from the constants: caps at their true heights, 1,867mm clear walking height and 87mm operator headroom (it showed ~230mm); the negative interior-overhang dim dropped. Film-plane Sheet F1 slimmed to a corner build sequence + the fastener schedule (the exploded stack, sheet index and bought-parts list duplicated Appendix A and the master shopping list); F7 note 1 no longer describes the retired U-joint stub. IBC CJ end-plate holes Ø13 → Ø13.5 (M12_CLR_D). The 2,174.5mm tray halves read as REF.
- Under-walkway pipe ribbon: no clips — the four lines rest on the welded braces and the grating caps them (the 20-pack of cushioned clips dropped, −$10). The braces are cut 143mm, centered in the 143.4mm gap between the right-walkway bearers (RIBBON_SUP_L; IBC cut list, Plate 9, walkway sections).
- Light-trap panel-side stay lug: 10mm A36 (was 12mm, which with its two spacer washers didn't fit the 23.8mm jaw), 80 × 60mm with the Ø17 hole 38mm from the tip (meets AISC §D5.2; the 25mm edge didn't), turned 28° about the stile so it lies in the stay line in the transport pose (LT_STAY_LUG_SKEW; the 3D asserts the stay is within 1°). Pin bearing 71 kN, SF 48. Hingepanel Sheet 18 Detail B edge view shows the skew; report §5.2 states the load basis: the two stays share the 2.5 kN·m (0.74 kN each), the checks put the whole 1.5 kN on one.
- Electrical: the E-stop parallel link rises straight off its terminal to just under the Fan A EP drop's foot (EP_H_HI − 20), then steps out to Yd34 in front of it, clearing the drop it passed 5mm through without crossing the Cct E AC riser 16mm to +X (interference report: pipes through an electrical part 1 → 0). All 9 stale models re-sent (resend_models.py, SketchUp 2027); the film-plane motion check passes centred on the rails.
- Light-trap wall-anchor stay eye designed: a 3/8in 304 stainless eye (80 × 52mm, R26 D-end, Ø17 pin hole 48mm off the plate) welded edge-on to the inside anchor plate, lying horizontal so the turnbuckle jaw pin is vertical. Pin bearing governs at 56 kN to AISC 360-16 §D5/§J7, SF 37 on the 1.5 kN transport stay load. New constants LT_STAY_EYE_*, hingepanel Sheet 18 Detail D, report §5.2 sizing, parts line `sp-stay-eye` (+$35–55). The 3D anchor bolts are now hex-head-outside / nut-inside bolts.
- Film-plane rod-end joint 25 → 26mm in from the frame corner (FP_UJ_INSET), so the 2in clevis U base sits 0.6mm inside the corner gusset's heel instead of overhanging it 0.4mm. Gusset Sheet F7 now dimensions the J5 edge row (25mm) and the clevis-screw row (26mm) separately; the hanger plate is 150mm (Sheet F6; strips cut from the 6in plate); the pose tables have been regenerated.
- Light trap: housing rivet pitch single-sourced (LT_HOUSING_RIVET_PITCH 150 → 12 per edge, 24 total); drum clear height corrected to 1,867mm between the cap inner faces (87mm over a 1,780mm operator, not 103) as facts; label tidy on light-trap Sheets 1/4/5/10/11. Spray-bar Sheet 12 (beam clamp plates + spacer blocks). check_film_plane_motion uses true rod-end shapes. Muslin-mount counts/lengths are facts.
- Film-plane carriage plate 185 → 173mm tall (J1 spacer trim 14 → 2 so the cross-slide stack doesn't move): its bottom now clears the left lift-out walkway grating by 2mm over the whole focus travel (it cut 10mm in); the J1 M8s moved up to 18/40/74mm on the spacer so the lowest sits 20mm from the plate edge (its Ø18 countersink rim 11mm clear). Found by a new check_interference pass that sweeps the film-plane carriage parts over the focus travel against the walkway.
- Automated SketchUp re-send: `src/models/resend_models.py` opens each stale model, re-sends it, runs its checks, saves, pushes to Sketchfab and refreshes its manifest hash, then closes it — the one scripted .skp writer (lint gate widened to all of src/). Built on a 2026-12-14 PoC of the SketchUp 26 macOS document API (focus needs SketchUp frontmost; open_file with no active doc crashes; export only from the active doc).
- BR combined corner plate: the walkway-beam cleat's upstand is 25mm (was the 1in beam depth), so the cleat is a whole 37mm; F11 locates it from the walkway arm top by one beam depth, beam drawn phantom. F4–F7/F9 gained the missing hole/overall dims; F5 now draws and locates both lock taps (whole-mm FP_XLOCK_FROM_FILM / FP_ZLOCK_Y) and a Z-carriage View D.
- Film-plane corner clevis U: legs cut to 48mm with an R12 end about the bolt hole (sides blended tangent), so the leg tips clear the X-carriage hanger by 12mm over the whole tilt × swing envelope (was 5mm at tilt −40° / swing −17°); FP_CLEVIS_LEG_H + clevis_leg_profile() shared by the 3D and Sheet F12. Missing overall dims added on F6/F9/F11/F12; F10 stock labels carry mm.
- Film-plane carriage: X carriage moved 2mm toward the film so the wall under the gib is 3.6mm (was 1.6; frame clearance still 30mm worst case); hanger 149mm. Skate axle rows now come from the constants in the 3D — 38mm apart, keeper row 24mm from the plate top (keeper 2.4mm clear of the top flange, still captive), rollers at their true OD; J1 spacer trimmed to hold its height; BL/BR brake ledge pinned 13mm above the flange so the spindle tip still lifts.
- Fractional-mm cleanup across the design (audit of 465 printed fractional values): fabricated sizes and positions rounded AT THE SOURCE — film plane (hanger 45, carriages 46/54, gusset 100/150/25, axles 44/40, magnet strip 50, BR corner plate 201×271, clevis bolt 36; F5 hidden M5 taps, closed chains; F2 rail heights, F3 keeper axle), IBC (feet 150×100, bolt row 25mm in, front feet +11, sub-plate 619×270, hangers 60×205 / 169 pitch, rails 168/399), walkway/spray/tray (even 4,288mm spray span, 2× 2,195mm tray panels with a 41mm lap, arms dimensioned from the top Z115, Fan B 416, louvre 197×159), panel/electrical (EP switches on a 95mm pitch, MC4 whole mm, routed valve windows whole mm, latch stand-off 13). Purchased stock is labelled by its inch size. Every drawing label goes through shared formatters (tbs_drawing.fmt_mm / fmt_dia / fmt_stock), and a new lint gate (check_dims.py) fails any staged generator that prints a length to more than one decimal. Magnet strip order corrected to 4 ft.
- IBC 3D fixes: wall-end L-cleat starts at the inside plate (66mm, no overlap); ribbon cross-beams butt between the long beams (143.4mm) with the pipes resting on them; front retaining bar drawn at its 50mm spec. Cut list, plate schedule and frame sheets follow. Frame weight now computed from the cut list (~137 kg, was ~123) and injected wherever it appears — the weight analysis and transport totals move by +14 kg. 1×1×3/16 angle re-quoted as 192in + 60in (Metal Supermarkets 240in max), $146.96.
- Drift guards: the IBC frame cut list now comes from the same constants as the 3D frame and is checked against the model built in-process (upright 2,260mm; 16 L-cleats; sub-plate, side-panel brackets, ribbon cross-beams + Plate Schedule Sheet 3 blueprints); the IBC load figures (walkway-arm reach 344mm from the constants) are injected report blocks; the four pump-run support boards come from one list shared by the 3D, both support sheets, the plywood cut sheet and a BOM check; quoted part prices in prose use a new inline registry quote (`parts:cost:`) — the electrical report's six raw $ figures had drifted. All are lint commit gates.
- System reports restructured to the film-plane template (body = what/why with explanatory sheets inline; Appendix A = every fabrication drawing): hinged panel, IBC stacking, processing tray, walkway, ventilation, electrical, plumbing, chemistry shelf, pinhole disc holder. Mixed sheets split into new fab sheets — walkway Sheet 11, IBC frame Sheet 7, hinged panel Sheet 18, disc holder Sheet 5. Stale content fixed across those reports and their sheet labels (verified against constants, parts.py and the 3D builders).
- Film Plane Mechanism report restructured as the template for the system reports: the body is the what and why, with each explanatory sheet (E1–E8, E10) beside its prose; every shop drawing (F1–F12) moves to a new Appendix A with a sheet index. Rail mounting, wall seats, the left-rail lift-out and transport are gathered in §4.3. Stale universal-joint wording (spin bushings, U-joint boots, the 45° rating) replaced with the rod end.
- Transport stowage for the removable left rails: both sections lie flat on the far walkway grating (X760–2842, under the film frame's bottom edge) and are held by two 3891T13 bungees across both (manual 4.3.6–7 / 5.5.19–20 / 1.3.26; bungees on the BOM). 'Cam clamp' wording retired everywhere — the rail brakes are 5128A63 toggles at BL + BR and a star knob at TR.
- Left film rails (TL + BL) now lift out with no tools, the same way at both ends: the rail drops onto 2 Ø8 dowels and an M6 × 10 thumb screw (96016A501, Ø38 knob) ties it into an M6 thread tapped straight into the rail — near end from the cargo-door side into the web, far end up through the L bracket's bottom leg into the bottom flange (you can see it line up). Every thumb-screw hole edge is ≥20mm from a free plate edge. Manual: the rails now come out before the left walkway (and go back after it), so the TL screws are reached from a step stool on the walkway deck. Near end: the screw passes a new 6mm A36 triangular side gusset (100 × 70mm) welded to the saddle seat and its upstand. Far end: a 304 L bracket (8993K69) bolted under the stub. The top joint bridges are gone — they blocked the BL rail brake crossing the joint. Manual 1.3.25–27, 4.3.4–6, 5.5.17–19 rewritten. Sheets E7, F1, F2 (removable end details N + F), F9 (View D: left seat with dowels + side gusset) and F10 (L bracket replaces the bridges) redrawn. Sheet E5 View A now draws the BL/BR rail brake as the 5128A63 toggle clamp (side view, to its datasheet) instead of a cam lever.
- Film-plane frame resized for ≥10mm worst-case corner clearance at every tilt/swing pose (both take-up modes): side band 56 → 62mm, frame top and bottom each 12mm in, purple-bar gap 62 → 65mm; the whole moving corner follows the frame edge (skates, green bars, rails and walkway stay). Image 4146 × 1957 → **4134 × 1933mm** (7.99 m², 86 sq ft, 78 magnets); centre and pinhole unchanged; max tilt at full swing 6.5° → 7°. The worst margins were 1.2mm (frame bottom to the walkway cantilever plates) and 5.8mm (frame side to the green bar). M6 set-screw end stops on every way (green: rest end — the plane rests on it with the Z levers off — and free end; purple: free end); green bars 510 → 530mm, purple 375 → 390mm.
- BR combined corner plate (F11, walkway model): the walkway beam seat and upstand are one L cleat, 55mm deep with bottoms aligned (was a 40mm upstand set beside a 55mm shelf, meeting only along an edge). Film-plane 3D: rod-end boot drawn as a sphere; rod-end bolt with its hex head and locknut.
- J1 spacer is now plain ¾ × 1in 6061 (8975K14, no milling) centred on the green bar, narrower than the Z-carriage lips; J1 = 3× M8 in one column between the bar screws (carriage-plate holes re-laid on F3). The Z-lock stud sits 11mm off the bar centreline so it never clamps on the countersunk bar-screw heads. Film-plane −$31.
- Film-plane rail brakes: one clamp per braked corner (9 → 3). TR has only 50mm to the ceiling — a toggle can't open there and no lever fits — so it is a DIN 6336 star knob (2907T56) on a 6mm tapped ledge, turned down to a stop, with disc springs holding the pad at ≈200 N (protects the acetal keeper roller). BL/BR keep the 5128A63 toggle. The 3D clamping levers now match the 6267T43 drawing (handle rises to 35mm).
- Film-plane corners: the Z carriage is now a C — 3mm lips hook behind the green bar's edges so it can't lift off (the lock lever clamps against them); the J1 spacer is milled to a 27.1mm tongue so the lips pass. The rod-end shank goes through a Ø13 clearance hole in the hanger, clamped by a jam nut each side with Loctite 243 (depth adjustable 1.6mm in / 14mm out per corner) — no ½-20 tapping in stainless. Countersunk screws in the 3D show a hex socket; new compact "Corner mechanisms" scene.
- Film-plane rail brake (5128A63) modelled to its drawing and turned to run along the rail on a 304 seat angle off the carriage plate's outboard face (ledge 10mm over the top flange), with a lengthened M4 spindle reaching the flange; the handle now clears the green Z bar. Bottom Z-lock levers moved to the top of the Z carriage (free swing ≈ 200°, was ≈ 143° against the walkway grating); levers drawn as one moulded piece. New "Corner mechanisms" scene (rails on their own tag). Section A-A/B-B redrawn; seat angle, spindle rod and seat screws added (SKUs pending).
- Film-plane corner joint: the Belden U-joint, its two 17-4PH stubs, spin bushing and collar are replaced at all four corners by a super-swivel rod end (McMaster 6960T25, ½-20, 65° swivel, 16,200 lb static) in a 2435N203 boot. The ½in bolt through the ball lies on the tilt axis (tilt turns freely); the ball tips ±32.5° for swing (28.0° max used). The ball sits in a clevis U cut from 2×2×0.18in 304 tube (89825K87), bolted to the gusset with 2× M6 flat-heads; the shank threads into the now-tapped hanger. New Sheet F12 (clevis U); E5 Diagram B, E6, F1, F6, F7 and the E10 joint check (rating SF, bolt double shear) redrawn. Distortion renders unchanged — the rails, not the joint, limit the pose. Film-plane cost down ≈ $850.
- Film-plane load case (E10) follows the C2 locks: only the bottom Z levers hold Z, so each BOTTOM corner carries W/2 (≈277 N) and the top corners none. The moving mass is now 56.4 kg (real frame size, wet muslin + corner gussets added, phantom carriage blocks removed). X-bar bending SF ≈ 4.6 (2.3 at 2×). New C4 J2 weld check; J2 fillet 4 → 6mm (SF 5.3, 2.7 at 2×).
- Film-plane parts sourced from McMaster (firm SKUs): 6267T43 lock levers, 1272T41 axle rod, 93395A354 / 92125A242 / 92125A280 / 92125A186 flat-heads, 90154A238 circlips, 98690A115 washers, 1808T19 spacer tube, 8992K545 bridge bar (bridges now 12.7mm), 8954K411 gib stock, 4196A14 pad stock, 9755N13 17-4PH H1025 stub rod (stub yield 725 → 1000 MPa), 8983K222 hanger plate, 94674A603 ACM nuts. J1 redefined: a 56mm-wide 6061 spacer (same part at every corner) with 4× M8×12 flat-heads from the carriage plate and 3× M6×12 flat-heads from the Z bar, all flush; the X bar is plain (J2-welded end). E5 Section B-B redrawn to the web-vertical top rail; F4 adds the J1 spacer (148mm — four from one 24in 6061 bar, 8975K624). Spin bushing 2705T55 (moisture-resistant acetal, ⅝in flange).
- Film-plane follow-ups: every seated rail end (BR, TR, left removables' near ends) screws down to its seat with 2× M8 flat-head, countersunk flush — the DIN 464 thumb screws and hex fixing bolts are retired (manual 1.3.25–26, 4.3.4–5, 5.5.17–18). ACM fixes with M4×6 flat-heads from the image side into flush press-fit nuts (94674A603) in the frame leg — the drilling screws broke through the image face. Lock levers drawn red with a turn arrow (as the ball valves). F4 is parts-only (bars, gib, pads); E5/E6 draw the U-channel and frame angle as single formed sections; F10 hole centerlines; ceiling slab dropped from the film-plane model.
- Film-plane corner rework: locks reduced to six for the rigid plane — rail brakes at BL, BR + TR and three M6 clamping levers at the bottom (X at BL, Z at BL + BR); the thumb screws and twist locks are retired (a finger-tight thumb screw could not hold the plane's weight by friction; a lever gives SF ~3). Skate axles are tapped Ø10 304 shafts held by an M6 flat-head flush in the carriage plate, with spacer, washer and DIN 471 circlip (clevis pins + saddle straps retired). Left-rail bridges are 304 bolted with flush flat-heads (steel can't be welded to the 6061 rail). The BR rail end flange is dropped: the rail screws down to its combined-plate seat. 3D, F1/F2/F3/F5/F6/F10/F11, E-sheets, parts, costing and operating manual 1.9 updated.
- Film-plane fabrication pack is part-only and monochrome: F2 is the rail cut list (BR 2318, TR 2346, left removable 2082 ×2, left stub 260 ×2 with its Ø10.4 pin hole); F3 View A is the formed axle-saddle strap; F9 redrawn from the 3D saddle (back-plate 150×243 with the 100mm M12 square, seat + upstand + gusset, exterior plate). New Sheet F11: the BR combined corner plate (film rail + walkway right beam). F8 draws the 90599A716 flanged hex-washer-head screw. `FP_RAIL_END_FLANGE_T` single-sources the 12mm rail end flanges.
- Film-plane cross-slides read as sliding parts: the X carriage has a real through-slot (bar + a UHMW pad each face + the brass-tipped gib) and the Z carriage an open U with its UHMW pad, so the ways pass through with running clearance instead of being buried in solid blocks.
- Film-plane lock thumb screws modeled from the 99607A293 datasheet: knurled Ø14.5 head, necked collar flaring to the Ø12 foot.
- Film-plane drawings: fabrication dimensions now live only on the F sheets. E5 points to F3 for the carriage plate; E7/E8 drop the flange dimensions (F10 holds them); E4 drops its hardware list. F1 becomes the fabrication-pack cover, with a 10-part exploded stack, a sheet index and the bought-parts list. E10 computes the way take-up (444 / 291mm) from the rail-depth pose sweep (`film_plane_poses.max_take_up`).
- Film-plane Sheet E5 Diagram B is now "how the corner pivots": the swing pin, the tilt pin and the input stub spinning in its bushing for twist, beside the generated rail-depth limit table. Its note no longer says the U-joint locks twist.
- Film-plane J2 designed: the purple X way is TIG-welded to the Z carriage (4mm fillet all round; weld safety factor 7). The carriage is too narrow for bolts and a lap tongue would block the X carriage, so the 16 J2 M8 bolts are dropped. Sheet F5 draws it; the F1 fastener schedule adds J2, the hanger M5 screws and the X/Z/twist locks.
- Film-plane combined tilt + swing limit published — set by rail depth: 40° tilt allows up to 17° swing, 28° swing up to 6.5° tilt (table in the film-plane report). The input stubs spin so the plane can twist in its own plane. The 3D whole-plane demos show three positions, plus a new tilt + swing demo with every joint staying connected; the distortion renders use the real image size and add a combined render.
- Film-plane corner rebuilt so the plane can tilt and swing at full range together: the green Z and purple X ways now sit outside the frame's sweep (frame 4186 × 1997mm, ways 510 / 375mm), the U-joint bends in the click demos, and Sheet 9 is drawn from the 3D corner.
- Film-plane muslin inset cut from 70mm to 20mm (the muslin is face-mounted, so only the magnet and knob clearance to the frame upstand limits it): the image, chemistry, field of view and magnet count follow (final size set by the corner-clearance resize).
- Film-plane U-joint stubs are 17-4PH H1150 (stub bending safety factor 3.6 at 2× dynamic load; new check on Sheet E10), and each corner has X, Z and twist locks: M6 knurled thumb screws (operating manual 1.9.2 / 1.9.5).
- Parts by zone: every part tagged pinhole-wall · left · right · far-walkway · center · whole-container; the master shopping list gains a Zones column and a cost-by-zone table, and `parts.py --zone <zone>` prints one area's buy list. Whole-pack pricing audit (+$110: single-system packs now costed whole). Renogy 50in tilt mount confirmed for the RSP200DC (check frame holes on the real parts); solar stowage kit firmed (foam sheets, rubber chocks, cam straps, ~$71).
- Shared fastener packs costed as whole packs bought across systems, each system carrying its share by quantity (M12 nuts/washers/bolts, M6, TEK screws, foot bolts, M8 washers: +$99 low); IBC anti-slip mat → one Home Depot MATT1006 stall mat cut into runner strips; candidate SKUs recorded for 31 tool/safety/door/paint/clip rows.
- Personnel-door parts removed (hinges, lockset, pull handle, weatherseal, −$84/−$130): there is no personnel door in the design — access is through the light-trap drum opening in the hinged panel.
- BOM reconcile: stragglers removed — Anderson Powerpole kit, 10 exterior DT kits, the pump Powerpoles, the DC cooler power cable, the vague light-sealing lot; the drum-skin rim rivets → 97525A435 from the housing pack; the ½in PVC Blue supply trunk (5.5m) now costed (was labeled HDPE and bought nowhere) and the ¾in TAP-01 branch re-counted to 1 stick; NEMA shore inlet corrected to a male 5-15P; Circuit-C pump distribution = 2 buses (+/−); LED connectors on Circuits F + D. −$255/−$276. Electrical report + manual connector wording follow.
- PV array run → 2× Renogy 40 ft 10 AWG black cables (RNG-EXTCB-40FT-10-US) cut into the 6 separate string runs, + MC4 connector pack + MC4 crimp tool (the 11 ft pair it replaces was 2 pairs short); + ends marked red. Overview scenes: every grouped scene hides the container walls + floor, and all 8 scenes share one camera framed on the container (not the inflated model bounds). Walkway transition bearing plates kept (the 'retired' note in the blueprint spec was wrong).
- Overview Film Plane scene: a dashed image-cone outline (pinhole → the Ø4997mm circle that circumscribes the film) on its own Image Cone tag, labeled; hidden in every other scene. The rectangular optical pyramid stays as the captured field.
- Near walkway width transition restored to the design intent: the fixed near deck is three grate panels (standard · 500mm widened · standard) butted on the two end widened brackets (X1265 / X3093), each joint on a 40×500×5mm transition bearing plate welded to the arm (arm set down 5mm so the deck stays level). The widened band now spans X1265–3093 (was X1165–3193 with 100mm unsupported overhangs at each step). Plates modeled in 3D; walkway Sheets 8/9, GRP cut plan, floorplan, shelf and pinhole-wall drawings follow the constants; walkway drawings' bracket stations now match the 3D exactly.
- New `check_film_plane_motion.py`: steps the film plane through tilt ±40° × swing ±28° about each corner's U-joint (worst-case and centred slide take-up) and tests every rotating/static part pair — the static clash audit only checked the parked pose. It shows the current corner (slide bars behind the frame since the 2026-10-21 rebuild) cannot tilt or swing; corner redesign opened in TODO.
- Film-plane depth rails drawn to the Grainger 795M51 catalog profile: 0.2in (5.08mm) legs but a 0.13in (3.30mm) base — FP_RAIL_WEB_T splits the web from the flange thickness in the 3D corner rails and Sheet 13's section note.
- EP busbars drawn at the true Blue Sea 154.94 × 31.75mm (3D + Sheet 5): the A·D·B·F ceiling ribbon now jogs +X under the (−) bar and rises clear of the bars' +X end (no crossings), the (+) → 5026 jumper drops on the stud's X, and Sheet 5's 60A charge fuse moves to where the 3D model has it.
- Shore charger: its 20A fuse moves into the Blue Sea 5026's spare slot 10 (red factory lead on that slot's output screw, black on a negative-bus screw, #8 rings) — the Waytek 46047 in-line holder and its splices are gone.
- Shore-charger leads modeled (electrical, overview, construction, Sheet 5): red out of the charger's top end, up into the 5026's slot-10 output screw; black up behind the main feed onto a negative-bus screw. 0 interferences / crossings.
- EP column widened 340 → 400mm for working room (right lip now X2229; BV-05's handle swing at X2252 is the limit, the transport stay at X1787 blocks the left). The inverter, battery − lane, interior E-stop, Cct-E sub-plate and the relay block follow the right lip, so the stack↔inverter cable gap opens from 9 to 69mm; the backboard blank grows to 425 × 1,425mm (still on ply Sheet E). Sheet 5 and the wall/floor plan drawings follow.
- EP fascia switches re-laid out functionally: one row at chest height in start-up order, left to right facing the board — 1 main disconnect · 2 PV disconnect · 3 Cct-E (cooler) disconnect · 4 master pump switch (shut down 4 → 1) — with the interior E-stop alone below. The fascia extends 150mm down (Z850) and carries switches only; the Cct-E 40A 5005 fuse stands on the backboard in the open slot below it (replaceable from the front) and its ply sub-plate is gone. Every lead behind the fascia re-routed (main feed 2/0 under the row on the existing −X busbar stud, PV array lead down the right edge, C1/C2 crossing under the IP65 box); 0 interferences / crossings. Operating Manual §1.5 rewritten as the 1 → 4 start-up (adds the main + PV disconnects, drops the stale connect-the-controller steps); §5.2 / §5.5 shut down 4 → 1.
- Master pump switch → Blue Sea 6010 m-Series dual-circuit ON/OFF (Powerwerx 6010-BSS, $46.09): the same body + red knob as the main, PV and Cct-E disconnects, so the fascia row is four matching switches; C1 + C2 on one knob (no combine position). Replaces the McMaster 8002K77 toggle + 6515N11 box (−$5). The row is centered between the lips. Electrical model scenes now open from inside the container, facing the board.
- Water model's ghosted EP now draws the whole interior panel from em.ep_interior() + the PV disconnect (it had only power_core + battery, so the PV and Cct-E disconnects and the Cct-E fuse were missing).
- EP shelf-side lip (the −X side, beside the chem prep shelf) deepened 100 → 225mm, the shelf's own depth, full height: a splash wall between the shelf chemistry and the DC gear. The EP's side lips, fascia, MPPT cross-member and battery shelf are now on the plywood cut sheets (Sheet E, 55% used, 20 cuts) and in the parts list, sized from the electrical model.
- Electrical Sheet 5 now drawn as seen from inside, facing the board (the switch row reads 1 → 4 left to right like the panel); callouts moved to the right of the panel, the 2/0 feeds + C1/C2 lines drawn from the same route functions as the 3D model.
- Every EP part labeled in the 3D models (shore charger, IP65 box, Cct-E 6006 + 5005, copper link bar, cable riser added; the MRBF label re-pointed after a rename; fuse-block label generated from the slot map), laid out in two columns clear of each other. The label check now also accepts ghosted parts as targets.
- Spray-arm joint → igus igubal GFSM-10-AG-ES flange ball joint ($26.91): 38mm square flange on the beam top (4× #10 on a 26mm square), igumid G housing + stainless M10 stud, 40° pivot; arm adapter + jam nut → M10; spray-bar model, Sheet 2 and §3.12 follow (rated only 70/140 N in stud tension — ease the bar). Parts: spray-manifold clips firmed to Ancor 403892 (+$18) and grating hold-down clips to Fibergrate 710200 Type M2 via US Plastic 49307 (30 × $11.27, +$308); spec sheets linked or marked "no sheet published" for ~30 parts. The cost-breakdown detail tables now take their row labels from the cost model — the film, water, light-lock, swing-pivot and walkway tables had prices shifted against the wrong rows.
- Brown tap → P-05 suction loop lowered Z1300 → Z1250 (still in the P-04/P-05 gap) so it no longer runs in the S-05 switch-cable lane — the last pipe-on-pipe crossing is gone.
- Cct E (inverter, 40A) moved off the 5026 (30A/circuit max) onto its own branch: (+) busbar → Blue Sea 5005 40A ANL → Blue Sea 6006 disconnect → inverter, on an 18mm ply sub-plate at the EP's right edge (battens clear the AC line + E-stop trip line), − lead straight from the (−) busbar; 8 AWG throughout (McMaster 6948K892/K891), 8 AWG nylon ring terminals 7113K444/K443/K442 (10 AWG 7113K462/K208 retired); 5026 now 6 circuits. Sheets 1/5/7, electrical + ventilation reports and the manual's Circuit-E disconnect steps follow.
- Cct-E inverter DC feed going to 8 AWG (Victron recommends 6 mm² for ≤1.5 m); 8 AWG battery wire (McMaster 6948K89, 10 ft red + 10 ft black) and 8 AWG ferrules (McMaster 7950K143) registered for the inverter's screw-clamp DC terminals.
- 2/0 runs drawn at their true 0.61in OD (CABLE_2_0_R, from the 6948K851/K831 sheets; was a 22mm stand-in).
- 2/0 battery cabling: bulk McMaster SAE J1127 battery wire (6948K851 red + 6948K831 black, 10 ft each, cut + crimped to the model's run lengths) with McMaster 2/0 lugs — 2× 6926K325 5/16in (battery posts), 4× 6926K56 3/8in (contactor in, MRBF out, main disconnect); the 43mm contactor → MRBF hop is a copper link bar cut from McMaster 8964K5 C110 1/8 × 3/4in bar ($7.44 / 1/2 ft) — replacing the pre-lugged Amazon B0B3HD7CWP lot.
- The Cct-E inverter and its DC feed + AC line now appear in the overview's Electrical group (it was hidden with the Evap Cooler tag in the Electrical Systems scene) and in construction step 4.2 (it was never built there).
- 5026 fuse block nudged 12mm toward the IP65 box center; C2 and E swap bottom-row slots (C1/C2 side by side, both straight down onto the master switch); the Cct E feed leaves through the box floor and drops right of the PV+ riser, clear of the contactor. D/F relays wired up into / out of the block's underside. The main feed runs under the box and comes straight up through its floor.
- The 2/0 main feed (main disconnect → (+) busbar) now rises up the IP65 box's −X end onto the busbar's −X stud, clear of the fuse block face; the charge line moves to the +X stud (stacked on the 5026 jumper), coming over the box top from the 5005's top stud.
- D/F lighting relay block moved out of the IP65 box onto the MPPT cross-member beside the MPPT; its 87 outputs join the wall trunk at the box-top jog. The 60A MPPT charge fuse (Blue Sea 5005, true size) now stands on the IP65 back plate where the relays were — it no longer floats in front of the busbars. The battery 2/0 cables now rise in front of the inverter (the stack↔inverter gap is 9mm) and the inverter AC line rises just +X of the contactor.
- Inverter modeled at the Victron Phoenix 12/375 GFCI size (PIN123750510 drawing: 181.3 × 259.9 × 84.4mm), flush with the EP right lip, 9mm from the battery stack; Blue Sea 5026 #10-32 bus-stud lugs registered (McMaster 6926K309 4 AWG, 6926K306 6 AWG).
- Blue Sea 5005 ANL stud-end lugs registered (5/16in): McMaster 7113K208 nylon/brass-sleeve 10 AWG ring terminals (25-pack $13.81, inverter fuse) and 2× 6926K307 6 AWG compression lugs ($3.57, MPPT charge fuse).
- 3/8in 10 AWG ring terminals registered for the Blue Sea 6006 M10 studs (inverter and PV disconnects): McMaster 7113K464 nylon/brass-sleeve, 25-pack $16.25.
- 1/4in 10 AWG ring terminals registered for the inverter − lead on the (−) busbar stud: McMaster 7113K462 nylon/brass-sleeve, 25-pack $14.33.
- #8 ring terminals registered for the 5026 fuse-block outputs/returns and busbar screws: McMaster 7113K459 nylon/brass-sleeve 12–10 AWG, 25-pack $13.54.
- DC busbars registered: Blue Sea 2303 4-stud (−) bar + 2715 cover and 2301 (+) bar (Waytek), with McMaster 1/4in-stud compression lugs for every busbar-end run (2/0 6926K324, 6 AWG 6926K75, 4 AWG 6926K51); +$86.
- Equipotential bond is a made-up cable: ~1.5m of the spare 4 AWG green/yellow ground wire with a crimped 4 AWG ring lug each end, one on the battery-negative busbar, one on a #14 TEK into bare container steel. Replaces the Panduit 21WJ56 kit (factory lug one end only); −$92.
- Spray-bar beam clamp plates cut from 1 ft of 1/4 × 1-1/2in 304 bar (McMaster 8992K581, $17.97): the bar width is the drawn 38.1mm plate width, so the four plates are square cross-cuts with no rip; −$17.
- McMaster part numbers are the exact variant ordered (length/size), not the catalog family: 7767T236, 7767T761, 8992K797, 8992K317, 8497K273, 8576K232, 6775T373, 74405T126, 14835A33 — in the parts registry, the shopping list and the drawing callouts.
- Spray arm tube is McMaster 9056K754 (2 ft variant of 9056K75) (1in × 0.065in wall 6061-T6, Ø22.1 bore, a 2 ft length at $22.58) instead of the 1/8in-wall 9056K36 whose Ø19 bore could not pass the spigot; the turned adapter spigot is Ø22; the wet-location toggles link the 8002K43 family sheet.
- **Fan louvres → McMaster 5708N17** (NEMA 3R, aluminum mesh filter, 262 × 229mm), $94.07 each (+$158). On Fan A it mounts on a new 25mm-deep 3mm 5052 aluminum box frame (hat section, 380mm back flange on the corrugation crests, 4× #14 TEK) that houses the louvre's 1/4in studs + nuts and its filter — ventilation Sheet 4 is now that frame's blueprint, Sheet 2 and the 3D follow.
- **Fan B louvre mount:** the hinged panel at Fan B is only 24mm thick, so the 5708N17 bolts on the bench to a 3mm 5052 adapter plate (320 × 290mm, studs cut to 14mm). Its nuts drop into Ø14 × 12mm pockets in the ply band, and the plate fixes with 4× #10 stainless wood screws, so the louvre comes off from outside without disturbing the duct. The duct flange's M8 tee-nuts move to its top and bottom, clear of the louvre's mid studs, and the band gets the louvre's 197 × 159mm opening (+$15). Ventilation Sheet 3 and hinge-panel Sheets 1 and 11 (now fully dimensioned) follow.
- **EP ceiling circuits up the wall:** circuits A, B, C, D and F used to climb about 1.1m in open air off the fuse block, a defect since the July EP column re-layout. They now leave the IP65 box through glands in its top, cross the box top back to the wall, and climb a 40 × 25mm PVC trunk fixed to the wall behind the MPPT into the ceiling trunk. The ceiling-trunk lanes are repacked so every cable sits inside the 40mm trunk. The PV feed from the MC4 inlet no longer passes through the IP65 box: it crosses in front of the new trunk and drops on the wall to the right of the box. A new check, `check_interference` *unsupported spans*, gated in lint, fails any pipe or cable with more than 500mm of straight run touching no clip, trunk, wall or board. Four existing tote-top hoses are allowlisted and tracked in the TODO list.
- **Fuse block wired per the schematic:** the Blue Sea 5026 is now modeled cover off from its drawing, with the negative bus (12 screws + stud), 12 ATO slots, an output screw per slot and two + studs. Each circuit lands on its own screw through a right-angle (flag) ring terminal, with the ring under the screw head and the crimp barrel turned along the wire: A, B, D and F leave the top edge and form a ribbon behind the battery − cable into the wall riser, while C1, E and C2 leave the bottom edge in their own lanes. Every ceiling circuit's − return, and the Cct C pump feed's, lands on its own negative-bus screw. The block's negative stud links to the (−) busbar, and a 4 AWG jumper from the (+) busbar feeds its + stud. The main feed and the Cct C feed now rise in front of the block instead of through it, and the Cct E AC line moves clear of the battery contactor. A new `check_interference` pass, *cables through an electrical part*, gated in lint, catches any cable driven through a fuse block, busbar or contactor mid-run. Electrical Sheet 5 shows the cover-off block and its connections.
- **Lighting is relay-switched; panel and scene fixes:**
  - **Relays for D and F:** Circuits D (safelight) and F (white LED, 8.8A) are now relay-switched. Two 12V ISO-mini relays stand on the floor of the EP's IP65 box: each fuse output drops forward into its relay, and the relay output climbs back into its ribbon lane.
  - **Relays:** McMaster 9672K112 ($13.86) in 8228K14 wire-lead sockets ($12.71).
  - **Pull switches:** two McMaster 6969N11 ($9.64), one per circuit, each in its own 6515N11 box (the master switch's enclosure) screwed to the ceiling, with the chain through a hole drilled in the cover. An 18/4 loop cable runs up the wall and along the ceiling trunk's floor. They replace 2× CPM-1 switches ($121.99 each), which were under-rated for Circuit F.
  - **Schematic and EP layout:** Sheet 7 shows relays KD and KF; Sheet 5 shows the relay block. Report §6.3 is rewritten.
  - **Disconnects:** the main and PV disconnects are now drawn as the Blue Sea 6006 they are (74.93mm square body with a rotary knob), from one shared builder.
  - **Ceiling trunk:** it now jogs out over the film-plane top-rail saddle back-plate, which it used to overlap.
  - **Clips:** each clip is sized to the cable it holds, so neighbouring cables no longer foul each other's clips.
  - **Overview labels:** each overview scene labels the components it shows; the Overview scene shows none.
- **Pipe and cable elbows rebuilt (every model):**
  - Elbows were swept with SketchUp's Follow Me, which left missing faces and open seams at the ends, so elbows looked detached from their pipes. They're now built as explicit tube meshes, ring by ring, on the exact arc between the two straights.
  - The run builder no longer shrinks the second of two bends that share a leg: each bend may now use half of that leg, where before the second was capped at 49% of what the first left.
  - Bends that had collapsed or pinched are fixed:
    - main feed: 16mm bends, rising in front of the block 102mm off the wall;
    - 5026 returns: 3r bends, with F's return re-routed;
    - ceiling-circuit ribbon: 2r bends, with D straight up and B and A jogging about 20mm each;
    - Cct E feed: no back-step;
    - battery +: rises straight off the MRBF;
    - PV+: steps over the E-stop link, which it had been running into;
    - PV−, the PV pigtails and the + jumper.
- **E-stops → McMaster 6741K41, both inside and out ($47.93 ea).** Drawn from its drawing (Ø32mm button 40mm proud, 30 × 46mm body 46mm deep) from one set of constants. The exterior one sits in the 3mm face plate and stops ~7mm inside the wall skin; the interior one now mounts the same way, on a 44 × 70 × 3mm steel plate over a window in the 18mm fascia. Sheet 5 had the interior E-stop 30mm off its 3D position; both now read `EP_ESTOP_DX`. Electrical Sheets 1, 5, 6, 8 and the report follow (+$64).
- **Battery → Renogy Mini 100Ah self-heating (RBT12100LFP-H-US, $356.99); EP lower column re-laid at real part sizes.** The Mini is 229 × 138 × 213mm, 9.7kg, M8 posts on the top (manual in eng-specs). The design keeps room for two: the packs stack at the left of the EP column (pack 2 on an 18mm ply shelf, 50mm over pack 1's posts) and the Victron Phoenix 12/375 inverter (161 × 246 × 84mm, from its drawing) stands beside them, terminals up, clear of the walkway cantilever. The Blue Sea ML-RBS 7700 (95 × 139 × 52mm) and the MRBF 5191 holder sit above the inverter; the Victron Blue Smart IP65 12/15 shore charger (60 × 105 × 190mm), never modeled before, goes above the stack. Battery cables rise in the stack↔inverter gap; the − riser moves to the column's right edge. Same 1,200Wh per pack, so prints per resupply are unchanged; it charges up to 55 °C (was ~45 °C), so the reports' charge-window figures follow. Electrical Sheets and the wall/plan/weight sheets follow (+$51 over the Core).
- **S-03 lower cable run raised 10mm** (50mm under the glands) to clear BV-15's handle.
- **Placeholder parts redrawn from their datasheets.** The Victron MPPT 100/50 is now its real 130 × 186 × 70mm (was 100mm tall), the ceiling LED and safelight runs are drawn as the 981ASL channel (14.9 × 6.86mm, was a 40 × 18mm block), the tote-cap reducing bushings are the 4596K437 (2.430in octagon head, 9.4mm proud, was 12mm) and the master-switch box ears are 6mm thick per the 6515N11 drawing. Electrical Sheet 5 follows.
- **Rear-panel brackets welded and reversed; one screw ties the rear panel to the shirt.** The six 1×1×3/16 angle brackets are now shop-welded to the back uprights (new weld W7, was TEK-screwed) with the leg running toward the sealed end, so the whole leg sits on steel. They move to the shirt spacer-block heights (Z380/920 both edges, Z1560 near · Z1340 far), and the spacer blocks are now two layers of 18mm ply filling the chase (the shirt moved 1.5mm forward to make it 36mm). A #10 × 3/4in screw from the sealed-end side fixes each bracket to the rear panel (RP1), and #10 × 2-1/2in screws from the corridor run through the shirt and the block into the rear panel (RP3). IBC frame Detail D, the weld map, Plate 5 (Ø5.5 hole), the fastener and weld tables and the parts list follow (TEK screws 36 → 24).
- **Solar panels → Renogy RSP200DC (24V-class).** 1262 × 764 × 30mm, 10.6kg (datasheet in eng-specs), replacing the 12V RSP200D: the higher panel voltage keeps the Victron MPPT's start-up headroom over the battery in desert heat and halves the array current (~21A). Each panel gets a Renogy 50in tilt-mount kit on a ground base, and a 15A in-line fuse on its string (the panel's max series fuse rating; three strings in parallel can back-feed a fault ~17A). The array keeps its right edge at X2350 (clear of the pinhole) and now starts at the door end. Electrical report §4, parts and costs (+$126–237) follow.
- **Pump switches sourced.** The master pump switch is a McMaster 8002K77 IP68 two-pole on/off toggle (15A at 28V DC per pole) in a 6515N11 IP67 box on the power-panel fascia, its terminals reaching the wiring through a window behind the box. S-05 / S-03 are McMaster 8002K71 IP68 wet-location toggles (SPST on/off, 12A at 28V DC); each sits in a McMaster 3831N13 IP68 polycarbonate box with two M20 IP68 cord grips (7310K53) for the pump cable in and out. The 3D model and the pump-run support detail draw the boxes, toggles and glands at their real size.
- **Solar-panel transport stowage.** The three panels stand on their long edge on the near walkway in front of the filter skid, against two 2×4 rest rails screwed on edge to the skid's plywood (so the glass never touches the pipes), foam between, chocked and strapped to the rails and the walkway cantilever arms (walkway Sheet 1; operating manual §5.5.35–5.5.37). ACC-02 rises 50mm (base Z970) to clear the stack's top. The swing check now includes the stowed cooler and panels.
- **Transport-swing check.** `check_swing_sweep.py` sweeps the hinged panel + drum bay through the 56° transport swing (every model draws them deployed, so the clash checker never saw it) and fails any fixed near-wall part they pass through; it runs as a commit gate.
- **Cooler inlet moved inside the envelope.** The Ø200 wall stub, exterior collar and cap are replaced by a fabricated light-trap baffle box on the pinhole wall's inside face (290 × 600 × 180mm, two 180° turns, top outlet so the cool air enters high and sinks; new Ventilation Sheet 5, owned in 3D by the electrical model like the fans): the cooler flex plugs in from outside on a gasketed 8in push-in coupling through a Ø210mm hole, and a gasketed push-in end cap closes the inlet flush for transport (nothing projects). The box is sized to clear the hinged panel's transport swing. The operating manual's connect/stow steps follow. The ceiling pull-cord switches move to X1150/1205, between the take-off and the power panel, and their position is now one constant read by the 3D model and every sheet (three drawings had drifted). 
- **External power panel recessed inside the ISO shipping envelope.** The panel is now a mild-steel pan welded into the pinhole wall: the face plate (same 340 × 240mm device layout) sits 7mm inside the room, 47mm pan walls run out to the skin and a 30mm flange is welded to the corrugation crests, so the deepest device (the shore-inlet cover) stops 5mm inside the skin. A closed cover hood (open at the bottom for the cables) replaces the open shroud and encloses the wiring, at about the same depth into the room as before. The face layout now has one source (`PP_*` in tbs_constants) for the 3D model and Electrical Sheets 6 and 8, which had drifted apart; a new commit gate fails if any of them strays. The shore inlet sits 50mm lower, with a 25mm gap between its cover and the outlet's. Electrical Sheets 6, 8 and 9, the electrical report §5.4, parts and costs (+$10–20) follow.
- **X1/X3/X4 ports moved inside the ISO shipping envelope.** A 3mm mild-steel recess box welded into the sealed end wall now holds all three ports: the bulkheads clamp through its back plate (about 70mm inside the wall), so the camlock adapters and dust caps sit behind the wall's outer skin. The ports stay on the X-port lane at a 160mm pitch (X3 Z1502, X4 Z1662, X1 Z1822) so the dust-cap cam levers open vertically without fouling the next cap or the tote cages; Fan A rises to Z2153 to clear the box. The water model draws the bulkheads, adapters and caps; the operating manual re-caps with the levers vertical; parts and costs add the box (+$30–60 material). The shipping-envelope audit is recorded in TODO.md.
- **Far pump-run boards match the near pair.** The far board is now the same 395 × 810mm cut as the near board (Z270–1080, was Z325–1020), and the far-upper board starts at Z1260 like the near-upper (was Z1310). The near and near-upper boards stay two pieces so the gap between them stays open to the bottom IBCs. Cut sheets, support detail, panel layout and weights follow; still 5 stock sheets.
- **Water model: steel L-brackets shown solid and labeled.** The rear-panel L-brackets were drawn in the ghosted frame color; they now match the pump-run board L-brackets (solid steel). Both sets show in the Plumbing scene and carry in-model labels (RP1-3 ×6, SP1/SP2 ×16).
- **The Blue P-01 → ACC-01 drop is clipped in the far-board slit.** Two P-clips (Z500, Z700) wrap the drop with the loop in the slit and the tab on a ply block on the board face beside it; the slit narrows to 34mm (the loop plus 3mm). Clips 123.
- **Far pump-run board reaches down to the shirt.** Its bottom drops from Z400 to Z325, level with the pump-mount shirt, so the open slot for the P-01 → ACC-01 Blue drop becomes a closed slit and the board's foot is one piece. Cut sheets, support detail, panel layout and weights follow.
- **Shirt spacer block clear of the X4 line.** The top far-edge block tying the pump-mount shirt to the rear panel sat on the P-03 → X4 drop; it now sits lower (Z1340–1460), under the X3 run. The pipe-through-panel check (`check_interference.py --pipes`) now also flags a pipe running buried inside a board or block, which is how this one slipped through.
- **X1 fill run clipped along its whole length.** Where it crosses toward the valve station, the step out to pass the draw IBC-2 riser is shallower (41mm instead of 59mm out, 32mm instead of 50mm back), so the run sits against the far-upper board's corridor face on two flush P-clips instead of resting unclipped on its top edge; a third clip holds the run to the upper spine's riser tab just past the rear panel. Clips 121, spacer washers 62.
- **Construction model Phase 1 builds in install order.** The drain-riser spine P-clips now appear with their pipes (step 1.4) instead of with the bare spine boards in 1.1; the IBC frame's bottom ring goes in with the posts (1.1), leaving only the top ring for after the totes (1.7); and the far-upper pump-run support board and its station riser clips, missing from the build sequence, now go in with the far board (1.5); the DV-02 waste line's in-frame end and its check valve CV-3 go in with the IBC-4 merge tee (1.4), so the tee no longer stands with an open bottom port until Phase 3. The construction report's steps match.
- **More water pipes supported.** A new mouth spine board at the corridor mouth, flush-mounted on washers to keep DV-01's handle clear and cut as one plain floor-standing piece, carries the DV-01 waste and ACC-01 Blue outlet crossings, which now share one lane. The near pump-run board reaches down past the IBC-3 tee, notched round the ACC-01 Blue drop, so the lower Brown riser legs clip under BV-03. The X1 fill riser clamps to the rear panel, and the SV-01→DV-01 riser and the DV-02 feed to F1 gain clips. The DV-02 waste run now goes straight at ribbon height from the walkway crossing through the rear panel, clipped to the mouth spine (four fewer elbows); P-02 → ACC-02 crosses over it through a drilled hole in the spine. The DV-02 feed to F1 now rises on the filter lane instead of stepping out to the wall and back (two fewer elbows). The tray-sump suction hose rises straight to its wall-run height before stepping to the wall (one fewer elbow). Both ACC-02 lines now stay on ACC-02's own lane, on deeper clip blocks: no steps at its ports and no hump over the P-04 suction riser (eight fewer elbows). The DV-01 and DV-02 waste legs now join in a low tee on DV-01's own lane at the foot of the drain-riser spine: DV-01 runs straight into it, DV-02 rises into it from below, each through its check valve, and one riser on deeper clip blocks carries the waste up to the crossing height and turns straight into IBC-4, with no run past the cap and back. The second riser, the high merge tee, the loop over the crossing and both back-to-back elbow pairs are gone (four fewer elbows). The drain-riser spine is now two pieces, each with one working face, so neither needs a hand behind it once IBC-4 is in: an upper piece, cut just under the X3 line, carries the X3 / X4 lines and the X1 run, and a lower board on the near side of the risers carries the IBC-4 draw riser (moved onto the waste riser's lane) and the waste riser on flush clips, with the merge tee below it. The spine's two drilled holes and the Circuit C bus's dog-leg round the draw line are gone. The X1 fill run, which rested loose on the spine's top edge, now clamps flush to the upper spine's far face beside the X3 / X4 lines (three clips, CV-1 in the top-edge notch), and its riser clamps flush to a tab the spine now carries up beside it instead of to the rear panel on offcut blocks, then crosses over the rear panel, now cut down to stop just under it, and rests on the far-upper board's top edge before stepping onto the valve-station plane with 90° elbows (the X1 drop's two 45° elbows go); the spine top rises to cover the run. The P-01 → ACC-01 drop now stands a full elbow off ACC-01's inlet port, through a slot cut up from the far side board's foot, so the turn into the accumulator is a real elbow instead of a squeezed one. The tray-sump suction is now ½in Schedule 40 pipe like every other water line, on a ½in stainless foot valve (Boshart 17FVSS-050) that unscrews off the pipe end to clean its screen, with a braided flex jumper at P-04's suction like the other pumps; the 1in hose coil and the 1in clip pack go. The water model labels every major plywood board (rear panel, pump-mount shirt, both drain-riser spines, the four pump-run boards and the skid wall backing). Cut sheets, weights, the clip count (121, five packs) and the clip-spacer washers (62, three packs) follow.
- **Pipe-support check catches overlapping fittings.** A run that ends in a tee must enter along one of the tee's port axes with its last elbow clear of the tee's socket, and a check valve must sit on straight pipe clear of the fittings at both ends of its leg.
- **Film-plane Sheet 9 shows the magnetic muslin mount.** The corner section and its note no longer show the muslin wrapping the frame's angle leg; it is face-mounted on the ACM by magnets, as on Sheet 6.
- **Light-trap bay frame cleaned up.** The near bay wall drew a second left swing stile in the same place as the swinging leaf's own free-edge stile; it is removed, so there is one stile, as on Hinged Panel Sheet 8. The near and far bay top and bottom beams now butt against the stile faces instead of running into them. The light-trap model has no unsanctioned same-color overlaps.
- **Overlap check recognizes one-piece valves and fittings.** A valve's body block, sampling outlet, handle and handle-swing marker, and a tee's run and socket cuff, are parts of one purchased item, so they are no longer flagged when they share a tag. The match never spans two different parts. The overview model has no unsanctioned same-color overlaps.
- **Overlap check is scene-aware.** It now reads which tags each scene shows and skips two parts that are never on screen together. Without this, the film-plane model's Movement and whole-plane demos, which re-draw the corner rails in their own scenes, were flagged against the corner rails. The film-plane mechanism model has no unsanctioned same-color overlaps.
- **Film-plane BR rail end flanges bolt to the corner-plate face.** The flanges sat inside the 10mm combined corner plate at both walls; they now butt its inboard face and rest on the rail seat, so the bottom-right rail is 10mm shorter at each end. The Chem Shelf piano-hinge barrel now sits under the board's back edge instead of half inside it.
- **Hinge-panel cam latches mount on a bridge tab.** The 1619A74 latches were drawn through the leaf's 2×2 free-edge stile, which the latch's ≤6mm grip can't mount through. Each latch now mounts through a 6mm steel tab welded via a stand-off bar to the stile; the tab reaches back over the swing cut onto the fixed left box. The cam bears on a strike doubler behind the box's interior flange and draws the leaf outward onto its stop; released, it turns up into an 18 × 52mm slot. The latches sit at 500mm and 1,900mm, as in the 3D; Sheet 1 and the report had 220mm and 2,168mm (Hinged Panel Sheet 12 Detail A, report §4.2).
- **Mini-TBS junction walls stop under the top flaps.** The camera and prep junction walls ran to the full box height, through the flaps that fold over them.
- **Wash-water check (T5) runs before the first deployment.** It needs the built system run, so the lab sample comes from the totes; a bench run on washed muslin is an optional preview before the build. T5 now asks for ammonia as nitrogen alongside total and free cyanide, and both results go on the hauler's waste profile (Sensitizer Trials §4.5, Wash-Water Classification §3, Operating Manual §5.4).
- **Brown and Waste drains are pumped by design.** The totes can never drain fully by gravity, and the on-site emptying logistics are unknown, so the energy budget assumes P-05 / P-03 run for the full volume; a gravity assist would need the drain ports and routing changed significantly. The Water System Report §7 records why, and its §5 pipe-size line now matches the ½in system (only the filter-skid inter-stage is 1in). IBC Stacking Sheet 3 now shows X1 filling both Blue totes through their top caps, with the drains pumped by design.
- **Tote breathers set to 1.0 psi.** The four totes now breathe through Cary 26BX34 low-profile vents (2in NPS, polypropylene), ordered preset to 1.0 psi pressure with 0.5 psi vacuum, replacing the 4.0 psi 26WA46, so a fill or pump draw-down can't bulge or pull in the bottle. Four bought, no spare; the water budget rises by $405 (Plumbing Report §3.1, Water System Report §4.1, IBC Stacking Sheets 4–5, Water System Sheet 1).
- **Brown buffer low limit raised to pH 6.5.** The KDF-55 stage is rated for pH 6.5–8.5, so the Brown buffer is now held at pH 6.5–7.5 and DV-01 sends filtered water below 6.5 to Waste; the manual's DV-01 setting and dosing check follow (Operating Manual §4.2, Water System Report §4.2, Plumbing Report, Chemistry and Toxicology §3.5).
- **Sensitizer is chilled and filtered, per Ware.** The mixed sensitizer now sits sealed in an ice chest for at least 2 hours so potassium ferric oxalate crystallizes out, and is always filtered before coating; mix at least 2 hours ahead, inside the 4–6 hour working life. A dark sealable container and an ice chest join the checklist as on-site sundries (Operating Manual §0.4, §2.4; the Alternative Process follows).
- **Fan louvers are 8in.** Checked against the fan curve, the two fans in series move ~150–180 CFM with 8in louvers (10–12 air changes per hour); the 6in louvers gave ~125–165 CFM (8–11), short of the ≥10 recommended, and the earlier ~200 CFM / 14 assumed free-air flow. The Fan-A grille frame grows to 380×380mm (Ventilation Report §4.4, §7; Sheets 2 and 4).
- **Fan retention drawn.** Each fan now screws to a 5mm aluminum adapter plate through its four datasheet Ø4.3 front-flange holes (M4 into tapped holes), and the plate bolts to the baffle duct's turned-out mouth flange (4× M5 with nuts); two adapter plates join the parts list. Sheet 3 now shows Fan B inside the container at the duct mouth, with its 8in grille outside (Ventilation Report §4.4; Sheets 2 and 3).
- **X1 fill and the X4 drain now pass under Fan A.** The drain-riser spine ran through Fan A's duct and fan, and the P-03 → X4 drain clipped the duct. The X1 fill port drops from Z 2,250 to Z 1,760, below Fan A's exterior grille frame. The spine's top follows the X1 run down to Z 1,749. P-03 → X4 now drops to the X4 port height in the shirt-to-panel chase and runs straight to the wall. X3 moves to the same far face of the spine, stacked under X4, so P-05 → X3 also runs straight to the wall: its spine crossing, two elbows, a clip and a spine hole are gone. Fan A's duct is unchanged; the drain risers, IBC stacking, plywood cut sheets and weight figures follow (Ventilation Report §4.2).
- **Cable fixes in the 3D models.** Cables no longer run inside plywood: the EP fascia and MPPT cross-member get drilled holes where the front-mounted gear is wired through, and the P-04 branch rides the skid backing's face. The battery leads leave the terminals where Renogy puts them (+ and − at opposite ends, on opposite long edges; insets estimated until the battery arrives). Every cable P-clip run now uses one spacing, 450mm (ABYC E-11's 18in maximum): the corridor switch lines and loads gained clips, and the over-clipped runs lost them.
- **Circuit C is magenta.** The corridor-pump circuit was drawn in nearly the same blue as fresh water; it is now magenta (C1) with a light-magenta C2, one shared constant across the 3D models and the electrical drawings. The 2-pole master pump switch now has real terminals: C1 and C2 each enter through their own fascia hole, and the switched feed leaves from a third.
- **Electrical drawings show every circuit's run.** Electrical Sheets 2 and 3 draw each circuit's cable from the 3D model's own route points, in its circuit color: Fan A and the corridor block across the ceiling, the Fan B wall box and coiled cord, the P-04 branch, the inverter's AC line to the external panel's GFCI, and a drop to every light. Sheet 3 also puts the external power panel at its real height. Label clashes on Sheets 2, 5, 6 and 8 are tidied, and every electrical part in the 3D model now carries a label anchored on the part.
- **Earlier construction phases ghost completely.** In the construction model, the light-trap apron and every pipe and cable stayed at full color in the ghosted earlier phases; they now fade with the rest of the built context, so only the current phase's new parts show in color.
- **Pipe drawings no longer break straight runs.** The 2D pipe helper treated a waypoint on a straight run as a 180° U-turn, so some runs were drawn as separate pieces with fake hooked elbows (IBC Stacking Sheets 4–5, corridor spine view A, walkway section 4). Straight runs are now continuous, and bends are drawn at their true angle.
- **Light-trap model shows the left-walkway cantilevers.** The 5 fixed floor-leg brackets and their floor-anchor sub-plate are now drawn in the light-trap model, so the hinged panel's cage can be seen passing over the bracket posts. Walkway Report §5.2 now says only the grate lifts out; the brackets stay fixed.

## [0.20] — 2026-12-03

- **Editorial review complete.** Every report was rewritten to say what and why (and adjusted language and style for consistency), with numbered sections, linked sources (gated), generated values in place of hand-typed money and figures, and the how moved into the single-action Operating Manual. The goal to remove unnecessary fluff and improve accuracy. The Alternative Process procedure is generated from the manual. Portrait Photography merged into Subject Composition, Film Plane Mechanism Analysis into Film Plane Distortion, and the Right Walkway Cantilever Study was retired into the Walkway report.
- **Water system rebuilt on the totes' own openings.** Every tote now fills and draws through its top cap - with two 2in ports, each with a 2in × ½in bushing, carrying a dip-tube draw and one inflow, with a ½in braided-hose flex jumper on each line. Each tote breathes through a passive vent, and the bottom outlets are capped clean-outs, so no tote wall is cut. Water lines are ½in Sch-40 PVC throughout; only the filter-skid inter-stage stays 1in. Recycled Brown is now the first wash, and check valves CV-2 and CV-3 guard the two waste legs into IBC-4.
- **The 3D water model is drawn to its purchase drawings.** Every pipe is at its true OD, and every valve, check, sample tap, adapter and clamp is drawn at its manufacturer size.
- **All 11 models clear a much stricter interference check.** The checker now covers valve bodies and closed-handle sweeps, pipes through electrical parts, parts inside walkway cantilevers, missing elbows, label tips off their parts, and bolt grip and edge distance. Every model was re-sent and saved at zero findings, and `--send` can no longer overwrite a different open model.
- **Structure and fastening.** The swing pivot stands on the left floor-anchor sub-plate, held by 4× M12 threaded into it. Every bolt through the corrugated wall gets a crush sleeve. The IBC restraint was re-checked against FMCSA 49 CFR 393.102. The pinhole front plate seals with an O-ring, the light-trap running gap widened to 16mm, and the container weight basis follows Hapag-Lloyd's 20' Standard figures.
- **Optics corrected to the film's real reach.** The film plane's rails stop 100mm short of the far wall, so the focal length is 2,237.5mm (`FP_F_MAX`), not the 2,337.5mm wall distance: f/1041, an 89° × 50° field of view, and a 9 m operating minimum. Resolution now follows Young's pinhole measurements, and the derived optics tables in Subject Composition, Lens vs Pinhole, Lens Options and the Container report are generated from the constants and gated. A generated table gives exposure and sharpness by film-plane position.
- **Muslin held by magnets.** The muslin is cut to the tray and sits inside the film-plane frame, out of reach of the old spring clamps. It is now held on the ACM by 82 threaded encased ceramic magnets on a rubber magnet-receptive strip under all four edges, so the bottom edge is held too.
- **Chemistry is carcinogen-free.** Ammonium dichromate moved out of the design into a new Alternative Process report. New Chemistry & Toxicology and Wash-Water Classification reports give the waste and handling basis.
- **Light lock single-sourced in the Hinged Panel Report.** Its §3 is the master for the revolving light lock and its twelve fabrication sheets; Light Trap Selection keeps the requirements and a cited commercial comparison.
- **Film Plane Distortion rebuilt.** The renders use the rigid rotating plane from one set of generated poses, show the film's distance from the pinhole, and compare a center and an off-axis solid figure.
- **Energy and ventilation.** Solar yield comes from PVWatts; the energy model follows the season and the ventilation duty.
- **The construction sequence follows the real install order.** In Phase 1, each IBC tote goes in with its top-cap plumbing run out to the corridor face before the next tote stacks on it (steps 1.1–1.9). Spray-bar build steps moved into the Construction report.
- **Electrical.** Circuit C is split into two separately fused pump branches, and the 12V busbar and distribution block moved to where they can be serviced. Inverter DC protection is specified, and the IP65 enclosure was resized. Film-plane electric actuation was dropped (the plane is positioned by hand), so the circuits now run A–F.
- **Parts and procurement.** The IBC frame joint marks were renamed from J1–J9 to descriptive marks (FA, BC, WH, CJ, RP, SP). Fasteners were consolidated (64 → 62 SKUs), suppliers consolidated (~70 → 56), and the plywood needs one sheet fewer (4). The Master Shopping List §2 is the complete BOM, and every report links to its filtered slice of it.
- **Tooling.** The project runs on a Python 3.14 venv. New lint gates enforce mm-authored diagrams, one pipe-color convention, pipe support and connection, and label leaders.

## [0.19] — 2026-11-08

- **Light-trap bottom light seal redesigned as a PULL-OUT CORNER APRON** (replaces the fold-down apron). A **fixed full-width base** (floor → drum cage, never moves) closes the center; the two corner zones are closed by **removable pull-out strips** that locate in a 45° chamfer seat at the bottom and butt the swinging leaf's exterior lip at the top. Each strip is held by surface draw latches — two interior, at the strip↔base joint, and two exterior "span" latches bridging the leaf lip batten B1 and a new strip batten B2 on the door side (kept off the interior face so nothing projects into the darkroom and fouls the left lift-out film beam). For transport the strips lift off and stow inside, so the panel swings through the empty corner. Cascaded across hingepanel Sheet 16, the 3D model, parts/costing, the plywood cut sheets, the operating manual, and `hinged-panel-report.md`.

- **3D — overview + construction now carry the full detailed cargo-door panel + apron** (matching lighttrap), routed through the existing `panel_pivot()` aggregation; removed the retired piano-hinge geometry; the 1619A74 cam-latch handle now renders as one continuous L (added a `ruby_sphere` elbow). All three `.skp` regenerated, saved, and pushed to Sketchfab in place (same URLs); manifest current.

- **Light-trap 3D context floor** re-datumed to the true cargo-door closing plane (`DOOR_HINGE_X` = −85), so the door frame + apron read INSIDE the container end and the drum bay reads as the deployed external light-lock vestibule. Floor-only — any wall/ceiling ghost intercepts the panel-swing dynamic component.

- **Light-trap 2D fixes + a real light leak closed.** Sheet 4 shell→cap lap corrected (laps flush at the 25mm rim lip); Sheet 10 Detail B redrawn for the beam-through-notch geometry; and a **closed-cell EPDM foam light-seal added at the 4 axle-beam wall penetrations** (new `ll-beam-notch-seal` part, Sheets 2/9/10 + 3D geometry) — the notch had none.

- **Operating manual — reconciled to the current design, with a new living-procedure rule.** Added the pull-out apron to the setup + transport procedures; fixed stale panel-latch callouts; corrected the electrical drift (added **Circuit G** white LED lighting + pump **P-05**, removed the nonexistent "Circuit D white mode"); corrected the **cooler carry-weight** (Hessaire MC18M is **16 lb ≈ 7 kg**, not 20 kg — [datasheet](https://www.alphachooser.com/air_conditioners--hessaire_mc18m--air_conditioner-specs-and-profile), now single-sourced); and reworded the shutter step (sliding plate, no position indicator). Added a **CLAUDE.md HARD RULE** — a design change that affects operation must update `operating-manual.md` in the same work.

- **Audit tooling hardened — three drift gates.** (1) `check_interference.py --solids` same-color interpenetration sanctioning — the whole overview set triaged **110 → 0** unexplained (welded joints, one-piece parts, bearing fits, sliding clamps, box-model AABB artifacts). (2) `--bolts` grip-bolt orientation / edge-distance lint promoted to a committed ratchet riding the interference report — every flag sanctioned with a reason, **0 open** (including the light-trap skin blind-rivets, with the construction piano-hinge pierce fixed at source). (3) `check_consistency.py` **CHECK G** duplicate-emitter coverage (name-match + geometry-equality + alias net). Plus a CLAUDE.md rule never to propose cutting a release.

- **Single-source / drift fixes.** Film-plane active area corrected **101 → 99 sq ft**, and the chemistry cost tiers now **derive** from a new `IMAGE_AREA_M2` constant (ends that drift class; budget −$20/$30/$60). Un-registered-values audit single-sourced a batch — the spray-beam span + nozzle count, pump current, Blue fill, battery energy, and ratchet-strap WLL — each wrapped as an injection placeholder so it can't re-drift.

- **Procurement — Master-BOM SKU backfill.** Added missing SKUs and prices.

## [0.18] — 2026-10-21

- **5mm fab-cut-dimension audit (all fabricated parts).** Enforce the 5mm cut rule on every fabricated part, sweeping all ~382 dimensional `tbs_constants`, the model `_CUT`/`_BLANK` dims, and the `parts.py` fab rows; the set was almost entirely compliant (on-5, COTS stock, thickness/diameter, interface-pinned). Two off-grid plates rounded: **`CARRIAGE_PLATE_H` 181 → 185** (skate carriage plate, 6mm 6061 — UP, to keep the keeper-axle edge margin) and the far-left flange-bracket flange + backing-plate pair **120×96 → 120×100** (8mm A36 — DOWN, so the TL flange top and its pivot-roof-plate clearance hold). The carriage audit also exposed a 2D↔3D divergence — the 3D corner builder drew the plate from its own ceiling-capped geometry instead of the fabricated part — now single-sourced: both 3D emitters (`corner_skate_parts` + `plane_carriage`) wired to `CARRIAGE_PLATE_W/H/T`, datum'd to the keeper row via a new `CARRIAGE_PLATE_KEEPER_EDGE` (28mm), the same 185mm part at all 4 corners. Re-sent + pushed the affected corner models; 0 clashes. Two exemptions documented in-place: the corner L-gusset (laser/waterjet DXF profile, not a saw/shear cut) and `XSLIDE_GIB_W` (stock brass flat-bar width).
- **Left-rail-move (260) stale-value cleanup (TODO #21).** Swept the pre-260 residue left in rationale comments and rendered labels (the drawings were already constant-driven, so geometry was correct): the retired bearer-beam/3-floor-leg block in `tbs_constants.py` rewritten to the current 5-floor-leg cantilever, the drum-exit punch-out and `LEFT_WK_CANT_FOOT_X0` comments re-derived; the LDPE manifold ends in `processing-tray-and-spray-bar.md` corrected to X=310 / X=4,599; and the walkway/spray/floor-plan generators' Detail-C header, visible labels (tray rim, floor-leg) and inline comments updated to 280/250/580/880.
- **Dead-constant sweep — resolved the 23 reserved/unused `tbs_constants` (TODO #22).** 17 dropped (dead design intent + five redundant aliases of still-used constants); 6 were CHECK-E false positives actually consumed by the facts-injection or dependency-map injectors (`EVAP_CFM_RATED`, `IBC_CEILING_CLEARANCE_MM`, `BLUE_SUPPLY_GAL`, `COLLECTION_FILL_L`, `LOST_L`, `XSLIDE_N`) — their wrong `# reserved` annotation removed and two stale comments fixed. Taught CHECK E to also scan `facts.yml` + `component-dependency-map.md`, so facts/cdm-wired constants are no longer mis-flagged; CHECK E now reports 0 dead. No generator/model/diagram changed.
- **Corner cleanup — retired the redundant Sheet 8, fixed the 4040N12 count, dropped the dead bend-radius constant.** Sheet 8 drew the U-joint through-axis along X/Z, contradicting Sheet 9 and the 3D (axis = Y), and a corrected version merely duplicated Sheet 9 — so it was retired (gap left, "OF 18" kept) and its teaching folded into Sheet 9, with its J1/J2 cross-refs repointed to the Sheet 12 fastener schedule. The 4040N12 shaft-support count went 2→1 per corner (only the input stub needs a support — matching `parts.py`, the report, Sheet 9, and the 3D), and `CORNER_PLATE_BEND_R` was confirmed dropped (a flat L-gusset has no bend).
- **Film-plane corner gimbal reconciled — 2D and 3D now represent the real mechanism; corner mount re-spec'd to a flat laser-cut ¼″ L-gusset.** The real gimbal mounts inboard at the film-frame corner (only the skate reaches the rail), not outboard over the depth rail as the schematic box implied. Rebuilt the shared corner builder: the U-joint is a real Belden Ø19×68 cylinder on through-axis Y with coaxial input/output stubs and 304 flat-bar cross-slides, the whole gimbal nesting within the skate-carriage depth (~87mm behind the frame, clearing the ~100mm to the container back wall — no focus cap needed). The corner mount is now a flat ¼″ 304 L-gusset with both legs coplanar in the frame plane (the bent angle's second leg fouled the carriage packaging), modeled as one L-profile; the BR depth rail now butts the IBC combined corner plate instead of passing through it. Paper reconcile across `parts.py`/BOM, `costing.py`, Sheet 16 (fab), Sheet 9 (assembly), and report prose, all moved from "stock 4×4×¼ angle" to "laser-cut ¼″ flat L-gusset"; J5 frame bolts 2→4; cost-neutral (~$25–40/pc).
- **Pinhole-disc-holder 3D — M5 → M6 component names reconciled.** The disc-holder model's thumb-screw tapped-hole and knob components were still named `M5` while the geometry was already M6 (`PDH_TS_D=6`); flipped the label/comment text, re-sent, and re-pushed in place (same UID), `source_hash` refreshed. Geometry unchanged — a stale-label fix only.
- **Plywood cut-sheet — remaining piece dims single-sourced + two board sizes reconciled.** Every cut-sheet piece now shares one source with the generator that draws it: the shirt standoff cleat (40×720) derives from new `SHIRT_CLEAT_*` constants, and the pinhole backing height from a new `PWP_PANEL_H=1,440` both the `water` model and registry read. Two drifted registry dims corrected to the authoritative drawing — center baffle 1056×217 → 986×130, EP electrical backboard 700×2000 → 364×1424. Confirmed the evap-cooler stow base's transit location and fixed its stale "cargo-door end" note. Models byte-identical (no re-send); schedule still nests to 4 sheets / 47 cuts, no cost change.
- **Corridor/light-trap panel drift reconciled — one size per board across cut sheet, 2D, and 3D.** Reconciled board dimensions that diverged between the three places they're drawn: `panel_layout.py` (fully hard-coded and stale vs the 3D) now derives from `generate_corridor_water_panel` — rear-panel top 2,246 → 1,900, shirt 25 → 18mm, spine end 5,560 → 5,780, pump-run Z corrected, with the restating notes/labels converted to f-strings; the pinhole-wall ply backing now reads `PWP_PANEL_*`; the pivot stub cut size 200 → 125mm (the `corridor-panel-ply-25` key, actually 18mm, renamed to `corridor-panel-shirt-ply`); and the center light baffle 3D extent corrected to Z0→130 (full floor→cage). `lighttrap.skp` re-sent + re-pushed in place.

## [0.17] — 2026-10-19

- **Chemistry prep-shelf blueprint closed out.** Added the datum and general-tolerance block to the two fab sheets (datum A = board back/hinge edge, B = left edge; ±0.2mm holes; deployed level ±1mm over the 225mm depth) so the set meets the manufacturing-ready standard, and resolved the four open review decisions — HDPE spill lip on all four edges, UV-coated white-ply face (retiring the stale "phenolic" prose), the reused cam latch, and the SS hinge screw — plus the stale "M5 → flange-bolt" TODO, superseded by the ¼-20 tee-nut redesign.
- **Diagram style single-sourced into `tbs_constants` — DPI, font, background, and the full color palette.** Every generator had been copy-pasting its raster DPI, font dict, page background, and `C_*` palette colors as local literals — the structural source of "restated value drifts." All now import the one canonical value, so a style change can't diverge across the set. Resolved the shades that had already drifted (container wall, steel, dimension text, …) to a single value each, and added a non-blocking `lint.py` advisory that flags any new local palette redefinition the moment it lands. Also corrected the stale `X=150` optical-left-edge value to `260` — including two callouts that printed the wrong boundary on the drawing, now interpolated from `RAIL_X_L` so they can't re-drift — and hoisted the duplicated container dimensions onto `C_LEN`/`C_WID`/`C_HGT`.
- **Repository reorganized — one home per file, co-located with its tooling.** The project root is now config plus the three repo-meta files (`CLAUDE.md`, `README.md`, `RELEASE.md`) only; everything else moved to where it belongs. All Markdown sources → `docs/`; all 162 tracked images → `docs/assets/`, co-located with the docs that cite them as `assets/<name>` so GitHub renders them in-repo and PR review works (which broke once the `.md` moved); `dependencies.yml` → `src/generators/` beside its loader; `requirements.txt` → `src/`; the three shell scripts → `scripts/`; `interference-report.txt` → `src/models/` beside `check_interference.py`; and `parts-worklist.csv` → `src/generators/` beside `parts.py`. Every move is a git rename — single-source intact, the generator stays each diagram's source of truth — and the generated brochure PDFs now write straight into gitignored `published/assets/` instead of loitering at root. All path-dependent tooling (`publish.sh`, the injectors, `setup_docs.py`, `lint.py`, `deps.py`) was rewired; publish still ships only the registered subset.
- **3D-model palette unified + in-model credit URL updated.** The SketchUp material colors that shadowed the 2D palette now import from `tbs_constants` too, so steel/aluminum/film/pump/fan are one value across 2D and 3D.
- **Diagrams moved onto the shared drawing helpers, plus a blueprint-polish pass.** Refactored more generators (line-of-sight, floorplan, joint-study, tray-slope, light-trap, portrait) off raw matplotlib onto the `tbs_drawing` leader/dimension/rect helpers, so they gain the house ticks and styling. Fixed collapsing title blocks on the tray-slope and light-trap sheets, swept loose annotations onto the bordered NOTES style across the electrical sheets, corrected fittings and callouts on the panel-spine and weight-analysis sheets, and rebuilt walkway-sections Sheet 4 as a faithful corridor-plumbing elevation captured live from the `water.skp` builders so it tracks the 3D model.

## [0.16] — 2026-10-13

- **Custom domain + analytics.** The site now serves at [thebigshoebox.org](https://thebigshoebox.org) (apex) — the old `alvinr.github.io/tbs` project URL and `www.` both 301-redirect to it, with HTTPS enforced. A committed `CNAME` is carried into the build by `publish.sh` so `gh-deploy --force` can't wipe it, and `site_url` / `SITE_URL` / the brochure footer / README / funding proposal all point at the new domain. Google Analytics 4 (`G-5GT2XBPGV9`) was added via Material's native `extra.analytics` config, so the tag renders in every page's `<head>` (all 50 pages).
- **Floor-anchor sub-plate (strongback) — new project-wide floor-fastening standard.** Container floor cross-members aren't dimensionally standardized ([ISO 1496-1](https://law.resource.org/pub/us/cfr/ibr/004/iso.1496-1.1990.pdf) only caps the spacing), so feet/legs can't be bolted straight to a member. Each floor-fastened system now bolts up into tapped bosses on a shared steel **sub-plate** laid on the floor and self-tapped (winged #14×3¼″ 410-SS) into whatever cross-members + door sill it spans — drive-from-above, no underside access; plate size + TEK count are finalized on the acquired container. IBC frame (**J1**): the 4 feet bolt to one plate; walkway floor-legs (**WF4**): one continuous plate under the 5-leg line. A new single-sheet `floor-anchor-map` diagram (cross-member map + sub-plate footprints + section stack + container-dependent note) is embedded in the IBC-stacking (§3.4a) and walkway (§5.1a) reports with the research sources; the winged TEK carries a firm supplier SKU; the construction sequence stages the plate as its own Phase-1 step (1.7) ahead of the cantilevers that bolt to it (3.7); and the owning IBC Sheet 1 foot callout gained its missing J1 mark.
- **Film-plane corner mechanism + water routing (3D).** Coped the TR saddle-seat corner clear of the swing-drive input stub (~5mm) and terminated the SWING cross-slide at the wheel-channel opening — both were overshooting the structure. Single-sourced the captured-skate carriage into one `corner_skate_parts()` builder shared by the install and Movement scenes (the demo had been missing the wheel axles, keeper rollers/axles, retainer bolts, and cam brake), and regrouped/ghosted the Movement pivot hardware so the articulation reads cleanly at angle. The blue supply trunk's drop moved to the ribbon slot, past the tray edge, so it no longer falls over the open tray basin.
- **Fabrication blueprints — last gaps closed.** Added three monochrome, fully-dimensioned shop sheets to the spray-bar set : the beam + manifold station layout, the wheel-carriage plate (6061-T6), and the 304-SS processing-tray pan — each with a datum/tolerance block, so all three fabricated parts now have shop-ready drawings. Reconciled the stale numbers the 2026-08-11 left-rail widening (FP_X_L 150→260) never cascaded into prose/parts — nozzle count 44→43, beam span 4,399→4,289mm, panel 2,195mm, sump 180mm — plus the matching inline `tbs_constants.py` comments and the spray-bar cost line. The chemistry-prep-shelf 5-sheet set was verified complete and current.
- **Diagram polish + label-overflow accuracy.** Rebuilt the `tidy_labels.py --overflow` check to measure each label against the figure-canvas edge (the real clip boundary) and skip `bbox_inches="tight"` saves, which can't clip — cutting false positives from ~136 to a handful of genuine clips, all fixed (IBC Sheet 1 margins widened; tray-slope + GRP cut-plan given tight saves; the set now reports zero canvas clips). Blueprint follow-ups from the all-systems audit: the routing-sections denominator "OF 5" → "OF 6", the pinhole-disc carrier Ø6 light bore dimensioned (new `PDH_CARRIER_BORE`) with its scale note corrected, a "Conatiner" typo fixed, and self-contained tolerance / clearance-drill notes added to the film-plane fab sheets (13/14/15/16/18).
- **Tooling — model-aggregation ratchet completed.** Added the `lint.py` `gate_overview_aggregation` gate that locks the overview model to its sanctioned aggregator/container/composition builders, so it can never silently re-grow an owned builder and drift from its sub-model (the Cct-E / Cct-C class of bug) — completing the aggregation plan begun in 0.15.

## [0.15] — 2026-10-08

- **Overview collapsed to a thin aggregator (model refactor).** Shared Ruby-drawing infrastructure (primitives, 38-color palette, model metadata) was extracted to a neutral `tbs_draw.py`, and ~60 geometry builders moved from the overview into their owner sub-models (walkway, IBC, spray-bar, electrical, water, film-plane, light-trap). The overview is now ~13 container-level builders composing those sub-models, so each component lives in exactly one place and the overview can't drift from its parts. See [model-aggregation-plan.md](model-aggregation-plan.md).
- **Electrical model de-drifted + single-sourced (3D).** Every circuit traces from its own colored fuse to its load through single-owner `em` builders — the Cct-C pump distribution, the Cct-E/Cct-C EP feeds, the lighting fixtures + pull switches, the evaporative cooler, and the Fan-B flex were each formerly duplicated between the overview and electrical and are now unified (fixing several drifted positions and a disconnected conductor). Added an EP control-panel redesign (two full-width ply cross-members, surface controls wired from the rear) and external-EP inner-face MC4 string landings. `check_interference` gained conductor-skip + shared-junction fixes that surfaced real crossings; all models now run **0 pipe crossings**.
- **Circuit-G work lighting — corrected + rewired.** The illuminance was restated from bare lumens ÷ area to the honest **maintained ~330 lux** (coefficient-of-utilization + light-loss-factor on the matte-black interior, which adds essentially no inter-reflected light); the design is **4 COB runs** (3 over the tray + 1 corridor) rewired to **12 AWG on a 15A fuse** (led-channel 6→7).
- **Water/plumbing pipe supports + routing (3D).** A full support audit added **P-clips / saddle straps across both plumbing panels, the corridor skid, and the electrical runs** (→ 87 pipe clips + 58 conduit clips; `check_interference` now treats a clip as intended pipe contact). Routing was cleaned up: the tray-sump suction and DV-02 waste rerouted up/around the pinhole wall and over the IBC frame rails; the corridor skid boards raised with the suction valves dropped + rotated into the corridor; grate pipe-clearance cutouts added; and the right-walkway outer beam split into two simply-supported segments over an open corridor bay (no section-gutting notch). 0 crossings across models.
- **Structural — IBC frame + cantilever details.** Front foot plates trimmed off the tote footprint; the front bottom ring-rail lowered + narrowed so the blue trunk clears and the foot bolts straddle it; half-lap hold-down TEK screws seat flush on the arm; the two-segment outer-beam check holds (SF 7.1).
- **Procurement + BOM.** The `interior-ventilation` allowance retired as a double-count of the itemized darkroom ventilation; the Belden U-joint, the pre-keyed 316 rotary shaft, and the square key firmed against datasheets; McMaster/Grainger fastener SKUs locked; plywood consolidated into one cut-sheet schedule + MAXRECTS nesting ([plywood-cut-sheets.md](plywood-cut-sheets.md) — 4 stock sheets, 2 grades, −$148); the parts worklist is down to its last open rows.
- **Diagrams + docs.** Gallery-only diagrams cleared **9 → 0** (each embedded in or homed to an owning report); the three portrait diagrams refreshed to the active film plane (4,389 × 2,094mm, pinhole X=2,454, ~86° × 48° FOV) with a new `portrait-photography.md`; the superseded `film-corner-gimbal` diagram retired in favor of the off-the-shelf U-joint corner; a new Construction nav group added.

## [0.14] — 2026-09-30

- **Hingepanel blueprint review (rounds 1–7).** Reviewed and refined all 17 sheets of the hinged light-trap panel — geometry, dimensioning, labels, cut/section details, and standardized note blocks (`draw_notes`).
- **Electrical penetration box — fabrication blueprint (Sheets 8 + 9).** Added two monochrome single-part fab sheets for the flanged wall-penetration box — a dimensioned face-plate cut layout and a box assembly + wall-mount section — each with a material/finish/tolerance block; corrected a stale §5.4 note (set renumbered to "of 9").
- **Electrical Sheet 8 dimensioning + witness-line convention.** The face-plate fab sheet now traces every stacked dimension to its feature with a dotted witness line, and locates cutouts by edge-distance + internal W×H (round holes stay center-located); the convention was added to `CLAUDE.md`.
- **Diagram-usage audit — every diagram now lives in an owning report.** Mapped all 150 generated PNGs to the reports that embed them and placed the 13 that were gallery-only — headlined by eight film-plane fabrication-detail sheets into the film-plane report, plus the joint studies, Mini-TBS, and the pinhole-wall elevation by kind.
- **Transport-stay lock reworked.** Spread the two wall stays to the frame limits (Z310 / Z2210 → a 1,900mm operator passage) to open the egress gap and lower stay tension; shrank the anchor plates to 150×150 (4× M16 on a 90mm square); and retargeted the plate clamp to the EP plywood backing, opening clearance from a 3mm near-touch to 30mm.
- **Swung-panel door clearance corrected (+59mm → +29mm).** Now measured to the *closed cargo-door inner face* — the ~60mm door leaf sits +30mm inboard — via a single-sourced `CARGO_DOOR_LEAF_T`; the panel still clears, but the headline no longer overstates it by the door thickness.
- **3D drift fixes — cargo panel + tray sump (overview + construction).** Reconciled two overview-model drifts to the light-trap model: the cargo-door panel now draws the correct stepped 40/120 envelope (corner zones + Fan-B band = `PANEL_CORNER_T` 40mm, not the 120mm center thickness they'd drifted to), and the tray-sump pickup moved to Yd104 (`PWP_FILTER_YD`) so it sits under the riser and clears the blue trunk. Cascaded to overview + construction.
- **Construction report reconciled to the 3D model.** Corrected Phase 4/5 step drift (E-stop installs with the interior panel; added the missing Fan-B / chem-shelf step; the light trap split into drum cage / HDPE skins / outer surround + spray bar) and fixed four typos.
- **Sketchfab first-upload papercut fixed.** `push_sketchfab` no longer stamps an all-zeros placeholder uid (which made a brand-new model's first upload fail), and it re-syncs the model title/description to the generator unless they were edited in the Sketchfab UI.

## [0.13] — 2026-09-25

- **Disc holder — buildable 4-sheet drawing set + interactive 3D model.** TBS-PDH: **Sheet 1** general arrangement, **Sheet 2** fabrication blueprints (plate / retaining ring / carrier, fully dimensioned), **Sheet 3** the wall-frame adapter + a section through the container wall (the mount, weld, bolts and the carrier/ring/seal stack), **Sheet 4** the Copal/Compur lens board with a lens cross-section (a straight barrel + integral flange through the board hole, a rear retaining ring clamping the board, glass elements at the barrel ends). CNC-shop tolerance block on the fab sheets.
- **Front board: a fixed pinhole disc holder that also takes large-format lenses** (replaces the tilt-swing front standard and the separate Ø600 pinhole/lens plate). A pinhole is a point aperture — turning or tilting the board only moves where the image lands, it gives no perspective control (that lives in the film plane) — so a movable front standard buys nothing. The front board is a simple **Ø180 × 18mm** plate: a Ø110 scene-side taper narrows to a **Ø72** aperture, and a **Ø82 × 6mm** seat holds an interchangeable **Ø80 × 5mm carrier** — a pinhole board (SS-302 shim, Ø2.17 / 1.5 / 3.0) or, when a sharp controllable optic is wanted, a **Copal/Compur 0/1/3 lens board** (34.6 / 41.6 / 65.0mm holes). A neoprene washer light-seals the carrier; a **Ø120** retaining ring on **4× M6 knurled thumb screws @ Ø100** clamps it for a tool-free 30-second swap; the plate bolts (4× M6 @ Ø150) to a **Ø240 × 6mm** steel wall-frame adapter welded over the corrugation. Front-board cost **$305–$636**.
- **Release + drawing-skill tooling hardened.** `release.sh` no longer aborts at its confirmation
  prompt when run without a TTY (tool shell / CI / pipe) — it proceeds automatically there, still
  prompts an interactive terminal, and honors `RELEASE_ASSUME_YES=1`. The 10-day "Tidy labels" run
  was mined for gaps the drawing skills didn't cover: `skill_diagram_structure.md` gained "write
  label code to be hand-editable" (explicit per-label calls, no placement loops or wrapper
  forwarders) and "current-design-only / single-part-monochrome" content rules, and `tidy_labels.py
  --check` gained two flag-only rules — a dimension baked into a label string that equals a constant
  (the string-embedded hardcode `lint.py` can't see) and a `RETIRED`/"for reference" archaeology
  label.
- **Chem-shelf 3D re-send completed.** The 0.12 chem-shelf redesign (steel frame → 18mm ply-primary,
  1/4-20 tee-nuts, chain stays) had its overview/construction `.skp` re-send deferred; both are now
  re-sent, re-uploaded to Sketchfab, and committed, so the 3D matches the shipped 2D/parts design.
- **Hinged-panel transport lock pulled onto its own Sheet 17.** Sheet 12 was a grab-bag; the transport
  lock now has a focused sheet — general arrangement, the **panel-side receiver lug** (a new fab detail: a
  12mm steel eye lug, Ø17 pin hole dimensioned with edge-distance + centered chain, 6mm fillet-welded to
  the stile), and the near-wall anchor — plus a full spec block. Sheet 12 slimmed to cam-latch + brush
  strip. Lug/plate sizes single-sourced (`LT_STAY_*`); parts `sp-wall-stays` lists the lug.
- **Transport-lock 3D built to match Sheet 17.** The lighttrap model now draws the leaf free-edge
  steel stile (2×2×0.120 RHS, previously only referenced by `LOCK_BOLT`) and two **receiver lugs** as
  plates at right angles to the vertical frame, welded on the **outboard face** (toward the container
  opening) so the panel still clears them when it swings — visible in both DCs. The transport stay now
  runs from the wall eye to the lug pin hole as an angled rod (eye clevis + barrel + hook clevis),
  connecting in the transport position. Lug/stile geometry cascades into `overview`/`construction`
  (both re-sent).
- **Film-plane lift-out: pinhole-end length splice now hides on swing.** In transport the removable
  film-plane beam lifts out and hides, but its pinhole-end **length splice** (the plate joining the beam,
  top and bottom) stayed visible — it was classified into the root-sibling *fixed* rig, which a swing
  `_hidden_formula` never recomputes. Added `"Length splice"` to `corner()`'s `_REM` classifier so the
  splice lifts out with the beam (a swing-DC child). `keep="all"` (overview / standalone film-plane
  model) is byte-identical.
- **Hinged-panel transport-stay wall anchor — 2D detail added.** The wall anchor was modeled
  in 3D (interior + exterior 200×200×12 plate pair + 4× M16 through-bolts) but had no dimensioned 2D detail.
  Single-sourced the plate/bolt sizes to `tbs_constants` (`LT_STAY_*`) and added hingepanel **Sheet 12
  Detail D** (plate front view + bolt gauge + plate-pair section); report §5.2 + parts `sp-wall-stays` updated.
  Also verified the cargo-door-wall EPDM/strip-brush split is consistent across report/3D/parts. Model geometry
  unchanged (constants promoted, values identical) — no 3D re-send.

## [0.12] — 2026-09-10

The light-trap / hinged-panel blueprint round, a build-wide fastener-standardization
pass, the chemistry-prep-shelf blueprint, and housekeeping.

### Light-trap & hinged-panel blueprint

- **Fixed housing redesigned to a weld-free "slide-together" kit.** The extrusion-welded HDPE tube is
  replaced by a mechanical assembly: two 100° arc panels slide into four full-height opening-edge aluminum
  H-mullions, with the sill/header band pieces glued +
  riveted into the mullions' opposite slots — **no welded seam**. The housing skin now extends to the frame
  beams' **outer** faces and blind-rivets directly to them (the rolled rim-angle lap is dropped), notched
  where the two axle beams pass through. Four formed **1"×1"×1/8" 6061-T6 aluminum equal-leg angle** support
  strips run rail-to-rail across each opening so the mullions and caps bolt to
  a member.
- **Floor/roof caps simplified to plain plates; HDPE surround attachment reconciled.** The caps are plain HDPE
  plates riveted to the frame-beam outer faces and to the support strips, with the housing skin butting the cap
  underside on a caulk bead (no cut-out, no neoprene). The HDPE surround is documented as lapping +
  blind-riveting the **drum cage** (which wraps it and is welded into the panel frame).
- **Drum & housing opening edges framed; housing channels moved bonded → rivet-only.** The rotating drum's 80°
  opening jambs gain a riveted 6063-T5 aluminum U-channel (new `ll-drum-channel`).

### Fastener standardization

- **Fastener families consolidated across the build.** A standardization pass cut one-off threads and duplicate
  SKUs: the zinc wall through-bolts unify to a single **M12×70** length (123 bolts; shorter grips shimmed with a
  washer); the **#14 self-drilling TEK** unifies to one SKU; the filter-housing ply-mount folds into the
  **1/4-20** standard (the 5/16"-18 family retired); the tilt-swing board's central **M16×55 → M8×1.0×50** (reusing
  the board's own fine-pitch thread); and the optical-plate mounting bolt is itemized (was a drawing label only)
  and switched to hex. M10 was evaluated for elimination but **kept** as a justified uniform single-CSK family
  (thin light-trap hosts can't take an M12 flat head), and ⅛" blind rivets stay two grip SKUs (no single grip
  spans both lap ranges). The **M5 family is fully retired** (its last use, the chem-shelf ply attachment, moved
  to 1/4-20 tee-nuts).

### Chemistry-prep-shelf blueprint

- **Prep shelf redesigned as a plywood-primary structure.** Removed the welded 25×25×3 steel perimeter frame,
  folding-bracket stays, gussets, and M5 CSK; **18 mm plywood** is now the primary structure with all
  attachments in pronged **1/4-20 tee-nuts**. Added 2 SS chain stays, a bolt-on SS piano hinge, and a reused
  cam-latch; validated by `chem_shelf_load.py` (board SF 44, chain 5.4, tee-nut 20). `SHELF_T` 22→18.
- **Fabrication sheets (Sheets 4–5) added + firmed.** Dimensioned fab-detail sheets: board cut + per-hole
  tee-nut drill positions, hinge cleat + 8 mm backing plates (1:1), and a full fastener schedule. The detail
  firmed along the way: the piano hinge upsized to a **3″ extra-clearance hinge** (14835A77, **+$50**) to give
  the board tee-nut row real plywood edge distance (row moved to 25 mm); hinge screws reconciled to **8** (both
  leaves drilled); the cleat→backing M8 bolts set to **4** (one per hinge bolt); and the backing plates **tap M8
  directly** (no rear access — the loose-nut/weld-nut was dropped). Registered for publish + embedded in the
  report §3.5.

## [0.11] — 2026-09-06

- **Film-plane fabrication blueprint — mechanism-design → shop-buildable (Sheets 1–18).** Elevated the
  film-plane drawing set to a full fabrication blueprint matching the hinged-panel/light-trap standard — seven
  new per-part detail sheets, each drawn from `tbs_constants`, verified against the live 3D model, with cut
  lengths, hole coordinates, weld schedules, and firm part SKUs.
  - *Design corrections (five review passes):* re-spec'd the corner plate from a press-brake ¼ 6×8 plate to
    stock 4×4×¼in 304 angle (−$76…−$135, no forming); lengthened the wall-seat back-plate so both M12 rows
    clear the seat; ACM now butts the frame's vertical leg above the fillet ridge; member sections redrawn as
    single continuous extrusions/angles; wall-seat + far-left-bracket bolts drawn per the head-outside/nut-inside
    convention (with hidden-line X-clearance on Sheet 11); dropped two views redundant with Sheets 3/9; fixed
    the aspect-squashed drill holes; and relocated the perimeter muslin clamp-layout to Operating Manual §2.4.
  - *Fasteners — sourced & fully itemized:* retired the M5 axle-saddle screw → M6×20 (consolidated onto the
    shared `bolt-m6x20`) and itemized every previously-unregistered film-fab fastener with firm McMaster SKUs —
    16× 1/8×3/4in 304 flat-bar saddles, M4 cam-clamp bolt-through, M8 J1/J2 through-bolt + nut (M8×25 for the
    14mm grip), and the ACM→frame stainless self-drilling TEK screw. **+$72 to the FILM section**; costing
    self-check, report parts list, and the diagram gallery all cascaded.
  - *Constants & drift:* wired 4 previously-dead constants (`SKATE_ROLLER_W`, `SKATE_AXLE_LEN`, `XSLIDE_STROKE`,
    `UJOINT_YOKE_L`) + added `FP_RAIL_WALL_T`/`FP_RAIL_STOCK_LEN`, and swept stale constant/report values
    (X-travel 263→257mm, angle 3/16→1/8in, `FP_W`/`PH_X`/`RAIL_SPAN` comments). Phase-0 interference/bolt triage
    found no structural defects (the "7<9" flag is the catalog-fixed McMaster 4040N12 fit).

- **Fastener standardization — inventoried, decided, first cut.** Compiled every bolt/screw/nut/washer/rivet
  from `parts.py` (incl. threads bundled in structural/labor lots) into a design-for-assembly review
  (`fastener-standardization.md`): metric families targeted 6→4 (M5 + M10 to be eliminated), lengths ~12→~7.
  Per-family decisions recorded with their blueprint gates. Executed the one change needing no new geometry —
  **M6 nuts 3→2** (the plain electrical panel-mount nut folded into nyloc; one M6 anti-vibration nut). Surfaced
  two registry gaps (M10, M4 used but not itemized as SKUs) to close at their sheet rounds.

- **Hinged-panel cleanup — drum depth-center single-sourced + report completed.** The 2D hinged-panel
  drum sat 30mm off the 3D: Sheet 3 (drum vertical section) and Sheet 6 (HDPE floor-cap cut sheet) still
  derived the drum depth-center from the pre-resize `BAY_FRONT_X + DRUM_R + 40` (−450) instead of the shared
  `DRUM_CX` (−420) that the 3D, Sheet 2, and light-trap already use — now single-sourced off the constant, so
  2D and 3D agree. The container floor plan's swung-drum ghost was likewise hardcoded at the old −400 center
  (contradicting its own −420 label) — wired to `DRUM_CX`. Embedded the eight missing hinged-panel fabrication
  sheets (8, 9, 11, 12, 13, 14, 15, 16) in the report, so all 16 sheets are now shown. Fixed stale
  drum-height arithmetic in two Sheet 3 comments.

## [0.10] — 2026-09-04

- **New blueprint set — the hinged light-trap panel (cargo-door end).** A 16-sheet fabrication set for the
  swinging cargo-door panel and its revolving-drum light lock: panel elevation, plan cross-section, drum
  vertical section, rotating-transport / swing-clearance plan, interior pull-handle mount, HDPE-surround
  flat-pattern cut sheets + housing-join details, steel-frame general arrangement (interior + exterior
  mirror), pivot-post assembly, Fan-B plywood cut sheet, frame hardware (2× lift-and-turn cam latches +
  transport stay + brush strips), plywood→frame captive-tee-nut attachment, frame→pivot-post connection,
  transport bottom-clearance section, and the fold-down light aprons (incl. the Detail F hinge-line seal).
  The revolving-drum light-lock verification (person-fit + light-tight-at-every-rotation) lives on
  **Light-Trap Sheet 7**. Registered across the gallery / publish / setup / deps / report, drawn to the
  house label + fastener conventions with every dimension carrying an explicit `mm`.

- **Panel design — swing pivot, lighter door frame, fold-down floor-gap seal.** The panel + drum swing
  ~56° about a fixed Ø89 CHS pivot post that carries the panel, so the container cargo-door frame is a
  non-structural **50×20×3 RHS** section (reuses the IBC retaining-bar stock), bolted M10 into the door
  opening with the opening-edge U-channel welded to it. The **217mm** under-leaf floor gap — raised to clear
  the bare walkway cantilever legs through the swing — is closed by two bottom-hinged plywood fold-down
  aprons + a fixed center baffle, sealed by top/edge brushes, 45° chamfer lap joints, and an exterior
  lapping-board + compressed-foam labyrinth over the piano hinge. Two interior lift-and-turn cam latches on
  the opening edge give inward egress.

- **Ventilation Sheet 3 — Fan-B mount.** Fan B rides the swinging panel and bolts to its 18mm ply band via
  captive tee-nuts (distinct from wall-mounted Fan A on M10); added the dedicated mount plan and scoped the
  "identical fans" claim to the fan body. Fan mounts specced to real hardware (Fan-A L-bracket + Tek screws
  around the wall hole; fan-to-duct M5 corner screws; turned-out duct flanges).

- **Light-trap 3D model — full fabrication detail, zero-drift with the 2D.** Bay HDPE side/roof/floor walls
  are the outer skin, blind-riveted on a full perimeter straight to the integrated steel cage posts (Al
  L-angle rails backing the vertical HDPE edges); vertical EPDM baffles close the drum housing↔cage
  side-wall gaps; top/bottom 50×50 cage beams tie the drum cage to the frame; the film-plane fixed left rig
  stays put through the swing (only the lift-out rail removes); the cam latch is an L-shaped lift-and-turn
  handle; and the fold-down apron carries the hinge-line lapping-board/foam seal. Sheet 2 re-based on the
  shared drum/cage constants so the plan matches the model exactly.

- **Reports + single-source reconcile.** The hinged-panel report describes the current design only —
  rev-tags, old-vs-new archaeology, and raw location coordinates stripped from the prose and the injected
  parts specs; American spelling + thousands separators fixed; specs verified (Ø800 housing, the 50×20×3
  door frame vs the 2×2×0.120 panel/cage frame). Every spec change cascaded through `parts.py` / `costing.py`
  and the container / equipment-layout / cost-breakdown reports.

## [0.9] — 2026-08-27

- **Lighttrap Revoloving Drum detaile design and blueprint**
The lighttrap had a light-weight design that defined the major parameters. What was missing was a deatiled design down to the fabrication blueprints for the deatils of the mechanism.
  - **Design:** the drum end **caps are 8mm 6061-T6 aluminum** (bolted 4×M10 stub-shaft flanges), the **shell->cap and housing->frame joints are lap-and-fasten** (rolled 25×25×3 Al rim-angle + 1/8" 18-8 SS blind rivets @ ~60mm + 3M DP8010 bond/light-seal, superseding the extrusion weld), and a **steel welded box cage integrated with the swing-panel weldment** carries the bearings and the fixed outer skin (free HDPE opening edges stiffened by bonded Al U-channels in place of jamb posts). The **drum was resized Ø900->Ø800** (Ø764 drum, ~Ø758 bore) and re-centered to fit the transport-fixed cage; **interior 1,970mm clear** (`DRUM_H_LT` 2,100; cage top 2,217).
  - **Hub (both ends, Sheets 5/6):** cap -> **Ø160 steel stub-shaft flange** -> **Ø75 shaft** -> **SKF 6215-2RS1** -> **Ø240 bearing ring** (upper, isolated Al) / **collar** (lower, steel) -> **Ø240×12 steel mount plate** (ring/collar bolted 6/8×M10 CSK; plate welded to the beam) -> **50×50 axle beam**. The drum **hangs** from the upper bearing (above its cap, below the top beam); the lower bearing **floats** above the bottom beam. Axial retention: inner race by DIN 471 shaft circlips (+ a bolted Ø90×4 **end-retainer plate** on the upper load-bearing shaft); outer race **located** (upper - Ø122 shoulder + DIN 472 ring) / **floating** (lower - plain Ø130 H7 bore).
  - **Seals:** the ≈13mm running gap is closed circumferentially by **4× #4 (3/16") nylon strip brushes** (anodized-Al straight-flange holders DP8010-bonded + riveted to the drum OD at 93° spacing) and axially by **cap<->frame neoprene wiper + silicone bead** top and bottom; a Sheet 7 light-path study proves no straight-through or over-the-top path at any rotation. - **Interior pull handle** (off-the-shelf McMaster 1871A65) bolts to a steel stile that plugs + M10-CSK-bolts to the two Al caps - the pull load lands in the caps, with no fastener through the HDPE wall.

- **Film-plane corner wall-mounts + IBC foot ↔ tray clash.** Resolved
  the film-plane left-bracket + tray/IBC cluster. **Tray clash:** the two FRONT IBC floor feet were shifted
  outboard (derived from the tray edge) so their plate + anchors clear the processing-tray basin — the plate
  spec is unchanged, only the station moves. **Left film-rail wall mounts:** restored the budgeted wall-seat
  **saddles** the redesign had dropped — seat + gusset + **upstand** on the container-facing face (rail bears
  on the inside face, not the outer edge), back-plate lengthened so the gusset welds fully, and the rail ends
  trimmed to butt the plate. The two far-LEFT ends land on the
  Ø89 **pivot post** (it carries their weight) so they get a lighter flange **tie** (interior flange + exterior
  plate + 4× M12) instead — sized to clear the post + roof-mount plate. All wall-bolt **heads sit outside**.

## [0.8] — 2026-08-19

- **Walkway blueprint.** Reworked the walkway into a full fabrication blueprint set. Reworked the cantilevers so the near and far ones use the same fabrication. Added floor bolts to the right cantilevers, clearing the processing tray. Reworked the shared container-wall plates with the film-plane beam and walkway beam. Performed structural validation + IBC/OSHA bracket analysis, which required upgrading the cantilever arms to conform to the standards. Added a grate cut-sheet plan.

- **Walkway F1 → water re-route (branch `walkway-bp`).** Shortening the right walkway (F1) moved the outer
  long beam inboard into the under-walkway pipe channel. Fixed the two clashes it caused: **#1** the 4 ribbon
  lanes (`RIBBON_LANE_X`) were hardcoded for the old wider channel — now **derived** from the inner-outboard..
  outer-inboard beam gap so they can't drift again; **#2** the near-corner SV-01/DV-02 risers were speared by
  the end-beam butt-line inset — the **near RWk end beam is un-inset to Yd0** to clear them. (Two pre-existing
  under-corridor clashes — recycle×J6-plate, lines×IBC-frame-rail — are logged in TODO, not from this work.)

- **Sketchfab re-upload automated (in-place, hands-free).** The manual "re-upload each `.skp` to Sketchfab"
  step at the end of every model cascade is now scripted. `push_sketchfab.py` uses `PUT /v3/models/{uid}` to
  replace a model's geometry **in place** — same URL, viewer settings/materials/name preserved — instead of the
  old create-new-model-and-delete-old dance (which reset viewer settings each time). A single-writer guard
  refuses to push unless the live doc is the saved `<name>.skp`; legacy behavior stays available behind `--new`.
  Validated end-to-end (a scratch box→box+cylinder lifecycle and a real overview push to its existing UID).
  A wrapper — `send_model.py <name> --send --push` — combines the rebuild + push in one command: it delegates
  the build to the model's generator, then (token-gated) offers to push *after you validate*. It prompts in a
  terminal and skips safely with a note in a non-interactive shell, so an agent can't push unvalidated geometry.

- **3D models: single-owner dedup pass + a ratchet gate.** Components were being re-implemented in more than
  one model generator (the drift behind "the detail is right in one model, wrong in another"). Added a `lint.py`
  **ratchet gate** — no component name may be emitted as a `ruby_*` literal in >1 model file — and consolidated
  4 clusters to a single owning builder each that the other models call: **electrical** (em owns cable trunking,
  inverter box, master switch — overview's full-length trunking corrected to em's fitted extent), **Fan B box**
  (lighttrap), **processing tray** (overview owns the sloped pan; the spray-bar model now shows the *same* tray
  ghosted instead of a flat copy), **walkway Far/Near decks** (walkway model). 17 cross-file duplicates → 5,
  and the 5 are documented (2 permanent context ghosts + 3 real drifts the audit surfaced: cargo-door panel
  thickness 120 vs 40 mm, sump-pickup Yd 155 vs 104, and the mini-tbs scale-toy wall — all tracked in TODO).

- **Process: attack the orientation-rework class (retro follow-up).** A two-release retro found the biggest
  rework driver is fastener **orientation/interface** — bolts dimensionally correct but pointed the wrong way,
  through the wrong face, wrong length, or too near an edge (the J2/J7 3 mm-edge flaw, "bolts projecting past
  the plates"), caught only when a render was eyeballed. Three concrete fixes: (1) **`check_interference.py
  --bolts`** — a read-only lint that, for every structural grip bolt, finds the members its centerline pierces
  and flags EDGE (< 1.5·D), FLOATING, PROJECT (prototype; 15 flags on overview incl. a real J6 top-bolt edge);
  (2) **`skills/skill_fastener_convention.md`** — codifies the `ruby_bolt` axis/head/nut sign convention + the
  edge-distance/grip/accessibility rules so builders stop guessing; (3) **`manifest --update <name>`** now scopes
  to the named model(s) instead of rewriting every hash (it twice clobbered un-sent models' hashes this session).

- **3D-model hygiene (post-0.7).** Three drift/readability items off the tracker: (1) **retired the dead
  `ibc_rack()`** — the old single-portal frame builder (X4734), dead in the live model but a drift risk, moved
  out of `generate_sketchup_model.py` into its sole consumer (the archived right-cantilever study) so overview
  can't silently revert to the pre-redesign frame; (2) **fixed the real J6 clash** — the walkway cantilever-arm
  rear backing plate dipped ~10 cm³ into the corridor bottom X-rail at each front upright; raised its bottom to
  butt the rail top (Z62.8), moment joint untouched, `--solids`-verified gone on the live model; (3) the RWk end
  beam↔long-beam butt was already resolved — narrowed the remaining seam-audit sliver (long-beam ends ↔ wall
  cleat) for a walkway-open pass. Cascade: `ibc_cantilever_arms` re-sent to all 5 models (ibc-stack / walkway /
  construction / water / overview — saved + uploaded); `manifest --check` clean.

## [0.7] — 2026-08-17

- **IBC bar-restraint redesign — J2/J7 L-cleats + single horizontal M12×65 (edge-distance fix), full cascade.**
  The front retaining bars previously bolted VERTICALLY through the 20 mm-wide face of the 50×20 RHS, leaving a
  Ø14 hole only ~3 mm of edge. Redesigned **both** bar ends (corridor J2 + wall J7) to the same detail: the bar
  **drops into an 8 mm-plate L-angle** (welded to the upright / wall backing plate) and a **single horizontal
  M12×65** runs through the L's vertical leg + the bar's tall 50 mm web — ~18 mm edge. Retaining bars doubled to
  **2 per tier (8 total)** for the EN 12195-1 loaded-transport case; wall hangers **inside-aligned** to the
  corridor face (not the back surface); D-rings repitched **clear of the cleat legs**; **16 nut-side backing
  plates** added. Cascaded end-to-end: frame Sheets 1–6 + the Plate Fabrication Schedule, all **five** SketchUp
  models (ibc-stack / water / overview / construction / film-plane re-sent + uploaded), `parts.py` (M12×65 ×16 +
  `ibcf-cleat-backing` ×16), `costing.py`, and `ibc-stacking-report.md`. Interference re-audit against the live
  model confirms the redesign **adds no new clash** (all 10 remaining are pre-existing pipe-routing).

- **J6 walkway-arm → corridor-upright joint firmed.** The cantilever-arm end connection went from 4 bolts to
  **2 (a central vertical column)** on a **65×130 end-plate** with a simple 5 mm fillet all round, and the arm
  uprights now seat on their foot plates. Flagged the one **real** residual clash — the lower J6 bolt vs the
  corridor bottom X-rail — for a post-release 3D fix (notch the rail / drop its start).

- **IBC 2D diagram-standard pass — units, leaders, and outlines.** Swept the whole IBC frame + plate set to the
  drawing standards: **`mm` on every dimension** (de-crowded the sub-30 mm micro-dims to notes), **re-targeted
  Sheet 1 leaders** after the 2-bars-per-tier change (they had anchored in the empty gap between the paired
  bars), redrew the **container wall as a full-height ghost outline** (matching the tote outlines) and dropped
  the stray beam-tip wall boxes on Sheet 6, plus an editorial + tidy-labels tidy across the set.

- **IBC Frame Blueprints (rollup).** The above sits on a broader blueprint push over this cycle: bar-end cleats
  moved to the outside edge, the 2-ring / 8-weld map (Sheet 6), notch-TEK detail (Sheet 5), the member cut
  list, and TEK screws securing the cantilevers to the walkway frame.

- **NEW tooling — 3D readability seam audits (`check_interference.py --solids / --pipes / --seams`).**
  Two READ-ONLY, advisory passes against the live model that surface a *drawing* defect (distinct parts
  rendering as one fused piece because no seam shows), distinct from a clash. `--solids` lists same-color
  solid↔solid interpenetrations (3-axis overlap — a member run *through* another, not a butt) above a
  volume threshold, each tagged `weld` (leave) or `BUTT?` (bolted/cleated → butt at the mating face).
  `--pipes` flags pipes driven through the full thickness of a panel/wall/plate slab with no drilled-hole
  seam (fix: collar ring, or split to butt). The butt-vs-weld convention is codified in
  `skills/skill_model_consistency.md`. (The per-hit geometry fixes are a triaged follow-on — TODO.md.)

- **Half-lap hold-down — #14 TEK screw per lap (Sheet 5 detail + model + parts).** The long beams sat on the
  arm's bearing seat by gravity only; added a positive fastener so they're secured. One **#14 self-drilling TEK
  screw per half-lap** (4 total: 2 arms × 2 crossings), driven **from the underside** through a Ø7 clearance
  hole in the beam, self-tapping into the **solid arm** above (anti-lift/anti-slide; the head sits in the
  ~6.6 mm gap and clears the traveling spray beam). New **HALF-LAP HOLD-DOWN section** on Sheet 5 (hatched arm
  on top / beam with the hole below / screw from underside), 3D model gains the 4 screws, `parts.py` +
  `walkway-arm-holddown` (4× #14 TEK + washer), costing +$2/$3/$4, report §3.4 note.

- **Walkway cantilever arm → SOLID 2×1 flat bar + rebalanced half-lap notch (structural fix + full cascade).**
  A review flagged the arm's half-lap notch as dangerously thin. Root cause: the arm half-laps over **both**
  right-walkway long beams, and a notched **hollow** tube opens into a weak channel (the un-notched LEFT
  cantilevers can stay tube; this one can't). Added the missing check — `ibc_frame_load.arm_notch_check()`
  computes the moment at each notch (worst case = full arm load at the tip): outer notch **334 N·m**, inner
  **31 N·m**. Fix: the arm becomes a **solid 2×1 flat bar**, and the notch is **rebalanced to the moment** —
  deep arm notch at the tip (low moment, arm keeps 5.4 mm / inner beam keeps 20), and at the post end the
  **outer beam** takes the deep notch so the arm keeps 16 mm (**SF ≈ 1.6**). A continuous-beam check
  (`outer_beam_frame_check`) firmed the outer beam: its thin 9.4 mm notch is a **bearing seat** (a thin
  channel can't carry the support hogging), so the beam spans simply-supported on its **full section — SF ≈ 7,
  ~2 mm** deflection under a person. Cascade: 3D model (`_rwk_xbeam` solid X-segments + per-crossing
  split, `_rwk_long_beam` split param, `ibc_cantilever_arms` J6 clamp→end-plate), `parts.py` (arm split out
  as solid bar + J6 end-plate hardware: 8× M12×100, 4 plates, 8 crush sleeves; −4 clamp bolts), costing
  reconciled (+$62/$85/$108 walkway), Sheet 5 + report §3.4 updated. (3D `.skp` re-send to follow.)

- **Fix — walkway Sheet 6 (floor-leg cantilever): post drawn over the anchor holes.** In both VIEW A
  (section) and VIEW B (plan) one of the two M10 anchor columns fell under the 50×50 post footprint —
  unbuildable (can't drive a floor anchor through the post). Both anchor columns now sit **outboard of the
  post** in each view, using one shared formula (`fx0+14`, `fx0+fl-post-14`) so the section and plan agree.

- **NEW — IBC frame Sheet 5: walkway cantilever-arm fabrication (`ibc-frame-sheet5.png`).** The 2 walkway
  cantilever arms that hang off the IBC front uprights are now drawn as a fabrication sheet in the IBC-frame set
  (keeping all the IBC-frame metal together rather than deferring to a separate walkway blueprint). The arm
  crosses **both** right-walkway long beams (`RWK_BEARER_XS`), so it has **two** half-lap notches, not one.
  Three views: a fully-dimensioned VIEW A side elevation (notch widths + gaps 50.8 / 198.4 / 50.8 / 25 → reach
  325, half-lap depth 20 notched of the 25.4), a PLAN VIEW showing each notch as a full-width half-lap (beam
  width 50.8), and an END-PLATE / rear-backing-plate detail (70 × 130, 4× Ø13 for M12 at 30 × 90 pitch, with the
  arm weld footprint shadow-marked). Sheet count bumped to OF 5; registered in the gallery / publish.sh /
  setup_docs / dependencies.yml and embedded in report §3.5 + §8. The two "detailed in the walkway blueprint"
  notes re-scoped to point at Sheet 5. (2D only; the 3D ibc-stack arm + full model cascade to follow.)

- **NEW — IBC frame load-case sheet (`ibc-frame-load-case.png`).** `ibc_frame_load.py` gained a `--png` render:
  a one-page load-case drawing — the transport load-path elevation with the EN 12195-1 arrows (0.8 g fwd /
  1.0 g down / 0.5 g lateral), the method box (coefficients, f_s, μ, the blocking inequality, both fill
  states), and the full demand/capacity/**SF matrix** for every restraint element (bars with/without the mat,
  wall-hanger + cleat bolts, wall bearing, lash strap, walkway-arm clamp, upright) — all driven from the same
  `compute()` the validation table uses. Registered + embedded in report §3.4. Completes the IBC-frame
  blueprint's visual set (the film-plane Sheet 10 analogue).

- **Rear-panel + pipe-run brackets: welds → TEK screws (W6/W7 → J8/J9).** The two light bracket-to-post
  joints are no longer welded — they attach with **2× #14 self-drilling TEK screws** each, so the brackets
  bolt onto a **pre-welded, pre-painted frame with no hot work** and stay adjustable (they carry only light
  static loads; the load-bearing bar cleat stays welded, W3). Weld schedule drops W6/W7 (W8 ribbon-beam →
  W6); fastener schedule gains **J8** (rear-panel bracket, 12) + **J9** (pipe-run L, 24); Detail D/E redrawn
  with the TEK screws; Plate 5/6 "weld leg" → "screw leg". Added a `bracket-tek-screws` part (36× #14, 410 SS,
  +$11/$20); the two bracket specs de-welded; costing reconciled.

- **Plate schedule — fuller hole dimensioning, Plate 3 redrawn, stock standardized, J7 reverted to 1.**
  Plates 4/5/6 carry BOTH L-legs' outside lengths on the L-section end view + a hole-center dim on the
  drilled-leg face; Plate 2 gains a hole-center-to-edge dim; the Plate 5/6 hole-size note moved to Sheet 2.
  **Plate 3 (wall-hanger pocket) redrawn** into two proper **FACE views** — back-plate + seat/fillet face
  with the drill holes dimensioned. The pocket **back-plate + seat standardized to 60 mm** to reuse the
  Plate 2 backing stock (were 67/59). **J7 reverted to 1 centered bolt/bar** (from 2, 16→8 M12×40, −$12):
  the 2nd was redundancy not strength, and at the wall the pocket + the fixed 2-bolt corridor cleat already
  stop the bar rotating — one centered bolt also clears the seat edges cleanly. Detail A + report §3.5 + costing updated.

- **IBC frame Sheet 4 — detail-correction sweep (B/D/F + tone).** DETAIL D redrawn per the sketch as a
  welded **L-bracket** off the post with the rear panel bolted to its upstand via an **M8 hex + washer into a
  pronged tee-nut** — and the tee-nut moved to the ply **back face** (bolt tension pulls the flange against the
  wood, the correct orientation). DETAIL B cleat bolts now span the bar+cleat stack exactly so head/nut seat
  **flush** (no exposed shank). DETAIL F elevation bolts shortened to bear on the clamp-plate faces (were
  projecting past the plates). Steel fills **lightened to sheet 3's tone** for readability.

- **NEW — IBC Plate Fabrication Schedule (2 sheets).** `generate_ibc_plate_schedule.py` draws every plate in
  the IBC/corridor metal **1:1** (with a 100 mm scale bar) so a shop can cut and drill each: Sheet 1 —
  structural plates (IBC foot 150×150×12 / 4× Ø14 @ 100 sq PCD; wall-hanger backing 60×205×8 / 2× Ø14 @ 169;
  wall-hanger pocket, folded 4 mm, J3 + J7 holes); Sheet 2 — angle brackets (bar-end cleat, rear-panel tab,
  side-panel pipe-run L), each as an L-section end + a drilled-leg face with hole Ø, center positions from a
  datum edge, thickness, material, and qty. Hole positions are the diagram-of-record; sizes trace to the foot
  constants + the current corridor model (deliberately NOT the shared `FP_CORNER_SEAT_*`, which is the film-plane
  corner-seat spec). Registered in the gallery / publish.sh / setup_docs / dependencies.yml and embedded in
  report §8.

- **IBC frame Sheet 4 — DETAIL F: walkway arm → front-upright connection.** Added the sixth detail inset:
  how each right-walkway cantilever arm attaches to a front corridor upright. Corrected from an assumed
  weld to the ACTUAL design (per `ibc_cantilever_arms`) — a **bolted clamp**: 2 clamp plates wrap the
  upright + 2× M12 through-bolts at two Z levels (no weld). Reclassified the connection across the whole
  blueprint: `ibc_frame_load.py` now checks it as a 2-bolt clamp (couple over the ~37 mm bolt spacing,
  **SF 3.8**, up from the SF 3.3 weld estimate); report §3.4 (clamp, not weld), §3.5 (new fastener **J6**;
  **W9 removed** from the weld schedule), and §8 (Sheet 4 now A–F). Clamp hardware is procured with the
  walkway-arm assembly (walkway blueprint), not double-counted in this frame's BOM.

- **IBC detail sheets consolidated + corrected per review.** Fabrication details now live on a single sheet
  (`ibc-frame-sheet4`), reworked per feedback: DETAIL A hanger as a SECTION (bolts through the backing
  plate + wall + pocket — not the bar; vertical pair 50 mm clear; standard bolt-in-section symbols),
  DETAIL B cleat as a section with vertical bolts, DETAIL C two lash rings each on its weld plate with
  ring-pitch/bar-end dims + a jagged bar break, DETAILS D/E captive tee-nut as a rectangle + countersunk
  screw. `ibc-stacking-sheet2` repurposed from duplicate fastening details to a **securing arrangement**
  (the 8 lash-point locations + strap routing — the rigger's plan; construction → Frame Sheet 4), dropping
  the operational ratchet-buckle close-up.

- **IBC equipment panel top dropped to open the Fan A air path.** The corridor equipment panel (18mm
  rear ply + 25mm pump-mount shirt) was capped at Z2191/2256, blocking airflow through the panel to the
  sealed-end Fan A exhaust. Dropped **both plies to Z1900** — the underside of the Fan A baffle window
  (Z1900–2100) — so the corridor is open across the fan. New driftproof `PANEL_TOP_Z = FAN_A_H −
  DUCT_HEIGHT/2` (was a stale `DV_Z + DVB` tie to a DV-02 that Phase-2 relocated to the pinhole-wall
  skid). The **top pair of welded frame bolt-tabs** ("Rear-panel bracket") dropped 2176→1780 to sit
  under the new panel top. Also corrected the rear-panel ply label marine→exterior (dry backing, per the
  plywood rule). In the water model the corridor panel is now drawn **solid in every scene** (un-muted +
  the redundant "solid" LOD duplicate dropped, its orphan tag purged) so the shirt/backing read as a
  solid backdrop rather than the faint 0.18-alpha ghost. Re-sent the 6 models that draw the shared
  corridor frame/panel (overview, water, walkway, construction, film-plane-mechanism, ibc-stack). No
  BOM/cost change (same sheets, cut shorter).

## [0.6] — 2026-08-13

- **Film-plane LEFT edge pulled inboard of the pivot hub (`FP_X_L` 150→260).** Resolved a hard
  clash found once the detailed corner was in the light-trap: the backing-side carriage rode straight into
  the swing-pivot hub. Resolved by bringing the film plane inside the swing-pivot.
  Costs ~110mm image width (`FP_W` 4499→4389, active area 101→99 sq ft); the
  now-asymmetric plane re-centers the pinhole (`PH_X` 2399→2454, +55mm). Cascaded to facts/CLAUDE.md optics
  table, 11 diagram generators, and 8 SketchUp models. NB: the removable-rail lift-out STAYS — the inboard
  move clears the pivot region but the panel's long swing arc still crosses the rail in the near/removable
  zone (Yd ~1950–2066), so that section must still lift out for transport.

- **Film-plane corner mechanism — definitive engineering blueprint (milestone template, branch
  `corner-eng-design`).** Upgraded one corner from arrangement-schematic to fabricator-ready, driven
  from `tbs_constants` so it can't drift: sheets 3/4/8/9 dimensioned (skate roller ODs + 40mm pitch;
  rail wall-flange bolt pattern; cross-slide bar section/travel/gib/UHMW; U-joint envelope Ø19.1/68/bore
  9.53/±45°, J5 hole pattern, L-plate 6×8 bend); **J1–J5 fastener schedule with torque/class/washer/locker**
  (M8 24 N·m, M6 10 N·m, setscrews ~2.5 N·m); a **datum + tolerance scheme** (datums A/B/C + GD&T). Firmed
  the load (162 N/corner, section SF 4.5/27) and, to hold ±40°/±28°, grew the cross-slide bar (+$135 film).

- **Stainless-grade reconciliation (304 vs 316) — system-wide policy.** The cyanotype wash has no
  chloride, so 316's pitting resistance is unused → **304 (A2) is the default** for all wet structural
  stainless; 316 is metallurgically unneeded (kept only on the tray seam bolt by choice). Codified as a
  policy block in the `parts.py` registry header. The actual corrosion gap was zinc fasteners in wet zones,
  so upgraded `bolt-m6x20` (×2) + `bolt-m8-fixing` → 304 A2-70; the M12 structural through-bolts keep
  Grade 8.8 zinc (strength + exterior inspectable heads). 410 self-drillers + chrome-steel bearing kept.

- **Film-plane corner — Phase-1c load case computed + decided → Sheet 10.** New `fp_corner_load.py` (driven from
  `tbs_constants`, renders `film-plane-sheet10.png`). **C2** verifies the cross-slide travel: Z (tilt ±40°)
  = 245mm and X (swing ±28°) = 257mm exactly match `XSLIDE_Z/X_TRAVEL`. **C1** the per-corner load (W/4 =
  124N) → X-slide bending safety factor — bar orientation is decisive, **DEEP** (38.1mm in the load
  direction) SF≈10, **FLAT** a marginal 1.7 (fails at ×2). **DEEP** was chosen on this basis.

- **Film-plane blueprint: Sheet 7 upgraded from system-arrangement to fabricator-grade GA.** Added the
  frame-fabrication content a shop needs: DETAIL A corner joint (45° miter + TIG fillet, per the joint
  decision) with the 2"×2"×3/16" 6061-T6 angle callout; the ACM backing strip layout (4 vertical Dibond
  strips, 3× 1219 + 1× 732 mm, 3 butt seams, splice-battened); and the 58× nylon-spring-clamp stations
  @ 150 mm (top + 2 sides).

- **Model `.rb` retired from git → `dependencies.yml` source_hash manifest; Sketchfab UID
  consolidated.** The 10 generated SketchUp `.rb` were committed only as a diff/staleness proxy for
  the binary `.skp`; they're now gitignored, replaced by a per-model `source_hash` in
  `dependencies.yml` — `sha256` of the regenerated, identity-stripped, float-normalized `.rb`
  (`src/generators/manifest.py`; `lint.py --verify-all` recomputes + compares, `manifest.py --update`
  refreshes). Same drift tripwire, no expanded Ruby in the repo, and immune to the float-noise that
  spuriously flagged the old byte-diff. Also folded the model registry into `dependencies.yml`: each
  model now carries its `uid` + `embed_files` there as the single home (generators read the uid via
  `ov.model_uid()` instead of hardcoding it; `push_sketchfab.py` reads/rewrites it), resolving the
  UID drift (it lived in both the generators and the 6-of-10 `models/sketchfab.json`, which is now
  retired). New `lint.py` gate: models must declare a valid uid/embed_files/source_hash.

- **Pump-run support-detail fabrication sheet (#29 follow-up).** New `generate_support_detail.py`
  → `support-detail-sheet1/2.png`. Sheet 1 = face-on board elevations (far / near / near-upper —
  18mm ply, 4 L-brackets each, risers + P-clip rows, fully dimensioned); Sheet 2 = the L-bracket
  flush-mount plan section (post inner face → 6mm weld leg → 45mm landing leg → ply seated flush,
  fastened with an M6 countersunk flat-head screw into a captive pronged tee-nut), a P-clip
  cross-section, and a fabrication schedule (3 boards / 12 brackets /
  39 clips). Geometry imported from the `cp` model constants so it can't drift. Embedded in
  plumbing-report §5.3; registered in the gallery, publish, setup_docs, and dependencies.yml.

- **Pump-run support boards in the IBC plumbing corridor (#29 follow-up).** The cantilevered pump
  risers on the two corridor side walls now land on **three 18mm ply boards** (far wall + lower and
  upper near-wall boards), each recessed **flush**
  in the window between the front & rear side-posts (399mm wide) on **welded steel L-brackets** (one
  leg welded to each post inner face, the ply bolted to the landing leg — the rear-panel method), with
  the risers held by **cushioned P-clips**. The **same P-clip method was extended** to the **drain-riser spine**
  (the 3 gray waste risers — X4 waste / DV-02 / DV-01→merge) and the **filter-skid panel** (the
  3 vertical runs — DV-02→F1 + tray-sump→P-04, F3→SV-01 already there —
  plus the horizontal runs: brown ± ACC-02 flush, and standoff clamps on the blue ± SV-01 and the
  brown DV-02 row). **Operability + review pass:** BV-03 handle rotated to −X (cargo door); a second
  **upper near board (Z1260–1950)** backs BV-02/BV-06 + the brown P-05 (Z1300) and gray P-03 (Z1902)
  horizontals; BV-02/BV-06 handles rotated +Yd into the corridor and their loops pulled to the
  **walkway edge (X4770)** for reach, labels moved to the valve centers on the operator side;
  spine far-side X-port lines (P-05→X3, P-03→X4) clamped; the DV-01→IBC-3 tote entry dropped to
  Z1080 with the flange seated on the cage edge and the run simplified (straight in, no drop-jog).
  **BOM/cost:** 3 ply side boards (cut from the
  corridor 4×8 offcut — no added ply), 12 welded L-brackets, 39 cushioned 3/4" P-clips →
  **+$33/$46/$61 water** (grand total $26,024/$30,492/$37,028).

- **SketchUp `--send` memory-bloat investigation (tooling, not published).** Ran a full investigation
  into the SketchUp process ballooning over repeated `--send` (TODO tooling item). Falsified the
  "Ruby allocations not freed" hypothesis empirically (isolated `TOPLEVEL_BINDING.dup`, flat Ruby heap
  across 12 re-sends, zero globals/constants/closures, `purge_unused` clean); root cause is SketchUp's
  **C++ allocator retaining freed pages** (not reclaimed by GC/purge/File>New — only a restart clears
  it). No code fix; mitigation is workflow (restart during heavy send sessions). Written up in
  `sketchup-memory-investigation.md` (repo-internal, not a TBS artifact). Follow-up hardening:
  added `materials.purge_unused` to the two water builders that lacked it (now standard across
  all 11 generators, self-cleaning orphan materials each rebuild); `layers.purge_unused`
  deliberately not added (the existing `keep_tags` prune is stricter and scene-safe).

- **Spray-beam removal cycle (#28) closed as no-lift / park-and-roll.** Decided against a lift-out
  mechanism: the muslin loads by parking the gantry at the near end and rolling the beam back over
  the laid fabric (report §4.2), and beam service is via the right-walkway grate (§4.3). Verified the
  **9mm beam-to-floor gap** from the constants (Ø32 wheel radius 16 − 7mm bracket drop, constant across
  the traverse) → **~8.5mm over the 0.5mm muslin**, wheels running outboard on bare floor.

- **Structural sections re-specced to stock imperial tube (#26) + mid-span support confirmed (#27).**
  The walkway/floor-leg/IBC/brace members were carried in metric-nominal sizes that aren't sold in the
  US. Re-specced to confirmed stock: the shaved right-walkway long beams, the 2 mid-span center arms,
  and the 5 floor-leg arms → **2×1×0.120in steel** (2×⅞ is non-stock — MetalsDepot/Metal Supermarkets
  carry only 2×1; $6.35/ft bulk); the IBC frame, film-plane brace, floor-leg posts, and swing/hinged-panel
  frames → **2×2×0.120in** (50→50.8); the tray bearer → **2×2×0.125in 6061 Al**. 2×1 is *deeper* than
  2×⅞, so the arms get **stronger** (SF≈2.5 vs 2.1) — Option B keeps the deck height, trading 3.4mm of
  spray-beam clearance (15→11.6mm). Real 2×1 pricing corrected the RWK frame (+$107/+$123
  walkway; the old $28–40 was a guess for a non-stock section); grand total → $25,991/$30,446/$36,967.
  8 diagrams + 6 model `.rb` regenerated (`.skp` re-send pending).

- **Braided flex on both ports of every pump (#29).** Extended vibration isolation from inlet-only
  to **both the suction and discharge** of all five pumps — a braided ½" jumper de-couples each pump
  from the rigid PVC run so vibration can't fatigue-crack a solvent-weld joint (P-04's suction is the
  1" tray-drain hose → 9 new ½" jumpers). Shown on the water-system P&ID (a flex coil on both ports
  of P-01…P-05); BOM adds the 3rd braided length + **18× ½" barb couplings** (Rain Bird BC50-20) +
  **18× SS clamps** (Everbilt 671255E), **+$55** water. Plumbing-report §5.2 made explicit.

- **Ball-valve sourcing + BV-05 spray selector re-designed as two 1/2″ valves.** The five 1/2″ 2-way
  isolation valves (BV-01/02/03/04/06) re-sourced Banjo V050FP → **Grainger 803HZ1 at $24.14** (from
  US Plastic $44.27, **−$120**). No 1/2″ 3-way L-port is stocked (only 3/4″ Banjo V075BL $72.88 +
  reducers), so **BV-05 became two 1/2″ valves**: **BV-05a** (3-way Blue/Brown selector, reuse the
  #22365 divert valve) + **BV-05b** (2-way spray on/off, **wall-mounted** above the selector, off the
  moving spray-bar pole) — all 1/2″, no reducers, no L-port OFF-detent risk, ~$37 under the L-port
  (net water cost this pair: **−$96**). Modeled in all four 3D models (water/overview/construction/
  ibc-stack); plumbing report §4.1 rewritten. The **overview** opening camera was also turned 180° to
  look into the container from the far wall.

- **Sump→P-04 suction re-routed off the pinhole wall.** The tray-drain suction ran as a tall riser
  straight up the pinhole wall (a clash); it now rises only ~150 mm above the walkway deck, turns 90°
  toward the skid, runs above the walkway, then a second 90° turn up into P-04 at the skid.

- **Muslin re-cut to fit the washable tray; spray-beam lift-out resolved operationally.** The muslin
  is now cut to the **washable tray area** — **4,359 × 2,000 mm** (`MUSLIN_CUT_W/H`), narrower AND
  shorter than the film-plane ACM+frame (4,499 × 2,094) so it lies flat clear of the side rims and the
  near-rim sump well; the tray, not the optics, is the size constraint (captured print ~94 of the
  101 sq ft plane; muslin yardage 388→360 yd, still 3 rolls, no cost change).

- **Spray-bar + processing-tray redesign — full-width beam, center-draining tray.** The spray beam
  went to a **full-width 1½×1½×0.062″ square tube with 44 nozzles** (from the short 40×25 section);
  the tray floor was re-sloped to a **Yd-only 1:200 fall** (far rim high → near rim low, level across X)
  feeding a **near-rim gutter that itself falls 1:200 in X to a single center sump well at X=2399**
  (replacing the old IBC-corner drain). The sump pickup **pops up through the walkway on a vertical
  riser**. Cascaded through the constants, every 2D sheet, and re-sent every affected 3D model
  (overview / spraybar / walkway / construction / ibc-stack / water).

- **Walkway support shaved to 2×⅞″ for spray-beam clearance.** The right-walkway long-beam and the
  left floor-leg arms dropped 40×40 → **2×⅞″** (soffit Z80/75 → Z93) so the full-width beam clears by
  ≥15 mm. (Follow-up mid-span stiffening is tracked in `TODO.md`.)

- **Phase-2 water topology — the tray drain now feeds the filter train.** Re-plumbed so tray-drain
  water is **filtered before returning to the totes**: **P-04 (tray-drain) relocated from the corridor
  to the pinhole-wall filter skid** (P-04 → SV-02 → 3W-DV-02 → F1/F2/F3 → SV-01 → 3W-DV-01 → IBC-3
  recycle / IBC-4 waste), and **P-02 (recycled-spray) took P-04's corridor slot** (P-02 → ACC-02 →
  3W-BV-05 spray selector). Blue supply isolated; the recycle loop closed. The Sheet-1 P&ID schematic
  was redrawn to match, and water.skp rebuilt (skid-panel reorg, ribbons routed onto the ply,
  3W-BV-05 dropped clear of the aperture).

- **BOM / cost reconciliation.** Added **ACC-02** and the **pinhole-wall filter-skid backing ply**
  (exterior grade, not marine) to the registry; reconciled the `project-cost-breakdown.md` §5
  water-system table to `costing.WATER` (fixed a positional-fill row-shift that broke the table
  arithmetic). Single-sourced the skid constants, SV-01's raised height, and the muslin cut size.

- **Tooling / process hardening.**
  - **Cascade tracking now follows the module-import graph** — a model that reuses another module's
    builders (e.g. `water.skp` via `import generate_sketchup_model`) inherits its constant deps, so
    the `--cascade` re-run list catches builder-reuse models the old grep scan missed.
  - **Pipe-crossing audit enforced by a lint gate** — `check_interference.py` detects crossings by
    centerline distance (no more join false-positives) and a commit gate blocks a reroute unless the
    interference report is refreshed.
  - **Water model normalized** — `--save` now writes a committed, deterministic `water.rb`, so
    `lint --verify-all` byte-verifies it like the other nine models instead of nagging "re-send
    manually" every run.

- **Materials.** Black ACM (dibond) re-sourced to Central Coast Plastics after Curbell couldn't
  supply (price TBC). Muslin set to the image plane exactly (no hem).

## [0.5] — 2026-08-02

- **Part/SKU reconciliation.** Major rework and reconcilaition of all the parts that need to be ordered to construction the poject. This required some rework of systems to accomodate what could be ordered vs. what is theoretically possible. All priced and firmed up in the registry to get a more concrete costing. Until we have a full set of blueprints, the fabrication estimates will need to wait, so this is still an unknown in the overall costing.

- **Fastener BOM decomposed into bolts / washers / nuts for ordering.** Split the 11 bundled
  "bolt + nut + washer" kit lines into separate component parts, using **shared keys** so nuts and
  washers total **by size + type across the whole build** (M12 flat washers **220**, M12 plain nuts
  **110**, M5×16 CSK screws **184**, …) while bolts stay itemized **by size × length**. The master
  BOM's fastener section now reads as a purchasing block.

- **Muslin clip re-design**. Removed the bespoke clamp design and replaced it with off the shelf spring loaded quick-grips.

- **Right-walkway muslin-rod / beam clash resolved by cranking the inner cantilever beam.** The muslin's
  rigid bottom rod must drop straight down at the tray edge through the muslin-drop notch,
  but the inner long beam of the cantilever rectangle sits directly under it. Rather than cut the beam at
  mid-span of its ~1.1m end bay, the inner beam is **cranked outboard 100mm** (the full notch depth) over
  the notch with ~100mm angled ramps each side. Sheet 3 (Detail A) shows the crank + rod
  slot; report §4.1 + docstring updated. No new parts.

- **Walkway decks reworked to continuous cut pieces** — bump-out & punch-out now integral, not
  butt-jointed add-ons.** The near-walkway EP/battery bump-out and the left lift-out's drum-exit
  punch-out were each modeled as a *separate* box butt-jointed onto the deck — which reads as
  "needs its own support." Both are now **one continuous L-cut** (new shared `near_fixed_deck_grate`
  + `left_liftout_grate` prism helpers), matching how they're cut from flat GRP stock: no mid-deck
  joint at either widening. The muslin-drop notch folds into the same left piece. Only the four
  corner joins and the **one unavoidable near/far sheet seam** (molded GRP tops out at 3′×10′, and
  the near run is ~3.9m) remain as joints — the seam is placed away from the bump shoulders. The
  bump-out itself is carried by the deeper 500mm-arm wall-cantilever brackets at 457mm rib centers.

- **Light-lock plastics firmed — one weld-compatible HDPE.**
  Priced all four light-lock/panel plastic parts to actual [US Plastics](https://www.usplastic.com/)
  sheet: the Ø900 housing to **3/16″ HDPE** ([46685](https://www.usplastic.com/catalog/item.aspx?itemid=136962&catid=705),
  3 sheets = $555) and the drum, panel skins, and B2 bay to **1/8″ HDPE**
  ([46684](https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705), $123.34/sheet).
  This consolidated the drum/skins/bay off the nominal *4mm PP* onto HDPE — all light-lock plastic is
  now **one weld-compatible material** (PP↔HDPE won't extrusion-weld). Booked the real **1/8″ (3.18mm)**
  thickness through the constants + weight model (`LT_DRUM_T`/`PANEL_SKIN_T`/`BAY_WALL_T` → 3.18), cutting
  the swinging-panel assembly **~12 kg** (panel 171→161, drum 38→36; structure 584→572, dry 3,238→3,226).
  The drum's 2 **end caps stay 3/16″** (`LT_CAP_T`, thicker than the 1/8″ shell) — they carry the stub
  shafts into the SKF 6215 bearings, so the hub load path keeps its stiffness; cut from the housing offcut.

- **Wall through-bolts finalized: partial-thread, right-sized to the container-wall grip.** A grip
  analysis against the ISO container spec (side-wall corrugation ~25–30mm, not the ~38mm the prose
  assumed) showed the M12×80/×90 through-bolts were oversized. Re-sized every wall bolt. Designed for the **30mm worst-case grip**
  with a flat-washer shim allowance (2→4 M12 washers/bolt) so the bolt spec is robust across 25–30mm
  corrugation with **no container measurement needed** — pad to suit. Added `CONTAINER_CORRUGATION_DEPTH`
  constant.

- **Film-plane seal parts sourced; parts-identity lint fully clear.** Swapped the EPDM foam tape to
  [McMaster 8694K88](https://www.mcmaster.com/8694K88/) (1"×½", 25 ft rolls) and right-sized the qty
  to **2 rolls (50 ft)** against the ~43 ft film-plane perimeter — the old 3×50 ft = 150 ft was ~3.5×
  over (provisional).

- **IBC transport lashing → weld-on tie-down rings.** Sourced the restraint lashing points to
  [McMaster 3028T31](https://www.mcmaster.com/3028t31/) — a 1½" ID × ½" thick, 6,600 lb WLL,
  zinc-plated-steel **weld-on** ring — replacing the plain-D-ring + separate-mounting-plate approach
  with a single integrated weld-on part (fillet-welded straight to the front retaining bars, no
  plate, no retainer). The 6,600 lb ring far exceeds the 25mm-strap-limited 1,100 kg assembly WLL,
  so the full spec holds with no downrating. Report §4.1 + Sheet 1 label + BOM + the IBC frame cost
  band updated (−$15/−$30).

- **Fix: 4 gallery diagrams were broken images on the site** — the film-plane corner-joint study
  diagrams (`film-joint-options`, `film-joint-study-gimbal`, `film-joint-study-ujoint`,
  `film-corner-gimbal`) were listed in `all-diagrams.md` but not registered in `publish.sh` /
  `setup_docs.py`, so their PNGs never synced to `published/assets/` (404 on the live gallery). Added
  them to both sync registries and re-published. (Shipped broken in 0.4 — the lint gallery-gate checks
  the markdown lists every PNG but not that each is wired for syncing.)

## [0.4] — 2026-07-20

- **Film Plane Redesign** - Major rebuild of how the film plane pivots around the four corners. A new 3d model was created **`film-plane-mechanism.skp`** and `film-plane.skp` was retired along with its generator. The design centers around a U-Joint on each corner along with 2 slides per corner for articulation. The U-joint funnels
  the whole corner into a **304 stainless corner plate**. Parts are SKU's all reconciled along with the budget estimate.

- **Light-trap door top/bottom seals → strip brush** — the two horizontal door-frame seals the
  swinging panel edge *sweeps across* were changed from a steel seal-lip + EPDM compression to a
  **nylon-filament strip brush**. The panel/drum-box top edge's deliberate ~30mm overlap is now recorded
  as intended bristle engagement, **not** a clash.

- **Film-plane muslin clamp: cam-lever → spring clip** — retired the cam-lever toggle for a spring
  clip: a fixed jaw bolted to the ALU frame upstand (countersunk bolts, nuts on the inside) + a
  spring-loaded jaw that pinches the muslin + a neoprene pad onto the ACM board, squeeze-to-open
  (torsion spring holds closed).

- **TBS-002 "Mini-TBS" classroom camera** — the proof-of-concept two-box cardboard pinhole
  camera was recast as an educational design (Part I teaching / Part II build) and refined
  throughout: the film plane became a cut-cardboard flap (no foam board), push-pin paper
  mounting, a pin-load-seal-coat-dry coating sequence done by feel in the sealed box (no
  safelight), a single wash tray, a re-centered pinhole, and — the key fix — print extraction
  through the boxes' **own top flaps** (built flaps-up) instead of a custom-cut wall. Added an
  interactive **Sketchfab 3D model** (ghosted boxes joined with gray tape; clickable shutter,
  film-plane panel, and top flaps) embedded in the doc, generated from a new
  `generate_mini_tbs_model.py` with geometry single-sourced from `mini_tbs_constants.py`.

- **Site footer + theme overrides** — the footer now reads inline as
  `© 2026 Alvin Richards — Released under GNU AGPLv3. Version v0.3` instead of dropping the bare
  `v0.3` onto its own right-justified line (which wrapped and read oddly), and the Material theme
  overrides moved from `overrides/` to **`src/overrides/`** (`custom_dir` updated in `mkdocs.yml` +
  `setup_docs.py`; the footer partial is `src/overrides/partials/copyright.html`).

## [0.3] — 2026-07-09

- **Fix: an arch-broken heavy dep no longer blocks commits** — the weight generator guarded optional
  numpy/matplotlib with `except ModuleNotFoundError`, which does NOT catch a wrong-arch/ABI `dlopen`
  failure (a *bare* `ImportError`), so an arm64 numpy under an x86_64 python crashed the `weight` lint
  gate and blocked check-in. Broadened the guards to `except ImportError` (degrade to the math path),
  added a `lint.py` check that flags the narrow pattern, and documented the rule (CLAUDE.md § Optional
  Heavy Dependencies).
- **2d label cleanup** - pass to clean up messy and unreadable labels on all 2d diagrams
- **IBC report — diagrams inline** — the IBC stacking report embedded its 8 construction sheets only in
  the §8 gallery; each sheet now also appears **inline next to the section it illustrates** (cross-section
  + frame elevations in §3, fastening details in §4, bulkhead ports in §6, internal plumbing in §7),
  matching the other reports. The §8 gallery stays on the site but is `brochure:skip`-ped so the PDF
  shows the inline set only (no double-embed).
- **Brochure reconciliation** — Reduced dead space in the document (e.g. heading spacing, diagram size), removed sections that were not required (e.g. operating manual), followed format style of github site, and general re-organization of the PDF content.
- **3D overview scene + label pass** — reworked the per-subsystem scenes so each reads cleanly: the
  Ventilation scene gains the Fan A/B power cables (own tag) routed back to the EP, drops the
  plumbing-panel pump wiring, and shows only the evap-cooler (Cct E) circuit at the external panel — the
  PV + E-stop runs split onto a new "EP Ext Wiring" tag, kept in the Electrical scene. Labeled-scene
  leaders fixed (Fan B exits the cargo-door end, the filter-skid leader lands on the filters) and the
  solar array is ghosted so the exterior labels read through it.
- **Spray-bar supply hose** — added the flexible coiled feed from BV-05 (90° elbow → coil) up to the
  raised spray-bar feed pole, in both the overview and water models.
- **Spray-bar carriage bolts** — the tray-facing clamp-bolt heads are now drawn **countersunk** (a flush
  frustum seated in the clamp underside, top nut still proud) in the 3D model, matching the 2D detail.
- **Walkway top-rail brackets** — restored the film-plane **top-rail wall-seat saddle brackets**
  (interior back-plate + exterior through-bolted plate, at both the near and far walls) that the walkway
  model had dropped; the bottom rail stays on the shared combined corner plate.
- **Electrical focus model** — dropped the ghost ceiling so the model orbits freely without it occluding
  the gear, and added the two fan-feed callouts (Cct-A → Fan A at the sealed end; Cct-B → Fan B wall box
  + flex jumper) to the Labeled scene.
- **Water model cleanup** — the pinhole-wall water model drops the external EP panel + evap cooler, adds
  the spray bar for context, removes the green PV / gray E-stop EP cables, and reconnects the purple
  Cct-C pump feed to the panel's own master switch.
- **Non-destructive Sketchfab metadata** — the in-model metadata stamp is now fill-only-if-blank, so a
  regenerate / re-send never overwrites a model's saved title, description, tags, or stable UID.

## [0.2] — 2026-07-07
- **Electrical Panel Redesign** — the EP was reorganized into a tall narrow **vertical column** (battery
  packs re-stacked vertically, gear above, PV array disconnect dropped to operator reach) to fit the one
  clear wall band between the pinhole, chem shelf, and transport-stay anchors; the layout is formalized
  into `tbs_constants`. The 5026 fuse block and the IP65
  enclosure was corrected to its real datasheet footprint. The overview's EP now **delegates to the electrical model's builders**, eliminating
  the hand-maintained duplicate that kept drifting. Cascaded to the 2D (battery drawn as the stacked pair;
  Sheet-5 panel layout redrawn as the full column) and the weight CG. The near-walkway 500mm **widened
  access band** was then re-worked around the EP + chem shelf. The **EP column relocated left**
  to fit inside it, and the **chem-shelf
  depth trimmed 300→225** for walk-around clearance (275mm past the shelf, 328mm behind the EP).
- **Reconcile part dimensions** - resolved a number of drifts from the actual part dimensions vs. what had been
  codified and drawn in 2d and 3d models. Some parts rectified were evap cooler, skate wheels, film plane pivot, saddle straps etc.
- **Drift-tooling hardening** — added `lint.py --verify-all`, a staging-independent full sweep that
  regenerates every model `.rb` and byte-compares it against the working tree, catching **committed-stale**
  outputs that the staged-diff missing-cascade check can miss; wired it into the `publish.sh` deploy gate.
  Promoted the release-only `check_unused_imports` to a per-commit `lint.py` advisory and cleaned the 14 imports
  the EP re-lay had orphaned.
- **Single-source facts audit** — registered 5 previously-unpoliced system constants as `facts.yml` facts
  (corridor width, container rib spacing, IBC stack height, widened near-walkway, clamp spacing), each a
  `constant:` reference with a tight, verified alias, so a future prose restatement of these now trips the
  drift gate; wrapped the corridor-width restatements in `plumbing-report §3.2` as auto-updating placeholders.
- **Distortion-render de-duplication** — `tilt-swing-board-analysis §4` re-embedded the same nine C0–C8
  combined renders that `distortion-renders §3` (the dedicated gallery) already owns; §4 now points to the
  gallery and keeps only its unique content — the projection model and per-configuration optical analysis
  (renamed "Combined Distortion Analysis").
- **Walkway grating corrected 15mm → 25mm** — the 15mm molded-FRP grate was a **bogus spec**: the thinnest
  molded FRP made is 1"/25mm. Corrected to 25mm; the extra 10mm is absorbed **upward**, verified against the full 56° hinge-panel swing arc (arc only crosses the removable lift-out decks + open tray). Cascaded: film-plane
  bottom rail `RAIL_OFF_BOT` 150→160
  (−10mm image, FP wall anchors move), battery + evap-stow +10mm, grate weight 11→12.7 kg/m²

## [0.1] — 2026-07-03

Initial release of the basic design of all system components, and their integration
