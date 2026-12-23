#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_pinhole_wall_elevation.py — Combined interior elevation of the
pinhole wall (Yd=0) showing all mounted systems for interference checking.

View: looking at the pinhole wall from inside the container.
Horizontal axis = X (mm), Vertical axis = Z (mm AFF).

Output: docs/assets/pinhole-wall-elevation.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from tbs_constants import PULL_SW_X, C_LEN, C_HGT, PH_X, PH_H, EVAP_DUCT_X, EVAP_DUCT_Z, EVAP_DUCT_D, EVAP_STOW_X, EVAP_W, EVAP_D, EVAP_H, EVAP_STOW_Z, PWR_PANEL_X, PWR_PANEL_W, PWR_PANEL_H, PWR_PANEL_Z, EP_X, EP_W, EP_H_LO, EP_H_HI, BA_X, BA_W, BA_H_LO, BA_D, PUMP_PIPE_OD, PUMP_PIPE_WALL, TAP_X, TAP_Z, SHELF_X_L, SHELF_X_R, SHELF_H, SHELF_T, SHELF_STOW_TOP_Z, SHELF_YD_NEAR, SHELF_DEPTH, PULL_CORD_BOTTOM_Z, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_W, WALKWAY_BRACKET_T, WALKWAY_NEAR_WIDE_W, WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, CONTAINER_RIB_SPACING, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_DRAIN_X, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_Z, SUMP_SUCTION_WALL_RUN_Z, PROC_TRAY_RIM, PROC_TRAY_YD_NEAR, SPRAY_BAR_FEED_Z, BV05_X, BV05_Z, BV06_Z, C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL, C_EVAP, C_ELEC, C_BATT, C_PINHOLE_EQ, ZONE_R_START, BB_OD, PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_TOP_Z, PWP_FILTER_BOT_Z, PWP_FILTER_HEAD_Z, PWP_FILTER_CAP_Z, PWP_SV01_X, PWP_SV01_Z, PWP_SROW_Z0, PWP_SV02_Z, PWP_DV02_Z, PWP_ACC2_X, PWP_ACC2_Z0, PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_Z0, PWP_PANEL_H, DIAGRAMS_DIR
from tbs_drawing import (draw_dim_h, draw_dim_v, leader, draw_cl, draw_notes, draw_mixed_pipe, fmt_mm, fmt_dia,
                         draw_pipe_path as _tbs_pipe_path)
from tbs_title_block import title_block
from tbs_constants import DIAGRAM_DPI, FONT, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_FITTING, PUMP_YD_SPAN
from tbs_constants import ACC_BODY_H, HOSE_CLAMP_BAND_W
from tbs_constants import PH_D, BA_STACK_TOP  # noqa: E402
from tbs_constants import cone_left

# ── Local constants (computed from tbs_constants) ────────────────────────────
# Pipe colors for Blue circuit (only Blue supply remains on this wall)
C_BLUE  = C_PIPE_FRESH   # Blue circuit pipe fill
C_BLUE_EC = "#1A5A8A"    # Blue circuit pipe edge
OD_H = PUMP_PIPE_OD     # 21mm (1/2" PVC)
WALL_H = PUMP_PIPE_WALL  # 3mm

# Walkway X range (near walkway = pinhole wall side)
WK_X_L = PROC_TRAY_X_L + WALKWAY_W   # 580mm — near walkway left edge (past left walkway)
WK_X_R = PROC_TRAY_X_R               # 4629mm — near walkway right edge

# Pull-cord switches — ceiling-mounted, left of the electrical panel (cleared)
PS_X_D, PS_X_F = (x + 20 for x in PULL_SW_X)   # switch D / F cord X (tbs_constants PULL_SW_X)
PS_Z = C_HGT - 30           # 2358mm — ceiling-mounted switch body Z
CORD_HANG_Z = PULL_CORD_BOTTOM_Z   # 1180 — cord bottom; clears the deployed chem shelf below

# Cable trunk on the near top side rail's inner face
from tbs_constants import CEIL_TRUNK_Z0, CEIL_TRUNK_Z1, TOP_RAIL_Z0  # noqa: E402
TK_Z = CEIL_TRUNK_Z0                 # 2343mm — trunk bottom Z
TK_H = CEIL_TRUNK_Z1 - CEIL_TRUNK_Z0   # its 40mm face on the rail

# Power panel Z (penetration box, exterior — shown as dashed outline)
PWR_PANEL_Z = 900              # external power panel bottom Z (fixed, not tied to EP height)

# Colors
C_SHELF = "#C8B06A"   # chemistry shelf (warm gold)
C_TRUNKING = "#808080" # cable trunking
C_DUCT = "#3DAA96"    # evap duct penetration (reuse evap color)

# ── Scale and layout ────────────────────────────────────────────────────────
# All coordinates in mm.  Axis inversion handles the interior-view mirror
# (high X / IBC end on LEFT, low X / cargo door on RIGHT).
FIG_W = 26.0                     # figure width (inches)
FIG_H_ELEV = 12.0                # elevation panel height (inches)
FIG_H_PLAN = 5.0                 # plan view panel height (inches)
FIG_H_TOTAL = FIG_H_ELEV + FIG_H_PLAN

PAD_X_IBC = 750                  # margin past IBC end (left in display)
PAD_X_CARGO = 1120               # margin past cargo door (right in display)
PAD_Z_BOT = 750                  # below floor (notes + dims)
PAD_Z_TOP = 450                  # above ceiling (annotations)

X_LO = -PAD_X_CARGO              # -1120
X_HI = C_LEN + PAD_X_IBC         # 6643
Z_LO = -PAD_Z_BOT                # -750
Z_HI = C_HGT + PAD_Z_TOP         # 2838

YD_EXAG = 1.5                    # plan view Yd exaggeration factor
PLAN_Y_LO = -240                 # plan Y range (plan_sy units)
PLAN_Y_HI = 1260
PLAN_WALL_Y = 960                # plan y of the pinhole wall (Yd=0): Yd runs DOWN the page so the plan, under
                                 # the mirrored interior elevation (X increasing to the left), is seen from above

def sx(x_mm):
    """X position in mm — axis inversion handles interior-view mirror."""
    return x_mm

def sz(z_mm):
    """Z position in mm AFF."""
    return z_mm

# ── Figure setup ────────────────────────────────────────────────────────────
PLAN_FRAC = FIG_H_PLAN / FIG_H_TOTAL
ELEV_FRAC = FIG_H_ELEV / FIG_H_TOTAL

fig = plt.figure(figsize=(FIG_W, FIG_H_TOTAL), dpi=DIAGRAM_DPI)

ax = fig.add_axes([0, PLAN_FRAC, 1, ELEV_FRAC])
ax.set_xlim(X_LO, X_HI)
ax.set_ylim(Z_LO, Z_HI)
ax.invert_xaxis()
ax.set_aspect("equal")
ax.axis("off")

ax2 = fig.add_axes([0, 0, 1, PLAN_FRAC])
ax2.set_xlim(X_LO, X_HI)
ax2.set_ylim(PLAN_Y_LO, PLAN_Y_HI)
ax2.invert_xaxis()
ax2.set_aspect("equal")
ax2.axis("off")

# ── Helper: filled, labeled equipment block ─────────────────────────────────
def equip_block(x_mm, z_mm, w_mm, h_mm, label, fc, *,
                ec=C_OUT, lw=1.0, zorder=5, ls="-", alpha=0.85,
                label_fs=5.5, label_color=C_OUT):
    """Draw a filled rectangle with centered label."""
    rect = mpatches.FancyBboxPatch(
        (sx(x_mm), sz(z_mm)), w_mm, h_mm,
        boxstyle="square,pad=0", facecolor=fc, edgecolor=ec,
        linewidth=lw, linestyle=ls, alpha=alpha, zorder=zorder)
    ax.add_patch(rect)
    cx = sx(x_mm + w_mm / 2)
    cz = sz(z_mm + h_mm / 2)
    ax.text(cx, cz, label, ha="center", va="center",
            fontsize=label_fs, color=label_color, zorder=zorder + 1,
            **FONT)

# ── Helper: parallel-wall pipe drawing ──────────────────────────────────────
C_HDPE_FILL = "#2A5A2A"   # PVC pipe fill (green)
C_HDPE_EDGE = "#1A3A1A"   # PVC pipe edge

def draw_pipe_path(ax, x_pts, z_pts, od_mm, wall_mm,
                   fc=C_HDPE_FILL, ec=C_HDPE_EDGE, bore_fc="white",
                   elbow_r=None, zorder=8):
    """Thin wrapper → tbs_drawing.draw_pipe_path (canonical body); injects the
    mirrored sx()/sz() scale funcs.  See skills/skill_plumbing_drawing.md."""
    _tbs_pipe_path(ax, x_pts, z_pts, od_mm, wall_mm, fc, ec=ec,
                   bore_fc=bore_fc, elbow_r=elbow_r, zorder=zorder,
                   lw=0.5, sx=sx, sz=sz)


# ═══════════════════════════════════════════════════════════════════════════
# 1. CONTAINER OUTLINE
# ═══════════════════════════════════════════════════════════════════════════
# Outer rectangle
ax.add_patch(mpatches.Rectangle(
    (0, 0), C_LEN, C_HGT,
    facecolor="white", edgecolor=C_OUT, linewidth=2.0, zorder=1))

# Floor line (thicker)
ax.plot([0, C_LEN], [0, 0], color=C_OUT, lw=2.5, zorder=2)
# Ceiling line
ax.plot([0, C_LEN], [C_HGT, C_HGT], color=C_OUT, lw=2.0, zorder=2)
# Cargo door wall (X=0, right in display)
ax.plot([0, 0], [0, C_HGT], color=C_OUT, lw=2.0, zorder=2)
# IBC end wall (X=C_LEN, left in display)
ax.plot([C_LEN, C_LEN], [0, C_HGT], color=C_OUT, lw=2.0, zorder=2)

# ── Corrugation ribs (faint vertical dashed lines) ─────────────────────────
rib_x = CONTAINER_RIB_SPACING
while rib_x < C_LEN:
    ax.plot([sx(rib_x), sx(rib_x)], [sz(0), sz(C_HGT)],
            color="#D0D0D0", lw=0.3, ls="--", zorder=1)
    rib_x += CONTAINER_RIB_SPACING

# ═══════════════════════════════════════════════════════════════════════════
# 2. CABLE TRUNKING (ceiling, full length)
# ═══════════════════════════════════════════════════════════════════════════
equip_block(0, TOP_RAIL_Z0, C_LEN, C_HGT - TOP_RAIL_Z0, "", "#D8D8DC",
            lw=0.4, zorder=2.5, alpha=0.6, label_fs=4)
equip_block(0, TK_Z, C_LEN, TK_H, "", C_TRUNKING,
            lw=0.5, zorder=3, alpha=0.5, label_fs=4)
ax.text(sx(C_LEN / 2), sz(TK_Z + TK_H / 2), "CABLE TRUNK (40×25mm PVC) ON THE NEAR TOP SIDE RAIL",
        ha="center", va="center", fontsize=4, color="white", zorder=4, **FONT)

# ── Drop conduits (10mm corrugated flex) from trunking to devices ────────
C_CONDUIT_FILL = "#A0A0A0"   # conduit fill (light gray)
C_CONDUIT_EDGE = "#606060"   # conduit outline (darker gray)
CONDUIT_OD = 10              # conduit outer diameter (mm)

conduit_drops = [
    # (X center mm, Z top of device mm)
    (EVAP_DUCT_X,          EVAP_DUCT_Z + EVAP_DUCT_D / 2),  # evap duct — circuit E
    (EP_X + EP_W / 2,      EP_H_HI),                 # electrical panel
    (BA_X + BA_W / 2,      BA_STACK_TOP),            # battery bank
    (PWR_PANEL_X + PWR_PANEL_W / 2, PWR_PANEL_Z + PWR_PANEL_H),  # ext power panel
    (PS_X_D,               PS_Z + 15),                # pull-cord switch D
    (PS_X_F,               PS_Z + 15),                # pull-cord switch F
]
conduit_w = CONDUIT_OD       # conduit width in mm
for cx_mm, ztop_mm in conduit_drops:
    # Filled rectangle representing the conduit cross-section at true scale
    cx_draw = sx(cx_mm)
    z_top = sz(TK_Z)
    z_bot = sz(ztop_mm)
    h_draw = z_top - z_bot
    ax.add_patch(mpatches.Rectangle(
        (cx_draw - conduit_w / 2, z_bot), conduit_w, h_draw,
        facecolor=C_CONDUIT_FILL, edgecolor=C_CONDUIT_EDGE,
        linewidth=0.4, zorder=3, alpha=0.75))

# ═══════════════════════════════════════════════════════════════════════════
# 3. WALKWAY DECK (near walkway along pinhole wall)
# ═══════════════════════════════════════════════════════════════════════════
# Grating deck
deck_z_bot = WALKWAY_H - WALKWAY_GRATE_T  # 75mm
equip_block(WK_X_L, deck_z_bot, WK_X_R - WK_X_L, WALKWAY_GRATE_T,
            "", C_STEEL, lw=0.6, zorder=4, alpha=0.4)
# Grating hatch marks
for gx in range(int(WK_X_L), int(WK_X_R), 80):
    ax.plot([sx(gx), sx(gx + 40)], [sz(deck_z_bot), sz(WALKWAY_H)],
            color=C_STEEL, lw=0.2, zorder=4, alpha=0.3)

# Label
ax.text(sx((WK_X_L + WK_X_R) * 0.6), sz(WALKWAY_H + 5),
        f"NEAR WALKWAY DECK (Z={fmt_mm(WALKWAY_H)})", ha="center", va="bottom",
        fontsize=4.5, color=C_DIM, zorder=10, **FONT)

# ── Walkway brackets (cantilever arms at rib positions) ─────────────────────
# Viewed end-on: brackets project in Yd (toward viewer), so they appear as
# small rectangles (bracket thickness × vertical leg height), not triangles.
bx = WK_X_L
while bx <= WK_X_R:
    nearest_rib = round(bx / CONTAINER_RIB_SPACING) * CONTAINER_RIB_SPACING
    if WK_X_L <= nearest_rib <= WK_X_R:
        # End-on rectangle: WALKWAY_BRACKET_T wide × deck_z_bot tall
        bw = WALKWAY_BRACKET_T  # 8mm plate thickness (visible width in X)
        bh = deck_z_bot         # 75mm from floor to grating underside
        equip_block(nearest_rib - bw / 2, 0, bw, bh,
                    "", C_STEEL, ec=C_OUT, lw=0.5, zorder=3, alpha=0.6)
    bx += CONTAINER_RIB_SPACING

# ═══════════════════════════════════════════════════════════════════════════
# 3a. PROCESSING TRAY — edge-on in elevation (below walkway deck)
# ═══════════════════════════════════════════════════════════════════════════
# The tray floor plane sits on shim strips at Z=PROC_TRAY_SUMP_Z at the near rim, spanning
# PROC_TRAY_X_L to PROC_TRAY_X_R.  Near rim at Yd=80 rises 50mm above the floor.  At the
# pickup (X=PROC_TRAY_DRAIN_X) the gutter + the well pressed below it drop to the container floor (Z0).

TRAY_FLOOR_Z = PROC_TRAY_SUMP_Z   # floor plane height at the near rim
TRAY_RIM_TOP = TRAY_FLOOR_Z + PROC_TRAY_RIM  # 70mm
C_TRAY = "#C8D8E8"    # 304 SS tray fill (light blue-gray)
C_TRAY_EC = "#5A8AAF"  # tray edge color

# Tray body — filled band from Z=0 to rim top (70mm), full width
# At this scale, show the entire tray profile as a single colored band
equip_block(PROC_TRAY_X_L, 0, PROC_TRAY_X_R - PROC_TRAY_X_L, TRAY_RIM_TOP,
            "", C_TRAY, ec=C_TRAY_EC, lw=0.6, zorder=2.5, alpha=0.35)

# Tray floor line at the near-rim floor height
ax.plot([sx(PROC_TRAY_X_L), sx(PROC_TRAY_X_R)],
        [sz(TRAY_FLOOR_Z), sz(TRAY_FLOOR_Z)],
        color=C_TRAY_EC, lw=0.6, zorder=2.8)

# Rim top line (shows 50mm rim height across full span)
ax.plot([sx(PROC_TRAY_X_L), sx(PROC_TRAY_X_R)],
        [sz(TRAY_RIM_TOP), sz(TRAY_RIM_TOP)],
        color=C_TRAY_EC, lw=0.8, zorder=2.8)

# Left rim upstand (thickened for visibility)
ax.plot([sx(PROC_TRAY_X_L), sx(PROC_TRAY_X_L)],
        [sz(0), sz(TRAY_RIM_TOP)],
        color=C_TRAY_EC, lw=1.0, zorder=2.8)
# Right rim upstand
ax.plot([sx(PROC_TRAY_X_R), sx(PROC_TRAY_X_R)],
        [sz(0), sz(TRAY_RIM_TOP)],
        color=C_TRAY_EC, lw=1.0, zorder=2.8)

SUMP_X_L = PROC_TRAY_DRAIN_X - PROC_TRAY_SUMP_W / 2
SUMP_X_R = PROC_TRAY_DRAIN_X + PROC_TRAY_SUMP_W / 2

# Gutter + pickup well — darker fill from the floor plane down to Z=0
sump_pts_x = [sx(SUMP_X_L), sx(SUMP_X_L), sx(SUMP_X_R), sx(SUMP_X_R)]
sump_pts_z = [sz(TRAY_FLOOR_Z), sz(0), sz(0), sz(TRAY_FLOOR_Z)]
ax.fill(sump_pts_x, sump_pts_z, fc="#8BB8D8", ec=C_TRAY_EC, lw=0.8,
        alpha=0.5, zorder=2.9)

# Pickup tube — 1" PVC tube from Z=5 up to walkway level
TUBE_OD_VIS = 25.4  # 1" OD
TUBE_X = PROC_TRAY_DRAIN_X
TUBE_Z_BOT = 5   # 5mm above sump floor
TUBE_Z_TOP = WALKWAY_H  # tube top at walkway level (100mm)

# Tube drawn as a thickened vertical line (visible at combined elevation scale)
ax.plot([sx(TUBE_X), sx(TUBE_X)],
        [sz(TUBE_Z_BOT), sz(TUBE_Z_TOP)],
        color="#888888", lw=1.5, zorder=3.5, solid_capstyle='round')

# Foot valve indicator at bottom
ax.plot(sx(TUBE_X), sz(TUBE_Z_BOT), 's',
        color="#666666", markersize=3, zorder=4)

# Labels — positioned to be readable at combined elevation scale
ax.text(sx(PROC_TRAY_X_L + 350), sz(TRAY_RIM_TOP / 2),
        f"PROCESSING TRAY (304 SS, {fmt_mm(PROC_TRAY_RIM)} RIM)", ha="left", va="center",
        fontsize=4.0, color=C_TRAY_EC, zorder=10, **FONT)

ax.text(sx(SUMP_X_L - 40), sz(TRAY_FLOOR_Z / 2 + 20),
        "SUMP WELL", ha="right", va="center",
        fontsize=4.5, color="#0D47A1", zorder=10, **FONT)

leader(ax, sx(TUBE_X), sz(TRAY_RIM_TOP + 5), sx(TUBE_X + 90), sz(TRAY_RIM_TOP + 5),
       "PICKUP TUBE", fs=4.5, color="#666666", ha="right", zorder=10)

# ── Zone labels for empty areas ───────────────────────────────────────────
# Left end zone (X=0–260mm, cargo door / hinged panel)
ax.text(sx(125), sz(C_HGT / 2), "CARGO DOOR\nEND\n(HINGED PANEL)",
        ha="center", va="center", fontsize=5, color="#AAAAAA",
        style="italic", zorder=2, **FONT)

# Right end zone (X=4649–5893mm, IBC stack)
ax.text(sx(ZONE_R_START + (C_LEN - ZONE_R_START) / 2), sz(C_HGT * 0.8),
        "IBC STACK\nZONE", ha="center", va="center",
        fontsize=5, color="#AAAAAA", style="italic", zorder=2, **FONT)

# ═══════════════════════════════════════════════════════════════════════════
# 4. EQUIPMENT BLOCKS
# ═══════════════════════════════════════════════════════════════════════════

# ── Evaporative cooler duct penetration (rev 7: cooler now external) ────────
duct_r = EVAP_DUCT_D / 2
ax.add_patch(plt.Circle((sx(EVAP_DUCT_X), sz(EVAP_DUCT_Z)), duct_r,
             fill=True, facecolor=C_DUCT, edgecolor=C_OUT,
             linewidth=1.2, zorder=8, alpha=0.6))
ax.text(sx(EVAP_DUCT_X), sz(EVAP_DUCT_Z), f"DUCT\n{fmt_dia(EVAP_DUCT_D)}",
        ha="center", va="center", fontsize=4.0, color=C_OUT, zorder=9, **FONT)
leader(ax, sx(EVAP_DUCT_X), sz(EVAP_DUCT_Z - duct_r),
       sx(EVAP_DUCT_X + 100), sz(EVAP_DUCT_Z - 200),
       "EVAP COOLER DUCT\n(EXTERNAL UNIT)", fs=4.5, color=C_DIM,
       ha="center", va="top", lw=0.6, zorder=10, font=FONT)

# ── Evaporative cooler — transport stowage ghost outline ───────────────────
equip_block(EVAP_STOW_X, EVAP_STOW_Z, EVAP_W, EVAP_H,
            "EVAP COOLER\n(TRANSPORT\nPOSITION ONLY)", C_EVAP,
            ls="--", alpha=0.25, lw=1.0, zorder=3, label_fs=4.5,
            label_color="#666666")

# ── External power panel (penetration box, exterior — dashed outline) ──────
equip_block(PWR_PANEL_X, PWR_PANEL_Z, PWR_PANEL_W, PWR_PANEL_H,
            "", C_ALUM, ls="--", alpha=0.4)
ax.text(sx(PWR_PANEL_X + PWR_PANEL_W / 2), sz(PWR_PANEL_Z + PWR_PANEL_H * 0.3),      # low in the box: the shelf label sits above
        "EXT. POWER\nPANEL\n(FLUSH)", ha="center", va="center", fontsize=4.5, color=C_OUT, zorder=6, **FONT)

# ── Electrical panel (EP) ──────────────────────────────────────────────────
equip_block(EP_X, EP_H_LO, EP_W, EP_H_HI - EP_H_LO,
            "ELECTRICAL\nPANEL (EP)", C_ELEC, label_fs=5)

# ── Battery bank (BAT) ────────────────────────────────────────────────────
equip_block(BA_X, BA_H_LO, BA_W, BA_STACK_TOP - BA_H_LO,
            "BATTERY\nBANK\n(+ 2nd slot)", C_BATT, label_fs=4.5, label_color="white")

# ── Pinhole aperture ──────────────────────────────────────────────────────
ph_r = 15  # drawing radius (exaggerated for visibility)
draw_cl(ax, sx(PH_X), sz(PH_H), ph_r,
        horiz=True, vert=True, color=C_CL, lw=0.6, ext_factor=3.0)
ax.add_patch(plt.Circle((sx(PH_X), sz(PH_H)), ph_r,
             fill=True, facecolor=C_PINHOLE_EQ, edgecolor=C_OUT,
             linewidth=1.2, zorder=8))
ax.text(sx(PH_X), sz(PH_H - 80), f"PINHOLE\nØ{PH_D}",
        ha="center", va="top", fontsize=5, color=C_PINHOLE_EQ,
        zorder=10, **FONT)

# ── Pinhole Wall Filter Skid — filter loop + tray-drain skid row (Phase-2 skid reorg) ──
# The 3-stage Big Blue filter bank rides HIGH under the ceiling (heads ~2262-2340, sump bowls
# hanging to 1746); the tray-drain skid row P-04·SV-02·DV-02 sits directly under the filters;
# SV-01 rides raised beside F-03; ACC-02 (recycle-spray damper) sits center-bottom; DV-01 exits
# to the corridor mouth off the high-X edge. Positions match the 3D pinhole-water-panel model.
# (Corridor pumps P-01/P-02/P-03/P-05 + ACC-01 stay in the IBC corridor — see the panel-layout detail.)
C_FILT, C_FILT_EC, C_ACC, C_VALVE = "#C3D6E8", "#5A7A9A", "#C3D6E8", "#E8D24A"
C_BROWN = C_PIPE_RECYCLE
_bb_r, _bb_bot, _bb_top, _bb_head = BB_OD // 2, PWP_FILTER_BOT_Z, PWP_FILTER_TOP_Z, PWP_FILTER_HEAD_Z
ax.add_patch(mpatches.Rectangle((sx(PWP_PANEL_X0), sz(PWP_PANEL_Z0)),
             sx(PWP_PANEL_X1) - sx(PWP_PANEL_X0), sz(PWP_PANEL_Z0 + PWP_PANEL_H) - sz(PWP_PANEL_Z0),
             facecolor="#EFE7D0", edgecolor="none", alpha=0.30, zorder=1))
ax.text(sx(PWP_PANEL_X1 - 30), sz(400),
        "PINHOLE-WALL FILTER SKID (18mm ply) — flow path in note 3",
        ha="left", va="bottom", fontsize=4.0, color="#8A7A4A", zorder=3, **FONT)
# 3-stage Big Blue filter bank (heads near ceiling, sump bowls hanging)
for _fid, _fcx, _media in [("F-01", PWP_FILTER_X1, "5um SED"), ("F-02", PWP_FILTER_X2, "KDF-55"), ("F-03", PWP_FILTER_X3, "CARBON")]:
    _x0, _x1 = sx(_fcx - _bb_r), sx(_fcx + _bb_r)
    ax.add_patch(mpatches.Rectangle((_x0, sz(_bb_bot)), _x1 - _x0, sz(_bb_top) - sz(_bb_bot),
                 facecolor=C_FILT, edgecolor=C_FILT_EC, lw=1.0, zorder=7))
    ax.add_patch(mpatches.Rectangle((_x0, sz(_bb_head)), _x1 - _x0, sz(_bb_top) - sz(_bb_head),
                 facecolor="#8FA6BE", edgecolor=C_FILT_EC, lw=0.7, zorder=8))
    ax.text(sx(_fcx), sz(2000), _fid + "\n" + _media, ha="center", va="center", fontsize=4.0, color="#2A4A6A", zorder=10, **FONT)
# ── tray-drain skid row UNDER the filters: P-04 (pump) -> SV-02 (sample) -> DV-02 (3-way), at the row line ──
_p04x0, _p04x1 = sx(PWP_FILTER_X1 - 50), sx(PWP_FILTER_X1 + 50)
ax.add_patch(mpatches.Rectangle((_p04x0, sz(PWP_SROW_Z0)), _p04x1 - _p04x0, sz(PWP_SROW_Z0 + 180) - sz(PWP_SROW_Z0),
             facecolor="#8FA6BE", edgecolor=C_OUT, lw=0.8, zorder=8))
# P-04 port stubs (1/2"-14 NPSM male, 127mm across the tips = PUMP_YD_SPAN), at the port height = the row line
_p04_tip = PUMP_YD_SPAN / 2
for _a, _b in ((PWP_FILTER_X1 - _p04_tip, PWP_FILTER_X1 - 50), (PWP_FILTER_X1 + 50, PWP_FILTER_X1 + _p04_tip)):
    ax.add_patch(mpatches.Rectangle((sx(_a), sz(PWP_DV02_Z - OD_H / 2)), sx(_b) - sx(_a), sz(PWP_DV02_Z + OD_H / 2) - sz(PWP_DV02_Z - OD_H / 2),
                 facecolor=C_PIPE_FITTING, edgecolor=C_OUT, lw=0.6, zorder=9))
ax.text(sx(PWP_FILTER_X1), sz(PWP_SROW_Z0 - 12), "P-04\nTRAY DRAIN", ha="center", va="top", fontsize=4.0, color="#3A5A7A", zorder=10, **FONT)
ax.add_patch(plt.Circle((sx(PWP_FILTER_X2), sz(PWP_SV02_Z)), 5, facecolor="#C0392B", edgecolor=C_OUT, lw=0.7, zorder=11))
ax.text(sx(PWP_FILTER_X2), sz(PWP_SV02_Z - 48), "SV-02\npH SAMPLE", ha="center", va="top", fontsize=4.0, color="#C0392B", zorder=10, **FONT)
_dvx0, _dvx1 = sx(PWP_FILTER_X3 - 23), sx(PWP_FILTER_X3 + 23)
ax.add_patch(mpatches.Rectangle((_dvx0, sz(PWP_DV02_Z - 23)), _dvx1 - _dvx0, sz(PWP_DV02_Z + 23) - sz(PWP_DV02_Z - 23),
             facecolor=C_VALVE, edgecolor=C_OUT, lw=0.8, zorder=9))
ax.text(sx(PWP_FILTER_X3), sz(PWP_DV02_Z - 48), "DV-02\n3-WAY", ha="center", va="top", fontsize=4.0, color="#8A7A2A", zorder=10, **FONT)
# ── Filter-skid flow drawn as PIPES (draw_pipe_path convention, matching the blue supply) + arrows ──
def _bpipe(xs, zs):
    draw_pipe_path(ax, xs, zs, OD_H, WALL_H, fc=C_BROWN, ec="#5A3A20", bore_fc="white", zorder=6)
# P-04 OUT → SV-02 → DV-02 along the row line
_bpipe([PWP_FILTER_X1 + _p04_tip, PWP_FILTER_X3], [PWP_DV02_Z, PWP_DV02_Z])
ax.annotate("", xy=(sx(PWP_FILTER_X2 + 15), sz(PWP_DV02_Z)), xytext=(sx(PWP_FILTER_X2 + 90), sz(PWP_DV02_Z)),
            arrowprops=dict(arrowstyle="-|>", color=C_BROWN, lw=0.7), zorder=11)
# DV-02 recycle branch → up the panel edge → F-01 IN (matches the 3D DV-02 z+ → edge → F1)
_edge = 2830
_bpipe([PWP_FILTER_X3, PWP_FILTER_X3, _edge, _edge, PWP_FILTER_X1 - _bb_r],
       [PWP_DV02_Z + 22, 1600, 1600, PWP_FILTER_CAP_Z, PWP_FILTER_CAP_Z])
# F-01 → F-02 → F-03 along the caps
for _x0, _x1 in [(PWP_FILTER_X1 + _bb_r, PWP_FILTER_X2 - _bb_r), (PWP_FILTER_X2 + _bb_r, PWP_FILTER_X3 - _bb_r)]:
    _bpipe([_x0, _x1], [PWP_FILTER_CAP_Z, PWP_FILTER_CAP_Z])
# F-03 OUT → SV-01 (raised beside F-03) → drop → DV-01 exit to the corridor
_bpipe([PWP_FILTER_X3 + _bb_r, PWP_SV01_X, PWP_SV01_X], [PWP_FILTER_CAP_Z, PWP_FILTER_CAP_Z, PWP_SV01_Z])
ax.add_patch(plt.Circle((sx(PWP_SV01_X), sz(PWP_SV01_Z)), 5, facecolor="#C0392B", edgecolor=C_OUT, lw=0.7, zorder=11))
ax.text(sx(PWP_SV01_X + 14), sz(PWP_SV01_Z), "SV-01\npH SAMPLE", ha="right", va="center", fontsize=4.0, color="#C0392B", zorder=10, **FONT)
_bpipe([PWP_SV01_X, PWP_SV01_X, 4575], [PWP_SV01_Z, PWP_SV01_Z - 70, PWP_SV01_Z - 70])
ax.annotate("", xy=(sx(4520), sz(PWP_SV01_Z - 70)), xytext=(sx(4440), sz(PWP_SV01_Z - 70)),
            arrowprops=dict(arrowstyle="-|>", color=C_BROWN, lw=0.7), zorder=11)
ax.text(sx(4590), sz(PWP_SV01_Z - 70), "→ DV-01\n(corridor)", ha="right", va="center", fontsize=4.0, color=C_BROWN, zorder=10, **FONT)
# ACC-02 recycle-spray damper — center-bottom cylinder (fed from P-02 in the corridor)
_a2x0, _a2x1 = sx(PWP_ACC2_X - 63), sx(PWP_ACC2_X + 63)
ax.add_patch(mpatches.Rectangle((_a2x0, sz(PWP_ACC2_Z0)), _a2x1 - _a2x0, sz(PWP_ACC2_Z0 + 200) - sz(PWP_ACC2_Z0),
             facecolor=C_ACC, edgecolor=C_FILT_EC, lw=0.9, zorder=8))
_bz = PWP_ACC2_Z0 + ACC_BODY_H / 2 - HOSE_CLAMP_BAND_W / 2      # worm-drive band clamp through the cradle block behind
ax.add_patch(mpatches.Rectangle((_a2x0, sz(_bz)), _a2x1 - _a2x0, sz(_bz + HOSE_CLAMP_BAND_W) - sz(_bz),
             facecolor=C_STEEL, edgecolor=C_FILT_EC, lw=0.5, zorder=9))
ax.text(sx(PWP_ACC2_X), sz(PWP_ACC2_Z0 - 12), "ACC-02\nRECYCLE-SPRAY DAMPER", ha="center", va="top", fontsize=4.0, color="#3A5A7A", zorder=10, **FONT)
# ── sump-pickup suction: tray sump (below) rises through the walkway → up the pinhole wall → P-04's −X IN port ──
_p4in_z = PWP_DV02_Z                              # IN port shares the OUT port height (3D pump_unit)
_riser_z = SUMP_SUCTION_WALL_RUN_Z               # 230 — along-wall run height, above the cantilever wall-plates (single-sourced with the 3D routing)
_rise_x  = PWP_FILTER_X1 - _p04_tip - 40          # 3196.5 — the final climb, 40mm −X of P-04's IN tip (= the 3D riser)
_bpipe([PROC_TRAY_DRAIN_X, PROC_TRAY_DRAIN_X, _rise_x, _rise_x, PWP_FILTER_X1 - _p04_tip],
       [90, _riser_z, _riser_z, _p4in_z, _p4in_z])
ax.annotate("", xy=(sx(PROC_TRAY_DRAIN_X), sz(360)), xytext=(sx(PROC_TRAY_DRAIN_X), sz(250)),
            arrowprops=dict(arrowstyle="-|>", color=C_BROWN, lw=0.7), zorder=11)
ax.text(sx(PH_X + 40), sz(165), "SUMP PICKUP\n(up through walkway → P-04)", ha="right", va="center", fontsize=4.0, color=C_BROWN, zorder=10, **FONT)
# ── ACC-02 IN — fed from P-02 in the corridor (off-panel, +X) ──
_bpipe([4575, PWP_ACC2_X + 63], [PWP_ACC2_Z0 + 120, PWP_ACC2_Z0 + 120])
ax.text(sx(4590), sz(PWP_ACC2_Z0 + 120), "from P-02\n(corridor)", ha="right", va="center", fontsize=4.0, color=C_BROWN, zorder=10, **FONT)
# ── ACC-02 OUT — recycled spray → 3W-BV-05 spray selector → spray bar ──
# The −X run crosses BEHIND the P-04 sump-pickup riser (X=_rise_x): the riser stays unbroken and this
# run breaks flush against its outer wall (plumbing-skill crossing rule — no bridge arcs).
_bv5x, _bv5z = BV05_X, BV05_Z
_zc = PWP_ACC2_Z0 + 60                             # 980 — the ACC-02 OUT run height
_bv5_in_x = _bv5x + 45                             # recycled drop, beside the selector (clear of the sump riser + the mixed riser above)
_bpipe([PWP_ACC2_X - 63, _rise_x + OD_H / 2], [_zc, _zc])
_bpipe([_rise_x - OD_H / 2, _bv5_in_x, _bv5_in_x, _bv5x + 8], [_zc, _zc, _bv5z, _bv5z])   # into the selector's +X recycled port
# 3W-BV-05 selector symbol (fresh Blue ↔ recycled Brown → spray bar)
ax.add_patch(mpatches.Rectangle((sx(_bv5x) - 8, sz(_bv5z) - 8), 16, 16, facecolor=C_VALVE, edgecolor=C_OUT, lw=0.8, zorder=12))
ax.text(sx(_bv5x - 40), sz(_bv5z), "3W-BV-05\n(spray selector)", ha="left", va="center", fontsize=4.0, color=C_BROWN, zorder=10, **FONT)
# Blue supply trunk → UP into the BV-05 selector's fresh port
draw_pipe_path(ax, [_bv5x, _bv5x], [SPRAY_BAR_FEED_Z, _bv5z - 8], OD_H, WALL_H, fc=C_BLUE, ec=C_BLUE_EC, bore_fc="white", zorder=8)

# ═══════════════════════════════════════════════════════════════════════════
# 4a. PLUMBING — Blue supply to spray bar (rev 7: simplified)
# ═══════════════════════════════════════════════════════════════════════════
# The FILTER SKID (P-04·SV-02·DV-02 skid row + F-01/F-02/F-03 + SV-01 + ACC-02) is on THIS wall (drawn
# above); corridor pumps P-01/P-02/P-03/P-05 + ACC-01 are in the IBC corridor. Blue supply trunk + chem tap below.

IBC_PIPE_EXIT_X = ZONE_R_START   # pipes enter IBC stack zone

# Blue supply pipe: IBC zone → TAP_X. The trunk TERMINATES at the chem tap (its leftmost
# consumer), so the trunk→tap-riser corner is a 90° elbow, not a through-tee (matches the
# 3D overview spray_supply(), x_l = TAP_X).
SUPPLY_Z = SPRAY_BAR_FEED_Z  # 30mm — beam center, below walkway grating
draw_pipe_path(ax,
    [IBC_PIPE_EXIT_X, TAP_X],
    [SUPPLY_Z, SUPPLY_Z],
    OD_H, WALL_H, fc=C_BLUE, ec=C_BLUE_EC, bore_fc="white", zorder=8)

# Flow arrow: Blue supply flowing right in drawing (toward cargo door = lower X)
_supply_mid_x = (IBC_PIPE_EXIT_X + TAP_X) / 2
ax.annotate("", xy=(sx(_supply_mid_x - 200), sz(SUPPLY_Z)),
            xytext=(sx(_supply_mid_x + 200), sz(SUPPLY_Z)),
            arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.0), zorder=10)
ax.text(sx(_supply_mid_x + 500), sz(SUPPLY_Z + 5),
        f"BLUE SUPPLY → SPRAY BAR (Z={SUPPLY_Z}, BELOW GRATING)", ha="center", va="top",
        fontsize=4, color=C_BLUE, zorder=10, **FONT)

# ── BV-06 — spray on/off valve, directly above the BV-05 selector on the same riser ─────────────
BV05_R = 25              # valve body radius for symbol

# Riser from the BV-05 selector up to BV-06 — downstream of the selector: Blue OR Brown (striped)
draw_pipe_path(ax,
    [BV05_X, BV05_X],
    [BV05_Z + 8, BV06_Z],
    OD_H, WALL_H, fc=C_BLUE, ec=C_BLUE_EC, bore_fc=C_BLUE, zorder=8)
draw_mixed_pipe(ax, [sx(BV05_X), sx(BV05_X)], [sz(BV05_Z + 8), sz(BV06_Z)], 2.0, base=False, zorder=10)

# BV-06 ball-valve symbol (bowtie inside white circle)
_bvx, _bvz = sx(BV05_X), sz(BV06_Z)
ax.add_patch(plt.Circle((_bvx, _bvz), BV05_R,
             fc="white", ec=C_BLUE_EC, lw=1.5, zorder=12))
_bs = BV05_R * 0.62      # bowtie triangle half-size
ax.add_patch(plt.Polygon([(_bvx - _bs, _bvz - _bs),
                          (_bvx - _bs, _bvz + _bs),
                          (_bvx, _bvz)],
                         fc=C_BLUE, ec=C_BLUE, zorder=13))
ax.add_patch(plt.Polygon([(_bvx + _bs, _bvz - _bs),
                          (_bvx + _bs, _bvz + _bs),
                          (_bvx, _bvz)],
                         fc=C_BLUE, ec=C_BLUE, zorder=13))

leader(ax, sx(BV05_X), sz(BV06_Z + BV05_R + 5),
       sx(BV05_X + 190), sz(BV06_Z + 78),
       "BV-06 — SPRAY ON/OFF",
       fs=4, color=C_BLUE, font=FONT, zorder=15)

# Flex hose stub from BV-06 (drops down to spray bar — off-wall)
ax.annotate("", xy=(sx(BV05_X - 100), sz(BV06_Z - 50)),
            xytext=(sx(BV05_X), sz(BV06_Z - BV05_R)),
            arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=0.8,
                            connectionstyle="arc3,rad=0.3"),
            zorder=10)
ax.text(sx(BV05_X - 175), sz(BV06_Z - 80),
        "FLEX HOSE\nTO SPRAY BAR\n(OFF WALL ·\nBlue or Brown)",
        ha="left", va="top", fontsize=4.0, color=C_BLUE,
        style="italic", zorder=10, **FONT)

# ── Chemistry tap branch (TAP-01 / BV-04) ───────────────────────────────
# The Blue trunk ENDS at TAP_X, so the riser is an ELBOW off the trunk end (not a tee), and it
# rises RIGHT of the chem shelf (TAP_X=1130 < shelf X1180–1780, so clear of it). The spout then
# goosenecks out over the shelf to dispense at TAP_Z. (Matches the 3D overview spray_supply().)
TAP_OD = 25     # 3/4" branch pipe
TAP_WALL = 3
TAP_BRANCH_Z = SHELF_STOW_TOP_Z   # 1375 — riser top, above the stowed shelf
BV04_Z = 1010                     # BV-04 on the riser (matches the 3D BV-04 at Z1010)
SPOUT_DX = 150                    # gooseneck reach over the shelf edge (display-left)

# Riser up at TAP_X (right of the shelf), then the spout goosenecks out over the shelf edge
# and dispenses down at TAP_Z.
draw_pipe_path(ax,
    [TAP_X, TAP_X, TAP_X + SPOUT_DX, TAP_X + SPOUT_DX],
    [SUPPLY_Z, TAP_BRANCH_Z, TAP_BRANCH_Z, TAP_Z],
    TAP_OD, TAP_WALL, fc=C_BLUE, ec=C_BLUE_EC, bore_fc="white", zorder=7)

# BV-04 valve symbol (filled circle with label) on the riser
ax.add_patch(plt.Circle((sx(TAP_X), sz(BV04_Z)), 25,
             fill=True, facecolor="white", edgecolor=C_OUT,
             linewidth=0.8, zorder=9))
ax.text(sx(TAP_X), sz(BV04_Z), "BV\n04",
        ha="center", va="center", fontsize=4, color=C_OUT,
        zorder=10, **FONT)

# Tap spout symbol (at the gooseneck outlet, over the shelf)
leader(ax, sx(TAP_X + SPOUT_DX), sz(TAP_Z),
       sx(TAP_X - 35), sz(TAP_Z - 30),
       "TAP-01", fs=4.5, color=C_DIM, zorder=10)

# ── Pull-cord switches ───────────────────────────────────────────────────
for psx, plabel in [(PS_X_D, "D"), (PS_X_F, "F")]:
    # Switch body (small rectangle at ceiling)
    sw_w, sw_h = 30, 30
    equip_block(psx - sw_w / 2, PS_Z - sw_h / 2, sw_w, sw_h,
                plabel, "#F0E0C0", lw=0.5, zorder=6, alpha=0.7, label_fs=4)
    # Pull cord (dashed line)
    ax.plot([sx(psx), sx(psx)], [sz(PS_Z - sw_h / 2), sz(CORD_HANG_Z)],
            color=C_DIM, lw=0.4, ls=":", zorder=5)

# ── Chem shelf — WALL-HINGED FOLD-DOWN (rev13) ──────────────────────────
C_SHELF_DK = "#8A7A3A"
# deployed board (solid) at work height, hinged on this wall (Yd0)
equip_block(SHELF_X_L, SHELF_H - SHELF_T, SHELF_X_R - SHELF_X_L, SHELF_T,
            "", C_SHELF, alpha=0.85, lw=1.2, zorder=6)
ax.text(sx((SHELF_X_L + SHELF_X_R) / 2), sz(SHELF_H - SHELF_T - 15),
        "CHEM SHELF (fold-down, deployed)", ha="center", va="top",
        fontsize=4, color=C_SHELF_DK, zorder=10, **FONT)
# piano hinge on the wall at the back edge (a tick at each end)
for hx in (SHELF_X_L, SHELF_X_R):
    ax.plot([sx(hx)], [sz(SHELF_H)], marker="o", ms=2.2, color=C_SHELF_DK, zorder=7)
# stowed (folded-up, transport) ghost — vertical against the wall, Z SHELF_H..STOW_TOP
equip_block(SHELF_X_L, SHELF_H, SHELF_X_R - SHELF_X_L, SHELF_STOW_TOP_Z - SHELF_H,
            "", C_SHELF_DK, ls="--", alpha=0.3, lw=1.0, zorder=4)
ax.text(sx((SHELF_X_L + SHELF_X_R) / 2), sz(SHELF_STOW_TOP_Z + 25),
        "(folds up for transport)", ha="center", va="bottom",
        fontsize=4.0, color=C_SHELF_DK, style="italic", zorder=10, **FONT)

# ═══════════════════════════════════════════════════════════════════════════
# 5. DIMENSION LINES — key clearances and positions
# ═══════════════════════════════════════════════════════════════════════════

# Right-side vertical dims (cargo door end = X=0, right in display)
# With inverted axis, lower X = further right in display
rx0 = -45        # first dim line, 45mm right of cargo door wall
rx1 = rx0 - 150  # second, 150mm further right

# Full container height
draw_dim_v(ax, rx0, sz(0), sz(C_HGT),
           f"{fmt_mm(C_HGT)}", fs=5, right=False)

# Walkway deck height
draw_dim_v(ax, rx1, sz(0), sz(WALKWAY_H),
           f"{fmt_mm(WALKWAY_H)}", fs=5, right=False)

# Electrical panel Z range
draw_dim_v(ax, rx1, sz(EP_H_LO), sz(EP_H_HI),
           f"{fmt_mm(EP_H_HI - EP_H_LO)}\nEP Height", fs=5, right=False)

# Left-side vertical dims (IBC end = X=C_LEN, left in display)
# With inverted axis, higher X = further left in display
lx0 = C_LEN + 45

# Pinhole height
draw_dim_v(ax, lx0, sz(0), sz(PH_H),
           f"{fmt_mm(PH_H)}\nContainer floor to Pinhole", fs=5, right=False)

# ── Horizontal dims below floor ─────────────────────────────────────────────
row1_z = -60     # first dim row, 60mm below floor
row2_z = -135    # second dim row

ba_r = BA_X + BA_W

# Duct → EP gap
draw_dim_h(ax, sx(EVAP_DUCT_X), sx(EP_X), row1_z,
           f"{fmt_mm(EP_X - EVAP_DUCT_X)}", fs=4.5, above=False)

# BAT right → Pinhole
draw_dim_h(ax, sx(ba_r), sx(PH_X), row1_z,
           f"{fmt_mm(PH_X - ba_r)}", fs=4.5, above=False)

# Full container length (below all)
draw_dim_h(ax, sx(0), sx(C_LEN), row2_z,
           f"{fmt_mm(C_LEN)}", fs=5, above=False)

# ── EP top → ceiling clearance — DIMENSIONED at rx1, continuing the EP chain
#    (1500→2100→2388). A ≥30mm clearance is a dimension, not a leader callout (skill P7). ──
draw_dim_v(ax, rx1, sz(EP_H_HI), sz(C_HGT),
           f"{fmt_mm(C_HGT - EP_H_HI)}\nEP to Ceiling", fs=5, right=False)

# ═══════════════════════════════════════════════════════════════════════════
# 6. X-POSITION ANNOTATIONS (absolute positions along top)
# ═══════════════════════════════════════════════════════════════════════════
ann_y = C_HGT + 45
items = [                                   # EP and BAT stand 6mm apart: their labels flank the pair (axis inverted)
    (EVAP_DUCT_X, f"DUCT\nX={EVAP_DUCT_X}", "center", 0),
    (EP_X, f"EP\nX={EP_X}", "left", -4),
    (BA_X, f"BAT\nX={BA_X}", "right", 4),
    (PH_X, f"PH\nX={PH_X}", "center", 0),
    (TAP_X, f"TAP\nX={TAP_X}", "center", 0),
]
for ix_mm, ilabel, iha, idx in items:
    ax.plot([sx(ix_mm), sx(ix_mm)], [C_HGT, ann_y],
            color=C_DIM, lw=0.3, ls=":", zorder=1)
    ax.text(sx(ix_mm + idx), ann_y + 15, ilabel, ha=iha, va="bottom",
            fontsize=4, color=C_DIM, zorder=10, **FONT)

# ═══════════════════════════════════════════════════════════════════════════
# 7. INTERFERENCE NOTES
# ═══════════════════════════════════════════════════════════════════════════
notes = [
    "NOTES",
    f"1. Blue supply pipe: ½\" PVC Sch-40 (OD={fmt_mm(PUMP_PIPE_OD)}) at Z={SUPPLY_Z} (below walkway grating),"
    f" from IBC zone to spray bar. BV-05 selector at Z={BV05_Z}, BV-06 on/off above it at Z={BV06_Z} (waist height), {fmt_mm(PH_X - BV05_X)} toward the EP of the pinhole centerline."
    " Chemistry tap branch (¾\") rises to shelf.",
    f"2. Evap cooler is EXTERNAL — its only presence on this wall is the {fmt_dia(EVAP_DUCT_D)}mm duct penetration at X={EVAP_DUCT_X}, Z={EVAP_DUCT_Z}.",
    "3. Pinhole wall carries the FILTER SKID: tray-drain P-04 + SV-02 + DV-02 (skid row under the filters),"
    " the 3-stage Big Blue bank (F-01/F-02/F-03) high under the ceiling, SV-01 (raised beside F-03), and the"
    " recycle-spray damper ACC-02 (center-bottom). Corridor pumps P-01/P-02/P-03/P-05 + ACC-01 + DV-01 are"
    " in the IBC corridor. See panel-layout / pinhole-panel detail.",
    "4. Ext. power panel (dashed) is a penetration box on the EXTERIOR face — no interior conflict.",
    f"5. Chemistry shelf (dashed) is ceiling-hung, projecting Yd0–{fmt_mm(SHELF_DEPTH)} into the near walkway zone.",
    f"6. Cable trunk screwed to the near top side rail's inner face (rail underside Z{TOP_RAIL_Z0}, assumed — measure); every wall/roof clip sits on a CD-welded stud, no hole through the sheet.",
    f"7. Battery bank: 1×100Ah LiFePO4 (2nd-pack slot stacked above), {fmt_mm(BA_D)} deep. Right edge (X={BA_X + BA_W}) clears the pinhole cone"
    f" left boundary (X={round(cone_left(BA_D))} at the pack face, Yd={BA_D}) by {fmt_mm(round(cone_left(BA_D)) - (BA_X + BA_W))}.",
    f"8. EP gear mounted high (Z={EP_H_LO}–{EP_H_HI}) to clear the {fmt_mm(WALKWAY_NEAR_WIDE_W)} widened walkway below.",
    f"9. Processing tray sump at the center pickup (X={PROC_TRAY_DRAIN_X}), floor sloped to the center drain.",
]
draw_notes(ax, notes, C_LEN - 70, -210, spacing=45,
           fs=7, width=3640, color=C_DIM, title_color=C_DIM, font=FONT)

# ═══════════════════════════════════════════════════════════════════════════
# 8. PLAN VIEW — NEAR WALKWAY ACCESS ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════
# Shows component footprints in X vs Yd (depth from pinhole wall).
# Yd scale is exaggerated 1.5x vs X for depth visibility.
# The component with the largest egress into the walkway at any X position
# is drawn solid; others at the same X position are ghosted.

EP_DEPTH_YD     = 160    # electrical panel box depth (mm)
BA_DEPTH_YD     = BA_D

def plan_sy(yd_mm):
    """Convert Yd (mm from wall) to plan view y coordinate (1.5× exag., wall at the top)."""
    return PLAN_WALL_Y - yd_mm * YD_EXAG

def plan_block(xl, xr, yd_near, yd_far, label, fc, *,
               ec=C_OUT, lw=1.0, ls="-", alpha=0.75,
               label_fs=4.5, label_color=C_OUT, zorder=5, label_at=None):
    """Draw a component footprint rectangle on the plan view (ax2). `label_at` = (X, Yd) of the label
    when the footprint's center is covered by another block."""
    y_draw = plan_sy(yd_far)
    h_draw = plan_sy(yd_near) - plan_sy(yd_far)
    ax2.add_patch(mpatches.FancyBboxPatch(
        (xl, y_draw), xr - xl, h_draw,
        boxstyle="square,pad=0", fc=fc, ec=ec,
        lw=lw, ls=ls, alpha=alpha, zorder=zorder))
    if label:
        lx, lyd = label_at or ((xl + xr) / 2, (yd_near + yd_far) / 2)
        cx, cy = sx(lx), plan_sy(lyd)
        ax2.text(cx, cy, label, ha="center", va="center",
                fontsize=label_fs, color=label_color,
                zorder=zorder + 1, **FONT)

# ── Container wall line (Yd=0) ──────────────────────────────────────────────
ax2.plot([0, C_LEN], [plan_sy(0), plan_sy(0)],
        color=C_OUT, lw=2.5, zorder=2)
ax2.text(C_LEN / 2, plan_sy(0) + 36,
        "PINHOLE WALL (Yd = 0)", ha="center", va="bottom",
        fontsize=5, color=C_OUT, fontweight="bold", zorder=10, **FONT)

# ── Walkway grating zone (X=580-4629, Yd=0-300mm) ──────────────────────────
ax2.add_patch(mpatches.FancyBboxPatch(
    (WK_X_L, plan_sy(WALKWAY_W)), WK_X_R - WK_X_L, plan_sy(0) - plan_sy(WALKWAY_W),
    boxstyle="square,pad=0", fc="#F0F0F0", ec="none", alpha=0.5, zorder=1))
for hx in range(int(WK_X_L), int(WK_X_R), 200):
    ax2.plot([hx, hx + 100],
            [plan_sy(0), plan_sy(WALKWAY_W)],
            color="#D8D8D8", lw=0.2, zorder=1)
ax2.text(500, plan_sy(WALKWAY_W / 2),
        f"NEAR WALKWAY\n({fmt_mm(WALKWAY_W)})", ha="center", va="center",
        fontsize=5, color="#BBBBBB", style="italic", zorder=2, **FONT)

# ── Walkway outer edge (Yd=300mm) ──────────────────────────────────────────
ax2.plot([0, C_LEN], [plan_sy(WALKWAY_W), plan_sy(WALKWAY_W)],
        color=C_OUT, lw=1.0, ls="--", zorder=2)
ax2.text(50, plan_sy(WALKWAY_W) - 18,
        f"WALKWAY OUTER EDGE (Yd = {WALKWAY_W})", ha="right", va="top",
        fontsize=4.5, color=C_DIM, zorder=10, **FONT)

# ── Component footprints ────────────────────────────────────────────────────
# Last field: label X, name Yd, Z-range Yd. The battery overlaps the EP's low-X end, so the EP labels center
# on its uncovered part, the battery name sits in its strip below the EP and its Z range just past its far edge.
_EP_LBL_X = (BA_X + BA_W + EP_X + EP_W) / 2
plan_comps = [
    ("ELECTRICAL\nPANEL", EP_X, EP_X + EP_W,
     0, EP_DEPTH_YD, C_ELEC, f"Z = {EP_H_LO}–{EP_H_HI}", (_EP_LBL_X, EP_DEPTH_YD * 0.55, EP_DEPTH_YD * 0.2)),
    ("BATTERY\nBANK", BA_X, BA_X + BA_W,
     0, BA_DEPTH_YD, C_BATT, f"Z = {BA_H_LO}–{BA_STACK_TOP}", (BA_X + BA_W / 2, (EP_DEPTH_YD + BA_DEPTH_YD) / 2, BA_DEPTH_YD * 1.2)),
    ("CHEMISTRY\nSHELF", SHELF_X_L, SHELF_X_R,
     SHELF_YD_NEAR, SHELF_YD_NEAR + SHELF_DEPTH, C_SHELF, f"Z = {SHELF_H}",
     ((SHELF_X_L + SHELF_X_R) / 2, SHELF_YD_NEAR + SHELF_DEPTH / 2, SHELF_YD_NEAR + SHELF_DEPTH * 0.2)),
]

# Determine max-egress status: solid if no other component fully covers
# this component's X range with deeper Yd; ghosted otherwise.
comp_solid = []
for i, (_, xl, xr, yn, yf, _, _, _) in enumerate(plan_comps):
    dominated = False
    for j, (_, oxl, oxr, oyn, oyf, _, _, _) in enumerate(plan_comps):
        if i == j:
            continue
        if oxl <= xl and oxr >= xr and oyn <= yn and oyf > yf:
            dominated = True
            break
    comp_solid.append(not dominated)

# Draw ghosted components first, then solid on top
for solid_pass in (False, True):
    for k, (name, xl, xr, yn, yf, color, zr, (lbl_x, lbl_yd, _)) in enumerate(plan_comps):
        is_solid = comp_solid[k]
        if is_solid != solid_pass:
            continue
        alpha = 0.75 if is_solid else 0.25
        lw_c = 1.0 if is_solid else 0.5
        ls_c = "-" if is_solid else "--"
        zo = 5 if is_solid else 3
        lbl_fs = 4.5 if is_solid else 3.5
        lbl_col = C_OUT if is_solid else "#999"
        plan_block(xl, xr, yn, yf, name, color,
                   lw=lw_c, ls=ls_c, alpha=alpha, zorder=zo,
                   label_fs=lbl_fs, label_color=lbl_col, label_at=(lbl_x, lbl_yd))

# Z range annotations inside solid components (wall-side portion)
for k, (name, xl, xr, yn, yf, color, zr, (lbl_x, _, z_yd)) in enumerate(plan_comps):
    if not comp_solid[k]:
        continue
    ax2.text(sx(lbl_x), plan_sy(z_yd), zr, ha="center", va="center",
            fontsize=4, color="#666", zorder=6, **FONT)

# ── Processing tray near rim (context) ──────────────────────────────────────
ax2.plot([PROC_TRAY_X_L, PROC_TRAY_X_R],
        [plan_sy(PROC_TRAY_YD_NEAR), plan_sy(PROC_TRAY_YD_NEAR)],
        color=C_TRAY_EC, lw=0.8, ls=":", zorder=4)
ax2.text(PROC_TRAY_X_R - 150, plan_sy(PROC_TRAY_YD_NEAR) - 12,
        f"PROC TRAY NEAR RIM (Yd = {PROC_TRAY_YD_NEAR})", ha="right", va="top",
        fontsize=4.0, color=C_TRAY_EC, zorder=10, **FONT)

# ── Widened walkway section (EP/BAT zone, 500mm) ───────────────────────────
ax2.add_patch(mpatches.FancyBboxPatch(
    (WALKWAY_NEAR_WIDE_X_L, plan_sy(WALKWAY_NEAR_WIDE_W)),
    WALKWAY_NEAR_WIDE_X_R - WALKWAY_NEAR_WIDE_X_L,
    plan_sy(WALKWAY_W) - plan_sy(WALKWAY_NEAR_WIDE_W),
    boxstyle="square,pad=0", fc="#E8FFE8", ec="#66AA66",
    lw=1.0, ls="--", alpha=0.4, zorder=2))
ax2.text((WALKWAY_NEAR_WIDE_X_L + WALKWAY_NEAR_WIDE_X_R) / 2,
        plan_sy((WALKWAY_W + WALKWAY_NEAR_WIDE_W) / 2),
        f"WIDENED TO {fmt_mm(WALKWAY_NEAR_WIDE_W)}", ha="center", va="center",
        fontsize=4, color="#448844", fontweight="bold", zorder=10, **FONT)

# ── Evap cooler transport stowage ghost (plan view) ───────────────────────
plan_block(EVAP_STOW_X, EVAP_STOW_X + EVAP_W, 0, EVAP_D,
           "EVAP COOLER (TRANSPORT ONLY)", C_EVAP,
           ls="--", alpha=0.25, lw=1.0, zorder=3,
           label_fs=4, label_color="#666666",
           label_at=((EVAP_STOW_X + SHELF_X_R) / 2, (SHELF_YD_NEAR + SHELF_DEPTH + EVAP_D) / 2))

# ── Depth dimension lines ───────────────────────────────────────────────────
# Stacked in the clear walkway band beyond the EP's high-X edge, each traced to its block's far corner.
PLAN_DIM_GAP = 70
_dim_items = [
    (EP_X + EP_W + PLAN_DIM_GAP, EP_X + EP_W, EP_DEPTH_YD, f"{fmt_mm(EP_DEPTH_YD)}", "#9A7400"),
    (EP_X + EP_W + 2 * PLAN_DIM_GAP, BA_X + BA_W, BA_DEPTH_YD, f"{fmt_mm(BA_DEPTH_YD)}", C_BATT),
]
for _dx_mm, _x_feat, _yd_max, _dlabel, _dcolor in _dim_items:
    ax2.plot([sx(_x_feat), sx(_dx_mm)], [plan_sy(_yd_max), plan_sy(_yd_max)],
             color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_dim_v(ax2, _dx_mm, plan_sy(0), plan_sy(_yd_max),
               _dlabel, fs=4.5, color=_dcolor,
               right=False, font=FONT, lbl_bg=True)

# ── Yd scale marks (right side = low X with inverted axis) ─────────────────
_yd_scale_x = -60
for _yd_val in range(0, 601, 100):
    _y = plan_sy(_yd_val)
    ax2.plot([_yd_scale_x - 12, _yd_scale_x + 12], [_y, _y],
            color=C_DIM, lw=0.4, zorder=10)
    ax2.text(_yd_scale_x - 24, _y, f"{_yd_val}",
            ha="left", va="center", fontsize=4.0, color=C_DIM,
            zorder=10, **FONT)
ax2.text(_yd_scale_x - 24, plan_sy(600) - 40,
        "Yd (mm)\n↓ INTO CONTAINER", ha="left", va="top",
        fontsize=4, color=C_DIM, fontweight="bold", zorder=10, **FONT)

# ── Section title ───────────────────────────────────────────────────────────
_plan_title_y = 1125
ax2.text(C_LEN / 2, _plan_title_y,
        "PLAN VIEW — NEAR WALKWAY ACCESS ANALYSIS",
        ha="center", va="bottom", fontsize=9, color=C_OUT,
        fontweight="bold", zorder=10, **FONT)
ax2.text(C_LEN / 2, _plan_title_y - 36,
        "VIEW: LOOKING DOWN · Yd SCALE 1.5× EXAGGERATED"
        " · MAX-EGRESS SOLID, OTHERS GHOSTED",
        ha="center", va="top", fontsize=4.5, color=C_DIM,
        zorder=10, **FONT)

# ═══════════════════════════════════════════════════════════════════════════
# 9. TITLE BLOCK
# ═══════════════════════════════════════════════════════════════════════════
title_block(ax2, "SHEET 1 OF 1",
            drawing_title="PINHOLE WALL — COMBINED ELEVATION + PLAN VIEW",
            subtitle="ALL SYSTEMS · INTERFERENCE CHECK · WALKWAY ACCESS",
            scale_note="ELEV ~1:20 · PLAN Yd 1.5× EXAG."
                       " · ALL DIMS IN mm",
            doc_id="TBS-001 · Pinhole Wall",
            height=0.045 * FIG_H_ELEV / FIG_H_PLAN)

# ── Save ────────────────────────────────────────────────────────────────────
os.makedirs(DIAGRAMS_DIR, exist_ok=True)
out = os.path.join(DIAGRAMS_DIR, "pinhole-wall-elevation.png")
fig.savefig(out, dpi=DIAGRAM_DPI, facecolor="white", edgecolor="none")
plt.close(fig)
print(f"Pinhole wall elevation → {out}")
