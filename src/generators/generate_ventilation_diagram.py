#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_ventilation_diagram.py
TBS-001  Ventilation System — two drawing sheets.

Sheet 1: Ventilation system — container longitudinal section
Sheet 2: Fan & baffle duct — assembly section
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import math
import os
from tbs_constants import FAN_A_EXT_FRAME, FAN_A_BOX_D, FAN_A_BOX_T, FAN_A_BOX_FACE, FAN_A_BOX_TEK, LOUVRE_W, LOUVRE_T, LOUVRE_CUT_W, LOUVRE_CUT_H, LOUVRE_STUD_PX, LOUVRE_STUD_PZ, LOUVRE_STUD_D, LOUVRE_STUD_L, LOUVRE_HOOD, LOUVRE_FILTER_D
from tbs_constants import FASTENERS, SMS14_D, SMS14_CLR_D
from tbs_constants import DUCT_SHEET_T, DUCT_LIP_W, DUCT_LIP_HALF, DUCT_LIP_NOTCH, DUCT_LIP_SCR_R, DUCT_LIP_SCR_P, DUCT_LIP_SCR_L, DUCT_LIP_WASHER_N, DUCT_LIP_WASHER_T, DUCT_LIP_THREAD, FAN_WALL_LEG_T
from tbs_constants import FAN_ADAPTER_T, PANEL_FAN_PLY_T, LOUVRE_H, FAN_B_ADAPT_W, FAN_B_ADAPT_H, FAN_B_ADAPT_T, FAN_B_ADAPT_SCR_Y, FAN_B_ADAPT_SCR_L, LOUVRE_STUD_TRIM, FAN_B_POCKET_D, FAN_B_POCKET_DEPTH, LOUVRE_NUT_AF, LOUVRE_NUT_H
from tbs_constants import (
    C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL,
    FAN_DIAM, DUCT_DEPTH, FAN_B_DUCT_DEPTH, FAN_B_MARGIN, DUCT_HEIGHT,
    EVAP_DUCT_Z, EVAP_DUCT_X, EVAP_DUCT_D, C_HGT, C_LEN, WALL_T,
    EVAP_BOX_X0, EVAP_BOX_X1, EVAP_BOX_Z0, EVAP_BOX_Z1, EVAP_BOX_D, EVAP_BOX_T, EVAP_BAFFLE_YD, EVAP_BAFFLE_GAP,
    EVAP_SEAT_L, EVAP_COUPLING_L, EVAP_BOX_YD0, EVAP_BOX_FRONT_YD, EVAP_BOX_FLANGE, EVAP_WALL_BAR_T, EVAP_WALL_BAR_W,
    EVAP_WALL_BAR_L, EVAP_WALL_BOLT_DX, EVAP_WALL_BOLT_D, EVAP_WALL_BOLT_L, EVAP_WALL_WASHER_T, EVAP_WALL_BOLT_TAIL,
    EVAP_STUB_OD, EVAP_STUB_RECESS, EVAP_STUB_L, EVAP_PLATE_HOLE_D, EVAP_WALL_HOLE_D, CONTAINER_CORRUGATION_DEPTH,
    DIAGRAMS_DIR,
    SWUNG_DOOR_CLEARANCE_MM,
)
from ibc_frame_cutlist import SCREW_CLR
from tbs_drawing import draw_dim_h, draw_dim_v, draw_rect, leader, draw_notes, LBL_BG, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock, wood_screw_shank
from tbs_title_block import title_block
from tbs_constants import C_WID, FAN_B_H, FAN_B_YD, FAN_A_MARGIN, SWING_LOCK_DEG, cone_left
from tbs_constants import C_WOOD, FAN_A_H, DIAGRAM_DPI, RAIL_X_L, FAN_HOLE_SP, FAN_HOLE_PAIR_DX, FAN_HOLE_PAIR_SP, FAN_HOLE_PAIR_X, FAN_HOLES, FASTENERS, FAN_FLANGE_T, FAN_DRAW_W, FAN_CFM, FAN_BODY_D, FAN_FRAME_W, FAN_FRAME_H, FAN_VENTURI_D

# ── Local palette (not in tbs_constants — specific to this diagram) ──────────
C_SOLAR = "#D4EDDA"   # evap cooler fill
C_GND   = "#2C5F2E"
C_PIPE  = "#6C757D"
C_VEST  = "#EEF5EE"   # vestibule interior
TITLE_COL = "#0F2D5E"


LIP_DRAW_T = 2.5       # the 0.85mm duct lip, drawn thick enough to see at the sheet's scale
DUCT_SCR, DUCT_WASHER = FASTENERS["92005A218"], FASTENERS["91166A230"]
DUCT_SCREW_EXAG = 4    # enlarged duct-screw detail


def draw_duct_lip(ax, x, zc):
    """The duct's wall end turned out on its flange, both sides of the section; `x` = the flange's interior face."""
    for s in (-1, 1):
        draw_rect(ax, x, min(zc + s * DUCT_HEIGHT / 2, zc + s * (DUCT_HEIGHT / 2 + DUCT_LIP_W)), LIP_DRAW_T, DUCT_LIP_W, fc=C_STEEL, lw=0.7, zorder=6.5)


def draw_duct_screw_detail(ax, x0, z0):
    """Section through one duct screw, enlarged; (x0, z0) = the flange's wall face on the screw's axis."""
    e = lambda mm: mm * DUCT_SCREW_EXAG
    L, T, w = FAN_WALL_LEG_T, DUCT_SHEET_T, DUCT_LIP_WASHER_T
    at_duct = DUCT_HEIGHT / 2 - DUCT_LIP_SCR_R                              # duct inside face from the screw's axis
    d, hd, hh, od = DUCT_SCR["d"], DUCT_SCR["head_d"], DUCT_SCR["head_h"], DUCT_WASHER["od"]
    zb, zh = z0 - e(1.25 * hd), e(2.25 * hd)
    draw_rect(ax, x0 - e(hh), zb, e(hh), zh, fc="#D9D9D9", lw=0.8, zorder=4)             # what it stands on
    draw_rect(ax, x0, zb, e(L), zh, fc=C_ALUM, lw=1.2, zorder=5)
    draw_rect(ax, x0 + e(L), z0 + e(at_duct), e(T), e(DUCT_LIP_W), fc=C_STEEL, lw=0.9, zorder=6)
    draw_rect(ax, x0 + e(L), z0 + e(at_duct), e(DUCT_LIP_W), e(T), fc=C_STEEL, lw=0.9, zorder=6)
    for i in range(DUCT_LIP_WASHER_N):
        draw_rect(ax, x0 + e(L + T + i * w), z0 - e(od / 2), e(w), e(od), fc="#D8DCE0", lw=0.7, zorder=7)
    seat = L + T + DUCT_LIP_WASHER_N * w
    draw_rect(ax, x0 + e(seat - DUCT_LIP_SCR_L), z0 - e(d / 2), e(DUCT_LIP_SCR_L), e(d), fc="#8A8F98", lw=0.8, zorder=8)
    draw_rect(ax, x0 + e(seat), z0 - e(hd / 2), e(hh), e(hd), fc=C_STEEL, lw=0.9, zorder=9)
    ax.text(x0 + e(4), z0 + e(9.5), "DUCT SCREW, BOTH FANS (4:1)", ha="center", va="bottom", fontsize=9.0, color=TITLE_COL, fontweight="bold", zorder=10)
    _leader(ax, x0 + e(seat + 2), z0 + e(2), x0 + e(24), z0 + e(6), f"M4×{fmt_mm(DUCT_LIP_SCR_L)} pan head + {DUCT_LIP_WASHER_N} washers")
    _leader(ax, x0 + e(2.5), z0 + e(-1), x0 + e(-19), z0 + e(3), f"tapped M4 right through\nthe {fmt_in(L)} flange: {fmt_mm(round(DUCT_LIP_THREAD, 1))} of\nthread, tip short of the wall")
    _leader(ax, x0 + e(L + 8), z0 + e(at_duct), x0 + e(22), z0 + e(-13), f"duct wall ({fmt_mm(DUCT_SHEET_T)}) turned out\n{fmt_mm(DUCT_LIP_W)}, sealant behind it")


def _leader(ax, x_tip, y_tip, x_txt, y_txt, label, *, fs=7.5):
    """tbs_drawing.leader with this set's defaults: centered label, arrowhead, 0.9 line, drawn on top."""
    leader(ax, x_tip, y_tip, x_txt, y_txt, label, fs=fs, color=C_OUT, ha="center", va="center",
           arrow_style="->", lw=0.9, zorder=10)


def draw_bolt(ax, cx, cz, length, *, d=10, vertical=True, head=-1, end="nut", csk=False, wall=None, zb=10):
    """Bolt in section — the shared project convention (cf. lighttrap draw_bolt): a filled shank with a
    wider HEAD at the `head` end and, at the far end, a hex NUT / rivet-nut / tapped thread. cx,cz = shank
    mid; `length` = grip along the axis; d = nominal Ø (drawn TO SCALE in mm). head = -1 → head at the
    −axis end; +1 → +axis end. end: 'nut' hex nut · 'rivnut' flanged threaded insert spanning `wall` ·
    'tapped' into a tapped hole (no nut) · 'point' a wood screw (threaded shank tapering to a point)."""
    SHK, HN = "#8A8F98", C_STEEL
    hh, hw = d * 0.6, d * 1.9                              # head/nut along-axis / across
    g = length / 2

    def rect(u0, u1, v0, v1, **kw):
        if vertical:
            ax.add_patch(mpatches.Rectangle((cx + v0, cz + u0), v1 - v0, u1 - u0, **kw))
        else:
            ax.add_patch(mpatches.Rectangle((cx + u0, cz + v0), u1 - u0, v1 - v0, **kw))

    def pmap(u, v):
        return (cx + v, cz + u) if vertical else (cx + u, cz + v)
    hu = -g if head < 0 else g
    fu = g if head < 0 else -g
    if end == "point":
        wood_screw_shank(ax, pmap, hu, fu, d, fc=SHK, zorder=zb)
    else:
        rect(-g, g, -d / 2, d / 2, fc=SHK, ec=C_OUT, lw=0.8, zorder=zb)                    # shank
    rect(hu - (hh if head < 0 else 0), hu + (0 if head < 0 else hh), -hw / 2, hw / 2,
         fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)                                           # protruding hex head
    if end == "nut":
        rect(fu - (0 if head < 0 else hh), fu + (hh if head < 0 else 0), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)                                       # hex nut
    elif end == "rivnut":
        RN = "#A8763A"
        into = 1 if head < 0 else -1
        wt = wall if wall is not None else hh
        hp = fu + into * wt
        rect(fu, hp, -hw * 0.44, hw * 0.44, fc=RN, ec=C_OUT, lw=0.8, zorder=zb + 1)        # barrel (spans the wall)
        rect(fu, hp, -d * 0.48, d * 0.48, fc=SHK, ec="none", zorder=zb + 2)                # bolt threaded into it
        HWr, HHr = d * 0.95, d * 0.42
        dome = [pmap(hp, HWr)]
        for kk in range(13):
            a = math.pi * (0.5 - kk / 12.0)
            dome.append(pmap(hp + into * HHr * math.cos(a), HWr * math.sin(a)))
        dome.append(pmap(hp, -HWr))
        ax.add_patch(mpatches.Polygon(dome, closed=True, fc=RN, ec=C_OUT, lw=0.9, zorder=zb + 3))


def tek_screw(ax, cx, cz, length, *, d=5, head=-1, zb=11):
    """Self-drilling TEK screw in section (horizontal): small hex/washer head at the `head` end + a
    tapered self-drill point at the far end. d = nominal Ø (M5 ~ to scale)."""
    SHK = "#8A8F98"
    g = length / 2
    hu = -g if head < 0 else g
    ftip = g if head < 0 else -g
    into = 1 if head < 0 else -1
    ax.add_patch(mpatches.Rectangle((cx - g, cz - d / 2), length, d, fc=SHK, ec=C_OUT, lw=0.6, zorder=zb))  # shank
    ax.add_patch(mpatches.Rectangle((cx + hu - (d * 1.7 if head < 0 else 0), cz - d * 0.9),                 # washer/hex head
                                    d * 1.7, d * 1.8, fc=C_STEEL, ec=C_OUT, lw=0.7, zorder=zb + 1))
    ax.add_patch(mpatches.Polygon([(cx + ftip, cz - d / 2), (cx + ftip, cz + d / 2),                        # drill point
                                   (cx + ftip + into * d * 1.2, cz)], closed=True, fc=SHK, ec=C_OUT, lw=0.5, zorder=zb))




# ─────────────────────────────────────────────────────────────────────────────
# SHEET 1 — Ventilation System
# Longitudinal container section (schematic, not to scale)
# Fan positions, cross-ventilation path, evap cooler, cable trunking
# ─────────────────────────────────────────────────────────────────────────────

def draw_sheet1():
    W, H = 600, 325                 # sheet mm (the 24 × 13in figure ≈ 610 × 330mm, so ~1:1 paper mm)
    fig, ax = plt.subplots(figsize=(24.0, 13.0), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    ax.text(W/2, H - 9.5,
            "VENTILATION SYSTEM — CONTAINER LONGITUDINAL SECTION",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=TITLE_COL)
    ax.text(W/2, H - 17.5,
            "TBS-001  ·  Longitudinal section (schematic, not to scale)  ·  "
            "Fan positions, cross-ventilation path, evap cooler  ·  "
            "Baffle duct assembly detail — see Sheet 2",
            ha="center", va="center", fontsize=8.0, color=C_DIM)

    # ── LEFT HALF: Container longitudinal section ────────────────────────────
    # Schematic box representing the container interior
    CX, CY = 45, 100       # container interior bottom-left
    CW, CH = 500, 175      # container interior drawing dimensions (schematic)
    WT = 8.75              # wall thickness (schematic)

    # Container shell
    draw_rect(ax, CX, CY, CW, CH, fc="#F2F2EE", lw=2.5, zorder=2)
    # Hatched walls
    for rx, ry, rw, rh in [
        (CX,       CY,      CW, WT),            # floor
        (CX,       CY+CH-WT, CW, WT),           # ceiling
        (CX,       CY+WT,   WT, CH-2*WT),       # left wall (image plane end)
        (CX+CW-WT, CY+WT,   WT, CH-2*WT),      # right wall (door/vestibule end)
    ]:
        draw_rect(ax, rx, ry, rw, rh, fc=C_STEEL, lw=0.5, zorder=3)

    # Interior label
    ax.text(CX + CW/2, CY + CH/2,
            f"CONTAINER INTERIOR\n{fmt_mm(C_LEN)} long × {fmt_mm(C_WID)} wide",
            ha="center", va="center", fontsize=9.0, color=C_DIM,
            style="italic", zorder=3)

    # ── EXHAUST FAN A (left end wall — far / IBC end, compact axial panel fan, high position) ──
    # Both fans are identical: Orion OD172SAP-12HHB, 172 × 150 × 51mm.
    # Same part, same mounting flange, same baffle duct — simplified procurement.
    PF_T  = 4      # fan body thickness, sheet mm (51mm real, schematic)
    R_PF  = 9.5    # fan impeller radius (Ø144.5 venturi real, schematic)
    BD_W  = 20     # baffle duct schematic depth
    FA_Y  = CY + CH - WT - CH * 0.18    # high position (sealed-end corridor, above X1)

    # Baffle duct box — between interior face of left wall and panel fan
    bd_a_x0 = CX + WT                      # right edge of left wall = duct left face
    draw_rect(ax, bd_a_x0, FA_Y - 10, BD_W, 20, fc="#D8E8D8", lw=0.9, zorder=5)
    ax.text(bd_a_x0 + BD_W / 2, FA_Y, "BAFFLE\nDUCT",
            ha="center", va="center", fontsize=5.5, color=C_DIM, zorder=6)

    # Grille indicator — tinted strip in left wall exterior face
    draw_rect(ax, CX, FA_Y - 10, WT, 20, fc="#A8D8B0", lw=0.7, zorder=5)
    ax.text(CX + WT / 2, FA_Y, "G", ha="center", va="center",
            fontsize=6.0, color=C_GND, fontweight="bold", zorder=6)

    # Panel fan body — thin rectangle immediately right of baffle duct
    FA_X   = bd_a_x0 + BD_W + PF_T / 2    # fan center (impeller plane)
    pf_a_x0 = bd_a_x0 + BD_W              # left face of panel fan
    draw_rect(ax, pf_a_x0, FA_Y - R_PF - 2, PF_T, (R_PF + 2) * 2,
              fc=C_ALUM, lw=1.5, zorder=5)
    # fan EDGE-ON (axis horizontal, along the airflow): centerline + motor hub +
    # pitched impeller blades + ID. (Was a face-on circle, which read vertical-axis.)
    ax.plot([pf_a_x0 - 2, pf_a_x0 + PF_T + 2], [FA_Y, FA_Y],
            color=C_CL, lw=0.7, ls=(0, (4, 3)), zorder=6)
    draw_rect(ax, FA_X - PF_T * 0.32, FA_Y - R_PF * 0.26, PF_T * 0.64, R_PF * 0.52,
              fc=C_STEEL, lw=0.8, zorder=7)
    for sgn in (-1, 1):
        ax.plot([pf_a_x0 + PF_T * 0.30, pf_a_x0 + PF_T * 0.70],
                [FA_Y + sgn * R_PF * 0.30, FA_Y + sgn * R_PF * 0.80],
                color=C_DIM, lw=1.0, alpha=0.5, zorder=6)
    ax.text(FA_X, FA_Y + R_PF + 4, "A", ha="center", va="bottom",
            fontsize=8.5, fontweight="bold", color=C_OUT, zorder=7, bbox=LBL_BG)

    # Airflow: container → fan → baffle → grille → exterior left (leftward, out)
    ax.annotate("", xy=(CX - 15, FA_Y),
                xytext=(CX, FA_Y),
                arrowprops=dict(arrowstyle="-|>", color="#D32F2F", lw=2.5), zorder=7)
    ax.text(CX - 20, FA_Y, "HOT AIR\nOUT",
            ha="left", va="center", fontsize=8.0, color="#D32F2F", fontweight="bold")
    # Short interior collection arrow from container into fan
    ax.annotate("", xy=(pf_a_x0 + PF_T + 1.25, FA_Y),
                xytext=(pf_a_x0 + PF_T + 16.25, FA_Y),
                arrowprops=dict(arrowstyle="-|>", color="#D32F2F", lw=1.2, alpha=0.6), zorder=6)

    _leader(ax, FA_X, FA_Y - R_PF, FA_X + 35, FA_Y - 55, f"Cct A  |  Orion OD172SAP-12HHB axial fan\n{FAN_FRAME_W}×{FAN_FRAME_H}×{fmt_mm(FAN_BODY_D)} · 10A / 12 AWG / {FAN_DRAW_W:g}W / {FAN_CFM} CFM", fs=7.5)
    _leader(ax, FA_X, FA_Y - R_PF, FA_X + 30, FA_Y - 25, f"HIGH POSITION\n{fmt_mm(FAN_A_H)} AFF", fs=7.5)

    # ── INTAKE FAN B (right end wall — cargo door panel, identical compact axial panel fan, low position)
    # Same fan, duct, and mounting as Fan A.
    FB_Y  = CY + WT + CH * 0.18   # low position

    # Baffle duct box — between interior face of right wall and panel fan
    bd_b_x0 = CX + CW - WT - BD_W     # left edge of baffle duct box
    draw_rect(ax, bd_b_x0, FB_Y - 10, BD_W, 20, fc="#D8E8D8", lw=0.9, zorder=5)
    ax.text(bd_b_x0 + BD_W / 2, FB_Y, "BAFFLE\nDUCT",
            ha="center", va="center", fontsize=5.5, color=C_DIM, zorder=6)

    # Grille indicator — tinted strip in right wall exterior face
    draw_rect(ax, CX + CW - WT, FB_Y - 10, WT, 20, fc="#A8D8B0", lw=0.7, zorder=5)
    ax.text(CX + CW - WT / 2, FB_Y, "G", ha="center", va="center",
            fontsize=6.0, color=C_GND, fontweight="bold", zorder=6)

    # Panel fan body — thin rectangle immediately left of baffle duct
    FB_X  = bd_b_x0 - PF_T / 2           # fan center (impeller plane)
    pf_x0 = bd_b_x0 - PF_T               # left face of panel fan
    draw_rect(ax, pf_x0, FB_Y - R_PF - 2, PF_T, (R_PF + 2) * 2,
              fc=C_ALUM, lw=1.5, zorder=5)
    # Impeller circle on face
    # fan EDGE-ON (axis horizontal) — matches Fan A, Sheet 2, and the 3D model
    ax.plot([pf_x0 - 2, pf_x0 + PF_T + 2], [FB_Y, FB_Y],
            color=C_CL, lw=0.7, ls=(0, (4, 3)), zorder=6)
    draw_rect(ax, FB_X - PF_T * 0.32, FB_Y - R_PF * 0.26, PF_T * 0.64, R_PF * 0.52,
              fc=C_STEEL, lw=0.8, zorder=7)
    for sgn in (-1, 1):
        ax.plot([pf_x0 + PF_T * 0.30, pf_x0 + PF_T * 0.70],
                [FB_Y + sgn * R_PF * 0.30, FB_Y + sgn * R_PF * 0.80],
                color=C_DIM, lw=1.0, alpha=0.5, zorder=6)
    ax.text(FB_X, FB_Y + R_PF + 4, "B", ha="center", va="bottom",
            fontsize=8.5, fontweight="bold", color=C_OUT, zorder=7, bbox=LBL_BG)

    # Airflow: exterior right → grille → baffle → fan (leftward into container)
    ax.annotate("", xy=(CX + CW , FB_Y),
                xytext=(CX + CW + 15, FB_Y),
                arrowprops=dict(arrowstyle="-|>", color=C_CL, lw=2.5), zorder=7)
    ax.text(CX + CW + 20, FB_Y, "OUTSIDE\nAIR IN",
            ha="right", va="center", fontsize=8.0, color=C_CL, fontweight="bold")
    # Short interior distribution arrow from fan into container
    ax.annotate("", xy=(pf_x0 - 16.25, FB_Y),
                xytext=(pf_x0 - 1.25, FB_Y),
                arrowprops=dict(arrowstyle="-|>", color=C_CL, lw=1.2, alpha=0.6), zorder=6)

    _leader(ax, FB_X, FB_Y + R_PF, FB_X - 50, FB_Y + 55, f"Cct B  |  Orion OD172SAP-12HHB axial fan\n{FAN_FRAME_W}×{FAN_FRAME_H}×{fmt_mm(FAN_BODY_D)} · 10A / 12 AWG (16 AWG swing flex) / {FAN_DRAW_W:g}W / {FAN_CFM} CFM\n{fmt_mm(round(cone_left(FAN_B_YD) - DUCT_DEPTH - FAN_BODY_D))} clear of the cone at Yd {fmt_mm(FAN_B_YD)}", fs=7.5)
    _leader(ax, FB_X, FB_Y + R_PF, FB_X - 30, FB_Y + 25, f"LOW POSITION\n{fmt_mm(FAN_B_H)} AFF", fs=7.5)

    # ── EVAP COOLER (ground-placed outside, pinhole wall at X=EVAP_DUCT_X=1000mm) ──
    # Left wall = far end (X=5893), right wall = door end (X=0).
    # X=EVAP_DUCT_X(1000) → fraction from left = (C_LEN-1000)/C_LEN ≈ 0.83
    # Cooler sits on ground outside; flex duct connects to baffled wall stub.
    EC_WALL_X = CX + CW * ((C_LEN - EVAP_DUCT_X) / C_LEN)
    # Duct penetrates HIGH on the wall face at Z=EVAP_DUCT_Z (not the floor).
    ec_z = CY + WT + (CH - 2 * WT) * (EVAP_DUCT_Z / C_HGT)   # high penetration Z
    # Baffled duct stub on the wall face, high up — Ø200 duct seen end-on (round).
    ax.add_patch(mpatches.Circle((EC_WALL_X, ec_z), 5,
                                 fc="#A8D8B0", ec=C_OUT, lw=1.2, zorder=6))
    ax.add_patch(mpatches.Circle((EC_WALL_X, ec_z), 3,
                                 fc="none", ec=C_OUT, lw=0.7, zorder=7))   # bore
    # Cooler box — outside, on the ground (below the container floor).
    EC_W, EC_H = 32.5, 16.25
    EC_X = EC_WALL_X - EC_W / 2
    EC_Y = CY - 13.75 - EC_H
    ax.add_patch(mpatches.FancyBboxPatch((EC_X, EC_Y), EC_W, EC_H,
                 boxstyle="round,pad=1.0", fc=C_SOLAR, ec=C_OUT, lw=1.5, zorder=5))
    ax.text(EC_X + EC_W / 2, EC_Y + EC_H / 2, "EVAP COOLER\n(Cct E)",
            ha="center", va="center", fontsize=7.0, fontweight="bold",
            color=C_OUT, zorder=6)
    ax.text(EC_X + EC_W / 2, EC_Y - 3, "OUTSIDE — on ground",
            ha="center", va="top", fontsize=6.5, color=C_DIM, fontweight="bold", zorder=10)
    # Flex duct — rises up the EXTERIOR wall from the cooler to the high penetration.
    dx = EC_X - 7.5    # routed just outside the container, clear of the interior
    ax.plot([EC_X, dx, dx, EC_WALL_X],
            [EC_Y + EC_H / 2, EC_Y + EC_H / 2, ec_z, ec_z],
            color=C_PIPE, lw=3.0, ls="--", zorder=4)
    ax.text(dx - 2.5, (EC_Y + ec_z) / 2, "flex duct\n(up exterior wall)", ha="right",
            va="center", fontsize=6.0, color=C_PIPE, style="italic", zorder=10)
    # Airflow arrow: duct → into the container at the high penetration.
    ax.annotate("", xy=(EC_WALL_X - 15, ec_z), xytext=(EC_WALL_X, ec_z),
                arrowprops=dict(arrowstyle="-|>", color=C_CL, lw=2.0), zorder=7)
    _leader(ax, EC_WALL_X, ec_z, EC_WALL_X - 50, ec_z + 22.5, f"Light-safe baffled intake\n({fmt_dia(EVAP_DUCT_D)}, HIGH — Z={fmt_mm(EVAP_DUCT_Z)})")

    # ── Cross-ventilation airflow path ────────────────────────────────────────
    # Curved arrow from intake Fan B (right wall, low) diagonally to exhaust Fan A (left wall, high)
    ax.annotate("", xy=(FA_X + R_PF + 7.5, FA_Y),
                xytext=(FB_X - R_PF - 7.5, FB_Y),
                arrowprops=dict(arrowstyle="-|>", color=C_CL,
                                lw=5, mutation_scale=20,
                                connectionstyle="arc3,rad=0.35",
                                alpha=0.6), zorder=4)
    ax.text(CX + CW/2, CY + CH/2 - 20,
            "cross-ventilation\npath (low → high)",
            ha="center", va="center", fontsize=7.5, color=C_CL,
            style="italic", alpha=0.7)

    # ── Cable trunking (top corner rail) ──────────────────────────────────────
    TK_Y = CY + CH - WT - 3
    ax.plot([CX + WT, CX + CW - WT], [TK_Y, TK_Y],
            color=C_PIPE, lw=4.0, solid_capstyle="round", zorder=4)
    ax.text((CX + WT + CX + CW - WT)/2, TK_Y + 5.5,
            "40 × 25mm PVC cable trunking  (Circuits A, B, C1, D, F + E-AC)",
            ha="center", va="bottom", fontsize=7.5, color=C_PIPE, fontweight="bold")
    # Drop conduits
    for dx, dy in [(FA_X, FA_Y + R_PF), (FB_X, FB_Y + R_PF),
                   (EC_WALL_X, CY + WT)]:
        ax.plot([dx, dx], [TK_Y, dy], color=C_PIPE, lw=0.9, linestyle=":", zorder=3)

    # Revolving drum light trap label on right (replaces old vestibule)
    ax.add_patch(mpatches.Rectangle((CX + CW, CY), 37.5, CH,
                 fc=C_VEST, ec=C_OUT, lw=1.5, linestyle="--", zorder=2))
    ax.text(CX + CW + 18.75, CY + CH/2, "DRUM\nLIGHT\nTRAP",
            ha="center", va="center", fontsize=7.0, color="#2D6A2D",
            fontweight="bold", rotation=90)

    # ── Film left-rail removal — swing-out clearance note ─────────────────────
    # The film-plane LEFT RAIL (X=260mm in container coords) passes through the
    # drum volume (Yd 731–1631mm). That rail (TL+BL) lifts out of its saddles so the
    # cargo panel + drum can SWING ~56° about the pivot post for transport.
    # In this schematic longitudinal section the left rail is not drawn (it runs
    # perpendicular to this view), but we add a callout note above the drum box
    # so the relationship is documented on this sheet.
    DRUM_BOX_X = CX + CW        # drum box left edge
    DRUM_BOX_MID_Y = CY + CH / 2  # vertical center of drum box
    DRUM_BOX_TOP_Y = CY + CH      # top of drum box
    # Note box — placed above the drum box, right-aligned just inside the sheet edge (xlim W).
    NOTE_RX = 585               # right edge of note box
    NOTE_W  = 80                # note box width
    NOTE_H  = 10                # note box height
    NOTE_LX = NOTE_RX - NOTE_W
    NOTE_CX = NOTE_LX + NOTE_W / 2
    NOTE_CY = DRUM_BOX_TOP_Y + 22.5  # above drum box
    ax.add_patch(mpatches.FancyBboxPatch(
        (NOTE_LX, NOTE_CY - NOTE_H / 2), NOTE_W, NOTE_H,
        boxstyle="round,pad=1.5", fc="#FFFBE6", ec="#C07030", lw=1.0,
        zorder=11))
    ax.text(NOTE_CX, NOTE_CY,
            "SWING-OUT (rev10): CARGO PANEL + DRUM REVOLVE\n"
            f"~{SWING_LOCK_DEG}° ABOUT THE PIVOT POST FOR TRANSPORT\n"
            f"LEFT film rail (TL+BL) lifts out to clear the X={RAIL_X_L} plane",
            ha="center", va="center", fontsize=6.5, color="#7A3A00",
            fontweight="bold", zorder=12)
    # Leader arrow from note bottom to drum box top-center
    DRUM_BOX_CX = DRUM_BOX_X + 18.75  # drum box horizontal center
    ax.annotate("", xy=(DRUM_BOX_CX, DRUM_BOX_TOP_Y),
                xytext=(NOTE_CX, NOTE_CY - NOTE_H / 2 - 2),
                arrowprops=dict(arrowstyle="->", color="#C07030", lw=1.0),
                zorder=12)

    # ── Transport / walkway note — the swing needs the left rails + left walkway out ─
    # (rev10) The cargo panel + drum SWING ~56° about the pivot post for transport (no
    # slide). The LEFT film rails (TL+BL) lift out of their saddles + the LEFT WALKWAY
    # (X 280–580mm) lifts out so the swinging cage can transition the X=260 rail plane.
    # The walkway is LOWERED (deck Z=130) and stays in place during camera operation.
    TN_W  = 80
    TN_H  = 10
    TN_RX = 585
    TN_LX = TN_RX - TN_W
    TN_CX = TN_LX + TN_W / 2
    TN_CY = CY - 13.75             # just below drum box bottom
    ax.add_patch(mpatches.FancyBboxPatch(
        (TN_LX, TN_CY - TN_H / 2), TN_W, TN_H,
        boxstyle="round,pad=1.5", fc="#E8F4FD", ec="#1565C0", lw=1.0,
        zorder=11))
    ax.text(TN_CX, TN_CY,
            "TRANSPORT (rev10): strike the LEFT film rails + lift out\n"
            f"the left walkway → cargo panel + drum SWING ~{SWING_LOCK_DEG}° about\n"
            f"the pivot post, {fmt_mm(SWUNG_DOOR_CLEARANCE_MM)} clear of the closed doors",
            ha="center", va="center", fontsize=6.2, color="#0D47A1",
            fontweight="bold", zorder=12)
    # Leader arrow from note top to drum box bottom-center
    ax.annotate("", xy=(DRUM_BOX_CX, CY),
                xytext=(TN_CX, TN_CY + TN_H / 2 + 2),
                arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.0),
                zorder=12)

    # Operating modes table (shifted down to clear cooler outside container)
    MX, MY = CX, CY - 40
    ax.add_patch(mpatches.FancyBboxPatch((MX - 2.5, MY - 36.25), CW + 5, 38.75,
                 boxstyle="round,pad=1.0", fc="#F8F9FA", ec=C_DIM, lw=0.8, zorder=2))
    ax.text(MX + CW/2, MY - 1.25, "FAN OPERATING MODES",
            ha="center", va="top", fontsize=9.0, fontweight="bold", color=C_OUT)
    modes = [
        ("EXPOSURE",               "OFF",        "OFF",        "OFF"),
        ("LOADING / DEVELOPMENT",  "Low speed",  "Low speed",  "ON"),
        ("POST-SESSION PURGE",     "Full speed", "Full speed", "OFF"),
        ("PRE-COOL (before entry)", "Full speed", "Full speed", "ON"),
    ]
    hdrs = ["MODE", "FAN A — end wall (exhaust)", "FAN B — panel (intake)", "EVAP COOLER"]
    for ci, hdr in enumerate(hdrs):
        hx = MX + ci * (CW / 4)
        ax.text(hx + CW/8, MY - 7.5, hdr,
                ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_OUT)
    ax.plot([MX, MX + CW], [MY - 11.5, MY - 11.5], color=C_OUT, lw=0.7)
    for ri, (mode, fa, fb, ec_m) in enumerate(modes):
        ry = MY - 15 - ri * 5.5
        vals = [mode, fa, fb, ec_m]
        for ci, val in enumerate(vals):
            vx = MX + ci * (CW / 4)
            ax.text(vx + CW/8, ry, val,
                    ha="center", va="center", fontsize=7.5,
                    color=C_OUT if ci == 0 else ("#D32F2F" if "OFF" in val else "#2E7D32"))

    # Mirror so drum/door end is on the left (consistent with other elevations)
    ax.invert_xaxis()

    title_block(ax, "SHEET 1 OF 5",
                drawing_title="VENTILATION SYSTEM",
                subtitle="Cross-ventilation layout  ·  Fan positions  ·  Evap cooler  ·  Cable trunking",
                scale_note="Schematic — not to scale",
                doc_id="TBS-LT · Light Trap & Ventilation")

    plt.savefig(os.path.join(DIAGRAMS_DIR, "ventilation-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → docs/assets/ventilation-sheet1.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────
# SHEET 2 — Fan + Baffle Duct + Wall Assembly
# Longitudinal cross-section through the fan axis showing how the fan,
# baffle duct housing, and container wall connect.
# ─────────────────────────────────────────────────────────────────────────────

def _adapter_plate_face(ax, cx, cy, side, bolt):
    """Fan adapter plate seen square-on from the fan side: outline `side` square, M5 corner bolts at ±`bolt`, fan taps."""
    fh, half = FASTENERS["92125A212"], side / 2
    near, far, cap = 18, 38, 66                              # dimension rows + captions, out from the plate edge
    wit = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_rect(ax, cx - half, cy - half, side, side, fc=C_ALUM, lw=1.8, zorder=3)
    ax.add_patch(mpatches.Circle((cx, cy), FAN_DIAM / 2, fc="white", ec=C_OUT, lw=1.6, zorder=4))
    ax.add_patch(mpatches.Circle((cx, cy), FAN_HOLE_SP / 2, fill=False, ec=C_CL, lw=0.7, ls=(0, (6, 3)), zorder=5))
    ax.plot([cx - half - 8, cx + half + 8], [cy, cy], color=C_CL, lw=0.7, ls=(0, (6, 3)), zorder=5)
    ax.plot([cx, cx], [cy - half - 8, cy + half + 8], color=C_CL, lw=0.7, ls=(0, (6, 3)), zorder=5)
    for hx, hz in FAN_HOLES:
        ax.add_patch(mpatches.Circle((cx + hx, cy + hz), FASTENERS["92005A218"]["d"] / 2, fc="white", ec=C_OUT, lw=1.1, zorder=7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            for r in (fh["head_d"] / 2, fh["d"] / 2):
                ax.add_patch(mpatches.Circle((cx + sx * bolt, cy + sz * bolt), r, fc="white", ec=C_OUT, lw=0.9, zorder=7))
    xl, xr, xp = cx - FAN_HOLE_SP / 2, cx + FAN_HOLE_SP / 2, cx + FAN_HOLE_PAIR_X
    zp = FAN_HOLE_PAIR_SP / 2
    top, bot = cy + half, cy - half
    ax.plot([xl, xl], [cy, top + far], **wit)
    ax.plot([xr, xr], [cy, top + far], **wit)
    ax.plot([xp, xp], [cy + zp, top + near], **wit)
    for sz in (-1, 1):
        ax.plot([cx - half - near, xp], [cy + sz * zp] * 2, **wit)
        ax.plot([cx + sz * bolt] * 2, [bot - near, cy - bolt], **wit)
        ax.plot([cx + bolt, cx + half + near], [cy + sz * bolt] * 2, **wit)
    dim = dict(fs=7.0, zorder=10, color=C_DIM)
    draw_dim_h(ax, xp, xr, top + near, fmt_mm(FAN_HOLE_PAIR_DX), **dim)
    draw_dim_h(ax, xl, xr, top + far, fmt_mm(FAN_HOLE_SP), **dim)
    draw_dim_v(ax, cx - half - near, cy - zp, cy + zp, fmt_mm(FAN_HOLE_PAIR_SP), right=False, **dim)
    draw_dim_h(ax, cx - bolt, cx + bolt, bot - near, fmt_mm(2 * bolt), above=False, **dim)
    draw_dim_h(ax, cx - half, cx + half, bot - far, f"{fmt_mm(side)} sq", above=False, **dim)
    draw_dim_v(ax, cx + half + near, cy - bolt, cy + bolt, fmt_mm(2 * bolt), **dim)
    ax.text(cx, top + cap, "FAN ADAPTER PLATE — FACE VIEW (fan side)", ha="center", va="bottom", fontsize=9.0,
            fontweight="bold", color=TITLE_COL, zorder=10)
    ax.text(cx, cy, f"{fmt_dia(FAN_DIAM)} bore\n\n4× M4×0.7 tap, all on\na {fmt_dia(FAN_HOLE_SP)} circle\n\n4× {fmt_dia(fh['d'] + 0.5)} csk {fmt_dia(fh['head_d'])}\nfor M5 (corners)",
            ha="center", va="center", fontsize=7.5, color=C_OUT, zorder=10,
            bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(cx, bot - cap, f"{fmt_in(FAN_ADAPTER_T)} 6061-T6 · 2 off, one per fan, identical:\nturn the plate 180° to suit either face of the fan",
            ha="center", va="top", fontsize=7.5, color=C_DIM, zorder=10)


def draw_sheet2():
    X0, X1, PLATE_CX = -250, 1200, 1020

    # ── Physical dimensions (mm) ─────────────────────────────────────────────
    WALL_T  = 25                     # container wall (exaggerated — real ~2-3mm)
    DD      = DUCT_DEPTH             # 300
    DH      = DUCT_HEIGHT            # 200
    SK      = 10                     # duct housing wall thickness
    BF_T    = 6                      # baffle plate (exaggerated — real ~2mm)
    PF_BD   = FAN_BODY_D             # fan body depth (51)
    PF_R    = FAN_DIAM / 2           # 75
    FL_OH   = 30                     # flange overhang above/below duct
    FL_T    = FAN_WALL_LEG_T         # flange plate thickness
    AP_T    = FAN_ADAPTER_T          # fan adapter plate (3/16in)
    GL_W    = FAN_A_BOX_D + LOUVRE_T + LOUVRE_HOOD   # louvre box + louvre, exterior of the wall
    GL_H    = int(DH * 0.65)         # 130

    # ── Reference coordinates (mm) ───────────────────────────────────────────
    # X = 0 at exterior face of container wall.  Z increases upward.
    WALL_X  = 0
    DX      = WALL_X + WALL_T        # 25  — interior wall face / duct left
    FX      = DX + DD                 # 325 — duct right face / fan inlet
    DZ      = 150                     # duct bottom
    FCZ     = DZ + DH / 2            # 250 — fan / duct center
    int_h   = DH - 2 * SK           # 180 clear interior
    int_d   = DD - SK                # 290 clear interior depth
    wz0     = DZ - FL_OH             # 120 — wall / flange bottom
    wz1     = DZ + DH + FL_OH        # 380 — wall / flange top

    # ── Canvas ────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14 * (X1 - X0) / 1100, 10), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(X0, X1)
    ax.set_ylim(-100, 500)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    # ── Title ─────────────────────────────────────────────────────────────────
    cx = 300
    ax.text(cx, 488,
            "FAN & BAFFLE DUCT — PLAN (LOOKING DOWN)",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=TITLE_COL)
    ax.text(cx, 475,
            "TBS-001  ·  Horizontal section through fan axis, looking down  ·  Exterior left → Interior right, near side up  ·  "
            "Baffles full-height (welded top+bottom), air gap on alternating sides  ·  Dimensions in mm",
            ha="center", va="center", fontsize=8.0, color=C_DIM)

    # ── Container wall — with the Ø150 airflow HOLE. Drawn tall enough to carry the grille FRAME and its
    #    OUTBOARD TEK fixings (the frame is wider than the hole, so the wall extends past the grille). ──
    HB, HT = FCZ - PF_R, FCZ + PF_R                          # Ø150 airflow hole (bottom / top)
    GL_MARG = 65                                             # 8in louvre flange (280mm) margin beyond the hole
    FR_MARG = GL_MARG + 50                                   # frame margin beyond the hole — WIDER than the grille
    WZB, WZT = HB - FR_MARG - 18, HT + FR_MARG + 18          # wall extent — covers the frame + its outboard TEK
    for z0, z1 in [(WZB, HB), (HT, WZT)]:                    # wall drawn ABOVE + BELOW the hole
        draw_rect(ax, WALL_X, z0, WALL_T, z1 - z0, fc=C_STEEL, lw=2.0, zorder=4)
        for zi in range(int(z0), int(z1), 8):
            ax.plot([WALL_X, WALL_X + WALL_T], [zi, zi + 10],
                    color=C_OUT, lw=0.4, alpha=0.4, zorder=5)
    _leader(ax, WALL_X + WALL_T / 2, wz1 + 10, WALL_X - 130, WZT - 75, "CONTAINER WALL\ncorrugated steel\n(wall thickness exaggerated)")
    draw_dim_v(ax, WALL_X + WALL_T + 18, HB, HT, f"{fmt_dia(FAN_DIAM)} wall hole", fs=6.5, zorder=10, color=C_DIM)

    # ── Exterior louvre BOX FRAME (hat section, 1/8in 5052 Al): back flange on the corrugation crests (#12 drilling screw at its
    #    corners, sealed over the valleys), 25mm walls, a face carrying the 5708N17 louvre. The louvre's 1/4in studs pass
    #    through the face with nuts inside the box; its mesh filter sits in the box behind the face opening. Sheet 4. ──
    BT, BD = FAN_A_BOX_T, FAN_A_BOX_D
    HO, BFH = FAN_A_EXT_FRAME / 2, FAN_A_BOX_FACE / 2
    HI = BFH - BT
    CW = LOUVRE_CUT_W / 2
    for sg in (-1, 1):
        draw_rect(ax, WALL_X - BT, FCZ + (sg * HI if sg > 0 else -HO), BT, HO - HI, fc=C_ALUM, lw=1.1, zorder=5)          # back flange
        draw_rect(ax, WALL_X - (BD - BT), FCZ + (HI if sg > 0 else -BFH), BD - 2 * BT, BT, fc=C_ALUM, lw=1.1, zorder=5)   # wall
        draw_rect(ax, WALL_X - BD, FCZ + (CW if sg > 0 else -BFH), BT, BFH - CW, fc=C_ALUM, lw=1.1, zorder=5)             # face
        tek_screw(ax, WALL_X - BT + 11, FCZ + sg * FAN_A_BOX_TEK, 22, d=5, head=-1)                                      # flange → crest
    # ── McMaster 5708N17 louvre: plate on the box face, hoods outside, studs + nuts and the mesh filter inside ──
    GX = WALL_X - BD
    draw_rect(ax, GX - LOUVRE_T, FCZ - LOUVRE_W / 2, LOUVRE_T, LOUVRE_W, fc="#8E9296", lw=1.1, zorder=6)
    for hz in (FCZ - 90, FCZ - 10, FCZ + 10, FCZ + 90):
        ax.add_patch(mpatches.Rectangle((GX - LOUVRE_T - LOUVRE_HOOD, hz - (0 if hz in (FCZ - 90, FCZ + 10) else 80)), LOUVRE_HOOD, 80,
                                        fc="#8E9296", ec=C_OUT, lw=0.6, zorder=6))
    draw_rect(ax, GX, FCZ - CW + 2, LOUVRE_FILTER_D, LOUVRE_CUT_W - 4, fc="#D8DCE0", lw=0.8, zorder=5)
    for sg in (-1, 1):
        sz = FCZ + sg * LOUVRE_STUD_PX / 2
        ax.add_patch(mpatches.Rectangle((GX, sz - LOUVRE_STUD_D / 2), LOUVRE_STUD_L, LOUVRE_STUD_D, fc="#606068", ec=C_OUT, lw=0.4, zorder=7))
        ax.add_patch(mpatches.Rectangle((GX + BT, sz - 5.6), 5.6, 11.2, fc="#404040", ec=C_OUT, lw=0.4, zorder=7))
    _leader(ax, GX - LOUVRE_T - LOUVRE_HOOD / 2, FCZ + 90, GX - 150, FCZ + 50, "McMaster 5708N17 louvre (NEMA 3R, mesh filter)\non the box face")
    _leader(ax, GX + LOUVRE_STUD_L / 2, FCZ - LOUVRE_STUD_PX / 2, GX - 150, FCZ - 200, f"6× 1/4in louvre studs → Ø7 holes in the face,\nnuts inside the box (stud ends {fmt_mm(BD - LOUVRE_STUD_L)} short of the wall)")
    _leader(ax, WALL_X - BT / 2, FCZ + HO - 8, WALL_X - 150, FCZ + 190, f"Louvre box frame: {fmt_stock(FAN_A_BOX_T)} 5052 Al hat section,\n{fmt_mm(BD)} deep — back flange {fmt_mm(FAN_A_EXT_FRAME)} sq.\non the crests, 4× #12 × 3/4in drilling\nscrews, sealed over the valleys (blueprint: Sheet 4)")

    # ── Baffle duct housing — the top & bottom walls TURN OUT 90° at the fan end to form the duct flange ──
    draw_rect(ax, DX, DZ, DD, DH, fc="#F5F5F5", lw=2.0, zorder=3)
    for ry in (DZ, DZ + DH - SK):
        draw_rect(ax, DX, ry, DD, SK, fc=C_STEEL, lw=0.8, zorder=4)          # top + bottom walls (full length)
    ax.add_patch(mpatches.Rectangle((DX, DZ + SK), DD, int_h, fc="#2A2A2A", ec="none", zorder=2, alpha=0.12))
    draw_rect(ax, FX - SK, DZ + DH, SK, FL_OH, fc=C_STEEL, lw=0.9, zorder=4)     # top wall turned OUT 90° (up) → duct flange
    draw_rect(ax, FX - SK, DZ - FL_OH, SK, FL_OH, fc=C_STEEL, lw=0.9, zorder=4)  # bottom wall turned OUT 90° (down) → duct flange

    # ── Wall mounting BRACKET — an L-angle that WRAPS around the Ø150 hole edge to grip the wall, fixed
    #    with self-drilling TEK screws into the wall face. No through-bolt: a corrugated wall can't be
    #    cleanly bolted through and the exterior nut interfered with the wall. ──
    for z0, z1 in [(wz0, HB), (HT, wz1)]:                    # interior-face leg (the duct flange), split at the hole
        draw_rect(ax, DX, z0, FL_T, z1 - z0, fc=C_ALUM, lw=1.2, zorder=6)
    draw_duct_lip(ax, DX + FL_T, FCZ)
    draw_duct_screw_detail(ax, DX + 2 * DUCT_DEPTH + DUCT_LIP_SCR_P, FCZ + DUCT_LIP_W)
    _leader(ax, DX + FL_T + LIP_DRAW_T, DZ + DH + 6, DX + 95, wz1 + 8, f"duct wall turned out {fmt_mm(DUCT_LIP_W)}:\n8× M4×{DUCT_LIP_SCR_L} into the bracket's threads")
    for zc, tz in ((HB, DZ - 15), (HT, DZ + DH + 15)):      # wrap lip at each hole edge + Tek in the overhang, CLEAR of the duct walls
        lip_z = zc - FL_T if zc == HB else zc               # lip sits just OUTSIDE the airflow hole
        draw_rect(ax, WALL_X, lip_z, DX + FL_T - WALL_X, FL_T, fc=C_ALUM, lw=1.2, zorder=6)   # wrap lip: over the wall at the hole edge
        tek_screw(ax, DX + FL_T - 10, tz, 20, d=5, head=1)                                    # TEK self-drills into the wall face (clears the duct walls)
    _leader(ax, DX + FL_T, wz0 + FL_OH * 0.45, DX + 125, wz0 - 55, "Wall mounting BRACKET (L-angle) — wraps\naround the hole edge; 4× #12 × 3/4in drilling\nscrews into the wall (NO through-bolt)")

    # ── Baffles ───────────────────────────────────────────────────────────────
    AIR_GAP = 75                            # airflow gap left by each baffle (S-path)
    B1_X = DX + int_d * 0.30
    B1_H = int_h - AIR_GAP
    B1_Z = DZ + SK                          # Baffle 1 (wall side) stands on the far wall: its gap is on the NEAR side (up — plan from above)
    draw_rect(ax, B1_X, B1_Z, BF_T, B1_H, fc=C_OUT, lw=0.5, zorder=5)

    B2_X = DX + int_d * 0.70
    B2_H = int_h - AIR_GAP
    B2_Z = DZ + SK + int_h - B2_H           # Baffle 2 (fan side) hangs from the near wall: its gap is on the FAR side (down)
    draw_rect(ax, B2_X, B2_Z, BF_T, B2_H, fc=C_OUT, lw=0.5, zorder=5)

    _leader(ax, B1_X + BF_T, B1_Z + B1_H * 0.3, B1_X + 55, B1_Z + B1_H * 0.15, "Baffle 1 —\n75mm gap\nnear side")
    _leader(ax, B2_X, B2_Z + B2_H * 0.7, B2_X - 55, B2_Z + B2_H * 0.85, "Baffle 2 —\n75mm gap\nfar side")
    ax.text(DX + DD / 2, DZ + SK + int_h * 0.5,
            "FLAT BLACK\nPOWDER COAT\nALL INTERIOR FACES",
            ha="center", va="center", fontsize=7.0, color="#808080",
            style="italic", alpha=0.85, zorder=9)
    ax.text(300, -50,
            "LIGHT-TIGHT: each baffle is FULL height, welded to the duct top & bottom (no edge gap);\nthe two "
            "plates take opposite sides (75mm air gap each) — air winds left↔right (horizontal S-path) while the line of sight stays blocked.",
            ha="center", va="center", fontsize=8.5, color=TITLE_COL, fontweight="bold", zorder=9)

    # ── Fan flange (blue) simply BUTTS UP against the turned-out duct flange; M4 screws through the fan's Ø4.3
    #    screws pass through both flanges ──
    for z0, z1 in [(wz0, HB), (HT, wz1)]:                    # fan ADAPTER plate (Ø150 bore) — butts the grey duct flange at FX
        draw_rect(ax, FX, z0, AP_T, z1 - z0, fc=C_ALUM, lw=1.2, zorder=6)
    for bz in (DZ - FL_OH / 2, DZ + DH + FL_OH / 2):        # M5 + nut through the butted duct flange + adapter plate
        draw_bolt(ax, FX - (SK - AP_T) / 2, bz, SK + AP_T, d=5, vertical=False, head=1, end="nut", csk=True, zb=7)   # M5×16 flat head csk in the plate, nyloc behind the flange
    FB = FX + AP_T                                           # fan body seats on the adapter plate
    for sz in (FCZ - FAN_HOLE_SP / 2, FCZ + FAN_HOLE_SP / 2):   # fan → plate: M4 through the fan's 3mm front flange, into M4 taps
        draw_bolt(ax, FB - (AP_T - FAN_FLANGE_T) / 2, sz, AP_T + FAN_FLANGE_T, d=4, vertical=False, head=1, end="tapped", zb=9)
        draw_rect(ax, FB, sz - 5, FAN_FLANGE_T, 10, fc="#9AA4B0", lw=0.6, zorder=8)                                   # fan flange ear
    _leader(ax, FX + AP_T / 2, DZ + DH + FL_OH / 2, FX + 30, wz1 + 20, f"Duct walls TURN OUT 90° into the duct flange; the {fmt_in(AP_T)} fan\nADAPTER plate butts it — 4× M5×16 flat head (csk in the plate)\n+ nyloc through both · same both fans")
    _leader(ax, FB + FAN_FLANGE_T, FCZ - FAN_HOLE_SP / 2, FB + 300, DZ - 25, f"Fan → adapter plate: 4× M4×8 pan head (zinc) through the fan's {fmt_mm(FAN_FLANGE_T)} front-flange\nØ4.3 holes into M4 taps in the plate — 2 in this cut,\n2 above + below it (hidden) · pattern: face view, right")
    for hu in (-2, 2):                                       # the offset pair, above + below this cut: hidden
        ax.plot([FB - AP_T, FB + FAN_FLANGE_T], [FCZ + FAN_HOLE_PAIR_X + hu] * 2, color=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=9)

    # ── Panel fan body ────────────────────────────────────────────────────────
    draw_rect(ax, FB, FCZ - FAN_FRAME_W / 2, PF_BD, FAN_FRAME_W,
              fc=C_ALUM, lw=1.8, zorder=5)
    # Fan shown IN PROFILE (axis horizontal, air flows L→R along X) — consistent
    # with this section and the 3D model. (Was a face-on circle, which read as a
    # vertical axis.)
    draw_rect(ax, FB, FCZ - FAN_VENTURI_D / 2, PF_BD, FAN_VENTURI_D, fc="#E8EEF4", lw=0.8, zorder=5.5)  # venturi
    ax.plot([FB - 10, FB + PF_BD + 10], [FCZ, FCZ],
            color=C_CL, lw=0.9, ls=(0, (6, 3)), zorder=7)                              # axis CL
    hub_d, hub_l = PF_R * 0.40, PF_BD * 0.58                                           # motor hub
    draw_rect(ax, FB + (PF_BD - hub_l) / 2, FCZ - hub_d / 2, hub_l, hub_d,
              fc=C_STEEL, lw=1.0, zorder=8)
    for sgn in (-1, 1):                                                                # impeller blades
        for bxo in (0.32, 0.50, 0.68):                                                 # (pitched, in profile)
            xb = FB + PF_BD * bxo
            ax.plot([xb - 5, xb + 5], [FCZ + sgn * hub_d / 2, FCZ + sgn * (PF_R - 6)],
                    color=C_DIM, lw=1.3, alpha=0.55, zorder=7)
    ax.text(FB + PF_BD + 8, FCZ + PF_R - 4, "INLET (duct side) → OUTLET (container side)\nfan axis horizontal, air flows along it",
            ha="left", va="top", fontsize=7.0, color=C_DIM, style="italic", zorder=10)

    # ── Wiring run ────────────────────────────────────────────────────────────
    wr_x = FB + PF_BD + 5
    wr_z = FCZ - PF_R * 0.35
    ax.plot([wr_x, wr_x + 80], [wr_z, wr_z],
            color=C_PIPE, lw=2.5, solid_capstyle="round", zorder=5)
    ax.text(wr_x + 85, wr_z,
            "12 AWG wiring → Cct A/B\n→ electrical panel\n(all inside container)",
            ha="left", va="center", fontsize=7.5, color=C_PIPE, zorder=10)

    ax.text(FB + PF_BD + 25, FCZ + FAN_FRAME_W / 2 + 10,
            f"AXIAL FAN — Orion OD172SAP-12HHB, {FAN_FRAME_W}×{FAN_FRAME_H}×{fmt_mm(FAN_BODY_D)} · Cct A/B · {FAN_DRAW_W:g}W · {FAN_CFM} CFM\n"
            f"· Fan A (exhaust, this sheet): L-bracket wraps the hole edge + Tek screws\n· Fan B: plywood panel via tee-nuts (SHEET 3)",
            ha="left", va="bottom", fontsize=8.0, fontweight="bold", color=C_OUT, zorder=10)

    # ── Airflow arrows ────────────────────────────────────────────────────────
    mid_z = FCZ
    gap1_z = DZ + SK + int_h - int_h * 0.35
    gap2_z = DZ + SK
    z_gap1 = gap1_z + int_h * 0.35 / 2
    z_gap2 = gap2_z + int_h * 0.35 / 2
    pc, plw = C_CL, 1.6

    ax.annotate("", xy=(WALL_X - GL_W, mid_z), xytext=(WALL_X - GL_W - 60, mid_z),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=2.5), zorder=8)
    ax.text(WALL_X - GL_W - 65, mid_z, "OUTSIDE\nAIR IN",
            ha="right", va="center", fontsize=9.0, color=pc, fontweight="bold", zorder=10)
    ax.annotate("", xy=(DX + 10, mid_z), xytext=(WALL_X + WALL_T - 20, mid_z),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    # S-path through baffles
    ax.annotate("", xy=(B1_X - 12, z_gap1), xytext=(B1_X - 12, mid_z),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    ax.annotate("", xy=(B1_X + BF_T + 12, z_gap1), xytext=(B1_X - 3, z_gap1),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    ax.annotate("", xy=(B2_X - 12, z_gap2), xytext=(B2_X - 12, z_gap1),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    ax.annotate("", xy=(B2_X + BF_T + 12, z_gap2), xytext=(B2_X - 3, z_gap2),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    ax.annotate("", xy=(FX - 3, mid_z), xytext=(B2_X + BF_T + 18, mid_z),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=plw), zorder=7)
    ax.annotate("", xy=(FB + PF_BD + 60, mid_z),
                xytext=(FB + PF_BD + 8, mid_z),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=2.5), zorder=8)
    ax.text(FB + PF_BD + 65, mid_z, "INTO\nCONTAINER",
            ha="left", va="center", fontsize=9.0, color=pc, fontweight="bold", zorder=10)
    ax.text(FB + PF_BD + 65, mid_z - PF_R - 10,
            "(exhaust: flow reversed — same assembly)",
            ha="left", va="top", fontsize=7.0, color=C_DIM, style="italic", zorder=10)

    # ── Zone labels ───────────────────────────────────────────────────────────
    ax.text(-150, wz0 - 10, "EXTERIOR",
            ha="center", va="top", fontsize=9.0, color=C_DIM, fontweight="bold", zorder=10)
    ax.text(DX + (FB + PF_BD - DX) / 2, wz0 - 10,
            "INTERIOR (container)",
            ha="center", va="top", fontsize=9.0, color=C_DIM, fontweight="bold", zorder=10)
    ax.plot([WALL_X + WALL_T / 2, WALL_X + WALL_T / 2], [wz0 - 20, wz0 - 5],
            color=C_DIM, lw=1.0, ls=":")

    # ── Dimension lines ───────────────────────────────────────────────────────
    draw_dim_h(ax, DX, DX + DD, DZ - 35, f"{fmt_mm(DUCT_DEPTH)}  (duct depth)", fs=7.5, zorder=10, color=C_DIM)
    draw_dim_v(ax, DX + 50, DZ, DZ + DH, f"{fmt_mm(DUCT_HEIGHT)}", fs=7.5, zorder=10, color=C_DIM)
    draw_dim_h(ax, WALL_X, WALL_X + WALL_T, WZB - 20, "wall", fs=7.5, zorder=10, color=C_DIM, above=False)
    ax.plot([WALL_X, WALL_X], [WZB, WZB - 25],
            color=C_DIM, lw=0.5, ls=":")
    ax.plot([WALL_X + WALL_T, WALL_X + WALL_T], [WZB, WZB - 25],
            color=C_DIM, lw=0.5, ls=":")
    draw_dim_h(ax, FB, FB + PF_BD, DZ - 30, f"{fmt_mm(FAN_BODY_D)}\n(fan body)", fs=7.5, zorder=10, color=C_DIM)

    _adapter_plate_face(ax, PLATE_CX, FCZ, DH + 2 * FL_OH, (DH + FL_OH) / 2)

    # ── Notes ─────────────────────────────────────────────────────────────────
    draw_notes(ax, [
        "NOTES",
        f"1. FAN A — Orion OD172SAP-12HHB AXIAL FAN ({FAN_FRAME_W}×{fmt_mm(FAN_FRAME_H)})  ·  wall-mounted (this sheet)",
        "Fan A (exhaust, far end wall) fixes to the steel wall with an L-bracket wrapping the hole edge + Tek self-drilling screws.",
        "2. Fan B (intake, cargo-door panel) uses the SAME fan body, a shorter baffle duct and a DIFFERENT fixing — see SHEET 3.",
        f"3. Total depth from wall:  {fmt_mm(DUCT_DEPTH)} baffle duct + {fmt_mm(PF_BD)} fan = {fmt_mm(DUCT_DEPTH + PF_BD)}; Fan B's duct is {fmt_mm(FAN_B_DUCT_DEPTH)} (SHEET 3)",
        f"Shadow margins:  Fan A → +{fmt_mm(FAN_A_MARGIN)} clear of the image-plane right edge  ·  Fan B → +{fmt_mm(FAN_B_MARGIN)} clear of the cone left edge at its Yd  ✓",
    ], x=300, y_top=80, spacing=15,
       fs=7.5, title_fs=8.5, title_color=C_CL, width=500, wrap=60,
       border_color=C_CL, border_lw=1.0)

    title_block(ax, "SHEET 2 OF 5",
                drawing_title="FAN & BAFFLE DUCT — ASSEMBLY SECTION",
                subtitle="Interior-mounted fan  ·  Passive louvre grille (exterior only)  ·  "
                "Baffle duct interior-mounted  ·  All wiring inside container",
                scale_note="Dimensions in mm — wall thickness exaggerated",
                doc_id="TBS-LT · Light Trap & Ventilation")

    plt.savefig(os.path.join(DIAGRAMS_DIR, "ventilation-sheet2.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → docs/assets/ventilation-sheet2.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────
# SHEET 3 — Fan B mount (on the hinge panel, NOT the container wall)
# Fan A (sheet 2) fixes to the container end wall via an L-bracket + Tek self-drilling screws.
# Fan B is on the SWINGING cargo-door panel and mounts to its 18mm PLYWOOD band
# with 2× M8 through a flange plate into captive TEE-NUTS in the ply (detailed on
# this sheet) — the SAME fan body + baffle duct, DIFFERENT fixing.
# ─────────────────────────────────────────────────────────────────────────────

def draw_sheet3():

    DD    = FAN_B_DUCT_DEPTH
    DH    = DUCT_HEIGHT             # 200
    SK    = 10                      # duct housing wall
    BF_T  = 6                       # baffle plate (exaggerated)
    PF_BD = FAN_BODY_D              # fan body depth (51)
    PF_R  = FAN_DIAM / 2            # 75
    FL_OH = 30                      # flange overhang past the duct
    FL_T  = FAN_WALL_LEG_T          # flange plate thickness
    AP_T  = FAN_ADAPTER_T           # fan adapter plate (3/16in)
    PLY_T = PANEL_FAN_PLY_T         # plywood band
    AW, AT = FAN_B_ADAPT_W, FAN_B_ADAPT_T   # louvre adapter plate (1/8in 5052)
    CW = LOUVRE_CUT_W                       # louvre opening, cut through the band (this plan cuts its width)

    # X = 0 at the plywood band's EXTERIOR face. Exterior (air in) on −X, interior on +X.
    PLY_X0 = 0
    PLY_X1 = PLY_T                   # 18 — ply interior face
    MFX    = PLY_X1                  # ply interior face: the duct's mounting flange seats here
    DX     = MFX + FL_T              # 29 — baffle duct starts behind its mounting flange
    FX     = DX + DD                 # duct interior mouth — the fan butts its turned-out flange here
    DZ     = 150                     # duct bottom
    FCZ    = DZ + DH / 2             # fan / duct center
    int_h  = DH - 2 * SK
    int_d  = DD - SK
    wz0    = DZ - FL_OH
    wz1    = DZ + DH + FL_OH
    pz0, pz1 = FCZ - AW / 2 - 25, FCZ + AW / 2 + 25     # panel drawn past the adapter plate
    GX     = PLY_X0                   # ply exterior face: the adapter plate seats here

    def dx(real):                     # depth from the exterior face → drawn X
        return GX + real

    fig, ax = plt.subplots(figsize=(14, 10), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.set_xlim(-330, 850); ax.set_ylim(50, 545)
    ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    ax.text(300, 535, "FAN B MOUNT — PLAN (LOOKING DOWN, CUT AT THE FAN CL)",
            ha="center", va="center", fontsize=13, fontweight="bold", color=TITLE_COL)
    ax.text(300, 522,
            f"TBS-001  ·  Fan B (intake) on the SWINGING cargo-door panel — the duct bolts to the {fmt_mm(PLY_T)} PLYWOOD band via "
            "captive tee-nuts (hingepanel Sheet 11), the louvre on an adapter plate outside  ·  Exterior left → Interior right  ·  Dimensions in mm",
            ha="center", va="center", fontsize=8.0, color=C_DIM)

    # ── Hinge PANEL at the Fan-B corner: the bare 18mm plywood band, the louvre opening cut through ──
    cut0, cut1 = FCZ - CW / 2, FCZ + CW / 2
    draw_rect(ax, PLY_X0, pz0, PLY_T, cut0 - pz0, fc=C_WOOD, lw=1.3, zorder=5)      # below the opening
    draw_rect(ax, PLY_X0, cut1, PLY_T, pz1 - cut1, fc=C_WOOD, lw=1.3, zorder=5)     # above the opening
    _leader(ax, PLY_X0 + PLY_T, pz1 - 30, PLY_X0 + 150, pz1 + 55, f"{fmt_mm(PLY_T)} exterior PLYWOOD band, bare — edges sealed + painted\n(Fan-B mount — hingepanel Sheet 11)")
    draw_dim_v(ax, GX - AT - LOUVRE_T - LOUVRE_HOOD - 12, cut0, cut1, f"{fmt_mm(CW)} louvre opening", fs=6.5, zorder=10, color=C_DIM, right=False)

    # ── Louvre (McMaster 5708N17) on a 1/8in 5052 adapter plate on the ply exterior face ──
    ax0 = GX - AT
    for z0, z1 in [(FCZ - AW / 2, cut0), (cut1, FCZ + AW / 2)]:
        draw_rect(ax, ax0, z0, AT, z1 - z0, fc=C_ALUM, lw=1.1, zorder=7)
    lx0 = ax0 - LOUVRE_T
    for z0, z1 in [(FCZ - LOUVRE_W / 2, cut0), (cut1, FCZ + LOUVRE_W / 2)]:
        draw_rect(ax, lx0, z0, LOUVRE_T, z1 - z0, fc="#8E9296", lw=1.1, zorder=7)
    for k in range(2):                               # the two hood columns, cut
        hz = FCZ + (k * 2 - 1) * 50
        draw_rect(ax, lx0 - LOUVRE_HOOD, hz - 40, LOUVRE_HOOD, 80, fc="#8E9296", lw=0.8, zorder=7)
    draw_rect(ax, lx0 + LOUVRE_T, cut0 + 2, LOUVRE_FILTER_D, CW - 4, fc="#C8CCD0", lw=0.6, zorder=6)
    for sz in (FCZ - LOUVRE_STUD_PX / 2, FCZ + LOUVRE_STUD_PX / 2):   # mid studs (in the cut): nut on the plate, in a pocket
        pr = FAN_B_POCKET_D / 2
        draw_rect(ax, GX, sz - pr, dx(FAN_B_POCKET_DEPTH) - GX, 2 * pr, fc="white", lw=0.8, zorder=8)
        draw_rect(ax, lx0 + LOUVRE_T, sz - LOUVRE_STUD_D / 2, LOUVRE_STUD_TRIM, LOUVRE_STUD_D, fc="#8A8F98", lw=0.6, zorder=9)
        draw_rect(ax, GX, sz - LOUVRE_NUT_AF / 2, LOUVRE_NUT_H, LOUVRE_NUT_AF, fc=C_STEEL, lw=0.9, zorder=10)
        for f in (-0.25, 0.25):                      # hex flats seen side-on
            ax.plot([GX, GX + LOUVRE_NUT_H], [sz + f * LOUVRE_NUT_AF] * 2, color=C_OUT, lw=0.5, zorder=11)
    for sz in (FCZ - FAN_B_ADAPT_SCR_Y, FCZ + FAN_B_ADAPT_SCR_Y):    # adapter → ply: #14 sheet-metal screws (beyond the cut, at ±Z)
        draw_bolt(ax, ax0 + FAN_B_ADAPT_SCR_L / 2, sz, FAN_B_ADAPT_SCR_L, d=SMS14_D, vertical=False, head=-1, end="point", zb=6)
    _leader(ax, lx0 - LOUVRE_HOOD, FCZ + 80, lx0 - 150, FCZ + 120, f"McMaster 5708N17 louvre ({fmt_num(LOUVRE_W)}mm × {fmt_stock(LOUVRE_H)},\nmesh filter behind the hoods) bolted on the bench\n"
            f"to a {fmt_stock(AT)} 5052 ADAPTER PLATE {FAN_B_ADAPT_W}×{fmt_mm(FAN_B_ADAPT_H)}")
    _leader(ax, GX + LOUVRE_NUT_H + 3, FCZ + LOUVRE_STUD_PX / 2, lx0 - 150, pz1 + 35, f"LOUVRE STUD — 6× 1/4in, fixed in the louvre flange, cut to {fmt_mm(LOUVRE_STUD_TRIM)};\n"
            f"passes through the adapter plate (mid pair shown)")
    _leader(ax, GX + LOUVRE_NUT_H / 2, FCZ - LOUVRE_STUD_PX / 2 - LOUVRE_NUT_AF / 2, lx0 - 150, FCZ - FAN_B_ADAPT_SCR_Y + 15, f"1/4-20 HEX NUT tightened on the plate's ply side,\nsunk in a "
            f"{fmt_dia(FAN_B_POCKET_D)} × {fmt_mm(FAN_B_POCKET_DEPTH)} POCKET drilled in the band —\nso the plate lies flat on the ply")
    _leader(ax, ax0, FCZ - FAN_B_ADAPT_SCR_Y, lx0 - 150, FCZ - FAN_B_ADAPT_SCR_Y - 40, f"4× #14 × {fmt_in(FAN_B_ADAPT_SCR_L)} zinc rounded-head sheet-metal screw,\nplate corners ({fmt_dia(SMS14_CLR_D)}) → ply\n(beyond the cut) — louvre removable from outside")
    draw_dim_h(ax, GX, dx(FAN_B_POCKET_DEPTH), pz0 - 8, f"{fmt_mm(FAN_B_POCKET_DEPTH)} pocket", fs=6.5, zorder=10, color=C_DIM, above=False)

    # ── Duct MOUNTING FLANGE on the ply interior face; 2× M8 from the interior through the flange into captive
    #    TEE-NUTS in the ply, at the flange TOP + BOTTOM (above + below this cut — hidden) ──
    for z0, z1 in [(wz0, FCZ - FAN_DIAM / 2), (FCZ + FAN_DIAM / 2, wz1)]:
        draw_rect(ax, MFX, z0, FL_T, z1 - z0, fc=C_ALUM, lw=1.2, zorder=6)
    draw_duct_lip(ax, MFX + FL_T, FCZ)
    for s in (-1, 1):                                       # duct screws, above and below the cut, turned into it
        x, y = MFX + FL_T + LIP_DRAW_T, FCZ + s * DUCT_LIP_SCR_R
        draw_rect(ax, MFX + 0.3, y - DUCT_SCR["d"] / 2, x - MFX, DUCT_SCR["d"], fc="#8A8F98", lw=0.6, zorder=9)
        draw_rect(ax, x, y - DUCT_WASHER["od"] / 2, DUCT_LIP_WASHER_N * DUCT_LIP_WASHER_T, DUCT_WASHER["od"], fc="#D8DCE0", lw=0.5, zorder=9)
        draw_rect(ax, x + DUCT_LIP_WASHER_N * DUCT_LIP_WASHER_T, y - DUCT_SCR["head_d"] / 2, DUCT_SCR["head_h"], DUCT_SCR["head_d"], fc=C_STEEL, lw=0.7, zorder=9)
    _leader(ax, x + 3, FCZ - DUCT_LIP_SCR_R - 4, 85, -20, f"8× M4×{DUCT_LIP_SCR_L} duct screw + {DUCT_LIP_WASHER_N} washers, {fmt_mm(2 * DUCT_LIP_SCR_P)} apart on each side,\n{fmt_mm(DUCT_LIP_SCR_R)} off the center line; lip {fmt_mm(2 * DUCT_LIP_HALF)} long a side, cut\naway {fmt_mm(2 * DUCT_LIP_NOTCH)} at the M8 bolts (screw detail: Sheet 2)")
    _leader(ax, MFX + FL_T / 2, wz0 + 4, MFX + 90, wz0 + 4, "duct MOUNTING FLANGE\n(on the ply interior face)")
    hid = dict(fill=False, ec=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=8)          # hidden: above/below the cut
    ax.add_patch(mpatches.Rectangle((PLY_X0, FCZ - 4), MFX + FL_T - PLY_X0, 8, **hid))         # M8 shank
    ax.add_patch(mpatches.Rectangle((MFX + FL_T, FCZ - 6.6), 5.4, 13.2, **hid))                # hex head
    ax.add_patch(mpatches.Rectangle((PLY_X0, FCZ - 11), 1.5, 22, **hid))                       # tee-nut flange
    _leader(ax, MFX + FL_T, FCZ + 4, MFX + 175, wz1 + 30, f"2× M8 from the interior → captive TEE-NUT in the ply, at the flange\ntop + bottom (±{fmt_mm(DH // 2 + FL_OH // 2)}, above/below this cut — hidden)")

    # ── Baffle duct (interior of the ply) — light-trap, same as Fan A ──
    draw_rect(ax, DX, DZ, DD, DH, fc="#F5F5F5", lw=2.0, zorder=3)
    for ry in (DZ, DZ + DH - SK):
        draw_rect(ax, DX, ry, DD, SK, fc=C_STEEL, lw=0.8, zorder=4)
    ax.add_patch(mpatches.Rectangle((DX, DZ + SK), DD, int_h, fc="#2A2A2A", ec="none", zorder=2, alpha=0.12))
    AIR_GAP = 75
    B1_X = DX + int_d * 0.30; B1_H = int_h - AIR_GAP; B1_Z = DZ + SK                 # wall-side plate: body at low Yd (down — plan from above), as the 3D
    B2_X = DX + int_d * 0.70; B2_H = int_h - AIR_GAP; B2_Z = DZ + SK + int_h - B2_H  # fan-side plate: body at high Yd
    draw_rect(ax, B1_X, B1_Z, BF_T, B1_H, fc=C_OUT, lw=0.5, zorder=5)
    draw_rect(ax, B2_X, B2_Z, BF_T, B2_H, fc=C_OUT, lw=0.5, zorder=5)
    ax.text(DX + DD / 2, DZ + SK + int_h * 0.5, "BAFFLE DUCT\nFLAT BLACK\n(light-tight S-path)",
            ha="center", va="center", fontsize=7.0, color="#808080", style="italic", alpha=0.85, zorder=9)

    # ── Fan at the duct's INTERIOR mouth (as Sheet 2): duct walls turn out 90° into a flange, the fan flange butts it,
    #    M4 through the fan's Ø4.3 holes and both flanges ──
    draw_rect(ax, FX - SK, DZ + DH, SK, FL_OH, fc=C_STEEL, lw=0.9, zorder=4)
    draw_rect(ax, FX - SK, DZ - FL_OH, SK, FL_OH, fc=C_STEEL, lw=0.9, zorder=4)
    for z0, z1 in [(wz0, FCZ - PF_R), (FCZ + PF_R, wz1)]:
        draw_rect(ax, FX, z0, AP_T, z1 - z0, fc=C_ALUM, lw=1.2, zorder=6)
    for bz in (DZ - FL_OH / 2, DZ + DH + FL_OH / 2):        # adapter plate ↔ duct flange: M5 + nut
        draw_bolt(ax, FX - (SK - AP_T) / 2, bz, SK + AP_T, d=5, vertical=False, head=1, end="nut", csk=True, zb=7)   # M5×16 flat head csk in the plate, nyloc behind the flange
    fanx0 = FX + AP_T
    for sz in (FCZ - FAN_HOLE_SP / 2, FCZ + FAN_HOLE_SP / 2):   # fan → plate: M4 through the 3mm front flange into taps
        draw_bolt(ax, fanx0 - (AP_T - FAN_FLANGE_T) / 2, sz, AP_T + FAN_FLANGE_T, d=4, vertical=False, head=1, end="tapped", zb=9)
        draw_rect(ax, fanx0, sz - 5, FAN_FLANGE_T, 10, fc="#9AA4B0", lw=0.6, zorder=8)
    for hu in (-2, 2):                                       # the offset pair, above + below this cut: hidden
        ax.plot([fanx0 - AP_T, fanx0 + FAN_FLANGE_T], [FCZ + FAN_HOLE_PAIR_X + hu] * 2, color=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=9)
    draw_rect(ax, fanx0, FCZ - FAN_FRAME_W / 2, PF_BD, FAN_FRAME_W, fc=C_ALUM, lw=1.8, zorder=5)
    draw_rect(ax, fanx0, FCZ - FAN_VENTURI_D / 2, PF_BD, FAN_VENTURI_D, fc="#E8EEF4", lw=0.8, zorder=5.5)     # venturi
    ax.plot([fanx0 - 10, fanx0 + PF_BD + 10], [FCZ, FCZ], color=C_CL, lw=0.9, ls=(0, (6, 3)), zorder=7)       # axis CL
    hub_d, hub_l = PF_R * 0.40, PF_BD * 0.58
    draw_rect(ax, fanx0 + (PF_BD - hub_l) / 2, FCZ - hub_d / 2, hub_l, hub_d, fc=C_STEEL, lw=1.0, zorder=8)
    for sgn in (-1, 1):
        for bxo in (0.32, 0.50, 0.68):
            xb = fanx0 + PF_BD * bxo
            ax.plot([xb - 5, xb + 5], [FCZ + sgn * hub_d / 2, FCZ + sgn * (PF_R - 6)],
                    color=C_DIM, lw=1.3, alpha=0.55, zorder=7)
    _leader(ax, fanx0 + PF_BD / 2, FCZ + FAN_FRAME_W / 2 + 4, fanx0 + PF_BD / 2 + 130, FCZ + FAN_FRAME_W / 2 + 120, f"{FAN_FRAME_W}×{fmt_mm(FAN_FRAME_H)} AXIAL FAN (Orion OD172SAP-12HHB) — Fan B (intake)\nINSIDE, on the adapter plate at the duct mouth (4× M4 into taps — pattern: Sheet 2) · SAME joint as Fan A · Cct B · {FAN_DRAW_W:g}W")

    # ── Airflow (intake): outside → louvre → band opening → baffle S-path → fan → into container ──
    pc = C_CL
    ax.annotate("", xy=(lx0 - LOUVRE_HOOD - 5, FCZ - 80), xytext=(lx0 - LOUVRE_HOOD - 70, FCZ - 80),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=2.5), zorder=8)
    ax.text(lx0 - LOUVRE_HOOD - 75, FCZ - 80, "OUTSIDE\nAIR IN", ha="right", va="center", fontsize=9.0, color=pc, fontweight="bold", zorder=10)
    ax.annotate("", xy=(fanx0 + PF_BD + 70, FCZ), xytext=(fanx0 + PF_BD + 5, FCZ),
                arrowprops=dict(arrowstyle="-|>", color=pc, lw=2.5), zorder=8)
    ax.text(fanx0 + PF_BD + 75, FCZ, "INTO\nCONTAINER", ha="left", va="center", fontsize=9.0, color=pc, fontweight="bold", zorder=10)

    ax.text(-200, pz0 - 30, "EXTERIOR", ha="center", va="top", fontsize=9.0, color=C_DIM, fontweight="bold", zorder=10)
    ax.text(DX + DD * 0.65, DZ - 85, "INTERIOR (container)", ha="center", va="top", fontsize=9.0, color=C_DIM, fontweight="bold", zorder=10)

    draw_dim_h(ax, DX, DX + DD, DZ - 55, f"{fmt_mm(DD)}  (baffle duct)", fs=7.5, zorder=10, color=C_DIM)
    draw_dim_h(ax, PLY_X0, PLY_X1, pz1 + 8, f"{fmt_mm(PLY_T)} ply", fs=7, zorder=10, color=C_DIM)
    draw_dim_h(ax, fanx0, fanx0 + PF_BD, DZ - 30, f"{fmt_mm(FAN_BODY_D)}\n(fan body)", fs=7.5, zorder=10, color=C_DIM)

    draw_notes(ax, [
        "NOTES",
        f"1. FAN B — SAME FAN and FAN JOINT as Fan A, a SHORTER DUCT ({fmt_mm(FAN_B_DUCT_DEPTH)}), DIFFERENT FIXING",
        "Fan A (sheet 2) fixes to the container END WALL with an L-bracket + Tek screws (no through-bolt).",
        f"2. Fan B is on the SWINGING cargo-door panel — its duct flange bolts to the panel's {fmt_mm(PLY_T)} exterior PLYWOOD",
        "band with 2× M8 from the interior into captive TEE-NUTS in the ply, top + bottom of the flange.",
        "3. Both fans sit INSIDE at the duct's interior mouth; only the 5708N17 louvre is on the exterior.",
        f"4. Fan B's louvre rides on a {fmt_stock(FAN_B_ADAPT_T)} adapter plate (nuts in pockets) — 4 screws, duct untouched.",
        "5. Screw each duct to its flange on the bench, before the flange goes up; no screw tip may stand past its back.",
    ], x=250, y_top=40, spacing=15, fs=7.5, title_fs=8.5, title_color=C_CL, width=500, wrap=40,
       border_color=C_CL, border_lw=1.0)

    title_block(ax, "SHEET 3 OF 5",
                drawing_title="FAN B MOUNT — PLYWOOD PANEL (TEE-NUT FIXING)",
                subtitle=f"Fan B on the swinging cargo-door panel  ·  fan INSIDE at the duct mouth  ·  M8 into captive tee-nuts in the {fmt_mm(PLY_T)} ply  ·  louvre on an adapter plate outside",
                scale_note="Dimensions in mm",
                doc_id="TBS-LT · Light Trap & Ventilation")
    plt.savefig(os.path.join(DIAGRAMS_DIR, "ventilation-sheet3.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → docs/assets/ventilation-sheet3.png  Done.")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Fan-A grille AL mounting frame (fab blueprint · monochrome)
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet4():
    # All geometry in MILLIMETRES (aspect-equal, mm limits). FRONT VIEW 1:1; SECTION A–A 1:1 (3mm sheet drawn true).
    C = "#1A1A1A"; CL = "#2060A0"; WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    FL, FC, BD, BT = FAN_A_EXT_FRAME, FAN_A_BOX_FACE, FAN_A_BOX_D, FAN_A_BOX_T
    CW, CH = LOUVRE_CUT_W, LOUVRE_CUT_H
    SPX, SPZ, TEK = LOUVRE_STUD_PX / 2, LOUVRE_STUD_PZ / 2, FAN_A_BOX_TEK
    SX = 470                               # SECTION A–A: wall-side (back flange) x
    fig, ax = plt.subplots(figsize=(22, 13), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-330, 760); ax.set_ylim(-470, 300)
    # ── FRONT VIEW (exterior face) ──
    ax.text(0, FL / 2 + 70, "FRONT VIEW — EXTERIOR FACE", ha="center", fontsize=12, fontweight="bold", color=C)
    draw_rect(ax, -FL / 2, -FL / 2, FL, FL, fc="none", color=C, lw=2.2)                          # back flange outline
    draw_rect(ax, -FC / 2, -FC / 2, FC, FC, fc="none", color=C, lw=1.4)                          # face (raised 25mm)
    draw_rect(ax, -CW / 2, -CH / 2, CW, CH, fc="none", color=C, lw=1.8)                          # louvre opening
    ax.plot([-CW / 2 - 18, CW / 2 + 18], [0, 0], color=CL, lw=0.7, ls=(0, (10, 3, 2, 3)))
    ax.plot([0, 0], [-CH / 2 - 18, CH / 2 + 18], color=CL, lw=0.7, ls=(0, (10, 3, 2, 3)))
    for sx in (-1, 1):
        for sz in (-1, 0, 1):
            ax.add_patch(mpatches.Circle((sx * SPX, sz * SPZ), 3.5, fc="none", ec=C, lw=1.3))      # Ø7 stud clearance
        for sz in (-1, 1):
            ax.add_patch(mpatches.Circle((sx * TEK, sz * TEK), SCREW_CLR / 2, fc="none", ec=C, lw=1.3))
    draw_dim_h(ax, -FL / 2, FL / 2, FL / 2 + 40, f"{fmt_mm(FL)} (back flange)", fs=8, color=C)
    draw_dim_h(ax, -FC / 2, FC / 2, FL / 2 + 16, f"{fmt_mm(FC)} (face)", fs=8, color=C)
    draw_dim_h(ax, -CW / 2, CW / 2, -FL / 2 - 22, f"{fmt_mm(CW)} OPENING", fs=8, color=C, above=False)
    draw_dim_h(ax, -SPX, SPX, -FL / 2 - 48, f"{fmt_stock(2 * SPX)} STUDS", fs=8, color=C, above=False)
    draw_dim_h(ax, -TEK, TEK, -FL / 2 - 74, f"{fmt_mm(2 * TEK)} TEK", fs=8, color=C, above=False)
    for x, z in ((-CW / 2, -CH / 2), (CW / 2, -CH / 2), (-SPX, -SPZ), (SPX, -SPZ), (-TEK, -TEK), (TEK, -TEK)):
        ax.plot([x, x], [z, -FL / 2 - 74], **WIT)
    draw_dim_v(ax, -FL / 2 - 22, -CH / 2, CH / 2, f"{fmt_mm(CH)}", fs=8, color=C)
    draw_dim_v(ax, -FL / 2 - 52, -SPZ, SPZ, f"{fmt_mm(2 * SPZ)}", fs=8, color=C)
    draw_dim_v(ax, -FL / 2 - 82, 0, SPZ, f"{fmt_mm(SPZ)}", fs=8, color=C)
    for x, z in ((-CW / 2, CH / 2), (-CW / 2, -CH / 2), (-SPX, SPZ), (-SPX, -SPZ), (-SPX, 0)):
        ax.plot([x, -FL / 2 - 82], [z, z], **WIT)
    leader(ax, SPX, SPZ, FL / 2 + 30, FL / 2 - 10, "6× Ø7 THROUGH — louvre 1/4in studs\n(nuts inside the box)", fs=8, color=C, arrow_style="->", ha="left")
    leader(ax, TEK, -TEK, FL / 2 + 30, -FL / 2 + 20, f"4× 15/64in (Ø{SCREW_CLR:.1f}) — #12 × 3/4in drilling screw →\ncorrugation crests (back flange corners)", fs=8, color=C, arrow_style="->", ha="left")
    axx = CW / 2 - 30                      # cut through the louvre opening
    ax.plot([axx, axx], [-FL / 2 - 10, FL / 2 + 6], color=C, lw=0.9, ls=(0, (9, 3, 2, 3)))
    ax.text(axx - 6, FL / 2 + 3, "A", ha="right", va="bottom", fontsize=9, fontweight="bold", color=C)
    ax.text(axx - 6, -FL / 2 - 3, "A", ha="right", va="top", fontsize=9, fontweight="bold", color=C)
    # ── SECTION A–A (hat profile; wall to the right) ──
    ax.text(SX - BD / 2, FL / 2 + 70, "SECTION A–A", ha="center", fontsize=12, fontweight="bold", color=C)
    HI = FC / 2 - BT
    for sg in (-1, 1):
        draw_rect(ax, SX - BT, (HI if sg > 0 else -FL / 2), BT, FL / 2 - HI, fc=C_ALUM, color=C, lw=1.2)          # back flange
        draw_rect(ax, SX - BD + BT, (HI if sg > 0 else -FC / 2), BD - 2 * BT, BT, fc=C_ALUM, color=C, lw=1.2)     # wall
        draw_rect(ax, SX - BD, (CH / 2 if sg > 0 else -FC / 2), BT, FC / 2 - CH / 2, fc=C_ALUM, color=C, lw=1.2)  # face, cut through the opening
    ax.plot([SX, SX], [-FL / 2 - 30, FL / 2 + 30], color="#777", lw=1.0, ls=(0, (6, 3)))
    ax.text(SX + 6, FL / 2 + 26, "wall crests", fontsize=7, color="#555", va="top")
    draw_dim_h(ax, SX - BD, SX, -FL / 2 - 22, f"{fmt_mm(BD)}", fs=8, color=C, above=False, lbl_bg=True)
    leader(ax, SX - BT / 2, FL / 2 - 10, SX + 60, FL / 2 - 60, f"{fmt_stock(BT)} 5052-H32 Al, folded\n+ corners welded or riveted", fs=7.5, color=C, arrow_style="->", ha="left")
    draw_notes(ax, [
        f"Material: {fmt_stock(FAN_A_BOX_T)} 5052-H32 aluminum sheet, hat section — {fmt_mm(FL)} sq. back flange, {fmt_mm(BD)} walls, {fmt_mm(FC)} sq. face. Deburr all edges.",
        f"Face: {fmt_num(CW)} × {fmt_mm(CH)} opening for the McMaster 5708N17 louvre (its mesh filter sits in the box behind it); 6× Ø7 for the louvre's 1/4in studs, nuts inside.",
        f"The studs ({fmt_mm(LOUVRE_STUD_L)}) end {fmt_mm(BD - LOUVRE_STUD_L)} short of the wall; the filter ({fmt_mm(LOUVRE_FILTER_D)} deep) clears it by {fmt_mm(BD - LOUVRE_FILTER_D)}.",
        "BOX → WALL: 4× #12 × 3/4in 410 SS flanged-hex drilling screws (#3 point) through the back flange corners into the corrugation crests; silicone bead over the valleys.",
    ], -320, -330, 22, fs=8, color=C)
    title_block(ax, "SHEET 4 OF 5",
                drawing_title="FAN-A LOUVRE BOX FRAME",
                subtitle=f"5052-H32 · {fmt_mm(FL)} sq. × {fmt_mm(BD)} hat section · {fmt_num(CW)}×{fmt_num(CH)} opening · 6× Ø7 (studs) · 4× 15/64in (Ø{SCREW_CLR:.1f}) (TEK) · monochrome",
                scale_note="FRONT VIEW 1:1 · SECTION A–A 1:1 · mm",
                doc_id="TBS-LT · Light Trap & Ventilation")
    plt.savefig(os.path.join(DIAGRAMS_DIR, "ventilation-sheet4.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → docs/assets/ventilation-sheet4.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────
# SHEET 5 — Cooler-inlet light-trap baffle box (fab blueprint · monochrome)
# ─────────────────────────────────────────────────────────────────────────────
def draw_sheet5():
    # MILLIMETRES, aspect-equal. SECTION A-A: Yd across (wall inner flats at 0, room to the right), Z up from the box floor.
    # FRONT VIEW: from the room, X running right to left across the box, Z up from the box floor. Both 1:1.
    C = "#1A1A1A"; CL = "#2060A0"
    W, H, D, T = EVAP_BOX_X1 - EVAP_BOX_X0, EVAP_BOX_Z1 - EVAP_BOX_Z0, EVAP_BOX_D, EVAP_BOX_T
    BY, GAP, R = EVAP_BAFFLE_YD, EVAP_BAFFLE_GAP, EVAP_DUCT_D / 2
    IZ, IX = EVAP_DUCT_Z - EVAP_BOX_Z0, EVAP_DUCT_X - EVAP_BOX_X0
    Y0, FL, BT, BW, BL = EVAP_BOX_YD0, EVAP_BOX_FLANGE, EVAP_WALL_BAR_T, EVAP_WALL_BAR_W, EVAP_WALL_BAR_L
    WD, RS, RH = CONTAINER_CORRUGATION_DEPTH, EVAP_STUB_OD / 2, EVAP_WALL_HOLE_D / 2
    SY0, SY1 = -(WD - EVAP_STUB_RECESS), Y0 + T + EVAP_SEAT_L          # stub ends (Yd)
    ZB, ZT = -FL / 2, H + FL / 2                                         # flange / bar / bolt centers (Z from the box floor)
    TT = 4                                       # sheet drawn 4mm thick so it reads (real T in the notes)
    FX = 600                                     # front view origin (plot x)
    fig, ax = plt.subplots(figsize=(22, 14), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-340, 1340); ax.set_ylim(-560, 800)
    # ── SECTION A-A ──────────────────────────────────────────────────────────
    ax.text(Y0 + D / 2 - 40, H + 140, "SECTION A-A — AT THE INLET CENTER", ha="center", fontsize=12, fontweight="bold", color=C)
    for z0, z1 in ((-80, IZ - RH), (IZ + RH, H + 80)):                  # wall band, cut by the Ø hole
        ax.add_patch(mpatches.Rectangle((-WD, z0), WD, z1 - z0, fc="#D8D8D8", ec=C, lw=0.8, hatch="xx"))
    ax.text(-WD - 5, -95, f"CONTAINER WALL\n(corrugated, {fmt_mm(WD)})", ha="right", va="top", fontsize=7, color=C)
    for x, y, w, h in ((Y0, -FL, TT, H + 2 * FL), (Y0 + D - TT, 0, TT, H), (Y0, 0, D, TT), (Y0, H - TT, BY + TT, TT),
                       (Y0 + BY, GAP, TT, H - GAP)):
        ax.add_patch(mpatches.Rectangle((x, y), w, h, fc=C, ec=C))
    for zc in (ZB, ZT):                                                  # wall bars + flange bolts
        ax.add_patch(mpatches.Rectangle((0, zc - BW / 2), BT, BW, fc="#B0B0B8", ec=C, lw=0.8, hatch="////"))
        ax.add_patch(mpatches.Rectangle((-EVAP_WALL_BOLT_TAIL, zc - EVAP_WALL_BOLT_D / 2), EVAP_WALL_BOLT_L, EVAP_WALL_BOLT_D,
                                        fc="white", ec=C, lw=0.8))
        ax.add_patch(mpatches.Rectangle((Y0 + TT + EVAP_WALL_WASHER_T, zc - 6.5), 5.3, 13, fc="#404040", ec=C, lw=0.6))
    for zc in (IZ - RS, IZ + RS - 2):                                    # Ø8in stub walls (drawn 2mm)
        ax.add_patch(mpatches.Rectangle((SY0, zc), SY1 - SY0, 2, fc=C, ec=C))
    for zs in (-1, 1):                                                   # Sikaflex bead, stub → hole, from outside
        z_in, z_out = IZ + zs * RS, IZ + zs * RH
        ax.add_patch(mpatches.Polygon([(-WD, z_in), (-WD, z_out + zs * 4), (-WD - 10, z_out + zs * 6)], closed=True, fc="#5A3020", ec="#5A3020"))
    ax.add_patch(mpatches.Rectangle((SY1 - EVAP_COUPLING_L, IZ - RS + 4), EVAP_COUPLING_L, 2 * RS - 8,
                                    fc="none", ec=C, lw=1.0, ls=(0, (6, 3))))
    ax.text(SY1 - EVAP_COUPLING_L - 5, IZ + RS + 12, "push-in coupling\n(on the duct, removable)", ha="right", va="bottom", fontsize=7, color=C)
    for (x0, y0), (x1, y1) in (((Y0 + 12, IZ), (Y0 + BY - 12, IZ)), ((Y0 + BY / 2, IZ - RS - 20), (Y0 + BY / 2, GAP / 2 + 10)),
                               ((Y0 + BY / 2 + 8, GAP / 2), (Y0 + BY + 30, GAP / 2)), ((Y0 + BY + 52, GAP + 20), (Y0 + BY + 52, H + 20))):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=CL, lw=1.4))
    ax.text(Y0 + BY + 60, H + 92, "AIR OUT (top slot)", fontsize=8, color=CL)
    draw_dim_h(ax, Y0, Y0 + D, -55, f"{fmt_mm(D)}", fs=8, above=False)
    draw_dim_h(ax, 0, EVAP_BOX_FRONT_YD, -105, f"{fmt_mm(EVAP_BOX_FRONT_YD)} WALL → FRONT", fs=8, above=False)
    draw_dim_h(ax, Y0, Y0 + BY, H + 50, f"{fmt_mm(BY)}", fs=8)
    draw_dim_h(ax, Y0 + BY + TT, Y0 + D, H + 50, f"{fmt_mm(D - BY - 2 * T)} SLOT", fs=8)
    draw_dim_h(ax, SY0, SY1, IZ + RS + 30, f"STUB {fmt_mm(EVAP_STUB_L)}", fs=8, lbl_bg=True)
    draw_dim_v(ax, Y0 + D + 26, 0, H, f"{fmt_mm(H)}", fs=8, right=True)
    draw_dim_v(ax, Y0 + BY + 30, 0, GAP, f"{fmt_mm(GAP)}", fs=8, right=True)
    draw_dim_v(ax, -WD - 280, 0, IZ, f"{fmt_mm(IZ)}", fs=8)
    leader(ax, Y0 + BY + TT, H * 0.55, Y0 + D + 130, H * 0.62, "BAFFLE — hung from the lid,\nstops above the floor", fs=7.5, color=C, arrow_style="->", ha="left")
    leader(ax, SY1 - 4, IZ - RS + 1, Y0 + D + 130, IZ - RS - 10,
           f"Ø{fmt_in(EVAP_STUB_OD)} GALV. DUCT STUB,\nseam-sealed into the back plate; its last\n{fmt_mm(EVAP_SEAT_L)} is the coupling's gasket seat",
           fs=7.5, color=C, arrow_style="->", ha="left")
    leader(ax, -WD - 3, IZ - RS - 3, -WD - 40, IZ - RS - 90,
           f"SIKAFLEX-1a BEAD, FROM OUTSIDE\nstub → {fmt_dia(EVAP_WALL_HOLE_D)} wall hole\n(the light seal)", fs=7.5, color=C, arrow_style="->", ha="right")
    leader(ax, BT / 2, ZT + BW / 2, -WD - 40, H + 95,
           f"{fmt_in(BT)} × {fmt_in(BW)} A36 BAR, welded\nto the inner flats, tapped M8", fs=7.5, color=C, arrow_style="->", ha="right")
    leader(ax, Y0 + TT + 8, ZB - 5, Y0 + D + 130, -40,
           f"M{EVAP_WALL_BOLT_D}×{EVAP_WALL_BOLT_L} 8.8 + WASHER; tail\n{fmt_mm(EVAP_WALL_BOLT_TAIL)} into a recess", fs=7.5, color=C, arrow_style="->", ha="left")
    ax.text(Y0 + D / 2 + 40, -175, "TWO 180° TURNS: in at the back → DOWN the back channel →\nunder the baffle → UP the front channel → out the top.\nNo straight line from the inlet to the slot.",
            ha="center", va="top", fontsize=8, color=C)
    # ── FRONT VIEW ───────────────────────────────────────────────────────────
    BX0 = FX + W / 2 - BL / 2
    ax.text(FX + W / 2, H + 140, "FRONT VIEW — FROM THE ROOM", ha="center", fontsize=12, fontweight="bold", color=C)
    for zc in (ZB, ZT):
        ax.add_patch(mpatches.Rectangle((BX0, zc - BW / 2), BL, BW, fc="#E4E4E8", ec=C, lw=0.8, ls=(0, (4, 2)), zorder=1))
    draw_rect(ax, FX, -FL, W, H + 2 * FL, fc="white", color=C, lw=1.0)
    draw_rect(ax, FX, 0, W, H, fc="none", color=C, lw=2.0)
    for zc in (ZB, ZT):
        for sx in (-1, 1):
            ax.add_patch(mpatches.Circle((FX + W / 2 + sx * EVAP_WALL_BOLT_DX, zc), EVAP_WALL_BOLT_D / 2 + 3, fc="#404040", ec=C, lw=0.6, zorder=5))
    ax.add_patch(mpatches.Rectangle((FX + TT, H - TT), W - 2 * TT, TT, fc="none", ec=CL, lw=1.0, hatch="....", zorder=5))
    ax.add_patch(mpatches.Circle((FX + W - IX, IZ), RS, fc="none", ec=C, lw=1.0, ls=(0, (6, 3)), zorder=5))
    ax.plot([FX + W - IX - RS - 15, FX + W - IX + RS + 15], [IZ, IZ], color=CL, lw=0.7, ls=(0, (10, 3, 2, 3)), zorder=5)
    ax.plot([FX + W - IX, FX + W - IX], [IZ - RS - 15, IZ + RS + 15], color=CL, lw=0.7, ls=(0, (10, 3, 2, 3)), zorder=5)
    ax.text(FX + W - IX, IZ, "INLET STUB Ø8in\n(behind)", ha="center", va="center", fontsize=8, color=C, bbox=LBL_BG, zorder=6)
    for sy in (-200, H + 75):
        ax.plot([FX + W - IX, FX + W - IX], [sy, sy + 22], color=C, lw=1.6)
        ax.text(FX + W - IX - 8, sy + 11, "A", ha="right", va="center", fontsize=10, fontweight="bold", color=C)
    draw_dim_h(ax, FX, FX + W, -FL - 30, f"{fmt_mm(W)}", fs=8, above=False)
    draw_dim_h(ax, FX + W - IX, FX + W, -FL - 70, f"{fmt_mm(IX)}", fs=8, above=False)
    draw_dim_h(ax, BX0, BX0 + BL, -FL - 110, f"{fmt_mm(BL)} WALL BAR", fs=8, above=False)
    draw_dim_h(ax, FX + W / 2 - EVAP_WALL_BOLT_DX, FX + W / 2 + EVAP_WALL_BOLT_DX, H + FL + 18, f"{fmt_mm(2 * EVAP_WALL_BOLT_DX)}", fs=8)
    draw_dim_v(ax, FX + W + 26, 0, IZ, f"{fmt_mm(IZ)}", fs=8, right=True)
    draw_dim_v(ax, BX0 + BL + 20, H, H + FL, f"{fmt_mm(FL)} FLANGE", fs=8, right=True)
    draw_dim_v(ax, BX0 + BL + 20, -FL, ZB, f"{fmt_mm(FL / 2)}", fs=8, right=True)
    ax.text(FX + W / 2, H - 50, f"TOP SLOT {fmt_num(W - 2 * T)} × {fmt_mm(D - BY - 2 * T)} (front half of the top)", ha="center", fontsize=8, color=CL, zorder=6)
    draw_dim_v(ax, FX + W + 110, -FL, H + FL, f"{fmt_mm(H + 2 * FL)} BACK PLATE", fs=8, right=True)
    ax.text(FX + W + 170, H * 0.42, f"Wall position (container):\nX{EVAP_BOX_X0}–{EVAP_BOX_X1}, Z{EVAP_BOX_Z0}–{EVAP_BOX_Z1}\n"
            f"(back plate Z{EVAP_BOX_Z0 - FL}–{EVAP_BOX_Z1 + FL})\ninlet center X{EVAP_DUCT_X}, Z{EVAP_DUCT_Z}\n"
            f"bars X{fmt_num(EVAP_BOX_X0 + W / 2 - BL / 2)}–{fmt_num(EVAP_BOX_X0 + W / 2 + BL / 2)}",
            fontsize=8, color=C, va="top")
    ax.text(FX + W + 170, H * 0.42 - 170, "Bars dashed: behind the flanges.\nBolts drawn at ±40mm;\nset over a recess on site.",
            fontsize=7.5, color=C, va="top")
    # ── CUT LIST + NOTES ─────────────────────────────────────────────────────
    draw_notes(ax, [
        f"CUT LIST — {fmt_mm(T)} (20 ga) galvanized sheet, matte black inside:",
        f"  1  Back plate  {W} × {fmt_num(H + 2 * FL)} ({fmt_mm(FL)} flange above the lid + below the floor), {fmt_dia(EVAP_PLATE_HOLE_D)} hole at X{IX} / Z{fmt_num(IZ + FL)}; 4× Ø9 match-drilled to the bar taps"
        f"      2  Sides ×2  {fmt_num(D - T)} × {H}",
        f"  3  Floor  {fmt_num(W - 2 * T)} × {fmt_num(D - 2 * T)}      4  Front  {fmt_num(W - 2 * T)} × {H}      5  Lid (over the back channel only)  {fmt_num(W - 2 * T)} × {BY}"
        f"      6  Baffle  {fmt_num(W - 2 * T)} × {fmt_num(H - GAP)} (hangs from the lid, {fmt_mm(GAP)} above the floor)",
        f"  7  Inlet stub  Ø8in galvanized duct × {fmt_mm(EVAP_STUB_L)}: spot-welded into the back-plate hole, seam-sealed all round; {fmt_mm(EVAP_SEAT_L)} inside the box, outer end {fmt_mm(EVAP_STUB_RECESS)} inside the outer crests",
        f"  8  Wall bars ×2  {fmt_in(BT)} × {fmt_in(BW)} A36 flat bar × {fmt_mm(BL)} (≥ one corrugation pitch + one inner flat, so each spans a whole inner flat)",
        f"Mount: weld the bars level, centered on the hole, {fmt_mm(H + FL)} apart (centers), stitch-welded to every inner flat they cross. Tap each bar M8 twice, ≥40mm apart, where it bridges a recess;",
        f"  hang the box on 4× M{EVAP_WALL_BOLT_D}×{EVAP_WALL_BOLT_L} class 8.8 zinc + washer (tail {fmt_mm(EVAP_WALL_BOLT_TAIL)} into the recess). Seal the stub to the {fmt_dia(EVAP_WALL_HOLE_D)} wall hole from OUTSIDE with Sikaflex-1a — light-tight.",
        f"Fits the {SWING_LOCK_DEG}° transport swing of the hinged panel (front at Yd{EVAP_BOX_FRONT_YD}, ≥20mm; check_swing_sweep.py). Air path ≥ ~{BY * W / 32400:.0%} of the Ø8in duct area.",
    ], -290, -270, 24, fs=8.5, color=C)
    title_block(ax, "SHEET 5 OF 5",
                drawing_title="COOLER-INLET LIGHT-TRAP BAFFLE BOX",
                subtitle=f"Galvanized {fmt_mm(T)} · {W}×{H}×{fmt_mm(D)} · flanged back plate on 2 welded wall bars · Ø8in stub · two 180° turns · monochrome",
                scale_note="SECTION + FRONT VIEW 1:1 (sheet thickness drawn 4mm) · mm",
                doc_id="TBS-LT · Light Trap & Ventilation")
    plt.savefig(os.path.join(DIAGRAMS_DIR, "ventilation-sheet5.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → docs/assets/ventilation-sheet5.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Generating TBS-001 Light Trap & Ventilation diagrams...")
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
    draw_sheet4()
    draw_sheet5()
    print("Done.")
