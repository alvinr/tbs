# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_notes.py — the notes block of each film-plane sheet; every number comes from the constants or the definition."""
import film_def as D
import fp_corner_load as fl
from tbs_constants import FP_FAR_BOLT_TORQUE, FP_FAR_EXT_T, FP_FAR_THREAD_ENG, FP_ZBAR_TAP, FP_ZBAR_DRILL
from tbs_constants import FP_RACK_STOP_ROLLER_CLR, FP_RACK_STOP_SCREW_CLR_D, FP_RACK_STOP_SCREW_CSK, FP_SADDLE_LEDGE, FP_SADDLE_W, FP_SIDE_WELD_GAP
from tbs_constants import (FP_LOCK_STUD_L, FP_LOCK_PAD_HOLE_D, FP_XLOCK_REACH, FP_ZLOCK_REACH, FP_BR_SEAT_DX, FP_BR_SEAT_FILLET, FP_BR_SEAT_WELD_GAP, FP_BR_SEAT_W, CARRIAGE_AXLE_ROW_SP, CARRIAGE_PLATE_H, CARRIAGE_PLATE_T, CARRIAGE_PLATE_W, CORNER_PLATE_CUT, CORNER_PLATE_HOLE_EDGE,
                           CORNER_PLATE_HOLE_P0, CORNER_PLATE_HOLE_SP, CORNER_PLATE_LEG, CORNER_PLATE_T, C_WID, FP_BRAKE_SEAT_SCREW_L,
                           FP_BRAKE_SEAT_SCREW_UP, FP_BRIDGE_SCREW_L, FP_BRIDGE_SCREW_TAIL, FP_BR_BEAM_SEAT_T, FP_BR_CLEAT_UP_H, FP_BR_PLATE_ARM_DROP,
                           FP_BR_PLATE_W, FP_BR_RAIL_SEAT_T, FP_CLEVIS_BOLT_H, FP_CLEVIS_END_R, FP_CLEVIS_LEG_H, FP_CLEVIS_LEN, FP_CLEVIS_SCREW_X,
                           FP_CLEVIS_T, FP_CLEVIS_W, FP_COPE_RAIL_CLR, FP_CORNER_SEAT_BOLT_D, FP_CORNER_SEAT_GUSSET_H, FP_CORNER_SEAT_PLATE_T,
                           FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T, FP_FAR_BOLT_X, FP_FRAME_SIDE_CLR, FP_GIB_SCREW_L,
                           FP_GIB_SCREW_N, FP_GIB_SCREW_X, FP_GUIDE_ARM, FP_GUIDE_PLAY_SET, FP_GUIDE_SCREW_L, FP_GUIDE_SHIM_T, FP_GUIDE_TOP_GAP,
                           FP_HANGER_BOLT_X, FP_HANGER_T, FP_HANGER_W, FP_J1_SCREW_ENGAGE, FP_J1_SCREW_L, FP_J1_SCREW_Z, FP_J1_SPACER_W,
                           FP_JOINT_RAIL_CLR, FP_JOINT_RAIL_MIN, FP_JOINT_TOP_H, FP_LIFT_L_T, FP_LIFT_L_UP, FP_LIFT_L_W, FP_LIFT_L_YD,
                           FP_LIFT_NEAR_LEG_L, FP_LIFT_NEAR_LEG_T, FP_LIFT_NEAR_PIN_L, FP_LIFT_PIN_D, FP_LIFT_THUMB_HEAD_D,
                           FP_LIFT_THUMB_HEAD_H, FP_LIFT_THUMB_L, FP_LIP_BAR, FP_LIP_JOINT_GAP, FP_LIP_SCREW_END, FP_LIP_SCREW_L, FP_LIP_SCREW_PITCH,
                           FP_RACK_STOP_H, FP_RACK_STOP_L, FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_SCREW_L, FP_RACK_STOP_ZC, FP_RAIL_COPE_D,
                           FP_RAIL_COPE_YD, FP_RAIL_END_FLANGE_T, FP_RAIL_FLANGE, FP_RAIL_STOCK_LEN, FP_RAIL_WALL_T, FP_RAIL_WEB, FP_RAIL_WEB_T,
                           FP_RAIL_ZC_BOT, FP_ROD_END_BOOT_W, FP_ROD_END_CTR_LEN, FP_ROD_END_SWIVEL, FP_ROD_END_THREAD_START, FP_SADDLE_EXT_H,
                           FP_SADDLE_RAIL_END, FP_STUB_GUSSET_H, FP_STUB_SEAT_L, FP_STUB_SEAT_W, FP_TOP_RAIL_Z_MIN, FP_TR_BRAKE_CUP_BORE,
                           FP_TR_BRAKE_CUP_OD, FP_TR_BRAKE_DISC_T, FP_TR_BRAKE_FORCE, FP_TR_BRAKE_LEDGE_T, FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_SEAT_W,
                           FP_TR_BRAKE_SPRING_H, FP_TR_BRAKE_SPRING_N, FP_TR_BRAKE_SPRING_OD, FP_UJ_INSET, FP_XBAR_GAP, FP_ZKEEP_CLR, FP_ZKEEP_LIP_T,
                           FP_ZKEEP_LIP_W, FP_ZLOCK_OFFSET, FP_ZLOCK_Y, J2_FILLET, LEFT_CUT_YD, MAG_D, MAG_H, MAG_INSET, MAG_KNOB_L, MAG_N_LONG,
                           MAG_N_SHORT, MAG_N_TOTAL, MAG_SPACING, MAG_TAPE_LEN, MAG_TAPE_OUT, MAG_TAPE_T, MAG_TAPE_W, MAX_SWING_DEG, PIVOT_POST_OD,
                           PIVOT_YD, RAIL_X_L, RAIL_X_R, RWK_AH, RWK_ARM_TOP, RWK_LOCK_CLR_D, RWK_LOCK_SIDE_L, RWK_LOCK_SPOT_D, RWK_LOCK_SPOT_DEPTH,
                           RWK_UPSTAND_T, RWK_X_R, SKATE_AXLE_LEN, SKATE_AXLE_OD, SKATE_AXLE_SCREW_ENGAGE, SKATE_AXLE_SCREW_L, SKATE_KEEPER_AXLE_LEN, SKATE_ROLLER_BORE_D, SKATE_ROLLER_BORE_TOL,
                           SKATE_KEEPER_CLR, SKATE_KEEPER_OD, SKATE_KEEPER_W, SKATE_ROLLER_OD, SKATE_ROLLER_SP, SKATE_ROLLER_W, SKATE_WEB_CLR,
                           TOP_RAIL_YD0, TOP_RAIL_Z0, WALKWAY_WIDE_BRACKET_T, XSLIDE_BAR_T, XSLIDE_BAR_W, XSLIDE_CARR_H, XSLIDE_CARR_LEN,
                           XSLIDE_GIB_T, XSLIDE_GIB_W, XSLIDE_UHMW_T, XSLIDE_X_BAR_LEN, XSLIDE_X_CARR_D, XSLIDE_X_CARR_H, XSLIDE_X_NOTCH_D,
                           XSLIDE_X_SLOT_H, XSLIDE_X_SLOT_PLAY, XSLIDE_X_SLOT_W, XSLIDE_X_STOCK_IN, XSLIDE_Z_BAR_LEN, XSLIDE_Z_CARR_D, XSLIDE_Z_CARR_W, lip_pieces,
                           lip_screw_yds)
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock, fmt_tube

P = fl.moving_mass_kg() * fl.G / 2                        # one bottom corner's share of the weight (load case: Sheet E10)
_J2 = fl.j2_weld(P)
# the X way's bending safety factor on edge, on edge at 2× dynamic, and flat; the J2 weld's stress, safety factor, and that at 2×
XBAR_SF = (fl.SY_304 / fl.bending(P, fl.c.XSLIDE_X_TRAVEL)[0], fl.SY_304 / fl.bending(2 * P, fl.c.XSLIDE_X_TRAVEL)[0], fl.SY_304 / fl.bending(P, fl.c.XSLIDE_X_TRAVEL)[1], _J2[0], _J2[1], fl.j2_weld(2 * P)[1])
GUIDE, P_YIELD = fl.skate_guide_check(), fl.P_YIELD_LINE


def e5():
    return [
        "CORNER MECHANISM — ONE OF FOUR:",
        "1. A pinhole has infinite depth of field, so the plane is positioned for scene control "
        "(tilt / swing), not focus — hence slide-and-clamp, not leadscrews.",
        "2. Three axes per corner: DEPTH (Y) is the traverse — a 4-wheel acetal skate in a 3x1.5 6061-T6 "
        "U-channel (Grainger 795M51; top-bottom depth = tilt, left-right = swing); VERTICAL (Z, green, "
        f"{XSLIDE_Z_BAR_LEN}mm way) + HORIZONTAL (X, purple, {XSLIDE_X_BAR_LEN}mm way) cross-slides (304 flat bar + UHMW pad + gib) "
        "absorb the tilt/swing foreshortening for full tilt AND swing together. Both ways sit OUTSIDE the frame's "
        "swept footprint (the frame turns about the rod end) — Sheet E6.",
        "3. Roll the skate / push each cross-slide into position; the gib drag holds the vertical, then "
        "lock depth with the rail brakes — toggle clamps (5128A63) at BL + BR, a spring-limited star knob (2907T56) at TR, none at TL — for the shot + transport. "
        "Each pinches DOWN on the TOP FLANGE — the toggle's neoprene spindle tip, the knob's UHMW pad — and the load rollers on the "
        "bottom flange react the pinch, so it never unloads the skate (Sections A-A, B-B).",
        "4. Each corner pivots on a super-swivel ROD END (McMaster 6960T25, Diagram B): the ½in bolt through the ball lies on "
        f"the TILT axis and turns freely; the ball tips ±{FP_ROD_END_SWIVEL / 2:g}° in its housing for swing (max {MAX_SWING_DEG:g}° used); boot 2435N203. "
        "Once set: throw the rail brakes (BL, BR, TR) and lock the 3 slide levers — X at BL, Z at BL + BR (Sheet F5); six locks fix the rigid plane, so the twist needs none. The plane's WEIGHT is carried by "
        "the BOTTOM rails; the TOP rails are the same web-vertical channel and skate (Section B-B) and mostly guide.",
        "5. WHEEL CAPTURE: load rollers on the bottom flange and KEEPERS just under the top flange (the uplift backstop — the top guide meets the flange first), all on the rail "
        f"centerline, axles out the OPENING to the carriage. Two GUIDE ROLLERS (6001-2RS, vertical axis, at the skate center between the "
        f"roller pairs) each run between the web and a {fmt_in(FP_LIP_BAR)} square LIP bar at a flange toe — the top lip hangs under the top flange — "
        f"with {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g}mm play set by match-drilling the lips (F2 Detail L); they locate the skate in X both ways. "
        "TOP rails: identical; only the carriage plate runs DOWN into the film. (LEFT rails = a transport drop-in — see Sheet E7.)",
        f"6. OVERTURNING COUPLE: the film-corner load acts {fmt_mm(GUIDE['off'])} INBOARD of the rail centerline (at the rod-end joint) — "
        f"≈{GUIDE['M_Nm']:.0f} N·m about the rail at each bottom corner. The guides take it as a horizontal couple over a {fmt_mm(FP_GUIDE_ARM)} arm, "
        f"≈{GUIDE['F']:.0f} N each (Johnson line contact on 6061: top lip {GUIDE['p_lip']:.0f}, web {GUIDE['p_web']:.0f} MPa vs ≈{P_YIELD:.0f} onset of yield); "
        "the acetal rollers carry only the weight. Tightest link in the stack: "
        "the 304 cross-slide bar in bending — MOUNT DEEP "
        f"(the {fmt_stock(XSLIDE_BAR_W)} dimension ⟂ to the load, SF≈{XBAR_SF[0]:.1f}, {XBAR_SF[1]:.1f} at 2×; NOT flat — Sheet E10 load case); keep the stack compact.",
    ]


def e6():
    left = [
        "HOW THE FILM PLANE HANGS OFF THE X (SWING) SLIDE — ONE OF FOUR CORNERS:",
        "The ACM backing board is captured in the 2x2 6061 Al angle perimeter frame (the muslin is face-mounted on "
        "the ACM by magnets — Sheet E9). At each corner the angle bolts to a 304 SS CORNER PLATE "
        "(steel, not the expendable aluminum: the joint funnels the whole corner load into a few bolts — too "
        "concentrated for 6061).",
        f"The corner plate carries a CLEVIS U (a {FP_CLEVIS_LEN}mm ring of {fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T, mm=False)} 304 tube, one wall cut off) {FP_UJ_INSET}mm inside the frame "
        "corner, bolted with 2× M6 flat-heads; a ½in bolt through its legs and the ball of a super-swivel ROD END (McMaster 6960T25) "
        f"lies on the TILT axis — the ball turns freely on it — and the ball tips ±{FP_ROD_END_SWIVEL / 2:g}° in its housing for swing ({MAX_SWING_DEG:g}° max used). "
        "The rod end's ½-20 shank passes through a Ø13 hole in the 304 hanger plate on the X (SWING) carriage, clamped by a jam nut each side; a neoprene "
        "boot (2435N203) keeps the splash off. The frame TURNS about the ball, so nothing that stays put sits behind the frame: the purple X way runs "
        f"{FP_XBAR_GAP}mm OUTSIDE the film top/bottom edge and the green Z way runs OUTBOARD of the frame side edge "
        f"({FP_FRAME_SIDE_CLR}mm band) — clear for full tilt AND swing together (check_film_plane_motion.py). "
        f"The ways ({XSLIDE_X_BAR_LEN}mm X, {XSLIDE_Z_BAR_LEN}mm Z) take the corner travel at full tilt + swing.",
        "LOAD PATH, film → rail:  ACM board → 6061 angle frame → 304 SS corner plate → clevis U → ½in bolt → rod-end ball → hanger → "
        "X carriage → X (swing) way → Z carriage → Z (tilt) way → J1 spacer → carriage plate → acetal skate → U-channel rail.",
    ]
    right = [
        "DATUM & TOLERANCE SCHEME (applies to all four corners):",
        "DATUMS:  A = frame-angle mounting face (film-plane reference); B = rail web (depth-slide axis); "
        "C = optical axis / film face.",
        "GENERAL:  linear ±0.5mm; machined mating faces ±0.15mm; angular ±0.5°.",
        "CRITICAL (per feature):  cross-slide ways // B (parallel) within 0.1; clevis bolt hole TP Ø0.2 to A-B; carriage "
        f"+ corner-plate J5 holes TP Ø0.2; skate keeper → top-flange gap {fmt_mm(SKATE_KEEPER_CLR)} ±0.3 (load roller → web {fmt_mm(SKATE_WEB_CLR)}); guide play {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g} (lips match-drilled); U-channel web ⊥ A within 0.15.",
        "FINISH:  machined faces Ra 3.2; UHMW pad + gib bearing faces Ra 1.6.",
    ]
    return left, right


def e7():
    return [
        "RAIL MOUNTING & TRANSPORT:",
        "1. RIGHT rail (BR/TR) is fixed WALL-TO-WALL — each end sits on a seat at the wall: BR on the combined corner "
        "plate shared with the walkway (2× M8 flat-head down into the seat, F11), TR on a wall-seat saddle (F9). It never "
        "comes apart; the panel swings away from this side.",
        "2. LEFT rail (BL/TL) is a TRANSPORT DROP-IN: the hinge panel swings about the pivot post (Yd "
        f"{fmt_num(PIVOT_YD)}) and sweeps the X{RAIL_X_L} rail line, so the near ~{fmt_mm(LEFT_CUT_YD - FP_SADDLE_RAIL_END)} of BOTH left rails (top + "
        "bottom) LIFTS OUT. The fixed STUB parks the corner: its end sits on a gusseted seat welded to the far-wall flange, 2× M8 flat-head down (F10).",
        "3. TOOL-FREE LIFT-OUT (both left rails). NEAR END: the removable drops onto 2× Ø8 dowels in the saddle seat and an M6 "
        "thumb screw from the cargo-door side, through a side plate welded to the seat + upstand, ties it (F9 View D). FAR "
        "JOINT: a 304 L bracket bolted under the STUB laps under the removable's end and carries it; one M6 thumb screw up "
        "through the L's bottom leg, into an M6 thread tapped in the rail's bottom flange, ties them — no far dowel (F10). Nothing stands on the top "
        "flange (the rail brake crosses the joint) or proud inside the channel where the skate rolls. No floor post at the cut — "
        f"the stub cantilevers only ~{fmt_mm(C_WID - FP_RAIL_END_FLANGE_T - FP_STUB_SEAT_L - LEFT_CUT_YD)} past its seat, so nothing fouls the sliding carriage.",
        f"4. TOP rails (TL, TR): their ends pass beside the container's top side rails, so the top flange + upper {fmt_mm(FP_RAIL_COPE_D)} of web are COPED off over the last {fmt_mm(FP_RAIL_COPE_YD)} to each wall (F2), and every "
        f"plate, upstand and bolt at a rail end stays within {fmt_mm(FP_JOINT_TOP_H)} of the rail's bottom face. Measure the container's rail before cutting (E8).",
        f"5. Each left rail (removable + stub) and each right rail is cut from one 8 ft ({FP_RAIL_STOCK_LEN}mm) Grainger "
        "795M51 stick — no length splice, so the skate rolls on an unbroken channel. Corner rod end + clevis: Sheets E5/E6.",
    ]


def e8():
    yf, fl_t, ext_t = C_WID - FP_RAIL_END_FLANGE_T, FP_RAIL_END_FLANGE_T, FP_FAR_EXT_T
    bxs = [RAIL_X_L + d for d in FP_FAR_BOLT_X]
    return [
        "FAR-LEFT (REAR) FILM-RAIL BRACKET → FAR WALL (TL top + BL bottom, identical):",
        f"JOINT:  the ~{fmt_mm(yf - LEFT_CUT_YD)} stub sits on a gusseted SEAT ({FP_STUB_SEAT_L}mm long) welded to a {fmt_in(fl_t)} flange plate, 2× M8×12 flat-head down through its bottom flange into the tapped seat, its END butting the flange. "
        f"It is a cantilever off the far wall: the {fmt_dia(round(PIVOT_POST_OD))} pivot post stands beside it and carries no rail load.",
        f"WALL:  the flange + a {fmt_stock(ext_t)} EXTERIOR plate sandwich the corrugated wall, 4× M12×55 (91280A727) from INSIDE, through crush sleeves into the plate's own threads: {fmt_mm(FP_FAR_THREAD_ENG)} of thread, tip {fmt_mm(FP_FAR_EXT_T - FP_FAR_THREAD_ENG)} short of its outer face, so the cargo door folds back over it. Split + flat washer under the head, Loctite 243, {FP_FAR_BOLT_TORQUE} N·m. The bolts clear the "
        f"{fmt_dia(round(PIVOT_POST_OD))} post on one side, the rack-back stop block on the other.",
        f"CONTAINER TOP SIDE RAIL (TL):  flange, bolts and the coped rail end stop {fmt_mm(FP_JOINT_RAIL_CLR)} under the ASSUMED rail underside (Z{fmt_num(TOP_RAIL_Z0)}); the cope starts {fmt_mm(FP_COPE_RAIL_CLR)} short of its assumed face (Yd {fmt_num(TOP_RAIL_YD0)}). "
        f"MEASURE the rail first: an underside down to Z{fmt_num(FP_TOP_RAIL_Z_MIN)} still leaves {fmt_mm(FP_JOINT_RAIL_MIN)}. The cope can't start further in — the top flange backs the far keeper roller at FP_Y.",
        f"INSTALL:  two people, far cargo door swung clear: one holds the exterior plate, bedded in sealant, the other starts the bolts from inside. Seal the four thread ends and wipe them flush. The same to take it off. Bolt both flanges to the wall BEFORE the pivot-post unit goes up — post and hub then block the X{fmt_num(bxs[0])} bolts. The TL bolts sit below the pivot post's roof bracket ear (Hinged Panel Sheet 18 Detail F).",
    ]


def e9():
    return [
        "MUSLIN MAGNETIC MOUNT — SPEC:",
        f"1. {MAG_N_TOTAL} threaded encased ceramic magnets ({fmt_dia(MAG_D)} × {fmt_mm(MAG_H)}, powder-coated steel case, M6 stud — McMaster 5819K127) at {MAG_SPACING}mm pitch on ALL FOUR muslin edges: {MAG_N_LONG} per top/bottom edge, {MAG_N_SHORT} per side (corners on the top/bottom count), {MAG_INSET}mm in from the muslin edge.",
        f"2. Magnet-receptive sheet (rubber + iron oxide, {fmt_mm(MAG_TAPE_T)}, McMaster 1086N12) cut into {fmt_mm(MAG_TAPE_W)} strips and bonded to the ACM under each edge ({MAG_TAPE_LEN/1000:.1f} m), running {MAG_TAPE_OUT}mm outboard of the muslin edge. The strip is rubber-faced and the magnets powder-coated, so no bare metal touches the sensitizer.",
        "3. Pull requirement: ≥7 N (1.6 lbf) per magnet on the receptive strip through one layer of muslin (film-clamp-mechanism-report.md §3.3). The 21 lbf rating is on bare iron in direct contact; pull-test a sample on the strip before buying the full set. A two-arm knob (McMaster 65035K26) on each stud places and lifts the magnet by feel.",
        f"4. Face-mounted: nothing wraps the frame edge, so the bottom (walkway) edge is held too. Magnet + knob stand {fmt_mm(MAG_H + MAG_KNOB_L)} proud of the muslin, toward the pinhole, inside the frame upstand.",
    ]


def f2():
    return [
        "DEPTH RAIL — 6 PIECES from 4 sticks (one stick per corner; the left stick yields its removable + stub):",
        "GENERAL TOL: cut length ±1.0mm, ends square ±0.5°, deburr; holes ±0.3mm on the flange centerline; countersinks flush or 0.2mm below.",
        f"1. Section: 3×1½in 6061-T6 aluminum U-channel — web {fmt_stock(FP_RAIL_WEB)} × flange {fmt_stock(FP_RAIL_FLANGE)} × "
        f"{FP_RAIL_WALL_T / 25.4:.2f}in ({fmt_mm(FP_RAIL_WALL_T)}) legs, {FP_RAIL_WEB_T / 25.4:.2f}in ({fmt_mm(FP_RAIL_WEB_T)}) base. Grainger 795M51, 8 ft ({FP_RAIL_STOCK_LEN}mm) sticks.",
        f"2. Cut lengths are wall-to-wall less the end hardware: BR less 2× combined corner plate {fmt_in(WALKWAY_WIDE_BRACKET_T)} "
        f"(no end flange). Every rail END screwed to a seat (BR, TR both ends) takes 2× M8 flat-head "
        f"DOWN through the bottom flange into the tapped seat (F9 / F11); TR less 2× saddle back-plate + upstand, {fmt_mm(FP_SADDLE_RAIL_END)} (Sheet F9); the left rail is "
        f"cut at Yd {LEFT_CUT_YD} into a REMOVABLE (near saddle → cut) and a fixed STUB (cut → far flange, 2× M8 down into its seat, Sheet F10); the REMOVABLE drops "
        "onto 2× Ø8 dowels at its near end and its cut end rests on the L bracket; its thumb screws thread into an M6 tap in the web (near, Detail N) and in the bottom flange (far, Detail F).",
        "3. The left skate parks on the STUB and rolls across the cut when focusing closer — the L bracket (F10) carries the removable's end "
        "level with the stub and its upright stands against both webs, holding the two pieces in line; nothing stands proud inside the channel at the joint (thumb-screw tip under the roller track).",
        f"4. RACK-BACK STOP (Detail S, every rail's far end): ¼ × 1in 6061 bar cut {fmt_mm(FP_RACK_STOP_L)}, trimmed to {fmt_mm(FP_RACK_STOP_H)} tall, {fmt_mm(XSLIDE_UHMW_T)} UHMW bonded on the pinhole face. "
        f"Rack the skate to FP_Y, butt the block's UHMW face on the carriage plate's far edge (block center {fmt_mm(FP_RACK_STOP_ZC)} above the web centerline: the load rollers pass beneath, the keepers above, each {fmt_mm(FP_RACK_STOP_ROLLER_CLR)} clear; end on the web), "
        f"match-drill 2× {fmt_dia(FP_RACK_STOP_SCREW_CLR_D)} through the web at ±{FP_RACK_STOP_SCREW_DZ}mm about the block center, countersink {fmt_dia(FP_RACK_STOP_SCREW_CSK)} in the web's outer face, M3×{FP_RACK_STOP_SCREW_L} flat-heads flush, Loctite 222. FP_Y is then the focus datum. "
        "PACK IT OUT to the steel at the wall, which takes the push: BL, TL and BR a second ¼in piece the block's size + a 1/16in packer; TR the packer alone, against the seat's upstand. With the rail screwed down and the face on the plate at FP_Y, measure the space behind the block at both ends and "
        "file the packer until the stack just slides in; the stop's face must stay at FP_Y. Then bond the stack to the block's back (DP8010).",
        f"5. END COPE (Detail K) — TR both ends, TL removable near end, TL stub far end; the BL pieces and BR are NOT coped (dashed on the left pieces). Cut the top flange and the upper {fmt_mm(FP_RAIL_COPE_D)} of web back to {fmt_mm(FP_RAIL_COPE_YD)} from the wall: "
        f"the rail end passes under the container's top side rail. MEASURE that rail first (Sheet E8).",
    ]


def f3():
    lg, lt_, W2, ns = FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_LEDGE_T, FP_TR_BRAKE_SEAT_W, FP_TR_BRAKE_SPRING_N
    return [
        "ACETAL SKATE — 4 OFF (one per corner), each a 4-wheel skate on a fab carriage plate:",
        "CLEARANCE DRILLS (carriage plate, close fit UNO): M8→Ø9, M6→Ø6.6 (axle holes countersunk 90° on the OUTER face), M4→Ø4.5.",
        f"1. LOAD rollers — 2/skate, {fmt_dia(SKATE_ROLLER_OD)} ({fmt_in(SKATE_ROLLER_OD)}, {SKATE_ROLLER_W}mm wide) cut from Delrin rod (McMaster 8576K232), "
        f"bore {fmt_dia(SKATE_ROLLER_BORE_D)} +{SKATE_ROLLER_BORE_TOL:g}/0: the acetal turns on the axle, dry. Gravity-seated on the U-channel bottom flange — they carry the corner weight.",
        f"2. KEEPER rollers — 2/skate, {fmt_dia(SKATE_KEEPER_OD)} ({fmt_in(SKATE_KEEPER_OD)}, {SKATE_KEEPER_W}mm wide) black Delrin rod (8576K22), the same bore. "
        f"Captive {fmt_mm(SKATE_KEEPER_CLR)} under the top flange — the backstop on uplift: the top guide ({FP_GUIDE_TOP_GAP:g}mm under the flange) meets it first (fp_corner_load C5).",
        f"3. AXLES (View A) — {fmt_dia(SKATE_AXLE_OD)} 304 bar: load {fmt_mm(SKATE_AXLE_LEN)}, keeper {fmt_mm(SKATE_KEEPER_AXLE_LEN)}. Each butts the plate's "
        f"rail-side face; an M6×{SKATE_AXLE_SCREW_L} A4 flat-head from the OUTER face clamps it, head flush ({fmt_mm(SKATE_AXLE_SCREW_ENGAGE)} of thread in the axle; Loctite 243). Stack on the axle: spacer "
        "sleeve (Ø14 × Ø10) → roller → DIN 433 M10 washer → DIN 471 Ø10 circlip.",
        f"4. CARRIAGE PLATE — {CARRIAGE_PLATE_W}×{CARRIAGE_PLATE_H}mm cut from {fmt_stock(CARRIAGE_PLATE_T)} 6061-T6 bar. Axle "
        f"holes in 2 rows (load / keeper) at {SKATE_ROLLER_SP}mm pitch, {CARRIAGE_AXLE_ROW_SP}mm row gap; the J1 3×M8 column "
        "(on the Z-bar centerline) hangs it on the Z (tilt) slide — Sheet F4.",
        "5. The rail brakes (Sheet E5, Sections A-A/B-B) lock the skate to the rail once the plane is set — toggle clamps at BL + BR, a spring-limited star knob at TR (none at TL).",
        f"6. RAIL-BRAKE SEATS (View C, 304): TR seat = {lg}mm leg + {lt_}mm ledge, {W2}mm wide, welded; cup = {fmt_dia(FP_TR_BRAKE_CUP_OD)} 304 bar bored "
        f"{fmt_dia(FP_TR_BRAKE_CUP_BORE)}, fillet-welded under the ledge on the stud axis, then tap the M6 through. In the cup, bottom up: UHMW pad {fmt_dia(FP_TR_BRAKE_SPRING_OD)} × "
        f"{XSLIDE_UHMW_T}mm (bonded) → 304 pressure disc {fmt_dia(FP_TR_BRAKE_SPRING_OD)} × {FP_TR_BRAKE_DISC_T}mm → {ns} disc springs (S1892045, 1.4310), opposed, rims lightly greased → 304 thrust disc → stud tip. The knob hub "
        f"bottoms on the ledge with the stack at {fmt_mm(FP_TR_BRAKE_SPRING_H)} = {FP_TR_BRAKE_FORCE} N (C4); check at the bench with a scale, shim the pad to set. "
        f"Seat legs: 2× M4×{FP_BRAKE_SEAT_SCREW_L} flat-head each, head flush; match-drill + tap M4 into the carriage plate {fmt_mm(FP_BRAKE_SEAT_SCREW_UP)} above the leg bottom.",
        f"7. GUIDE ROLLERS (Detail G): 2× 6001-2RS (440C, McMaster 4648K202) on Ø12 h9 304 pins bonded into the 6061 C bracket's arms (Loctite 638), inner rings bonded on the pins (Loctite 641), "
        f"a {FP_GUIDE_SHIM_T:g}mm shim under each. Fit the bracket into the channel through the opening (2× M4×{FP_GUIDE_SCREW_L} flat-head → J1 spacer, Loctite 243), then match-drill the lips (F2 Detail L). RIGHT RAILS: leave the skate on: with both lips on it can't go in or out, so TR and BR go up with their skates.",
    ]


def f4():
    return [
        "CROSS-SLIDE STACK — 1 per corner (8 bars total):",
        f"HOLES: Z bar 3× Ø6.6, 90° csk Ø12.4 on the FRONT (carriage) face — the heads sit flush where the Z carriage's pad slides; ±0.3mm. "
        f"X bar plain. J1 spacer {len(FP_J1_SCREW_Z)}× M8 tapped from the back (plate side, Sheet F3) + 3× M6 through the bar holes at assembly, tapped {FP_ZBAR_TAP}mm and drilled {FP_ZBAR_DRILL}mm deep: no deeper, the guide bracket's M4 holes come from the other side.",
        f"1. 304 SS flat bar {fmt_in(XSLIDE_BAR_T)} × {fmt_in(XSLIDE_BAR_W)} ({fmt_mm(XSLIDE_BAR_T)} × {fmt_mm(XSLIDE_BAR_W)}): 4× {XSLIDE_Z_BAR_LEN}mm Z (tilt) + 4× {XSLIDE_X_BAR_LEN}mm X "
        f"(swing). ≈{4 * (XSLIDE_Z_BAR_LEN + XSLIDE_X_BAR_LEN) / 1000:.2f}m cut → 2× 8 ft lengths (Metal Supermarkets $134.73/8ft).",
        f"2. MOUNT DEEP — the {fmt_stock(XSLIDE_BAR_W)} bar face runs in the gravity/load direction (Sheet E10 load case: SF≈{XBAR_SF[0]:.1f} deep at W/2 vs "
        f"≈{XBAR_SF[2]:.1f} flat, which fails even statically).",
        "3. LINERS: the X carriage slot holds 2 UHMW pads (View D, one each bar face) + the brass GIB on the film-side edge "
        "(View C, adjusts the clearance); the Z carriage's open U holds 1 UHMW pad (View E). The 4 front X pads and all 4 Z pads take a hole for the lock lever's stud (F5). Cut the pads from 1/8in UHMW "
        f"sheet, the gib from {fmt_in(XSLIDE_GIB_W)} × {fmt_in(XSLIDE_GIB_T)} brass flat; {FP_GIB_SCREW_N}× M6×{FP_GIB_SCREW_L} flat-tip set screws press each gib (F5). The gib drag holds the gravity (Z) axis while the slide levers are set.",
        f"4. MOUNTING: carriage plate → J1 spacer = {len(FP_J1_SCREW_Z)}× M8×{FP_J1_SCREW_L} flat-head from the plate's rail side ({fmt_mm(FP_J1_SCREW_ENGAGE)} of thread in the 6061); Z bar → spacer = 3× M6×12 flat-head from "
        f"the bar face (both flush). The Z carriage's open face slides in the spacer's front-face plane, so the spacer can be wider than the bar. "
        f"X bar: welded to the Z carriage at one end (J2, Sheet F5), free end square-cut.",
    ]


def f5():
    c = D.Corner("TL")
    L, d, H, bt, bw = XSLIDE_CARR_LEN, XSLIDE_X_CARR_D, XSLIDE_X_CARR_H, XSLIDE_BAR_T, XSLIDE_BAR_W
    nf, sy0, slot_w, slot_h = c.hy0 - c.xy0, c.py0 - XSLIDE_UHMW_T - c.xy0, XSLIDE_X_SLOT_W, XSLIDE_X_SLOT_H
    film_wall = c.pz[1] - XSLIDE_X_SLOT_H - c.xcz[0]
    zw, zd, zh, zlock_e = XSLIDE_Z_CARR_W, XSLIDE_Z_CARR_D, XSLIDE_CARR_H, D.ZLOCK_END
    return [
        f"X (SWING) CARRIAGE — 4 OFF · Z (TILT) CARRIAGE — 4 OFF · 304 SS, the bar's DELIVERED section (no squaring) — X: {XSLIDE_X_STOCK_IN[0]} × {XSLIDE_X_STOCK_IN[1]}in square bar, Z: ¾ × 2½in flat bar; saw to length + face the cut ends only · UHMW pads {fmt_mm(XSLIDE_UHMW_T)} + brass gib per F4:",
        f"1. X carriage: {fmt_num(L)} × {fmt_num(d)} × {fmt_mm(H)} block with a {fmt_num(FP_HANGER_W)} × {fmt_mm(d - nf)} deep NOTCH across its back face, full height. "
        f"The hanger plate (F6, {fmt_in(FP_HANGER_T)}) seats in the notch, {fmt_mm(d - nf - FP_HANGER_T)} under the cheeks; the cheeks bear on its edges so a side load at the rod end cannot "
        f"rotate it, and 2× M5 flat-head screws at ±{fmt_mm(FP_HANGER_BOLT_X)} on the centerline clamp it to the notch floor (taps drawn hidden — their axis lies in Views A/B).",
        f"2. Through-slot {fmt_num(slot_w)} × {fmt_mm(slot_h)} (height +0.1/0) for the X way ({fmt_in(bt)} × {fmt_in(bw)} 304 flat) + a UHMW pad on each face + the gib on its "
        f"film-side edge: {fmt_mm(sy0)} from the front face; in Z the wall under the gib is {fmt_mm(film_wall)}, tapped {FP_GIB_SCREW_N}× M6 THRU at ±{fmt_mm(FP_GIB_SCREW_X)} on the slot's centerline for the gib set screws (M6×{FP_GIB_SCREW_L} flat tip, F4). Set the drag, then Loctite 243. "
        f"WIDTH: the pads come {fmt_mm(XSLIDE_UHMW_T)} ±0.3mm thick, so {fmt_mm(slot_w)} is only the nominal. Measure this carriage's bar and both its pads, mill the slot to their sum plus {XSLIDE_X_SLOT_PLAY[0]:.2f} to {XSLIDE_X_SLOT_PLAY[1]:.2f}mm, and keep the pads with it.",
        f"3. Z carriage: {fmt_num(zw + FP_ZKEEP_CLR + FP_ZKEEP_LIP_T)} × {fmt_num(zd)} × {fmt_mm(zh)}, a C (T-slot) wrapping the edge-on Z way: "
        f"{fmt_mm(FP_ZKEEP_LIP_T)} lips reach {fmt_mm(FP_ZKEEP_LIP_W)} behind its edges with {fmt_mm(FP_ZKEEP_CLR)} running clearance off its back — the pad carries the "
        f"load, the lips only catch the bar if the carriage tries to lift off, so they never drag (the lock lever pulls the bar onto them). The plain J1 spacer ({fmt_in(FP_J1_SPACER_W)} bar, F4 View F) runs between the lips. The lock stud sits {FP_ZLOCK_OFFSET}mm off the bar centerline, clear of the bar screws. Slide it on from the bar's free end.",
        f"4. J2 — the X way is WELDED to the Z carriage: the bar end butts the carriage's inboard face square, {J2_FILLET}mm TIG fillet all round "
        "(308L filler). Weld first, then finish the Z-way slot and check the bar square to it (±0.2mm over its length). "
        f"No bolts: the carriage is too narrow to take any, and a lap tongue would block the X carriage's rest position. Weld stress {XBAR_SF[3]:.0f} MPa at the full-length lever (safety factor {XBAR_SF[4]:.1f}, {XBAR_SF[5]:.1f} at 2× dynamic).",
        f"5. LOCKS: M6 tapped through the X carriage FRONT wall onto the X way (on CL, centered on the bar — Views A/B), and through the Z carriage INBOARD wall "
        f"onto the Z way ({fmt_mm(FP_ZLOCK_Y)} from its front face, {fmt_mm(zlock_e)} from the lever-side end face — Views C/D) — tapped on EVERY carriage (identical parts), but only BL X, BL Z and BR Z take an M6 clamping lever (locks C2). Cut each lever's 16mm stud to {fmt_mm(FP_LOCK_STUD_L)}: it passes the {fmt_dia(FP_LOCK_PAD_HOLE_D)} hole in the pad (F4) and grips the bar with the hub still {fmt_mm(FP_LOCK_STUD_L - FP_ZLOCK_REACH)} (Z) or {fmt_mm(FP_LOCK_STUD_L - FP_XLOCK_REACH)} (X) off the carriage. Set the pose, then lock; the gibs only drag.",
        "6. Break all edges 0.5mm. General tolerance ±0.2mm on machined features; the outside faces are the bar as rolled (304 bar tolerance), not toleranced here; the Z carriage's slot width +0.1/−0mm. Corner = TL shown; the other three are identical (mirror the notch side for R corners).",
    ]


def f6():
    c = D.Corner("TL")
    T, Wd, Hh, bx, bore_d, csk_d = FP_HANGER_T, FP_HANGER_W, D.HANGER_PAST + c.xcz[1] - c.jz, FP_HANGER_BOLT_X, D.HANGER_BORE, D.HANGER_CSK
    front = c.hy0 - c.jy                                  # ball to the hanger's front face
    closer, further = front - D.JAM_T - FP_ROD_END_THREAD_START, FP_ROD_END_CTR_LEN - (front + T + D.JAM_T)
    return [
        f"HANGER PLATE — 4 OFF · 304 SS plate {fmt_stock(T)} · laser/waterjet cut, then drill + ream:",
        f"1. {fmt_num(Wd)} × {fmt_num(Hh)} × {fmt_in(T)}. The {fmt_dia(bore_d)} clearance hole sits on the rod-end axis, {FP_UJ_INSET}mm in from the frame corner in the "
        f"assembly; the shank passes through and a ½-20 jam nut each side clamps the plate — slide the shank to set the corner's depth "
        f"({fmt_mm(closer)} closer to {fmt_mm(further)} further), then torque both nuts with Loctite 243.",
        f"2. The carriage end seats in the X carriage's notch (F5) — its edges bear on the notch cheeks — and 2× M5 flat-head screws at ±{fmt_mm(bx)} on the "
        f"centerline pull it down; countersinks on the BACK face, heads flush (the plate's back face sits {fmt_mm(XSLIDE_X_NOTCH_D - T)} under the cheeks). "
        f"Countersink rim {fmt_mm(Wd / 2 - bx - csk_d / 2)} from the plate edge.",
        "3. No twist lock: the rod end's ball turns on its bolt; the 3 rail brakes + 3 slide levers fix the whole plane (Sheet F1).",
        "4. Break edges 0.5mm; general tolerance ±0.2mm; bore position ±0.1mm to the countersink pair.",
    ]


def f7():
    leg, L, t, sp, edge = CORNER_PLATE_LEG, CORNER_PLATE_CUT, CORNER_PLATE_T, CORNER_PLATE_HOLE_SP, CORNER_PLATE_HOLE_EDGE
    b2 = CORNER_PLATE_HOLE_P0 + sp
    return [
        "304 SS CORNER GUSSET — 4 OFF (L/R mirror pair: BL/TL handed opposite BR/TR):",
        "LASER/WATERJET CUT from ¼in 304 plate — ONE flat L-profile, NO forming/bend. Deburr edges + holes; "
        "J5 M6→Ø6.5 close fit; clevis screws M6→Ø6.6, line-drilled with the frame leg (countersunk in the leg's image face).",
        f"1. FLAT L-GUSSET: two {fmt_mm(leg)} arms, {fmt_mm(L)} overall, {fmt_stock(t)} thick — lies FLAT on the "
        "film-frame back, both arms coplanar in the frame plane; the clevis U screws to it (Sheet F12).",
        "2. STAINLESS + NOT expendable (the 6061 perimeter angle stays the expendable part): the corner joint funnels the "
        "whole corner load into a few bolts, so the gusset carries it in steel; 304 suits the cyanotype splash zone.",
        f"3. FRAME bolts — J5: 2× M6 into EACH 6061 frame member (×2 members) at {sp}mm spacing, {fmt_mm(edge)} from the gusset's outer edge (on the frame's "
        f"in-plane leg), {fmt_mm(L - b2)} end distance. ROD END — the clevis U sits {FP_UJ_INSET}mm in from the corner both ways, centered on the two clevis screws (Sheets E6, F12). "
        "Hole coordinates in View A.",
        "4. The corner is CARRIED BY the X-slide THROUGH the rod end — the gusset carries only the clevis U "
        "(Sheet E6 shows the square-on connection).",
    ]


def f9():
    pw, pt, proj, st, gh = FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PLATE_T, FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T, FP_CORNER_SEAT_GUSSET_H
    sw, ush, bph, exh = FP_SADDLE_W, FP_JOINT_TOP_H, gh + st + FP_JOINT_TOP_H, FP_SADDLE_EXT_H
    return [
        "WALL-SEAT SADDLE (ICP-11) — 4 OFF (TR-near + TR-far right seats, View B holes; BL-near + TL-near left drop-in seats, View D):",
        "GENERAL TOL: linear ±1.0mm; hole position ±0.5mm; welds per AWS D1.1, 5mm fillet all round UNO.",
        f"1. A36 MILD STEEL, cut: back-plate {fmt_num(pw)}×{fmt_num(bph)}mm × {fmt_in(pt)} · exterior plate {fmt_num(pw)}×{fmt_num(exh)}mm × {fmt_in(pt)} · seat {sw}×{proj}mm × {fmt_in(st)} · "
        f"upstand {sw}×{ush}mm × {fmt_in(pt)} · gusset {proj}×{gh}mm × {fmt_in(pt)} (right triangle) · LEFT seats: seat and upstand {fmt_num(sw + FP_SADDLE_LEDGE)}mm wide, the extra {fmt_mm(FP_SADDLE_LEDGE)} on the cargo-door side, + side plate {FP_LIFT_NEAR_LEG_L}×{fmt_mm(ush)} × {fmt_in(FP_LIFT_NEAR_LEG_T)}.",
        f"2. Weld seat, upstand and gusset to the back-plate (owner); LEFT seats: weld the side plate to the seat's ledge and up to the upstand, on its outer side only (the inner face stays flush for the rail web), leaving out {FP_SIDE_WELD_GAP}mm under the thumb screw's knob (View D). Drill the 4× Ø13.5 through the back-plate and the exterior plate "
        "TOGETHER (clamped) so the pattern matches; zinc-rich prime after welding.",
        f"3. Installed with 4× M{FP_CORNER_SEAT_BOLT_D}×75 + crush sleeves through the wall, heads outside on the exterior plate (Sheet E7), plate tops level. The two LEFT saddles sit behind the folded cargo door: 4× M12×70 countersunk (91263A945) each, Ø24 × 90° countersinks in the exterior plate, heads flush. The plates and bolts stop {fmt_mm(FP_JOINT_TOP_H)} above the seat, so the three TOP saddles pass under the container's top side rail (Sheet E8 — measure it first). "
        "RIGHT seats: the rail sits on the seat, end against the upstand, and 2× M8×12 A4 flat-head screw it DOWN into the seat's tapped holes. "
        f"LEFT seats (View D): no tapped holes — 2× {fmt_dia(FP_LIFT_PIN_D)}×{FP_LIFT_NEAR_PIN_L} dowels pressed up through the seat locate the removable, and the "
        "M6 thumb screw (96016A501) through the welded side plate into the tapped rail web holds it down — no tools.",
    ]


def f10():
    gus_t = FP_CORNER_SEAT_PLATE_T
    fl_t, ext_t, hw, c0, LL = FP_RAIL_END_FLANGE_T, FP_FAR_EXT_T, FP_LIFT_L_W, -FP_LIFT_L_YD[0], FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0]
    return [
        "LEFT-RAIL LIFT-OUT HARDWARE + FAR-LEFT FIXING — per left rail (BL + TL = 2 sets) · 304 / A36 as noted:",
        f"1. L BRACKET (304/304L angle 2×2×¼in, McMaster 8993K69, {LL}mm; horizontal leg trimmed to {fmt_mm(hw)}, just short of the rail lip, vertical leg trimmed to {fmt_mm(FP_LIFT_L_UP)} so it passes 16mm under the transport-swung bay-wall beam; holes located from the vertical leg's INNER face): screwed under the STUB — 2× M6×{FP_BRIDGE_SCREW_L} flat-head "
        f"DOWN from inside the stub (countersunk flush on the roller track, F2) into M6 taps through the leg (tips {fmt_mm(FP_BRIDGE_SCREW_TAIL)} below it), Loctite 243. Its horizontal leg laps "
        f"{c0}mm under the REMOVABLE and carries its end; its vertical leg stands against the web's cargo-door face.",
        f"2. NO FAR DOWEL: the L carries the far end and the thumb screw (note 3) secures it. The section is located at its NEAR end by 2× dowels (McMaster 91595A558, "
        f"{fmt_dia(FP_LIFT_PIN_D)} +0.006/+0.015 × {FP_LIFT_NEAR_PIN_L}, 18-8) pressed through the saddle seat (F9 View D) into {fmt_dia(FP_LIFT_PIN_D + 0.2)} holes in the removable's bottom flange (F2 Detail N).",
        f"3. THUMB SCREW (McMaster 96016A501): plastic knob {fmt_dia(FP_LIFT_THUMB_HEAD_D)} × {fmt_mm(FP_LIFT_THUMB_HEAD_H)}, M6 × {FP_LIFT_THUMB_L} — up through the bottom leg's Ø6.6 (View A; you can see the rail's tapped hole "
        f"line up before you start it) into an M6×1 tap in the removable's {fmt_mm(FP_RAIL_WALL_T)} bottom flange (F2 Detail F); its tip stops {fmt_mm(FP_RAIL_WALL_T - (FP_LIFT_THUMB_L - FP_LIFT_L_T))} under the roller "
        "track. It is the only far fixing. The near end uses the same screw through the seat's side plate (F9 View D). Hand-tight — no tools.",
        f"4. FAR FLANGE (A36, {fmt_in(fl_t)}, 2 OFF) + EXTERIOR PLATE (A36, {fmt_in(ext_t)}, 2 OFF): same outline + 4× M12 pattern: Ø13.5 in the flange, tapped M12×1.75 THRU in the exterior plate (tap drill Ø10.2; drill the pair clamped at Ø10.2, then open the flange). M12×55 from inside, {FP_FAR_BOLT_TORQUE} N·m, no nuts. TL and BL are identical; the top edges stop {fmt_mm(FP_JOINT_TOP_H)} above the rail's bottom face, under the container's top side rail (E8).",
        f"5. STUB SEAT (A36, {FP_STUB_SEAT_L}×{FP_STUB_SEAT_W}mm × {fmt_in(FP_CORNER_SEAT_T)}) + GUSSET ({FP_STUB_SEAT_L}×{fmt_num(FP_STUB_GUSSET_H)}mm × {fmt_in(gus_t)} triangle), welded square to the flange: 5mm fillet under the seat, at its two ends and down both sides of the gusset — none on the seat's top face, where the rail sits. "
        f"The stub's end is screwed down with 2× M8×12 flat-head (as every seated rail end). AWS D1.1; zinc-rich prime. L bracket: 304, break edges, no finish.",
    ]


def f11():
    W, H = FP_BR_PLATE_W, FP_RAIL_ZC_BOT + FP_RAIL_WEB / 2 + 5 - RWK_ARM_TOP + FP_BR_PLATE_ARM_DROP
    seat_t, cleat_d = FP_BR_BEAM_SEAT_T, D.BR_SEAT_D
    cw = RWK_X_R + RWK_UPSTAND_T - (RAIL_X_R + FP_CORNER_SEAT_PLATE_W / 2 - W)
    rseat = (0, 0, FP_BR_SEAT_W, FP_BR_RAIL_SEAT_T, D.BR_SEAT_D)
    return [
        "BR COMBINED CORNER PLATE — 2 OFF (near + far wall, X = RAIL_X_R) · A36 · shared by the BR film rail and the walkway right beam:",
        f"1. PLATE {fmt_num(W)}×{fmt_num(H)}mm × {fmt_in(WALKWAY_WIDE_BRACKET_T)} + EXTERIOR PLATE (same outline + holes) — 4× Ø13.5 for M12 through the wall, drilled TOGETHER.",
        f"2. Welded to the plate's inboard face ({FP_BR_SEAT_FILLET}mm fillet under each seat and up its open ends, the full height of the upstand; none on top; under the walkway beam's seat it stops for {FP_BR_SEAT_WELD_GAP}mm above the lower bolt's washer — WW9): walkway beam SEAT + UPSTAND as ONE L cleat {cleat_d}mm deep — seat {fmt_num(cw)}mm × {fmt_in(seat_t)}, "
        f"upstand {fmt_in(RWK_UPSTAND_T)} × {fmt_mm(FP_BR_CLEAT_UP_H)} standing on the seat, bottoms aligned; weld it with the seat top one beam depth — {fmt_stock(RWK_AH)} — under the walkway arm top "
        f"(the beam sits on the seat; 1× M6×{RWK_LOCK_SIDE_L} hex from outboard, through {fmt_dia(RWK_LOCK_CLR_D)} in the upstand into an M6 rivet nut in its side wall, locks it — hole on the beam's mid-depth, {fmt_dia(RWK_LOCK_SPOT_D)} × {fmt_mm(RWK_LOCK_SPOT_DEPTH)} spot-face on the beam side for the nut's flange), BR RAIL SEAT {rseat[2]}×{rseat[4]}×{rseat[3]}mm, 2× M8 tapped through on the rail's centerline, {FP_BR_SEAT_DX[0]}mm from the seat's inboard edge (View B); the carriage plate passes that edge, so don't set the seat further in.",
        "3. The BR rail has NO end flange: its end butts the plate face and 2× M8×12 A4 flat-head screw it DOWN through the bottom flange (countersunk flush, Sheet F2) into the seat.",
        "4. Walkway side of this plate: walkway Sheet 3 (WF3 bolts · WW9 welds). Zinc-rich prime after welding.",
    ]


def f12():
    t, L, hb, hole, LH, ER = FP_CLEVIS_T, FP_CLEVIS_LEN, FP_CLEVIS_BOLT_H, D.CLEVIS_BORE, FP_CLEVIS_LEG_H, FP_CLEVIS_END_R
    gap = FP_CLEVIS_W - 2 * t
    return [
        f"CORNER CLEVIS U — 4 OFF (one per corner) · 304/304L square tube {fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T)} (McMaster 89825K87):",
        f"1. Cut four {L}mm rings from the 1 ft tube; saw one wall off each (the WELD-SEAM wall) → a U: base {fmt_mm(t)}, inside {fmt_mm(gap)}; cut the legs down to {fmt_mm(LH)} from the base underside.",
        f"2. Drill {fmt_dia(hole)} through both legs in one pass, {fmt_mm(hb)} above the base underside, centered on the {L}mm length. Then radius each leg end R{ER} about the hole "
        f"(pin in the hole, sand round it) and blend the sides tangent — the leg tips clear the X-carriage hanger over the whole tilt × swing range. Drill 2× Ø6.6 in the base at ±{FP_CLEVIS_SCREW_X}mm on its centerline.",
        "3. Assembly: base on the corner gusset's back (Sheet F7), 2× M6×25 flat-head from the image side through the frame leg + gusset + base, M6 nyloc inside the U. "
        "Rod end 6960T25 + boot 2435N203 between the legs on a ½-13 × 2½in bolt (the TILT axis) with a 3/16in (4.8mm) spacer each side of the ball (cut from a ½in-long 0.508in-ID spacer), THIN nylon-insert locknut outside (clearance).",
        f"4. The inside gap ({fmt_mm(gap)}) clears the boot ({fmt_mm(FP_ROD_END_BOOT_W)}); the legs turn with the frame, the rod end rides the X carriage (Sheet E6).",
    ]


def lips():
    """The lip schedule on F2 Detail L."""
    near = {"BR": WALKWAY_WIDE_BRACKET_T, "TR": FP_SADDLE_RAIL_END, "BL/TL removable": FP_SADDLE_RAIL_END, "BL/TL stub": LEFT_CUT_YD}
    rows = []
    for (name, start), (y0, y1) in zip(near.items(), (*lip_pieces(False) * 2, *lip_pieces(True))):
        ys = lip_screw_yds(y0, y1)
        rows.append(f" {name}: {fmt_mm(y0 - start)} · {fmt_mm(y1 - y0)} · {len(ys)}× @ {fmt_mm((ys[-1] - ys[0]) / (len(ys) - 1))}")
    return "\n".join([
        f"{fmt_in(FP_LIP_BAR)} sq 6061-T6 bar, outer face on the toe; one lip on the bottom flange, one under the top flange",
        "(dashed: the guide rollers). Each rail: 2 identical lips — start from the rail's near end · length ·",
        f"M3 screws ({FP_LIP_SCREW_END}mm in from each end, ≤{FP_LIP_SCREW_PITCH}mm apart):", *rows,
        "Flange: Ø3.4 thru, 90° csk Ø6.5 on its OUTER face (bottom: underside, top: top face) — heads flush.",
        f"Bar: tap M3×0.5 thru, on the bar's centerline; M3×{FP_LIP_SCREW_L} 18-8 flat-heads, Loctite 222. Left rails: each piece stops {FP_LIP_JOINT_GAP}mm short of the cut.",
        f"MATCH-DRILL AT ASSEMBLY: skate on the rail, guides fitted; clamp each lip against its guide over a {sum(FP_GUIDE_PLAY_SET) / 2:g}mm feeler,",
        f"drill Ø2.5 through flange + bar, open + csk the flange → guide play {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g}mm. Repeat along the travel (move the skate)."])
