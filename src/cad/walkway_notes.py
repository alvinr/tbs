# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_notes.py — the notes block of each walkway, routing-section, support-board and plywood sheet; every number comes from the
constants or the definition. w = walkway sheets, s = section sheets, b = support boards, p = plywood."""
import math

import walkway_def as D
import corridor_at as cp
from tbs_constants import LEFT_WK_CANT_CAP_T, LEFT_WK_CANT_CAP_WELD, LEFT_WK_CANT_FOOT_W_WIDE, LEFT_WK_CANT_POST, LEFT_WK_CANT_POST_T, LEFT_WK_CANT_POST_WIDE
from tbs_constants import FLOOR_PLATE_MEMBER_X, LEFT_SUBPLATE_SCREW_HOLE_D, LEFT_SUBPLATE_SCREW_YDS, LEFT_WK_CANT_RIB_SNIPE, LEFT_WK_CANT_RIB_TIP_H
from tbs_constants import DSW_BOX_D, DSW_BOX_H, WALKWAY_DECK_BEVEL, WALKWAY_REINF_H_TALL, WALKWAY_REINF_T_WIDE, WALKWAY_REINF_Z0, behind_folded_door
from tbs_constants import (PUMP_PIPE_OD, PVC45_SOCKET, RWK_COVER_RUBBER_T, RWK_COVER_SCREW_L, RWK_COVER_SCREW_N, RWK_COVER_T_MAX, RWK_COVER_TAPE, RWK_COVER_TAPE_T, RWK_COVER_X, RWK_HUB_FREE, RWK_HUB_SAND, RWK_HUB_WALL, RWK_PIPE_CREST_YDS, RWK_PIPE_FOOT_YDS, RWK_PIPE_LEAN_YDS, RWK_PIPE_Z0, RWK_PIPE_Z1, RWK_RIBBON_TURN_YDS,
                           CONTAINER_CORR_CREST, CONTAINER_CORR_PITCH, CONTAINER_CORR_VALLEY, CONTAINER_WALL_SHEET_T, CORRIDOR_YD_FAR, CORRIDOR_YD_NEAR, C_WID, EVAP_STOW_X,
                           EVAP_W, EVAP_WEIGHT_KG, FLOOR_BOLT_L, FLOOR_PLATE_T, FLOOR_RELIEF_D, FLOOR_RELIEF_DEPTH, IBC_FOOT_PLATE, IBC_FOOT_TRAY_GAP,
                           IBC_FRONT_FOOT_DX, IBC_WH_BOLT_L, LEFT_WK_CANT_ARM_W, LEFT_WK_CANT_ARM_W_WIDE, LEFT_WK_CANT_ARM_Z0,
                           LEFT_WK_CANT_FOOT_BOLT_DY, LEFT_WK_CANT_FOOT_BOLT_N, LEFT_WK_CANT_LEG_X, LEFT_WK_CANT_LEG_YDS, LEFT_WK_CANT_STD_REACH,
                           LEFT_WK_CANT_WIDE_REACH, M12_CLR_D, NEAR_GRATE_HOLES, PANEL_FLOOR_GAP, PROC_OPEN_AREA, PROC_OPEN_X_L, PROC_OPEN_X_R,
                           PROC_TRAY_GUTTER_W, PROC_TRAY_SLOPE, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_YD_FAR, PROC_TRAY_YD_NEAR, RAIL_OFF_BOT,
                           RWK_AH, RWK_ARM_BOT, RWK_ARM_TOP, RWK_BEARER_W, RWK_BEARER_XS, RWK_CLEAT_WALL_BOLTS, RWK_GRATE_Z,
                           RWK_LOCK_POCKET_D, RWK_LOCK_POCKET_DEPTH, RWK_LOCK_TAIL, RWK_LOCK_YD_CLEAT, RWK_SHELF_T, RWK_X_L, RWK_X_R, RWK_X_UP, SOLAR_N, SOLAR_PANEL_L, SOLAR_STOW_X0, SP2_CLEAR_D, SP2_PILOT_D,
                           SPRAY_BAR_SLIT_W, SPRAY_BAR_SLIT_X, SIDE_ANGLE_LEG, STEEL_ANGLE_T, SWING_LOCK_DEG, WALKWAY_ARM_REACH,
                           WALKWAY_ARM_REACH_WIDE, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, WALKWAY_BRACKET_ARM_W, WALKWAY_BRACKET_ARM_W_WIDE,
                           WALKWAY_BRACKET_ARM_Z0, WALKWAY_BRACKET_BOLT_DX, WALKWAY_BRACKET_BOLT_Z_LO,
                           WALKWAY_BRACKET_BOLT_Z_LO_WIDE, WALKWAY_BRACKET_H, WALKWAY_BRACKET_PLATE_W_WIDE, WALKWAY_BRACKET_SPAN, WALKWAY_BRACKET_XS, WALKWAY_END_SEAT_L, WALKWAY_END_SEAT_W, EVAP_STOW_L, WALKWAY_BRACKET_T,
                           WALKWAY_BRACKET_UPPER_BOLT_Z, WALKWAY_CLIP_RIVNUT_DRILL, WALKWAY_CLIP_SCREW_D, WALKWAY_CLIP_SCREW_L, WALKWAY_FAR_INNER_YD,
                           WALKWAY_GRATE_CLIP_N, WALKWAY_GRATE_T, WALKWAY_GUSSET_REACH, WALKWAY_H, WALKWAY_LEFT_TAB_EAR, WALKWAY_LEFT_TAB_YD_L,
                           WALKWAY_LEFT_TAB_YD_R, WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R, WALKWAY_LEFT_X,
                           WALKWAY_LR_GRATE_L, WALKWAY_NEAR_LIFTOUT_X_R, WALKWAY_NEAR_WIDE_EAR, WALKWAY_NEAR_WIDE_W, WALKWAY_NEAR_WIDE_X_L,
                           WALKWAY_NEAR_WIDE_X_R, WALKWAY_REINF_H, WALKWAY_REINF_PAIR_W, WALKWAY_REINF_T, WALKWAY_REINF_W, WALKWAY_RIGHT_X,
                           WALKWAY_JOINT_CLIP_X, WALKWAY_JOINT_CLIP_YDS_STD, WALKWAY_JOINT_CLIP_YDS_WIDE, WALKWAY_TRANSITION_PLATE_W, WALKWAY_W, WALKWAY_WIDE_BRACKET_H, WALKWAY_WIDE_BRACKET_T, WALKWAY_WW4_STITCHES,
                           WALKWAY_WW4_STITCH_L, WALL_BOLT_HEAD_SHIMS, WALL_SLEEVE_ID, WALL_SLEEVE_L, WALL_SLEEVE_OD, spray_beam_top_z,
                           tray_rim_top_z)
from tbs_drawing import (fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock, fmt_tube)
from walkway_load import arm_sfs, foot_check

SEC4 = (PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W + WALKWAY_ARM_REACH) / 2          # Sheet 4's butt-joint section, midway from the gutter to the deck edge
BRACKETS = 2 * len(D.STATIONS)
SOFFIT_BEAM_MIN = WALKWAY_BRACKET_ARM_Z0 - spray_beam_top_z(0, PROC_TRAY_YD_FAR)
SOFFIT_RIM_MIN = WALKWAY_BRACKET_ARM_Z0 - tray_rim_top_z(0, PROC_TRAY_YD_FAR)
RWK_TUBE = fmt_tube(RWK_BEARER_W, RWK_AH, WALKWAY_BRACKET_ARM_T, mm=False)
WW4_NOTE = (f"Centered on the bolt valley, the {fmt_mm(WALKWAY_REINF_W)} plate ({fmt_mm(CONTAINER_CORR_PITCH)} pitch +"
             f" {fmt_mm(CONTAINER_CORR_CREST)} crest) spans both neighboring outer crest flats in full; stitch-weld it to each"
             f" (WW4, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)}, top + bottom edge). Where two neighboring brackets"
             f" land one pitch apart, cut their plates as one. CONFIRM THE PROFILE ON THE REAL WALL.")
CLIP_NOTE = (f"Clips (WF5): Type M saddle clip, 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} into an"
              f" M{WALKWAY_CLIP_SCREW_D} rivet nut (Ø{WALKWAY_CLIP_RIVNUT_DRILL} drill) in the arm top wall.")
M12_BOLT_L = IBC_WH_BOLT_L
ARM_TUBE = fmt_tube(WALKWAY_BRACKET_ARM_W, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)
LEG_WORST_YD = max(LEFT_WK_CANT_LEG_YDS)
SOFFIT_BEAM_LEG = LEFT_WK_CANT_ARM_Z0 - spray_beam_top_z(0, LEG_WORST_YD)
SOFFIT_RIM_LEG = LEFT_WK_CANT_ARM_Z0 - tray_rim_top_z(0, LEG_WORST_YD)
LEG_TUBE_WIDE = fmt_tube(LEFT_WK_CANT_ARM_W_WIDE, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)
ARM_SF = arm_sfs()
POST_T = fmt_in(LEFT_WK_CANT_POST_T)
POST, POST_WIDE = (f"{fmt_in(w)[:-2]}×{fmt_in(LEFT_WK_CANT_POST)[:-2]}×{POST_T}" for w in (LEFT_WK_CANT_POST, LEFT_WK_CANT_POST_WIDE))
CAP = fmt_in(LEFT_WK_CANT_CAP_T)
LEG_TUBE = fmt_tube(LEFT_WK_CANT_ARM_W, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)
RIBBON_PITCH = round((cp.RIBBON_LANE_X[0] - cp.RIBBON_LANE_X[-1]) / (len(cp.RIBBON_LANE_X) - 1))
DECK_ZB = WALKWAY_H - WALKWAY_GRATE_T


def crown(yd):
    """Top of the four pipes on the pinhole-wall side of the near arm, at a cut `yd`: level, but for the fall between two support bars."""
    lo, hi = RWK_PIPE_LEAN_YDS
    part = min(1, max(0, (yd - lo) / (hi - lo)))
    return cp.RIBBON_Z + part * (RWK_PIPE_Z0 - cp.RIBBON_Z) + PUMP_PIPE_OD / 2


BEAM_TUBE = fmt_tube(RWK_BEARER_W, RWK_AH, WALKWAY_BRACKET_ARM_T, mm=False)
BEAM_XS = list(RWK_BEARER_XS)
BEAM_W = RWK_BEARER_W
CHAN_X0 = BEAM_XS[0] + BEAM_W
CHAN_X1 = BEAM_XS[1]
FOOT_CX = cp.FRONT_X + cp.S / 2 + IBC_FRONT_FOOT_DX
FOOT_X0, FOOT_X1 = FOOT_CX - IBC_FOOT_PLATE / 2, FOOT_CX + IBC_FOOT_PLATE / 2
ARM_X0, ARM_X1, ARM_ZB, ARM_ZT = WALKWAY_RIGHT_X, RWK_X_UP, RWK_ARM_BOT, RWK_ARM_TOP
FRAME_Z0 = cp.FRAME_BASE_Z
SUB_ZT = FLOOR_PLATE_T
UP_X0, UP_X1 = cp.FRONT_X, cp.FRONT_X + cp.S
BOARDS = cp.support_board_specs()
BOARD = {b["side"]: b for b in BOARDS}
CLIPS = sum(len(b["clips"] + b["extra_clips"] + b["run_clips"] + b["valve_clips"]) for b in BOARDS)
X0, X1 = cp.SB_X0, cp.SB_X1
LT, LL, LH = STEEL_ANGLE_T, SIDE_ANGLE_LEG, cp.SB_BRK_H
BLOCKS = sum(cp.sb_block_screw(c) is not None for b in BOARDS for c in b["extra_clips"] + b["valve_clips"])
CUT_MARGIN = 6


def w1():
    return [
        "CONSTRUCTION NOTES:",
        f"1. 4 sections, {fmt_mm(WALKWAY_W)} standard, butt-jointed at the corners. Left: ONE piece (punch-out + notch integral). Near: 3 panels —"
        f" door-end lift-out band (X{D.X_END}–{WALKWAY_NEAR_LIFTOUT_X_R}), widened, standard. Far: one run, one GRP seam. Right: 3 sections. Sheet 9.",
        f"2. Near walkway WIDENED to {fmt_mm(WALKWAY_NEAR_WIDE_W)} at X={WALKWAY_NEAR_WIDE_X_L}–{WALKWAY_NEAR_WIDE_X_R} (EP + battery bank): its own panel on {len(D.WIDE)} widened brackets.",
        f"3. Near/far: wall-cantilevered brackets ({fmt_in(WALKWAY_BRACKET_T)} plate) at X{' · '.join(map(str, WALKWAY_BRACKET_XS))}, each on a wall flat (confirm on the container);"
        f" the near door-end band lifts out with the left walkway for the panel swing.",
        f"4. Right: CANTILEVER RECTANGLE — closed {RWK_TUBE} tube frame on 2 arms off the IBC uprights + combined corner plates.",
        f"5. Left: LIFT-OUT GRATE on 5 FIXED FLOOR-LEG CANTILEVER brackets bolted to the floor (X{LEFT_WK_CANT_LEG_X}, outside tray),"
        f" arms reach the grate inner edge (X={D.X_END}); 3 extend to X{LEFT_WK_CANT_WIDE_REACH} on the drum-exit punch-out. See sheets 4/5.",
        f"6. ZERO tray contact — all supports outside or above tray. Open area: {PROC_OPEN_AREA:.1f} m².",
        f"7. {BRACKETS} wall brackets (near + far): {BRACKETS - len(D.WIDE)} standard + {len(D.WIDE)} widened.",
        f"8. SPRAY BAR SLIT: {fmt_mm(SPRAY_BAR_SLIT_W)} slot at X={fmt_num((PROC_OPEN_X_L + PROC_OPEN_X_R) // 2)} in near + far grating, inner edge to the tray lip.",
        f"9. TRANSPORT STOW: evap cooler on the near walkway (X={EVAP_STOW_X}–{fmt_mm(EVAP_STOW_X + EVAP_STOW_L)}, ~{EVAP_WEIGHT_KG} kg) on a ply base plate,"
        f" 2× ratchet straps to the bracket arms; {SOLAR_N}× solar panels on edge at X={SOLAR_STOW_X0}–{fmt_mm(SOLAR_STOW_X0 + SOLAR_PANEL_L)} against the rest rails.",
        f"10. WIDENED BRACKETS ({len(D.WIDE)}): {fmt_in(WALKWAY_WIDE_BRACKET_T)} plate, {fmt_mm(WALKWAY_WIDE_BRACKET_H)} leg, 4× M12, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm. Sheet 6; plates Sheet 10.",
        f"11. DECK: top Z={fmt_mm(WALKWAY_H)}; {fmt_mm(WALKWAY_GRATE_T)} grate on the Z={WALKWAY_H - WALKWAY_GRATE_T} arm tops; arm soffit Z{fmt_num(WALKWAY_BRACKET_ARM_Z0)} clears the tray rim by"
        f" >={fmt_mm(SOFFIT_RIM_MIN)} and the spray beam by >={fmt_mm(SOFFIT_BEAM_MIN)}; the film-plane bottom edge clears the deck by {fmt_mm(RAIL_OFF_BOT - WALKWAY_H)}.",
        f"12. TRANSPORT: lift out the left walkway + near door-end band before the panel + drum swing ~{SWING_LOCK_DEG}° (Sheet 4). The floor-leg"
        f" brackets stay bolted: the panel bottom rides Z{PANEL_FLOOR_GAP} and the cage passes OVER the Z{WALKWAY_H - WALKWAY_GRATE_T} bracket tops.",
        f"13. DECK END SEATS (×4): {ARM_TUBE} tube, {fmt_mm(WALKWAY_END_SEAT_L)} long in Yd, under each end of the near and far decks —"
        f" welded (WW11) to the end floor legs' arm tips and to the side of the right inner long beam.",
    ]


def w2():
    return [
        "CONSTRUCTION NOTES:",
        f"1. Grating: {fmt_mm(WALKWAY_GRATE_T)} molded GRP (fiberglass), vinyl-ester resin, grit top. Corrosion-proof in the wet chemistry zone.",
        f"2. Cantilever brackets: {fmt_in(WALKWAY_BRACKET_T)} plate (vert leg + gusset) + {ARM_TUBE} tube arm, bolted to the wall's inner flats (stations on Sheet 1).",
        f"3. Wall is ONE {fmt_mm(CONTAINER_WALL_SHEET_T)} corrugated sheet. Path: head \u2192 flat washer \u2192 reinf plate \u2192 crush sleeve ({fmt_stock(WALL_SLEEVE_OD)} OD/"
        f"{fmt_dia(WALL_SLEEVE_ID)} × \u2248{fmt_mm(round(WALL_SLEEVE_L))}, cut to measured depth) \u2192 wall sheet \u2192 bracket \u2192 flat washer \u2192 split lock \u2192 nut."
        f" M12×{M12_BOLT_L} Gr 8.8; {WALL_BOLT_HEAD_SHIMS} shim washers under the head; 1 more if the corrugation is shallower."
        f" The brackets behind the folded cargo doors (X{", X".join(str(x) for x in WALKWAY_BRACKET_XS if behind_folded_door(x))}, both walls): M12×70 countersunk (91263A945) flush outside, no head washers.",
        f"4. Reinforcing plate = the bolt-head bearing; 8in flat bar, its bottom edge {fmt_mm(WALKWAY_REINF_Z0)} above the floor line, clear of the container's bottom rail. {WW4_NOTE}",
        f"5. Gusset reach stops before tray rim at {fmt_mm(PROC_TRAY_YD_NEAR)}.",
        "6. NO legs, NO beam — entire tray floor clear for film loading. Zero tray contact.",
        f"7. {CLIP_NOTE}",
        "8. Right walkway: CANTILEVER RECTANGLE off the IBC frame + combined corner plates. See Sheet 3.",
        "9. Left walkway: LIFT-OUT GRATE on 5 fixed floor-leg cantilever brackets. See Sheets 4/5.",
        "10. Drilled plate face + bolt pattern: Sheet 10.",
        "11. Finish: powder coat, flat black, after welding + drilling (one batch with the IBC frame; mask threads + rivet-nut holes). Exterior plates + floor sub-plates: Clean Metal Primer + flat-black enamel.",
        "12. Seal every exterior wall-bolt hole + head with polyurethane sealant.",
    ]


def w3():
    return [
        "RIGHT WALKWAY — CANTILEVER FRAME:",
        f"1. {RWK_TUBE} tube frame: an inner long beam (X={RWK_X_L}, Yd {fmt_num(D.CLEAT_T)}–{fmt_num(C_WID - D.CLEAT_T)}, butting the {fmt_in(D.CLEAT_T)} cleat plates; cranked round the rod slot as 5 pieces mitered + welded, WW10 — DETAIL G),"
        f" an outer long beam in 2 runs (X={RWK_X_R}, from the {fmt_in(D.PLATE_T)} combined plates to the arms) + 2 end beams. Where the far deck's end seat lies on a bend, grind its WW10 weld flush.",
        f"2. The outer beam is OMITTED over the IBC-corridor bay (~{fmt_mm(round(D.OUTER[1][0] - D.OUTER[0][1]))} between the arms) so the ribbon pipes cross clear.",
        f"3. Picked up at mid-span by 2 arms cantilevering off the IBC corridor uprights (Yd {CORRIDOR_YD_NEAR}–{CORRIDOR_YD_FAR}); half-lapped where the long beams cross them.",
        "4. LEFT corners on wall cleats; RIGHT corners on combined corner plates SHARED with the bottom film rail (BR).",
        f"5. Deck {fmt_mm(WALKWAY_H)}; {fmt_mm(WALKWAY_GRATE_T)} grate in 3 sections (split at the arm centers; center section bridges the open bay).",
        "6. ZERO floor contact, ZERO roof penetrations.",
    ]


def w4d():
    return [
        f"FLOOR-LEG CANTILEVER BRACKET (Detail D; x{len(LEFT_WK_CANT_LEG_YDS)}, at Yd {'/'.join(str(y) for y in LEFT_WK_CANT_LEG_YDS)}):",
        f"1. Bolted to the floor outside the tray (X<{PROC_TRAY_X_L}) — ZERO tray contact, ZERO wall fixings.",
        f"2. {POST} steel SHS post ({POST_WIDE} under the 3 punch-out arms, as wide as the arm), {fmt_mm(D.GZ - D.FOOT_TOP)} (foot top Z{fmt_num(D.FOOT_TOP)} to grate bottom Z{D.GZ}) + {LEFT_WK_CANT_FOOT_BOLT_N}x M12×{FLOOR_BOLT_L} per foot into the floor-anchor SUB-PLATE's tapped holes (WF4b), each over a {fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply before the plate is laid. A {CAP} plate is let into the post's open top (WW13), a {fmt_num(D.RIB_L)} × {fmt_mm(D.RIB_H)} rib braces the foot to the post (WW12). Foot plates, top plates and rib: Sheet 10.",
        f"3. Arm top Z{fmt_num(D.GZ)} ({LEG_TUBE}, {fmt_in(WALKWAY_BRACKET_ARM_H)} deep) carries the grate inner edge (X{fmt_num(LEFT_WK_CANT_STD_REACH)}); the 3 punch-out brackets EXTEND to X{fmt_num(LEFT_WK_CANT_WIDE_REACH)} on a {LEG_TUBE_WIDE} arm (IBC/OSHA SF {ARM_SF['leg_wide']:.2f}): Sheet 5.",
        f"4. The arm soffit (Z{fmt_num(D.AZ)}) clears the traveling spray beam by >={fmt_mm(SOFFIT_BEAM_LEG)} and the tray rim by >={fmt_mm(SOFFIT_RIM_LEG)}"
        f" — worst at the Yd{LEG_WORST_YD} bracket, where the 1:{round(1 / PROC_TRAY_SLOPE)} pan floor is highest (drawn).",
        "5. The grate lifts out for transport; the brackets stay bolted (permanent).",
        f"6. The plate is held by one floor cross-member, ASSUMED at X{FLOOR_PLATE_MEMBER_X} (WF4a; §5.2). Find the real one first, then set the plate and drill it: a member further than X{math.floor(foot_check()['far'])} from the door end no longer holds.",
    ]


def w4b():
    return [
        "BUTT JOINT AND PANEL CLEARANCE (Detail B):",
        "1. NO wall brackets — panel occupies end wall. No kerb.",
        f"2. Panel + drum swing {SWING_LOCK_DEG}° about the pivot; the cage sweeps ~{fmt_mm(1000 - D.X_END)} past the X={D.X_END} butt joint (rides Z{PANEL_FLOOR_GAP}, clears the Z{fmt_num(RWK_GRATE_Z)} brackets).",
        "3. The grate lifts out before the swing; the floor brackets stay bolted (permanent).",
        f"4. Section at Yd{fmt_num(SEC4)} (inboard of the near-rim gutter). Near-deck hold-down clips (WF5): Sheet 2 note 7.",
    ]


def w5():
    return [
        "FLOOR-LEG CANTILEVER SUPPORT:",
        f"1. {len(LEFT_WK_CANT_LEG_YDS)} brackets bolted to the floor plate (leg X{LEFT_WK_CANT_LEG_X}) - zero tray/wall contact.",
        f"2. foot plate + {POST} post, its top closed with a {CAP} plate, + 2×1×0.120in arm (top Z{WALKWAY_H - WALKWAY_GRATE_T}) to grate edge X{fmt_num(LEFT_WK_CANT_STD_REACH)}.",
        f"3. 3 punch-out brackets EXTEND to X{fmt_num(LEFT_WK_CANT_WIDE_REACH)} on {LEG_TUBE_WIDE} arms and {POST_WIDE} posts (IBC/OSHA SF {ARM_SF['leg_wide']:.2f}).",
        f"4. arms clear the traveling spray beam by >={fmt_mm(SOFFIT_BEAM_LEG)} and the tray rim by >={fmt_mm(SOFFIT_RIM_LEG)}; zero tray contact.",
        f"5. DRUM-EXIT PUNCH-OUT: deck deepened to {fmt_mm(WALKWAY_LEFT_WIDE_W)} over Yd{fmt_num(WALKWAY_LEFT_TAB_YD_L)}–{fmt_num(WALKWAY_LEFT_TAB_YD_R)} — landing at the"
        f" light-lock exit, on the 3 extended (X{fmt_num(LEFT_WK_CANT_WIDE_REACH)}) brackets; the tab runs {fmt_stock(WALKWAY_LEFT_TAB_EAR)} past the end arms' centerlines (Yd{WALKWAY_LEFT_WIDE_YD_L} / {WALKWAY_LEFT_WIDE_YD_R}), covering them.",
        "6. grate + punch-out lift out together before panel transport; brackets stay floor-bolted."
        " No kerb. Bracket section on Sheet 4.",
        f"7. FLOOR PLATE SCREWS (WF4a): {len(LEFT_SUBPLATE_SCREW_YDS)} × {fmt_dia(LEFT_SUBPLATE_SCREW_HOLE_D)} on one line at X{FLOOR_PLATE_MEMBER_X}, at Yd " + ", ".join(str(y) for y in LEFT_SUBPLATE_SCREW_YDS)
        + ". The line follows an ASSUMED cross-member: drill it after the real one is found. The plate's shop drawing is Sheet 11.",
    ]


def w6():
    return [
        "WIDENED BRACKET NOTES:",
        f"1. {fmt_in(WALKWAY_WIDE_BRACKET_T)} plate (vs {fmt_in(WALKWAY_BRACKET_T)} standard).",
        f"2. {fmt_mm(WALKWAY_WIDE_BRACKET_H)} vertical leg (standard: {fmt_mm(WALKWAY_BRACKET_H)}).",
        f"3. {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm reach to the grate inner edge.",
        f"4. Gusset same {fmt_mm(WALKWAY_GUSSET_REACH)} reach (tray rim limit).",
        f"5. 4× M12×{M12_BOLT_L} rectangular pattern (2+2) vs 3× triangular on standard bracket; same stack as Sheet 2, but only the flat washer under the head: the thicker plate takes up the shims.",
        f"6. {fmt_mm(WALKWAY_REINF_W)} × {fmt_in(WALKWAY_REINF_H)} × {fmt_in(WALKWAY_REINF_T_WIDE)} reinforcing plate, stitch-welded to 2 outer crests (WW4) — Sheet 2 note 4. X{WALKWAY_NEAR_WIDE_X_L}'s is {fmt_in(WALKWAY_REINF_T)}, {fmt_in(WALKWAY_REINF_H_TALL)} high, shared with X{WALKWAY_BRACKET_XS[0]} (Sheet 10).",
        f"7. {len(D.WIDE)} brackets across the widened section, each on a wall flat; the 2 end ones carry the transition plate (Sheet 7).",
        "8. All other near/far brackets are standard (Sheet 2). Plate face: Sheet 10.",
        "9. Hold-down clips (WF5) into rivet nuts in the arm top wall — Sheet 2 note 7.",
    ]


def w7():
    return [
        "NOTES:",
        f"1. TRANSITION BRACKET: WIDENED BRACKET, 3×1 TUBE ARM, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} REACH, ARM SET DOWN {fmt_in(D.TPT)}",
        f"2. BEARING PLATE: {fmt_mm(WALKWAY_TRANSITION_PLATE_W)} × {fmt_mm(WALKWAY_ARM_REACH_WIDE - WALKWAY_WIDE_BRACKET_T)} × {fmt_in(D.TPT)} FLAT BAR WELDED TO ARM TOP (TOP = DECK SEAT LEVEL); BEVEL ITS WALL END {fmt_mm(WALKWAY_DECK_BEVEL)} × 45° BELOW, OVER WELD WW2",
        f"3. WIDENED ({fmt_mm(WALKWAY_NEAR_WIDE_W)}) + STANDARD ({fmt_mm(WALKWAY_W)}) PANELS BUTT ON THE ARM CENTERLINE; THE WIDENED PANEL'S OUTER BAND RUNS {fmt_mm(WALKWAY_NEAR_WIDE_EAR)} PAST THE JOINT (EAR, NOTCHED {fmt_mm(WALKWAY_NEAR_WIDE_EAR)} × {fmt_mm(WALKWAY_W)}) SO THE WHOLE ARM IS COVERED",
        f"4. 316 SS SADDLE CLIPS (WF5) CLAMP THE GRP PANEL: 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} SCREW, TAPPED M{WALKWAY_CLIP_SCREW_D} THROUGH THE BEARING PLATE + ARM TOP WALL ({fmt_mm(round(D.TPT + WALKWAY_BRACKET_ARM_T, 1))} OF THREAD); OFF THE PLATES AN M{WALKWAY_CLIP_SCREW_D} RIVET NUT (SHEET 2)" + f"; SCREWS {fmt_mm(WALKWAY_JOINT_CLIP_X)} EACH SIDE OF THE JOINT, AT Yd " + " / ".join(fmt_mm(v) for v in sorted(WALKWAY_JOINT_CLIP_YDS_WIDE + WALKWAY_JOINT_CLIP_YDS_STD)),
        f"5. EACH PANEL END BEARS ON HALF THE BEARING PLATE ({fmt_mm(WALKWAY_TRANSITION_PLATE_W / 2)}) — NO OVERLAP; 2 CLIPS PER PANEL HERE, THE WIDENED PANEL'S OUTER CLIP ON THE EAR",
        f"6. ARM TUBE {fmt_stock(WALKWAY_BRACKET_ARM_W_WIDE)} WIDE; MOUNTING PLATE {fmt_mm(WALKWAY_BRACKET_PLATE_W_WIDE)} WIDE; GUSSET (HIDDEN) {fmt_mm(WALKWAY_GUSSET_REACH)} FROM THE WALL",
        f"7. TRANSITION BRACKETS AT X{fmt_mm(WALKWAY_NEAR_WIDE_X_L)} AND X{fmt_mm(WALKWAY_NEAR_WIDE_X_R)}",
        f"8. GRATING WALL EDGE {fmt_mm(D.GAP)} OFF THE WALL (CLEARS THE BRACKET PLATE), BEVELED {fmt_mm(WALKWAY_DECK_BEVEL)} × 45° BELOW; FULL-DEPTH PANELS SHIFTED INBOARD",
    ]


def w8():
    return [
        "NEAR-WALKWAY BUMP-OUT (PINHOLE WALL):",
        f"1. Widens {fmt_mm(WALKWAY_W)} -> {fmt_mm(WALKWAY_NEAR_WIDE_W)} over X{WALKWAY_NEAR_WIDE_X_L}-{WALKWAY_NEAR_WIDE_X_R} ({fmt_mm(round(WALKWAY_NEAR_WIDE_X_R - WALKWAY_NEAR_WIDE_X_L))}) — standing room at the"
        " wall-mounted EP panel + battery bank and full room for spray-bar work.",
        f"2. Carried by {len(D.WIDE)} WIDENED wall-cantilever brackets ({fmt_in(WALKWAY_WIDE_BRACKET_T)} plate, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm,"
        f" 4× M12) {fmt_mm(WALKWAY_BRACKET_SPAN)} apart, on the wall flats; the end two are the TRANSITION brackets"
        f" (Sheet 7): the widened panel butts the standard panels on a {fmt_mm(WALKWAY_TRANSITION_PLATE_W)} bearing plate,"
        f" its outer band running {fmt_mm(WALKWAY_NEAR_WIDE_EAR)} past each joint (an ear) to cover the transition arm.",
        f"3. Runs on toward the IBC so the operator has a full bay PAST the"
        f" spray-bar pole slit (X{SPRAY_BAR_SLIT_X}).",
        f"4. Standard {fmt_mm(WALKWAY_ARM_REACH)}-arm brackets flank it. Widened-bracket section on Sheet 6;"
        " the left drum-exit punch-out counterpart is on Sheet 5.",
        f"5. Grate wall edge {fmt_mm(D.GAP)} off the wall (clears the bracket plates); full-depth panels shifted inboard.",
        f"6. Near deck = the door-end LIFT-OUT band (X{D.X_END}–{WALKWAY_NEAR_LIFTOUT_X_R}, lifts out with the left walkway for the panel swing)"
        f" + two fixed panels: widened X{WALKWAY_NEAR_WIDE_X_L}–{WALKWAY_NEAR_WIDE_X_R} (ears to X{fmt_num(WALKWAY_NEAR_WIDE_X_L - WALKWAY_NEAR_WIDE_EAR)}–{fmt_num(WALKWAY_NEAR_WIDE_X_R + WALKWAY_NEAR_WIDE_EAR)}), standard X{WALKWAY_NEAR_WIDE_X_R}–{WALKWAY_RIGHT_X} (Sheet 9).",
    ]


def w9():
    return [
        "GRATE CUT-PLAN NOTES:",
        f"1. Material: {fmt_stock(WALKWAY_GRATE_T)} molded GRP, vinyl-ester, grit top (McNichols MS-S-100); ships 3'×10' (914×3048mm).",
        f"2. Only the far run ({fmt_mm(WALKWAY_RIGHT_X - D.X_END)}) exceeds the 3,048 panel: ONE seam, landed on a bracket. Near = 3 panels, right = 3; every joint on a support, the four deck ends at the corners on their tube seats (Sheet 1).",
        f"3. HOLD-DOWN CLIPS (WF5): 316 SS Type M saddle clips, ONE AT EACH CORNER of every clipped piece (■) — no intermediates, none shared across a joint: {WALKWAY_GRATE_CLIP_N} in all ({(WALKWAY_GRATE_CLIP_N + RWK_COVER_SCREW_N) // 4} pieces × 4, less the {RWK_COVER_SCREW_N} corners held by the pipe cover's screws, ○; the widened near piece's outer pair at its ear tips, over the transition arms)."
        f" Each takes an 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} screw into an M{WALKWAY_CLIP_SCREW_D} rivet nut in the support tube's top wall (tapped M{WALKWAY_CLIP_SCREW_D} where the support is solid or carries a bearing plate) — Sheet 2.",
        "4. LEFT walkway lifts out by gravity — NO clips (removed before panel transport).",
        f"5. WALL EDGES: every grate wall edge stands {fmt_mm(D.GAP)} off the wall, clear of the bracket plates. Near/far keep the"
        f" full {fmt_mm(WALKWAY_W)} ({fmt_mm(WALKWAY_NEAR_WIDE_W)} bump-out) depth, shifted inboard; left/right are trimmed to {fmt_mm(WALKWAY_LR_GRATE_L)} between the plates.",
        f"6. SPRAY-BAR SLIT: deck inner edge to the tray lip only ({fmt_mm(WALKWAY_ARM_REACH_WIDE - PROC_TRAY_YD_NEAR)} near, {fmt_mm(PROC_TRAY_YD_FAR - WALKWAY_FAR_INNER_YD)} far; plan view, Yd up). The grate on"
        f" EACH side of the slit bears on the flanking wall bracket (▲, X{fmt_num(max(x for x in D.STATIONS if x < SPRAY_BAR_SLIT_X))} / X{fmt_num(min(x for x in D.STATIONS if x > SPRAY_BAR_SLIT_X))}) — both sides supported.",
        f"7. BEVEL the underside of the near + far decks' wall edges {fmt_mm(WALKWAY_DECK_BEVEL)} × 45°: it clears the weld on top of the bracket arms. Field-seal all cut edges and the bevel (epoxy kit); cut features: spray-bar slits, drum-exit punch-out (left),"
        f" near bump-out + its 2 ears, muslin notches (left+right), {len(NEAR_GRATE_HOLES)} riser holes (near), the ribbon pipe slot, the pipe opening with its 2 pockets and 2 pockets {fmt_dia(RWK_LOCK_POCKET_D)} × {fmt_mm(RWK_LOCK_POCKET_DEPTH)} deep in the underside for the inner beam's lock screws (right)."
        " All dims from tbs_constants — see report §8 + §10.4.",
        f"8. PIPE COVER: 304 stainless on {fmt_in(RWK_COVER_RUBBER_T)} rubber strips laid on the deck round the opening, {RWK_COVER_SCREW_N}× M6 × {RWK_COVER_SCREW_L} flat heads into the rivet nuts below; {fmt_mm(RWK_COVER_TAPE_T)} grip tape, stopping {fmt_mm(RWK_COVER_X[1] - RWK_COVER_TAPE[2])} short of the corridor edge. MEASURE THE PLATE ON ARRIVAL: over {fmt_mm(RWK_COVER_T_MAX)} thick, return it (the film's carriage passes over that edge).",
    ]


def w10s():
    return [
        "STANDARD PLATE NOTES:",
        "1. Triangular pattern: 2 lower + 1 upper.",
        f"2. Lower pair at Z={fmt_mm(WALKWAY_BRACKET_BOLT_Z_LO)}, X=±{fmt_mm(WALKWAY_BRACKET_BOLT_DX)} from CL — no wider, so each crush sleeve bears whole on the {fmt_mm(CONTAINER_CORR_VALLEY)} wall flat.",
        f"3. Upper bolt at Z={fmt_mm(WALKWAY_BRACKET_UPPER_BOLT_Z)} (above grating deck Z={fmt_mm(WALKWAY_H)}), centered on gusset CL.",
        f"4. All holes {fmt_mm(M12_CLR_D)} clearance for M12 (WF1).",
        f"5. Exterior reinforcing plate (dash-dot) {fmt_mm(WALKWAY_REINF_W)} of {fmt_in(WALKWAY_REINF_T)} × {fmt_in(WALKWAY_REINF_H)} flat bar, the same holes on its CL: head outside, nut on the bracket face."
        f" Centered on the bolt valley it covers both neighboring outer crest flats; WW4 stitches each, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)} (Sheet 2 note 4).",
        f"6. Qty {BRACKETS - len(D.WIDE)}. Section: Sheet 2.",
    ]


def w10w():
    return [
        "WIDENED PLATE NOTES:",
        "1. Rectangular pattern: 2 lower + 2 upper.",
        f"2. Lower pair at Z={fmt_mm(WALKWAY_BRACKET_BOLT_Z_LO_WIDE)}, X=±{fmt_mm(WALKWAY_BRACKET_BOLT_DX)} from CL — no wider, so each crush sleeve bears whole on the {fmt_mm(CONTAINER_CORR_VALLEY)} wall flat.",
        f"3. Upper pair at Z={fmt_mm(WALKWAY_BRACKET_UPPER_BOLT_Z)} (above grating deck Z={fmt_mm(WALKWAY_H)}), same X offset as the lower pair.",
        f"4. All holes {fmt_mm(M12_CLR_D)} clearance for M12 (WF2).",
        f"5. Exterior reinforcing plate (dash-dot) {fmt_mm(WALKWAY_REINF_W)} of {fmt_in(WALKWAY_REINF_T_WIDE)} × {fmt_in(WALKWAY_REINF_H)} flat bar, the same holes on its CL: head outside, nut on the bracket face."
        f" Each deck-end pair of stations shares one {fmt_mm(WALKWAY_REINF_PAIR_W)} plate of {fmt_in(WALKWAY_REINF_T)} bar, {fmt_in(WALKWAY_REINF_H)} high, or {fmt_in(WALKWAY_REINF_H_TALL)} behind the folded near door (X{WALKWAY_NEAR_WIDE_X_L}'s). WW4 stitches each crest, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)} (Sheet 2 note 4).",
        f"6. Qty {len(D.WIDE)}. Section: Sheet 6.",
    ]


def w10a():
    return [
        "FOOT PLATE NOTES:",
        f"1. {D.FOOT_L}×{D.FOOT_W}×{fmt_mm(D.FOOT_T)} steel plate, or {D.FOOT_L}×{LEFT_WK_CANT_FOOT_W_WIDE}×{fmt_mm(D.FOOT_T)} under a punch-out leg; post (dashed) on its tray-side end, welded 5mm on 3 sides + a 5mm bevel weld, ground flush, on the tray side (WW7).",
        f"2. {LEFT_WK_CANT_FOOT_BOLT_N}× {fmt_dia(M12_CLR_D)} holes, both columns on the door side of the post: M12×{FLOOR_BOLT_L} into the floor-anchor sub-plate's tapped holes (WF4b), over a {fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply.",
        f"3. Hole rows ±{fmt_mm(LEFT_WK_CANT_FOOT_BOLT_DY)} about the bracket CL. Rib on the CL, from the post to {fmt_mm(D.FOOT_L - round(D.LP) - D.RIB_L)} short of the foot's end (WW12); bolts go in with a socket beside it.",
        f"4. Qty {len(LEFT_WK_CANT_LEG_YDS) - len(D.TAB_LEGS)} + {len(D.TAB_LEGS)}. Section: Sheet 4.",
        f"5. Top plates: {CAP}, let into the post flush with its top, {LEFT_WK_CANT_CAP_WELD}mm bevel weld all round, ground flush (WW13). Round the corners to suit the tube.",
    ]


def w10b():
    return [
        "GUSSET NOTES:",
        "1. Vertical leg welds to the plate face, horizontal leg to the arm soffit; the hypotenuse is free.",
        f"2. Reach {fmt_mm(WALKWAY_GUSSET_REACH)} from the wall stops before the tray rim at Yd{PROC_TRAY_YD_NEAR}.",
    ]


def w10c():
    return [
        "WALL CLEAT NOTES:",
        f"1. {fmt_in(D.CLEAT_T)} steel back-plate (inside) + exterior plate sandwich the wall on {RWK_CLEAT_WALL_BOLTS}× M12"
        f" (WF3), one below the shelf and one above the beam, both clear of it. Qty 2 (near + far, left corners).",
        f"2. The shelf is welded to the back-plate (WW8), underneath along its whole length and on top beside the beam. The inner long beam bears on it, locked by one M6 screw {fmt_mm(RWK_LOCK_YD_CLEAT)} from the wall (WF7; tail {fmt_mm(RWK_LOCK_TAIL)} below the shelf). The screw's head stands in a pocket in the grating's underside, {fmt_dia(RWK_LOCK_POCKET_D)} × {fmt_mm(RWK_LOCK_POCKET_DEPTH)} deep (Sheet 9).",
        "3. Crush sleeve cut to the measured corrugation hollow; seal the exterior holes.",
    ]


def w10d():
    return [
        "CLEAT PLATE NOTES:",
        f"1. Back-plate {fmt_num(D.CLEAT_W)}×{fmt_num(D.CLEAT_Z[1] - D.CLEAT_Z[0])}×{fmt_in(D.CLEAT_T)} steel, cut at the beam's face to clear the end beam; exterior plate {D.CLEAT_EXT_W}mm wide, centered on the holes. The far cleat is the mirror image.",
        f"2. Shelf {fmt_num(D.CLEAT_W)}×{fmt_num(D.SHELF_D - D.CLEAT_T)}mm × {fmt_in(RWK_SHELF_T)} (projects {fmt_mm(D.SHELF_D)} from the wall), top Z{fmt_num(RWK_ARM_BOT)}.",
        f"3. Plate bottom Z{fmt_num(D.CLEAT_Z[0])}; holes at Z{fmt_num(D.CLEAT_LO)} / Z{WALKWAY_BRACKET_UPPER_BOLT_Z}.",
    ]


def s1(yd):
    return [
        "SECTION B-B NOTES",
        f"1. X–Z elevation looking +Yd near the pinhole-wall END of the ribbon (Yd≈{yd}), where the four corridor↔pinhole-wall lines run TOGETHER as a flat ribbon under the right-walkway grate.",
        f"2. The four lanes ({fmt_mm(RIBBON_PITCH)} pitch, pipe crown {fmt_mm(round(DECK_ZB - crown(yd), 1))} under the deck underside Z{fmt_num(DECK_ZB)}, so the elbows' hubs clear the grating) sit in the clear channel BETWEEN the two {BEAM_TUBE} long beams (≈X{fmt_num(round(CHAN_X0))}–{fmt_num(round(CHAN_X1))}), above the tray rim (Z{fmt_num(tray_rim_top_z(PROC_TRAY_X_R, PROC_TRAY_YD_NEAR))} at the near rim — the pan is raised), tucked under the grate.",
        f"3. A welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat-bar cross-brace butted between the beams (top Z{fmt_num(cp.RIBBON_SUP_TOP_Z)} = the pipe soffit) carries the ribbon at each support station; the bar at Yd{cp.RIBBON_SUP_YD[-1]} is {fmt_mm(round(cp.RIBBON_SUP_TOPS[-1] - cp.RIBBON_SUP_TOP_Z, 1))} higher (top Z{fmt_num(cp.RIBBON_SUP_TOPS[-1])}).",
        "4. Lane order (outer → inner): brown P-02 → ACC-02, blue trunk → TAP-01, gray DV-02 waste → IBC-4, brown SV-01 → DV-01 filtered return.",
        "5. Off-section (−Yd) each lane turns up the pinhole wall to its skid connection: ACC-02, TAP-01 + the spray valves, DV-02, SV-01. Sand 0.7mm off the side of the blue trunk's elbow, where it touches the end beam.",
    ]


def s2(yd):
    return [
        "SECTION C-C NOTES",
        f"1. SAME cut as B-B (X–Z, looking +Yd), moved to mid-depth (Yd≈{yd}), halfway between the pinhole wall and the plumbing corridor, at a ribbon support station.",
        "2. Here the plane is INSIDE the processing tray — the basin + wash water are cut; the walkway deck spans over the tray.",
        f"3. The four ribbon lanes (crown Z{fmt_num(round(crown(yd), 1))}, {fmt_mm(RIBBON_PITCH)} pitch) run IN-PLANE here, in channel BETWEEN the long beams (≈X{fmt_num(round(CHAN_X0))}–{fmt_num(round(CHAN_X1))}) — a SANCTIONED pass ABOVE the tray rim, under the grate, clear of the print/water.",
        f"4. A welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat-bar cross-brace (top Z{fmt_num(cp.RIBBON_SUP_TOP_Z)}) carries the ribbon at this station — the lanes rest on it.  The lanes read as RUNS the length of B-B → C-C → D-D.",
    ]


def s3():
    return [
        "SECTION D-D NOTES  (frame = water.skp deep-box cp.frame())",
        f"1. X–Z cut through the NEAR cantilever (Yd≈1066).  The corridor restraint is the DEEP 4-leg box: FRONT upright X{fmt_num(UP_X0)}, front foot X{fmt_num(FOOT_X0)}–{fmt_num(FOOT_X1)} (Z{fmt_num(SUB_ZT)}–{fmt_num(FRAME_Z0)}) on the {fmt_in(SUB_ZT)} floor-anchor sub-plate, its left edge {fmt_mm(IBC_FOOT_TRAY_GAP)} clear of the tray; the upright and bottom ring rail stand on the foot at Z{fmt_num(FRAME_Z0)}.",
        f"2. The four lanes STEP OVER the arm here, inside the deck's depth. Each step is a 45° street elbow glued straight into a 45° elbow (both Spears): from Z{fmt_num(RWK_PIPE_Z0)} at Yd{fmt_num(round(RWK_PIPE_FOOT_YDS[0]))} to Z{fmt_num(round(RWK_PIPE_Z1, 1))} at Yd{RWK_PIPE_CREST_YDS[0]}. Over the arm (top Z{fmt_num(ARM_ZT)}) the pipe tops end {fmt_mm(round(WALKWAY_H - RWK_PIPE_Z1 - PUMP_PIPE_OD / 2, 1))} under the deck top and the elbows {fmt_mm(round(RWK_PIPE_Z1 + PVC45_SOCKET['M'] / 2 - WALKWAY_H, 1))} above it, under the cover (walkway Sheet 9, DETAIL H).",
        f"3. SV-01 and DV-02's waste pipe step down again past the arm (Yd{RWK_PIPE_CREST_YDS[1]}–{fmt_num(round(RWK_PIPE_FOOT_YDS[1]))}); P-02 and the blue trunk stay level into the corridor. No pipe threads the tray-rim↔upright gap at this plane.",
        f"4. Past the arm the lanes turn into the corridor at Yd{', '.join(fmt_num(round(q)) for q in RWK_RIBBON_TURN_YDS)} (from the corridor side inward), through the OPEN bay (Yd~1097–1266): the outer beam is omitted between the two cantilever arms, so there is no beam to cross — in-plane in E-E. The first two rest on rubber on the deck seat.",
        f"5. STATUS: (a) front foot + sub-plate clear the tray; (b) RWK cantilever arm reconciled to the deep-box upright (X{fmt_num(UP_X0)}); (c) the pipes pass {fmt_mm(round(RWK_PIPE_Z1 - PUMP_PIPE_OD / 2 - ARM_ZT, 1))} over the arm top; (d) the ribbon (soffit Z{fmt_num(cp.RIBBON_SUP_TOP_Z)}) clears the spray-beam top (≤Z{fmt_num(spray_beam_top_z(0, PROC_TRAY_YD_FAR))}) by ≥{fmt_mm(math.floor(cp.RIBBON_SUP_TOP_Z - spray_beam_top_z(0, PROC_TRAY_YD_FAR)))}.",
        f"6. FIT: the maker allows the hubs ±1/16in and the lengths ±1/32in. Pick the smallest hubs; one over {fmt_dia(RWK_HUB_FREE)} is sanded flat on top, at most {fmt_mm(round(RWK_HUB_SAND, 1))} ({fmt_mm(round(RWK_HUB_WALL, 1))} of wall stays), until the cover lies free of it. Trim each street elbow's plug until the lower pipe lies on its support bar.",
    ]


def s5():
    return [
        "SECTION F-F NOTES",
        f"1. Far cantilever (Yd≈1286) — mirrors D-D on the far side of the corridor: arm off the FAR IBC upright (X{UP_X0}); foot X{fmt_num(FOOT_X0)}–{fmt_num(FOOT_X1)} on the {fmt_in(SUB_ZT)} floor-anchor sub-plate, {fmt_mm(IBC_FOOT_TRAY_GAP)} clear of the tray.",
        f"2. The lanes step over the NEAR arm only and turn into the corridor by Yd{RWK_RIBBON_TURN_YDS[-1]} — no line crosses this far cantilever.",
        f"3. The nearest corridor lane is the brown SV-01 → DV-01 return (Yd{cp.COL_R}), just −Yd of this plane — ghosted.  See E-E for the lanes in-plane.",
    ]


def b1():
    return [
        "NOTES:",
        f"1. Board = 18mm exterior BC/ACX plywood, cut {fmt_mm(BOARDS[0]["w"])} long to fit between the bracket screw legs in the {fmt_mm(X1 - X0)} post window; back face flush with the post wall-side face. Routed windows (marked W×H) clear the valves and the P-01 → ACC-01 drop; their size and place on Sheet 3.",
        f"2. {sum(len(b["brackets"]) for b in BOARDS)} steel L-brackets in all — one-piece 1-1/4×1-1/4×3/16in angle, {fmt_mm(LH)} long, screwed (SP2) to the post inner faces, 35mm in from each board edge (the near-lower board's back-post lower bracket sits above its notch; the far-upper board's lower pair sits beside the IBC-2 pallet deck) — see Sheet 2.",
        f"3. {CLIPS} cushioned 1/2in loop clamps (P-clips, McMaster 3225T27) at the marked positions — screw holes set out on Sheet 3; pipes, valves and switches are drawn as they run past each board.",
        f"4. Far-upper board: the Blue valve-station risers (BV-12 / BV-13 / BV-16 / BV-17 lanes + the X1 drop), on standoff blocks (two side by side share one block); hoses go on from the pipes' top ends to the tote caps and to the X1 riser.",
        f"5. Near-upper board: drain-pump switches S-05 / S-03 — McMaster 8002K71 IP68 toggles through the cover of {cp.DSW_W}×{fmt_num(DSW_BOX_H)}×{fmt_mm(DSW_BOX_D)}-deep McMaster 3831N13 IP68 boxes (cables in through 2 × M20 7310K53 glands in the bottom face), screwed to the ply beside the valve each one works with (S-05 level with BV-02, S-03 level with BV-07).",
    ]


def b2():
    return [
        "NOTES:",
        f"1. L-brackets screwed to the post inner faces (2× 1/4in-20 410 SS flat-head thread-cutting, Type F, SP2: drill #1 (Ø{SP2_PILOT_D}) through leg + post wall, open the leg to F (Ø{SP2_CLEAR_D}) and countersink 82° flush in the {fmt_in(LT)} leg; no weld); the board butts the screw legs; ply back face seats flush with the post wall-side face.",
        "2. The weight-bearing board->L-bracket mounts use M6 flat-head screws into captive M6 tee-nuts (SP1, re-torqueable); the P-clips carry only pipe restraint, so they take a plain #14 × 3/4in rounded-head sheet-metal screw that fills the 0.266in clamp hole.",
        "3. P-clip cushion (EPDM) isolates the Ø21 riser and takes the pump vibration off the ply.",
        "4. All steel hot-dip galvanized or painted; the splash zone is chloride-free (no 316 needed).",
        "5. A clip's block is 18mm ply offcuts glued to depth (wood glue, wood-glue). ON A BOARD (Detail C, here and on the filter board): glued, plus one #8 flat-head from the board's back behind the pipe, countersunk flush, before the board is hung: 2in long, or 1-1/4in for a block under 33mm deep. All of a block's holes stand on its mid-height. "
        "ON THE CONTAINER WALL (Detail D): the first layer goes on an M5 weld stud on an inner flat, its nut sunk; the other layers are glued on over the nut. The wall folds away behind the TAP-01 and BV-05 risers: their first layer is a long strip reaching a flat, on two studs (schedule).",
    ]


def b3():
    return [
        "NOTES:",
        "1. Each ⊕ is a P-clip screw hole (the clamp tab's hole center); the thin outline is the clamp tab. X ordinates read along the bottom, Z ordinates up the side away from the datum, both from the DATUM corner: the bottom corner at the front (−X) posts, bottom-left on the far boards and bottom-right on the near boards, seen from the corridor. A window or cut-out is placed by its corner nearest the datum; its size stands in it.",
        f"2. Mark out on the board's corridor face before it goes in; screw each clamp with one #14 × 3/4in rounded-head sheet-metal screw (Sheet 2). Where a pipe stands off the face, the tab lands on a ply-offcut block or nylon washers (Sheet 2, Detail B) — the hole position is unchanged. Dashed outline = one block carrying two clips, their tabs turned apart. The small dashed circle is the block's own #8 × 2in screw, driven from the board's back: on the pipe's line, level with the clip's hole, or midway between the two holes on a shared block (Sheet 2, Detail C).",
        "3. Positions are the 3D model's own clip list (support_board_specs), so this sheet, Sheet 1 and the model cannot disagree.",
    ]


def p3():
    return [
        "CUTTING A BAND:",
        "1. Each band is an offcut freed by its stock sheet's earlier cuts (Sheet 2). Saw it apart in the numbered "
        "order; the numbers continue that sheet's sequence.",
        f"2. Cuts paired {CUT_MARGIN}mm apart bracket the saw-kerf allowance between neighboring pieces.",
    ]
