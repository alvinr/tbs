#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_shelf_diagram.py  —  TBS-001 Chemistry Prep Shelf (WALL-HINGED FOLD-DOWN)

rev13: the chem prep shelf is a wall-hinged FOLD-DOWN in the widened near walkway,
LEFT of the battery bank.  Mixing-only (before exposure), so it folds away and is
fully decoupled from the film-plane swing.

Sheet 1 — Plan view: deployed footprint in the widened walkway, the relocated tap,
          battery/EP context, and the navigation clearance.
Sheet 2 — Section (Yd-Z): the fold-down mechanism — deployed + stowed positions,
          piano hinge, stay, and the evap cooler sliding under.
Sheet 3 — Detail: the piano hinge (wall mount) + the stay.
Sheet 4 — Board fabrication: cut + tee-nut drill positions, spill lip, tolerances + datums.
Sheet 5 — Wall plates + hinge cleat + piano-hinge drilling.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, fmt_mm, fmt_dia, fmt_num, fmt_in, fmt_stock
from tbs_constants import EP_FACE_YD
from tbs_constants import WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, WALKWAY_NEAR_WIDE_W, SHELF_X_L, SHELF_X_R, SHELF_W, SHELF_YD_NEAR, SHELF_YD_FAR, SHELF_DEPTH, SHELF_H, SHELF_T, SHELF_STOW_TOP_Z, SHELF_STAY_N, TAP_X, TAP_Z, BA_X, BA_W, BA_D, EP_X, EP_W, EVAP_STOW_X, EVAP_STOW_L, EVAP_STOW_W, EVAP_STOW_YD, EVAP_H, EVAP_STOW_Z, cone_left, C_OUT, C_DIM, C_CL, C_BATT, C_ELEC, C_EVAP, DIAGRAMS_DIR
from tbs_constants import DIAGRAM_DPI, FONT, BG
from tbs_constants import SHELF_LIP_EDGE_H, SHELF_BACK_LIP_T, SHELF_LIP_SCREW_PITCH, SHELF_LIP_SCREW_END, SHELF_EDGE_LIP_BITE, SHELF_BACK_LIP_BITE, SHELF_EDGE_LIP_SCREW_N, SHELF_BACK_LIP_SCREW_N, SHELF_FRONT_LIP_L, SHELF_END_LIP_L, lip_screw_n
from tbs_constants import SHELF_HINGE_GAUGE, SHELF_HINGE_GAUGE_WALL, SHELF_CLEAT_M8_UP, SHELF_WELD_LEG, SHELF_WELD_HINGE_L, SHELF_ANCHOR_L, SHELF_ANCHOR_H, SHELF_FLATS_X, SHELF_EYE_CUT_BOARD, SHELF_EYE_CUT_WALL, SHELF_FOLD_YD, SHELF_HINGE_BARREL, WALKWAY_GRATE_WALL_GAP, SHELF_LIP_T, SHELF_LIP_H, SHELF_HINGE_LEAF, SHELF_BACKING_T, SHELF_CLEAT_T, SHELF_HINGE_LEAF_T, SHELF_HINGE_SCREW_L, SHELF_HINGE_TAIL, SHELF_CLEAT_BOLT_L, SHELF_CLEAT_BOLT_TAIL, SHELF_CLEAT_WASHER_N
from tbs_constants import SHELF_LATCH_X, SHELF_LATCH_BLOCK, SHELF_LATCH_BLOCK_Z, SHELF_LATCH_BORE, SHELF_LATCH_SCREW_IN, FASTENERS, SHELF_LATCH_KEEPER_UP, DRAW_LATCH
from chem_shelf_load import STAY_RISE

C_SHELF   = "#C8B06A"    # shelf ply (UV-coated) — warm tan fill
C_HINGE   = "#606870"    # steel hinge / stays
C_WALK    = "#ECECEC"    # walkway grating fill
C_BLUE    = "#3070C0"    # blue supply / tap
C_CONE    = "#E9534522"  # optical cone (faint)
C_WELD    = "#CC4422"    # weld callouts

SHELF_CX = (SHELF_X_L + SHELF_X_R) / 2
DECK_Z   = WALKWAY_H
STAY_Z   = SHELF_H + STAY_RISE   # wall stay anchor, above the hinge


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — PLAN VIEW (looking down)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():
    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    X_LO, X_HI = 900, 2520
    # Y_HI raised so the notes block (anchored at Y_HI-20) lifts clear of the diagram (walkway box
    # tops at y=500) instead of hanging down over it.
    Y_LO, Y_HI = -160, 800
    ax.set_xlim(X_LO, X_HI); ax.set_ylim(Y_LO, Y_HI)
    ax.set_aspect("equal"); ax.axis("off")

    # pinhole wall (Yd0)
    ax.plot([X_LO, X_HI], [0, 0], color=C_OUT, lw=2.0, zorder=5)
    ax.text(X_LO + 20, -70, "PINHOLE WALL (Yd=0)", fontsize=6, color=C_DIM, **FONT)

    # widened near walkway (Yd0-500)
    ax.add_patch(Rectangle((WALKWAY_NEAR_WIDE_X_L, 0),
                           WALKWAY_NEAR_WIDE_X_R - WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_W,
                           fc=C_WALK, ec=C_OUT, lw=0.7, alpha=0.5, zorder=2))
    ax.text(2150, 470, f"WIDENED NEAR WALKWAY ({fmt_mm(WALKWAY_NEAR_WIDE_W)})",
            fontsize=6, color=C_DIM, ha="center", **FONT)

    # optical-cone left boundary (shelf must stay left of it) — capped below the notes band
    cone_top = 600
    cone_xs = [cone_left(y) for y in (0, cone_top)]
    ax.plot(cone_xs, [0, cone_top], color="#CC4444", lw=1.1, ls="--", zorder=3)
    ax.text(cone_xs[1] + 25, cone_top - 30, "OPTICAL CONE\nLEFT BOUNDARY",
            fontsize=5.5, color="#CC4444", rotation=64, ha="left", va="top", **FONT)

    # battery bank + EP (to the RIGHT of the shelf)
    ax.add_patch(Rectangle((BA_X, EP_FACE_YD), BA_W, BA_D, fc=C_BATT, ec=C_OUT, lw=0.8, alpha=0.7, zorder=4))
    ax.text(BA_X + BA_W / 2, EP_FACE_YD + BA_D / 2, "BATTERY BANK", fontsize=5.5, color="#3a4a20",
            ha="center", va="center", **FONT)
    ax.add_patch(Rectangle((EP_X, 0), EP_W, EP_FACE_YD + 60, fc=C_ELEC, ec=C_OUT, lw=0.6, alpha=0.4, zorder=3))
    # label the EP on its EXPOSED strip to the right of the battery bank (clear of "BATTERY BANK")
    ax.text(BA_X + BA_W + 6, 30, "EP (high)", fontsize=4.5, color="#8a5a10", ha="left", va="center", **FONT)

    # evap cooler (transport stow) — slides under, ghost
    ax.add_patch(Rectangle((EVAP_STOW_X, EVAP_STOW_YD), EVAP_STOW_L, EVAP_STOW_W, fc=C_EVAP, ec=C_OUT, lw=0.6,
                           ls="--", alpha=0.25, zorder=3))
    ax.text(EVAP_STOW_X + EVAP_STOW_L / 2, EVAP_STOW_YD + EVAP_STOW_W - 30, "EVAP (stow,\nslides under)",
            fontsize=4.5, color="#3a5060", ha="center", va="top", **FONT)

    # the DEPLOYED shelf (X1180-1780, Yd0-300)
    ax.add_patch(Rectangle((SHELF_X_L, SHELF_YD_NEAR), SHELF_W, SHELF_DEPTH,
                           fc=C_SHELF, ec=C_OUT, lw=1.4, zorder=6))
    ax.text(SHELF_CX, SHELF_YD_NEAR + SHELF_DEPTH / 2, f"CHEM SHELF\n{fmt_num(SHELF_W)}×{fmt_mm(SHELF_DEPTH)}\n(deployed)",
            fontsize=6.5, color="#5a4a18", ha="center", va="center", fontweight="bold", **FONT)
    # piano hinge along the back edge (on the wall)
    ax.plot([SHELF_X_L, SHELF_X_R], [SHELF_YD_NEAR, SHELF_YD_NEAR], color=C_HINGE, lw=3.2, zorder=7)
    leader(ax, SHELF_CX, SHELF_YD_NEAR, SHELF_CX - 250, -110,
           "PIANO HINGE on pinhole wall (back edge)", color=C_HINGE, fs=6, ha="center", font=FONT)

    # relocated TAP-01 (left of the shelf)
    ax.add_patch(Circle((TAP_X, 12), 14, fc=C_BLUE, ec=C_OUT, lw=0.8, zorder=8))
    leader(ax, TAP_X, 12, TAP_X - 30, 180,
           "TAP-01", color=C_BLUE, fs=6, ha="center", font=FONT)

    # navigation clearance behind the deployed shelf
    draw_dim_v(ax, SHELF_X_R + 60, SHELF_YD_FAR + SHELF_LIP_T, WALKWAY_NEAR_WIDE_W + WALKWAY_GRATE_WALL_GAP,
               f"{fmt_mm(round(WALKWAY_NEAR_WIDE_W + WALKWAY_GRATE_WALL_GAP - SHELF_YD_FAR - SHELF_LIP_T))}\npass (deployed)", fs=6, right=True, font=FONT)
    draw_dim_h(ax, SHELF_X_L, SHELF_X_R, -120, f"{fmt_mm(SHELF_W)}", fs=7, font=FONT)

    notes = [
        "CHEM SHELF — WALL-HINGED FOLD-DOWN (PLAN):",
        f"1. Hinged {fmt_mm(round(SHELF_YD_NEAR, 1))} off the pinhole wall; the {fmt_mm(SHELF_DEPTH)} board's front edge is at Yd {fmt_mm(round(SHELF_YD_FAR))}, in the {fmt_mm(WALKWAY_NEAR_WIDE_W)} walkway.",
        f"2. Left of the battery bank (X{BA_X}); ~{round(cone_left(SHELF_YD_FAR) - SHELF_X_R)}mm clear of the optical cone.",
        "3. Deployed only while mixing (full walkway clear when folded up).",
        "4. TAP-01 relocated LEFT of the shelf (battery bank is to the right).",
    ]
    draw_notes(ax, notes, X_LO + 20, Y_HI - 20, spacing=26, fs=6.5, width=820, font=FONT)
    title_block(ax, "SHEET 1 OF 5", drawing_title="CHEMISTRY PREP SHELF",
                subtitle="PLAN — FOLD-DOWN, WIDENED WALKWAY (LEFT OF BATTERIES)",
                scale_note="Axes in mm · PLAN VIEW", height=0.08)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "shelf-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/shelf-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — SECTION (Yd-Z): the fold-down mechanism
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():
    fig, ax = plt.subplots(figsize=(12, 8))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    Y_LO, Y_HI = -150, 1300
    Z_LO, Z_HI = -190, 1520
    ax.set_xlim(Y_LO, Y_HI); ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal"); ax.axis("off")

    # pinhole wall (Yd0) + floor + deck
    ax.add_patch(Rectangle((-40, 0), 40, Z_HI, fc="#E8E6DD", ec=C_OUT, lw=1.0, zorder=3))
    ax.text(-20, Z_HI - 40, "PINHOLE\nWALL", fontsize=5.5, color=C_DIM, ha="center", va="top", rotation=90, **FONT)
    ax.plot([Y_LO, Y_HI], [0, 0], color=C_OUT, lw=1.2, zorder=3)
    ax.add_patch(Rectangle((0, DECK_Z - WALKWAY_GRATE_T), WALKWAY_NEAR_WIDE_W, WALKWAY_GRATE_T,
                           fc=C_WALK, ec=C_OUT, lw=0.7, alpha=0.7, zorder=3))
    ax.text(WALKWAY_NEAR_WIDE_W + 50, DECK_Z + 30, f"walkway deck Z{DECK_Z}", fontsize=5, color=C_DIM,
            ha="right", **FONT)

    # evap cooler ghost (slides under)
    ax.add_patch(Rectangle((EVAP_STOW_YD, EVAP_STOW_Z), EVAP_STOW_W, EVAP_H, fc=C_EVAP, ec=C_OUT, lw=0.6,
                           ls="--", alpha=0.25, zorder=2))
    ax.text(EVAP_STOW_W / 2, EVAP_STOW_Z + EVAP_H - 40, f"EVAP COOLER\n(slides under,\ntop Z{EVAP_STOW_Z + EVAP_H})",
            fontsize=5, color="#3a5060", ha="center", va="top", **FONT)

    # DEPLOYED shelf (horizontal at Z = SHELF_H)
    ax.add_patch(Rectangle((SHELF_YD_NEAR, SHELF_H - SHELF_T), SHELF_DEPTH, SHELF_T,
                           fc=C_SHELF, ec=C_OUT, lw=1.4, zorder=6))
    ax.add_patch(Rectangle((SHELF_YD_FAR, SHELF_H - SHELF_T), SHELF_LIP_T, SHELF_LIP_EDGE_H, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=6))  # front lip (on the edge)
    ax.text(SHELF_YD_NEAR + SHELF_DEPTH / 2, SHELF_H - SHELF_T - 20, "SHELF (deployed)", fontsize=6, color="#5a4a18",
            ha="center", va="top", fontweight="bold", **FONT)
    # piano hinge at the back
    ax.add_patch(Circle((SHELF_YD_NEAR, SHELF_H), 9, fc=C_HINGE, ec=C_OUT, lw=0.8, zorder=8))
    leader(ax, SHELF_YD_NEAR, SHELF_H, -50, SHELF_H + 90, "PIANO\nHINGE", color=C_HINGE, fs=6, ha="right", font=FONT)
    # stay (wall above -> front edge)
    ax.plot([0, SHELF_YD_FAR - 20], [STAY_Z, SHELF_H], color=C_HINGE, lw=2.4, zorder=7)
    ax.add_patch(Rectangle((-6, STAY_Z - 8), 12, 16, fc=C_HINGE, ec=C_OUT, lw=0.6, zorder=7))
    leader(ax, (SHELF_YD_FAR - 20) / 2, (STAY_Z + SHELF_H) / 2, SHELF_YD_FAR + 30, 1150,
           f"STAY (×{SHELF_STAY_N})\ncarries the load,\nfolds flat when stowed", color=C_HINGE, fs=6,
           ha="left", font=FONT)

    # tap spout over the shelf
    ax.plot([12, 12], [SHELF_H + 20, SHELF_STOW_TOP_Z], color=C_BLUE, lw=2.0, zorder=5)
    ax.plot([12, 100, 100], [SHELF_STOW_TOP_Z, SHELF_STOW_TOP_Z, TAP_Z], color=C_BLUE, lw=2.0, zorder=5)
    ax.text(110, TAP_Z + 100, "TAP-01 spout", fontsize=5.5, color=C_BLUE, ha="left", va="center", **FONT)

    shelf_under = SHELF_H - SHELF_T
    evap_top = EVAP_STOW_Z + EVAP_H

    # dimensions
    draw_dim_v(ax, -70, 0, SHELF_H, f"{fmt_mm(SHELF_H)} AFF", fs=6, right=False, font=FONT)
    draw_dim_v(ax, 310, DECK_Z, SHELF_H, f"{fmt_mm(SHELF_H - DECK_Z)} above deck", fs=6, right=True, font=FONT)
    draw_dim_h(ax, SHELF_YD_NEAR, SHELF_YD_FAR, SHELF_H - SHELF_T - 80, f"{fmt_mm(SHELF_DEPTH)} deep", fs=6, font=FONT)
    # clearance between the deployed shelf underside and the evap top
    draw_dim_v(ax, 250, evap_top, shelf_under, f"{fmt_mm(shelf_under - evap_top)}\nclearance", fs=6, right=True, font=FONT)

    notes = [
        "FOLD-DOWN MECHANISM (SECTION):",
        f"1. Piano hinge (back edge, Z{SHELF_H}) on the pinhole wall.",
        f"2. In use: folds DOWN to horizontal, held level by {SHELF_STAY_N} SS chain stays from the wall above.",
        f"3. Transport: folds UP against the wall (top Z{SHELF_STOW_TOP_Z}, outer face {fmt_mm(SHELF_FOLD_YD)} off the wall); a 1590A13 draw latch at X{SHELF_LATCH_X} holds it to the anchor bar.",
        f"4. Evap cooler (top Z{EVAP_STOW_Z + EVAP_H}) slides under the deployed shelf "
        f"(underside Z{SHELF_H - SHELF_T}) — {(SHELF_H - SHELF_T) - (EVAP_STOW_Z + EVAP_H)}mm clearance.",
    ]
    draw_notes(ax, notes, 560, 1480, spacing=24, fs=5, width=700, wrap=50, font=FONT)
    title_block(ax, "SHEET 2 OF 5", drawing_title="CHEMISTRY PREP SHELF",
                subtitle="SECTION — FOLD-DOWN MECHANISM (DEPLOYED + EVAP CLEARANCE)",
                scale_note="Axes in mm · SECTION LOOKING ALONG X", height=0.07)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "shelf-sheet2.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/shelf-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — DETAIL: piano hinge (wall mount) + stay
# ═══════════════════════════════════════════════════════════════════════════════
def sheet3():
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    # xlim widened to contain the outboard callout text (both sides) so the title block spans the full page width
    ax.set_xlim(-310, 430); ax.set_ylim(SHELF_H - 170, STAY_Z + 80)
    ax.set_aspect("equal"); ax.axis("off")

    # wall (stops above the title-block band; the view extends lower so the block sits in clear space)
    ax.add_patch(Rectangle((-50, SHELF_H - 120), 50, (STAY_Z + 80) - (SHELF_H - 120),
                           fc="#E8E6DD", ec=C_OUT, lw=1.0, zorder=2))
    ax.text(-25, STAY_Z + 70, "PINHOLE WALL", fontsize=5.5, color=C_DIM, ha="center", va="top", rotation=90, **FONT)

    # stack off the wall face: backing plate → cleat → wall leaf; the knuckle sits at the board's top-back corner
    cl_x, lf_x = BACKING_T, BACKING_T + CLEAT_T
    r = HINGE_BARREL / 2
    kx, kz = lf_x + r, SHELF_H + r                                   # pin axis
    bx = kx                                                          # board back edge on the pin line (Sheet 4 rows measure from it)
    cl_z = kz - CLEAT_H                                              # cleat top edge on the pin line (Sheet 5)
    hb_z = cl_z + CLEAT_M8_Z - HB_H / 2                              # hinge-backing plate: its M8 row on the cleat's
    ax.add_patch(Rectangle((0, hb_z), BACKING_T, HB_H, fc="white", ec=C_OUT, lw=1.0, hatch="///", zorder=3))
    ax.add_patch(Rectangle((0, STAY_Z - 14), BACKING_T, 28, fc="white", ec=C_OUT, lw=1.0, hatch="///", zorder=3))
    leader(ax, 0, hb_z + HB_H - 6, -60, SHELF_H + 60,
           f"{fmt_in(BACKING_T)} ANCHOR BAR across both chains, and the\nhinge's BACKING PLATE: welded to the wall's\nflats, TAPPED M8 (Sheet 5)",
           color=C_OUT, fs=6, ha="right", font=FONT)
    ax.add_patch(Rectangle((cl_x, cl_z), CLEAT_T, CLEAT_H, fc="#D0D0D6", ec=C_OUT, lw=1.0, zorder=4))
    m8_z = cl_z + CLEAT_M8_Z
    ax.plot([-4, cl_x + CLEAT_T + 4], [m8_z, m8_z], color=C_CL, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=6)
    leader(ax, cl_x, m8_z, -60, m8_z - 50,
           f"{fmt_in(CLEAT_T)} HINGE CLEAT, tapped M6 for the wall leaf;\n{TNUT_HINGE_N}× M8 × {fmt_mm(SHELF_CLEAT_BOLT_L)} + {SHELF_CLEAT_WASHER_N} washers through it into the\nplate, tip {fmt_mm(-SHELF_CLEAT_BOLT_TAIL)} inside its wall face",
           color=C_OUT, fs=6, ha="right", font=FONT)

    # hinge: wall leaf DOWN on the cleat, knuckle, shelf leaf on the board's top face
    ax.add_patch(Rectangle((lf_x, kz - HINGE_LEAF), HINGE_LEAF_T, HINGE_LEAF, fc=C_HINGE, ec=C_OUT, lw=0.8, zorder=5))
    ax.add_patch(Rectangle((kx, SHELF_H), HINGE_LEAF, HINGE_LEAF_T, fc=C_HINGE, ec=C_OUT, lw=0.8, zorder=6))
    ax.add_patch(Circle((kx, kz), r, fc="#9098A0", ec=C_OUT, lw=1.0, zorder=7))
    hs_z = kz - HINGE_GAUGE_WALL
    ax.plot([-4, lf_x + HINGE_LEAF_T + 4], [hs_z, hs_z], color=C_CL, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=6)
    ax.add_patch(Rectangle((bx, SHELF_H - SHELF_T), SHELF_DEPTH, SHELF_T, fc=C_SHELF, ec=C_OUT, lw=1.2, zorder=5))
    ax.add_patch(Rectangle((SHELF_YD_FAR, SHELF_H - SHELF_T), SHELF_LIP_T, SHELF_LIP_EDGE_H, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=6))
    ax.add_patch(Rectangle((bx + HINGE_LEAF, SHELF_H), SHELF_BACK_LIP_T, SHELF_LIP_H, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=6))
    leader(ax, kx, kz, 185, SHELF_H + 70,
           f"PIANO HINGE 14835A33\nwall leaf DOWN on the cleat,\nshelf leaf on the board top",
           color=C_HINGE, fs=6.5, ha="left", font=FONT)
    leader(ax, lf_x + HINGE_LEAF_T, hs_z, 40, SHELF_H - 75,
           f"M6 × {fmt_mm(HINGE_SCREW_L)} hex into the tapped cleat\n(tip {fmt_mm(-SHELF_HINGE_TAIL)} inside the plate's relief hole)",
           color=C_OUT, fs=6, ha="left", font=FONT)
    leader(ax, bx + 180, SHELF_H - SHELF_T, 270, SHELF_H - SHELF_T - 30,
           f"SHELF BOARD\n{fmt_mm(SHELF_T)} ply, no frame\n(tee-nut attach)", color="#5a4a18", fs=6.5, ha="left", font=FONT)
    for wz in (hs_z, kz):
        ax.plot([lf_x, 250], [wz, wz], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_dim_v(ax, 250, hs_z, kz, fmt_mm(HINGE_GAUGE_WALL), fs=5.5, font=FONT)

    # ghost: board folded UP about the pin (the hinge opens flat, 180°) — it stands in front of the knuckle
    g_x0, g_x1 = kx + (kz - SHELF_H), kx + (kz - SHELF_H + SHELF_T)
    g_z0 = kz + (bx - kx)
    ax.add_patch(Rectangle((g_x0, g_z0), g_x1 - g_x0, SHELF_DEPTH, fc=C_SHELF, ec=C_OUT, lw=1.0,
                           ls="--", alpha=0.3, zorder=3))
    leader(ax, g_x1, kz + SHELF_DEPTH - 15, 75, kz + SHELF_DEPTH - 15,
           "SHELF folded UP\n(transport — ghost;\nhinge opens flat)", color="#8a7a3a", fs=6, ha="left", font=FONT)

    # stay anchor + stay to the front
    ax.add_patch(Rectangle((BACKING_T, STAY_Z - 10), 16, 20, fc=C_HINGE, ec=C_OUT, lw=1.0, zorder=4))
    ax.plot([BACKING_T + 8, SHELF_YD_FAR - 20], [STAY_Z, SHELF_H], color=C_HINGE, lw=3.0, zorder=5)
    ax.add_patch(Circle((SHELF_YD_FAR - 20, SHELF_H), 6, fc="#9098A0", ec=C_OUT, lw=0.8, zorder=6))
    leader(ax, BACKING_T + 8, STAY_Z, 70, STAY_Z + 40, f"CHAIN WALL ANCHOR\n(M8 eye bolt, above the hinge;\nthread cut to {fmt_mm(SHELF_EYE_CUT_WALL)}, tip inside the plate)", color=C_HINGE, fs=6.5,
           ha="left", font=FONT)
    leader(ax, (BACKING_T + 8 + SHELF_YD_FAR - 20) / 2, (STAY_Z + SHELF_H) / 2, SHELF_DEPTH - 60, (STAY_Z + SHELF_H) / 2 + 60,
           "SS CHAIN STAY (tension)\ncarries the deployed load;\nslackens when shelf folds up",
           color=C_HINGE, fs=6.5, ha="left", font=FONT)

    rise_x = SHELF_DEPTH + 165
    for (wx, wy) in [(BACKING_T + 16, STAY_Z), (SHELF_YD_FAR, SHELF_H)]:
        ax.plot([wx, rise_x], [wy, wy], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_dim_v(ax, rise_x, SHELF_H, STAY_Z, f"{fmt_mm(STAY_RISE)} — chain anchor above the hinge line",
               fs=6, right=False, font=FONT)

    title_block(ax, "SHEET 3 OF 5", drawing_title="CHEMISTRY PREP SHELF",
                subtitle="DETAIL — PIANO HINGE (WALL LEAF DOWN) + STAY",
                scale_note="Axes in mm · DETAIL", height=0.08)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "shelf-sheet3.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/shelf-sheet3.png saved")


# ── Fab-detail layout (diagram-of-record — exact hole positions belong in the drawing) ──
TNUT_HINGE_N  = 4                                  # hinge bolts (into tee-nuts) along the back edge
TNUT_MARGIN_X = 75                                 # first/last hinge tee-nut inset from the board sides
TNUT_HINGE_PITCH = (SHELF_W - 2 * TNUT_MARGIN_X) / (TNUT_HINGE_N - 1)   # = 150mm
TNUT_HINGE_YD = SHELF_HINGE_GAUGE                  # hinge tee-nut row inset — 25mm ply edge distance (tee-nut flange fully on-board)
TNUT_EYE_X    = 30                                 # front-corner eye-bolt tee-nut inset from each side
TNUT_EYE_YD   = SHELF_DEPTH - 20                   # eye-bolt tee-nut inset from the front edge
TNUT_HOLE_D   = 8                                  # M6 pronged tee-nut barrel hole — Ø8 (98965A320 drill 7.9)
EYE_TNUT_HOLE_D = 9.5                              # M8 pronged tee-nut barrel hole (front-corner eye bolts) — 98965A106 drill 9.5
LIP_W         = SHELF_LIP_T                        # front + end lips: strips on the board's edge faces
HINGE_XS      = [TNUT_MARGIN_X + i * TNUT_HINGE_PITCH for i in range(TNUT_HINGE_N)]
EYE_XS        = [TNUT_EYE_X, SHELF_W - TNUT_EYE_X]
EYE_THREAD_L  = 32                                 # M8 eye bolt 4843T13 thread length as bought (datasheet)
BACKING_T     = SHELF_BACKING_T                    # welded hinge-backing plate and chain-anchor bar, tapped M8
CLEAT_T       = SHELF_CLEAT_T                      # hinge wall cleat
CLEAT_L       = SHELF_W                            # cleat + hinge-backing plate run the full hinge length
CLEAT_M8_CLR_D = 9                                 # M8 clearance in the cleat (ISO 273 medium)
CLEAT_H       = 60                                 # hinge cleat height; its top edge is the pin line
CLEAT_M8_Z    = SHELF_CLEAT_M8_UP                                 # M8 cleat→backing row above the cleat's bottom edge, clear of the wall leaf
HB_H          = 60                                 # hinge-backing plate height; its M8 row is centered


def _datum(ax, x, y, letter, dx, dy):
    """A GD&T datum-feature symbol: a filled triangle on the edge + a leader to a boxed letter."""
    tri = 7
    ax.add_patch(Polygon([(x - tri, y), (x + tri, y), (x, y + (tri if dy >= 0 else -tri))],
                         closed=True, fc=C_OUT, ec=C_OUT, lw=0.6, zorder=9))
    ax.plot([x, x + dx], [y, y + dy], color=C_OUT, lw=0.7, zorder=9)
    ax.add_patch(Rectangle((x + dx - 10, y + dy - 10), 20, 20, fc="white", ec=C_OUT, lw=1.0, zorder=10))
    ax.text(x + dx, y + dy, letter, ha="center", va="center", fontsize=8,
            fontweight="bold", color=C_OUT, zorder=11, **FONT)


def _tol_block(ax, x, y_top, *, width, spacing=24, fs=5.6):
    """Tolerance + datum block via the house draw_notes helper (bold first line = title),
    drawn in the sheet's data axes at (x, y_top) so it shares the page with the title block."""
    draw_notes(ax, _TOL_ROWS, x, y_top, spacing, fs=fs, width=width, font=FONT)

# ── Piano hinge 14835A33 extra-clearance (blank) geometry — from the McMaster 14835A33 datasheet ──
HINGE_OPEN    = 76.2     # open width (3in) — both leaves flat
HINGE_LEAF    = SHELF_HINGE_LEAF   # each leaf, pin-line to edge (1.5in)
HINGE_BARREL_IN = SHELF_HINGE_BARREL / 25.4  # knuckle barrel Ø (in) — extra-clearance
HINGE_BARREL  = HINGE_BARREL_IN * 25.4
HINGE_GAUGE   = TNUT_HINGE_YD   # shelf leaf: hole gauge from the pin line = the board row
HINGE_GAUGE_WALL = SHELF_HINGE_GAUGE_WALL   # wall leaf: lower, so the screw heads clear the board
HINGE_DRILL_D = 6.6      # M6 clearance in each leaf (ISO 273 medium)
HINGE_SCREW_L = SHELF_HINGE_SCREW_L   # M6 18-8 hex, both leaves: leaf + 18mm ply → tee-nut · leaf + ¼in tapped cleat, tip in a relief hole in the backing plate
HINGE_LEAF_T  = SHELF_HINGE_LEAF_T
HINGE_RELIEF_D = 7       # backing-plate hole behind each wall-leaf screw (takes the M6 tip)

_TOL_ROWS = [
    "GENERAL TOLERANCES + DATUMS (unless noted)",
    "Linear: ply cut ±0.5mm · steel plate cut ±0.3mm · Angular ±0.5°",
    f"Hole positions ±0.2mm · tee-nut pitch {fmt_mm(TNUT_HINGE_PITCH)} / gauge {fmt_mm(TNUT_HINGE_YD)} (±0.2mm)",
    f"Tee-nut {fmt_dia(TNUT_HOLE_D)} (M6) / {fmt_dia(EYE_TNUT_HOLE_D)} (M8) +0.2/0 · hinge {fmt_dia(HINGE_DRILL_D)} clr ±0.2mm · "
    f"cleat M8 {fmt_dia(CLEAT_M8_CLR_D)} clr ±0.2mm",
    "Datum A = board back (hinge) edge · B = left edge · plates: wall face",
    f"Deployed level ±1mm / {fmt_mm(SHELF_DEPTH)} depth (chain-set) · break edges 0.5mm",
]


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — BOARD FABRICATION (top view: cut + tee-nut drill positions)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet4():
    fig, ax = plt.subplots(figsize=(14, 6.8))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-135, SHELF_W + 760); ax.set_ylim(-150, SHELF_DEPTH + 330)
    ax.set_aspect("equal"); ax.axis("off")

    # board outline (top view; back edge = hinge at Yd0, front edge at Yd=SHELF_DEPTH)
    ax.add_patch(Rectangle((0, 0), SHELF_W, SHELF_DEPTH, fc="white", ec=C_OUT, lw=1.4, zorder=2))
    # spill lip — the front strip (on the front edge face) laps the two end strips (on the side edge faces, from the back
    # lip to the front edge); the ½in back lip stands on the top against the 38.1mm hinge leaf and runs the full width.
    LIP_BACK = HINGE_LEAF                                    # back lip outer face butts the hinge leaf edge (Yd 38.1)
    ax.add_patch(Rectangle((-LIP_W, SHELF_DEPTH), SHELF_FRONT_LIP_L, LIP_W, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=3))
    for ex in (-LIP_W, SHELF_W):
        ax.add_patch(Rectangle((ex, LIP_BACK), LIP_W, SHELF_END_LIP_L, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=3))
    ax.add_patch(Rectangle((0, LIP_BACK), SHELF_W, SHELF_BACK_LIP_T, fc=C_SHELF, ec=C_OUT, lw=0.8, zorder=3))

    def _lip_screws(a, b):                                  # screw stations along a lip from a to b (SHELF_LIP_SCREW_END in)
        n = lip_screw_n(b - a)
        return [a + SHELF_LIP_SCREW_END + i * (b - a - 2 * SHELF_LIP_SCREW_END) / (n - 1) for i in range(n)]
    for x in _lip_screws(-LIP_W, SHELF_W + LIP_W):          # front strip: sideways into the front ply edge
        ax.plot([x, x], [SHELF_DEPTH - SHELF_EDGE_LIP_BITE, SHELF_DEPTH + LIP_W], color=C_OUT, lw=1.0, zorder=6)
    for y in _lip_screws(LIP_BACK, SHELF_DEPTH):            # end strips: sideways into the side ply edges
        ax.plot([-LIP_W, SHELF_EDGE_LIP_BITE], [y, y], color=C_OUT, lw=1.0, zorder=6)
        ax.plot([SHELF_W - SHELF_EDGE_LIP_BITE, SHELF_W + LIP_W], [y, y], color=C_OUT, lw=1.0, zorder=6)
    back_xs = _lip_screws(0, SHELF_W)                       # back lip: up through the ply (hidden — from below)
    for x in back_xs:
        ax.add_patch(Circle((x, LIP_BACK + SHELF_BACK_LIP_T / 2), 2.1, fc="none", ec=C_OUT, lw=0.7, ls=(0, (2, 1.5)), zorder=6))

    # hinge tee-nut row + front-corner eye-bolt tee-nuts
    for x in HINGE_XS:
        ax.add_patch(Circle((x, TNUT_HINGE_YD), TNUT_HOLE_D / 2, fc="white", ec=C_OUT, lw=1.0, zorder=5))
    for x in EYE_XS:
        ax.add_patch(Circle((x, TNUT_EYE_YD), EYE_TNUT_HOLE_D / 2, fc="white", ec=C_OUT, lw=1.2, zorder=5))

    keeper_z = SHELF_LATCH_BLOCK_Z + SHELF_LATCH_KEEPER_UP
    pilots = [keeper_z + DRAW_LATCH["keep_hole"] - q - SHELF_H - SHELF_HINGE_BARREL / 2 for q in DRAW_LATCH["base_holes"]]   # the folded board's height is its depth
    for y in pilots:                                        # transport latch: two pilots from below
        ax.add_patch(Circle((SHELF_LATCH_X - SHELF_X_L, y), FASTENERS["91070A252"]["d"] / 2, fc="none", ec=C_OUT, lw=0.7, ls=(0, (2, 1.5)), zorder=6))
        draw_dim_v(ax, 46 + 54 * (y == pilots[1]), 0, y, fmt_mm(round(y, 1)), fs=5, font=FONT)
    draw_dim_h(ax, 0, SHELF_LATCH_X - SHELF_X_L, SHELF_DEPTH / 3, fmt_mm(SHELF_LATCH_X - SHELF_X_L), fs=5.2, font=FONT)
    leader(ax, SHELF_LATCH_X - SHELF_X_L, pilots[0], SHELF_LATCH_X - SHELF_X_L + 24, pilots[0] - 24,
           "2× pilot from BELOW, 14mm deep:\ntransport latch, #6 × 5/8in", fs=5.6, font=FONT, ha="left")

    # dimensions — overall + per-hole (chained X for the hinge row, X-from-each-side for eyes; row Y)
    draw_dim_h(ax, 0, SHELF_W, -106, f"{fmt_mm(SHELF_W)}", fs=6, font=FONT, above=False)
    draw_dim_v(ax, -96, 0, SHELF_DEPTH, f"{fmt_mm(SHELF_DEPTH)}", fs=6, font=FONT)

    # hinge row (4 holes): chained X so every hole is dimensioned; row Y from the back/hinge edge
    hx = [0] + HINGE_XS + [SHELF_W]
    for a, b in zip(hx[:-1], hx[1:]):
        draw_dim_h(ax, a, b, -34, fmt_mm(b - a), fs=5.2, font=FONT, above=False)
    draw_dim_v(ax, -34, 0, TNUT_HINGE_YD, f"{fmt_mm(TNUT_HINGE_YD)}", fs=5.5, font=FONT)

    # eye holes (2): X inset from each side; row Y from the back edge
    draw_dim_h(ax, 0, EYE_XS[0], int(TNUT_EYE_YD) + 50, f"{fmt_mm(TNUT_EYE_X)}", fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, EYE_XS[1], SHELF_W, int(TNUT_EYE_YD) + 50, f"{fmt_mm(TNUT_EYE_X)}", fs=5.2, font=FONT, above=False)
    draw_dim_v(ax, -62, 0, int(TNUT_EYE_YD), f"{fmt_mm(TNUT_EYE_YD)}", fs=5.5, font=FONT)

    # callouts (right side — front-corner eye tee-nut + lip; hinge row is dimensioned + noted)
    lip_y, lip_lbl_y, back_lbl_y = SHELF_DEPTH / 2, SHELF_DEPTH * 2 / 3, LIP_BACK - SHELF_DEPTH / 6
    leader(ax, EYE_XS[1], TNUT_EYE_YD, SHELF_W + 44, TNUT_EYE_YD,
           f"2× {fmt_dia(EYE_TNUT_HOLE_D)} M8 tee-nut — front corner\n(M8 eye bolt 4843T13 → chain)", fs=6, font=FONT, ha="left")
    leader(ax, SHELF_W + LIP_W, lip_y, SHELF_W + 44, lip_lbl_y,
           f"{fmt_in(LIP_W)} HDPE edge lips, {fmt_mm(SHELF_LIP_EDGE_H)} tall\n(front + ends, on the ply edge)", fs=6, font=FONT, ha="left")
    leader(ax, SHELF_W - SHELF_BACK_LIP_T, LIP_BACK + SHELF_BACK_LIP_T / 2, SHELF_W + 44, back_lbl_y,
           f"{fmt_in(SHELF_BACK_LIP_T)} HDPE back lip on the top,\nbutts the hinge leaf", fs=6, font=FONT, ha="left")

    # datum features — A = back (hinge) edge, B = left edge (referenced in the tolerance block)
    _datum(ax, SHELF_W - 20, 0, "A", 95, 55)
    _datum(ax, 0, SHELF_DEPTH - 55, "B", -62, 0)

    # notes (top — clear of the board + dims)
    draw_notes(ax, [
        f"BOARD FAB — {fmt_mm(SHELF_T)} UV-coated white ply; ply-primary (NO steel frame). Seal all cut edges with G/flex 650 epoxy (panel kit surplus).",
        f"HINGE ROW (back/bottom edge): {fmt_num(TNUT_HINGE_N)}× {fmt_dia(TNUT_HOLE_D)} M6 pronged tee-nut (98965A320) at "
        f"{fmt_mm(TNUT_HINGE_PITCH)} pitch, {fmt_mm(TNUT_MARGIN_X)} side margin — seat from the BACK face.",
        f"Piano hinge 14835A33 (extra-clearance) supplied BLANK — {fmt_in(HINGE_OPEN)} open / {fmt_in(HINGE_LEAF)} leaf. Hinge row sits "
        f"{fmt_mm(TNUT_HINGE_YD)} off the back edge (full ply edge distance; the tee-nut flange seats clear of the edge); drill "
        f"both leaves to this pitch. M6 × {fmt_mm(HINGE_SCREW_L)} 18-8 hex screws into the tee-nuts.",
        f"SPILL LIP (closed tray; HDPE is inert in the splash zone and takes no glue — screws hold it): front + ends = {fmt_in(LIP_W)} × "
        f"{fmt_mm(SHELF_LIP_EDGE_H)} strips (light-trap housing sheet offcut) on the ply EDGE faces, underside flush, {fmt_mm(SHELF_LIP_H)} proud; "
        f"{SHELF_EDGE_LIP_SCREW_N}× #6 × 5/8in rounded-head (91070A252) sideways, {fmt_in(SHELF_EDGE_LIP_BITE)} into the ply edge. Back lip = "
        f"{fmt_in(SHELF_BACK_LIP_T)} × {fmt_mm(SHELF_LIP_H)} HDPE (tray-gutter-shim offcut) on the top, butting the {fmt_in(HINGE_LEAF)} hinge leaf; "
        f"{SHELF_BACK_LIP_SCREW_N}× #8 × 1-1/4in flat-head (90031A201) up through the ply, {fmt_mm(SHELF_BACK_LIP_BITE)} into the lip, on a "
        f"Sikaflex-1a bead. Lip screws ≤ {fmt_mm(SHELF_LIP_SCREW_PITCH)} pitch, {fmt_mm(SHELF_LIP_SCREW_END)} in from each lip end. Front corners: {len(EYE_XS)}× "
        f"{fmt_dia(EYE_TNUT_HOLE_D)} M8 pronged tee-nut (98965A106) for the M8 chain eye bolts "
        f"(4843T13; cut the {fmt_mm(EYE_THREAD_L)} thread to {fmt_mm(SHELF_EYE_CUT_BOARD)}, flush with the ply underside).",
    ], 0, SHELF_DEPTH + 300, spacing=18, fs=6, width=750, wrap=100, font=FONT)

    _tol_block(ax, SHELF_W + 220, SHELF_DEPTH + 300, width=430)

    title_block(ax, "SHEET 4 OF 5", drawing_title="CHEMISTRY PREP SHELF",
                subtitle=f"BOARD FABRICATION — {fmt_mm(SHELF_T)} UV-PLY (cut + tee-nut drill)",
                scale_note="Axes in mm", height=0.08)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "shelf-sheet4.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/shelf-sheet4.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 5 — WALL PLATE + ANCHOR BAR + HINGE CLEAT + PIANO HINGE DRILLING
# ═══════════════════════════════════════════════════════════════════════════════
def sheet5():
    fig, ax = plt.subplots(figsize=(14, 7.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-115, 1830); ax.set_ylim(0, 820)
    ax.set_aspect("equal"); ax.axis("off")

    # ── Hinge cleat + its hinge-backing plate (drawn 1:1-ish, top zone) ──
    cx0, cy0, CL_W, CL_H = 60, 640, CLEAT_L, CLEAT_H
    HS_Y = cy0 + CL_H - HINGE_GAUGE_WALL                     # wall-leaf hinge-screw row, below the fold (top) edge
    M8_Y = cy0 + CLEAT_M8_Z                                          # M8 cleat→backing row: near the bottom, clear of the leaf
    ax.add_patch(Rectangle((cx0, cy0), CL_W, CL_H, fc="white", ec=C_OUT, lw=1.2, zorder=3))
    for x in HINGE_XS:                                        # wall-leaf hinge-screw holes (tapped M6)
        ax.add_patch(Circle((cx0 + x, HS_Y), 3.0, fc="white", ec=C_OUT, lw=0.9, zorder=5))
    for x in HINGE_XS:                                        # M8 cleat→backing bolts (1 per hinge bolt)
        ax.add_patch(Circle((cx0 + x, M8_Y), CLEAT_M8_CLR_D / 2, fc="white", ec=C_OUT, lw=1.1, zorder=5))
    draw_dim_h(ax, cx0, cx0 + CL_W, cy0 - 40, f"{fmt_mm(CL_W)}", fs=6, font=FONT, above=False)
    # per-hole X (hinge-screw row, chained — the M8 cleat bolts share these node positions)
    cx = [0] + HINGE_XS + [SHELF_W]
    for a, b in zip(cx[:-1], cx[1:]):
        draw_dim_h(ax, cx0 + a, cx0 + b, cy0 - 18, fmt_mm(b - a), fs=5.0, font=FONT, above=False)
    # per-hole Y — hinge-screw row 25mm off the fold (top) edge; M8 row off the bottom
    draw_dim_v(ax, cx0 - 16, HS_Y, cy0 + CL_H, f"{fmt_mm(HINGE_GAUGE_WALL)}", fs=5.0, font=FONT)
    draw_dim_v(ax, cx0 - 40, cy0, M8_Y, f"{fmt_mm(M8_Y - cy0)}", fs=5.0, font=FONT)
    leader(ax, cx0 + HINGE_XS[1], HS_Y, cx0 + HINGE_XS[1], cy0 + CL_H + 42,
           f"hinge-screw holes — {TNUT_HINGE_N}× TAPPED M6 (Ø5 tap drill) at {fmt_mm(TNUT_HINGE_PITCH)} (wall leaf → cleat)", fs=5.6, font=FONT, ha="center")
    leader(ax, cx0 + HINGE_XS[-1], M8_Y, cx0 + CL_W + 20, cy0 + 4,
           f"{TNUT_HINGE_N}× {fmt_dia(CLEAT_M8_CLR_D)} clear → TAPPED M8 backing plate", fs=5.6, font=FONT, ha="left")
    ax.text(cx0, cy0 + CL_H + 60, f"HINGE CLEAT — {fmt_in(CLEAT_T)} steel, {fmt_mm(CL_W)} long (the {fmt_in(HINGE_LEAF)} wall leaf bolts to it)",
            fontsize=6.5, color=C_OUT, ha="left", **FONT)

    # ── backing plates (mid zone) ──
    # hinge-backing plate (long)
    hbx, hby, HB_W = 60, 470, CLEAT_L
    ax.add_patch(Rectangle((hbx, hby), HB_W, HB_H, fc="white", ec=C_OUT, lw=1.2, hatch="///", zorder=3))
    for fx in SHELF_FLATS_X:                                 # plate-to-wall fillets, on the wall flats the plate crosses
        for wy in (hby - SHELF_WELD_LEG, hby + HB_H):
            ax.add_patch(Rectangle((hbx + SHELF_X_R - fx - SHELF_WELD_HINGE_L / 2, wy), SHELF_WELD_HINGE_L, SHELF_WELD_LEG, fc=C_WELD, ec=C_WELD, lw=0.8, zorder=6))
    leader(ax, hbx + SHELF_X_R - SHELF_FLATS_X[0], hby + HB_H + 2, hbx + HB_W - 5, hby + HB_H + 18,
           f"WELD {fmt_mm(SHELF_WELD_LEG)} fillet × {fmt_mm(SHELF_WELD_HINGE_L)}, top and bottom, on each wall flat ({len(SHELF_FLATS_X)})", color=C_WELD, fs=5.6, font=FONT, ha="right")
    rel_y = HB_H / 2 + (HS_Y - M8_Y)                         # wall-leaf screw row, projected from the cleat through the shared M8 row
    for x in HINGE_XS:
        ax.add_patch(Circle((hbx + x, hby + HB_H / 2), 5, fc="white", ec=C_OUT, lw=1.1, zorder=5))
        ax.add_patch(Circle((hbx + x, hby + rel_y), HINGE_RELIEF_D / 2, fc="white", ec=C_OUT, lw=0.9, zorder=5))
    assert HB_H - rel_y >= 1.25 * HINGE_RELIEF_D
    draw_dim_v(ax, hbx + HB_W + 14, hby + rel_y, hby + HB_H, fmt_mm(HB_H - rel_y), fs=5.0, font=FONT, right=True)
    draw_dim_h(ax, hbx, hbx + HB_W, hby - 40, f"{fmt_mm(HB_W)}", fs=6, font=FONT, above=False)
    draw_dim_v(ax, hbx - 14, hby, hby + HB_H, f"{fmt_mm(HB_H)}", fs=5.5, font=FONT)
    # per-hole X (M8 row, chained — 1 per hinge bolt) + Y (row centered in the plate)
    bx = [0] + HINGE_XS + [HB_W]
    for a, b in zip(bx[:-1], bx[1:]):
        draw_dim_h(ax, hbx + a, hbx + b, hby - 18, fmt_mm(b - a), fs=5.0, font=FONT, above=False)
    draw_dim_v(ax, hbx - 40, hby, hby + HB_H / 2, f"{fmt_mm(HB_H / 2)}", fs=5.0, font=FONT)
    ax.text(hbx, hby + HB_H + 36, f"HINGE-BACKING PLATE — {fmt_in(BACKING_T)}; {TNUT_HINGE_N}× TAPPED M8, {TNUT_HINGE_N}× {fmt_dia(HINGE_RELIEF_D)} thru",
            fontsize=6.2, color=C_OUT, ha="left", **FONT)

    # chain-anchor bar, welded on the hinge plate's two wall flats
    abx, aby = hbx + HB_W + 110, hby
    eyes = [(SHELF_ANCHOR_L - SHELF_W) / 2 + x for x in EYE_XS]
    lb_w, lb_h = SHELF_LATCH_BLOCK
    taps = [(SHELF_ANCHOR_L - SHELF_W) / 2 + SHELF_X_R - SHELF_LATCH_X + q * (lb_w / 2 - SHELF_LATCH_SCREW_IN) for q in (-1, 1)]
    tap_y = SHELF_LATCH_BLOCK_Z + lb_h / 2 - (STAY_Z - SHELF_ANCHOR_H / 2)
    ends = sorted([0, *eyes, *taps, SHELF_ANCHOR_L])
    ax.add_patch(Rectangle((abx, aby), SHELF_ANCHOR_L, SHELF_ANCHOR_H, fc="white", ec=C_OUT, lw=1.2, hatch="///", zorder=3))
    for x in eyes:
        ax.add_patch(Circle((abx + x, aby + SHELF_ANCHOR_H / 2), 5, fc="white", ec=C_OUT, lw=1.1, zorder=5))
    for x in taps:
        ax.add_patch(Circle((abx + x, aby + tap_y), 3, fc="white", ec=C_OUT, lw=1.0, zorder=5))
    draw_dim_v(ax, abx + SHELF_ANCHOR_L + 14, aby, aby + tap_y, fmt_mm(tap_y), fs=5.0, font=FONT, right=True)
    for a, b in zip(ends, ends[1:]):
        draw_dim_h(ax, abx + a, abx + b, aby - 18, fmt_mm(b - a), fs=5.0, font=FONT, above=False)
    draw_dim_h(ax, abx, abx + SHELF_ANCHOR_L, aby - 40, fmt_mm(SHELF_ANCHOR_L), fs=6, font=FONT, above=False)
    draw_dim_v(ax, abx - 16, aby, aby + SHELF_ANCHOR_H / 2, fmt_mm(SHELF_ANCHOR_H / 2), fs=5.0, font=FONT)
    draw_dim_v(ax, abx - 40, aby, aby + SHELF_ANCHOR_H, fmt_mm(SHELF_ANCHOR_H), fs=5.5, font=FONT)
    welds = [abx + (SHELF_ANCHOR_L - SHELF_W) / 2 + SHELF_X_R - fx for fx in SHELF_FLATS_X]
    for x in welds:
        for wy in (aby - SHELF_WELD_LEG, aby + SHELF_ANCHOR_H):
            ax.add_patch(Rectangle((x - SHELF_WELD_HINGE_L / 2, wy), SHELF_WELD_HINGE_L, SHELF_WELD_LEG, fc=C_WELD, ec=C_WELD, lw=0.8, zorder=6))
    leader(ax, max(welds), aby + SHELF_ANCHOR_H + 2, max(welds) + 60, aby + SHELF_ANCHOR_H + 18,
           f"WELD {fmt_mm(SHELF_WELD_LEG)} fillet × {fmt_mm(SHELF_WELD_HINGE_L)}, top and bottom,\non each wall flat ({len(SHELF_FLATS_X)})", color=C_WELD, fs=5.6, font=FONT, ha="left")
    leader(ax, abx + eyes[-1], aby + SHELF_ANCHOR_H / 2, abx + SHELF_ANCHOR_L + 40, aby + SHELF_ANCHOR_H * 5 / 8,
           f"TAPPED M8 — chain eye bolt,\nthread cut to {fmt_mm(SHELF_EYE_CUT_WALL)}", fs=5.6, font=FONT, ha="left")
    ax.text(abx, aby + SHELF_ANCHOR_H + 44, f"CHAIN-ANCHOR BAR ×1 — {fmt_in(BACKING_T)} steel; {SHELF_STAY_N}× TAPPED M8, {len(taps)}× TAPPED M6 (latch block)", fontsize=6.2, color=C_OUT, ha="left", **FONT)

    # transport latch's keeper block
    lx, ly = abx + 200, 690
    bore, deep = SHELF_LATCH_BORE
    ax.add_patch(Rectangle((lx, ly), lb_w, lb_h, fc="white", ec=C_OUT, lw=1.2, zorder=3))
    kx = [lb_w / 2 + q * DRAW_LATCH["keep_x"] for q in (-1, 1)]
    for x in (SHELF_LATCH_SCREW_IN, lb_w - SHELF_LATCH_SCREW_IN):
        ax.add_patch(Circle((lx + x, ly + lb_h / 2), bore / 2, fc="white", ec=C_OUT, lw=0.8, zorder=5))
        ax.add_patch(Circle((lx + x, ly + lb_h / 2), HINGE_DRILL_D / 2, fc="white", ec=C_OUT, lw=0.9, zorder=6))
    for x in kx:
        ax.add_patch(Circle((lx + x, ly + SHELF_LATCH_KEEPER_UP), FASTENERS["91070A252"]["d"] / 2, fc="white", ec=C_OUT, lw=0.8, zorder=5))
    draw_dim_h(ax, lx, lx + lb_w, ly - 18, fmt_mm(lb_w), fs=5.0, font=FONT, above=False)
    draw_dim_v(ax, lx - 14, ly, ly + lb_h, fmt_mm(lb_h), fs=5.0, font=FONT)
    leader(ax, lx + lb_w - SHELF_LATCH_SCREW_IN, ly + lb_h / 2, lx + lb_w + 30, ly + lb_h - 4,
           f"2× Ø6.6 thru, {fmt_mm(SHELF_LATCH_SCREW_IN)} from each end, mid height,\n{fmt_dia(bore)} × {fmt_mm(deep)} DEEP round each", fs=5.6, font=FONT, ha="left")
    leader(ax, lx + kx[1], ly + SHELF_LATCH_KEEPER_UP, lx + lb_w + 30, ly - 14,
           f"2× pilot, 14mm deep, {fmt_mm(round(kx[1] - kx[0], 1))} apart about the middle,\n{fmt_mm(SHELF_LATCH_KEEPER_UP)} up: the latch's keeper, #6 × 5/8in", fs=5.6, font=FONT, ha="left")
    ax.text(lx, ly + lb_h + 30, f"LATCH BLOCK ×1 — two {fmt_mm(SHELF_T)} plywood layers glued, planed to {fmt_mm(round(SHELF_FOLD_YD - SHELF_BACKING_T - 0.01, 1))}", fontsize=6.2, color=C_OUT, ha="left", **FONT)

    # ── piano hinge drilling (blank 14835A33 extra-clearance, opened flat — bottom zone) ──
    HX0, HY0 = 60, 285                               # strip left x (aligned with the cleat + backing plate), pin-line y
    ax.text(HX0, HY0 + 74, "PIANO HINGE DRILLING — blank 14835A33 extra-clearance, opened flat (drill BOTH leaves)",
            fontsize=6.5, color=C_OUT, ha="left", **FONT)
    ax.add_patch(Rectangle((HX0, HY0 - HINGE_LEAF), SHELF_W, HINGE_OPEN, fc="white", ec=C_OUT, lw=1.4, zorder=3))
    ax.add_patch(Rectangle((HX0, HY0 - HINGE_BARREL / 2), SHELF_W, HINGE_BARREL, fc="#EDEDED", ec="none", zorder=4))
    ax.plot([HX0, HX0 + SHELF_W], [HY0, HY0], color=C_OUT, lw=0.8, ls=(0, (5, 3)), zorder=5)
    for x in HINGE_XS:
        ax.add_patch(Circle((HX0 + x, HY0 + HINGE_GAUGE), HINGE_DRILL_D / 2, fc="white", ec=C_OUT, lw=1.1, zorder=6))
        ax.add_patch(Circle((HX0 + x, HY0 - HINGE_GAUGE_WALL), HINGE_DRILL_D / 2, fc="white", ec=C_OUT, lw=1.1, zorder=6))
    leader(ax, HX0 + HINGE_XS[-1], HY0 + HINGE_GAUGE, HX0 + SHELF_W + 24, HY0 + HINGE_LEAF + 8,
           "SHELF LEAF → board tee-nut row (Sheet 4)", fs=5.8, font=FONT, ha="left")
    leader(ax, HX0 + HINGE_XS[-1], HY0 - HINGE_GAUGE_WALL, HX0 + SHELF_W + 24, HY0 - HINGE_LEAF - 8,
           "WALL LEAF → the cleat holes (above)", fs=5.8, font=FONT, ha="left")
    leader(ax, HX0 + HINGE_XS[1], HY0 + HINGE_GAUGE, HX0 + HINGE_XS[1], HY0 + HINGE_LEAF + 14,
           f"{fmt_dia(HINGE_DRILL_D)} clear (M6), both leaves", fs=5.8, font=FONT, ha="center")
    hx = [0] + HINGE_XS + [SHELF_W]
    for a, b in zip(hx[:-1], hx[1:]):
        draw_dim_h(ax, HX0 + a, HX0 + b, HY0 - HINGE_LEAF - 16, fmt_mm(b - a), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, HX0, HX0 + SHELF_W, HY0 - HINGE_LEAF - 38, f"{fmt_mm(SHELF_W)} (3ft stock, cut)", fs=5.8, font=FONT, above=False)
    draw_dim_v(ax, HX0 - 34, HY0 - HINGE_LEAF, HY0 + HINGE_LEAF, f"{fmt_stock(HINGE_OPEN)} open", fs=5.2, font=FONT)
    draw_dim_v(ax, HX0 - 62, HY0, HY0 + HINGE_GAUGE, f"{fmt_mm(HINGE_GAUGE)}", fs=5.0, font=FONT, perpendicular=True)
    draw_dim_v(ax, HX0 - 62, HY0 - HINGE_GAUGE_WALL, HY0, f"{fmt_mm(HINGE_GAUGE_WALL)}", fs=5.0, font=FONT, perpendicular=True)
    draw_notes(ax, [
        f"HINGE DRILLING — drill BOTH leaves {TNUT_HINGE_N}× at {fmt_mm(TNUT_HINGE_PITCH)} pitch, "
        f"{fmt_mm(TNUT_MARGIN_X)} margin. Off the pin line: {fmt_mm(HINGE_GAUGE)} on the shelf leaf, {fmt_mm(HINGE_GAUGE_WALL)} on the wall leaf, so its screw heads clear the board. Shelf leaf → board "
        "tee-nuts (Sheet 4); wall leaf → the tapped cleat above.",
        f"M6 × {fmt_mm(HINGE_SCREW_L)} 18-8 hex screws on both leaves; on the wall leaf no washer — the tip ends {fmt_mm(-SHELF_HINGE_TAIL)} inside the {fmt_dia(HINGE_RELIEF_D)} relief hole in the backing plate (welded to the wall crests), so nothing stands behind it. "
        f"Open {fmt_in(HINGE_OPEN)} / leaf {fmt_in(HINGE_LEAF)} / barrel {HINGE_BARREL_IN:.3f}in (extra-clearance). "
        "Deburr; keep the knuckle clear.",
    ], 20, HY0 - HINGE_LEAF - 90, spacing=17, fs=6, width=1000, wrap=120, font=FONT)

    _tol_block(ax, 1085, 345, width=550)

    title_block(ax, "SHEET 5 OF 5", drawing_title="CHEMISTRY PREP SHELF",
                subtitle="WALL PLATE + ANCHOR BAR + HINGE CLEAT + PIANO HINGE DRILLING",
                scale_note="Axes in mm · 1:1", height=0.07)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "shelf-sheet5.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/shelf-sheet5.png saved")


if __name__ == "__main__":
    print("Generating chemistry prep shelf diagrams (fold-down)...")
    sheet1(); sheet2(); sheet3(); sheet4(); sheet5()
    print("Done.")
