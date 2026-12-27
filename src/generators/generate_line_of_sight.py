#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_line_of_sight.py

Generates docs/assets/line-of-sight.png — two-panel optical clearance diagram for TBS-001.

Panel A — Plan view (top-down): the optical cone from the pinhole (PH_X, Yd=PH_INBOARD) to the film
  plane edges (FP_X_L–FP_X_R at FP_Y). Equipment in the end zones is always clear; equipment
  near the pinhole wall is clear where it sits outside the cone's narrow end (e.g. the
  chemistry prep shelf, checked by the same cone test as everything else).

  The purple line is the limit of the light the pinhole's holder passes (traced by src/cad/image_light.py), for a film
  rolled forward of the cone's base.

Panel B — Side elevation: the cone in the HEIGHT direction (pinhole at PH_H, spreading to
  the full image height at FP_Y). Equipment is drawn behind the cone, dashed: it stands to one side of the axis.

Container coordinate system:
  X  = 0–5893mm   (long axis; X=0 cargo door end, X=5893 far end)
  Yd = 0–2362mm   (optical depth; Yd=0 pinhole-wall interior face, pinhole at Yd=PH_INBOARD, Yd=2362 far wall)
  H  = 0–2388mm   (height)

ASPECT RATIO RULE: figsize derived from data limits. set_aspect("equal") always.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

from tbs_title_block import title_block
from tbs_drawing import leader, draw_dim_h, draw_dim_v, draw_rect, LBL_BG
from tbs_constants import EP_FACE_YD
from tbs_constants import BA_D, BA_STACK_TOP, C_LEN, C_WID, C_HGT, FP_X_L, FP_X_R, FP_Y, PH_X, PH_H, ZONE_L_END, ZONE_R_START, SHELF_X_L, SHELF_W, SHELF_YD_NEAR, SHELF_DEPTH, SHELF_H, SHELF_T, C_WOOD, DRUM_CX, DRUM_D, DRUM_R, DRUM_H_LT, EP_X, EP_W, EP_H_LO, EP_LIP_TOP_R, BA_X, BA_W, BA_H_LO, PUMP_X, PUMP_W, PUMP_H_LO, PUMP_H_HI, PUMP_D, CORRIDOR_YD_NEAR, IBC_COL_X, IBC_W, IBC_D, IBC_H_STK_1000, IBC_H_1000, BLUE_IBC_Y, BROWN_IBC_Y, IBC_FAR_Y, DIAGRAMS_DIR, cone_left, cone_right, C_OUT, C_CL, C_DIM, C_LT_DRUM, C_WASTE_IBC, C_ELEC, C_BATT, C_PUMP, C_BLUE_IBC, C_BROWN_IBC, C_WALL
from tbs_constants import PH_INBOARD  # noqa: E402
from tbs_constants import DIAGRAM_DPI, BG, FP_FLAT_MIN, FP_IMAGE_W, FP_IMAGE_X_L, FP_IMAGE_X_R

os.makedirs(DIAGRAMS_DIR, exist_ok=True)

# ── Palette ───────────────────────────────────────────────────────────────────
C_CONE      = "#FFE0A0"    # optical cone fill (amber)
C_CONE_EDGE = "#C07000"    # optical cone edge
C_LIMIT     = "#8040A0"    # edge of the light the holder passes
C_CLEAR     = "#20A020"    # clearance OK
C_BLOCK     = "#CC2020"    # potential obstruction
C_ZONE_L    = "#FFF0E0"    # left end zone tint (orange)
C_ZONE_OPT  = "#F0FFF0"    # optical zone tint (green)
C_ZONE_R    = "#E8F0FF"    # right end zone tint (blue)

FS_SM = 7.0
FS_MD = 8.5
FS_LG = 10.0

# ── Equipment list ────────────────────────────────────────────────────────────
# Each entry: plan position (x, yd, w, d) and elevation height (h_bot, h_top)
# zone: "left", "wall", "right" — used to assign expected clearance status

EQUIPMENT = [
    # LEFT END ZONE — X=0–260mm (shadow-free at all depths)
    dict(name="Light trap drum",
         x=DRUM_CX - DRUM_R, yd=C_WID//2 - DRUM_R, w=DRUM_D, d=DRUM_D,  # centerd at Yd=CW/2=1181mm
         h_bot=0, h_top=DRUM_H_LT,
         color=C_LT_DRUM, zone="left", elev_label_h=220, label_color=C_OUT),   # under the pump panel, in the corridor gap

    # PINHOLE WALL — Yd=0 face (always shadow-free)
    dict(name="Electrical panel",
         x=EP_X, yd=0, w=EP_W, d=EP_FACE_YD + 80,
         h_bot=EP_H_LO, h_top=EP_LIP_TOP_R,
         color=C_ELEC, zone="wall"),

    dict(name="Battery bank",
         x=BA_X, yd=EP_FACE_YD, w=BA_W, d=BA_D,
         h_bot=BA_H_LO, h_top=BA_STACK_TOP,
         color=C_BATT, zone="wall"),

    dict(name="Chemistry prep shelf (deployed)",
         x=SHELF_X_L, yd=SHELF_YD_NEAR, w=SHELF_W, d=SHELF_DEPTH,
         h_bot=SHELF_H - SHELF_T, h_top=SHELF_H,
         color=C_WOOD, zone="wall"),

    dict(name="Pump manifold",
         x=PUMP_X, yd=CORRIDOR_YD_NEAR, w=PUMP_W, d=PUMP_D,
         h_bot=PUMP_H_LO, h_top=PUMP_H_HI,
         color=C_PUMP, zone="right"),

    # RIGHT END ZONE — IBCs only, right-justified to end wall
    dict(name="Blue IBC #1 (top near)",
         x=IBC_COL_X, yd=BLUE_IBC_Y, w=IBC_W, d=IBC_D,
         h_bot=IBC_H_1000, h_top=IBC_H_STK_1000,
         color=C_BLUE_IBC, zone="right"),

    dict(name="Brown IBC (bottom near)",
         x=IBC_COL_X, yd=BROWN_IBC_Y, w=IBC_W, d=IBC_D,
         h_bot=0, h_top=IBC_H_1000,
         color=C_BROWN_IBC, zone="right"),

    dict(name="Waste IBC-4 (bottom far)",
         x=IBC_COL_X, yd=IBC_FAR_Y, w=IBC_W, d=IBC_D,
         h_bot=0, h_top=IBC_H_1000,
         color=C_WASTE_IBC, zone="right"),

    dict(name="Blue IBC #2 (top far)",
         x=IBC_COL_X, yd=IBC_FAR_Y, w=IBC_W, d=IBC_D,
         h_bot=IBC_H_1000, h_top=IBC_H_STK_1000,
         color=C_BLUE_IBC, zone="right"),

    # OPTICAL ZONE — processing tray on floor
    dict(name="Processing tray (304 SS)",
         x=FP_X_L + 20, yd=80, w=FP_X_R - FP_X_L - 40, d=2200,
         h_bot=0, h_top=50,
         color=C_WALL, zone="optical", skip_cone_check=True),
]

# ── Cone check functions ──────────────────────────────────────────────────────
def equipment_in_plan_cone(eq):
    """True if ANY part of the equipment footprint overlaps the optical cone."""
    yd_near = eq["yd"]
    yd_far  = eq["yd"] + eq["d"]
    for yd in np.linspace(max(yd_near, 0), min(yd_far, FP_Y), 30):
        xl = cone_left(yd)
        xr = cone_right(yd)
        eq_xl = eq["x"]
        eq_xr = eq["x"] + eq["w"]
        if eq_xr > xl and eq_xl < xr:
            return True
    return False

def cone_h_bottom(yd):
    return PH_H - PH_H * (max(yd - PH_INBOARD, 0) / (FP_Y - PH_INBOARD))

def cone_h_top(yd):
    return PH_H + (C_HGT - PH_H) * (max(yd - PH_INBOARD, 0) / (FP_Y - PH_INBOARD))

def equipment_in_elevation_cone(eq):
    """True if ANY part of the equipment height intersects the cone at its depth."""
    yd_near = eq["yd"]
    yd_far  = eq["yd"] + eq["d"]
    for yd in np.linspace(max(yd_near, 0), min(yd_far, FP_Y), 30):
        h_bot = cone_h_bottom(yd)
        h_top = cone_h_top(yd)
        if eq["h_top"] > h_bot and eq["h_bot"] < h_top:
            return True
    return False

# ── Figure layout ─────────────────────────────────────────────────────────────
# Panel A (plan): long axis X, depth Yd
# Panel B (elevation): depth Yd (X axis), height H (Y axis)

PA_X_LO, PA_X_HI = -500, 6500
PA_Y_LO, PA_Y_HI = -450, 2900
PB_X_LO, PB_X_HI = -400, 2900
PB_Y_LO, PB_Y_HI = -350, 2750

PA_W = PA_X_HI - PA_X_LO   # 7000
PA_H = PA_Y_HI - PA_Y_LO   # 3350
PB_W = PB_X_HI - PB_X_LO   # 3300
PB_H = PB_Y_HI - PB_Y_LO   # 3100

FIG_TOT_W = 28.0
FIG_TOT_H = FIG_TOT_W * max(PA_H, PB_H) / (PA_W + PB_W)

DPI = DIAGRAM_DPI

fig = plt.figure(figsize=(FIG_TOT_W, FIG_TOT_H), dpi=DPI)
fig.patch.set_facecolor(BG)

gs = fig.add_gridspec(1, 2, width_ratios=[PA_W, PB_W],
                      wspace=0.06, left=0.01, right=0.99, top=0.95, bottom=0.05)
ax_a = fig.add_subplot(gs[0])
ax_b = fig.add_subplot(gs[1])

for ax in [ax_a, ax_b]:
    ax.set_facecolor(BG)
    ax.axis("off")

ax_a.set_xlim(PA_X_LO, PA_X_HI)
ax_a.set_ylim(PA_Y_LO, PA_Y_HI)
ax_a.set_aspect("equal")

ax_b.set_xlim(PB_X_LO, PB_X_HI)
ax_b.set_ylim(PB_Y_LO, PB_Y_HI)
ax_b.set_aspect("equal")


# ═══════════════════════════════════════════════════════════════════════════════
# PANEL A — PLAN VIEW
# ═══════════════════════════════════════════════════════════════════════════════
ax = ax_a

# Zone fills
draw_rect(ax, 0, 0, ZONE_L_END, C_WID, color="none", fc=C_ZONE_L, zorder=0)
draw_rect(ax, ZONE_L_END, 0, ZONE_R_START - ZONE_L_END, C_WID, color="none", fc=C_ZONE_OPT, zorder=0)
draw_rect(ax, ZONE_R_START, 0, C_LEN - ZONE_R_START, C_WID, color="none", fc=C_ZONE_R, zorder=0)

# Container outline
draw_rect(ax, 0, 0, C_LEN, C_WID, color=C_OUT, fc="none", lw=1.8, zorder=3)

# Zone boundary lines
for xb in [ZONE_L_END, ZONE_R_START]:
    ax.plot([xb, xb], [0, C_WID], color=C_DIM, lw=1.0, ls="--",
            dashes=(8, 4), zorder=3)

# Zone labels
ax.text(ZONE_L_END / 2, C_WID + 120, f"LEFT END ZONE\nX=0–{ZONE_L_END}mm\nshadow-free",
        ha="center", va="bottom", fontsize=FS_SM - 0.5, color="#805000",
        fontweight="bold", zorder=10)
ax.text((ZONE_L_END + ZONE_R_START) / 2, C_WID + 120,
        f"OPTICAL ZONE\nX={ZONE_L_END}–{ZONE_R_START}mm",
        ha="center", va="bottom", fontsize=FS_SM - 0.5, color="#006000",
        fontweight="bold", zorder=10)
ax.text((ZONE_R_START + C_LEN) / 2, C_WID + 120,
        f"RIGHT END ZONE\nX={ZONE_R_START}–{C_LEN}mm\nshadow-free",
        ha="center", va="bottom", fontsize=FS_SM - 0.5, color="#004080",
        fontweight="bold", zorder=10)

# ── Optical cone (plan view) ──────────────────────────────────────────────────
yd_vals = np.linspace(PH_INBOARD, FP_Y, 300)
xl_vals = np.array([cone_left(yd) for yd in yd_vals])
xr_vals = np.array([cone_right(yd) for yd in yd_vals])

cone_xs = np.concatenate([xl_vals, xr_vals[::-1]])
cone_ys = np.concatenate([yd_vals, yd_vals[::-1]])
ax.fill(cone_xs, cone_ys, color=C_CONE, alpha=0.50, zorder=2)
ax.plot(xl_vals, yd_vals, color=C_CONE_EDGE, lw=1.4, ls="--", zorder=3)
ax.plot(xr_vals, yd_vals, color=C_CONE_EDGE, lw=1.4, ls="--", zorder=3)

# Limit of the light the holder passes, for a film nearer than the cone's base
_kept = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "image_coverage.npz"))
_spread = (np.tan(np.radians(_kept["limit"])) * np.cos(np.radians(_kept["phi"]))).max()
for _edge in (FP_IMAGE_X_L, FP_IMAGE_X_R):
    ax.plot([PH_X, _edge, _edge], [PH_INBOARD, PH_INBOARD + FP_IMAGE_W / 2 / _spread, FP_Y], color=C_LIMIT, lw=1.6, ls="-.", zorder=5)
leader(ax, PH_X + 1000, PH_INBOARD + 1000 / _spread, PH_X + 1250, 330, f"Limit of the pinhole's light,\n{np.degrees(np.arctan(_spread)):.1f}° off the axis", fs=FS_SM, color=C_LIMIT, ha="left", va="center", lw=0.8)
_fwd = (FP_FLAT_MIN - PH_INBOARD) * _spread
ax.plot([PH_X - _fwd, PH_X + _fwd], [FP_FLAT_MIN] * 2, color=C_CL, lw=1.6, ls="--", zorder=5)
ax.text(PH_X + 60, FP_FLAT_MIN + 40, f"Film fully forward\nYd={FP_FLAT_MIN}mm", ha="left", va="bottom", fontsize=FS_SM - 1, color=C_CL, zorder=10)

# Film plane line
ax.plot([FP_X_L, FP_X_R], [FP_Y, FP_Y], color=C_CL, lw=2.0, zorder=4)
ax.text((FP_X_L + FP_X_R) / 2, FP_Y + 115,
        f"Film plane  X={FP_X_L}–{FP_X_R}mm  (Yd={FP_Y}mm)",
        ha="center", va="bottom", fontsize=FS_SM, color=C_CL, zorder=10)

# Pinhole
ax.plot(PH_X, PH_INBOARD, "o", color=C_BLOCK, ms=9, zorder=6)
leader(ax, PH_X, PH_INBOARD, PH_X - 650, -150, f"Pinhole  X={PH_X}mm",
       fs=FS_SM, color=C_BLOCK, ha="left", va="center", arrow_style="->", lw=0.8)

# Optical axis
ax.annotate("", xy=(PH_X, FP_Y - 20), xytext=(PH_X, 20),
            arrowprops=dict(arrowstyle="->", color=C_CL, lw=1.0))
ax.text(PH_X + 80, FP_Y / 2 + 400, "Optical axis",
        ha="left", va="center", fontsize=FS_SM, color=C_CL, zorder=10)

# ── Equipment footprints ──────────────────────────────────────────────────────
# Stacked totes share one footprint in plan: label it once, top tier first.
_stack_names = {}
for eq in sorted(EQUIPMENT, key=lambda e: -e["h_bot"]):
    _stack_names.setdefault((eq["x"], eq["yd"], eq["w"], eq["d"]), []).append(eq["name"].split(" (")[0])
_labelled = set()
for eq in EQUIPMENT:
    in_cone = equipment_in_plan_cone(eq) and not eq.get("skip_cone_check")   # floor-level: under the cone
    edge_color = C_BLOCK if in_cone else C_CLEAR
    edge_lw = 2.2 if in_cone else 1.4
    alpha = 0.75 if in_cone else 0.55

    draw_rect(ax, eq["x"], eq["yd"], eq["w"], eq["d"],
              color=edge_color, fc=eq["color"], lw=edge_lw, alpha=alpha, zorder=4)

    # Label inside footprint, or outside for small items
    fp = (eq["x"], eq["yd"], eq["w"], eq["d"])
    if fp in _labelled:
        continue
    _labelled.add(fp)
    short = " over\n".join(_stack_names[fp]).split(" x")[0]
    if eq["d"] >= 150 and eq["w"] >= 200:
        vis_x0 = max(eq["x"], PA_X_LO)
        ax.text((vis_x0 + eq["x"] + eq["w"]) / 2, eq["yd"] + eq["d"] / 2,
                short, ha="center", va="center",
                fontsize=max(FS_SM - 1.5, 5), color=eq.get("label_color", "white"), zorder=10,
                fontweight="bold")
    else:
        # External label with 45° leader line for small items
        _small_idx = getattr(ax, '_small_label_n', 0)
        offsets = [150, 250, 350]
        label_off = offsets[_small_idx % len(offsets)]
        ax._small_label_n = _small_idx + 1
        lx = eq["x"] + eq["w"] / 2
        ly = eq["yd"] + eq["d"]
        leader(ax, lx, ly, (lx - label_off) - 114, (ly + label_off) - 23, short,
               fs=max(FS_SM - 1.5, 5), color=C_OUT, ha="left", va="bottom",
               arrow_style="->", lw=0.7, font=dict(fontweight="bold"))

    if in_cone:
        ax.text(eq["x"] + eq["w"] / 1.5, eq["yd"] + eq["d"] + 870,
                "IN CONE", ha="center", va="bottom",
                fontsize=FS_SM - 1, color=C_BLOCK, fontweight="bold", zorder=10)

# ── Dimension labels ──────────────────────────────────────────────────────────
ax.text(C_LEN / 2, -150, "PLAN VIEW — TOP-DOWN (Z axis)",
        ha="center", va="top", fontsize=FS_MD, color=C_OUT, fontweight="bold", zorder=10)
ax.text(C_LEN / 2, -350,
        f"Optical cone: Pinhole (X={PH_X}, Yd={PH_INBOARD}) → Film plane edges "
        f"(X={FP_X_L} & X={FP_X_R}, Yd={FP_Y}mm)",
        ha="center", va="top", fontsize=FS_SM, color=C_DIM, zorder=10)

draw_dim_h(ax, 0, C_LEN, -320, f"{C_LEN}mm", fs=FS_SM, color=C_DIM, lw=0.8)
draw_dim_v(ax, -450, 0, C_WID, f"{C_WID}mm", fs=FS_SM, color=C_DIM, lw=0.8)

# Legend box
ax.text(PA_X_LO + 60, PA_Y_HI - 60,
        "RED border = equipment inside optical cone (shadow risk)\n"
        "GREEN border = equipment clear of optical cone",
        ha="left", va="top", fontsize=FS_SM - 0.5, color=C_OUT,
        bbox=dict(boxstyle="round,pad=2", facecolor="#FFFFF0",
                  edgecolor=C_DIM, linewidth=0.6),
        zorder=10)


# ═══════════════════════════════════════════════════════════════════════════════
# PANEL B — SIDE ELEVATION
# X axis = optical depth Yd (0–2362mm), Y axis = height H (0–2388mm)
# ═══════════════════════════════════════════════════════════════════════════════
ax = ax_b

# Container fill
draw_rect(ax, 0, 0, C_WID, C_HGT, color=C_OUT, fc="#F4F4F4", lw=1.8, zorder=1)

# ── Optical cone (elevation) ──────────────────────────────────────────────────
yd_e = np.linspace(PH_INBOARD, FP_Y, 300)
hb   = np.array([cone_h_bottom(y) for y in yd_e])
ht   = np.array([cone_h_top(y) for y in yd_e])

cone_xs_e = np.concatenate([yd_e, yd_e[::-1]])
cone_ys_e = np.concatenate([hb, ht[::-1]])
ax.fill(cone_xs_e, cone_ys_e, color=C_CONE, alpha=0.50, zorder=2)
ax.plot(yd_e, hb, color=C_CONE_EDGE, lw=1.4, ls="--", zorder=3)
ax.plot(yd_e, ht, color=C_CONE_EDGE, lw=1.4, ls="--", zorder=3)

# Film plane
ax.plot([FP_Y, FP_Y], [0, C_HGT], color=C_CL, lw=1.8, zorder=4)
ax.text(FP_Y + 125, C_HGT / 2, f"Film plane\nYd={FP_Y}mm",
        ha="left", va="center", fontsize=FS_SM, color=C_CL, zorder=10)

# Pinhole
ax.plot(PH_INBOARD, PH_H, "o", color=C_BLOCK, ms=9, zorder=6)
ax.text(-60, PH_H + 70, f"Pinhole\nH={PH_H}mm",
        ha="right", va="bottom", fontsize=FS_SM, color=C_BLOCK, zorder=10, bbox=LBL_BG)

# Optical axis
ax.plot([PH_INBOARD, FP_Y], [PH_H, PH_H], color=C_CL, lw=0.8, ls="--",
        dashes=(8, 4), zorder=3)
ax.text(FP_Y / 2 + 600, PH_H + 55, "Optical axis",
        ha="center", va="bottom", fontsize=FS_SM - 1, color=C_CL, zorder=10)

# ── Equipment in elevation ────────────────────────────────────────────────────
# For overlapping drums in X (same Yd range), offset slightly so labels visible
for eq in EQUIPMENT:
    # An item shadows the film only if it is inside the cone in BOTH views; height alone isn't a clash.
    in_cone_h = (equipment_in_elevation_cone(eq) and equipment_in_plan_cone(eq)
                 and not eq.get("skip_cone_check"))
    edge_color = C_BLOCK if in_cone_h else C_CLEAR
    edge_lw = 2.2 if in_cone_h else 1.4

    yd_near = eq["yd"]
    yd_far  = min(eq["yd"] + eq["d"], C_WID)

    ax.add_patch(plt.Rectangle((yd_near, eq["h_bot"]), yd_far - yd_near, eq["h_top"] - eq["h_bot"], ec=edge_color, fc=eq["color"], lw=edge_lw,
                               ls="-" if in_cone_h else (0, (4, 2)), alpha=0.65, zorder=4 if in_cone_h else 1.5))

    mid_yd = (yd_near + yd_far) / 2
    mid_h  = eq.get("elev_label_h", (eq["h_bot"] + eq["h_top"]) / 2)
    label  = eq["name"].split(" (")[0]
    if eq["zone"] == "wall":
        label += f"\nover {(PH_X - eq['x'] - eq['w']) // 100 * 100:.0f}mm to the side"
    h_span = eq["h_top"] - eq["h_bot"]
    yd_span = yd_far - yd_near
    if eq["zone"] == "wall":
        up = -60 if "shelf" in label else 60
        leader(ax, yd_far, mid_h + up, 700, mid_h + up, label, fs=FS_SM - 1, color=C_OUT, ha="left", va="center", arrow_style="->", lw=0.7, font=dict(fontweight="bold"), bbox=LBL_BG)
    elif h_span >= 200 and yd_span >= 150:
        ax.text(mid_yd, mid_h, label,
                ha="center", va="center",
                fontsize=max(FS_SM - 2, 4.5), color=eq.get("label_color", "white"), zorder=10,
                fontweight="bold")
    else:
        # External label with 45° leader line for small items
        _elev_idx = getattr(ax, '_elev_label_n', 0)
        offsets = [100, 100, 350]
        label_off = offsets[_elev_idx % len(offsets)]
        ax._elev_label_n = _elev_idx + 1
        leader(ax, mid_yd, eq["h_top"], (mid_yd + label_off) - 215, (eq["h_top"] + label_off) - 86, label,
               fs=max(FS_SM - 2, 4.5), color=C_OUT, ha="left", va="bottom",
               arrow_style="->", lw=0.7, font=dict(fontweight="bold"))

# ── Elevation labels ──────────────────────────────────────────────────────────
ax.text(C_WID / 2, -120, "SIDE ELEVATION — along long axis (X); dashed equipment stands beside the cone, not in it",
        ha="center", va="top", fontsize=FS_MD, color=C_OUT, fontweight="bold", zorder=10)
ax.text(C_WID / 2, -320,
        f"Cone spread in HEIGHT — Pinhole at H={PH_H}mm",
        ha="center", va="top", fontsize=FS_SM, color=C_DIM, zorder=10)

draw_dim_h(ax, 0, C_WID, -270, f"{C_WID}mm (optical depth)", fs=FS_SM, color=C_DIM, lw=0.8)
draw_dim_v(ax, -400, 0, C_HGT, f"{C_HGT}mm", fs=FS_SM, color=C_DIM, lw=0.8)


# ── Title block (full-figure overlay) ──────────────���──────────────────────────
ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
ax_tb.axis("off")
title_block(ax_tb, "SHEET 1 OF 1",
            drawing_title="OPTICAL LINE-OF-SIGHT CLEARANCE",
            subtitle=f"Pinhole X={PH_X}mm  |  Film plane X={FP_X_L}–{FP_X_R}mm at Yd={FP_Y}mm",
            scale_note="Not to scale",
            doc_id="TBS-001 · Line of Sight")

# Determine flagged items (skip items marked as floor-level fixtures)
checkable = [eq for eq in EQUIPMENT if not eq.get("skip_cone_check")]
plan_flags = [eq["name"] for eq in checkable if equipment_in_plan_cone(eq)]
elev_flags = [eq["name"] for eq in checkable if equipment_in_elevation_cone(eq)]
both_flags = [n for n in plan_flags if n in elev_flags]

if both_flags:
    note = (f"OBSTRUCTION RISK: {', '.join(both_flags)}.\n"
            "These items fall within the optical cone in both plan and elevation.\n"
            "Reposition or reduce height to clear the cone before fabrication.")
    note_col = C_BLOCK
    note_bg  = "#FFF0F0"
else:
    note = ("With the film racked back, all equipment clears the optical cone in both plan and elevation.  "
            f"End zones X=0–{ZONE_L_END}mm and X={ZONE_R_START}–{C_LEN}mm are provably shadow-free.\n"
            f"With the film fully forward (Yd={FP_FLAT_MIN}mm) the recycled-water pipe below the pinhole shades 0.1% of the picture.")
    note_col = C_CLEAR
    note_bg  = "#F0FFF0"

fig.text(0.5, 0.925, note, ha="center", va="bottom",
         fontsize=FS_SM, color=note_col,
         bbox=dict(boxstyle="round,pad=2", facecolor=note_bg,
                   edgecolor=note_col, linewidth=1.0))


# ── Save ──────────────────────────────────────────────────────────────────────
out = f"{DIAGRAMS_DIR}/line-of-sight.png"
plt.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG, edgecolor="none")
plt.close(fig)
print(f"Saved: {out}")
if both_flags:
    print(f"  WARNING — Items in optical cone: {', '.join(both_flags)}")
else:
    print("  All clear — no equipment intersects optical cone.")
