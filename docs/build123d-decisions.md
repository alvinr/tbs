<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal: decisions for the build123d conversion on the `research` branch — NOT published. -->
# build123d conversion — decisions for review

Write **Y** (take the recommendation) or **N** plus a word on what you want instead, in the Answer column. "All Y except 8 and 26" is
fine too. The numbers are fixed; each has its problem, choices and today's state under *Details*. Nothing here has been applied beyond
what its *Now* line says.

**Status:** all systems converted (2026-12-24); your answers are in and applied (2026-12-25), except 37, which waits for 56, and 43, whose proposals are 57 to 73. What was done is at the end.

## Sheet review

What has been reviewed and signed off. Once a sheet is signed off, any commit that changes it says so in the last column, with the reason, so
a sign-off is never out of date without showing it.

### 2D sheets

| System | Sheets | Status | Signed off | What was asked for | Commit | Changed since sign-off |
|---|---|---|---|---|---|---|
| Light trap (`drum`) | 14: `lighttrap-sheet1` to `lighttrap-sheet14` | Signed off by the owner, with three changes | 2026-12-27 | 1. Sheet 4: rivets through both flanges of each brush holder. 2. Sheet 5: leader lines as short as possible while clear of the drawing, and the same as a general check on every sheet. 3. Sheet 8: the drum lock itself shown in cross section | `156df9c8e` | Decision 113 (gasket ring removed): no sheet drew the ring, so none changes. It is gone from the 3D models, report and costs. `6ffeecf49`, drawing only, no part or size changed: threads are drawn on every bolt and screw and in every tapped hole, right through a tapped plate, as asked for all sheets on 2026-12-27; no white box stands behind a label on a part; screws have their points; Sheet 4's rim angle leader no longer crosses a dimension, Sheet 5's mount-plate labels stand apart and clear of the weld. 2026-12-27, two labels moved and nothing else, agreed beforehand: Sheet 4 "11.1mm GRIP" now stands above the cap, and Sheet 11 "52.3mm STANDOFF" to the left of the stile, so neither lies across a part. Drawing only, agreed on 2026-12-27 ("yes, make all fab sheets black and white, keep both signed off"), no part and no size changed. **Sheet 1:** the handle's 331mm dimension now stands inside the 663.6mm one. **Sheet 2:** black and white; the rivets to the ring are solid dots and those to the H-mullions open circles, where they were red and blue, and the note says so. **Sheet 3:** black and white; open circles for the opening-edge channel, solid dots for the rim angles, crosses for the brush holders, where they were tan, red and gray, and the note says so. **Sheet 5:** the 30mm shaft dimension stands inside the 38.7mm ring and beam ones. **Sheets 6 and 11:** black and white. **Sheet 2** again: its note names the ring rivets by their dot, not "red" 2026-12-27, the redrawn sheets approved by the owner: "Light trap: 1, 2, 3, 5, 6, 11 - approved". 2026-12-27, drawing only, no part, size or position changed. **Missing hole dimensions**, approved ("Light trap 2, 3, 4 and 11: yes, proceed"): **Sheet 2:** the mullion rivets 8.9mm from the edge, and that both panels are drilled alike. **Sheet 3:** every rivet row from the left jamb, the rim rows and the brush-holder rows as first hole, pitch and count; labels moved off the rows. **Sheet 4:** the rim pitch is "at the cap's radius (374.5mm)", and the brush-holder rivets are 107.5mm apart as drilled, where it gave the 120mm limit; Sheet 7's note gives the same 107.5mm. **Sheet 11:** the set screws, the rivet-nuts and the lowest one from the stile's end. **Color** ("Cross sections can be in color, this helps the viewer. Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan"): **Sheet 4's** developed rim strip and **Sheet 8's** cage elevation, plan and member ends are black and white, welds solid black; Sheet 8's Detail L keeps its color. **Sheet 11** is back in color 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 3 drum-opening edge; Sheet 6 circlip detail. Sheet 14 is new, 2026-12-28 ("yes" to the 10 new shop sheets): the drum-lock receiver block, handle stile, stile end plugs and end-retainer plate, every hole placed. Approved by the owner 2026-12-28 ("New shop sheets: approved"). Sheets 1 to 13 say "of 14", nothing else changed. 2026-12-29, **redrawn after the merge with `main`, waiting for review**; the approved pictures stay in place until then. The design is `main`'s, already in the reports and parts list: the sheets now follow it. **Sheet 1:** the mullion ties, hidden behind the cut, in place of the long channel-support strips. **Sheet 2:** panels 691mm and bands 551mm wide (were 698 and 559), held 3.5mm back at each edge so they stop short of the H-mullion's web; mullion rivets 6.4mm from the edge (were 8.9); new holes for the L-clips' rivets, 36.5mm from each end. **Sheet 3:** end brushes 16.5mm in from the jambs, middle ones 303.2mm from the seam (was 308.7); channel rivets 44.4mm from both ends; the detail shows channel, brush holder, shell and filler strip riveted together. **Sheet 4:** the note on the end holders and the bead's thickest, 1.5mm. **Sheet 7:** brushes in their new places, 91.7° apart and 85° across the opening. **Sheet 8:** eight short mullion ties with their clips in the plan, in place of the strips. **Sheet 9:** larger page; Detail B's H-mullion at its true size; new Detail C, one tie and L-clip. **Sheet 13:** ties, clips and filler strips in the cut list. **Sheet 14:** larger page; the tie, L-clip, channel end and filler strip as shop drawings, every hole placed. Sheets 5, 6, 10, 11 and 12 are unchanged. The same day, decision 116: **Sheet 3** shows the second rivet row on each end brush holder, 15 through the inner flange, in the flat pattern and the detail; **Sheets 4 and 7** say so in their notes. **2026-12-29, the merged design** (mullion ties, true-size H-mullions, coped edge channels, end brushes 16.5mm in with their second rivet row): Sheets 1, 2, 4, 7, 8, 13 and 14 approved by the owner ("other sheets approved"). Sheet 3 (brush holder flange through the channel leg) and Sheet 9 Detail B (HDPE through the mullion) came back and are corrected in the part definition: the channel sits square to the end holder, so the flange lies flush under its leg; the HDPE lies flat in the mullion's slot and curves away outside it. Both approved by the owner, 2026-12-29. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `lighttrap-sheet14`, `lighttrap-sheet9`. |
| Hinged panel (`panel`) | 23: `hingepanel-sheet1` to `hingepanel-sheet23` | Signed off by the owner, after a second review with all eight points and the threads in | 2026-12-27 | 1. Sheet 2: show how the frame is secured to the post. 2. Sheet 3: the person centered in the drum. 3. Sheet 4: the hinge frame's connection to the pivot post. 4. and 5. Sheets 6 and 11: white boxes behind text look like cut slots. 6. and 7. Sheet 13 Detail C and Sheet 16: screws need their points. 8. Sheet 20: how is the HDPE secured in the U-channel? "let me review after the changes" (2026-12-27) | `7de020322` | 2026-12-27, Sheet 15, from decision 129: the processing tray drawn behind the panel. Its floor line is 3mm higher and its gutter shallower; the rim, every part of the panel, every size and every label are as before. Sheet 15 again, from decision 132: the walkway's feet drawn behind the panel are 80mm wide where they were 70, and their bolts 44mm apart where they were 36. Nothing of the panel, no size and no label changed. Before the sign-off, labels that ran across a part's edge moved on Sheets 1, 10, 14, 15 and 18; no part or size changed. Still to come: decision 119 (the hub), if built, changes Sheets 10 and 14, and those two then go back to the owner. Drawing only, agreed on 2026-12-27 ("yes, make all fab sheets black and white, keep both signed off"; "yes, add the missing hole dimensions, keep both signed off"), no part and no existing size changed. Black and white: Sheets 6, 11, 12, 18, 19 and 20. **Sheets 1, 10, 17 and 18:** dimensions reordered, the shorter nearer the part. **Sheet 6:** the first hole, pitch and count of every rivet row on all nine pieces, and the four pull-handle holes in the interior skin. **Sheet 11:** the two rows of frame-tab holes 23.1mm from the edges, the four top-cleat holes. **Sheet 12:** the latch hole at the middle of its tab, 35mm each way. **Sheet 17:** the thread on both ends of the turnbuckle, and the note that threads are symbolic. **Sheet 19:** the header bolts 66mm above the plate's lower edge, the tie bolt 135mm from its end, the box bolts' heights and 1in from the edge; dimensions reordered; the tie bolt and tabs are black, so the key no longer says blue. **Sheet 20:** the rib rivets' rows, the round hole's place in each skin and rib; the rib is in short dashes and the skin's edge in long ones, where they were white and blue, and the two labels say so. **Sheet 6** again: the four pull-handle holes drawn, their 20.1mm from the edge printed, and the near slot strip's notch label moved off "467.2mm" 2026-12-27, the redrawn sheets approved by the owner: "6, 10, 11 - apporved", "17 to 20 - approved"; Sheet 1 "had leader crossing, can that be easily fixed?"; Sheet 12 "since this is a cross section, this can be in color, my mistake to ask you to change it" Drawing only, 2026-12-27, no part, size or position changed; the owner's words are quoted. **Sheet 1** ("had leader crossing, can that be easily fixed?"): the labels of the interior pull handle, the 2×2 steel jamb, Fan B, the latch, the fixed far box and the swing note stand at new heights, the lower bearing's leader ends further left on the same beam, and the 120mm and 1056mm center-zone texts stand beside their old places, so no leader crosses another leader or a text. **Sheets 2, 3, 4 and 15** ("yes, proceed"): no white box stands behind a text; on Sheet 15 the 25mm stands above its two dashed lines. **Sheet 12** ("since this is a cross section, this can be in color, my mistake to ask you to change it"): back in color, with its new dimensions. **Sheets 18 and 19** ("yes, proceed"): the three lip-screw holes drawn and located, one in Sheet 18 Detail B (35 and 13mm) and two in Sheet 19's wall-tab plan (43.4, 86.8 and 13mm). **Sheets 8, 9 and 14** ("Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan"): 8 and 9 black and white, welds solid black; on 14 the elevation and the bracket-and-welds view black and white, the plan section still in color. 2026-12-27, drawing only, three faults of that change put right: on **Sheets 8 and 9** the member outlines run through at every welded corner and the welds are solid black (they had been white patches over the lines); on **Sheet 12** Detail A the "EPDM cut seal" label no longer runs onto the bridge tab; on **Sheet 14** two stray specks at the top edge of the weld view are gone. **Sheet 1:** the lower bearing's leader ends 70mm further along the same beam 2026-12-28, decision 133, 2, approved by the owner as written up ("yes"): **Sheets 2 and 6:** the 66 rivets along the bay walls' mouth edges go on through the cage post's wall and are the longer 97525A435; the Ø8 clearance holes behind them are gone. Same places, same Ø3.3 holes in the skins 2026-12-28, decision 135, approved by the owner ("yes"): **Sheet 15** shows the left walkway's three middle posts 4in wide on 127mm feet; same heights, same clearances Decision 138 ("both decisions approved", 2026-12-28), a 1/4in plate welded into each end of the pivot-edge stile: Sheet 8: weld W8, the plates in the member schedule; Sheet 9: weld W8; Sheet 14: the end plate in section and as a blank, one note; Sheets 1, 10 and 20: the plates seen in the stile, lines only. 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 11 tee-nut hole; Sheet 18 Detail E and the section of Detail F; Sheet 19 wall tab, side-wall fold, sill screw and tie bolt; Sheet 20 section at a rib and the floating edge. 2026-12-28, the owner: "hing-panel diagrams approved": Sheets 1, 8, 9, 10, 14 and 20 signed off again as decision 138 changed them. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Sheets 7, 10, 11, 12 and 19. Sheets 21, 22 and 23 are new, 2026-12-28 ("yes" to the 10 new shop sheets): pivot post and hub; frame fittings and fixed boxes; the corner apron with every hole in a table. Approved by the owner 2026-12-28 ("New shop sheets: approved"). Sheet 14 gains the hinge bracket block by itself, with its 50mm width, 99.8mm length and round cut ("yes" to the 7 updates). The other sheets say "of 23", nothing else changed. 2026-12-28: Sheet 21 marks the hub tube, its section, the post's journal bands and note 3 "HOLD: not to be made until decision 119 is settled", since the hub as drawn can't go on the post. Sheet 22: the slot and notch widths have their own line, so their numbers no longer run into the next ones. Decision 142, 2026-12-28, approved: Sheet 16: both strip battens 8mm taller at the lower edge, Detail F with the edge and its 12mm; Sheet 23: battens D and E 54mm, their holes 8mm higher from below, the #6 pilots Ø1.6 after the maker's drawing (were Ø2.5); Sheet 3 shows the taller batten. Decision 143, 2026-12-28, approved: Sheet 10 shows and names the thrust collar's 5mm weld; Sheet 21 marks the collar's height on the post, 125.1mm from the lower end, with the weld and note 6. 2026-12-28, decision 146, approved, dimensions only, no part moved: Sheet 19 gives the near stile's bolt line (1in from its edge) and the threshold's hole line (½in from its face); Sheet 12's stile label points to Sheet 19 for the bolt holes. Sheet 12 approved 2026-12-28. **Sheet 19: changed 2026-12-28 ("yes, fix sheet 19"), approved the same day ("other sheets approved")**, drawing only, no part moved: the eight header bolt holes and the tie bolt hole at their true Ø11 with center marks, and the key says so; two dimensions added, 16mm from the end bolt's center to the notch's edge and 15mm from the tie bolt's center to the plate's lower edge; the wall tabs at their true ¼in width, which had been drawn double and seemed to touch the stile. 2026-12-29, wording only, approved the same day: Sheet 17, note 2 names the galvanized jam-nut pair 3000T757, one per stay, as in the parts list (it named the plain steel 2995T902). **2026-12-29, the merged light trap seen from the panel's side, and Sheet 17's jam nuts (3000T757 pairs):** Sheets 1, 3, 4 and 17 approved by the owner. Sheet 2 came back: the plan of the hinge bracket showed no weld, because the cut passes between the W6 beads on its top and bottom edges. They are now drawn there, dashed and labeled: approved by the owner. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `hingepanel-sheet1`, `hingepanel-sheet11`, `hingepanel-sheet12`, `hingepanel-sheet14`, `hingepanel-sheet15`, `hingepanel-sheet16`, `hingepanel-sheet17`, `hingepanel-sheet18`, `hingepanel-sheet19`, `hingepanel-sheet20`, `hingepanel-sheet21`, `hingepanel-sheet22`, `hingepanel-sheet23`, `hingepanel-sheet3`, `hingepanel-sheet5`, `hingepanel-sheet6`, `hingepanel-sheet8`, `hingepanel-sheet9`. |
| Film plane (`film`) | 20 | Signed off by the owner, after a second review with all seven points in | 2026-12-27 | "1. sheet e5, we are missing the view of the rail break (beam hides it), we perhaps need another diagram from the film brake side 2. sheet e6 - the tie rob end doe snot have its thread 3. sheet f2/3/4/8/9 - we hve been doing fab sheets in black & white, why doe sthis have color? 4. sheet f3 - details G, the CSK bolts look too close together 5. sheet f6 - detail a, the distance from the top holes doe snot have a dim v 6. sheet f7 - the dim v's are nost nested by hight like the orginal 7. sheet f9 - detail d, the left vertical is not aligned with the seat edge". Second review: "film plane: signed off" | Points 1, 2, 3, 5 and 6 are drawn (2026-12-27): E5 has a View D of the rail brake from the web side; the rod end and the other bought parts show their threads; every F sheet is black and white, parts told apart by hatching; F6 has the 25.4mm; dimensions nest shortest inside on every film sheet. Points 4 and 7 were design faults, approved as 126 and 127 and built 2026-12-27: E7, F2, F3, F4, F9 and F10 changed. The centers of all holes on the F sheets are now dimensioned or stated (F2, F3, F4, F5, F8, F9 and F11 changed) | `c06d79c85`, drawing only, announced to the owner before the sign-off: F11 View B gives the M6 lock screw hole its 12.7mm height above the seat; F3 View B's guide bracket pointer no longer crosses the top right countersunk hole 2026-12-27, drawing only, approved by the owner ("Film plane F2 and F12, hinged panel 18 and 19: yes, proceed"), no part, size or position changed. **Sheet F2:** Detail L says the lip bar's M3 taps are "on the bar's centerline". **Sheet F12:** the clevis base's first hole is 12.4mm from its edge. On Sheets E5, E7 and E9 a few stray specks at a view's edge are gone 2026-12-28, decision 133, 4, approved by the owner as written up ("yes"): **Sheet F11:** the weld under the walkway beam's seat is left out for 20mm at the lower bolt's washer, 10 to 30mm from the plate's edge 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet F2 Detail L; Sheet F3 Detail G; Sheet F8 Detail D. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Sheets E2, E5, E6, F5 and F11. Sheet F3, one line added to note 7, 2026-12-28, approved by the owner ("Shall I put the right-hand skates on their beams on the bench, before the beams go up (A)? yes"): the right rails go up with their skates on. Sheet E8 View B, 2026-12-28, approved by the owner ("shall I have Shelf Sheets 2 and 3, Film plane Sheet E8 and Spray bar Sheet 2 redrawn so that screws that don't touch no longer look as if they do? yes"), seen and approved the same day: "4 re-drawn are approved". Drawing only, no part moved: the lip and bridge screws just outside the view's left edge are no longer drawn over each other on that edge. 2026-12-28, decision 146, approved, dimensions only, no part moved: Sheet F2 places the removable rail's lip screw holes (119.1mm from the near end, then 7× 281.6mm; 3.2mm in from the toe, Detail L); Sheet F3 shows the guide bracket from above, with its bore 8mm from the side and 31.4mm from the back. "Film plane F2 and F3, Hinged panel 12 , and Shelf 5. Approved" (2026-12-28). 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on E5 and E7 **2026-12-29, redrawn to the merged design, waiting for review: Sheets E2, E6, E9 and F8.** The film backing board is bolted through the frame's flat leg, 28 M4×12 flat-head screws with nyloc nuts behind, so the 28 holes are plain Ø4.5 and nothing is tapped. E9 View A shows the screw, the nut and the tip 0.8mm past it; F8 calls the holes Ø4.5 clearance and gains one dimension, 25mm from the frame's outer edge to the side holes; E2 and E6 show the same holes larger. **2026-12-29:** Sheets E2, E6, E9 and F8 approved by the owner with the backing board bolted through the frame (M4×12 + nyloc nuts, plain Ø4.5 holes). 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `film-plane-e1`, `film-plane-e2`, `film-plane-e3`, `film-plane-e5`, `film-plane-e6`, `film-plane-e7`, `film-plane-e8`, `film-plane-e9`, `film-plane-f10`, `film-plane-f11`, `film-plane-f12`, `film-plane-f2`, `film-plane-f3`, `film-plane-f5`, `film-plane-f7`, `film-plane-f9`, `film-plane-muslin-magnet-layout`. |
| Walkway (`walkway`) | 26; 22 until the shop sheets Walkway 11 and 12, Support detail 4 and 5 | Signed off by the owner, after three points; hole dimensions and black and white were still to come then. The shop sheets: signed off 2026-12-28 | 2026-12-27 | "1. sheet 4 - fllor amchors go into the plywood, is that right? 2. sheet 6 and sheet 4 - they almost show the same thing, do we need both? If so, explain why 3. sheet 8 - implies the corrupgations are on the inside of the conatiner, is that correct?". Then: "Walkway (22 sheets): signed off" | 1: a real gap, answered in decision 132: a floor beam assumed under the plate, 20 real screws into it, a rib on each foot (now Sheets 1, 4, 5 and 10). 2: merged, "yes" (2026-12-27): the new Sheet 4 has old Sheet 6's bracket section at its tightest leg, and under it old Sheet 4's joint with the near walkway and the panel's sweep. Old Sheets 7 to 11 are now 6 to 10; text written here before the merge uses the old numbers. 3: the wall is right, its labels misled. Sheet 8 now marks outside and inside, points at an inner flat, says it is one folded sheet with its hollows going outward, and names the exterior plate's weld | Drawing only, 2026-12-27, agreed with the sign-off: no part and no size changed. **Sheet 9:** black and white; every hole of the eight clipped grates is numbered, with a table of its place from the piece's left end and lower edge; the riser hole note stands on the grate, where its pointer crossed two clips. **Plywood cut sheets 2 and 3:** black and white; waste is hatched and a cut-away or unfinished blank dotted, where they were in shades of brown; saw cuts are heavy dashed lines, where they were red. **Support detail 2:** where the screws stand in a clip's block (Details C and D), and the note that they stand at its mid-height. **Support detail 3:** black and white; the ordinates now also cover the bracket holes and the block screws. Support details 1 and 2 stay in color: an assembly elevation and cross sections. Any other change to these sheets goes to the owner first 2026-12-27. Color only ("Cross sections can be in color, this helps the viewer. Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan"): **Sheet 3's** Detail G, the cranked beam, is black and white, its welds solid black; the plan keeps its color. **Sheets 1 and 5** (decision 133, 8, drawing only): the left floor plate shows the four Ø14.8 holes for the pivot post's floor bolts, as the hinged panel's drawing of the same plate always has. On walkway sections 1, 3 and 5 a stray speck at a view's edge is gone. No other part, size or word changed 2026-12-28, Plywood 3: band A1's break line now ends the hatched strip instead of standing across it and a number; nothing else changed 2026-12-28, decision 133, 3, approved by the owner as written up ("yes"): **Sheet 9** and the grating cut plan have a pocket Ø14 × 5mm in the underside of the right walkway's near and far pieces, over the inner beam's lock screws; the two later holes in Sheet 9's table are numbered on by one. **Sheet 10** note 2 says so instead of "notch the bar" 2026-12-28, decision 135, approved by the owner ("yes"): the five left posts. **Sheet 4, Detail D and B:** 1/4in walls, a 1/4in plate in the top (WW13), new texts for the welds WW6 and WW7. **Sheet 5:** the three middle posts 4in wide on 127mm wide feet, notes 2 and 3. **Sheet 10:** two foot plates in place of one, the two top plates, foot plate notes 1, 4 and 5. Sheet 1 and hinged panel Sheet 15 show the same posts, without new texts **2026-12-28, Sheets 4, 5 and 10 as changed by decision 135: approved by the owner ("both decisions approved").** 2026-12-28, decision 124 A ("yes"): **Sheets 3 and 9** show the larger opening over the four pipes, 133 × 37mm, and **Walkway Sections 1 to 3** the pipes falling 1.8mm to the wall and the trunk 3.6mm lower. **Sheet 10**, drawing only: the length and hole dimensions of both foot plate plans moved clear of the plates **128 a, approved 2026-12-28 ("yes", built with the elbow size assumed: "ys"):** **Walkway Sections 1 and 4** show the pipes' elbows with their sockets and the new hoses, **Support Detail 1 to 3** and **Plywood 2 and 3** the corridor boards' and pinhole boards' new clips, holes and notches (95 clips where there were 119; the same five plywood sheets). Labels only, same day: on **Sections 1 and 3** each pipe's pointer now touches only its own pipe, on **Section 4** the back upright's name stands clear of the hoses, on **Section 6** three labels are off the lines and off a bracket arm 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 10 right-walkway wall cleat. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Support detail Sheet 2, Detail D. Walkway sections Sheet 3 was already clear after the pipe work. 2026-12-28: the owner accepts the pipe work's changes to these sheets: "accept the changes made to thiose diagrams? yes". Walkway sections Sheets 1, 3, 4 and 6, Support detail Sheets 1 to 3, Plywood cut sheets 2 and 3. Decision 142, 2026-12-28, approved: plywood cut Sheets 2 and 3: the two strip battens' blanks 55mm (were 46mm), so the pieces round them and the cut order moved; still five stock sheets. Walkway Sheets 11 and 12 are new, 2026-12-28 ("yes" to the 10 new shop sheets): the floor plate with its hole table, the exterior and bearing plates; every arm, beam, seat and post, cut and drilled. Not yet seen by the owner. Sheets 1 to 10 say "of 12"; Sheet 5's note 7 also names Sheet 11; nothing else changed. Support detail Sheets 4 and 5 are new, 2026-12-28 ("yes" to the 10 new shop sheets): the two pinhole backing boards with their 70 holes in a table; the corridor's rear board, pump-mount shirt, spines, mouth board, cleats and blocks. Not yet seen by the owner. By the same "yes" to the 7 updated ones: Support detail Sheet 3, the size and place of each window and corner cut; Plywood cut Sheet 2, the electrical boards, the block strip and the cooler base drawn finished in place of dotted blanks, and beside each board's size the sheet that dimensions it. Support detail Sheets 1 to 3 say "of 5"; Sheet 1's note 1 sends the reader to Sheet 3 for the windows. No part, size or hole changed. 2026-12-28, decision 145, approved: Support detail Sheet 5 and Plywood cut Sheet 2 give the X3 hose's notch in the rear board in place of its hole. The six new shop sheets were approved on 2026-12-28: Walkway Sheets 11 and 12, Support detail Sheets 3 and 4 ("Are Walkway 11 and 12 and Support detail 3 and 4 approved? yes"), then "Support detail 5 and Plywood 2, approved", as they stand with the X3 notch. 2026-12-28, decision 148, approved ("Go ahead with 1,2,3"): the spray bar's slit is 48mm wide in both decks (was 30mm). Walkway Sheets 1, 8 and 9, Walkway sections Sheet 6 and the grating cut plan show it. None of the six new shop sheets changed for it. 2026-12-28, decision 150, approved after those sign-offs: Support detail Sheet 5 and Plywood cut Sheet 2 give the X4 hose's notch in the rear board in place of its hole; the holes after it in Sheet 5's table move up one number. 2026-12-28, reviewed ("other sheets approved"): Walkway Sheets 1, 8 and 9 and the grating cut plan approved. **Walkway sections Sheet 6: changed after that review, waiting for review** ("shows a gap between the processing tray leaves; this would be sealed"), drawing only: section H-H shows the 1mm silicone bed in both laps, with a label. The bed was in the design and left out of this view. 2026-12-29: Walkway sections Sheet 6 with the tray's laps sealed approved ("approved") 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on Walkway Sheet 7 **2026-12-29:** Walkway sections Sheet 6 says the tray's step is one folded sheet: approved by the owner. The tote outlets' dust caps stay off every drawing until one is measured (owner); the check is in `build-checkpoints.md`. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `support-detail-sheet1`, `support-detail-sheet3`, `support-detail-sheet4`, `support-detail-sheet5`, `walkway-sections-sheet1`, `walkway-sections-sheet2`, `walkway-sections-sheet3`, `walkway-sections-sheet4`, `walkway-sections-sheet5`, `walkway-sheet1`, `walkway-sheet12`, `walkway-sheet2`, `walkway-sheet3`, `walkway-sheet4`, `walkway-sheet5`, `walkway-sheet6`, `walkway-sheet7`, `walkway-sheet8`, `walkway-sheet9`. `plywood-cutsheets-sheet2`: the main disconnect's hole in the fascia (decision 159). 2026-12-30, decision 159: the holes in the electrical panel's boards on `plywood-cutsheets-sheet2`, approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |
| Water system (`water`) | 4: `water-system-sheet1` to `4` | Signed off by the owner, with one change to Sheet 2 | 2026-12-28 | "water-system-sheet2: remove the tie downs from the diagram"; "water system diagrams are approved" | | Decision 128 c: Sheet 1 shows the pressure gauge before F1 and names the hoses 5/8in; Sheet 2 shows the gauge on the riser. Review points, 2026-12-28: Sheet 1: print size, LDPE bar, all 25 hoses and the spray hose, captions clear of lines and edges, "12VDC" only in the symbol key; Sheet 2: tote names without a box, the coiled spray hose whole, labels; Sheet 3: a comma in note 2; Sheet 4: the six clips on the suction pipe, what comes off to clean the strainer, pointers at the pipe's edge. **Decision 140 ("Change to snap clip", 2026-12-28):** Sheet 4: the snap clip in Elevation B and Plan C, a new Detail D of the clip on its ledge, note 1 and the two clip labels. Same day, after review: Detail D names the clip CLIC-005; the pipes cut in Details A and D show their wall and bore. With the sign-off, 2026-12-28: Sheet 2 leaves off the tote tie-downs (straps, lash rings, end-wall rings with their plates and bolts) and says where they are drawn; the snap clip shows on it too. 2026-12-28, decision 148, approved: Sheets 2 and 4 show the spray bar's arm and hose as they now are. 2026-12-28, decisions 151 and 152, approved ("other sheet approved"): Sheet 2 shows the supply hose's coil at its true 19mm and the manifold's bow at the center tee. 2026-12-28, reviewed: Sheets 2 and 4 approved; the water 3D model approved ("The spray bar and water 3D models. approved"). **Sheet 4: changed after that review, waiting for review**, drawing only: Elevation B is cut 5mm beside the tray's seam bolts, where it had been cut through an empty bolt hole, and shows the silicone bed, so the tray's lap has no break in it. 2026-12-29, drawing only, approved by the owner the same day ("approved"): Sheet 4, Elevation B: the walkway cut at the suction riser, so its Ø32 hole shows beside the spray arm's slit (it was cut 300mm off the wall, past the hole); Detail D: the clip's wood screw with its thread and point, the hidden screws' threads dashed **2026-12-29:** Sheet 1 approved by the owner with the IBC-1 and IBC-2 outlets as "outlet valve shut + capped"; wording only. **2026-12-29, wording only, waiting for review: Sheet 2**, both outlet labels say the valves of all four totes are shut and capped (they said IBC-1 and IBC-2 were plugged). **2026-12-29:** Sheet 2 approved by the owner with the same outlet wording, its labels in three lines clear of the pipe. Sheet 2 again, 2026-12-29: short hose and pipe pieces the drawing code had left out now show ("Water System Sheet 2 - approved"). 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `water-system-sheet2`, `water-system-sheet3`, `water-system-sheet4`. |
| Water panel (`waterpanel`) | 4: `panel-layout`, `panel-spine-view-a`, `panel-spine-view-b`, `pinhole-panel` | Signed off by the owner as they stand | 2026-12-27 | Nothing: "water panels set reviews and approved" | `2d16a509d` | 2026-12-27, text only: the pump labels on `panel-layout` and `pinhole-panel` say "3.5 GPM open, off at 45 PSI" where they said "3.5 GPM · 45 PSI", which the pump never gives at once. Nothing else moved. Still to come: decision 128's approved P-03 line (its sample line, a notch in the pump board, the spine board 8mm shorter, one clip moved 30mm), once the elbow's sizes are confirmed. The other lines of 128 go to the owner on paper first 2026-12-28: a few stray dots are gone from `panel-layout`; nothing else moved **124 A, approved 2026-12-28 ("yes"):** the pinhole wall view and both spine views show the four pipes under the right walkway 1.8mm lower at the wall and the blue trunk 3.6mm lower. **128 a, approved 2026-12-28 ("yes", built with the elbow size assumed: "ys"):** all four sheets are redrawn: 5/8in hoses at every pump, accumulator, filter, port and tote cap in place of the yellow jumpers and rigid pieces, swivel elbows on the pumps, new clips. The upper spine board is 12mm shorter (X5141 to 5733), CV-1 28mm nearer the riser, CV-2 5mm further from its tee, the pump shirt has a notch for P-03's hose, and the hole for P-05's line to X3 is Ø36mm Decision 128 c ("yes", 2026-12-28): the pinhole wall panel shows the pressure gauge and its tee on the riser to F-01, with one new label. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: `panel-spine-view-a`, the floor's name. 2026-12-28: the owner accepts the pipe work's changes to these sheets: "accept the changes made to thiose diagrams? yes". All four sheets. 2026-12-28, decision 145, approved: `panel-spine-view-b`, `panel-spine-view-a` and `panel-layout` show the X3 drain hose in a notch, open to the rear board's edge, in place of its hole. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `panel-layout`, `panel-spine-view-a`, `panel-spine-view-b`, `pinhole-panel`. |
| Spray bar and tray (`spray`) | 18 | Signed off by the owner | 2026-12-27 | "1. sheet 3- show the walkway with a lower alpha so the whole varriage can be seen 2. sheet 7 - nozzel connection, show as a barbed connection 3. sheet4 - show nozzel as a barded connection 4. sheet 5 - show an extra cable tie between the last barb and the pipe terminator 5. sheet 10 - whould be black and whie 6. tray=slope sheet 3/4 - not clear how the water rides over the join". On point 6: "water flowing over, the lapped plates shoudl form a cascade, like a wier, nit a dam". Then: "Spray bar and tray (18 sheets): signed off" | Points 1 to 5 accepted by the owner 2026-12-27: "sptray bar 1-5 look good, approved" (`5e1366aeb`). Point 6 is built with decision 129: the joins are weirs, drawn at true scale on Tray Slope 3 and 4. With 129: Spray Bar 1, 2, 3, 7, 8 and 11, Tray Slope 1 to 4. With 130, the half-circle jet: Spray Bar 1 to 7 and 9, Tray Slope 1 (on 3, 6 and Tray Slope 1 only the jets' outline). The two lists together: Spray Bar 1 to 9 and 11, Tray Slope 1 to 4 | 2026-12-27, color only, no word, size or position changed ("Cross sections can be in color, this helps the viewer. Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan"): **Sheet 9's** station layout and enlarged left end are black and white; Section A-A keeps its color. On Sheets 1, 2, 5, 6 and 7 and on tray slope Sheet 3 a few stray specks at a view's edge are gone **124 A, approved 2026-12-28 ("yes"):** on Sheets 1 and 3 the blue trunk beside the tray is drawn 3.6mm lower; nothing on the spray bar changed. 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 11 Detail B and Section C-C; Sheet 14 View D. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Spray bar Sheets 2 and 11, Tray slope Sheet 4. Sheet 2 View B, 2026-12-28, approved by the owner ("shall I have Shelf Sheets 2 and 3, Film plane Sheet E8 and Spray bar Sheet 2 redrawn so that screws that don't touch no longer look as if they do? yes"), seen and approved the same day: "4 re-drawn are approved". Drawing only, no part moved: the ball joint's two far screws are drawn behind the cut, so their heads no longer run into the joint's housing. 2026-12-28, decisions 147 to 149, approved ("Go ahead with 2,3,4", "Go ahead with 1,2,3"). Sheet 14: a 5mm pin hole and the pole clip's hole in the arm tube in place of its saw slit, the pin hole in the adapter; view B is the section at the pin, view E the pole joint. Sheet 7: the tee points up with the hose straight on it; the arm, pole, clip, ties and straps drawn upright, seen from the side. Sheets 1, 2, 3 and 9: the same arm and hose; the slit 48mm wide. Tray slope Sheet 1: the tee points up. 2026-12-28, after review of decisions 147 to 149, drawing only: the supply hose striped blue and brown all the way (Sheets 1, 2, 3 and 7); Sheet 14's view E turned over, the pole on top as in use; Sheet 2's spring pin note clear of the hose. 2026-12-28, decisions 151 and 152, approved ("Yes to 1, 2"). Sheet 1: the coil at its true 19mm, its low point 30mm further into the room, the label 5.1m for 4m. Sheets 1, 2, 3, 7, 9 and Tray slope 1 and 2: the pipe bows 3mm off the beam at the center tee, the first ties 208mm off the center for 104mm. Sheets 5 and 9: 12 ties at 312mm, 2 by the tee, 2 at the ends. Sheet 2's view B is cut at a jet clear of the bow. Tray slope Sheet 1 also shows the center tee, which joins the two halves of the pipe; so does the spray bar's 3D model in the scenes without the arm. 2026-12-28, reviewed ("other sheet approved", "other sheets approved"): Sheets 1, 3, 7, 9 and 14 and Tray slope 1 and 2 approved; the spray bar 3D model approved ("The spray bar and water 3D models. approved"). **Sheets 2 and 5: changed after that review, waiting for review**, drawing only, no part moved. Sheet 2, view B ("the down flex pipe is not connected"): the center tee beyond the cut is drawn pale, body and barb, so the hose lands on it. Sheet 5 ("a white remnant of the spray nozzle barbs"): the dashed barb inside the pipe at one jet is gone; Sheet 7 shows the barb. 2026-12-29, drawing only, Sheets 2 and 5 approved by the owner the same day ("approved"): Sheet 2: the bar tipped with the tray's 1:200 fall, so near and far wheels both touch (it was drawn level, 1mm off the floor at the near wheel); the hose's two ties on the arm shown, its free loop and first tie labeled. Sheet 5: the right-hand end is Detail C too, cut between two jets with a break line. 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on Spray bar Sheets 1, 4, 5, 7 and 9 and Tray slope Sheet 3. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `spray-bar-sheet1`, `spray-bar-sheet11`, `spray-bar-sheet13`, `spray-bar-sheet14`, `spray-bar-sheet2`, `spray-bar-sheet3`, `spray-bar-sheet4`, `spray-bar-sheet5`, `spray-bar-sheet6`, `spray-bar-sheet7`, `spray-bar-sheet9`, `tray-slope-sheet1`, `tray-slope-sheet3`. |
| IBC frame (`ibc`) | 8: `ibc-frame-sheet1` to `6`, `8` and `9` | Signed off by the owner, no changes asked for | 2026-12-27 | "ibc frame feedback - approved" | | Drawing only, 2026-12-27, both approved by the owner ("yes, make all fab sheets black and white, keep both signed off"; "yes, add the missing hole dimensions, keep both signed off"). **Sheets 4, 5 and 8:** black and white. **Sheet 4:** the bar screws at the wall end (12.5mm, 40mm, 25.4mm up), the first screw of the cleat's six (10.4mm in, 9.4mm up), the bar screws' height (25.4mm), and two lines saying the other end is the mirror. **Sheet 5:** a center line on the arm for its two M5 taps. **Sheet 8:** two lines that send the reader to Sheet 4 and Plate Schedule Sheets 1 and 2 for the holes. No part, size or label that was there has changed. Any other change to these sheets goes to the owner first 2026-12-27, the redrawn sheets approved by the owner: "IBC Frame - approved" 2026-12-27, color only, no word, size or position changed ("Cross sections can be in color, this helps the viewer. Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan"): **Sheet 4** is back in color, because it shows how the hanger and the cleat fit together; **Sheets 6 and 9** (weld map, datums and corner joint) are black and white, welds solid black. On Sheets 3 and 8 a few stray specks at a view's edge are gone 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 5 half-lap hold-down; Sheet 8 Details C and D. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Sheet 6. 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on Sheet 8 **2026-12-29, wording only, waiting for review: Sheet 1**, note 5: each tote outlet has its own shutoff valve, shut and capped (it said no factory valve). **2026-12-29:** IBC frame Sheet 1 approved by the owner with note 5's tote outlet "with its own shutoff valve, shut and capped". 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `ibc-frame-sheet1`, `ibc-frame-sheet2`, `ibc-frame-sheet3`, `ibc-frame-sheet4`, `ibc-frame-sheet6`, `ibc-frame-sheet8`, `ibc-frame-sheet9`. |
| IBC plate schedule (`ibc`) | 3: `ibc-plate-schedule-sheet1` to `3` | Signed off by the owner | 2026-12-27 | "Plate schedule: yes apporved" | | Drawing only, 2026-12-27, approved by the owner: "yes, add the missing hole dimensions, keep both signed off". **Sheet 1:** Plate 1's first hole 26.2mm from the edge (given nowhere before, taken from the 3D), Plate 3's holes 30mm across and 18mm down. **Sheet 2:** the tab's hole ½in across, the side bracket's two holes 18.3mm from the heel, 12.5mm and 25mm up; both sections black and white. **Sheet 3:** Plate 10's holes on both plates, ¾in across, 20mm and 114mm up; the anchor section black and white. To make room the width lines of Plates 5 and 10 stand 7 to 8mm further out. No part, size or label that was there has changed 2026-12-27, the redrawn sheets approved by the owner: "Plate schedule: 1 to 3 - approved" 2026-12-27, words only, approved by the owner ("Plate schedule 1: yes, proceed"): on **Sheet 1** note 2 and Plate 3's caption say what each plate is cut from (Plate 2 from 5/16 × 2½in flat bar, Plate 3 from 3/16in plate, 60mm wide) and that their holes line up through the wall; they had said both came from the same stock **124 A, approved 2026-12-28 ("yes"):** Sheet 3's sketch of the pipes at the walkway moved by 1.8mm; no plate changed. 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 2 end section and plan of Plate 4; Sheet 3 Plate 8 anchor section. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Sheet 3, the relief's 15mm now on its left side. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `ibc-plate-schedule-sheet2`. |
| IBC stacking (`ibc`) | 7: `ibc-stacking-sheet1` to `7` | Signed off by the owner, no changes asked for | 2026-12-28 | "ibc-stacking diagrams approved" | | Review points, 2026-12-28: Sheet 4: BV-12, 13, 14, 15, 16 and 17 pointed at where they show beside their hoses, a pointer on LASH RING; Sheet 6: the elbows cut along their outlets with barb, hose and clamp, part numbers, the order of work with the hoses and what is done before the tote is lifted. Sheet 7 is new, 2026-12-28 ("yes" to the 10 new shop sheets): the X-port recess box, every piece in true size with its holes. Approved by the owner 2026-12-28 ("New shop sheets: approved"). Sheets 1 to 6 say "of 7"; Sheet 2 also shows the box's three holes at 3in (were drawn Ø78, a placeholder). 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `ibc-stacking-sheet1`, `ibc-stacking-sheet2`, `ibc-stacking-sheet4`, `ibc-stacking-sheet5`, `ibc-stacking-sheet6`. |
| Electrical (`electrical`) | 14 | Signed off by the owner; hole dimensions, black and white and the inverter's ground wire were still to come then | 2026-12-27 | "electrcial sheet feedback 1. sheet6 - make the covers transparemt (like the orginal) to show the sockets behind them thats all". Then: "Electrical (12 sheets): signed off" | Sheet 6: both covers see-through in Views A and B, the duplex outlet with its slots, strap and screws behind one, the male shore inlet with its blades, ground pin and cover screws behind the other. The two covers at the main panel are see-through too, on Sheets 3 and 5 and the pinhole wall elevation. Also, from decision 132, Sheet 2: the walkway's five feet in the background are wider and have their ribs. 2026-12-27, from decision 133, 1 ("Raise chem shelf as described"): on Sheets 2 and 3 and the wall elevation the chemistry shelf in the background has its chain anchors 50mm higher | 2026-12-28, hole centers on every shop sheet, and "Cross sections can be in color, this helps the viewer. Dimensional diagrams should be in black & white because these will be given to the fabricator to make from the plan." Two sheets are new, both black and white: Sheet 13 (the main panel's backboard and two side lips: 85 holes in two tables, every cut-out with its size and place) and Sheet 14 (its fascia, two cross-members, battery shelf, small plates, clips and shelf angles). Sheets 8 and 9 have the hole dimensions they lacked. Sheets 10, 11 and 12: the bare boards, plates and flat blanks are black and white, and the blanks' fold lines are dashed or dash-and-dot in place of blue and red; sections, whole-panel views and diagrams keep their color. Each points to Sheets 13 and 14. Every sheet now says "of 14", and on Sheets 2, 5 and 6 a few stray dots are gone. No part, size or position moved. 2026-12-28, Sheets 13 and 14: the #10 wood screws' pilot holes are Ø3.2mm (1/8in), from two published charts linked in the electrical report; they said Ø3.8mm for a few hours 2026-12-28, Sheets 2, 3, 5, 11, 12 and the pinhole wall elevation: the inverter's green 10 AWG ground wire, which electrical report §7.3 requires, from the lug on its upper end up the right-hand edge of the board to the bonding cable's screw on the container; Sheet 5 labels it and its bonding note names both ground wires. Nothing else moved **2026-12-28, decision 134 ("Y"):** Sheets 2 and 3 show the shelf's one anchor bar behind the panel instead of its two plates 137 (2026-12-28), approved by the owner ("yes, proceed with the new latch design"): the shelf's cam latch and its steel angle appear under the bar on Sheet 3 136 (2026-12-28), approved by the owner ("Y"): Sheet 3, Detail A shows the riser's long stud and sleeve, and the wall at the hollow behind it instead of at a flat 2026-12-28, decision 133, 5 to 7, approved by the owner as written up ("yes"): **Sheet 13:** wall stud A36 12mm lower, fuse box tee-nut A8 14mm lower, lip screws A30 and C16 12mm lower. **Sheet 10:** the fuse box's back has its holes at two heights, so both edges are dimensioned. **Sheet 5:** the stud, the box screw and the note on the lip screws. A few pixels of the same screws on Sheet 3. **The pinhole wall elevation** is redrawn, so it also shows the shelf's bar and latch of 134 and 137. Sheets 13 and 14 were signed off by the owner the same day ("Sign off Electrical 13 and 14 and Ventilation 1 to 6? yes") **124 A, approved 2026-12-28 ("yes"):** Sheet 3 and the pinhole wall elevation show the blue trunk 3.6mm lower, and the elevation's texts read Z=36.8mm; nothing electrical moved. **128 a, approved 2026-12-28 ("yes", built with the elbow size assumed: "ys"):** Sheets 3 and 4 and the pinhole wall elevation show the new hoses beside the electrical gear. Sheet 2, the plan, also shows the left walkway's wider posts (135) and the larger pipe openings (124 A). Nothing electrical moved. Decision 128 c ("yes", 2026-12-28): Sheets 2 and 3 and the pinhole wall elevation show the pressure gauge on the riser to F-01; no label or size changed. **Solar positive wires in red, approved 2026-12-28 ("yes"):** they were drawn green, the ground wire's color. Sheets 2, 3, 5, 6, 11 and 12 and the pinhole wall elevation; colors only, but for the label "PV+ in, 10 AWG" on Sheet 5, which no longer says green, and the PV− label on Sheet 6, now gray. Ground wires stay green and circuit E is as it was. **Decision 140 ("Change to snap clip", 2026-12-28):** Sheet 3 and the pinhole wall elevation show the snap clip and its ledge in place of one P-clip on the tray suction; nothing electrical, no label and no size changed. 2026-12-28, pointer lines ("yes" to clearing the crossings), labels and pointers only: Sheet 3 and the pinhole wall elevation. 2026-12-28: the owner accepts the pipe work's changes to these sheets: "accept the changes made to thiose diagrams? yes". Sheets 2, 3 and 4 and the pinhole wall elevation. 2026-12-28 ("yes" to updating the 7 existing shop sheets): the power panel's plates on Sheets 8 and 9 were found to be black and white already, so the pictures are unchanged; the sheet check now holds them to it. 2026-12-28, no electrical part changed: Sheets 2 and 3 and the pinhole wall elevation show the spray hose's coil at its true 19mm (decision 151); Sheet 4 shows the X4 drain hose's notch open to the board's edge (decision 150). 2026-12-28, reviewed ("other sheet approved"): Sheets 3 and 4 and the pinhole wall elevation approved. **Sheet 2: changed after that review, waiting for review** ("does not need to show the flex hose to the spray bar"): the coiled hose is left off, up to its valve. 2026-12-29: Sheet 2 without the spray hose approved ("approved") 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on Sheet 3 (two weld studs and a drilling screw) Fuse block corrected to the maker's drawing at the merge of `main` (one main stud, terminal rows, block 7mm over; Sheets 3, 5, 10, 12 and the pinhole wall elevation): approved 2026-12-29. **2026-12-29, wording only, waiting for review: Sheet 5**, the fuse block's label says one + stud, as drawn (it said two). **2026-12-29:** Sheet 5 approved by the owner with the fuse block label "1× + stud".. 2026-12-29, decision 157: the pinhole's bigger adapter shows on Sheets 2 and 3 and the pinhole wall elevation; nothing electrical changed. 2026-12-30, decision 159 ("option a"), approved by the owner: the equipment box 32mm and the main disconnect 13mm nearer the cargo doors, with their cables, glands and clips, on Sheets 2, 3, 5, 10, 12, 13 and 14 and the pinhole wall elevation; Sheet 11 shows the cables behind. Sheet 5's note to tie the 60A line to the Cct E feed is gone: the line has its own clip. The pinhole of decision 158 on Sheets 2 and 3 and the elevation. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `electrical-sheet11`, `electrical-sheet4`, `electrical-sheet6`, `electrical-sheet9`. Approved the same day: "electrical 2, 3, 5 and 10 to 14 - approved"; "pinhole wall elevation and image coverage - approved". |
| Ventilation (`vent`) | 7 | Signed off by the owner | 2026-12-28 | Nothing: "Sign off Electrical 13 and 14 and Ventilation 1 to 6? yes" | | 2026-12-28: Sheet 6 is new: the fan adapter plate (one for each fan, alike) and Fan B's louver adapter plate, in black and white, with every hole and the louver opening placed. No sheet dimensioned them before. Sheets 1 to 5 now say "of 6" and are otherwise unchanged 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 5 bolt. 2026-12-28, the shop sheets ("yes"): Sheet 7 is new and not yet reviewed: both fan ducts as flat patterns, their baffles, Fan A's wall bracket with its lip and Fan B's mounting flange, black and white. Sheets 1 to 6 say "of 7", nothing else. The four pieces of a duct and where their seams run were my choice: the folded duct is as before. The bracket's four screw holes are Ø5.5 in the 3D too, as the parts list says (it had Ø6). Sheet 7, new 2026-12-28, approved by the owner the same day ("New shop sheets: approved"). **2026-12-28, decision 153, approved ("yes"), Sheets 4 and 7 waiting for review:** Fan A's eight #12 screw holes, four in the louver box flange and four in the wall bracket, are 5.95mm for 5.5mm. The labels give the drill, 15/64in (Ø6.0), as the tote frame's do. Same places, same screws. 2026-12-29: Sheets 4 and 7 with Fan A's 5.95mm holes approved ("approved"). 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `ventilation-sheet1`, `ventilation-sheet2`, `ventilation-sheet3`, `ventilation-sheet6`, `ventilation-sheet7`. |
| Pinhole disc holder (`disc`) | 7: `pinhole-disc-holder-sheet1` to `7` | Signed off by the owner, after a second review with its one change in | 2026-12-27 | First review: "1. need to have dim enstions for all the hole centers re-do and I will review again". Second review: "1. sheet3/4 - seat deatil, cut the corrugated wall shorter so that its clear of the plate bolt hole can be signed off when that is done" | First review: Sheets 1, 2 and 5 dimension every hole center, across and up, hole to hole and from the centerlines; Sheets 2 and 5 are black and white; two pointers moved on Sheets 1 and 3 (`d9dc6d150`). Second review: the hole in the corrugated wall is Ø170, was Ø150, so its edge stands 7mm clear of the adapter's M6 holes: Sheets 3, 4 and 5, the 3D model and the two reports | None. 2026-12-29, drawing only, approved by the owner the same day: threads on screw and bolt ends seen from the side, on Sheet 1. 2026-12-29, decision 157, the shutter: Sheets 3 and 5 changed (Ø290 adapter, Ø222 wall cut, the pipe, frame and slide), Sheets 6 and 7 new. Approved by the owner the same day ("Disc Holder Sheets 3, 5, 6 and 7 approved? yes"). 2026-12-30, decision 158, approved by the owner the same day ("disc holder 1 to 7 - approved"; "pinhole wall elevation and image coverage - approved"): the flanged ring screws in place of the star knobs on Sheets 1 to 4; the 10in pipe, Ø340 adapter, Ø276 wall cut and bigger slide on Sheets 3 to 7; the 0.05mm aluminum foil on Sheet 2. |
| Shelf (`shelf`) | 5 | Signed off by the owner, as they stand in `2153a165c`; any change goes to the owner first | 2026-12-28 | "shelf feedback 1. sheet3 - top bolt to secure the hinge interferces with the plywood shelf" | **Built 2026-12-27:** "Hinge screws on the wall side: move them 5mm lower - approved". The wall leaf's four screws are 30mm below the pin line, were 25mm; their heads now clear the board by 1.15mm. The board side stays at 25mm. **A second move, please look at it at sign-off:** the cleat's four M8 bolts are 12mm above its lower edge, were 14mm, and the hinge-backing plate goes down 2mm with them, because their washers touched the lower edge of the hinge leaf; they now clear it by 1.9mm. **Also built 2026-12-27:** decision 133, 1, "Raise chem shelf as described": both chain anchors 280mm above the hinge, were 230mm, so the board folds flat under them. Changed by all of it: Sheets 1 (the chains only), 2, 3 and 5. Sheet 4 is as it was. The parts and the cost are the same | **Built 2026-12-28, decision 134 ("Y"):** one 620 × 80mm bar holds both chains instead of two 80mm plates, on Sheets 1, 2, 3 and 5. Sheet 5 is 14mm taller to make room for its view 137 (2026-12-28), "yes, proceed with the new latch design": the transport latch, on Sheets 2, 3 (new 1:1 section and view), 4 (the felt pad's place) and 5 (the steel angle and where it is welded on the bar) Signed off with: "Do you sign off the five chemistry shelf sheets? yes" (2026-12-28) 2026-12-28 ("yes, put the assembly sections in color"), colors only, hatching, sizes and labels as they were: Sheet 4 section through the board. 2026-12-28, decision 141 ("front lip - yes, makes the changes decribed"): Sheet 4, the front lip's two outer screws 55mm in from its ends, the other three evenly between; its section is now four short cuts, one for each kind of fastener. Sheets 1 and 2 show the same screws in their new places. Seen and approved the same day: "Shelf Sheet 4 - approved". Sheets 2 and 3, 2026-12-28, approved by the owner ("shall I have Shelf Sheets 2 and 3, Film plane Sheet E8 and Spray bar Sheet 2 redrawn so that screws that don't touch no longer look as if they do? yes"), seen and approved the same day: "4 re-drawn are approved". Drawing only, no part moved: the front lip screw is no longer drawn into the eye bolt's cut; a note says it is 20mm beside it and points to Sheet 4. 2026-12-28, decision 146: Sheet 5 needed no dimension and is unchanged. The hole the check had listed is the bore for the bought hinge's own pin, which nobody drills. Sheet 5 approved as it stands, 2026-12-28. 2026-12-28, approved ("other sheets approved"), no shelf part changed: Sheet 1 shows the walkway's slit 48mm wide (decision 148). 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `shelf-sheet1`, `shelf-sheet2`, `shelf-sheet3`, `shelf-sheet4`, `shelf-sheet5`. |
| Container (`container`) | 8 | Signed off by the owner; any change goes to the owner first | 2026-12-27 | Nothing: "whole container reviewed and approved" | | 2026-12-27, from decision 133, 1 ("Raise chem shelf as described"): the shelf's two chain anchors 50mm higher and their chains longer, on the assembly overview, its film-plane view, assembly fabrication Sheet 1, the floor plan and the line-of-sight sheet. Nothing else moved 2026-12-27, from decision 133, 8: on the floor anchor map the plywood shows inside the pivot post's four bolt holes, because the floor plate under them now has those holes. Nothing else changed 2026-12-28: the inverter's new ground wire (electrical report §7.3) shows as a thin green line in the main panel on the three assembly pictures, the floor plan and the line of sight; drawn from the same parts, nothing else moved **2026-12-28, decision 134 ("Y"):** the shelf's two chain plates are one bar, seen on `assembly-overview`, `assembly-overview-fp` and `assembly-fab-sheet1`, a few pixels on `line-of-sight` 137 (2026-12-28), approved by the owner ("yes, proceed with the new latch design"): the shelf's cam latch and its steel angle appear on the overview with the film plane, and a few pixels of the angle on the other overview, assembly fabrication Sheet 1, the floor plan and the line of sight **Solar positive wires in red, approved 2026-12-28 ("yes"):** the pictures that show them are redrawn once, last, with the other builds of this week The two pointer crossings (`assembly-overview`, `container-floorplan`) are cleared in the drawing code and show with the last redraw. **2026-12-29, all 8 redrawn from the merged design:** approved by the owner. Hoses, cables and wires keep their short pieces, so they show no gaps; the slit, spray arm, external power panel and cooler duct labels point at their parts. 2026-12-29, decision 157: the pinhole's bigger adapter and the shutter show on Assembly fab 1, the overview pair, the floor plan and Line of sight, where the light limit reads 62.5° (61.5°). 2026-12-30, approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"): the pinhole of decision 158 and the electrical box of decision 159 show on `assembly-fab-sheet1`, `assembly-fab-sheet2`, `assembly-overview-fp`, `assembly-overview-plan`, `assembly-overview`, `container-floorplan`, `floor-anchor-map`, `line-of-sight`. Line of sight gives the light's limit as 65.5° and says what the panel shades (under 0.1% with the film flat); it said nothing did. 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline on the same pictures. |
| Mini TBS (`mini`) | 1 | Signed off by the owner; any change goes to the owner first | 2026-12-27 | Nothing: "min-tbs approved" | | 2026-12-30, drawing only, approved by the owner ("Samll holes? Yes"): small round holes and rivet heads that were drawn faint or not at all now have a full black outline, on `mini-tbs-sheet1`. |

Asked for on every sheet:

- **Threads** (2026-12-27): "can the cross sections of bolts show the threads? following std conventions." On the sample: "yes - draw thread per the sample", and "for taps into metal plate, show the
  tap all the way through". The rules are in `src/cad/README.md`. A thread is drawn in full where it is 5mm or wider on paper, so one sheet can show both forms of the same bolt at two scales; hex nuts stay whole.
- **Leader lines** (2026-12-27): as short as possible while clear of the drawing.
- **White boxes behind text** (2026-12-27): none on a part, as they look like cut slots.
- **Black and white for the fabricator** (2026-12-27): "in geneneral, cross sections can be in color, part dimensional models should be in black and white (i.e. the sheets you give a fabricator)". A sheet that
  gives a part's dimensions has white parts, black lines and hatching, and blue only for center lines and titles; a cross section or an assembly detail may be in color, also beside part views on one sheet. A sheet check fails a
  fabricator's sheet that is drawn in color.
- **Nested dimensions** (2026-12-27): on each side of a view the shortest stands inside and the longest outside.

### 3D models

| Model | Status | Signed off | What was asked for | Commit | Changed since sign-off |
|---|---|---|---|---|---|
| `lighttrap` | Signed off by the owner | 2026-12-28 | "remove the dum fasterns scene" | `e7b67aee9` | Decisions 142 and 143, 2026-12-28, approved: the taller strip battens and the weld under the pivot post's thrust collar |
| `film-plane-mechanism` | Signed off by the owner | 2026-12-28 | "remove the IBC straps from the overview scene" | `55ccef709` | None |
| `walkway` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | Decision 148, 2026-12-28, approved: the spray bar's slit 48mm wide in both decks |
| `water` | Signed off by the owner | 2026-12-28 | "plumbing scene - has the screws holding the apron/panel together, they should disappear with the plywood" | `61003c442` | Decision 145, 2026-12-28, approved: the X3 drain hose's notch in the corridor rear board. Decisions 147 to 149, 2026-12-28, approved: the spray bar's arm, pole, hose and slit. 2026-12-30, decision 158: the pinhole's flanged ring screws, 10in shutter pipe and Ø340 adapter. Decision 159: the electrical panel beside it. Approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |
| `spraybar` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | Decisions 147 to 149, 2026-12-28, approved: the arm's pin, the upright tee and the hose behind the arm; the pool pole over the arm tube with its clip and own grip, no T-handle; straps on the pole |
| `ibc-stack` | Signed off by the owner | 2026-12-28 | "IBC tank scene can be removed"; "IBC frame scene - remobve the straps" | `8099a6c24` | None |
| `electrical` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | 2026-12-30, decision 159: the electrical box and main disconnect moved, cables rerouted. Approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |
| `pinhole-disc-holder` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | 2026-12-30, decision 158: the pinhole's flanged ring screws, 10in shutter pipe and Ø340 adapter. Approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |
| `mini-tbs` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | None |
| `overview` | Signed off by the owner | 2026-12-28 | Nothing for this model |  | Decisions 142 and 143, 2026-12-28, approved: the taller strip battens and the weld under the pivot post's thrust collar. Decision 145, 2026-12-28, approved: the X3 drain hose's notch in the corridor rear board. Decisions 147 to 149, 2026-12-28, approved: the spray bar's arm, pole, hose and slit. 2026-12-30, decision 158: the pinhole's flanged ring screws, 10in shutter pipe and Ø340 adapter. Decision 159: the electrical box and main disconnect moved, cables rerouted. Approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |
| `construction` | Signed off by the owner | 2026-12-28 | "adjust ment of build sequence in phase 3 1. film plane top beams go in before the processign tray 2. film plare bottom beams go into phase 5 after the pinhole is put in" (2026-12-28); "roate the starting scheme 180, so that you are looking into the container at the pinhole wall" | `e25e3ffff`, `b03649315` | Decisions 142 and 143, 2026-12-28, approved: the taller strip battens and the weld under the pivot post's thrust collar. Decision 144, approved: new step 3.10, the wall hole with its adapter; 5.1 keeps the rest of the pinhole mechanism. Decision 145, approved: the X3 drain hose's notch in the corridor rear board. Decisions 147 to 149, 2026-12-28, approved: the spray bar's arm, pole, hose and slit. 2026-12-30, decision 158: the pinhole's flanged ring screws, 10in shutter pipe and Ø340 adapter. Decision 159: the electrical box and main disconnect moved, cables rerouted. Approved by the owner the same day ("container sheets, plywood cut sheet 2 and 3D models - approved"). |

All eleven: "review all the 3d, they have been all approved" (2026-12-28), and on every model "the label on the leaders has a whire background. Can that be transparent?": done, `4b9f6a990`. A change beyond what is already approved goes to the owner first.

## Decisions

### Decide these first

They let light in, carry people, or would produce a part that does not fit.

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 15 | Close the light gap at the hinged panel's pivot corner? | Yes: a small plate with a seal on the leaf, after a swing check | Y |
| 25 | Walkway deck ends: add wall brackets where the grating overhangs? | Yes: brackets near both ends and at about X950 | Y |
| 31 | Give the evap cooler a new transport spot? | Yes | Y |
| 32 | Fan mounting holes: use the datasheet pattern? | Yes | Y |
| 34 | Container corrugation: one shared position for all systems? | Yes, set from the real container | Y |

### Next: designs from your first answers

Each has a before/after picture; the path is under *Details*.

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 49 | Pivot corner (from 15): build it as drawn? | Yes | Y |
| 50 | Walkway brackets (from 25 and 34): move them onto the wall's flats? | Yes, final positions after measuring the container | Y |
| 51 | Walkway bracket bolts: bring the lower pair closer together? | Yes: ±22mm at most | Y |
| 52 | Cooler (from 31): turn it 90° against the wall? | Yes | Y - but check the angle of the stay, its not at 90 degress to the pinhole wall as shown |
| 53 | Other wall bolts that miss a flat: place them after measuring? | Yes | Y |
| 54 | Film plane corner screws (J5): how to clear the 1.0mm tips, now that M6×8 is too short? | Relief holes in the backing board |  Y|
| 55 | Hinged panel: close the 15mm slot under the leaf's top rail? | Yes: an HDPE strip across the outside | Y |
| 56 | Cargo doors (from 37): how far back should they fold? | Near door held about 20° off the wall, far door right back | I think we have to move the cooler duct so that the cargo doors can swing back to the container wall, since they have a secure fixing on that wall|
| 57 | Electrical backboard to the wall (from 43): how to fix it? | Onto the flats, 18mm further in; 8 weld studs | Y |
| 58 | Side lips to the backboard (from 43): how to fix it? | 8 screws per lip, from the back | Y |
| 59 | Fascia and MPPT cross-member to the lips (from 43): how to fix it? | Cross-member built your way, on 4 clips. Fascia changed on 2026-12-26 at your request: no clips, 4 #8 × 2in wood screws straight between the boards | have the screws go through the L bracjet into the wood (not through the wood into the bracket) - check clearance for the pan heads on the L bracket. Fascia: A, clips in front |
| 60 | Battery shelf (from 43): how to fix it? | Steel angle under two edges | Y |
| 61 | Battery packs (from 43): how to fix it? | One cam strap round each | Y |
| 62 | Inverter (from 43): how to fix it? | Its own four feet, 4 screws | Y |
| 63 | Battery contactor (from 43): how to fix it? | On an 18mm block, 4 × M6 | Y |
| 64 | Solar controller (MPPT) (from 43): how to fix it? | 4 screws into the cross-member | Y |
| 65 | Four battery switches (pumps, inverter, PV, main) (from 43): how to fix it? | Set into the fascia, 4 #10 screws each (was #8) | Y - but the sectional diagram you showed has the screws off the switch, so check the spec of the switch|
| 66 | Fuse box (IP65) (from 43): how to fix it? | Back to the board on washers, 4 × M6. Its place and cables are now part of 94 | Y |
| 67 | Upper spine to the rear panel (from 43): how to fix it? | 3 cleats, screwed | Y - but we have to check the spacing so the screws don't clash as you have shown |
| 68 | Lower and mouth spine cleats (from 43): how to fix it? | 4 screws per cleat | Y - but we have to check the spacing so the screws don't clash as you have shown |
| 69 | Filter board to the wall (from 43): how to fix it? | 18 weld studs on the flats | Y |
| 70 | Power-panel cover hood (from 43): how to fix it? | 4 lengths of M6 rod, welded on | maybe - does it need to be welded, or can it be just bolted through? |
| 71 | Shelf wall plates: welds (from 43): how to fix it? | 3mm fillets on the flats only | Y |
| 72 | Fan duct to its wall flange, both fans (from 43): how to fix it? | Turned-out edge, 8 M4 screws per fan | Y - but the bolt has to secure through the plate bewlo it not just the flange? |
| 73 | Hinged panel: inside center skin (from 43): how to fix it? | Built with 42 rivets and a sealant bead, rivets drawn closed; the top 8 are 66mm lower, into the drum cage's rail | Y - however, the rivet was not shown closed, assume it will be. Keep the top 8 rivets 66mm lower |
| 74 | E-stop link and the two solar cables: they run through each other's clip blocks | Solar − moves down under the hood; the E-stop link comes up beside the solar charger and in at the hood's open bottom | Y |
| 75 | Fan A's cable: runs into the backboard's top edge and a clip block | It comes down inside the cable riser; no clip moves | Y |
| 76 | Walkway arm back plates: 7mm into the lower tote pallets | Cut them 2in wide, flush with the post | Y |
| 77 | Upper near board's lower brackets: 5mm into the Blue #1 pallet | Move the pair up 175mm | Y |
| 78 | Slot strip (from 55): runs 4mm over the transport eye | Notch its lower edge round the eye | Y |
| 79 | Blue supply pipe along the tray: its five wall clips sit 3mm past the tray rim's face | Move the pipe and clips 5mm toward the wall | Y |
| 80 | Neighboring pipe clips: in eight places their wood blocks overlap, and in ten a screw sits behind the next pipe | One shared block per pair, with the left clip turned round | Y |
| 81 | P-03 and P-05 switch cables: their clips overlap 4mm | Set one clip 20mm higher | Y |
| 82 | Light round the drum housing: four small gaps let it into the container | Longer jambs, 4 welded caps, 2 foam blocks, a wider foam ring | Y |
| 83 | Light round the hinged panel's edge: wall folds, under the apron base, and a 6mm slot in the top seal | Foam strip in each fold, a steel bar, a longer top strip | Y |
| 84 | Outside power panel: the cooler outlet's real cover is twice the size drawn, and light shows round the hole | Re-space the plate; cover off for travel | Y |
| 85 | Welds that touch their neighbors: the walkway's deck edges, outside plates and near end beam; the pump panel's bottom corners | 6mm bevel under the deck edges, outside plates 10mm up from the floor line, end beam 10mm off the wall, panel corners cut. New question G: thicker outside plates, 3/8in and 1/2in | Y |
| 86 | Upper totes: the wall-side rear corner of each cage is 37mm up into a container corner casting | Cut that corner off behind the casting and close it with a diagonal rail, once the casting is measured | Y |
| 87 | Hinged panel: its top corners are 4mm up into the castings at the cargo doors, and the header plate runs into them | Notch the header plate, stop the corner parts 10mm lower, move two bolts 14mm | Y |
| 88 | Totes: the brackets for the front bars are on the frame first, and no tote fits between them | Screw the corridor-end brackets on after the totes, six screws each; wall hangers after the totes too | Y |
| 89 | Film fully back: its two top corners run 18mm into the container's top side rail | Measure the rail first; if it is as assumed, set the four back stops 24mm forward | Y |
| 90 | Film plane: its tightest combined poses run into the filters and pipes on the pinhole wall | Lower limits when the right side comes toward the pinhole | Y |
| 91 | Hinged panel: a skin channel's cut ends sit 2mm in the hinge bracket welds | Stop the channel 9mm from each bracket, not 3mm | Y |
| 92 | Film plane: its bottom right carriage runs 1.5mm into two pipes that step over the walkway arm on top of the deck | Let the pipes cross the arm inside the deck's thickness, in one opening | Y |
| 93 | Solar cables: drawn straight through the cooler where it stands outside | Lead them round the cooler on the power panel's side | Y |
| 94 | Fuse box, with 66 and E90: glands do not fit, and the thick cables are drawn with bends they cannot make | Keep the box and its glands: move it 45mm left and 15mm up, rearrange the inside, bring the cables in from below. It stays IP65 | Y |
| 95 | Power panel: no part joins the three solar + cables, nor the three − cables | Two small covered busbars, Blue Sea 2314 | 2314 (sheet on file) |
| 96 | Main fuse and battery contactor (E92): the copper bar between them cannot be fitted | Put the main fuse on the battery + post, as the reports say; the contactor stays, a cable replaces the bar | Y |
| 97 | Pipes across the walkway arm (from 92): real 45° elbows are longer than drawn | Same idea with a shorter pair of elbows and a cover plate over the opening; two of the four pipes stay level into the corridor | I don't think your diagram is accurate, shown me with actual parts to do that transition, the full catalog is on file |
| 98 | Pipe clip blocks (from 80): nothing says how a block is held to its board or to the wall | Glue and one screw from behind on plywood; one welded stud on the container wall | Y |
| 99 | E-stops: the drawings disagree on how they work, and solar and shore power stay on after one is pressed | Two push-to-make contacts side by side, with the two fuses the maker asks for; move both charge wires to the battery side of the contactor | Y |
| 100a | 120V line, shore inlet to shore charger: not drawn, not listed | Fixed cable in boxes, not a cut extension cord | Y |
| 100b | 120V line, inverter to cooler outlet: no ground wire, and drawn from the wrong end of the inverter | The same fixed cable, with a short plug-in cord at the inverter | Y |
| 101 | Right walkway, near end beam: 10mm off the wall, as agreed in 85 C, it meets four pipes | Built your way: the beam stays where it was, and the left wall plate is cut off at the long beam's face | Lets go back to the orginal position and remove ther leg off the plats on the left side to macth the right |
| 102 | Film plane, lower left corner: it meets fan B's duct, so the left side swings less than the rails allow | Fan B's duct 225mm deep instead of 300mm, the fan at the same height; every angle the rails allow is then clear | Check the film plane frame, the slides are not the full extend of the clash in my view |
| 103 | Pump cable: drawn as one 4-core cable through sealed glands, but the parts list has only loose single wires | Buy one 4-core 14 AWG boat cable, and split it where the two pump circuits part | Y |
| 104 | Solar panels: the frame is a stand-in, the parts list's "ground base" has no size, and nothing holds the panels down in wind | The kit already chosen, on two 8ft aluminum angles, with six 50lb sandbags | Leave in to TODO to revisit - it may be there already |
| 105 | Film rails, left side: the near thumb screw's knob sits 8mm from the wall bolt, no room for a gloved hand | Move the screw 25mm further from the wall, and make its side plate a plain rectangle | Y (2026-12-26) |
| 106 | Both fans: rated 10 to 13.2V, but the battery is charged at up to 14.6V; the airflow estimate is also just under 10 air changes per hour | A 12V converter in each fan's circuit, and the faster 12HHB fan | 106 can proceed (2026-12-26). On the place: "yes, put the converters and switched on the same panel, make 200mm taller. Think about switch location as access by out regular human (1.8m tall) withou a stool. If that means relocating the switches lower, then do that." (2026-12-26). On the panel with the solar charger raised: "Third. View looks Good." (2026-12-26) |
| 107 | Right walkway: one grating clip stands 1.8mm from the film's bottom right tilt slide | Move that one clip 6mm inward on its beam | yes (2026-12-26) |
| 108 | The pinhole carrier's countersink cuts the picture off when the film is forward of Yd 1770, or tilted or swung at mid-rail | Widen the countersink from 100° to 120°, and say in the reports and the manual how far back the film must stand for a whole picture | Y - document this and include the generated image into the documantion to show the extents of image coverage |
| 109 | Water pipes: 29 straights are too short for the two real elbows at their ends, by 5 to 41mm | Move the lanes that miss by 5 to 7mm; put two 45° elbows in the tight steps; bring you the rest one by one, drawn | Y |
| 110 | Light trap: 6 of the rivets that hold the bay's roof and floor sheets go into the open ends of the two back corner posts | Move each 19mm along, onto the rail beside the post | Y |
| 111 | Film corners: the 8 screws that hold the clevises end level with the top of their locknuts | Use the M6×25 screw cut to 22mm; it then stands 1.9mm out of the nut | Option B, leave at 25mm uncut for now |
| 112 | Right walkway: the next grating clip (Yd 1276) stands 1.8mm from the same tilt slide as 107's | Move it 6mm inward on its beam too | Y |
| 113 | Light trap: the gasket ring round the housing's opening in the panel presses on nothing | Leave it out: 5.47m of strip, one roll fewer | If we leave it out, do we allow light through? "no light gets in without it - remove the strip" (2026-12-27) |
| 114 | The exposure: the safelight is never switched off, the cooler is on in one place and off in another, and three lights on the electrical panel are not covered | Safelight off; cooler off at its own control, outside; tape over the lights of the solar charger, inverter and shore charger | Y - but we need a better solution than "tape over the lights" |
| 115 | Five units on the electrical panel have lights the film can see, and tape is not good enough. None can be turned off in its settings | Five small black hoods, fixed for good, open at the top: the film sees none of the lights and nothing has to be done before an exposure. About $25 to $45 | option A (2026-12-27) |
| 116 | The two brush holders at the drum's opening edges can't take a second rivet row: their outer flange hangs over the opening, with no shell behind it | Move them 16.5mm in from the edge, as already drawn on the other branch, and rivet both flanges there. The two middle holders already have both rows |"yes - 116, option for the extra rivets": option A (2026-12-27). **Built 2026-12-29**, with 15 rivets per end holder, not 16: half a pitch between the channel's 16 there is room for 15 |
| 117 | With real points on the screws, 11 of them stop less than 1mm from the far side of the wood: 2 on the cable riser (0.45mm) and 9 in the pipe-clip blocks on the filter skid (0.85mm) | A shorter screw we already buy for the 2 on the riser. Leave the 9 in the blocks as they are | Shorter screws are ok |
| 118 | The hinged panel's corner skins are held by the glued channels round their edges. That works and is dark, but they can't be put in once all four channels are glued, they rattle, and the tall ones have too little room for heat and cold | An order of fitting, a felt strip in the channels, and 1 to 3mm of extra room in three places. About $20, an estimate | Make all three fixes |
| 119 | The hinged panel's hub can't go on its post: the tube's bore is the same size as the post, 88.9mm, for 1,670mm between the two bushings. The bushings themselves are 1.2mm loose. The film skate's rollers have no room on their axles either, and its X slides may not go on | A 4½ × ¼in tube for the hub with a ring welded in each end, a thin stainless sleeve on the post at each bushing, the rollers bored Ø10.5, and the X slots milled to their pads. About $100 to $330 more, an estimate | will be dependant if we can source a suitable component; give me the spec of what you need, and the current spec and supplier. "119, film plane part: OK to bore the film rollers - yes" (2026-12-27) |
| 120 | The film's bottom right carriage plate has no room past the rail's far seat. It rubs whenever the film is racked fully back, and at four of the tilt and swing limits | Make the seat 8mm narrower on that side: a 7.8mm gap. No travel lost, no cost | approved |
| 121 | Corridor pipes: four side steps of 34 to 50mm are too short for two real elbows, and there is no room to move the pipes apart | **Answered in 128: built with hoses, 2026-12-28.** Was: One 45° and one 90° elbow in three of them; the recycled water's riser goes straight up from its valve, with no step | The 2d schematic don't include all the pipe connectors, so I can't approve, the proposal look no more builable |
| 122 | Filter board: four short straights of 23 to 57mm have no room for two real elbows | **Answered in 128: built with hoses, 2026-12-28.** Was: A 45° and a 90° elbow behind SV-01; two steps go away, because the long pipe before or after them runs slightly out of square; SV-01 slides 10mm along the board, toward the totes | The 2d schematic don't include all the pipe connectors, so I can't approve, the proposal look no more builable |
| 123 | In nine places the last elbow stands 6 to 17mm into the port, valve or cap it leads to | **Answered in 128: built with hoses, 2026-12-28.** Was: Elbows with a thread on one side, screwed straight into the port: seven with a male thread, two with a female one | The 2d schematic don't include all the pipe connectors, so I can't approve, the proposal look no more builable |
| 124 | Real elbow hubs also touch the right walkway's grating, one valve and three pipe clips, by 3 to 13mm | **A, B and C built, 2026-12-28.** Was: Lower four pipe ends 3.5mm, one loop 7mm, and move the clips 4 to 20mm along their pipes | The 2d schematic don't include all the pipe connectors, so I can't approve, the proposal look no more builable. Then, asked "Lower four pipes slightly where they come up through the right walkway, and widen their openings by 2mm?": "yes" (2026-12-28). **A built.** B and C are answered in 128 |
| 125 | On all four totes the dip tube can't be fitted as drawn: a Ø21.3mm pipe through a ½in threaded hole of about Ø18.4mm. Nothing else is shown holding it | Tap the bushing's hole from below as well, and screw the dip tube up into it with a ½in adapter | approved for the bottom totes, why can't the top topes be the same? "125, why can't the top totes be the same? approved for the pipes inside the tote, bottom and top approved if they both run under the ibc frame" (2026-12-27) |
| 126 | Film plane: the two countersunk screws of each guide bracket (Sheet F3, Detail G) and of each rack-back stop are so close that their heads overlap by 1.4mm | Guide bracket: two M4, 11mm apart. Stop: pack the block out to the steel plate at the wall, so its screws no longer take the push; two M3, 8.4mm apart, in a block 2mm taller. Left stub: its two M6 1mm further apart | yes to all three: "1-4 yes" (2026-12-27), and "126 - approved" |
| 127 | Film plane: the side plate of the two left seats (Sheet F9, Detail D) hangs 1.4mm over the seat's edge, so the weld asked for along its bottom has nothing to sit on | Make the seat 8mm wider on that side, and weld in two lengths with a gap under the thumb screw's knob | yes: "1-4 yes" (2026-12-27) |
| 128 | Pipe lines with every connector drawn: of 25 lines only 2 can be made as drawn, and no listed part joins a hose to a pump | Approve one sample line first, P-03 to the X4 port: a swivel elbow and a hose at the pump, then one straight pipe. The other lines follow the same way | "128 - proposal approved" (2026-12-27). Built once the elbow's sizes are confirmed. All 25 lines were routed on paper, then asked "Put the corrected pipe lines into the design now, using the assumed elbow size, with a check to measure the real one before assembly?": "ys" (2026-12-28). **128a built 2026-12-28.** 128c, "Add the pressure gauge before the first filter, and two lines about it in the operating manual?": "yes" (2026-12-28). **128c built 2026-12-28**, with a $12.00 gauge in place of the $38.69 example. 128b withdrawn |
| 129 | The end panels of the tray climb 2.5mm onto the lap, so 2.35mm of water stays behind each join after every wash | The joins as weirs: the end panels' gutter 3mm higher and the middle panel's floor 3mm lower. The beam and the pickup stay where they are | "go with both recoemndations". **Built 2026-12-27** |
| 130 | The spray jets: the jet on the parts list is not the jet drawn. Turned down it leaves 35mm dry between jets, and 40 of them get about 2.5 PSI where the maker asks for 15 | Same 40 places, another jet: the half-circle black Mini-Jet, DripWorks MSBL180. Wet all along the bar, about 9 PSI | Go with the recommendation |
| 131 | Right walkway, inner beam, both ends: the screw that locks the beam to its wall cleat and the screw of a grating clip stand 3mm apart, so their holes cut into each other | Move the lock screw from 27mm to 45mm from the wall | "approved" (2026-12-27). Built |
| 132 | The left walkway's floor plate has no steel under it on the nominal sizes, so its screws hold nothing. The legs' foot plates are also too weak | Run the plate 14.5mm further, onto the door sill, and screw it into the sill's steel from above. Add a rib to each foot | "132 - the plate will need to be secured into the beam, but the exact position will need to be determined when the containe ris pirchased. So the attachement can eb "ideal" assuming the beams are underneath to secure through" and "Rib on the five walkway feet: add it? yes" (2026-12-27). Built: one beam assumed under the plate's door side, 20 screws into it, a rib on each foot. The sill stays the fallback |
| 133 | Eight places where a fastener runs into a part outside its own joint, found by the new check | One small change each, listed in the section; number 1, the folded shelf, is the only one that stops something working | Number 1: "Raise chem shelf as described". Numbers 2 to 7, as written up: "yes" (2026-12-28). **All built** |
| 134 | Chemistry shelf: the two plates that hold the chains stand over hollows in the wall, so their welds touch nothing. Measuring the container can't settle it | One bar across both chains, welded on the two flats the hinge plate already uses | "Y" (2026-12-28). Built |
| 135 | Left walkway: the three long arms are 4in wide and their post is 2in, so half of the arm's weld has nothing behind it. The strength table counts the whole weld | A 1 × 1 × 2in steel block on each side of those three posts | "why not make the post wider?" Then, asked "Should I change the three long-arm posts on the left walkway to 4 × 2in tube on 5in wide feet, if the clash check is clear?": "yes" (2026-12-28). Then, asked "Should I build all five left walkway posts with 1/4in walls and a 1/4in plate welded into the top: 4 × 2in for the three long arms, 2 × 2in for the two short ones?": "yes" (2026-12-28). **Built** |
| 136 | Electrical riser trunk, above the panel: its two welded studs stand over a hollow, 28mm from the wall | A longer stud on the bottom of the hollow, with a 28mm sleeve | "Y" (2026-12-28). Built |
| 137 | Chemistry shelf: the latch that holds it folded for transport is on the parts list but drawn nowhere, and the cam latch listed does not suit it | A small draw latch under the board, hooked to a block on the new bar of 134. We already have a spare | "Y" (2026-12-28) for the draw latch. Then, the same day: "137 - i would prefer to stay with a cam latch rather than go to a draw catch, can you adjust? I can source an alertantive part", and "yes, proceed with the new latch design". **Built 2026-12-28:** cam latch 4955N11 on a steel angle welded under the bar |
| 138 | Hinged panel: the pivot-edge stile is open at both ends, and the bottom beam and the top rail pull on its walls right beside those ends. By the published rule the foot has no reserve on the road | A 1/4in plate welded into each end of that stile, ground flush | "both decisions approved" (2026-12-28). **Built 2026-12-28** |
| 139 | Two pipe unions on the parts list have no job left now that every pump and the filters come off at a hose | Take them and their four adapters off the list: −$13 | "Make the change" (2026-12-28). **Built 2026-12-28** |
| 140 | Tray pickup: the strainer can't come out by hand, as the report promised. It stands 3mm off the well's bottom, and a screwed clip holds the pipe above it | A clip the pipe snaps into, in place of that one screwed clip | "Change to snap clip" (2026-12-28). **Built 2026-12-28** |
| 142 | Strip battens: the outside latches' lower screws stand 4mm from the batten's edge (`panel-bottom-apron`) | Both battens 8mm taller at the lower edge, 46 to 54mm; screws where they are, 12mm in; a pilot hole for every latch screw | "Battens: make both 8mm taller, as in the picture? yes" (2026-12-28). **Built 2026-12-28** |
| 143 | Pivot post: nothing said how the thrust collar is held on the post (`sp-thrust-collar`) | Weld it on: a 5mm fillet all round its underside, none on the bearing face | "Thrust collar on the pivot post: weld it on with a 5mm weld all round its underside? yes" (2026-12-28). **Built 2026-12-28** |
| 144 | Pinhole wall hole: when to cut it and weld on the adapter (`wall-frame-adapter`) | As the last step of Phase 3 (3.10), before any electrics; a blank plate closes the hole until the pinhole goes in at 5.1 | "Pinhole wall hole: cut it and weld on the adapter plate at the end of Phase 3, before any electrics go in? yes" (2026-12-28). **Built 2026-12-28** |
| 145 | Corridor rear board: the X3 drain hose's 36mm hole leaves 2.8mm of wood at the edge | Open the hole to the edge as a notch, if the board stays strong enough | "Go ahead with 2,3,4" (2026-12-28). **Built 2026-12-28** |
| 146 | Holes with no dimension on signed-off sheets: Film plane F2 and F3, Hinged panel 12 and 19, Shelf 5 | Add the dimensions; no part changes | "Go ahead with 2,3,4" (2026-12-28). **Done 2026-12-28**. "Film plane F2 and F3, Hinged panel 12 , and Shelf 5. Approved" (2026-12-28); Hinged panel 19 redrawn the same day with the bolt holes at true size, approved ("other sheets approved") |
| 147 | Spray bar: how the pool pole joins the arm tube (`spray-pool-pole`, `spray-pole-clip`) | The arm tube slides 100mm into the pole and a spring clip through both holds it; no T-handle. The pole is measured before the tube is drilled | "Go ahead with 2,3,4" (2026-12-28). **Built 2026-12-28**, pole and clip sizes assumed |
| 148 | Spray bar: the arm's clamp collar and hose don't pass the 30mm walkway slit | A 5 × 24mm spring pin in place of the collar, the hose behind the arm and straight onto the center tee turned up, slit 48mm | "Go ahead with 1,2,3" (2026-12-28). **Built 2026-12-28**, the pin's listing not confirmed |
| 149 | Spray bar: the hose is cable-tied to the pole, which comes off after each print | Three reusable hook-and-loop straps on the pole; the ties on the arm tube stay | "Go ahead with 1,2,3" (2026-12-28). **Built 2026-12-28** |
| 150 | Corridor rear board: the X4 drain hose's 27.3mm hole leaves 7.1mm of wood at the front face and 1.1mm at the back | Open it to the edge as a notch, like X3's | "Go ahead with 1,2,3" (2026-12-28). **Built 2026-12-28** |
| 151 | Spray bar: the supply hose's coil is drawn 14mm thick and is 19mm; at that size it runs 8mm into itself. The reports give the hose as about 4m, it is 5.1m as drawn | Move the coil's lowest point 30mm further into the room; correct the length | "Yes to 1, 2" (2026-12-28). **Built 2026-12-28** |
| 152 | Spray bar: the center tee's body is drawn 3mm into the beam | Main's values: the pipe bows 3mm off the beam at the tee, the first ties 208mm off the center in place of 104mm | "Yes to 1, 2" (2026-12-28). **Built 2026-12-28** |
| 153 | Fan A: the wall bracket's and the louver box's holes for the #12 drilling screws are 5.5mm, and the screw is 5.49mm over its thread: no room | Drill the eight holes 5.95mm, as in the tote frame's plates for the same screw | "yes" (2026-12-28). **Built 2026-12-28** |
| 154 | Construction model: pump P-04's wire shows from step 1.4, before the wall board it clips to goes up at 3.1 | Show it at step 3.4, with the pump | "leave pump-04 wires as is for now" (2026-12-29) |
| 155 | Container pictures: they show the spray bar level and the bath flat, the 3D models show both on the tray's slope | One pose for both | "make the slop change" (2026-12-29); drawn with the full set |
| 156 | Shore charger: one bend of the black lead is 7.3mm in radius, the least allowed is 7.5mm | Ease the bend | "yes, easy the radius" (2026-12-29); drawn with the full set |
| 157 | Pinhole shutter: the manual worked one from outside, but none was designed (`shutter-slide` and the other `shutter-` parts) | A black plate that lifts out of a felt-lined frame on the outside of the wall; a pipe through the wall gives it a flat, round end to seal on | "proceed on this branch, we will review before merge etc." (2026-12-29). **Built 2026-12-29,** for review before the merge |
| 158 | Pinhole holder: which ring screws (`pdh-ring-screw`), shutter pipe (`shutter-pipe`) and shim foil (`pdh-shim-stock`), so that no part but the carrier cuts the light | Flanged socket head screws 92235A238; a 10in pipe with the transport screw above it; 0.05mm aluminum foil 9708K52. The ring stays inside | "yes, keep them on the inside and carry on, shutter is on the outside" (2026-12-29). **Built 2026-12-29** |
| 159 | Electrical panel: its equipment box shades up to 1.7% of the picture, now that the holder no longer hides it | Move the box 32mm toward the cargo doors, and the main disconnect 13mm the same way so that the 2/0 cable can bend | "lets do opton 2", then "option a" (2026-12-30). **Built 2026-12-30**. The cooler feed's 7mm reroute approved the same day ("yes") |

### Adopting build123d

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 44 | Adopt build123d for the whole project? | Yes | Y |
| 45 | Replace today's 2D drawings with the new ones? | Yes, one system at a time after you have looked at its page | Y |
| 46 | Replace the remaining Sketchfab views with our own viewer? | Yes, at the merge | Y (after the explanation) |
| 47 | Merge order: tidy-up first? | Yes | Y |
| 48 | When do we add build123d to the project environment and retire SketchUp? | At the merge | Y |
| 1 | Use the `bd_warehouse` parts library? | No. Keep the project's own catalog | I think we have ouw own layer, which overtime can be replaced by db_warehouse components, leaving the layer we talk to, it just gets thinner and thinner|

### Pinhole and film plane

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 2 | Close the gap between the pinhole adapter and the corrugated wall? | Yes: add a closure to the design (tidy-up) | Y |
| 3 | What thickness and size is the pinhole shim? | Set it from the shim you buy; drawn Ø20 × 0.1mm until then | Y |
| 20 | Film plane BR rail seat: move it under the rail? | Yes: center it at X4624 | Y |
| 21 | Film plane slide levers: give the stud a hole in its pad? | Yes, with the stud cut to just touch the bar | Y |
| 22 | Film plane corner bracket screws (J5): M6×8 instead of M6×10? | Yes, after checking the thread left in the press nut | Y |
| 24 | Show the muslin magnets, knobs and strips in 3D? | Yes | Y |

### Hinged panel and light trap

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 16 | Hinged panel center-zone face skins: trim the outside one and add both to 3D? | Yes | Y |
| 17 | Pivot post: move the thrust collar up 3mm to Z133? | Yes | Y |
| 18 | Drum bay floor and roof caps: cut 968.4mm wide, not 1056mm? | Yes | Y |
| 19 | Transport-stay anchor plates: open the M16 holes from Ø16 to Ø17.5? | Yes | Y |
| 23 | Light-trap model: leave the far-left rail bracket in place when the rail lifts out? | Yes | Y |
| 29 | Apron pull-out strips: cut the blanks 170mm high, not 155mm? | Yes | Y |

### Spray bar and tray

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 4 | Spray carriage: relieve the wing for the axle head? | Yes: notch the wing's inboard edge | Y |
| 5 | Tray gutter bolts: shorten them and pocket the shim? | Yes, after a trial stack-up: M6×12 with a pocket in the gutter shim | Y |
| 6 | Tray end panels: bend the gutter step nearer the rim? | Yes: about 2.5mm nearer on the two end panels | Y |
| 7 | Spray bar center tee: make room for it? | Measure the real tee first | Y |
| 8 | Figure-8 end clamp: accept the pipe standing 3mm off the beam there? | Yes, and check it at fit-up | Y |
| 9 | How does a tray end panel climb onto the lap? | Let the sheet flex over about 60mm | Y |
| 10 | Where do the five tray slope shims go? | Evenly spaced, 1,074.75mm apart | Y |

### IBC frame and support boards

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 11 | IBC frame welds W1, W2, W9: change "fillet all around" where the faces are flush? | Yes: call a flush (flare-groove) weld there | Y |
| 12 | IBC rear-panel bracket weld (W7): chamfer the plywood? | Yes: a small chamfer | Y |
| 13 | IBC side-panel tee-nut (SP1): move the hole in? | Yes: at least 10mm from the board end | Y |
| 14 | Walkway arm's rear backing plate: chamfer it over the weld? | Yes: chamfer its lower edge | Y |
| 27 | Near-upper support board: move three pipe clips onto their pipes? | Yes | Y |
| 28 | Support boards: move the back-post bracket holes in from the edge? | Yes: move the holes in, using a longer landing leg | Y |
| 41 | Pressure accumulators: add the band slots? | Yes | Y |
| 42 | Filter board: move the joint at X3650? | Yes | Y |

### Walkway

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 26 | Transition brackets: follow Sheet 8's clip positions and widen the plate? | Yes | Y |
| 30 | Left walkway floor posts: smaller weld or wider foot? | Yes: widen the foot | Y |

### Pinhole wall, ventilation and electrical

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 33 | Solar panels in 3D: flip the tilt? | Yes | Y |
| 35 | Fan A louver box and wall pan: change them where they miss the ridges? | Yes, after measuring | Y |
| 40 | Chemistry shelf: shorter eye bolts, and correct its position? | Yes to both | Y |
| 43 | Fixings nobody has specified: shall I propose them? | Yes: one proposal per item, with a drawing | Y |

### Whole container

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 36 | Floor sub-plate screws: recount after measuring the floor? | Yes | Y |
| 37 | Open cargo doors: folded back along the side walls everywhere? | Yes | Yes, but only show the doors on the lighttrap (already there) and the overview (not there)|
| 38 | Overview model: show the spray pole only in a separate wash scene? | Yes | No - its should appear int he Overview and processign tray scenes |
| 39 | Container sizes: move them into the constants file? | Yes, once the container is chosen | Move them to the constants now, they will be refined once the actual container is measured |

## Details

### 1. `bd_warehouse` parts library

- **Problem:** the released package (0.4.0, on PyPI) accepts build123d 0.12 up to but not including 0.14; this project is pinned to 0.15.0.
  Its main branch on GitHub already accepts 0.14 up to 1.0, so it should work with 0.15.0, but that code is unreleased and has not been run here.
- **Choices:** (a) wait for its next release; (b) pin to one commit of its main branch now; (c) move build123d back below 0.14.
- **What it holds:** 31 of the 42 fasteners in `tbs_constants.FASTENERS` (metric hex, flat-head and pan-head screws, plain nuts, flat washers) and 4 of
  the 9 the drum added. Missing, on its main branch too: nylon-insert locknuts, split washers, weld nuts, self-drilling, wood and sheet-metal
  screws, blind rivets, rivet nuts, and any ball bearing over a 10mm bore. Nothing found says they are planned.
- **Recommendation:** none of these. It covers only the parts the project's catalog already describes in one line each, so waiting does not close the gap.
  Its size tables are still worth reading when a standard part needs checking.
- **Now:** our own fastener list stays as the layer the project uses. When a `bd_warehouse` release accepts build123d 0.15, its parts replace what is behind that layer one by one, so the layer gets thinner. Follow-up in `research.md`.

### 2. The pinhole adapter does not close against the wall

**Superseded 2026-12-29 by decision 157:** the shutter's pipe closes the gap; there are no closure strips.

- **Problem:** drawn at true size, the Ø240 adapter touches the wall only on the inner flat, which is 72mm wide. The Ø170 cut removes that flat at pinhole height,
  so the two sides of the adapter stand up to 30mm off the wall, and daylight and rain can come in around it. Today's Sheet 3 draws the wall with its axial scale stretched and
  its folds shrunk, which hides this. No report describes a seal there.
- **Choices:** (a) weld two formed closure strips from the adapter's rim to the corrugation; (b) use a square adapter wide enough to reach the next inner flats
  (about 350mm) with foam or sealant in the folds; (c) measure the real container first, then choose.
- **Recommendation:** (a), after measuring where the folds fall at the pinhole. It keeps the adapter and everything bolted to it unchanged.
- **Now:** designed, not drawn on the sheets. Two strips of 1/8in A36, 304mm along the adapter's rim and up to 28.4mm deep, one edge cut to the
  corrugation and rolled to the adapter's radius, each welded with a continuous 3mm fillet to the rim and to the wall. The picture is `2-adapter-closure.png`
  in the review folder's proposals. `tidy-up` has no closure yet; it goes into the drawings and parts list after the merge.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 3. Pinhole shim size

- **Problem:** the parts registry and report call for an SS-302 shim bonded to the carrier but give neither its thickness nor its outside size.
- **Choices:** (a) take both from the supplier's part; (b) set them now.
- **Recommendation:** (a), and add them to `tbs_constants.py`.
- **Now:** settled by decision 158: Ø20, cut from 0.05mm (0.002in) full-hard aluminum foil, McMaster 9708K52.

### 4. Spray carriage: relieve the wing for the axle head

- **Problem:** At all four wheels the axle pin's Ø14 head sits partly under the wing edge that rests on the axle, so the two overlap (23.6mm³ each).
- **Choices:** (a) notch the wing edge; (b) shorten the wing about 2mm; (c) a longer pin, so the head clears.
- **Recommendation:** (a): one small cut, and no other part changes.
- **Now:** done, in 3D and on Sheets 4 to 6 and 10. The notch is 16 × 3mm on the wheel center line, in the inboard edge only, and leaves 1.25mm behind the head. Because the cheek-bolt countersinks are on one face, the four wings are now two of each hand.

### 5. Tray gutter bolts: shorten them and pocket the shim

- **Problem:** In the gutter the M6×16 seam bolts end about 4mm below the container floor, and their nut and washer sit inside the shim, which has no pocket.
- **Choices:** (a) M6×12 plus a pocket in the shim; (b) a low-profile fastener or rivet at those two bolts.
- **Recommendation:** (a) if the washer and nut fit the height there: it is tight, so check it with real parts first. Otherwise (b).
- **Now:** agreed, waiting for the trial stack-up at [checkpoint 3](build-checkpoints.md). On datasheet sizes it fits with little to spare: the washer and nut need 7.4 to 7.8mm of the 8.05mm under the sheet at seam 1 (8.40mm at seam 2), and an M6×12 ends 0.05mm above the floor there. The pocket goes right through the shim. The sheets keep M6×16 until the trial.

### 6. Tray end panels: bend the gutter step nearer the rim

- **Problem:** All three panels are bent at 100mm, but the end panels lie on top of the middle one, so the steps collide at each seam.
- **Choices:** (a) bend the end panels' step about 2.5mm nearer the rim; (b) leave it and let the sheet be forced.
- **Recommendation:** (a): it costs nothing when the panels are folded.
- **Now:** done: 97.5mm on the two end panels and 100mm on the middle one, so the steps nest with the silicone between them. The wheel bridges keep their size.

### 7. Spray bar center tee: make room for it

- **Problem:** The center feed tee, at an estimated Ø30 body, runs 3mm into the beam.
- **Choices:** (a) bow the pipe out around the tee; (b) a spacer between beam and pipe; (c) measure the tee, then choose.
- **Recommendation:** (c): the 3mm comes from an estimated size.
- **Now:** agreed, waiting for the real tee (on the checkpoints list). Drawn with the estimated Ø30.

### 8. Figure-8 end clamp: accept the pipe standing 3mm off the beam there

- **Problem:** The clamp's wall holds the pipe about 3mm off the beam at each end. The clamp size is an estimate.
- **Choices:** (a) accept a gentle bow over the last 80mm; (b) thin or notch the clamp.
- **Recommendation:** (a): the pipe is flexible.
- **Now:** done: drawn with the bow, and the report asks for a check at fit-up.

### 9. How does a tray end panel climb onto the lap

- **Problem:** No drawing says how the end panel rises onto the middle one at the seam.
- **Choices:** (a) let the 1.5mm sheet flex; (b) fold a small joggle.
- **Recommendation:** (a): the rise is one sheet thickness plus the silicone.
- **Now:** done: drawn, and noted on Sheets 8 and 11 and in the report.

### 10. Where do the five tray slope shims go

- **Problem:** Nothing gives their positions along the tray.
- **Choices:** (a) evenly spaced; (b) placed under the seams and wheel tracks.
- **Recommendation:** (a), unless you want support right under the wheel tracks.
- **Now:** done: dimensioned on Tray Slope Sheet 1, and in the report. The outer two are flush with the tray's side bend lines, and none sits under a seam.

### 11. IBC frame welds W1, W2, W9: change "fillet all around" where the faces are flush

- **Problem:** Where a rail and an upright share the same face there is no corner for a fillet to sit in.
- **Choices:** (a) keep the wording; (b) call a fillet where there is a corner and a flush weld where there is none.
- **Recommendation:** (b): the welder will ask otherwise.
- **Now:** done: weld table, sheets and report. A fillet goes in the corner and a flush flare-groove weld where faces line up. The groove is not counted for strength: one corner fillet alone holds a front upright's whole forward reaction with a safety factor of 4.1 at W1 and W2, and 3.1 at W9.

### 12. IBC rear-panel bracket weld (W7): chamfer the plywood

- **Problem:** The 4mm fillet on the bracket's upstand side runs into the corner of the plywood.
- **Choices:** (a) chamfer the ply; (b) weld only the other edge.
- **Recommendation:** (a): it keeps the weld as calculated.
- **Now:** done, on the panel and the cut sheet: 6mm × 45° down both back edges of the rear panel.

### 13. IBC side-panel tee-nut (SP1): move the hole in

- **Problem:** The hole is 7.9mm from the end of the board, so the tee-nut's Ø19 flange hangs over the edge by about 1.6mm and meets the bracket.
- **Choices:** (a) move the hole in; (b) notch the board and bracket.
- **Recommendation:** (a).
- **Now:** done, together with 28. The hole is 20mm from the post face at every bracket, 15.2mm from the board end at the front posts, and the tee-nut's Ø19 flange sits wholly on the board.

### 14. Walkway arm's rear backing plate: chamfer it over the weld

- **Problem:** The plate rests on the bottom rail where the 3mm W1 fillet is, so it cannot sit down flat.
- **Choices:** (a) chamfer the plate; (b) shorten it; (c) leave that weld edge off.
- **Recommendation:** (a).
- **Now:** done: 4mm × 45° on the post side of the bottom edge, well below the bolt holes.

### 15. Close the light gap at the hinged panel's pivot corner

- **Problem:** About 125 × 152mm is open at the pivot corner: the far pull-out strip stops at Yd 2162, the fixed base stops at Z130 and the leaf starts at Z282. Sheet 16 shows a "pivot-corner leaf Z0–282" there, but no such part exists.
- **Choices:** (a) a small plate with a seal on the leaf or the fixed frame; (b) a longer strip notched round the post; (c) a brush.
- **Recommendation:** (a) on the leaf, once its swing past the post is checked. **This one lets light into the camera, so it comes first.**
- **Now:** done as decision 49.

### 16. Hinged panel center-zone face skins: trim the outside one and add both to 3D

- **Problem:** Sheet 6 and the report have two 1056 × 2083mm skins that no 3D model shows. In place, the outside one runs into the bay walls, roof cap, corner channels, cage posts and top seal.
- **Choices:** (a) trim and notch it between the bay walls; (b) stand it off; (c) leave it out.
- **Recommendation:** (a), then show both in 3D.
- **Now:** done, 3D and both sheets. The outside skin is 960 × 2,016mm, 1mm clear all round, with two 50.8mm corner notches; the panel swings clear. The inside skin also ran into the corner channels, so it is now 1,036mm wide. Trimming showed an open slot above it: decision 55.

### 17. Pivot post: move the thrust collar up 3mm to Z133

- **Problem:** The collar's top is at Z155 but the thrust bearing's underside is at Z158, so the panel's weight has 3mm of air under it.
- **Choices:** (a) collar at Z133; (b) a 3mm shim ring.
- **Recommendation:** (a): it is welded or clamped where you set it, so it costs nothing.
- **Now:** done. The collar's height now follows from the bearing and the hub.

### 18. Drum bay floor and roof caps: cut 968.4mm wide, not 1056mm

- **Problem:** Sheet 6 cuts them 1056mm wide; the 3D model has 968.4mm, which is the width across the two bay walls.
- **Choices:** (a) 968.4mm; (b) 1056mm.
- **Recommendation:** (a): the wider one would stick out past the walls.
- **Now:** done on both sheets and in the parts list.

### 19. Transport-stay anchor plates: open the M16 holes from Ø16 to Ø17.5

- **Problem:** Sheet 18 Detail C calls Ø16 holes for M16 bolts, which leaves no clearance.
- **Choices:** (a) Ø17.5; (b) Ø18.
- **Recommendation:** (a): the normal clearance hole.
- **Now:** done. 30mm from hole center to plate edge, so 21mm of steel is left.

### 20. Film plane BR rail seat: move it under the rail

- **Problem:** The seat is centered at X4649 but the rail was moved to X4624. The screws land 5mm from the seat's edge and the rail overhangs it by 14mm.
- **Choices:** (a) move the seat to X4624; (b) widen it.
- **Recommendation:** (a): the seat was simply left behind.
- **Now:** done. The seat is centered under the rail at X4624: both screws are 30mm from its ends and it clears the walkway beam's upstand by 12mm. The plate, its bolts
  and the walkway seat did not move, and nothing new touches.

### 21. Film plane slide levers: give the stud a hole in its pad

- **Problem:** The M6×16 lever stud passes through the 3.2mm plastic pad, which has no hole on any sheet, and on into the bar.
- **Choices:** (a) a hole in the pad and a stud cut to touch the bar; (b) a shorter stud that presses the pad.
- **Recommendation:** (a). The Z lever also touches the spacer beside it: check that at the same time.
- **Now:** done. All three studs are cut to 10.5mm and pass a Ø7mm hole in the pad (4 front X pads and 4 Z pads). A stud cut to the exact reach (8.2mm X, 9.3mm Z) would let the
  hub seat before it gripped, so it keeps at least 1mm to spare. The Z stud now stops at the bar and no longer reaches the spacer.

### 22. Film plane corner bracket screws (J5): M6×8 instead of M6×10

- **Problem:** The 16 screw tips stand 1.0mm past the frame into the backing board.
- **Choices:** (a) M6×8; (b) relief holes in the board.
- **Recommendation:** (a).
- **Now:** not changed: M6×8 is too short. Its tip reaches only 2.0mm into the 3.05mm press nut, about one full thread. See decision 54.

### 23. Light-trap model: leave the far-left rail bracket in place when the rail lifts out

- **Problem:** The model lifts the wall bracket out with the removable rail, but E7, E8 and F10 screw the fixed stub to it, so the stub is left floating.
- **Choices:** (a) keep the bracket and stub in place; (b) leave the motion as it is.
- **Recommendation:** (a).
- **Now:** done. The swing check passes with the bracket and stub in place. The operating manual already said so.

### 24. Show the muslin magnets, knobs and strips in 3D

- **Problem:** They are defined and drawn on the sheets, but today's 3D models leave them out.
- **Choices:** (a) add them; (b) sheets only.
- **Recommendation:** (a): it is a one-line change.
- **Now:** done in the models built from the definitions. The SketchUp models still leave them out.

### 25. Walkway deck ends: add wall brackets where the grating overhangs

- **Problem:** 12 of the 36 deck clips have no steel under them, and the near and far deck ends overhang 228mm and 322mm. The project's own limit is 100mm. The near panel X950–1265 and the lift-out piece X580–950 rest on one bracket each. **People stand here, so it ranks with the light gap.**
- **Choices:** (a) add brackets near the ends and at about X950; (b) move the seams onto existing brackets and shorten the ends; (c) accept it after a load check.
- **Recommendation:** (a): it meets the limit without recutting the grating plan.
- **Now:** done as decision 50: every deck clip has steel under it.

### 26. Transition brackets: follow Sheet 8's clip positions and widen the plate

- **Problem:** Sheet 8, Sheet 10 and the 3D model each place the clips differently; in 3D two of them overlap at the wall corner. On the 40mm plate the tapped holes sit right at its edge.
- **Choices:** (a) Sheet 8's positions on a wider plate; (b) keep the 40mm plate and move the clips to its middle.
- **Recommendation:** (a).
- **Now:** done. The plate is 54mm wide, as wide as its welds leave room for on the arm, so each tapped hole is 9.9mm from its edge (6mm screw). Sheets 8 and 10 and the 3D definition now read one list of clip positions, and no two clips overlap. The SketchUp models still leave the clips out.

### 27. Near-upper support board: move three pipe clips onto their pipes

- **Problem:** Two "P-05 inlet" clips are at Z1300 but the pipe runs at Z1250. The P-03 suction clip (X4964) sits on the flexible jumper instead of rigid pipe.
- **Choices:** (a) move the two to Z1250 and slide the third toward the walkway; (b) leave them.
- **Recommendation:** (a).
- **Now:** done. The two P-05 clips are at Z1250 and the P-03 clip is on rigid pipe at X4940. The near-upper board now reaches down to Z1240, so the Z1250 clips screw into solid board.

### 28. Support boards: move the back-post bracket holes in from the edge

- **Problem:** The holes are 3.3mm from the board edge at the back posts (7.9mm at the front), so an Ø8 tee-nut hole breaks out of the ply. Same cause as decision 13.
- **Choices:** (a) longer landing leg with the hole further in; (b) through bolts and washers instead of tee-nuts.
- **Recommendation:** (a), and settle it together with decision 13.
- **Now:** done. All 16 side-board brackets are the same: 1-1/4 × 1-1/4 × 3/16in angle, 50mm long, with the hole 20mm from the post face (10.6mm from the board end at the back posts). Safety factor 7.9 with the whole corridor panel's weight on one board at 3 g. The wider angle adds $14 to the parts list.

### 29. Apron pull-out strips: cut the blanks 170mm high, not 155mm

- **Problem:** The strip with its bottom chamfer is 170mm high, but the plywood blank is 155mm, so the piece would come out 15mm short.
- **Choices:** (a) 170mm blank; (b) a shorter strip.
- **Recommendation:** (a): the cut layout has room to check, and the strip has to fill its gap.
- **Now:** done. Still five plywood sheets.

### 30. Left walkway floor posts: smaller weld or wider foot

- **Problem:** A 5mm weld all round does not fit. The 50.8mm post on a 60mm foot leaves 4.6mm each side, and nothing on the tray side.
- **Choices:** (a) widen the foot; (b) a smaller weld on the sides that have a ledge.
- **Recommendation:** (a), if the foot stays clear of the tray; otherwise (b).
- **Now:** done. The foot is 70mm wide, which leaves 9.6mm for the 5mm weld on the door side and both long sides. There is no room on the tray side (the foot stops 5mm from the tray), so that side is a 3mm bevel weld, ground flush. Standing on the deck presses that side down onto the foot; the door side carries the pull, and its safety factor stays 3.3. The holes and the plate under the feet are unchanged.

### 31. Give the evap cooler a new transport spot

- **Problem:** The stowed cooler (X1450–1958) overlaps the electrical panel's side lip and battery 1 by 123 to 141mm. Moving it toward the doors meets the panel swing at about X1395.
- **Choices:** (a) find a new spot, checked against both; (b) carry it outside the container.
- **Recommendation:** (a). **It cannot be stowed as drawn.**
- **Now:** done as decision 52.

### 32. Fan mounting holes: use the datasheet pattern

- **Problem:** The project drills a 162 × 133.3mm rectangle. The fan's datasheet has four holes on a Ø162 circle, at (±81, 0) and (−45.8, ±66.65), so the rectangle misses the frame.
- **Choices:** (a) datasheet pattern everywhere; (b) keep the rectangle.
- **Recommendation:** (a). The adapter plates would not fit otherwise.
- **Now:** new sheets and 3D use the datasheet; constants, report and parts list do not yet.

### 33. Solar panels in 3D: flip the tilt

- **Problem:** The model raises the outer edge, so the panels face the container instead of the sun. The text beside it says the opposite.
- **Choices:** (a) flip it; (b) leave it.
- **Recommendation:** (a).
- **Now:** done. The low edge is away from the container and the high edge is beside it, 777mm up, so the glass faces out to the sun.

### 34. Container corrugation: one shared position for all systems

- **Problem:** Each system assumes its own place for the wall's ridges. The pinhole, hinged panel, shelf anchors, electrical board, cable riser, wall pan and fan A louver box cannot all be right at a 278mm pitch.
- **Choices:** (a) one constant, with the pinhole's flat as placeholder until measured; (b) leave each as it is.
- **Recommendation:** (a). **Measure the container before cutting anything that lands on a wall.**
- **Now:** one constant (`CONTAINER_FLAT_X`, the pinhole's flat until measured) places the wall for every system. The fasteners that now miss a flat are decision 53.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 35. Fan A louver box and wall pan: change them where they miss the ridges

- **Problem:** Fan A's corner screws miss the outer ridges. One side of the 406mm wall-pan flange stands over a valley, which leaves a gap for light and water.
- **Choices:** (a) fan box screws on the middle ridge and a third closing strip on the pan; (b) resize both.
- **Recommendation:** (a), once decision 34 is settled.
- **Now:** agreed, waiting for the container. Drawn as designed, with the gap marked.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 36. Floor sub-plate screws: recount after measuring the floor

- **Problem:** On a 305mm grid the IBC plate crosses two cross-members, giving 4 to 6 screws; the parts list says about 12. The walkway plate crosses no steel at all: the door sill ends where the plate starts (X0), and the first cross-member starts 2.5mm past its other edge. Its report says about 20 screws. See question 132.
- **Choices:** (a) recount after the survey; (b) keep the counts as spares; (c) widen the walkway plate.
- **Recommendation:** (a), and (c) if the real grid is no better. For the walkway plate, question 132 replaces this.
- **Now:** agreed, waiting for the container. Drawn on the nominal grid.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 37. Open cargo doors: folded back along the side walls everywhere

- **Problem:** The plan folds them back along the walls; the light-trap model swings them flat in the door plane.
- **Choices:** (a) folded back; (b) flat.
- **Recommendation:** (a): that is how they are held open.
- **Now:** agreed with decision 56 (doors right back, cooler opening moved); built with it.

### 38. Overview model: show the spray pole only in a separate wash scene

- **Problem:** The pole and hose stand in the image cone, but the manual takes the pole off for exposure.
- **Choices:** (a) a separate "wash" scene; (b) leave it.
- **Recommendation:** (a).
- **Now:** checked, nothing to change: the pole and its hose are in the Overview scene and in the Water Systems scene, which is the one that shows the processing tray. There is no separate wash scene.

### 39. Container sizes: move them into the constants file

- **Problem:** Outer size, corner castings, cross-members, posts and bottom rail have no constant. The frame sections are assumed.
- **Choices:** (a) move them; (b) keep them in the container definition.
- **Recommendation:** (a).
- **Now:** done. All of them are `CONTAINER_…` values in the constants file, marked nominal until the container is measured. The drawings did not change.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 40. Chemistry shelf: shorter eye bolts, and correct its position

- **Problem:** The 4843T13 eye bolt has 32mm of thread, not 18mm, so it stands 14mm below the board and holds the folded shelf 42.5mm off the wall (report: 25mm). The board's front is at 244mm, not 225mm, leaving a 261mm pass instead of 275mm.
- **Choices:** (a) shorter eye bolts (or cap nuts), and correct the report; (b) recut the board narrower.
- **Recommendation:** (a): 261mm is still passable. If it feels tight, take (b).
- **Now:** done. The same eye bolts are used, cut to length: 18mm at the board's front corners (flush below) and 7mm at the wall, where the tip used to run 24mm past its plate. The report, sheets and 3D now have the board's front edge 244mm from the wall, 261mm to the deck edge, and 42.5mm off the wall when folded.

### 41. Pressure accumulators: add the band slots

- **Problem:** The text runs the holding bands through slots in the pump board and cradle block, but no drawing or model has the slots.
- **Choices:** (a) add them; (b) use a surface strap.
- **Recommendation:** (a).
- **Now:** done. The ACC-02 cradle block has one 5 × 16mm slot; the pump board has two 12 × 16mm slots for ACC-01, beside the spacer blocks. The band has to close on about 5.3in and 5.6in, so the parts list now asks for a clamp that covers both; its part number is still to be found.

### 42. Filter board: move the joint at X3650

- **Problem:** The joint runs behind the SV-02 block and the F-02 standoff, so their screws straddle it.
- **Choices:** (a) move the joint; (b) a splice strip behind.
- **Recommendation:** (a), if the cut sheet allows; otherwise (b).
- **Now:** done. The joint is at X3470, between the F-01 and F-02 standoffs. The pieces are 690mm and 1,050mm wide and still fit the same plywood sheets, so no splice strip is needed.

### 43. Fixings nobody has specified: shall I propose them

- **Problem:** These have no fastener on any sheet or list. Electrical: backboard to wall, side lips, fascia, battery shelf, battery, inverter, contactor, MPPT, switches, and the IP65 box, which floats 12mm off the board. Water: upper spine to rear panel, spine cleats, ply to wall. Other: pan hood, shelf anchor welds, fan duct to its leg, the hinged panel's inside center skin.
- **Choices:** (a) I propose each one; (b) you specify them.
- **Recommendation:** (a).
- **Now:** proposed, one row each, as 57 to 73. Nothing is drawn until you answer them.

### 44. Adopt build123d for the whole project

- **Problem:** Every drawing that shows parts, and the made parts in all 11 models, now come from one definition. This is the decision the trial was for.
- **Choices:** (a) adopt it; (b) keep it as a checking tool beside SketchUp; (c) stop.
- **Recommendation:** (a). It found the errors listed below by drawing the real parts. The cost is a new dependency, held to one file.
- **Now:** adopted. It reaches `main` with the merge, after `tidy-up` (47).

### 45. Replace today's 2D drawings with the new ones

- **Problem:** The new sheets are not in `docs/assets/`; the reports still show today's.
- **Choices:** (a) system by system; (b) all at once; (c) not yet.
- **Recommendation:** (a).
- **Now:** decided. Each system's drawings are replaced after you have looked at its page; none replaced yet.

### 46. Replace the remaining Sketchfab views with our own viewer

- **Problem:** Ten reports still show Sketchfab. The viewer has the same scenes, labels and motions and runs as static files.
- **Choices:** (a) all at the merge; (b) keep Sketchfab as well.
- **Recommendation:** (a).
- **Now:** decided, for the merge. Only the hinged-panel report uses the viewer so far.
- **How it works:** the site stays static. A page holds a frame that opens `viewer.html`; that loads `viewer.js` and one `.bin` file per model, copied
  with the rest of the site by `publish.sh`. The visitor's browser draws the model. No program runs on a server. We rebuild the `.bin` files before
  publishing, and lint warns when one is older than its source.

### 47. Merge order: tidy-up first

- **Problem:** `tidy-up` is changing the same dimensions, and has its own fix for the brush holder size.
- **Choices:** (a) tidy-up to main, then main into research, regenerate, then research to main; (b) research first.
- **Recommendation:** (a): the definitions pick up most changes from the constants.
- **Now:** decided. No merge done; each one waits for your word.

### 48. When do we add build123d to the project environment and retire SketchUp

- **Problem:** It is in a trial environment only. The bought parts (pumps, valves, pipes, totes, wiring) still come from the old 3D scripts, which now run without SketchUp.
- **Choices:** (a) add it at the merge, retire SketchUp then, and move the bought parts over later; (b) move the bought parts first.
- **Recommendation:** (a): SketchUp itself is already unnecessary.
- **Now:** decided. Both happen at the merge; nothing installed or deleted yet.

### 49. Pivot corner (from 15): build it as drawn

- **Problem:** The gap is 200 × 152mm, not 125 × 152mm: it also runs under the fixed far box to the wall.
- **Choices:** (a) an 18mm plate on the leaf (125 × 146mm) with a 3mm backing lapping 30mm behind the pull-out strip, an 18mm fixed plate under the far box (69 × 152mm), and 6mm EPDM between them and on the base; (b) something else.
- **Recommendation:** (a). The leaf plate clears every fixed part at ten angles from 0° to 56°. Fasteners are still to be detailed.
- **Now:** **built** in the definitions, today's 3D scripts, both Sheet 16s (new Detail H), the plywood cut sheets, parts list and report. Clear through the full swing; the closest part passes 23mm away. Two changes from the picture: the backing sits on the door side, because inside it would block the pull-out strip, and the fixed plate is in line with the leaf plate so the seal between them closes. The far strip's batten is 30mm shorter for the backing.

### 50. Walkway brackets (from 25 and 34): move them onto the wall's flats

- **Problem:** The brackets stand 457mm apart, "one per rib", but the constants give a 278mm corrugation. With the placeholder position only the bracket at X3550 is near a flat. This replaces the brackets recommended in 25: no flat falls near X950 or the deck ends.
- **Choices:** (a) the same 8 per wall on flats (X774, 1052, 1608, 2164, 2720, 3276, 3832, 4110) and a support under each deck end on the neighboring walkway frame; (b) a bracket on every flat, 13 per wall; (c) keep 457mm and add backing plates.
- **Recommendation:** (a). The new brackets touch nothing nearby. The longest span grows from 457 to 556mm, so the grating must be load-checked first; the widened deck's panels would be recut.
- **Now:** **built** everywhere, with a tube seat under each deck end. The near deck is three panels, not four, and still cuts from two stock panels. Grating at the 556mm span: SF 6.5, 2.0mm under 300 lb. The end pairs stand one pitch apart, so each pair shares one 628mm outside plate. Two safety factors under 2: the seats' safety factor on the floor leg is 1.70, and the widened arm's is 1.80 as before.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 51. Walkway bracket bolts: bring the lower pair closer together

- **Problem:** The lower bolts stand ±27mm (standard) and ±32mm (widened) from the center. A 25.4mm sleeve needs them within about ±22mm to sit on a 70mm flat, so the pair misses even on a perfectly placed bracket.
- **Choices:** (a) narrow the pair to ±22mm; (b) shorter sleeves cut to the slope.
- **Recommendation:** (a), once the flat is measured and the bolt loads are rechecked.
- **Now:** **built:** both brackets at ±22mm, every crush sleeve whole on its flat. Bolt loads recheck unchanged.

### 52. Cooler (from 31): turn it 90° against the wall

- **Problem:** The bottom transport stay also runs through today's spot, so sliding the cooler along the wall does not work.
- **Choices:** (a) turned, X1355–1609, Yd 2–510mm: 30mm from the bracket plate, 85mm from the stay; (b) carry it outside the container.
- **Recommendation:** (a). It goes in after the panel is parked and before the bottom stay, as the manual already says. If the brackets move (50), its X shifts to suit.
- **Now:** **built** at X1203–1457, not X1355–1609: the picture's place is taken by the new bracket plate at X1608. Straps run along the wall to the bracket arms either side; its ply base is now 350 × 500mm. **The stay's angle:** you were right to ask. Seen from above it is 89.4° to the pinhole wall, as drawn, and level within 3mm. What the picture left out is the parked panel: the stay meets it 34° off square. The cooler stands 237mm from the stay.

### 53. Other wall bolts that miss a flat: place them after measuring

- **Problem:** With one shared wall position, some wall fasteners outside the walkway fall on a slope or ridge: the stay anchors (X1667, 1757), the panel's wall tab (X90), the cooler box (X955), three of the four shelf-leaf and cleat stations, the shelf's eye bolts, one busbar screw, and outer bolts of the four film-rail wall seats. A crush sleeve needs to be within 22mm of a flat's center.
- **Choices:** (a) measure the container, set the constant, then move each one to the nearest flat or give it a sleeve cut for the ridge; (b) move them now against the placeholder.
- **Recommendation:** (a). The placeholder may be wrong by up to half a pitch, so moving them now could be wasted work. The stay anchors come first: they hold the panel on the road.
- **Now:** drawn as designed; the bolts move at checkpoint 2, once the container is measured.
- **Measuring:** on nominal sizes until [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery), so nothing waits for it.

### 54. Film plane corner screws (J5): how to clear the 1.0mm tips, now that M6×8 is too short

- **Problem:** M6×8 leaves about one full thread in the press nut, so decision 22 cannot be used. The M6×10 tips stand 1.0mm past the frame and press on the backing board.
- **Choices:** (a) drill 16 holes, Ø8mm, in the backing board at the screw tips; (b) grind 1mm off each M6×10; (c) sink the heads 1mm less, which leaves them 0.5mm proud of the plate.
- **Recommendation:** (a): it keeps the screws and their full grip. The holes are 25mm in from the frame's edge, behind the magnet strip, so the strip covers them and the muslin never meets them.
- **Now:** 16 blind holes in the board's back, Ø8mm × 2mm deep: 1mm of clearance past each tip, and 1mm of board left whole on the image side, so no light passes and nothing shows. They sit behind the magnet strip. Drawn on Sheet F8, View D, and in the 3D models.

### 55. Hinged panel: close the 15mm slot under the leaf's top rail

- **Problem:** The corner-bay top beams and the drum cage stop at Z2234; the top rail starts at Z2249. Nothing covers the 15mm between them, from one side stile to the other (2,007mm). The corner skins stop lower, at Z2190. In the two corner bays daylight passes straight through; in the center it passes behind the top rail and over the inside skin.
- **Choices:** (a) a 1/8in HDPE strip on the outside face, from skin offcuts, riveted to the top rail and the corner beams and sealed along the roof cap; (b) EPDM foam pressed into the slot; (c) raise the beams and cage to meet the rail.
- **Recommendation:** (a): no steel changes, and it uses rivets and sealant already on the list. It has to stay under the top seal (Z2262).
- **Now:** a strip in three pieces, joined over the two center jambs, 35 rivets (13 of the 500 on the list are left over) and a black silicone bead. The holes are slots, except the middle one, so the plastic can grow in the heat. It clears the header plate by 11mm shut and passes the full swing check. Drawn on hinged-panel Sheets 3 and 6 and in the 3D models.

### 56. Cargo doors (from 37): how far back should they fold

- **Problem:** Both doors must fold right back to the container wall. The near door then reaches X1,057, and the cooler's duct comes through the wall at X1,000. Wall-bolt heads also stand up to 15mm out on the near wall and 25mm on the far wall, into the 10mm gap drawn behind each door.
- **Cooler opening:** outside position agreed: X1,330, 168mm past the door's edge. The light trap inside is the open question.
- **Does the power panel have to move?** Only if the light-trap box keeps its present simple shape. That box then fills X1,185–1,475 at the panel's height, and the panel must move at least 238mm. A reshaped box (A or C) lets the panel stay.
- **A. Box stays, foot under the panel.** The box grows 160mm at the bottom and gains a foot 300 × 390 × 100mm deep. Nothing else inside moves. One extra air turn, an estimated 20Pa more resistance, and a more complicated box to make light-tight. The flex runs sideways to the cooler.
- **B. Box and panel both move toward the pinhole.** The box keeps its shape, height and air path, and moves 330mm with its opening. The panel moves 278mm, one corrugation of the wall, so its cutout meets the wall as it does now. That leaves 53mm between box and panel cover. One pull switch moves 135mm toward the doors. The panel's cables to the backboard get 278mm shorter, the solar and cooler cords come out 278mm further along, and the cooler stands 330mm further along, straight under its duct.
- **C. Shorter box under the panel, panel stays.** Today's box is 650mm tall over its flanges; only 465mm is free between the shelf's chain and the panel. A shorter box fits, but its air outlet is 32mm under the panel, only 250mm is left above half of the chemistry shelf, and one pull switch and the panel's AC cable also move.
- **Dropped:** swapping box and panel puts the panel behind the folded door. Stacking the box above the panel puts it in the swinging panel's path. Putting the box beyond the panel hits the transport-stay plate and sits over the batteries.
- **Checked for B on the model:** the panel clears the transport-stay plate by 32mm, and box, panel and switch clear the swinging panel by more than 25mm (today's box: 15mm). Nothing goes deeper into the room than now. Outside, the cooler and flex stay 459mm clear of the pinhole's view, and the panel ends 421mm from the pinhole's front board (699mm now).
- **Recommendation:** B. It keeps the simple box and the present airflow, and nothing is built yet, so moving the panel costs only drawing changes: the wall-opening, electrical, ventilation, floor-plan and wall-elevation sheets, and both 3D models.
- **Flush bolts, checked:** an M12 countersunk head is 7.44mm deep and 24.8mm across ([Würth, ISO 10642](https://eshop.wuerth.de/Countersunk-head-screw-with-hexagon-socket-ISO-10642-A2-070-stainless-steel-plain-SCR-CS-ISO10642-A2-070-HS8-M12X30/010012%2030.sku/en/US/EUR)), held with an 8mm hex key while the nut is tightened inside. M12×70 suits every group.
  - Near wall, 12 bolts (4 light-trap box tabs, 8 film-rail saddles): fits as agreed. 1.25mm of the 5/16in plate is left behind the head, and the crush sleeve backs it.
  - Walkway brackets, 13 bolts (7 near, 6 far): their outside plates are 1/4in (6.35mm), thinner than the head. **Proposed:** make these two plates 5/16in.
  - Film-rail flanges, far wall, 8 bolts: a nut inside runs 4mm into the pivot post's roof bracket. **Proposed:** keep the hex heads inside and screw the bolts into a 1/2in outside plate tapped M12. M12×55 bolts end about 2mm below its outer face, and it stands 5mm clear of the door as drawn.
  - Rain: polyurethane sealant in each countersink and on the threads of the tapped holes, wiped flush.
  - Bracket strength does not change: the arms set the 1.80 and 1.70 margins, not the wall bolts or the outside plates.
- **Other choice:** leave the heads and let the doors stand about 3° off the wall (about 55mm at the free edge). They would not reach their fixing.
- **Hold-back fixing:** nothing in the project's reports or spec sheets describes it, so it isn't drawn. Measure it, and the real gap behind the doors, on the container.
- **Countersunk bolt:** McMaster [91263A945](https://www.mcmaster.com/91263A945/), M12 × 70mm, zinc-plated alloy steel, 8mm hex, $10.60 per pack of 5 (checked 2026-12-25). The head is Ø24.00 × 6.5mm deep, so a 5/16in plate keeps 1.4mm behind it; a 1/4in plate is still too thin. 25 are needed: 5 packs, $53.00, no spares.
- **Bolt strength:** class 10.9, read from the McMaster product page (2026-12-25); the PDF drawing does not state it. The 90 N·m wall-bolt torque stands: it puts about 37.5kN in the bolt, and a published table for this reduced-strength countersunk type gives about 97 N·m and 44kN for M12 class 10.9 ([Engineers Edge, ISO 10642](https://engineersedge.com/hardware/countersunk_screws_torque_table_13477.htm)). A class 8 M12 nut is proof-loaded to 74.2kN ([Engineering ToolBox](https://www.engineeringtoolbox.com/metric-nut-proof-load-d_2029.html)); the drawing of nut 90591A181 gives no class. The bolt head is held with an 8mm hex key while the nut is tightened.
- **Film-rail flanges, decided:** threaded plate, as in the 3D picture. 8 bolts M12×55, McMaster [91280A727](https://www.mcmaster.com/91280A727/), class 8.8, fully threaded, $13.90 per pack of 10 (checked 2026-12-25). Its drawing does not state the finish; the other 91280A parts are listed as zinc, so confirm zinc when ordering.
- **Tightening them:** 60 N·m with Loctite 243, not 90. At 90 N·m the A36 plate's threads would be within about 5% of yield; at 60 they keep a factor of 1.6, and the clamp is still more than 30 times the working load.
- **Spares:** none for the 25 countersunk bolts, as decided; 2 for the M12×55.
- **Now:** built. B for the light trap and panel, doors right back, flush bolts, 5/16in outside plates on the two walkway bracket stations behind the doors, threaded plates on the far film rails. Checkpoint 2 measures the gap behind both folded doors, the hold-back fixing and the stay plate before any of these plates are cut.

### 57. Electrical backboard to the wall

- **Problem:** The model has the 18mm board inside the wall: its back is at Yd −18, but the wall's inner flats are at Yd 0. It also has no fixing.
- **Choices:** (a) as proposed; (b) keep the board where it is and cut it into strips between the flats.
- **Recommendation:** (a). Move the board onto the flats, with everything on it 18mm further into the room, and hold it on 8 M6×30 weld studs (4 on each of the 2 flats behind it), each with an Ø18 washer and a nyloc nut. No hole goes through the wall. The board is drilled after the flats are measured. On the current model the move clears everything except three small things, which I would change with it: the lip's notch for the BV-05 handle (1.3mm deeper), the cable riser's bottom end, and the board's notch over a walkway plate.
- **Load:** About 50kg with both packs. At 0.8g along the wall that is 49N per stud, plus about 60N of pull. I assumed only 1,000N per stud on the 1.6mm sheet; pull-test one on scrap first.
- **To buy:** M6×30 weld studs, one 100-pack for 57 and 69 (est. $20–35). The stud-welder rental is already listed.
- **Now:** built as proposed: the board on the inner flats, 8 weld studs, everything on it 18mm further into the room. Positions are on electrical Sheet 5.

### 58. Side lips to the backboard

- **Problem:** Nothing holds the two side lips to the board.
- **Choices:** (a) as proposed; (b) angle brackets inside the corners.
- **Recommendation:** (a). #8 × 2in flat-head wood screws (`wood-screw-8x2`) from the back of the board, heads flush, 192mm apart, 16 in all, on a glue line. They go in before the board is hung.
- **Load:** About 20kg on the left lip at 0.8g: 20N per screw against about 370N in plywood edge.
- **To buy:** None: 22 of the 100-pack used.
- **Now:** built as proposed, 8 screws per lip at 186mm.

### 59. Fascia and MPPT cross-member to the lips

- **Problem:** Both sit in 9mm grooves in the lips with nothing to hold them. The fascia has to come off to reach the wiring.
- **Choices:** (a) as proposed; (b) screws through the lips' outside faces, but only 32mm is free beside the shelf.
- **Recommendation:** (a). 8 clips cut from 1×1×3/16in angle, 50mm long and tapped M6, each on the lip's inside face with 2 #14 × 3/4in screws (`pclip-screws`). M6×25 pan-head screws (`panel-machine-screws`) go through the fascia and cross-member from the front, 4 each.
- **Load:** A 200N pull on a switch handle is 50N per screw.
- **To buy:** None: 0.2m of 1×1×3/16in angle from the listed 60in stick (`bracket-angle-stock`) and 4 more screws from the `wood-screw-8x2` pack.
- **Now, cross-member:** on four clips behind it, #14 × 3/4in screws straight into the plywood, nothing tapped.
- **Now, fascia:** screwed straight to the lips, no brackets, and nothing hidden behind it. The far lip's front edge is cut back 18mm and the fascia laps it: 2 #8 × 2in screws from the room. The splash wall beside the shelf can't be lapped, because it runs 125mm further into the room than the fascia; there the fascia butts against it, and 2 of the same screws go through the wall into the fascia's edge. They sit under the shelf, where a driver reaches them with the shelf up.
- **Strength:** 32.8mm of each screw is in the second board. Pulled straight out of a plywood edge that takes about 2,200N ([Wood Handbook, eq. 8-10a](https://research.fs.usda.gov/download/treesearch/37424.pdf), three quarters of it for end grain, density 0.45 assumed) against 50N. The screws are mid-ply, 9mm from each face, over twice their thickness: drill Ø3mm pilots.
- **Taking the fascia off, fully wired:** no screw head touches a switch or a cable. Make the panel dead first: the full steps, with the meter checks, are in [Electrical Report §7.7](electrical-report.md#panel-dead). The main feed is one straight 160mm piece and holds the fascia, so it is unbolted at the (+) busbar; the fascia then comes about 90mm forward on its other cables, far enough to undo them.

### 60. Battery shelf

- **Problem:** The shelf for the optional second pack touches the lip and the backboard but is not fixed to either.
- **Choices:** (a) as proposed; (b) a plywood leg under the free corner, in the cable gap.
- **Recommendation:** (a). 1×1×3/16in angle under the left edge (200mm) and the back edge (100mm), with 10 #14 × 3/4in screws: 5 up into the shelf, 3 into the lip, 2 into the backboard.
- **Load:** 9.7kg at a 2g bump is 190N, or 38N per screw. The load sits right on the line between the two supports' ends, so the upward screws also stop the free corner dipping.
- **To buy:** None: 0.3m from the same stick as 59.
- **Now:** built as proposed: two angles, 10 #14 screws.

### 61. Battery packs

- **Problem:** Nothing stops a pack sliding out in transport.
- **Choices:** (a) as proposed; (b) the Renogy tray and strap, but its size isn't published in our manual.
- **Recommendation:** (a). One 1in cam-buckle strap round each pack at mid-height, through 2 slots in the backboard. It lies in 2mm grooves in the lip and in the board's back, so the packs stay where they are. The maker allows other mounting methods besides its own tray.
- **Load:** 9.7kg at 0.8g is 76N per strap. Check the strap's rating on its label.
- **To buy:** one more Husky 4-pack (`solar-stow-straps`, $10.98): the solar panels use all four of the listed ones.
- **Now:** built. Slots X1833–1838 and X1971–1976, 28mm tall, at Z266.5 and Z547.5; the buckles sit on the pack fronts. Electrical Sheet 5 (old and new), plywood cut sheet E, parts, costs and the operating manual follow.

### 62. Inverter

- **Problem:** No screws are listed for its four feet.
- **Choices:** (a) as proposed; (b) M4 bolts and tee-nuts, a new part.
- **Recommendation:** (a). 4 #6 × 5/8in rounded-head screws (`panel-apron-latch-screws`) with M5 washers, through the 5mm slots on 166 × 166mm centers. The tips stop inside the board.
- **Load:** I assumed 3kg: at 0.8g that is 6N per screw.
- **To buy:** None.
- **Now:** built, on both Sheet 5s, in the 3D model, parts and costs.

### 63. Battery contactor

- **Problem:** It is drawn 15mm off the board with nothing behind it.
- **Choices:** (a) as proposed; (b) flat on the board, which moves its cable run.
- **Recommendation:** (a). An 18mm plywood block behind it, held by 4 #8 × 1-1/4in screws from the back of the board. The contactor bolts to the block with 4 M6×25 pan-head screws into M6 tee-nuts (`tnut-m6`) set in the block's back. It ends up 3mm further out than drawn.
- **Load:** The stiff 2/0 cables decide this one, not the weight, so it gets M6 bolts rather than wood screws. The drawing doesn't give the foot's hole size or thickness: check that M6 fits on delivery.
- **To buy:** None.
- **Now:** built, with the 120V cable moved clear.

### 64. Solar controller (MPPT)

- **Problem:** No screws are listed for it.
- **Choices:** (a) as proposed; (b) M5 bolts and tee-nuts.
- **Recommendation:** (a). 4 #6 × 5/8in rounded-head screws with M5 washers. The datasheet doesn't show the holes, so mark them from the unit.
- **Load:** 1.3kg: under 5N per screw.
- **To buy:** None.
- **Now:** built. The hole positions drawn are a placeholder until the unit is here.

### 65. Four battery switches (pumps, inverter, PV, main)

- **Changed since your answer:** #10 screws instead of #8, checked against the switch's data sheet as you asked.
- **Problem:** They are drawn 46mm proud. That matches Blue Sea's front-panel mounting, which needs a Ø67 hole, but the fascia only has small cable holes.
- **Your point about the screws:** the data sheet puts them in the switch's own corners, on 55.25mm centers, just outside the round hole. My earlier section was cut straight through the middle, where there are no screws. The new picture is cut corner to corner.
- **Choices:** (a) as proposed; (b) on the surface: no big holes, but the switches stand 64mm proud.
- **Recommendation:** (a). Cut a Ø67 hole for each switch and fix it with 4 #10 screws, 16 in all. Drill pilot holes: only 3mm of wood is left between each screw and the round hole.
- **To buy:** 16 of #10 × 1in Phillips pan-head (rounded-head) wood screws, zinc, head no wider than 9.5mm. None in the list is a #10 wood screw. McMaster's [No. 10 wood screws](https://www.mcmaster.com/products/wood-screws/screw-size~no-10/) page has the size; I can't read part numbers there, so please send the one you pick.
- **Measure first:** the data sheet does not give the thickness of the switch's front flange at the screw hole. Scaled from its drawing it is about 12mm, which makes 1in right: 13mm of the screw goes into the 18mm fascia. If you measure under 8mm, use 3/4in; over 14mm, use 1-1/4in. Check too that the hole is flat and not countersunk.
- **Load:** Hand loads only.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/65-battery-switch-screws.png`
- **Now:** built. The 16 screws and the flange thickness are still to come from you and the switch.

### 66. Fuse box (IP65)

- **Problem:** It hangs 12mm off the board. The parts list already has its four M6 screws and tee-nuts, but they are too short to reach across that gap.
- **Choices:** (a) as proposed; (b) keep the 12mm gap with a plywood packer and longer screws.
- **Recommendation:** (a). Bring it back to 4.8mm off the board: 3 Ø18 washers (`filter-washer`) behind each corner, with the listed M6×25 screws and tee-nuts. The washers keep the screw tips inside the board. Seal the four holes in the box.
- **Load:** Light: a few newtons per screw.
- **To buy:** None: 12 washers from the 100-pack.
- **Now:** built, in the place 94 gives it.

### 67. Upper spine to the rear panel

- **Problem:** The board only butts against the panel. The lower spine has cleats; this one has none.
- **Choices:** (a) as proposed; (b) steel angle brackets.
- **Recommendation:** (a). 3 cleats like the lower spine's (35 × 18 × 100mm, at Z1,530, 1,750 and 1,990). Each takes 2 #8 × 2in screws through the rear panel and 2 #8 × 1-1/4in through the spine.
- **Load:** About 11kg with full pipes (estimate). A 0.5g sideways load puts about 125N on each panel screw, against about 370N.
- **To buy:** None: plywood offcuts.
- **Now:** built. 3 cleats at Z1,530, 1,750 and 1,990 (moved from the proposal's heights). The two pairs of screws crossed at the same height as first drawn; they are now 25mm apart in Z. Checked against every part in the model: nothing touches, and the closest pipe is 3mm from a screw.

### 68. Lower and mouth spine cleats

- **Problem:** The 3 cleats are drawn with no screws.
- **Choices:** (a) as proposed; (b) glue as well, but the boards then can't be taken apart.
- **Recommendation:** (a). The same as 67: 2 #8 × 2in through the rear panel and 2 #8 × 1-1/4in through the spine, for each cleat.
- **Load:** Lower spine, about 12kg (estimate): about 170N per panel screw, against about 370N.
- **To buy:** None. With 58 and 67, 34 of the 100 #8 × 2in screws are used.
- **Now:** built the same way: screws staggered in Z, no part touched.

### 69. Filter board to the wall

- **Problem:** The board sits hard on the wall's flats but nothing holds it there.
- **Choices:** (a) as proposed; (b) M12 bolts through the wall, each with a sleeve and sealant.
- **Recommendation:** (a). 18 M6×30 weld studs, 3 on each of the 6 flats, with Ø18 washers and nyloc nuts, as in 57. The rows are at Z350, 1150 and 2200, clear of the pipes and housings on the current model. Drilled after the flats are measured.
- **Load:** About 105kg with full filters and the three stowed solar panels (estimate): 46N per stud at 0.8g, plus about 40N of pull.
- **To buy:** The same stud pack as 57 (26 of 100 used).
- **Now:** built, 18 studs. Drill the board after the flats are measured.

### 70. Power-panel cover hood

- **Question:** does it need welding, or can it be bolted through? It can be bolted through, and that is the better choice.
- **Recommendation:** bolted. Four M6 threaded rods, 115mm long, through Ø6.6 holes in the corners of the 3mm face plate. Outside: a closed cap nut on a bonded sealing washer. Inside: a washer and a threadlocked nut, so each rod stays put. The hood slides over the rods and is held by the washers and nyloc nuts already listed.
- **Rain and light:** the sealing washer closes each hole and the cap nut closes the thread. The holes sit inside the recessed pan and behind the hood.
- **Access:** both sides once, at assembly. After that the hood comes off from inside with four nuts.
- **Welded version:** no holes, but it needs a welder on a 3mm plate next to the cutouts, and a broken stud is a repair job.
- **To buy:** M6 threaded rod 0.5m (est. $3–6), 4 M6 cap nuts and 4 bonded sealing washers (est. $10–20 in small packs).
- **Now:** built. The nut on the inside of the plate is a nyloc from the listed pack, so no threadlocker or extra nut is needed.

### 71. Shelf wall plates: welds

- **Problem:** The plates are called up as welded, with no size or length.
- **Choices:** (a) as proposed; (b) weld all round, with more risk of burning through or warping the sheet.
- **Recommendation:** (a). 3mm fillets, top and bottom: 40mm long where the hinge plate crosses each flat (at least 2 flats), and 50mm long on each chain plate. The chain plates move onto flats after measuring (53).
- **Load:** 91N per chain with 25kg on the shelf. Even one 40mm weld on the 1.6mm sheet carries thousands of newtons.
- **To buy:** None.
- **Now:** built: the welds are on both sets of sheets (Shelf Sheet 5), with their sizes and places. The hinge plate's two wall flats are drawn at X1,330mm and X1,608mm; measure them on the container.

### 72. Fan duct to its wall flange, both fans

- **Problem:** The duct touches its 5mm flange with nothing joining them.
- **Choices:** (a) as proposed; (b) blind rivets, but their tails would hold the flange off the wall.
- **Recommendation:** (a). Turn the duct's wall end out 12mm, cut away at the corners and at Fan B's two M8 bolts. Fix it with 8 M4×8 pan-head screws per fan (`fan-screw-m4x8`, as on the fans) into threads tapped in the 5mm flange, and a sealant bead to keep light out. Three M4 washers under each head keep the tips inside the flange, which lies flat on the wall.
- **Load:** About 2.5kg of fan and plate on the end of a 300mm duct (estimate): about 40N per screw at a 2g bump.
- **To buy:** None: 24 of the 100 screws used, and 48 of the M4 washers (`cd-stud-washer-m4`).
- **Now:** built, with your point about the plate below the lip checked. The screw goes through the lip and is threaded into the 3/16in (4.76mm) aluminum plate underneath, 4mm deep with four washers under the head; the tip can't reach the wall. That plate is what the wall or the ply band holds: 4 drilling screws on Fan A, 2 M8 bolts on Fan B. A nut behind the plate was compared and dropped: it is 3.2mm thick, so it would hold the plate off the wall, and it can't be reached once the plate is up. Screw each duct to its plate on the bench, then fit the plate. Both plates are now in the parts list (`fan-wall-plate`, two 12 × 12in pieces of the adapter plates' stock, $15–25 each estimated).

### 73. Hinged panel: inside center skin

- **Problem:** The outside skin has its rivets; the inside one has none.
- **Choices:** (a) as proposed; (b) screws, if you want the skin to come off.
- **Recommendation:** (a). 42 of the same rivets, 17 down each side post and 8 along the top rail, about 120mm apart, with the same DP8010 bead behind the edges. The grip is 6.2mm, close to the rivet's 6.35mm limit, as on the outside skin.
- **Load:** About 5kg of skin: the spacing is for the light seal, not strength.
- **To buy:** One more 100-pack of 97525A425 ($13.83): only 13 are spare now.
- **Now:** built, with one change. The leaf's top rail is only 25mm deep, so it stands 25mm behind this skin and no rivet can reach it. The top 8 go into the drum cage's back rail instead, 66mm lower, 0.8mm behind the skin: press the skin to the rail as they set. The side columns start 58mm from the bottom edge, so they miss the pull handle's feet. The bead runs up both jambs and across the two back posts and the rail between them, in one unbroken line behind the rivets; that line is the seal, and the 91mm of skin above it seals nothing. The top edge passes nothing in the swing: the nearest fixed part is the door header, 60mm behind it when closed. The rivets are drawn set. Grip 6.2mm, inside the 6.35mm limit. One more 100-pack bought ($13.83): 529 of 600 used.

### 74. E-stop link and the two solar cables above the power panel

- **Changed for 94:** the E-stop link now comes up on the right of the fuse box, so it no longer crosses above the board or needs a hole in the hood. Solar − is as before.
- **Problem:** The three cables run one in front of the other at the same height, so a clip block reaching the wall for one cuts through the cable behind it. Three cable-and-block overlaps, and two where a cable runs through another's clip.
- **Since when:** before the power panel moved. The cables were already stacked; the blocks came with the clips on 2026-12-22.
- **Choices:** (a) as proposed; (b) one long block shared by all three cables at one depth: the space under the 120V outlet is too low for three clips.
- **Recommendation:** (a). Solar − drops out of the hood's open bottom and runs along the wall at height 1,770mm. The E-stop link comes up beside the solar charger, passes in front of solar −, and goes in at the hood's open bottom to the E-stop at height 1,860mm. Solar + stays. The hood's side then needs one hole instead of three.
- **Checked:** the new routes, their clip blocks and 94's 120V line, against every part there. Nothing touches; the tightest gap is 4mm, to the 120V line.
- **If you say no to 94:** the earlier version stands, with the link crossing above the board at 1,860mm.
- **To buy:** None expected.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/74-estop-solar-cables.png`
- **Now:** built. The hood's side has one hole, for solar +.

### 75. Fan A's cable at the electrical backboard

- **Changed:** 94 does not touch this cable, but the recheck showed my first proposal was wrong. It said the cable joins the riser trunk at the board's top; it is drawn 146mm to the left of it.
- **Problem:** In the build-order model the cable comes down flat on the wall, runs 12mm into the backboard's top edge, and passes through the block of a solar + clip at height 1,908mm.
- **Real or drawing:** Drawing. The electrical model has the same cable (circuit A) coming down inside the riser with the other ceiling cables.
- **Choices:** (a) as proposed; (b) keep a second route on the wall, stopped 10mm above the board, and move the clip 90mm.
- **Recommendation:** (a). The cable goes down inside the riser and no clip moves. In step 1.5 it is run to the ceiling trunk above the riser and left coiled there, with about 1.5m spare. It goes down in phase 4, when the board and riser are up. Step 1.5 of the construction report gets that wording.
- **To buy:** None.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/75-fan-a-cable.png`
- **Now:** built, and step 1.5 and 4.3 of the construction report say it.

### 76. Walkway arm back plates against the lower totes

- **Problem:** The two back plates (65mm wide) are wider than the frame post they sit on (50.8mm). They stand 7mm past it, into the space of the Brown and Waste pallets.
- **Real or drawing:** real, if the totes stand where they are drawn, touching the posts. In the drawings since 2026-12-19 or earlier.
- **Choices:** (a) as proposed; (b) set the totes 10mm nearer the walls, which moves their pipes; (c) leave it and place the totes by eye.
- **Recommendation:** (a). The plate only presses on the 50.8mm post, so the extra width carries nothing. The front plate keeps its width for its weld; the totes slide past it 7mm further from the post.
- **Tote size matters:** at 1,000mm wide a tote has 46mm to spare against the wall, but only 13mm at the walkway corner plate's bolt tails. A 1,016mm tote (40in pallet) would not fit past them. Checkpoint 3 measures the pallet's height but not its width and length: both should be added.
- **To buy:** None.
- **Now:** built. The plates are 50.8 × 155.6mm (2in flat bar). A tote may now be up to 1,013mm wide; checkpoint 3 has rows for the pallet's length and width.

### 77. Upper near support board: lower brackets

- **Problem:** The two lower angle brackets pass behind the board and 5mm into the Blue #1 pallet.
- **Real or drawing:** real, for the same reason as 76. In the drawings since August 2026. The far board had the same fault, and its brackets were raised.
- **Choices:** (a) as proposed; (b) raise them 78mm like the far ones: the front one would land behind the BV-02 window with no board to bolt to.
- **Recommendation:** (a). Move the pair from height 1,275mm to 1,450mm, above the pallet and the window. The tote's cage bars, which are only partly drawn, end 2.5mm inside the pallet's edge: keep the upper totes 5mm off the posts so all four brackets clear them.
- **To buy:** None.
- **Now:** built: the pair is at height 1,450mm.

### 78. Slot strip at the transport eye

- **Problem:** The strip's lower edge laps 4mm over the eye welded to the bay beam, so it can't lie flat.
- **Since when:** decision 55. The panel swing still clears at this point (0 hits): the strip and the eye move together.
- **Choices:** (a) as proposed; (b) a narrower strip on that side, which leaves too little to rivet to the beam.
- **Recommendation:** (a). A 62 × 8mm notch in the strip's lower edge, with one rivet moved 10mm. The notch stays over the beam, 17mm below the slot, so no light gets in.
- **To buy:** None.
- **Now:** built, on both Sheet 6s, in the 3D model and in the report.

### 79. Blue supply pipe at the tray rim

- **Problem:** The pipe runs along the wall, 0.3mm off the tray's near rim. Its five clips reach 3mm past the rim's outside face, so they can't close.
- **Since when:** by October 2026.
- **Choices:** (a) as proposed; (b) lower the clips' reach with a thinner clip: the pipe would still touch the rim.
- **Recommendation:** (a). The pipe and its clip blocks move 5mm toward the wall, which leaves 2mm between clip and rim and 5mm between pipe and rim. The riser to
  BV-05 moves with it, and so does its opening in the walkway grating. The straight run clears every bracket.
- **To buy:** None.
- **Now:** built. The TAP-01 riser and the riser to BV-05 moved with the pipe, and so did their two openings in the near walkway.

### 80. Neighboring pipe clips: blocks and screws

- **Problem:** Two things, where pipes run 34 or 40mm apart. Each clip has its own 50mm-wide plywood block, and in eight places the two blocks overlap by 16 or 10mm.
  All clip tabs also point the same way, so in ten places the left clip's screw sits behind the next pipe or its clip and can't be driven or taken out.
- **Where:** Filter skid, three pairs (X4,380–4,464mm): blocks and screws. Valve station in the corridor, five pairs: all five blocks, and four of the screws (the fifth
  pair's clips are at different heights). Lower far pump board, three pairs (X4,866 and 4,900mm): screws only.
- **Since when:** 2026-12-19 or earlier.
- **Choices:** (a) as proposed; (b) fit the left clip first and the second pipe after it, which means taking a pipe out to reach a screw.
- **Recommendation:** (a). Turn the left clip round so both tabs point outward, and put one block under the pair: 93mm wide on the skid, 99mm in the corridor. It fits at
  all eight, with a straight run for the screwdriver at every screw. At the IBC-1 pair the block starts flush with the board's edge, against the bracket. The nearest other
  block is 10mm away. On the pump board the left clips only turn round; they have no block.
- **To buy:** None; the blocks are plywood offcuts.
- **Now:** built, 8 shared blocks. They are dashed on support detail Sheet 3 and listed on the plywood cut sheet. How a block is held to its board: decision 98.

### 81. P-03 and P-05 switch cable clips

- **Problem:** The two cables run 12mm apart and their clips are 16mm wide, at the same height (1,780mm).
- **Since when:** 2026-12-19 or earlier.
- **Choices:** (a) as proposed; (b) one clip round both cables, a size not in the parts list.
- **Recommendation:** (a). The P-03 clip moves up to 1,800mm. Nothing is in the way there.
- **To buy:** None.
- **Now:** built.

### 82. Light round the drum housing

- **Problem:** The light trap was tested as one solid model with the drum in 8 positions, following every open path from the bay's mouth into the container. Four gaps are open in all of them:
    - **A.** Under each center-zone jamb, 48 × 87mm (Z130–217): the pull-out strip stops at the jamb and the cage starts 51mm further on.
    - **B.** Under each of the drum's two side seals, 30 × 13mm: the seal stands on the cage rail, but the axle beam beside it is 13mm lower.
    - **C.** At both ends of the 4 drum brushes, 5mm: the brush stops before it meets the foam ring.
    - **D.** Up inside the cage's two back posts, which are open at both ends, into the space behind the inside skin's top edge and over it. The jambs are open tubes too.
- **Since when:** before this branch; found while checking decision 73's top edge.
- **Choices:** (a) as proposed; (b) A as a loose plywood filler under each jamb, one more part to take out for transport.
- **Recommendation:** (a). A: run both jambs down 77mm to Z140, level with the cage posts, and make the base brush and its holder 51mm longer at each end (1,064mm). The longer jambs clear everything in the swing by 25mm, as the near back post does today. B: a foam block in each corner. C: slit the foam ring 1-1/4in wide instead of 1in. D: weld a 1/8in cap on the bottom of both posts and both jambs.
- **Checked:** with all four closed the container is dark in all 8 positions; with any one left open it is not. Gaps up to 3mm were taken as closed by their sealant beads, and the corner zones past the jambs were not part of this test.
- **To buy:** none expected. The foam rolls, brush (7 ft) and holder (4 ft) are long enough; the caps come from offcuts. The extra 77mm on each jamb comes out of the 335mm and 357mm offcuts on tube sticks 3 and 4.
- **Now:** built. The brush tips press 2mm into the caps on the jamb and post feet. The light test on the finished parts finds the container dark in all 8 drum positions.

### 83. Light round the edge of the hinged panel

- **Problem:** The same light test, run on the panel's edges, found three more paths. Each lets light in on its own.
    - **A.** Beside the panel, both sides: the fixed boxes and the ends of the apron stand flat against a folded wall. With the folds where we expect them,
      the wall is up to 28mm away there, from the floor to the top of the box.
    - **B.** Under the near end of the apron base, 190 × 8mm: the base stands on the 8mm floor plate, which starts 190mm from the wall. At the far end it is 5 × 8mm.
    - **C.** In the top seal at the near swing cut, 6 × 38mm: the seal on the fixed box and the one on the leaf stop 6mm apart.
- **Since when:** before this branch; found by the wider light test.
- **Choices:** (a) as proposed; (b) for A, steel strips cut to the folds and welded, as in decision 2: permanent, but more fitting work.
- **Recommendation:** (a). A: one 1-1/2in foam strip stood on edge in each fold, floor to top of the box, cut to the measured depth and bedded in black sealant.
  B: 190mm of 5/16 × 1in bar in the gap, bedded in sealant; sealant alone at the far end. C: make the fixed box's top strip 8mm longer, so it presses against the leaf's strip.
- **To buy:** one more roll of the panel's foam strip (`panel-epdm-gasket`, $58.33): A needs 4.6m and 2.5m is spare. Where the folds fall is only known
  on the real container, so order it after [checkpoint 2](build-checkpoints.md#3-checkpoint-2-after-delivery). The bar comes from the offcut of `ibcf-bar-cleat-leg`.
- **Checked:** with these and decision 82's closed, the door end is dark in all 8 drum positions.
- **Now:** built at the nominal folds: one strip each side at X14–33mm, up to 24mm deep. The strips run on to the corner casting (Z2,296mm), 6mm past the top of the box: stopped at the box, the light test still found a slit. They are on Sheet 19 marked "confirm after measuring". Checkpoint 2 has a line to trace the folds; order the fifth roll after that.

### 84. The cooler outlet's cover on the outside power panel

- **Problem:** The outlet's cover (`cooler-ac-cover`) is drawn 58 × 72mm over a hole 46 × 84mm, so light shows above and below it. The real cover is about
  137 × 142mm and 78mm deep, for an outlet lying on its side ([dealer listing](https://www.stoneway.com/LEVITON-WIRING-DEVICES-5981-UCL-Leviton-5981-UCL-Extra-Duty-Raintight-1-Gang-While-In-Use-Weather-Resistant-Cover-5-380-Inch-Width-x-5-560-Inch-Height-Horizontal-Mount-Polycarbonate-Clear/p2415816)).
  At that size it closes the hole, but it runs into the shore inlet's cover and stands about 31mm out past the wall. The panel is meant to have nothing past the wall in transport.
- **Since when:** before this branch; found by the wider light test.
- **Choices:** (a) re-space the face plate, and take the cover off for travel with a gasketed blank plate in its place; (b) re-space it and set the whole panel 36mm deeper
  into the room, so the cover stays on; the hood and its cables move too.
- **Recommendation:** (a). The inlet goes up 33mm. The outlet turns on its side and goes 19mm right and 8mm up. The hood stays where it is.
- **To buy:** nothing new for the cover. The blank plate comes from sheet offcuts and the foam. Get Leviton's drawing of the cover before the plate is cut.
- **Not checked yet:** the wiring behind the moved outlet and inlet; I check it when this is built.
- **Now:** built. The opening for the outlet is 70 × 43mm, not the 84 × 46mm in the picture: the outlet's own two screws sit 83mm apart, so they would have fallen into the larger hole. They are tapped into the plate, and the outlet sits on a rubber gasket. The inlet also moves 24mm toward the pinhole, as in the picture, and its cover clears the outlet's cover by 15mm. The light test finds no way in here any more. For travel: cover off, travel plate on, same two screws.

### 85. Welds that touch their neighbors

- **Problem:** The new clash check tests the welds, which the old drawings only name. Six places share space:
  - **A.** The deck edge stands 10mm off the wall and lies on the weld on top of all 16 bracket arms (3mm deep; 4.5mm on the widened ones). The deck would rock. The two transition plates sit on the same weld.
  - **B.** The lower weld of all 16 outside plates is inside the container's bottom rail (assumed size), so it cannot be made.
  - **C.** The near end beam of the right walkway runs 8mm into its wall plate (E73). The far one stops 10mm off the wall.
  - **D.** Both end beams lie on a 19mm piece of the weld on top of the wall shelf.
  - **E.** The far deck's right end seat lies on the weld of a beam miter, 0.8mm proud.
  - **F.** The pump panel's two bottom corners lie on the 3mm welds of the tote frame's back bottom rail.
- **Real or drawing:** A, B, D, E and F are real. C is a drawing error.
- **Choices:** (a) as recommended below; (b) A: set the decks 5mm further from the wall, which moves every deck cut; B: weld the plates to the rail instead, once it is measured.
- **Recommendation:** (a).
  - **A.** A 6mm × 45° bevel under the wall edge of the decks and the transition plates, sealed with resin on the decks.
  - **B.** Start the outside plates 10mm higher, clear of the rail. The lowest bolt keeps 25mm to the edge. Their new heights are in G.
  - **C.** Start the near end beam 10mm off the wall.
  - **D.** Leave that 19mm of weld out.
  - **E.** Grind the miter weld flush there.
  - **F.** Cut 5mm off the panel's two bottom corners.
- **To buy:** none.
- **Checked, B:** taking 10mm off the bottom changes the plate's highest stress by less than 1%, as the bolts that pull are at the top. The lowest bolts keep 25mm (2.1 times their diameter). The welds have 42 times what they need.
- **Checked, D:** the wall shelf's weld, 71mm long instead of 90mm and with the load at the shelf's outer edge, has a safety factor of 9.0 (11.4 with the full weld).
- **New, from the same check (G): the outside plates are too thin.** They had never been checked in bending. With 300 lb on the arm's tip, the upper bolts pull the plate in between two folds of the wall, 206mm apart. The walkway report asks for a safety factor of 2.0 on yield. Today's plates reach 1.1 behind a standard bracket, 0.8 behind a widened one, and 1.2 for the 5/16in plate behind the folded cargo doors.

  | Fix | Standard | Widened | Verdict |
  |---|---|---|---|
  | 5/16in, 203mm high (8in bar) | 1.9 | 1.4 | Too weak |
  | 3/8in, 203mm high | **2.8** | 2.0 | Enough for the standard brackets only |
  | 1/2in, 203mm high | over 4 | **3.9** | Enough. Too thick behind the doors: the flush bolts would be 1.5mm short |
  | 1/4in, any height up to 300mm | 1.5 | 1.4 | Height alone does not do it |
  | 5/16in, 254mm high (10in bar) | 2.2 | 2.2 | Hits the transport stay's plate at X1,608mm |
  | 3/8in, 254mm high | 3.3 | **3.2** | Enough. Also hits the stay's plate at X1,608mm |
  | 1/4in with a 1in bar welded on edge | 2.4 | 2.0 | Stands 32mm out; only 18mm is free behind the doors |

  **I recommend three plates, all from stock flat bar:**
  - **Standard brackets, 7 plates:** 3/8in × 203mm. Safety factor 2.8, and 2.7 for the pair behind the far door.
  - **Widened brackets at X1,608, 2,164, 2,720 and 3,276mm, 4 plates:** 1/2in × 203mm. Safety factor 3.9.
  - **The pair behind the near door, X774 and X1,052mm, 1 plate:** 3/8in × 254mm. Safety factor 3.2.
  - All start 10mm above the floor line, clear of the bottom rail (B).
  - **Weight:** 90kg, against 56kg today: 34kg more.
  - **Cost:** about $400 to $500 for all the steel, $150 to $190 of it for the added weight, at $2.00 to $2.50 a pound ([Online Metals, 3/8 × 8in A36 bar](https://www.onlinemetals.com/buy/hot-roll-steel/0-375-x-8-mild-steel-rectangle-bar-a36-hot-rolled/pid/10068): $25.42 for 1 ft, $405.89 for 20 ft). The parts list carries $144 to $240 for today's plates, which is low at that price.
  - **M12 × 75mm bolts:** same bolts, same count. Behind the 1/2in plates leave out the two shim washers under the head. The bolts then stand 4.2 to 4.5mm past the nut; 3.5mm is the least.
  - **M12 × 70mm flush bolts:** the 25 you sourced still fit, 5.2 to 6.7mm past the nut. The countersink leaves 3.0mm of plate under it, 1.4mm today.
  - **Behind the doors:** the gap to the door drops from 10.1 to 8.5mm. Checkpoint 2 already measures it before the plates are cut.
  - **What the model assumes:** the plate alone carries the pull. The 1.6mm wall sheet helps by 4 to 10%, which is not counted. The plate rests on the flat outer folds, which push but do not pull, and is held by its stitch welds. The bolt holes and countersinks are cut out. Stress is averaged over a patch one plate thickness wide, on A36 steel at 250MPa.
  - **How sure it is:** a finer grid moves the results by 1 to 2%. The distance between the folds matters most. If the folds are 246mm apart instead of 206mm, the three plates still reach 2.2, 3.0 and 2.8. With 3/8in × 203mm behind the widened brackets it would fall to 1.4, which is why I don't recommend that. The folds are measured at checkpoint 2, before cutting.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/85-walkway-welds.png` (A, B and C) and `85-outside-plates.png` in the same folder (G).
- **Now:** built, except C. A, B, D, E and F are as recommended, and the solid check no longer finds any weld in a neighbor.
  - **C does not fit.** Moved 10mm off the wall, the near end beam meets four pipes. It stays as it was; decision 101 has the choices.
  - **G:** the plates are 7 × 3/8 × 8in, 4 × 1/2 × 8in and 1 × 3/8 × 10in flat bar. The check now sits in the walkway report. Modeled on the whole plate as cut, the standard plate comes out at 2.7, not 2.8; the others are as above. With the folds 246mm apart: 2.1, 3.0 and 2.9.
  - **Parts list:** plates $396 to $492. 32 fewer shim washers, so one pack less.

### 86. Upper totes: the cages meet the container's corner castings

- **Problem:** A container has a steel casting in each corner. By its ISO size, the two top ones at the sealed end reach 124mm in from the side wall, 123mm in from the end wall, and down to Z2296. The upper totes' cages stand at Z2333, with their wall-side rear corner under the casting. As drawn, neither upper tote can go in: 37mm too high.
- **Real or drawing:** Real, as far as the drawn sizes go. The old models left the castings out. The castings' height over the floor follows from the assumed roof, and the tote's cage is its maker's outer size, so both need measuring.
- **How a tote gets in:** Empty, lifted in front of the lower tote until it clears that cage and its rubber pads, then moved 1.2m to the end wall and let down. It cannot slide on the pads, so it has to travel a little high. Under the roof there is 55mm for that. Over the last 123mm its corner is under the casting. The way past the front uprights is decision 88. The film plane's right rails, their wall seats and the cable trunk go in after the totes.
- **Choices:** (a) cut the corner off: end the two top rails about 215mm short of the corner, cut the corner post to just under the bottle's top, and clamp a diagonal piece of tube across, 10mm behind the casting; (b) step the corner down 42mm, as first proposed: that leaves only 5mm to lift the tote on the way in, too little; (c) no pads under the totes: gains 13mm of the 37mm, and the restraint loses the pads' friction (safety factor 5.73 down to 2.15); (d) move the totes toward the film or the corridor by 126mm or 80mm: no room; (e) shorter upper totes, which hold less than the 1,800 L of clean water planned.
- **Recommendation:** (a), decided for good once the casting is measured. Only the bottle is then under the casting, 43mm below it, so the tote can travel 20 to 30mm high. Nothing stands on the upper totes. The cut cage loses its stacking rating.
- **Straps:** the four straps and their D-rings stay clear of the cut corner: the nearest strap is 160mm from the diagonal rail, the nearest ring 278mm from the casting.
- **To buy:** none yet; a short piece of 1in tube and clamps if (a) is built.
- **Checked:** cutting the corner does not weaken the cage under the straps. I modeled the cage as a frame of 1in tube with a 1mm wall, uprights 150mm apart and rails 200mm apart, without counting the bottle's support, and pulled each strap with its share of half the tote's weight (2,367 N). The makers do not publish these sizes, so I also tried 0.7in and 0.8in tube, a 1.5mm wall and uprights 120 to 200mm apart. In every case the highest stress in the cage changes by less than 1%, and at the cut corner it stays below what the corner sees today (117MPa in the diagonal, 126MPa in the uncut rail).
- **Also seen, cut or not:** the highest stress is where the straps cross the front top rail, about 475MPa in that model, more than plain steel tube can take. The real cage has the bottle behind it, so this is on the safe side, but the straps should only be pulled snug, with edge protectors on the front rail.
- **Not checked yet:** whether the seller's cages have this shape. That is a measurement when the totes arrive.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/86-tote-corner.png`
- **Now:** built at nominal sizes, marked “confirm after measuring” (Stacking Sheet 4, both versions, and the 3D models). The tube is 1in square, 293mm long. It laps 25mm lower than the picture, under the rail ends instead of between them, because a clamp needs the rails to run past it: the rails end 198mm short of the corner, 20mm past the tube, not 215mm. The clamps are picked once the cage's own rail is measured. Straps snug with edge protectors: in the frame report and the manual. The checkpoint rows stay.

### 87. Hinged panel: its top corners meet the castings at the cargo doors

- **Changed after the light test:** trimming alone lets light in. The recommendation now adds foam under each casting and a bead of sealant.
- **Problem:** The same castings stand at the door end, down to Z2296. The panel's top edge is at Z2300 there, so the pivot-side stile, both fixed boxes, the ply and the seals are 4mm up into them. The door frame's header plate goes up to Z2363 and runs 109mm into each casting. The two end bolts of that plate touch them too.
- **Real or drawing:** Real, as far as the drawn sizes go; the casting's height rests on the assumed roof.
- **Choices:** (a) trim the corners as below; (b) lower the whole panel 10mm: only 5mm is then left over the drum cage.
- **Recommendation:** (a). Notch the header plate's two top corners (114mm long, from Z2290 up). Stop the pivot stile, both fixed boxes, the ply and the seals over them at Z2290. Move the plate's two end bolts 14mm toward the middle. The seal still laps the header plate 28mm there, not 38mm. Then close the 6mm slit this leaves under each casting: 3/8in closed-cell black foam stuck to the casting's underside, 50mm deep and 130mm long, pressed to 6mm by the boxes and the stile; and black sealant up the 5mm gap between the notch and the casting's side.
- **To buy:** a short length of 3/8in closed-cell black foam, 2in wide (300mm used). The sealant is on the parts list.
- **Checked:** the rest of the swing, 0 to 56°, clears the castings, posts, header, rails and wall folds; the closest is 8.9mm, the pivot hub to the bottom left film rail's wall bolts.
- **Checked, light:** a trial on the whole door end, with the trimmed corners in memory only. Trimmed and nothing else: light gets in over the boxes, through the 6mm slit under the casting. Sealant along the notch alone: light still climbs inside the hollow far box, which is open at the bottom, and out at its cut top. Foam alone: light still passes the 5mm gap beside the casting. Foam and sealant together: dark. The trial takes the casting as solid and the foam as pressed tight.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/87-door-corner-castings.png`
- **Now:** built at nominal sizes, marked "confirm after measuring" on Sheets 8 and 19. Each foam pad starts over the header plate's notched edge (X−22mm) and runs back over the box; the light test showed that further in, light passes round its end. The checkpoint row stays. The foam is a new line on the parts list (`door-casting-foam`, no part number yet).

### 88. Totes: the brackets for the front bars close the way in

- **Changed after the load check:** six screws per bracket, not four.
- **Problem:** The build steps stand the tote frame first and then bring the totes in from the film side. The frame's corridor-end brackets are welded on and reach 90mm into each tote's way. The hangers on the side walls reach 24mm in. That leaves 886mm for a tote 1,000mm wide. It holds for all four totes.
- **Real or drawing:** Real.
- **Choices:** (a) screw the eight corridor-end brackets on after the totes; (b) totes first, then the frame: it would have to slide into a gap of its own width, with the corridor pipes still to come.
- **Recommendation:** (a): 6 self-drilling screws per bracket, in two columns of three, through its front plate into the upright, in place of its weld. The plate and the packer behind it get clearance holes, so the screw only has to drill the upright's 3mm wall. Bolt the eight wall hangers on after the totes; that changes only the order.
- **Later:** to swap a tote, the front bars and brackets come off, and for an upper tote the film plane's top right rail and its wall seat as well.
- **To buy:** 48 self-drilling screws, #12-14 × 1-1/4in, #3 point (the ones in the parts list are 3/4in).
- **Checked:** the bar pushes with 1,893 N in the 0.8 g braking case without friction pads. It bows and bears on the plate's far end, 90mm out from the upright, so the plate pries at the screws. A screw holds about 5,690 N in the 3mm wall (by the usual thread pull-out formula). The worst of four screws sees 3,090 N, a safety factor of 1.8, under the project's target of 2. The worst of six sees 2,060 N: 2.8. With the pads it is 7.4.
- **Also seen, today's welded bracket too:** the front plate starts to bend at that same load (safety factor 0.9 on bending, 2.2 on breaking; 2.4 on bending with the pads). The rule for the 0.8 g case is that nothing may break, so I recommend leaving the plate as it is. The frame report gives the weld a safety factor of 44 because it leaves out the 90mm; with it, 3.2 (E78).
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/88-tote-way-in.png`
- **Now:** built. The screws sit in two columns 30mm apart and three rows 20mm apart, mark BC-U on the sheets. The load table in the frame report has the worst screw (2.8 without pads, 7.4 with) and the plate (2.2 on breaking). Weld W3 is gone from the weld map, and its number stays unused. The build order, the frame report and the manual's transport check say what goes on after the totes. The report has a short passage on swapping a tote.

### 89. Film fully back: the top corners meet the container's top side rail

- **Problem:** The container's top side rail is assumed to stand 30mm in from the wall, down to Z2328. The film rails are notched for it, but the corner parts that ride on them are not. With the film fully back, the X carriage is 21mm into the rail and 18mm up, and the hanger and skate plates touch it. The models show the film 25mm short of fully back, so no check saw it. At the bottom right the X carriage also touches the wall plate by 1.1mm. At full swing with 7° of tilt the top corners touch the rail by 3.5mm.
- **Real or drawing:** Real if the rail is as assumed. It is the container's part, so measuring settles it.
- **Choices:** (a) set the four back stops 24mm forward; (b) lower the top rails and the film 20mm: a smaller image; (c) redesign the top corners' carriage and hanger.
- **Recommendation:** Measure the rail first. If it stands no more than 6mm in from the wall, or its underside is at Z2348 or higher, move the stops only 3mm, for the bottom plate. Otherwise (a): the focal length goes from 2,237.5mm to 2,213.5mm, about 1%.
- **To buy:** none.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/89-film-top-rail.png`
- **Now:** nothing changed. The measuring is on the build checkpoints list.

### 90. Film plane: the tightest poses meet the pinhole wall's equipment

- **Problem:** The limits in the report and manual come from the rails alone. Full tilt (40°) and full swing (28°) on their own are clear of everything, both ways. Combined, they are clear with the left side toward the pinhole. With the right side toward it, they are not:
  - 40° tilt with the top forward: from 14° of swing the film meets filter F3 (57mm in at the 17° limit), then F2.
  - 40° tilt with the bottom forward: at 17° the frame touches the solar rest rail and a pipe by 4mm.
  - 28° swing: from 3° of tilt with the top forward it meets filter F3 (66mm at the 7° limit); from 2° with the bottom forward it meets a pipe, then the solar rest rail.
  - Flat, the film cannot come to the rails' front end at 100mm: fan B on the panel stops it at about 560mm.
- **Real or drawing:** Real.
- **Choices:** (a) give the lower limits for that side; (b) move the filters and pipes, which were just settled.
- **Recommendation:** (a), with the table below in the report and the manual. With the right side toward the pinhole: at 40° tilt no more than 12° of swing with the top forward, or 15° with the bottom forward, and at 28° swing no tilt. These limits are 1° inside the last clear pose. The other side keeps today's limits. Flat, no nearer than 560mm.
- **To buy:** none.
- **Checked:** every 5° of tilt against every whole degree of swing, 390 poses, with the film centered at mid-rail and the right side toward the pinhole. The limit is in bold; the last pose that touches nothing is in brackets. The limit is 1° less, except where the rails stop the film first:

  | Tilt | Top toward the pinhole | Bottom toward the pinhole | Rails alone |
  |---|---|---|---|
  | 0° | **28°** (28°) | **28°** (28°) | 28° |
  | 5° | **25°** (26°) | **26°** (27°) | 28° |
  | 10° | **23°** (24°) | **24°** (25°) | 26° |
  | 15° | **20°** (21°) | **21°** (22°) | 24° |
  | 20° | **18°** (19°) | **19°** (20°) | 22° |
  | 25° | **16°** (17°) | **20°** (20°) | 20° |
  | 30° | **15°** (16°) | **18°** (18°) | 18° |
  | 35° | **14°** (15°) | **18°** (18°) | 17 to 18° |
  | 40° | **12°** (13°) | **15°** (16°) | 17° |

  What stops it is filter F3 with the top forward, and the solar rest rail with the bottom forward. At 28° of swing the film is clear up to 2° of tilt with the top forward and 1° with the bottom forward, so the limit there is no tilt. The table leaves out the two pipes on the walkway deck, which are decision 92. The left side toward the pinhole keeps the rails' own limits at the full-tilt and full-swing corners tested.
- **Also:** the spray bar's pole and hose must be laid by before the film is tilted.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/90-film-pose-limits.png`
- **Now:** built. The table is in the film plane report §5 and the manual, step 1.9, and the 3D check now tests every row of it. At 35° of tilt with the bottom forward the limit is 17°, not 18°: the rails stop at 17.5°. **What I said about the left side was wrong:** I had tested only its end positions, and the corner has to pass through fan B's duct to reach some of them. The report and the manual now give the true limits for the left side too. They hold in one order, which the manual now gives: tilt first, then swing, and back the other way round. Every step on the way was checked. **Since 102** the left side has everything the rails allow, the flat film may come to 330mm, and the order no longer matters.

### 91. Hinged panel: a skin channel touches the hinge bracket welds

- **Problem:** The aluminum channel that holds the inside corner skin stops 3mm short of each hinge bracket, but the bracket's weld is 6mm wide. The channel's ends sit 2mm in the weld.
- **Real or drawing:** Real.
- **Choices:** (a) stop the channel 9mm from each bracket; (b) grind the welds at those ends.
- **Recommendation:** (a).
- **To buy:** none.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/91-hinge-bracket-weld.png`
- **Now:** built.

### 92. Film plane: its bottom right carriage meets two pipes on the walkway deck

- **Problem:** Next to the corridor four pipes come up through the right walkway's deck, step over the walkway arm on top of the grating, and go down again. Two of them (the blue trunk and the P-02 line) stand up to Z162.7. The film's bottom right carriage passes over them with its underside at Z161.2, so it runs 1.5mm into both. The part it rolls on passes only 1.2mm over all four. Flat, this happens with the film between about 910 and 1,080mm from the pinhole wall, so the film cannot be pushed through to its front half. It also happens at small swings around mid-rail, for example flat with 3 to 7° of swing. The earlier check missed it, as it only set the flat film at both ends and at mid-rail.
- **Real or drawing:** Real. The pipes also stand 23mm above a deck that people walk on.
- **Choices:** (a) lower the step-over into the deck's thickness, as below; (b) move the two pipes 36mm toward the film, out of the carriage's way: no room, the inner walkway beam is there; (c) keep the film away from there: loses the front half of its travel.
- **Recommendation:** (a). Join the two slots in the grating into one opening, 128mm × 156mm, and let the four pipes cross the arm inside the deck, 3mm above the arm and flush with the deck's top. 45° elbows in place of the 90° ones. The carriage then has 22mm. The grating still rests on the arm on both sides of the opening, over 59mm and 58mm.
- **Follows from it:** the P-02 line and the blue trunk move about 10mm along the corridor where they go down, to leave room for the 45° bends.
- **To buy:** 16 elbows, 45°, in place of 16 of the 90° ones.
- **Not checked yet:** the real length of the 45° elbows, and the moved pipes against the corridor's clips. I run both before building.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/92-film-carriage-pipes.png`
- **Now:** the revised 45° plan was approved on 2026-12-26: a 45° elbow with a 45° street elbow plugged straight into it, plug cut 4mm, 26.4mm rise, all four lines as in `92-real-elbows.png`. It is worked out in decision 97.

### 93. Solar cables and the cooler

- **Problem:** Outside, the solar cables run along the ground from the panels to the pinhole wall at X1,174. The cooler stands there, X1,076 to 1,584, so they go straight through it, 80mm above the ground.
- **Real or drawing:** Real. That way is blocked whenever the cooler is out.
- **Choices:** (a) round the cooler on the side of the power panel; (b) move the cooler about 450mm toward the cargo doors: its duct then slants across to the inlet and gets longer.
- **Recommendation:** (a). The solar sockets are right above that side, so the cables pass 56mm clear of the cooler and go straight up the wall.
- **Cable length:** 4.3, 3.6 and 3.5m for the three panels stand: 11.4m for each of the two 40ft (12.2m) cables, 0.8m left over. Cut to these lengths, not in three equal pieces of 4.06m: the first would have only 0.3 to 0.4m of slack.
- **Checked with the panels' own leads:** the datasheet (`eng-specs/RSP200DC-G1_Datasheet.pdf`) draws the junction box in the middle of one short end, with 700mm leads leaving it about 130mm from that edge (scaled off the drawing). After the leads, the cables need:

| Panel | Junction box at the high edge | Junction box at the low edge | Cut length | Slack |
|---|---|---|---|---|
| 1 | 3.70m | 3.74m | 4.3m | 0.6m |
| 2 | 3.03m | 3.31m | 3.6m | 0.3 to 0.6m |
| 3 | 2.92m | 3.24m | 3.5m | 0.3 to 0.6m |

- **Which way up:** either works; the high edge is better, with more slack and the joints off the ground. Shorter cuts would save nothing, as the cable comes in 40ft lengths.
- **In-line fuse:** it plugs in between the panel's + lead and the cable, so it only adds reach. Its length is not published, so none is counted.
- **Follows from it:** the parts list's cut lengths, and one line in the operating manual where the panels are plugged in (step 1.5.2).
- **To buy:** None.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/93-solar-cables-cooler.png`
- **Now:** built. The cables go up the wall 80mm out from its inner face, behind the cooler's line. Lengths in the model are 2.9 to 3.6m, inside the three cuts.

### 94. Fuse box and the thick battery cables

One question for the fuse box. It replaces the cable routes of 66 and the earlier version of 94, and answers E90.

- **Problem:**
    - **Bends:** all four thick (2/0) cables are drawn with 15mm bends. The cable itself is 15.5mm thick. The main feed has seven such turns in a row.
    - **Entries:** the sealed glands in the parts list do not fit where the cables enter. On the floor the wire ends sit 5mm up, with no room for a gland's nut. On the left-hand wall a gland leaves the battery − cable 25mm to bend in. On top the cables turn inside the gland.
    - **Lines in the way:** the 120V line, the E-stop link and a solar cable run through the box.
- **Real or drawing:** Real: it cannot be built as drawn.
- **Bend limit used:** the maker of the listed cable ([6948K851](https://www.mcmaster.com/6948K851/)) publishes none. I used 5 times its thickness, 78mm, as the least and 7.5 times, 116mm, as preferred. That is what makers ask of similar cable when it is fixed in place ([5 times](https://nassaunationalcable.com/en-ca/products/2-0-awg-1-core-h01n2-e-extremely-flexible-bc-polychloroprene-welding-cable-4712101), [7.5 times](https://nassaunationalcable.com/products/2-0-awg-1-cores-h01n2-d-bare-copper-polychloroprene-flexible-welding-cable-4702101)).

**Tightest bend of each thick cable, with 44mm straight at each cable end:**

| Cable | Today | Box where 66 had it, through the left-hand wall | Recommended |
|---|---|---|---|
| Battery + to contactor | 15mm, fails | 82mm, least | 82mm, least |
| Main fuse to main switch | 15mm, fails | 131mm, preferred | 131mm, preferred |
| Battery − to fuse box | 15mm, fails (70mm in 66, fails) | rubber grommet 84mm, least; gland 48mm, fails; gland turned round 65mm, fails | 199mm, preferred |
| Main switch to fuse box | 15mm, fails | rubber grommet 87mm, least; gland 49mm, fails; gland turned round 67mm, fails | straight, no bend |

**Choices:**

| | (a) Today's box, rubber grommets | (b) A larger IP65 box | (c) Today's box, moved and rearranged |
|---|---|---|---|
| Fits the board | Yes | No. The side boards, the switches below and the solar charger above leave 388 × about 195mm, and the cables that pass need part of the width | Yes |
| Thick cables | Two just over the least bend | – | Main feed straight, battery − at 199mm |
| Within reach | As today | The solar charger would have to go above its 1,560mm reach line | Yes: the box goes 15mm up |
| What else moves | Six thin wires, battery − and main feed | Solar charger and relays | The box's inside; six cables outside it |
| Cost | None | $94 to $146 | About four spacers and two longer screws |
| IP65 | Lost | Kept | Kept |

- **Larger boxes looked at:** 350 × 250 × 150mm steel with a plate, IP66, [$94.32](https://www.newark.com/c/enclosures-racks-cabinets/enclosures-boxes-cases/metal-enclosures?external-height-metric=350mm), or IP65, [$146.42](https://www.walmart.com/ip/Metal-Enclosure-IP65-Waterproof-Electrical-Box-for-Indoor-and-Outdoor-Projects-Includes-Mounting-Plate-and-Wall-Bracket-350-250-150mm-14-10-6/15556905615): 30mm too tall. A 300 × 200 × 150mm box such as [nVent M300200150SSE](https://www.farnell.com/datasheets/2028606.pdf) would fit, but it is only 10mm larger each way and does nothing that (c) does not; I found no US price.
- **Recommendation:** (c). It keeps IP65, uses the box and gland kit already in the list, and gives the thick cables their easiest routes.
- **What (c) changes at the box** (left and right as you face the board):
    - The box moves 45mm left and 15mm up. It is fixed as in 66: 4 × M6 on washers.
    - Inside, the two busbars stand upright on the left, the + one on 20mm spacers. The charge fuse stands beside them and the fuse block on the right, 35mm above the floor.
    - Main feed: one straight piece, about 160mm from switch to busbar. Its second end is crimped after the gland is on.
    - Battery −: up behind the main switch and straight in through the floor.
    - Every cable has its own gland: 11 in the floor and 10 in the top. That is 2 of 3/4in, 4 of 3/8in and 15 of 1/4in; the kit has 2, 10 and 18.
    - The ceiling cables turn 35 to 45mm higher, and their trunk starts higher to match.
- **What (c) changes round the box:** the 120V line, the E-stop link and the solar cable to the charger pass on the right of the box instead of the left. The first two get shorter. The charger's two battery wires come down on that side and up through the floor.
- **Checked:** the box, everything inside it, every gland and its nut, the four thick cables and the six moved cables against the board's parts. Nothing touches. The tightest places are 1mm between the main feed's gland and the top of the switch panel, and between neighboring gland nuts.
- **Not checked:** the thin wires inside the box, one by one. They get routed when this is built.
- **Assumed:** the gland kit publishes no outside sizes, so I used [Heyco's](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6749/3460.pdf) and the PG-7 grip in the parts list. The switch's data sheet does not give how far its studs reach back; I used 33mm behind the panel's face. Measure both before drilling. The relay ground wire is too thin for the smallest gland, so it becomes 12 AWG like the rest.
- **If you prefer (a):** the safety report's hazard 2, corroded connections, would rest on the closed box, a bead of sealant at every hole, tinned wire and ends, and grease on the terminals. The report already counts the box as covering the clean side only; the pumps in the wet zone have their own sealed connectors. Its "IP65 distribution enclosure" line would have to change.
- **What changes in 63, 65 and 66:** 63 and 65 keep your Y as written and are built together with this. 66 keeps its fixing; its place and cable routes are replaced. 74 and 75 deal with the same E-stop and solar cables further up, so I recheck them against the new routes before building.
- **Found on the way:** the copper bar between the contactor and the main fuse cannot be fitted as drawn (E92), and the solar charger's battery − wire is missing from the drawings (E93).
- **With 96:** the main fuse moves to the battery, so the table's second cable runs from the contactor to the main switch, at 112mm, and battery + to contactor bends at 83mm. Nothing else here changes.
- **To buy:** four 20mm spacers and two longer M5 screws for the + busbar.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/94-fuse-box-and-cables.png`
- **Now:** built, with every wire on the board routed one by one and checked with its real bends. Three things differ from the text above: the bonding wire has its own gland, so there are 22 (11 floor, 11 top; 5 of 3/8in); six top glands sit 8mm further from the wall than first drawn, clear of the back plate; and the bonding wire goes out through the top to bare wall just above the board.

### 95. Power panel: joining the solar cables

- **Problem:** Inside the power panel three + cables come off the solar sockets and one goes on to the solar switch; the same for −. The drawings show two bare wires where they meet (E88). No part in the list does this job.
- **Real or drawing:** Real: a part has to be bought.
- **What it must do:** for + and for −, each:

| | Needed |
|---|---|
| Terminals | 4: three cables in, one out, all 10 AWG |
| Current | 32A: three panels at 6.85A short-circuit is 20.6A, times 1.25 twice, the usual solar margins |
| Voltage | 41V DC, the panels' open-circuit voltage at −10°C |
| Cover | Insulated base and a cover: these cables are live whenever the sun shines |
| Room, + side | 43 × 194mm |
| Room, − side | 39 × 234mm |
| Depth | up to 88mm to the hood, less the cables |

- **Choices:**
    - (a) **Two [Blue Sea 2314](https://www.bluesea.com/products/2314/Common_100A_Mini_BusBar_-_5_Gang_with_Cover) busbars:** five #8 screws, 100A, 48V DC, clear cover included. 107 × 22mm ([size](https://www.fisheriessupply.com/blue-sea-systems-minibus-100-ampere-common-buses-with-cover/2314)).
    - (b) **Two [WAGO 221-615](https://aurora2.versantus.co.uk/sites/default/files/221-615.pdf) lever connectors:** five wires up to 10 AWG, 41A, 450V, 37 × 21 × 10mm. Small and closed, but they need a holder, and I could not confirm the US rating.
    - (c) **A [Renogy 3-to-1 connector pair](https://www.renogy.com/collections/all-products/products/3-to-1-solar-branch-connectors-mmmf-fffm-pair):** 50A, 1,000V, plugs straight onto the sockets' inner ends. No size is published, so I cannot say it fits.
    - (d) No new part, all three cables on to the switch: works for +, but the − cables end at the charger's single clamp, which is not meant for three.
- **Recommendation:** (a), one busbar beside each row of sockets. Both fit in the model without touching anything. It is the same make as the busbars in the fuse box, with ring ends that hold when the container is trucked. Its 48V limit leaves 7V over the coldest case.
- **Checked against the maker's drawing (`eng-specs/2314.jpg`):** 106.7 × 22.9mm, and at least 31.8mm high with the cover on, in 88mm of depth. The screws are 10.4mm apart and the listed ring ends 9.7mm wide, so they fit side by side with 0.7mm to spare. Three cables in and one out use four of the five #8 screws; the two #10 studs stay free.
- **Mounting:** two M5 screws per busbar, 90.5mm apart, through the outside plate with sealing washers.
- **To buy:** two busbars, price to confirm; four M5 screws, nuts and sealing washers; eight ring ends from the 25-pack in the list (`ring-term-8-12awg`), once its count is checked.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/95-solar-joining-part.png`
- **Now:** built, with two of the 2314 busbars. The + one is 14mm nearer the hood's side and the − one 28mm higher than in the picture, so that the cables bend clear of the sockets and the E-stop. The + cable leaves the hood 10mm lower, through a rubber grommet. About 5m of solar wire for the inside is a new line in the parts list: the leftovers of the two long cables are too short.

### 96. Main fuse and battery contactor

- **Problem:** The copper bar runs from the contactor's top up to the main fuse. The contactor's drawing has both studs at the bottom, so there is nothing at the top to bolt it to.
- **Also wrong:** the electrical report and the safety report put this fuse on the battery + post, within 180mm of it. The drawings leave about 480mm of cable, the contactor and the bar without a fuse.
- **Real or drawing:** Real: it cannot be built as drawn.
- **Bend limit:** as in 94: 78mm least, 116mm preferred.

| | (a) Turn the contactor over, fuse on its stud | (b) Fuse under the contactor, on its stud | (c) Cable instead of the bar | (d) Fuse on the battery + post |
|---|---|---|---|---|
| Cable with no fuse | about 595mm | about 480mm | about 830mm | none |
| Battery + to contactor, bend | 108mm | 90mm | 90mm | 83mm |
| Next thick cable, bend | 113mm | 106mm | 74mm, fails | 112mm |
| Data sheet allows it | It shows studs down only; the maker's instructions name no direction | Yes, as drawn | Yes, as drawn | Yes, as drawn |
| 63's block and screws | Same block; screws move about 5mm | No change | No change | No change |
| Second battery | No change | No change | No change | Fits; its shelf gets a slot |
| Changing the fuse | Easy, from the front | Easy, from the front | Easy, but a cable loop hangs in front of the contactor | Harder: 180mm in, under the shelf, or from above through the slot |

- **Sources:** [contactor instructions, same series and body](https://productimageserver.com/literature/ownersManual/53464OM.pdf); [fuse holder, made to sit on a battery post, switch or busbar](https://www.bluesea.com/products/5191/MRBF_Terminal_Fuse_Block_-_30_to_300A).
- **Recommendation:** (d). It is the only one that leaves no cable without a fuse, and it is what both reports already promise. A main fuse is rarely changed, so harder access is a fair price.
- **What changes with (d):**
    - The fuse holder bolts to the battery + post, turned 45° toward the room so it clears the shelf's two brackets by 5mm.
    - A 50 × 100mm slot in the battery shelf above it lets the nut, cable end and fuse lift off. The second battery still rests on the shelf all round the slot.
    - The battery + cable runs from the fuse to the contactor. A second thick cable runs from the contactor to the main switch, clear of the contactor's front and its manual lever.
    - The copper bar goes, and the space above the contactor is free.
- **Checked:** the three thick cables together, against the board's parts and 94's moved cables. Nothing touches; the tightest gaps are about 2mm, to the shelf and the fascia. The fuse's stud ends 5mm below the shelf.
- **Measure on delivery:** how far the battery's posts stand above or below its top, and the height of the fuse holder's cap. Neither maker's sheet gives them.
- **To buy:** nothing. The copper bar (`contactor-mrbf-link`, $7.44) comes off the list. The cable ends stay the same six.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/96-main-fuse-contactor.png`
- **Now:** built. The battery + to contactor bend is 80mm, not 83mm: the cable end at the contactor sits a little lower than I had it. The limit is 78mm.

### 97. Pipes across the walkway arm, with real elbows

- **Problem:** Decision 92 lowers the four pipes only 24mm between the two 45° elbows of each step. Two real elbows touching each other already take 36mm, so they would run 16mm into each other.
- **Same in today's drawing:** its 90° elbows need 64mm between centers and have 48mm. Two of the pipes also run 26mm apart, and the elbows are 28mm wide.
- **Real or drawing:** Real.
- **Choices:** (a) as below; (b) one elbow with a plain bent pipe: PVC cannot be bent this tightly; (c) leave the pipes on top of the deck: the film carriage hits them.
- **Recommendation:** (a).
    - Each step is one ordinary 45° elbow with a 45° street elbow (one plug end) pushed straight into it, the plug cut 4mm shorter. That makes a step of 26mm.
    - SV-01 and DV-02's waste pipe step down again after the arm, as agreed. The P-02 line and the blue trunk stay level into the corridor.
    - The blue trunk moves 8mm, so the elbows clear each other.
    - The P-02 line's hole in the corridor mouth board moves 29mm down. That saves two 90° elbows.
    - The opening in the grating is about 180 × 132mm and runs out to the deck's corridor edge beside the arm, for the two level pipes.
    - The last support bar under the pipes is welded 2mm lower, so the pipes cross just below the top of the deck.
    - A cover plate, 205 × 211mm of 3/16in aluminum, goes over the opening on 1/8in rubber strips, with 4 M6 screws into the two beams. Beveled edges and grip tape.
    - The joint between the two deck panels steps 35mm sideways at the corridor edge. Without that, a loose piece of 58 × 35mm is left there.
- **Result:** the pipes end 0.4mm below the deck and the elbows 2.9mm above it, against 23mm above today. The cover's top is 8mm above the deck. The film plane passes 13.2mm over the cover.
- **Film plane, tightest place:** at the deck's corridor edge its tilt slide hangs lowest, 3mm above the deck itself and 3.4mm above the two level pipes. The cover stops 34mm short of that edge to stay out of its way.
- **Is the deck strong enough?** Under a 300 lb point load; the target is 2.0:

| Place | Safety factor |
|---|---|
| Strips left beside the opening (55 and 58mm wide) | 21, on breaking; each lies on a beam along its whole length |
| Edges of the opening across the walkway (143mm between the beams) | 5.1, on breaking |
| Cover plate, load in the middle | 3.2 |
| Cover plate, load at its free edge | 2.2, bends 1.4mm |

- **Without the cover:** the gaps between the pipes are 13mm, smaller than the grating's own holes, but beside them is a pocket of about 70 × 58mm, 27mm deep, where a heel fits and a tool falls through. A foot would also stand on the pipes: 300 lb on one pipe is about 34 to 75MPa, too much for PVC. So the cover is needed. An edge bar is not, as the grating edges lie on the beams.
- **At the corridor edge,** outside the cover, the two pipes lie in a 59mm gap in the grating with 2 to 8mm beside them. A 3mm rubber strip under them on the beam takes a foot's weight.
- **Checked:** the new pipes and the cover against every part in the container, and against the film plane in 30 positions. Every position on the way to its limits has since been checked too: the lowest corner never comes below 3mm over the deck. Today's pipes are touched by up to 4mm, all four of them. The only part they meet is the mouth board, at the hole that moves.
- **To buy:** 1/2in Sch-40 PVC, socket ends: 6 × 45° elbow (Charlotte or Spears 417-005) and 6 × 45° street elbow (Spears 427-005), sold singly. In place of 92's 16 elbows. For the cover: one 3/16 × 12 × 12in 6061-T6 plate, the same as the fan plates; a little 1/8in rubber and grip tape. The M6×45 screws and M6 rivet nuts come out of packs already on the list.
- **Sources:** [Spears Sch-40 fitting dimensions](https://parts.spearsmfg.com/sourcebook/SCH40TECH_40-1_T.pdf), page 32; Charlotte's sheet on file, `eng-specs/charlotte-specs.pdf`.
- **First picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/97-pipes-over-arm.png`
- **Approved on 2026-12-26:** the 45° pipe plan (see 92), and the cover in 1/4in 304 stainless instead of aluminum, with the rubber strips, 4 M6 screws and the lower support bar, provided the check with real parts confirms it. Plate: `walkway-pipe-cover-plate`, [McMaster 8983K361](https://www.mcmaster.com/8983K361/), 1/4 × 12 × 12in, $74.09.
- **Check with the real parts, modeled from the maker's sheet:**
    - **The joint goes together.** 19.0mm of the plug sits in a socket 19.1mm deep, and the rise is 26.4mm as approved.
    - **Both 45° elbows must be Spears** (417-005 and 427-005). Charlotte's 417-005 is longer (page 41 of its catalog) and gives a 27.5mm rise, too high for the cover. Charlotte's only 45° street elbow (page 63) is for another pipe size.
    - **The cover is strong enough.** Under 300 lb, at the thinnest the plate may arrive (6.1mm): 4.6 in the middle, 3.0 at the free edge with its bevel. It bends 0.2mm at most and has 0.4mm above the elbows. 3/16in stainless would give only 1.9 at the edge. 3/16in aluminum would have bent 0.9 to 1.4mm and pressed on the elbows.
- **What the real sizes change** (approved 2026-12-26):
    - The opening grows to 190 × 136mm (was 183 × 132mm). At the old size four elbows cut 1 to 3mm into the grating.
    - The last 90° elbow of SV-01 and of DV-02's waste pipe needs a pocket 3mm deep under the grating.
    - The cover would sit on four of the grating's clips, which stand 7mm up, and the plate is only 3mm above the grating. So it grows to 229 × 212mm and its 4 screws go into those clips' holes; the four clips are left out, and the cover holds the grating down there.
    - The screws are flat-head, sunk flush: M6×45, `panel-bottom-apron-screws`, 11 of its 50 used today.
    - **One more seat under the grating:** an 87mm piece of the beam's 2 × 1in tube, welded to the corridor side of the walkway arm. The outer beam ends at the arm, so beyond the opening nothing holds the corridor corner of the grating. It clears every part and pipe there; the nearest is DV-02's waste pipe, 7.7mm away.
- **Grating around the opening,** worked out bar by bar with 300 lb on a 2 × 2in foot, without the four clips and with the 3mm pockets; the target is 2.0, on breaking. The first table missed the far corner:

| Place | Today | Opening, no extra seat | Opening and extra seat |
|---|---|---|---|
| Near the pinhole wall, edge between the two beams | 4.7 | 4.7 | 4.7 |
| Beyond the opening, toward the corridor | 2.8 | **1.6** | **3.4** |
| The same with the cover's screws out | | **1.2** | **3.3** |

- **Grip tape:** counted as 1mm thick. It stops 20mm short of the cover's corridor edge, so the strip with those two screws stays bare steel. Bevels: 5mm, and 3mm along the corridor edge.
- **Film plane over the larger cover:** 7.9mm over the tape. Along the corridor edge, over the two screws there, the film's bottom right tilt carriage passes 3.7mm above it. Beside the cover the nearest part is 2.8mm away.
- **If the plate arrives thick:** the seller allows up to 8.5mm. Then only 1.5mm is left at that edge, too little. Measure it on arrival and return one over 7.2mm, which keeps 2.8mm.
- **Picture with the real parts:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/97-real-fittings.png`
- **The elbows' own tolerance:** Spears allows the hubs ±1.6mm and the lengths ±0.8mm, against 0.4mm between the elbows and the cover.
    - At worst a hub would stand 1.4mm into the cover. The fix uses none of the film plane's clearance: buy 8 of each, use the smallest 6, and sand the top of any hub over 27.9mm flat, by 1.5mm at most. That leaves 2.4mm of wall, over five times what the pumps' 45 psi needs.
    - The lengths are taken up by trimming the street elbow's plug until the lower pipe lies on its support bar.
    - The two level pipes' last 90° elbows lie under the same cover, so the smallest are picked for those too.
    - The gaps to other parts shrink from 1.2 to 2.1mm down to 0.4 to 1.3mm at worst, and stay open. Only where the blue trunk's and the P-02 line's elbows pass each other could two of the largest touch; picking the smallest avoids it.
- **Now:** built, in both 3D models, on the drawings (walkway Sheets 3 and 10 with Detail H, routing sections D-D with a view along a pipe), in the parts list and in the reports. The build checkpoints list the plate, the hubs, the grating with its rubber, and a dry fit under the cover.
    - Bought: Spears [417-005](https://www.pvcfittingsonline.com/products/417-005-1-2-schedule-40-pvc-45-ell) and [427-005](https://www.pvcfittingsonline.com/products/1-2-sch-40-pvc-45-street-elbow-spig-x-soc-427-005), 8 of each, $0.66 and $0.63.
    - **Small corrections on the way:** the pocket for SV-01's last elbow is 11mm longer than first drawn, open to the opening. The two clips at the far deck's seam moved 5mm toward it: their rivet nuts would have cut into the arm's side. The center section's four screws (two of them the cover's) also moved 5mm toward their joints: they stood only 5mm from the cut ends of the outer beam.
    - **Checked:** no part touches another, and the film plane touches nothing in 323 positions. The new closest part is a grating clip at the corridor edge, 1.8mm beside the film's bottom right tilt carriage. It was always there, but not drawn. The clip's maker gives no sizes, so it is on the checkpoints.

### 98. How a pipe clip's block is held

- **Problem:** The clip is screwed to its plywood block, but no drawing or report says what holds the block. The clip's own screw is 3/4in long and ends inside the block.
- **Where:** 52 blocks on plywood boards, 15 to 108mm deep, and 13 on the container's own wall, 33 to 50mm deep.
- **Choices:** (a) as below; (b) glue only: nothing holds the block while the glue sets, or if it lets go; (c) long screws from the front: they need a second hole beside the clip, and on the wall they would go through the steel.
- **Recommendation:** (a).
    - **On plywood:** wood glue and one flat-head screw from the back of the board, before the board is hung. #8 × 2in, or #8 × 1-1/4in for the 9 blocks that are 15mm deep. The valve blocks on the filter board are already held this way.
    - **On the container wall:** the block's first 18mm layer sits on one M5 welded stud, its nut sunk into the wood; the other layers are glued on over it. This is how the cable clips on the wall are held, with no hole in the steel.
- **To buy:** nothing. The screws, studs, nuts and glue come out of packs already on the list.
- **Now:** built, on the drawings (Support Detail Sheet 2, Details C and D and the schedule; screw positions on Sheet 3) and in both 3D models. 51 blocks are on plywood and 14 on the container wall. Counted out of the packs: 80 of 100 #8 × 2in screws, 99 of 100 #8 × 1-1/4in, 46 of 100 studs and nuts.
- **Where the wall sheet folds away behind a block** (approved 2026-12-26): eight blocks had no flat behind them to weld to. Picture: `proposals/98-wall-blocks.png`.
    - **TAP-01 riser, 4 blocks:** the block's first 18mm layer is 328 × 40mm and reaches a flat at each end, with one stud on each. The top one is 151 × 40mm, on the flat nearer the doors, with two studs 38mm apart like BV-05's: the chemistry shelf's end lip folds up to 9mm off the wall and would hit the long one.
    - **BV-05 riser, 3 blocks:** the same, 232 × 40mm, to the one free flat, with two studs 38mm apart.
    - **Tray sump:** the clip moved 78mm along the pipe onto a flat, and the lowest BV-05 clip went up 50mm to make room.
    - The folds are drawn where we assume them, so they are checked on the container first (build checkpoints).

### 99. What the E-stops switch, and what stays live

Two questions, 99a and 99b. Found while working out how to make the panel dead (59).

**99a. The buttons**

- **Problem:** Sheet 7 draws both buttons as push-to-break contacts in series, holding the contactor in. The contactor does not work that way: it stays
  where it is, and opens only when 12V is put on its orange wire ([maker's instructions](https://images.boatid.com/blue-sea-systems/items/pdf/7700-installation-instructions.pdf)).
  Wired as Sheet 7, pressing a button would do nothing. The electrical report and Sheet 1 have the two buttons side by side, which is right for this contactor.
- **Also missing:** the maker asks for a fuse of at least 10A on the contactor's own supply and one of at least 2A on the buttons' supply. Both supplies connect directly to the battery side,
  in 16 AWG wire or thicker. Neither fuse is in the parts list or drawn.
- **Real or drawing:** Real: the button needs a push-to-make contact, and I cannot tell from its sheet (`6741K41`) which contacts it has.
- **Choices:** (a) keep the contactor, two push-to-make buttons side by side, plus the two fuses; (b) another contactor that needs power to stay closed, with push-to-break buttons in series.
  A broken wire then opens it by itself, and so does a battery voltage that drops far enough. But it draws current all the time and has to be bought and fitted.
- **Weak points of (a):**
    - A broken wire or blown fuse goes unnoticed until the button is needed.
    - Opening the contactor takes 9 to 16V. If a fault pulls the battery below 9V, the button may not open it, and only the main fuse protects then.
- **Recommendation:** (a). It keeps the contactor already chosen and draws nothing at rest. The main fuse sits on the battery post, so a short that pulls the voltage down is its job.
  The operating manual gets a test press of each button at every setup (steps 1.5.7 to 1.5.14), which finds a broken wire.
- **A button that stays pressed in:** the contactor opens at once (20ms). After 5 seconds of a held signal it ignores the buttons for about 10 seconds. So in the test, press, see it open, release, and wait 10 seconds before the next button.
- **Reset:** find the cause, release both buttons, then push the contactor's knob in until it latches. The knob works by hand even without power; the maker does not say whether it would close the contactor while a button is still pressed in, so treat that as not known.

**99b. Solar and shore power**

- **Problem:** The report said an E-stop cuts the whole 12V system. It cuts only the battery. The solar charger (up to 50A) and the shore charger (15A) both feed the busbar beyond the contactor,
  so in daylight, or on shore power, the busbar and the circuits can stay live. I have corrected the wording in both reports.
- **Choices:** (a) leave the wiring, with a label at both buttons: "then switch 2 off and shore cord out"; (b) move the two charge wires to the battery side of the contactor, as Sheet 7 already draws the solar one.
  Then one press kills the busbar and every circuit.
- **What stays live after a press with (b):** both charge wires, from the chargers through their fuses to the battery side of the contactor. Solar and shore power go on charging the battery.
  In a battery fire they still have to be cut by hand.
- **Recommendation:** (b), plus the label from (a) at both buttons: "battery fire: switch 2 off and shore cord out". **Not checked yet:** where the solar charger's 60A fuse and the shore charger's 20A fuse then go, and the new cable routes. I work that out, with a picture, if you say Y.
- **To buy:** the two small fuses and holders for 99a; for 99b perhaps one more fuse holder, and two labels.
- **If you say Y:** check on McMaster's page for 6741K41 that it has a normally-open contact.
- **Picture before:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/99-estop-wiring.png`
- **Built:** both parts, with nothing else moved. The buttons are McMaster 8382K265 (1 push-to-make + 1 push-to-break contact, 2.5A at 24V DC); 6741K41 is off the list.
    - **Where the fuses go:** the 60A block moves out of the fuse box onto the backboard, beside the contactor. A new 4-fuse block (Blue Sea 5045) above the contactor holds the shore charger's 20A, the contactor's 10A and the buttons' 2A.
    - **How they are fed:** one 6 AWG wire, 0.2m, from the contactor's battery stud to the 60A block, and another 0.2m from there to the 4-fuse block, both in a sleeve. The stud carries two lugs, with about 5mm of thread left over the nut.
    - **Button wire:** 14 AWG two-core marine cable, already on the list for the pumps. The 2A fuse protects it.
    - **Room:** the button's body clears the fascia's window by 2mm, the exterior head clears the outlet's cover by 7.8mm and stops 2.5mm inside the wall's outer face.
    - **Test press:** manual steps 1.5.7 to 1.5.14.
    - **Standby draw:** the solar charger now stays on the battery at all times, about 0.7Ah a day; the electrical report says to make the panel dead before long storage.
    - **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/99-fuses-built.png`

### 100. The two 120V lines: shore inlet to charger, inverter to cooler outlet

Two questions, 100a and 100b. This is E96, written out. **Reworked 2026-12-26:** the first version recommended a cut extension cord as the permanent
wiring. The electrical code does not allow that, so fixed cable in boxes is now recommended.

**100a. Shore inlet to shore charger**

- **Problem:** Outside is an inlet for a 120V extension cord, inside is a charger with a two-blade plug on 1.8m of cable. Nothing is drawn or listed between them.
- **Real or drawing:** Real. It is mains wiring, and today whoever builds it has to invent it.
- **Choices:**
    - **(a) Fixed wiring.** A box behind the inlet, 1.3m of fixed cable down the board's left side, and an outlet box beside the charger. The charger's own plug goes in, uncut.
    - (b) A cut extension cord on the inlet's terminals, clipped down the board, with its molded socket for the charger's plug.
    - (c) Cut the charger's plug off and wire its cable to the inlet. It alters the charger (warranty), and changing it means opening the hood.

| | (a) Fixed cable in boxes | (b) Cut extension cord |
|---|---|---|
| Electrical code | Follows it | **Breaks two rules.** NEC 400.12: flexible cord may not replace fixed wiring, and may not be fastened to building surfaces ([code article](https://www.ecmweb.com/national-electrical-code/qa/article/21216469/code-qa-where-can-you-not-use-flexible-cords-and-flexible-cables)) |
| Live terminals | In closed boxes | The inlet's screws open to the hood, beside the solar cables |
| Damp and chemistry vapor | Cable rated for wet and corrosive places, plastic boxes, an outlet under a closed cover | A jacketed cord is fine; the plug joint hangs open |
| Parts | 2 boxes, an outlet, a cover, cable, 2 cable connectors | 1 cord |
| Work | Four boxes to fit over both lines; tight in the hood | Less |

- **Recommendation:** (a). The report bases this circuit's safety on the same code, so I can't recommend against it here.

**100b. Inverter to cooler outlet**

- **Problem 1:** The parts list makes this line from loose 12 AWG red and black wire: no ground wire, which report 7.6 depends on, and no jacket.
- **Problem 2, new (E99):** The drawings start this line at the inverter's top. The maker's drawing has the 120V outlet at the other end. With the DC terminals up, as mounted, **the outlet faces down, 65mm above the walkway.** Only a flat plug fits there.
- **Choices:**
    - **(a) Fixed wiring.** A short cord with a flat plug from the inverter up to an inlet box on the board's right side; from there the same fixed cable, on today's route, to a box behind the cooler outlet.
    - (b) An extension cord, cut, all the way from the inverter to the cooler outlet. It breaks the same two rules.
- **Recommendation:** (a). The inverter has only a plug outlet, no terminals, so something must plug in. In (a) that is a whole, uncut cord 0.6m long, not fastened to anything.

**The fixed wiring (a), both lines**

- **Cable:** 14/2 with ground, type UF-B. It is allowed in wet and corrosive places ([code article](https://www.ecmweb.com/national-electrical-code/qa/article/21173416/code-qa-permitted-uses-of-uf-cable)); ordinary house cable (NM-B) is for dry rooms only. It is flat, 4.3 × 10.7mm ([Southwire](https://www.southwire.com/wire-cable/building-wire/uf-b-copper-cable/p/13057501)). Wires in a 1/2in plastic conduit are also allowed, but 21mm thick: they do not fit today's cable routes.
- **Boxes:** 4 plastic one-gang boxes, 115 × 71 × 58mm (Carlon E980DFN). At every box a connector clamps the cable; the ground wire goes on every device.
- **Shore line, 1.25m:** out of the inlet's box, down past the cooler outlet's box, out of the hood's open bottom, then to the inner face of the board's left side and down it to the outlet box at Z675 to 817, beside the charger. Nearest part 5.7mm (a hood rod). The chemistry shelf is on the other side of that 18mm ply.
- **Cooler line:** from the inlet box on the board's right side, over the inverter at Z490 to 605, across to today's route. Nearest part 5.7mm.
- **Room in the hood:** the two boxes fit side by side behind the plate, 58mm deep of the 88mm there is. It is tight: 1.4mm under the hood's top. The solar + cable's clip is in the way of the cooler outlet's box and must move down about 10mm.
- **Ground and neutral (report 7.6):** the shore line's ground goes on a bolt of the steel plate. Shore neutral is joined to ground nowhere in the container and never touches the inverter's.
- **GFCI:** at the site end, as before. The inverter's own does not cover the shore line. The operator uses a GFCI outlet on site, or a GFCI on a short cord goes first in line and covers the extension cord too. I recommend buying one.
- **Not known:** whether a portable container counts as a structure under the code, and what your county asks for, is for an electrician to say. **"Electrician checks the 120V wiring" is now on the build checkpoints.**
- **Also not known:** which end of the charger its cable leaves. With the outlet right beside it, it reaches either way.

**The inlet**

- The listed `nema-inlet` (Amazon B0CLDC8X5J) is titled "5-15R outlet", which would be a socket. It must have blades.
- **I suggest Leviton 5278-CWP instead**, sold by its maker as a 5-15P male inlet ([Leviton](https://leviton.com/products/5278-cwp), with a dimensioned drawing).
- **Depth fits:** 26.8mm proud of the plate, 42mm allowed. Behind the plate it needs 42.1mm.
- **The opening does not fit as drawn:** it needs a round 58mm hole and four screws, 47.6 × 82.6mm apart, not a 55 × 45mm cut-out. Its cover is 72 × 116mm. Upright it would hit the cooler outlet's cover, so it goes **on its side**, moved 10mm toward the hood's edge and 7.5mm up. That leaves 15mm to the cooler outlet's cover and 5mm to a hood nut.

**Both**

- **To buy for (a):**
    - 1 × 50ft roll 14/2 UF-B with ground.
    - 4 × one-gang PVC box, 1/2in hub, Carlon E980DFN or equal.
    - 4 × 1/2in cable connector for flat 14/2 UF-B, watertight, nonmetallic.
    - 2 × Leviton 5278-CWP inlet (one replaces `nema-inlet`).
    - 1 more `cooler-ac-outlet` ($5.43) and 1 more `cooler-ac-cover` ($19.08), for the charger's outlet.
    - 1 × 2ft cord, 14 or 16 AWG 3-core, flat angled plug 5-15P to socket 5-15R.
- **To buy either way:** 1 × GFCI on a short cord, 15A 120V, outdoor; 1 × outdoor extension cord for the site, 14 AWG 3-core, 25ft or longer.
- **To buy for (b) only:** 1 × 15ft outdoor extension cord to cut, 1 more 25-pack `conduit-support-clips` ($8.75), 0.4m rubber edge strip.
- **With 99b:** that moves only the charger's 12V wires. This route fits both answers.
- **Checked:** boxes, cable and plug space against today's drawn parts. **Not checked:** the lids' swing, and the boxes against the makers' own drawings.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/100-shore-cable.png`
- **Now:** built as agreed, both lines. Four details came up on the way:
    - The box over the inverter opens **downward**, not sideways: sideways, the cord's socket hit the contactor. It is also drier that way.
    - Its inlet stands on a small steel plate (Sheet 9, piece 9), because the inlet's four screws miss the box's own two.
    - The shore charger's outlet box and its clear cover stand in front of the lower half of the charger, 25mm clear of it.
    - The Cct E − wire moves 5mm closer to the board, and the solar + cable passes 10mm lower through the hood, with its hole.

### 101. The near end beam of the right walkway, and four pipes

- **Problem:** The right walkway's near end beam runs 7.9mm into its wall plate (E73). In 85 C you agreed to start it 10mm off the wall. When I built that, its other side ran 7.5mm into the Blue trunk's elbow and 2mm into the elbows of three more lines (SV-01 to DV-01, DV-02 waste, P-02 to ACC-02). I should have checked the pipes before proposing it.
- **Real or drawing:** Real. The steel cannot be welded up as drawn today, and cannot be moved as agreed.
- **Choices:**
    - **(a) A narrower beam, here only:** 1 × 1 × 0.120in square tube instead of 2 × 1in, 10mm off the wall. The nearest pipe is then 18mm away. The top stays level with the other beams.
    - (b) Keep the 2 × 1in beam and cut a 22 × 27mm corner out of the wall plate. The beam starts 3mm off the wall, and the trunk's elbow is 2.5mm away.
    - (c) Move the four pipes 10mm further from the wall. It moves their clips, elbows and the riser holes in the deck.
- **Recommendation:** (a). It is 143mm of tube, and nothing else changes. With 300 lb on its middle the tube bends at 26MPa, a tenth of what the steel takes. The deck still rests on 25mm of it.
- **To buy for (a):** 143mm of 1 × 1 × 0.120in A500 or A513 steel square tube, 1 piece. Zoro sells [6ft for $38.59](https://www.zoro.com/zoro-select-carbonsteelsquaretube-6ft-l-1in-w-htsq11120-72/i/G914563353/). Decision 86 needs a short piece of the same tube, so one length does both.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/101-near-end-beam.png`
- **Now:** built your way. The beam is where it was. The left wall plate and its shelf end at the long beam's face, as the right-hand corner plate does; the far one is cut the same, so the two are mirror images.
    - The plate is 70.8mm wide (it was 90mm). Both bolts stay where they were, 25.8mm from the cut edge.
    - Strength with 300 lb on the shelf's tip: plate 2.4 times what it needs, shelf 4.3, weld 3.1.
    - The plate outside the wall stays 90mm wide, so the wall is held as before.
    - The Blue trunk's elbow is still the nearest pipe, 2.55mm from the beam; the other three are 8mm away.

### 102. Film plane: the lower left corner meets fan B

- **Problem:** With the left side toward the pinhole, the tilt slide bar on the film's lower left corner runs into fan B's duct on the hinged panel. In 90 I told you that side was clear up to the rails' own limits. That was wrong: the end positions are clear, but the bar has to pass through the duct to get there.
- **What it costs today:** with no tilt, 17° of swing instead of 28°. With the bottom forward as well it drops quickly: 12° of swing at 10° of tilt, 8° at 20°, none at 40°. Full 28° swing works only with the right side toward the pinhole and no tilt.
- **Real or drawing:** Real.
- **Choices:**
    - (a) Leave the fan and keep the lower limits. They are already in the report and the manual, so the film is safe either way.
    - **(b) Raise fan B by 250mm**, from 700mm to 950mm above the floor. The bar then passes 147mm under the duct.
- **Recommendation:** (b). It gives the left side back everything the rails allow. The fan is not made yet, so it is only a change on paper: the hole in the band, the outside louver, the fan's box and cable, and its drawings.
- **Why 950mm:** I first proposed 810mm. The bar clears there, but at 40° of tilt with the bottom forward the film's frame still touches the fan's body. Heights tried, at the closest film position:

| Fan center above the floor | Frame to fan |
|---|---|
| 810mm | touches by 3mm |
| 850mm | just touching |
| 870mm | 2.6mm |
| 910mm | 5.9mm |
| **950mm** | **12.5mm** |
| 1,010mm | 20.3mm |

- **How high can it go?** To about 1,050mm, where the duct's flange reaches the wood strip along the top of the plywood band. At 950mm it ends 107mm below that strip, and 20mm to the side of the nearest steel tab.
- **To buy:** none.
- **Checked at 950mm,** on a trial copy with the fan, its louver, box and cable moved: no new contact with anything in the container; dark, with no straight line of light through the duct; the panel swings to transport without touching; and nothing stands in the air within 800mm of the fan or 480mm of the louver. The duct is the same one, so the airflow is too. The air comes in 250mm higher and still crosses up to fan A at 2,000mm.
- **Flat film:** still no nearer than 560mm, with either choice.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/102-fan-b-film-corner.png`
- **Checked again on 2026-12-26 with the whole moving film assembly,** in all 4,267 positions the rails allow:
    - **At 700mm** the frame is part of the clash, as you said: 645 positions touch, all with the left side toward the pinhole. The frame's left edge goes 10mm into the fan's body, and its corner plate 9.5mm. The slide goes 7mm into the end of the duct.
    - **At 950mm** nothing touches. The nearest is the frame's left edge, 12.5mm beside the fan's body.
- **Picture with the frame:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/102-film-frame-fan-b.png`
- **Your question, does the box need to be that deep?** No. You approved on 2026-12-26: duct 225mm deep instead of 300mm, fan left at 700mm.
- **Now:** built. The fan sits 75mm nearer the panel.
    - **Film:** nothing touches in any position the film can reach. The nearest is the tilt slide, 11.7mm from the fan's frame. The left side now swings as far as the rails allow: 28° with no tilt, 22° at 20°, 17° at 40°.
    - **Flat film:** to 330mm from the pinhole wall instead of 560mm. What stops it now is the buckle on battery 1's strap: it touches at 310mm.
    - **Order:** tilt and swing can be set in either order. The right side's limits are as before: filter F3 and the solar rest rail set them.
    - **Fan cable:** it now runs along the pinhole wall to its box, so the film clears it. The manual never told anyone to unplug it before the panel swings; it has a step for that now, and one for plugging it in again.
    - **Light and air:** still dark, with no straight line through the duct. The baffles stand 75mm apart, as wide as the gaps the air already passes beside them.
    - **Fan A** keeps its 300mm duct. 225mm would fit there too.
- **Picture as built:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/102-shorter-duct.png`

### 103. The pump cable

- **Problem:** Both pump circuits (C1, the corridor pumps; C2, the tray drain) leave the pump switch as one drawn cable. It goes in through the bottom of the fuse box, picks up its two black return wires inside, and leaves through the top. One gland each way, as agreed in 94. The parts list has no such cable, only single 12 AWG wires, and a round gland does not seal round four loose wires.
- **Choices:**
    - **(a) One 4-core cable, 14 AWG, about 10.3mm thick.** Its jacket is opened twice: inside the fuse box, where the returns join, and in the ceiling trunk above P-04, where C2's two wires turn off. No splices and no new holes.
    - **(b) Four single wires, each in its own gland.** That needs 21 of the small glands; the kit has 18. It also crowds the top of the box, which has 1mm between nuts now.
- **Recommendation:** (a). 14 AWG is right for the 15A fuse. The corridor pumps lose about 0.65V along the way at 5.2A, against 0.4V with 12 AWG.
- **Changes with (a):** the cable is drawn 8mm thick today, so its lane in the ceiling trunk needs about 2mm more room. The report's "12 AWG" for this run becomes 14 AWG.
- **To buy for (a):** 1 × round boat cable, 14 AWG 4-core, tinned copper, UL 1426, 30ft; outside about 10.3mm ([one maker's figure: 0.408in](https://www.awcwire.com/product/b6w14t-4)). Check that the kit's 3/8in glands close on 10.3mm.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/103-pump-cable.png`
- **Today's drawing of P-04's cable** leaving the shared one in the trunk (E83) is right with (a).
- **Now:** built. The cable is drawn 10.4mm thick; the lanes beside it on the board, the wall and in the trunk moved by up to 3mm to make room, and circuit A lies beside the others on the wall riser instead of behind them. The jacket is also off between the box's top gland and the riser, about 130mm: the turns there are too tight for a 10mm cable, and the four cores make them easily. `pump-cable-14-4`, 30ft, about $2.35/ft; two 12 AWG spools fewer (one red, one black). The reports and Sheets 1, 2, 4 and 5 say 14 AWG. P-02 has its own cable from the block (E83).

### 104. What the solar panels stand on

- **Problem:** The drawings show three plain rails and two posts that run 20 to 35mm into the panels. The parts list has a tilt kit per panel and a "ground base" with no sizes. The kit is made to be bolted to a roof. No drawing, report or manual step says what stops the wind lifting the panels.
- **How much wind:** at a 45mph gust, about 25kg of lift and 14kg of push on each panel. A panel with its kit weighs 14kg.
    - **Method:** wind pressure 0.613 × speed² (20.1m/s) = 248Pa, times a force factor of 1.2, on a panel of 1,262 × 764mm: 287N square to the panel at 30°.
    - **Checked against the US wind code**, ASCE 7-16, for a panel on the ground treated as an open sloping roof. Its factors at 30° are 1.8 for lift and 0.85 each for gusts, height and direction ([worked example with the code's table](https://skyciv.com/docs/tech-notes/loading/solar-panel-wind-load-calculation-asce-7-16/)). That gives 23kg of lift and 13kg of push, a little less than above.
    - **Hold with six bags:** 180kg in all, less 75kg of lift, leaves 105kg on the ground. At a grip of 0.5 that holds 52kg; the push is 43kg.
- **Choices:**
    - **(a) One frame:** the three kits bolted to two aluminum angles, 1-1/2 × 1-1/2 × 1/8in, 8ft long, laid along the wall. The three panels are 2,352mm wide together, so 8ft (2,438mm) covers them. Six 50lb sandbags on the angles hold it in gusts to 45mph. Above that, lay the panels flat or bring them in.
    - **(b) The same frame with ground stakes** in place of the sandbags. Lighter to carry, but no use on concrete or rock.
- **Recommendation:** (a). It works on any ground, and the bags can be filled on site.
- **Not wood:** Renogy says the kit is [not for wood or plastic](https://au.renogy.com/pages/rv-tilt-mount-brackets-faq), which move with heat.
- **To buy for (a):** 2 × 6061 aluminum angle 1-1/2 × 1-1/2 × 1/8in, 8ft; 6 × sandbag, 50lb size, empty; bolts for the kit's brackets, after its holes are measured (the maker does not publish them).
- **Kit sizes drawn:** Renogy's 50in kit: fixed brackets 50 × 1.97 × 0.98in (1,270 × 50 × 25mm), tilt legs 22.64 × 1.18 × 0.79in (575 × 30 × 20mm), 7.2lb ([Renogy's listing](https://www.renogy.com/collections/mounts-brackets/products/rv-tilt-mount-brackets)).
- **Assumed, not measured or published:** the 45mph limit is my choice; the grip of 0.5 between frame and ground; full 50lb bags; no shelter, and no speeding up of the wind, from the container; where the kit's holes are.
- **The manual** gets a step for the bags and the wind limit. The angles need a place to travel.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/104-solar-frame.png`
- **Now:** nothing changed.

### 105. The thumb screw beside the wall bolt

- **Problem:** you spotted it on film Sheet E7. On both left rails the near thumb screw's knob sat 8.2mm from the saddle's M12 wall bolt, and 1.4mm once backed out 10mm. It is worked by hand on every change to transport.
- **Real or drawing:** Real.
- **Approved:** the screw 25mm further from the pinhole wall, with its thread in the rail moved the same. The triangular side gusset becomes a plain plate, 100 × 50mm, same thickness.
- **Now:** built. The knob has 21.2mm to the bolt when tight and 17.8mm when backed out 10mm.
- **Checked:**
    - **Panel swing:** more than 40mm past the knob and the plate.
    - **Lifting out:** both rails lift off their dowels and come away. The upper one still clears the container's top side rail.
    - **Film travel:** nothing touches. The rollers stop short of the screw's tip, as before.
    - **Plate:** the hole is 17.7mm from the nearest edge. Both plates still come from the door header plate's offcut, ripped down the middle. That leaves 1.6mm for the saw cut, so use a bandsaw. If a wider cut takes a millimeter off the height, it does no harm.
    - **Weld:** the bead along the bottom must stay flat where the knob turns. Sheet F9 says so.
    - **Far thumb screws:** nothing within 60mm of the knob except the joint it holds.
- **Manual:** no change to the steps; only the plate's name.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/105-thumb-screw.png`

### 106. Fan voltage and airflow

- **Problem 1, voltage:** the fans are rated 10 to 13.2V ([Orion data sheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf)) and run straight off the battery.
    - The battery's manual asks for charging at 14.6V, and its own protection cuts off at 15.0V (Renogy manual, on file).
    - The solar charger's factory setting is 14.4V, then 13.8V to hold ([Victron](https://www.victronenergy.com/upload/documents/Datasheet-SmartSolar-charge-controller-MPPT-100-30-&-100-50-EN.pdf)). The shore charger's lithium setting is 14.2V, then 13.5V.
    - So the design figure is 14.6V. Even the holding voltage is over the fans' limit.
    - The fans run in daylight whenever someone is inside, so they do run while charging. As designed they cannot.
- **Problem 2, airflow:** the present fans move an estimated 128 to 144 CFM, 8.7 to 9.8 air changes per hour. The target is 10.
- **Problem 3, found on the way:** neither fan has a switch, though the manual switches them on and off (E105).
- **Real or drawing:** Real, all three.
- **Choices:** (a) to (c) use one small converter per fan, so one failure does not stop both.

| | (a) 12HHB fans | (b) 24HHB fans | (c) present 12HB fans |
|---|---|---|---|
| Converter, one per fan | Orion-Tr 12/12-9 | Orion-Tr 12/24-5 | Orion-Tr 12/12-9 |
| CFM, estimated | 150 to 169 | 152 to 170 | 128 to 144 |
| Air changes per hour | 10.2 to 11.5 | 10.3 to 11.6 | 8.7 to 9.8 |
| Noise, per fan | 56 dBA | 56 dBA | 52 dBA |
| Load on the converter | 4.2A of 9A | 2.1A of 5A | 1.9A of 9A |
| Heat from both converters | 15W | 14W | 7W |
| Three prints, cooling month (now 1,238 Wh) | 1,675 Wh | 1,667 Wh | 1,282 Wh |
| Solar left over in the worst month (now 1,253 Wh) | 816 Wh | 824 Wh | 1,210 Wh |
| No sun, one battery (now 1.0 day) | 0.7 day | 0.7 day | 0.9 day |
| Fuse before and after each converter | 10A, 10A | 10A, 5A | 10A, 10A |
| Voltage lost on the way to fan B | 0.7V | 0.35V | 0.3V |
| Extra cost, fans and converters | about $79 | about $70, single-fan price not seen | about $128 |

- **(d) a fan rated to 14.6V in the same frame:** I found none. The widest range I found is 6 to 14V (Comair Rotron); Sanyo Denki stops at 13.8V. An older Orion sheet gave these same fans 8 to 14V.
- **Fuses and wire:** the 5A fuses on circuits A and B go up to 10A; the 12 AWG wire is thick enough. The second fuse is needed because a shorted converter gives up to 32A, too much for fan B's 16 AWG coiled cord.
- **Starting:** Orion gives no starting current. The converter allows 12.5A for 10 seconds (6.3A for the 24V one), about three times what one fan runs at.
- **Electrical noise:** the converter meets the household emission standard, and its output ripple is 2mV. Nothing on this bus is sensitive to it.
- **Space:** one 408 × 200mm ply board on the bare wall to the left of the solar + cable as you face the panel, its bottom edge 1,640mm above the floor. Nothing has to move.
    - My first picture had the board further right, over the pull-switch cable and one of its clips. That spot does not work: the clip would be out of reach, and the two converters would have no room for air.
    - The board's right edge now ends 6mm short of the pull-switch cable's clip. The solar + cable passes in front of the board, 35mm off its face. Both cables and their clips stay in reach.
- **Air round the converters:** this converter's guide asks only for a cool, dry and ventilated place ([Victron](https://www.victronenergy.com/upload/documents/Manual-Orion-Tr-isolated-DC-DC-converters-EN-FR-NL-ES-IT-DE.pdf)). The guide for Victron's
  similar charger asks for 100mm above and below, upright, terminals down ([Victron](https://www.victronenergy.com/media/pg/Orion-Tr_Smart_DC-DC_Charger_-_Isolated/en/installation.html)); I used that. The two stand side by side, with 128mm free below and open wall above.
- **Switches:** both in a small box at the left end of the same board, 1.7m above the floor, 1.6m above the near walkway's deck, with nothing in front of them.
- **Fan wires:** they run from the riser to the board between the two cables: in front of the pull-switch cable, behind the solar one. I checked that space is free, but the wires are not drawn in the 3D model yet.
- **Fuse places:** both fans stay on the main fuse block, which an E-stop cuts. The free place in the new battery-side block is not for them: it stays live.
- **Recommendation:** (a), set to 12.8V, with a small switch per fan on the converter's own on/off terminal. If you would rather hear the airflow result first, (c) uses the same converters, and only the fans change later.
- **To buy for (a):** 2 fans OD172SAP-12HHB ([$92.85, Onlinecomponents](https://www.onlinecomponents.com/en/productdetail/orion-fans/od172sap12hhb-49233505.html)) in place of the 2 at $116.88; 2 converters ORI121210110 ([$63.75, US Solar Supplier](https://ussolarsupplier.com/products/victron-energy-orion-tr-12-12-9a-110w-isolated-dc-dc-converter-ori121210110)); 2 fuse holders with 10A fuses; 2 small switches.
- **Everything else on the 12V bus, against 14.6V:**

| Load | Limit | At 14.6V |
|---|---|---|
| Battery contactor | 9 to 16V | Fine |
| Cooler's inverter | 9.2 to 17V ([Victron](https://www.victronenergy.com/media/pg/Inverter_VE.Direct_120V_-_HW15/en/technical-specifications.html)) | Fine |
| LED dimmers | 12V or 24V | Fine |
| Pumps, all five | Sheet says "12 VDC nominal", no upper limit | Ask the maker |
| Two light relays | 12V coil, no upper limit on the sheet | Ask the maker |
| White LED strips | 12V, no range published | Ask the maker. They will run brighter and hotter |
| Red safelight strips | 12V, no range. The maker says 12V strips suit a vehicle's 12V system | Probably fine, but brighter: do the safelight fog test while the battery is charging |

  There is no solenoid valve and no water level sensor in the parts list.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/106-fan-supply.png`
- **Your answers:** (a), the 12HHB fans at 12.8V. The separate wall board is dropped: the converters go on the electrical panel, made 248mm taller, and the switches go where a 1.8m person reaches them from the deck. This replaces **Space**, **Switches** and **Fan wires** above.
- **Now:** built, in both 3D models, on the drawings (Electrical Sheets 1, 2, 3, 5, 7 and 10, and a new Sheet 11 for this part) and in the reports, the manual, the costs and the energy table.
    - Converters: side by side on their own plywood cross-member at the top of the panel, 110mm above the solar charger. Terminals and voltage screws 1.57m above the deck: set once with a meter, from a step if you need one.
    - Switches: FAN A and FAN B on a small steel plate in the fascia below switch 4, 0.845m above the deck and 71mm to the side of the E-stop's plate.
    - Solar charger, 40mm higher. Checking the room above it, I read [Victron's manual](https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/installation.html): 100mm of free air above and below (it had about 70mm below), a surface that can't burn (it was on plywood), and guarded terminals (they were bare). Now it has 100mm below and 110mm above, a 1/8in aluminum sheet behind it from a left-over, Victron's own terminal cover, and a green wire to the container.
    - Its terminals were drawn wrong, the solar wires going in through its back. They are now in one row underneath, as on the real unit, with the wires rerouted.
    - Fuses: 10A before and after each converter. The second ones sit between the converters.
    - Black tape goes over each converter's green light. The maker doesn't say whether it goes out with the switch.
- **What I measured:** the film touches nothing in 341 positions. The nearest it comes to the new top part is 157mm, to the raised solar charger with its cover 128mm, and to the fan switches 175mm, all with the film flat and fully forward. The swinging panel passes 976mm away. The plywood still fits on 5 sheets. The panel gains about 3.2kg.
- **Not proven, now on the build checkpoints:** whether Victron accepts its charger above a sealed lithium battery, and where it measures the 100mm from (its cover hangs 37mm into that space); whether the #14 screws fit the charger's slots; the fans' starting current; that the small switches make good contact at the converter's tiny signal current; the converter's hole spacing, which I scaled from a photo.

### 107. The grating clip beside the film

- **Problem:** the film's bottom right tilt slide passes 1.8mm beside the clip at X4549, Yd 1311 on the right walkway. The clip's maker gives no sizes, so that is too little.
- **Real or drawing:** Real.
- **Your answer:** move that clip 6mm inward.
- **Now:** built, at X4542.6. The slide passes it at 7.8mm (471 film positions).
    - The rivet nut stays clear of the beam: its flange stands 9.6mm inside the side wall's inner face.
    - The screw drops through the middle of the grating's opening, about 12mm from the bar on each side. The clip still bears on the same two bars.
    - The next clip, 35mm away, belongs to the center section and has not moved.
- **That next clip** has since moved the same 6mm (112).

### 108. How much of the picture the pinhole lights

- **Problem:** the pinhole sits at the bottom of a 100° countersink in the 5mm carrier. The countersink passes full light to 52° from straight ahead, half at 56° and none past 60°. The corners of the picture stand further out than that as soon as the film comes forward.
- **Real or drawing:** Real. Today's reports allow for the racked-back film only, where the corners stand at 46° and everything is lit.
- **What I measured,** on the real parts (carrier, plates, wall, star knobs, panel and film frame). "Dimmed" is less light than a bare pinhole would give there:

| Film position | As drawn: no light / dimmed | B, 120° countersink | C, 120° and knobs clear |
|---|---|---|---|
| Square, racked back | 0% / 0% | 0% / 0% | 0% / 0% |
| Square, Yd 1400 | 0% / 19% | 0% / 0% | 0% / 0% |
| Square, mid-rail (Yd 1181) | 10% / 23% | 0% / 7% | 0% / 5% |
| Square, fully forward | 90% / 4% | 87% / 3% | 85% / 4% |
| Swing 12°, center at mid-rail | 17% / 9% | 14% / 3% | 13% / 2% |
| Swing 28°, center at mid-rail | 25% / 4% | 23% / 2% | 21% / 2% |
| Tilt 40°, center at mid-rail | 18% / 14% | 15% / 3% | 13% / 3% |

- **How far back the film must stand, square:** as drawn, full light everywhere from about Yd 1770 back, and no black corners from Yd 1380. With 120°: Yd 1360 and Yd 1200.
- **Tilted or swung film gains most from rolling back,** which the manual already allows after the angles are set. With the center as far back as the rails let it go:
    - tilt 20° or swing 12°: no black, as drawn; 1% and 6% dimmed. With 120°: all lit.
    - tilt 40°: 3% black as drawn, 1% with 120°. Swing 20°: 11% and 8%.
- **What still limited it at 120° (changed by decision 158: now the carrier alone):** the star knobs from 53.5° on the diagonals, then the cut in the container wall at 60.5°. A wider countersink than 120° gains nothing without a bigger hole in the wall.
- **Natural fall-off is separate.** Even a bare pinhole gives the mid-rail corners about 4% of the light at the center, against 23% when racked back. No holder changes that.
- **The panel is not the limit.** Its parts stand outside the lit area in every position, so decision 106 takes nothing from the picture.
- **Options:**
    - **A. Say it, change nothing.** The film plane report and the manual give the depths above. Tilts and swings are used rolled back.
    - **B. A 120° countersink, and say it.** The carrier's hole widens from Ø15 to Ø20 at its outer face; the shim, its Ø3 hole and every other part stay. 120° is a stock countersink angle. One line in the parts' safety test needs rewriting, as it now demands that the knobs stand outside the whole cone.
    - **C. As B, with the star knobs moved out or replaced by lower ones.** It gains 1 to 2% of the picture and needs a new ring, seat plate and knobs.
- **Recommended:** B. It costs one different cutter and lights nearly the whole picture at mid-rail.
- **OK to widen the countersink to 120° and put the film depths in the reports and the manual?**
- **Now:** built as B. The countersink is 120° (Ø20 at the outer face) in the definition, the sheets, the parts list and the reports; no cost change.
    - The coverage picture is a registered sheet, `docs/assets/image-coverage.png`: nine film positions, the depths for a whole picture and a table for tilts and swings rolled back. It is in the pinhole disc holder report §4, cited from the film plane report, and in the gallery. The depths are in the manual beside the tilt and swing limits.
    - Depths, rounded to the safe side: full light everywhere from Yd 1370 back, no black corners from Yd 1200. Rolled back, tilt up to 30° or swing up to 12° is lit all over.
    - **Does the electrical panel shade the film? No,** at none of the 13 positions traced. Its nearest part, the main switch's knob, stands 63° off the axis, about 1° outside the light in that direction. The 0.1% lost with the film fully forward is the recycled-water pipe below the pinhole.
    - `line-of-sight.png` looked as if it did, because its side view showed the panel over the cone. The panel is now drawn dashed behind the cone with its distance to the side (201mm), and the plan shows the limit of the pinhole's light for a film rolled forward.
    - `image_light.py` now fails if any position lights less than this, or if the stored maps behind the sheet are out of date.

### 109. Real elbows are longer than the short steps in the pipes

- **Problem:** a ½in elbow reaches 31.8mm from its center to the face of its hub, so two on one straight need 63.6mm between corners. 29 straights in 16 lines have less, and one elbow stands 61mm from a tee that needs 64mm.
- **Real or drawing:** Real. The models draw an elbow as a bend in the pipe, without its hub, so no clash showed. The old pipe check allowed 42.6mm. Decision 92 was the same fault under the right walkway, and that one is fixed.
- **Where:**

| How short | Straights | Lines |
|---|---|---|
| 5 to 7mm (57 to 59mm, needs 63.6) | 10 | The loops over the IBC-3 and IBC-4 caps (recycle, waste, both draws); tray sump to P-04, both turns; DV-02 waste, first turn; filter F3 to SV-01 |
| 11 to 14mm (50 to 52mm) | 3 | SV-01 to DV-01; DV-02 waste at tote height; blue trunk's turn down to the tray |
| 19 to 41mm (23 to 45mm) | 9 | P-05 to X3 (two), P-03 to X4, X1 fill (two), DV-01 recycle, IBC-3 draw to its tee, DV-02 feed to F1, DV-02 waste behind the skid |
| Last elbow too near a port or cap | 7 | F3 outlet (two), ACC-01 in and out, both cap elbows on the lower totes, blue trunk's first elbow |

- **Options:**
    - **A. Longer steps.** Move one lane of each pair so the corners stand 64mm apart. No new parts. Easy for the first group; the corridor boards have no room for all of the third.
    - **B. Two 45° elbows in a step.** They fit a step of 36mm or more and take the same length along the pipe. The elbow is the 417-005 already on the parts list for 97.
    - **C. Union or street elbows.** A street elbow saves the pipe between two hubs. I have no maker's size for the 90° one.
- **Recommended:** A for the first two groups, B for the three plain steps in the third (X1 fill, IBC-3 draw, P-05, whose other short straight then has room too), and a drawing from me for each one left over.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/109-elbows.png`
- **Now:** built where it fits (2026-12-27). Of the 30:
    - **15 fixed.** Lanes moved 3 to 14mm at the tote caps, the tray sump, the P-01 suction and the blue trunk's turn down to the tray; two 45° elbows in the three plain steps. The pump board has a small notch at its far edge for the P-05 pipe, and the rear panel's X3 hole is Ø31 instead of Ø27.
    - **2 were not real.** The pipe only changes its name there, in the middle of a straight.
    - **13 are left,** in questions 121 to 123. Two of them, on either side of the sample tap SV-01, were in the group to move by a few millimeters. Both would move the tap: forward, the film frame touches its handle at full swing; sideways, it is your choice (122).
- **The check is stricter now.** `line_check.py` also tests each 90° elbow's hub, 31.8mm long and 27.8mm wide, against everything around it. That found what is in question 124.
- **Cost:** $1 less: six 90° elbows swapped for 45°.

### 110. Rivets over the open ends of the bay's corner posts

- **Problem:** the bay's roof and floor sheets are riveted to the cage every 60mm. Six of those rivets stand over the open end of a 2in corner post, where there is nothing to grip.
- **Real or drawing:** Real. The drawings place the rivets by even spacing from the corner.
- **Options:**
    - **A. Move each 19mm along, onto the rail beside the post.** The first rivet is then 59mm from the corner instead of 40mm. Same count.
    - **B. Weld a cap plate on the posts.** Four small plates and their welds, to keep the spacing.
- **Recommended:** A. The sheet is held on both sides of the corner within one normal spacing.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/110-corner-rivets.png`
- **Now:** built as A (2026-12-27). The first rivet of each row is 59mm from the corner, the next 41mm further on. All six now grip the rail.

### 111. The clevis screws end level with their locknuts

- **Problem:** each film corner's clevis is held by two M6×20 screws through 14.1mm of metal into a 6mm nylon locknut. The screw ends level with the top of the nut. A nylon locknut should have a thread or two showing, or the nylon may not grip.
- **Real or drawing:** Real, measured on the parts. The next size, M6×25, stands 4.9mm out and comes within 1.1mm of the rod end's rubber boot at 28° of swing.
- **Options:**
    - **A. M6×25 (92125A242) cut to 22mm.** 1.9mm out of the nut, 3.9mm clear of the boot. Eight cuts.
    - **B. M6×25 as bought.** No cutting; 1.1mm to a soft boot.
    - **C. Leave it.**
- **Recommended:** A.
- **Your answer:** B, for now: M6×25 as bought.
- **Now:** built. 92125A242, 8 of a 25-pack at $8.56, stands 4.9mm out of the nut and 1.1mm from the boot at 28° of swing. The [build checkpoints](build-checkpoints.md) say to watch that gap at the first full swing. The side boards keep the M6×20 pack to themselves. $9 more in all.

### 112. The second grating clip beside the film's tilt slide

- **Problem:** 107 moved one of two clips that stand 1.8mm from the film's bottom right tilt slide. The other (X4549, Yd 1276, on the center grating piece) is just as close.
- **Real or drawing:** Real. A clip set a little out of place would rub the slide.
- **Options:**
    - **A. Move it 6mm inward on its beam,** as in 107. It then clears by about 7.8mm.
    - **B. Leave it,** and check the gap when the clips are fitted. The checkpoint list asks for that now.
- **Recommended:** A. Same screw, same beam, one hole moved.
- **Your answer:** yes.
- **Now:** built, at X4542.6, Yd 1276. In 205 poses, flat, tilted and with the right side swung forward, the film clears every grating clip by 7.8mm or more.
    - Its screw still drops through the middle of the grating's opening, and the clip bears on the same two bars.

### 113. The gasket ring round the light trap's opening

- **Problem:** the report seals the housing to the panel with a ring of the panel's foam strip round the opening (seal path 5). On the real parts the ring presses on nothing.
- **Real or drawing:** Real. With the ring taken out, the light test of the door end stays dark with the drum at 0°, 90° and 220°.
- **Options:**
    - **A. Leave it out.** 5.47m less strip. Four rolls (30.5m) then do for the remaining 27m or so, one roll fewer: $58.33.
    - **B. Keep it,** and give it something to press on. That needs a new flange round the opening.
- **Recommended:** A. After the change the light test runs again at all 8 drum positions.
- **Your question: does light get in without it?** No. I ran the light test of the whole door end with the ring taken out, at all 8 drum positions (0°, 40°, 90°, 140°, 180°, 220°, 270° and 320°). All 8 stay dark.
- **What stops the light at that joint once the ring is gone:** solid parts, not a seal. The housing is riveted to the panel over a sealant bead, its roof cap closed with a silicone bead, so there is no gap at the opening for a ring to close. The gap that does need a seal is further out, between the panel and the door frame. That is the job of the panel's own strips, the cut seals and the header plate (seal paths 1, 2 and 4), and they stay. The way through the drum is closed by its side, end and beam seals, which stay too.
- **Is the ring a second line of defense?** No. I pulled the panel's outer strips 5mm back from the frame, as if the panel were badly latched, with the drum at 0° and 90°. Light then comes in over the top of the panel (Z2272), and it does so just the same with the ring in place. The ring presses on nothing, so it can't back the strips up.
- **Can the test see a missing seal?** Yes. With the drum's side seals taken out as well, it finds the light at once.
- **What it can't tell:** it takes every bead and joint of 3mm or less as sealed. The dark check inside the container (manual, 1.8) settles that on the real thing, with or without the ring.
- **Now:** built. The ring is out of the 3D models, the report, the weights and the costs.
- **OK to leave the ring out?**

### 114. What stays on during the exposure

- **Problem:** the manual never switches the safelight off before the shutter opens, three documents disagree about the cooler, and only the two fan converters' lights are taped.
- **Real or drawing:** Real, in the written procedure. No part moves, and nothing is bought: the tape and the red headlamp are already on the parts list.
- The three parts can be answered separately. Line numbers are today's.

**Part 1. The safelight**

- **Now:**
    - `operating-manual.md:373`, 2.2.1: "Switch ON the **safelight** (circuit D, electrical panel). **Red only.**"
    - `operating-manual.md:432`, 2.6.4, the last step before the exposure: "Switch OFF **fans A and B** at their switches: they stay off for the exposure."
    - `operating-manual.md:491`, 4.1.2, on coming back in: "Switch ON the **safelight** (circuit D). **Red only.**"
    - `electrical-report.md:50`: "Loading phase only (~45 min)". `daily-consumption-report.md:41` counts 0W for the exposure.
- **Conflict:** 4.1.2 switches on a light that nobody switched off. The energy table takes it as off. The manual also never tells the operator to leave before opening the shutter.
- **What red light does:** by the project's own sources, nothing the print should show. A red safelight is listed as safe, and the sensitizer's response falls to near zero by 500nm ([Photosensitive Plane Options §3.5](photosensitive-plane-options.md)); the strips are 620nm.
    - The useful light is 320 to 410nm ([Chemistry and Toxicology §2.1](chemistry-toxicology-report.md)). Ware works out an efficiency of 0.65 at 365nm and only 0.03 at 420nm ([*Cyanomicon* p331](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf)). He gives no figure for red, and lists a poor safelight among the causes of fog (p246).
    - So "off" is a precaution. It also saves 24 Wh a print, and it is the state the light-leak inspection (1.8) tests.
    - No test of the safelight itself is written down anywhere, though 106 refers to one.
- **Options:** **A.** Off, and the operator leaves by the red headlamp. **B.** Leave it on, and count it in the energy table.
- **Recommended:** A.
- **New text, manual:**
    - 2.2.1 becomes: "Switch ON the **safelight** (circuit D pull chain, at the ceiling above the near walkway). **Red only.**" The chain is there, not on the electrical panel.
    - After 2.6.4, new steps:
        - "2.6.5 — Check the **white light** (circuit F) is OFF."
        - "2.6.6 — Put on the **red LED headlamp** and switch it on."
        - "2.6.7 — Switch OFF the **safelight** (circuit D): it stays off for the exposure."
        - "2.6.8 — Leave through the **drum**. Take your phone and the headlamp out with you."
    - 4.1.1 becomes: "Enter through the **drum** with the **red LED headlamp** on." 4.1.2 stays: that is where the safelight goes back on.
- **New text, elsewhere:**
    - `electrical-report.md:50`: "Loading, and from coming back in until the first wash; off for the exposure".
    - `build-checkpoints.md`, a new row in Checkpoint 6 (check, procedure): "Safelight does not fog the coat | Coat a scrap of muslin, cover half, leave it 60 minutes under the safelight with the battery charging, wash it: both halves must look the same".
- **OK to switch the safelight off, with these steps?**

**Part 2. The cooler**

- **Now:**
    - `operating-manual.md:477`, 3.3.2: "Below 11.8V: switch off the **evaporative cooler**." So it is running.
    - `ventilation-report.md:183`, the exposure row: "OFF or standby".
    - `daily-consumption-report.md:41`: "**Exposure** (fans and cooler off)", 0W. `calculate_energy_budget.py:119` says the same.
    - `electrical-report.md:51`: "Continuous during operation".
- **Conflict:** on, off, and a "standby" that nothing defines. The nearest real thing is the cooler off with its inverter left on: 6W, or 1W in the inverter's ECO mode, where its green light blinks ([Victron](https://www.victronenergy.com/media/pg/Inverter_VE.Direct_120V_-_HW15/en/technical-specifications.html)).

| During the exposure | On | Cooler off, inverter on ("standby") | Both off |
|---|---|---|---|
| Light path | Dark: the duct stays connected and its box has two 180° turns. The inverter's green light is on | Same duct. The inverter's light is on | Same duct. No inverter light |
| Movement | Air blows into a closed room with both fans off. Muslin that bulges 10mm shifts the picture there about 5mm halfway out to the side, 7mm three quarters of the way | Still air | Still air |
| Humidity at the muslin | On the report's 42°C, 15% day the cooled air comes in at 24 to 27°C and about 60 to 80% humidity | Drifts back to the day's | Same |
| Temperature inside | Held at 25 to 32°C | Rises. It would settle 10 to 15°C higher, 35 to 47°C on the hottest days; nobody has worked out how far it gets in 37.5 minutes | Same |
| Battery, each print | 58 Wh | 4 Wh | None |
| Three prints a day | 1,849 Wh, not 1,675 | About 1,686 Wh | 1,675 Wh |
| Solar left over in November, 3 or 4 prints | 642 or 61 Wh, not 816 or 293 | About 805 or 278 Wh | 816 or 293 Wh |
| Two batteries, no sun | 1.3 days | 1.4 days | 1.4 days |

- **What decides it:** movement. The bulge sizes are examples; the real draft has not been measured. Humidity does not: Ware finds it has "very little effect" on printing (*Cyanomicon* p182), though the manual's fault table blames uneven humidity for uneven color. Warmth does not hurt the coat either: he dries paper at 40°C (same page). Nobody is inside.
- **The catch:** the manual says not to enter above 40°C, and the inverter's switch is inside. If the cooler is switched off with that switch, a hot container has to be entered to cool it again.
- **Recommended:** the middle column. Switch the cooler off at its own control, outside, just before the shutter opens, and on again as soon as it closes. The inverter stays on, with its light taped (part 3).
- **To check when it arrives:** that the cooler has its own off switch. I have no maker's manual for it; the ventilation report has it run "on LOW". If it has none, unplug it at the power panel.
- **Found on the way:** 1.5.18 and 3.3.1 read the battery voltage "on the MPPT display". The solar charger has no display: it shows voltage in the VictronConnect phone app ([Victron](https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/monitoring.html)). During the exposure the operator is outside, and I can't say whether the signal gets through the steel. With everything off there is little left to watch.
- **New text, manual:**
    - 1.5.18: "Read the battery voltage in the VictronConnect app: 12.6–13.2V."
    - 3.2 becomes:
        - "3.2.1 — Check both **drum-panel cam latches** are engaged."
        - "3.2.2 — Switch OFF the **evaporative cooler** at its own control: it stays off for the exposure."
        - "3.2.3 — Set the timer."
        - "3.2.4 — Open the **pinhole shutter** from the exterior handle."
    - 3.3, both steps replaced by one: "3.3.1 — Stay outside until the **shutter** is closed: the lights, fans and cooler are all off."
    - After 3.4.2, a new step: "3.4.3 — Hot weather: switch ON the **evaporative cooler** at its own control."
- **New text, elsewhere:**
    - `ventilation-report.md:183`: "OFF, at its own control" in place of "OFF or standby".
    - `electrical-report.md:51`: "In a cooling month, whenever someone is inside and for the pre-cooling; off for the exposure".
    - `daily-consumption-report.md:41`: no change. The inverter's 4 Wh a print is under 1%.
    - `build-checkpoints.md`, a new row in Checkpoint 6: "Heat during an exposure | Cooler and fans off, container closed for 40 minutes on a hot day: read the thermometer before and after: below 40°C". If it is hotter, run the cooler before going in.
- **OK to have the cooler off for the exposure, switched outside?**

**Part 3. Lights on the pinhole wall**

- **Then (before 115 was built):** the light check in the operating manual looked at the two **fan converters** only: no green light past their black tape. `build-checkpoints.md` had the same two only.
- **Conflict:** three more units on the electrical panel have lights, and nothing covers them. I traced straight lines in the 3D model from the front of each to the film, racked back and well forward:

| Lit part | Its lights | Powered during the exposure? | Can the film see it? | What to do |
|---|---|---|---|---|
| Solar charger | Blue, green and yellow | Always: it is wired ahead of every switch, and the sun is out | Yes, nearly all of the film | Tape |
| Cooler inverter | Green power, red alarm, both on its upper end | Yes, with part 2 as recommended | Partly: up to a third of the film | Tape |
| Shore charger | A row of status lights | Only with shore power plugged in | Partly: up to 57% of the film, past the edges of the panel's cover board | Tape |
| Fan converters, two | Green, one each | Their switches are off; the maker doesn't say if the light goes out | Yes, all of it | Taped already (106) |
| Safelight and white light | Red, white | No, with part 1 | Yes | Off |

- **Nothing to do:** the battery switches, E-stops, fan switches, fuse blocks, relays and battery show no light on the sheets I have. The contactor has only an output for a separate light, which we don't buy. The in-line GFCI is outside.
- **To look at on the real units:** whether the inverter's GFCI outlet has a light of its own, and whether the thermometer's screen lights up.
- **How much it matters:** green, yellow and red are colors the coat hardly sees. The solar charger's **blue** light is the one near its range. Victron gives no brightness for it, so I can't work out the effect; it is small, but it shines all through the exposure and tape costs nothing.
- **Options:** **A.** Tape all of them. **B.** Switch off what can be switched off. The solar charger can't be, so B needs tape too.
- **Recommended:** A, as for the converters. Fold one end of each piece so it lifts: the inverter's red alarm and the chargers' fault lights sit under it.
- **New text, manual:**
    - 1.8.6: "Look at the **electrical panel**: no light may show past the black tape on the two **fan converters**, the **solar charger**, the **inverter** and the **shore charger**. Have the fans running, the inverter on and shore power plugged in if you use it. If a light shows, renew the tape."
- **New text, `build-checkpoints.md`,** a row after line 136: "Other lights on the electrical panel | Solar charger charging, inverter on, shore charger plugged in, room dark: a flap of black gaffer tape over the lights on each | No light shows | | A second layer of tape".
- **OK to tape these three as well?**
- **Answered on 2026-12-27:** parts 1 and 2 yes; for part 3 something better than tape. That is decision 115.

- **Now:** parts 1 and 2 written in on 2026-12-27, as above: the manual, the Alternative Process steps made from it, the two reports, the ventilation sheet's table and three rows in the build checkpoints (safelight fog test, heat during an exposure, the cooler's own switch). The "Now" lines above quote the text as it was before. Part 3 is built with decision 115.
- **Also found:** the two light dimmers on the parts list (`led-dimmer`) are not in any 3D model or drawing. They sit after the light relays, so they are dead when the lights are off, but they need a place.

### 115. Hiding the lights on the electrical panel

- **Problem:** five units on the electrical panel have lights the film can see. You asked for something better than tape over them.
- **Real or drawing:** Real.
- **Can they be switched off instead?** From the makers' documents:

| Unit | Its lights | A setting to turn them off? | Another way | Film that sees them |
|---|---|---|---|---|
| Solar charger | Blue, yellow, green, low on the front | None in the [settings](https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/configuration-and-settings.html). It blinks blue even with no sun | None: it is wired ahead of every switch | 80 to 97% |
| Cooler inverter | Green and red, on the end that faces up | None. ECO mode makes the green one blink | Dark when switched off, also through its [remote on/off terminals](https://www.victronenergy.com/media/pg/Inverter_VE.Direct_120V_-_HW15/en/installation.html) | 10 to 34% |
| Shore charger | A row across its face | None found | Pull the shore plug | Up to 57% |
| Fan converters, two | One green light each | None found | Their switches are off, but the maker doesn't say the light goes out | 93 to 100% |

- **Options:**
    - **A. Five small black hoods, fixed for good.** The solar charger and the two converters each get the same little pocket, 24mm wide, 38mm tall and 22mm deep, closed at the front, sides and bottom and open at the top. The inverter gets a 23mm collar, 32 × 18mm, round its lights. The shore charger gets a flat screen, 132 × 180mm, screwed behind the lower edge of the panel's cover board, with one side bent back.
        - The operator can look down into the three pockets. The film can't: in straight lines from every light it sees none of them, square (racked back and fully forward), tilted 40° either way or swung 28° either way.
        - What light leaves goes up to the ceiling, which is painted matte black.
        - Nothing to do before an exposure, and nothing to forget.
    - **B. One lift-off cover** over the solar charger and both converters, 386 × 408 × 107mm, notched round the shore cable, open at the top and bottom for air. It goes on before each exposure and comes off afterwards. The inverter and the shore charger are too far down for it and still need their hood and screen. It hides the alarm lights too, and shuts in the charger's heat while the sun is out.
    - **C. Switch off what can be switched off.** A small switch on the outside power panel, wired to the inverter's remote terminals, turns the inverter and the cooler off from outside. The shore plug is pulled for each exposure. The solar charger and converters still need their three hoods. It needs a new hole and a sealed switch in the power panel.
- **Moving a unit** doesn't help: the film spans the whole length opposite, so anywhere on this wall it sees them.

| | A | B | C |
|---|---|---|---|
| Steps for each exposure | None | Two | Two, outside |
| Film passes the solar charger at | 108mm or more (128mm now) | 94mm or more | 108mm or more |
| Maker's 100mm of cooling air | Kept: nothing goes above or below a unit | Open top and bottom, but boxed in | Kept |
| Fuses and switches | All clear | The converters' fuses and voltage screws are behind it | All clear |
| Cost, my estimate, no part picked yet | About $25 to $45 | About $60 to $100 | About $50 to $85 |

- **Recommended:** A. It is the only one that works without the operator. C can be added later if the cooler turns out to have no switch of its own (114, part 2).
- **How they fix on:** folded from thin aluminum, painted matte black. The pockets and the collar stick to the units' cases with permanent double-sided mounting tape, so no maker's case is drilled. They cover about a tenth of a converter's face.
- **To check on the real units:** where each light really sits. I took the places from the makers' pictures, so the hoods are cut after the units arrive. The shore charger's manual asks for good ventilation and gives no figure, so feel it after an hour's charging with the screen on.
- **In the manual,** the hoods replace the converters' tape, and the panel's light check is now: no light may show from where the film hangs.
- **Found on the way:** the inverter's battery terminals are drawn on the wrong side (E113). The real ones are on the side towards the cargo doors, so its lights sit clear of the cables. The collar was tested with the lights where Victron shows them.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/115-panel-lights.png`
- **Built (2026-12-27), option A.** Drawn on the new electrical Sheet 12, in the 3D model, the parts list, the manual and the build checkpoints. What came out differently from the text above:
    - **Inverter collar:** 25 × 16mm and 23mm tall, in place of 32 × 18mm. I had left the 18mm backboard out when I placed the lights; they stand 17mm further out than I said. The narrower collar fits between the on/off switch, the edge of the case and the cooler's cord (3.4mm to the cord). It has one taped lip, which covers a few of the inverter's air slots.
    - **Shore charger screen:** 132 × 185mm. Its 2 screws go in from the room, through the cover board, in place of from behind. With screws from behind, the cover board could not come off, because the screen hangs behind the outlet box. Undo the 2 screws and the board comes off; the screen stays.
    - **Solar charger pocket:** the real case steps down about 2mm and rounds off at one side. The 3D has a plain box, so that hood's walls are left long and trimmed to the case.
- **Measured again on the built parts:**

| Check | Result |
|---|---|
| Film that sees the lights, with the hoods: square (two depths), tilted 40° either way, swung 28° either way | 0.0% for all five units, in straight lines |
| Film's closest pass to the solar charger's hood, 39 positions | 108mm (128mm to the bare charger) |
| Closest pass to the other four hoods | 135mm or more |
| Cooling air | The three pockets stay inside the outline of their unit, so nothing is added above or below it. The screen stands 21mm in front of the shore charger, open at the bottom and one side |

- **Tape:** 3M VHB 5952, good for [93°C for days or weeks](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8651/3m-vhb-tape-595.pdf). The solar charger is rated for air up to 60°C. Victron gives no figure for its case, so measuring the case is a build checkpoint.
- **To price:** `panel-light-hoods`, a 12 × 12in sheet of 0.040in 5052-H32, [Speedy Metals](https://www.speedymetals.com/p-1937-004-5052-h32-aluminum-sheet.aspx), $6.55. `light-hood-tape`, 3M VHB 5952, black, 0.045 × 1/2in × 5 yd, [Zoro](https://www.zoro.com/k/3m-vhb-tape-5952/), $23.75 to $31.45: the price comes from a search listing I could not find again, so the item number needs confirming.

### 116. The second rivet row on the two end brush holders

- **Problem:** you asked for both flanges of every brush holder to be riveted. The two middle holders now have both rows. The two end ones can't: they are centered on the drum's opening edges, so one flange has the shell behind it and the other hangs over the opening. That is also why the last holder's row was on the opposite side to the rest.
- **Real or drawing?** Real. Those two holders also stand in the same place as the edge channels, a clash we already knew of.
- **Already fixed elsewhere:** the other branch moved the end brushes 16.5mm in from the edge. The outer flange then slides into the edge channel's slot, and one longer rivet (97525A440) goes through channel, flange, shell, a thin filler strip and channel again. It comes across at the merge. It has one row; the inner flange is free.
- **Options:**
  - **A.** Take that layout as it is and add a second row through the inner flange: rivet 97525A425 with a washer inside, half a pitch from the first row.
  - **B.** Take that layout with its one row. The flange in the channel is held on both sides, and the bond does the main work.
  - **C.** Leave the end holders where they are, with one row each. The clash with the edge channels stays.
- **Recommended:** A. Every flange is then riveted, and it costs nothing extra: 30 more rivets and washers come out of packs already on the list.
- **Light:** the other branch's spacing is 91.7° on the drum and 85° across the opening, under the 100° a housing panel covers, so a brush always stands in each panel. I will test it on the built model.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/116-end-holders.png`
- **Built 2026-12-29:** 15 rivets with washers through the inner flange of each end holder, each midway between two of the channel's 16: 30 in all, where this write-up first said 32. That makes 497 of the 500 97525A425 bought, 3 spare, and 96 of the 200 washers. Drawn on Light Trap Sheet 3, named on Sheets 4 and 7. The door is dark at all 8 drum positions. **15 per holder accepted, and one more pack of 97525A425 added to the parts list (+$13.83; 600 bought, 497 used), 2026-12-29.**
- **OK to add the second row (A) when that layout comes across?**

### 117. Eleven screws whose points stop just short of the far face

- **Problem:** the screws were drawn with flat ends. With their real points drawn, every tip still stays inside its part, but two groups come within 1mm of the far face. A board a little thin, or a head driven a little deep, and the tip shows.
  - The 2 screws that hold the cable riser to the electrical panel's 18mm backboard (90190A313, #14): 0.45mm left.
  - The 9 screws from the back of the filter skid into the pipe-clip blocks (90031A201, #8 × 1¼in): 0.85mm left.
- **Real or drawing?** Real, but small. Every other wood and sheet-metal screw has 1mm or more, and the smallest safe pull after taking the point off is 69N, on the relay tabs.
- **Options:**
  - **A.** Riser: use 91070A252 (#6 × ⅝in), which is already on the list for the same board. Its tip stops 3.6mm inside and it still holds 136N per screw. Blocks: leave them. If a tip ever does show on a block's front, file it flush.
  - **B.** The same for the riser, and 1in screws (90031A199) in the blocks. These lose 6mm of hold in the part that carries the pipes.
  - **C.** Leave both.
- **Recommended:** A. It costs nothing extra.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/117-screw-tips.png`
- **Now:** built. The 2 riser screws are 91070A252, each through a Ø4mm hole in the trunk's base: its head is only Ø6.9mm. The 9 in the blocks stay, and the check lists them as looked at. Both screws' counts are updated; no pack more or less.

### 118. How the corner skins are held, and three small fixes

- **How it works:** each of the four corner skins sits loose in an aluminum U-channel that is glued to the frame on all four sides. The channels hold it. It is loose on purpose: the plastic grows about ten times as much as the steel. The rivets do not go into the frame, only into the skin's own aluminum rib.
- **What carries the weight:** the rib stands on the bottom beam (in the near corner on the plywood band and its cleat), and the skin hangs on it by the one round-hole rivet near mid-height. The far skin weighs 3.0kg and its rib 0.8kg, a light load for that rivet. If it ever let go, the skin would drop about 2mm onto the other rivets.
- **Is it dark?** Yes. I traced sunlight round both skins' edges and through the notches at the latch and the hinges. In bare aluminum channels, with the outer skin in full sun, it comes to 0.006% of the image's own brightness at worst. The trace is a flat section of the channel, so read it as a size, not an exact figure.
- **What is weak:**
  1. **It can't be put together as drawn.** With all four channels glued, the opening is up to 15mm smaller than the skin. No sheet or report gives an order.
  2. **It rattles.** The skin is 1/8in in a 3/16in slot, so it can move 1.6mm, and nothing holds the rib sideways.
  3. **The tall far skins are short of room.** The design allows for 30K of warming or cooling. At the end rivets the 8mm slots run out 1mm early. At 30K colder the skin's top and bottom edges are only 0.1mm inside the channel. The rib touches both beams, with no room for the 0.6mm it grows.
- **Options:**
  - **A.** All three:
    - Order of fitting, on the bench before the drum bay's skins go on: glue three channels; stand the rib in the bay; slide the skin in sideways; glue the last channel over its edge; then the rivets, round hole first. The interior skins slide in from the drum side, so their notches run onto the latch bar and hinge brackets. The exterior ones slide in from the outer edge, because the drum bay stands in the way.
    - A thin black felt strip, sticky on one side, on the channel's outer leg: about 15m.
    - Far skins 2mm taller, all the slots 11mm instead of 8mm, all four ribs cut 2mm short with the gap at the top.
  - **B.** The order and the extra room, but no felt: it costs nothing and the skins rattle when the panel swings and on the road.
  - **C.** Only the order.
- **Recommended:** A. About $20 for the felt, which is my estimate; no part is picked yet.
- **Not checked:** how much the felt drags when the skin slides in; a short offcut will show it.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/118-corner-skins.png`
- **Now:** built, all three. Sheet 20 has the order of fitting as five numbered steps with a small picture, and construction step 1.9 points to it. The felt is JVCC FELT-065 from FindTape, black polyester, 1.5mm thick: one 50 ft roll at $15.73, slit in two; 15.2m of the 30.5m is used. It holds the skin against the glued leg, so the corner is 62mm skin to skin, not 63.5mm.
- **Checked on the built parts, 30K warmer and colder:** the far skins stay 0.8mm off the channel web and at least 1.1mm inside it; the end rivets move 3.4mm of the 3.9mm the slots allow; the ribs keep at least 1.3mm of their gap. The taller skins still fit the four sheets on the list. Traced with the felt in, no light worth counting gets round the edges.
- **Still to try:** the felt's drag, on an offcut first (build checkpoint 3). Its glue is rated to 66°C; the outside channels behind closed doors in full summer sun may come near that.

### 119. The hub has no room to turn on the pivot post

- **Problem:** the hub is a 4½ × ½in wall steel tube. Its bore is 3.5in (88.9mm), and the post is 3.5in outside. Only the two ends are bored out, for the bushings. In between, 1,670mm of tube sits on the post with no gap. The definition, `sp-pivot-hub` and the report all say the same.
- **Real or drawing?** Real. A real tube makes it worse: at this size the bore may be up to 0.33mm under its nominal size, never over ([Boyer Steel, A513 type 5 tolerances](https://www.boyersteel.com/resource-astm-specifications/a513-t-5-d-o-m/)). The hub could not be slid on, let alone turn, and the bushings would carry nothing.
- **Why no check saw it:** the clash check looks for shared space, and touching shares none.

**The bushings are loose too**

- igus gives the Ø90 bushing as E10 once pressed in: 90.07 to 90.21mm (data sheet JFM-9095-100). On an 88.9mm post that is 1.2 to 1.3mm of play. igus means it for an h9 shaft, which gives 0.07 to 0.30mm.
- The bushings are 1,770mm apart and the leaf's free edge is 2,107mm from the post. So the free edge hangs **1.5mm** low, and the leaf's top leans 1.5mm against its foot. It stays that way: the weight always pulls the same side.
- The post is an as-bought welded tube. Its outside can be ±0.23mm off as mechanical tube, or ±0.67mm as structural tube. That makes the free edge 1.1 to 1.8mm low, or 0.6 to 2.4mm.
- **Is a bought tube good enough to run in the bushings?** Not as it comes. igus asks for a smooth shaft, Ra 0.1 to 0.3µm ([iglide J data](https://cdn.automationdirect.com/static/manuals/igus/iglide-j.pdf)). Polishing, which is on the list today, fixes the finish but not the size, and the post can't be turned up to 90mm.

**Hub options**

| | Tube | Gap to the post, all round | Wall in the middle / at the bushings | Weight | Stress at 3.0kN·m, middle / ends | Material, 74in | Work |
|---|---|---|---|---|---|---|---|
| Today | 4½ × ½in, turned to Ø112 | none | 11.6 / 8.5mm | 52kg | 36 / 45MPa | about $480 | turn the outside, bore the ends |
| A | 4⅜ × ⅜in, outside as bought (Ø111.1) | 1.3 to 1.6mm, if both tubes are straight | 9.5 / 8.1mm | 45kg | 42 / 48MPa | $450 to $555 | bore the ends only |
| B | today's tube, bored to Ø92 right through | 1.55mm | 10 / 8.5mm | 46kg | 40 / 45MPa | about $480 | the same, and 1,670mm of deep boring: $300 to $600 more, my guess |
| **C** | **4½ × ¼in with a ring welded in each end, bored after** | **6.1 to 6.4mm** | **6.4 / 9.6mm** | **33kg** | **54 / 39MPa** | **$260 to $285, and $69 for the rings** | **make, weld and bore two rings: $150 to $250, my guess** |

- C's figures are worked out below, under "Option C in full".
- Prices: Speedy Metals sells a 60in cut of [4½ × ½in for $391.55, 4½ × ⅜in for $341.82 and 4½ × ¼in for $228.27](https://www.speedymetals.com/p-3573-4-12-od-x-375-wall-dom-steel-tube.aspx); the table scales them to 74in. For the 4⅜ × ⅜in tube I found one price, [$89.66 for 12in](https://rivercityspecialtytubeco.com/products/4-375-od-x-375-wall-x-3-625-id-dom-steel-tube-astm-a513-type-5); [Team Tube](https://teamtubellc.com/en/products/dom-tubing) lists the size too. A full-length price needs a quote. Today's estimate of $250 to $420 is too low even for today's tube.
- **Strength:** every option is far below the tube's yield, about 480MPa. The three hinge brackets keep their 6mm welds, which carry only about 2MPa. The wall under them is thick enough in A and B. In C it is about as thick as the weld, so it would pull out of round more.
- A 4½ × ⅜in tube does not work: its bore (95.25mm) is already larger than the bushing's seat.
- A leaves 10.4mm to the left rail's stub, against 10mm today. C leaves 8.9mm.

**Which tubes would work**

What to look for: DOM steel tube, ASTM A513 type 5, 4⅜in outside × ⅜in wall (3.625in bore), 74in long, ordered to its outside and inside sizes, bowed no more than 0.5mm over its length. On today's list (`sp-pivot-hub`): 4½ × ½in, 76in, turned to Ø112, Metal Supermarkets or Speedy Metals, $250 to $420 estimated, no part number. That one does not work.

| | Limit | Why |
|---|---|---|
| Smallest bore | 3.625in (92.08mm); 91.75mm at the bottom of its tolerance | 1.3mm of gap a side to a post at the top of its own tolerance |
| Largest bore | 94.0mm (3.70in) | leaves 0.5mm a side for the Ø95 seats to cut clean all round; bow and set-up can take 0.3mm of it. At 3.625in there is 1.5 to 1.6mm |
| Bow, hub and post added together | 1.0mm at a 3.625in bore, 1.9mm at 93.7 to 94mm | the gap, less 0.25mm to run in and 0.1mm for bending under load |
| Largest outside | 4½in as bought (114.6mm at most) | 7.7mm to the left rail's wall bolts and 8.9mm to its stub, against 9.0 and 10mm today. It would touch at Ø130 |
| Smallest outside | 4¼in, with a 5/16in wall | 6.5mm of wall at the bushings, 61MPa |
| Shortest length | 73⅝in (1,870mm); 74in is better | 1,867.5mm finished, 1.3mm to face at each end |

- **Straightness decides it.** The standard allows 0.030in in 3ft ([A513 straightness, Boyer Steel](https://www.boyersteel.com/resource-astm-specifications/a513-t-5-d-o-m/)). In proportion that is 1.6mm over the hub, and 1.5mm over the post between its bushings if the post's tube is held to the same. Together they could close the whole gap of hub A. So measure both, and straighten them if they are over 1.0mm together.
- **4½ × 7/16in** works: the same 3.625in bore, 9.6mm of wall at the bushings, 53kg. One search found nobody who stocks it.
- **Turning a 4½in tube down** to Ø112 is fine, but it only gains 1.2mm of room. The three hinge brackets are cut to the tube that arrives: 68mm long at 4½in, 69mm today.
- **Don't take** 4½ × ½in or 4¼ × ⅜in (3.5in bore), unless bored to about 93mm right through, or 4½ × ⅜in, unless rings are welded in its ends.
- **Without a straight tube:** option C. Its gap of 6mm a side takes a tube at the standard's limit.

**Option C in full (recommended)**

- **Tube:** Speedy Metals 3572, [4½in outside × 4.000in inside, ¼in wall DOM](https://www.speedymetals.com/pc-3572-8242-4-12-od-x-250-wall-dom-steel-tube.aspx), cut 74in. The page says it "generally conforms to ASTM A513 Type 5", so it comes without a certificate.
- **Rings:** two, 110mm long, from one 12in piece of [4in × ¼in wall DOM, $69.17](https://www.speedymetals.com/p-3583-4-od-x-250-wall-dom-steel-tube.aspx). The stock is 4.000 to 4.011in outside and the hub's bore 3.987 to 4.000in, so the rings don't go in as bought. Turn each to 0.1mm under the bore it goes in, about Ø101.2mm.
- **Ring welds:** the outer end sits flush with the tube's end, in a 5mm bevel, with a groove weld all round that is then faced flat. The inner end is 110mm down the tube, where no torch reaches. It gets four plug welds from outside, through Ø12 holes 98mm from the tube's end and at 45° to the brackets.
- **Wall at the bushings after boring to Ø95:** 9.6mm: 6.35mm of tube and 3.1mm of ring. The ring's own bore starts at 88.6 to 88.9mm, so it cleans up all round with 3mm a side.
- **Order of work:** rings in; brackets on; measure the bow and press it straight if needed; bore both seats and face both ends in one set-up, with a bar right through the tube; weld the brackets to the leaf with the post through the hub and two plain steel stand-in bushings in the seats; let it cool; check the seats are still Ø95 and pull in the real bushings last, with a threaded rod through the hub.
- **Why stand-ins:** the plastic bushings take 90°C, 120°C for a short time ([iglide J data](https://cdn.automationdirect.com/static/manuals/igus/iglide-j.pdf)). The top bracket sits right over the upper one, and a weld on it could pass that. So no plastic is in the hub while anything is welded. The stand-ins are two 40mm sleeves, Ø95 outside and bored to slide on the post, from the 80mm left over of the ring stock.
- **How far the bracket welds pull:** all six are on one side, so they bow the tube toward the leaf. My estimate is about 3mm with 6mm fillets and 1.4mm with 4mm. **So make them 4mm.** They then carry about 3MPa. 3mm is the usual least for plate this thick (from memory of AWS D1.1, not looked up). The upper bracket sits over a ring. The middle and lower ones sit on bare tube, which may go a few tenths out of round there. That does no harm with 6mm of gap.

| Gap in the middle, a side | C, mm | A, mm |
|---|---|---|
| Tube at the small end and post at the large end of their tolerances | 6.1 | 1.3 |
| Less room to run and bending under load | 0.3 | 0.3 |
| Less hub and post both bowed to the standard's limit, read in proportion to length | 3.0 | 3.0 |
| **Left for the pull of the welds** | **2.8** | **−2.0** |
| Left if both are bowed twice that, my worst reading | 0.0 | −4.7 |

- **So C also needs one measurement,** but an easy one: hub no more than 2.5mm out after welding, post no more than 3mm. At my worst reading of the standard the bows alone would use the whole gap.
- **Room outside, through the whole swing (0 to 56°):** 7.6mm to the left rail's wall bolts, 7.7mm to its stub seat and 8.7mm to the stub, with the tube at the top of its tolerance. The hub is round, so turning doesn't change it. Nothing new touches in the clash check or in the film's 39 end positions.

| | A: 4⅜ × ⅜in | C: 4½ × ¼in with rings |
|---|---|---|
| Weight | 45kg | 33kg |
| Stress at 3.0kN·m: middle / bushings | 42 / 48MPa | 54 / 39MPa; about 63MPa if a plug hole sat on the bending side |
| Tube | $450 to $555, scaled from one 12in price | $260 to $285, scaled from the 60in price |
| Rings | none | $69 for the stock; $150 to $250 to make and weld in (a guess) |
| Getting it straight | $50 to $200 (a guess), or pay for a straight tube | likely none |
| Total | $500 to $755 | $480 to $605 |

- **For the structural sign-off** the report already asks for on the hub and its brackets ([Hinged Panel Report §5.5](hinged-panel-report.md)), add: the 4mm bracket fillets in place of 6mm; 3mm as the least size for this plate, which I gave from memory; the ring's groove weld and its four plug welds; the plug holes near the bushings; and the pull of the welds, which is my estimate.
- **C or A?** C. It weighs less, costs about the same or less, and its size is listed for sale. The welds alone could pull A further than its whole gap. A's one advantage, nothing welded inside, doesn't make up for that. C's weak point is the ring work, which needs a shop that can bore both ends of a 1.9m tube in line. A needs the same shop.

**Post options**

1. **Sleeves (recommended).** Wrap one turn of stainless shim strip, about 0.020in thick, round the post at each bushing and bond it, with the seam on a side that never carries load. Measure the post first and pick the thickness that brings it to 89.7 to 89.95mm. The play drops to 0.1 to 0.5mm and the free edge to 0.1 to 0.6mm low. The strip is smooth as bought. One 6 × 50in or 6 × 100in roll does both: $50 to $78 ([Zoro](https://www.zoro.com/precision-brand-shim-stock-roll-cold-302-ss-00200-in-width-6-22390/i/G1721316/)). The bottom sleeve runs down through the thrust bearing and centers it.
2. **Polish only**, as today, and accept the 1.5mm. It would turn: the load is light, 1.3MPa against 35MPa allowed. But the bearing stays off center and the seals take the lean.
3. **A thicker post turned to Ø90** over its 2,273mm: the best fit, but a long lathe job and a new post.

**Two smaller things in the same place**

- The bushing has a 2.5mm flange that nobody drew. At the foot it sits between the hub and the thrust bearing. Start the hub 2.5mm higher (Z182.5) and let the flange carry it: 1.7MPa, a light load.
- The hub weighs 44 to 52kg, and the leaf's weight table counts 5kg for "collar / hub". The thrust bearing then carries about 303 to 311kg, not 264kg. It is still under the 330kg design load, and the bending on the post doesn't change.

**Every other pair that turns or slides**

I measured all 659 round fits in the container, and compared the flat slides' gaps with their parts' tolerances. Two more faults, the rest are as they should be:

- **Film skate rollers (fault):** the 8 load and 8 keeper rollers are acetal, Ø10 bore on a Ø10 axle, with no tolerance given. They could bind. The spray bar's acetal wheels have it right: Ø10.5 +0.1/0. Use the same.
- **Film X slides (fault):** each slot has 0.05 to 0.15mm of room over the bar and its two plastic pads. The pads are bought 3.2mm ±0.3mm thick (data sheet 4196A14). So a slide can come out 0.6mm too tight to go on, or 0.8mm loose. Mill each slot after its pads are measured: bar plus both pads, plus 0.10 to 0.20mm. It costs nothing.
- **Fine:** the drum's stub shafts in their ball bearings, the guide rollers' bearings, the tilt bolts in the rod ends, the cam latches, the piano hinge, the brake stack, the lift-out dowels, the spray wheels, the film's Z slides, guide and keeper rollers under the rail's flange, and the leaf's free edge past the fixed box.
- **Now a check:** `fit_check.py` fails on any round pair with no gap unless its reason is listed, and on any moving pair outside its limits. These three faults are listed as waiting for this answer.

- **Recommended:** hub C with 4mm bracket welds, sleeves on the post, the hub 2.5mm higher, the rollers bored Ø10.5 +0.1/0, and the X slots milled to their pads. Cost over today's list: about $50 to $250 for the hub, $50 to $78 for the strip; no turning of the outside. All estimates until quoted.
- **Changes if yes:** Hinged Panel Sheets 10 and 14, the film skate and slide sheets, the report, the parts list and costs, the weight table.
- **Not checked:** the straightness of the post's tube as bought, the full-length tube price, and how much the hub pulls out of round when the brackets are welded. The pull of the welds and the ring labor are my estimates.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/119-pivot-hub.png`
- **Built (2026-12-27), the film part:** all 16 rollers are bored Ø10.5 +0.1/0, with 0.25 to 0.32mm all round on the axle. Each X slide's slot is milled to its own bar and two pads, measured, plus 0.10 to 0.20mm. The drawings give 12.9mm as the nominal, 12.8mm before.
    - The film hangs 0.25 to 0.3mm lower on its rollers. The guides have 2mm under them and the clash and travel checks stay clear.
    - Sheet F3 now draws both rollers with their sizes; F5 marks the slot. The fit check passes both.
- **Now:** the hub waits for a tube that can be bought (answered 2026-12-27).
- **OK to use hub C with the sleeves?**

### 120. The bottom right carriage plate rubs on the far rail seat

- **Problem:** two parts of the film plane have no room to pass:
  - the **carriage plate** at the bottom right corner, which moves with the film;
  - the **BR rail seat** at the far wall, the ½in steel block under the end of the bottom right rail.
- **Where it happens** (39 end poses measured):

| Film position | Gap |
|---|---|
| Flat, racked fully back | none: drawn 0.2mm into each other, along 38mm |
| Tilt 10° with 26° swing, 15° with 24°, 20° with 22°, 25° with 20°, left side forward | none: the same 0.2mm, along 6 to 18mm |
| Tilt 40° with 17° swing, left side forward | 0.7mm |
| Tilt 5° with 28°, tilt 30° with 18°, left side forward | 6.6 and 6.3mm |

- **Real or drawing?** Real. The seat is 60mm wide under a 38mm rail, and its edge lands exactly on the plate's face. The other three corners have 5.8mm or more at their seats.
- **Would a normal building error jam it?** Yes. There is nothing to spare as drawn, and the parts between the plate and the seat can easily add up to 1mm either way (my estimate). About half the time the plate would hit the seat's front edge and stop 38mm short of fully back. The rest of the time it would clear by less than 1mm.
- **Why the clash check passed it:** it ignores anything under 1mm deep, so that touching parts don't count.
- **Options:**
  - **A. Seat 52mm wide instead of 60mm,** the 8mm off the carriage's side. **No travel lost.** Gap 7.8mm. Both screws stay where they are, and the seat still reaches 3mm past the rail's edge. Its weld to the corner plate is 8mm shorter. No cost. Make the near seat the same, so the two can't be mixed up.
  - **B. The same, 6mm off.** No travel lost. Gap 5.8mm, like the other corners.
  - **C. Cut a notch in the carriage plate.** No travel lost. It would run through one of the three screws that hold the cross-slides to the plate, so those would have to move. More work, a weaker plate.
  - **D. A stop that ends the travel 38mm sooner. This cuts the film's travel:** the longest focal length drops from 2,237.5 to 2,199.5mm, and the four tilt and swing limits above get smaller. It buys no gap at the side.
- **Recommended:** A.
- **Checked:** the narrower seat against every moving part of the film plane in all 39 poses. The closest is then the load roller, 5.1mm above the seat with the rail's flange between them, as at every corner.
- **Changes if yes:** Film Plane Sheet F11, the walkway sheets that draw the same corner plate, the report.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/120-carriage-seat.png`
- **Now:** built as option A, 2026-12-27, at both walls. The seat reaches 22mm from the rail's centerline on the carriage's side and 30mm on the other. The weld under it is 52mm long in place of 60mm. Sheet F11 says to keep the carriage's side clear. Film check, 39 poses: the plate no longer meets the seat in any of them, and nothing else changed.
- **The welds on this plate:** Sheet F11 said 6mm all round, the walkway's weld list (WW9) 5mm. They are the same weld, so both now say 6mm. Two more faults came out with it. "All round" can't be done: the rail and the beam lie on the seats, so nothing is welded on top (E46). And the 3D left out the weld up the walkway cleat's upstand, which the weld list asks for. It is needed: without it the beam's seat would hold only 1.4 times its load at the weld's breaking strength; with it, over 11 times.

### 121. Four side steps in the corridor

- **Problem:** two ½in elbows need 64mm between their centers. These steps have less, and the pipes can't move further apart:

| Step | Has | Why it can't grow |
|---|---|---|
| A. P-03 to the X4 port, behind the pump board | 42mm | far tote on one side, the board's bracket on the other |
| B. X1 fill, at the top of the valve station | 34mm | the board behind it, the valves in front |
| C. Recycled water, from DV-01 to its riser | 42mm | P-02's pipe |
| D. DV-02's waste, below the waste tote | 50mm | the lines side by side on both sides of it |

- **Real or drawing:** Real.
- **Recommended:**
    - **A and D:** a 45° and a 90° elbow. The step then runs at a slant, 60 and 70mm between centers, and the pair needs 57. For A, cut the pump board's top far corner away (31 × 26mm) and open the rear panel's X4 hole from Ø27 to Ø31.
    - **B:** a 45° street elbow (427-005) pushed straight into the 90° elbow, as under the walkway. It needs 47.7mm and has 48.1.
    - **C:** no step. The riser goes straight up from the valve, 42mm nearer the middle of the corridor, on deeper clip blocks. One elbow fewer. It needs 123's threaded elbow at the valve.
- **Checked:** each new path against every part of the container. Nothing in the way but the parts named here.
- **Cost:** about $2 in elbows. Not checked: the depth and screws of C's clip blocks.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/121-corridor-steps.png`
- **Now:** nothing changed.
- **OK to build A to D that way?**

### 122. Four short straights on the filter board

- **Problem:** the same fault on the board with the filters:
    - **A.** Behind the sample tap SV-01: 52mm. The tap can't come forward, because the film frame would touch its handle at full swing.
    - **B.** DV-02's waste pipe, where it turns down: 23mm.
    - **C.** DV-02's feed to filter F1, at the foot of the riser: 29mm.
    - **D.** Filter F3's outlet to the pipe down to SV-01: 57mm.
- **Real or drawing:** Real.
- **Options for B and C:** no pair of elbows fits a step under 34mm. Either the step goes, or a pipe moves into the space of its neighbor.
- **Recommended:**
    - **A:** a 45° and a 90° elbow, 74mm between centers. The clip beside it moves 28mm toward the tap.
    - **B:** no step. The down pipe leans 23mm over its 946mm (1.4°), so it reaches its place at the deck by itself. Its clip blocks get shallower toward the top. One hub is sanded 1.5mm flat where it passes SV-01's pipe, the same limit as at the walkway arm.
    - **C:** no step. The long level pipe runs 29mm out of square over its 1,146mm (1.4°). Both its elbows turn with it and stay square. Its clip blocks get deeper toward F1. You will see it from above only.
    - **D:** SV-01 and the pipe down to it move along the board toward the totes, the tap 10mm and the pipe 7mm. The tap comes no nearer the film.
- **Checked:** each new path against every part of the container, and D also against the film in its 39 end positions.
- **Cost:** none; two elbows fewer, one 45° more.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/122-filter-board-steps.png`
- **Now:** nothing changed.
- **OK to build A to D that way?**

### 123. The last elbow stands in its port

- **Problem:** in nine places the elbow next to a port is closer than its own hub is long, so the hub would stand 6 to 17mm inside the port's fitting: filter F3's outlet, the four lower tote caps, both outlets of the 3-way valve DV-01, and both ports of the pressure tank ACC-01.
- **Real or drawing:** Real. There is no room to move the elbows out: the upper totes' pallets, the far tote and the board's edge are in the way.
- **Options:**
    - **A. Threaded elbows.** One side has the pipe thread, so it screws straight into the port and the adapter goes. Its center then stands 21mm (male thread) or 18mm (female) from the port. Seven places take the male one, Spears 410-005; the tank's two ports have a male thread and take the female one, Spears 407-005. The pipes over the caps drop 4.6mm and stay 7mm above the bottle.
    - **B. A flexible hose at each port.** A bend needs more room than there is at the caps.
- **Recommended:** A.
- **Checked:** the maker's sizes for both parts, and that each fits the space drawn. **The dip tubes** in the two lower draw caps need their own fix, with or without these elbows: question 125. The two work together, because 125 holds the tube from below and leaves the top thread free for the elbow.
- **Is there room to screw them in?** I turned each elbow on the real parts:

| Elbow | Turning it in | What stands next to it | Undoing it later |
|---|---|---|---|
| Lower tote caps (4) | free all round, but it needs 14mm above it to start its thread | the pallet of the upper tote, 6mm over the fitted elbow | with the upper tote lifted off, and one cut (below) |
| Filter F3's outlet | free all round | nothing within reach | cut the pipe down to SV-01 |
| DV-01, waste side | not in place: it meets the rear board and a frame upright | rear board, upright, blue trunk | cut its pipe, then take the valve off |
| DV-01, recycle side | not in place: it meets the valve's handle | the handle | take the handle off, cut the riser |
| Tank ACC-01, both ports | not in place: each meets a side board | side boards; a frame upright by the outlet | inlet: open the hose clamp at P-01 and take the tank off with the elbow on it; outlet: cut the pipe below it |

- **So the order matters.** Screw the caps' elbows in before the upper tote goes on, which is the build order already. Screw the elbows into DV-01 and ACC-01 on the bench, turned to their final direction, then mount the valve and the tank. Glue the pipes in last.
- **Can they go into place with the elbows on?** Searched on the real parts, sliding only, with every pipe still off:
    - **Valve DV-01: yes.** It comes straight down from above, 266mm clear, before the check valve and the merge tee are fitted.
    - **Tank ACC-01 with both elbows: no.** The two elbows stand 256mm across and the side boards are 234mm apart. Each elbow ends up in its board's pipe notch, so the tank can't slide in from the corridor.
    - **What works:** fit the far side board after the tank. The tank then goes in with both elbows on: from the corridor, 14mm to the far side, then back. With only one elbow on, it goes in past both boards. If A is agreed, the far board becomes the last of the two to go on, and the build notes must say so.
- **Undoing one:** once its pipes are glued in, no elbow can turn a full circle. The caps' stop after 10 to 60° at the cap itself or the tote's breather. Only the tank's inlet comes apart without cutting. The same is true of the adapters drawn today, so A makes it no worse. There is straight pipe to cut and join with a coupling (about $1) at F3, DV-01's riser, the tank's outlet and both draw caps. On the two inflow caps and DV-01's waste side the elbows stand hub to hub or nearly so, and a cut there costs one or two new elbows.
- **Cost:** a few dollars; both parts need a price. One shop lists the 410-005 as "furniture grade, not meant for plumbing" while also calling it NSF approved, so ask before buying.
- **Sources:** [Spears 410-005 sheet](https://static.raptorsupplies.com/catalog/product/datasheet/spears-valves-410-005.pdf), [Spears 407-005 sheet](https://static.raptorsupplies.com/catalog/product/datasheet/spears-valves-407-005.pdf), [shop page of the 410-005](https://www.pvcfittingsonline.com/410-005-1-2-schedule-40-pvc-90-street-ell.html)
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/123-elbow-at-port.png`
- **Now:** nothing changed.
- **OK to use threaded elbows there?**

### 124. Other things the elbow hubs touch

- **Problem:** the models drew an elbow as wide as its pipe. Its real hub is 6.5mm wider and 32mm long, and it touches these:

| What | How far in |
|---|---|
| A. The right walkway's grating, over four pipes that turn up through it | 3.2mm |
| B. Valve BV-12, above its elbow | 6mm |
| C. Three pipe clips: P-03's suction, P-05's inlet, the blue trunk behind the pump board | 4 to 13mm |

- **Real or drawing:** Real, though the clips would have been shifted by hand on the day.
- **Recommended:**
    - **A:** the four pipes fall 1.8mm toward the wall instead of rising 1.8mm. Their support bars drop to suit, their openings in the grating get 2mm wider, and the blue trunk on the wall sits 3.5mm lower. The trunk's hub also touches the walkway's end beam by 0.7mm; sand it there. The other choice, cutting pockets in the grating, weakens it.
    - **B:** the loop below the valve 7mm lower.
    - **C:** the clips 20, 8 and 4mm along their pipes, clear of the hubs.
- **Cost:** none.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/124-hubs-touch.png`
- **A, built 2026-12-28** (the owner: "yes"):
    - The four pipes fall 1.8mm toward the wall. The elbow hubs now stand 0.35mm under the grating, where they stood 3.2mm into it.
    - The opening in the grating is 133 × 37mm, 2mm wider on each side and 3mm on the two sides nearest a hub. With 2mm there a hub would have had 0.1mm.
    - Three of the four support bars sit 3.6mm lower. The fourth, farthest from the wall, stays where it was, 1.8mm above the others.
    - The blue trunk along the wall is 3.6mm lower, and so is the spray bar's feed.
    - The trunk's elbow still touches the walkway's end beam by 0.7mm: sand it there (note 5 on Walkway Sections Sheet 1).
- **B and C:** answered by the new routes of 128.

### 125. What holds the dip tubes

- **Problem:** each tote is drawn from through a dip tube, a ½in pipe that hangs from its top cap to 30mm above the floor. The drawings run it straight through the reducing bushing in the cap. The pipe is Ø21.3mm. The bushing's ½in pipe thread leaves a hole of about Ø18.4mm. So the pipe can't go through, and no part on the list holds or seals it.
- **Real or drawing?** Real, on all four totes. The clash check has it as an intended contact ("the dip tube goes down through its bushing"), so it never showed.
- **Why the seal matters:** a leak above the water lets the pump draw air.
- **Options:**
    - **A. Tap the bushing from below too.** The bushing on the list (`ibc-npt-bushing`, McMaster 4596K437) is 35.6mm long. A ½in pipe thread takes about 14mm, so one from each end leaves about 8mm between them. The dip tube gets a ½in male adapter glued on top and screws up into the bushing. The pipe or elbow above screws in from the top, as now. All standard ½in parts, sealed with thread tape, and the tube comes out with the bushing.
    - **B. A ½in tank fitting** in place of the bushing, threaded from both sides as sold ([Banjo TF050](https://www.zoro.com/i/G2270107/), glass-filled polypropylene). It needs a 1⅝in hole in a cap without the 2in port. That means another cap, and I have no size for how far its flange stands up. There are only 6mm to spare under the upper pallet.
    - **C. Bore the bushing's underside and glue the tube in.** Fewer joints, but the glued length is short, and a worn tube then costs a bushing.
- **Recommended:** A, on the four draw caps only. The inflow caps have no tube and stay as they are.
- **First thing to do with the bushing in hand:** look at its underside. Is it solid round the hole? If so, tap it. If it is hollow, use the tank fitting (B).
- **Fits:** the adapter is about Ø29mm and goes down through the cap's 2in port with the bushing. Build order: tube and adapter into the bushing, bushing into the cap, then the line on top.
- **Not checked:** the bushing's underside. McMaster's sheet shows only the top and the side. Tapping needs about 28mm of solid plastic round the hole. Search found no 2 × ½in plastic bushing sold with both threads, only iron ones, which would rust.
- **Cost, estimated:** four adapters, about $3; a ½in pipe tap, $15 to $25.
- **Changes if yes:** the water and IBC sheets that show a cap, the dip tubes in 3D, the plumbing report, the parts list, and the clash check's rule.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/125-dip-tube.png`
- **Now (2026-12-27):** the part inside the tote is built on all four: 3D, a new Sheet 6 of the stacking set, the plumbing report, parts and costs (+$12), construction steps 1.2, 1.3, 1.6 and 1.7, and the checks when parts arrive. Each tube is 918mm long and its foot stands 30mm above the bottle's floor.
- **Found while building it:** the tube can't be fitted or drawn out once a tote is in place. An upper tote has 55mm above it, a lower cap has 50mm. So the upper totes get their cap and tube on the ground, before they are lifted. The construction steps now say so.
- **Also found:** the data sheet on file for the cap names straight-thread plugs (2in NPS); the parts list says tapered (NPT), as our bushing is. It is now checked when the cap arrives.
- **Still open:** the lines above the caps, and whether the upper ones can run under the frame like the lower ones. They come with every connector drawn.

### 126. Countersunk screws set too close together

- **Problem:** a countersunk head needs metal all round it. In two places on every film corner the heads run into each other:

| Where | Today | Metal between the heads |
|---|---|---|
| Guide bracket on the carriage plate (Sheet F3, Detail G), 4 brackets | two M5, 9mm apart | none, they overlap by 1.4mm |
| Rack-back stop on the rail, 4 stops | two M4, 7mm apart | none, they overlap by 1.4mm |
| Left stub on its L bracket, 2 places | two M6, 14mm apart | 1.6mm |

- **Real or drawing?** Real. The original drawings have the same distances.
- **Everything else is fine.** I checked every countersunk screw in all systems against its neighbors. These are the only ones with less than 2mm. The check now runs with the others.
- **Guide bracket, what limits it:** there is 22.3mm between the bracket's arms. Two M5 heads with 2mm between them don't fit there. The Z bar's M6 screws come from the other side of the same spacer.
- **Guide bracket, options:**

| | Screws | Metal between the heads | Metal to the arms | Pull on the screw, share of what it can hold |
|---|---|---|---|---|
| Today | two M5×25 | none | 0.2mm and 2.7mm | 1,150N, 1/5.6 |
| **A** | two M4×20, 11mm apart | 2.6mm | 1.2mm and 1.7mm | 1,070N, 1/3.7 |
| **B** | one M5×25 and a Ø5 steel pin | 2.8mm to the pin | 2.7mm | 1,150N, 1/5.6 |

- **Recommended:** A. Two screws hold the bracket if one works loose, and it needs no reamed hole through three parts. The holes in the spacer are tapped 8mm deep, so they end 1mm short of the M6 holes from the other side.
- **Rack-back stop, what limits it:** the carriage pushes on the block 49mm out from the screws, so the block works as a lever on them. A block laid the other way, 25.4mm along the rail, doesn't fit: the steel plate at the wall stands only 7.9mm behind today's block, and 1.6mm behind it at the top right.
- **Rack-back stop, options.** The push is what one stop takes at the carriage plate:

| | Change | Push one stop takes | Limited by |
|---|---|---|---|
| Today | two M4 countersunk, heads overlap | about 515N | the screws |
| **A** | pack the space behind the block out to that steel plate; two M3, 8.4mm apart; block 15mm tall | about 2,000N | the plastic face |
| **B** | two M4 button heads, 8.4mm apart, no countersink; block 15mm tall. Nothing passes the web's outer face there | about 515N | the screws |
| **C** | two M3 only, no packing | about 295N | the screws |

- **What it has to stand:** a hard push by hand on one corner, about 500N. Or the plane's own weight: 56kg rolled back at 0.25m/s and stopped within 1mm gives about 880N on each of the four stops. Today's stop falls short of that, and so do B and C.
- **Recommended for the stop:** A. The push goes straight into the steel at the wall, and the screws only hold the block in place. Both left rails and the bottom right get a second ¼in piece and a 1/16in packer. The top right gets the packer only, because the seat's upstand stands closer there. The packer is filed to fit once the rail is in, so the stop's face stays where it is today.
- **Rollers:** with the 15mm block they pass it with 1.5mm instead of 2.1mm. The wall bolts stay 3.9mm clear of the packing.
- **Left stub:** move one M6 by 1mm, to 15mm apart. That gives 2.6mm.
- **Not checked:** the 500N, the 0.25m/s and the 1mm are my assumptions. The plastic's strength (21MPa) is a typical figure, not from our data sheet. The M4×20 countersunk screw has no part number yet and needs a source. The M3×10 is on the list already (`fp-rail-lip-screw`).
- **Cost, estimated:** one pack of M4×20 in place of the M5×25 pack (`fp-guide-screw`), so little or no change. The packing needs a second 1ft length of the stop's bar (`fp-rack-stop`, $5.19) and a strip of 1/16in aluminum, a few dollars.
- **Changes if yes:** Sheets F3, F4, E5 and the rail sheets, the 3D, the parts list and costs, the film plane report.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/126-countersinks.png`
- **Now:** built, 2026-12-27, all three.
    - Measured on the parts with the plane fully back at FP_Y: 1.7mm from the taller block to the nearest roller. The block's height above the rail's center was worked out again for this. The wall bolts' washers stay 3.8mm clear of the packing.
    - The left stub doesn't come out for transport, so its packing never moves. Nothing is in the way of the part that lifts out.
    - The second piece and the packer are glued to the back of the block with the tray's acrylic adhesive, once the packer is filed. The proposal didn't say how they are held.
    - The M4×20 screw is on the parts list as Zoro G9787477, 50 for $3.15, "SKU TO VERIFY": the number and price come from a search result, and no data sheet is on file. The packer strip is an estimate, $3 to $8.
    - Cost: film plane +$3 to +$8, tote frame +$9, because the M5×25 pack is no longer shared.
- **OK to use two M4 on the guide brackets (A)?**
- **OK to pack the stops out to the steel at the wall, with two M3 and the 15mm block (A)?**
- **OK to move the left stub's screw 1mm?**

### 127. The left seats' side plate

- **Problem:** on the two left wall seats a ¼in side plate stands beside the rail. The thumb screw that locks the lift-out rail goes through it. Its outer face is 25.4mm from the rail's center, but the seat ends at 24mm. So the plate hangs 1.4mm over the edge, and the 5mm weld along its bottom has no ledge.
- **Real or drawing?** Real, and the original has it too.
- **Options:**
    - **A. Seat 8mm wider on that side,** 56mm instead of 48mm. That leaves a 6.6mm ledge for the 5mm weld. The thumb screw's knob is Ø38 and passes 2mm over the ledge, so the weld is left out for 26mm under it: two lengths of about 38mm each. The plate is also welded to the wall plate at its end.
    - **B. Seat 1.4mm wider, edges flush.** Both edges are beveled 3mm, welded over the full 100mm and ground flat, so the knob can turn. More work, and the grinding takes away part of the weld.
- **Recommended:** A. It is a plain weld and needs no grinding.
- **Fits, checked on the parts:**
    - Swinging panel: nothing on it comes within 25mm of the wider seat, at any angle.
    - Film carriage, all 39 positions: at least 14.9mm.
    - Lift-out rail: it drops in from above, on the other side of the side plate, so its path doesn't change.
    - Wall bolts: 26mm to the nearest head.
- **Far left seats (Sheet F10):** they don't have this fault. They have no side plate, and the seat sits on the middle of a much wider plate.
- **Weld strength, calculated for A:** the two 38mm lengths and the plate's end weld on the upstand together.
    - The thumb screw tightened hard by hand, about 1,700N: 14MPa.
    - A 500N sideways knock on the top of the rail, with no help from the two dowels: 17MPa.
    - The weld may carry 145MPa, so there is more than 8 times in hand.
- **Cost:** none expected. The two seats are cut from the same plate, whose layout has to be checked.
- **Changes if yes:** Sheet F9, the 3D, the plate's cut list, the film plane report.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/127-seat-side-plate.png`
- **Now:** built, 2026-12-27. The two lengths of weld are 38mm and 36mm. The seat's upstand is 8mm wider as well: the side plate's end weld stands on it, and it had the same missing ledge. The upstand stays 11mm clear of the wall bolt's washer.
- **OK to make the two left seats 8mm wider (A)?**

### 128. The pipe lines with every connector drawn

- **Problem:** the drawings and the 3D leave out most connectors. With each one at its real size, 23 of the 25 lines have a leg that is too short, 40 legs in all.
- **Real or drawing?** Real. The lines can't be put together as drawn.
- **The hose and the pumps:** no part on the list joins them.
    - The pump's port has a male thread (Shurflo's sheet, on file: `Shurflow-2088-554-144.pdf`). The listed adapter (`pvc-adapter-half`) is male too.
    - The listed pump barb (`pump-flex-barb`) has a barb on both ends and no thread. Rain Bird makes it for drip tubing.
    - The tote barbs (`ibc-flex-barb-m`, `ibc-flex-barb-f`) are Ø16.5mm, "for 1/2 pipe size" on their drawings. The hose (`braided-hose`) has a 12.7mm bore, so it would have to stretch by 30%.
- **The hose jumpers:** drawn 24mm long at the pumps and 90mm at the totes. The connectors alone take 175mm, before any free hose. 9 of the 18 don't fit their leg.

**Sample line: P-03 to the X4 port**

- **Recommended:** pump, swivel elbow pointing down, about 360mm of hose, barb, then one straight pipe of 515mm to the port. Four elbows and three short pipes go.
- **Why:** the hose replaces the three legs that are too short. The pump comes off by hand, and nothing is glued near it.
- **What else changes:** a notch in the pump's board (26mm high, 34mm in from its edge), the spine board 8mm shorter, and the last clip moved 30mm toward the pump. The spine board and the clip need this in any case: the 2in bushing at X4 was never drawn, and it meets both.
- **Two parts are not on the list yet:**
    - the pump maker's own swivel elbow, [Shurflo 244-3926](https://www.pentair.com/en-us/commercial-filtration/products/replacement-parts-and-accessories/elbow-fittings.html), ½in female thread to ½in barb (page opened: it lists the part, without sizes)
    - a barb for ½in hose, [Banjo HB050](https://www.zoro.com/banjo-12-barbed-x-mnpt-adapter-hb050/i/G1234572/) (address and its 2⅝in length from a search; page not opened)
- **Checked:** the proposed line in 3D against the whole container. Apart from the changes above it touches nothing.
- **Not proven:** the elbow's sizes, how the barb divides into barb, hex and thread, and the hose's least bend. I took 76mm; the hose's sheet gives none. The elbow's nut may be Ø32mm at most, because of the blue pipe beside it. The elbow should be measured before this is built.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-p03-sample.png`

**All the lines**

"Needs / has" is in mm, corner to corner, with every connector pushed or screwed fully home and no pipe showing between them. Legs count from the first name. Joints shared by two lines, and the pairs of 45° elbows already drawn at their real size, are not counted as faults. The TAP-01 line and the spray riser are not in the table yet.

| Line | Connectors | Legs too short, needs / has | Fits? |
|---|---|---|---|
| X1 fill → IBC-1 top cap | 9 elbows, 2 at 45°, 1 tee, 1 valve, 1 check valve, 1 2in bushing, 1 hose jumper, 8 male adapters | leg 6: 64 / 34; leg 12: 58 / 45 | **no** |
| Fill tee → IBC-2 top cap | 3 elbows, 1 tee, 1 valve, 1 hose jumper, 5 male adapters | leg 4: 58 / 45 | **no** |
| IBC-1 dip tube → draw tee | 4 elbows, 1 tee, 1 valve, 1 hose jumper, 5 male adapters | leg 1: 58 / 45 | **no** |
| IBC-2 dip tube → draw tee | 4 elbows, 1 tee, 1 valve, 1 hose jumper, 5 male adapters | leg 1: 58 / 45 | **no** |
| Draw tee → P-01 suction | 6 elbows, 1 tee, 1 valve, 1 hose jumper, 4 male adapters, 1 female adapter | leg 1: 57 / 38; leg 2: 279 / 109 | **no** |
| P-01 → ACC-01 (in) | 2 elbows, 1 hose jumper, 2 male adapters, 2 female adapters | leg 1: 57 / 51; leg 3: 57 / 21 | **no** |
| Blue supply trunk → spray bar / TAP-01 (off-panel) | 4 elbows, 1 female adapter | leg 1: 57 / 20 | **no** |
| IBC-3 dip tube → BV-14 → P-02/P-05 tee | 7 elbows, 2 at 45°, 1 tee, 1 valve, 1 hose jumper, 5 male adapters | leg 1: 58 / 26 | **no** |
| IBC-3 tee → P-02 suction | 6 elbows, 1 tee, 1 valve, 1 hose jumper, 4 male adapters, 1 female adapter | leg 1: 57 / 38; leg 5: 182 / 140; leg 2: 279 / 168 | **no** |
| Brown tap → P-05 inlet | 7 elbows, 1 valve, 1 hose jumper, 4 male adapters, 1 female adapter | leg 1: 57 / 38; leg 8: 51 / 35; leg 2: 279 / 233 | **no** |
| P-05 → X3 end-wall port | 1 elbow, 2 at 45°, 1 2in bushing, 1 hose jumper, 3 male adapters, 1 female adapter | leg 1: 57 / 39 | **no** |
| Waste merge → IBC-4 top cap | 5 elbows, 1 tee, 1 hose jumper, 3 male adapters | leg 6: 58 / 26; leg 3: 279 / 150 | **no** |
| IBC-4 dip tube → BV-15 → P-03 | 10 elbows, 2 valves, 2 hose jumpers, 9 male adapters, 1 female adapter | leg 1: 57 / 38; leg 11: 58 / 26; leg 2: 279 / 233 | **no** |
| P-03 → X4 end-wall port | 4 elbows, 1 2in bushing, 1 hose jumper, 3 male adapters, 1 female adapter | leg 1: 57 / 39; leg 3: 64 / 42; leg 2: 279 / 106 | **no** |
| Tray sump → P-04 suction | 5 elbows, 1 coupling, 1 hose jumper, 2 male adapters, 1 female adapter | leg 6: 57 / 40, with the hose 272 | **no** |
| P-04 → SV-02 | 1 hose jumper, 2 male adapters, 1 female adapter | leg 1: 260 / 237 | **no**, the hose only |
| SV-02 → DV-02 | 1 male adapter | none | yes |
| DV-02 feed → F1 (recycle) | 4 elbows, 1 reducer, 2 male adapters | leg 3: 64 / 29 | **no** |
| F3 → SV-01 (wall-mounted drop) | 4 elbows | leg 2: 64 / 57 | **no** |
| DV-01 recycle → IBC-3 top cap | 8 elbows, 1 hose jumper, 3 male adapters | leg 1: 51 / 42; leg 2: 64 / 42; leg 9: 58 / 26 | **no** |
| DV-01 → IBC-4 merge | 2 elbows, 1 tee, 1 check valve, 2 male adapters | leg 1: 51 / 34 | **no** |
| Blue trunk: corridor → ribbon → outside-rim strip | 4 elbows, 2 at 45° | none | yes |
| P-02 → ACC-02 (recycle spray) | 8 elbows, 2 at 45°, 1 hose jumper, 2 male adapters, 2 female adapters | leg 1: 57 / 39; leg 2: 279 / 103 | **no** |
| SV-01 → DV-01 (single filtered line) | 5 elbows, 4 at 45° | leg 11: 64 / 52 | **no** |
| DV-02 waste → IBC-4 | 8 elbows, 4 at 45°, 1 tee, 1 check valve, 3 male adapters | leg 4: 64 / 23; leg 14: 64 / 50; leg 15: 180 / 132 | **no** |

**Connectors: needed by these 25 lines, against the parts list**

| Part | Needed | On the list | |
|---|---|---|---|
| Male adapters (`pvc-adapter-half`) | 81, with the 4 in the totes | 51 | 30 short |
| Female adapters (`pvc-female-adapter-half`) | 17: 10 pump ports, 3 tank ports, 4 at the sampling valves | 4 | 13 short |
| Hose barbs | 36 | 16 for the totes, 20 couplings for the pumps | right number, wrong parts |
| Hose clamps | 36 | 16 + 20 | enough |
| 2in bushings (`ibc-npt-bushing`) | 11 | 11 | enough |
| 90° elbows (`elbow-half`) | 120 | 139 | enough; the TAP-01 and spray lines come on top |

These are the numbers for today's routes. The new routes will need fewer elbows and other adapters, so nothing on the parts list has changed yet.

- **Measured, from makers' sheets on file:** adapters, tote barbs, 2in bushing, elbows, hose, pump and bulkhead.
- **Estimated or without a sheet:** pump barbs, both kinds of clamp, the tee's length (taken as an elbow's), the reducer at filter F1 (8mm), and 40mm of free hose in each jumper, which is my own least length. A valve is taken as 66mm and a check valve as 64mm, as drawn.
- **Now:** approved, 2026-12-27; nothing built until the elbow's sizes are confirmed.
- **Rules for the other lines:**
    - The same few connectors on every pump and every tote cap, so the parts list gets shorter.
    - A suction hose must not collapse or kink: its data sheet gives the vacuum it stands and its least bend.
    - Every pump and filter comes off without cutting a pipe.
    - 121 to 124, and the upper totes' lines under the cage rail (125), are answered in these drawings.
- **OK to build P-03 to X4 this way, once the elbow's sizes are confirmed, and to work out the other lines the same way?**

#### All the lines, routed with every connector (2026-12-28, on paper)

- **Result:** all 25 lines can be put together. Every leg has room for its connectors. Nothing is built.
- **Corrected 2026-12-28:** the first version of these routes was checked against the container, but not against each other. Four new lines touched one another. All four are rerouted, and the routes, counts, cost and pictures here are the second version.
- **The idea:** a hose at every pump, tank and tote cap, straight pipe for the long runs. The hose takes up the side steps that were too short for two elbows.
- **The same few parts everywhere:**

| Part | Used for | Number | Price each | Sheet |
|---|---|---|---|---|
| Hose, ⅝in bore, steel wire inside, [Trident 163](https://tridentmarine.com/wp-content/uploads/2014/04/163-Specifications-Sheet.pdf) | all 25 hoses | 54ft | [$2.64 a foot](https://www.fisheriessupply.com/trident-marine-series-163-clear-wire-reinforced-pvc-hose-fda-approved) | opened: 22.6mm outside, least bend 33mm, vacuum 12.8 PSI, 77 PSI, drinking water |
| Swivel elbow, [Shurflo 244-3366](https://www.pentair.com/en-us/commercial-filtration/products/replacement-parts-and-accessories/elbow-fittings.244-3366.html) | pump ports, tank ACC-01, valve 3W-DV-01 | 13 | [$5.35](https://www.fisheriessupply.com/shurflo-pump-fittings-adapters/244-3366) | **no sizes found**, see below |
| Threaded elbow, [Spears 412-005](https://maxx-supply.com/elbow-90-degree-street-mpt-x-fpt-pvc-schedule-40-1-2-412-005/) | tote caps | 8 | $0.87 | [sizes opened](https://www.spearsmfg.com/super_sourcebook/SSB-1%20Part%202%20Technical%20Information%20Catalog/003%20PVC%20White%20Schedule%2040%20Fittings,%20Unions,%20Saddles.pdf) |
| `ibc-flex-barb-m`, on the list | valves, and pipe ends with a female adapter | 34 | $1.63 | on file |
| `ibc-flex-barb-f`, on the list | the elbows, taps and ACC-02 | 16 | $4.83 | on file |
| `pump-flex-clamp`, on the list | every hose end | 50 | $17.98 for 10 | none |

- **This changes the approved sample:** ⅝in hose in place of ½in. The listed barbs are made for it, and ½in barbs narrow the pipe to 8 to 9.5mm. The pump's elbow is the threaded one (244-3366). The Banjo barb is not needed.
- **Parts list:**
    - `elbow-half`: 139 → 61. `pvc-adapter-half`: 51 → 33. `pvc-female-adapter-half`: 4 → 19.
    - Off the list: `braided-hose`, `pump-flex-barb`, `ibc-flex-clamp`.
- **Cost:** about $526 in place of $315, so **+$211**, before shipping. The $315 list could not build the lines. The gauge below adds about $40.
- **Pumps and filters come off without cutting:** checked for all five pumps and tank ACC-01: each elbow's nut backs off 15mm and touches nothing. The three filters come off as one piece, after two hose clamps.

**What happens to 121 to 125**

| Question | Answer |
|---|---|
| 121 A, B, C | gone: a hose takes the step at P-03 and at X1; the riser at 3W-DV-01 goes straight up |
| 121 D | as proposed then: one 45° and one 90° elbow. Check valve CV-3 moves into the level pipe before it |
| 122 A to D | gone: hoses at filter F1, F3 and tap SV-01, and one in DV-02's waste line |
| 123 | gone at the caps, 3W-DV-01, ACC-01 and F3: an elbow or a barb screws straight in |
| 124 A | not touched by this: the four pipes at the right walkway still need the change proposed there |
| 124 B, C | B gone: the pipes below BV-12 and BV-13 meet 41mm lower. C: clips are placed when it is built |
| 125, upper totes | **yes, they can run under the cage rail**, see below |

**The upper totes under the cage rail**

- **One hose per line**, from the cap to a barb in the corridor. No glued pipe or elbow sits over a tote.
- **Fits:** there is 28mm between the cage rail and the top of our frame. The hose is 22.6mm, so it has 2.4mm above and 2.7mm below.
- **Risk:** a full tote presses its rubber pads down, and cages vary by a few mm. The rail can then touch the hose. The hose gives a little where a pipe and its elbows would not, but it could rub there on the road. Measure the gap when the totes arrive, and look at the hose after the first move.

**How the tote lines go in and come out**

| | Upper totes (IBC-1, IBC-2) | Lower totes (IBC-3, IBC-4) |
|---|---|---|
| On the ground | Cap, dip tube, elbows and both hoses go on. Thread the hose ends under the cage rail, fold them back over it and tie them on top of the cage | the same |
| In the container | Lift the tote in, then cut the ties and drop the hose ends into the corridor | the same, before the upper tote goes on |
| In the corridor | Push each hose on its barb and tighten the clamp. The barbs are about 2m up, 35 to 250mm in from the corridor mouth | IBC-3: the same, about 1m up. IBC-4: its barbs are behind the rear panel, so reach them from on top of the tote, before the upper tote goes on |
| To take it out | Undo two clamps, tie the ends up again, and the tote comes out with its hoses. **Nothing is cut** | The upper tote comes off first, as today. Then undo two clamps, IBC-4's from above |

- **Headroom:** the ceiling is 55mm above the cage, and the folded hose takes 23mm. So the tote can be lifted at most about 30mm while it slides in, against 55mm today. The straps along the ceiling take some of that too.
- **Cost of this:** about $40, already in the total: longer hose, and barbs in the corridor in place of glued elbows.
- **Text that changes when it is built:**
    - Construction report, steps 1.2, 1.3, 1.6 and 1.7: "plumb its top cap out to the corridor face" becomes the ground work above. Step 1.4: it joins the hoses to the barbs. The order of the steps stays.
    - IBC Stacking report §3.8: Phase 4 gets the tied hose ends; "Swapping a tote later" gets the clamps in place of "unplumb it".
    - Operating manual, the line "To swap a tote": the same clamps.
    - Plumbing report: the tote caps, IBC-3 and IBC-4 draws and the Blue valve station.

**128b, our frame's top rails 5mm lower: withdrawn**

- **Why:** it was meant for a glued pipe and its elbows. The hose fits without it.
- **What it would move:** four uprights 5mm shorter, the four top rails and their welds 5mm lower. The boards, brackets, plates, bolts, retaining bars and screws stay. The rails tie the uprights together and carry none of the totes' weight, so strength is not the problem.
- **Clearance afterwards:** 33mm between the rails, about 5mm above and below the hose. X1's hose would have 33mm in place of 38mm over the rear panel. The clash check and the joint check find nothing new.
- **Sheets it would change, 13:** IBC stacking 1, 2, 3 and 5; panel layout and panel spine views A and B; container fabrication sheet 1 and both overview sheets (`assembly-overview`, `assembly-overview-fp`); water system 2; walkway sections 4; electrical 4. It also changes the cut list. I did not redraw the hinged panel, drum, disc, spray bar and mini sets.
- **Keep it in reserve** if the totes' cages turn out lower than drawn.

**What else moves**

- Valves: BV-01 52mm toward the film and 36mm up; BV-02 46mm down; BV-07 14mm up; BV-03 back against its board; BV-14 15mm down; BV-13 4mm toward the film. Their pockets in the boards move with them.
- Holes and notches: a notch in the pumps' board for P-03's hose (as in the sample, about 3mm larger), and X3's hole in the rear panel from Ø27 to Ø36.
- No pipe or hose comes nearer the film than one does today. The nearest is an existing pipe, 5.7mm.

**The gauge before filter F-01**

- A 2in gauge, 0 to 60 PSI, on the pipe up to F-01, 1.65m above the floor, facing the walkway. For example [this one, $38.69](https://www.zoro.com/i/G408572885/) (from a search).
- It clears the light cone, the film and everything else. The manual gets the two lines proposed under P-04 below: change the sediment filter at 12 PSI, and close BV-06 if water stands past the near walkway.

**Checked:** every new connector and hose as a solid against the whole container, against every other new line, and against the film in its 39 end positions. The tightest bend is 38mm, on IBC-3's draw; the hose allows 33mm. The smallest gap is 0.4mm, between P-04's outlet barb and the pump's body.

**Not proven**

- The swivel elbow's sizes. Five sellers' pages and the maker's give none.
    - The routes are drawn with a nut Ø32 × 16mm, and 13mm from port to center. They still fit with a nut up to Ø38mm. At Ø44mm it touches a pipe at P-03 and at P-05.
    - **Alternative with a sheet:** [Spears 408-005](https://maxx-supply.com/408-005-1-2-fpt-x-fpt-90-degree-elbow-pvc-sch-40/), $0.72, female thread at both ends. It fits every pump and ACC-01 in the same space. But it has a taper thread and the pump's is straight, so it seals on tape alone, not on a washer. It must be screwed on with the pump off its board. Use it only if one passes a water test. 3W-DV-01's two elbows have not been tried with another make.
    - The simplest answer is to buy one 244-3366 and measure it.
- The barb's thread and hex lengths where the maker's sheet leaves them out.
- Hose clips, and the lines not in the table: TAP-01, the spray riser, and ACC-02 to BV-05.

**Pictures, today and proposed:**

- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-pumps-suction.png`
- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-pumps-discharge.png`
- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-upper-totes-plan.png`
- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-upper-totes-side.png`
- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-lower-totes-plan.png`
- `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/128-filter-board.png`

**128a, as built (2026-12-28)**

All 25 lines stand in the design as routed above, with every connector. The faults of 121 to 124 are gone: the pipe check had 35 waiting and has none now. A new part of that check looks at every pipe end and every valve and port thread.

What came out differently from the paper:

- **Tote caps:** the threaded elbow's two legs were swapped on paper. The hoses start 8.7mm higher over each cap. The gaps under the cage rail stay 2.4 and 2.7mm.
- **Check valve CV-1** (X1) stands 28mm nearer the riser, and the notch for it in the spine board moved with it. **CV-2** stands 5mm further from its tee.
- **P-05's hose to X3** ends 25mm nearer the pump, so that it clears the rear panel.
- **P-02's suction hose** has one more bend, to pass the block behind BV-01.
- **The upper spine board** is 12mm shorter, not 8.
- **Seven clip blocks and 24 clips fewer:** a hose takes none.
- **P-01 to ACC-01:** the slit in the far-lower board stays; its two clips go.
- **Plywood:** the same five sheets, laid out anew. Three strips of small pieces are enlarged on Plywood Sheet 3 in place of two.
- **Still not drawn:** the threaded connectors of TAP-01, the spray riser and the ACC-02 to BV-05 line. They are counted in the parts list.
- **Cost: +$126** (the paper said +$211). The model needs fewer spare elbows, pipe, clips and screws than I had counted.
- **Two unions** (`union-half`) are still on the parts list, for taking the pumps and the filters out as units. With the hoses nothing needs them. I left them in; see question 139.

**Questions**

- **128a:** OK to build all the lines this way, once one swivel elbow has been measured?
    - **Answered** "ys", 2026-12-28, with the assumed elbow size. Built the same day.
- **128b:** withdrawn, nothing to answer.
- **128c:** OK to add the gauge before F-01 and the two lines in the manual?

#### P-04 against the new jets (worked out 2026-12-27, not measured)

- **Clean filters:** the line pushes back with about 9 PSI: 1.5 for the lift, 2 for pipe and fittings, 5 to 6 for the three filters. The only filter figure found is for a carbon block of the same size, [4 PSI at 4 GPM](https://evoqua.com/en/evoqua/parts--consumables/cartridge-filter/big-blue-carbon/pentek-big-blue-carbon-filter-epm-10-micron) (from a search result); the other two are my guess.
  P-04 keeps up to about 12 PSI. So clean filters pass, with little to spare.
- **Part clogged:** the pump falls behind and the tray fills from the pinhole side. This is where it stands after three passes with no pause:

| Push-back | P-04 moves | Falls behind by | Standing in the tray | Deepest | Reaches | Gone after the spray stops |
|---|---|---|---|---|---|---|
| 12 PSI | 2.46 GPM | nothing | a film | | | 30 seconds |
| 20 PSI | 2.11 GPM | 1.3 L a minute | 24 L | 7mm | 1.5m into the tray | 3 minutes |
| 30 PSI | 1.65 GPM | 3.1 L a minute | 56 L | 11mm | the far rim | 9 minutes |
| 40 PSI | 1.14 GPM | 5.0 L a minute | 91 L | 15mm | all of it | 21 minutes |
| 45 PSI, pump off | 0 | all of it | 170 L | 23mm | all of it | not until the filters are changed |

- **It stays in the tray.** The near rim is 47mm high at its lowest. With P-04 dead it takes more than two prints' water to reach it.
- **What it does harm:** the print. Its pinhole-side edge lies in used, iron-laden water instead of being rinsed. The last 30 seconds in the manual (step 4.2.17) are then too short.
- **What the operator sees:** water that stays under the near walkway's grating and creeps out over the print from that side, a little further on each pass. Nothing else tells them: there is no gauge on the filters.
- **Proposed, comes with the pipe lines:** a pressure gauge on the line into filter F-01, change the sediment filter at 12 PSI. In the manual: if water stands past the near walkway, close BV-06 until it clears. Setting 3W-DV-02 to Waste also goes round the filters.

### 129. The tray's joins as weirs

- **Now:** each end panel lies on the middle panel at its join, and climbs 2.5mm to do it: one sheet (1.5mm) and the silicone (1.0mm). In the gutter that is a dam. 2.35mm of water stays behind each join, 1.0m back
  along the gutter, 0.11 L at each. On the floor none stays, as the floor falls along the joins.
- **Your rule:** "water flowing over, the lapped plates shoudl form a cascade, like a wier, nit a dam". So along the water's way the metal may never rise: the upper sheet falls right to its edge, and the water drops onto the lower one.

| | 1. End panels 2.5mm higher, whole | 2. Middle panel 2.5mm lower, whole | 3. Only the end panels' gutter 2.5mm higher | **Recommended: end gutters 3mm higher, middle floor 3mm lower** |
|---|---|---|---|---|
| Water left behind the join | none | none | none | **none** |
| Any rise on the floor | none | none | still climbs 2.5mm | **none** |
| Gutter depth | 7mm | 7mm | 4.5mm, growing to 7mm in the last 60mm: can't be folded | **4mm, the same on all three panels** |
| Beam to walkway arms, least gap | 1.0mm, was 3.5mm; run empty it touches (2.2mm today) | 3.5mm | 3.5mm | **3.5mm, no change** |
| Pickup well | 6.4mm | 3.9mm: the strainer stands 3mm off its floor, so the pump sucks air 0.9mm below the gutter | 6.4mm | **6.4mm, no change** |
| Build error at the lap that still leaves a fall | 0.2mm | 0.2mm | 0.2mm | **0.7mm** |

- **Recommended:** split the step between the two. The end panels' gutter goes up 3mm on thicker shims; the middle panel's floor comes down 3mm on thinner ones. The gutter is then 4mm deep everywhere, was 7mm. The drop over the
  edge is 2.5mm; the other 0.5mm is there so that a small building error can't turn the fall into a climb. Checked point by point on the gutter and over the whole floor: no rise anywhere, also where the floor dips toward the pickup beside the join.
- **What stays:** the wheels, the wheel path and the beam (they stand on the end panels' floor); the middle gutter, the pickup well and strainer; the bolts, blanks, rim folds and corner folds. The two steps still nest: both 4mm.
- **What changes:** the gutter fold, 4mm on all three panels. The two wheel bridges, 5.5mm tall instead of 8.5mm. The middle panel's rim top, 3mm lower than its neighbors'. The jets stand 3mm further from the middle floor.
- **Shims:** the end gutter shims are up to 15.0mm thick at the tray's ends, more than the ½in sheet they are cut from. Bond a strip of ⅛in black HDPE under the outer 920mm of each: offcut of `panel-pp-skins`, to be confirmed. Their last 60mm before the join is planed down 0.5mm.
- **Tolerance:** step between the end shim and the middle shim 3.0mm ±0.3mm; silicone 1.0mm ±0.3mm, set with 1mm spacers. Both at their worst still leave a fall.
- **The silicone bead** runs down from the edge of the upper sheet and is tooled flush, never above it.
- **Bolt heads:** one M6 head, 10mm wide and 4mm high, stands in a 97mm wide gutter. The water passes on both sides and nothing stays behind it, as the sheet falls there. A low head saves under 1mm and is not worth a second part.
- **New checkpoint:** before the shims are bonded, pour 1 L at each end of the gutter. After five minutes no water may stand behind either join.
- **The price of it:** a 4mm gutter carries less. At the 2.5 GPM of the jets in question 130 the water runs about 4mm deep at the joins and 5.5mm at the well, so while the jets run it covers a strip of floor beside the gutter, up to about 100mm wide near the pickup. The cloth starts 50mm
  from the gutter. It drains when the jets stop. Today's 7mm gutter holds that flow.
- **Not checked:** how flat the container floor is; the shims are set to it at checkpoint 4. The flow depths are sums for a plain channel, not a test.
- **Cost:** none expected; one more ¾in sheet, $178, if the offcut is not there.
- **Changes if yes:** the tray in 3D; Spray Bar Sheets 2, 6, 7, 8, 9 and 11 where they show the tray, Tray Slope 1 to 4; report §2; the shims' and bridges' parts lines; build checkpoints; the clearance run again.
- **Pictures:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/129-tray-join-versions.png`, `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/129-tray-join-recommended.png`
- **Built 2026-12-27**, on the owner's "129 - go with both recoemndations". The offcut is there: the first two `panel-pp-skins` sheets each leave a 259 × 2,438mm strip. Five more mixing nozzles, $12, for the gutter shims' bonds, which had not been counted. The clearance run again: 3.8mm in service (was 3.5), 7.4mm parked empty (7.0), 2.9mm run empty over the whole travel (2.2).

### 130. The spray jets

- **Now:** 40 DIG 110B jets, one every 104mm. We draw an elbow with a round 90° cone pointing down, and the report counts 104mm wet per jet at 4.8 GPH.
- **What the maker shows** ([DIG, spray jets](https://www.digcorp.com/homeowner-drip-irrigation-products/spray-jets/), page and photos opened): a straight jet in two pieces, a cap on a blue base with a threaded barb. The water leaves the side of the cap in a flat fan, a quarter circle wide. It is made to
  stand upright in a flower bed. 15 to 30 PSI, 10.5 GPH at 15 PSI. No drawing.
- **What it would do on our bar:** screwed into the side of the pipe with its slot down, the fan is a thin line along the bar, 69mm wide on the floor. 35mm stays dry between jets, a third of the print on every pass, always in the same places.
- **Pressure:** 40 of them at 15 PSI need 7 GPM. Our pump gives 3.5 GPM only with an open outlet: 2.54 at 10 PSI, 2.11 at 20 PSI (its data sheet, on file). So they would run at about 2.5 PSI, far under the maker's 15.

| | DIG 110B, as listed | DIG 110B at 69mm, 60 jets | **Recommended: half-circle jet** | Holes drilled in the pipe |
|---|---|---|---|---|
| Wet along the bar | 69 of 104mm | all, no overlap | **all; between 0.8 and 1.3 of the average** | thin streams, 26mm apart |
| Flow and pressure at the jets | 2.9 GPM, 2.5 PSI | 3.1 GPM, 1 PSI | **2.5 GPM, 9 PSI** | 3 GPM, 0.4 PSI |
| Maker's range | 15 to 30 PSI | 15 to 30 PSI | **5 to 30 PSI** | none |
| Risk | dry strips | pressure far too low | **mist where the flat ends of the fans meet** | streaks in the wash; burrs clog the holes |

- **Recommended:** [DripWorks MSBL180-10, "Mini-Jet, Black", 180°](https://www.dripworks.com/mini-jet-black-10-pack) (page and photos opened): one piece, 10-32 thread, "gentle, flat spray", 4.8 GPH at 15 PSI, works from 5 PSI. Same 40 places, same 104mm, slot straight down. The next jets' fans overlap, so no strip stays dry.
- **About your "barbed connection":** both real jets have a 10-32 thread and a smooth, pointed tail, no ridges. They are screwed into a hole in the pipe wall. Sheets 4, 5 and 7 would show that thread in place of the ridges.
- **Why 180° was ruled out before:** the report says it sprays sideways. That is so for a jet standing upright. Lying on its side, the half circle points down and its ends run along the bar, inside the tray.
- **The hole:** our punch is for ¼in barbs. Whether it suits a 10-32 thread in a 1.55mm wall is not known. Test it on a pipe offcut; else drill.
- **Bench test before the pipe is made:** one pack in a 1m offcut, on the real pump, 34mm above a sheet of paper. Look for dry strips, leaks and mist.
- **The report is wrong on the pump:** it says 3.5 GPM at 45 PSI. That pump shuts off at 45 PSI. Pumping times in the daily consumption report use 3.5 GPM: at 2.5 GPM a wash takes 1.4 times as long. Energy per wash to be worked out again if yes.
- **Not known:** the jet's sizes (taken from the photo: 8mm from pipe wall to slot, 12mm to its end), its plastic, and how much the fan leans away from the bar. The hose and fitting loss is my estimate, 3 PSI at 2.5 GPM.
- **Cost:** 5 packs at $2.25 = $11, was $17. Second supplier not found yet.
- **Changes if yes:** constants, 3D, Spray Bar Sheets 2, 4, 5, 7 and 9, report §3.3 and §4.1, plumbing and consumption reports, parts and costs, a checkpoint for the bench test.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/130-spray-jets.png`
- **Built 2026-12-27**, on the owner's "130 - go with the recoemndation". The slot sits 34.4mm above the floor, 37.4mm over the middle panel. The thread is on Spray Bar Sheets 4, 5 and 7. Two new checkpoints: the bench test, and the tray's level with the spray and the drain both on.
- **Wash times:** 15 gal at 2.46 GPM takes 6 minutes, so each of the manual's three passes is now 6 minutes (was 5). The water per print is unchanged. Emptying a tote: about 65 minutes, was 47.
- **Found while building, the print's side edges:** they have jets on one side only. The left edge gets about 0.4 of the average water and reaches the normal range 26mm in; the right edge about 0.7. The end jets can't move out, the pipe's fold-back is beside them. The bench test looks at it.

### 131. Right walkway: a lock screw and a grating clip in one place

- **Now:** the inner beam is held to its wall cleat by one M6 screw, down through the beam, 27mm from the wall. The grating clip at the same corner has its screw 30mm from the wall, in a rivet nut in the same beam.
  The two holes, Ø6.6 and Ø10, cut into each other, and the lock screw's head would sit on the rivet nut. It is the same at the near and the far wall. Found by a new check for holes with too little metal between them.
- **Recommended:** the lock screw 45mm from the wall. The holes are then 15mm apart, with 2.9mm between the screw's head and the nut's flange. The screw stays 10mm from the end of the cleat's shelf (9mm is the least).
- **Why not move the clip:** it belongs at the corner of its grating piece.
- **Checked with the screw at 45mm:** no new clash and no new joint fault. Not checked: the bars of the grating are not drawn, so the head may need one bar notched.
- **Cost:** none. Same screw, same tap.
- **Changes if yes:** walkway Sheet 11, the 3D, the walkway report.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/131-beam-lock-screw.png`
- **Answer (2026-12-27): "approved". Built:** the 3D, walkway Sheet 11, the walkway report. The grating has a pocket, Ø14 × 5mm, over the screw's head (133, number 3).

### 132. The left walkway's floor plate

**Decided 2026-12-27, not as recommended.** "the plate will need to be secured into the beam, but the exact position will need to be determined when the containe ris pirchased. So the attachement can eb "ideal" assuming the beams are underneath to secure through". On the rib: "yes".

**As built**
- **The beam:** one floor cross-member drawn under the plate's door side, centered at X95 and labeled as assumed on every sheet. It is a constant of its own (`FLOOR_PLATE_MEMBER_X`), so the members under the IBC plate are untouched.
- **Why X95:** the hold-down wants to be far from the tray edge the plate tips on (X280), which is 185mm away. Nearer the doors than X91 the container's corner castings are in the way. The screws pass between the light trap's apron base (to X40) and the legs' feet (from X110).
- **The screws:** 20 in one row, the same #14 × 3½in self-drillers as before, now drawn for real. Four to each long leg, two to each end leg, two beside the pivot post, two between. A long leg lifts with 4.3 kN, 1.1 kN a screw, a sixth of what pulls one out.
- **How far in it still holds:** to X187 with a factor of 3. Between about X100 and X187 the screws move beside the feet. Further in, or with no member there, the fallback is (e) below, the sill.
- **The pull-out figure now has a source:** [ICC-ES ESR-1976](https://icc-es.org/wp-content/uploads/report-directory/ESR-1976.pdf), Table 2: 398 lbf allowable for a ¼-14 screw in ⅛in steel at a factor of 3, so 5.3 kN at failure. The 6.5 kN used for 4mm steel is worked out from the same rule, not quoted. The report covers another maker's screws.
- **The rib:** 5/16in, 110 × 80mm, on all five feet; feet 80mm wide, bolts 44mm apart. The proposal said 60mm high. At 60 the rib pulls on the post's thin wall with a factor of only 1.45; at 80 it is 2.09. The height is a detail inside the approval, and the owner is told of it.
- **Stress:** foot and rib 32 MPa, where the bare foot had 583; steel yields at 250. The foot, the rib, the post's wall and the screws are now rows in the strength table.
- **Room:** the rib's top is 121mm under the swinging panel, 44mm under the drum cage and 19mm under the grate. Its tip is 75mm clear of the apron base. A Ø25mm socket on the bolts beside it clears the weld by 0.5mm; that socket size is assumed, so try one before welding.
- **Not known until the container is here:** the real members, their steel and thickness.

**The options as they were put**

*Recommendation changed later on 2026-12-27: (e) replaces (d), for the reason under "Where the load goes next".*

- **Your question:** yes, the anchors go into the plywood. They should have gone on into steel, and there is none: the plate covers X0 to X280, the door sill ends at X0 and the first cross-member starts at X282.5. The strength table counts on steel that isn't there.
- **What it must hold:** 300 lb on the end of a long arm lifts the door side of the plate, with about 3 kN per leg. On the road the hinged panel's pivot post adds 2.6 kN sideways and 0.48 kN·m.
- **Getting underneath:** not on level ground. The members stand 27mm above it.

| | (a) Plate on to X330, first member | (b) Bolts to plates underneath | (c) Steel under the ply, sill to member | (d) Screws into the ply | **(e) Plate on to the sill** |
|---|---|---|---|---|---|
| Hold-down per leg | 29 kN: the screws stand 25mm from the tipping edge | 1.7 kN on each outer bolt | same bolts, into steel | 3.6 kN over 8 screws, 5 times over | **2.8 kN over 3 screws, 0.85 kN each, 6 times over** |
| The floor sheet | lifted | lifted | left alone | lifted | **only pushed down** |
| Members elsewhere | fails either way | may stand where a plate goes | cut again | the arm drops more | **fine to about 500mm apart** |
| Fitted from | above, tray out | below, box lifted | below, box lifted | above | **above** |
| Cost (my estimates) | +$40 to $80 | +$30 to $60 | +$60 to $120 | about $0 | **+$5 to $10** |

- **Where the load goes next.** (b) and (d) hold the plate to the ply, but then the ply wants to lift off the container. Worked out for a strip of floor 370mm wide:
  - Sheet held at the sill: its factory screws there take 2.5 kN per long leg. The arm's end drops 0.5mm.
  - Sheet free at the sill: the first member's factory screws take 1.8 kN (1.2 by a simpler sum). The ply bends at 16 MPa, and the arm's end drops 11 to 18mm. The spray bar passes only 6mm under it.
  - So (b) and (d) depend on factory screws nobody has seen.
- **Recommended, (e):** the same plate, 294.5mm wide instead of 280. It uses the free 15mm of sill between the floor and the door frame. The 20 self-drilling screws already on the list go through it into the 4.5mm sill, 112mm apart. The same screw already holds the door frame there. Eight short #14 × ¾in screws from the pipe-clip packs keep the tray edge flat.
- **Any container:** every one has a door sill, so the hold-down no longer depends on the members. They only carry the push: nothing measurable at 305mm, the arm's end 2mm lower at 400mm, 6mm at 500mm. Wider than that needs a bearer under the tray edge.
- **It is a tight fit:** the screw's flange clears the door frame by 0.4mm and its thread clears the sill's inner wall by about the same. The plate goes in before the frame. Both sizes are assumed, so the holes are drilled after measuring.
- **Checkpoint 2, new lines:** the sill's top at the floor's level, its thickness (the screw drills 5.3mm; if thicker, drill and tap M6), and the free strip beside the frame. Factory floor screws present and tight at the sill and the first two members. The first member's position.
- **If factory screws are missing:** (e) doesn't pull on them. Fit the same self-driller from above, heads sunk in the ply, two per leg into each of the first two members, before the tray goes in.

**Also found: the foot plates are too weak.** With 300 lb on a long arm the 5/16in foot bends up between its bolts and the post at 666 MPa, and the steel yields at 250. The short legs reach 336. The strength table never checked it. This holds for every option above.
- **Fix:** a 5/16in rib, 110 × 60mm, welded between post and foot, down the middle of the bolts. The foot becomes 80mm wide, was 70, and the bolts stand 44mm apart, was 36, to make room. Stress drops to 53 MPa.
- **Changes if yes:** constants, 3D, Walkway Sheets 4, 6, 9 and the support details, the floor map, report §5.2 and §9, parts and costs, checkpoint 2, construction step 1.8, Hinged Panel report §5.5 (the plate its post stands on).
- **Not known:** the real sill and members.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/132-floor-plate-options.png`

### 133. Fasteners that meet a part outside their own joint

Found 2026-12-27 by `hardware_check.py`, a new check: every bolt, screw and rivet with its washers and nut against every part that is not in its joint. It grew
out of your shelf review: the hinge's wall screws in the edge of the board, approved and built separately. All eight are built; 2 to 7 on 2026-12-28, after your "yes".

| | Where | What meets | Recommendation |
|---|---|---|---|
| 1 | Shelf, folded up, both sides | The eye bolt in the wall stands where the folded board ends: 8.5mm into the board, 4.8mm into its front lip. The eye bolt at the board's corner runs into the wall's anchor plate, which covers the hollow it should drop into. **The shelf could not fold flat** | **Approved and built 2026-12-27.** Chain anchors 50mm higher, 280mm above the hinge. The plate's lower edge stands 9mm above the corner eye (its weld 6mm), and the wall eye 24mm above the folded front lip; both are now asserted, and the folded shelf has no exception left in the check. Each stay is 312mm from eye to eye, 227mm of it chain, so both come out of the 3ft length. Pull 83N per chain, was 91N |
| 2 | Light trap bay, both side walls, 66 rivets | The blind end of the rivets along the bay's mouth stands 2.3mm into the cage post behind the skin | Drill on through the post's wall and use the next longer rivet, `ll-rivets-housing` (97525A435, grip 7.9 to 9.5mm; it would hold 9.4mm). 24 of its pack of 100 are used, so the 66 cost nothing, and the shorter rivets need 4 packs instead of 5 (−$14) |
| 3 | Right walkway, both ends of the inner beam | The head of the beam's lock screw stands 4mm into the grating above it | A round pocket in the underside of the grating, Ø14 × 5mm: 1mm over the head, 2mm around it. At the Ø16 first written here it came within 0.7mm of the grating clip; at Ø14, 1.7mm |
| 4 | Bottom right corner plate, both sides | One washer sits 1.1mm on a weld | Leave that weld out for 20mm at the washer. It runs past both sides, so stopping its end short, as first written here, does not help. Safety factor 11.3 → 10.7 |
| 5 | Main panel, behind the battery shelf | The nut and washer of one wall stud sit under the shelf's back angle (3.4mm) | That stud 12mm lower: 2.6mm to the angle, 4.0mm to the battery in front |
| 6 | Main panel, behind the fuse box | The tip of the (+) busbar's upper screw stands 3mm into the head of a fuse box screw | That box screw 14mm lower: 8.0mm between them. Not 12mm to the side, as first written here: one way its head leaves the box, the other way only 1.7mm is left |
| 7 | Main panel, right-hand lip | A screw of the inverter's inlet box crosses a screw of the plywood lip (2.6mm) | That lip screw 12mm lower: 9.4mm between them, 6.9mm to the inlet box |
| 8 | Left walkway's floor plate | No clash: the four holes for the pivot post's floor bolts are in the hinged panel's drawing of the plate, and missing from the walkway's own | **Done 2026-12-27.** The four holes are in the walkway's plate; drawing only |

- **Pictures of 2 to 7,** now and proposed, cut through the real parts: `proposals/133-fasteners.png`. Each moved part was tried against everything around it.
- **Number 1, more:** the folded corner eyes clear the corrugation by only 1.9mm, on the wall shape we assume. [Checkpoint 2](build-checkpoints.md) now has a line to measure the hollow behind both corner eyes before the anchor plates are welded.
- **Known before, still waiting:** the tray's seam bolts in the shim and the floor (decision 5) and Fan A's louver box screws (35). The light trap's end brushes and channel strips are resolved: `main`'s layout is built in the Python definition (2026-12-29).
- **Not faults:** 160 kinds of contact are explained in the check itself, most of them a fastener in a hole its part is drawn without. The one to know about: the rivet heads at the drum's ends press about half a millimeter into the foam seal.
- **How it is measured:** the camera as when printing, and the shelf also folded up. The film plane at its limits, the panel's swing and the drum's turn have their own checks, which already include the fasteners.

### 134. The shelf's chain plates

Found 2026-12-27; older than the change to the chains' height. The report wants a flat behind each chain plate and a hollow behind each corner eye bolt when the
shelf is folded, and both are at the same place along the wall (X1210 and X1750). On the drawn wall the plates stand 17 to 23mm off it and their welds 23 to 28mm.

**Recommended:** one steel bar, 620 × 80mm × 5/16in, at the same height, X1170 to 1790, tapped M8 at both eyes. It is welded 40mm at the top and bottom on the flats at
X1330 and X1608, the two the hinge plate stands on. It touches nothing but the wall; the nearest part is the electrical panel's board, 27mm away. With the shelf
folded, the front lip clears it by 5.4mm and the corner eyes by 9.4mm. Picture: `proposals/134-shelf-anchor-bar.png`.

**Built 2026-12-28.** The bar is on shelf Sheets 1, 2, 3 and 5; Sheet 5 has its shop view. Two new rows in the shelf's load table, with one chain pulling alone: the
bar works at 9 MPa of 250, the wall flat behind its top weld at 40 MPa of 250 (the wall's steel grade is an assumption). `build-checkpoints.md` has a row to find the two
flats before anything is welded. The cost doesn't change.

### 135. The long arms' weld on the left walkway

Found 2026-12-27 by `weld_check.py`: at Yd 800, 1180 and 1560 the 4in arm meets a 2in post, so half of its weld has nothing behind it. You approved a wider post on
2026-12-28, 4 × 2in with a 3/16in wall on 127mm wide feet, if nothing touches. **Nothing does touch** (nearest part 4.3mm away), but the
check of its strength found something else. It is not only the weld: the arm meets every post at its open top end, level with the top. The arm pulls the top of the post
toward the walkway, with 36kN on the long arms, and at an open end only the edges of two thin side walls hold it. Our strength table has no line for that. **The two short-arm posts have the same fault.**

**Built 2026-12-28, after your "yes", for all five posts:** the same outside sizes with a 1/4in wall (4 × 2in for the long arms, 2 × 2in for the short), and a 1/4in plate let into the open top,
welded all round and ground flush. Nothing gets bigger outside, and the clash check on the parts as built is clear. Picture, today, approved and proposed: `proposals/135c-post-top-plate.png`.

How many times the design load each version carries (a person of 300 lbf at the arm's end; our rule asks for 2):

| Post and top | Long arm: model | Long arm: published rule | Short arm: model | Short arm: published rule | What gives way first |
|---|---|---|---|---|---|
| Today: 2 × 2in, wall 0.120in, open | **0.25** | no rule for a half-backed weld | **1.0** | 0.8 | The post's side walls |
| Approved: 4 × 2in, wall 3/16in, open | **1.0** | 0.9 | | | The post's side walls |
| The same + 3/16in plate | 1.75 | 1.75 | 1.9 (wall 0.120in) | 1.55 | The post's side walls |
| The same + 1/4in plate | 1.9 | 1.75 | 2.0 (wall 0.120in) | 1.55 | The post's side walls |
| The same + 3/8in plate | 2.0 | 1.75 | 2.0 (wall 0.120in) | 1.55 | Post and arm together |
| Arm laid across the post, end capped | 1.5 | not worked out | 2.4 (wall 0.120in) | not worked out | The arm's own sides, over the post |
| **Wall 1/4in + 1/4in plate** | **2.4** | **2.3** | **2.6** | **2.5** | **The arm** |
| The arm alone, held rigidly | 2.4 | | 2.75 | | |

- **All at 250 MPa,** the figure every table here uses. These are loads at which the steel gives way for good. Our table's 1.99 for the long arm is where it first starts to yield.
- **At 46 ksi** (317 MPa, A500 grade B tube) every figure is 1.27 times higher, and the 3/16in post with a 3/16in plate would reach 2.2. The parts list doesn't ask for that grade, so
  the recommendation doesn't rely on it.
- **The arm is then the limit.** No better post gets the long arm past about 2.4. More than that needs a thicker arm.
- **Arm across the post:** enough for the short arms, not for the long ones. A hand sum of the shear in the arm's two sides over the post gives 1.3, or 1.6 with the help of its top and bottom.
- **The model** is one I wrote: steel cubes of 1/16in, half the joint, loaded in steps of an eighth until it no longer balances. The table gives the last load that held.
- **The published rule** is a different method: equal-width tubes in bending, equations 5.3 and 5.5 of
  [CIDECT Design Guide 3](https://res.cloudinary.com/engineering-com/image/upload/v1691093793/tips/CIDECT-Design_Guide_03_Ed02_mhxoam.pdf), which is for joints away from the end of a tube. For an open end the
  [Steel Tube Institute](https://steeltubeinstitute.org/wp-content/uploads/2020/09/HSS_Article_RectangularHSS_CloseToChord_0517_060120.pdf) quotes half of that, and all of it with a plate welded over the end; its tests were pulls, not bending.
- **How far apart they are:** with a plate, 0 to 6% where the wall is 3/16 or 1/4in; on the 0.120in posts the model is up to a quarter higher. At an open end the model is 14 to 30% higher.
- **Welds:** the plate's own needs a 5mm deep bevel; each long side then carries 18kN of 59kN. On top, the arm's weld has to be a bevel ground flush, because a fillet would stand under the deck: 2.4. Underneath, the 5mm fillet as today.
- **As built:** walkway Sheets 4, 5 and 10. The post's weld to its foot is 5mm deep on the tray side, was 3mm, because the wall is now thicker. New figures: post 8.5, its weld to the foot 6.5, its wall at the rib 7.1, foot with rib 8.4, arm's top weld 2.5, the plate's weld 3.0.
- **Cost:** $45, $50 or $60 more (low, mid, high). 4 × 2 × 1/4in tube is [$37.17 for 12in](https://www.speedymetals.com/showproduct.aspx?productid=4714), enough for the three posts, less than the 3/16in at $40.33. The short posts and the plates are small pieces, about $10 to $20 together (an estimate).
- **Why the steel blocks were dropped:** a wider post backs the whole weld with one piece in place of seven. The blocks would also have left the open top as it is.

**Other tubes that end at a joint,** looked at for the same fault. Nothing changed:

- **Wall brackets (WW1, WW2):** on flat plate. Not affected.
- **Right walkway:** its two cantilever arms are solid bar on flat plates. The end beams meet the long beams near their ends (WW5), where the load hangs between two supports and bends the joint little: about 3 or more by a rough sum.
- **Deck end seats (WW11):** they carry weight straight down with almost no bending. Not affected.
- **Tote frame:** the top rails meet uprights with open tops. The force is 7.6kN against about 50kN, half of the full figure for an open end.
- **Hinged panel:** the top rail and the bottom beams meet the free-edge stile at its open ends. No table gives the bending there. My rough sum, with the skins giving no help, is 2 or more. **Worth a proper sum before the frame is welded.**

### 136. The riser trunk's studs

Found by the same check. The trunk runs up the wall midway between the two flats that carry the panel, so it is always over a hollow, wherever the folds turn out to be.
Its two 16mm studs, at Z1652 and Z2268, are drawn 28mm in front of the wall.

**Recommended:** a longer M5 stud welded to the bottom of the hollow, with a 28mm sleeve for the trunk to stand on. The trunk doesn't move. Stud and sleeve lengths come from
the measured hollow. Picture: `proposals/136-riser-trunk-studs.png`. **Built 2026-12-28:** electrical Sheet 3, Detail A shows it; that detail now cuts the wall at the hollow, where the riser stands.

- **Stud to source, 2 needed:** M5 × 0.8, 40mm long, capacitor-discharge weld stud, ISO 13918 type PT, copper-plated mild steel, flange about Ø6.5, the same kind as
  `cd-weld-stud-m5` (16mm). Through the 28.4mm hollow, the trunk's 1.5mm base and the 5mm nut, 5mm is left over.
- **Sleeve, 2 needed:** 28mm long, hole 7mm or more to pass the stud's flange, outside 12 to 16mm. The acetal tube on the list (`fp-axle-spacer`, 5/8 × 3/8in, 2ft) should have
  enough left after its 16 spacers; nothing to buy.

### 137. The shelf's transport latch

The parts list, the report and the manual had a cam latch (1619A74, $30.57), but no drawing showed where it goes. It doesn't suit: its stud would stand out of the work surface with the shelf
down, and its cam barely catches the bar of 134. (Its hole is 11/16in, 17.5mm, as on the hinged panel's tab.)

**Built (2026-12-28): a small L-handle cam latch, McMaster 4955N11, $16.54.**

- It sits in a 60mm piece of 2-1/2 × 2-1/2 × 3/16in steel angle, welded under the chain-anchor bar at X1410. The handle faces the room.
- **Closed:** handle and cam point down. The cam lies 11.7mm over the folded shelf's edge, on a strip of felt. **Open:** a quarter turn, handle and cam level.
- The felt is 1.5mm thick, from the end of the roll already bought for the hinged panel's channels.
- **Fold checked with solids over the whole swing, latch open: nothing touches.** Smallest gaps to the shelf: angle 3.1mm, latch body 4.1mm, cam 6.4mm, handle 8.1mm.
- **Around it:** it stands 81mm off the wall. Nothing but the bar and the wall is within 130mm; the light cone, the film plane's travel, the tap and the walkway are all further away.
- **Strength,** with an assumed pull of 300N at the cam: the angle has a safety factor of 2.6, its weld 11. The maker gives no rating for the latch.
- **Not from the drawing's dimensions, scaled off it:** the flange, the nut, the clamp screw and the far face of the cam's tip, 0.92in from the flange.
- **To check on the real parts** (three rows in the [build checkpoints](build-checkpoints.md)): the angle against the real folded shelf before it is welded; that the cam can point the same way as
  the handle, since the drawing shows them opposite; the shape of the hole.
- Cost: $12, $10 or $8 less than the first cam latch (low, mid, high). The angle's price, $2 to $6, is an estimate.
- Shelf Sheets 2 to 5, manual steps 1.7.3 and 5.5.7. Picture: `proposals/137b-cam-latch.png`.

### Wall fixings that miss a flat

All 216 welds and 53 welded studs were checked, and everything fixed to the two side walls was measured against the drawn folds. Besides 134 and 136:

| Where | Distance to the wall behind it | Can measuring settle it? |
|---|---|---|
| Hinged panel's two wall tabs, four bolts at X90 | 28mm at the bolts, with 28mm sleeves; the plate touches no flat | Yes: sleeves cut to the hollow |
| Transport stay's two inside plates | Bolts at X1757: 28mm. Bolts at X1667: 3 to 16mm, on the slope of a fold | Yes: about 40mm nearer the door, both rows find a level seat |
| Film rail seats, all corners, outer bolts (X314 and X4569) | 20 to 28mm, where the slope meets the hollow | Partly: the seats can't move, so those sleeves may need an end cut to the slope |
| Right walkway's corner plates | Bolts at X4543: 28mm. Bolts at X4704: 0 to 6mm, on the edge of a flat | Yes: sleeve cut to the hollow; the edge ones partly, like the film rail seats |
| Right walkway's wall cleats, X4354 | 0 to 4mm, on the edge of a flat | Partly, the same |
| Cooler box, bolts at X1290 and X1370 | 0 to 5mm, on the edges of a flat | Yes |
| Ground wire's lug, X2124 | 0 to 6mm, on the edge of a flat | Yes: move the screw 10mm |

The rest is meant to stand off the wall (the boards, the fixed boxes beside the panel with their foam strips, the pinhole adapter) or sits on a flat. Two finds are drawing only:
the drum's mount-plate welds are drawn on across the plate's round hole, which the strength sum already leaves out, and the last few millimeters of one deck-seat weld (WW11)
stand 1mm off a bend.

### 138. The pivot-edge stile's open ends

- **Problem:** you had the left walkway posts closed at the top because an open tube end is weak. The hinged panel's stiles are open too. The stile at the free edge is strong enough. **The one at the pivot is not, by the published rule:** the far bay's bottom beam joins it at its open foot, and carries most of the leaf there.
- **Real or drawing?** Real.
- **Safety factors, 2 wanted:**

| Joint | Load that governs | Published rule, today | Computer model, today | Rule, with a plate | Model, with a plate |
|---|---|---|---|---|---|
| Free-edge stile, bottom beam | braking on the road, 0.8 g, top stay alone | 4.4 | 9 | | |
| Free-edge stile, top rail | the same | 2.4 | 9 | | |
| **Pivot-edge stile, bottom beam** | braking on the road, 0.8 g, bottom stay alone | **0.89** | 2.25 | 1.77 | 3.25 |
| Pivot-edge stile, bottom beam | the same, both stays carrying | 1.06 | | 2.12 | |
| Pivot-edge stile, bottom beam | swinging the panel by hand | 1.40 | 2.75 | 2.79 | 4.25 |
| **Pivot-edge stile, top rail** | braking on the road, 0.8 g, top stay alone | **1.34** | 3 | 2.68 | not run |

- **Why the two differ:** the rule ([CIDECT Design Guide 3](https://res.cloudinary.com/engineering-com/image/upload/v1691093793/tips/CIDECT-Design_Guide_03_Ed02_mhxoam.pdf), Table 5.1 and eq. 5.15) halves the strength of a joint at an open end. It also knows nothing of the hinge bracket welded to the stile at the same height. The model has the bracket and the true shapes, but it is my own and nobody has checked it.
- **Recommended:** a 1/4in plate let into both ends of the pivot-edge stile, welded all round and ground flush, as on the walkway posts. Nothing gets bigger outside. The 1.77 that is left is by the rule, for one stay carrying alone. With both stays carrying it is 2.12.
- **If you want 2 by the rule in every case:** the plates, and that stile in 3/16in wall instead of 0.120in. That gives 2.9. It needs one more length of tube and makes the panel heavier; I have not priced it.
- **Cost:** two small plates from 1/4in offcuts, about $5 (an estimate).
- **Sheets it would change:** hinged panel sheets that show the stile, its weld table and cut list. They are signed off.
- **Assumed:** steel at 250 MPa, as the parts list says A500/A513 and names no grade; where the weight sits in the leaf; the skins give no help; 1 kN of pull at each latch.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/138-pivot-stile.png`
- **Now:** nothing changed.
- **OK to weld a plate into both ends of the pivot-edge stile?**

### 139. Two pipe unions with no job left

- **What:** the parts list has two unions (`union-half`, $4.96 each) and four male adapters for them, to take the pump board and the filters out as whole units.
- **Now:** every pump and the filter bank come off at a hose clamp. The unions were never drawn, and no line has a place for them.
- **Recommended:** take them off the list. It saves $13.
- **Built 2026-12-28 ("Make the change"):** `union-half` is off the list and `pvc-adapter-half` goes from 42 to 38. Both are sold singly, so the saving is real: 2 × $4.96 + 4 × $0.79 = $13.08. No report or manual named them; the bulkhead unions stay.

### 140. Taking the pickup strainer out for cleaning

- **What:** the strainer pushes 19mm up into its coupling and stands 3mm off the well's bottom. To pull it out, the pipe above has to rise about 20mm.
- **Now:** a clip with one screw holds the pipe 56mm from its top elbow, so the pipe can't rise. The sheet, the report and the manual now say so: undo that clip, lift the pipe, pull the strainer out. That is once a month, with a screw that goes into plywood and will wear its hole.
- **A:** keep it.
- **B:** one snap-in clip there: pull the pipe out of it by hand. The other five clips stay. With that clip open the next one is 444mm away, so the pipe bends up 20mm with about 14 to 55 N (my sum).
- **Leaving the clip off is no answer:** the pipe would sag about 2.6mm, and the strainer stands only 3mm off the bottom.
- **Recommended:** B. I have not looked for the part yet; a few dollars.
- **Picture:** Water system Sheet 4, Elevation B, the clip beside the elbow, and Detail D.
- **Built 2026-12-28 ("Change to snap clip"):** a [Spears CLIC-005](https://parts.spearsmfg.com/sourcebook/PIPETECH_PIPE_TID_T.pdf), for 1/2in IPS pipe, 19.4 to 21.4mm (ours is 21.3mm). [$3.99 at Midwest Supply](https://midwestsupplyus.com/products/spears-clic-005). It is the PA12 nylon grade, for indoors or out, UV resistant, -40 to 230°F long-term; the copolymer CLIC2-005 has the same sizes for about $2, but is for indoor use only, up to 194°F.
  - **How it opens:** it shuts right round the pipe and does not open by pulling. A flat screwdriver opens its catch; the pipe pressed down shuts it again. No screw is turned.
  - **On the road:** the maker gives a working load of 250 N, with a safety factor of about 3 in it, at 73°F. Bending the pipe up takes 14 to 55 N (calculated). The nylon is rated for the heat of the container; what the maker does not give is the working load above 73°F and the force at the catch.
  - **Open side up:** the pipe goes down through the walkway with about 5mm of play, so it can't come out toward the operator. The clip stands on a plywood ledge instead, and the pipe lifts straight up. Lifted 22mm in the model, the pipe, its elbows, the coupling and the strainer touch nothing but the next clip, 444mm away, where the pipe bends.
  - **Held by:** the same wall stud as before, through an 18mm back layer; the ledge is glued to it and has two #8 × 2in screws from behind; one #14 × 3/4in screw holds the clip. The pipe keeps its height, so the strainer stays 3mm off the well's bottom.
  - **Not published:** the size of the slot in the clip's foot. The maker's own fittings pass a 1/4in rod through it, and the screw is thinner than that. A build checkpoint tries the screw and the lift.
  - **Looked at and left:** GF KLIP-IT 167061086, an open clip that lets go by pulling: no pull given, and no US seller of the inch size found. Aqua Misters' 1/2in clamp: no sizes given. IPEX Cobra: needs a band to hold the pipe shut in.

### 141. Chemistry shelf: the front lip's screws by the corner eye bolts

- **Asked on Shelf Sheet 4:** "looks like the t-ney and wood screws are very close toegther, is that correct?"
- **Measured:** at each front corner the lip screw stood 9.8mm to one side of the eye bolt's tee-nut, 8.4mm clear of it. At the hinge edge the nearest pair is 50mm apart sideways, 40mm clear. The section turned them all into one cut, so they looked as if they touched.
- **Answer 2026-12-28:** "front lip - yes, makes the changes decribed".
- **Built 2026-12-28:** the front lip's two outer screws are 55mm in from the strip's ends (were 25mm), 20mm beside the eye bolt; the other three stay evenly spaced, 124.9mm apart. Five screws as before, $0. The end lips and the back lip keep 25mm.
  - **Clear of:** the eye bolt by 13.9mm, the latch's felt pad by 37.5mm, the end lips by 47.1mm. Folded up and latched: the anchor bar by 22.3mm, the latch angle by 34.9mm.
  - **Sheet 4:** four short sections in place of one, each fastener in its own cut, with its true distance to the one beside it.
- **Picture:** Shelf Sheet 4.

### 142. Corner apron: the battens' screws too near the edge

- **Found on Hinged panel Sheet 23:** the lower screw of each outside latch (D8, D9, E7, E8) stood 4mm from the batten's lower edge.
- **Answer 2026-12-28:** "Battens: make both 8mm taller, as in the picture? yes".
- **Built 2026-12-28:** both battens 54mm tall, lower edge Z188; every screw where it was. $0: the plywood still comes from the same five sheets.
- **Room:** clear down to Z112, the strip's own lower edge. The leaf lip's 4mm gap is unchanged, and the strips are out before the panel swings.
- **Still 7mm in:** each latch's upper screw from the batten's top edge. The lip above it leaves no room to grow.
- **Pilots:** Ø1.6 (1/16in), the drill the screw's maker gives for plywood ([91070A252](https://www.mcmaster.com/91070A252/)). Sheet 23 said Ø2.5.
- **Sheets:** Hinged panel 3, 16 and 23; plywood cut Sheets 1 to 3.

### 143. Pivot post: the thrust collar's weld

- **Found on Hinged panel Sheet 21:** the collar carries the whole swinging panel, about 330kg, and the report said only "fix it".
- **Answer 2026-12-28:** "Thrust collar on the pivot post: weld it on with a 5mm weld all round its underside? yes".
- **Built 2026-12-28:** 5mm fillet round the collar's underside, Z128 to Z133. $0.
- **Strength:** 279mm of weld on a 3.5mm throat carries 3.24 kN at 3.3 MPa; 145 MPa is allowed.
- **Clear of:** the floor plate's bolt heads by 90mm. The post's lower bushing band starts 47mm above the collar's underside.
- **Height:** three equal spacers, 106mm long, stood on the floor plate until the collar is tacked.
- **Bearing face:** no weld. Checked square to the post after welding, within 0.1mm across the bearing. The 0.1mm is a working figure, not from a data sheet: ask the machinist.
- **Sheets:** Hinged panel 10 and 21. The collar can be made and welded while decision 119 is open: neither hub choice moves it.

### 144. The pinhole wall hole, as step 3.10

**Changed 2026-12-29 by decision 157:** the shutter's dark slide closes the hole, in place of the blank plate and the closure strips. With decision 158's Ø340 adapter it stands 118mm from the pipe, 140mm from the hose and 199mm from the filter board.

- **Why:** at step 5.1 the electrical panel's plywood stands 112mm from the adapter's rim, with the wiring behind it, and the weld would be hot work beside both.
- **Answer 2026-12-28:** "Pinhole wall hole: cut it and weld on the adapter plate at the end of Phase 3, before any electrics go in? yes".
- **Built 2026-12-28:** step 3.10 in the [Construction Report](construction-report.md#6-phase-3-framing) with its order of work, after Checkpoint 5's image center row. The model shows the adapter from 3.10 on; the pinhole mechanism stays at 5.1.
- **Beside the weld:** the nearest pipe is 168mm from the rim, the spray hose 190mm, the filter board 249mm. The hose and filter cartridges come out; the rest is covered with welding blankets.
- **Blank plate:** 180 × 180mm of 0.190in aluminum, from the offcut of the spray bar's wing sheet, on the adapter's own gasket and M6 bolts. $0. It isn't in the 3D model or on a sheet: its size and four holes are in the report and the parts list.
- **Decision 2 comes in here:** the two closure strips at the adapter's sides are welded in at the same step. They reach the drawings and the parts list at the merge.

### 145. The X3 drain hose's notch in the corridor rear board

The Ø36 hole stays where it was and is sawn open to the board's far edge: 36mm high, 38.8mm deep, its lower side 1,412.6mm above the board's foot.

- **Strength:** the strip that goes was 2.8mm of wood and carried nothing. The board is 126mm wide past the notch, as it was past the hole; about 3 MPa under the pumps' weight (rough figure).
- **Clearances:** hose 5.6mm, its barb fitting 9.8mm. The notch stays 3.4mm from the frame upright, 10mm from the nearest spine cleat and 22mm from its screw, 17mm from the upper spine, 24mm from the nearest spacer block. Nothing moves.
- **The X4 drain hose's hole** had a milder form of the same weakness: decision 150.

### 150. The X4 drain hose's notch in the corridor rear board

The Ø27.3 hole stays where it was and is sawn open to the board's far edge, like X3's: 27.3mm high, 34.5mm deep, its lower side 1,576.9mm above the board's foot and 128.4mm above the X3 notch.

- **Strength:** the strip that goes was 7.1mm of wood at the front face and 1.1mm at the back, and carried nothing. The board is 130.5mm wide past the notch, more than the 126mm past X3's, which stays the narrowest place. The wood between the two notches keeps its spine cleat and both of its screws.
- **Clearances:** the notch stays 3.4mm from the frame upright, 3.3mm from the upper spine, 14mm from the nearest cleat screw and 18mm from its cleat. The hose keeps the 1.4mm it had in the hole, its barb fitting 5.4mm. Nothing moves.

### 147 to 149. The spray bar's arm, pole and hose

- **Arm:** the collar was 44mm across in a 30mm slit, and the hose ran beside the arm. Now a pin holds the tube, its ends inside the tube's outside, and the hose lies behind the arm, in line with the slit. The slit is 48mm: 11.3mm free on each side of the tube. The bar's own side play is 11mm to the left rim and 12mm to the right one, so at the very end of the right side the tube leans on the slit's edge by 0.7mm.
- **Hose:** 480mm loose below the first tie, 440mm up the arm. It bends to 99mm at the tightest, at 25° of forward lean, but there it touches the arm, so 15° is the limit used. Worked out, not measured: the real hose is tried before its ties are fixed.
- **Whole travel:** `src/cad/bar_travel.py`, run by `sweep.py`, rolls the bar from rim to rim with its arm, pole and hose at eight leans, pushed to each side. At every stop the leans the operator uses are clear. In the last 30mm at the far end only 30 to 40° back is clear. With the bar within 900mm of the pinhole wall, a pole leaning back 30° strikes the pinhole carrier: the operating manual says so (step 4.2.8). With `--control` it tries the old 30mm slit, which it reports.
- **Deck:** beside the wider slit the grate's safety factor goes from 2.48 to 2.57, because the slit's edge is nearer its bracket.
- **Tee:** its assumed 30mm body is thicker than the pipe: decision 152. The real tee is measured before the manifold goes on.
- **Pole:** no size is confirmed. At the assumed 28.6mm bore the arm tube is 1.6mm loose all round and needs a sleeve.
- **Cost:** collar and elbow out; pin, clip and straps in: $6 less.

### 151. The supply hose's coil at its true size

The coil was drawn 14mm thick; the hose is 19.05mm. At its true size the hose coming down ran 8mm into the hose going up, at the coil's lowest point.

- **Now:** the lowest point is 30mm further into the room, 690mm from the pinhole wall. Turns and spacing are as they were. The hose clears itself by 4.9mm, and the nearest other part, the handle of BV-06, by 21.6mm.
- **Length:** 5.1m from valve BV-06 to the center tee: 3.8m coiled, 1.4m down the pole and arm. The reports said about 4m. The number now comes from the drawn line. One 20ft (6.1m) roll still covers it.
- **Check:** `clash.py` now also tests each coiled hose and cord against itself.
- A slack hose finds its own way: the turns show the room it needs, not a shape to be kept.

### 152. The center tee and the ties beside it

The tee's body (30mm, assumed) is thicker than the 23.9mm pipe, and was drawn 3mm into the beam. Main's values are taken over.

- **Now:** the tee's body lies on the beam, and the pipe bows 3.05mm off the beam round it. The first tie on each side moves from 104 to 208mm off the center, so the pipe has room to bow. The other ties stay where they were: 16 in all, with the two end ties.
- **Ties:** the two that moved are 52mm from the nearest jet's center and 176mm from the tee.
- **Hose:** its foot moves 3mm with the tee; the bar's whole travel was run again.
- **Cost:** none, for 151 and 152.

### 153. Fan A: room for the #12 screws in the bracket and the louver box

- **Problem:** four screws hold the wall bracket and four the louver box, all the #12 drilling screw `ibcf-bc-screws`. Its data sheet gives 0.216in (5.49mm) over the thread. The holes are 5.5mm, so 0.01mm is left each side. The thread catches in the aluminum before it reaches the wall, and can hold the plate off it.
- **Real or drawing:** real. The screw is drawn at its data sheet's size, and Ventilation Sheets 4 and 7 give the fabricator 5.5mm.
- **Choices:** (a) drill the eight holes 5.95mm (15/64in): 0.23mm each side; (b) leave them, and open the holes by hand if a screw binds.
- **Recommendation:** (a). The tote frame's plates already have 5.95mm holes for the same screw. Its 10.97mm washer face still covers the hole by 2.5mm all round. No cost.
- **Changes if approved:** the hole size on Ventilation Sheets 4 and 7 and in the 3D models. No part, position or other size.
- **Picture:** `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/153-fan-a-screw-holes.png`
- **Now:** approved ("yes", 2026-12-28) and built. The size comes from the tote frame's own value (`ibc_frame_cutlist.SCREW_CLR`), so the two can't differ.

### 157. The pinhole shutter

**Changed 2026-12-29 by decision 158:** a 10in pipe in place of the 8in, a 322 × 397mm slide, a Ø340 adapter and a Ø276 wall cut. The light figures below are for the 8in pipe.

- **Problem:** the operating manual opened and closed a shutter from outside, but the parts list had only a $15 to $30 "dark slide / cap" with no size, and no drawing had one.
- **Asked for:** "a simple dark slide that lifts on/off through a groove, with felt or similar to trap the light [...] that covers the general case over the whole pimhole plate" (2026-12-29).
- **Built:** a short 8in pipe welded to the back of the adapter and to the edge of the wall cut; a steel frame on its outer end with a groove open at the top; a 268 × 343mm black
  aluminum slide on felt, which lifts right out; one M5 security screw that holds it shut on the road. Disc holder Sheets 3 and 5 changed, Sheets 6 and 7 are new.
- **Changes to earlier answers:** the pipe replaces decision 2's two closure strips. The shut slide keeps the hole closed from step 3.10, so decision 144's blank plate is gone.
  The adapter grows from Ø240 to Ø290 and the wall cut from Ø170 to Ø222.
- **Light on the picture:** traced through the parts as built. Racked fully back, and flat anywhere from 1,366mm back, the whole picture still gets full light. Flat and nearer, the corners go black from 1,186mm in place of 1,161mm.
  Fully forward, 88.0% of the picture gets no light (86.9%). Tilted or swung at mid-rail the black area is the same or up to 0.7% of the picture smaller.
- **Not tested:** the felt's light seal. It needs a check in full sun on the real parts (manual 1.8.8).
- **Measured first:** the depth of the folds at the pinhole, which is the pipe's length, and the distance from the wall's outer face to the line of the corner castings (Checkpoint 2).
- **Cost:** about $177 more at mid estimate, welding included. Estimates and search listings; no quotes yet.

### 158. What cuts the light at the pinhole

- **Problem:** with the 8in shutter pipe three things cut the picture's edges before the carrier did: the ring's four star knobs from 55° off the axis, the tab for the transport screw from 59°, and the pipe from 63°. The shim's foil was a placeholder.
- **Ring screws:** M6 × 16mm flanged socket head, McMaster 92235A238, 5mm hex key, $5.45 for 10. Flange Ø12.5, head Ø10, 6mm high; the 1.2mm flange thickness is scaled off its drawing. Taps, holes and length stay as they were.
    - The flange bears on 2.75mm of the ring round each Ø7 hole. No check covered that before; `tbs_constants.py` now asks for 2mm at least.
    - Two other screws were looked at. The ultra-low-profile 90358A018 gains no light, because the flanged head already stands clear, and bears on only 1.5mm. The thumb screw 96016A576 stays as an option in the report if the pinhole is changed often: same holes, no tool.
    - Black oxide rusts when wet. The parts list and the report say so, and the manual checks for rust every six months.
- **Which side:** the ring and its screws stay on the inside, the shutter on the outside. With the slide shut, a pinhole can be changed with the muslin loaded, and the screws and the seal are out of the weather. The manual now checks from outside that the slide is shut before the ring screws come out.
- **Pipe:** 10in Schedule 10 (Ø273.1). The transport screw stands above it, 161mm over the pinhole, with its nut outside the pipe, so the tab is gone. The adapter grows from Ø290 to Ø340, the wall cut from Ø222 to Ø276 and the slide to 322 × 397mm.
- **Foil:** McMaster 9708K52, full-hard aluminum, 0.05mm (0.002in) ±0.0025mm, $29.20 a roll. Report §4 has the table of light lost by thickness. **Still open:** who makes the holes.
- **Light on the picture,** traced through the parts as built, with decision 159's equipment box in its new place. Only the carrier's countersink cuts it now, all of it by 65.5° off the axis:

    | Film | Black before | Black now |
    |---|---|---|
    | Flat, fully forward | 88.0% | 83.4% |
    | Swing 12° / 28°, left side forward, mid-rail | 13.2% / 23.0% | 9.1% / 19.6% |
    | Tilt 20° / 40°, mid-rail | 6.7% / 13.2% | 2.6% / 8.7% |
    | Tilt 40° with swing 17° | 14.4% | 10.6% |

    Flat, the whole picture gets full light from 1,296mm back (1,366mm) and has no black corner from 1,066mm (1,186mm). The drawings and the manual say 1,300mm and 1,100mm, which are also clear of the electrical panel.
- **Electrical panel:** with the holder's own parts out of the way, its equipment box shaded up to 1.7% of the picture. Decision 159 moves it.
- **The trace script** (`src/cad/image_light.py`): it failed on any equipment that stands in a line to the picture, even where the holder already lets no light through. It now counts equipment only where the holder lights the picture, and fails if that shade grows past the recorded value for the position. It also fails if any equipment shades the flat film at the two depths the drawings give.
    Before, the screws and the pipe hid the panel, so nothing had counted its box; the old test then failed on the box's rays even where the carrier alone makes the picture black, which says nothing about lost light. The recorded values are the final trace's: the box, before its move, would fail them.
- **Coverage picture:** the part that makes each black edge is named on it ("yes to both", 2026-12-29).
- **Cost:** shutter pipe, adapter and sheets $64 / $94 / $129 more (low / mid / high); the front board, counted on its own, $20 more at all three.

### 159. The electrical panel's box out of the light

- **Problem:** decision 158 opened the light at the holder, and the panel's equipment box (IP65, 290mm wide) then stood in it: up to 1.7% of the picture, worst at 12° swing with the left side forward.
- **Built:** the same box at the same height, 32mm nearer the cargo doors, X1848 to X2138. It stands 13mm from the shelf-side lip. The box no longer shades anything. What is left, 0.1% of the picture at most, is the main disconnect's knob and the panel's side lip.

    | Film at mid-rail | The panel shaded | It shades now |
    |---|---|---|
    | Swing 12° / 28°, left side forward | 1.7% / 0.7% | 0.1% / 0.1% |
    | Tilt 20° / 40° | 0.6% / 0.9% | 0 / 0 |
    | Tilt 40° with swing 17° | 1.3% | 0.1% |

- **The 2/0 main feed:** the (+) busbar moves with the box, but the main disconnect under it did not. The feed would have stepped 32mm sideways in 66mm of height, a 57mm bend where 78mm is the least allowed. Three ways were put:
    - **A, chosen:** move the main disconnect 13mm toward the cargo doors. The gap to the second switch goes from 20 to 7mm. With its lug turned about 20° the feed bends at 79mm.
    - B: a 3/4in cable gland no taller than 24mm outside the box. None was looked for.
    - C: accept the 57mm bend, 3.7 times the cable's diameter.
- **What moved with it:** both busbars, the fuse block, all 21 cable glands (9 in the box's floor and 12 in its top, were 10 and 11), the box's four screws, the main disconnect's Ø67 hole and four pilot holes in the fascia, and every cable to the box. The charge − cable now comes straight down from the solar charger: 0.40m in place of 1.05m.
- **The cooler feed** (8 AWG, busbar to 40A fuse) passes 7mm further out from the board below the box, then steps in at Z960 to 945. Routed straight down it cut into the battery − cable at Z985. Approved by the owner 2026-12-30.
- **Clips:** one more on the container wall, for the cooler's 120V line.
- **Check on arrival:** which side the box's door is hinged on (`build-checkpoints.md`). Hinged on the pinhole side, its free edge passes the shore charger's cable by about 1mm as drawn.
- **Cost:** $5 / $5 / $6 less (low / mid / high), for 2 ft of black 6 AWG cable.

## Errors found in today's drawings and models

Fixed ones say so; the rest are open. They came out of drawing the real parts. The fan holes, cooler clash, deck overhangs and solar tilt were checked again
against the source; check the others when each is fixed. **Bold** ones would produce a wrong part.

The fixes belong on `tidy-up`.

| # | Where | What is wrong |
|---|---|---|
| E1 | `walkway` model, "Cantilevers" scene | The combined corner plate's beam seat ignores the display offset, so it draws as a 2.3m bar out to X6874. The real corners are right |
| E2 | `walkway` and `overview` labels | "TRANSITION PLATE ×2 (40×500.475×4.762499999999999mm)": unrounded number |
| E3 | `film-plane-mechanism` and `overview` labels | "Film plane 4174 x 1985": the frame is 4174 × 1973mm |
| E4 | `electrical` model, Cct C2 feed | **Fixed with decision 94.** Two cable bends have a 3.5mm radius on a cable drawn 12mm thick, so they cannot be bent as drawn |
| E5 | `water` model, all scenes | **Fixed.** A 52° lens, as in the other models. Was: The camera asks for a parallel view 52 units tall where a 52° lens was probably meant; the web viewer sizes the view to the parts instead |
| E6 | `pinhole-report.md`, wall aperture section | **Fixed.** Was: Said the Ø150 cut clears "the front board's Ø110 scene-side taper bore": the board now has a straight Ø72 bore |
| E7 | Spray Bar Sheet 3; `generate_spray_bar_diagram.py` | Walkway slits are drawn 220 and 218mm long. The decks stand 10mm off the wall and the near one is 500mm wide there, so they are 430 and 228mm. The walkway model has no slit at all |
| E8 | `generate_pinhole_water_panel.py:213` | **Fixed.** The bolts are at X1721 and X3188. Was: Tray seam bolts are measured from the wrong panel edge (X1719 / 3190); the drawings and the constant give X1721 / 3188 |
| E9 | Spray bar in the 3D models | **Fixed.** The bar is drawn 6mm higher, its wheels on the floor at mid-tray. Was: The bar sits about 5.5mm low: its wheels are at Z20 but the tray floor at mid-tray is Z25 to 26 |
| E10 | `processing-tray-and-spray-bar.md:265`; `tbs_constants.py:3543` comment | Jet height given as about 18mm; the report's own table and the constant give 24.4mm |
| E11 | `parts.py:748` | Slope shims listed 2,200mm long, 20→30mm. The gutter takes the first 100mm, so 2,100mm fits. The 3D models draw one slab instead of five strips |
| E12 | Spray Bar Sheet 2 (`generate_spray_bar_diagram.py:900`) | Hose drawn Ø16; the constant is Ø19.05. The collar and adapter also differ from the constants |
| E13 | Spray Bar Sheet 1 | Titled as seen from the film plane but drawn mirrored |
| E14 | `generate_spraybar_model.py:305` | "DRAIN SUMP" label points at X4550; the well is at X2386 |
| E15 | Spray Bar Sheet 2 and the 3D models | The M5 washers on the cheek bolts, in the parts list and on Sheet 12, are missing |
| E16 | `generate_tray_slope_diagram.py:111`, `:113` | Bridge material says 304; Sheet 11 says 316/304 |
| E17 | `ibc-frame-load-case.png` | Out of date: shows ¾in bars, 705 N·m and SF 1.42; its own script now gives 1,063 N·m and SF 2.15, as the report says. Re-running it fixes this |
| E18 | `ibc-stacking-report.md:148` | Says the bar is limited to ¾in depth; it is 1in |
| E19 | `ibc-stacking-report.md:192` | Lists one flat washer under the end-wall bolt head; `parts.py:2352` has 1 plus 2 shims |
| E20 | `generate_pinhole_water_panel.py:87` | **Fixed.** Drawn once. Was: Draws the walkway cantilever arms a second time in the water model |
| E21 | `generate_ibc_frame_drawing.py:118`; `generate_corridor_water_panel.py:333` | **Fixed.** The ring and its clip are drawn at their real sizes in the models and on frame Sheets 1 and 8 and stacking Sheets 1, 2 and 4. Was: The lash ring is drawn with guessed sizes, though its drawing is on file and the constants have the real ones |
| E22 | `generate_ibc_frame_drawing.py:1069`, Sheet 9 note 3 | **Fixed with decision 88.** Said the bar is flush with the uprights; it stands ¼in proud |
| E23 | `generate_ibc_frame_drawing.py:862`, `:1039` | The 500.8mm overall depth is labeled "450mm FRAME DEPTH" |
| E24 | IBC Frame Sheets 2, 3, 5 | Leave out the split washer that the walkway-arm note calls for |
| E25 | IBC Frame Sheet 7 | Prints "152.39999999999998×101.6 mm" |
| E26 | IBC Plate Schedule | Prints "7.9375 mm"; Plate 8 leaves out the split washer, so its bolt tail reads 9.4mm instead of 6.9mm; Plate 3 is 60mm wide but is said to share the 63.5mm stock |
| E27 | `generate_ibc_stacking_diagram.py:379`, `:532` | The front elevation is mirrored against Sheets 1, 3 and 5; a note cites Sheet 7 where the lash rings are on Sheet 8 |
| E28 | `tbs_constants.py:1841`, `:2283` comments | Say 1512kg and 11; the values are 907 and 12 |
| E29 | `parts.py:690` | Backing plate given as 60 × 205mm; it is 63.5 × 205.8mm. Corrected 2026-12-27, with the bolt's length (M12×75) |
| E30 | Walkway model label | Prints "40×500.475×4.762499999999999mm" for the transition plate; the size needs rounding |
| E31 | Hinged Panel Sheet 11 (`generate_hingepanel_diagram.py:2303`, `:2379`) | **A part cut from it comes out mirrored:** titled as seen from outside, but drawn from inside, and the louver opening is off center |
| E32 | Hinged Panel Sheet 20 (`:3929`) | Exterior elevations are mirrored the same way |
| E33 | Hinged Panel Sheet 20 note 3 | Says the skin grows both ways from mid-height; the near rib's fixed rivet is 150mm above the middle |
| E34 | Hinged Panel Sheet 5 (`:1528`, `:1534`) | Handle "centered on the jamb" is 8.4mm off center; "pan-head screws (ISO 4017 hex head)" contradicts itself |
| E35 | `generate_hingepanel_diagram.py:3583`; `generate_lighttrap_model.py:995` | Stay eye called 304; Sheet 18 note 5 and `parts.py:1964` say A36 |
| E36 | Hinged Panel Sheet 15 | Tray rim given as Z70 throughout; it is Z81 at the far side, so the clearance there is 59mm, not 70mm. It still clears |
| E37 | Hinged Panel Sheet 3 (`:976`) | "113.6mm core" for the center zone; skin to skin it is about 57mm |
| E38 | Hinged Panel Sheet 16 (`:3109`) | Lip screws "@ ~150mm" are at 116 and 126mm; the fixed box's 4mm bottom plate is in the text and parts list but in no 3D model |
| E39 | `hinged-panel-report.md:273`, `:353`, `:503` | Entry handle screws given as 1/4in-20 in one place and M6 × 20 in another; "full 10mm nut" is 8.6mm |
| E40 | `tbs_constants.py:738`, `:2779`; `parts.py:2060` | 653 / 1709 do not match the jamb faces (649.2 / 1712.8); the stile is 50mm against 50.8mm stock; box plate is 8 gauge (about 4.2mm) where the drawings use 4mm |
| E41 | `generate_film_plane_mechanism_model.py:100` | Uses the muslin top (2252) where the frame top (2240) belongs, so the top corners sit 12mm high in every model. Probably the cause of the wrong "1985" label |
| E42 | `generate_film_plane_mechanism_model.py:1148`, `:162`, `:1097` | Tilt pivot still at the retired U-joint's center (0.85mm off); rod-end spacers Ø13 instead of Ø18.26; whole-plane skates have two wheels 40mm apart instead of four at 60mm. The old joint names also remain in labels |
| E43 | Film Plane E1 to E3 (`generate_film_plane_mechanism.py:112`, `:133`) | Use the untrimmed right rail (X4649, now 4624); E3 centers the pinhole at half height instead of 1,253.5mm |
| E44 | Film Plane E2, E5, E7 (`:679`, `:1518`, `:1659`) | 5,893mm labeled WIDTH (it is the length); subtitle says "spin bearing"; the left rail is captioned from the cargo-door side but drawn from the film side |
| E45 | Film Plane E9 and the magnet layout | The first top magnet is 19mm in on one and 42mm in on the other |
| E46 | Film Plane F9, F11 | F11 called a 6mm fillet all round that would foul the rail and beam (F10 says none on top): fixed 2026-12-27; F9's bottom fillet has no ledge to sit on |
| E47 | Support Detail Sheets 1 and 3 (`generate_support_detail.py`) | **Holes marked from Sheet 3 land on the wrong side:** the two near boards are titled as seen from the corridor but drawn mirrored |
| E48 | Plywood Cut Sheet 2 | **Windows cut in the wrong place:** pieces laid at 90° have their windows mirrored instead of turned (near-lower and near-upper boards) |
| E49 | Right walkway | The cleat screw heads (Z115 to 119) sit inside the grating, and the near end beam cuts into its wall-cleat plate |
| E50 | Walkway Section H-H | Shows "30.6mm CLEAR" to the grating but leaves out the bracket arms, where the spray beam has only 5.1mm |
| E51 | `generate_walkway_model.py:505`, `:516`; Walkway Sheet 5 | Floor-leg post drawn 50.8 × 60mm; the stock is 2 × 2in. Its M12 bolts are drawn Ø8 |
| E52 | Water and construction models | **Fixed.** Each is drawn once. In the build order the combined corner plates go in at step 3.2, with the right walkway frame that ends on them, not at 3.8. Was: The water model draws all 16 wall brackets twice; construction draws the combined corner plates twice |
| E53 | Walkway 3D models | The decks have no spray-bar slits and no far seam |
| E54 | `walkway-report.md` §3.3 | **Fixed 2026-12-28.** Slit table is out of date: 420 / 218mm deep; the design gives 430 / 228mm |
| E55 | Walkway Sheets 3, 4, 8, 9 | Sheet 9 cuts the near slit the full deck depth; Sheet 4 starts the post at the wrong plate; Sheet 3 gives all three pipe slots as 32mm (one is 38mm); Sheet 8 draws the grating at 34.2mm pitch (38.1mm) |
| E56 | Walkway Sheets 2, 4, 6, 7 and the sections | The tray is drawn on one continuous support (it has five strips); the spray beam is drawn end-on though it runs along the sheet; clear air 68.9 / 68.2mm holds at the tray ends, not where the section is cut |
| E57 | Walkway Sections B-B, D-D, E-E | B-B shows four straight pipes where three already rise, and leaves out the near deck; D-D names the wrong tote (it is IBC-4); E-E says it shows every run but leaves out the X1 fill |
| E58 | Walkway sections, blue pipe | Drawn at X4469; the model has X4476.5, which leaves 5mm to the brown P-02 pipe |
| E59 | Overview Sheet 1 (`generate_assembly_overview.py:1003`, `:458`, `:202`, `:267`) | Drum "extends 340mm" (it is 820mm); the two end-zone names are swapped; wall panel labeled P-02 (it is P-04); film plane given as 4,389 × 2,388mm |
| E60 | `generate_assembly_fabrication.py:132`; `generate_floorplan_diagram.py:246` | Rail offset 100mm (it is 232mm at the floor, 50mm at the roof); tote height 2,336mm (2,333mm) |
| E61 | `generate_electrical_diagram.py:622`, `:2009` | **Fixed.** The drum is a circle at its own place, outside the door; the wall is 30mm deep at the section's scale. Was: Sheet 2 draws the drum inside the container; wall drawn 3mm thick and 16mm deep, against 30mm in the constants |
| E62 | Mini-TBS drawing, model and guide | Top flaps hinge on different edges; the model's pinhole plate (50mm) and shutter (90mm) are smaller than the guide's (3in, 4in); the model has no side walls, pinhole opening or armholes |
| E63 | Corridor front elevation (Plumbing Panel Sheet 1, Electrical Sheet 4); Ventilation Sheet 5 front view | **Fixed.** The three views read as you see them; the slot is 288 × 95mm. Was: Drawn mirrored. Sheet 5's top slot is also 288 × 95mm, not 282 × 93mm |
| E64 | Ventilation report, parts list and drawings | "10mm" mouth flange means three different things, and at 10mm the M5 × 16 cannot reach its nut; fan A's wall hole must be Ø160, not Ø150. **Fixed 2026-12-28:** the text now gives the signed-off sheets' 30mm flange, 260 × 260mm outside, where the M5 × 16 has its nut. Fixed before: both wall plates have a parts line (`fan-wall-plate`), and the report no longer lists two fan speeds |
| E65 | Spine views and water parts list | **Fixed.** Was: BV-06 should be BV-07; "1in PVC" is mostly ½in; spacer block at Z320 (380 in the model); rest rails 1,087mm (1,037mm) |
| E66 | Chemistry shelf report and Sheet 1 | Clear of the image cone by 445mm and 466mm; it is 442mm. The M8 tee-nut constant does not match its datasheet |
| E67 | `generate_pinhole_wall_elevation.py:663` | Shelf called "ceiling-hung" (it hinges on the wall); power panel called outside only, but its hood reaches 110mm inside |
| E68 | `parts.py`, `tbs_constants.py:1387`, `:1374`, `:1475` | Wall-pan face said to be 7mm inside (17mm); bolt-m6x20 describes a frame that no longer exists; two out-of-date comments |
| E69 | Electrical Sheet 8 | **Fixed with decision 93.** The opening is 70 × 43mm, behind a 137 × 141mm cover. Was: the outlet cut-out (84mm) is taller than its cover (72mm), which leaves a 6mm slot above and below |
| E70 | Electrical plywood | **Fixed.** It is sheet E everywhere. Was: called sheet D in some places and sheet E in others |
| E71 | Walkway load check (`walkway_load.py:58`) | **Fixed with decision 50.** The grating is checked for a 245–300mm span. Between the near and far brackets it spans about 457mm; the safety factor quoted does not cover that |
| E72 | `tbs_constants.py:1348` | **Fixed with decision 52.** Says the panel swing reaches X1395 at the near wall; the swing check finds the cooler's height clear from X1240 |
| E73 | Right walkway, near end | The near end beam cuts 2,060mm³ into its wall-cleat plate, and the corner plate overlaps the first right bracket plate by 23mm³. Both were there before the brackets moved. **The end beam fixed with decision 101** |
| E74 | `parts.py`, J5 screw | **Fixed with decision 22.** Said the 10mm screw ends flush with the frame; it stands 1.0mm past it |
| E75 | `check_swing_sweep.py:35` | The swing check skips every part with TL or BL in its name, so the left film rails' wall seats and the left film corners were never tested. `src/cad/sweep.py` tests them: clear, 8.9mm at the closest |
| E76 | `generate_electrical_model.py`, pull-switch loop | **Fixed.** The cable stands 6.5mm off the wall, its true half-width plus the clip's strap. Was: The cable up the wall at X2160 is drawn 4mm off the wall, so its two clips sit 3mm in the wall sheet. It needs 7mm. Goes with the electrical system |
| E77 | `generate_film_plane_mechanism_model.py`, `labels()` | Four labels hang on U-joint parts that no longer exist, so they no longer show. The new model has three again, one of them for the rod end that replaced the U-joint; the fourth was about a bushing that is gone too |
| E78 | `ibc_frame_load.py`, `docs/ibc-stacking-report.md` load table | **Fixed with decision 88.** The front-bar bracket's weld was given a safety factor of 44. The check leaves out that the bar bears 90mm out from the upright; with that it is 3.2, and the bracket's front plate, not listed at all, starts to bend at 0.9 of the 0.8 g load without pads |
| E79 | `walkway_load.py`, walkway report load table | **Fixed with decision 85.** The outside plates' bending between two wall folds was not checked: safety factor 1.1 behind a standard bracket, 0.8 behind a widened one, 1.2 behind the folded doors; the target is 2.0 (decision 85, G) |
| E80 | `generate_electrical_model.py:106`, white light cables | **Fixed.** Every light's cable, red and white, now turns up into its strip and stops there; the red ones had stopped 18mm short. Was: Each cable is drawn 33mm down past the light strip it feeds (it ends at Z2348, the strip is at Z2381). At the corridor's near strip, X4753, that end goes 5mm into IBC-1's draw pipe. Ended at the strip, the cable passes 3mm over the pipe. Goes with the electrical system |
| E81 | `generate_electrical_model.py`, ceiling cables | **Fixed.** Three rows in the trunk: C1 and F on top, D under them, A and B at the bottom. Nothing touches, with every bend at its real radius. Was: The cables lie in one row at one height, 4mm apart although they are 5mm thick, and each branch to a light runs straight through its neighbors. There is room: the cables fill about a fifth of the trunk. Draw them in two rows, the branches under the rest. Same between the wall trunk and the ceiling trunk |
| E82 | `generate_electrical_model.py`, thin wires at the fuse box | **Fixed with decision 94.** Two pairs drawn through each other: the D and F returns (2.6mm), and the relay ground through the charge line (1.2mm). Move one of each pair a few millimeters |
| E83 | `generate_pinhole_water_panel.py`, `panel_power()` | **P-02 fixed:** P-01 and P-02 each have their own cable from the block, side by side. **P-04 fixed with decision 103:** both circuits are in one 4-core cable, so P-04's two cores do leave it in the ceiling trunk. Was: P-04's cable is drawn branching off the corridor pumps' feed in the ceiling. The report gives it its own fuse (C2) and its own cable from the master switch. P-02 is drawn tapped off one shared cable down the panel; the report gives each corridor pump its own from the distribution block |
| E84 | `generate_electrical_model.py:1552`, solar cables | **Fixed with decision 93.** Drawn as one coiled + and − pair, wound through each other. The parts list has six straight cables, a pair per panel. Now six straight cables, one pair for each panel |
| E85 | `generate_electrical_model.py`, `solar_array()` | **Waits on decision 104.** The panels' frame is three plain rails and two posts, which stand 20 to 35mm into the panels. The parts list has a bought tilt kit and a ground base per panel |
| E86 | `overview` model | **Fixed.** Was: The cooler and its cord are in it twice, in the same place: once with the electrical parts, once with the duct |
| E87 | `generate_pinhole_water_panel.py:460` | **Fixed.** A ½in tee. The parts list has ten; the models now draw five. Was: The riser to BV-05 starts in the middle of the blue supply trunk with no tee drawn |
| E88 | Solar cables inside the power panel | **Fixed with decision 95.** Three + cables end on a "busbar" drawn as a bare wire, and three − cables on another. No part in the list joins them. Now two Blue Sea 2314 busbars |
| E89 | Solar + cable, power panel to the switch | **Fixed with decision 93.** Drawn 12mm thick through a 9mm hole in the cover hood. The report has 10 AWG cable, which is thinner; draw its real size and check the hole. Same for the solar − cable. Now all solar cables drawn at 6.9mm; the hood's hole is 11mm with a grommet |
| E90 | All four thick (2/0) battery cables | **Fixed with decision 94.** Drawn with 15mm bends. **The cable is 15.5mm thick and cannot do that; similar cable needs 78 to 116mm.** New routes for all four: decision 94 |
| E91 | Pump wires C1 and C2, fuse box to the pump switch | **Fixed with decision 94.** Drawn 12mm thick; they are single 12 AWG wires, about 4mm |
| E92 | Copper bar, battery contactor to main fuse | **Fixed with decision 96.** Drawn from the contactor's top. **Its data sheet has both studs at the bottom, so the bar cannot reach the fuse above it.** The reports also put this fuse on the battery post, not up there: decision 96 |
| E93 | Solar charger, battery − wire | **Fixed with decision 94.** In the parts list as 6 AWG, but not drawn in the 3D model. Its place is kept in 94 |
| E94 | Electrical Sheet 7, E-stop loop | **Fixed with 99.** Two push-to-break buttons in series "held" the contactor in. This contactor latches, so they would never have opened it |
| E95 | Electrical Sheet 7, solar charge line | **Fixed with 99.** It was drawn to the battery + post while the 3D model, Sheet 5 and the report took it to the (+) busbar. It now goes to the battery side of the contactor everywhere |
| E96 | Shore power, inlet to charger | The 120V cable from the outside inlet to the shore charger is not drawn in any model and has no line of its own in the parts list. The charger's own plug has to go somewhere too. **Fixed with decision 100.** |
| E97 | Solar array labels, electrical Sheets 1, 6 and 7 | **Fixed.** Said 12V and 30A. The panels are 24V-class and give 20.6A together. Now both come from one place |
| E98 | Electrical report, cooler's 120V line | **Fixed.** Said it ran along the ceiling, and that the outside cord had a plug on both ends. Now the route as drawn, and the cooler's own cord |
| E99 | `generate_electrical_model.py`, inverter's 120V line | **Starts at the wrong end of the inverter.** It leaves from the top, where the DC terminals are. The maker's drawing has the 120V outlet at the opposite end: facing down, 65mm above the walkway. **Fixed with decision 100b.** |
| E100 | Construction report, steps 1.1 and 1.7 | **Fixed.** The tote frame's top ring was fitted last on site, after the totes; the frame report §3.8 welds it in the shop. Checked on the solids: the totes slide in past the finished frame, so it goes in as one welded piece, in step 1.1 |
| E101 | `generate_corridor_water_panel.py`, `tee()`; `bought.py` | **Fixed.** ½in tees were drawn Ø39 at the sockets; a real one is about Ø27.4 (the size of the ½in adapter's socket; the tee's maker prints none). At Ø39 the new trunk tee would have cut 1.5mm into the tray's rim; at its real size it clears it by 2mm |
| E102 | `generate_walkway_model.py`; `walkway_def.py` | **Fixed with 97.** The grating's 32 hold-down clips were in the parts list and on the 2D sheets, but not in the 3D model of the whole container. The clash check could not see that 97's cover sat on four of them. The 28 that stay are drawn |
| E103 | `generate_pinhole_water_panel.py`; `water_clips_def.py` | **One clip on the ACC-02 to BV-05 pipe hung in the air.** It was drawn at X2500 as a clip on the filter board, but the board starts at X2780. Moved to the same pipe's way down beside BV-05, at height 920mm, on a flat of the container wall with a welded stud. Fixed with 98 |
| E104 | film Sheets E7 and F9; both 3D models | **Fixed with 105.** The near thumb screw's knob had no room for a hand beside the wall bolt |
| E105 | Operating manual 1.6.1, 1.6.2 and 5.2.4; electrical report | **Fixed with 106.** The manual switched the fans on and off, but neither the parts list nor the drawings had a switch in circuit A or B |
| E106 | Parts list; old 3D model; Electrical Sheets 1 and 7 | **Fixed with 99.** The 6 AWG cable for the charge line was not on the parts list. The contactor's own wires were drawn leaving at its top; they leave at the bottom. The 40A fuse block had no screws. Sheet 1's shore charger arrow pointed away from the battery; Sheet 7 gave the pumps 12 AWG (14) and the solar switch 50A (300A) |
| E107 | Parts list `tee-half`; Water System Sheet 1; plumbing report §4.1 | **Fixed.** Ten ½in tees listed, five in the design: the old count of six plus the four 1in tees moved over when the 1in pipe went. Sheet 1 drew SV-02 on a branch (it sits in the line), left two tees unmarked, and still gave 1in pipe and 1 gal accumulators |
| E108 | Operating manual | **Fixed with 106.** The ventilation report and the energy table have the fans off for the exposure, but the manual never switched them off before it or on again after |
| E109 | Main panel, 3D models and Electrical Sheets 5 and 10 | **Fixed with 106.** The solar charger's solar wires were drawn going in through its back and its screw holes were guessed. The real terminals are in one row underneath, and the slots are 176 × 71.5mm apart |
| E110 | `plumbing_panel_mass.py`; weight report; tote frame report | **Fixed.** The pump panel's weight counted 5.8m of pump cable as pipe full of water, and each one-way valve three times. It weighs 52kg, not 55kg |
| E111 | `walkway_def.py`, right walkway's pipe cover | **Fixed.** The cover's fourth screw was listed through the center grating piece; the near piece is under it, and now has its hole |
| E112 | Water System Sheets 3 and 4 | **Fixed on the new sheets.** Today's put the pickup at Yd80 (104), the walkway 100mm up (140), the suction pipe along the deck through the tray's middle (it runs in the wall lane, 230mm up), and call it 1in in one view (½in) |
| E113 | `electrical_at.py` (`INV_POS_X`, `INV_NEG_X`); Electrical Sheets | **Fixed 2026-12-27.** The inverter's battery terminals were drawn on its left, facing the panel. Victron's drawing puts them on the right when they point up: − about 43mm and + about 55mm from its right edge (scaled, so check on the unit). Both terminals are now drawn, standing 12mm above the case, and the two cables run to them between the charge fuse and the contactor, the − behind the +. They clear every other part by 2.9mm or more, at the inverter's fuse. One more clip on the + cable; both are still cut from the 10ft rolls. Sheet 5 also called the solar charger's face a display; it has none. Picture: `/Users/alvinrichards/Downloads/tbs-build123d-review/proposals/E113-inverter-terminals.png` |

## What is done

**Look here first:** `/Users/alvinrichards/Downloads/tbs-build123d-review/index.html` (a copy to read; delete it when finished).

- **Every system is converted.** Each made part is defined once; its 3D and its 2D sheets come from that definition. Pumps, valves, pipes,
  totes, wiring and other bought parts still come from the existing 3D scripts.
- **3D:** all 11 models open in the web viewer with their SketchUp scenes, tags, labels, cameras and motions. The review page shows every scene
  before and after. Differences you will notice: decks in the sheet colors (green, and yellow where they lift out), the muslin visible in the film
  plane's motion scenes, the pinhole disc sitting in its holder, and three extra drum scenes in the light trap.
- **2D:** 151 sheets redrawn from the definitions, each beside today's. No label overlaps another. The wording was compared with today's
  sheets: what is gone is scale and "not to scale" notes, values that were wrong, and the valve symbol key, since the real valves are drawn.
- **Not redrawn,** because they hold no part geometry or show a rejected idea: the two tray research sheets, IBC frame Sheet 7 and its load
  case, film plane E4, E10 and F1, Plywood Cut Sheets 1, Electrical Sheets 1 and 7, the wiring schematics, Water System Sheet 1 (the schematic), the weight, distortion and
  portrait images, and the joint studies.
- **Hinged-panel report:** its embedded model now carries all the defined parts. No other report changed. Nothing is merged or published.
- **Not checked by a person:** the new sheets were checked by script and by eye at reduced size, not dimension by dimension.
