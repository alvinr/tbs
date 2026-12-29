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

Two branches run in parallel, each in its own folder (see `CLAUDE.md` → *Parallel branches*). Each adds
bullets only under its own sub-heading, so merges don't collide here.

### Tidy-up

- **Site set-up can't overwrite the site:** `setup_docs.py` held old copies of `mkdocs.yml` and the home page and wrote them over the real ones; both are gone, and it no longer stops at the TBS-002 pages. `publish.sh` makes `published/` itself, so a fresh folder deploys without a set-up step.
- **Film guide screws:** McMaster 92125A198, $14.53/100, sized from its data sheet (+$12). **Spray arm's spring pin:** McMaster 91610A611, $5.12/10, from its data sheet; the Zoro number was a 7 × 26mm pin.
- **Proposal brochure:** the seven film positions open straight on the recorded pictures; The Big Shoebox's row and the budget totals stand out in bold, as the PDF builder now keeps bold table rows.
- **Proposal brochure on the merged design:** its 17 3D pictures are redrawn from the site's own models (`docs/models3d`), which `generate_proposal_images.py` now reads directly; the lengthwise section's caption names the right viewing direction.
- **Proposal brochure (new PDF edition):** a 52-page summary for funding applications, built with `generate_brochure.py --edition proposal` from `docs/proposal-brochure.md` (vision, optics, each system with a 3D view, chemistry, building, budget, drawings). The build stops above 75 pages. It is not part of the site. Its 3D pictures are drawn by `generate_proposal_images.py` from the exported 3D models.
- **Funding Proposal budget:** Level 2 now pays for all three public deployments the plan promises (it paid for one), which raises the first-year total to about $52,000–60,200, including the wider muslin below. Waste-water collection is listed as TBC and is not in the total.
- **Compared with other room-sized cameras:** the Funding Proposal and the proposal brochure now compare the camera with five others by optics, process, result and picture size, adding Vera Lutter's and Brendan Barry's container cameras. The claim is now the largest portable pinhole camera we have found that makes cyanotypes, and the only one with a film plane that tilts and swings.
- **Muslin is now one seamless piece per print:** the 60in roll was narrower than the picture is tall. 90in natural muslin replaces it (18 × 15-yard bolts, $1,336, was $300), about $1,030 more on a 50-print run.
- **PDF builder fixes, all editions:** some tables lost their first row; the classroom booklet printed "Source file not found" in place of its two chapters; a table header could be left alone at the foot of a page.
- **Funding Proposal and Home page:** recycling adds about 50% to the water supply (both said 40%); one battery, second optional; the film panel is described as rigid; Home's repeated off-grid paragraph removed.
- **Funding Proposal corrected:** "largest portable" replaces "largest operative", with the earlier room-scale cameras named and linked; print size reads 13'7" × 6'4" throughout (one copy had a broken marker and said 14'5"); film corners described with their rod ends, not the retired U-joint (cost tables too); duplicate exposure paragraph removed; license wording matches AGPLv3.
- **Parallel-branch working set-up.** Each git worktree is pinned to one branch (`tbs.branch`), and the
  commit hook refuses a commit on any other branch. `publish.sh` deploys and `release.sh` releases only
  from a clean `main`. A model `--send` refuses a SketchUp doc opened from another worktree's `models/`,
  and `push_sketchfab.py` refuses in a worktree with `tbs.sketchfab=off`; `resend_models.py` skips the
  push there.
- **Walkway Sheet 9 notes moved below the drawing**, full width above the title block. The label-placement
  skill now states the default: notes go below the drawing, a band above it is the exception.

- **Notes moved below the drawing** on Chemistry Shelf Sheets 1 and 4, Electrical Sheet 3 and Hinged Panel
  Sheet 15. Shelf Sheet 1 also shows the shelf's name again and frees two crossed labels.
- **Tray gutter drawn as the one folded sheet it is.** The floor edge turns down into the gutter and well
  with no lip or open edge, so water can't run underneath. Walkway Sections G-G, Water Sheet 4 Section A-A,
  Walkway Sheets 2 and 7 and Spray Bar Sheet 11 Section A-A left the riser out or drew it with no thickness.
  The routing-sections report no longer calls the pan welded or its slope dual. The 3D model was already right.

- **ACM backing through-bolted to the film frame.** The 28 screws into tapped ⅛in aluminum are now M4 × 12
  flat-heads (92010A222) with locknuts (93625A150) behind the leg. No taps or threadlocker (+$18). They are
  now drawn in 3D too.
- **Totes now come with an outlet valve**, shut and covered by a 2in NPS dust cap (CPP 2BC20N024, $4.91) in place
  of the $42.76 gasketed cap (−$151). The valve is the seal. The manual gains a check that all four are shut
  before filling, and the clean-out steps now work the valve.
- **IBC frame Sheet 4, Detail A** redrawn as a true section on the wall-bolt line: the cleat's front plate is cut
  and the bar sits behind it, matching the 3D.
- **Water sheet labels corrected** to the spec sheets: ½in PVC lines and flex jumpers, ¾in LDPE spray bar, 0.75L accumulators.
- **Light-trap rim angles gapped at the pull-handle stile.** The stile and the rolled rim angle filled the same
  space at both drum caps. Each ring now has a 48mm gap there, with its rivets spaced on the two halves.
- **Light-trap Sheet 1 is a true section:** walls appear only where they are cut, and the cage rails, support
  strips, foam seals, end retainer and rim angles are drawn.
- **Transport-swing check covers pipes and cables.** It skipped angled pipes, elbows and rounded parts without saying so.
  It now tests them, and fails on any part it can't read. No clashes found.
- **Tray gutter in 3D.** The light-trap model's cropped tray was a flat pan with no gutter; it now has the same
  floor, step and gutter as the full tray. The tray water follows the floor down into the gutter and pickup well
  in every model, where it had been a flat-bottomed block floating above them.
- **Transport-stay labels match the parts.** Hinged Panel Sheet 17 calls out the 3000T757 RH + LH jam-nut
  pair, and the 3D panel eye is named as the A36 part it is.
- **Solid clash check across all materials.** `check_solid_clash.py` reads every part's true shape from the generated
  models and reports any part that runs through another, whatever their colors; a lint gate runs it on every commit. The
  older check compared same-color bounding boxes only.
- **Four clashes fixed.** The drum's opening-edge channels have their inner leg cut back 36mm at both ends, clearing the
  caps and rim angles (Light-Trap Sheets 3/13). The spray feed hose leaves the pole 120mm below the T-handle and joins the
  coiled supply hose (Spray Bar Sheet 7). The first manifold ties sit 208mm from the beam center, so the pipe can bow
  3mm round the feed tee (Sheet 9). The 5026 fuse block's screws and studs are drawn where its datasheet has them (Electrical Sheet 5).
- **Housing mullions tied straight to the cage.** The four full-width support angles ran into the cage rails and through the
  mullions; eight short ties on the rails replace them, saving a stick of angle. New Detail C on Light-Trap Sheet 9.
- **H-mullions drawn at their true size** (Eagle SGN-113: 34.9 × 7.6mm, 4.8mm slots). The housing panels are now cut 7mm
  narrower so they stop short of the mullion's web (Light-Trap Sheet 2).
- **Light-trap rivets matched to their real stacks.** 97525A430 for the shell and mullion flanges, 97525A440 right through
  the mullion at the end clips.
- **Right walkway's near end beam notched** round the wall-cleat plate it ran through (Walkway Sheet 3).
- **Fan mounting holes corrected to the datasheet.** The four M4 screws were laid out on a 162 × 133.3mm rectangle, whose
  corners miss the fan's frame. They now sit on the Orion OD172SAP's own Ø162 circle, in the 3D models, Ventilation
  Sheets 2 and 3 and the parts list. Sheet 2 gains a dimensioned face view of the fan adapter plate for drilling it. The 3D
  fan frame and plate have round bores.
- **End brush holders fixed through the drum's edge channels.** The two holders at the drum opening shared their space with
  the channels. Each now sits 16.5mm in from the edge with its flange inside the channel's slot, and one rivet row goes
  through channel, flange, HDPE and a new 1/16in filler strip (+$13). The brushes are 91.7° apart, 85° across the opening.
  The channel is drawn at its true size (Light-Trap Sheets 3, 4, 7 and 13, and the 3D). This was the last open solid clash.

### Research

- **Classroom camera guide, section 15:** a leftover cost table with no header and old figures is gone; the section links to the shopping list's current budget summary.
- **Fabrication Drawings, a page per system:** 11 pages under Construction, each with only the sheets a shop needs to make that system's parts and a table of what each sheet gives. They were appendices at the end of the reports, which now link to them. The plywood cut sheets sit beside them, and All Diagrams moved to the Appendix menu.
- **Every report with a 3D model opens with it,** straight under the title. Before, some started with a plan drawing or had the model further down the page.
- **3D views on two more pages:** the water model on Water Processing, and the pinhole disc holder on the Pinhole Wall report. In the views on the pages, clicking a part now shows its name and size with the orange highlight; a second click, or a click beside the model, clears it.
- Brochure and site repairs: the engineering PDF shows 27 drawings it had left out and its checklist tables can be read again; a screw size on the Chemistry Prep Shelves page no longer prints as a heading; the license link in the footer works on the Mini-TBS pages.
- **Every drawing on the site is now cut from the part definitions that make the 3D models:** 165 sheets replace the old scripts' drawings. Seven sheets without part geometry keep their old script.
- Captions on the drawing pages follow the sheets they stand under: old scales, part names and sheet titles corrected, and the report pages no longer name SketchUp files.
- The title block of every sheet and the brochure read "© 2026-2027".
- **17 new sheets on the site**, each in its report and the gallery: Electrical 10 to 14 (the main panel's boards, converters, light hoods and every hole), Hinged Panel 21 to 23 (pivot post and hub, frame fittings and fixed boxes, apron), Light Trap 14 (small parts), IBC Stacking 6 and 7 (tote cap, X-port recess box), Ventilation 6 and 7 (adapter plates, fan ducts), Walkway 11 and 12 (plates, cut tube) and Support Detail 4 and 5 (pinhole backings, corridor boards).
- The construction page opens its 3D model on Phase 5 with every step in place (`&step=last` in the viewer's address), and *Next step* goes on from wherever the slider stands. The labels on parts that move, in the film plane, disc holder and classroom camera models, now say double-click, which is what the viewer needs.
- **Publish script:** no longer checks the retired SketchUp files against their scripts. It checks the site's own 3D models instead: a model out of date, or a page that opens a model or scene that doesn't exist, stops the publish.
- **The 3D models on the site are the project's own.** The 11 pages that showed a Sketchfab model now open the same model in the viewer in `docs/models3d/`, on the same scene, with a full-screen link; moving parts have a button and a slider. The brochure leaves the new frames out. `lint.py --verify-web` checks that every model matches its definitions and that every page opens a model and a scene that exist; `publish.sh` runs it and stops a deploy on a fault.
- **Old drawing scripts trimmed:** the electrical, film plane, IBC frame, plywood and water scripts keep only the seven sheets with no part geometry, 9,200 lines fewer. Electrical Sheets 1 and 7 now count 14 sheets in the set.
- **Checks follow the new drawing scripts:** the map of scripts and sheets names `src/cad` for the sheets drawn from the part definitions, `lint.py --cascade` follows a constant into them, and the redraw at a release skips the old scripts they replace.
- **Container pictures and 3D share one pose:** the spray bar stands on the tray's slope and the bath fills the tray down to its floor in both. **Shore charger:** the black lead's last bend beside the 5026 block is eased from 7.3mm to 7.5mm radius, its least; it runs 1mm nearer the cargo doors there. No part or price changed.
- **"Louver" throughout:** the British spelling is gone from the reports, parts list, cost model, drawing scripts and constants, and the spelling check now stops it coming back. No size, price or quantity changed. Sheets show it when they are next drawn.
- **3D models:** the copyright and license credit (© 2026-2027 Alvin Richards, GNU AGPLv3, thebigshoebox.org) stands in the top right corner of every view, embedded and full screen. The chemistry bath follows the tray's floor down into the gutter and well, and the spray bar stands on the tray's slope with all four wheels down.
- **Container pictures redrawn from the merged design:** all eight (Assembly overview 1 to 3, Assembly 1 and 2, floor plan, floor anchor map, line of sight). Hoses, cables and wires keep their short pieces, so they no longer show gaps, and four labels point at their parts.
- **Labels on two sheets:** Hinged panel Sheet 2's plan shows the hinge bracket's W6 welds, dashed, above and below the cut. Walkway sections Sheet 6 says the tray's step into the well is one folded sheet.
- **Build checkpoints:** measure a tote outlet's dust cap on arrival, and its gap to the film plane, before the film plane is first moved. The maker publishes no size, so it is not drawn yet.
- **Copyright year 2026-2027** on the site footer, the licensing page and the README. The drawings follow when they are redrawn for the site.
- **Wording brought to the merged design on four new sheets:** Water system Sheet 2 and IBC frame Sheet 1 (tote outlet valves shut and capped), Electrical Sheet 5 (one + stud on the fuse block), Hinged panel Sheet 17 (galvanized jam-nut pair 3000T757). The fan screws read the shared hole pattern; no ventilation sheet changed.
- **Light trap joints drawn as they fit:** the drum's opening-edge channels sit square to the end brush holders, so the flange lies flush under the leg, and the housing's HDPE lies flat in the mullion slots instead of cutting into the metal. Two entries that excused these overlaps are gone from the clash check's list. Sheets 1, 3, 4, 7, 8 and 9 redrawn; no part or size changes.
- **Film plane definition and sheets:** the film backing board is bolted through its frame, 28 M4×12 screws with nyloc nuts behind in plain Ø4.5 holes, as in the merged design. Sheets E2, E6, E9 and F8 redrawn, waiting for review.
- Light trap: a second rivet row on the drum's two end brush holders, 15 each through the inner flange with a washer inside (decision 116); 497 rivets used in all, so the parts list takes a sixth pack of 97525A425 for spares (+$14).
- Light trap: the Python definition and its sheets follow the merged design: true-size H-mullions, eight mitered mullion ties with L-clips in place of the four long strips, coped opening-edge channels with a filler strip, and the end brushes 16.5mm in from the edge. Sheets 1 to 4, 7 to 9, 13 and 14 redrawn, waiting for review. The door stays dark at all 8 drum positions.
- Threads: every screw, bolt and stud a sheet shows from the side now carries its thread, as in the sections; twelve sheets redrawn. No part changes.
- Sheets after review: Spray bar Sheet 2 has the bar standing on the sloped tray with all wheels down, and shows the hose's ties and free loop; Sheet 5's right-hand end has a break line and whole jets; Water system Sheet 4 shows the suction riser going through its hole in the walkway, and the snap clip's wood screws with their threads; the sheet check now also reports any screw or bolt cut without its thread. No part changes.
- Sheets after review: Spray bar Sheet 2 shows the center tee under the supply hose; Sheet 5 loses a stray hidden barb; Electrical Sheet 2 leaves the spray hose off; Walkway sections Sheet 6 and Water system Sheet 4 show the tray's laps sealed. No part changes.
- Fan A: the eight holes for its #12 drilling screws, four in the wall bracket and four in the louver box flange, are 5.95mm (15/64in) in place of 5.5mm, the tote frame's size for the same screw. No cost.
- Tray slope Sheet 1 and the spray bar model's beam scenes show the center tee between the two halves of the pipe. The fit check knows the spring pin and the pool pole's grip as tight on purpose, and reports Fan A's #12 screw holes as question 153.
- Spray bar manifold: the pipe bows 3mm off the beam round the center tee, and the first ties sit 208mm each side of it instead of 104mm, as on main.
- Spray bar supply hose: striped blue and brown along its whole length, on the sheets and the 3D models, because it carries either water.
- Light trap Sheets 9 and 13: the housing rivets are drawn at their real 116.4mm pitch.
- Spray bar supply hose: the coil is drawn at its true 19mm, its lowest point 30mm further into the room so the hose clears itself; the length stated is the drawn one, 5.1m, not about 4m. The clash check tests every coiled hose and cord against itself.
- Corridor rear board: the X4 drain hose passes in a notch open to the edge, like X3's, in place of a hole with 1.1mm of wood at the back face.
- Hinged panel Sheet 19: the header and tie bolt holes and the wall tabs are drawn at their true size, with the end bolt's 16mm and the tie bolt's 15mm to the plate's edges.
- **Spray bar arm:** a spring pin holds the arm tube, and the feed hose runs behind the arm straight onto the center tee, so both pass the walkway slit, now 48mm wide. The pool pole slides over the arm tube with a spring clip, and three reusable straps hold the hose to it. The bar's whole travel is in the sweep check. The operating manual gives the pole's lean at both ends.
- **Shop drawings:** Film plane Sheets F2 and F3 and Hinged panel Sheet 19 now place the last holes that had no dimension.
- **Corridor rear board:** the X3 drain hose passes in a notch open to the board's edge, in place of a 36mm hole that left 2.8mm of wood beside it.
- **Support detail Sheets 4 and 5, shop sheets:** the pinhole backing boards with every hole in a table; the corridor's rear board, pump-mount shirt, spines, mouth board, cleats and blocks. Sheet 3 now gives each window's size and place, and Plywood cut Sheet 2 draws the electrical boards finished and names the sheet that dimensions each board.
- **Walkway Sheets 11 and 12, shop sheets:** the left floor plate with its 24 holes in a table, the exterior and bearing plates; the long beams with their notches, the drilled arms and end seats, and a cut list for the rest.
- **Build order, new step 3.10:** the pinhole wall hole is cut and its adapter welded on at the end of Phase 3, before any electrics, with the order of work against sparks and heat. A blank plate from an offcut closes the hole until the pinhole goes in at 5.1 (decision 144).
- Pivot post: the thrust collar is welded on, a 5mm fillet all round its underside. Hinged panel Sheets 10 and 21 and the report's assembly order say how its height is set and what to check (decision 143).
- Corner apron: both strip battens 8mm taller, so the outside latches' lower screws stand 12mm from the edge; a 1/16in pilot for every latch screw (decision 142).
- Hinged panel Sheet 21: the hub tube and the post's journal bands are on hold until decision 119 is settled. Sheet 22: crowded dimensions separated.
- Shelf Sheets 2 and 3, Film plane Sheet E8 and Spray bar Sheet 2 redrawn so that screws that don't touch no longer look as if they do.
- **Build order:** the film plane's top beams now go in before the processing tray (step 3.6) and its bottom beams after the pinhole (step 5.2). The steps after them are renumbered, in the construction report and the build order's 3D model. Checkpoint 5 measures the top rails first and settles the image center from them and the bottom rails' seats before the wall hole is cut; a new list for Phase 5 measures the bottom rails, the rack-back stops, the drum cage and the spray bar once each is in. The right rails go up with their skates on: a skate can't pass the two lips. The image center row's height was wrong: the pinhole stands 31.5mm below the middle of the rails, not on it.
- **Construction 3D model:** every phase now opens looking into the container at the pinhole wall, with the whole container in view.
- **Film plane 3D model:** the tote straps and their end-wall rings are out of the Overview scene.
- **Tote 3D model:** the IBC Tanks scene is gone, and the IBC Frame scene shows the frame without the straps and their end-wall rings; they have their own tag.
- **Light trap 3D model:** the Drum fasteners only scene is gone.
- **3D viewer:** labels have no white box behind them; a thin light outline round the letters keeps them readable, and leaders stop at the text.
- - **Hinged panel Sheets 21 to 23, shop sheets:** the pivot post, hub, collar and plug; the latch, tab and box plates; and the corner apron's twelve pieces with their 77 holes in a table. Sheet 14 shows the hinge bracket block by itself.
- - **Water 3D model, Plumbing scene:** the screws, studs, brackets and welds that hold only plywood now disappear with it. Build checkpoint 3 has a new line: measure the X-port bulkhead fittings before cutting their holes.
- - **Light trap Sheet 14, a shop sheet:** the drum-lock receiver block, handle stile with a hole table, stile end plugs and the upper bearing's end-retainer plate.
- - **IBC stacking Sheet 7, a shop sheet:** the X-port recess box: back plate with its three 3in holes, walls, the four flange strips and the welded box in section.
- - **Chemistry shelf, front lip screws (decision 141):** the outer two moved from 25mm to 55mm in from the lip's ends, 20mm beside the corner eye bolts. Shelf Sheet 4 cuts each kind of fastener on its own, so nothing looks as if it touches.
- - **Shop sheet for the fan ducts:** ventilation Sheet 7, flat patterns of both ducts, the baffles, Fan A's bracket and Fan B's flange. The text's "10mm" mouth flange is corrected to the 30mm that is drawn.
- **Pointer lines cleared on the signed-off sheets:** 19 sheets redrawn, labels and pointers only; two container pictures follow with their redraw.
- - **Assembly sections in color on the shop sheets:** 18 sheets, 26 views. A section that shows how parts fit is in color with its hatching; views of one part or one weldment stay black and white. `src/cad/shop_sheets.py` holds the test and names every black and white view.
- **Two pipe unions with no job left are off the parts list** with their four adapters (decision 139), −$13: every pump and the filters come off at a hose.
- **Tray strainer comes out without a screw** (decision 140): a snap clip, Spears CLIC-005, in place of the screwed clip beside the suction pipe's top elbow, open side up on a plywood ledge. Water system Sheet 4 Detail D, report §2.3, manual, a build checkpoint, +$4.
- **Solar positive wires are drawn red** in the 3D definitions and on every electrical sheet; they were green, the color of the ground wires. The cable itself is black, marked at each end with red heat-shrink, as the parts list already says.
- **Water system Sheets 1 to 4 and IBC stacking Sheets 4 and 6 corrected after review.** The schematic shows every hose, the true print size and an LDPE spray bar; the tote cap section shows elbow, barb and hose; the order of work covers the hoses. Taking out the tray's pickup strainer needs one clip undone: sheet, report and manual say so.
- **Hinged panel: a 1/4in plate welded into each end of the pivot-edge stile (decision 138).** The bottom beam and the top rail no longer join that stile at an open end. By the published rule the foot goes from 0.89 to 1.77 with one stay carrying alone, and above 2 in every other case. $5, an estimate; the plates come from an offcut.
- **Water system: a pressure gauge before filter F-01 (decision 128 c).** A 2in, 0 to 60 PSI gauge ($12.00) in a 1/2in tee ($1.40) on the riser, 1.65m above the floor, facing the walkway. The operating manual changes the sediment filter at 12 PSI, and closes BV-06 when water stands past the near walkway. Water System Sheet 1 names the hoses 5/8in.
- **Water system: a hose at every pump, tank, filter and tote cap (decision 128 a).** All 25 lines are drawn with
  every connector and can be put together; before, 23 could not. 25 hoses (⅝in, wire-reinforced) with barbs and
  clamps take the short side steps, straight glued pipe the long runs. A pump comes off by hand, and a tote comes out
  with its hoses after two clamps: nothing is cut. Valves BV-01, 02, 03, 07, 13 and 14 moved a little, the plywood pieces
  with them. The pumps' swivel elbow is drawn at an assumed size: a build checkpoint measures one first. +$126.
- Four pipes at the right walkway fall 1.8mm toward the wall, and their opening in the grating is 133 × 37mm, so the real elbow hubs clear the grating by 0.35mm (they stood 3.2mm into it). The blue trunk on the wall and the spray bar feed sit 3.6mm lower (decision 124 A)
- **Hinged panel, free-edge stile.** The report has the strength of the joints at its open ends: 4.4 at the bottom beam, 2.4 at the top rail. The pivot-edge stile falls short by the same rule and is a new question, decision 138.
- **Left walkway posts (decision 135).** All five have 1/4in walls and a 1/4in plate welded into the open top, where the arm pulls on them; the three under the drum-exit punch-out are 4 × 2in, as wide as their arms, on 165 × 127mm feet. The strength table has new lines for the joint at the post's top (2.3 and 2.5) and for the plate's weld (WW13), and a corrected one for the arm's weld (WW6). +$45/+50/+60.
- **Six fasteners no longer meet a part outside their joint (decision 133).** The light trap bay's 66 mouth-edge rivets go through the cage post's wall with the longer 97525A435; the right walkway's grating has two pockets, Ø14 × 5mm, over the beam's lock screws; the bottom right corner plate's weld stops for 20mm at a washer (safety factor 10.7); on the main electrical panel one wall stud, one fuse box screw and one lip screw stand 12 to 14mm lower. One pack of rivets less, −$14.
- **Cable riser's two wall studs.** The riser stands over a hollow of the wall, so its studs are now M5 × 40, welded to the bottom of the hollow, each with a 28mm acetal sleeve under the trunk (+$8 to 16, estimate).
- **Chemistry shelf's transport latch.** An L-handle cam latch (4955N11) on a steel angle welded under the chain-anchor bar replaces the first cam latch, which was never drawn (−$12 to −$8); new section on shelf Sheet 3, the angle on Sheet 5, manual steps 1.7.3 and 5.5.7 reworded, three build checkpoints.
- **Chemistry shelf: one welded bar holds both chains.** The two 80mm chain plates stood over hollows in the wall, so their welds touched nothing. A 620 × 80mm × 5/16in bar, tapped M8 under both eye bolts, is welded on the two wall flats the hinge plate already uses. Shelf Sheets 1, 2, 3 and 5, the load table, the assembly steps and `build-checkpoints.md` follow. Cost unchanged.
- **`build-checkpoints.md`:** a test screw in a plywood offcut for the #14 sheet-metal screws' Ø4.4mm pilot holes, before the boards are drilled.
- **The inverter's case ground wire is drawn:** green 10 AWG from the lug on its upper end, up the right-hand edge of the main panel's board to the bonding cable's screw on the container, on Electrical Sheets 2, 3, 5, 11, 12 and the pinhole wall elevation. `mppt-ground-wire` is now 7ft with two rings (+$3/+$2/+$1), and `build-checkpoints.md` has a row for the lug and its meter reading.
- **#10 wood screw pilots are Ø3.2mm** on Electrical Sheets 13 and 14 (battery switches, main fuse blocks), from two published charts linked in the electrical report.
- **Ventilation Sheet 6 (new)** gives the fan adapter plate and the louver adapter plate a shop drawing, in black and white, with every hole and the louver opening dimensioned. Drawing only.
- **Electrical Sheets 13 and 14 (new)** set out every hole and cut-out of the main panel's boards, lips, fascia, cross-members, plates and clips, in black and white, with the long hole lists as tables. Sheets 8 and 9 gain their missing hole dimensions; the bare boards and flat blanks on Sheets 10 to 12 are black and white. Drawing only.
- New check, `src/cad/cutout_check.py`: lists every window, slot and notch in the flat made parts with the sheets that give its size and its place, and the made parts that no black and white sheet dimensions. A list to read by eye; it changes no sheet.
- **Ventilation Sheets 1 to 3, shelf Sheet 1 and water system Sheet 4** (not signed off yet): ventilation Sheet 3 is back in color because it shows how the fan fits together; leaders no longer cross each other or a label. Drawing only.
- **Walkway Sheet 3**: the cranked beam's detail is black and white. The walkway's own drawing of the left floor plate has the pivot post's four bolt holes, which only the hinged panel's drawing had. Drawing only.
- **Spray bar Sheet 9**: the station layout and the enlarged left end are black and white, the section keeps its color. Drawing only.
- **IBC sheets**: Frame Sheet 4 is back in color (it shows how the parts fit together); Frame Sheets 6 and 9 are black and white. Plate Schedule Sheet 1 says what the wall hanger's two plates are cut from. On the stacking sheets no white box stands behind a label and no leader crosses another. Drawing only.
- **Film plane Sheets F2 and F12**: the lip bar's M3 taps are said to be on its centerline, and the clevis base's first hole is 12.4mm from the edge, so every hole on the film plane's shop sheets is located. Drawing only.
- **Hinged panel Sheets 8, 9, 12 and 14 and the sheet check**: member outlines run through at the welded corners, welds are solid black on the black-and-white sheets, no stray specks at a view's edge, and Sheet 12's seal label stands clear of the bridge tab. The check now measures at the size the sheets are saved at, and refuses text that runs over a part's edge, a leader across another leader, and a white patch over lines. Drawing only.
- **Leader check:** it now finds a leader that clips the corner of a label or crosses another leader, on every sheet. Hinged panel Sheet 1 is cleared of its five.
- **Color by purpose:** a sheet or view a shop makes a part from is black and white; one that shows how parts fit together is in color. Hinged panel 8, 9 and part of 14 are black and white, 12 is back in color, and the three lip-screw holes are located on 18 and 19.
- **Weld check:** every weld against the two parts it joins and every welded stud against the wall. Its finds are decisions 134 to 136; nothing is changed yet.
- **Every hole located, IBC frame, plate schedule, shelf and ventilation shop drawings**, which are now black and white too, and so are the light trap's and the hinged panel's, with the turnbuckle's thread drawn and the shorter dimension always nearer the part. The hole check is stricter: a chain of dimensions has to start at an edge or a center line, and a sheet that points to another one passes only when that sheet locates the hole.
- **Walkway Sheets 4 and 6 are one sheet**, the floor-leg bracket above the butt joint and the panel's sweep. The set is 10 sheets; old Sheets 7 to 11 are now 6 to 10.
- **Floor-anchor map:** the M12 bolts, which end in the plate, are drawn neutral. Green and red now mark the plate's own screws only, on a member or in a gap.
- **Left walkway floor plate, held to steel.** Its 20 screws now go into a floor cross-member drawn under the plate's door side, assumed at X95 until the container is bought. The nominal spacing had no steel there at all. Checkpoint 2 says how far in a member still holds and what to do without one.
- **A rib on each of the five walkway feet.** The bare foot plate would have bent at more than twice its steel's yield under a full load on a long arm. A 110 × 80mm rib, an 80mm wide foot and wider bolt spacing bring it to 32 MPa. Foot, rib, post wall and floor screws are now in the strength table.
- **Spray bar, new jets.** Forty half-circle jets (DripWorks MSBL180-10) replace the DIG 110B, which throws a flat quarter circle and would have left a third of the print dry on every pass. They screw into the same 40 places with the slot down, and their fans overlap along the bar. A bench test on a pipe offcut comes before the pipe is made.
- **Pump figures corrected.** The Shurflo 2088 gives 3.5 GPM only with an open outlet and shuts off at 45 PSI. The spray bar passes 2.46 GPM, so each wash pass is 6 minutes instead of 5 for the same water, and emptying a tote takes longer. The energy budget now works its pump times out from the flow.
- **A tenth cartridge of tray adhesive**, in reserve.
- **Electrical Sheet 6 shows what is behind the two covers**, after the owner's review: the cooler's duplex outlet and the male shore inlet, each under a see-through cover. The covers at the main panel are drawn the same way.
- **Processing tray, the joins as weirs.** The end panels, floor and gutter, now lie 3mm higher than the middle panel, and the gutter is 4mm deep on all three. In the gutter the water runs over each join and drops 2.5mm off its edge; it used to climb 2.5mm, and 2.35mm stayed behind each join after every wash. Wheels, beam and pickup stay where they were. New checkpoint: pour 1 L at each end of the gutter before the shims are bonded. +$12, mixing nozzles.
- **Walkway sheets after the owner's first review**: Sheet 8 marks the wall's outside and inside, names it as one folded sheet with its hollows going outward, and labels the exterior plate's weld. Sheet 11 is black and white, its hole dimensions below the plates. Labels no longer stand on the gratings or in white boxes on Sheets 1, 3, 5, 6, 8, 9 and 11 and Routing Sections 1 to 3, 5 and 6. The sheet check now finds both faults, on pale parts too.
- **Right walkway beam locks moved to 45mm from the wall (decision 131)**, were 27mm: the lock screw through the inner beam's end and the corner grating clip's rivet nut stood 3mm apart and cut into each other. Now 15mm between holes. A grating bar that meets the screw's head is notched over it. Walkway Sheet 11, 3D and report; no cost.
- **Spray bar sheets after the owner's review**: Sheet 3 draws the walkways see-through, so both wheel carriages show; the jets are drawn as barbs gripping the pipe wall (Sheets 4, 5 and 7, shape and sizes estimated); one more cable tie at each end holds the pipe between the end jet and the fold-back clamp, 16 in all; the five fabrication sheets are black and white, with the notch, bolt rows and saddle holes located. Tray Slope Sheets 3 and 4 show at true scale how the gutter's water crosses the join, and the 2.35mm that stays behind each lap; the notes and the report no longer say the lap holds none.
- **Pinhole disc holder: every hole center dimensioned**: Sheets 2 and 5 give each hole pattern hole to hole and from the centerlines, with the bolt circles drawn; both are black and white. On Sheet 1 the knob and mount bolt dimensions start at the parts.
- **Pinhole wall cut Ø170, was Ø150**: its edge ran along the bolt circle and crossed the adapter's four M6 holes, and it was what cut the light off at the sides; it now stands 7mm clear of them, with 35mm of wall behind the adapter's rim. Disc Holder Sheets 3, 4 and 5, both reports and the parts list; the pinhole report's front board bore is Ø72. The holder's five sheets and the IBC frame's eight are signed off.
- **Light trap sheets: holes and color**: Sheets 2, 3, 4 and 11 locate every hole; the brush-holder rivets are given at their drilled spacing, 107.5mm. Sheet 8's cage and Sheet 4's rim strip are black and white, Sheet 11 is in color. A register names every sheet or view as black and white (a shop makes the part from it) or color (an assembly), and the sheet check enforces it.
- **Chemistry shelf chain anchors**: 280mm above the hinge, so the board folds flat under them; the folded shelf is asserted and has no exception in the fastener check. Pull per chain 83N; the wall eye bolts are now in the load table.
- **Chemistry shelf hinge**: the wall leaf's screws are 30mm below the pin line, so their heads clear the board; the cleat's M8 row is 12mm above its lower edge, so its washers clear the leaf. Both clearances are asserted.
- **Fastener clash check** (`src/cad/hardware_check.py`): every bolt, screw and rivet, with its washers and nut, is measured against every part outside its own joint, the chemistry shelf also folded up.
- **Walkway cut sheets**: the grate cut plan numbers every hole and gives its place in a table; the pump-run boards' setting-out covers every hole; the grate, plywood and setting-out sheets are black and white. A sheet check now fails a fabricator's sheet drawn in color.
- **IBC wall-hanger plates**: the parts list and report give the bolt as M12×75 and the exterior backing plate as 5/16 × 2-1/2in flat bar, 205.8mm long, as drawn. The hole check now also reads holes on flat patterns and holes seen only in section.
- **Film plane: every hole located on the fabrication sheets**: a new check reads each hole's center and asks for a dimension across and up. It found holes on F2, F3, F4, F5, F8, F9 and F11 without one; they have it now. The J1 spacer's M6 and M4 taps, which come from opposite sides, get stated depths (6.5mm and 8mm) with metal left between them. The joint check now also refuses two holes in one part with less than 1.5mm between them.
- **Film plane: rack-back stops, guide brackets and left seats made stronger (decisions 126 and 127)**: each rack-back stop is packed out to the steel at the wall, so a hard push no longer hangs on its two small screws: about 2,000N instead of 515N. The guide brackets take two M4 screws 11mm apart, whose heads no longer run into each other, and one screw of each left stub moves 1mm. The two left wall seats are 8mm wider, which gives the side plate's weld a ledge. Sheets E7, F2, F3, F4, F9 and F10, the report, a build checkpoint for filing the packers, parts and costs (+$12 to +$17).
- **What holds the dip tubes (decision 125, inside the totes)**: the four draw ports' bushings are tapped ½in NPT from below as well, and each dip tube hangs from a ½in male adapter screwed up into its bushing. New Sheet 6 of the stacking set shows it, with the order of work. The upper totes get their tube before they are lifted: there is no room for it in place. Four adapters and a pipe tap, +$12. Looking at the bushing's underside is now a check when parts arrive.
- **Threads and dimension order on the other systems' sheets**: pump and accumulator ports, the three-way valve's adapters, terminal posts, battery studs and the spray heads' studs show their threads, and about 20 sheets have the shortest dimension nearest the part. The sheet check now refuses both faults; the light trap's and hinged panel's signed-off sheets are unchanged and listed as exceptions.
- **Film plane sheets after the owner's review**: Sheet E5 has a new View D of the rail brake from the rail's web side. The rod ends, clamp spindles, magnet studs and press-fit nuts show their threads. The twelve fabrication sheets are black and white, with touching parts told apart by hatching. Sheet F6 gives the top holes' distance from the top edge, and every film sheet has its shortest dimensions inside. New checks on every sheet: a bought part drawn without its thread, and a longer dimension inside a shorter one.
- **Film skate rollers and X slides get room to move (decision 119, film part)**: the 16 acetal rollers are bored Ø10.5 +0.1/0 for their Ø10 axles, and each X carriage's slot is milled to its own measured pads. Sheet F3 draws the rollers; F5, the report and the parts list say the same.
- **Hoods over the electrical panel's lights (decision 115)**: five fixed black sheet-aluminum hoods hide the lights of the solar charger, both fan converters, the inverter and the shore charger from the film, in place of tape on the converters. New electrical Sheet 12 with the flat blanks. The film sees none of the lights, square, tilted or swung. One 5052 sheet and a roll of mounting tape added (+$31 to +$38); manual step 1.8.6 and three build checkpoints updated.
- **Room for the film's bottom right carriage plate (decision 120)**: the rail seat on both right corner plates is 52mm wide in place of 60mm, with the 8mm off the carriage's side. The plate passes with 7.8mm to spare where it had none; no travel lost. The seats' welds are 6mm on every drawing and list, under each seat and up its open ends; the 3D now shows the one up the walkway cleat's upstand.
- **The cooler inverter's battery cables end at its real terminals (E113)**: they were drawn on the wrong side of it. Both have new paths past the charge fuse, with one more clip.
- **Safelight and cooler off for the exposure (decision 114)**: the operator puts on the red headlamp, switches the safelight off and leaves through the drum; the cooler goes off at its own control outside, just before the shutter opens, and back on after it closes. Battery readings come from the VictronConnect app, since the solar charger has no display. Three new checks on the finished camera.
- **The Image Coverage sheet says what makes the dark areas**: the edge of the wall cut at the sides, the carrier's star knobs on the diagonals, the carrier above and below.
- **The pinhole lights more of a film rolled forward (decision 108)**: the carrier's countersink goes from 100° to 120°. A new Image Coverage sheet shows how much of the picture is lit at each film position; the manual gives the depths for a whole picture (1,370mm back when flat). The line-of-sight sheet draws equipment beside the cone as beside it, and shows the limit of the pinhole's light.
- **Longer screws in the film's corner clevises (decision 111)**: M6×25 in place of M6×20, which ended level with its locknut; $9 more. The build checkpoints say to watch the 1.1mm to the rod-end boot at full swing.
- **Moving fits are checked**: `fit_check.py` measures every round part in its hole and the flat slides, and fails on a pair that should move and has no room. It found three: the panel's hub on its post, the film skate's rollers on their axles, and the film's X slides (decision 119, open). `film_reach.py` now fails on a gap under 1mm as well; it found the bottom right carriage plate rubbing on its rail's far seat (decision 120, open).
- **Corner skins of the hinged panel can be fitted, don't rattle and have room to grow (decision 118)**: an order of fitting on Hinged Panel Sheet 20 and in the construction sequence; black felt tape in the channels (+$16); far skins 2mm taller, rivet slots 11mm, ribs 2mm short at the top. The corner is now 62mm skin to skin. Checked for 30K either way. The felt is tried on an offcut first (build checkpoint 3).
- **Shorter screws hold the cable riser to the electrical panel (decision 117)**: #6 × 5/8in in place of #14 × 3/4in, whose tip stopped 0.45mm inside the 18mm board; now 3.6mm. No pack more or less.
- **Threads drawn on every section**: bolts, screws and tapped holes show their threads by the usual conventions, right through a tapped plate; small ones keep the simple form. All 14 systems.
- **Hinged panel sheets reviewed**: Sheet 2 shows how the frame is held to the pivot post (offset cut, plus a larger detail), Sheet 3 has the person centered in the drum, Sheet 4 shows the hinge bracket on the post in the closed and the swung position, and Sheet 20 says what holds the corner skins and what carries their weight.
- **No white boxes behind labels on a part**: they read as slots. The part keeps its color under the label and the lettering turns white where the part is dark. `sheets.py` counts a white box, a label on a part's lines, a label across a part's edge, a label partly covered and a faint label as faults on every sheet.
- **Screws have their real points**: every wood, sheet-metal and self-drilling screw, in 3D and in section. The joint check now also tests how much thread is left in the wood and how near the tip comes to the far face. Eleven screws stop within 1mm of it (question 117).
- **No gasket ring round the light trap's housing (decision 113)**: it pressed on nothing, and the door end is dark without it at all 8 drum positions. One foam roll fewer (−$59). The report's seal path 5 now says what does close that joint.
- **Brush holders riveted through both flanges**: the two middle holders on the light trap's drum get a second row of rivets, half a pitch from the first: 100 rivets in all, one more washer pack. The two end holders can't take one yet (question 116). Light Trap Sheets 3, 4 and 7, 3D, report, costs (+$3).
- **The drum lock shown in cross section**: Light Trap Sheet 8 Detail L cuts body, thread, spring, pin and knob in both positions, at 3:2. The maker's drawing gives the outline only, so the inside is marked typical. The 3D lock now has the maker's outline.
- **Leader lines kept short, and checked**: `sheets.py` counts a needlessly long leader as a label fault and moves its label to the nearest clear spot. A pointer whose tip touches nothing is a fault too. All 14 systems redrawn with it, no label faults left.
- **Six rivets on the light trap's roof and floor sheets moved 19mm along (decision 110)**: they stood over the open ends of the two front corner posts, with nothing to grip; they now bite the rail. Hinged Panel Sheet 6, 3D model and report.
- **Water System Sheets 2, 3 and 4 drawn from the Python definitions**: the equipment layout shows every pipe, pump and filter in its place, the drainage plan shows the suction pipe's real way to P-04, and the pickup is drawn as a true section with an elevation and a plan of its pipe. They correct the pickup's place, the deck height and the suction pipe's route and size.
- **Bolt and pipe rules on the real parts**: `joint_check.py` and `line_check.py` replace the old checks' bolt, pipe-bend and pipe-support rules, and fail on anything new. The bolt check also asks for 2mm of metal between a countersink and the next head or hole (decision 126). They raised three questions (decisions 109 to 111): short straights between water-pipe elbows, six rivets over open tube ends, and eight clevis screws level with their nuts.
- **Pump panel weight corrected, 55 to 52kg**: it is now weighed from the Python definitions. The old figure counted pump cable as water-filled pipe and each one-way valve three times. The weight report, transport options and tote frame load check follow.
- **All 11 web 3D models built from the Python definitions alone**: parts, scenes, labels, tags and click motions of the overview, construction, light trap, tote and pinhole disc models moved into `src/cad`, joining the six already there. The old scripts are read only to compare the two. In the light-trap viewer the tray, walkways and wall stays are now the defined parts, and the cargo doors have a tag of their own.
- **DV-01 waste run on the new tote sheets**: Tote Sheets 4 and 5 now show the line from DV-01 into the IBC-4 waste merge tee, with DV-01, CV-2 and CV-3, as the published sheets already do.
- **New drawings no longer read the SketchUp scripts for parts**: every part, neighbor and coordinate on the 148 new sheets now comes from the Python definitions. A few neighbors are drawn truer as a result: real elbows, hollow tubes and the tote straps.
- **Light on the picture measured (decision 108, open)**: a new check, `image_light.py`, traces the pinhole's light through the real holder at 13 film positions. The carrier's 100° countersink darkens the corners once the film stands forward of Yd 1770; options are written up, nothing is built.
- **Two grating clips moved 6mm in (decisions 107 and 112)**: the right walkway's two clips beside the film's bottom right tilt slide now clear it by 7.8mm (was 1.8mm). Marked on Walkway Sheet 10; the blueprint spec's clip count corrected to 28.
- **Fans on their own steady supply, with switches (decision 106)**: the battery charges at up to 14.6V and the fans are rated to 13.2V, so each fan now runs from its own 12V converter set to 12.8V, with a 10A fuse before and after it. The fans are the stronger 12HHB (an estimated 150–169 CFM for the two together, 10.2–11.5 air changes per hour; three prints in a cooling month take 1,675 Wh). The converters stand at the top of the electrical panel, made 248mm taller for them; FAN A and FAN B switches sit in the fascia, 845mm above the deck. The Operating Manual now switches the fans off for the exposure and on again after it. New Electrical Sheet 11 (build123d set). The solar charger moves up 40mm for the 100mm of free air Victron asks for, onto an aluminum sheet, with a cover over its terminals, a ground wire, and its wires drawn to the real terminals underneath. Parts, costs (+$182), energy, weight, checkpoints updated.
- **Water tees and flow diagram reconciled**: the parts list carried ten ½in tees; the design has five (X1 fill, Blue draw, IBC-3 draw, IBC-4 waste merge, and the trunk tee under the spray selector), so it now lists five and a spare. Water System Sheet 1 marks all five, draws SV-02 in the line as built, and gives the pipes as ½in PVC and the accumulators as 0.75L.
- **E-stops: one press now cuts every circuit**: the solar and shore charge wires join the battery ahead of the contactor, each through a fuse there, so neither can keep the busbar live. The two buttons are push-to-make, side by side, on a 2A fuse, with a 10A fuse on the contactor's own supply; both are McMaster 8382K265 now, with a label beside each for a battery fire. The operating manual test-presses both at every setup.
- **Airflow figure corrected**: the two fans together move an estimated 128–144 CFM, 8.7–9.8 air changes per hour, just under the 10 per hour target; the ventilation report shows how that is worked out. Measuring it, with both fans running, is now a check before the first exposure.
- **Room for a hand at the film rails' near thumb screws (decision 105)**: on both left rails the screw moves 25mm further from the pinhole wall, so its knob stands 21mm from the saddle's wall bolt instead of 8mm. The triangular side gusset it passes through is now a plain 100 × 50mm plate. Sheet E7 shows the near end from above.
- **Fan B on a shorter duct (decision 102)**: its baffle duct is 225mm deep instead of 300mm, at the same height, so the film plane's lower left corner clears it. With the left side toward the pinhole the film swings as far as its rails allow, tilt and swing can be set in either order, and the flat film comes to 330mm from the pinhole wall, where battery 1's strap buckle stops it. The fan's coiled cord runs along the wall to its box, and the Operating Manual now unplugs it before the panel swings and plugs it in after.
- **Water pipes laid out for real elbows (decision 109)**: lanes moved 3 to 14mm at the tote caps, the tray sump, the P-01 suction and the blue trunk, and two 45° elbows in each of three short side steps (X1 fill, IBC-3 draw, P-05 discharge). The pump board has a notch and the rear panel a wider hole for the P-05 pipe. `line_check.py` now tests every 90° elbow's hub against what stands around it. The steps that are still too short are questions 121 to 124.
- **Pipes step over the walkway arm on real elbows (decisions 92 and 97)**: the four under-walkway pipes cross the near cantilever arm inside the grating's depth, on 45° elbows drawn at the maker's sizes, instead of looping up through the deck. A 1/4in stainless cover on rubber closes the opening; its four screws take the place of four grating clips. An extra seat of beam tube holds the grating's corridor corner. The Plumbing Report and the Build Checkpoints say how to pick, sand and trim the elbows, since the maker allows them ±1/16in. All 28 grating clips are now drawn in the container model, and the film plane clears the cover and the clips in every position checked. New parts: Spears 417-005 and 427-005 elbows, the cover plate, rubber and grip tape.
- **Pipe-clip blocks held (decision 98)**: each block on plywood is glued and takes one #8 screw from the board's back; a block on the bare container wall goes on a welded M5 stud with its nut sunk. Support Detail Sheet 2 shows both and Sheet 3 gives the screw positions. At the TAP-01 and BV-05 risers, where the wall folds away, the block's first layer reaches sideways to a flat on two studs; the tray sump's clip and the lowest BV-05 clip moved with them. One clip on the ACC-02 run that hung clear of its board moved onto the wall.
- **120V lines wired as fixed wiring (decision 100)**: shore inlet to shore charger, and inverter to cooler outlet, in 14/2 UF-B cable with ground between four closed boxes, in place of loose 12 AWG wire with no ground. The inverter plugs into its line with a whole 2ft cord. A real 5-15P inlet (Leviton 5278-CWP) replaces a listing that was a socket. A GFCI on a short cord and an outdoor extension cord join the list. An electrician checks both lines before first use.
- **One cable for both pump circuits (decision 103)**: a 14 AWG 4-core round boat cable runs from the pump switch through the fuse box and the ceiling trunk, so a round gland can seal on it; the tray drain's two cores leave it above P-04, with no splices.
- **Film plane limits (decision 90)**: with the right side toward the pinhole the plane meets filter F3 or the solar rest rail before its rails run out, so the film plane report and the Operating Manual give the largest swing for each tilt on each side. They hold with the center at mid-rail.
- **Upper totes clear the container's corner castings (decision 86)**: one corner of each upper tote's cage is cut off and a 1in tube clamped across it. Nominal sizes, to be confirmed when the container and the totes are measured. The tote straps are pulled snug only, over edge protectors.
- **Totes can go in past the frame (decision 88)**: the eight front-bar cleats are screwed to the frame's uprights after the totes are in (6 × #12-14 × 1-1/4in self-drillers each) instead of welded on, and the wall hangers go on after the totes too. As welded, they left 886mm for a tote 1,000mm wide.
- **Walkway outside plates and welds (decision 85)**: the plates behind the wall brackets are now 3/8in and 1/2in flat bar, checked in bending between the wall's folds (safety factor 2.7 or more; the 1/4in plates reached 0.8 to 1.2), and start 10mm higher, clear of the container's bottom rail. The near and far decks have a 6mm bevel over the bracket welds.
- **120V wiring, reports corrected.** The electrical and safety reports now name both 120V lines in the container (the cooler's and the shore charger's), and say that an E-stop switches neither off. An electrician's check of both lines is on the build checkpoints.
- **Door end made light-tight (decisions 82, 83, 87, 91)**: the panel's center jambs run down to the cage posts' feet and all four feet are capped; the base brush runs jamb to jamb; the drum's foam rings are 1-1/4in wide, so the drum brushes end on them. Foam strips close the side walls' folds beside the panel, a packer bar closes the gap under the base, and the panel's top corners are cut back and sealed round the container's corner castings (nominal sizes, to be confirmed at checkpoint 2). Skin channels stop clear of the hinge bracket welds.
- Operating Manual: step references corrected after the renumbering, and a new commit check that a reference still points at the step it was written for. Electrical sheets: the solar array's voltage class and current corrected (24V-class, 20.6A).
- **Outside power panel and solar cables (decisions 84, 93, 95)**: the cooler's outlet lies on its side under its real cover, 137 × 141 × 78mm, which comes off for travel in favor of a foam-faced plate; the shore inlet moves up. Two covered busbars (Blue Sea 2314) join the three panels' cables. The solar cables run round the cooler, cut to 4.3, 3.6 and 3.5m. New manual steps for the cover, the travel plate and the solar leads. No light gets in at the power panel any more. +$46 to $64.
- Electrical: steps for making the main panel dead, with meter checks (Electrical Report §7.7), pointed to from the operating manual, the safety report and Sheet 10; an E-stop press or the main switch alone leaves solar and shore power on the busbar, and the reports now say so. Order for fitting the fuse box glands added.
- **Electrical board rebuilt around its cables (decisions 59, 63, 65, 66, 74, 75, 77, 94, 96)**: the main fuse sits on the battery post, so no battery + cable runs unfused; the fuse box is moved, fixed and rearranged so the thick cables bend no tighter than 78mm, with one gland per cable; every wire on the board has its own route (`src/models/electrical_routes.py`) and is checked with its real bends against every part. The switches sit in Ø67 holes, the contactor on a block, the fascia on four clips turned from the room. Fan A's cable goes down inside the riser. The bonding wire and the charger's battery − wire are now drawn. The upper near board's lower brackets clear the tote's pallet.
- **Water lines and pipe clips.** The walkway arms' back plates are 2in wide, clear of the lower totes; a tote may be up to 1,013mm wide. The Blue supply pipe along the tray sits 5mm nearer the wall, clear of the tray rim. Where two pipes run side by side their clips share one block, with every screw reachable. The slot strip on the hinged panel is notched around the transport eye.
- **The tote frame and the totes no longer take shapes from the SketchUp scripts**: its layout is in `src/generators/ibc_layout.py`, shared with the cut list and checked against the 3D builder at every commit; totes, friction pads, caps and breathers are defined in `src/cad`. The pipes, pumps and port box on their sheets still come from the water scripts. All 16 sheets are unchanged. The clash check adds decision 86: the upper totes' cages meet the container's top corner castings
- **The water equipment and most water lines come from definitions**: pumps, accumulators, filters, valves, line fittings and the port box (`water_kit_def.py`), and the fill, draw, filter, recycle and drain lines with their flexible jumpers (`water_lines_def.py`), the Blue supply, TAP-01 and spray lines along the pinhole wall (`water_routes.py`) and every pipe clip (`water_clips_def.py`), replace the SketchUp scripts' shapes in every 3D model, each checked to stand in the same place at the same size. The four lines that cross the walkway arm follow with decision 97. The filter board's wall studs and the spine cleats' screws no longer show twice in the new 3D models, nor do the power panel's four hood rods, there or on Electrical Sheet 6. The pinhole holder's welded wall adapter now shows its light opening.
- **The electrical system comes from definitions**: the panel's gear, switches, lugs and glands, the outside power panel's fittings, lights and pull switches (`bought_electric.py`, `electrical_kit_def.py`), every cable with its clips (`electrical_wires_def.py`), and the cable trunk (`electrical_trunk_def.py`) replace the SketchUp scripts' shapes in the electrical, water, overview and construction models, each checked to stand in the same place at the same size. The pumps' cable routes are now named once (`pump_routes`) for the 3D models and the definitions. The coiled spray hose follows the same rule.
- **Ceiling cables have their own lanes**: in the trunk they lie in three rows, so a branch to a light passes over or under the rest; the light cables turn up into their strips and stop there; the pull-switch loop stands clear of the wall for its clips; P-01 and P-02 each have their own cable from the distribution block; Fan B's cable is the real one in the construction model; the overview has one cooler. Electrical Sheet 2 shows the light-trap drum at its place outside the door.
- **Water drawing errors fixed**: the spray bar's wheels stand on the tray floor; the lash rings are drawn at the bought part's sizes; a tee where the spray riser leaves the blue trunk; the corridor plumbing panel (Plumbing Panel Sheet 1, Electrical Sheet 4) and the cooler inlet box (Ventilation Sheet 5) are no longer drawn mirrored; tray seam bolts, valve names, pipe sizes and rest-rail length corrected; walkway arms, brackets and corner plates drawn once. The combined corner plates go in at build step 3.2, with the frame that ends on them.
- **Right walkway, wall cleats:** back-plate and shelf cut off at the long beam's face, so the near end beam no longer runs into the plate; load check added.
- **Electrical fascia screwed straight to the side lips** in place of 4 angle clips: 4 #8 × 2in wood screws, 12 screws and 0.2m of angle fewer, and the far lip back to one depth.
- **Electrical and water 3D models built from the definitions alone** (`electrical_web.py`, `water_web.py`): same parts, scenes and labels as the old scripts, every difference listed with its reason in `same_model.py`. The negative busbar, the safelights and the solar minus sockets have their own colors again.
- **3D models built from the definitions alone**: the film plane, the spray bar and the classroom camera, with the same scenes, labels and click motions; `same_model.py` compares each with the old one and lists every accepted difference with its reason.
- **The clash check covers every system defined so far, moving parts included**: the hinged panel through its full swing (`sweep.py`) and the film plane at its limits (`src/cad/film_reach.py`), against the container's true castings, rails and wall folds. It adds decisions 87 to 91, and decision 86 has a new recommendation. Every contact it finds in the whole container now has a stated reason, a decision or a listed drawing error; the last ones add decisions 93 (solar cables through the cooler), 94 (the fuse box moved and rearranged so every cable gets a gland and the thick battery cables get bends they can make), 96 (the main fuse on the battery + post, a cable in place of the copper bar) and 95 (busbars to join the solar cables in the power panel).
- **The drum's full turn is proven clear on the defined parts** (`src/cad/turn.py`, half a minute, no angle step): only the two bearings' own fits touch, and nothing else comes closer than 3.0mm.
- **Load, light and reach checks for decisions 85 to 90** are in `docs/build123d-decisions.md`: 87 now needs foam and sealant under the castings, 88 needs six screws per bracket, 90 has a full table of tilt and swing limits, and decision 92 is new (the film's bottom right carriage meets two pipes on the walkway deck).
- **Clash check on the new 3D parts (`src/cad/clash.py`)**: measures the shared volume of the real solids, welds and container included, with the same lists of intended contacts and waiting decisions. Walkway and shelf are done: every old finding is found again, and it adds decision 85 (walkway welds under the deck edges, in the bottom rail and at the end beams). Shelf Sheet 1 shows again which way the tap valve's lever closes
- **The tote frame goes in as one finished piece.** Construction steps 1.1 and 1.7 fitted its top ring on site, after the totes; it is welded in the shop, and the totes slide in past it.
- **Shelf and walkway parts moved off the SketchUp scripts (`src/cad`)**: bought parts and pipe routes have their own definitions, and every part, scene and label of the walkway's 3D model comes from them. Two links remain until those systems move: the shelf's battery shelf is read through the electrical definition, and the IBC frame's layout numbers come from the corridor script. A comparison finds the walkway's parts in the same places and lists the five drawing faults it corrects
- **Light test (`src/cad/light_check.py`)**: floods the 3D model with light from outdoors at the door end (drum in 8 positions) and at every wall opening, and looks for a straight line through the three air ducts. It takes about 2 minutes and is run by hand. It found the gaps in decisions 82, 83 and 84.
- **Shelf plates, fan ducts and the inside center skin fixed (decisions 71, 72, 73)**: 3mm fillet welds sized and placed on the shelf's wall plates; each fan duct's wall end turned out into a lip with 8 M4 screws threaded into the 3/16in aluminum plate below it (both wall plates added to the parts list, $15–25 each estimated); 42 blind rivets on the hinged panel's inside skin. One more rivet 100-pack ($13.83). The six-monthly checks gain the duct screws.
- **Cooler opening and power panel moved toward the pinhole; cargo doors fold right back (decisions 37, 56)**: the cooler's wall opening and light-trap box move 330mm (opening at X1,330mm) and the external power panel 278mm, so the folded near door clears the duct. One pull switch moves past the box. Every wall bolt behind the doors is now countersunk and flush (M12×70, 91263A945), two walkway bracket plates go to 5/16in, and the film rails' two far-wall flanges bolt into 1/2in tapped outside plates (8 M12×55, 60 N·m), so no nut stands behind the far door.
- **Electrical backboard fixed to the wall (decisions 57, 58, 60, half of 59)**: 8 weld studs with the board on the wall flats, side lips screwed from behind, angle clips under the MPPT cross-member and the battery shelf. The gear stands 18mm further into the room. The fascia's clips are still open.
- **Batteries, inverter and solar controller fixed (decisions 61, 62, 64)**: a 1in cam-buckle strap round each battery pack through slots in the backboard, #6 screws and M5 washers through the inverter's and MPPT's feet. One more strap 4-pack ($10.98). The packing-up list gains a strap check.
- **Power-panel cover hood bolted on (decision 70)**: 4 M6 rods through the face plate's corners, sealed outside by a cap nut on a bonded washer; the hood comes off from inside with four nuts. No welding on the plate.
- **Corridor spine boards and filter board fixed (decisions 67-69)**: six ply cleats, each on four screws staggered in height so none meet; three of the cleats are new, on the upper spine. The filter board hangs on 18 M6 weld studs with no hole through the wall. The stud pack, nuts and screws are in the parts list.
- **Tote size limit recorded**: the frame takes a tote up to 1,200 × 1,005mm. A true 48 × 40in (1,219 × 1,016mm) one does not fit; many US listings round. The build checkpoints measure one before buying, and all four on arrival.
- **Clash check covers every part**: each straight pipe and cable is tested against the true shape of every other part, not only a named list; the fuse box had been left out by name. Intended contacts are listed one by one with a reason. 11 clashes over the power panel and through the fuse box are listed as waiting for a decision and repeated at every commit.
- **Clash check now also tests part against part**, and the bends of every pipe and cable. Every intended contact is named with its reason; anything new stops the commit. It found three more clashes (decisions 79–81). Bolts, screws and rivets are not in this test.
- **Clash report without SketchUp (research branch only)**: the commit gate accepts a report made from the generated model code (`check_interference.py --offline construction --write`). It fails on a stale report or any finding; the 10 box overlaps the offline run can't rule out are listed one by one with their reasons and depths. Other branches still need the live report.
- **Spray bar, tray, shelf and solar fixes, from the build123d decisions.** The carriage wings are notched round the axle heads (two wings of each
  hand). The end tray panels' gutter step is bent 2.5mm nearer the rim, so the steps nest at the seams, and the five slope shims have positions.
  The chemistry shelf's eye bolts are cut to 18mm and 7mm so nothing passes through the board or the wall, and its position is corrected
  everywhere (front edge 244mm from the wall). The solar panels face the sun in 3D.
- **Accumulator clamps chosen:** McMaster 45945K37, smooth-band worm-drive clamps, $13.73 each. The same slots fit them.
- **Walkway fixes, from the build123d decisions.** The bearing plates at the two width changes are 54mm wide, so the clip screws tap 9.9mm in from
  the edge; one list of clip positions feeds every sheet. The left walkway's floor-post feet are 70mm wide, with a 5mm weld on three sides and a
  flush 3mm bevel weld on the tray side. The container's nominal outside sizes are constants, ready for the measured values.
- **Hinged panel and film plane, from the build123d decisions.** A riveted, sealed HDPE strip in three pieces closes the 15mm slot under the
  leaf's top rail. The film plane's backing board has 16 blind relief holes, Ø8 × 2mm deep, behind the corner-bracket screw tips.
- **IBC frame and water panel fixes, from the build123d decisions.** W1, W2 and W9 are a fillet in the corner and a flush groove weld where
  faces line up, each checked on one fillet alone. The side-board brackets are 1-1/4in angle, so every tee-nut sits wholly on its board. The rear
  panel and the arm's backing plate are chamfered over their welds, three pipe clips moved onto solid board and rigid pipe, the accumulator bands
  have their slots, and the filter board's joint is at X3470.
- **Hinged panel, from the build123d decisions.** The center-zone face skins are trimmed to fit (exterior 960 × 2,016mm, notched; interior 1,036 × 2,083mm)
  and now in the 3D models. The thrust collar rises to Z133 to meet its bearing, the bay caps are cut 968.4mm wide, the stay anchor plates are
  drilled Ø17.5, and the apron strip blanks are 170mm high. The far-left rail bracket stays on the wall when the rail lifts out.
- **build123d proof of concept.** The water model builds as true solids in build123d from the unmodified SketchUp
  generators (`src/cad/`), with STEP and GLB export, an offline browser viewer and a natively modeled
  wall hanger. The light trap follows with its moving parts: exact swept clearance, a self-hosted viewer that a report page can
  embed, and Sheet 1 cut from the solids. Findings are in `docs/research.md`; the SketchUp workflow is unchanged.
- **Drum and housing defined once (trial).** One Python definition generates the checks, all 13 light-trap sheets with their fastener
  internals, and the drum in the light-trap web model, with the SketchUp scenes and callouts. Not used by any report yet.
- **Every system defined once in Python (trial).** Each made part has one definition; 151 sheets and the made parts of all 11 3D models are
  generated from it. The models open in the self-hosted viewer with their scenes, build steps and motions. The published drawings
  are unchanged. Open choices and the errors found are in `docs/build123d-decisions.md`.
- **Walkway brackets on the wall's flats.** The near and far brackets stand on inner flats of the corrugation, up to 556mm apart, with
  their lower bolts at ±22mm so every crush sleeve bears on flat sheet. Tube seats carry the four deck ends, the near deck is three
  panels, and the grating check uses the real 1½in-mesh table. One constant sets where the flats fall: measure the container first.
- **Film plane fixes.** The BR rail seat stands under its rail (X4624). The slide levers' studs are cut to 10.5mm and pass a hole in the pad, so they
  grip the bar. The pinhole shim's size is now a marked placeholder to fill in when it is bought.
- **Pivot-corner light gap closed.** A plate and seals swing with the leaf up to the pivot line, and a fixed plate closes the rest.
- **Evaporative cooler stowed turned.** It stands with its narrow side along the wall, clear of the parked panel and the stays.
- **Hinged-panel report: self-hosted 3D model.** The light-trap model is served from the site (`docs/models3d/`) in place of the
  Sketchfab embed. It plays the change to transport mode step by step and interlocks the panel, drum and cargo doors. Each
  scene is zoomed to its own parts, and callouts no longer cover each other.
- **Build checkpoints page.** What to measure at six points, from before buying the container to the first exposure, with the drawn
  size beside each and what changes if it differs. The construction and container reports point to it.

## [0.21] — 2026-12-24

- **Manufacturing-ready blueprint pass.** All six systems (hinged panel and light trap, IBC frame and walkway, processing tray and spray bar, film plane, electrical, optics and chem shelf) were brought to a buildable standard, so the 2D sheets, the 3D models, the reports and the parts list describe the same parts. Hundreds of typed-in labels now read the constants, every plan view is drawn from above, and new fabrication sheets cover the fixed door frame, the corner-zone skins, the skate guide bracket, the light-trap cut list, the plywood offcut strips, the pump-run support boards and the IBC frame (split into shop sheets for the bar ends, lash rings and brackets, datums and the cut list).
- **Film plane: full tilt and swing on a skate that can't tip.** A super-swivel rod end replaces the U-joint at each corner, and the combined tilt and swing limit is a generated table checked pose by pose. Two stainless guide bearings per skate run between the rail web and a ¼in lip and take the corner's roll load. The top rails are coped to pass under the container's top side rails, the left rails lift out without tools, a rack-back stop sets the focus datum, and the cross-slide carriages are cut at their bar's stock section. The pinhole is centered on the image (X 2,442mm, Z 1,253.5mm); the focal length and f-number are unchanged.
- **Hinged panel, door frame and light trap.** The panel stops on a 2 × 1 × 0.120in door frame drawn for the doorway: threshold, stiles and a ¼ × 4in header plate bolted inside the door header, with nothing in the corner posts. The swinging corners are the 2 × 2 frame with floating HDPE skins, the perimeter seal is EPDM on all four edges, and a fixed far box closes the slot at the pivot end. The light-trap cage is cut from stock tube, a rolled angle ring puts every rivet on steel, the bay mouth edges are an outside angle trim, the axle-beam notches are sealed with the ¾in EPDM, and a continuous foam ring at each drum end closes a multi-bounce light path.
- **Swing pivot, transport swing and drum lock.** The pivot post is a 3.500 × 0.250in steel tube in a Ø112 hub, bolted to the floor-anchor sub-plate and tied to the container's top side rail by a bolted bracket in blind rivet nuts. The two transport stays are rigid turnbuckles pinned at both ends, so either one holds the swung panel both ways. A new lint gate sweeps the panel through its 56° transport swing, and the drum locks for the move with a captive plunger in its bottom cap.
- **Processing tray and spray bar.** The pan is three shingle-lapped, bolted panels cut from 60 × 120in sheets of 316 or 304, with the seam clear of the pickup well and the overall size unchanged. A 7mm press-brake gutter falls 1:400 to a real 6.4mm well, and the pickup is a low-profile strainer lying face-down on the well floor, so P-04 self-primes without a foot valve. A new sweep rolls the spray bar through its whole travel and checks every part; the beam sag uses the real 4,288mm span, and the bar carries 40 jets at 104mm pitch. The pan mass is derived (124 kg empty, 181 kg operating).
- **IBC frame and tote restraint.** The frame uses stocked sizes: 2 × 1 × 0.120in front bars on drilling-screwed cleats (nothing reaches into the tote cage), 1 × 1-1/2in end-wall D-ring plates, and 0.120 tube bought as 20 ft sticks. The D-ring is rated 2,000 lb, which now governs the tote tie-downs (SF 3.76), and 24 friction pads drop the stack top to 2,333mm, 55mm under the ceiling.
- **Walkway.** The grates stand 10mm off the walls on longer cantilever arms (SF 2.03 standard, 1.80 widened), the cranked inner beam is five mitered 2 × 1 pieces, and the grating clips fix with M6 screws into rivet nuts. The grate pieces now cover the arms they end on and still nest on two 36 × 120in panels.
- **Electrical rebuilt around real parts.** A Renogy Mini 100Ah battery and Renogy RSP200DC 24V-class panels (stowed on edge on the near walkway for the move), a 400mm EP column with four Blue Sea switches in start-up order, relay-switched safelight and white light, and IP68 pump switches. Every lug, terminal and length of wire is in the parts list, and the circuits run A–F. White work light is four COB runs (about 290 lux, computed from the layout). Nothing electrical is screwed through the wall or roof sheet: the ceiling trunk is screwed to the top side rail, and every wall and roof clip sits on a welded stud or a ply shim block.
- **Everything inside the ISO envelope.** The external power panel is recessed into the pinhole wall, the X1/X3/X4 ports sit in a welded recess box, and the cooler inlet is a light-trap baffle box on the inside face. The 3D walls are drawn at their real corrugation depth (30mm sides, 36mm ends), so every wall bolt shows its true grip.
- **Fasteners drawn true and consolidated.** A fastener catalog (part number → head, nut and washer sizes off the vendor drawings) drives every bolt and screw in the 3D models, and drawing them true fixed four joints with the head on the wrong side. Two consolidation passes retired 33 SKUs and 36 packs (−$376–410): every M12 wall bolt is one M12×75 length, everything outside the spray bar and film plane is zinc, and inch machine screws moved to metric (wood screws stay inch).
- **Parts and procurement.** One orderable part per registry row; every metal item is an imperial stock order with an inch cut list. Bought parts are drawn from their datasheets, and every 3D purchased part now has a datasheet on file or a recorded none-published note.
- **Reports and drawing conventions.** Each system report covers what and why with its explanatory sheets inline, and every fabrication drawing moved to an Appendix A with a sheet index. Short dimensions draw their arrows outside, fabricated sizes print as whole mm, inch stock prints inch first, and `tidy_labels` finds and fixes label overlaps. The brochure renders in-page links as plain text, so it builds on current fpdf2.
- **Models and tooling.** `resend_models.py` re-sends, checks, saves and pushes stale models in one unattended run. Overview and construction now include every subsystem part, and a lint gate fails any part left out unless it is a listed exclusion (the solar array stays out of construction). Overview scenes are labeled by what they show, and construction opens on its last phase. New gates cover typed-in drawing geometry, every view of a part changing together, datasheet gaps, inch stock printed as mm and over-precise labels. The interference check now also flags solids inside plywood, and unused legacy water-routing branches were removed from the model code.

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
