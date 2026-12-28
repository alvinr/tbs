# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Floor-anchor map + sub-plate (strongback) standard.

The container floor cross-members are NOT standardized (ISO 1496-1 only caps
them ≤1000mm apart; CIMC ~300mm, but pitch + stations vary by maker), so the
floor-secured feet/legs cannot be bolted straight to a member — a member can't
be guaranteed under each fixed bolt position.

Sheet 1 — the problem: a NOMINAL cross-member grid in plan with every floor-
anchored foot (IBC frame ×4, left-walkway floor-legs ×5, pivot post ×1) overlaid
to scale, showing the current bolt positions fall in the gaps.

Sheet 2 — the standard: a self-tapped SUB-PLATE (strongback) spanning several
members, with the feet/legs bolting UP into tapped bosses on the plate. Plate
dimensions + TEK count are container-dependent (finalized on the acquired box).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

import tbs_constants as k
import generate_ibc_frame_drawing as ibc
from tbs_title_block import title_block
from tbs_drawing import leader, hatch_rect, draw_notes, draw_dim_h, fmt_dia, fmt_mm

FONT = k.FONT
C_OUT, C_DIM, C_CL, C_STEEL = k.C_OUT, k.C_DIM, k.C_CL, k.C_STEEL
C_IBC, C_WK, C_PIV = "#1F6FB2", "#C8541E", "#2E8B4A"   # system colors
C_MEMBER = "#9AA7B0"
C_PLATE = "#7C8B99"
C_PLY = "#D9C39A"
C_BOLT = "#3A3A42"     # bolt/TEK heads + shanks (house convention)

PITCH = float(k.CONTAINER_MEMBER_PITCH)   # ~12 in NOMINAL (representative — varies by maker)
BAND = 50.0             # screwable top-flange band width shown (~45mm CIMC)
MEMBERS = [round(i * PITCH) for i in range(int(k.C_LEN / PITCH) + 1)]

rhs = ibc.FRAME_RHS
FP, FD, PCD = k.IBC_FOOT_PLATE, k.IBC_FOOT_PLATE_D, k.IBC_FOOT_BOLT_PCD
IBC_FRONT_X = k.IBC_COL_X - 20            # front upright pair's −X face (= the 3D FRONT_X)


def ibc_feet():
    """Each foot runs from its upright's tote-side face inboard; the 2 bolts sit IBC_FOOT_BOLT_EDGE in from its corridor-side edge."""
    out = []
    for fx, dx in ((ibc.FX_FRONT, k.IBC_FRONT_FOOT_DX), (ibc.FX_BACK, 0)):
        cx = IBC_FRONT_X + fx + rhs / 2 + dx
        for yd, sy in ((ibc.POST_NEAR_YD, +1), (ibc.POST_FAR_YD + rhs, -1)):
            cy = yd + sy * FD / 2
            by = yd + sy * (FD - k.IBC_FOOT_BOLT_EDGE)
            out.append((cx, cy, FP, FD, [(cx - PCD / 2, by), (cx + PCD / 2, by)]))
    return out


def ibc_subplate():
    """Corridor-only: between the uprights' outer faces; front foot −X edge → back foot +X edge + 30."""
    fx = [f[0] for f in ibc_feet()]
    x0, x1 = min(fx) - FP / 2, max(fx) + FP / 2 + 30
    return x0, ibc.POST_NEAR_YD, x1 - x0, ibc.POST_FAR_YD + rhs - ibc.POST_NEAR_YD


def wk_feet():
    fx0, fl, fw = k.LEFT_WK_CANT_FOOT_X0, k.LEFT_WK_CANT_FOOT[0], k.LEFT_WK_CANT_FOOT[1]
    out = []
    for yd in k.LEFT_WK_CANT_LEG_YDS:
        cx, cy = fx0 + fl / 2, yd
        holes = [(fx0 + dx, yd + sy) for dx in k.LEFT_WK_CANT_FOOT_BOLT_DX
                 for sy in (-k.LEFT_WK_CANT_FOOT_BOLT_DY, k.LEFT_WK_CANT_FOOT_BOLT_DY)]
        out.append((cx, cy, fl, fw, holes))
    return out


def pivot_feet():
    cx, cy = k.PIVOT_X, k.PIVOT_YD
    holes = [(cx + dx, cy + dy) for dx in (-k.PIVOT_PLATE_BOLT_DX, k.PIVOT_PLATE_BOLT_DX)
             for dy in (-k.PIVOT_PLATE_BOLT_DY, k.PIVOT_PLATE_BOLT_DY)]
    return [(cx, cy, k.PIVOT_PLATE_W, k.PIVOT_PLATE_D, holes, True)]


ALL = [ibc_feet(), wk_feet(), pivot_feet()]


def draw_grid(ax, x0, x1):
    for i, mx in enumerate(MEMBERS):
        if mx < x0 - BAND or mx > x1 + BAND:
            continue
        end = (i == 0 or mx >= MEMBERS[-1] - 1)
        ax.add_patch(Rectangle((mx - BAND/2, 0), BAND, k.C_WID, facecolor=C_MEMBER,
                               edgecolor="none", alpha=0.55 if end else 0.33, zorder=1))
        ax.plot([mx, mx], [0, k.C_WID], color=C_MEMBER, lw=0.6, ls=(0, (2, 3)), zorder=1)


C_M12 = "#33363C"                                            # a bolt that ends in the plate


def draw_foot(ax, f, holes_on=True, hole_r=9):
    cx, cy, w, h, holes = f[0], f[1], f[2], f[3], f[4]
    rnd = len(f) > 5 and f[5]
    col = C_PIV if rnd else (C_IBC if cx > 3000 else C_WK)
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor=col, alpha=0.22,
                           edgecolor=col, lw=1.4, zorder=4))
    if not holes_on:
        return
    for hx, hy in holes:
        ax.add_patch(Circle((hx, hy), hole_r, facecolor=C_M12,
                            edgecolor="white", lw=0.6, zorder=6))


def plot_region(ax, x0, x1, title, holes_on=True, hole_r=9, plate=None):
    ax.set_xlim(x0, x1); ax.set_ylim(-120, k.C_WID + 120)
    ax.set_aspect("equal"); ax.axis("off")
    draw_grid(ax, x0, x1)
    ax.add_patch(Rectangle((max(x0, 0), 0), min(x1, k.C_LEN)-max(x0, 0), k.C_WID,
                           fill=False, edgecolor=C_OUT, lw=1.6, zorder=2))
    if plate:                                                 # (px0, py0, pw, ph, col)
        px0, py0, pw, ph, col = plate
        ax.add_patch(Rectangle((px0, py0), pw, ph, facecolor=C_PLATE, alpha=0.30,
                               edgecolor=col, lw=1.8, ls=(0, (6, 3)), zorder=3))
    for grp in ALL:
        for f in grp:
            if x0 - 200 <= f[0] <= x1 + 200:
                draw_foot(ax, f, holes_on=holes_on, hole_r=hole_r)
    if title:
        ax.text((x0+x1)/2, k.C_WID + 150, title, ha="center", va="bottom",
                fontsize=8, fontweight="bold", color=C_OUT, **FONT)


# ──────────────────────────────────────────────────────────────────────────────
def _draw_plates(ax):
    """Overlay the two sub-plate FOOTPRINTS (dashed) on a plan axes."""
    px, py, pw, ph = ibc_subplate()
    ax.add_patch(Rectangle((px, py), pw, ph,
                           facecolor=C_PLATE, alpha=0.30, edgecolor=C_IBC, lw=1.8, ls=(0, (6, 3)), zorder=3))
    # left plate: cargo-door sill (X0) → tray edge, under the 5 walkway legs + the pivot post
    ax.add_patch(Rectangle((0, k.LEFT_SUBPLATE_YD0), k.PROC_TRAY_X_L, k.LEFT_SUBPLATE_YD1 - k.LEFT_SUBPLATE_YD0,
                           facecolor=C_PLATE, alpha=0.30, edgecolor=C_WK, lw=1.8, ls=(0, (6, 3)), zorder=3))


    x, w = k.FLOOR_PLATE_MEMBER_X, k.CONTAINER_MEMBER_W
    ax.add_patch(Rectangle((x - w / 2, 0), w, k.C_WID, facecolor="#C9A227", alpha=0.5, lw=0, zorder=2))      # the cross-member assumed under it
    for yd in k.LEFT_SUBPLATE_SCREW_YDS:
        ax.add_patch(Circle((x, yd), 8, facecolor="#1A7D32", edgecolor="white", lw=0.4, zorder=6))


def _legend(fig, y):
    leg = fig.add_axes([0.04, y, 0.92, 0.03]); leg.axis("off")
    leg.add_patch(Rectangle((0.005, 0.1), 0.02, 0.6, facecolor=C_MEMBER, alpha=0.5, transform=leg.transAxes))
    leg.add_patch(Rectangle((0.145, 0.1), 0.012, 0.6, facecolor="#C9A227", alpha=0.5, transform=leg.transAxes))
    leg.text(0.16, 0.4, "assumed, walkway plate", fontsize=7, va="center", transform=leg.transAxes, **FONT)
    leg.text(0.03, 0.4, "nominal cross-member band", fontsize=7, va="center", transform=leg.transAxes, **FONT)
    leg.add_patch(Circle((0.255, 0.42), 0.007, facecolor="#1A7D32", transform=leg.transAxes))
    leg.text(0.267, 0.4, "plate screw, ON a member", fontsize=7, va="center", transform=leg.transAxes, **FONT)
    leg.add_patch(Circle((0.40, 0.42), 0.007, facecolor=C_M12, transform=leg.transAxes))
    leg.text(0.412, 0.4, "M12 bolt, held by the plate", fontsize=7, va="center", transform=leg.transAxes, **FONT)
    leg.add_patch(Rectangle((0.595, 0.33), 0.018, 0.2, facecolor=C_PLATE, alpha=0.4, edgecolor=C_OUT, ls=(0, (4, 2)), transform=leg.transAxes))
    leg.text(0.617, 0.4, "sub-plate footprint", fontsize=7, va="center", transform=leg.transAxes, **FONT)
    for i, (c, t) in enumerate([(C_IBC, "IBC feet"), (C_WK, "walkway legs"), (C_PIV, "pivot")]):
        leg.add_patch(Rectangle((0.76 + i*0.08, 0.33), 0.013, 0.2, facecolor=c, alpha=0.3, edgecolor=c, transform=leg.transAxes))
        leg.text(0.775 + i*0.08, 0.4, t, fontsize=6.3, va="center", transform=leg.transAxes, **FONT)


# ──────────────────────────────────────────────────────────────────────────────
def sheet(fig):
    fig.suptitle("FLOOR-ANCHOR SUB-PLATE (STRONGBACK) STANDARD — cross-member map + sub-plate footprints + anchor stack",
                 fontsize=12, fontweight="bold", y=0.988, **FONT)

    # ── TOP: full-length plan + both sub-plate footprints (dashed) ─────────────
    ax_plan = fig.add_axes([0.04, 0.72, 0.92, 0.155])
    plot_region(ax_plan, -160, k.C_LEN + 160, "", holes_on=False)
    _draw_plates(ax_plan)
    ax_plan.text(k.C_LEN*0.52, k.C_WID/2, "(no floor anchors in the central ~4.3 m)",
                 ha="center", va="center", fontsize=8.5, color="#888", style="italic", **FONT)
    ax_plan.text(0, k.C_WID + 190, "DOOR-END SILL", fontsize=6.5, color=C_DIM, ha="left", **FONT)
    ax_plan.text(k.C_LEN, k.C_WID + 190, "SEALED-END SILL", fontsize=6.5, color=C_DIM, ha="right", **FONT)
    ax_plan.text(k.C_LEN*0.5, -320,
                 "PLAN (looking down) — the two sub-plate footprints (dashed) over a REPRESENTATIVE "
                 f"~{fmt_mm(PITCH)} cross-member grid; stations vary by maker, verify on the box",
                 ha="center", fontsize=7, color=C_DIM, **FONT)

    # ── MID: two cluster zooms, each with its plate footprint ──────────────────
    ax_near = fig.add_axes([0.04, 0.49, 0.44, 0.185])
    plot_region(ax_near, -120, 560, "DOOR-END CLUSTER — walkway plate (sill → tray edge) under 5 legs + pivot")
    _draw_plates(ax_near)
    ax_seal = fig.add_axes([0.52, 0.49, 0.44, 0.185])
    plot_region(ax_seal, 4480, 5300, "SEALED-END CLUSTER — IBC: ONE plate under 4 feet")
    _draw_plates(ax_seal)

    _legend(fig, 0.45)

    # ── BOTTOM-LEFT: anchor-stack section (thickness exaggerated) ──────────────
    ax = fig.add_axes([0.03, 0.075, 0.55, 0.34]); ax.axis("off")
    ax.set_xlim(0, 390); ax.set_ylim(-40, 150); ax.set_aspect("auto")

    base_y, mx = 40, 150
    # steel cross-member (C-section stub, in section) under the plywood
    hatch_rect(ax, mx-45, base_y, 90, 4, color=C_STEEL)                                                  # top flange (~45mm)
    ax.add_patch(Rectangle((mx-45, base_y), 90, 4, fill=False, edgecolor=C_OUT, lw=1.2))
    ax.add_patch(Rectangle((mx-45, base_y-50), 6, 50, facecolor=C_STEEL, edgecolor=C_OUT, lw=1.0))        # web down
    # plywood deck + sub-plate on top
    PLY, PT = k.CONTAINER_FLOOR_PLY_T, k.FLOOR_PLATE_T
    ax.add_patch(Rectangle((10, base_y+4), 290, PLY, facecolor=C_PLY, edgecolor=C_OUT, lw=1.0, zorder=2))
    plate_y = base_y + 4 + PLY
    hatch_rect(ax, 10, plate_y, 290, PT, color=C_PLATE)
    ax.add_patch(Rectangle((10, plate_y), 290, PT, fill=False, edgecolor=C_OUT, lw=1.4, zorder=3))

    # layer callouts — leaders to a right-hand column, each tip on its layer's edge
    LX = 330
    leader(ax, mx+25, base_y+2, LX * 0.5, base_y-50, f"STEEL CROSS-MEMBER\n~{fmt_mm(k.CONTAINER_MEMBER_T)} C-section, ~{fmt_mm(k.CONTAINER_MEMBER_W)} flange",
           fs=6, color=C_DIM, font=FONT)
    leader(ax, 300, base_y+18, LX, base_y+26, f"{fmt_mm(PLY)} PLY", fs=6, color="#6B5A33", font=FONT)
    leader(ax, 300, plate_y+4, LX, plate_y+18, f"SUB-PLATE ~{fmt_mm(PT)} STEEL", fs=6.5, color=C_OUT, font=FONT)

    # ── FA1 winged TEK — drawn as a screw WITH its diameter (house convention) ──
    tek_x, dia = mx, 6.3                                    # #14 ~Ø6.3mm, drawn to scale
    head_z, tip_z = plate_y + 8, base_y - 8
    body_bot = tip_z + 9
    ax.add_patch(Rectangle((tek_x-11, head_z), 22, 5, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=8))             # hex-washer head
    ax.add_patch(Rectangle((tek_x-dia/2, body_bot), dia, head_z-body_bot, fc="#6E6E78", ec=C_OUT, lw=1.0, zorder=6))  # shank (shows diameter)
    for tz in range(int(body_bot)+2, int(head_z)-1, 4):                                                  # thread ticks
        ax.plot([tek_x-dia/2, tek_x+dia/2], [tz, tz-2.2], color=C_OUT, lw=0.5, zorder=7)
    for s in (-1, 1):                                                                                     # reaming wings (snap off at the steel)
        ax.plot([tek_x+s*dia/2, tek_x+s*(dia/2+8)], [base_y+16, base_y+22], color=C_BOLT, lw=1.2, zorder=6)
    ax.add_patch(Polygon([(tek_x-dia/2, body_bot), (tek_x+dia/2, body_bot), (tek_x, tip_z)], closed=True, fc="#6E6E78", ec=C_OUT, lw=1.0, zorder=6))  # drill point
    draw_dim_h(ax, tek_x-dia/2, tek_x+dia/2, head_z+13, f"{fmt_dia(dia)}", fs=5.5, above=True, font=FONT)  # the SCREW DIAMETER
    leader(ax, tek_x-dia/2-1, base_y+10, tek_x-108, base_y-24,
           "FA1 / WF4a  winged #14×3½in TEK (90822A536)\n(self-taps the member; wings ream the ply)",
           fs=6, color=C_BOLT, font=FONT, ha="center")

    # ── FA2 / WF4b foot → the sub-plate's own TAPPED hole; the M12×30 runs on into a relief drilled in the ply ──
    foot_x, FT, BL = 248, k.IBC_FOOT_PLATE_T, k.FLOOR_BOLT_L
    RD, RH = k.FLOOR_RELIEF_D, k.FLOOR_RELIEF_DEPTH
    foot_top = plate_y + PT + FT
    ax.add_patch(Rectangle((foot_x-40, plate_y+PT), 80, FT, facecolor=C_STEEL, edgecolor=C_OUT, lw=1.2, zorder=4))  # foot
    leader(ax, foot_x+40, plate_y+PT+FT/2, LX, plate_y+40, "FOOT", fs=6, color=C_DIM, font=FONT)
    ax.add_patch(Rectangle((foot_x-RD/2, plate_y-RH), RD, RH, facecolor="white", edgecolor=C_OUT, lw=0.9, zorder=4))  # relief in the ply
    ax.add_patch(Rectangle((foot_x-k.IBC_FOOT_BOLT_D/2, foot_top-BL), k.IBC_FOOT_BOLT_D, BL, fc="#6E6E78", ec=C_OUT, lw=1.0, zorder=5))  # M12×30 shank
    ax.add_patch(Rectangle((foot_x-8, foot_top), 16, 4, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=6))                # hex head
    leader(ax, foot_x-k.IBC_FOOT_BOLT_D/2, plate_y+PT/2, foot_x+10, base_y-28,
           f"FA2 / WF4b  M12×{BL} into the plate's TAPPED hole\n(drive from above, no underside access)",
           fs=6, color=C_OUT, font=FONT, ha="center")
    leader(ax, foot_x+RD/2, plate_y-RH/2, LX-12, base_y-6,
           f"{fmt_dia(RD)} × {fmt_mm(RH)} RELIEF drilled\nin the ply under each\ntapped hole BEFORE the\nplate is laid",
           fs=6, color=C_OUT, font=FONT, ha="left")

    # ── Pivot floor plate → the sub-plate's CLEARANCE hole → an M12 weld nut welded under it, in a ply counterbore ──
    pv_x, MPT = 62, k.PIVOT_PLATE_T
    CBD, CBH, NAF, NH = k.PIVOT_CBORE_D, k.PIVOT_CBORE_DEPTH, k.PIVOT_WELD_NUT_AF, k.PIVOT_WELD_NUT_H
    ax.add_patch(Rectangle((pv_x-CBD/2, plate_y-CBH), CBD, CBH, facecolor="white", edgecolor=C_OUT, lw=0.9, zorder=4))     # counterbore
    ax.add_patch(Rectangle((pv_x-NAF/2, plate_y-NH), NAF, NH, facecolor="#9AA0A8", edgecolor=C_OUT, lw=1.0, zorder=5))      # weld nut
    ax.add_patch(Rectangle((pv_x-25, plate_y+PT), 75, MPT, facecolor=C_STEEL, edgecolor=C_OUT, lw=1.2, zorder=4))          # mount plate
    pv_top = plate_y + PT + MPT
    pv_tip = pv_top + k.M12_SPLIT_T - k.PIVOT_FLOOR_BOLT_L
    ax.add_patch(Rectangle((pv_x-k.PIVOT_PLATE_BOLT_D/2, pv_tip), k.PIVOT_PLATE_BOLT_D, pv_top-pv_tip, fc="#6E6E78", ec=C_OUT, lw=1.0, zorder=6))
    ax.add_patch(Rectangle((pv_x-8, pv_top), 16, 4, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=6))                                # hex head
    leader(ax, pv_x-25, pv_top-MPT/2, 12, pv_top+22,
           f"PIVOT PLATE  M12×{k.PIVOT_FLOOR_BOLT_L} through the plate's\nCLEARANCE hole into an M12 hex weld nut (93337A700)\nwelded under it, in a {fmt_dia(CBD)} × {fmt_mm(CBH)}\nCOUNTERBORE in the ply",
           fs=6, color=C_OUT, font=FONT, ha="left")

    ax.text(155, 140, "SECTION — anchor stack (thickness exaggerated for clarity)",
            ha="center", fontsize=7.5, fontweight="bold", color=C_OUT, **FONT)

    # ── BOTTOM-RIGHT: container-dependent notes (standard note block) ──────────
    axn = fig.add_axes([0.61, 0.065, 0.36, 0.36]); axn.axis("off")
    axn.set_xlim(0, 1); axn.set_ylim(0, 1)
    draw_notes(axn, [
        "PLATE DIMENSIONS ARE CONTAINER-DEPENDENT",
        "Container floor cross-members are NOT standardized:",
        "  - ISO 1496-1 only caps them ≤1,000mm apart",
        "  - CIMC: C-section SPA-H Corten ~4-4.5mm,",
        f"    ~{fmt_mm(k.CONTAINER_MEMBER_W)} flange, ~{fmt_mm(k.CONTAINER_MEMBER_H)} high, but PITCH +",
        "    STATIONS vary by maker (forklift pockets",
        "    interrupt them).",
        "",
        "ON THE ACQUIRED CONTAINER, finalize:",
        "  1. plate length/width (span 3+ members; a",
        "     ≥1,000mm plate always crosses ≥1 member)",
        "  2. TEK clearance-hole positions (drill to the",
        "     surveyed member flanges)",
        "  3. TEK count (2-3 per member crossed)",
        "",
        "The feet/legs + tapped-boss pattern do NOT",
        "change — only the plate adapts to the box.",
    ], 0.04, 0.985, 0.052, fs=6.8, title_fs=7.5, title_color="#9A3B10", font=FONT, width=0.93)

    tb = fig.add_axes([0.0, 0.0, 1.0, 1.0]); tb.axis("off")
    title_block(tb, "SHEET 1 OF 1",
                drawing_title="FLOOR-ANCHOR SUB-PLATE STANDARD",
                subtitle="CROSS-MEMBER MAP + SUB-PLATE FOOTPRINTS + ANCHOR STACK",
                scale_note="NTS", doc_id="TBS-240 · Floor Anchoring")


def main():
    fig = plt.figure(figsize=(16, 15))
    sheet(fig)
    out = os.path.join(k.DIAGRAMS_DIR, "floor-anchor-map.png")
    fig.savefig(out, dpi=k.DIAGRAM_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
