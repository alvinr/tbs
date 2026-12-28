#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_panel_layout.py — Two plumbing panels + the corridor backside.

The water system has two physically separate plumbing panels:

CORRIDOR PLUMBING PANEL (panel-layout.png) — 18mm plywood spanning the 270mm
IBC plumbing corridor (Yd=1046–1316), perpendicular to the sealed end wall.
Carries the transfer pumps + the Blue-supply accumulator:
  Pump column (bottom→top): ACC-01 + P-01 (Blue supply) + P-02 (Brown recycle) +
  P-05 (Brown drain) + P-03 (Waste evac).
  Ball valves: BV-01 (P-01 suction), BV-02 (P-05 suction), BV-03 (P-02 suction),
  BV-07 (P-03 suction).  P-02 discharges to ACC-02 on the pinhole-wall skid.

PINHOLE WALL PLUMBING PANEL (pinhole-panel.png) — the filter train + the
tray-drain skid, mounted on the pinhole wall:
  Tray-drain skid row P-04 (tray-sump pump) · SV-02 (pH sample) · 3W-DV-02, UNDER
  the 3-stage Big Blue filter stack (F-01 5µm → F-02 KDF-55 → F-03 GAC) + SV-01
  (pH sample, raised) + DV-01 (filtered diverter) + ACC-02 (recycle-spray damper).
  Flow: tray sump → P-04 → SV-02 → DV-02 → F-01 → F-02 → F-03 → SV-01 → DV-01 →
        (recycle / Waste).

Plus TWO corridor spine side-sections — opposite faces of the drain-riser
spine, looking along Yd:
  panel-spine-view-a.png — −Yd INTAKE face (suctions, recycle, fills, merge).
  panel-spine-view-b.png — +Yd DISCHARGE face (pump discharges); a mirror of A.
Both share all structure + fittings/valves/diverters as landmarks; each face's
own pipe runs are drawn only on its own sheet.

Outputs: docs/assets/panel-layout.png, docs/assets/pinhole-panel.png,
         docs/assets/panel-spine-view-a.png, docs/assets/panel-spine-view-b.png
"""

import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from tbs_constants import C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE, C_PIPE_FITTING
from tbs_constants import PWP_STUD_X, PWP_STUD_Z, WALL_STUD_D, WALL_STUD_L, WALL_STUD_HOLE_D, WALL_STUD_WASHER_OD
from tbs_constants import PWP_JOINT_X, ACC_BODY_H, HOSE_CLAMP_BAND_W, HOSE_CLAMP_BAND_T
from tbs_constants import C_OUT, C_DIM, C_STEEL, DIAGRAMS_DIR, PUMP_PIPE_OD, PUMP_PIPE_WALL, DIAGRAM_DPI, FONT, C_WALL
from tbs_constants import CPANEL_CORNER_CUT, CPANEL_X, CPANEL_SHIRT_X, CPANEL_YD, CPANEL_W, CPANEL_Z0, CPANEL_H, CPANEL_Z1, CPANEL_SHIRT_Z0, CPANEL_SHIRT_Z1, CPANEL_SHIRT_H, IBC_FRAME_TOP_Z, IBC_FRAME_RHS, FLOOR_PLATE_T, IBC_FOOT_PLATE_T
from tbs_constants import EQPANEL_T, CORRIDOR_W, WALKWAY_H, BB_H, SUMP_SUCTION_WALL_RUN_Z
from tbs_constants import FILTER_STANDOFF_T, FILTER_STANDOFF_H, FILTER_EAR_T, FILTER_EAR_H, BB_CAP_OD
from tbs_constants import FILTER_SCREW_L, FILTER_SCREW_TIP_IN, TEENUT_M6_L, TEENUT_M6_FLANGE_D, TEENUT_M6_FLANGE_T, TEENUT_M6_CBORE_D, TEENUT_M6_CBORE_DEPTH
from tbs_constants import BB_OD, PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_TOP_Z, PWP_FILTER_BOT_Z, PWP_FILTER_HEAD_Z, PWP_SV01_X, PWP_SV01_Z, PWP_SROW_Z0, PWP_SV02_Z, PWP_DV02_Z, PWP_ACC2_X, PWP_ACC2_Z0, PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_Z0, PWP_PANEL_H
from tbs_drawing import mirror_view, draw_dim_h, draw_dim_v, leader, draw_notes, draw_pipe_path as _tbs_pipe_path, valve_ball, valve_3way, valve_check, fmt_mm, fmt_dia, fmt_num
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
import generate_corridor_water_panel as cwp   # corridor-panel geometry — single source for the side-section (was hard-coded + stale)
import generate_pinhole_water_panel as pw     # owns the Cct-C distribution block on the rear panel
from tbs_title_block import title_block


from water_3d import water_3d   # the live water.skp build, captured in-process (shared with the IBC stacking sheets)


# ── Panel geometry ────────────────────────────────────────────────────────
# Corridor front elevation: horizontal = Yd from the corridor near edge (PANEL_YD), vertical = Z AFF.
PANEL_T      = EQPANEL_T    # plywood thickness (mm)
PANEL_YD     = cwp.YD_NEAR  # 1046 — corridor near edge Yd = the elevation's Yd origin
BOARD_Y0     = CPANEL_YD - PANEL_YD   # 50.8 — rear panel + shirt near edge (between the rear uprights)
from tbs_constants import WALKWAY_W   # standard walkway width (mm)
WALKWAY_Z    = WALKWAY_H   # walkway grating top (mm AFF)

PANEL_W  = CPANEL_W     # 165 — rear panel + shirt board width (Yd)
PANEL_H  = CPANEL_H     # 2140 — rear panel board height
SHIRT_H  = CPANEL_SHIRT_H   # 1575 — pump shirt height
FRAME_BASE_Z = FLOOR_PLATE_T + IBC_FOOT_PLATE_T   # 20.6 — deep-box upright base

# ── Shurflo 2088 pump dimensions ─────────────────────────────────────────
PUMP_W   = 2 * cwp.PVB_R                  # 100 — upright body Ø (3D pump_unit)
PUMP_BODY_H = cwp.PVB_H                   # 180 — body height
PUMP_H   = cwp.PVB_H + cwp.PCAP_H         # 210 — body + head
PORT_ZOFF = cwp.PVB_H - 18                # 162 — port centerline above the pump base (3D pz)
from tbs_constants import IBC_D    # IBC tote depth (mm) — used by the cross-section strip
PUMP_GAP = 40    # vertical gap between pumps (mm)
PORT_HALF = 30   # half of port-to-port spacing (mm)

# ── Accumulator ───────────────────────────────────────────────────────────
ACC_OD  = 2 * cwp.ACC_R    # 127 — body OD (mm)
ACC_LEN = 200    # body length (mm) — real SeaFlo 0.75L ~200; KEEP IN SYNC with the 3D equipment_panel() ACC cylinder

# ── Filter housing (separate, 4.5"×20") ──────────────────────────────────
FILT_OD  = BB_OD   # housing OD (mm) — real Big Blue 4.5×20 (diameter same 10↔20")
FILT_H   = BB_H   # total height (mm) — head + sump (4.5×20)
FILT_GAP = 30    # gap between housings (mm)
FILT_HEAD = 70   # head section height (mm)

# ── Layout on panel face (panel-relative coordinates) ────────────────────
# Horizontal axis = Yd from left edge (0=near wall, 270=far wall)
# Vertical axis = Z from panel bottom (0=bottom, 2060=top)

# Two-column pump centers (shared by both panels' pump drawing)
PUMP_COL = PUMP_W // 2               # = 63mm — left column center
PORT_IN_YD  = PUMP_COL + PORT_HALF   # right — inlet (suction)
PORT_OUT_YD = PUMP_COL - PORT_HALF   # left — outlet (discharge)

R_COL = PANEL_W - PUMP_COL           # = 207mm — right pump column center (symmetric)
R_PORT_IN  = R_COL + PORT_HALF       # 205 — right (inlet/suction)
R_PORT_OUT = R_COL - PORT_HALF       # 145 — left (outlet/discharge)

# ── CORRIDOR PANEL layout ────────────────────────────────────────────────
# Single vertical column of four upright pumps + ACC-01 (matches the 3D
# generate_corridor_water_panel.py).  All pumps centered on the corridor center
# (3D Yd1181 → panel-Yd 135); IN/suction on the LEFT (panel-Yd 55 = 3D Yd1101,
# faces -Yd / near wall), OUT/discharge on the RIGHT (panel-Yd 215 = 3D Yd1261).
# Bottom→top: ACC-01 (dead-leg), P-01, P-04, P-05, P-03.  Z is the 3D Z AFF.
PUMP_COL_C    = cwp.CTR_Y - PANEL_YD      # 135 — pump-column center (3D Yd1181)
CORR_PORT_IN  = cwp.PIY - PANEL_YD        # 71.5 — IN port TIP (Shurflo 2088-554-144: 127mm across the tips)
CORR_PORT_OUT = cwp.POY - PANEL_YD        # 198.5 — OUT port TIP
LANE_IN  = cwp.PORT_TURN_YD_IN - PANEL_YD    # near-board suction riser lane (adapter + turn elbow off the IN tip)
LANE_OUT = cwp.PORT_TURN_YD_OUT - PANEL_YD   # 237 — far-board discharge riser lane

# Pump body bases (Z AFF):
P01_Z = cwp.PSTACK["P-01"]   # P-01 Blue supply
P04_Z = cwp.PSTACK["P-04"]   # P-02 Brown recycle (in the tray-drain pump's vacated corridor slot)
P05_Z = cwp.PSTACK["P-05"]   # P-05 Brown drain
P03_Z = cwp.PSTACK["P-03"]   # P-03 Waste drain

# ACC-01 — Ø127 × 200 cylinder at the very bottom, below P-01.
ACC_YD = PUMP_COL_C
ACC_Z  = cwp.ACC_Z0       # ACC bottom (3D ACC_Z0)
ACC_PORT_Z = cwp.ACC_PZ   # ACC IN/OUT port centerline (3D ACC_PZ)
ACC_PORT_L = 30                          # ACC IN/OUT port stub length (= the 3D port cylinders)

# ── PINHOLE WALL PANEL layout ────────────────────────────────────────────
# 3 filter housings stacked vertically (sump-down) at BOTTOM; P-02 above.
# F-01 (coarsest) at top, F-03 (finest) at bottom: gravity-assisted series flow.
FILT_COL = PANEL_W // 2               # filter column center — centered on panel
F01_Z = 2 * (FILT_H + FILT_GAP)      # = 740 (top — P-02 feeds here first)
F02_Z = FILT_H + FILT_GAP            # = 370 (middle)
F03_Z = 0                             # = 0   (bottom — filtered exit)
FILT_STACK_TOP = F01_Z + FILT_H       # = 1080

P02_COL = PANEL_W // 2                # P-02 centered above the filter stack
P02_PORT_IN_YD  = P02_COL + PORT_HALF
P02_PORT_OUT_YD = P02_COL - PORT_HALF
P02_Z = FILT_STACK_TOP + 60          # P-02 sits 60mm above the filter stack

# ── Colors ────────────────────────────────────────────────────────────────
C_FRAME      = "#1A1A1A"
C_FRAME_FILL = "#B0B0B8"
C_PLY        = "#D4C8A0"
C_PLY_EC     = "#A09060"
C_BLUE       = C_PIPE_FRESH
C_BLUE_EC    = "#1A5A8A"
C_BROWN      = C_PIPE_RECYCLE
C_BROWN_EC   = "#5A3A20"
C_BLACK_SYS  = C_PIPE_WASTE
C_BLACK_EC   = "#444444"
C_FILTER     = "#4A90D9"
C_PUMP_BODY  = "#E0D0C0"
C_PUMP_EC    = "#806040"
C_ACC        = "#5A9ACC"
C_PIPE_FILL  = C_PIPE_FITTING   # port stubs — neutral (black = waste only)
C_PIPE_EC    = "#5A5F66"
C_NEW        = "#22AA44"
C_WALK       = "#A8D8A8"
C_WALL_HATCH = "#999999"

# ── Layout ───────────────────────────────────────────────────────────────
FW  = 13.0
FH  = 34.5

X_SHOW_L = -130
X_SHOW_R = 400
Z_SHOW_L = -100
Z_SHOW_R = 2300

OX = 104
OZ = 260


def sx(x_mm):
    return OX + (x_mm - X_SHOW_L)


def sz(z_mm):
    return OZ + (z_mm - Z_SHOW_L)


# ── Figure setup ─────────────────────────────────────────────────────────
# `ax` is the current panel axes; each draw_*_panel() rebinds it via _new_panel_fig().
ax = None


def _new_panel_fig():
    """Create a fresh figure + axes for a panel front elevation; rebinds global ax."""
    global ax
    fig, ax = plt.subplots(1, 1, figsize=(FW, FH), dpi=DIAGRAM_DPI)
    ax.set_xlim(0, FW * 80)
    ax.set_ylim(0, FH * 80)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


def rect(x, z, w, h, fc, ec=C_FRAME, lw=1.0, zorder=5, alpha=1.0):
    """Rectangle in panel coords."""
    ax.add_patch(mpatches.Rectangle(
        (sx(x), sz(z)), w, h,
        fc=fc, ec=ec, lw=lw, zorder=zorder, alpha=alpha))


def circ(x_c, z_c, r, fc, ec=C_FRAME, lw=1.0, zorder=5, alpha=1.0):
    """Circle in panel coords."""
    ax.add_patch(plt.Circle(
        (sx(x_c), sz(z_c)), r,
        fc=fc, ec=ec, lw=lw, zorder=zorder, alpha=alpha))


# ── Shared plumbing constants + helpers (used by both panel elevations) ────
PIPE_OD = PUMP_PIPE_OD
PIPE_WALL = PUMP_PIPE_WALL
BV_R = 15                     # valve half-diagonal (mm in panel coords)

# Pipe layer zorders
Z_BLACK = 6
Z_BROWN = 7
Z_BLUE  = 8
Z_DISCH = 9    # discharge riser draws OVER suction pipes

PORT_DROP = 30               # discharge route drops below port Z
SUCT_RISE = 50               # suction route rises above port Z

# Flow arrow style
_AW = 25
_arrow_kw = dict(arrowstyle="-|>", lw=1.5, mutation_scale=8)


def draw_pipe_path(ax, x_pts, z_pts, od_mm, wall_mm,
                   fc, ec=C_FRAME, bore_fc="white",
                   elbow_r=None, zorder=8, sxf=None, szf=None):
    """Thin wrapper → tbs_drawing.draw_pipe_path (canonical body).  Front view
    uses global sx/sz; the backside section passes identity via sxf/szf."""
    _tbs_pipe_path(ax, x_pts, z_pts, od_mm, wall_mm, fc, ec=ec,
                   bore_fc=bore_fc, elbow_r=elbow_r, zorder=zorder,
                   sx=(sxf if sxf is not None else sx),
                   sz=(szf if szf is not None else sz))


def draw_symbol_key(ax_t, x, y_top, *, r=11, row=58, fs=6.5, w=300):
    """P&ID valve symbol key/legend drawn in `ax_t` data coords.  `x, y_top` anchors
    the SCREEN top-left corner; rows step DOWN by `row`.  Draws the box, a title, then
    a ball / 3-way / check sample with its name.  Reversed-x axes (the mirrored spine
    View B) are handled: all horizontal layout follows the screen reading direction so
    the symbols+labels stay left-to-right and the check-valve arrow points right.."""
    # +1 normal axis, -1 if the x-axis is reversed (xlim flipped) — every horizontal
    # offset below is multiplied by `dxs` so layout is in SCREEN space.
    xl = ax_t.get_xlim()
    dxs = -1 if xl[0] > xl[1] else 1
    flow_dir = "right" if dxs == 1 else "left"     # screen-rightward arrow
    box_h = 4 * row + 18
    ax_t.add_patch(mpatches.Rectangle((x, y_top - box_h), w * dxs, box_h,
                   fc="#FAFAFA", ec=C_DIM, lw=0.8, zorder=14))
    ax_t.text(x + dxs * w / 2, y_top - 20, "VALVE SYMBOL KEY",
              ha="center", va="center", fontsize=fs + 1, color=C_OUT,
              fontweight="bold", zorder=16, **FONT)
    sym_x = x + dxs * 30
    txt_x = x + dxs * 58
    rows = [
        ("ball",  "BALL VALVE"),
        ("3way",  "3-WAY DIVERTER"),
        ("check", "CHECK VALVE (CV)"),
    ]
    for i, (kind, name) in enumerate(rows):
        cy = y_top - 60 - i * row
        if kind == "ball":
            valve_ball(ax_t, sym_x, cy, r, C_OUT, vert=False, zorder=15)
        elif kind == "3way":
            valve_3way(ax_t, sym_x, cy, r, C_OUT, ports=("left", "right", "down"),
                       zorder=15)
        else:
            valve_check(ax_t, sym_x, cy, r, C_OUT, flow=flow_dir, zorder=15)
        ax_t.text(txt_x, cy, name, ha="left", va="center", fontsize=fs,
                  color=C_DIM, zorder=16, **FONT)


def draw_ball_valve(x, z, label, color):
    """P&ID ball valve (bowtie + centre ball) at (x, z) in panel mm coords, on a
    vertical riser, with the label set just to the side (clear of the ball)."""
    valve_ball(ax, sx(x), sz(z), BV_R, color, vert=True)
    lbl = label.replace("\n", "-")
    ax.text(sx(x + BV_R) + 6, sz(z) + 6, lbl, ha="left", va="center",
            fontsize=5, color=color, fontweight="bold", zorder=14, **FONT)


# ═══════════════════════════════════════════════════════════════════════════
#  CORRIDOR PLUMBING PANEL — FRONT ELEVATION
#  Looking at panel from open end (viewer facing +X toward sealed wall).
#  RIGHT = near wall (Yd=1046), LEFT = far wall (Yd=1316); drawn along Yd, then mirrored (mirror_view).
#  Single upright pump column: ACC-01 + P-01 + P-02 + P-05 + P-03.
# ═══════════════════════════════════════════════════════════════════════════
def draw_corridor_panel():
    fig = _new_panel_fig()
    EXIT_L = -70    # label column past the left corridor edge (near wall / walkway)
    EXIT_R = 340    # label column past the right corridor edge (far wall / sealed end)

    # Title above panel
    ax.text(sx(PANEL_W / 2), sz(Z_SHOW_R) + 12,
            "FRONT ELEVATION — CORRIDOR PLUMBING PANEL",
            ha="center", va="bottom",
            fontsize=8, color=C_DIM, fontweight="bold", zorder=10, **FONT)

    # 1. Deep-box frame (ghost): the corner uprights at both corridor edges + the rear ring rails.
    S = IBC_FRAME_RHS
    for y0 in (0, CORRIDOR_W - S):
        rect(y0, FRAME_BASE_Z, S, IBC_FRAME_TOP_Z - FRAME_BASE_Z, C_FRAME_FILL, C_OUT, lw=0.6, zorder=2, alpha=0.25)
    for z0 in (FRAME_BASE_Z, IBC_FRAME_TOP_Z - S):
        rect(S, z0, CORRIDOR_W - 2 * S, S, C_FRAME_FILL, C_OUT, lw=0.6, zorder=2, alpha=0.25)
    ax.plot([sx(0), sx(CORRIDOR_W)], [sz(0), sz(0)], color=C_OUT, lw=1.5, zorder=3)
    leader(ax, sx(CORRIDOR_W - S / 2), sz(IBC_FRAME_TOP_Z - S / 2), sx(EXIT_R), sz(IBC_FRAME_TOP_Z + 40),
           f"DEEP-BOX FRAME (ghost)\n2in SHS uprights + rings,\ntop Z={fmt_mm(IBC_FRAME_TOP_Z)}",
           fs=5.0, color=C_DIM, ha="left", va="center", font=FONT)

    # 2. Rear panel (frame-bound, full height) + the pump shirt 36mm in front of it (both 18mm exterior ply).
    rect(BOARD_Y0, CPANEL_Z0, PANEL_W, PANEL_H, C_PLY, C_PLY_EC, lw=1.6, zorder=3, alpha=0.45)
    rect(BOARD_Y0, CPANEL_SHIRT_Z0, PANEL_W, SHIRT_H, C_PLY, C_PLY_EC, lw=1.4, zorder=3.5, alpha=0.6)
    _rz = (CPANEL_Z1 + pw.DIST_BLOCK_Z) / 2                # open rear-panel face above the dist block
    leader(ax, sx(BOARD_Y0 + PANEL_W / 2), sz(_rz), sx(EXIT_R), sz(_rz),
           f"REAR PANEL — {fmt_mm(PANEL_T)} exterior ply\n{fmt_mm(PANEL_W)} × {fmt_mm(PANEL_H)}, face X={fmt_num(CPANEL_X)}",
           fs=5.0, color=C_PLY_EC, ha="left", va="center", font=FONT)
    _sz = (P05_Z + PUMP_H + P03_Z) / 2                     # shirt face in the P-05 / P-03 gap
    leader(ax, sx(BOARD_Y0 + PANEL_W), sz(_sz), sx(EXIT_R), sz(_sz),
           f"PUMP SHIRT — {fmt_mm(PANEL_T)} exterior ply\n{fmt_mm(PANEL_W)} × {fmt_mm(SHIRT_H)}, face X={fmt_num(CPANEL_SHIRT_X)}\n"
           f"(pumps + ACC-01 mount to it)",
           fs=5.0, color=C_PLY_EC, ha="left", va="center", font=FONT)

    # 3. Cct-C 12V distribution block on the rear panel's front face, above the shirt (cables down the chase).
    bx0, by0, bz0, _bdx, bdy, bdz = pw.dist_block_box()
    rect(by0 - PANEL_YD, bz0, bdy, bdz, "#3A3A42", C_OUT, lw=1.0, zorder=7)
    leader(ax, sx(by0 - PANEL_YD + bdy), sz(bz0 + bdz / 2), sx(EXIT_R), sz(bz0 + bdz / 2 + 25),
           "12V DIST. BLOCK (Cct C1)\non the rear panel face,\ncables down the chase",
           fs=5.0, color=C_OUT, ha="left", va="center", font=FONT)

    # ── #29 pump-run SIDE SUPPORT BOARDS — edge-on at the near/far corridor walls (this
    #    front-elevation plane cuts through them); each is an 18mm ply board recessed flush on
    #    screwed steel L-brackets (SP2), the risers P-clipped to it. NEAR wall = local Yd 0 (lower +
    #    upper board, the upper backing BV-02/BV-07); FAR wall = local Yd PANEL_W. Z extents from cwp.SB_*.
    SB_T = 18
    for xb, z0b, z1b in ((0, cwp.SB_NEAR_Z[0], cwp.SB_NEAR_Z[1]), (0, cwp.SB_NEAR_UP_Z[0], cwp.SB_NEAR_UP_Z[1]),
                         (CORRIDOR_W - SB_T, cwp.SB_FAR_Z[0], cwp.SB_FAR_Z[1]), (CORRIDOR_W - SB_T, cwp.SB_FAR_UP_Z[0], cwp.SB_FAR_UP_Z[1])):
        rect(xb, z0b, SB_T, z1b - z0b, C_PLY, C_PLY_EC, lw=1.0, zorder=6, alpha=0.9)
    # S-05 / S-03 drain-pump switch boxes on the near-upper board (edge-on from here), toggle toward the corridor.
    for pump, sw in (("P-05", "S-05"), ("P-03", "S-03")):
        z0 = cwp.DSW_Z0[pump]
        ax.add_patch(mpatches.Rectangle((sx(SB_T), sz(z0)), cwp.DSW_D, cwp.DSW_H, fc="none", ec="#6A6F74",
                                        lw=0.9, ls=(0, (3, 1.5)), zorder=9))
        ax.text(sx(SB_T + 4), sz(z0 + cwp.DSW_H - 4), f"{sw}\nSWITCH\nBOX", ha="left", va="top",
                fontsize=4.0, color="#4A4F54", fontweight="bold", zorder=10, **FONT)
    leader(ax, sx(SB_T / 2), sz((P05_Z + PUMP_H + P03_Z) / 2), sx(EXIT_L), sz((P05_Z + PUMP_H + P03_Z) / 2),
           "NEAR SIDE\nSUPPORT BOARDS\n(edge-on, on\nscrewed\nL-brackets)", fs=4.0, color=C_PLY_EC,
           ha="right", va="center", font=FONT)
    ax.text(sx(CORRIDOR_W + 8), sz(cwp.SB_FAR_Z[0] + 120), "FAR SIDE\nSUPPORT BOARDS\n(edge-on)",
            ha="left", va="center", fontsize=4.0, color=C_PLY_EC, zorder=9, **FONT)

    # ── PUMPS — SINGLE VERTICAL COLUMN ────────────────────────────────────
    #   Bottom→top: ACC-01 (below P-01), P-01, P-02, P-05, P-03 — all on the corridor
    #   center (3D CTR_Y).  Each upright body takes its IN port on the −Yd (near) side and its
    #   OUT on +Yd (far), 127mm across the tips (Shurflo 2088-554-144 datasheet).
    _draw_pump(PUMP_COL_C, P01_Z, "P-01", "BLUE\nSUPPLY", C_BLUE, C_BLUE_EC)
    _draw_pump(PUMP_COL_C, P04_Z, "P-02", "BROWN\nRECYCLE", C_BROWN, C_BROWN_EC)
    _draw_pump(PUMP_COL_C, P05_Z, "P-05", "BROWN\nDRAIN", C_BROWN, C_BROWN_EC)
    _draw_pump(PUMP_COL_C, P03_Z, "P-03", "WASTE\nDRAIN", C_BLACK_SYS, C_BLACK_EC)

    # ── ACC-01 — Ø127 × 200 at the very bottom, below P-01; IN (+Yd) / OUT (−Yd) side ports ──
    rect(ACC_YD - ACC_OD / 2, ACC_Z, ACC_OD, ACC_LEN,
         C_ACC, C_BLUE_EC, lw=1.2, zorder=6, alpha=0.7)
    ax.text(sx(ACC_YD), sz(ACC_Z + ACC_LEN / 2 + 12),
            "ACC-01", ha="center", va="center",
            fontsize=7, color="white", fontweight="bold", zorder=8, **FONT)
    rect(ACC_YD - ACC_OD / 2 - HOSE_CLAMP_BAND_T, ACC_Z + ACC_BODY_H / 2 - HOSE_CLAMP_BAND_W / 2, ACC_OD + 2 * HOSE_CLAMP_BAND_T,
         HOSE_CLAMP_BAND_W, C_STEEL, C_FRAME, lw=0.6, zorder=7)            # worm-drive band clamp → through the shirt
    for y0, y1, z0, z1 in cwp.ACC_SHIRT_SLOTS:                              # its two slots, behind the body
        ax.add_patch(mpatches.Rectangle((sx(y0 - PANEL_YD), sz(z0)), y1 - y0, z1 - z0, fc="none", ec=C_OUT, lw=0.8, ls=(0, (3, 1.5)), zorder=8))
    ax.text(sx(ACC_YD), sz(ACC_Z + ACC_LEN / 2 - 40),
            f"{fmt_dia(ACC_OD)}", ha="center", va="center",
            fontsize=5, color="white", zorder=8, **FONT)
    for y0 in (ACC_YD - ACC_OD / 2 - ACC_PORT_L, ACC_YD + ACC_OD / 2):
        rect(y0, ACC_PORT_Z - PIPE_OD / 2, ACC_PORT_L, PIPE_OD, C_PIPE_FILL, C_PIPE_EC, lw=0.5, zorder=Z_DISCH + 2)

    # ── Zone label ────────────────────────────────────────────────────────
    ax.text(sx(CORRIDOR_W + 8), sz(P05_Z + 60),
            "PUMP COLUMN\n(4 transfer pumps,\nupright, in line)",
            ha="left", va="center",
            fontsize=5.5, color=C_PUMP_EC, fontweight="bold", zorder=10, **FONT)

    # ════════════════════════════════════════════════════════════════
    #  PLUMBING — read from the live 3D build (water_3d).  Every run off a port turns one
    #  elbow onto its side-board lane (IN → near board LANE_IN, OUT → far board LANE_OUT)
    #  after a ½" adapter leg.  Runs are drawn in this plane up to their first leg along X;
    #  that leg is marked end-on (⊙ toward the walkway / −X, ⊗ away behind the panel / +X).
    #  The suction risers share the near-board lane at different X depths, so they overlap
    #  in this elevation — their full routes are on Spine View A.
    # ════════════════════════════════════════════════════════════════
    W = water_3d()

    def py(p):
        return p[1] - PANEL_YD, p[2]

    def endon(y, z, toward):
        r = PIPE_OD / 2 + 2
        circ(y, z, r, "white", C_FRAME, lw=1.0, zorder=Z_DISCH + 1)
        if toward:
            circ(y, z, 2.6, C_FRAME, C_FRAME, lw=0.5, zorder=Z_DISCH + 2)
        else:
            for sgn in (1, -1):
                ax.plot([sx(y - r * 0.6), sx(y + r * 0.6)], [sz(z - sgn * r * 0.6), sz(z + sgn * r * 0.6)],
                        color=C_FRAME, lw=0.9, zorder=Z_DISCH + 2)

    def from_tip(tip):
        """The 3D run that starts or ends on this port tip, ordered FROM the tip."""
        for wps in W["runs"].values():
            for seq in (wps, wps[::-1]):
                if math.dist(seq[0], tip) < 0.6:
                    return seq
        raise KeyError(f"no 3D run meets port tip {tip}")

    def port_run(tip, fc, label, side, label_z=None):
        seq = from_tip(tip)
        ys, zs = [], []
        for a, b in zip(seq, seq[1:]):
            if not ys:
                ys.append(py(a)[0]); zs.append(py(a)[1])
            if abs(b[0] - a[0]) > 0.5 and abs(b[1] - a[1]) < 0.5 and abs(b[2] - a[2]) < 0.5:
                endon(ys[-1], zs[-1], toward=b[0] < a[0])
                break
            ys.append(py(b)[0]); zs.append(py(b)[1])
        leg = math.hypot(ys[-1] - ys[-2], zs[-1] - zs[-2]) if len(ys) > 2 else PIPE_OD
        if leg < PIPE_OD:                # sub-OD last leg into a side port: socket it over the port stub so the elbow can form
            k = (leg + ACC_PORT_L) / leg
            ys[-1] = ys[-2] + (ys[-1] - ys[-2]) * k; zs[-1] = zs[-2] + (zs[-1] - zs[-2]) * k
        draw_pipe_path(ax, ys, zs, PIPE_OD, PIPE_WALL, fc=fc, zorder=Z_DISCH)
        if label:
            ex = EXIT_L if side == "left" else EXIT_R
            lz = zs[-1] if label_z is None else label_z
            leader(ax, sx(ys[-1]), sz(zs[-1]), sx(ex), sz(lz), label, fs=5.2, color=fc,
                   ha="right" if side == "left" else "left", va="center", font=FONT)
        return ys[-1], zs[-1]

    LBL_DODGE = 130                 # P-04's suction label drops below the two panel-height dim labels it would cross
    stacks = [("P-01", C_BLUE, "FROM IBC-1 (BLUE)\n−X, up past BV-01,\nbehind panel to IBC-1", None,
               "TO ACC-01 IN", None),
              ("P-04", C_BROWN, "FROM IBC-3 (BROWN)\n−X, down past BV-03\nto the IBC-3 draw tee", cwp.PSTACK["P-04"] + PORT_ZOFF - LBL_DODGE,
               "TO ACC-02 (skid)\n−X, down the far board,\nunder-walkway ribbon", None),
              ("P-05", C_BROWN, "FROM IBC-3 (BROWN)\n−X, down past BV-02,\nshirt riser to the draw tee", None,
               "TO X3 PORT\n+X behind the panel", None),
              ("P-03", C_BLACK_SYS, "FROM IBC-4 (WASTE)\n−X, down past BV-07,\nspine pickup riser", None,
               "TO X4 PORT\n+X behind the panel", None)]
    for key, fc, lin, lzi, lout, lzo in stacks:
        zb = cwp.PSTACK[key]
        port_run(cwp.pump_in(cwp.PXC, cwp.CTR_Y, zb, "y"), fc, lin, "left", lzi)
        if key == "P-01":
            port_run(cwp.pump_out(cwp.PXC, cwp.CTR_Y, zb, "y"), fc, None, "right")
        else:
            port_run(cwp.pump_out(cwp.PXC, cwp.CTR_Y, zb, "y"), fc, lout, "right", lzo)
    # ACC-01 OUT → Blue supply trunk (drops to the panel foot, −X under the walkway to the spray bar)
    port_run((cwp.PXC, cwp.CTR_Y - cwp.ACC_R - 30, cwp.ACC_PZ), C_BLUE,
             "TO SPRAY BAR / TAP-01\n−X, under-walkway ribbon", "left", ACC_Z - 60)

    # ── Isolation ball valves on the near-board suction risers (3D centers, Yd1080 lane) ──
    #    Each sits on its own pump's suction riser, so in this elevation BV-01 (P-01, riser rising to the draw tee)
    #    lands beside P-02 and BV-03 (P-02, riser dropping to the IBC-3 tee) beside P-01 — labeled with the pump served.
    for bv, fc, pump in (("BV-01", C_BLUE, "P-01"), ("BV-03", C_BROWN, "P-02"), ("BV-02", C_BROWN, "P-05"), ("BV-07", C_BLACK_EC, "P-03")):
        y, z = py(W["checks"][bv])
        draw_pipe_path(ax, [y, y], [z - BV_R - 8, z + BV_R + 8], PIPE_OD, PIPE_WALL, fc=fc, zorder=Z_DISCH)
        valve_ball(ax, sx(y), sz(z), BV_R, fc, vert=True)
        ax.text(sx(y + BV_R) + 4, sz(z), f"{bv}\n({pump} IN)", ha="left", va="center",
                fontsize=4.6, color=fc, fontweight="bold", zorder=14, **FONT)

    # ── Flex jumpers (from the 3D): a gold band along an in-plane leg, a gold ring on an X leg
    #    (end-on); dashed where the jumper sits behind the pump column. ──
    for nm, (a, b) in ((n, (p[0], p[-1])) for n, p in W["flex"]):
        if not ("jumper" in nm and cwp.BACK_X - 200 < a[0] < cwp.BACK_X):
            continue
        (ya, za), (yb, zb_) = py(a), py(b)
        hidden = a[0] > cwp.PXC + cwp.PVB_R and abs(ya - PUMP_COL_C) < PUMP_W / 2 + 15
        ls = (0, (2, 1.5)) if hidden else "-"
        if math.hypot(yb - ya, zb_ - za) < 1:
            ax.add_patch(plt.Circle((sx(ya), sz(za)), PIPE_OD / 2 + 5, fc="none", ec="#E0A800",
                                    lw=2.0, ls=ls, zorder=Z_DISCH + 3))
        else:
            ax.plot([sx(ya), sx(yb)], [sz(za), sz(zb_)], color="#E0A800", lw=PIPE_OD * 0.9,
                    alpha=0.75, solid_capstyle="butt", ls=ls, zorder=Z_DISCH + 3)

    # ── DIMENSIONS ──────────────────────────────────────────────────
    draw_dim_h(ax, sx(BOARD_Y0), sx(BOARD_Y0 + PANEL_W), sz(-40),
               f"{fmt_mm(PANEL_W)} BOARDS", fs=5.5, color=C_DIM, font=FONT)
    draw_dim_h(ax, sx(0), sx(CORRIDOR_W), sz(-85),
               f"{fmt_mm(CORRIDOR_W)} CORRIDOR", fs=6, color=C_DIM, font=FONT)
    _p1z = P01_Z + PORT_ZOFF
    draw_dim_h(ax, sx(CORR_PORT_IN), sx(CORR_PORT_OUT), sz(P01_Z + PUMP_H + 40),
               f"{fmt_mm(CORR_PORT_OUT - CORR_PORT_IN)} PORT TIPS", fs=5, color=C_DIM, font=FONT)
    draw_dim_h(ax, sx(LANE_IN), sx(CORR_PORT_IN), sz(_p1z - 45),
               f"≈{round(CORR_PORT_IN - LANE_IN)}mm", fs=4.4, color=C_DIM, above=False, font=FONT, lbl_bg=True)   # adapter + elbow stack (fittings set it)
    draw_dim_v(ax, sx(PUMP_COL_C + PUMP_W / 2 + 15),
               sz(P05_Z), sz(P05_Z + PUMP_H),
               f"{fmt_mm(PUMP_H)}", fs=5.5, color=C_DIM,
               right=True, font=FONT)
    draw_dim_v(ax, sx(-30), sz(CPANEL_Z0), sz(CPANEL_Z1),
               f"{fmt_mm(PANEL_H)} REAR PANEL", fs=6.0, color=C_DIM,
               right=False, font=FONT)
    draw_dim_v(ax, sx(-52), sz(CPANEL_SHIRT_Z0), sz(CPANEL_SHIRT_Z1),
               f"{fmt_mm(SHIRT_H)} SHIRT", fs=5.5, color=C_DIM,
               right=False, font=FONT)
    ax.text(sx(CORRIDOR_W + 8), sz(0), "FLOOR\nZ=0", ha="left", va="center",
            fontsize=5.0, color=C_DIM, zorder=10, **FONT)

    # ── LEADERS ─────────────────────────────────────────────────────
    leader(ax,
           sx(PUMP_COL_C + PUMP_W / 2), sz(P04_Z + PUMP_BODY_H / 2),
           sx(EXIT_R), sz(P05_Z - 120),
           f"Shurflo 2088-554-144\n12V · 3.5 GPM open\noff at 45 PSI\n1/2\"-14 NPSM ports,\n"
           f"{fmt_mm(cwp.PUMP_YD_SPAN)} across the tips",
           fs=5.5, color=C_PUMP_EC, ha="left", va="center", font=FONT)
    leader(ax,
           sx(ACC_YD - ACC_OD / 2), sz(ACC_Z + ACC_LEN / 2),
           sx(EXIT_L), sz(ACC_Z + ACC_LEN / 2 + 60),
           f"ACC-01: 0.75L ACCUM.\n{fmt_dia(ACC_OD)} × {fmt_mm(ACC_LEN)}\nband clamp through two\n{fmt_num(cwp.ACC_SHIRT_SLOTS[0][1] - cwp.ACC_SHIRT_SLOTS[0][0])} × {fmt_mm(cwp.ACC_SHIRT_SLOTS[0][3] - cwp.ACC_SHIRT_SLOTS[0][2])} slots in the shirt",
           fs=5.5, color=C_BLUE_EC, ha="right", va="center", font=FONT)
    pump_front_x = cwp.PXC - cwp.PVB_R

    mirror_view(ax, sx(CORRIDOR_W / 2))                  # drawn along Yd; seen from the walkway, Yd runs right to left

    # ── CROSS-SECTION STRIP ─────────────────────────────────────────
    _corridor_cross_section()

    # ── NOTES ───────────────────────────────────────────────────────
    notes = [
        "CORRIDOR PLUMBING PANEL — IBC PLUMBING CORRIDOR:",
        f"1. Rear panel: {fmt_mm(PANEL_T)} exterior ply, {fmt_mm(PANEL_W)} × {fmt_mm(PANEL_H)}, recessed between the"
        f" deep-box frame's rear uprights — front face X={fmt_num(CPANEL_X)}, Yd={fmt_num(CPANEL_YD)}–{fmt_num(CPANEL_YD + PANEL_W)},"
        f" Z={fmt_num(CPANEL_Z0)}–{fmt_num(CPANEL_Z1)} AFF; screwed to the frame's angle brackets. Both bottom corners cut {fmt_mm(CPANEL_CORNER_CUT)} × 45°, clear of the frame's welds.",
        f"2. Pump shirt: {fmt_mm(PANEL_T)} exterior ply, {fmt_mm(PANEL_W)} × {fmt_mm(SHIRT_H)}, front face X={fmt_num(CPANEL_SHIRT_X)},"
        f" Z={fmt_num(CPANEL_SHIRT_Z0)}–{fmt_num(CPANEL_SHIRT_Z1)}; tied to the rear panel by {cwp.SHIRT_CLEAT_PLIES}-ply spacer blocks"
        f" ({fmt_mm(CPANEL_X - CPANEL_SHIRT_X - PANEL_T)} cable chase). Its top stops under Fan A's baffle duct.",
        f"3. Equipment hangs toward the walkway (−X): pump axis X={fmt_num(cwp.PXC)}, body front X={fmt_num(pump_front_x)}"
        f" ({fmt_mm(CPANEL_SHIRT_X - pump_front_x)} proud of the shirt). The Cct C1 12V distribution block sits on the rear"
        " panel face above the shirt; its bus and pump taps run down the chase.",
        "4. SINGLE vertical pump column (bottom→top): ACC-01, P-01 (Blue supply),"
        " P-02 (Brown recycle), P-05 (Brown drain), P-03 (Waste drain).",
        "5. ACC-01: 0.75L bladder accumulator on the Blue supply, dead-leg below P-01.",
        "6. Each IN port (−Yd) takes a ½\" FNPT×slip adapter + elbow onto the near-board riser lane"
        f" (Yd{fmt_num(cwp.PORT_TURN_YD_IN)}); each OUT (+Yd) onto the far-board lane (Yd{fmt_num(cwp.PORT_TURN_YD_OUT)})."
        " Runs are drawn to their first leg along X: ⊙ = toward the walkway (−X), ⊗ = behind the panel (+X)."
        " The suction risers share the near lane at different X depths, so full routes are on Spine Views A/B.",
        "7. BV-01 (P-01 suction), BV-02 (P-05 suction), BV-03 (P-02 suction),"
        " BV-07 (P-03 suction) — manual ball valves.",
        "8. P-02 pulls IBC-3 (Brown buffer) and discharges to ACC-02 (recycle-spray damper"
        " on the pinhole-wall skid) → BV-05 → spray bar.",
        "9. The tray-drain skid (P-04 · SV-02 · DV-02) is on the PINHOLE WALL panel, not here.",
        "10. Side support boards (edge-on here) carry the suction/discharge risers and the S-05 / S-03 drain-pump switch boxes.",
        "11. PIPE: 1/2\" PVC Sch-40 pump runs (solvent-weld) + threaded transitions at components; a braided flex"
        " jumper (gold; dashed where hidden behind the pump) on the first straight leg after each port turn."
        " Pumps screw to the shirt through their built-in rubber feet (4 × Ø5).",
        f"12. Pump-base Z (AFF): ACC-01 {cwp.ACC_Z0} · P-01 {cwp.PSTACK['P-01']} · P-02 {cwp.PSTACK['P-04']}"
        f" · P-05 {cwp.PSTACK['P-05']} · P-03 {cwp.PSTACK['P-03']}.",
    ]
    draw_notes(ax, notes, 575, 475, spacing=14,
               fs=6, wrap=80, width=425, color=C_DIM, title_color=C_NEW, font=FONT)

    # ── SYMBOL KEY ──────────────────────────────────────────────────
    draw_symbol_key(ax, 600, 2560, r=11, row=58, fs=6.5, w=300)

    # ── TITLE BLOCK ─────────────────────────────────────────────────
    title_block(ax, "CORRIDOR PANEL",
                drawing_title="CORRIDOR PLUMBING PANEL",
                subtitle="FRONT ELEVATION + PIPE ROUTING + CROSS-SECTION",
                scale_note="ELEV 1:80 · X-SECTION NTS · AXES IN mm",
                doc_id="TBS-001 · Plumbing Panel",
                height=0.028)

    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    out = os.path.join(DIAGRAMS_DIR, "panel-layout.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor="white", edgecolor="none",
                bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    print(f"Corridor panel → {out}")


# ── Shared pump symbol ─────────────────────────────────────────────────────
def _draw_pump(col_yd, pz, pname, pdesc, pfc, pec):
    """Upright pump as built in 3D (cwp.pump_unit): body + head, the IN/OUT ports as short side
    stubs reaching cwp.PORT_REACH from the axis (13.5mm off the Ø100 body)."""
    rect(col_yd - PUMP_W / 2, pz, PUMP_W, PUMP_BODY_H,
         C_PUMP_BODY, C_PUMP_EC, lw=1.2, zorder=6)
    rect(col_yd - PUMP_W / 2 - 3, pz + PUMP_BODY_H, PUMP_W + 6, cwp.PCAP_H,
         "#C9B8A6", C_PUMP_EC, lw=1.0, zorder=6)
    stub = cwp.PORT_REACH - cwp.PVB_R
    for y0 in (col_yd - cwp.PORT_REACH, col_yd + cwp.PVB_R):
        rect(y0, pz + PORT_ZOFF - PIPE_OD / 2, stub, PIPE_OD, C_PIPE_FILL, C_PIPE_EC, lw=0.5, zorder=7)
    ax.text(sx(col_yd), sz(pz + PUMP_BODY_H / 2 + 5),
            pname, ha="center", va="center",
            fontsize=8, color=pfc, fontweight="bold", zorder=8, **FONT)
    ax.text(sx(col_yd), sz(pz + PUMP_BODY_H / 2 - 30),
            pdesc, ha="center", va="center",
            fontsize=5, color=pec, zorder=8, **FONT)


# ═══════════════════════════════════════════════════════════════════════════
#  CROSS-SECTION STRIP — panel position relative to walkway (Yd × Z)
# ═══════════════════════════════════════════════════════════════════════════
def _corridor_cross_section():
    CS_LEFT  = 48
    CS_BOT   = 160
    CS_W_IN  = 480
    CS_H_IN  = 80
    IBC_NEAR_YD = 30
    IBC_NEAR_END = IBC_NEAR_YD + IBC_D
    CORRIDOR_FAR = IBC_NEAR_END + 270
    YD_MAX = 1450
    Z_CS_MAX = 250

    def cs_yd(yd_mm):
        return CS_LEFT + (1 - yd_mm / YD_MAX) * CS_W_IN

    def cs_z(z_mm):
        return CS_BOT + z_mm / Z_CS_MAX * CS_H_IN

    ax.text(CS_LEFT + CS_W_IN / 2, CS_BOT + CS_H_IN + 16,
            "CROSS-SECTION — PANEL IN IBC CORRIDOR (looking toward the sealed end)",
            ha="center", va="bottom",
            fontsize=6.5, color=C_DIM, fontweight="bold", zorder=10, **FONT)
    ax.plot([cs_yd(0), cs_yd(0)], [cs_z(-20), cs_z(Z_CS_MAX)],
            color=C_WALL, lw=4.0, zorder=3)
    ax.text(cs_yd(0) + 4, cs_z(Z_CS_MAX / 2),
            "WALL\nYd=0", ha="left", va="center",
            fontsize=4, color=C_WALL_HATCH, zorder=10, **FONT)
    ax.plot([cs_yd(0), cs_yd(YD_MAX)], [cs_z(0), cs_z(0)],
            color=C_OUT, lw=1.5, zorder=3)
    ax.add_patch(mpatches.Rectangle(
        (cs_yd(WALKWAY_W), cs_z(0)), WALKWAY_W / YD_MAX * CS_W_IN, WALKWAY_Z / Z_CS_MAX * CS_H_IN,
        fc=C_WALK, ec=C_NEW, lw=1.0, zorder=4, alpha=0.6))
    ax.text(cs_yd(WALKWAY_W / 2), cs_z(WALKWAY_Z / 2),
            f"WALKWAY\n{fmt_mm(WALKWAY_W)}", ha="center", va="center",
            fontsize=4, color=C_NEW, fontweight="bold", zorder=5, **FONT)
    C_IBC_CS = "#E0D8C8"
    C_IBC_CS_EC = "#B0A898"
    ax.add_patch(mpatches.Rectangle(
        (cs_yd(IBC_NEAR_END), cs_z(0)),
        IBC_D / YD_MAX * CS_W_IN, cs_z(Z_CS_MAX) - cs_z(0),
        fc=C_IBC_CS, ec=C_IBC_CS_EC, lw=1.0, zorder=2, alpha=0.35))
    ax.text(cs_yd(IBC_NEAR_YD + IBC_D / 2), cs_z(Z_CS_MAX * 0.5),
            "NEAR IBC\nCOLUMN", ha="center", va="center",
            fontsize=4.5, color=C_IBC_CS_EC, zorder=3, **FONT)
    ax.add_patch(mpatches.Rectangle(
        (cs_yd(YD_MAX), cs_z(0)),
        (YD_MAX - CORRIDOR_FAR) / YD_MAX * CS_W_IN, cs_z(Z_CS_MAX) - cs_z(0),
        fc=C_IBC_CS, ec=C_IBC_CS_EC, lw=1.0, zorder=2, alpha=0.35))
    ax.text(cs_yd((CORRIDOR_FAR + YD_MAX) / 2), cs_z(Z_CS_MAX * 0.5),
            "FAR IBC\nCOLUMN", ha="center", va="center",
            fontsize=4.5, color=C_IBC_CS_EC, zorder=3, **FONT)
    for yd_edge in [IBC_NEAR_END, CORRIDOR_FAR]:
        ax.plot([cs_yd(yd_edge), cs_yd(yd_edge)], [cs_z(0), cs_z(Z_CS_MAX)],
                color=C_IBC_CS_EC, lw=1.0, zorder=3)
    panel_left_draw = cs_yd(CPANEL_YD + PANEL_W)
    panel_w_draw = PANEL_W / YD_MAX * CS_W_IN
    ax.add_patch(mpatches.Rectangle(
        (panel_left_draw, cs_z(40)),
        panel_w_draw, cs_z(200) - cs_z(40),
        fc=C_PLY, ec=C_PLY_EC, lw=1.5, zorder=5, alpha=0.7))
    ax.text(cs_yd((IBC_NEAR_END + CORRIDOR_FAR) / 2), cs_z(120),
            "REAR\nPANEL\n+ SHIRT",
            ha="center", va="center",
            fontsize=4.0, color=C_PLY_EC, fontweight="bold", zorder=10, **FONT)
    draw_dim_h(ax, cs_yd(CORRIDOR_FAR), cs_yd(IBC_NEAR_END), cs_z(Z_CS_MAX + 10),
               f"{fmt_mm(CORRIDOR_W)} CORRIDOR", fs=5.5, color=C_DIM, font=FONT)
    ax.text(cs_yd(YD_MAX / 2), cs_z(-15) - 14.4,
            "← Yd (mm from pinhole wall)", ha="center", va="top",
            fontsize=5.5, color=C_DIM, zorder=10, **FONT)


# ═══════════════════════════════════════════════════════════════════════════
#  PINHOLE WALL PLUMBING PANEL — WALL ELEVATION (looking at the Yd≈0 wall)
#  Horizontal axis = X (mm along the container); vertical axis = Z (mm AFF).
#  Wide backing board with a HORIZONTAL filter bank high on the wall:
#    P-02 (Brown recycle) + F-01/F-02/F-03 Big Blue filters, then SV-01 pH tap
#    near the bottom-right; 3W-DV-01 lives off-board at the corridor mouth.
#  Flow (right→left in this mirrored elevation): IBC-3 Brown → BV-03 → P-02 → F-01 → F-02 → F-03 →
#                     SV-01 → 3W-DV-01 → (Blue recycle IBC-2 / Waste IBC-4).
#  Matches the live 3D (generate_pinhole_water_panel.py: kit() + backing()).
# ═══════════════════════════════════════════════════════════════════════════
def draw_pinhole_panel():
    # Local X×Z scale (this elevation is wide, not the corridor panel-Yd strip).
    PW_XL, PW_XR = 2680, 5060          # view X bounds (mm)
    PW_ZB, PW_ZT = PWP_PANEL_Z0 - 330, 2440   # view Z bounds (mm) — below the panel bottom for the corridor-drop callouts
    PW_OX, PW_OZ = 90, 200             # drawing-unit origin offsets
    PW_KX = 0.62                       # X mm→unit (board ~1720mm → ~1066 units)

    # MIRRORED X: +X (sealed end / corridor / DV-01) draws to the LEFT — this is
    # the view standing INSIDE the container looking at the pinhole wall, so the
    # filter train reads F-03→F-02→F-01 left-to-right and DV-01 exits off the left.
    def pwx(x_mm): return PW_OX + (PW_XR - x_mm) * PW_KX
    def pwz(z_mm): return PW_OZ + (z_mm - PW_ZB)

    fig, ax_p = plt.subplots(1, 1, figsize=(23, 13 * ((PW_ZT - PW_ZB) + 2 * PW_OZ) / 2020), dpi=DIAGRAM_DPI)   # height scales with the Z window (2020 = the original 820–2440 view) so the Z scale holds
    # +750 units of right-hand room so the notes block (a border PATCH, which matplotlib clips to the
    # axes) fits inside the page instead of being cut at the xlim; figsize widened in step to keep the
    # board's X scale.
    ax_p.set_xlim(0, (PW_XR - PW_XL) * PW_KX + 2 * PW_OX + 750)
    ax_p.set_ylim(0, (PW_ZT - PW_ZB) + 2 * PW_OZ)
    ax_p.set_aspect("auto")
    ax_p.axis("off")

    def pw_rect(x, z, w, h, fc, ec=C_FRAME, lw=1.0, zorder=5, alpha=1.0):
        # mirrored X: x+w is the LEFT screen edge (pwx decreases with x)
        ax_p.add_patch(mpatches.Rectangle(
            (pwx(x + w), pwz(z)), w * PW_KX, h, fc=fc, ec=ec, lw=lw,
            zorder=zorder, alpha=alpha))

    def pw_text(x, z, s, **kw):
        ax_p.text(pwx(x), pwz(z), s, zorder=kw.pop("zorder", 10), **kw, **FONT)

    def pw_pipe(xs, zs, fc, zorder=8, ec=C_FRAME):
        draw_pipe_path(ax_p, xs, zs, PIPE_OD, PIPE_WALL, fc=fc, ec=ec,
                       zorder=zorder, sxf=pwx, szf=pwz)

    def pw_arrow(x0, z0, x1, z1, color):
        ax_p.annotate("", xy=(pwx(x1), pwz(z1)), xytext=(pwx(x0), pwz(z0)),
                      arrowprops=dict(**_arrow_kw, color=color), zorder=11)

    def pw_valve(x, z, label, color, half=22):
        valve_ball(ax_p, pwx(x), pwz(z), half, color, vert=True)
        lbl = label.replace("\n", "-")
        ax_p.text(pwx(x), pwz(z) + half + 6, lbl, ha="center", va="bottom",   # above the body, clear of the run it sits on
                  fontsize=6, color=color, fontweight="bold", zorder=16,
                  bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85), **FONT)

    # Title above the board
    pw_text((PW_XL + PW_XR) / 2, PW_ZT + 60,
            "WALL ELEVATION — PINHOLE WALL PLUMBING PANEL",
            ha="center", va="bottom", fontsize=11, color=C_DIM,
            fontweight="bold")

    # ── Backing board (18mm exterior ply) — extents from PWP_PANEL_* ──────────
    BD_XL, BD_XR = PWP_PANEL_X0, PWP_PANEL_X1
    BD_ZB, BD_ZT = PWP_PANEL_Z0, PWP_PANEL_Z0 + PWP_PANEL_H
    ax_p.add_patch(mpatches.Rectangle((pwx(BD_XL), pwz(BD_ZB)), pwx(BD_XR) - pwx(BD_XL), pwz(BD_ZT) - pwz(BD_ZB), fc=C_PLY,
                                      ec=C_PLY_EC, lw=2.0, zorder=3, alpha=0.5))
    pw_text(4380, 2255,
            f"{fmt_num(BD_XR - BD_XL)} × {fmt_mm(BD_ZT - BD_ZB)}\n18mm EXTERIOR PLY\n(pinhole wall)",
            ha="center", va="center", fontsize=6.5, color=C_PLY_EC, zorder=4)

    for stx in PWP_STUD_X:
        for stz in PWP_STUD_Z:
            ax_p.add_patch(mpatches.Ellipse((pwx(stx), pwz(stz)), WALL_STUD_WASHER_OD * PW_KX, WALL_STUD_WASHER_OD, fc="#C9CCD2", ec=C_OUT, lw=0.8, zorder=12))
            ax_p.add_patch(mpatches.Ellipse((pwx(stx), pwz(stz)), WALL_STUD_D * PW_KX, WALL_STUD_D, fc=C_OUT, ec="none", zorder=13))

    # ── Filter geometry (Big Blue 4.5×20: head block + Ø184 sump below) ────
    HEAD_ZB, HEAD_ZT = PWP_FILTER_HEAD_Z, PWP_FILTER_TOP_Z      # head block Z band (pinned near the ceiling)
    SUMP_ZB, SUMP_ZT = PWP_FILTER_BOT_Z, PWP_FILTER_HEAD_Z      # cylindrical sump hanging below (4.5×20 — drops ~230mm lower than the 10")
    HEAD_Z = (HEAD_ZB + HEAD_ZT) / 2   # head-line port height
    filters = [
        ("F-01", "5µm\nSEDIMENT", PWP_FILTER_X1 - BB_OD // 2, PWP_FILTER_X1 + BB_OD // 2),
        ("F-02", "KDF-55",        PWP_FILTER_X2 - BB_OD // 2, PWP_FILTER_X2 + BB_OD // 2),
        ("F-03", "CARBON\n(GAC)", PWP_FILTER_X3 - BB_OD // 2, PWP_FILTER_X3 + BB_OD // 2),
    ]
    for fname, fdesc, fxl, fxr in filters:
        fcx = (fxl + fxr) / 2
        # sump (cylinder) hanging below the head
        pw_rect(fxl, SUMP_ZB, fxr - fxl, SUMP_ZT - SUMP_ZB,
                C_FILTER, C_OUT, lw=1.2, zorder=6, alpha=0.55)
        # head block
        pw_rect(fxl - 6, HEAD_ZB, (fxr - fxl) + 12, HEAD_ZT - HEAD_ZB,
                "#3A70B0", C_OUT, lw=1.0, zorder=7, alpha=0.85)
        pw_text(fcx, (SUMP_ZB + SUMP_ZT) / 2 + 55, fname, ha="center",
                va="center", fontsize=8, color="white", fontweight="bold",
                zorder=8)
        pw_text(fcx, (SUMP_ZB + SUMP_ZT) / 2 - 25, fdesc, ha="center",
                va="center", fontsize=5, color="white", zorder=8)

    # ── Tray-drain skid row (P-04 · SV-02 · DV-02) — UNDER the filters, on the row line ──
    ROW_Z = PWP_DV02_Z                  # row line (= P-04 OUT / DV-02 center, Z1312)
    P4_XL, P4_XR = PWP_FILTER_X1 - 50, PWP_FILTER_X1 + 50
    pw_rect(P4_XL, PWP_SROW_Z0, P4_XR - P4_XL, 180, C_PUMP_BODY, C_PUMP_EC, lw=1.2, zorder=6)
    pw_rect(P4_XL - 4, PWP_SROW_Z0 + 154, (P4_XR - P4_XL) + 8, 26, "#4A4038", C_PUMP_EC, lw=0.8, zorder=7)  # motor cap
    pw_text(PWP_FILTER_X1, PWP_SROW_Z0 + 112, "P-04", ha="center", va="center", fontsize=8, color=C_PUMP_EC, fontweight="bold", zorder=8)
    pw_text(PWP_FILTER_X1, PWP_SROW_Z0 + 60, "TRAY\nDRAIN", ha="center", va="center", fontsize=5, color=C_PUMP_EC, zorder=8)
    pw_valve(PWP_FILTER_X2, PWP_SV02_Z, "SV\n02", C_BROWN, half=18)          # SV-02 sample, under F-02
    valve_3way(ax_p, pwx(PWP_FILTER_X3), pwz(PWP_DV02_Z), 22, "#B8860B", ports=("left", "up", "right"))  # DV-02, under F-03
    ax_p.text(pwx(PWP_FILTER_X3) - 30, pwz(PWP_DV02_Z), "DV-02\n3-WAY", ha="right", va="center", fontsize=6, color="#8A6D08",
              fontweight="bold", zorder=14, **FONT)
    # ── ACC-02 (recycle-spray damper) — center-bottom cylinder, fed from P-02 in the corridor ──
    pw_rect(PWP_ACC2_X - 63, PWP_ACC2_Z0, 126, 200, C_ACC, C_BLUE_EC, lw=1.2, zorder=6, alpha=0.85)
    for x0 in (PWP_ACC2_X - cwp.ACC_R - ACC_PORT_L, PWP_ACC2_X + cwp.ACC_R):
        pw_rect(x0, PWP_ACC2_Z0 + 28 - cwp.RP, ACC_PORT_L, 2 * cwp.RP, C_PIPE_FILL, C_PIPE_EC, lw=0.5, zorder=7)
    pw_rect(PWP_ACC2_X - cwp.ACC_R - HOSE_CLAMP_BAND_T, PWP_ACC2_Z0 + ACC_BODY_H / 2 - HOSE_CLAMP_BAND_W / 2,
            2 * (cwp.ACC_R + HOSE_CLAMP_BAND_T), HOSE_CLAMP_BAND_W, C_STEEL, C_FRAME, lw=0.6, zorder=7)   # band clamp → cradle block
    ax_p.plot([pwx(PWP_JOINT_X)] * 2, [pwz(PWP_PANEL_Z0), pwz(PWP_PANEL_Z0 + PWP_PANEL_H)], color=C_PLY_EC, lw=0.8, ls=(0, (6, 3)), zorder=3)   # butt joint
    pw_text(PWP_ACC2_X, PWP_ACC2_Z0 + 120, "ACC-02", ha="center", va="center", fontsize=7, color=C_BROWN_EC, fontweight="bold", zorder=8)
    pw_text(PWP_ACC2_X, PWP_ACC2_Z0 + 40, "RECYCLE\nSPRAY", ha="center", va="center", fontsize=5, color=C_BROWN_EC, zorder=8)
    leader(ax_p, pwx(PWP_ACC2_X), pwz(PWP_ACC2_Z0), pwx(PWP_ACC2_X) + 40, pwz(460),
           "ACC-02 pulsation damper\n(P-02 in corridor → ACC-02\n→ BV-05 spray selector);\nband clamp through a slot\nin its cradle block",
           fs=6, color=C_BROWN_EC, ha="left", va="center", font=FONT)

    # ════════════════════════════════════════════════════════════════
    #  FLOW — every pipe on the wall, projected from the live 3D build (water_3d) onto X×Z.
    #  Legs along Yd (off / onto the ply) collapse; a run is clipped where it leaves the wall
    #  zone into the corridor (Yd > WALL_YD) or the view's X window.
    # ════════════════════════════════════════════════════════════════
    W = water_3d()
    import generate_pinhole_water_panel as _pw
    WALL_YD = 200
    F1_CX, F2_CX, F3_CX = PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3
    drawn = []

    def wall_pieces(name):
        seq = W["runs"][name]
        ok = lambda q: q[1] <= WALL_YD and PW_XL <= q[0] <= PW_XR
        pcs, cur = [], []
        for a, b in zip(seq, seq[1:]):
            if ok(a) and not cur:
                cur.append(a)
            if ok(a) and ok(b):
                cur.append(b)
                continue
            if ok(a) != ok(b):
                inn, out = (a, b) if ok(a) else (b, a)
                edge = PW_XL if out[0] < PW_XL else (PW_XR if out[0] > PW_XR else None)
                c = inn
                if edge is not None and out[0] != inn[0]:
                    t = (edge - inn[0]) / (out[0] - inn[0])
                    c = tuple(inn[k] + t * (out[k] - inn[k]) for k in range(3))
                if ok(a):
                    cur.append(c); pcs.append(cur); cur = []
                else:
                    cur = [c, b]
        if cur:
            pcs.append(cur)
        res = []
        for pc in pcs:
            xs, zs = [], []
            for q in pc:
                if xs and abs(q[0] - xs[-1]) < 0.5 and abs(q[2] - zs[-1]) < 0.5:
                    continue
                xs.append(q[0]); zs.append(q[2])
            if len(xs) >= 2:
                res.append((xs, zs))
        return res

    def wall_run(name, fc, zorder):
        pcs = wall_pieces(name)
        for xs, zs in pcs:
            pw_pipe(xs, zs, fc, zorder=zorder)
            drawn.extend((xs[k], zs[k], xs[k + 1], zs[k + 1], zorder) for k in range(len(xs) - 1))
        return pcs

    for nm in ("Filter F1 in port", "Filter F1 out port", "Filter F2 in port", "Filter F2 out port",
               "Filter F3 in port", "Filter F3 out port", "F1 out -> F2 in", "F2 out -> F3 in"):
        wall_run(nm, C_BROWN, Z_BROWN)
    wall_run("F3 -> SV-01 (wall-mounted drop)", C_BROWN, Z_BROWN)
    sv = wall_run("SV-01 -> DV-01 (single filtered line)", C_BROWN, Z_BROWN + 3)
    ts = wall_run("Tray sump -> P-04 suction", C_BROWN, Z_BROWN + 3)
    wall_run("P-04 -> SV-02", C_BROWN, Z_BROWN)
    wall_run("SV-02 -> DV-02", C_BROWN, Z_BROWN)
    wall_run("DV-02 feed -> F1 (recycle)", C_BROWN, Z_BROWN)
    dw = wall_run("DV-02 waste -> IBC-4", C_BLACK_SYS, Z_BLACK + 1)
    pa = wall_run("P-02 -> ACC-02 (recycle spray)", C_BROWN, Z_BROWN + 3)
    ab = wall_run("ACC-02 -> BV-05 (recycled spray)", C_BROWN, Z_BROWN)

    # projection crossings: the lower-zorder run gets a white break (skill_plumbing_drawing)
    gx = PIPE_OD / 2 + 8
    for h in drawn:
        if abs(h[1] - h[3]) > 0.5:
            continue
        for v in drawn:
            if abs(v[0] - v[2]) > 0.5 or v[4] == h[4]:
                continue
            x, z = v[0], h[1]
            if not (min(h[0], h[2]) + gx < x < max(h[0], h[2]) - gx and min(v[1], v[3]) + gx < z < max(v[1], v[3]) - gx):
                continue
            if h[4] < v[4]:
                pw_rect(x - gx, z - PIPE_OD / 2 - 2, 2 * gx, PIPE_OD + 4, "white", ec="none", lw=0, zorder=h[4] + 1.6)
            else:
                pw_rect(x - PIPE_OD / 2 - 2, z - gx, PIPE_OD + 4, 2 * gx, "white", ec="none", lw=0, zorder=v[4] + 1.6)

    # off-wall ends (where a run leaves into the corridor / past the view edge)
    def end_note(pcs, idx, txt, col, dx, dz, ha):
        xs, zs = pcs[0] if idx == 0 else pcs[-1]
        x, z = (xs[0], zs[0]) if idx == 0 else (xs[-1], zs[-1])
        leader(ax_p, pwx(x), pwz(z), pwx(x + dx), pwz(z + dz), txt, fs=5.8, color=col, ha=ha, va="center", font=FONT)
    end_note(ts, 0, f"FROM TRAY SUMP\n(along the wall at Z{SUMP_SUCTION_WALL_RUN_Z})", C_BROWN, -120, -60, "left")
    end_note(ab, -1, "→ BV-05 spray selector", C_BROWN, -110, 60, "left")
    end_note(sv, -1, "→ DV-01 (corridor mouth,\nunder-walkway ribbon)", C_BROWN, -260, -110, "left")
    end_note(dw, -1, "DV-02 waste → IBC-4\n(ribbon, CV-3 at the merge)", C_BLACK_SYS, -30, -215, "center")
    end_note(pa, 0, "FROM P-02 (corridor,\nunder-walkway ribbon)", C_BROWN, 230, -110, "right")

    # P-clips on the ply (3D, on 18mm offcut blocks — the low runs + the 3 corridor drops included)
    for nm, cx, cz, face_y, pipe_y, vert in W["clips"]:
        if face_y != _pw.SKID_FACE_YD or not (PW_XL <= cx <= PW_XR):
            continue
        w_, h_ = (16, 24) if vert else (24, 16)
        pw_rect(cx - w_ / 2, cz - h_ / 2, w_, h_, C_STEEL, ec=C_FRAME, lw=0.6, zorder=16)
    # P-04 discharge flex jumper (3D)
    for nm, wp in W["flex"]:
        a, b = wp[0], wp[-1]
        if a[1] <= WALL_YD and PW_XL <= a[0] <= PW_XR:
            ax_p.plot([pwx(a[0]), pwx(b[0])], [pwz(a[2]), pwz(b[2])], color="#E0A800", lw=6, alpha=0.8,
                      solid_capstyle="butt", zorder=15)

    # SV-01 (in-line pH sample tap on the filtered drop)
    SV01_X, SV01_Z = PWP_SV01_X, PWP_SV01_Z
    pw_valve(SV01_X, SV01_Z, "", C_BROWN, half=20)                 # tagged by the SV-01 leader below
    leader(ax_p, pwx(SV01_X), pwz(SV01_Z) + 22, pwx(4500), pwz(1780),
           "SV-01 — pH sample tap\n(filtered line, before DV-01)",
           fs=6, color=C_BROWN, ha="left", va="bottom", font=FONT)
    HEAD_Z = (HEAD_ZB + HEAD_ZT) / 2
    F3_XR = PWP_FILTER_X3 + BB_OD // 2

    # ── DIMENSIONS ──────────────────────────────────────────────────
    draw_dim_h(ax_p, pwx(BD_XR), pwx(BD_XL), pwz(BD_ZB - 50),
               f"{fmt_mm(BD_XR - BD_XL)}", fs=7, color=C_DIM, font=FONT)
    draw_dim_v(ax_p, pwx(BD_XL) + 40, pwz(BD_ZB), pwz(BD_ZT),
               f"{fmt_mm(BD_ZT - BD_ZB)}", fs=7, color=C_DIM,
               right=True, font=FONT)
    ax_p.text(pwx(F3_CX), pwz(BD_ZT) + 12,
              f"FILTER HEAD\nZ={fmt_mm(HEAD_Z)} AFF", ha="center", va="bottom",
              fontsize=5.5, color=C_FILTER, zorder=10, **FONT)
    ax_p.text(pwx(F1_CX), pwz(SUMP_ZB) - 14,
              f"SUMP BOTTOM Z={SUMP_ZB}", ha="center", va="top",
              fontsize=5.5, color=C_FILTER, zorder=10, **FONT)

    # ── LEADERS ─────────────────────────────────────────────────────
    leader(ax_p, pwx(PWP_FILTER_X1), pwz(PWP_SROW_Z0 + 20), pwx(3420), pwz(700),
           "P-04 Shurflo 2088\n12V · 3.5 GPM open\noff at 45 PSI\n(tray-drain pump)",
           fs=6, color=C_PUMP_EC, ha="right", va="center", font=FONT)
    leader(ax_p, pwx(F2_CX), pwz(SUMP_ZB + 40), pwx(3500), pwz(1650),
           f"Big Blue 4.5\"×20\" housing\n({fmt_dia(BB_OD)} sump to Z{PWP_FILTER_BOT_Z}, head Z{PWP_FILTER_HEAD_Z}–{PWP_FILTER_TOP_Z};\n"
           "F-01 5µm → F-02 KDF-55 → F-03 GAC)",
           fs=6, color=C_FILTER, ha="left", va="center", font=FONT)

    # ── NOTES ───────────────────────────────────────────────────────
    notes = [
        "PINHOLE WALL FILTER SKID — TRAY-DRAIN RECYCLE + FILTER TRAIN:",
        "1. Wide 18mm exterior-ply backing board on the pinhole wall (Yd≈0),"
        f" X={PWP_PANEL_X0}–{PWP_PANEL_X1}, Z={PWP_PANEL_Z0}–{fmt_mm(PWP_PANEL_Z0 + PWP_PANEL_H)} AFF (extended down so the low runs clip to the ply), in two pieces butted at X{fmt_mm(PWP_JOINT_X)}. Hung on {len(PWP_STUD_X) * len(PWP_STUD_Z)}× M6 × {fmt_num(WALL_STUD_L)} weld studs on the wall's inner flats (Ø{fmt_num(WALL_STUD_HOLE_D)} holes, Ø{WALL_STUD_WASHER_OD} washer + nyloc nut), rows at Z{'/'.join(str(z) for z in PWP_STUD_Z)}; drill the board after the flats are measured.",
        "2. Tray-drain skid row UNDER the filters: P-04 (tray-sump pump) →"
        " SV-02 (pH sample) → 3W-DV-02, on the row line Z≈1312.",
        "3. HORIZONTAL filter bank high on the wall: F-01 (5µm sediment) →"
        " F-02 (KDF-55) → F-03 (carbon/GAC); Big Blue 4.5\"×20\" housings.",
        "4. DV-02 recycle branch feeds F-01; its waste branch drops down the wall to the under-walkway"
        " ribbon → corridor → CV-3 → the IBC-4 merge tee.",
        "5. SV-01: pH sample tap on the filtered line, RAISED beside F-03"
        " (Z≈1610), before DV-01.",
        "6. 3W-DV-01 is at the corridor mouth (off this wall): the filtered line drops down the wall from SV-01"
        " to the under-walkway ribbon and splits there, pH-gated to recycle (IBC-3) or Waste (IBC-4).",
        "7. ACC-02 (recycle-spray damper, center-bottom) is fed from P-02 in the"
        " corridor and feeds BV-05 → the spray bar.",
        "8. Flow: sump → P-04 → SV-02 → DV-02 → F-01 → F-02 → F-03 → SV-01 → DV-01.",
        f"9. Filters at {fmt_mm(PWP_FILTER_X2 - PWP_FILTER_X1)} centers (X{PWP_FILTER_X1}/{PWP_FILTER_X2}/{PWP_FILTER_X3});"
        f" heads Z≈{round((PWP_FILTER_HEAD_Z + PWP_FILTER_TOP_Z) / 2)}, sump bottoms Z≈{PWP_FILTER_BOT_Z} AFF (4.5×20).",
        "10. PIPE: 1\" PVC Sch-40 (filter loop) / ½\" (recycle-spray); housings in FM25W-KIT"
        " brackets, machine-screwed to the ply (detail). Routes are projected from the 3D; every pipe"
        f" clips to the ply on a {fmt_mm(cwp.CLIP_SHIM)} offcut block (grey), incl. the Z{SUMP_SUCTION_WALL_RUN_Z} tray-suction run and"
        " the three corridor drops (SV-01→DV-01, DV-02 waste, P-02→ACC-02) on the extended board."
        " Each block is glued and held by one #8 flat-head from the ply's back, driven before the board is hung (Support Detail Sheet 2, Detail C).",
    ]
    draw_notes(ax_p, notes, pwx(2600), pwz(1530), spacing=32,
               fs=6.5, wrap=95, width=720, color=C_DIM, title_color=C_NEW, font=FONT)

    # ── SYMBOL KEY (clear left margin strip, X4500–5060) ────────────
    draw_symbol_key(ax_p, 1561, pwz(2200), r=13, row=70, fs=6.5, w=330)

    # ── TITLE BLOCK ─────────────────────────────────────────────────
    title_block(ax_p, "PINHOLE WALL PANEL",
                drawing_title="PINHOLE WALL PLUMBING PANEL",
                subtitle="WALL ELEVATION (X × Z) + FILTER TRAIN ROUTING",
                scale_note="WALL ELEVATION · AXES IN mm",
                doc_id="TBS-001 · Plumbing Panel",
                height=0.05)

    # ── MOUNTING DETAIL (side section) — how each Big Blue head fixes to the ply ──
    #   Each housing head sits in an FM25W-KIT bracket; its ear takes an M6 pan-head screw through a
    #   ply-offcut standoff (FILTER_STANDOFF_T) and the 18mm ply into a back-face M6 pronged tee-nut, its flange
    #   counterbored flush — the ply's back face sits hard on the wall, so nothing stands proud of it.
    axd = fig.add_axes([0.725, 0.60, 0.20, 0.30])
    axd.set_facecolor("white")
    axd.set_xlim(-50, 160); axd.set_ylim(-165, 150); axd.set_aspect("equal"); axd.axis("off")
    axd.text(55, 138, "DETAIL — HOUSING MOUNT (section)", ha="center", va="bottom",
             fontsize=7, color=C_DIM, fontweight="bold", **FONT)
    axd.add_patch(mpatches.Rectangle((-18, -150), 18, 268, fc=C_PLY, ec=C_OUT, lw=1.3,
                  hatch="////", zorder=3))                                             # 18mm ply
    axd.text(-9, -142, "18mm\nply", ha="center", va="bottom", fontsize=5.5, color=C_PLY_EC, zorder=7,
             bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85), **FONT)
    _yc = 66                                                                                        # screw / bracket center height in the detail
    _hx = FILTER_STANDOFF_T + FILTER_EAR_T                                                          # head back face (off the ply face)
    _sx = _hx + (BB_CAP_OD - BB_OD) / 2                                                             # sump back face
    axd.add_patch(mpatches.Rectangle((0, _yc - FILTER_STANDOFF_H / 2), FILTER_STANDOFF_T, FILTER_STANDOFF_H, fc=C_PLY, ec=C_OUT, lw=1.1, zorder=5))   # ply-offcut standoff
    axd.add_patch(mpatches.Rectangle((FILTER_STANDOFF_T, _yc - FILTER_EAR_H / 2), FILTER_EAR_T, FILTER_EAR_H, fc="#3A70B0", ec=C_OUT, lw=1.0, zorder=6))   # bracket ear
    axd.add_patch(mpatches.Rectangle((_hx, 40), BB_CAP_OD / 2, 60, fc="#3A70B0", ec=C_OUT, lw=1.0, alpha=0.85, zorder=6))  # head (to its center)
    axd.add_patch(mpatches.Rectangle((_sx, -150), BB_OD / 2, 190, fc=C_FILTER, ec=C_OUT, lw=1.2, alpha=0.5, zorder=4))  # sump (to its center)
    axd.text(90, -55, f"{fmt_dia(BB_OD)}\nsump", ha="center", va="center", fontsize=6, color=C_OUT, zorder=7, **FONT)
    _tip = -EQPANEL_T + FILTER_SCREW_TIP_IN                                                          # screw tip, inside the ply
    axd.plot([_tip, 34], [66, 66], color="#505058", lw=2.6, zorder=8, solid_capstyle="butt")          # M6 pan-head screw
    axd.add_patch(mpatches.Rectangle((-EQPANEL_T, 66 - TEENUT_M6_FLANGE_D / 2), TEENUT_M6_FLANGE_T, TEENUT_M6_FLANGE_D,
                                     fc="#808088", ec=C_OUT, lw=0.5, zorder=9))                       # tee-nut flange, counterbored flush
    axd.add_patch(mpatches.Rectangle((-EQPANEL_T + TEENUT_M6_FLANGE_T, 62), TEENUT_M6_L - TEENUT_M6_FLANGE_T, 8,
                                     fc="#808088", ec=C_OUT, lw=0.5, zorder=9))                       # tee-nut barrel
    axd.add_patch(mpatches.Rectangle((30, 62), 5, 8, fc="#505058", ec=C_OUT, lw=0.5, zorder=9))  # screw head
    leader(axd, 14, 67, 52, 116, f"M6 × {fmt_mm(FILTER_SCREW_L)} pan-head + washer into a back-face\nM6 tee-nut (flange counterbored {fmt_dia(TEENUT_M6_CBORE_D)} × {fmt_mm(TEENUT_M6_CBORE_DEPTH)}\nflush); tip {fmt_mm(FILTER_SCREW_TIP_IN)} inside the ply",
           color="#505058", fs=5.3, ha="left", va="top", arrow_style="-|>", font=FONT)
    leader(axd, 12, 40, 4, 30, f"{FILTER_STANDOFF_T:g}mm ply\nstandoff",
           color=C_PLY_EC, fs=5.3, ha="left", va="top", arrow_style="-|>", font=FONT)
    leader(axd, 30, 55, 74, 24, "FM25W-KIT bracket ear",
           color="#3A70B0", fs=5.3, ha="left", va="center", arrow_style="-|>", font=FONT)
    axd.annotate("", xy=(_sx, -105), xytext=(0, -105), arrowprops=dict(arrowstyle="<|-|>", color=C_DIM, lw=0.9), zorder=8)
    axd.text(_sx / 2, -99, f"{fmt_mm(_sx)}\nwrench gap", ha="center", va="bottom", fontsize=5, color=C_DIM, zorder=8, **FONT)
    axd.add_patch(mpatches.Rectangle((-50, -165), 210, 315, fc="none", ec=C_DIM, lw=1.2, zorder=2))

    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    out = os.path.join(DIAGRAMS_DIR, "pinhole-panel.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor="white", edgecolor="none",
                bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    print(f"Pinhole wall panel → {out}")

# ── Render the two front-elevation panels ──────────────────────────────────
draw_corridor_panel()
draw_pinhole_panel()


# ═══════════════════════════════════════════════════════════════════════════
#  SPINE SIDE-SECTIONS — two sheets, opposite faces of the drain-riser spine
#  (corridor side section, looking along Yd).  Absolute X/Z (mm) — matches the 3D.
#  VIEW A (−Yd INTAKE face): suctions, recycle, fills, merge.
#  VIEW B (+Yd DISCHARGE face): pump discharges — a MIRROR image of A
#    (matplotlib renders mirrored via a reversed xlim; text stays upright).
#  Structure + all fittings/valves/diverters are landmarks drawn in BOTH; each
#  face's own pipe runs are guarded to its own sheet via the _NEAR flag.
# ═══════════════════════════════════════════════════════════════════════════
from tbs_constants import (C_LEN, C_HGT)

FB = {"fontfamily": "monospace"}
C_PLYB   = "#D9C9A3"   # plywood (tan)
C_BROWNB = C_PIPE_RECYCLE   # brown (used/recycled) drain
C_WASTEB = C_PIPE_WASTE     # waste drain (black)
C_BLUEB  = C_PIPE_FRESH     # blue fill
C_WALLB  = "#C8C8C8"

# ── Geometry (matches generate_corridor_water_panel.py: BACK_X=5104 rear panel) ──
PANX   = cwp.BACK_X                        # rear-panel front face (pumps hang -X off it)
PANX1  = cwp.BACK_X + cwp.EQT              # rear-panel rear face (18mm ply)
SHIRTX0, SHIRTX1 = cwp.SHIRT_X, cwp.SHIRT_X + cwp.EQT   # 18mm pump-mount shirt (in FRONT of the panel)
SHIRT_ZB, SHIRT_ZT = cwp.SHIRT_Z0, cwp.PANEL_TOP_Z      # shirt Z extent (bottom clears the raised P-05 elbow; top at the fan baffle)
SPX1   = cwp.SPINE_X_END                   # drain-riser spine rear
SPINE_ZB, SPINE_ZT = cwp.SPINE_Z0, cwp.X1_TAB_Z1    # upper spine Z extent (top of its X1 riser tab)
PAN_ZB, PAN_ZT = CPANEL_Z0, CPANEL_Z0 + cwp.PH_CUT  # rear-panel BOARD Z extent (cut height PH_CUT, its top just under the X1 crossing)
WALLX  = C_LEN                    # 5893 — sealed end wall
X1X    = cwp.STN_X["X1 drop"]   # X1 fill drop X at the Blue valve station (corridor front)
# End-wall port heights (3D drains_ports): X1 fill run Z; X3 / X4 from the discharge runs' last points
X1_PORT_Z = cwp.X1_TEE_Z
# Pump / ACC stack on the shirt front (single column, projected along Yd)
PUMP_FRONT_X = cwp.PXC - cwp.PVB_R    # pump body front
PUMP_BACK_X  = cwp.PXC + cwp.PVB_R    # pump body back
POD = 24                         # pipe OD (mm)

# `axb` is the current spine-view axes; spine_view() rebinds it per sheet.
axb = None
_NEAR = None       # which spine face this sheet shows: '-Yd' (A) or '+Yd' (B)


def _rect(x, z, w, h, fc, ec=C_OUT, lw=1.0, z0=5, hatch=None, alpha=1.0):
    axb.add_patch(mpatches.Rectangle((x, z), w, h, facecolor=fc, edgecolor=ec,
                  lw=lw, zorder=z0, hatch=hatch, alpha=alpha))


_sid = lambda v: v          # backside section draws in true mm (identity scale)
PWALL = 4                   # pipe wall thickness (mm) — colored wall + white bore


def _pipe(xs, zs, fc, zorder=8):
    """Color-coded pipe run with parallel walls + concentric-arc elbow fittings
    at every direction change (skill_plumbing_drawing.md). xs/zs = waypoints.
    Reuses the panel's draw_pipe_path with identity scale (backside = true mm)."""
    draw_pipe_path(axb, xs, zs, POD, PWALL, fc, ec=C_OUT, bore_fc="white",
                   zorder=zorder, sxf=_sid, szf=_sid)




def spine_view(side):
    """Render one spine side-section sheet. side='a' (−Yd intake face) or
    'b' (+Yd discharge face, a mirror of A). Rebinds the module globals axb +
    _NEAR so the _rect/_pipe/_hpipe helpers draw on this sheet's axes."""
    global axb, _NEAR
    _NEAR = '-Yd' if side == 'a' else '+Yd'
    # ── side-aware annotation helpers (B mirrors via the reversed xlim, so any
    #    hand-placed label/leader keeps its SCREEN side only if its ha is flipped;
    #    mxa() mirrors a margin-anchor X so a standalone block stays in the same
    #    screen corner) ──
    _FLIP = {"left": "right", "right": "left", "center": "center"}
    _ha = (lambda a: a) if side == 'a' else (lambda a: _FLIP.get(a, a))
    mxa = (lambda x: x) if side == 'a' else (lambda x: 4560 + 6760 - x)

    def _flowhead(x, z, dxn, color, L=44):
        """A flow-direction arrowhead drawn ON an off-section ('open') pipe end,
        pointing the way the water actually moves (into the section for a
        suction, out of it for a supply/fill/discharge)."""
        v = {"up": (0, L), "down": (0, -L), "left": (-L, 0), "right": (L, 0)}[dxn]
        axb.annotate("", xy=(x + v[0], z + v[1]), xytext=(x, z),
                     arrowprops=dict(arrowstyle="-|>", lw=1.4, mutation_scale=9,
                                     color=color), zorder=15)

    # Paper x-extent.  The drawing lives in D0–D1 (4560–6760); NOTE_MARGIN adds a
    # right-hand column wide enough that the notes block sits ON the sheet — under
    # the full-width title block — instead of hanging off its right edge.  The
    # mirror map (mxa) pivots on the DRAWING-span center (D0+D1)/2, independent of
    # the margin, so View B still mirrors with the notes in the same screen corner.
    D0, D1, NOTE_MARGIN = 4200, 6760, 1120
    figb, axb = plt.subplots(figsize=(12.6 * (D1 - D0 + NOTE_MARGIN) / (D1 - D0), 15.3))
    if side == 'a':
        axb.set_xlim(D0, D1 + NOTE_MARGIN)
    else:
        axb.set_xlim(D1, D0 - NOTE_MARGIN)   # reversed → whole drawing renders mirrored
    axb.set_ylim(-300, 2520)
    axb.set_aspect("equal")
    axb.axis("off")

    # ── Container shell context ──────────────────────────────────────────────
    _rect(4860, -90, 5933 - 4860, 90, C_WALLB, lw=0.8, z0=2, hatch="////")   # floor
    axb.text(4890, -125, "CONTAINER FLOOR", fontsize=6, ha=_ha("left"), va="center", color="#555", **FB)
    _rect(WALLX, 0, 40, C_HGT, C_WALLB, lw=0.8, z0=2, hatch="\\\\")           # sealed end wall
    axb.text(WALLX + 120, C_HGT - 60, f"SEALED\nEND WALL\n(X={int(C_LEN)})", fontsize=6,
             ha="center", va="top", color="#555", **FB)
    axb.plot([4860, WALLX], [C_HGT, C_HGT], color="#999", lw=0.8, ls=(0, (6, 4)), zorder=2)
    axb.text(4890, C_HGT + 25, f"CEILING (Z={int(C_HGT)})", fontsize=6, ha=_ha("left"), color="#777", **FB)

    # ── Rear panel (edge-on) ─────────────────────────────────────────────────
    _rect(PANX, PAN_ZB, PANX1 - PANX, PAN_ZT - PAN_ZB, C_PLYB, lw=1.3, z0=6)
    leader(axb, PANX1, 640, 5620, 730,
           f"18mm REAR PANEL\n(edge-on)\nX={fmt_num(PANX)}–{fmt_num(PANX1)}\nZ={fmt_num(PAN_ZB)}–{fmt_num(PAN_ZT)}",
           color=C_OUT, fs=6, ha=_ha("left"), va="top", arrow_style="-|>", font=FB)

    # ── 18mm pump-mount shirt (in FRONT of the rear panel, −X) ───────────────
    _rect(SHIRTX0, SHIRT_ZB, SHIRTX1 - SHIRTX0, SHIRT_ZT - SHIRT_ZB,
          C_PLYB, lw=1.2, z0=6, alpha=0.85)
    leader(axb, (SHIRTX0 + SHIRTX1) / 2, 560, 5620, 540,
           f"{fmt_mm(SHIRTX1 - SHIRTX0)} PUMP-MOUNT SHIRT",   # dims + mounting detail live in Note 1
           color="#7A6A40", fs=5.5, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)
    # ~34mm chase gap (shirt back ≈5070 → panel front 5104) + 6 spacer blocks
    for bz in (cwp.SHIRT_CLEAT_Z if _NEAR == "-Yd" else cwp.SHIRT_CLEAT_Z_FAR):
        _rect(SHIRTX1, bz, PANX - SHIRTX1, 80, C_PLYB, ec=C_OUT, lw=0.6, z0=7)
    draw_dim_h(axb, SHIRTX1, PANX, 60, f"{fmt_mm(PANX - SHIRTX1)}\nchase",
               fs=5, above=False, font=FB)
    axb.text(SHIRTX1 + (PANX - SHIRTX1) / 2 + 90, 1700,
             "6× SPACER\nBLOCKS", fontsize=4.6, ha="center", va="center",
             color="#7A6A40", zorder=10, **FB)

    # ── Pump + ACC stack on the shirt front (single column, projected along Yd) ──
    for zb, h, lbl, hot in [(cwp.ACC_Z0, 200, "ACC-01", True),
                            (cwp.PSTACK["P-01"], PUMP_H, "P-01", False),
                            (cwp.PSTACK["P-04"], PUMP_H, "P-02", True),
                            (cwp.PSTACK["P-05"], PUMP_H, "P-05", True),
                            (cwp.PSTACK["P-03"], PUMP_H, "P-03", False)]:
        _rect(PUMP_FRONT_X, zb, PUMP_BACK_X - PUMP_FRONT_X, h,
              "#E6D9F0" if hot else "#EAEAEA", ec=C_OUT, lw=0.9, z0=5)
        axb.text((PUMP_FRONT_X + PUMP_BACK_X) / 2, zb + h / 2, lbl, fontsize=6,
                 ha="center", va="center", color="#202020", fontweight="bold", zorder=15,
                 bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85), **FB)
    leader(axb, PUMP_FRONT_X, cwp.PSTACK["P-03"] + 90, 4550, 1980,
           "PUMP COLUMN + ACC-01\n(P-01/P-02/P-05/P-03\n+ ACC-01, same stack as\nthe front elevation)",
           color="#777", fs=5.3, ha=_ha("right"), va="center", arrow_style="-|>", font=FB)

    # ── Drain-riser spine (18mm ply fin, teed off the rear panel into the corridor) ──
    # The spine plane separates the two faces: VIEW A draws the −Yd intake runs,
    # VIEW B (mirror) draws the +Yd discharge runs.
    axb.add_patch(mpatches.Polygon(cwp.spine_profile(), closed=True, facecolor=C_PLYB, edgecolor=C_OUT,
                                   lw=1.2, zorder=8, alpha=0.55))   # same outline as the 3D: CV-1 notch in the top edge
    leader(axb, SPX1 - 60, (SPINE_ZB + cwp.SPINE_Z1) / 2, 6050, 1940,
           f"DRAIN-RISER UPPER SPINE\n18mm ply, teed perpendicular off the rear\n"
           f"panel (a T in plan) — X={fmt_num(cwp.SPINE_X0)}–{fmt_num(SPX1)}, Z={fmt_num(SPINE_ZB)}–{fmt_num(SPINE_ZT)};\n"
           "X1 / X3 / X4 P-clip to its far face",
           color=C_OUT, fs=6, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)
    (lx0, lx1), (lz0, lz1) = cwp.LOW_SPINE_X, cwp.LOW_SPINE_Z
    _rect(lx0, lz0, lx1 - lx0, lz1 - lz0, C_PLYB, ec=C_OUT, lw=1.0, z0=7, alpha=0.55)
    leader(axb, lx1 - 30, 700, 6050, 1140,
           f"DRAIN-RISER LOWER SPINE\n18mm ply on the near side of the risers,\n"
           f"cleated to the rear panel — X={fmt_num(lx0)}–{fmt_num(lx1)}, Z={fmt_num(lz0)}–{fmt_num(lz1)};\n"
           "the IBC-4 draw + waste risers P-clip flush to it",
           color=C_OUT, fs=6, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)
    for _, (cx, _, cz, cw, _, ch), panel, _, board, _ in cwp.spine_cleats():     # cleats dashed; dots = the screws through the spine boards
        axb.add_patch(mpatches.Rectangle((cx, cz), cw, ch, fc="none", ec=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=12))
        for bx, _, bz in board:
            axb.plot(bx, bz, "o", ms=1.8, color=C_OUT, zorder=13)
        for px, _, pz in panel:
            axb.plot([px, px + (cw + EQPANEL_T) * (1 if cx > PANX else -1)], [pz, pz], color=C_OUT, lw=0.7, zorder=12)

    # ── Pipe runs, projected from the live 3D build (water_3d) onto X×Z ──────
    # Legs along Yd collapse to a point; a run is clipped where it leaves the corridor
    # (into a tote, Yd outside YD_NEAR..YD_FAR) or −X of `xmin` (under the walkway).
    W = water_3d()

    def _pieces(name, xmin=4560.0):
        seq = W["runs"][name]
        out, cur = [], []
        inside = lambda q: q[0] >= xmin - 1e-6 and cwp.YD_NEAR - 1e-6 <= q[1] <= cwp.YD_FAR + 1e-6

        def cut(a, b):            # the point on a→b where it crosses back over the clip boundary
            if a[0] < xmin <= b[0] or b[0] < xmin <= a[0]:
                t = (xmin - a[0]) / (b[0] - a[0])
                return tuple(a[k] + t * (b[k] - a[k]) for k in range(3))
            return b if inside(b) else a
        for a, b in zip(seq, seq[1:]):
            ia, ib = inside(a), inside(b)
            if ia and not cur:
                cur.append(a)
            if ia and ib:
                cur.append(b)
            elif ia and not ib:
                cur.append(cut(a, b)); out.append(cur); cur = []
            elif ib and not ia:
                cur = [cut(a, b), b]
        if cur:
            out.append(cur)
        res = []
        for pc in out:
            xs, zs = [], []
            for q in pc:
                if xs and abs(q[0] - xs[-1]) < 0.5 and abs(q[2] - zs[-1]) < 0.5:
                    continue
                xs.append(q[0]); zs.append(q[2])
            if len(xs) >= 2:
                res.append((xs, zs))
        return res

    drawn = []                       # (x0, z0, x1, z1, zorder) of every straight leg drawn on this sheet

    def run3d(name, fc, zorder=11, xmin=4560.0, shift=None):
        """`shift` = {true X: drawn X} — a display-only offset for a leg that projects exactly onto
        another run (different Yd in 3D); every use is labelled on the sheet."""
        pcs = _pieces(name, xmin)
        if shift:
            pcs = [([shift.get(round(x), x) for x in xs], zs) for xs, zs in pcs]
        for xs, zs in pcs:
            _pipe(xs, zs, fc, zorder=zorder)
            drawn.extend((xs[k], zs[k], xs[k + 1], zs[k + 1], zorder) for k in range(len(xs) - 1))
        return pcs

    def gap_breaks():
        """Projection crossings (runs on different Yd that cross in this view): the lower-zorder
        run gets a white break so the upper one reads continuous (skill_plumbing_drawing)."""
        g = POD / 2 + 6
        for h in drawn:
            if abs(h[1] - h[3]) > 0.5:
                continue
            for v in drawn:
                if abs(v[0] - v[2]) > 0.5 or v[4] == h[4]:
                    continue
                x, z = v[0], h[1]
                if not (min(h[0], h[2]) + g < x < max(h[0], h[2]) - g and min(v[1], v[3]) + g < z < max(v[1], v[3]) - g):
                    continue
                lo = h if h[4] < v[4] else v
                if lo is h:
                    _rect(x - g, z - POD / 2 - 2, 2 * g, POD + 4, "white", ec="none", lw=0, z0=lo[4] + 1.6)
                else:
                    _rect(x - POD / 2 - 2, z - g, POD + 4, 2 * g, "white", ec="none", lw=0, z0=lo[4] + 1.6)

    def endon(x, z, col, toward=True, r=13):
        """A leg along Yd, end-on: ⊙ toward the viewer, ⊗ away."""
        axb.add_patch(mpatches.Circle((x, z), r, facecolor="white", edgecolor=col, lw=1.2, zorder=14))
        if toward:
            axb.add_patch(mpatches.Circle((x, z), 3, facecolor=col, edgecolor=col, zorder=15))
        else:
            for sgn in (1, -1):
                axb.plot([x - r * 0.6, x + r * 0.6], [z - sgn * r * 0.6, z + sgn * r * 0.6],
                         color=col, lw=0.9, zorder=15)

    def note(x, z, txt, col, ha="left", va="center", fs=4.2):
        axb.text(x, z, txt, fontsize=fs, ha=_ha(ha), va=va, color=col, zorder=15,
                 bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85), **FB)

    near = (lambda yd: yd < cwp.CTR_Y) if _NEAR == '-Yd' else (lambda yd: yd > cwp.CTR_Y)

    # ── Fitting landmarks (drawn in BOTH views) ──────────────────────────────
    X1Z = X1_PORT_Z
    run3d("X1 fill -> IBC-1 top cap", C_BLUEB, zorder=11)
    run3d("Fill tee -> IBC-2 top cap", C_BLUEB, zorder=11)
    cv1 = W["checks"]["CV-1"]
    valve_check(axb, cv1[0], cv1[2], 15, C_BLUEB, flow="left", zorder=18)
    axb.text(cv1[0], cv1[2] + 22, "CV-1", fontsize=4.2, ha="center", va="bottom", color=C_BLUEB, zorder=15, **FB)
    _rect(5836, X1Z - 16, 34, 32, "white", ec=C_BLUEB, lw=1.0, z0=14)      # 2" DC camlock (X1 fill)
    axb.text(5833, X1Z - 26, "X1 camlock\n(end wall)", fontsize=4.0, ha="center", va="top",
             color=C_BLUEB, zorder=15, **FB)
    # X1 fill steps over the rear frame rail, drops at the corridor-front valve station to the fill tee, and the
    # two fill risers (BV-16 / BV-17) climb back up and run along Yd (end-on here) to the Blue top caps.
    axb.text(X1X + 40, cwp.X1_CROSS_Z + 20, "X1 FILL → VALVE STATION\n(BV-16 IBC-1 · BV-17 IBC-2)", fontsize=5, ha=_ha("left"),
             va="bottom", color=C_BLUEB, zorder=14, **FB)
    # IBC-4 merge tee — LOW on the DV-01 lane: run along Z (DV-02 in at the bottom, the waste riser out the top), branch −X (DV-01).
    mx, _, mz = cwp.MERGE4
    _rect(mx - 15, mz - 32, 30, 64, "white", ec=C_WASTEB, lw=1.4, z0=13)
    _rect(mx - 36, mz - 15, 21, 30, "white", ec=C_WASTEB, lw=1.4, z0=13)
    leader(axb, mx + 15, mz, 5620, 320,
           "IBC-4 MERGE TEE\n(DV-01 + DV-02 waste,\none-way legs:\nCV-2 / CV-3)",
           color="#555", fs=5.5, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)
    # DV-01 — pH-gated filtered-line diverter at the corridor mouth (input from SV-01 on the −X
    # port; recycle +X → IBC-3 on View B; waste −Yd → IBC-4 merge on View A).
    import generate_pinhole_water_panel as _pw
    DV01X, DV01Z = _pw.DV01_CX, _pw.DV01_CZ
    valve_3way(axb, DV01X, DV01Z, 16, "#8A6D08", ports=("left", "right", "up"), zorder=18)
    axb.text(DV01X, DV01Z + 26, "DV-01", fontsize=4.6, ha="center", va="bottom", color="#8A6D08", zorder=15, **FB)

    # ── P-clips on standoff blocks for this face's runs (3D) ─────────────────
    for nm, cx, cz, face_y, pipe_y, vert in W["clips"]:
        if cx < 4600 or not near(pipe_y):
            continue
        w_, h_ = (16, 22) if vert else (22, 16)
        _rect(cx - w_ / 2, cz - h_ / 2, w_, h_, C_STEEL, lw=0.6, z0=16)

    # ── Flex jumpers on this face (3D): gold band along X / Z, gold ring when end-on (along Yd) ──
    for nm, wp in W["flex"]:
        a, b = wp[0], wp[-1]
        on_b = "discharge" in nm or nm.startswith("DV-01 recycle")
        if a[0] < 4600 or on_b != (_NEAR == '+Yd') or "equalization" in nm or "X1 fill" in nm:
            continue
        if abs(a[0] - b[0]) < 1 and abs(a[2] - b[2]) < 1:
            axb.add_patch(mpatches.Circle((a[0], a[2]), POD / 2 + 6, facecolor="none", edgecolor="#E0A800",
                                          lw=1.8, zorder=15))
        else:
            axb.plot([a[0], b[0]], [a[2], b[2]], color="#E0A800", lw=6, alpha=0.75,
                     solid_capstyle="butt", zorder=15)

    # ════════════════════════════════════════════════════════════════════════
    #  VIEW A ONLY — −Yd INTAKE face (suctions · waste · fills · merge)
    # ════════════════════════════════════════════════════════════════════════
    if _NEAR == '-Yd':
        GAPX = cwp.GAPX                          # tray↔IBC gap: where the under-walkway ribbon enters the corridor
        # filtered line (SV-01, pinhole skid) → under-walkway ribbon → rises at the mouth → DV-01 −X port
        run3d("SV-01 -> DV-01 (single filtered line)", "#8A8A8A", zorder=11, xmin=GAPX)
        note(GAPX - 10, cwp.RIBBON_Z + 40, "from SV-01 (filtered)\nunder-walkway ribbon", "#777", ha="right")
        # DV-01 WASTE → −Yd lane across the corridor at Z235 → CV-2 → straight into the low merge tee's branch
        run3d("DV-01 -> IBC-4 merge", C_WASTEB, zorder=8)
        # DV-02 WASTE (pinhole skid) → ribbon → straight at the ribbon Z through the rear-panel hole → short rise (CV-3) into the tee
        run3d("DV-02 waste -> IBC-4", C_WASTEB, zorder=14, xmin=GAPX + 1)
        note(GAPX + 20, 40, "from DV-02 (skid) waste,\nunder-walkway ribbon", C_WASTEB, va="top")
        for cv in ("CV-2", "CV-3"):
            c = W["checks"][cv]
            if cv == "CV-2":
                valve_check(axb, c[0], c[2], 14, C_WASTEB, flow="right", zorder=18)
                axb.text(c[0], c[2] + 22, cv, fontsize=4.6, ha="center", va="bottom", color=C_WASTEB, zorder=15, **FB)
            else:
                valve_check(axb, c[0], c[2], 14, C_WASTEB, flow="up", zorder=18)
                axb.text(c[0] + 20, c[2], cv, fontsize=4.6, ha=_ha("left"), va="center", color=C_WASTEB, zorder=15, **FB)
        # merge → ONE riser up the spine → +X at the spine-hole height, +Yd under the cage rail, −X over the bottle top, up and down into the cap
        ent = run3d("Waste merge -> IBC-4 top cap", C_WASTEB, zorder=11)
        ex, ez = ent[0][0][-1], ent[0][1][-1]
        note(ex + 35, ez - 60, "→ IBC-4 top cap (+Yd in under\nthe cage rail, flex jumper)", C_WASTEB, va="top", fs=4.4)
        # P-01 suction: IN → −X → up through BV-01 → +Yd to the draw plane → the Blue draw tee at the valve station
        run3d("Draw tee -> P-01 suction", C_BLUEB, zorder=10)
        leader(axb, cwp.STN_DRAW_TEE_X, cwp.STN_DRAW_TEE_Z, PANX1 + 90, cwp.STN_DRAW_TEE_Z, "BLUE DRAW TEE\n(BV-12 / BV-13 above)",
               color=C_BLUEB, fs=4.4, ha="left", va="center", arrow_style="-|>", font=FB, lbl_bg=True)
        # IBC-3 draw: dip tube in the top cap → down the near board through BV-14 → tee at the P-02 riser foot
        #   → P-02 (up the riser) / P-05 (+X, shirt riser)
        tx3, _, tz3 = cwp.IBC3_TEE
        run3d("IBC-3 dip tube -> BV-14 -> P-02/P-05 tee", C_BROWNB, zorder=10)
        _rect(tx3 - 30, tz3 - 15, 60, 30, "white", ec=C_BROWNB, lw=1.3, z0=13)
        run3d("IBC-3 tee -> P-02 suction", C_BROWNB, zorder=9)
        run3d("Brown tap -> P-05 inlet", C_BROWNB, zorder=12)
        leader(axb, tx3 - 30, tz3, 4740, 470, "IBC-3 draw tee (dip tube via BV-14)\n→ P-02 (up) · P-05 (+X, shirt riser)",
               color=C_BROWNB, fs=4.2, ha=_ha("right"), va="center", arrow_style="-|>", font=FB)
        # IBC-4 draw: cap dip tube → up the spine → −X wrap through BV-15 → up through BV-07 → P-03 IN
        dip = run3d("IBC-4 dip tube -> BV-15 -> P-03", C_WASTEB, zorder=14)
        note(dip[0][0][-1] + 30, dip[0][1][-1] - 40, "from the IBC-4 cap\ndip tube → up the\nspine → BV-15 →\nBV-07 → P-03", C_WASTEB, va="top")
        # ACC-01 OUT → Blue supply trunk → −X to the ribbon slot → spray bar / TAP-01
        run3d("Blue supply trunk -> spray bar / TAP-01 (off-panel)", C_BLUEB, zorder=16, xmin=GAPX + 1)
        _flowhead(GAPX + 1, 200, "left", C_BLUEB)
        note(GAPX - 10, 250, "Blue supply → spray bar / TAP-01", C_BLUEB, ha="right")
        for bv, col in (("BV-01", C_BLUEB), ("BV-03", C_BROWNB), ("BV-14", C_BROWNB), ("BV-02", C_BROWNB), ("BV-07", C_WASTEB),
                        ("BV-15", C_WASTEB)):
            c = W["checks"][bv]
            valve_ball(axb, c[0], c[2], 16, col, vert=(bv != "BV-15"), zorder=18)   # BV-15 sits on the horizontal Z1700 wrap
            if bv == "BV-01":               # BV-01 sits between the P-02 riser and the pump — label out on a leader
                leader(axb, c[0], c[2], 4620, c[2] + 90, bv, color=col, fs=4.6, ha=_ha("right"), va="center",
                       arrow_style="-|>", font=FB)
            elif bv == "BV-15":             # on a horizontal run among the risers — label above the body
                axb.text(c[0], c[2] + 24, bv, fontsize=4.6, ha="center", va="bottom", color=col, zorder=19, bbox=dict(fc="white", ec="none", pad=0.4), **FB)
            else:
                axb.text(c[0] - 22, c[2], bv, fontsize=4.6, ha=_ha("right"), va="center", color=col, zorder=13, **FB)
        leader(axb, cwp.MERGE4[0], 700, 6050, 880,
               "LOWER SPINE, P-clipped flush:\nIBC-4 draw riser (→ BV-15 → P-03) and the\nsingle waste riser (merge → IBC-4)",
               color="#555", fs=5.2, ha="left", va="top", arrow_style="-|>", font=FB)

    gap_breaks() if _NEAR == '-Yd' else None

    # ════════════════════════════════════════════════════════════════════════
    #  VIEW B ONLY — +Yd DISCHARGE face (pump discharges + the DV-01 recycle)
    # ════════════════════════════════════════════════════════════════════════
    if _NEAR == '+Yd':
        GAPX = cwp.GAPX
        run3d("P-05 -> X3 end-wall port", C_BROWNB, zorder=12)
        run3d("P-03 -> X4 end-wall port", C_WASTEB, zorder=14)
        run3d("P-01 -> ACC-01 (in)", C_BLUEB, zorder=9)
        # P-02 → down the far board → under-walkway ribbon → ACC-02 on the skid
        run3d("P-02 -> ACC-02 (recycle spray)", C_BROWNB, zorder=10, xmin=GAPX + 1)
        _flowhead(GAPX + 1, cwp.MOUTH_RECYCLE_Z, "left", C_BROWNB)
        note(GAPX - 10, cwp.MOUTH_RECYCLE_Z + 40, "→ ACC-02 (skid)\nunder-walkway ribbon", C_BROWNB, ha="right")
        # DV-01 RECYCLE → up the far board → −X → −Yd under IBC-3's cage rail → +X over the bottle top → its top cap
        rc = run3d("DV-01 recycle -> IBC-3 top cap", C_BROWNB, zorder=11)
        rx, rz = rc[0][0][-1], rc[0][1][-1]
        leader(axb, rx, rz, 4330, 960, "DV-01 RECYCLE → IBC-3 top cap (Brown buffer)\n−Yd in under the cage rail, flex jumper",
               color=C_BROWNB, fs=4.6, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)
        leader(axb, 5600, W["runs"]["P-05 -> X3 end-wall port"][-1][2], 6220, 1820,
               "+Yd DISCHARGE face (near):\nX3 / X4 pump discharges → end-wall ports",
               color=C_BROWNB, fs=5.2, ha=_ha("left"), va="center", arrow_style="-|>", font=FB)

    gap_breaks() if _NEAR == '+Yd' else None

    # ── End-wall ports ───────────────────────────────────────────────────────
    X3_PORT_Z = W["runs"]["P-05 -> X3 end-wall port"][-1][2]
    X4_PORT_Z = W["runs"]["P-03 -> X4 end-wall port"][-1][2]
    for z, lab, col in [(X1_PORT_Z, "X1", C_BLUEB), (X3_PORT_Z, "X3", C_BROWNB),
                        (X4_PORT_Z, "X4", C_WASTEB)]:
        axb.add_patch(mpatches.Circle((WALLX, z), 22, facecolor="white",
                      edgecolor=col, lw=1.8, zorder=14))
        axb.text(WALLX, z, lab, fontsize=6, ha="center", va="center",
                 fontweight="bold", color=col, zorder=15, **FB)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_h(axb, PANX, SPX1, 150, f"{fmt_mm(SPX1 - PANX)} spine depth",
               fs=5.5, above=False, font=FB)

    # ── Notes (right margin) ─────────────────────────────────────────────────
    if _NEAR == '-Yd':
        cross_note = ("Pump discharges, the DV-01 recycle + the IBC-2 fill are on Spine View B "
                      "(+Yd face).")
    else:
        cross_note = ("Suctions, waste legs, fills + merge are on Spine View A "
                      "(−Yd face).")
    draw_notes(axb, [
        "CORRIDOR PLUMBING PANEL — SPINE SIDE SECTION (looking along Yd):",
        cross_note,
        f"1. Pumps + ACC-01 mount on the FRONT (−X) of the rear panel, screwed through their built-in rubber feet (4 × Ø5) to a {fmt_mm(SHIRTX1 - SHIRTX0)} pump-mount shirt that backs the bodies (X={fmt_num(SHIRTX0)}–{fmt_num(SHIRTX1)}, Z={fmt_num(SHIRT_ZB)}–{fmt_num(SHIRT_ZT)}).",
        f"2. A ~{round(PANX - SHIRTX1)}mm chase gap separates the shirt back (X={fmt_num(SHIRTX1)}) and the rear-panel front (X={fmt_num(PANX)}); six ply spacer blocks bridge it.",
        f"3. Rear panel: 18mm ply, X={fmt_num(PANX)}–{fmt_num(PANX1)}, Z={fmt_num(PAN_ZB)}–{fmt_num(PAN_ZT)}. The drain-riser spine is two 18mm ply pieces behind it in the rear corridor: the upper fin teed perpendicular off it (X={fmt_num(PANX)}–{fmt_num(SPX1)}, Z={fmt_num(SPINE_ZB)}–{fmt_num(SPINE_ZT)}) for the X3 / X4 lines and the X1 run, and the lower board on the near side of the risers (X={fmt_num(cwp.LOW_SPINE_X[0])}–{fmt_num(cwp.LOW_SPINE_X[1])}, Z={fmt_num(cwp.LOW_SPINE_Z[0])}–{fmt_num(cwp.LOW_SPINE_Z[1])}). Six ply cleats ({fmt_num(cwp.SPINE_CLEAT_W)} × 18 × {fmt_mm(cwp.SPINE_CLEAT_H)}, dashed; 3 upper, 2 lower, 1 mouth spine) tie the spine boards to it, each on 2× #8 × 2in through the rear panel and 2× #8 × 1-1/4in through the spine, staggered in Z.",
        "4. View A (−Yd intake face): the four pump suctions (BV-01/03/02/07), the IBC-4 draw riser up the spine (BV-15 on its wrap), DV-01 + DV-02 waste → IBC-4 merge, the IBC-1 fill and the Blue supply trunk.",
        f"5. View B (+Yd discharge face): P-05 → X3 (Z={fmt_num(X3_PORT_Z)}) and P-03 → X4 (Z={fmt_num(X4_PORT_Z)}) along the spine to the end-wall ports, P-01 → ACC-01, P-02 → ACC-02 (skid), and the DV-01 recycle → IBC-3 (Brown buffer).",
        f"6. IBC-4 merge tee, low at the foot of the spine (Z{fmt_num(cwp.MERGE4[2])}, on the DV-01 lane): DV-01 waste runs straight into its branch through CV-2, DV-02 waste (from the skid, under the walkway) rises into its bottom through CV-3, so one leg can't back-feed the other; ONE riser climbs the spine to IBC-4.",
        "7. Circuit C1 (15A, pole 1 of the 2-pole EP master pump switch) feeds the four corridor pumps from the distribution block on the rear panel's front face (above the pump shirt); they run one at a time by valve selection. The tray-drain P-04 (pinhole skid) is on its own fuse, C2 (pole 2).",
        f"8. Spine riser X-lanes (3D): IBC-4 draw {fmt_num(cwp.IBC4_DRAW_X)}, waste merge + riser {fmt_num(cwp.MERGE4[0])}, X1 station drop {fmt_num(X1X)}. End-wall ports: X1 fill Z{fmt_num(X1_PORT_Z)}, X3 Z{fmt_num(X3_PORT_Z)}, X4 Z{fmt_num(X4_PORT_Z)}.",
        "9. X1 fill runs 2\" DC camlock → CV-1 → over the rear frame rail → the corridor-front valve station → fill tee → BV-16 (IBC-1) / BV-17 (IBC-2) → both Blue top caps. The DV-01 recycle and the IBC-4 waste merge enter IBC-3 / IBC-4 top caps: in under the cage rail, over the bottle top, up into the upper pallet's open underside and down into the cap.",
        f"10. PIPE: 1/2\" PVC Sch-40 throughout, threaded at components. The IBC-4 draw riser and the waste riser P-clip flush (tabs on nylon washers) to the lower spine; the X3 / X4 lines to the upper spine's far face. ⊙ = a leg along Yd toward you, ⊗ = away; gold = braided flex jumper.",
    ], mxa(7200), 2440, spacing=34, fs=7, ha="left", width=1000, wrap=55, font=FB)

    # ── SYMBOL KEY (top-left screen corner; mxa anchors the screen-left edge,
    #    and draw_symbol_key lays out in screen space for the reversed View-B axis) ──
    draw_symbol_key(axb, mxa(4570), 2470, r=15, row=82, fs=6, w=280)

    if _NEAR == '-Yd':
        dtitle = "CORRIDOR PLUMBING PANEL — SPINE VIEW A"
        subt = "SPINE VIEW A · −Yd INTAKE FACE (suctions · recycle · fills)"
    else:
        dtitle = "CORRIDOR PLUMBING PANEL — SPINE VIEW B"
        subt = "SPINE VIEW B · +Yd DISCHARGE FACE (pump discharges)"
    title_block(axb, "CORRIDOR PANEL — SPINE",
                drawing_title=dtitle,
                subtitle=subt,
                scale_note="CORRIDOR SIDE SECTION ALONG Yd · AXES IN mm",
                doc_id="TBS-001 · Plumbing Panel",
                height=0.05)

    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    outb = os.path.join(DIAGRAMS_DIR, f"panel-spine-view-{side}.png")
    figb.savefig(outb, dpi=DIAGRAM_DPI, facecolor="white", edgecolor="none",
                 bbox_inches="tight", pad_inches=0.2)
    plt.close(figb)
    print(f"Spine view {side.upper()} → {outb}")


spine_view('a')
spine_view('b')
