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

- **Metal stock re-sourced to Online Metals where it's cheaper.** Both suppliers have LA will-call pickup, so these lines moved at list price:
  - the 2 × 2 and 2 × 1 × 0.120in tube for the hinged panel, IBC frame and door frame (the door frame is now bought as 2 × 240in sticks, which are cheaper than the 180in)
  - the 304 flat bar for the cross-slides and corner gussets
  - the 1-3/4in and 1/4in 6061 plate for the bearing ring and the pinhole holder
  - the 2in square 304 bar for the X carriages, and the drum's bearing mount plates (now one 1/2 × 12 × 24in A36 plate, was a McMaster 10in × 3 ft bar)
  - the pivot thrust-collar blank (a 6in length of 1 × 6in A36 flat bar, $28.65, was McMaster's ground plate at $68.02)

  Metal Supermarkets keeps the drum-cap plate, the 3/8in plate and the pivot tubes. The spray-carriage wings are now Online Metals' 0.190in sheet (4.83mm; Sheet 10 and the models follow). DP8010 cartridges move to Haus of Tools ($64.26, was McMaster $76.29) and the film-plane guide rollers to a KSM SS6001-2RS ($12.75, was $32.90). The walkway grating clips are now bought in 25-packs (the same Fibergrate 710200 clip) from Zoro. Together these save $1,575; the grand total is now 38,103 / 42,899 / 56,104.
- **Overview and construction now show every part.** An audit against the subsystem models found parts drawn only there; both whole-system models now carry the tote top caps + breathers + IBC-3 dosing plug, the swing-panel pivot hub (hub tube, bushings, thrust bearing, hinge brackets), the fixed far box, the closed-panel EPDM seal set (overview's own older seal builder retired), the drum-side light-seal baffles, the bay rivets and edge strips, the cable-trunk fixings, the near walkway's lift-out door-end band and the current two-plate pinhole holder. A new lint gate keeps it that way: a part added to a subsystem model must appear in both, or be a listed exclusion (the solar array stays out of construction; the transport stays show only in the light-trap model's swung pose).
- **Tote breathers re-sourced.** Each tote now vents through a CPP HMVMN20MM027 pressure/vacuum vent ($128.44 delivered for four, was a Cary 26BX34 at $152.74 each), in the same 2-1/2in bottle-top hole with the same inside locknut. It opens at about 1.6 psi and 0.02 psi vacuum and has a 316 stainless spring; its head stands 40mm above the bottle top, well clear of the upper pallet. −$483; the grand total is now 37,620 / 42,416 / 55,621.
- **Tray pan cut from 60in sheets.** 72in-wide 16 ga stainless is rarely stocked, so the three pan panels are re-split for 60 × 120in sheets with the overall size unchanged: every flat blank is now 1,511 × 2,300mm, so the end panels are 1,461mm on the floor (their blank also folds the side rim) and the middle panel 1,511mm, with 42mm laps. The sheet is now specified as 316 or 304, whichever quotes cheaper (316 was quoted lower; its molybdenum also helps at the bolted laps). Spray-bar Sheets 8 and 11, the tray-slope, water-system and tray-research drawings and the 3D models follow.
- **Tray pickup draws from the well floor.** The upright foot valve left most of its screen in air once the tray drained, so P-04 lost prime at the end of every drain. A Lifegard R441008 low-profile strainer now lies face-down 3mm off the pickup well's floor in a ½in slip coupling ($5.17, was $23.77); P-04 self-primes, so no foot valve is needed.
- **Chem-shelf spill lip screwed, not glued.** HDPE takes no glue, so the front and end lips are now 3/16in × 33mm strips on the board's edge faces, screwed sideways into the ply edge (9× #6 × 5/8in). The back lip, which butts the hinge leaf, is ½in HDPE on the top, screwed up through the ply (5× #8 × 1-1/4in) on a Sikaflex-1a bead. All from offcuts and existing screw packs, plus a second #6 pack (+$6).
- **Skid equipment mounts.** SV-02, 3W-DV-02 and ACC-02 sit on ply blocks glued and screwed from the skid ply's back face before it is hung (#8 × 2in, countersunk flush, so nothing stands proud of the ply against the wall). Both accumulators are held by a worm-drive band clamp through a slot behind the body, and 3W-DV-02's own pipes get a P-clip either side. The M6 tee-nut joints these parts were listed against are retired (12 → 4).
- **Cable P-clips sit on shim blocks.** Every cable clip that stood off its backing (the PV feeds, the E-stop link, the inverter's AC line and return, 14–60mm off the wall or EP board) now sits on an 18mm ply-offcut block, the same convention as the water P-clips.
- **End-wall D-ring bolts partially threaded.** The eight M12×100 through-bolts are McMaster 91280A739: the plain shank spans both shear planes and the nut still runs on full thread (2 packs of 5, $11.12 each).
- **Drawing fixes.** Plywood cut-sheets Sheet 3 draws a tall offcut band turned and broken past its pieces, so the three spine cleats read at full size. The tray research record now shows the current 3-panel stainless tray. The safelight positions, the lift-out dowel offset and the alternate pinhole sizes each have one home in the constants.
- **Fasteners drawn to their datasheets.** A fastener catalog (part number → head, nut and washer sizes off the vendor drawings) now drives every bolt and screw in the 3D models: true hex, flanged, pan and countersunk heads, the washer stacks under heads and nuts, nylocs and split locks, and the real shank length, so a tail that stops short or runs long shows. Lint fails any new fastener drawn without its part. Drawing it true fixed four joints whose hex head sat inside the container instead of outside (far-wall walkway brackets, cleats and corner plates, near-wall IBC hangers) and the fan adapter screws drawn head-on-the-wrong-side; the IBC cleat drilling-screw head is now its datasheet size.
- **Corridor panel clashes cleared.** The rear backing board now stands on the back bottom frame rail (cut 2,120mm, was 2,140), the upper drain-riser spine tees off the board's back face instead of running through it, the lower spine and its cleats clear the rear-panel brackets, and the near pump-run board is notched round the IBC-3 draw tee.
- **Plywood-intrusion check.** The interference audit now flags any solid sitting inside a plywood backing (the pipe pass skips ply, so a clip, bracket or plate pushed into a board was invisible); fasteners, pipe and cable runs, routed windows and rebated joints are exempt. Advisory while its first findings are triaged; four Cct C cable clips that sat 4mm inside the pinhole-wall ply now stand on its face.
- **Manufacturing-ready blueprint pass.** All six systems (hinged panel and light trap, IBC frame and walkway, processing tray and spray bar, film plane, electrical, optics and chem shelf) were brought to a buildable standard, so the 2D sheets, the 3D models, the reports and the parts list describe the same parts. Hundreds of typed-in labels now read the constants, stale values found along the way are corrected, label collisions are cleared with the automated tidy, and every plan view is drawn as seen from above (the one view looking up is marked REFLECTED). New fabrication sheets cover the fixed door frame, the corner-zone skins, the skate guide bracket, the light-trap cut list and the plywood offcut strips.
- **Hinged panel and light trap to manufacturing standard.** The panel stops at Z2300, its bottom at Z217 in the center and Z282 at the corners. The door frame is 2 × 1 × 0.120in RHS anchored through M10 rivet nuts; the swing pivot is a 3.500 × 0.250in steel tube (SF ≈ 3.1) in a Ø112 hub, its floor plate bolted into M12 weld nuts under the floor-anchor sub-plate. The swinging corners are the 2 × 2 frame with floating HDPE skins in bonded U-channel, the perimeter seal is EPDM on all four edges (38.1mm strip, 15mm closed gap, a welded top landing replaces the brush), and a fixed far box closes the slot at the pivot end. The Fan-B band is bare ply set into the near corner bay, and every frame joint carries a weld mark (W1–W5). The light-trap cage is cut from stock tube, a rolled angle ring puts every housing rivet on steel, the drum caps sit flush, and the end retainer is an M10 hex head in a tapped hole deep enough for it. The drum-end foam seal is a continuous ring at each end (80° arcs added across both openings on the sill and header bands), closing a multi-bounce light path through the spaces beyond the caps.
- **Swing pivot tied to the container's top side rail.** The post now stops under the ceiling and a bolted bracket (¾in cap, ½in ear) fixes it to the rail's inner face with three M10 bolts in blind rivet nuts: inside work only, no hot work, no hole through the skin. The end is designed as a pin and checked for road loads (2.4 kN at the roof, 2.4 kN per floor bolt). Because the bracket bolts on, the hub and leaf frame go over the post top in the shop and the assembly order works without welding in the container. The rail section is assumed and must be measured.
- **Door frame fits a real container doorway.** The fixed door frame is drawn for the published 2,292 × 2,340mm doorway instead of the full interior: threshold, two stiles and a ¼ × 4in header plate bolted to the inside of the container's door header, where the panel's top seal lands. Nothing goes into the corner posts: two ¼in tabs on the fixed left box bolt through the near side wall at the cam latches, six self-drilling screws hold the threshold to the door sill, and one tie bolt from the header plate stops the latches twisting the box. The panel, drum and headroom are unchanged, the frame takes two 180in sticks, and the build order is worked out (panel unit first, leaning out; frame second, from outside). The doorway and header depth must be measured before the container is bought.
- **Transport swing, stays and drum lock.** The two panel stays are rigid: a turnbuckle jaw is pinned to a fixed 304 eye at both ends, so either stay alone holds the swung panel both ways (1.6 kN at 0.8 g, buckling SF 4.3). With a hook on a loose ring nothing had stopped it swinging back toward the doors. A new commit gate sweeps the panel and drum bay through the 56° transport swing; it moved the left film-rail cut to 2,132mm and trimmed the far-joint bracket. The D-ring is rated 2,000 lb (not 6,600), which now governs the tote tie-downs (SF 3.76). The swung bay clears the closed cargo doors by 114mm and the door frame by 78mm (the old 29mm figure had the doors in the wrong place). For the move the drum is locked by a captive lock-out plunger in its bottom cap that drops into a receiver block on the bottom axle beam (one each side, so it locks facing either way); the manual locks it before every panel swing (the move and the overnight close-up) and unlocks it at set-up.
- **IBC frame and tote restraint.** The front bars are 2 × ¾ × 0.120in RHS, each cleat screwed to the bar with two 410 stainless drilling screws, so nothing reaches into the tote cage. Every fillet on the 0.120in wall is 3mm. Each tote strap runs from a top-tier lash ring to a D-ring welded on the sealed end wall, and the friction mat is 24 SBR pads, which drops the stack top to 2,333mm, 55mm under the ceiling. The side-board brackets are countersunk, and the frame cut list and plate schedule come from the same constants as the 3D frame.
- **Walkway.** The grates stand 10mm off the walls at full depth, with longer cantilever arms to match (SF 2.03 standard, 1.80 widened). The cranked inner beam is five mitered 2 × 1 pieces, CJP-welded at the bends. Grating clips fix with 18-8 M6×40 screws into rivet nuts in the closed tube. All 11 walkway sheets and the 6 section sheets read their values from the constants, and the grating cut plan is marked grit face up with no mirrored pieces. Grate pieces now cover the arms they end on: the widened near piece runs a 61.75mm ear past each transition joint, sized so each ear holds two whole bars of the 1½in-mesh grating (notched round the standard piece; its outer clips stay on the arm), and the left punch-out tab runs 50.8mm past its end arms; the ten pieces still nest on two 36 × 120in panels. The cut plan draws the panels' bar grid and places the widened piece from a datum so both ears register on it, and it and Sheets 10 and 11 are black and white. Sheets 4 and 5 quote the floor-leg arm clearances at the worst bracket (Yd2110: spray beam 6mm, tray rim 9.4mm), matching Sheet 6.
- **Parts simplification (owner decisions).** All seven 1×1×⅛ aluminum angle sticks are one Grainger 8 ft order (−$322); the electrical M5 washers and nylocs come from the spray bar's stainless packs; the drum-end light seal is one ¾in EPDM strip slit to 1in, retiring the two neoprene strips (−$221); the door frame is sealed with Sikaflex-1a and the chem-shelf ply edges with the panel's leftover G/flex. Dry-zone stainless moves to mild steel where nothing touches the chemistry: stay eyes (re-checked at A36, 34 kN allowable vs the 23 kN turnbuckle), the handle stile, and the door-box sleeves cut from the DOM stock; the stay anchor plates are ½in A36 in place of 12mm S355. Dry mild steel gets one flat-black powder-coat batch (walkway, film wall saddles, the IBC frame if it fits the oven); the panel, door frame, pivot and exterior plates are primed with Clean Metal Primer and painted flat black. The IBC frame tube is now priced at the same retail rate as the panel and door tube (+$1,231–1,291) until one bulk quote for all the 0.120 tube.
- **Exterior wall seals primed.** The Sikaflex-1a beads round the zinc-plated wall-bolt heads and the galvanized cooler-inlet stub now go on over Sikaflex primer (one McMaster 7442A31 bottle, $52.53, shared across the wall bolts); the construction report's sequencing principles say where, and each wall-bolting step carries the call-out. The chem-shelf hinge screws are firm: 18-8 M6 × 16, McMaster 91287A136, $16.99/50.
- **Tray seam joint all 316.** The seam bolts, nylocs (McMaster 94205A250) and washers are one grade for the wet cyanotype zone; the washer is the Ø18 oversized 95211A160, spreading the nut further on the 1.5mm sheet.
- **Pinhole-wall ply and support-board clips.** The pinhole-wall backing is one straight-edged sheet to X4520 (no corner notches), clear of the film plane's corner plate and saddle; the skid riser's three P-clips flip their tabs onto the ply. The two clips beside the far board's slit are gone (no clip screw can get edge distance there; the short drop hangs on its end fittings), and the cable P-clips on the P-04 branch sit on the ply face instead of 4mm into it.
- **Container walls at their real depth.** The 3D side walls are the 30mm side-wall corrugation and the end walls the 36mm end-wall trapezium (was one 40mm block), so every wall through-bolt draws its true grip and tail; the drain-riser upper spine stops 10mm sooner to stay clear of the X-port bulkheads.
- **Metal Supermarkets quotes and imperial stock.** Upper bearing ring blank $430.93, door header plate $99.62 / 9 ft and the cross-slide 304 flat bar $80.07 / 8 ft are firm. The IBC frame's 0.120 tube is bought as 20 ft (240in) sticks, Metal Supermarkets' longest, nested two uprights per stick. Plates move to US stock: fan adapter plates 3/16in 6061, the Fan-B louvre plate and Fan-A louvre box 1/8in 5052, the X-port box 11 ga, the end-wall backing plates 5/16 × 2-1/2in flat bar, the IBC feet 6 × 4in from 1/2 × 4in flat bar; the bar cleats list their stock (5/16 × 3/4in bar for the legs, a 5/16 × 12 × 24in plate for the front plates).
- **IBC frame to stocked sizes.** The front retaining bars are 2 × 1 × 0.120in RHS (the ¾in section isn't stocked), standing ¼in proud of the front uprights on a ¼in packer behind each corridor-end cleat so their back face still clears the totes; bar strength in the loaded-transport case rises from SF 1.42 to 2.15. The four end-wall D-ring plates are 1 × 1-1/2in bar (SF 2.61 side gaps / 2.10 corridor), through-bolted with M12×100, and the narrowed front bottom rail is cut from its own ¾ × 1-1/2in bar.
- **Filter skid housings stand off the wall.** The three Big Blue housings sit on their FM25W-KIT bracket ears over plywood standoff blocks, as the mounting detail shows (they had been drawn inside the plywood); ACC-02 and its two runs move out with the filter lane; the skid row and the tray-sump pickup stay put.
- **Pinhole disc holder from waterjet flat plates.** The turned Ø180 front plate is now two waterjet-cut Ø7in 6061-T6 plates — a 3/8in aperture plate with a straight Ø72 bore and a 1/4in seat plate whose Ø82 hole is the carrier seat — and the retaining ring is waterjet from the same 1/4in plate. A full-face 3/32in neoprene gasket replaces the O-ring and its groove, and the wall-frame adapter is 1/4in A36 plate. The only work after cutting is tapping four holes, deburring and anodizing (pdh-waterjet replaces pdh-cnc); the pinhole stays 24.5mm inboard, so the focal length and f-number are unchanged.
- **Every Metal Supermarkets item is an imperial order.** Each stock row now states the bar, plate, tube or sheet in inches and its cut list in inches (mm in brackets). The film-plane wall-seat saddles move from 8mm and 10mm plate to 5/16in and 3/8in A36 (the seat's top stays the rail datum; the far-left stub joint keeps SF 3.7), the near-end side gusset to 1/4in from the header-plate offcut, and the IBC wall-hanger backings to cut lengths of 5/16 × 2-1/2in flat bar.
- **Filter standoffs are one layer of the skid ply.** The standoff only sets the sump-wrench gap, so each housing sits on an 18mm offcut: housing centers at 140mm off the wall, 30mm behind each sump for the wrench, M6 × 45 screws.
- **Pinhole holder and IBC stock priced.** Metal Supermarkets quotes for the aperture and seat plates ($105.21 / $100.31), the wall-frame adapter plate ($71.76, its cut and weld now a separate fab line) and the end-wall D-ring bar ($116.93 for 3 ft); the gasket is McMaster 1370N342 neoprene, 3/32in, 50A ($9.23).
- **Film-plane cross-slide carriages at their stock section.** The X carriages are cut from 2 × 2in 304 square bar and the Z carriages from ¾ × 2½in 304 flat bar, each kept at the bar's delivered size — only the slots, the hanger notch and the taps are machined, so the blocks are no longer squared down to size (fab $40–80 → $30–65 a carriage; bar from McMaster 89415K391 and 8992K837). The hanger seat, slots, gib and locks are unchanged; the motion envelope is unchanged (Z carriage to the frame sweep ≥10.8mm, X carriage to the walkway 21.2mm).
- **One orderable part per registry row.** Rows that bundled several things to buy are split so each line is one SKU, one stock size or one service quote: the MRBF fuse and its block, the ANL fuses and their shared Blue Sea 5005 block, the inverter disconnect, the six wet-zone AT connector packs, the cooler receptacle and its in-use cover, the ground rod and its clamp, the LED connectors and dimmers, the CD-stud M4 nuts and washers, the four solar-stowage items, the camlock halves, the two slope-shim HDPE sheets, the IBC cleat bar and plate, and the drum bearing rings and end-retainer plate. Power −$1/−$3/−$6 net. The D → F switch-loop jumper is cut from the 18/4 loop roll (2 of its 4 conductors) rather than a separate 18/2 roll. The stay jam nuts are 2× McMaster 3000T757 (each a galvanized RH + LH pair, to match the galvanized jaws) in place of 4× 2995T902 (−$3). The 981ASL LED channel pack already includes its lens, end caps and brackets.
- **Walkway and IBC plates to imperial stock.** Brackets, sub-plates, floor-leg feet and CJ plates 5/16in; widened brackets, corner plates and the cleat shelf 3/8in; reinforcing plates 1/4in; transition plates 3/16in; IBC feet 1/2in — safety factors and the grate cuts unchanged. The IBC front bottom rail is cut from the end-wall 7/8 × 1-1/2in bar (now 3 ft).
- **Light-trap bay mouth edges and beam notches.** The B2 bay walls' edge angles are 1 × 1 × ⅛in from the same Grainger order as the rest of the light trap's angle; the HDPE rivets to the angle only, ½in in, and the angle is an outside edge trim — the HDPE stays flat on the cage post, the upstand laps the skin and the post leg caps the skin's front edge — so the 3D model and Sheet 2 agree. The axle-beam notch is widened to ±5.34° so the ¾in EPDM seals it at about a third compression; the ½in foam roll is retired.
- **Remaining IBC plates to imperial stock.** Wall-hanger inside plates 3/16in, exterior wall and end-wall backing plates 5/16in, the BR combined plate's rail and beam seats ½in (rail and beam heights unchanged). The chem-shelf cleat bolts take two washers each so their tips stay inside the wall plate.
- **IBC frame drawings split for the shop.** Sheet 4 holds just the retaining-bar ends and Sheet 7 just the cut list and stock; a new Sheet 8 collects the lash rings and corridor-panel brackets, and a new Sheet 9 the datums, tolerances, corner-joint weld and fabrication notes.
- **Pump-run support boards set out.** A new Sheet 3 dimensions every P-clip screw hole on the four boards from each board's datum corner. Every clip screw sits at least 19mm from its board's edges and routed windows (checked whenever the boards are built): the draw IBC-1 clip turns its tab inboard, the far-upper board runs 10mm taller so the X1 crossing's clips screw well under its top edge, and BV-14's upper clip drops 4mm.
- **Processing-tray mass derived** from the three-panel pan (124 kg empty, 181 kg operating), so the transport weights move up 10 kg (dry 3,629 kg, loaded 5,429 kg).
- **Flush backs on the pinhole wall.** Nothing stands proud of the filter skid's ply or the shelf's wall plate, wherever the corrugation lands: filter screws M6×50 with the tee-nut flanges counterbored flush, P-04 feet on #8 × 1in, shelf hinge M6×16 and cleat bolts M8×16. The film-plane toggle-brake seat's 1½in ledge leg is left uncut, so the clamp's M4 taps sit 2.1D from its edge.
- **Film-plane ACM backing on the image side in 3D.** The 3D model now draws the ACM backing and muslin on the image side of the frame's in-plane leg, matching Sheets F8 and E9; the E3 swing-angle labels no longer sit on the pose lines. The accumulator, toggle clamp and turnbuckle are modeled from named constants.
- **Systems 2–3 drawing drift and labels.** The container floor plan now gives the film frame (4174 × 1973mm, not the rail span), the 229mm battery depth and the tray's gutter-to-well drainage; the assembly fab sheets draw the 3-panel lapped tray from its constants; the line-of-sight plan stacks the totes correctly and takes the battery bank to its stack top. Label collisions cleared on IBC frame Sheets 2 and 4, walkway Sheet 5, the line-of-sight plan and the panel spine views; the tray pan fab sheet is black and white.
- **Processing tray re-planned for real stock.** No 304 sheet was wide enough for the old two-panel pan, and its seam ran through the pickup well. The pan is now three panels from 72 × 120in sheets, shingle-lapped clear of the well and bolted. The near-rim gutter is a 7mm press-brake offset falling 1:400 on a tapered HDPE shim, so a real 6.4mm well can be pressed below it (the old well was about 1mm), and two loose bridges carry the spray-bar wheels over the gutter.
- **Spray bar checked through its travel.** A new sweep rolls the bar on its wheels through its whole travel, with the beam's arch, and checks every part against the walkway, rims and plumbing. The beam sag is computed over the real 4,288mm span (8.4mm dry, 9.9mm wet); the 10mm cold-set arch is accepted on the bench at 1.5 ±1mm rise. The carriages clamp the beam between 304 angle cheeks with nothing underneath, the bar carries 40 jets at 104mm pitch, and the manual parks the empty bar at the pinhole end.
- **Film plane: full tilt and swing, and a skate that can't tip.** A super-swivel rod end replaces the U-joint at each corner, and the combined tilt/swing limit is published as a generated table and checked pose by pose. Six locks hold the plane, a UHMW-faced rack-back stop makes "racked fully back" the focus datum, and the left rails lift out without tools. The corner load sits 121mm inboard of each rail, a roll the skate could not resist: two 6001-2RS stainless guide bearings per skate now run between the rail web and a ¼in lip at each flange toe and take it in both directions. To fit them the roller pitch is 60mm, the keepers are Ø28.6 Delrin and the carriage plate is ¼in 6061 at 88 × 170mm; the focal length is unchanged. The far-left wall bolts are fitted from inside so the carriage reaches the rack stop first. The ends of the two top rails are coped, and all the saddles, flanges and wall bolts lowered, so they pass under the container's own top side rails (assumed 60 × 60mm, to be measured; they ran up to 47mm into them). The left stubs now screw down to a gusseted seat on their far-wall flange: nothing held them before.
- **Electrical rebuilt around real parts.** A Renogy Mini 100Ah battery and 24V-class panels, a 400mm EP column with four Blue Sea switches in start-up order, the inverter on its own branch, relay-switched safelight and white light, and IP68 pump switches; every lug, terminal and length of wire is in the parts list, and the circuits run A–F. White work light is four COB runs, two over the tray and two along the plumbing corridor, with load, lumens and illuminance (about 290 lux) computed from the layout. The 8in fan louvres give about 150–180 CFM. Nothing electrical is screwed through the wall or roof sheet: the ceiling cable trunk is screwed to the inner face of the container's near top side rail (now modeled and clash-checked, with the far rail), every wall and roof cable clip sits on a capacitor-discharge welded stud, and the two pull-switch boxes hang on welded M4 studs. The filter heads dropped 20mm to clear the rail (Sheet 3 Details A and B).
- **Electrical panel fixings.** The two busbars bolt to the IP65 box's removable back plate with M5×16 zinc pan heads through their own mounting holes, nyloc behind, nothing through the box wall; their studs are placed from the Blue Sea drawings, and the main feed and battery − land on them. The lighting relays stay on the MPPT cross-member, each screwed by its tab and packed out to the socket face with M5 washers. The external power panel's flange seal is now all steel: welded valley closures plus a Sikaflex bead, replacing the discontinued butyl flashing tape.
- **Water and plumbing.** The corridor plumbing panel is drawn as built (a 165 × 2,140mm rear panel with the pump shirt in front, the Circuit C block and the drain-pump switch boxes); the pumps screw to the shirt through their own rubber feet. The X1 fill and X4 drain pass under Fan A, the last pipe-on-pipe crossing is gone, the tote breathers are preset 1.0 psi vents, and every pipe elbow is a clean tube mesh.
- **Everything inside the ISO envelope.** The external power panel is recessed into the pinhole wall, the X1/X3/X4 ports sit in a welded recess box, and the cooler inlet is a light-trap baffle box on the inside face. The box's back plate carries 25mm flanges above and below, bolted (4× M8) into two tapped 5/16 × 1in bars welded across the corrugation's inner flats; a Ø8in galvanized stub runs from its gasket seat through the wall hole and is sealed to the hole from outside, so no light reaches the corrugation recesses behind the box (Ventilation Sheet 5).
- **Chem shelf and optics.** The shelf's wall plates are imperial stock (5/16in backing plates, ¼in hinge cleat), its 3/16in HDPE spill lip closes all four edges, and the stay rise is single-sourced. The piano hinge's wall leaf hangs down on the cleat from a knuckle at the board's top back corner (Sheet 3 now shows the plate, cleat and leaf stack, matching Sheet 5). The pinhole holder's fasteners are 18-8 stainless throughout.
- **Process chemistry.** The Brown buffer floor is pH 6.5 (the KDF-55 rating), the sensitizer is chilled and filtered before coating, and the wash-water check runs before the first deployment.
- **Fastener consolidation.** Two passes over the bolts, screws, nuts and washers retired 33 SKUs and 36 packs, a net $376–410 less with every part priced. Every M12 wall bolt is one M12×75 length (shim washers under the head, so nothing moves inside the container); stainless packs are shared across systems and everything outside the spray bar and film plane is zinc, except the immersed tray seam bolts and four parts where stainless is cheaper or the only stock; the light-trap stile plug is 50mm with a blind tap for an M10×50, and the spray wing screws are countersunk flat heads. The film backing screws into threads tapped in its frame, the pinhole ring takes four star knobs, the pump shirt comes off without disturbing the rear panel, and the right-walkway beam locks, which could not be fitted as specified, are M6 screws. Shared-pack pricing now follows actual use, phantom pump-shirt joints are gone, and previously uncosted fan and louvre hardware is in the parts list. The method is recorded as a reusable consolidation skill.
- **Parts and procurement.** Bought parts are drawn from their datasheets and listed by the exact variant ordered. Every part is tagged by zone, shared packs are costed as whole packs, and a parts-coverage audit added everything the drawings use but the list was missing. Inch machine-screw joints moved to metric (wood screws and purchased studs stay inch), parts listed as stainless but supplied as steel were re-sourced, and dozens of estimates are now firm McMaster SKUs and prices.
- **Reports.** Each system report covers what and why with its explanatory sheets inline, and every fabrication drawing moved to an Appendix A with a sheet index. Restated values read the constants, so they update with the design.
- **Drawing conventions and label tooling.** Short dimensions draw their arrows outside the witness lines, fabricated sizes print as whole mm, purchased inch stock prints inch first, and every engineering sheet is on white. Label layout is automated: dimension labels sit a fixed gap off their line, notes wrap to their box, the title block sizes itself to the sheet, and `tidy_labels` finds and fixes overlaps, overflow and dense views.
- **Models and tooling.** `resend_models.py` re-sends, checks, saves and pushes stale models in one unattended run. New commit gates cover typed-in drawing geometry, every view of a part changing together, datasheet gaps on purchased parts, inch stock printed as mm, and over-precise labels. The construction model builds in install order, and the interference check now handles one-piece valves, scene membership and label tips on composite parts.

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
