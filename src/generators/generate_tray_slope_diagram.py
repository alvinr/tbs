#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Processing-tray drainage: the Yd-only surface slope + the self-draining near-rim gutter
(a press-brake offset) that falls inward to a pickup well pressed below its low point.

Sheets (all read tbs_constants — single source):
  1. Plan — Yd surface fall + near-rim gutter converging to the center pickup well, the two
     panel seam laps, the gutter wheel bridges + spray beam.
  2. Section A-A (Yd-Z, through the pickup) — the surface falls far→near; the floor edge dips
     with the gutter and blends back to the level Yd slope; the well bottoms on Z0.
  3. Section B-B (X-Z, near rim) — gutter falls to the pickup well; the LEVEL beam clears
     the level walkway support arms; the wheel bridges span the gutter at the tray ends.
  4. Details — the pickup section (well depth, gutter offset, floor height at the near rim) +
     the gutter's inward fall with the seam laps.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow, Circle

from tbs_constants import PROC_TRAY_LAP_DROP, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, PROC_TRAY_D, PROC_TRAY_FLOOR_Z_LOW, PROC_TRAY_FLOOR_Z_HIGH, PROC_TRAY_DRAIN_X, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_Z, PROC_TRAY_GUTTER_W, PROC_TRAY_GUTTER_Z_CENTER, PROC_TRAY_GUTTER_Z_END, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_WELL_DEPTH, PROC_TRAY_SHEET_T, PROC_TRAY_DIP_BLEND, PROC_TRAY_SEAMS_X, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R, tray_floor_z, tray_gutter_floor_z, tray_sheet_z, tray_rim_top_z, SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_L, SPRAY_BAR_BEAM_BOT_RISE, SPRAY_BAR_BEAM_H, SPRAY_BAR_BEAM_TOP_RISE, WALKWAY_LEFT_X, WALKWAY_RIGHT_X, WALKWAY_W, WALKWAY_H, WALKWAY_GRATE_T, LEFT_WK_CANT_ARM_Z0, WALKWAY_LEFT_SPAN, C_WID, SPRAY_BAR_BEAM_W, PROC_TRAY_SUMP_D, PROC_TRAY_SLOPE, PROC_TRAY_GUTTER_SLOPE, DIAGRAMS_DIR, DIAGRAM_DPI, C_STEEL
from tbs_constants import PROC_TRAY_SHIM_N, PROC_TRAY_SHIM_PITCH, PROC_TRAY_SHIM_W, PROC_TRAY_SHIM_XS
from tbs_title_block import title_block
from tbs_drawing import leader, draw_dim_h, draw_dim_v, fmt_mm, fmt_num, LBL_BG

TOTAL_SHEETS = 4
XC = PROC_TRAY_DRAIN_X                       # center pickup
YG = PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W  # gutter inboard edge (the offset bend)
WELL_XA, WELL_XB = XC - PROC_TRAY_SUMP_W / 2, XC + PROC_TRAY_SUMP_W / 2
_EPS = 1e-6
L_ARM_Z = LEFT_WK_CANT_ARM_Z0               # left cantilever-arm underside
R_ARM_Z = LEFT_WK_CANT_ARM_Z0                # right frame underside matches the left
GRATE_B = WALKWAY_H - WALKWAY_GRATE_T        # grate bottom
C_SURF = "#8a6d3b"; C_WATER = "#0B3D66"; C_GUT = "#7EA8D8"
C_BEAM = "#8892A0"; C_WK = "#C8D8E8"; C_SEAM = "#6F7F90"; C_BRIDGE = "#B0B0B8"
GUT_RATIO = round(1 / PROC_TRAY_GUTTER_SLOPE)
GUT_FALL = PROC_TRAY_GUTTER_Z_END - PROC_TRAY_LAP_DROP - PROC_TRAY_GUTTER_Z_CENTER   # the 1:400 fall alone, without the step at the seam
EDGE_Z_C = tray_sheet_z(XC, YG + _EPS)       # floor edge beside the well (dipped)


def _edge_z(x):
    """Floor-edge Z just inboard of the gutter offset bend (dips with the gutter)."""
    return tray_sheet_z(x, YG + _EPS)


def _gutter_xs():
    xs = set(range(PROC_TRAY_X_L, PROC_TRAY_X_R + 1, 20)) | {WELL_XA - _EPS, WELL_XA, WELL_XB, WELL_XB + _EPS, PROC_TRAY_X_R}
    return sorted(xs)


def _pickup_yds(y_hi):
    """Yd stations for a Yd-Z cut at the pickup: the well, the offset step, then the dipped floor."""
    return [PROC_TRAY_YD_NEAR, YG, YG + _EPS] + list(range(YG + 10, int(y_hi) + 1, 10))


def _tb(fig, sheet, subtitle, scale_note):
    # The title block lives on its own short strip axes; title_block's `height` is a fraction
    # of THIS axes, so it must be large (near-1) or the three rows collapse onto each other.
    ax = fig.add_axes([0.04, 0.008, 0.92, 0.07]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    title_block(ax, f"SHEET {sheet} OF {TOTAL_SHEETS}", drawing_title="PROCESSING TRAY — DRAINAGE",
                subtitle=subtitle, scale_note=scale_note, height=0.9)


def _save(fig, name):
    path = os.path.join(DIAGRAMS_DIR, name)
    fig.savefig(path, dpi=DIAGRAM_DPI, bbox_inches="tight"); plt.close(fig); print(f"  {path} saved")


WELL_NOTE_DX, WELL_NOTE_DY = 200, 130   # pickup-well note in the open band left of the A/B cut letters


# ── Sheet 1 — PLAN ────────────────────────────────────────────────────────────
def sheet1():
    fig = plt.figure(figsize=(13, 8.4))
    ax = fig.add_axes([0.06, 0.12, 0.90, 0.80]); ax.set_aspect("equal")
    XL, XR, YN, YF = PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR
    ax.add_patch(Rectangle((XL, YN), XR - XL, PROC_TRAY_D, facecolor="#EAF1F7", edgecolor="#2060A0", lw=1.6))
    for wk in [(XL, 0, XR - XL, WALKWAY_W), (XL, C_WID - WALKWAY_W, XR - XL, WALKWAY_W),
               (WALKWAY_LEFT_X, WALKWAY_W, WALKWAY_W, WALKWAY_LEFT_SPAN), (WALKWAY_RIGHT_X, WALKWAY_W, WALKWAY_W, WALKWAY_LEFT_SPAN)]:
        ax.add_patch(Rectangle(wk[:2], wk[2], wk[3], facecolor=C_WK, edgecolor="#7a7a7a", lw=0.7, alpha=0.85))
    for x in (900, 1550, 2950, 3900):
        ax.add_patch(FancyArrow(x, 1750, 0, -950, width=14, head_width=70, head_length=90,
                     color="#2E8B57", alpha=.8, length_includes_head=True))
    ax.text(XC, 1930, "SURFACE falls far → near (Yd only — LEVEL across X)", ha="center",
            fontsize=10, color="#1E6E1E", fontweight="bold", bbox=LBL_BG, zorder=7)
    for a, b in PROC_TRAY_SEAMS_X:
        ax.add_patch(Rectangle((a, YN), b - a, PROC_TRAY_D, facecolor=C_SEAM, edgecolor="#3A4654", lw=0.6,
                               hatch="////", alpha=0.75, zorder=3.5))
    gy = YN + PROC_TRAY_GUTTER_W / 2
    ax.add_patch(Rectangle((XL, YN), XR - XL, PROC_TRAY_GUTTER_W, facecolor=C_GUT, edgecolor="#204060", lw=1.0, zorder=3))
    ax.add_patch(FancyArrow(900, gy, XC - 1350, 0, width=10, head_width=55, head_length=90, color=C_WATER, length_includes_head=True, zorder=4))
    ax.add_patch(FancyArrow(3900, gy, -(XC - 1350), 0, width=10, head_width=55, head_length=90, color=C_WATER, length_includes_head=True, zorder=4))
    ax.add_patch(Rectangle((WELL_XA, YN), PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, facecolor=C_WATER, edgecolor="k", lw=0.8, zorder=5))
    ax.add_patch(Circle((XC, gy), PROC_TRAY_SUMP_D * 0.3, facecolor="white", edgecolor="k", lw=0.8, zorder=6))
    for wx in (SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R):
        ax.add_patch(Rectangle((wx - PROC_TRAY_BRIDGE_W / 2, YN), PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L,
                               facecolor=C_BRIDGE, edgecolor="#111", lw=0.9, zorder=6))
    leader(ax, WELL_XA, YN, XC - WELL_NOTE_DX, YN - WELL_NOTE_DY,
           f"single CENTER pickup well {PROC_TRAY_SUMP_W} × {fmt_mm(PROC_TRAY_SUMP_D)},\n"
           f"pressed {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter, bottom on Z0\n(P-04 suction rises through the walkway,\nup the pinhole wall to P-04)",
           fs=8.5, color=C_WATER, ha="right", va="top", arrow_style="->", font={"fontweight": "bold"}, relpos=(1, 1))
    ax.text(XC, YN + PROC_TRAY_GUTTER_W + 55, f"near-rim GUTTER ({fmt_mm(PROC_TRAY_GUTTER_OFFSET)} brake offset) falls 1:{GUT_RATIO} both ways → center",
            ha="center", fontsize=8.5, color=C_WATER, bbox=LBL_BG, zorder=7)
    for sx in PROC_TRAY_SHIM_XS:         # slope shims, hidden under the pan
        ax.add_patch(Rectangle((sx, YG), PROC_TRAY_SHIM_W, YF - YG, fc="none", ec="#9A5B00", lw=0.9, ls="--", zorder=3.4))
    draw_dim_h(ax, PROC_TRAY_SHIM_XS[0], PROC_TRAY_SHIM_XS[1], YN + PROC_TRAY_D * 0.8, f"{fmt_mm(PROC_TRAY_SHIM_PITCH)} shim pitch", fs=7.5)
    leader(ax, PROC_TRAY_SHIM_XS[1], YN + PROC_TRAY_D * 0.27, 1290, YN + PROC_TRAY_D * 0.27, f"SLOPE SHIM (under the pan)\n{PROC_TRAY_SHIM_N}× HDPE, {fmt_mm(PROC_TRAY_SHIM_W)} wide",
           fs=8, color="#9A5B00", ha="right", va="center", arrow_style="->")
    s1, s2 = PROC_TRAY_SEAMS_X
    leader(ax, s1[1], YN + PROC_TRAY_D * 0.24, 1800, 610, "SEAM LAP\n(end panel over middle)",
           fs=8, color="#3A4654", ha="left", va="center", arrow_style="->")
    leader(ax, s2[1], YN + PROC_TRAY_D * 0.24, 3240, 610, "SEAM LAP\n(end panel over middle)",
           fs=8, color="#3A4654", ha="left", va="center", arrow_style="->")
    leader(ax, SPRAY_WHEEL_X_L + PROC_TRAY_BRIDGE_W / 2, YN + PROC_TRAY_BRIDGE_L, 620, 430,
           "GUTTER WHEEL BRIDGE\n(loose, 16 ga 304)", fs=8, color="#111", ha="left", va="center", arrow_style="->")
    leader(ax, SPRAY_WHEEL_X_R - PROC_TRAY_BRIDGE_W / 2, YN + PROC_TRAY_BRIDGE_L, 4180, 430,
           "GUTTER WHEEL BRIDGE\n(loose, 16 ga 304)", fs=8, color="#111", ha="right", va="center", arrow_style="->")
    ax.add_patch(Rectangle((SPRAY_BEAM_TUBE_X_L, YN + PROC_TRAY_D / 2 - SPRAY_BAR_BEAM_W / 2), SPRAY_BEAM_TUBE_L, SPRAY_BAR_BEAM_W,
                           facecolor=C_BEAM, edgecolor="#111", lw=1.0, zorder=5))   # one beam position (it travels in Yd)
    ax.text(3545, 1135, "spray beam — level across X\n(clears the walkway arms)", ha="center", va="top", fontsize=8, color="#111")
    ax.text(XC - 90, YF + 40, "A", fontsize=12, fontweight="bold", color="#B00")
    ax.text(XC - 90, YN - 100, "A", fontsize=12, fontweight="bold", color="#B00")
    ax.plot([XC, XC], [YN - 40, YF + 60], color="#B00", lw=0.8, ls=":", zorder=6)
    ax.text(XC - 30, YN - 250, "B", fontsize=12, fontweight="bold", color="#B00"); ax.text(XR + 60, YN - 250, "B", fontsize=12, fontweight="bold", color="#B00")
    ax.plot([XC, XR + 60], [YN - 20, YN - 20], color="#B00", lw=0.8, ls=":")
    ax.set_xlim(XL - 200, XR + 200); ax.set_ylim(YN - 400, YF + 120)
    ax.set_xlabel("X (mm)"); ax.set_ylabel("Yd (mm)")
    ax.set_title("PLAN — Yd surface slope (green) + near-rim gutter to the center pickup well (blue) · 3 panels, 2 seam laps", fontsize=11)
    ax.grid(True, ls=":", lw=0.4, alpha=0.4)
    _tb(fig, 1, "PLAN — YD SURFACE FALL + NEAR-RIM GUTTER TO CENTER PICKUP", "PLAN — TO SCALE")
    _save(fig, "tray-slope-sheet1.png")


# ── Sheet 2 — SECTION A-A (Yd-Z, through the pickup) ────────────────────────────
def sheet2():
    fig = plt.figure(figsize=(12, 6.0))
    ax = fig.add_axes([0.07, 0.16, 0.88, 0.72])
    yds = _pickup_yds(PROC_TRAY_YD_FAR)
    top = [tray_sheet_z(XC, y) for y in yds]
    ax.fill_between(yds, [t - PROC_TRAY_SHEET_T for t in top], top, color=C_STEEL)
    ax.plot(yds, top, color=C_SURF, lw=2.4)
    lvl = yds[2:]
    ax.plot(lvl, [tray_floor_z(XC, y) for y in lvl], color=C_SURF, lw=1.0, ls="--")
    ax.add_patch(Rectangle((PROC_TRAY_YD_NEAR, PROC_TRAY_SHEET_T), PROC_TRAY_SUMP_D, PROC_TRAY_WELL_DEPTH,
                 facecolor=C_GUT, edgecolor="#204060", lw=0.8))
    gz = tray_gutter_floor_z(WELL_XB)
    ax.plot([PROC_TRAY_YD_NEAR, YG], [gz, gz], color=C_WATER, lw=1.0, ls="--")
    ax.plot([PROC_TRAY_YD_NEAR, PROC_TRAY_YD_NEAR], [0, tray_rim_top_z(XC, PROC_TRAY_YD_NEAR)], color=C_SURF, lw=1.6)
    ax.plot([PROC_TRAY_YD_FAR, PROC_TRAY_YD_FAR], [top[-1], tray_rim_top_z(XC, PROC_TRAY_YD_FAR)], color=C_SURF, lw=1.6)
    yb = 1200
    ax.add_patch(Rectangle((yb - 40, tray_floor_z(XC, yb) + SPRAY_BAR_BEAM_BOT_RISE), 80, SPRAY_BAR_BEAM_H,
                 facecolor=C_BEAM, edgecolor="#111"))
    ax.text(yb - 60, tray_floor_z(XC, yb) + SPRAY_BAR_BEAM_BOT_RISE + SPRAY_BAR_BEAM_H / 2, "spray beam\n(wheels ride the level floor)",
            ha="right", va="center", fontsize=7.5)
    leader(ax, PROC_TRAY_YD_FAR, PROC_TRAY_FLOOR_Z_HIGH, 1500, 45,
           f"{fmt_mm(PROC_TRAY_FLOOR_Z_HIGH - PROC_TRAY_FLOOR_Z_LOW)} fall over {fmt_mm(PROC_TRAY_D)} (1:{round(1 / PROC_TRAY_SLOPE)})",
           fs=8.5, color=C_SURF, ha="left", va="center", arrow_style="->", relpos=(1, 0.5))
    yd_dip = YG + PROC_TRAY_DIP_BLEND / 2
    leader(ax, yd_dip, tray_sheet_z(XC, yd_dip), 760, 6,
           f"floor edge dips with the gutter ({fmt_mm(tray_floor_z(XC, YG) - PROC_TRAY_LAP_DROP - EDGE_Z_C)} at the pickup),\n"
           f"blends back to the Yd slope over {fmt_mm(PROC_TRAY_DIP_BLEND)}",
           fs=8, color=C_SURF, ha="left", va="center", arrow_style="->")
    leader(ax, PROC_TRAY_YD_NEAR + PROC_TRAY_SUMP_D / 2, PROC_TRAY_SHEET_T + PROC_TRAY_WELL_DEPTH / 2, 280, 52,
           f"pickup WELL — pressed {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter, bottom on Z0",
           fs=8, color=C_WATER, ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    leader(ax, PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W * 0.8, gz, 280, 36,
           f"gutter floor beside the well ({fmt_mm(PROC_TRAY_GUTTER_OFFSET)} offset below the floor edge)",
           fs=8, color=C_WATER, ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    ax.text(PROC_TRAY_YD_FAR - 40, 24, f"the end panels' floor (dashed), {fmt_mm(PROC_TRAY_LAP_DROP)} higher — wheel track", ha="right", va="bottom",
            fontsize=7.5, color=C_SURF)
    ax.set_xlim(0, PROC_TRAY_YD_FAR + 60); ax.set_ylim(0, 80)
    ax.set_xlabel("Yd (mm):  near rim (L) → far rim (R)"); ax.set_ylabel("Z (mm), exaggerated")
    ax.set_title(f"SECTION A-A (X{fmt_num(XC)}, through the pickup) — surface falls far→near; floor edge dips to the well", fontsize=11)
    ax.grid(True, ls=":", lw=0.4, alpha=0.4)
    _tb(fig, 2, "SECTION A-A — YD SURFACE FALL INTO THE GUTTER + PICKUP WELL", "VERTICAL SCALE EXAGGERATED")
    _save(fig, "tray-slope-sheet2.png")


# ── Sheet 3 — SECTION B-B (X-Z at the near rim) ─────────────────────────────────
def sheet3():
    fig = plt.figure(figsize=(13, 5.6))
    ax = fig.add_axes([0.06, 0.17, 0.90, 0.70])
    XL, XR = PROC_TRAY_X_L, PROC_TRAY_X_R
    xs = _gutter_xs()
    gut = [tray_sheet_z(x, PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W / 2) for x in xs]
    edge = [_edge_z(x) for x in xs]
    ax.fill_between(xs, gut, edge, color="#CFE0F2", alpha=.6)
    ax.fill_between(xs, [g - PROC_TRAY_SHEET_T for g in gut], gut, color=C_STEEL)
    ax.plot(xs, gut, color=C_WATER, lw=2.0)
    ax.plot(xs, edge, color=C_SURF, lw=1.5)
    ax.plot([XL, XR], [tray_floor_z(XL, YG), tray_floor_z(XR, YG)], color=C_SURF, lw=1.0, ls="--")
    ax.add_patch(Rectangle((WELL_XA, PROC_TRAY_SHEET_T), PROC_TRAY_SUMP_W, PROC_TRAY_WELL_DEPTH, facecolor=C_WATER))
    ax.text(XC, -3, f"pickup WELL — {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter, bottom on Z0", ha="center", va="center", fontsize=8, color=C_WATER)
    for wx in (SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R):
        ax.add_patch(Rectangle((wx - PROC_TRAY_BRIDGE_W / 2, tray_floor_z(wx, YG)), PROC_TRAY_BRIDGE_W, PROC_TRAY_SHEET_T,
                               facecolor=C_BRIDGE, edgecolor="#111", lw=0.8, zorder=6))
    leader(ax, SPRAY_WHEEL_X_L + PROC_TRAY_BRIDGE_W / 2, tray_floor_z(SPRAY_WHEEL_X_L, YG) + PROC_TRAY_SHEET_T, 700, 28,
           "gutter wheel bridge", fs=7.5, color="#111", ha="left", va="center", arrow_style="->")
    leader(ax, SPRAY_WHEEL_X_R - PROC_TRAY_BRIDGE_W / 2, tray_floor_z(SPRAY_WHEEL_X_R, YG) + PROC_TRAY_SHEET_T, 4200, 28,
           "gutter wheel bridge", fs=7.5, color="#111", ha="right", va="center", arrow_style="->")
    xe = (XC + XR) / 2
    leader(ax, xe, _edge_z(xe), 3750, 4.5, "floor edge — dips toward the pickup",
           fs=7.5, color=C_SURF, ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    ax.text(XC, tray_floor_z(XC, YG) + 0.8, "end panels' floor at the gutter edge (dashed) — wheel track", ha="center", va="bottom",
            fontsize=7.5, color=C_SURF)
    ax.text((XL + XC) / 2, 4.5, f"gutter floor — falls 1:{GUT_RATIO} → center ({fmt_mm(GUT_FALL)}), {fmt_mm(PROC_TRAY_LAP_DROP)} at the seam", ha="center", va="center",
            fontsize=8, color=C_WATER)
    ax.add_patch(Rectangle((SPRAY_BEAM_TUBE_X_L, PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_BEAM_BOT_RISE),
                 SPRAY_BEAM_TUBE_L, SPRAY_BAR_BEAM_H, facecolor=C_BEAM, edgecolor="#111"))
    ax.text(XC, PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_BEAM_TOP_RISE + 5, "spray beam — LEVEL across X", ha="center", fontsize=8.5, color="#111")
    ax.add_patch(Rectangle((WALKWAY_LEFT_X, L_ARM_Z), WALKWAY_W, GRATE_B - L_ARM_Z, facecolor=C_WK, edgecolor="#204060"))
    ax.text(WALKWAY_LEFT_X + WALKWAY_W / 2, (L_ARM_Z + GRATE_B) / 2, f"L arm\nZ{fmt_num(L_ARM_Z)}–{fmt_num(GRATE_B)}", ha="center", va="center", fontsize=7.5, color="#204060")
    ax.add_patch(Rectangle((WALKWAY_RIGHT_X, R_ARM_Z), WALKWAY_W, GRATE_B - R_ARM_Z, facecolor=C_WK, edgecolor="#204060"))
    ax.text(WALKWAY_RIGHT_X + WALKWAY_W / 2, (R_ARM_Z + GRATE_B) / 2, f"R arm\nZ{fmt_num(R_ARM_Z)}–{fmt_num(GRATE_B)}", ha="center", va="center", fontsize=7.5, color="#204060")
    beam_top = PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_BEAM_TOP_RISE
    leader(ax, 1200, beam_top, 1500, beam_top + 22, f"beam top Z{fmt_num(beam_top)} — clears the arms",
           fs=8, color="#2E8B57", ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    ax.set_xlim(XL - 100, XR + 100); ax.set_ylim(-6, GRATE_B + 8)
    ax.set_xlabel("X (mm):  left end → center pickup → right end"); ax.set_ylabel("Z (mm), exaggerated")
    ax.set_title(f"SECTION B-B — gutter falls 1:{GUT_RATIO} to the pickup well; the level beam clears the walkway arms", fontsize=10.5)
    ax.grid(True, ls=":", lw=0.4, alpha=0.4)
    _tb(fig, 3, "SECTION B-B — GUTTER TO CENTER PICKUP + BEAM CLEARANCE", "VERTICAL SCALE EXAGGERATED")
    _save(fig, "tray-slope-sheet3.png")


# ── Sheet 4 — details: the pickup section + the gutter's inward fall ─────────────
def sheet4():
    fig = plt.figure(figsize=(13, 6.2))
    # left: Yd-Z at the pickup
    ax = fig.add_axes([0.06, 0.16, 0.42, 0.72])
    ax.axhline(0, color="#333", lw=2)
    YN = PROC_TRAY_YD_NEAR
    yds = _pickup_yds(520)
    top = [tray_sheet_z(XC, y) for y in yds]
    ax.fill_between(yds, [t - PROC_TRAY_SHEET_T for t in top], top, color=C_STEEL)
    ax.plot(yds, top, color=C_SURF, lw=2.2)
    lvl = [YN] + yds[2:]
    ax.plot(lvl, [tray_floor_z(XC, y) for y in lvl], color=C_SURF, lw=1.0, ls="--")
    ax.plot([YN, YN], [0, tray_rim_top_z(XC, YN)], color=C_SURF, lw=1.8)
    ax.add_patch(Rectangle((YN, PROC_TRAY_SHEET_T), PROC_TRAY_SUMP_D, PROC_TRAY_WELL_DEPTH, facecolor=C_GUT, edgecolor="#204060", lw=0.8))
    ax.plot([YN, YG], [PROC_TRAY_GUTTER_Z_CENTER] * 2, color=C_WATER, lw=1.0, ls="--")
    draw_dim_v(ax, YN + PROC_TRAY_SUMP_D * 0.35, PROC_TRAY_SHEET_T, PROC_TRAY_GUTTER_Z_CENTER, f"{fmt_mm(PROC_TRAY_WELL_DEPTH)} WELL",
               fs=8, color=C_WATER, right=True)
    draw_dim_v(ax, YG - PROC_TRAY_GUTTER_W * 0.15, PROC_TRAY_GUTTER_Z_CENTER, PROC_TRAY_GUTTER_Z_CENTER + PROC_TRAY_GUTTER_OFFSET,
               f"{fmt_mm(PROC_TRAY_GUTTER_OFFSET)} OFFSET", fs=8, color=C_WATER, right=False)
    draw_dim_v(ax, YN * 0.6, 0, PROC_TRAY_FLOOR_Z_LOW, f"{fmt_mm(PROC_TRAY_SUMP_Z)} FLOOR AT NEAR RIM", fs=8, color="#B00", lw=1.3,
               right=False, font=dict(fontweight="bold"))
    leader(ax, YG + PROC_TRAY_GUTTER_W * 0.1, EDGE_Z_C, 230, 25.5, f"floor edge Z{fmt_num(EDGE_Z_C)} — dips with the gutter",
           fs=8, color=C_SURF, ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    ax.text(510, 23.0, f"end panels' floor, {fmt_mm(PROC_TRAY_LAP_DROP)} higher; the dip blends back over {fmt_mm(PROC_TRAY_DIP_BLEND)}", ha="right", va="bottom", fontsize=7.5, color=C_SURF)
    ax.text(YN + PROC_TRAY_SUMP_D / 2, -1.8, "pickup well — bottom on the container floor (Z0)", ha="left", va="center", fontsize=7.5, color=C_WATER)
    ax.set_xlim(0, 520); ax.set_ylim(-3.5, 28); ax.set_xlabel("Yd (mm): near rim → inboard"); ax.set_ylabel("Z (mm), exag.")
    ax.set_title(f"Pickup section (X{fmt_num(XC)}) — well, gutter offset, floor height", fontsize=9.5); ax.grid(True, ls=":", lw=0.4, alpha=0.4)
    # right: gutter inward fall
    ax2 = fig.add_axes([0.55, 0.16, 0.42, 0.72])
    XL, XR = PROC_TRAY_X_L, PROC_TRAY_X_R
    xs = _gutter_xs()
    gut = [tray_sheet_z(x, PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W / 2) for x in xs]
    edge = [_edge_z(x) for x in xs]
    ax2.axhline(0, color="#333", lw=2)
    ax2.fill_between(xs, gut, edge, color="#CFE0F2", alpha=.6)
    ax2.plot(xs, gut, color=C_WATER, lw=2.2)
    ax2.plot(xs, edge, color=C_SURF, lw=1.8)
    ax2.plot([XL, XR], [tray_floor_z(XL, YG), tray_floor_z(XR, YG)], color=C_SURF, lw=1.0, ls="--")
    ax2.add_patch(Rectangle((WELL_XA, PROC_TRAY_SHEET_T), PROC_TRAY_SUMP_W, PROC_TRAY_WELL_DEPTH, facecolor=C_WATER))
    for a, b in PROC_TRAY_SEAMS_X:
        ax2.add_patch(Rectangle((a, tray_gutter_floor_z(a) - PROC_TRAY_SHEET_T), b - a, _edge_z(a) - tray_gutter_floor_z(a) + PROC_TRAY_SHEET_T,
                                facecolor=C_SEAM, edgecolor="#3A4654", lw=0.6, hatch="////", alpha=0.75, zorder=4))
        ax2.text((a + b) / 2, max(_edge_z(a), _edge_z(b)) + 0.8, f"SEAM LAP: {fmt_mm(PROC_TRAY_LAP_DROP)} step\n(end over middle)", ha="center", va="bottom", fontsize=6.5, color="#3A4654")
    for wx in (SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R):
        ax2.add_patch(Rectangle((wx - PROC_TRAY_BRIDGE_W / 2, tray_floor_z(wx, YG)), PROC_TRAY_BRIDGE_W, PROC_TRAY_SHEET_T,
                                facecolor=C_BRIDGE, edgecolor="#111", lw=0.8, zorder=6))
    leader(ax2, SPRAY_WHEEL_X_L, tray_floor_z(SPRAY_WHEEL_X_L, YG) + PROC_TRAY_SHEET_T, 450, 23.6, "wheel bridge",
           fs=7.5, color="#111", ha="left", va="center", arrow_style="->")
    leader(ax2, SPRAY_WHEEL_X_R, tray_floor_z(SPRAY_WHEEL_X_R, YG) + PROC_TRAY_SHEET_T, 4450, 23.6, "wheel bridge",
           fs=7.5, color="#111", ha="right", va="center", arrow_style="->")
    xe = (XL + PROC_TRAY_SEAMS_X[0][0]) / 2
    leader(ax2, xe, _edge_z(xe), 1300, 26.2, f"floor edge — follows the {fmt_mm(PROC_TRAY_GUTTER_OFFSET)} offset,\ndips toward the pickup",
           fs=7.5, color=C_SURF, ha="left", va="center", arrow_style="->", relpos=(0, 0.5))
    ax2.text(XC + 400, tray_floor_z(XC, YG) + 0.4, f"end panels' floor at the gutter edge Z{fmt_num(tray_floor_z(XC, YG))} (wheel track)",
             ha="center", va="bottom", fontsize=7.5, color=C_SURF)
    ax2.text(3600, 5.0, f"gutter falls 1:{GUT_RATIO} → center ({fmt_mm(GUT_FALL)})", ha="center", va="center",
             fontsize=7.5, color=C_WATER, fontweight="bold")
    ax2.text(XC, -2.2, f"pickup WELL {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter", ha="center", va="center", fontsize=7.5, color=C_WATER)
    x_off = XR - 150
    draw_dim_v(ax2, x_off, tray_gutter_floor_z(x_off), tray_gutter_floor_z(x_off) + PROC_TRAY_GUTTER_OFFSET,
               f"{fmt_mm(PROC_TRAY_GUTTER_OFFSET)} OFFSET", fs=7.5, color=C_WATER, right=False)
    draw_dim_v(ax2, XR + 120, 0, PROC_TRAY_FLOOR_Z_LOW, f"{fmt_mm(PROC_TRAY_SUMP_Z)} FLOOR AT NEAR RIM", fs=7.5, color="#B00", lw=1.3,
               right=True, font=dict(fontweight="bold"))
    ax2.set_xlim(0, XR + 450); ax2.set_ylim(-4, 28); ax2.set_xlabel("X (mm): end → center pickup → end"); ax2.set_ylabel("Z (mm), exag.")
    ax2.set_title(f"Gutter inward fall 1:{GUT_RATIO} — inside the {fmt_mm(PROC_TRAY_SUMP_Z)} floor-height budget", fontsize=9.5)
    ax2.grid(True, ls=":", lw=0.4, alpha=0.4)
    _tb(fig, 4, "DETAILS — PICKUP WELL + GUTTER INWARD FALL", "VERTICAL SCALE EXAGGERATED")
    _save(fig, "tray-slope-sheet4.png")


if __name__ == "__main__":
    sheet1(); sheet2(); sheet3(); sheet4()
