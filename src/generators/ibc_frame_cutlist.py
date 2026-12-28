#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_frame_cutlist.py — IBC stacking-frame MEMBER CUT LIST (Phase D fab-detail package).

Computes every cut member of the deep-4-leg restraint frame and the plumbing-corridor metal it carries from
the SAME constants and expressions the 3D builders use (`generate_corridor_water_panel.frame()`,
`tote_restraint()`, `support_boards()`, `ribbon_supports()`, plus the walkway model's `ibc_cantilever_arms()` for the
CJ arm weldments that bolt to the front uprights), and `check_against_model()` builds those
builders in-process and compares every member's size + quantity against what the 3D actually draws.
Emits a markdown table + a stock-ordering summary (linear length per section, so the shop can buy sticks).
Run:

    python3 src/generators/ibc_frame_cutlist.py            # print the cut list + stock summary
    python3 src/generators/ibc_frame_cutlist.py --inject   # write it into ibc-stacking-report.md
    python3 src/generators/ibc_frame_cutlist.py --check    # exit 1 if the cut list disagrees with the 3D

Lengths are the fabrication CUT sizes (member-to-member butt lengths); add saw kerf per shop practice.
"""
import math
import os
import re
import sys
from collections import Counter, namedtuple

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
sys.path.insert(0, os.path.dirname(__file__))
import ibc_layout as A                         # noqa: E402  (where the frame's members stand)
import tbs_constants as k                      # noqa: E402
try:
    from tbs_drawing import fmt_num, fmt_mm, fmt_dia, fmt_in, fmt_shape, fmt_tube    # noqa: E402
except ImportError:                            # dependency-free weight-gate path: only the masses are read there
    def fmt_num(v): return f"{v:g}"
    def fmt_dia(v): return f"Ø{v:g}"
    def fmt_in(mm): return f"{mm / 25.4:g}in"
    def fmt_shape(*d): return " × ".join(f"{v:g}" for v in d) + "mm"
    def fmt_tube(*d): return " × ".join(f"{v:g}" for v in d) + "mm"

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT = os.path.join(_ROOT, "docs", "ibc-stacking-report.md")

MM_PER_FT = 304.8
HOLE_CLR = 14            # Ø14 clearance for every M12 through-hole

# Literals that live in the 3D builders (tote_restraint / frame / support_boards) — mirrored here and
# policed by check_against_model(), so a 3D edit that changes one fails the check instead of drifting.
HANGER_T = k.IBC_WH_HANGER_T     # wall-hanger inside plate thickness (Yd) — 3/16in
WH_PLATE_W = 60          # wall-hanger inside plate width (X); the exterior backing is k.IBC_WH_BACKING_W flat bar
EXT_PLATE_T = k.IBC_WH_BACKING_T  # exterior backing plate thickness — 5/16in
WH_BOLT_BELOW = 61       # lower WH bolt below the bar seat
WH_BOLT_ABOVE = 58       # upper WH bolt above the bar top
WH_EDGE = 18             # WH hole centre from each plate end
CLEAT_T = k.IBC_BC_CLEAT_T          # bar-end L-cleat plate thickness (5/16in)
CLEAT_LEN_C = k.IBC_BC_CLEAT_LEN    # corridor-end (BC-C) L-cleat length along the bar
CLEAT_FP_LEN_C = CLEAT_LEN_C + k.IBC_FRAME_RHS   # its front plate: the L length + the upright's front face (BC-U screws there)
WH_SEAT_END = HANGER_T + k.IBC_WH_CLEAT_LEN   # wall-end L-cleat's corridor end, from the wall face
CLEAT_LEN_W = k.IBC_WH_CLEAT_LEN   # wall-end (BC-W) L-cleat length: from the inside plate's face (welded W5)
# BC self-drillers: IBC_BC_SCREW_N side by side, IBC_BC_SCREW_PITCH apart, centered on each L's length along the bar
SCREW_YD_C = tuple(CLEAT_LEN_C / 2 + s * k.IBC_BC_SCREW_PITCH / 2 for s in (-1, 1))   # from the upright end of the L
SCREW_YD_W = tuple(CLEAT_LEN_W / 2 + s * k.IBC_BC_SCREW_PITCH / 2 for s in (-1, 1))   # from the plate (welded) end of the L
SCREW_YD_U = tuple((k.IBC_FRAME_RHS + s * k.IBC_BU_PITCH_YD) / 2 for s in (-1, 1))      # BC-U columns, across the upright from the bar's end
SCREW_Z_U = tuple((k.IBC_FRONT_BAR_W - CLEAT_T) / 2 + n * k.IBC_BU_PITCH_Z for n in (-1, 0, 1))   # BC-U rows, from the bar seat
SCREW_CLR = 5.95         # #12 free-fit clearance drill (15/64in) in the front plate; the screw drills + threads the bar wall
SUBPLATE_TAIL = 30       # sub-plate run past the back feet' +X edge
REAR_BRK_H = 60          # rear-panel bracket height (angle length)
SIDE_BRK_H = 50          # side-panel L-bracket height (angle length)
RIBBON_BAR = A.RIBBON_SUP_BAR   # ribbon cross-beam flat bar width × thickness
N_LASH_RINGS = len(k.IBC_LASH_RING_YDS)   # weld-on lashing rings — the strap front ends, top tier only
RHO_STEEL = 7850         # kg/m³


def geometry():
    """Every member dimension, from the 3D builders' constants/expressions."""
    S, ft, fp, fd = k.IBC_FRAME_RHS, k.IBC_FOOT_PLATE_T, k.IBC_FOOT_PLATE, k.IBC_FOOT_PLATE_D
    bar_d = k.IBC_FRONT_BAR_D
    feet_x0 = [ux + S / 2 + (k.IBC_FRONT_FOOT_DX if ux == A.FRONT_X else 0.0) - fp / 2 for ux in (A.FRONT_X, A.BACK_X)]
    sub_x0, sub_x1 = min(feet_x0), max(feet_x0) + fp + SUBPLATE_TAIL
    boards = A.SB_SIDES
    g = {
        "S": S, "bar_d": bar_d,
        "upright_L": A.TOP_Z - A.FRAME_BASE_Z,                   # uprights stand on the foot plate, which sits on the sub-plate
        "rail_yd_L": A.RAIL_YD_L,                                # Yd ring rail (butts between uprights; whole-mm cut)
        "rail_x_L": A.RAIL_X_L,                                  # X ring rail
        "front_rail": (k.IBC_FRONT_RAIL_W, k.IBC_FRONT_RAIL_H),  # narrowed FRONT bottom Yd rail (X × Z)
        "near_bar_L": A.YD_NEAR - HANGER_T,                      # near-column bar: inside plate → upright
        "far_bar_L": (k.C_WID - HANGER_T) - A.YD_FAR,            # far-column bar
        "n_bars": 2 * 2 * k.IBC_FRONT_BAR_N_PER_TIER,             # 2 columns × 2 tiers × bars per tier
        "foot": (fp, fd, ft),
        "sub_plate": (sub_x1 - sub_x0, A.YD_FAR - A.YD_NEAR, k.FLOOR_PLATE_T),
        "sub_x0": sub_x0,
        "feet_x0": feet_x0,
        "wh_plate_h": k.IBC_FRONT_BAR_W + WH_BOLT_BELOW + WH_BOLT_ABOVE + 2 * WH_EDGE,   # bolts straddle the 50mm bar
        "cleat_legs": (bar_d + CLEAT_T, k.IBC_FRONT_BAR_W + CLEAT_T),   # horizontal leg (incl. front plate) × front-plate height (covers the bar front)
        "foot_bolts": [(round(x0 + fp / 2 + sx * k.IBC_FOOT_BOLT_PCD / 2 - sub_x0, 1), round(yb, 1))
                       for x0 in feet_x0 for sx in (-1, 1)
                       for yb in (fd - k.IBC_FOOT_BOLT_EDGE, (A.YD_FAR - A.YD_NEAR) - fd + k.IBC_FOOT_BOLT_EDGE)],   # sub-plate-local FA2 holes
        "n_rear_brk": len(A.SHIRT_CLEAT_Z) + len(A.SHIRT_CLEAT_Z_FAR),
        "n_side_brk": len(boards) * 2 * 2,                         # boards × 2 posts × 2 heights
        "ribbon_L": float(A.RIBBON_SUP_L),   # butts between the long beams' inner faces
        "n_ribbon": len(A.RIBBON_SUP_YD),
        "angle": (k.STEEL_ANGLE_LEG, k.STEEL_ANGLE_T),
        "side_angle": (k.SIDE_ANGLE_LEG, k.STEEL_ANGLE_T),
        "arm_L": (k.RWK_X_UP - k.IBC_CJ_PLATE_T) - k.RWK_X_L,       # solid arm: tip (inner long beam) → end-plate
        "n_arms": len(k.RWK_UP_YDS),
        "cj_ep": (k.IBC_CJ_PLATE_W, k.RWK_J6_EP_H, k.IBC_CJ_PLATE_T),
        "cj_bp": (k.IBC_CJ_BACK_W,                                   # rear backing plate: bottom-ring X-rail top → end-plate top
                  round(k.RWK_ARM_TOP - k.IBC_CJ_PLATE_DROP + k.RWK_J6_EP_H - A.FRAME_BASE_Z - S, 1), k.IBC_CJ_PLATE_T),
        "cj_sleeve_L": k.IBC_CJ_SLEEVE_L,                           # CJ crush sleeve: the upright's inside bore
        "n_cj_bolts": len(k.RWK_UP_YDS) * len(k.RWK_J6_BOLT_ZS),
    }
    return g


# model = ((3D part name, as-built bbox dims or None for count-only, count), ...); a name ending in "*" is a prefix.
# kg = mass of one piece (section × length × RHO_STEEL; None = purchased); frame = counted in the frame weight.
Member = namedtuple("Member", "item sec mat size qty note model kg frame", defaults=(None, True))


def _kg(area_mm2, length_mm):
    return area_mm2 * length_mm * 1e-9 * RHO_STEEL


def _ring(od, id_):
    return math.pi / 4 * (od ** 2 - id_ ** 2)


def members():
    g = geometry()
    S, bar_d = g["S"], g["bar_d"]
    fp, fd, ft = g["foot"]
    spL, spW, spT = g["sub_plate"]
    whh = g["wh_plate_h"]
    lh, lv = g["cleat_legs"]
    aL, aT = g["angle"]
    sL = g["side_angle"][0]
    rw, rt = RIBBON_BAR
    frw, frh = g["front_rail"]
    bw, bt = k.IBC_FRONT_BAR_W, k.IBC_FRONT_BAR_T
    A_SHS = S ** 2 - (S - 2 * k.IBC_FRAME_T) ** 2
    A_BAR = bw * bar_d - (bw - 2 * bt) * (bar_d - 2 * bt)
    A_L = lh * CLEAT_T + (lv - CLEAT_T) * CLEAT_T
    A_LEG, A_FP = bar_d * CLEAT_T, lv * CLEAT_T                      # BC-C: leg under the bar + the longer front plate
    A_ANG, A_SIDE = (2 * aL - aT) * aT, (2 * sL - aT) * aT
    RHS = f"{fmt_num(S)}×{fmt_num(S)}×3 SHS (2×2×0.120in)"
    BAR = f"{fmt_tube(k.IBC_FRONT_BAR_W, bar_d, k.IBC_FRONT_BAR_T)} RHS"
    ANG = f"1×1×3/16 angle ({fmt_num(aL)}×{fmt_num(aL)}×{fmt_num(aT)})"
    SIDE_ANG = f"1-1/4×1-1/4×3/16 angle ({fmt_num(sL)}×{fmt_num(sL)}×{fmt_num(aT)})"
    LSEC = f"{fmt_in(CLEAT_T)} ({fmt_num(CLEAT_T)} mm) plate L ({fmt_num(lh)}×{fmt_num(lv)})"
    SCR = f"{k.IBC_BC_SCREW_N}× Ø{SCREW_CLR:g} (15/64in drill) for #12-14 × ¾in self-drillers"
    A500, A36 = "A500 Gr.B", "A36"
    n_up = 4
    return [
        Member("Corner upright", RHS, A500, f"{g['upright_L']:,.0f} mm", n_up,
               "full height; stands on the foot plate (which sits on the floor sub-plate)",
               (("Frame upright", (S, S, g["upright_L"]), n_up),), _kg(A_SHS, g["upright_L"])),
        Member("Ring rail — Yd (cross)", RHS, A500, f"{fmt_num(g['rail_yd_L'])} mm", 3,
               "top ring ×2 + back bottom rail; butts between uprights",
               (("Frame rail (Yd)", (S, g["rail_yd_L"], S), 3),), _kg(A_SHS, g["rail_yd_L"])),
        Member("Front bottom rail — Yd (narrowed)", f"{fmt_shape(frw, frh)} bar", A36, f"{fmt_num(g['rail_yd_L'])} mm", 1,
               f"on edge, {fmt_in(frw)} wide × {fmt_in(frh)} tall ({fmt_in(frw)} × {fmt_in(frh)} flat bar), flush with the front uprights' +X face — runs between the front foot bolts",
               (("Frame rail (Yd)", (frw, g["rail_yd_L"], frh), 1),), _kg(frw * frh, g["rail_yd_L"])),
        Member("Ring rail — X (deep)", RHS, A500, f"{fmt_num(g['rail_x_L'])} mm", 4,
               "2 rings × 2 Yd-faces; ties front↔back uprights",
               (("Frame rail (X)", (g["rail_x_L"], S, S), 4),), _kg(A_SHS, g["rail_x_L"])),
        Member("Front retaining bar", BAR, A500, f"{g['near_bar_L']:,.0f} mm", g["n_bars"],
               "2 per tote face; inside wall plate → upright (near + far columns identical length)",
               (("Front Retaining Bar", (bar_d, g["near_bar_L"], bw), g["n_bars"]),), _kg(A_BAR, g["near_bar_L"])),
        Member("Foot plate", f"{fmt_in(ft)} plate", A36, f"{fmt_num(fp)}×{fmt_num(fd)} mm × {fmt_in(ft)}", 4,
               f"{k.IBC_FOOT_BOLT_N}× Ø{HOLE_CLR} holes, {k.IBC_FOOT_BOLT_PCD}mm apart, {k.IBC_FOOT_BOLT_EDGE}mm in from the "
               f"corridor-side edge (Plate 1)",
               (("Foot plate", (fp, fd, ft), 4),), _kg(fp * fd, ft)),
        Member("Floor-anchor sub-plate", f"{fmt_in(spT)} plate", A36, f"{fmt_num(spL)}×{fmt_num(spW)} mm × {fmt_in(spT)}", 1,
               f"{4 * k.IBC_FOOT_BOLT_N}× M12 tapped (FA2); TEK holes drilled to the surveyed cross-members (FA1, Plate 8)",
               (("Floor-anchor sub-plate", (spL, spW, spT), 1),), _kg(spL * spW, spT)),
        Member("Exterior wall backing plate", f"{fmt_in(EXT_PLATE_T)} × {fmt_in(k.IBC_WH_BACKING_W)} flat bar", A36, f"{fmt_num(whh)} mm long", g["n_bars"],
               "one per wall hanger, outside the side wall; spreads the M12×75 (WH) load into the corrugated wall (Plate 2)",
               (("IBC Wall Backing Plate (ext)", (k.IBC_WH_BACKING_W, EXT_PLATE_T, whh), g["n_bars"]),), _kg(k.IBC_WH_BACKING_W * whh, EXT_PLATE_T)),
        Member("Wall-hanger inside plate", f"{fmt_in(HANGER_T)} plate", A36, f"{WH_PLATE_W}×{fmt_num(whh)} mm × {fmt_in(HANGER_T)}", g["n_bars"],
               "inside the side wall; the wall-end L-cleat is welded to it (W5) (Plate 3)",
               (("Wall Hanger Plate", (WH_PLATE_W, HANGER_T, whh), g["n_bars"]),), _kg(WH_PLATE_W * whh, HANGER_T)),
        Member("Bar-end L-cleat — corridor (BC-C)", LSEC, A36,
               f"leg {CLEAT_LEN_C} mm, front plate {fmt_num(CLEAT_FP_LEN_C)} mm", g["n_bars"],
               f"bar drops into the L; the front plate runs on across the upright's front face over the {fmt_in(k.IBC_BAR_PACKER_T)} packer, screwed there after the totes are in: "
               f"{k.IBC_BU_N}× {fmt_dia(SCREW_CLR)} for #12-14 × {fmt_in(k.IBC_BU_SCREW_L)} self-drillers (BC-U); {SCR} at {' / '.join(fmt_num(v) for v in SCREW_YD_C)} mm from the upright end (Plate 4)",
               (("Bar cleat leg (BC-C)", (bar_d, CLEAT_LEN_C, CLEAT_T), g["n_bars"]),
                ("Bar cleat front plate (BC-C)", (CLEAT_T, CLEAT_FP_LEN_C, lv), g["n_bars"])),
               _kg(A_LEG, CLEAT_LEN_C) + _kg(A_FP, CLEAT_FP_LEN_C)),
        Member("Bar-cleat packer (BC-C)", f"{fmt_in(k.IBC_BAR_PACKER_T)} × {fmt_in(S)} flat bar", A36, f"{fmt_num(lv)} mm long", g["n_bars"],
               f"between each corridor-end front plate and the upright's front face, so the {fmt_in(bar_d)}-deep bar stands "
               f"{fmt_in(k.IBC_FRONT_BAR_PROUD)} proud and its back face stays off the tote; the plate's {k.IBC_BU_N} BC-U clearance holes run on through it",
               (("Bar cleat packer (BC-C, 1/4in)", (k.IBC_BAR_PACKER_T, S, lv), g["n_bars"]),), _kg(k.IBC_BAR_PACKER_T * S, lv)),
        Member("Bar-end L-cleat — wall (BC-W)", LSEC, A36, f"{CLEAT_LEN_W} mm long", g["n_bars"],
               f"starts at the inside plate's face; bar drops into the L; {SCR} at "
               f"{' / '.join(fmt_num(v) for v in SCREW_YD_W)} mm from the plate end; welded to the inside plate (W5) (Plate 7)",
               (("Wall Hanger L-leg (BC-W)", (bar_d, CLEAT_LEN_W, CLEAT_T), g["n_bars"]),
                ("Wall Hanger L-front plate (BC-W/W)", (CLEAT_T, CLEAT_LEN_W, lv), g["n_bars"])), _kg(A_L, CLEAT_LEN_W)),
        Member("Rear-panel bracket (RP)", ANG, A36, f"{REAR_BRK_H} mm long", g["n_rear_brk"],
               "leg welded to the back upright (RP2 / W7), upstand drilled Ø6.8 for the RP1 screw (Plate 5)",
               (("Rear-panel bracket (1×1×3/16 angle)", (aL, aL, REAR_BRK_H), g["n_rear_brk"]),), _kg(A_ANG, REAR_BRK_H)),
        Member("Side-panel L-bracket (SP)", SIDE_ANG, A36, f"{SIDE_BRK_H} mm long", g["n_side_brk"],
               "2 per post per side board; screwed to the post with 2× 1/4in flat-head thread-cutting screws (SP2, 92485A705), board bolts to the landing leg (SP1) (Plate 6)",
               (("Support L-bracket (*", (sL, sL, SIDE_BRK_H), g["n_side_brk"]),), _kg(A_SIDE, SIDE_BRK_H)),
        Member("Ribbon cross-beam", f"{rw}×{rt} flat bar", A36, f"{fmt_num(g['ribbon_L'])} mm", g["n_ribbon"],
               f"butts between the right-walkway long beams' inner faces under the pipe ribbon (the lines rest on it), welded W6 both ends (Plate 9); the one at Yd{fmt_num(A.RIBBON_SUP_YD[-1])} sits {fmt_mm(round(A.RIBBON_SUP_TOPS[-1] - A.RIBBON_SUP_TOPS[0], 1))} higher",
               ((f"Ribbon support cross-beam (welded {rw}x{rt} flat bar)", (g["ribbon_L"], rw, rt), g["n_ribbon"]),),
               _kg(rw * rt, g["ribbon_L"]), False),
        Member("Weld-on lashing ring", "forged ring + base", "—", "purchased", N_LASH_RINGS,
               "not a cut member — on the top tier's lower front bar (the strap front ends), W4",
               (("Lash ring 3028T31 clip", None, N_LASH_RINGS),), None, False),
        Member("End-wall D-ring (3028T31)", "forged ring + clip", "—", "purchased", len(k.IBC_ENDWALL_DRING_YDS),
               f"not a cut member — beside each stack's back corner on the sealed END WALL, clip vertical (side gaps "
               f"Z{k.IBC_ENDWALL_DRING_Z}, corridor pair Z{k.IBC_ENDWALL_DRING_Z_CORR}), each welded (W4) to its inside plate; "
               "the tote strap's wall end (ibc-stacking Sheet 2)",
               (("End-wall D-ring 3028T31 clip", None, len(k.IBC_ENDWALL_DRING_YDS)),), None, False),
        Member("End-wall D-ring inside plate", f"{fmt_in(k.IBC_ENDWALL_PLATE_W)} × {fmt_in(k.IBC_ENDWALL_PLATE_T)} flat bar", A36,
               f"{fmt_num(k.IBC_ENDWALL_PLATE_H)} mm long", len(k.IBC_ENDWALL_PLATED_YDS),
               f"on the end wall beside each stack's back corner; the D-ring clip welded (W4) at mid-length; 2× Ø{HOLE_CLR} on the CL, "
               f"{fmt_num(2 * k.IBC_ENDWALL_BOLT_DZ)} mm apart, {k.IBC_ENDWALL_PLATE_EDGE} mm from each end",
               (("End-wall D-ring inside plate", (k.IBC_ENDWALL_PLATE_T, k.IBC_ENDWALL_PLATE_W, k.IBC_ENDWALL_PLATE_H),
                 len(k.IBC_ENDWALL_PLATED_YDS)),), _kg(k.IBC_ENDWALL_PLATE_W * k.IBC_ENDWALL_PLATE_T, k.IBC_ENDWALL_PLATE_H)),
        Member("End-wall D-ring backing plate", f"{fmt_in(k.IBC_ENDWALL_BACKING_T)} plate", A36,
               f"{k.IBC_ENDWALL_BACKING_W}×{fmt_num(k.IBC_ENDWALL_PLATE_H)} mm × {fmt_in(k.IBC_ENDWALL_BACKING_T)}", len(k.IBC_ENDWALL_PLATED_YDS),
               f"outside the end wall behind each inside plate (WH backing stock), 2× Ø{HOLE_CLR}; M12×{k.IBC_ENDWALL_BOLT_L} heads outside",
               (("End-wall D-ring backing plate (ext)", (k.IBC_ENDWALL_BACKING_T, k.IBC_ENDWALL_BACKING_W, k.IBC_ENDWALL_PLATE_H),
                 len(k.IBC_ENDWALL_PLATED_YDS)),), _kg(k.IBC_ENDWALL_BACKING_W * k.IBC_ENDWALL_PLATE_H, k.IBC_ENDWALL_BACKING_T)),
        Member("End-wall bolt crush sleeve", f"{fmt_in(k.WALL_SLEEVE_OD)} OD DOM tube", "steel",
               f"{fmt_num(k.IBC_ENDWALL_SLEEVE_L)} mm", 2 * len(k.IBC_ENDWALL_PLATED_YDS),
               "one per end-wall D-ring bolt, across the end-wall corrugation hollow; cut each to the MEASURED depth (ibc-wall-sleeve)",
               (), _kg(_ring(k.WALL_SLEEVE_OD, k.WALL_SLEEVE_ID), k.IBC_ENDWALL_SLEEVE_L), False),
        Member("WH wall-bolt crush sleeve", f"{fmt_in(k.WALL_SLEEVE_OD)} OD DOM tube", "steel",
               f"{fmt_num(k.WALL_SLEEVE_L)} mm", 2 * g["n_bars"],
               f"{fmt_dia(k.WALL_SLEEVE_OD)}/{fmt_dia(k.WALL_SLEEVE_ID)} (1in × 0.188in wall); one per WH through-bolt, across the corrugation "
               "hollow (plate → sleeve → wall sheet); cut each to the MEASURED hollow depth (ibc-wall-sleeve)", (), _kg(_ring(k.WALL_SLEEVE_OD, k.WALL_SLEEVE_ID), k.WALL_SLEEVE_L), False),
        Member("Walkway cantilever arm", f"{fmt_in(k.RWK_ARM_W)[:-2]}×{fmt_in(k.RWK_AH)} bar ({fmt_num(k.RWK_ARM_W)}×{fmt_num(k.RWK_AH)})", A36, f"{fmt_num(g['arm_L'])} mm",
               g["n_arms"], "solid bar; tip at the inner long beam → the CJ end-plate; 2 half-lap notches (frame Sheet 5); "
               "counted in the walkway weight", (), _kg(k.RWK_ARM_W * k.RWK_AH, g["arm_L"]), False),
        Member("CJ end-plate", f"{fmt_in(k.IBC_CJ_PLATE_T)} plate", A36, "×".join(fmt_num(v) for v in g["cj_ep"][:2]) + f" mm × {fmt_in(k.IBC_CJ_PLATE_T)}",
               g["n_arms"], f"welded to the arm end (W8); 2× Ø{fmt_num(k.M12_CLR_D)} on the CL (frame Sheet 5)",
               (("RWk CJ end-plate*", g["cj_ep"], g["n_arms"]),), _kg(g["cj_ep"][0] * g["cj_ep"][1], k.IBC_CJ_PLATE_T), False),
        Member("CJ rear backing plate", f"{fmt_in(k.IBC_CJ_PLATE_T)} plate", A36, "×".join(fmt_num(v) for v in g["cj_bp"][:2]) + f" mm × {fmt_in(k.IBC_CJ_PLATE_T)}",
               g["n_arms"], f"behind the front upright, rests on the bottom-ring X-rail, its post-side bottom edge chamfered {k.CJ_BACK_CHAMFER} mm × 45° over the W1 weld; 2× Ø{fmt_num(k.M12_CLR_D)} (frame Sheet 5)",
               (("RWk CJ backing plate*", g["cj_bp"], g["n_arms"]),), _kg(g["cj_bp"][0] * g["cj_bp"][1], k.IBC_CJ_PLATE_T), False),
        Member("CJ crush sleeve", f"{fmt_in(k.IBC_CJ_SLEEVE_OD)} OD DOM tube", "steel", f"{fmt_num(g['cj_sleeve_L'])} mm",
               g["n_cj_bolts"], f"{fmt_dia(k.IBC_CJ_SLEEVE_OD)}/{fmt_dia(k.IBC_CJ_SLEEVE_ID)} (1in × 0.188in wall, the WH sleeve stock); inside the front "
               "upright on each CJ bolt, cut to the upright's inside bore (walkway-arm-sleeves)",
               (), _kg(_ring(k.IBC_CJ_SLEEVE_OD, k.IBC_CJ_SLEEVE_ID), k.IBC_CJ_SLEEVE_L), False),
    ]


M12_KG = 0.10            # one M12 bolt + nut + washers
BC_SCREW_KG = 0.01       # one #12-14 × ¾in self-drilling screw
WELD_ALLOW = 1.08        # weld metal + primer on the steel


def mat_kg():
    """Rubber friction pads: every pad at every tote interface (section × length × IBC_MAT_RHO)."""
    return k.IBC_MAT_N_STRIPS * k.IBC_MAT_STRIP_L * k.IBC_MAT_STRIP_W * k.IBC_MAT_T * 1e-9 * k.IBC_MAT_RHO


def frame_steel_kg():
    """Cut-member steel in the restraint frame: Σ qty × section × length × RHO_STEEL (ribbon cross-beams and the
    purchased lashing rings excluded)."""
    return sum(m.qty * m.kg for m in members() if m.frame and m.kg)


def frame_weight_kg():
    """IBC restraint-frame weight: the cut-list steel + its hardware (FA2 foot + WH wall + end-wall D-ring M12s, BC-C + BC-W bar
    self-drillers, BC-U cleat self-drillers), plus the weld/primer allowance, plus the friction mats. The weight analysis and frame Sheet 7 both
    read this."""
    g = geometry()
    n_m12 = len(g["foot_bolts"]) + 2 * g["n_bars"] + 2 * len(k.IBC_ENDWALL_PLATED_YDS)
    n_scr = g["n_bars"] * (2 * k.IBC_BC_SCREW_N + k.IBC_BU_N)
    return (frame_steel_kg() + n_m12 * M12_KG + n_scr * BC_SCREW_KG) * WELD_ALLOW + mat_kg()


def cut_list():
    """Return the cut members as rows: (item, section/plate, material, cut_size, qty, note)."""
    return [m[:6] for m in members()]


TUBE_STICK_FT = 20     # Metal Supermarkets' longest tube length is 240in, so the 0.120 tube is bought in 20 ft sticks
SAW_KERF = 3           # mm per cut, for nesting the pieces into sticks


def nest(pieces, stick_mm, kerf=SAW_KERF):
    """First-fit-decreasing: the cut lengths packed into sticks of `stick_mm`; returns the per-stick piece lists."""
    sticks = []
    for L in sorted(pieces, reverse=True):
        assert L + kerf <= stick_mm, f"a {L:.0f}mm piece does not fit a {stick_mm:.0f}mm stick"
        for st in sticks:
            if sum(st) + kerf * (len(st) + 1) + L <= stick_mm:
                st.append(L)
                break
        else:
            sticks.append([L])
    return sticks


def stock_summary():
    """(section, cut pieces mm, stick length ft) per linear section, for ordering."""
    g = geometry()
    shs = [g["upright_L"]] * 4 + [g["rail_yd_L"]] * 3 + [g["rail_x_L"]] * 4
    bars = [g["near_bar_L"]] * (g["n_bars"] // 2) + [g["far_bar_L"]] * (g["n_bars"] // 2)
    return [
        (f"{fmt_num(g['S'])}×{fmt_num(g['S'])}×3 SHS (uprights + rings)", shs, TUBE_STICK_FT),
        (f"{fmt_tube(k.IBC_FRONT_BAR_W, g['bar_d'], k.IBC_FRONT_BAR_T)} RHS (front bars)", bars, TUBE_STICK_FT),
        ("1×1×3/16 angle (rear-panel brackets; bracket-angle-stock)", [REAR_BRK_H] * g["n_rear_brk"], 5),
        ("1-1/4×1-1/4×3/16 angle (side-panel brackets; side-bracket-angle)", [SIDE_BRK_H] * g["n_side_brk"], 3),
        (f"{RIBBON_BAR[0]}×{RIBBON_BAR[1]} flat bar (ribbon cross-beams)", [g["ribbon_L"]] * g["n_ribbon"], 3),
        (f"{fmt_shape(k.RWK_ARM_W, k.RWK_AH)} solid bar (walkway cantilever arms)", [g["arm_L"]] * g["n_arms"], 3),
    ]


def stick_count(section_prefix):
    """Sticks to buy for the stock_summary() section whose label starts with `section_prefix` (parts.py reads this)."""
    for sec, pieces, ft in stock_summary():
        if sec.startswith(section_prefix):
            return len(nest(pieces, ft * MM_PER_FT))
    raise KeyError(section_prefix)


def render_md():
    lines = ["| Member | Section / plate | Material | Cut size | Qty | Note |",
             "|--------|-----------------|----------|----------|-----|------|"]
    for item, sec, mat, size, qty, note in cut_list():
        lines.append(f"| {item} | {sec} | {mat} | {size} | {qty} | {note} |")
    lines.append("")
    lines.append(f"**Stock (buy sticks; nested first-fit with a {SAW_KERF}mm kerf per cut):**")
    lines.append("")
    lines.append("| Section | Total cut length | Sticks | Nesting |")
    lines.append("|---------|------------------|--------|---------|")
    for sec, pieces, stick in stock_summary():
        L = sum(pieces)
        nested = nest(pieces, stick * MM_PER_FT)
        lay = "; ".join(" + ".join(f"{q}× {v:,}" for v, q in Counter(round(p) for p in st).items()) for st in nested)
        lines.append(f"| {sec} | {L / 1000:.2f} m ({L / MM_PER_FT:.1f} ft) | {len(nested)} × {stick} ft ({stick * 12} in) | {lay} |")
    return "\n".join(lines)


ARM_PART = "RWk center cantilever Yd"    # ibc_cantilever_arms() segment names: "<ARM_PART><yd> full|notch"


def _model_inventory():
    """Build the 3D frame + corridor metal in-process and count every drawn part as
    (name, sorted bbox dims rounded to 0.1 mm, is_steel)."""
    import generate_corridor_water_panel as cp
    import tbs_draw as draw
    import generate_walkway_model as wm
    inv = Counter()
    inv.pos = {"sub_plate": [], "foot_bolts": [], "rings": [], "arms": Counter()}   # as-built locations the drawings dimension
    orig = {n: getattr(draw, n) for n in ("ruby_box", "ruby_prism", "ruby_cylinder")}
    wm_box = wm.ruby_box

    def _key(name, dims, color):
        return (name, tuple(sorted(round(d, 1) for d in dims)) if dims else None, color == draw.C_STEEL and not name.startswith(("Spine cleat screw", "Clip block back screw")))   # wood screws, not frame steel

    def box(name, x, y, z, w, d, h, *a, **kw):
        if name.startswith(ARM_PART):                 # the solid arm is built as notched X-segments: sum them per arm
            inv.pos["arms"][name.split()[3]] += w
        else:
            inv[_key(name, (w, d, h), kw.get("color"))] += 1
        if name == "Floor-anchor sub-plate":
            inv.pos["sub_plate"].append((x, y))
        if name == "Lash ring 3028T31 clip":
            inv.pos["rings"].append(round(y + d / 2, 1))
        return orig["ruby_box"](name, x, y, z, w, d, h, *a, **kw)

    def prism(name, pts, z, h, *a, **kw):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        inv[_key(name, (max(xs) - min(xs), max(ys) - min(ys), h), kw.get("color"))] += 1
        return orig["ruby_prism"](name, pts, z, h, *a, **kw)

    def cyl(name, cx, cy, cz, radius, height, *a, **kw):
        inv[_key(name, None, kw.get("color"))] += 1
        if name == "Foot→plate bolt M12":
            inv.pos["foot_bolts"].append((cx, cy))
        return orig["ruby_cylinder"](name, cx, cy, cz, radius, height, *a, **kw)

    draw.ruby_box, draw.ruby_prism, draw.ruby_cylinder = box, prism, cyl
    wm.ruby_box = box
    try:
        cp.frame()
        cp.tote_restraint()
        cp.support_boards()
        cp.ribbon_supports()
        wm.ibc_cantilever_arms()
    finally:
        for n, f in orig.items():
            setattr(draw, n, f)
        wm.ruby_box = wm_box
    return inv


def check_against_model():
    """Compare every cut-list member's size + quantity with the 3D builders (built in-process).
    Returns a list of problem strings — empty when the cut list matches the model."""
    inv = _model_inventory()
    import generate_corridor_water_panel as cp
    problems, claimed = [], Counter()
    problems += [f"ibc_layout.{n} {v} ≠ the 3D builder's {getattr(cp, n)}" for n, v in vars(A).items() if n.isupper() and getattr(cp, n, v) != v]
    g = geometry()
    if abs(g["near_bar_L"] - g["far_bar_L"]) > 0.05:
        problems.append(f"front bars: near {g['near_bar_L']:g} ≠ far {g['far_bar_L']:g} — the cut list carries one length")
    for m in members():
        for name, dims, n in m.model:
            want = tuple(sorted(round(d, 1) for d in dims)) if dims else None
            hits = [(key, c) for key, c in inv.items()
                    if (key[0].startswith(name[:-1]) if name.endswith("*") else key[0] == name)]
            got = sum(c for key, c in hits if dims is None or key[1] == want)
            for key, c in hits:
                if dims is None or key[1] == want:
                    claimed[key] += c
            if got != n:
                seen = ", ".join(f"{c}× {key[1]}" for key, c in hits) or "none"
                problems.append(f"{m.item}: cut list {n}× {name} {want or ''} — 3D has {got} matching (3D: {seen})")
    arms = sorted(round(v, 1) for v in inv.pos["arms"].values())
    if arms != [round(g["arm_L"], 1)] * g["n_arms"]:
        problems.append(f"walkway cantilever arms: cut list {g['n_arms']}× {fmt_num(g['arm_L'])} mm — 3D builds {arms}")
    rings = sorted(set(inv.pos["rings"]))
    if rings != sorted(float(y) for y in k.IBC_LASH_RING_YDS):
        problems.append(f"lashing-ring Yd stations: IBC_LASH_RING_YDS {k.IBC_LASH_RING_YDS} ≠ 3D {rings}")
    if len(inv.pos["sub_plate"]) == 1:
        ox, oy = inv.pos["sub_plate"][0]
        built = sorted((round(x - ox, 1), round(y - oy, 1)) for x, y in inv.pos["foot_bolts"])
        if built != sorted(g["foot_bolts"]):
            problems.append(f"sub-plate FA2 holes: cut list {sorted(g['foot_bolts'])} ≠ 3D {built}")
    for key, c in inv.items():
        if key[2] and claimed[key] < c:
            problems.append(f"3D steel part not in the cut list: {c - claimed[key]}× {key[0]} {key[1]}")
    return problems


def inject():
    md = render_md()
    with open(REPORT, encoding="utf-8") as fh:
        txt = fh.read()
    block = f"<!-- BEGIN cutlist -->\n{md}\n<!-- END cutlist -->"
    if "<!-- BEGIN cutlist -->" not in txt:
        print("no <!-- BEGIN cutlist --> marker in the report — add the section first")
        return 1
    txt = re.sub(r"<!-- BEGIN cutlist -->.*?<!-- END cutlist -->", lambda _m: block, txt, flags=re.S)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"injected cut list into {os.path.relpath(REPORT)}")
    return 0


if __name__ == "__main__":
    if "--inject" in sys.argv:
        sys.exit(inject())
    if "--check" in sys.argv:
        probs = check_against_model()
        for p in probs:
            print("  ✗ " + p)
        print("✓ IBC cut list matches the 3D model" if not probs else f"✗ {len(probs)} cut-list ↔ 3D mismatch(es)")
        sys.exit(1 if probs else 0)
    print(render_md())
