#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_tray_research.py — diagrams for the tray-research.md decision record: the
welded-polypropylene option evaluated against the retained 304 SS tray.

Sheet 1: construction cross-section (Yd-Z), vertical-exaggerated — the welded-PP
         basin on a sloped plywood sub-floor, sump, weld detail + an SS-vs-PP
         seam comparison inset.
Sheet 2: plan — PP 4-sheet butt-weld layout vs the retained 304 SS panels and their lap seams.
"""
import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

from tbs_constants import C_OUT, C_CL, C_DIM, C_STEEL, C_GASKT, C_WOOD, PROC_TRAY_W, PROC_TRAY_D, PROC_TRAY_RIM, PROC_TRAY_PITCH, PROC_TRAY_X_L, PROC_TRAY_DRAIN_X, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, PROC_TRAY_GUTTER_W, DIAGRAMS_DIR, DIAGRAM_DPI
from tbs_constants import PROC_TRAY_FLOOR_Z_LOW, PROC_TRAY_SLOPE, PROC_TRAY_PANEL_N, PROC_TRAY_PANEL_W, PROC_TRAY_SEAM_LAP, PROC_TRAY_SEAMS_X, PROC_TRAY_SEAM_BOLT_YDS, PROC_TRAY_SEAM_BOLT_EDGE
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader

C_PP   = "#7CA88C"   # polypropylene basin (green-grey)
C_PLY  = C_WOOD      # plywood sub-floor
TOTAL_SHEETS = 2
PP_SUMP_DROP = 20                                # evaluated PP option: welded sump well depth below its floor (mm)
FALL = f"1:{round(1 / PROC_TRAY_SLOPE)}"


def _weld(ax, x, y, r=9, color="#C0392B"):
    """Field-weld flag: filled triangle (hot-air / extrusion PP weld)."""
    ax.add_patch(Polygon([(x - r, y), (x + r, y), (x, y + 1.7 * r)],
                         closed=True, fc=color, ec="none", zorder=20))


def sheet1():
    fig = plt.figure(figsize=(11, 8.5))
    ax = fig.add_axes([0.07, 0.30, 0.88, 0.63])

    # ---- vertical-exaggerated Yd-Z section (x = Yd mm, y = Z mm * EXAG) ----
    EXAG = 7.0
    def Z(z): return z * EXAG
    near, far = 0, PROC_TRAY_D                     # Yd 0..2200 (near rim -> far rim)
    z_low, z_hi = PROC_TRAY_FLOOR_Z_LOW, PROC_TRAY_FLOOR_Z_LOW + PROC_TRAY_PITCH   # PP floor top, near (sump) -> far
    ply_t = 18                                     # plywood sub-floor nominal thickness
    pp_t  = 4.8                                    # 3/16" PP
    rim   = PROC_TRAY_RIM

    # container floor (ground) + hatch
    ax.plot([near - 120, far + 120], [Z(0), Z(0)], color=C_OUT, lw=1.6, zorder=4)
    for gx in range(int(near) - 100, int(far) + 140, 90):
        ax.plot([gx, gx - 45], [Z(0), Z(0) - 26], color=C_DIM, lw=0.6, zorder=3)
    ax.text(far + 120, Z(0) - 30, "container floor (Z0)", fontsize=6.5,
            color=C_DIM, ha="right", va="top")

    # sloped plywood sub-floor (wedge: thicker at far to make the fall)
    ply_near_top = z_low - pp_t
    ply_far_top  = z_hi - pp_t
    ax.add_patch(Polygon([(near, Z(0)), (far, Z(0)),
                          (far, Z(ply_far_top)), (near, Z(ply_near_top))],
                         closed=True, fc=C_PLY, ec=C_OUT, lw=1.2, zorder=6))

    # welded-PP basin: floor (follows slope) + near & far rim walls + sump well
    # floor slab
    ax.add_patch(Polygon([(near, Z(z_low - pp_t)), (far, Z(z_hi - pp_t)),
                          (far, Z(z_hi)), (near, Z(z_low))],
                         closed=True, fc=C_PP, ec=C_OUT, lw=1.4, zorder=8))
    # far rim wall (up)
    ax.add_patch(Rectangle((far - pp_t, Z(z_hi)), pp_t, Z(rim),
                           fc=C_PP, ec=C_OUT, lw=1.4, zorder=9))
    # near rim wall (up, past the sump)
    ax.add_patch(Rectangle((near, Z(z_low)), pp_t, Z(rim),
                           fc=C_PP, ec=C_OUT, lw=1.4, zorder=9))
    # sump well: PP drops SUMP_Z below the floor at the near/low corner
    sump_w, sump_drop = PROC_TRAY_SUMP_W, PP_SUMP_DROP
    ax.add_patch(Polygon([(near, Z(z_low - pp_t)), (near, Z(z_low - pp_t - sump_drop)),
                          (near + sump_w, Z(z_low - pp_t - sump_drop)),
                          (near + sump_w, Z(z_low - pp_t))],
                         closed=True, fc=C_PP, ec=C_OUT, lw=1.4, zorder=8.5))
    # foot-valve pickup in the sump
    ax.add_patch(Rectangle((near + 40, Z(z_low - pp_t - sump_drop) + 3), 26, Z(28),
                           fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=11))
    leader(ax, near + 53, Z(z_low - pp_t - sump_drop) + 3 + Z(28), near + 150, Z(z_low) + Z(14),
           "1\" foot-valve pickup -> P-04", fs=6.2, color=C_OUT)

    # weld flags — floor-to-wall corners + one representative floor butt-weld
    _weld(ax, near + pp_t + 2, Z(z_low) + 2)
    _weld(ax, far - pp_t - 2, Z(z_hi) + 2)
    _weld(ax, (near + far) / 2, Z((z_low + z_hi) / 2 - pp_t) + 2)
    leader(ax, (near + far) / 2, Z((z_low + z_hi) / 2 - pp_t) + 20, (near + far) / 2 + 150,
           Z((z_low + z_hi) / 2) + Z(12), "hot-air / extrusion PP welds\n(seamless, watertight)",
           fs=6.2, color="#C0392B")

    # dimensions
    draw_dim_h(ax, near, far, Z(z_hi + rim) + 42, f"tray depth {PROC_TRAY_D:,}mm (Yd)")
    draw_dim_v(ax, far + 90, Z(z_hi), Z(z_hi + rim), f"rim {rim}mm")
    draw_dim_v(ax, near - 170, Z(z_low - pp_t - sump_drop), Z(z_low - pp_t),
               f"sump {sump_drop}mm")
    ax.annotate("", xy=(far - 250, Z(z_hi - pp_t) + 6), xytext=(near + 250, Z(z_low - pp_t) + 6),
                arrowprops=dict(arrowstyle="->", color=C_CL, lw=1.0))
    ax.text(near + 0.42 * (far - near), Z(z_hi + rim) - Z(22), f"{FALL} fall to the near-rim gutter and center pickup",
            fontsize=6.4, color=C_CL, ha="center", va="top", style="italic", zorder=12)

    ax.text(near, Z(z_hi + rim) + 100, "WELDED-PP BASIN on a sloped plywood sub-floor",
            fontsize=9, color=C_OUT, fontweight="bold", va="bottom")
    ax.text(far - 30, Z(ply_far_top) - 14, "sloped exterior-ply sub-floor\n(sets the fall + continuous support)",
            fontsize=6.2, color="#6B4E2E", ha="right", va="top", zorder=12)

    ax.set_xlim(near - 260, far + 260)
    ax.set_ylim(Z(0) - 70, Z(z_hi + rim) + 150)
    ax.set_aspect("equal"); ax.axis("off")

    # ---- comparison inset: SS lap seam vs PP butt weld ----
    axc = fig.add_axes([0.09, 0.10, 0.40, 0.17]); axc.axis("off")
    axc.set_xlim(0, 100); axc.set_ylim(0, 34)
    axc.text(0, 33, "SEAM: retained SS vs evaluated PP", fontsize=7.5,
             color=C_OUT, fontweight="bold", va="top")
    # SS lap (two overlapped panels + bolt + silicone)
    axc.add_patch(Rectangle((4, 14), 44, 4, fc=C_STEEL, ec=C_OUT, lw=1.0))
    axc.add_patch(Rectangle((30, 17.5), 44, 4, fc=C_STEEL, ec=C_OUT, lw=1.0))
    axc.add_patch(Rectangle((33, 13.5), 8, 1.6, fc=C_GASKT, ec="none"))
    axc.plot([37, 37], [12, 23], color=C_OUT, lw=1.2)
    axc.text(4, 10, f"{PROC_TRAY_SEAM_LAP:g}mm lap: silicone + M6 bolt", fontsize=5.6, color=C_DIM, ha="left")
    axc.text(2, 20, "SS", fontsize=6.5, color=C_OUT, fontweight="bold")
    # PP butt weld
    axc.add_patch(Rectangle((4, 3), 42, 4, fc=C_PP, ec=C_OUT, lw=1.0))
    axc.add_patch(Rectangle((48, 3), 42, 4, fc=C_PP, ec=C_OUT, lw=1.0))
    _weld(axc, 47, 7, r=2.4)
    axc.text(47, 0.5, "butt weld: seamless, no hardware", fontsize=5.6, color="#C0392B", ha="center")

    ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING TRAY — WELDED-PP OPTION (EVALUATED, NOT ADOPTED)",
                subtitle="research record — the SS basin was retained (see tray-research.md)", doc_id="TBS-RES-TRAY")
    ax_tb.set_axis_off()
    out = os.path.join(DIAGRAMS_DIR, "tray-research-sheet1.png")
    fig.savefig(out, dpi=DIAGRAM_DPI); plt.close(fig)
    print(f"  {out} saved")


def sheet2():
    fig = plt.figure(figsize=(11, 8.5))

    # ---- proposed PP: seamless 4-sheet butt-weld layout ----
    axp = fig.add_axes([0.07, 0.55, 0.88, 0.38])
    W, D = PROC_TRAY_W, PROC_TRAY_D
    axp.add_patch(Rectangle((0, 0), W, D, fc="#EAF2ED", ec=C_OUT, lw=1.8, zorder=3))
    # 4 sheets: 2 across (X) x 2 deep (Yd) — 48x96in (1219x2438) each, butt-welded
    sx, sy = W / 2, D / 2
    for i in (1,):
        axp.plot([sx, sx], [0, D], color="#C0392B", lw=1.8, zorder=6)   # vertical butt weld
        axp.plot([0, W], [sy, sy], color="#C0392B", lw=1.8, zorder=6)   # horizontal butt weld
    for cx, cy, t in [(sx/2, sy/2, "sheet 1"), (sx*1.5, sy/2, "sheet 2"),
                       (sx/2, sy*1.5, "sheet 3"), (sx*1.5, sy*1.5, "sheet 4")]:
        axp.text(cx, cy, t, fontsize=7, color=C_DIM, ha="center", va="center")
    # near-rim gutter + center pickup well (the same drainage as the built tray)
    sump_x = PROC_TRAY_DRAIN_X - PROC_TRAY_X_L
    axp.add_patch(Rectangle((0, 0), W, PROC_TRAY_GUTTER_W, fc="#D3E4D9", ec=C_OUT, lw=0.8, zorder=5))
    axp.add_patch(Rectangle((sump_x - PROC_TRAY_SUMP_W / 2, 0), PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D,
                            fc=C_PP, ec=C_OUT, lw=1.2, zorder=7))
    leader(axp, sump_x + PROC_TRAY_SUMP_W / 2, PROC_TRAY_SUMP_D / 2, sump_x + 700, 330,
           "center pickup well", fs=6.4, color=C_OUT)
    leader(axp, W * 0.15, PROC_TRAY_GUTTER_W / 2, W * 0.15 + 300, 330,
           "near-rim gutter", fs=6.4, color=C_OUT)
    draw_dim_h(axp, 0, W, D + 90, f"{PROC_TRAY_W:,}mm")
    draw_dim_v(axp, -70, 0, D, f"{PROC_TRAY_D:,}mm")
    axp.text(0, D + 230, "EVALUATED — welded PP: 4 sheets, butt-welded into ONE seamless basin (red = welds)",
             fontsize=8.5, color=C_OUT, fontweight="bold", va="bottom")
    axp.set_xlim(-160, W + 60); axp.set_ylim(-40, D + 210)
    axp.set_aspect("equal"); axp.axis("off")

    # ---- current SS: PROC_TRAY_PANEL_N panels + lap seams ----
    axs = fig.add_axes([0.07, 0.13, 0.88, 0.32])
    axs.add_patch(Rectangle((0, 0), W, D, fc="#EEEFF1", ec=C_OUT, lw=1.8, zorder=3))
    laps = [(a - PROC_TRAY_X_L, b - PROC_TRAY_X_L) for a, b in PROC_TRAY_SEAMS_X]
    for a, b in laps:
        axs.add_patch(Rectangle((a, 0), b - a, D, fc=C_GASKT, ec=C_OUT, lw=1.0, alpha=0.5, zorder=6))
        for by in PROC_TRAY_SEAM_BOLT_YDS:
            axs.plot(b - PROC_TRAY_SEAM_BOLT_EDGE, by, marker="o", ms=3, color=C_OUT, zorder=7)
    edges = [0] + [b for _, b in laps] + [W]
    for k in range(PROC_TRAY_PANEL_N):
        axs.text((edges[k] + edges[k + 1]) / 2, D / 2, f"SS panel {k + 1} ({PROC_TRAY_PANEL_W:,}×{PROC_TRAY_D:,}mm)",
                 fontsize=7, color=C_DIM, ha="center", va="center")
    leader(axs, laps[0][1] + 12, D - 260, laps[0][1] + W * 0.05, D - 420,
           f"{PROC_TRAY_SEAM_LAP:g}mm lap seam:\n{len(PROC_TRAY_SEAM_BOLT_YDS)}× M6 bolts per seam\n+ silicone (leak path)", fs=6.4, color=C_OUT)
    axs.text(0, D + 150, f"RETAINED — 304 SS: {PROC_TRAY_PANEL_N} panels + {PROC_TRAY_PANEL_N - 1} bolted/siliconed lap seams",
             fontsize=8.5, color=C_OUT, fontweight="bold", va="bottom")
    axs.set_xlim(-160, W + 60); axs.set_ylim(-40, D + 240)
    axs.set_aspect("equal"); axs.axis("off")

    ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING TRAY — PP SHEET LAYOUT / SEAM (EVALUATED OPTION)",
                subtitle="research record — welded-PP layout vs the retained SS lap seam", doc_id="TBS-RES-TRAY")
    ax_tb.set_axis_off()
    out = os.path.join(DIAGRAMS_DIR, "tray-research-sheet2.png")
    fig.savefig(out, dpi=DIAGRAM_DPI); plt.close(fig)
    print(f"  {out} saved")


if __name__ == "__main__":
    sheet1()
    sheet2()
