#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_ibc_frame_drawing.py  —  TBS-001 IBC Support Frame Fabrication Drawings

Seven-sheet fabrication drawing set for the welded 2×2×0.120in steel (A500)
IBC stacking frame.  Shows frame structure only — no IBCs, plumbing, or
other container equipment.

Sheet 1 — Front Elevation (looking +X toward sealed end; near/pinhole wall at right, far wall at left)
Sheet 2 — Side Elevation (looking along Yd from near wall)
Sheet 3 — Plan View (looking down at platform level)
Sheet 4 — Fabrication Details: retaining-bar ends (wall hanger + bar→upright L-cleat)
Sheet 5 — Walkway cantilever arm fabrication
Sheet 6 — Weld map (W1–W7)
Sheet 7 — Member cut list + stock summary
Sheet 8 — Fabrication Details: lash rings + corridor-panel brackets (rear, side)
Sheet 9 — Datums + tolerances, corner-joint weld (W1), material + fabrication notes

Each sheet includes dimensional callouts and assembly detail insets.

Frame concept (ibc-reconfig-v2 — restraint-only deep 4-leg box):
  The 1000L caged totes DIRECT-STACK cage-on-cage (68mm ceiling headroom, no load-bearing
  deck), so the frame only RESTRAINS.  It is a DEEP 4-LEG BOX at the corridor mouth:
  a FRONT upright pair (X4673) + a BACK pair 450mm behind (X5123), each column at
  Yd 1046/1266, tied by butt-jointed top + bottom rings.  Each of the 4 legs is
  anchored to the floor by a foot plate that runs from the leg's tote-side face inboard only and bolts
  (2× M12 in its corridor-side tab, FA2) to a corridor-only floor-anchor sub-plate self-tapped into the
  cross-members (FA1); nothing reaches under a bottom-tote pallet, and the front feet clear the tray.  The box carries the Corridor pump panel +
  drain-riser spine on its BACK uprights.  Transport restraint is by front retaining
  8 bars (2/tier at IBC_BAR_ZS) whose wall ends drop into wall-hanger L-cleats through-
  bolted to exterior backing plates, plus weld-on ring lashing.  Geometry matches the 3D
  cp.frame() (generate_corridor_water_panel.py).

  rev 12: the right walkway's 2 support arms cantilever off the corridor uprights
  (at Yd 1046/1266) and project off the FRONT of the frame toward the walkway —
  drawn here (Sheets 2 + 3) as the walkway-support brackets that attach to this
  frame.  Geometry single-sourced with the 3D models via the RWK_* constants
  (ibc_cantilever_arms() in generate_walkway_model.py).
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

from tbs_constants import WALL_SLEEVE_OD, IBC_CJ_SLEEVE_OD, IBC_CJ_SLEEVE_ID, IBC_CJ_SLEEVE_L, IBC_BOTTLE_TOP_Z, IBC_BAR_ZS, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T
from tbs_constants import IBC_FRONT_BAR_PROUD, IBC_BAR_PACKER_T
from tbs_constants import C_WID, C_HGT, IBC_COL_X, IBC_W, IBC_D, IBC_H_1000, IBC_H_STK_1000, BLUE_IBC_Y, IBC_FAR_Y, IBC_PALLET_H, IBC_CAGE_TUBE_D, IBC_CAGE_RAIL_W, IBC_CAGE_INSET, IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y, IBC_VALVE_Z, IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, IBC_FOOT_BOLT_EDGE, FLOOR_PLATE_T, IBC_FOOT_BOLT_D, IBC_FOOT_BOLT_PCD, IBC_FOOT_BOLT_N, IBC_FRONT_FOOT_DX, IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, PANEL_FRAME_TOP_Z, WALKWAY_H, WALKWAY_GRATE_T, CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR, IBC_FRAME_RHS, DIAGRAMS_DIR
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock, fmt_shape, fmt_tube, wood_screw_shank
from tbs_constants import (WALL_T, IBC_FRAME_T, IBC_FRONT_RAIL_H, IBC_FRONT_RAIL_W, IBC_LASH_RING_YDS, IBC_LASH_RING_BAR_Z, IBC_CJ_PLATE_T, IBC_CJ_PLATE_W, IBC_CJ_BACK_W,
                           IBC_CJ_PLATE_DROP, IBC_WH_BOLT_L, IBC_CJ_BOLT_L, IBC_WELD_LEG, M12_CLR_D, M12_D,
                           M12_HEAD_AF, M12_HEAD_H, M12_WASHER_OD, M12_WASHER_T, M12_SPLIT_OD, M12_SPLIT_T, M12_NUT_AF, M12_NUT_H,
                           WALL_SLEEVE_L, WALL_BOLT_HEAD_SHIMS, CONTAINER_CORRUGATION_DEPTH, CONTAINER_WALL_SHEET_T)
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_CL, C_DIM, C_STEEL
from tbs_constants import SMS14_L, WS8_L
from tbs_constants import DRING_3028T31_WLL_LB, STEEL_ANGLE_LEG, STEEL_ANGLE_T, SP1_HOLE_IN, W7_PLY_CHAMFER, CJ_BACK_CHAMFER, STRAP_ASSY_WLL_KG, STRAP_ASSY_WLL_LB, IBC_CEILING_CLEARANCE_MM
from tbs_constants import (IBC_Z0_BOT, IBC_Z0_TOP, IBC_FRAME_TOP_Z, IBC_MAT_T, IBC_MAT_STRIP_W, IBC_MAT_STRIP_L, IBC_MAT_PAD_XS, IBC_BC_SCREW_D,
                           IBC_BC_SCREW_L, IBC_BC_SCREW_HEAD_D, IBC_BC_SCREW_HEAD_H, IBC_BC_SCREW_N, IBC_MAT_N_STRIPS)
from tbs_constants import (RWK_X_L, RWK_X_R, RWK_X_UP, RWK_BEARER_XS, RWK_BEARER_W, RWK_ARM_BOT, RWK_ARM_TOP, RWK_ARM_W,
                           RWK_AH, RWK_J6_EP_H, RWK_J6_BOLT_ZS, RWK_HL_TIP, RWK_HL_POST, RWK_HL_SCREW_D, RWK_HL_SCREW_L, RWK_HL_SCREW_HEAD_D)
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
import generate_corridor_water_panel as cwp                    # noqa: E402  (rear-panel bracket heights + chase — single source)
from generate_ibc_plate_schedule import TAB_HOLE_D, BACK_BOLT_PITCH, fastener   # noqa: E402
import ibc_frame_cutlist                                       # noqa: E402  (member cut list — same source as the report's cutlist block)
import ibc_frame_load as fl                                    # noqa: E402  (walkway-arm notch moments)
WH_BACK = f"{fmt_in(ibc_frame_cutlist.EXT_PLATE_T)} × {fmt_in(ibc_frame_cutlist.k.IBC_WH_BACKING_W)} flat bar × {fmt_num(ibc_frame_cutlist.geometry()['wh_plate_h'])}mm"   # wall-hanger exterior backing (cut list)

TOTAL_SHEETS = 9

# ── Palette ──────────────────────────────────────────────────────────────────
C_FRAME  = "#606068"       # frame RHS steel (darker)
C_WELD   = "#C04040"       # weld symbols
C_BOLT   = "#3A3A42"       # bolt heads / nuts (dark)
C_DETAIL = "#E8E0D8"       # detail inset background

# ── Frame constants ──────────────────────────────────────────────────────────
FRAME_RHS  = IBC_FRAME_RHS   # section size: 2×2×0.120in steel SHS (#26)
RHS_IN     = fmt_tube(IBC_FRAME_RHS, IBC_FRAME_RHS, IBC_FRAME_T, mm=False)
FRAME_T    = IBC_FRAME_T   # RHS wall thickness
FRAME_FOOTPRINT_W = C_WID  # 2362mm wall-to-wall
FRAME_FOOTPRINT_D = cwp.DEPTH   # depth along X — deep 4-leg box (front uprights → back pair)

# Derived positions (Yd, container coordinates)
NEAR_COL_R = BLUE_IBC_Y + IBC_D       # 1046 — near corridor edge
FAR_COL_L  = IBC_FAR_Y                # 1316 — far corridor edge
CORRIDOR_W = FAR_COL_L - NEAR_COL_R   # 270mm

# Corridor post Yd positions (inner faces, where IBC column meets corridor)
POST_NEAR_YD = NEAR_COL_R             # 1046
POST_FAR_YD  = FAR_COL_L - FRAME_RHS  # 1266

# Heights (ibc-reconfig-v2: 1000L direct-stack, restraint-only frame)
Z0_BOT     = IBC_Z0_BOT                # bottom-tier tote base (on its floor friction mat)
PLATFORM_Z = IBC_Z0_TOP                # top-tier tote base: direct-stack junction (on the mat over the lower cage, no deck)
STACK_Z    = IBC_H_STK_1000            # stack top (2 totes + 2 mat layers)
TOP_Z      = IBC_FRAME_TOP_Z           # restraint frame top (frame-bound — it does not follow the mats)
BAR_STOCK  = fmt_tube(IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T)   # front retaining bar RHS
C_MAT      = "#2B2B2B"                 # rubber friction mat

# Frame X positions (frame-local, 0 = front/IBC-corridor mouth). Deep 4-leg box: a
# FRONT pair (X4654) + a BACK pair 450mm behind (X5104), tied by top + bottom rings.
FX_FRONT = 0
FX_BAR = FX_FRONT - IBC_FRONT_BAR_PROUD      # front-bar front face: 1/4in proud of the upright front face
FX_BACK  = FRAME_FOOTPRINT_D          # 450 — back upright pair
FX_MID   = FRAME_FOOTPRINT_D // 2     # legacy alias (unused)
FX_POSTS = [FX_FRONT, FX_BACK]        # front + back upright stations

# Anti-rotation lip
LIP_H = 40    # height above platform
LIP_T = 5     # thickness (steel plate)

# Weld-on lashing ring (McMaster 3028T31): 1½in ID × ½in thick, integral weld base
RING_ID    = 38.1
RING_T     = 12.7
RING_WLL_LB = DRING_3028T31_WLL_LB
RING_BASE_W, RING_BASE_T = 21, 10   # integral weld base, as drawn (schematic — no McMaster base drawing on file)
C_SEAL     = "#2E6B3A"     # exterior wall-bolt sealant bead
SEAL_LEG   = 3             # sealant fillet, drawn
LASH_RING_YDS = IBC_LASH_RING_YDS   # ring Yd stations on the top tier's lower bar (2 per bar)
N_LASH_RINGS  = ibc_frame_cutlist.N_LASH_RINGS

# Access gate
GATE_H      = 300
GATE_BOLT_D = 12
GATE_BOLT_N = 4


# ── Right-walkway cantilever arm (rev12) ──────────────────────────────────────
# The right walkway is carried by 2 arms that cantilever off the corridor uprights
# (at Yd = POST_NEAR_YD / POST_FAR_YD) and reach inward to the walkway long beams.
# Drawn here as the walkway-support brackets that ATTACH TO this frame.
FRAME_X0_GLOBAL = cwp.FRONT_X                      # frame-local X=0 = the front uprights' front face (= RWK_X_UP)
TOTE_X_L    = IBC_COL_X - FRAME_X0_GLOBAL          # tote front face, frame-local (the bars fill the gap)
ARM_X_TIP_L = RWK_X_L - FRAME_X0_GLOBAL            # arm tip at the walkway's inner long beam
ARM_Z0      = RWK_ARM_BOT                          # arm bottom Z (the 1in bar hangs below the top)
ARM_Z1      = WALKWAY_H - WALKWAY_GRATE_T           # arm top Z (= grate bottom, 115)
ARM_W       = RWK_ARM_W                            # 2×1 solid steel bar
ARM_YDS     = (CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR - IBC_FRAME_RHS)  # 1046, 1266 (= POST_NEAR/FAR_YD)
C_ARM       = "#9098A0"                            # walkway-steel (distinct from frame)
ARM_EP_T, ARM_EP_W = IBC_CJ_PLATE_T, IBC_CJ_PLATE_W   # CJ end-plate thickness (X) / width (Yd) — as ibc_cantilever_arms (ep_t, ep_w)
ARM_EP_Z0 = RWK_ARM_TOP - IBC_CJ_PLATE_DROP           # CJ end-plate bottom Z — as ibc_cantilever_arms (ep_bz)
ARM_EP_Z1 = ARM_EP_Z0 + RWK_J6_EP_H                    # end-plate top Z (= the rear backing plate's top)
ARM_BP_Z0 = cwp.FRAME_BASE_Z + IBC_FRAME_RHS           # rear backing plate bottom: rests on the bottom-ring X-rail
CJ_GRIP   = 2 * ARM_EP_T + IBC_FRAME_RHS               # CJ bolt grip: end-plate + upright + backing plate
ZN_WASHER = (M12_WASHER_OD, M12_WASHER_T)
CJ_NUT    = (M12_NUT_AF, M12_NUT_H)
WH_HEAD_SHIM = WALL_BOLT_HEAD_SHIMS * M12_WASHER_T   # shim washers under the WH bolt head (exterior) — the M12×75 tail inside matches the M12×70's

# Floor flange foot (under each corridor upright)
FOOT_PLATE   = IBC_FOOT_PLATE     # 150mm along X
FOOT_PLATE_D = IBC_FOOT_PLATE_D   # 100mm along Yd — upright + corridor-side tab
FOOT_PLATE_T = IBC_FOOT_PLATE_T
PT           = FLOOR_PLATE_T       # floor-anchor sub-plate (strongback) thickness — the feet SIT ON it, so the
                                   # upright base rises by PT and the post is cut shorter by PT (frame top fixed)
FOOT_BOLT_D  = IBC_FOOT_BOLT_D    # M12
FOOT_BOLT_PCD = IBC_FOOT_BOLT_PCD # 100mm X pitch of the bolt pair
FOOT_BOLT_N  = IBC_FOOT_BOLT_N    # 2 per foot
BASE_Z       = cwp.FRAME_BASE_Z   # upright + bottom-ring base: floor → sub-plate (PT) → foot plate → upright
TEK_L        = 3.5 * 25.4         # FA1 #14 × 3½in self-driller (ibcf-floor-tek), from the sub-plate top down

# Weld marks counted from the frame (the schedule on Sheet 6): every ring rail is welded at both ends; the FRONT
# bottom rail is the narrowed 3/4 × 1-1/2in bar (W9), the other 7 rails are 2in SHS (W1).
N_RING_RAIL_ENDS = 2 * 2 * 4                       # 2 rings × 4 rails × 2 ends
N_W9 = 2                                           # front bottom rail, both ends
N_W1 = N_RING_RAIL_ENDS - N_W9
N_BAR = ibc_frame_cutlist.geometry()["n_bars"]

# Wall hanger + bar-end L-cleats — the cut list's mirrors of the 3D tote_restraint() (policed by its --check)
HANGER_T, EXT_T, CLEAT_T = ibc_frame_cutlist.HANGER_T, ibc_frame_cutlist.EXT_PLATE_T, ibc_frame_cutlist.CLEAT_T
WH_BOLT_BELOW, WH_BOLT_ABOVE, WH_EDGE = ibc_frame_cutlist.WH_BOLT_BELOW, ibc_frame_cutlist.WH_BOLT_ABOVE, ibc_frame_cutlist.WH_EDGE
WH_PLATE_H = ibc_frame_cutlist.geometry()["wh_plate_h"]
WH_SEAT_END = ibc_frame_cutlist.WH_SEAT_END
CLEAT_LEN_C, CLEAT_FP_LEN_C = ibc_frame_cutlist.CLEAT_LEN_C, ibc_frame_cutlist.CLEAT_FP_LEN_C
SCREW_YD_C, SCREW_YD_W, SCREW_CLR = ibc_frame_cutlist.SCREW_YD_C, ibc_frame_cutlist.SCREW_YD_W, ibc_frame_cutlist.SCREW_CLR
BC_SCREW = f"#12-14 × {fmt_in(IBC_BC_SCREW_L)} hex-washer-head self-driller (#3 point)"
BC_PLATE = f"{fmt_in(CLEAT_T)} ({fmt_num(CLEAT_T)}mm)"
BAR_TOTE_GAP = TOTE_X_L - (FX_BAR + IBC_FRONT_BAR_D)  # bar back face → tote face

# ── IBC anatomy derived heights ─────────────────────────────────────────────
# (base constants imported from tbs_constants.py)
IBC_BOTTLE_TOP = IBC_BOTTLE_TOP_Z                # bottle top surface (the top cap sits on it, under the rail)
IBC_BOTTLE_BASE = IBC_PALLET_H                   # bottle starts at pallet top

# Ghost IBC colors
C_PALLET  = "#8B7355"    # pallet base (wood/steel brown)
C_BOTTLE  = "#B8D4E8"    # HDPE bottle (translucent blue)
C_CAGE    = "#707070"    # galvanized cage wire


# ═══════════════════════════════════════════════════════════════════════════════
# Helper — draw a filled RHS cross-section (cut view)
# ═══════════════════════════════════════════════════════════════════════════════
def _rhs_rect(ax, x, y, w, h, *, fc=C_FRAME, lw=1.5, zo=5,
              alpha=0.7, hatch=None):
    """Draw a filled rectangle representing an RHS member in elevation."""
    ax.add_patch(Rectangle(((x), (y)), (w), (h),
                            fc=fc, ec=C_OUT, lw=lw, zorder=zo,
                            alpha=alpha, hatch=hatch))


def _weld_tick(ax, x, y, *, side='right', size=8, zo=10):
    """Draw a small fillet weld symbol (V-tick) at a joint."""
    s = size
    if side == 'right':
        ax.plot([(x), (x + s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x + s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'left':
        ax.plot([(x), (x - s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'up':
        ax.plot([(x), (x + s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'down':
        ax.plot([(x), (x + s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)


# ═══════════════════════════════════════════════════════════════════════════════
# Standard fastener-in-section symbols (bolt / countersunk+captive-nut / break line)
# ═══════════════════════════════════════════════════════════════════════════════
C_SHANK = "#D8D8DC"


def _csk_captive(ax, x, y, *, wood_th=40, d=11, zo=9):
    """A countersunk machine screw driven from a WOOD face (at x, going +x through wood_th) into a
    captive tee-nut drawn as a RECTANGLE flush on the back face — per the ply-mount convention."""
    ax.fill([x, x, x + d, x + d], [y - d, y + d, y + d*0.35, y - d*0.35], color=C_BOLT, zorder=zo+1)   # CSK head sunk in the wood
    ax.add_patch(Rectangle((x, y - d*0.3), wood_th, d*0.6, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=zo))    # shank through wood
    ax.add_patch(Rectangle((x + wood_th, y - d), 9, 2*d, fc=C_BOLT, ec=C_OUT, lw=0.9, zorder=zo+1))     # captive tee-nut RECTANGLE on the back


def _break(ax, x, y0, y1, *, amp=8, zo=11):
    """A jagged (zig-zag) break line across a member — diagrammatic 'member continues'."""
    import numpy as _np
    ys = _np.linspace(y0, y1, 9)
    xs = [x + (amp if i % 2 else -amp) for i in range(len(ys))]
    xs[0] = xs[-1] = x
    ax.plot(xs, ys, color=C_OUT, lw=1.1, zorder=zo)


# ═══════════════════════════════════════════════════════════════════════════════
# Floor flange foot helpers (anchor each corridor upright to the container floor)
# ═══════════════════════════════════════════════════════════════════════════════
def _foot_elev(ax, x0, w, *, zo=7):
    """Welded floor foot in elevation (edge-on), spanning x0..x0+w and sitting ON the floor-anchor sub-plate
    (drawn once per view by `_subplate_elev`): sub-plate 0..PT, foot PT..BASE_Z, upright from BASE_Z."""
    _rhs_rect(ax, x0, PT, w, FOOT_PLATE_T, fc=C_STEEL, lw=1.4, zo=zo)


def _foot_bolt_heads(ax, xs, *, zo=8):
    """FA2 M12 bolt heads (side-on) on the foot top, at each along-view position in xs."""
    for xx in xs:
        ax.add_patch(Rectangle((xx - M12_HEAD_AF / 2, BASE_Z), M12_HEAD_AF, M12_HEAD_H, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=zo))


def _foot_yd(post_yd):
    """Yd span of a foot: from the upright's OUTER (tote-side) face, inboard through the corridor-side
    tab — nothing reaches under a bottom-tote pallet.  Returns (yd0, yd1, bolt-row yd)."""
    if post_yd < C_WID / 2:
        return post_yd, post_yd + FOOT_PLATE_D, post_yd + FOOT_PLATE_D - IBC_FOOT_BOLT_EDGE
    y1 = post_yd + FRAME_RHS
    return y1 - FOOT_PLATE_D, y1, y1 - FOOT_PLATE_D + IBC_FOOT_BOLT_EDGE


def _subplate_elev(ax, x0, x1, *, zo=6):
    """The ONE floor-anchor sub-plate (strongback) under all the feet, lying on the floor (Z0..PT); winged
    TEKs self-tap it into the cross-members (FA1).  Container-dependent length."""
    _rhs_rect(ax, x0, 0, x1 - x0, PT, fc=C_STEEL, lw=1.2, zo=zo)                              # sub-plate on the floor
    n = max(3, round((x1 - x0) / 95))
    for i in range(n):                                                                       # winged TEKs: plate → floor/members
        xx = x0 + (i + 0.5) * (x1 - x0) / n
        ax.plot([xx, xx], [PT, PT - TEK_L], color=C_BOLT, lw=1.4, zorder=zo + 1)
        ax.plot(xx, PT - TEK_L, 'v', color=C_BOLT, ms=3.5, mew=0, zorder=zo + 1)


def _subplate_x():
    """Frame-local X span of the sub-plate: front foot's −X edge → back foot's +X edge + 30mm."""
    return (FX_FRONT + FRAME_RHS / 2 + IBC_FRONT_FOOT_DX - FOOT_PLATE / 2,
            FX_BACK + FRAME_RHS / 2 + FOOT_PLATE / 2 + 30)


def _foot_plan(ax, cx, post_yd, *, zo=7):
    """Floor foot in plan: 150mm (X) × upright+tab (Yd), with the 2 bolts in the corridor-side tab."""
    y0, y1, by = _foot_yd(post_yd)
    ax.add_patch(Rectangle((cx - FOOT_PLATE / 2, y0), FOOT_PLATE, y1 - y0,
                           fc=C_STEEL, ec=C_OUT, lw=1.2, alpha=0.5, zorder=zo))
    for dx in (-FOOT_BOLT_PCD / 2, FOOT_BOLT_PCD / 2):
        ax.plot((cx + dx), by, 'o', color=C_OUT, ms=4, mfc='white', mew=1.2, zorder=zo + 1)


# ═══════════════════════════════════════════════════════════════════════════════
# Ghost IBC helpers — show cage/pallet anatomy as context for frame interface
# ═══════════════════════════════════════════════════════════════════════════════
def _ghost_ibc_elev(ax, yd, z_base, width, *, label="", zo=2.5, valve="face", label_x=None):
    """Draw a ghost IBC in elevation view showing pallet, bottle, cage anatomy, on its friction mat.

    yd      — left edge Yd position
    z_base  — bottom of pallet (Z0_BOT for the bottom tier, PLATFORM_Z for the top tier)
    width   — IBC width in this view direction (IBC_D for front, IBC_W for side)
    """
    # Friction mat pads under the pallet runners (2 seen end-on looking along X; 3 along the tote looking along Yd)
    strips = (((0, IBC_MAT_STRIP_W), (width - IBC_MAT_STRIP_W, IBC_MAT_STRIP_W)) if width == IBC_D
              else tuple((px, IBC_MAT_STRIP_L) for px in IBC_MAT_PAD_XS))     # end-on: 2 runner pads · side-on: 3 pads
    for off, w in strips:
        ax.add_patch(Rectangle((yd + off, z_base - IBC_MAT_T), w, IBC_MAT_T, fc=C_MAT, ec=C_MAT, lw=0.5, alpha=0.7,
                               zorder=zo + 0.4))
    # Pallet base
    ax.add_patch(Rectangle(((yd), (z_base)),
                            (width), (IBC_PALLET_H),
                            fc=C_PALLET, ec=C_CAGE, lw=0.8, alpha=0.15,
                            zorder=zo))
    # Fork pocket slots (2 openings on each side)
    fork_w = width * 0.25
    for fx_off in [width * 0.15, width * 0.60]:
        ax.add_patch(Rectangle(((yd + fx_off), (z_base + 20)),
                                (fork_w), (IBC_PALLET_H - 40),
                                fc=BG, ec=C_CAGE, lw=0.4, alpha=0.3,
                                zorder=zo + 0.1))

    # HDPE bottle (inner container)
    bottle_z = z_base + IBC_BOTTLE_BASE
    bottle_top = z_base + IBC_BOTTLE_TOP
    bottle_h = bottle_top - bottle_z
    bi = IBC_BOTTLE_INSET_Y if width == IBC_D else IBC_BOTTLE_INSET_X
    ax.add_patch(Rectangle(((yd + bi), (bottle_z)),
                            (width - 2 * bi), (bottle_h),
                            fc=C_BOTTLE, ec=C_CAGE, lw=0.5, alpha=0.12,
                            zorder=zo + 0.2))

    # Cage top rail
    rail_z = z_base + IBC_H_1000 - IBC_CAGE_RAIL_W
    ax.add_patch(Rectangle(((yd), (rail_z)),
                            (width), (IBC_CAGE_RAIL_W),
                            fc=C_CAGE, ec=C_CAGE, lw=0.8, alpha=0.2,
                            zorder=zo + 0.3))

    # Cage corner tubes (shown as vertical strips at edges)
    ci = IBC_CAGE_INSET
    for tube_yd in [yd + ci, yd + width - ci]:
        ax.add_patch(Rectangle(((tube_yd - IBC_CAGE_TUBE_D / 2),
                                 (z_base + IBC_PALLET_H - 28)),
                                (IBC_CAGE_TUBE_D),
                                (IBC_H_1000 - IBC_PALLET_H + 28),
                                fc=C_CAGE, ec=C_CAGE, lw=0.6, alpha=0.15,
                                zorder=zo + 0.3))

    # Cage horizontal mid-rail (wire mesh represented by a single mid line)
    mid_z = z_base + IBC_PALLET_H + (IBC_H_1000 - IBC_PALLET_H) / 2
    ax.plot([(yd + ci), (yd + width - ci)],
            [(mid_z), (mid_z)],
            color=C_CAGE, lw=0.5, alpha=0.25, zorder=zo + 0.2)

    # Outlet valve is centered on the 1,000mm (walkway, -X) face: face-on when
    # looking along X, on the -X edge when looking along Yd.
    valve_y = yd + width / 2 if valve == "face" else yd + IBC_CAGE_INSET
    ax.add_patch(Circle(((valve_y), (z_base + IBC_VALVE_Z)),
                         (15), fc=C_CAGE, ec=C_CAGE, lw=0.8,
                         alpha=0.25, zorder=zo + 0.4))

    # Label
    if label:
        ax.text((yd + width / 2) if label_x is None else label_x, (z_base + IBC_H_1000 / 2), label,
                ha="center", va="center", fontsize=5.5, color=C_CAGE,
                alpha=0.5, **FONT, zorder=zo + 0.5)


def _ghost_ibc_plan(ax, x, yd, w, d, *, label="", zo=2.5):
    """Draw a ghost IBC in plan view showing pallet footprint, cage tubes,
    and bottle outline.

    x, yd — bottom-left corner in plan coordinates
    w     — width along X axis
    d     — depth along Yd axis
    """
    # Pallet footprint
    ax.add_patch(Rectangle(((x), (yd)), (w), (d),
                            fc=C_PALLET, ec=C_CAGE, lw=0.8, alpha=0.08,
                            zorder=zo))

    # Bottle outline (inset from pallet)
    bx, by = IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y
    ax.add_patch(Rectangle(((x + bx), (yd + by)),
                            (w - 2 * bx), (d - 2 * by),
                            fc=C_BOTTLE, ec=C_CAGE, lw=0.5, alpha=0.08,
                            zorder=zo + 0.2))

    # Cage corner tubes (4 circles at corners)
    ci = IBC_CAGE_INSET
    r = IBC_CAGE_TUBE_D / 2
    for cx, cy in [(x + ci, yd + ci),
                   (x + w - ci, yd + ci),
                   (x + ci, yd + d - ci),
                   (x + w - ci, yd + d - ci)]:
        ax.add_patch(Circle(((cx), (cy)), (r),
                             fc=C_CAGE, ec=C_CAGE, lw=0.6,
                             alpha=0.25, zorder=zo + 0.3))

    # Pallet runner lines (2 runners along X, typical for US format)
    for runner_yd in [yd + d * 0.25, yd + d * 0.75]:
        ax.plot([(x + 20), (x + w - 20)],
                [(runner_yd), (runner_yd)],
                color=C_PALLET, lw=1.5, alpha=0.2, zorder=zo + 0.1)

    ax.add_patch(Circle(((x), (yd + d / 2)), (15), fc=C_CAGE, ec=C_CAGE, lw=0.8,
                         alpha=0.25, zorder=zo + 0.4))

    if label:
        ax.text((x + w / 2), (yd + d / 2), label,
                ha="center", va="center", fontsize=5.5, color=C_CAGE,
                alpha=0.5, **FONT, zorder=zo + 0.5)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Front Elevation
#
# Looking along X toward the sealed end wall.  Shows full container width
# (Yd axis horizontal, Z axis vertical).  Frame members and ghost IBC
# outlines showing cage/pallet anatomy.
#
# Visible members:
#   - 2 corridor uprights (front bay, cut section)
#   - 3 transverse beams per level (near col, corridor, far col)
#   - Wall brackets at near and far walls
#   - Anti-rotation lip on platform
#   - D-ring lashing points
#   - Access gates on corridor face
#   - Ghost IBC outlines showing pallet/cage/bottle interface
#   - Behind: mid and back bay uprights shown dashed
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():
    """Sheet 1 — Front elevation of IBC support frame."""

    YD_LO = -330
    YD_HI = FRAME_FOOTPRINT_W + 300
    Z_NOTES = -430                     # notes block top: BELOW the diagram (house convention — drawing on top, notes at the bottom)
    Z_LO  = -900
    Z_HI  = TOP_Z + 200

    fig, ax = plt.subplots(figsize=(20, 22))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.invert_xaxis()   # looking +X toward sealed end -> near/pinhole wall at right
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Title ────────────────────────────────────────────────────────────────
    ax.text((FRAME_FOOTPRINT_W * 0.5), (TOP_Z + 540),
            "FRONT ELEVATION — LOOKING +X TOWARD SEALED END (NEAR/PINHOLE WALL AT RIGHT, FAR WALL AT LEFT)",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Ghost IBC outlines (cage/pallet anatomy) — v2 layout: Brown/Waste bottom,
    #    Blue on top; DIRECT-STACK so the top tier sits at the junction (no deck). ──
    plat_top = PLATFORM_Z                       # top tier bears on the lower tote's cage through its mat
    _ghost_ibc_elev(ax, BLUE_IBC_Y, Z0_BOT, IBC_D,
                    label="IBC-3\n(BROWN, BOT NEAR)")
    _ghost_ibc_elev(ax, IBC_FAR_Y, Z0_BOT, IBC_D,
                        label="IBC-4\n(WASTE, BOT FAR)")
    # Top tier (direct-stack)
    _ghost_ibc_elev(ax, BLUE_IBC_Y, plat_top, IBC_D,
                    label="IBC-1\n(BLUE, TOP NEAR)")
    _ghost_ibc_elev(ax, IBC_FAR_Y, plat_top, IBC_D,
                        label="IBC-2\n(BLUE, TOP FAR)")

    # ── Front pair of the deep 4-leg box — two full-height corridor uprights.
    #    A matching BACK pair sits FRAME_FOOTPRINT_D behind (occluded in this front view). ──
    for uyd in (POST_NEAR_YD, POST_FAR_YD):
        _rhs_rect(ax, uyd, BASE_Z, FRAME_RHS, TOP_Z - BASE_Z, alpha=0.85, hatch="///")   # stands on the foot plate (on the sub-plate)

    # Rings tie the near & far uprights across the corridor: the top ring (2in SHS); at the bottom the narrowed FRONT
    # rail (a 3/4 × 1-1/2in bar, W9), with the BACK bottom rail (2in SHS) seen above it, behind.
    ring_y0, ring_w = POST_NEAR_YD + FRAME_RHS, POST_FAR_YD - (POST_NEAR_YD + FRAME_RHS)
    _rhs_rect(ax, ring_y0, TOP_Z - FRAME_RHS, ring_w, FRAME_RHS, fc=C_FRAME, alpha=0.7, lw=1.2, zo=6)
    _rhs_rect(ax, ring_y0, BASE_Z, ring_w, FRAME_RHS, fc=C_FRAME, alpha=0.25, lw=0.8, zo=5)          # back bottom rail (behind)
    _rhs_rect(ax, ring_y0, BASE_Z, ring_w, IBC_FRONT_RAIL_H, fc=C_STEEL, alpha=0.9, lw=1.2, zo=6)    # front bottom rail (3/4 × 1-1/2in bar on edge)

    # Floor feet on the ONE floor-anchor sub-plate — corridor-only, between the uprights' outer faces. Each foot's FA2
    # bolt pair sits in its corridor-side tab (the X pair overlaps in this view).
    _subplate_elev(ax, POST_NEAR_YD, POST_FAR_YD + FRAME_RHS)
    for uyd in (POST_NEAR_YD, POST_FAR_YD):
        y0, y1, by = _foot_yd(uyd)
        _foot_elev(ax, y0, y1 - y0)
        _foot_bolt_heads(ax, (by,))

    # Direct-stack junction line (top tier on its mat over the lower cage — no deck).
    for col_l, col_r in [(BLUE_IBC_Y, NEAR_COL_R), (IBC_FAR_Y, IBC_FAR_Y + IBC_D)]:
        ax.plot([(col_l), (col_r)], [(PLATFORM_Z)] * 2,
                color=C_OUT, lw=2.0, zorder=8)

    # Front retaining bars — TWO per tote face (upper + lower), 4 levels total (loaded-transport case).
    # Each bar butts the upright's OUTSIDE face (NEAR_COL_R / FAR_COL_L) at its corridor end and the wall hanger's
    # inside plate at its wall end.
    # Container side walls — full-height ghost of the wall envelope (same light rendering as the IBC totes)
    for wall_yd, din in ((0, +1), (C_WID, -1)):
        ax.add_patch(Rectangle((min(wall_yd, wall_yd - din * WALL_T), 0), WALL_T, C_HGT,
                               fc=C_CAGE, ec=C_CAGE, lw=0.8, alpha=0.15, zorder=1))
    for bz in IBC_BAR_ZS:
        for y0, y1 in ((HANGER_T, NEAR_COL_R), (FAR_COL_L, C_WID - HANGER_T)):
            _rhs_rect(ax, y0, bz, y1 - y0, IBC_FRONT_BAR_W,
                      fc=C_STEEL, alpha=0.55, lw=1.0, zo=9)
    # Wall hangers: the bar's wall end drops into an L-cleat (horizontal leg the bar sits on + front plate on the bar
    # front, 2 self-drillers through the front plate into the bar's front wall, BC-W), welded to an INSIDE plate.
    # That inside plate + an OUTSIDE backing plate clamp the container wall with 2× M12 (WH) through-bolts run
    # HORIZONTALLY through both plates (head out, nut in) — the full stack is Sheet 4 Detail A.
    def _seg(a, b, z0, h, **kw):
        ax.add_patch(Rectangle((min(a, b), z0), abs(b - a), h, **kw))

    def _screws_end_on(y_end, din, offs, zc):
        """The BC self-drillers seen head-on (along X): a washer-head circle each, `offs` from the L's anchored end."""
        for off in offs:
            ax.add_patch(Circle((y_end + din * off, zc), IBC_BC_SCREW_HEAD_D / 2, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=13))

    def _wall_hanger(wall_yd, din, bz):
        wo = wall_yd - din * WALL_T                    # wall OUTER face (the wall envelope)
        hf = wo - din * EXT_T                          # backing-plate outer face = WH head bearing face
        ipf = wall_yd + din * HANGER_T                 # INSIDE plate inner face
        z0 = bz - WH_BOLT_BELOW - WH_EDGE              # both plates' bottom
        _seg(wo, hf, z0, WH_PLATE_H, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8)                             # OUTSIDE backing plate
        _seg(wall_yd, ipf, z0, WH_PLATE_H, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8)                       # INSIDE plate
        lend = wall_yd + din * WH_SEAT_END
        _seg(ipf, lend, bz - CLEAT_T, CLEAT_T, fc=C_FRAME, ec=C_OUT, lw=0.9, zorder=8)                   # L horizontal leg (bar sits on it)
        _seg(ipf, lend, bz - CLEAT_T, IBC_FRONT_BAR_W + CLEAT_T, fc=C_FRAME, ec=C_OUT, lw=0.9, alpha=0.45, zorder=11)   # L front plate (bar FRONT)
        for zz in (bz - WH_BOLT_BELOW, bz + IBC_FRONT_BAR_W + WH_BOLT_ABOVE):                           # 2× WH, head out / nut in
            hb = hf - din * WH_HEAD_SHIM                                                                 # head bears on the shims
            _seg(hb, hb + din * IBC_WH_BOLT_L, zz - M12_D / 2, M12_D, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=12)
            _seg(hb, hb - din * M12_HEAD_H, zz - M12_HEAD_AF / 2, M12_HEAD_AF, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=13)
            _seg(ipf, ipf + din * M12_NUT_H, zz - M12_NUT_AF / 2, M12_NUT_AF, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=13)
        _screws_end_on(ipf, din, SCREW_YD_W, bz + IBC_FRONT_BAR_W / 2)                                  # BC-W self-drillers, head-on
    for bz in IBC_BAR_ZS:
        _wall_hanger(0, +1, bz)
        _wall_hanger(C_WID, -1, bz)
    for ydh in LASH_RING_YDS:    # weld-on lashing rings on the top tier's lower bar (2 per bar) — matches 3D
        ax.add_patch(Circle(((ydh), (IBC_LASH_RING_BAR_Z + IBC_FRONT_BAR_W / 2)), (RING_ID + RING_T) / 2,
                            fc="none", ec=C_STEEL, lw=2.0, zorder=11))

    # ── Each bar's CORRIDOR-END connection (BC-C): the L-cleat's front plate runs on across the upright's front face and
    #    is welded there along its top + bottom edges (W3); 2 self-drillers fix it to the bar.  (Details on Sheet 4.)
    for bz in IBC_BAR_ZS:
        bmid = bz + IBC_FRONT_BAR_W / 2
        # near at NEAR_COL_R (leg runs −Yd toward the wall), far at FAR_COL_L (leg runs +Yd toward the wall)
        for post_face, din in ((NEAR_COL_R, -1), (FAR_COL_L, +1)):
            legx = min(post_face, post_face + din * CLEAT_LEN_C)
            fpx = min(post_face - din * FRAME_RHS, post_face + din * CLEAT_LEN_C)
            ax.add_patch(Rectangle((legx, bz - CLEAT_T), CLEAT_LEN_C, CLEAT_T, fc=C_FRAME, ec=C_OUT, lw=0.9, zorder=8))      # horizontal leg (under the bar)
            ax.add_patch(Rectangle((fpx, bz - CLEAT_T), CLEAT_FP_LEN_C, IBC_FRONT_BAR_W + CLEAT_T, fc=C_FRAME, ec=C_OUT, lw=0.9,
                                   alpha=0.45, zorder=11))                                                    # front plate (bar + upright FRONT, −X)
            upc = post_face - din * FRAME_RHS / 2                                                             # upright center
            _weld_tick(ax, upc, bz + IBC_FRONT_BAR_W, side='up', size=8)                                     # W3 top edge
            _weld_tick(ax, upc, bz - CLEAT_T, side='down', size=8)                                           # W3 bottom edge
            _screws_end_on(post_face, din, SCREW_YD_C, bmid)                                                  # BC-C self-drillers, head-on

    # ── Weld symbols: W1 top ring + W9 front bottom rail, at each upright's inner face ──
    for wz in (TOP_Z - FRAME_RHS / 2, BASE_Z + IBC_FRONT_RAIL_H / 2):
        _weld_tick(ax, POST_NEAR_YD + FRAME_RHS, wz, side='right')
        _weld_tick(ax, POST_FAR_YD, wz, side='left')

    # ── Centerlines ─────────────────────────────────────────────────────────
    cl_yd = FRAME_FOOTPRINT_W / 2
    ax.plot([(cl_yd), (cl_yd)], [(-210), (TOP_Z + 100)],
            color=C_CL, lw=0.6, ls=(0, (8, 4, 2, 4)), zorder=3)
    ax.text((cl_yd), (TOP_Z + 105), "CL", ha="center", va="bottom",
            fontsize=6, color=C_CL, **FONT)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall width
    draw_dim_h(ax, (0), (FRAME_FOOTPRINT_W), (-185),
               f"{FRAME_FOOTPRINT_W}mm  FRAME WIDTH (WALL-TO-WALL)", fs=6, font=FONT, above=False)

    # Near column
    draw_dim_h(ax, (BLUE_IBC_Y), (NEAR_COL_R), (-145),
               f"{IBC_D}mm  IBC DEPTH", fs=5.5, font=FONT)

    # Corridor
    draw_dim_h(ax, (NEAR_COL_R), (FAR_COL_L), (-145),
               f"{CORRIDOR_W}mm\nCORRIDOR", fs=5.5, font=FONT)

    # Far column
    draw_dim_h(ax, (IBC_FAR_Y), (IBC_FAR_Y + IBC_D), (-145),
               f"{IBC_D}mm  IBC DEPTH", fs=5.5, font=FONT)

    # Heights (right side): direct-stack junction, 2x stack, ceiling clearance.
    dim_yd = IBC_FAR_Y + IBC_D + FRAME_RHS + 80
    draw_dim_v(ax, (dim_yd), (0), (PLATFORM_Z),
               f"{fmt_mm(PLATFORM_Z)} JUNCTION", fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_yd + 60), (0), (STACK_Z),
               f"{fmt_mm(STACK_Z)} 2x STACK\n(incl. 2 mats)", fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_yd + 60), (STACK_Z), (C_HGT),
               f"{fmt_mm(IBC_CEILING_CLEARANCE_MM)}\nCLEARANCE", fs=5.5, right=False, font=FONT)

    # RHS member size
    draw_dim_h(ax, (POST_NEAR_YD), (POST_NEAR_YD + FRAME_RHS),
               (TOP_Z + 60),
               fmt_stock(FRAME_RHS), fs=5.5, font=FONT)

    # IBC anatomy dimensions (left side of near column)
    anat_yd = BLUE_IBC_Y - FRAME_RHS - 90
    draw_dim_v(ax, (anat_yd), (Z0_BOT), (Z0_BOT + IBC_PALLET_H),
               f"{IBC_PALLET_H}mm PALLET", fs=5, font=FONT)
    draw_dim_v(ax, (anat_yd), (Z0_BOT + IBC_PALLET_H), (Z0_BOT + IBC_BOTTLE_TOP),
               f"{IBC_BOTTLE_TOP - IBC_PALLET_H}mm BOTTLE", fs=5, font=FONT)
    draw_dim_v(ax, (anat_yd), (Z0_BOT + IBC_H_1000 - IBC_CAGE_RAIL_W), (Z0_BOT + IBC_H_1000),
               f"{IBC_CAGE_RAIL_W}mm RAIL", fs=5, font=FONT)
    # Valve height (above the tote base)
    draw_dim_v(ax, (anat_yd - 60), (Z0_BOT), (Z0_BOT + IBC_VALVE_Z),
               f"{IBC_VALVE_Z}mm VALVE CL", fs=5, font=FONT)

    # ── Member labels (restraint frame — lighter callouts) ──────────────────
    leader(ax, (NEAR_COL_R + FRAME_RHS / 2), (TOP_Z * 0.7),
           (NEAR_COL_R - 70), (TOP_Z * 0.7 + 30),
           f"DEEP-BOX UPRIGHTS\n{RHS_IN} steel (front pair ×2;\nmatching back pair {fmt_mm(FRAME_FOOTPRINT_D)} behind)",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (POST_NEAR_YD + FRAME_RHS / 2), (PT + FOOT_PLATE_T / 2),
           (POST_NEAR_YD - 70), (-30),
           f"FLOOR FOOT (FA2)\n{fmt_in(FOOT_PLATE)} × {fmt_in(FOOT_PLATE_D)} × {fmt_in(FOOT_PLATE_T)} PLATE, {FOOT_BOLT_N}× M12 IN THE\nCORRIDOR-SIDE TAB TO THE FLOOR-ANCHOR\nSUB-PLATE (FA1 → cross-members) (×4, one per leg)",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    leader(ax, (POST_FAR_YD - FRAME_RHS), (BASE_Z + IBC_FRONT_RAIL_H / 2),
           (FAR_COL_L + 120), (-30),
           f"FRONT BOTTOM RAIL (W9)\n{fmt_in(IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(IBC_FRONT_RAIL_H)} BAR, flush with the uprights' +X face,\nrunning BETWEEN each front foot's 2 bolts",
           color=C_OUT, fs=5.5, ha="right", va="top",
           arrow_style="-|>", font=FONT)

    leader(ax, (NEAR_COL_R - 60), (IBC_BAR_ZS[-1] + FRAME_RHS / 2),
           (NEAR_COL_R - 70), (1800),
           f"FRONT RETAINING BARS (×{N_BAR}, 2/tier)\n{BAR_STOCK} RHS at IBC front\n({fmt_mm(TOTE_X_L)} gap), Z{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]} — slide-stop\n+ weld-on ring lash points (top tier)",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (NEAR_COL_R - 40), (1500 + FRAME_RHS / 2),
           (NEAR_COL_R - 60), (1430),
           f"BC-C CORRIDOR-END L-CLEAT (×{N_BAR})\n{fmt_in(CLEAT_T)} plate L; its front plate laps the upright's\nfront face, welded top + bottom (W3); bar drops in,\n{IBC_BC_SCREW_N}× #12-14 self-drillers into the bar (BC-C)\n— see Sheet 4 Det B / Plate 4",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    leader(ax, (30), (1500 + FRAME_RHS / 2),
           (520), (1700),
           f"WALL HANGER (×{N_BAR}, 1/bar)\nL-cleat welded to the inside plate (W5), bar\nscrewed in ({IBC_BC_SCREW_N}× #12-14, BC-W); the inside +\noutside plates clamp the wall — 2× M12×{IBC_WH_BOLT_L}\n(WH), head out / nut in",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    # ── IBC anatomy labels ──────────────────────────────────────────────────
    leader(ax, (BLUE_IBC_Y + IBC_D * 0.8), (Z0_BOT + IBC_PALLET_H - 20),
           (BLUE_IBC_Y + IBC_D * 0.8 - 70), (Z0_BOT + IBC_PALLET_H + 60),
           f"PALLET BASE\n{IBC_PALLET_H}mm (STEEL/PLASTIC)\nFORK POCKETS",
           color=C_PALLET, fs=5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    # Pull the valve callout into the bottom-tier face just left of the valve
    # (short leader, rule 67), clear above the PALLET BASE callout below it.
    leader(ax, (BLUE_IBC_Y + IBC_D / 2), (Z0_BOT + IBC_VALVE_Z),
           (BLUE_IBC_Y + IBC_D / 2 - 80), (Z0_BOT + IBC_VALVE_Z + 75),
           f"TOTE OUTLET\n(CAPPED)\n{IBC_VALVE_Z}mm above\nthe tote base",
           color=C_CAGE, fs=5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (BLUE_IBC_Y + IBC_CAGE_INSET), (Z0_BOT + IBC_H_1000 - 50),
           (BLUE_IBC_Y + 75), (Z0_BOT + IBC_H_1000 + 100),
           f"CAGE TOP RAIL\n{IBC_CAGE_TUBE_D}mm Ø TUBE\nLASHING STRAP BEARS HERE",
           color=C_CAGE, fs=5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (IBC_FAR_Y + IBC_D / 2),
           (plat_top + IBC_PALLET_H / 2),
           (IBC_FAR_Y + IBC_D * 0.5),
           (plat_top + IBC_PALLET_H / 2 + 140),
           f"UPPER TOTE BEARS ON THE\nLOWER TOTE CAGE THROUGH A\n{fmt_in(IBC_MAT_T)} FRICTION MAT\n(direct stack, no deck)",
           color=C_PALLET, fs=5, ha="center", va="bottom",
           arrow_style="-|>", font=FONT)

    # ── Notes (explanatory; cut list on Sheet 7, fab notes + tolerances on Sheet 9) ──
    notes = [
        "FRONT ELEVATION NOTES:",
        f"1. RESTRAINT, not load-bearing: the totes DIRECT-STACK cage-on-cage on {fmt_in(IBC_MAT_T)} rubber friction mats (one under each tote, floor + between tiers; {fmt_mm(IBC_CEILING_CLEARANCE_MM)} ceiling headroom, no deck between tiers). A DEEP 4-LEG BOX (front + back upright pairs, {FRAME_FOOTPRINT_D}mm apart, tied by top + bottom rings) at the IBC front restrains them.",
        f"2. Front retaining bars (×{N_BAR}, 2/tote face) stop the totes sliding out the front. Each end drops into a {fmt_in(CLEAT_T)} plate L-cleat and is held by {IBC_BC_SCREW_N}× #12-14 self-drillers through its front plate into the bar's front wall: the corridor end on the upright (BC-C, front plate welded to the upright face, W3), the wall end on the wall hanger (BC-W).",
        f"3. IBC anatomy: Basco 275-gal caged tote, {IBC_W}×{IBC_D}×{IBC_H_1000}mm — {IBC_PALLET_H}mm pallet base + HDPE bottle + galvanized wire cage. Brown/Waste bottom, Blue on top.",
        f"4. Cage top rail ({IBC_CAGE_TUBE_D}mm Ø tube) is the highest point; the lashing straps bear on it.",
        f"5. Tote outlet: 2\" NPS male, capped (no factory valve), centered on the {IBC_D:,}mm walkway (−X) face, CL Z={IBC_VALVE_Z}mm above each tote base. Every tote fills and draws by dip tube through its 6\" top cap.",
        f"6. Member cut list: Sheet 7 · lash rings + panel brackets: Sheet 8 · datums + tolerances, fabrication notes, corner-joint weld: Sheet {TOTAL_SHEETS}.",
    ]
    draw_notes(ax, notes, (2500), Z_NOTES, spacing=23,
               fs=7, font=FONT, wrap=205, width=2750)

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="FRONT ELEVATION — FRAME ASSEMBLY",
                scale_note="Axes in mm — VIEW ALONG X",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet1.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Side Elevation
#
# Looking along Yd from the near wall.  Shows frame depth along X
# (horizontal) and height Z (vertical).  One column of the corridor
# structure visible — the other column is directly behind.
#
# Visible:
#   - 3 uprights (front, mid, back) at one corridor edge
#   - 3 levels of longitudinal beams connecting them
#   - Diagonal X-braces in bottom tier bays
#   - Platform surface, anti-rotation lip, rubber mat
#   - D-ring positions
#   - Access gate
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():
    """Sheet 2 — Side elevation of IBC support frame."""

    X_LO = ARM_X_TIP_L - 220           # the walkway arm reaches off the front
    X_HI = TOTE_X_L + IBC_W + 260      # the full tote runs back past the box; height dims beyond it
    Z_NOTES = -430                     # notes block top: BELOW the diagram (house convention — drawing on top, notes at the bottom)
    Z_LO = -1000
    Z_HI = PANEL_FRAME_TOP_Z + 200     # headroom for the top-tier IBC ghost (tops out at STACK_Z, above the frame top)

    fig, ax = plt.subplots(figsize=(20, 19))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((FRAME_FOOTPRINT_D / 2), (PANEL_FRAME_TOP_Z + 560),
            "SIDE ELEVATION — LOOKING ALONG Yd FROM NEAR WALL",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Ghost IBC outlines (cage/pallet anatomy) ──────────────────────────────
    # In side elevation, IBC width = IBC_W along X; the tote front sits TOTE_X_L behind the front uprights' front face
    # (the retaining bars fill that gap) and the tote runs back past the box.  Direct stack: the top tier bears on
    # the lower tote at the junction.
    ibc_x_offset = TOTE_X_L
    plat_top = PLATFORM_Z
    # Bottom tier
    tier_lbl_x = (FX_BACK + FRAME_RHS + TOTE_X_L + IBC_W) / 2      # the open part of the tote, behind the box
    _ghost_ibc_elev(ax, ibc_x_offset, Z0_BOT, IBC_W, valve="edge",
                    label="BOTTOM TIER\n(IBC-3 OR IBC-4)", label_x=tier_lbl_x)
    # Top tier
    _ghost_ibc_elev(ax, ibc_x_offset, plat_top, IBC_W, valve="edge",
                    label="TOP TIER\n(IBC-1 OR IBC-2)", label_x=tier_lbl_x)

    # ── Uprights (deep 4-leg box: front pair + back pair) ───────
    for fx in FX_POSTS:
        _rhs_rect(ax, fx, BASE_Z, FRAME_RHS, TOP_Z - BASE_Z, alpha=0.8)   # stands on the foot plate (on the sub-plate)

    # ── Top + bottom rings tying the front and back uprights (the X-rails, butt-jointed) ──
    for rz in (BASE_Z, TOP_Z - FRAME_RHS):
        _rhs_rect(ax, FX_FRONT + FRAME_RHS, rz, FRAME_FOOTPRINT_D - FRAME_RHS, FRAME_RHS,
                  fc=C_FRAME, alpha=0.5, lw=1.2, zo=4)
    # The FRONT bottom Yd-rail (3/4 × 1-1/2in bar) runs along Yd flush with the front uprights' +X face — end-on, hidden
    # behind the near upright here — between the front foot's two FA2 bolts.
    ax.add_patch(Rectangle((FX_FRONT + FRAME_RHS - IBC_FRONT_RAIL_W, BASE_Z), IBC_FRONT_RAIL_W, IBC_FRONT_RAIL_H,
                           fc="none", ec=C_OUT, lw=1.0, ls=(0, (3, 2)), zorder=9))

    # ── Floor flange feet on the ONE floor-anchor sub-plate (spans front+back feet) + the FA2 bolt heads ──
    _subplate_elev(ax, *_subplate_x())
    for fx in FX_POSTS:
        fcx = fx + FRAME_RHS / 2 + (IBC_FRONT_FOOT_DX if fx == FX_FRONT else 0)
        _foot_elev(ax, fcx - FOOT_PLATE / 2, FOOT_PLATE)
        _foot_bolt_heads(ax, (fcx - FOOT_BOLT_PCD / 2, fcx + FOOT_BOLT_PCD / 2), zo=10)
    leader(ax, (FX_FRONT + FRAME_RHS - IBC_FRONT_RAIL_W / 2), (BASE_Z + IBC_FRONT_RAIL_H),
           (FX_FRONT + FRAME_RHS + 60), (BASE_Z + 150),
           f"FRONT BOTTOM RAIL {fmt_in(IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(IBC_FRONT_RAIL_H)} BAR\n(end-on, hidden) — between the\nfront foot's 2 FA2 bolts (W9)",
           color=C_OUT, fs=5.2, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Direct-stack junction line (top tier on its mat over the lower cage — no deck) ──────
    ax.plot([(ibc_x_offset), (ibc_x_offset + IBC_W)], [(PLATFORM_Z)] * 2,
            color=C_OUT, lw=2.0, zorder=8)

    # ── Front retaining bars (end-on, in front of the totes, all 4 levels) ──────────
    for bz in IBC_BAR_ZS:
        _rhs_rect(ax, FX_BAR, bz, IBC_FRONT_BAR_D, IBC_FRONT_BAR_W,
                  fc=C_STEEL, alpha=0.6, lw=1.0, zo=8)
        # its end L-cleat (end-on): the front plate on the bar's −X face + the leg under it, and a BC self-driller
        ax.add_patch(Rectangle((FX_BAR - CLEAT_T, bz - CLEAT_T), CLEAT_T, IBC_FRONT_BAR_W + CLEAT_T, fc=C_FRAME, ec=C_OUT,
                               lw=0.8, zorder=8.5))
        ax.add_patch(Rectangle((FX_BAR, bz - CLEAT_T), IBC_FRONT_BAR_D, CLEAT_T, fc=C_FRAME, ec=C_OUT, lw=0.8, zorder=8.5))
        ax.add_patch(Rectangle((FX_BAR - CLEAT_T - IBC_BC_SCREW_HEAD_H, bz + (IBC_FRONT_BAR_W - IBC_BC_SCREW_HEAD_D) / 2),
                               IBC_BC_SCREW_HEAD_H, IBC_BC_SCREW_HEAD_D, fc=C_BOLT, ec=C_OUT, lw=0.5, zorder=9))

    # ── W1 ring↔upright welds at each corner (the near and far legs overlap in this along-Yd view) ──
    for rz in (BASE_Z + FRAME_RHS / 2, TOP_Z - FRAME_RHS / 2):        # bottom-ring mid / top-ring mid
        for fx in (FX_FRONT + FRAME_RHS, FX_BACK):                    # front upright inner face / back upright left face
            sd = 'right' if fx < FRAME_FOOTPRINT_D / 2 else 'left'
            for dz in (-15, 15):                                      # 2 ticks — near + far leg (overlap in this view)
                _weld_tick(ax, fx, rz + dz, side=sd, size=6)
    for fx in FX_POSTS:                                               # W2 foot↔upright (2 columns shown; ×4 with near+far)
        _weld_tick(ax, fx + FRAME_RHS + 3, BASE_Z, side='right')
    leader(ax, (FX_FRONT + FRAME_RHS), (TOP_Z - FRAME_RHS / 2),
           (FX_FRONT + FRAME_RHS + 25), (TOP_Z - 150),
           f"W1 (×{N_W1}) — ring-rail ends\n(near+far overlap here)",
           color=C_OUT, fs=5.3, ha="left", va="top", arrow_style="-|>", font=FONT)
    # ── Label the two grey verticals: the deep-box FRONT + BACK upright pairs ──
    leader(ax, (FX_FRONT + FRAME_RHS / 2), (TOP_Z), (FX_FRONT + FRAME_RHS / 2), (TOP_Z + 190),
           "FRONT UPRIGHT\n(×2: near+far)", color=C_DIM, fs=5.0, ha="center", va="bottom",
           arrow_style="-|>", font=FONT)
    leader(ax, (FX_BACK + FRAME_RHS / 2), (TOP_Z), (FX_BACK + FRAME_RHS / 2), (TOP_Z + 190),
           "BACK UPRIGHT\n(×2: near+far)", color=C_DIM, fs=5.0, ha="center", va="bottom",
           arrow_style="-|>", font=FONT)

    # ── Right-walkway cantilever arm (rev12) — attaches to the front corridor
    # upright and projects off the front of the frame toward the walkway.  In side
    # elevation (along Yd) the 2 arms (Yd 1046/1266) overlap into one bar. ──
    _rhs_rect(ax, ARM_X_TIP_L, ARM_Z0, (FX_FRONT - ARM_EP_T) - ARM_X_TIP_L, ARM_Z1 - ARM_Z0,
              fc=C_ARM, alpha=0.9, zo=7)                                              # SOLID arm — ends one end-plate short of the post
    # CJ BEARING-TYPE (matches Sheet 5): an end-plate WELDED to the arm end (post FRONT face, W8) + a REAR backing
    # plate that rests on the bottom-ring X-rail, with 2× M12 through the post ABOVE the arm — each with a flat washer
    # both ends, a crush sleeve inside the post and a split washer + plain nut on the backing plate.
    _rhs_rect(ax, FX_FRONT - ARM_EP_T, ARM_EP_Z0, ARM_EP_T, ARM_EP_Z1 - ARM_EP_Z0, fc=C_STEEL, alpha=0.85, zo=8)      # end-plate (front, welded to arm)
    _rhs_rect(ax, FX_FRONT + FRAME_RHS, ARM_BP_Z0, ARM_EP_T, ARM_EP_Z1 - ARM_BP_Z0, fc=C_STEEL, alpha=0.85, zo=8)     # rear backing plate
    for bz in RWK_J6_BOLT_ZS:                                                        # 2× M12 — HORIZONTAL, both ABOVE the arm
        _rhs_rect(ax, FX_FRONT + FRAME_T, bz - IBC_CJ_SLEEVE_OD / 2, IBC_CJ_SLEEVE_L, IBC_CJ_SLEEVE_OD,
                  fc="#D0D0D8", lw=0.6, alpha=1.0, zo=8.5)                           # crush sleeve inside the post
        fastener(ax, FX_FRONT - ARM_EP_T - M12_WASHER_T, bz, IBC_CJ_BOLT_L, CJ_GRIP, w_head=(ZN_WASHER,),
                 w_nut=(ZN_WASHER,), nut=CJ_NUT)
    _weld_tick(ax, FX_FRONT - ARM_EP_T + 2, ARM_Z1 - 4, side='up', size=6)           # end-plate ↔ arm weld (W8)
    leader(ax, (FX_FRONT - ARM_EP_T - M12_WASHER_T), max(RWK_J6_BOLT_ZS),
           (FX_FRONT - 80), (ARM_Z1 + 250),
           f"CJ (bearing-type): 2× M12×{IBC_CJ_BOLT_L}\nrun THROUGH the post ABOVE\nthe arm → end-plate (front, W8)\n+ rear backing plate\n(see Sheet 5)",
           color=C_OUT, fs=5.2, ha="right", va="bottom", arrow_style="-|>", font=FONT)
    leader(ax, (ARM_X_TIP_L + 40), (ARM_Z1),
           (ARM_X_TIP_L - 10), (ARM_Z1 + 90),
           f"RIGHT-WALKWAY\nCANTILEVER ARM\n{fmt_in(RWK_ARM_W)[:-2]}×{fmt_in(RWK_AH)} SOLID steel bar (×2)\n(see note 5)",
           color=C_ARM, fs=5.5, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Plywood mounting tabs on the BACK upright — the rear-panel brackets that carry the corridor
    #    pump panel (note 5).  RP2: welded to the post (W7); RP1: screw into the rear panel. ──
    for tz in (z + cwp.SHIRT_CLEAT_H / 2 for z in cwp.SHIRT_CLEAT_Z):     # near edge: the shirt spacer-block heights
        ax.add_patch(Rectangle((FX_BACK + cwp.EQT, tz - ibc_frame_cutlist.REAR_BRK_H / 2), STEEL_ANGLE_LEG, ibc_frame_cutlist.REAR_BRK_H, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8))   # leg on the upright face
        ax.add_patch(Circle((FX_BACK + cwp.EQT + STEEL_ANGLE_T / 2, tz), 4, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=9))         # RP1 screw head
        _weld_tick(ax, FX_BACK + cwp.EQT + STEEL_ANGLE_LEG, tz, side='right', size=5)                                       # RP2 weld (W7)
    leader(ax, (FX_BACK + cwp.EQT), 980, (FX_BACK - 350), 880,
           "PLYWOOD MOUNTING TABS (×6)\nrear-panel brackets:\nRP2 welded to the post (W7)\n+ RP1 screw into the\nrear panel — see Sheet 8\nDet C / Plate 5",
           color=C_OUT, fs=5.2, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall depth
    draw_dim_h(ax, (FX_FRONT), (FX_BACK + FRAME_RHS), (-160),
               f"{FRAME_FOOTPRINT_D}mm  FRAME DEPTH", fs=6, font=FONT, above=False)


    # Heights (right side)
    dim_x = TOTE_X_L + IBC_W + 60
    draw_dim_v(ax, (dim_x), (0), (PLATFORM_Z),
               fmt_mm(PLATFORM_Z), fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_x + 60), (PLATFORM_Z), (TOP_Z),
               fmt_mm(TOP_Z - PLATFORM_Z), fs=5.5,
               right=True, font=FONT)
    draw_dim_v(ax, (dim_x + 120), (0), (TOP_Z),
               f"{TOP_Z}mm TOTAL", fs=5.5,
               right=True, font=FONT, lbl_bg=True)

    # ── Member labels ───────────────────────────────────────────────────────
    # Member labels in the open margin in front of the box; the 450mm bay between the posts stays clear.
    leader(ax, (FX_FRONT), (TOP_Z * 0.55),
           (FX_FRONT - 80), (TOP_Z * 0.55 - 40),
           f"DEEP-BOX UPRIGHTS\n{RHS_IN} steel,\nfloor to top (front + back\npair, ×2 across Yd = 4 legs)",
           color=C_OUT, fs=5.5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (FX_BAR - CLEAT_T - IBC_BC_SCREW_HEAD_H), (IBC_BAR_ZS[2] + IBC_FRONT_BAR_W / 2),
           (FX_FRONT - 80), (IBC_BAR_ZS[2] + 160),
           f"FRONT RETAINING BARS\n(end-on, in their L-cleats) —\nZ{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]},\nslide-stop + lashing",
           color=C_OUT, fs=5.5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    # ── Notes ───────────────────────────────────────────────────────────────
    notes = [
        "SIDE ELEVATION NOTES (RESTRAINT-ONLY FRAME):",
        f"1. DEEP 4-LEG BOX at the IBC front: a FRONT upright pair at the corridor mouth + a BACK pair {FRAME_FOOTPRINT_D}mm behind, tied by top + bottom rings. It carries the Corridor pump panel + drain-riser spine on the back uprights; the direct-stacked totes need only restraint.",
        f"2. Totes DIRECT-STACK cage-on-cage, each on a {fmt_in(IBC_MAT_T)} rubber friction mat (bottom tier on its floor mat, top tier at Z{fmt_num(PLATFORM_Z)}; no deck, {fmt_mm(IBC_CEILING_CLEARANCE_MM)} ceiling headroom). Restraint = box + front retaining bars + lashing.",
        f"3. Each upright base (×4): {fmt_in(FOOT_PLATE)} × {fmt_in(FOOT_PLATE_D)} × {fmt_in(FOOT_PLATE_T)} foot plate, {FOOT_BOLT_N}× M12 (corridor-side tab) to the ONE corridor-only floor-anchor sub-plate (self-taps to the cross-members, §3.6); front feet clear the tray.",
        f"4. Front retaining bars (Z{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]}) stop the totes sliding out the front; each wall end drops into its wall-hanger L-cleat (BC-W).",
        f"5. RIGHT-WALKWAY CANTILEVER ARMS: 2× {fmt_shape(RWK_ARM_W, RWK_AH)} SOLID steel bar project off the front to carry the walkway; each bolts to a FRONT box upright through a welded end-plate + rear backing plate (CJ, Sheet 5).",
    ]
    draw_notes(ax, notes, (X_LO + 20), Z_NOTES, spacing=(25),
               fs=6.5, font=FONT, width=(1150), wrap=95)

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="SIDE ELEVATION — DEEP 4-LEG BOX (RESTRAINT)",
                scale_note="Axes in mm — VIEW ALONG Yd",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet2.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Plan View (at platform level)
#
# Looking down.  X horizontal (depth), Yd vertical (width).
# Shows beam layout, corridor opening, wall brackets, anti-rotation lip,
# rubber mat positions, and IBC footprints as ghost outlines.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet3():
    """Sheet 3 — Plan view of IBC support frame at platform level."""

    X_LO = -300
    X_HI = IBC_W + 320                 # totes extend back past the 450mm box, at the corridor mouth
    YD_LO = -750
    YD_HI = FRAME_FOOTPRINT_W + 300

    fig, ax = plt.subplots(figsize=(16, 24))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((YD_LO), (YD_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((IBC_W / 2), (FRAME_FOOTPRINT_W + 200),
            "PLAN VIEW — LOOKING DOWN (DEEP 4-LEG BOX + RETAINING BARS)",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Deep 4-leg box (plan): 4 uprights (front + back × near/far Yd) tied by
    #    top/bottom rings (shown as the box perimeter) + front retaining bars. ──
    near_mat_yd = BLUE_IBC_Y
    far_mat_yd = IBC_FAR_Y
    # ring perimeter (top + bottom rings project together): X-rails front↔back + Yd-rails near↔far
    for post_yd in (POST_NEAR_YD, POST_FAR_YD):
        _rhs_rect(ax, FX_FRONT + FRAME_RHS, post_yd, FRAME_FOOTPRINT_D - FRAME_RHS, FRAME_RHS,
                  fc=C_FRAME, alpha=0.4, lw=1.0, zo=4)
    for fx in FX_POSTS:
        _rhs_rect(ax, fx, POST_NEAR_YD + FRAME_RHS, FRAME_RHS, POST_FAR_YD - (POST_NEAR_YD + FRAME_RHS),
                  fc=C_FRAME, alpha=0.4, lw=1.0, zo=4)
    # 4 uprights at the box corners
    for fx in FX_POSTS:
        for post_yd in (POST_NEAR_YD, POST_FAR_YD):
            _rhs_rect(ax, fx, post_yd, FRAME_RHS, FRAME_RHS,
                      fc=C_FRAME, alpha=0.85, lw=1.4)
    # Front retaining bars run in Yd at the IBC front (wall -> upright per column).
    for y0, y1 in ((HANGER_T, NEAR_COL_R), (FAR_COL_L, FRAME_FOOTPRINT_W - HANGER_T)):
        _rhs_rect(ax, FX_BAR, y0, IBC_FRONT_BAR_D, y1 - y0,
                  fc=C_STEEL, alpha=0.55, lw=1.0)
    # The 1/4in packers between each corridor-end front plate and its upright's front face
    for py0 in (NEAR_COL_R, FAR_COL_L - FRAME_RHS):
        ax.add_patch(Rectangle((FX_BAR, py0), IBC_BAR_PACKER_T, FRAME_RHS, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=6.5))
    # The L-cleat front plates on the bars' −X face: corridor end (BC-C) lapping the upright's front face, wall end (BC-W)
    for fy0, flen in ((NEAR_COL_R - CLEAT_LEN_C, CLEAT_FP_LEN_C), (FAR_COL_L - FRAME_RHS, CLEAT_FP_LEN_C),
                      (HANGER_T, WH_SEAT_END - HANGER_T), (FRAME_FOOTPRINT_W - WH_SEAT_END, WH_SEAT_END - HANGER_T)):
        ax.add_patch(Rectangle((FX_BAR - CLEAT_T, fy0), CLEAT_T, flen, fc=C_FRAME, ec=C_OUT, lw=0.8, zorder=6))
    # The narrowed FRONT bottom rail (3/4 × 1-1/2in bar) lies under the top ring, flush with the uprights' +X face (hidden).
    ax.add_patch(Rectangle((FX_FRONT + FRAME_RHS - IBC_FRONT_RAIL_W, POST_NEAR_YD + FRAME_RHS), IBC_FRONT_RAIL_W,
                           POST_FAR_YD - (POST_NEAR_YD + FRAME_RHS), fc="none", ec=C_OUT, lw=1.0, ls=(0, (3, 2)), zorder=8))

    # ── IBC footprint ghost outlines (with cage/pallet anatomy) ──────────────
    ibc_x = FX_FRONT + TOTE_X_L        # tote front behind the box front (the bars fill the gap); totes extend back
    _ghost_ibc_plan(ax, ibc_x, near_mat_yd, IBC_W, IBC_D,
                    label="IBC PALLET\nFOOTPRINT")
    _ghost_ibc_plan(ax, ibc_x, far_mat_yd, IBC_W, IBC_D,
                    label="IBC PALLET\nFOOTPRINT")

    # ── Corridor opening ────────────────────────────────────────────────────
    corr_x1 = FX_FRONT + FRAME_RHS
    corr_x2 = FRAME_FOOTPRINT_D - FRAME_RHS
    corr_y1 = POST_NEAR_YD + FRAME_RHS
    corr_y2 = POST_FAR_YD
    ax.add_patch(Rectangle(((corr_x1), (corr_y1)),
                            (corr_x2 - corr_x1), (corr_y2 - corr_y1),
                            fc=C_CL, ec="none", alpha=0.06, zorder=3))
    ax.text((FRAME_FOOTPRINT_D / 2), ((corr_y1 + corr_y2) / 2),
            f"CORRIDOR OPENING\n≈{fmt_mm(round(CORRIDOR_W - 2 * FRAME_RHS))} CLEAR",
            ha="center", va="center", fontsize=6, color=C_CL,
            fontweight="bold", **FONT, zorder=10)

    # ── Right-walkway cantilever arms (rev12) — off the corridor uprights ──────
    # Each arm cantilevers off a corridor upright (Yd 1046/1266) toward -X (off the
    # front of the frame) to carry the right walkway's left long beam.
    for post_yd in [POST_NEAR_YD, POST_FAR_YD]:
        ac_y = post_yd + ARM_W / 2
        _rhs_rect(ax, ARM_X_TIP_L, post_yd, (FX_FRONT - ARM_EP_T) - ARM_X_TIP_L, ARM_W,
                  fc=C_ARM, alpha=0.9, zo=7)                                            # solid arm, ends at its end-plate
        _rhs_rect(ax, FX_FRONT - ARM_EP_T, ac_y - ARM_EP_W / 2, ARM_EP_T, ARM_EP_W, fc=C_STEEL, alpha=0.9, zo=8)          # CJ end-plate
        _rhs_rect(ax, FX_FRONT + FRAME_RHS, ac_y - IBC_CJ_BACK_W / 2, ARM_EP_T, IBC_CJ_BACK_W, fc=C_STEEL, alpha=0.9, zo=8)         # rear backing plate
        fastener(ax, FX_FRONT - ARM_EP_T - M12_WASHER_T, ac_y, IBC_CJ_BOLT_L, CJ_GRIP, w_head=(ZN_WASHER,),
                 w_nut=(ZN_WASHER,), nut=CJ_NUT)                                       # the 2 CJ bolts (one above the other) project here
    # Rewrapped to narrow lines (rule 66) + short leader (rule 67) so the block
    # stays in the left margin instead of spilling over the frame footprint.
    leader(ax, (ARM_X_TIP_L + 60), (POST_NEAR_YD + ARM_W / 2),
           (ARM_X_TIP_L - 10), (POST_NEAR_YD - 110),
           f"RIGHT-WALKWAY\nCANTILEVER ARMS (×2)\n{fmt_in(RWK_ARM_W)[:-2]}×{fmt_in(RWK_AH)} SOLID steel bar\n(off-frame, toward −X)",
           color=C_ARM, fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT)

    # ── Floor flange feet (projected, under the 4 box legs: front + back) ────
    # The FRONT feet are shifted OUTBOARD (+X, toward the corridor) by IBC_FRONT_FOOT_DX so the
    # foot plate + its bolts clear the processing-tray basin.
    # The ONE floor-anchor sub-plate footprint (spans all 4 feet), drawn under them.
    _px0, _px1 = _subplate_x()
    _py0, _py1 = POST_NEAR_YD, POST_FAR_YD + FRAME_RHS
    ax.add_patch(Rectangle((_px0, _py0), _px1 - _px0, _py1 - _py0, fc=C_STEEL, ec=C_OUT,
                           lw=1.2, ls=(0, (5, 3)), alpha=0.22, zorder=3))
    leader(ax, _px0, (_py0 + _py1) / 2, _px0 - 120, (_py0 + _py1) / 2 + 140,
           "FLOOR-ANCHOR SUB-PLATE\n(ONE plate, all 4 feet, corridor only;\nself-taps to the cross-members, FA1)",
           color=C_DIM, fs=5, ha="right", va="bottom", arrow_style="-|>", font=FONT)
    for fx in FX_POSTS:
        foot_dx = IBC_FRONT_FOOT_DX if fx == FX_FRONT else 0
        for post_yd in [POST_NEAR_YD, POST_FAR_YD]:
            _foot_plan(ax, fx + FRAME_RHS / 2 + foot_dx, post_yd)
    leader(ax, (FX_FRONT + FRAME_RHS / 2 + IBC_FRONT_FOOT_DX), (_foot_yd(POST_FAR_YD)[0]),
           (FX_FRONT - 40), (POST_FAR_YD + 150),
           f"FRONT FEET OFFSET +{fmt_mm(IBC_FRONT_FOOT_DX)} OUTBOARD\n(clear the processing tray)",
           color=C_OUT, fs=5, ha="right", va="bottom", arrow_style="-|>", font=FONT)
    leader(ax, (FX_FRONT + FRAME_RHS - IBC_FRONT_RAIL_W / 2), (_foot_yd(POST_NEAR_YD)[2]),
           (FX_FRONT + FRAME_RHS + 90), (POST_NEAR_YD - 60),
           f"FRONT BOTTOM RAIL {fmt_in(IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(IBC_FRONT_RAIL_H)} BAR (hidden,\nunder the top ring) — between each\nfront foot's 2 FA2 bolts (W9)",
           color=C_OUT, fs=5, ha="left", va="top", arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall depth
    draw_dim_h(ax, (FX_FRONT), (FRAME_FOOTPRINT_D), (-120),
               f"{FRAME_FOOTPRINT_D}mm  FRAME DEPTH", fs=6, font=FONT)

    # Overall width
    dim_x = IBC_W + 60                 # right of the tote footprints (box is only 450 deep)
    draw_dim_v(ax, (dim_x + 50), (0), (FRAME_FOOTPRINT_W),
               f"{FRAME_FOOTPRINT_W}mm FRAME WIDTH", fs=6, right=True, font=FONT)

    # Near column depth
    draw_dim_v(ax, (dim_x + 80), (BLUE_IBC_Y), (NEAR_COL_R),
               f"{IBC_D}mm", fs=5.5, right=True, font=FONT)

    # Corridor
    draw_dim_v(ax, (dim_x + 80), (NEAR_COL_R), (FAR_COL_L),
               f"{CORRIDOR_W}mm", fs=5.5, right=True, font=FONT)

    # Far column depth
    draw_dim_v(ax, (dim_x + 80), (IBC_FAR_Y), (IBC_FAR_Y + IBC_D),
               f"{IBC_D}mm", fs=5.5, right=True, font=FONT)

    # Front retaining bar depth
    draw_dim_h(ax, (FX_BAR), (FX_BAR + IBC_FRONT_BAR_D),
               (FRAME_FOOTPRINT_W + 80),
               f"{fmt_stock(IBC_FRONT_BAR_D)} BAR", fs=5.5, font=FONT)
    draw_dim_h(ax, (FX_BAR), (FX_FRONT), (FRAME_FOOTPRINT_W + 150),
               f"{fmt_stock(IBC_FRONT_BAR_PROUD)} PROUD (PACKER)", fs=5.5, font=FONT)

    # ── Notes ───────────────────────────────────────────────────────────────
    notes = [
        "PLAN VIEW NOTES (RESTRAINT-ONLY FRAME):",
        f"1. DEEP 4-LEG BOX: 4 uprights (front + back pair, {FRAME_FOOTPRINT_D}mm apart) between Yd {NEAR_COL_R}/{FAR_COL_L} (outer faces) on {fmt_in(FOOT_PLATE)} × {fmt_in(FOOT_PLATE_D)} × {fmt_in(FOOT_PLATE_T)} floor feet ({FOOT_BOLT_N}× M12 each, corridor side), tied by top + bottom rings. It carries the Corridor pump panel + drain-riser spine on the back uprights; the totes need only restraint.",
        f"2. Front retaining bars ({BAR_STOCK} RHS) run in Yd at the IBC front (wall → upright per column), front face flush with the uprights' front face, and stop the totes sliding out the front; each end drops into an L-cleat whose front plate (dark, on the −X face) is screwed to the bar — the corridor end's plate laps the upright and is welded to it (BC-C, W3), the wall end's is on the wall hanger (BC-W).",
        f"3. {CORRIDOR_W}mm plumbing corridor (Yd {NEAR_COL_R}-{FAR_COL_L}) stays clear between the IBC columns.",
        f"4. IBC ghost outline shows pallet footprint (brown), bottle inset (blue), cage corner tubes ({IBC_CAGE_TUBE_D}mm Ø, gray circles). Brown/Waste bottom, Blue top.",
        f"5. RIGHT-WALKWAY CANTILEVER ARMS: 2× {fmt_shape(RWK_ARM_W, RWK_AH)} SOLID steel bar project off the front (−X) to carry the right walkway; each bolts to a FRONT box upright through a welded end-plate + rear backing plate (CJ, Sheet 5).",
        f"6. Cut list: Sheet 7 · lashing-ring details: Sheet 8 · corner-joint weld + tolerances: Sheet {TOTAL_SHEETS}.",
    ]
    draw_notes(ax, notes, (X_LO + 40), (YD_LO + 560), spacing=(22),
               fs=7, font=FONT, width=(X_HI - X_LO - 120), wrap=135)

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, f"SHEET 3 OF {TOTAL_SHEETS}",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="PLAN VIEW — DEEP 4-LEG BOX + RETAINING BARS",
                scale_note="Axes in mm — VIEW LOOKING DOWN",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet3.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet3.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Fabrication Details (Phase D insets: the connections a shop builds from)
# ═══════════════════════════════════════════════════════════════════════════════
def _dcell(ax, x0, y0, w, h, title):
    """A titled detail cell."""
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=C_OUT, lw=1.2, zorder=3))
    ax.text(x0 + 10, y0 + h - 8, title, fontsize=6.6, fontweight="bold", va="top", **FONT, zorder=6)


TB_H_IN = 0.42   # title-block height (in) — the same band on every sheet whatever its height
DET_K = 2.2   # enlargement of the 1:1-style details (data units per mm)


def _detail_wall_hanger(ax, ax0, ay0):
    """Wall hanger section at a WH bolt line (BC-W, W5)."""
    # ── DETAIL A — WALL HANGER (Z–Yd section at a WH bolt line, 1:1-ish): the hanger is BOLTED to the wall through an
    #    inner flat of the corrugated skin — plate → crush sleeve across the hollow → skin → inside plate; the bar
    #    drops into the welded L-cleat and is held by 2 self-drillers through its front plate (BC-W, head-on here). ──
    _dcell(ax, ax0, ay0, 420, 380, f"DETAIL A — WALL HANGER (section, ×{N_BAR})")
    KA = 1.25
    wy, zb = ax0 + 195, ay0 + 148                                  # inside face of the wall skin (Yd 0) / bar seat (Z 0)

    def PA(yd, z):
        return wy + yd * KA, zb + z * KA

    def boxA(y0, y1, z0, z1, **kw):
        (u0, v0), (u1, v1) = PA(y0, z0), PA(y1, z1)
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, **kw))
    CORR, SKIN = CONTAINER_CORRUGATION_DEPTH, CONTAINER_WALL_SHEET_T
    pz0, pz1 = -WH_BOLT_BELOW - WH_EDGE, IBC_FRONT_BAR_W + WH_BOLT_ABOVE + WH_EDGE          # both plates
    wz0, wz1 = pz0 - WH_EDGE, pz1 + WH_EDGE                                              # wall shown past the plates
    bolt_zs = (-WH_BOLT_BELOW, IBC_FRONT_BAR_W + WH_BOLT_ABOVE)
    boxA(-SKIN, 0, wz0, wz1, fc="#B8B8B8", ec=C_OUT, lw=0.8, hatch="////", zorder=5)                           # wall skin (inner flat), cut
    boxA(-CORR, SKIN - CORR, wz0, wz1, fc="none", ec=C_DIM, lw=0.8, ls=(0, (3, 2)), zorder=4)                 # outer flat, beyond
    boxA(-CORR - EXT_T, -CORR, pz0, pz1, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.1, zorder=6)                  # exterior backing plate
    boxA(0, HANGER_T, pz0, pz1, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.1, zorder=6)                           # inside plate
    boxA(HANGER_T, WH_SEAT_END, -CLEAT_T, 0, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.0, zorder=6)              # L horizontal leg (cut)
    boxA(HANGER_T, WH_SEAT_END, -CLEAT_T, IBC_FRONT_BAR_W, fc="none", ec=C_OUT, lw=0.9, ls=(0, (3, 2)), zorder=9)   # L upstand (in front of the cut)
    bar_end = WH_SEAT_END + IBC_FRONT_BAR_W
    (bu0, bv0), (bu1, bv1) = PA(HANGER_T, 0), PA(bar_end, IBC_FRONT_BAR_W)
    _rhs_rect(ax, bu0, bv0, bu1 - bu0, bv1 - bv0, fc=C_FRAME, alpha=0.5, zo=7)                               # bar rests on the L leg, butts the inside plate
    _break(ax, bu1, bv0, bv1)
    _weld_tick(ax, *PA(HANGER_T, -CLEAT_T / 2), side='right', size=5)                                       # L-cleat ↔ inside plate (W5)
    for bz_ in bolt_zs:
        boxA(-CORR, -SKIN, bz_ - WALL_SLEEVE_OD / 2, bz_ + WALL_SLEEVE_OD / 2, fc="#D0D0D8", ec=C_OUT, lw=0.8, zorder=7)   # crush sleeve
        hx_, hy_ = PA(-CORR - EXT_T - M12_WASHER_T - WH_HEAD_SHIM, bz_)
        fastener(ax, hx_, hy_, IBC_WH_BOLT_L, EXT_T + WALL_SLEEVE_L + SKIN + HANGER_T, k=KA, w_head=(ZN_WASHER,) * (1 + WALL_BOLT_HEAD_SHIMS),
                 w_nut=(ZN_WASHER, (M12_SPLIT_OD, M12_SPLIT_T)), nut=(M12_NUT_AF, M12_NUT_H))
        for zz, sz in ((bz_ + M12_WASHER_OD / 2, 1), (bz_ - M12_WASHER_OD / 2, -1)):                          # sealant fillets: head washer + skin hole
            for y_, sy in ((-CORR - EXT_T - M12_WASHER_T, -1), (-SKIN, -1)):
                ax.add_patch(Polygon([PA(y_, zz), PA(y_ + sy * SEAL_LEG, zz), PA(y_, zz + sz * SEAL_LEG)], closed=True,
                                     fc=C_SEAL, ec=C_SEAL, lw=0.5, zorder=12))
    for off in SCREW_YD_W:                                                                                  # BC-W: 2 self-drillers — HEAD-ON
        jbx, jbz = PA(HANGER_T + off, IBC_FRONT_BAR_W / 2)
        ax.add_patch(Circle((jbx, jbz), IBC_BC_SCREW_HEAD_D / 2 * KA, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=10))
    ax.text(*PA(bar_end - IBC_FRONT_BAR_W / 2, IBC_FRONT_BAR_W / 2), "BAR →", fontsize=5.6, ha="center", va="center", **FONT, zorder=8)
    draw_dim_v(ax, wy - 74, PA(0, bolt_zs[0])[1], PA(0, bolt_zs[1])[1], fmt_mm(BACK_BOLT_PITCH), fs=5.6, font=FONT)
    leader(ax, *PA(HANGER_T + M12_WASHER_T + M12_SPLIT_T + M12_NUT_H, bolt_zs[1]), wy + 45, zb + 132,
           f"2× M12×{IBC_WH_BOLT_L} (WH), head\nOUT on washer + {WALL_BOLT_HEAD_SHIMS}\nshims; flat washer, split\nwasher + nut INSIDE", fs=5.0, font=FONT, ha="left", va="bottom")
    leader(ax, *PA(-CORR - EXT_T / 2, pz1 - WH_EDGE * 3), ax0 + 6, zb + 75,
           f"{WH_BACK}\nA36 backing\nplate", fs=5.0, font=FONT, ha="left", va="bottom")
    leader(ax, *PA(-CORR - EXT_T - M12_WASHER_T, bolt_zs[0] - M12_WASHER_OD / 2), ax0 + 6, zb - 15,
           "SEALANT BEAD:\nskin hole +\nhead/washer", fs=5.0, font=FONT, ha="left", va="top")
    leader(ax, *PA(-(CORR + SKIN) / 2, bolt_zs[0] - WALL_SLEEVE_OD / 2), ax0 + 6, ay0 + 52,
           f"CRUSH SLEEVE ×2,\n{fmt_in(WALL_SLEEVE_OD)} OD DOM ×\n{fmt_mm(WALL_SLEEVE_L)}, cut to\nthe hollow", fs=5.0, font=FONT, ha="left", va="top")
    leader(ax, jbx, jbz + IBC_BC_SCREW_HEAD_D / 2 * KA, wy + 62, zb + 68,
           f"{IBC_BC_SCREW_N}× #12-14 × {fmt_in(IBC_BC_SCREW_L)}\nself-drillers (BC-W),\nhead-on: front plate\n→ bar front wall", fs=5.0, font=FONT, ha="left", va="bottom")
    leader(ax, *PA(HANGER_T, -CLEAT_T), wy + 62, zb - 30, "L-cleat ↔ inside\nplate weld (W5)", fs=5.0, font=FONT, ha="left", va="top")
    leader(ax, *PA(-SKIN / 2, pz0 + WH_EDGE), wy + 62, zb - 75, f"wall skin {fmt_mm(SKIN)}\n(inner flat); outer\nflat beyond (dashed)",
           fs=5.0, font=FONT, ha="left", va="top")
    ax.text(wy - 40, ay0 + 8, "OUTSIDE", fontsize=6, ha="center", **FONT)
    ax.text(wy + 70, ay0 + 8, "INSIDE", fontsize=6, ha="center", **FONT)


def _detail_bar_cleat(ax, bx0, by0):
    """Bar→upright L-cleat: end section + front view of the front plate (BC-C, W3)."""
    # ── DETAIL B — BAR→UPRIGHT L-CLEAT (BC-C/W3): an END SECTION looking along the bar (X across) + a FRONT VIEW of the
    #    front plate (looking +X).  The bar drops into the L; its front plate runs on across the upright's front face,
    #    welded there top + bottom (W3); 2 self-drillers through the plate hold the bar.  Nothing passes the bar. ──
    _dcell(ax, bx0, by0, 420, 380, f"DETAIL B — BAR→UPRIGHT L-CLEAT (BC-C/W3, ×{N_BAR})")
    KB = 2.5
    ex, ez = bx0 + 75, by0 + 150                                  # bar FRONT face (X) / bar seat (Z); the upright face is PK behind it

    def PB(x, z):
        return ex + x * KB, ez + z * KB

    def boxB(x0, x1, z0, z1, **kw):
        (u0, v0), (u1, v1) = PB(x0, z0), PB(x1, z1)
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, **kw))
    BW, BD, BT = IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T
    W3 = IBC_WELD_LEG["W3"]
    PK = IBC_BAR_PACKER_T
    up_z0, up_z1 = -CLEAT_T - 3 * W3, BW + 3 * W3                                                     # upright shown past the welds
    boxB(PK, PK + FRAME_RHS, up_z0, up_z1, fc=C_FRAME, ec=C_DIM, alpha=0.18, ls=(0, (4, 3)), lw=1.0, zorder=4)   # upright BEHIND
    boxB(0, PK, -CLEAT_T, BW, fc=C_STEEL, ec=C_DIM, alpha=0.35, ls=(0, (4, 3)), lw=0.9, zorder=4.5)   # 1/4in packer BEHIND
    ax.text(*PB(PK + FRAME_RHS * 0.72, BW * 0.75), "upright\n(behind)", fontsize=5.2, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    boxB(-CLEAT_T, 0, -CLEAT_T, BW, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6)                          # front plate (bar FRONT)
    boxB(0, BD, -CLEAT_T, 0, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6)                                  # horizontal leg (bar sits on it)
    boxB(0, BD, 0, BW, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.2, zorder=5)                             # bar RHS, cut
    boxB(BT, BD - BT, BT, BW - BT, fc=BG, ec=C_OUT, lw=0.8, zorder=5.5)                               # its hollow
    for z, sz in ((BW, 1), (-CLEAT_T, -1)):                                                         # W3 fillets: plate + packer edges → upright face (behind)
        ax.add_patch(Polygon([PB(PK, z), PB(PK - W3, z), PB(PK, z + sz * W3)], closed=True, fc=C_WELD, ec=C_WELD, lw=0.6, zorder=7))
    sz_ = BW / 2                                                                                     # self-driller at the bar mid-height
    boxB(-CLEAT_T - IBC_BC_SCREW_HEAD_H, -CLEAT_T, sz_ - IBC_BC_SCREW_HEAD_D / 2, sz_ + IBC_BC_SCREW_HEAD_D / 2,
         fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=9)                                                       # hex washer head
    boxB(-CLEAT_T, -CLEAT_T + IBC_BC_SCREW_L, sz_ - IBC_BC_SCREW_D / 2, sz_ + IBC_BC_SCREW_D / 2,
         fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=8.5)                                                    # shank: plate → bar front wall
    tx_ = PB(TOTE_X_L - FX_BAR, 0)[0]
    ax.plot([tx_, tx_], [PB(0, up_z0)[1], PB(0, up_z1)[1]], color=C_CAGE, lw=0.8, ls=(0, (6, 3)), zorder=4)
    ax.text(tx_ + 2, PB(0, BW * 0.1)[1], "tote face", fontsize=5, color=C_CAGE, rotation=90, ha="left", va="bottom", **FONT, zorder=8)
    draw_dim_v(ax, PB(-CLEAT_T, 0)[0] - 30, *(PB(0, z)[1] for z in (0, BW)), fmt_stock(BW), fs=5.6, font=FONT)
    leader(ax, *PB(PK - W3 / 2, BW + W3 / 2), bx0 + 10, by0 + 352,
           f"W3: front plate + {fmt_in(PK)}\npacker → upright front face,\n{W3}mm fillet, top + bottom\nedges (2 × {fmt_stock(FRAME_RHS)})",
           fs=5.2, font=FONT, ha="left", va="top")
    leader(ax, *PB(BD / 2, BW - BT / 2), bx0 + 185, by0 + 352,
           "BAR " + BAR_STOCK.replace(" (", "\n(") + f" RHS,\nfront face {fmt_in(PK)} proud of\nthe upright face; its back\n~{BAR_TOTE_GAP:.0f}mm off the tote face",
           fs=5.2, font=FONT, ha="left", va="top")
    leader(ax, *PB(-CLEAT_T - IBC_BC_SCREW_HEAD_H, sz_), bx0 + 10, by0 + 76,
           f"{IBC_BC_SCREW_N}× #12-14 × {fmt_in(IBC_BC_SCREW_L)} hex-\nwasher-head self-drillers\n(#3 point), 15/64in (Ø{SCREW_CLR:.1f})\nin the front plate, into\nthe bar's front wall only",
           fs=5.2, font=FONT, ha="left", va="top")
    leader(ax, *PB(BD * 0.7, -CLEAT_T), bx0 + 225, by0 + 62,
           f"{BC_PLATE}\nPLATE L: leg under\nthe bar + front\nplate (Plate 4)", fs=5.2, font=FONT, ha="left", va="top")
    # FRONT VIEW of the front plate (looking +X): the bar part (L length) + the upright part (W3 top + bottom), the 2 screws
    KF = 1.15
    fx0, fz0 = bx0 + 232, by0 + 150

    def PF(y, z):                                                                                   # y from the plate's wall end
        return fx0 + y * KF, fz0 + (z + CLEAT_T) * KF
    lv = BW + CLEAT_T
    ax.add_patch(Rectangle(PF(CLEAT_LEN_C, -CLEAT_T - 3 * W3), FRAME_RHS * KF, (lv + 6 * W3) * KF, fc=C_FRAME, ec=C_DIM,
                           alpha=0.18, ls=(0, (4, 3)), lw=0.9, zorder=4))                             # upright behind
    ax.add_patch(Rectangle(PF(0, -CLEAT_T), CLEAT_FP_LEN_C * KF, lv * KF, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))
    for z in (-CLEAT_T, BW):                                                                         # W3 along the upright part
        ax.plot([PF(CLEAT_LEN_C, z)[0], PF(CLEAT_FP_LEN_C, z)[0]], [PF(0, z)[1]] * 2, color=C_WELD, lw=2.6, zorder=8)
    for off in SCREW_YD_C:
        ax.add_patch(Circle(PF(CLEAT_LEN_C - off, BW / 2), IBC_BC_SCREW_HEAD_D / 2 * KF, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=9))
    ax.text(fx0 + CLEAT_FP_LEN_C * KF / 2, PF(0, BW)[1] + 44, "FRONT VIEW (looking +X)", fontsize=5.4, ha="center",
            fontweight="bold", **FONT, zorder=8)
    ax.text(*PF(CLEAT_LEN_C / 2, BW * 0.2), "on the bar", fontsize=4.8, ha="center", color=C_DIM, **FONT, zorder=8)
    ax.text(*PF(CLEAT_LEN_C + FRAME_RHS / 2, BW * 0.2), f"on the {fmt_in(IBC_BAR_PACKER_T)}\npacker +\nupright", fontsize=4.8, ha="center", color=C_DIM, **FONT, zorder=8)
    ztop = PF(0, BW)[1]
    s1, s2 = (PF(CLEAT_LEN_C - o, 0)[0] for o in sorted(SCREW_YD_C, reverse=True))
    draw_dim_h(ax, s1, s2, ztop + 10, fmt_mm(abs(SCREW_YD_C[1] - SCREW_YD_C[0])), fs=5, font=FONT)
    draw_dim_h(ax, s2, PF(CLEAT_LEN_C, 0)[0], ztop + 10, fmt_mm(min(SCREW_YD_C)), fs=5, font=FONT)
    zbot = PF(0, -CLEAT_T)[1]
    draw_dim_h(ax, PF(0, 0)[0], PF(CLEAT_LEN_C, 0)[0], zbot - 10, fmt_mm(CLEAT_LEN_C), fs=5, font=FONT, above=False)
    draw_dim_h(ax, PF(CLEAT_LEN_C, 0)[0], PF(CLEAT_FP_LEN_C, 0)[0], zbot - 10, fmt_stock(FRAME_RHS), fs=5, font=FONT, above=False)
    draw_dim_h(ax, PF(0, 0)[0], PF(CLEAT_FP_LEN_C, 0)[0], zbot - 30, f"{fmt_mm(CLEAT_FP_LEN_C)} FRONT PLATE", fs=5, font=FONT, above=False)


def _detail_lash_rings(ax, lx0, ly0, letter):
    """Front-bar lash rings: end section + near-bar face elevation (W4)."""
    # ── DETAIL C — FRONT-BAR LASH RINGS: base on the bar's FRONT face at mid-height (as the 3D); 2 per bar, top tier only ──
    _dcell(ax, lx0, ly0, 400, 380, f"DETAIL {letter} — LASH RINGS (2/bar, top tier, ×{N_LASH_RINGS}, W4)")
    KC = 1.8
    sx0, sz0 = lx0 + 75, ly0 + 175                                 # END SECTION: bar front face (X) / bar bottom (Z)
    BW, BD = IBC_FRONT_BAR_W, IBC_FRONT_BAR_D
    rb_w, rb_t = RING_BASE_W, RING_BASE_T
    ax.add_patch(Rectangle((sx0, sz0), BD * KC, BW * KC, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.2, zorder=5))          # bar, end section
    ax.add_patch(Rectangle((sx0 - rb_t * KC, sz0 + (BW - rb_w) / 2 * KC), rb_t * KC, rb_w * KC, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=6))   # weld base on the FRONT face
    ax.add_patch(Rectangle((sx0 - (rb_t + RING_T) * KC, sz0 + (BW / 2 - RING_ID - RING_T) * KC), RING_T * KC,
                           (RING_ID + 2 * RING_T) * KC, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=6))                    # ring, folded down (edge-on)
    for zz, sd in ((sz0 + (BW - rb_w) / 2 * KC, 'down'), (sz0 + (BW + rb_w) / 2 * KC, 'up')):
        _weld_tick(ax, sx0 - rb_t * KC / 2, zz, side=sd, size=5)                                                    # W4 base ↔ bar front face
    ax.text(sx0 + BD * KC / 2, sz0 + (BW / 2 - RING_ID - RING_T) * KC - 10, "END SECTION", fontsize=5.2, ha="center", va="top", **FONT)
    ax.text(sx0 + BD * KC + 4, sz0 + BW * KC + 8, "+X (tote) →", fontsize=4.8, ha="left", color=C_DIM, **FONT)
    leader(ax, sx0 - rb_t * KC / 2, sz0 + (BW + rb_w) / 2 * KC, lx0 + 12, ly0 + 345,
           f"base FILLET {IBC_WELD_LEG['W4']}mm\nALL-AROUND to the bar\nFRONT face (W4)", fs=5.4, font=FONT, ha="left", va="top")
    # FACE ELEVATION of the near bar (the far bar mirrors it) — Yd stations not to scale
    KE = 1.0
    fx0_, fx1_ = lx0 + 140, lx0 + 360
    fz0 = ly0 + 200

    def fx(yd):
        return fx0_ + (yd - HANGER_T) * (fx1_ - fx0_) / (NEAR_COL_R - HANGER_T)
    _rhs_rect(ax, fx0_, fz0, fx1_ - fx0_, BW * KE, fc=C_FRAME, alpha=0.5, zo=5)
    ax.text((fx0_ + fx1_) / 2, fz0 + BW * KE + 34, "NEAR BAR — FRONT FACE", fontsize=5.2, ha="center", **FONT, zorder=8)
    for yd in LASH_RING_YDS[:2]:
        rx = fx(yd)
        ax.add_patch(Rectangle((rx - rb_w / 2 * KE, fz0 + (BW - rb_w) / 2 * KE), rb_w * KE, rb_w * KE, fc=C_STEEL, ec=C_OUT, lw=1, zorder=7))
        ax.add_patch(Circle((rx, fz0 + (BW / 2 - RING_ID / 2 - RING_T / 2) * KE), (RING_ID / 2 + RING_T / 2) * KE,
                            fc="none", ec=C_OUT, lw=2.2, zorder=8))                                               # ring folded down
    zd = fz0 - (RING_ID + RING_T) * KE
    draw_dim_h(ax, fx0_, fx(LASH_RING_YDS[0]), zd, fmt_mm(LASH_RING_YDS[0] - HANGER_T), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, fx(LASH_RING_YDS[0]), fx(LASH_RING_YDS[1]), zd, fmt_mm(LASH_RING_YDS[1] - LASH_RING_YDS[0]), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, fx(LASH_RING_YDS[1]), fx1_, zd, fmt_mm(NEAR_COL_R - LASH_RING_YDS[1]), fs=5.2, font=FONT, above=False)
    ax.text(fx0_, fz0 + BW * KE + 8, "inside plate", fontsize=4.8, ha="left", color=C_DIM, **FONT)
    ax.text(fx1_, fz0 + BW * KE + 8, "upright face", fontsize=4.8, ha="right", color=C_DIM, **FONT)
    ax.text((fx0_ + fx1_) / 2, ly0 + 40, "on the top tier's LOWER bar only;\nfar bar = mirror; Yd not to scale",
            fontsize=5, ha="center", va="top", color=C_DIM, **FONT)


def _detail_rear_bracket(ax, dx0, dy0, letter):
    """Rear-panel bracket, plan section (RP1–3, W7)."""
    # ── DETAIL D — REAR-PANEL BRACKET, PLAN SECTION at a bracket height: ONE piece of angle, its leg on the back
    #    upright's inboard face toward the sealed end (welded W7), its upstand behind the rear panel.  RP1 screws the
    #    upstand to the rear panel from the sealed-end side; RP3 screws the shirt and the rear panel to the 2-ply spacer
    #    block from each side (above and below this section).  Drawn from the corridor-panel constants. ──
    _dcell(ax, dx0, dy0, 420, 380, f"DETAIL {letter} — REAR-PANEL BRACKET, PLAN (RP1–3, ×{ibc_frame_cutlist.geometry()['n_rear_brk']})")
    k, X0, Y0 = 2.0, cwp.SHIRT_X - 8, cwp.YD_NEAR + cwp.S
    ox, oy = dx0 + 20, dy0 + 150

    def P(X, Yd):
        return ox + (X - X0) * k, oy + (Yd - Y0) * k

    def box(X0_, X1_, Y0_, Y1_, **kw):
        (u0, v0), (u1, v1) = P(X0_, Y0_), P(X1_, Y1_)
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, **kw))

    def screw(X_head, X_tip, Yd, head_dir):                     # wood screw in section: shank + head outside X_head
        (hu_, hv_), (tu_, _) = P(X_head, Yd), P(X_tip, Yd)
        wood_screw_shank(ax, lambda u, v: (u, hv_ + v), hu_, tu_, 5, fc=C_SHANK, zorder=9)
        ax.add_patch(Rectangle((hu_ if head_dir > 0 else hu_ - 5, hv_ - 6), 5, 12, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=9))
        return hu_ + head_dir * 5, hv_
    sx0, sx1 = cwp.SHIRT_X, cwp.SHIRT_X + cwp.EQT
    rx0, rx1 = cwp.BACK_X, cwp.BACK_X + cwp.EQT
    bt, bl = STEEL_ANGLE_T, STEEL_ANGLE_LEG
    box(rx0, rx0 + cwp.S, Y0 - 32, Y0, fc=C_FRAME, ec=C_OUT, lw=1.2, alpha=0.5, zorder=5)            # back upright (part)
    box(sx0, sx1, Y0, Y0 + 70, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5)                     # shirt
    for j in range(cwp.SHIRT_CLEAT_PLIES):                                                         # 2-ply spacer block
        box(sx1 + j * cwp.EQT, sx1 + (j + 1) * cwp.EQT, Y0, Y0 + cwp.SHIRT_CLEAT_W, fc="#E2C79A", ec=C_OUT, lw=1, hatch="//", zorder=5)
    y_top = Y0 + 70
    ax.add_patch(Polygon([P(rx0, Y0), P(rx1 - W7_PLY_CHAMFER, Y0), P(rx1, Y0 + W7_PLY_CHAMFER), P(rx1, y_top), P(rx0, y_top)],
                         closed=True, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5))                # rear panel, back edge chamfered over W7
    ax.add_patch(Polygon([P(rx1, Y0), P(rx1 + bl, Y0), P(rx1 + bl, Y0 + bt), P(rx1 + bt, Y0 + bt),
                          P(rx1 + bt, Y0 + bl), P(rx1, Y0 + bl)], closed=True, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=7))   # ONE angle
    for X in (rx1, rx1 + bl):
        _weld_tick(ax, *P(X, Y0), side="down", size=5)                                              # W7 fillet, both leg edges
    rp1 = screw(rx1 + bt, rx1 + bt - SMS14_L, Y0 + bl / 2, +1)                                      # #14 × 3/4in → rear panel
    rp3 = screw(sx0, sx0 + WS8_L, Y0 + cwp.SHIRT_SCREW_YD, -1)                                      # #8 × 1-1/4in, shirt → block
    screw(rx1, rx1 - WS8_L, Y0 + cwp.SHIRT_SCREW_YD, +1)                                            # … rear panel → block
    for X, Y, t in ((sx0 + cwp.EQT / 2, Y0 + 58, "SHIRT"), (rx0 + cwp.EQT / 2, Y0 + 58, "REAR\nPANEL")):
        ax.text(*P(X, Y), t, fontsize=5.2, ha="center", va="center", **FONT, zorder=9)
    ax.text(*P(rx0 + cwp.S / 2, Y0 - 20), "BACK UPRIGHT", fontsize=5.2, ha="center", va="center", **FONT, zorder=9)
    draw_dim_h(ax, *P(sx1, 0)[:1], P(rx0, 0)[0], P(0, Y0 - 8)[1], f"{fmt_mm(rx0 - sx1)}\n(2 PLY)", fs=5, font=FONT, above=False, lbl_bg=True)
    leader(ax, *P(rx1 + bl - 4, Y0 + bt / 2), rp1[0] + 55, dy0 + 50,
           f"ONE 1×1×3/16in ANGLE:\nleg on the upright\nface toward the sealed\nend, fillet both\nedges (RP2/W7); ply\nedge chamfered {W7_PLY_CHAMFER}mm", fs=5.4, font=FONT, ha="left")
    leader(ax, *rp1, rp1[0] + 25, rp1[1] + 60,
           f"RP1: #14 × 3/4in\nrounded head, from\nthe sealed-end side:\nupstand ({fmt_dia(TAB_HOLE_D)}) →\nrear panel", fs=5.4, font=FONT, ha="left")
    leader(ax, *rp3, dx0 + 14, dy0 + 32,
           f"RP3 (×{cwp.SHIRT_SCREW_N}): #8 × 1-1/4in,\nabove + below this cut:\nshirt → block and\nrear panel → block", fs=5.4, font=FONT, ha="left", relpos=(0, 1))
    ax.text(dx0 + 210, dy0 + 345, "corridor ← −X  ·  +X → sealed end", fontsize=5.2, ha="center", color=C_DIM, **FONT, zorder=6)


def _detail_side_bracket(ax, ex0, ey0, letter):
    """Side-panel pipe-run L-bracket (SP1/SP2)."""
    # ── DETAIL E — SIDE-PANEL PIPE-RUN SUPPORT L-BRACKET (carries the pipe runs, NOT pumps) ──
    _dcell(ax, ex0, ey0, 420, 380, f"DETAIL {letter} — SIDE-PANEL PIPE-RUN L-BRACKET\n(SP1/SP2, ×{ibc_frame_cutlist.geometry()['n_side_brk']})")
    ax.text(ex0 + 210, ey0 + 322, "side-wall boards carry PIPE runs, NOT pumps",
            fontsize=5.6, ha="center", **FONT, zorder=6)
    qx, qy = ex0 + 60, ey0 + 110
    _rhs_rect(ax, qx, qy, 55, 190, fc=C_FRAME, alpha=0.5, zo=5)                                      # side post
    ax.text(qx + 27, qy + 95, "SIDE\nPOST", fontsize=6, ha="center", va="center", **FONT, zorder=8)
    ax.add_patch(Rectangle((qx + 55, qy + 60), 12, 90, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))         # L weld leg
    ax.add_patch(Rectangle((qx + 55, qy + 60), 120, 12, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))         # L landing leg
    for sz in (qy + 82, qy + 128):                                                                   # 2× flat-head thread-cutting screws (replaces the W7 weld)
        ax.plot([qx + 64, qx + 48], [sz, sz], color=C_BOLT, lw=1.5, zorder=8)                         # shaft: through the screw leg → into the post wall
        ax.fill([qx + 67, qx + 67, qx + 63, qx + 63], [sz - 5, sz + 5, sz + 2, sz - 2], color=C_BOLT, zorder=9)   # CSK head, flush in the leg
    ax.add_patch(Rectangle((qx + 67, qy + 72), 120, 20, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5))  # side-panel ply board, butting the screw leg
    # captive tee-nut RECTANGLE on the board TOP + a CSK screw driven UP from below the landing leg
    ax.add_patch(Rectangle((qx + 120, qy + 88), 18, 8, fc=C_BOLT, ec=C_OUT, lw=0.9, zorder=8))        # tee-nut rectangle (board back/top)
    ax.add_patch(Rectangle((qx + 125, qy + 60), 8, 32, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=8))       # screw shank up through the leg+board
    ax.fill([qx + 123, qx + 135, qx + 132, qx + 126], [qy + 60, qy + 60, qy + 66, qy + 66], color=C_BOLT, zorder=9)  # CSK head under the leg
    leader(ax, qx + 90, qy + 60, qx + 40, qy - 60, "1-1/4×1-1/4×3/16in L → post:\n2× 1/4in flat-head thread-cutting\n(92485A705), CSK flush in the leg\n(SP2); the board butts the leg", fs=6, font=FONT, ha="left")
    leader(ax, qx + 138, qy + 90, qx + 176, qy + 160, f"board → tee-nut\n+ CSK (SP1), {SP1_HOLE_IN}mm\nfrom the post face", fs=6, font=FONT, ha="left")


def sheet4():
    """Sheet 4 — fabrication details: the wall hanger (A) and the bar→upright L-cleat (B), the two ends of every retaining bar."""
    fig, ax = plt.subplots(figsize=(16.5, 7.0))
    ax.set_xlim(-20, 1360); ax.set_ylim(360, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 875, "FABRICATION DETAILS — RETAINING-BAR ENDS", fontsize=13, fontweight="bold", ha="center", **FONT)
    _detail_wall_hanger(ax, 20, 470)
    _detail_bar_cleat(ax, 470, 470)
    draw_notes(ax, [
        "NOTES:",
        f"1. All welds E70xx per §3.5 (W1–W9, Sheet 6); grind zinc at weld zones. A36 plate; A500 Gr.B RHS. Deburr holes. Datums A/B/C + tolerances: Sheet {TOTAL_SHEETS} + §3.7.",
        f"2. Hanger (A): 2 through-bolts fix the HANGER to the wall (not the bar), 50mm wrench clearance; a crush sleeve spans the corrugation hollow and sealant beds every exterior penetration. The bar drops into the L-cleat welded to the inside plate (W5) — {IBC_BC_SCREW_N}× #12-14 self-drillers through its front plate into the bar's front wall (BC-W).",
        f"3. Cleat (B): the corridor end drops into a {BC_PLATE} plate L-cleat whose front plate runs on across the upright's front face over a {fmt_in(IBC_BAR_PACKER_T)} packer (the {fmt_in(IBC_FRONT_BAR_D)}-deep bar stands {fmt_in(IBC_FRONT_BAR_PROUD)} proud), plate + packer fillet-welded there top + bottom (W3, 2 × {fmt_stock(FRAME_RHS)}); {IBC_BC_SCREW_N}× #12-14 × {fmt_in(IBC_BC_SCREW_L)} self-drillers through Ø{SCREW_CLR:g} holes in the front plate into the bar's front wall (BC-C) — nothing passes through the bar or past the tote face.",
        "4. Walkway arm: bolted end-plate, BEARING-TYPE (2× M12 both above the arm); the end-plate is welded to the arm (W8), no weld on the frame → fully detailed on Sheet 5. Straps → stacking Sheet 2 (ops).",
        f"5. Where used: A/B {N_BAR} retaining-bar ends each · lash rings, rear-panel + side-panel brackets → Sheet 8 · walkway-arm CJ ({ibc_frame_cutlist.geometry()['n_cj_bolts']}× M12) → Sheet 5.",
    ], 920, 845, spacing=24, fs=6.4, font=FONT, width=420, wrap=70)
    title_block(ax, f"SHEET 4 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="FABRICATION DETAILS — WALL HANGER + BAR CLEAT",
                scale_note="Schematic sections — not to scale; dims in mm", height=TB_H_IN / fig.get_size_inches()[1])
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet4.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet4.png saved")


def sheet5():
    """Sheet 5 — the 2 walkway cantilever arms that hang off the IBC FRONT uprights (fab).
    The arm's own detailing (section, reach, half-lap) and its end-plate connection (CJ) to the upright."""
    fig, ax = plt.subplots(figsize=(16.5, 13.0))
    ax.set_xlim(-20, 1360); ax.set_ylim(-360, 1160); ax.set_aspect("equal"); ax.axis("off")
    ax.text(680, 1132, "WALKWAY CANTILEVER ARM — FABRICATION  (×2, off the IBC front uprights)",
            fontsize=13, fontweight="bold", ha="center", **FONT)

    # ── schematic X map along the arm: tip (inner-beam left edge, RWK_X_L) → upright face (RWK_X_UP) ──
    XT, XUP = 120, 1180
    REACH = RWK_X_UP - RWK_X_L                                  # arm reach, upright face → tip (incl. the end-plate)
    SCL = (XUP - XT) / REACH                                    # px per mm along the arm
    def axm(mm): return XT + mm * SCL                           # mm from the tip → schematic X
    EP_MM = ARM_EP_T                                            # end-plate welded to the arm END, so it is INCLUDED in the reach
    KJ = 1.25                                                   # CJ joint (post + plates + bolt stack) drawn at KJ:1 in X
    UPW = FRAME_RHS * KJ                                        # front upright, drawn
    ep_x = EP_MM * KJ                                           # end-plate: the arm STEEL stops EP_MM short of the upright face
    N_IN0, N_IN1 = RWK_BEARER_XS[0] - RWK_X_L, RWK_BEARER_XS[0] - RWK_X_L + RWK_BEARER_W     # inner notch (mm from the tip)
    N_OUT0, N_OUT1 = RWK_BEARER_XS[1] - RWK_X_L, RWK_BEARER_XS[1] - RWK_X_L + RWK_BEARER_W   # outer notch
    GAP, STUB = N_OUT0 - N_IN1, REACH - EP_MM - N_OUT1           # clear gap between the notches · arm-steel stub (outer notch → arm end)
    XIN0, XIN1 = axm(N_IN0), axm(N_IN1)                         # inner notch — LEFT long beam (at the arm tip)
    XOUT0, XOUT1 = axm(N_OUT0), axm(N_OUT1)                     # outer notch — RIGHT long beam
    _hatch = dict(fc=C_FRAME, ec=C_OUT, alpha=0.5, hatch="xx")

    # ── VIEW A — SIDE ELEVATION (looking along Yd): SOLID bar, half-laps rebalanced to the moment ──
    _dcell(ax, 20, 800, 1320, 300, "VIEW A — SIDE ELEVATION (looking along Yd)  ·  SOLID bar; half-laps BOTH long beams (notch rebalanced to the moment), then bolts to the upright")
    az, ah, ep_h = 950, 46, 104                                # arm centreline Z / drawn depth / end-plate height
    def _hlz(keep_mm): return az - ah/2 + ah * (keep_mm / RWK_AH)   # half-lap split line for a given ARM-kept (lower) depth
    ARM_KEEP = {"inner": RWK_HL_TIP - RWK_ARM_BOT, "outer": RWK_HL_POST - RWK_ARM_BOT}   # arm kept LOWER depth (mm)
    BEAM_KEEP = {"inner": RWK_ARM_TOP - RWK_HL_TIP, "outer": RWK_ARM_TOP - RWK_HL_POST}  # beam kept UPPER depth = split below the arm TOP
    _rhs_rect(ax, XUP, az - 112, UPW, 224, fc=C_FRAME, alpha=0.5, zo=4)                   # IBC front upright
    ax.text(XUP + UPW / 2, az - 128, "IBC FRONT UPRIGHT", fontsize=6, ha="center", va="center", **FONT, zorder=8)
    ax.add_patch(Rectangle((XT, az - ah/2), (XUP - ep_x) - XT, ah, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.4, zorder=5))  # SOLID steel bar
    for n0, n1, key in ((XIN0, XIN1, "inner"), (XOUT0, XOUT1, "outer")):                   # long beam in each half-lap (upper part)
        hlz = _hlz(ARM_KEEP[key])
        ax.add_patch(Rectangle((n0, hlz), n1 - n0, (az + ah/2) - hlz, fc=BG, ec="none", zorder=6))
        ax.add_patch(Rectangle((n0, hlz), n1 - n0, (az + ah/2) - hlz, lw=1.2, zorder=7, **_hatch))
        ax.plot([n0, n1], [hlz, hlz], color=C_OUT, lw=1.0, zorder=8)                       # half-lap line
        xc = (n0 + n1) / 2                                                                 # M5 flat-head hold-down at EACH lap (tip + post) — DOWN from the top into the tapped arm
        _sl = RWK_HL_SCREW_L * ah / RWK_AH
        ax.add_patch(Rectangle((xc - 3, az + ah/2 - _sl), 6, _sl, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=9))          # shank: from the beam top, ends just above the arm's underside
        ax.add_patch(Polygon([(xc - 8, az + ah/2), (xc + 8, az + ah/2), (xc + 3, az + ah/2 - 5), (xc - 3, az + ah/2 - 5)], closed=True, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=10))  # countersunk head, flush
    leader(ax, (XIN0 + XIN1) / 2, az - ah/2 - 10, XT + 120, az - ah/2 - 100,
           f"M5×{RWK_HL_SCREW_L} flat-head hold-down, from the TOP\n(×4 — 1 per lap; see detail)", fs=5.3, font=FONT, ha="left")
    for n0, n1 in ((XIN0, XIN1), (XOUT0, XOUT1)):                                          # LOCATE each M5 tapped hole: dim_h along the arm (from the notch edge → CL)
        draw_dim_h(ax, n0, (n0 + n1) / 2, az + ah/2 + 15, fmt_mm(RWK_BEARER_W / 2), fs=4.6, font=FONT, above=True)
    draw_dim_v(ax, XT - 46, az - ah/2, az + ah/2, f"{fmt_stock(RWK_AH)} bar", fs=4.8, font=FONT)   # the bar depth, off the tip face
    for n0, key in ((XIN0, "inner"), (XOUT0, "outer")):                                    # each half-lap SLOT depth, cut down from the arm top
        draw_dim_v(ax, n0 - 14, _hlz(ARM_KEEP[key]), az + ah/2, f"{fmt_mm(BEAM_KEEP[key])} slot", fs=4.6, font=FONT, lbl_bg=True)
    ax.text((XIN0 + XIN1) / 2 + 8, az - ah/2 - 9, "M5 tap", fontsize=4.4, ha="left", color=C_DIM, **FONT)
    ax.text((XIN1 + XOUT0)/2, az, f"{fmt_in(RWK_ARM_W)[:-2]}×{fmt_in(RWK_AH)} SOLID STEEL BAR", fontsize=7.5, ha="center", va="center", **FONT, zorder=8)
    leader(ax, (XIN0+XIN1)/2, az + ah/2, (XIN0+XIN1)/2 + 55, az + 84, "inner long beam\n(at the arm tip)", fs=6, font=FONT, ha="left")
    leader(ax, (XOUT0+XOUT1)/2, az + ah/2, XOUT1 + 30, az + 48, "outer long beam\n(post end)", fs=6, font=FONT, ha="left")
    # notch depths are sub-30mm → stated as notes (not stacked micro-dims, which crowd the 25.4mm arm); the
    # half-lap line already shows the split visually.
    ax.text(XT - 20, az + ah/2 + 35, f"TIP notch\narm {fmt_mm(ARM_KEEP['inner'])} / beam {fmt_mm(BEAM_KEEP['inner'])}", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    ax.text(XOUT0 - 70, az + ah/2 + 26, f"POST notch\narm {fmt_mm(ARM_KEEP['outer'])} / beam {fmt_mm(BEAM_KEEP['outer'])}", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    p_bz, p_ht = az - ah/2 - 12, 140                                                       # end-plate bottom just below the arm; TALLER, extends UP so both bolts sit above the arm
    ax.add_patch(Rectangle((XUP - ep_x, p_bz), ep_x, p_ht, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=9))  # end-plate (welded to arm, extends up)
    cj_c = CJ_BACK_CHAMFER * KJ
    ax.add_patch(Polygon([(XUP + UPW + cj_c, p_bz), (XUP + UPW + ep_x, p_bz), (XUP + UPW + ep_x, p_bz + p_ht), (XUP + UPW, p_bz + p_ht), (XUP + UPW, p_bz + cj_c)],
                         closed=True, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=9))   # rear backing plate, chamfered over W1
    bz_lo = az + ah/2 + 22
    for bz in (bz_lo, bz_lo + (max(RWK_J6_BOLT_ZS) - min(RWK_J6_BOLT_ZS)) * KJ):           # BOTH bolts ABOVE the arm (bearing-type) — clears the arm AND the corridor rail below
        ax.add_patch(Rectangle((XUP + FRAME_T * KJ, bz - IBC_CJ_SLEEVE_OD / 2 * KJ), IBC_CJ_SLEEVE_L * KJ, IBC_CJ_SLEEVE_OD * KJ,
                               fc="#D0D0D8", ec=C_OUT, lw=0.6, zorder=8.5))                 # crush sleeve inside the post
        fastener(ax, XUP - ep_x - M12_WASHER_T * KJ, bz, IBC_CJ_BOLT_L, CJ_GRIP, k=KJ, w_head=(ZN_WASHER,),
                 w_nut=(ZN_WASHER,), nut=CJ_NUT, zo=10)
    leader(ax, XUP - ep_x, p_bz + p_ht, XUP - 40, az + 100, "CJ (bearing-type)\n2 bolts ABOVE arm →\nEND-PLATE detail", fs=5.6, font=FONT, ha="right")
    zc = az - ah/2 - 32                                                                  # longitudinal chain-dim line
    draw_dim_h(ax, XT, XIN1, zc, fmt_stock(RWK_BEARER_W), fs=5.5, font=FONT, above=False)          # inner notch width
    draw_dim_h(ax, XIN1, XOUT0, zc, fmt_mm(GAP), fs=5.5, font=FONT, above=False)                 # clear gap
    draw_dim_h(ax, XOUT0, XOUT1, zc, fmt_stock(RWK_BEARER_W), fs=5.5, font=FONT, above=False)      # outer notch width
    draw_dim_h(ax, XOUT1, XUP - ep_x, zc, fmt_mm(STUB), fs=5.5, font=FONT, above=False)         # arm-STEEL stub (outer notch → arm end)
    draw_dim_h(ax, XUP - ep_x, XUP, zc, fmt_in(EP_MM), fs=5.0, font=FONT, above=False, lbl_bg=True)   # end-plate (welded to the arm end; fills to the upright face — part of the reach)
    draw_dim_h(ax, XT, XUP, zc - 42, f"REACH {fmt_mm(REACH)} (incl. {fmt_in(EP_MM)} end-plate)", fs=5.5, font=FONT, above=False)

    # ── PLAN VIEW — top-down: each half-lap is a full-width crossing (notch = beam width) ──
    _dcell(ax, 20, 500, 1320, 280, f"PLAN VIEW (top-down)  ·  each notch is a FULL-WIDTH half-lap (beam width {fmt_stock(RWK_BEARER_W)})")
    py, dw = 650, 96                                            # arm centreline (Yd) / drawn width (50.8 exaggerated)
    ax.add_patch(Rectangle((XT, py - dw/2), (XUP - ep_x) - XT, dw, fc=C_STEEL, ec=C_OUT, alpha=0.5, lw=1.4, zorder=5))  # arm, top-down
    ax.add_patch(Rectangle((XUP - ep_x, py - dw/2 - 6), ep_x, dw + 12, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=7))  # end-plate edge
    for (n0, n1), lbl in (((XIN0, XIN1), "inner long beam\n(arm tip)"), ((XOUT0, XOUT1), "outer long beam")):
        ax.add_patch(Rectangle((n0, py - dw/2), n1 - n0, dw, lw=1.2, zorder=6, **_hatch))          # notch = beam width, full arm width
        ax.text((n0 + n1)/2, py + dw/2 + 22, lbl, fontsize=5.8, ha="center", va="center", color=C_DIM, **FONT)
        xc = (n0 + n1) / 2                                                                          # M5 tapped hole in the arm's notch floor (1 per notch)
        ax.add_patch(Circle((xc, py), 6, fc=BG, ec=C_OUT, lw=1.3, zorder=9))
        ax.plot([xc - 9, xc + 9], [py, py], color=C_CL, lw=0.5, zorder=9)
        ax.plot([xc, xc], [py - 9, py + 9], color=C_CL, lw=0.5, zorder=9)
        draw_dim_h(ax, n0, xc, py - dw/2 - 10, fmt_mm(RWK_BEARER_W / 2), fs=4.6, font=FONT, above=False)  # hole CL from the notch edge
    ax.text(XT - 8, py, "TIP", fontsize=5.5, ha="right", va="center", color=C_DIM, **FONT)
    leader(ax, (XIN0 + XIN1) / 2, py + 6, (XIN0 + XIN1) / 2 - 75, py + dw/2 + 40, "M5 tapped\n(1 per notch)", fs=5, font=FONT, ha="right")
    # CJ connection (top-down): the through-bolts run from the end-plate, through the POST, into the rear
    # backing plate.  Both bolts share the Yd centreline (a central column), so they project onto one line here.
    ax.add_patch(Rectangle((XUP, py - dw/2 - 4), UPW, dw + 8, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.2, zorder=6))           # upright (POST), top-down
    ax.text(XUP + UPW / 2, py + dw / 4, "POST", fontsize=5.0, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    ax.add_patch(Rectangle((XUP + UPW, py - dw/2 - 6), ep_x, dw + 12, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=7))  # rear backing plate edge
    ax.add_patch(Rectangle((XUP + FRAME_T * KJ, py - IBC_CJ_SLEEVE_OD / 2 * KJ), IBC_CJ_SLEEVE_L * KJ, IBC_CJ_SLEEVE_OD * KJ,
                           fc="#D0D0D8", ec=C_OUT, lw=0.6, zorder=8.5))                                                 # crush sleeve
    fastener(ax, XUP - ep_x - M12_WASHER_T * KJ, py, IBC_CJ_BOLT_L, CJ_GRIP, k=KJ, w_head=(ZN_WASHER,), w_nut=(ZN_WASHER, (M12_SPLIT_OD, M12_SPLIT_T)),
             nut=CJ_NUT, zo=10)                                                                                          # M12×90: washer + end-plate + post (sleeve) + backing plate + washer + split + nut
    leader(ax, XUP + UPW / 2, py + M12_D / 2 * KJ, XUP - 30, py + dw/2 + 26,
           f"2× M12×{IBC_CJ_BOLT_L} Gr.8.8 (both project here):\nflat washer each end, crush sleeve in\nthe post, split + nut — Z's on the END-PLATE", fs=5.2, font=FONT, ha="right", va="bottom")
    draw_dim_v(ax, XUP - ep_x - 18, py - dw/2, py + dw/2, fmt_stock(RWK_ARM_W), fs=5.6, font=FONT)                # arm width = beam width
    zcp = py - dw/2 - 32                                                                            # chain-dim line (mirrors VIEW A)
    draw_dim_h(ax, XT, XIN1, zcp, fmt_stock(RWK_BEARER_W), fs=5.5, font=FONT, above=False)          # inner notch width
    draw_dim_h(ax, XIN1, XOUT0, zcp, fmt_mm(GAP), fs=5.5, font=FONT, above=False)                 # clear gap
    draw_dim_h(ax, XOUT0, XOUT1, zcp, fmt_stock(RWK_BEARER_W), fs=5.5, font=FONT, above=False)      # outer notch width
    draw_dim_h(ax, XOUT1, XUP - ep_x, zcp, fmt_mm(STUB), fs=5.5, font=FONT, above=False)         # arm-STEEL stub (outer notch → arm end)
    draw_dim_h(ax, XUP - ep_x, XUP, zcp, fmt_in(EP_MM), fs=5.0, font=FONT, above=False, lbl_bg=True)   # end-plate (part of the reach)
    draw_dim_h(ax, XT, XUP, zcp - 34, f"REACH {fmt_mm(REACH)} (incl. {fmt_in(EP_MM)} end-plate)", fs=5.5, font=FONT, above=False)

    # ── END-PLATE — BEARING-TYPE, both bolts ABOVE the arm; rail ghosted below (no bolt near it) ──
    _dcell(ax, 20, 40, 500, 440, "END-PLATE + REAR BACKING PLATE (×2)  ·  2× M12 ABOVE the arm")
    cx, pw2 = 270, 84                                           # plate center X / half width drawn (ARM_EP_W real)
    zb, zt, yb, yt = ARM_EP_Z0, ARM_EP_Z1, 92, 405              # plate bottom/top Z → drawing y yb..yt
    def zmap(z): return yb + (z - zb) * (yt - yb) / (zt - zb)
    ax.add_patch(Rectangle((cx - 65, yb - 8), 130, (yt - yb) + 16, fc="none", ec=C_DIM, lw=1.1, ls=(0, (5, 3)), zorder=6))  # GHOST post behind (hidden-line)
    leader(ax, cx - 50, yt + 8, cx - 120, yt + 22, f"post behind\n({fmt_in(FRAME_RHS)} SHS)", fs=5.0, font=FONT, ha="right")
    ax.add_patch(Rectangle((cx - pw2, yb), 2 * pw2, yt - yb, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1.6, zorder=5))            # the plate
    yf0, yf1 = zmap(RWK_ARM_BOT), zmap(RWK_ARM_TOP)                                                                       # arm weld footprint
    ax.add_patch(Rectangle((cx - 65, yf0), 130, yf1 - yf0, fc=C_OUT, ec=C_OUT, alpha=0.12, ls=(0, (4, 2)), lw=1.2, zorder=6))
    ax.text(cx, (yf0 + yf1) / 2, f"arm weld {fmt_in(RWK_ARM_W)[:-2]}×{fmt_in(RWK_AH)}\nW8 {IBC_WELD_LEG['W8']}mm ALL ROUND", fontsize=4.9, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    # GHOST of the corridor bottom frame rail behind the plate's LOWER edge — WHY the bolts sit high
    yr0, yr1 = zmap(cwp.FRAME_BASE_Z), zmap(cwp.FRAME_BASE_Z + FRAME_RHS)
    ax.add_patch(Rectangle((cx - 55, yr0), 110, yr1 - yr0, fc="none", ec=C_FRAME, lw=1.1, ls=(0, (4, 2)), alpha=0.9, zorder=6))
    leader(ax, cx + 55, (yr0 + yr1) / 2, cx + 118, (yr0 + yr1) / 2 - 16, "corridor bottom\nframe rail\n(behind) — no\nbolt near it", fs=4.7, font=FONT, ha="left")
    z_lo, z_hi = sorted(RWK_J6_BOLT_ZS)
    for z in (z_lo, z_hi):                                                                                                # 2 bolt holes — BOTH above the arm (bearing-type)
        by = zmap(z)
        ax.add_patch(Circle((cx, by), 8, fc=BG, ec=C_OUT, lw=1.3, zorder=7))
        ax.plot([cx - 13, cx + 13], [by, by], color=C_OUT, lw=0.6, zorder=7)
        ax.plot([cx, cx], [by - 13, by + 13], color=C_OUT, lw=0.6, zorder=7)
    draw_dim_h(ax, cx - pw2, cx + pw2, yt + 22, fmt_mm(ARM_EP_W), fs=5.8, font=FONT, above=True)                            # plate width
    draw_dim_v(ax, cx - pw2 - 22, yb, yt, fmt_mm(RWK_J6_EP_H), fs=5.8, font=FONT)                                          # plate height (top clears the upper bolt by ≥1.5·D)
    # hole centres: horizontally centred (left edge → centreline), and located VERTICALLY off the ARM-TOP datum (Z115,
    # the grate seat — the 1in bar hangs below it); the plate top is located off the same datum
    draw_dim_h(ax, cx - pw2, cx, zmap(z_lo) - 24, fmt_mm(ARM_EP_W / 2), fs=5.6, font=FONT, above=False, lbl_bg=True)                     # left edge → hole centreline
    draw_dim_v(ax, cx + pw2 + 22, yf1, zmap(z_lo), fmt_mm(z_lo - RWK_ARM_TOP), fs=5.6, font=FONT)                              # arm top → LOWER hole centre
    draw_dim_v(ax, cx + pw2 + 48, yf1, zmap(z_hi), fmt_mm(z_hi - RWK_ARM_TOP), fs=5.6, font=FONT)                              # arm top → UPPER hole centre
    draw_dim_v(ax, cx + pw2 + 74, yf1, yt, fmt_mm(zt - RWK_ARM_TOP), fs=5.6, font=FONT)                                        # arm top → plate top (upper hole edge ≥1.5·D)
    hole_r = M12_CLR_D / 2 * (yt - yb) / (zt - zb)                                                                      # holes drawn at the plate's Z scale
    leader(ax, cx + hole_r * 0.7, zmap(z_hi) + hole_r * 0.7, cx + pw2 + 84, yt,
           f"2× {fmt_dia(M12_CLR_D)} (M12)\non the CL, both\nplates, drilled\nas a pair", fs=5.0, font=FONT, ha="left", va="top")
    yp0 = zmap(ARM_BP_Z0)                                                                                                 # rear backing plate: same top, as wide as the post, bottom on the rail top
    bw2 = pw2 * IBC_CJ_BACK_W / ARM_EP_W
    ax.plot([cx - bw2, cx - bw2, cx + bw2, cx + bw2], [yt, yp0, yp0, yt], color=C_OUT, lw=1.0, ls=(0, (6, 3)), zorder=8)
    draw_dim_h(ax, cx - bw2, cx + bw2, yb - 24, f"{fmt_stock(IBC_CJ_BACK_W)} backing plate", fs=5.2, font=FONT, above=False)
    draw_dim_v(ax, cx - pw2 - 50, yp0, yt, fmt_mm(ARM_EP_Z1 - ARM_BP_Z0), fs=5.6, font=FONT)                               # backing plate height
    leader(ax, cx - bw2 + pw2 / 3, yp0, cx - pw2 - 140, yb - 6, f"REAR BACKING PLATE\n(dashed), foot edge\n{CJ_BACK_CHAMFER}mm × 45° over W1",
           fs=4.8, font=FONT, ha="left", va="top")

    # ── DETAIL — HALF-LAP HOLD-DOWN (the screw that secures the beam to the arm at each lap) ──
    _dcell(ax, 540, 40, 800, 440, "HALF-LAP HOLD-DOWN (×4)  ·  section (post crossing)")
    hx, mw = 940, 72                                                                      # section center X / half-width
    # LOWER = solid cantilever ARM (tapped M5); UPPER = the HOLLOW long-beam tube, its bottom notched away at the lap,
    # so its side walls stand on the arm. The screw goes DOWN through the tube's top wall (countersunk flush) into the arm.
    zab, zs, zbt = 258, 354, 410                                                          # arm bottom / half-lap line / beam top
    wt = 6                                                                                # tube wall (drawn)
    ax.add_patch(Rectangle((hx - mw, zab), 2 * mw, zs - zab, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.5, hatch="///", zorder=5))  # ARM (solid) — BELOW
    for x0 in (hx - mw, hx + mw - wt):
        ax.add_patch(Rectangle((x0, zs), wt, zbt - zs, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.0, zorder=6))                     # tube side walls, standing on the arm
    ax.add_patch(Rectangle((hx - mw, zbt - wt), 2 * mw, wt, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.0, zorder=6))                 # tube top wall
    ax.plot([hx - mw, hx + mw], [zs, zs], color=C_OUT, lw=1.2, zorder=8)                  # bearing interface (half-lap line)
    sl = (zbt - zab) * RWK_HL_SCREW_L / RWK_AH                                            # screw length, to the section's scale
    ax.add_patch(Rectangle((hx - 4, zbt - sl), 8, sl, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=9))           # shank: down through the hollow into the arm
    for zt_ in range(int(zbt - sl) + 2, int(zs) - 2, 8):
        ax.plot([hx - 4, hx + 4], [zt_, zt_ + 4], color=C_OUT, lw=0.5, zorder=10)          # thread ticks — in the tapped ARM
    ax.add_patch(Polygon([(hx - 12, zbt), (hx + 12, zbt), (hx + 4, zbt - wt), (hx - 4, zbt - wt)], closed=True, fc=C_BOLT, ec=C_OUT, lw=1.0, zorder=11))  # flat head, countersunk flush
    leader(ax, hx + mw, (zab + zs) / 2, hx + mw + 14, (zab + zs) / 2, f"cantilever ARM (solid)\n— M{RWK_HL_SCREW_D} TAPPED", fs=5.0, font=FONT, ha="left")
    leader(ax, hx + mw, zbt - 20, hx + mw + 14, zbt - 24, "walkway long beam — 2×1×0.120in\nTUBE, bottom notched away\nat the lap (hollow)", fs=5.0, font=FONT, ha="left")
    leader(ax, hx - 10, zbt - 2, hx - 150, zbt + 22, f"M{RWK_HL_SCREW_D}×{RWK_HL_SCREW_L} flat-head,\ncountersunk flush in the\ntop wall (grating sits flat)", fs=5.0, font=FONT, ha="right")
    ax.add_patch(Rectangle((hx - mw - 12, 214), 2 * mw + 24, 20, fc="#C8D8E8", ec=C_OUT, lw=1.0, alpha=0.5, zorder=4))  # spray beam (context, below)
    ax.text(hx, 200, "spray beam (context) — nothing below the arm", fontsize=4.6, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    draw_dim_v(ax, hx - mw - 14, zab, zs, fmt_mm(ARM_KEEP["outer"]), fs=5.0, font=FONT)      # arm kept (solid)
    draw_dim_v(ax, hx - mw - 14, zs, zbt, fmt_mm(BEAM_KEEP["outer"]), fs=5.0, font=FONT)     # beam kept (hollow)
    ax.text(hx, 175, f"M{RWK_HL_SCREW_D}×{RWK_HL_SCREW_L} 18-8 flat-head, driven DOWN from the top: Ø{RWK_HL_SCREW_D + 0.5:g} hole + 90° csk", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 161, f"(Ø{RWK_HL_SCREW_HEAD_D}) in the beam's top wall, drilled in place; M{RWK_HL_SCREW_D} tapped in the", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 147, "arm at the shop. Head sits flush (no grating relief); the tip", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 133, "stops just above the arm's underside. Installs in place.", fontsize=5.2, ha="center", color=C_DIM, **FONT)

    # notch moments + post-notch SF from the load module's arm geometry (ibc_frame_load.arm_notch_check)
    p_arm = fl.M_WK_ARM_KG * fl.G + fl.P_PERSON_N
    arm_len = fl.RWK_X_UP - fl.RWK_X_L
    inner_c, outer_c = (x + fl.RWK_BEARER_W / 2.0 for x in sorted(fl.RWK_BEARER_XS))
    m_tip = p_arm * (arm_len - (fl.RWK_X_UP - inner_c)) / 1e3
    m_post = p_arm * (arm_len - (fl.RWK_X_UP - outer_c)) / 1e3
    sf_post = fl._z_solid(fl.RWK_ARM_W, ARM_KEEP["outer"]) * fl.FY_A36 / 1e3 / m_post

    # ── NOTES — standard block along the bottom, above the title block (single bordered box) ──
    draw_notes(ax, [
        f"NOTES — WALKWAY CANTILEVER ARM (×2, one per IBC FRONT upright; {fmt_shape(RWK_ARM_W, RWK_AH)} SOLID steel bar):",
        f"1. Reach {fmt_mm(REACH)} = arm length (upright FACE → tip), INCL. the {fmt_in(EP_MM)} end-plate; the arm-steel stub from the outer notch to the arm end = {fmt_mm(STUB)}.",
        f"2. Crosses BOTH long beams → TWO half-lap notches (X-located on VIEW A): outer {fmt_mm(RWK_X_UP - RWK_X_R)} from the post, inner at the tip, {fmt_mm(GAP)} clear.",
        f"3. Notch REBALANCED to the moment (solid bar): TIP (M≈{m_tip:.0f} N·m) arm keeps {fmt_mm(ARM_KEEP['inner'])} / beam {fmt_mm(BEAM_KEEP['inner'])};  POST (M≈{m_post:.0f} N·m) arm keeps {fmt_mm(ARM_KEEP['outer'])} (SF≈{sf_post:.1f}) — the beam's {fmt_mm(BEAM_KEEP['outer'])} notch is a BEARING SEAT, so the beam spans simply-supported on its full section.",
        f"4. HOLD-DOWN: 1× M{RWK_HL_SCREW_D}×{RWK_HL_SCREW_L} flat-head per lap (×4), DOWN from the top through the beam's top wall (countersunk flush) into an M{RWK_HL_SCREW_D} tap in the solid arm — installs in place. Datum = arm TOP Z{fmt_num(RWK_ARM_TOP)} (grate seat); the {fmt_in(RWK_AH)} bar hangs below it.",
        f"5. CJ (bearing-type): an end-plate WELDED to the arm end (W8, {IBC_WELD_LEG['W8']}mm all round) → 2× M12×{IBC_CJ_BOLT_L} Gr.8.8 (central column, BOTH above the arm; {fmt_dia(M12_CLR_D)} holes), flat washer each end, a {fmt_in(IBC_CJ_SLEEVE_OD)} OD × {fmt_dia(IBC_CJ_SLEEVE_ID)} bore DOM crush sleeve × {fmt_mm(IBC_CJ_SLEEVE_L)} inside the post (the WH sleeve stock), split washer + plain nut → REAR backing plate on the bottom-ring X-rail — drawn on the END-PLATE detail.",
    ], 30, -30, spacing=30, fs=6.2, font=FONT, width=1310, wrap=160)

    title_block(ax, f"SHEET 5 OF {TOTAL_SHEETS}",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="WALKWAY CANTILEVER ARM — FABRICATION",
                scale_note="Schematic — not to scale; dims in mm", height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet5.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet5.png saved")


def sheet6():
    """Sheet 6 — WELD MAP: where every W1–W9 fillet lands on the frame (front elevation, schematic)."""
    W, G = IBC_WELD_LEG, ibc_frame_cutlist.geometry()
    (w3_dem, w3_cap), (w4_dem, w4_cap) = (fl.weld_results()[k] for k in ("W3", "W4"))
    w1_sf, w2_sf, w9_sf = (c / d for d, c in fl.corner_weld_results().values())
    fig, ax = plt.subplots(figsize=(16.5, 10.5))
    ax.set_xlim(-20, 1360); ax.set_ylim(-360, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(680, 872, "WELD MAP — W1–W9 (front elevation, schematic — not to scale)",
            fontsize=13, fontweight="bold", ha="center", **FONT)

    # Schematic of the DEEP 4-leg box: the FRONT corridor upright pair (near + far, solid) PLUS the BACK
    # pair 450mm behind (ghosted, offset up-right) — TWO rings (top + bottom), each a rectangular loop that
    # ties all 4 legs, so W1 = 4 legs × 2 rings = 8 welds.  The FOUR front retaining bars (2 per tier ×
    # 2 tiers) project OUTWARD from the front uprights to the side walls; the corridor gap carries no bar.
    upw = 34
    xL, xR = 520, 740                                  # near / far FRONT corridor uprights (the pair, close together)
    zb, zt = 120, 700                                  # base (foot top) / top
    xLi, xRi = xL + upw / 2, xR - upw / 2              # inner (corridor-facing) faces
    wallL, wallR = 120, 1240                           # schematic side-wall positions the bars reach
    bxo, bzo = 46, 54                                  # back-bay ghost offset (isometric hint)
    # BACK bay (ghost, dashed): the 450mm-behind upright pair + its top/bottom rings + feet — this is WHY
    # there are 2 rings and 8 ring-welds (the front bay shows only 4 of them).
    _gh = dict(fc="none", ec=C_DIM, lw=0.9, ls=(0, (4, 3)), zorder=2)
    ax.add_patch(Rectangle((xL - 62 + bxo, zb - 34 + bzo), (xR + 62) - (xL - 62), 12, **_gh))           # ONE back sub-plate (ghost, spans both back feet)
    for ux in (xL, xR):
        ax.add_patch(Rectangle((ux - upw / 2 + bxo, zb + bzo), upw, zt - zb, **_gh))                    # back upright
        ax.add_patch(Rectangle((ux - 44 + bxo, zb - 22 + bzo), 88, 18, **_gh))                          # back foot
        ax.plot([ux, ux + bxo], [zt, zt + bzo], color=C_DIM, lw=0.6, ls=(0, (3, 3)), zorder=2)          # front→back depth edge
    for rz in (zb, zt - upw):
        ax.add_patch(Rectangle((xLi + bxo, rz + bzo), xRi - xLi, upw, **_gh))                           # back ring
    # FRONT bay: uprights + feet + the two rings (solid)
    ax.add_patch(Rectangle((xL - 78, zb - 37), (xR + 78) - (xL - 78), 15, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5))  # ONE floor-anchor SUB-PLATE spanning both front feet (self-tapped to the cross-members)
    for ux in (xL, xR):
        _rhs_rect(ax, ux - upw / 2, zb, upw, zt - zb, fc=C_FRAME, zo=5)          # upright
        ax.add_patch(Rectangle((ux - 55, zb - 22), 110, 22, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))  # foot plate (sits ON the sub-plate; post cut shorter by the plate thickness)
    rail_h = upw * IBC_FRONT_RAIL_H / FRAME_RHS        # the front bottom rail is the narrowed bar (W9)
    for rz, rh in ((zb, rail_h), (zt - upw, upw)):     # bottom + top rings tie the near+far uprights across the corridor
        ax.add_patch(Rectangle((xLi, rz), xRi - xLi, rh, fc=C_FRAME, ec=C_OUT, lw=1.4, zorder=4))
    leader(ax, xL - 78, zb - 30, wallL - 10, zb - 88,
           "FLOOR-ANCHOR SUB-PLATE\n(self-taps to the cross-members, FA1;\nfeet bolt to it, FA2 — post cut shorter\nby the plate thickness)",
           fs=5.0, font=FONT, ha="left", color=C_DIM)
    # FOUR retaining bars (2 per tier × 2 tiers): each covers its column and ends (cleated) at the upright's
    # OUTSIDE (column-facing) edge — near = xLo, far = xRo — extending outward to the wall; corridor carries no bar.
    xLo, xRo = xL - upw / 2, xR + upw / 2               # upright OUTSIDE (column-facing) edges
    bar_zs = (210, 320, 480, 590)                      # lower tier (210,320) + upper tier (480,590)
    bar_h6, leg_h6 = 24, 11                            # schematic bar height / cleat-leg depth
    for bz in bar_zs:
        ax.add_patch(Rectangle((wallL, bz), xLo - wallL, 24, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))   # NEAR bar
        ax.add_patch(Rectangle((xRo, bz), wallR - xRo, 24, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))     # FAR bar
        ax.add_patch(Rectangle((xLo - 24, bz - 11), 24, 11, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=7))    # near cleat leg (outside edge)
        ax.add_patch(Rectangle((xRo, bz - 11), 24, 11, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=7))         # far cleat leg (outside edge)
    ring_bz6 = bar_zs[2]                               # lashing rings — 4 on the top tier's lower bars (2 near + 2 far)
    for rx in (310, 450, 824, 1000):
        ax.add_patch(Circle((rx, ring_bz6 + 12), 13, fc="none", ec=C_OUT, lw=1.8, zorder=8))
    ax.text((xLi + xRi) / 2 + 20, zb + (zt - zb) / 2, "CORRIDOR\n(rings tie\nthe uprights)", fontsize=5.0, ha="center", va="center", color=C_DIM, **FONT)
    leader(ax, xL, zt, xL - 20, zt + 80, "NEAR\nUPRIGHT", fs=5.3, font=FONT, ha="center", va="bottom", color=C_DIM)
    leader(ax, xR, zt, xR + 10, zt + 80, "FAR\nUPRIGHT", fs=5.3, font=FONT, ha="center", va="bottom", color=C_DIM)
    ax.text(xR + bxo + 60, zt + bzo, f"BACK PAIR\n({fmt_mm(FRAME_FOOTPRINT_D)} behind,\nghosted)", fontsize=4.8, ha="left", va="center", color=C_DIM, **FONT)
    ax.text((wallL + xLo) / 2, 590 + 40, "NEAR RETAINING BARS (×2/tier)", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    ax.text(xRo + 0.72 * (wallR - xRo), 590 + 40, "FAR RETAINING BARS (×2/tier)", fontsize=5.0, ha="center", color=C_DIM, **FONT)

    # EVERY weld instance is ticked; each type is labelled ONCE with its total count.
    # W1 — 2in SHS ring-rail end ↔ upright (front top ring + back rings shown; the X-rails are end-on here);
    # W9 — the narrowed front bottom rail's two ends
    for ry, front in ((zt - upw / 2, True), (zb + upw / 2, False)):
        if front:
            _weld_tick(ax, xLi, ry, side='right', size=7)
            _weld_tick(ax, xRi, ry, side='left', size=7)
        _weld_tick(ax, xLi + bxo, ry + bzo, side='right', size=5)                # back ring (ghost)
        _weld_tick(ax, xRi + bxo, ry + bzo, side='left', size=5)
    _weld_tick(ax, xLi, zb + rail_h / 2, side='right', size=7)
    _weld_tick(ax, xRi, zb + rail_h / 2, side='left', size=7)
    # W2 — foot↔upright base: 2 front feet + 2 back (ghost) = 4
    _weld_tick(ax, xLo, zb, side='left', size=7)
    _weld_tick(ax, xRo, zb, side='right', size=7)
    _weld_tick(ax, xLo + bxo, zb + bzo, side='left', size=5)
    _weld_tick(ax, xRo + bxo, zb + bzo, side='right', size=5)
    # W3 — bar-end cleat front plate↔upright FRONT face, along the plate's top + bottom edges where it laps the upright:
    # ALL 8 corridor-end cleats (4 bars × 1 corridor end), 2 fillets each
    for bz in bar_zs:
        for px0 in (xLo, xRo - upw):
            ax.add_patch(Rectangle((px0, bz - leg_h6), upw, bar_h6 + leg_h6, fc=C_STEEL, ec=C_OUT, lw=0.9, alpha=0.55, zorder=7.5))   # front plate on the upright
            _weld_tick(ax, px0 + upw / 2, bz + bar_h6, side='up', size=4)
            _weld_tick(ax, px0 + upw / 2, bz - leg_h6, side='down', size=4)
    # W4 — lashing ring↔bar: ALL 4 (top tier)
    for rx in (310, 450, 824, 1000):
        _weld_tick(ax, rx, ring_bz6 + 12, side='up', size=4)
    # W7 — rear-panel bracket leg↔BACK upright inboard face (ghost pair): 3 per upright at the shirt spacer-block heights
    zs7 = lambda Z: zb + (Z / cwp.TOP_Z) * (zt - zb)
    for ux, side, zs in ((xLi + bxo, 'right', cwp.SHIRT_CLEAT_Z), (xRi + bxo, 'left', cwp.SHIRT_CLEAT_Z_FAR)):
        for z in zs:
            _weld_tick(ax, ux, zs7(z + cwp.SHIRT_CLEAT_H / 2) + bzo, side=side, size=5)
    # one leader per weld TYPE
    leader(ax, xLi, zt - upw / 2, xL - 150, zt + 26, f"W1 (×{N_W1} SHS ring-rail ends)", fs=6.6, font=FONT, ha="right")
    leader(ax, xRi, zb + rail_h / 2, xR + 140, zb - 40, f"W9 (×{N_W9} front bottom\nrail ends)", fs=6.6, font=FONT, ha="left", va="top")
    leader(ax, xLo, zb, xLo - 130, zb - 30, "W2 (×4 feet)", fs=6.6, font=FONT, ha="right")
    leader(ax, xRo - upw / 2, bar_zs[2] + bar_h6 + 4, xRo + 130, 430, f"W3 (×{N_BAR} cleats,\ntop + bottom edges)", fs=6.6, font=FONT, ha="left")
    leader(ax, 310, ring_bz6 + 12, 230, 400, f"W4 (×{N_LASH_RINGS} rings,\ntop tier)", fs=6.6, font=FONT, ha="right")
    leader(ax, xRi + bxo, zs7(cwp.SHIRT_CLEAT_Z_FAR[-1] + cwp.SHIRT_CLEAT_H / 2) + bzo, xR + bxo + 60, zt - 40,
           "W7 (×6 rear-panel brackets,\nback pair inboard faces)", fs=6.6, font=FONT, ha="left")
    ax.text(670, -18, "W5 — wall-hanger L-cleat↔inside plate (off-frame; see Plate Schedule, Plate 3)   ·   "
            "W6 — ribbon cross-beam↔walkway bearer (plumbing-corridor ribbon, not the tote frame)\n"
            "W8 — walkway-arm CJ end-plate↔arm (on the arm weldment; Sheet 5)",
            fontsize=5.2, ha="center", va="center", color=C_DIM, **FONT)

    # ── legend ──
    draw_notes(ax, [
        "WELD SCHEDULE (E70xx; §3.5) — a fillet where there is a corner, a flush flare-groove weld where two faces line up:",
        f"W1 — Upright ↔ {fmt_in(IBC_FRAME_RHS)} SHS ring rail: {W['W1']}mm fillet in the corner inside the ring; flush flare-groove weld where the faces line up (×{N_W1} rail ends; SF {w1_sf:.1f} on the corner fillet alone).",
        f"W2 — Foot plate ↔ upright base: {W['W2']}mm fillet on the open side of the plate; flush flare-groove weld where the plate edge lines up with the upright (×4 feet; SF {w2_sf:.1f} on one side's fillet alone).",
        f"W3 — Corridor-end (BC-C) cleat front plate ↔ upright FRONT face: {W['W3']}mm fillet along its top + bottom edges, 2 × {fmt_stock(FRAME_RHS)} (the upright width) (×{N_BAR} cleats; SF {w3_cap / w3_dem:.0f}, demand {w3_dem / 1000:.1f} kN).",
        f"W4 — Lashing ring ↔ front bar: {W['W4']}mm fillet, ALL-AROUND the ring base (×{N_LASH_RINGS} rings; SF {w4_cap / w4_dem:.1f} vs strap WLL {w4_dem / 1000:.1f} kN).",
        f"W5 — Wall-hanger L-cleat ↔ inside plate: {W['W5']}mm fillet (×{N_BAR} hangers; the bar is SCREWED to the L-cleat's front plate — BC-W self-drillers — not welded).",
        f"W6 — Ribbon cross-beam ↔ walkway bearer: {W['W6']}mm fillet, both ends (×{G['n_ribbon']} — on the plumbing-corridor ribbon, not the tote frame).",
        f"W7 — Rear-panel L-bracket leg ↔ back upright inboard face: {W['W7']}mm fillet, both leg edges (×{G['n_rear_brk']}, at the shirt spacer-block heights; RP2).",
        f"W8 — Walkway-arm CJ end-plate ↔ arm end: {W['W8']}mm fillet, ALL ROUND (×{G['n_arms']}; the arm weldment, Sheet 5).",
        f"W9 — Front bottom rail ({fmt_in(IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(IBC_FRONT_RAIL_H)} bar) ↔ front upright: {W['W9']}mm fillet on the top + walkway side; flush flare-groove weld on the side in line with the upright (×{N_W9} rail ends; SF {w9_sf:.1f} on the side fillet alone).",
        "Grind zinc back at all weld zones. The side-board L-brackets are screwed with countersunk thread-cutting screws (SP2 — no hot work on the finished frame).",
    ], 44, -70, spacing=24, fs=6.6, font=FONT, width=1200)

    title_block(ax, f"SHEET 6 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="WELD MAP — W1–W9 LOCATIONS + SCHEDULE",
                scale_note="Schematic — not to scale; weld sizes in mm", height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet6.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet6.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 7 — Cut list, datums + tolerances, fab notes, corner-joint + lashing-ring details
# ═══════════════════════════════════════════════════════════════════════════════
def _cut_list_table(ax, x0, y_top, w):
    """Member cut list + stock summary, rendered from ibc_frame_cutlist (the report's cutlist source)."""
    import textwrap
    cols = (x0 + 10, x0 + 225, x0 + 420, x0 + 495, x0 + 640, x0 + 675)
    heads = ("MEMBER", "SECTION / PLATE", "MATERIAL", "CUT SIZE", "QTY", "NOTE")
    row_h, fs = 22, 5.9
    ax.text(x0 + 10, y_top - 4, "MEMBER CUT LIST — cut sizes are member-to-member butt lengths; add saw kerf",
            fontsize=7, fontweight="bold", va="top", **FONT, zorder=6)
    y = y_top - 30
    for cx, h in zip(cols, heads):
        ax.text(cx, y, h, fontsize=fs, fontweight="bold", va="top", **FONT, zorder=6)
    y -= row_h + 2
    ax.plot([x0 + 6, x0 + w - 6], [y + 6, y + 6], color=C_OUT, lw=0.8, zorder=6)
    for item, sec, mat, size, qty, note in ibc_frame_cutlist.cut_list():
        lines = textwrap.wrap(note, 98) or [""]
        sec_lines = textwrap.wrap(sec, 32) or [""]                       # SECTION + CUT SIZE columns are narrow: wrap long entries
        size_lines = textwrap.wrap(size, 20) or [""]
        for cx, t in zip(cols[:5], (item, "\n".join(sec_lines), mat, "\n".join(size_lines), str(qty))):
            ax.text(cx, y, t, fontsize=fs, va="top", linespacing=row_h / (fs * 1.45), **FONT, zorder=6)
        for k, ln in enumerate(lines):
            ax.text(cols[5], y - k * row_h, ln, fontsize=fs, va="top", color=C_DIM, **FONT, zorder=6)
        y -= row_h * max(len(lines), len(size_lines), len(sec_lines)) + 4
        ax.plot([x0 + 6, x0 + w - 6], [y + 4, y + 4], color="#C8C8C8", lw=0.5, zorder=5)
    y -= 6
    ax.text(x0 + 10, y, f"STOCK (buy sticks; nested with a {fmt_mm(ibc_frame_cutlist.SAW_KERF)} kerf per cut):", fontsize=fs, fontweight="bold", va="top", **FONT, zorder=6)
    y -= row_h + 2
    for sec, pieces, stick in ibc_frame_cutlist.stock_summary():
        L = sum(pieces)
        n = len(ibc_frame_cutlist.nest(pieces, stick * ibc_frame_cutlist.MM_PER_FT))
        ax.text(x0 + 10, y, f"{sec}:  {L / 1000:.2f} m ({L / ibc_frame_cutlist.MM_PER_FT:.1f} ft)  → {n} × {stick} ft sticks",
                fontsize=fs, va="top", **FONT, zorder=6)
        y -= row_h
    ax.add_patch(Rectangle((x0, y - 4), w, y_top - (y - 4), fc="none", ec=C_OUT, lw=1.2, zorder=3))
    return y - 4


def _datum_tol_block(ax, x, y):
    """Datum + tolerance scheme (ibc-stacking-report §3.7)."""
    rows = [
        "DATUMS + TOLERANCES (§3.7):",
        " A = 4-foot underside plane (primary)",
        f" B = front-upright front faces, X{fmt_num(cwp.FRONT_X)}",
        f" C = corridor CL, Yd{fmt_num((NEAR_COL_R + FAR_COL_L) / 2)}",
        " foot coplanarity ⟂A ............. ±1.5mm",
        " upright plumb ⟂A ................ ±2mm over full height",
        " frame diagonal square ........... ±3mm",
        f" foot M12 hole pitch ({FOOT_BOLT_PCD}mm) ...... ±0.5mm",
        " bar-seat / hanger L-cleat Z ...... ±2mm",
        " backing-plate M12 holes ......... ±1mm",
        " corridor clear width ............ +2 / −0mm",
        " rear-panel bracket Z ............ ±2mm",
        " pipe-run L-bracket landing ...... ±2mm",
        " Unspecified: ISO 13920 Class B. Welds: AWS D1.1.",
    ]
    draw_notes(ax, rows, x, y, spacing=22, fs=6.4, font=FONT, width=470)


def _detail_corner_joint(ax, x0, y0):
    """Typical corner joint W1: plan section, upright cut + ring rail butting its face."""
    # ── DETAIL A — TYPICAL CORNER JOINT (W1): plan section, upright CUT + ring rail butting its face ──
    K = DET_K
    _dcell(ax, x0, y0, 340, 380, f"DETAIL A — CORNER JOINT, W1 (plan, {K:g}:1)")
    ux, uy = x0 + 40, y0 + 140                                                                 # upright section lower-left
    us, ut = FRAME_RHS * K, FRAME_T * K
    ax.add_patch(Rectangle((ux, uy), us, us, fc="white", ec=C_OUT, lw=1.6, hatch="///", zorder=5))      # upright, cut
    ax.add_patch(Rectangle((ux + ut, uy + ut), us - 2 * ut, us - 2 * ut, fc="white", ec=C_OUT, lw=1.0, zorder=6))
    rx0, rlen = ux + us, 130                                                            # ring rail butts the upright face
    ax.add_patch(Rectangle((rx0, uy), rlen, us, fc="white", ec=C_OUT, lw=1.6, zorder=5))
    for yy in (uy + ut, uy + us - ut):
        ax.plot([rx0, rx0 + rlen], [yy, yy], color=C_OUT, lw=0.8, ls=(0, (4, 3)), zorder=6)            # rail walls (hidden)
    _break(ax, rx0 + rlen, uy - 4, uy + us + 4)
    fl_ = IBC_WELD_LEG["W1"] * K                                                         # W1 fillet leg
    for yy, sg in ((uy, -1), (uy + us, 1)):
        ax.add_patch(Polygon([(rx0, yy), (rx0, yy + sg * fl_), (rx0 + fl_, yy)], closed=True, fc=C_OUT, ec=C_OUT, zorder=7))
    draw_dim_h(ax, ux, ux + us, uy - 40, fmt_stock(FRAME_RHS), fs=5.8, font=FONT, above=False)
    draw_dim_v(ax, rx0 + rlen + 40, uy, uy + us, fmt_stock(FRAME_RHS), fs=5.8, font=FONT)
    leader(ax, ux + ut / 2, uy + us * 0.6, ux - 8, uy + us + 50, f"{FRAME_T / 25.4:.3f}in WALL", fs=5.8, font=FONT, ha="left")
    leader(ax, rx0 + fl_ / 2, uy + us + fl_ / 2, rx0 + 40, uy + us + 70,
           f"W1 — {IBC_WELD_LEG['W1']}mm FILLET\nin the corner,\nflush groove where\nfaces line up (×{N_W1})", fs=5.8, font=FONT, ha="left")
    ax.text(ux + us / 2, uy - 70, "UPRIGHT (CUT)", fontsize=5.6, ha="center", **FONT, zorder=6)
    ax.text(rx0 + rlen / 2, uy - 70, "RING RAIL", fontsize=5.6, ha="center", **FONT, zorder=6)
    ax.text(x0 + 170, y0 + 30, f"{RHS_IN} A500 Gr.B · rails butt between uprights", fontsize=5.4, ha="center", color=C_DIM, **FONT)


def _detail_lashing_ring(ax, x0, y0, letter):
    """Weld-on lashing ring W4: elevation on the front-bar face."""
    # ── DETAIL B — WELD-ON LASHING RING (W4): elevation on the front-bar face ──
    K = DET_K
    _dcell(ax, x0, y0, 340, 380, f"DETAIL {letter} — LASHING RING, W4 ({K:g}:1)")
    bx0, bz0 = x0 + 15, y0 + 230
    bh = IBC_FRONT_BAR_W * K
    ax.add_patch(Rectangle((bx0, bz0), 310, bh, fc="white", ec=C_OUT, lw=1.4, zorder=4))                 # front bar face
    _break(ax, bx0 + 310, bz0 - 4, bz0 + bh + 4)
    ax.text(bx0 + 42, bz0 + bh - 8, BAR_STOCK, fontsize=5.6, va="top", **FONT, zorder=8)
    rcx = bx0 + 140
    ro, ri = (RING_ID / 2 + RING_T) * K, RING_ID / 2 * K
    rcz = bz0 + bh / 2 - ro + 18                                                         # ring folded down from its base
    ax.add_patch(Circle((rcx, rcz), ro, fc="white", ec=C_OUT, lw=1.6, zorder=6))
    ax.add_patch(Circle((rcx, rcz), ri, fc="white", ec=C_OUT, lw=1.2, zorder=7))
    bw_, bt_ = 46, 26
    ax.add_patch(Rectangle((rcx - bw_ / 2, bz0 + bh / 2 - bt_ / 2), bw_, bt_, fc="white", ec=C_OUT, lw=1.4, hatch="xx", zorder=8))  # integral weld base
    for sx_ in (-1, 1):
        ax.add_patch(Polygon([(rcx + sx_ * bw_ / 2, bz0 + bh / 2 - bt_ / 2), (rcx + sx_ * bw_ / 2, bz0 + bh / 2 + bt_ / 2),
                              (rcx + sx_ * (bw_ / 2 + IBC_WELD_LEG["W4"] * K), bz0 + bh / 2 - bt_ / 2)], closed=True, fc=C_OUT, ec=C_OUT, zorder=8))
    draw_dim_v(ax, bx0 + 30, bz0, bz0 + bh, fmt_stock(IBC_FRONT_BAR_W), fs=5.8, font=FONT)
    draw_dim_h(ax, rcx - ri, rcx + ri, rcz - ro - 22, f"{fmt_dia(RING_ID)} ID", fs=5.8, font=FONT, above=False)
    leader(ax, rcx - (ri + ro) / 2, rcz - 10, bx0 + 6, rcz - 60, f"{fmt_stock(RING_T)}\nTHK RING", fs=5.8, font=FONT, ha="left")
    leader(ax, rcx + bw_ / 2 + 4, bz0 + bh / 2 - 6, rcx + ro + 12, bz0 - 14,
           f"W4 — {IBC_WELD_LEG['W4']}mm\nFILLET, ALL-\nAROUND THE\nBASE (×{N_LASH_RINGS})", fs=5.8, font=FONT, ha="left", va="top")
    ax.text(x0 + 170, y0 + 30, f"McMaster 3028T31 · ring {RING_WLL_LB:,} lb WLL · assembly",
            fontsize=5.4, ha="center", color=C_DIM, **FONT)
    ax.text(x0 + 170, y0 + 14, f"{STRAP_ASSY_WLL_LB:,} lb (~{STRAP_ASSY_WLL_KG:,} kg), ring-limited · grind zinc first",
            fontsize=5.4, ha="center", color=C_DIM, **FONT)


def sheet7():
    """Sheet 7 — member cut list + stock summary."""
    fig, ax = plt.subplots(figsize=(16.5, 15.8))
    ax.set_xlim(-20, 1360); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 1132, "MEMBER CUT LIST + STOCK", fontsize=13, fontweight="bold", ha="center", **FONT)
    y_bot = _cut_list_table(ax, 20, 1105, 1320) - 30
    ax.set_ylim(y_bot, 1160)
    fig.set_size_inches(16.5, 16.5 * (1160 - y_bot) / 1380)
    title_block(ax, f"SHEET 7 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="MEMBER CUT LIST + STOCK",
                scale_note="Table — dims in mm", height=TB_H_IN / fig.get_size_inches()[1])
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet7.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet7.png saved")


def sheet8():
    """Sheet 8 — fabrication details: lash rings (A, B) and the corridor-panel brackets (C rear, D side)."""
    fig, ax = plt.subplots(figsize=(16.5, 10.5))
    ax.set_xlim(-20, 1360); ax.set_ylim(-20, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 875, "FABRICATION DETAILS — LASH RINGS + PANEL BRACKETS", fontsize=13, fontweight="bold", ha="center", **FONT)
    _detail_lash_rings(ax, 20, 470, "A")
    _detail_lashing_ring(ax, 450, 470, "B")
    _detail_rear_bracket(ax, 820, 470, "C")
    _detail_side_bracket(ax, 20, 60, "D")
    draw_notes(ax, [
        "NOTES:",
        f"1. All welds E70xx per §3.5 (W1–W9, Sheet 6); grind zinc at weld zones. A36 plate; A500 Gr.B RHS. Deburr holes. Datums A/B/C + tolerances: Sheet {TOTAL_SHEETS} + §3.7.",
        f"2. Weld-on lashing rings (×{N_LASH_RINGS}, 2 per bar) on the top tier's lower front bar only (Details A + B) — the strap front ends; the bottom tier carries none. 2× 2\" ratchet straps over each stack, {STRAP_ASSY_WLL_KG:,} kg assembly WLL; their wall ends hook the end-wall D-rings (stacking Sheet 2).",
        f"3. Brackets: C rear-panel L welded to the back upright (RP2/W7); RP1 screws the upstand to the rear panel; RP3 screws the rear panel to the glued 2-ply blocks (on the bench), then the shirt to the blocks from the corridor. D side pipe-board L screwed (SP2, 2× 1/4in flat-head thread-cutting 92485A705 into a #1-drilled post wall, countersunk flush so the board butts the leg — no weld) → tee-nut + CSK (SP1).",
        f"4. Where used: A/B {N_LASH_RINGS} lash rings · C {ibc_frame_cutlist.geometry()['n_rear_brk']} rear-panel brackets · D {ibc_frame_cutlist.geometry()['n_side_brk']} side-panel pipe-run brackets. Hanger + bar cleat → Sheet 4.",
    ], 470, 420, spacing=24, fs=6.4, font=FONT, width=870, wrap=140)
    title_block(ax, f"SHEET 8 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="FABRICATION DETAILS — LASH RINGS + PANEL BRACKETS",
                scale_note=f"Schematic sections — not to scale (B {DET_K:g}:1); dims in mm", height=TB_H_IN / fig.get_size_inches()[1])
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet8.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet8.png saved")


def sheet9():
    """Sheet 9 — datums + tolerances, the typical corner joint (W1) and the material + fabrication notes."""
    fig, ax = plt.subplots(figsize=(16.5, 9.6))
    ax.set_xlim(-20, 1360); ax.set_ylim(80, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 875, "DATUMS, TOLERANCES + FABRICATION NOTES", fontsize=13, fontweight="bold", ha="center", **FONT)
    _datum_tol_block(ax, 40, 836)
    _detail_corner_joint(ax, 640, 470)
    draw_notes(ax, [
        "MATERIAL + FABRICATION NOTES (IBC-CORRIDOR METAL FRAME):",
        f"1. All frame RHS: {RHS_IN} steel, A500 Grade B; plates A36. Fillet welds per §3.5, E70xx, continuous: W1 upright↔ring {IBC_WELD_LEG['W1']}mm, W2 foot↔upright {IBC_WELD_LEG['W2']}mm, W3 BC-C cleat front plate↔upright front face {IBC_WELD_LEG['W3']}mm (top + bottom), W4 lashing ring {IBC_WELD_LEG['W4']}mm, W5 hanger L-cleat↔inside plate {IBC_WELD_LEG['W5']}mm, W7 rear-panel bracket {IBC_WELD_LEG['W7']}mm, W8 walkway-arm end-plate {IBC_WELD_LEG['W8']}mm, W9 front bottom rail {IBC_WELD_LEG['W9']}mm (map: Sheet 6).",
        f"2. Floor feet (×4): {fmt_in(FOOT_PLATE)} × {fmt_in(FOOT_PLATE_D)} × {fmt_in(FOOT_PLATE_T)} plate welded to each leg base, flush with its tote-side face; each bolts ({FOOT_BOLT_N}× M12 in the corridor-side tab, FA2) to the corridor-only floor-anchor sub-plate (FA1 → cross-members; §3.6). Front feet shift +{fmt_mm(IBC_FRONT_FOOT_DX)} clear of the tray.",
        f"3. Front retaining bars (×{N_BAR}, {BAR_STOCK} RHS, 2/tote face, front face flush with the uprights' front face): each end drops into a {BC_PLATE} plate L-cleat and is held by {IBC_BC_SCREW_N}× #12-14 × {fmt_in(IBC_BC_SCREW_L)} self-drillers through Ø{SCREW_CLR:g} holes in its front plate into the bar's front wall — corridor end BC-C (front plate laps the upright, welded W3), wall end BC-W (L welded to the {fmt_in(HANGER_T)} inside wall plate, W5). Nothing passes through the bar or past the tote face.",
        f"4. Wall hangers (×{N_BAR}): the inside plate + a {WH_BACK} EXTERIOR backing plate clamp the container wall with 2× M12×{IBC_WH_BOLT_L} (WH, hex heads outside on a flat washer + {WALL_BOLT_HEAD_SHIMS} shims, {fmt_mm(BACK_BOLT_PITCH)} pitch); a steel crush sleeve on each bolt fills the corrugation hollow so the preload cannot collapse it.",
        f"5. Weld-on lashing rings (×{N_LASH_RINGS}, 2 per bar) on the top tier's lower front bar only (Sheet 8, Details A + B) — the strap front ends; the bottom tier carries none. 2× 2\" ratchet straps over each stack, {STRAP_ASSY_WLL_KG:,} kg assembly WLL; their wall ends hook the end-wall D-rings (stacking Sheet 2).",
        "6. Grind zinc back at every weld zone. Deburr all holes; break sharp edges. Finish after welding + drilling: powder coat, flat black, one batch with the walkway (mask threads + faying faces); paint fallback (§3.8).",
        f"7. Total frame weight: ~{int(ibc_frame_cutlist.frame_weight_kg() + 0.5)} kg — every frame member in the Sheet 7 cut list (section × length × {ibc_frame_cutlist.RHO_STEEL:,} kg/m³) + M12 + BC self-driller hardware + 8% weld/primer + the {IBC_MAT_N_STRIPS} friction-mat strips; the walkway arm weldments are carried in the walkway weight.",
    ], 30, 450, spacing=24, fs=6.6, font=FONT, width=1300, wrap=200)
    title_block(ax, f"SHEET 9 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="DATUMS, TOLERANCES, CORNER JOINT + FAB NOTES",
                scale_note=f"Detail A {DET_K:g}:1; dims in mm", height=TB_H_IN / fig.get_size_inches()[1])
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet9.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet9.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating IBC support frame drawings...")
    sheet1()
    sheet2()
    sheet3()
    sheet4()
    sheet5()
    sheet6()
    sheet7()
    sheet8()
    sheet9()
    print("Done.")
