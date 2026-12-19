#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""IBC Support Frame — PLATE FABRICATION SCHEDULE.

Every plate/bracket in the IBC + corridor metal, drawn 1:1 (verify against the 100 mm
scale bar) with its outline dimensions, hole diameters, and hole-center positions from a
datum edge — a shop can cut/drill each from this sheet.

Sheet 1 — structural plates: IBC foot, wall-hanger backing, wall hanger (inside plate + welded L-cleat).
Sheet 2 — bar-end cleat (fabricated 8mm-plate L) + welded angle brackets: rear-panel tab, side-panel L-bracket.
Sheet 3 — wall-end L-cleat (BC-W), floor-anchor sub-plate, ribbon cross-beam, L-cleat nut backing plate.

Hole POSITIONS are the diagram-of-record here (per CLAUDE.md: exact coordinates a reader would
verify by measuring belong in the diagram). Every size and quantity comes from ibc_frame_cutlist — the
same expressions the 3D builders use (generate_corridor_water_panel.py frame / tote_restraint /
support_boards / ribbon_supports), policed by ibc_frame_cutlist.check_against_model() — NOT the
FP_CORNER_SEAT_* constants, which describe the film-plane corner seat (150 wide / 4-bolt).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle

from tbs_constants import STEEL_ANGLE_LEG, STEEL_ANGLE_T, SP2_CLEAR_D, SP2_SCREW_HEAD_D
from tbs_constants import (M12_D, M12_HEAD_AF, M12_HEAD_H, M12_WASHER_OD, M12_WASHER_T, M12_NYLOC_SS_AF, M12_NYLOC_SS_H,
                           IBC_BC_BOLT_L)
from tbs_constants import (IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, IBC_FOOT_BOLT_EDGE, IBC_FOOT_BOLT_D, IBC_FOOT_BOLT_PCD,
                           IBC_FOOT_BOLT_N, IBC_FRAME_RHS, IBC_FRONT_BAR_D, IBC_FRONT_BAR_W,
                           IBC_FRONT_FOOT_DX, DIAGRAM_DPI, FONT, BG, DIAGRAMS_DIR,
                           C_OUT, C_CL, C_DIM, C_STEEL)
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, draw_notes, leader, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock
import ibc_frame_cutlist as cl

TOTAL_SHEETS = 3
_G = cl.geometry()
_QTY = {m.item: m.qty for m in cl.members()}

# ── Palette (matches generate_ibc_frame_drawing.py) ───────────────────────────
C_FRAME = "#606068"
C_HOLE  = "#FFFFFF"

# ── Plate specs (mm) — diagram-of-record; sources cited inline ────────────────
FOOT_W, FOOT_T, FOOT_PCD, FOOT_BOLT_D, FOOT_N = (IBC_FOOT_PLATE, IBC_FOOT_PLATE_T,
                                                 IBC_FOOT_BOLT_PCD, IBC_FOOT_BOLT_D, IBC_FOOT_BOLT_N)
HOLE_CLR = cl.HOLE_CLR  # Ø14 clearance hole for an M12 bolt (all M12 through-holes)

# Wall-hanger EXTERIOR backing plate (2× M12, ≥50 mm clear of the seat/bar).
BACK_W, BACK_H, BACK_T = cl.WH_PLATE_W, _G["wh_plate_h"], cl.EXT_PLATE_T
BACK_EDGE              = cl.WH_EDGE                    # hole center inset from each end
BACK_BOLT_PITCH        = BACK_H - 2 * BACK_EDGE              # vertical center-to-center (bolt_hi − bolt_lo)

# Wall hanger = a 4mm INSIDE plate (60 wide — the Plate 2 backing stock) + the bar's 8mm L-cleat welded to it
# (W5). The L matches the corridor-end cleat section (Plate 4) but runs HANGER_L_LEN along the bar; the bar drops
# into its corner and ONE horizontal BC-W M12×65 runs through the upstand + the bar's 50mm web, HANGER_L_BOLT
# from the plate; the L starts at the plate's face (3D: generate_corridor_water_panel.tote_restraint).
POCK_W, POCK_H, POCK_T = cl.WH_PLATE_W, _G["wh_plate_h"], cl.HANGER_T
HANGER_L_LEN  = cl.CLEAT_LEN_W   # L-cleat length along the bar (Yd), from the inside plate
HANGER_L_BOLT = cl.CLEAT_BOLT_W  # BC-W hole centre from the plate end of the L
POCK_BP_HOLE_EDGE = cl.WH_EDGE   # WH holes on the inside plate, from each end (align with the Plate 2 backing)

# Bar-end cleat — an L-ANGLE, corridor end. Matches the 3D model (generate_corridor_water_panel.py
# tote_restraint: lt=8 plate, llen=90 legs, vertical leg on the bar FRONT −X, IBC_FRONT_BAR_W+8 tall).
# The 50×20 bar DROPS INTO the L corner; a SINGLE horizontal M12×65 (BC-C) runs through the vertical leg +
# the bar's TALL 50mm web (so the Ø14 hole gets ~18mm edge, not the 3mm a 20mm-wide face gave). W3 welds
# the L to the upright. (Redesigned to an L + single horizontal bolt — 2026-08-18.)
CLEAT_LEG   = cl.CLEAT_LEN_C           # leg length ALONG the bar (Yd)
CLEAT_T     = cl.CLEAT_T               # angle thickness
CLEAT_UP    = _G["cleat_legs"][1]      # vertical-leg height (covers the 50mm bar front) = 58
CLEAT_W     = IBC_FRONT_BAR_D          # horizontal-leg reach under the bar (= bar depth) = 20
CLEAT_BOLT_Z = IBC_FRONT_BAR_W / 2     # single horizontal bolt at the bar mid-height (25 → ~18mm edge in the 50mm web)

# Rear-panel bracket / TAB (angle leg welded to the post, RP2/W7; RP1: 1× #10 × 3/4in wood screw through the tab into
# the rear panel).
TAB_LEG, TAB_T, TAB_H = STEEL_ANGLE_LEG, STEEL_ANGLE_T, cl.REAR_BRK_H   # 1×1×3/16 angle (bracket-angle-stock)
TAB_HOLE_D            = 5.5       # Ø5.5 clearance for a #10 wood screw
TAB_HOLE_TOP          = 25        # hole center down from the tab top

# Side-panel L-bracket (1×1×3/16 angle, bracket-angle-stock; SP1: 1× ¼-20 flat-head into a captive tee-nut).
PRUN_LEG, PRUN_T, PRUN_LEN = STEEL_ANGLE_LEG, STEEL_ANGLE_T, cl.SIDE_BRK_H
PRUN_HOLE_D                = 7    # Ø7 clearance for ¼-20
SP2_HOLE_END = PRUN_LEN / 4                  # SP2 screw holes (screw leg): quarter points along the length …
SP2_HOLE_Y   = (PRUN_T + PRUN_LEG) / 2        # … on the leg flat's CL, measured from the heel


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════════
def _panel(ax, x0, y0, w, h, title, sub):
    """A titled sub-box for one plate."""
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=C_OUT, lw=1.6, zorder=3))
    ax.text(x0 + 10, y0 + h - 16, title, fontsize=8.5, fontweight="bold", **FONT, zorder=6)
    ax.text(x0 + 10, y0 + h - 33, sub, fontsize=6, color=C_DIM, **FONT, zorder=6)


def _hole(ax, cx, cy, d, *, cl=14):
    """A drilled hole (circle) with short center marks."""
    r = d / 2
    ax.add_patch(Circle((cx, cy), r, fc=C_HOLE, ec=C_OUT, lw=1.3, zorder=8))
    ax.plot([cx - cl, cx + cl], [cy, cy], color=C_CL, lw=0.5, zorder=7)
    ax.plot([cx, cx], [cy - cl, cy + cl], color=C_CL, lw=0.5, zorder=7)


C_BOLT, C_SHANK = "#3A3A42", "#D8D8DC"
SS_WASHER = (M12_WASHER_OD, M12_WASHER_T)


def fastener(ax, x, y, L, grip, *, k=1.0, sgn=1, head=(M12_HEAD_AF, M12_HEAD_H), w_head=(SS_WASHER,),
             w_nut=(SS_WASHER,), nut=(M12_NYLOC_SS_AF, M12_NYLOC_SS_H), d=M12_D, zo=9):
    """An M12 bolt in SECTION along ±x (sgn) at k× scale: the hex head bearing at x, its washer(s), `grip` mm of clamped
    material (drawn by the caller), the nut-side washer(s) and the nut; the shank runs L from under the head (bolts are
    not sectioned, so it is drawn over the washers). Sizes are (across-flats, thickness). Returns the shank-end x."""
    def seg(a, b, h, z, **kw):
        a, b = x + sgn * a * k, x + sgn * b * k
        ax.add_patch(Rectangle((min(a, b), y - h * k / 2), abs(b - a), h * k, ec=C_OUT, zorder=z, **kw))
    s = 0.0
    for od, t in w_head:
        seg(s, s + t, od, zo, fc=C_STEEL, lw=0.6)
        s += t
    s += grip
    for od, t in w_nut:
        seg(s, s + t, od, zo, fc=C_STEEL, lw=0.6)
        s += t
    seg(0, L, d, zo + 0.5, fc=C_SHANK, lw=0.6)
    seg(-head[1], 0, head[0], zo + 1, fc=C_BOLT, lw=0.8)
    seg(s, s + nut[1], nut[0], zo + 1, fc=C_BOLT, lw=0.8)
    return x + sgn * L * k


def _specbox(ax, x, y, lines):
    for i, ln in enumerate(lines):
        ax.text(x, y - i * 15, ln, fontsize=6.2, **FONT, zorder=6)


def _scale_bar(ax, x, y):
    """A 100 mm scale bar (1:1 — the drawing IS full size in data units)."""
    ax.plot([x, x + 100], [y, y], color=C_OUT, lw=2, zorder=6)
    for xx in (x, x + 50, x + 100):
        ax.plot([xx, xx], [y - 4, y + 4], color=C_OUT, lw=1.2, zorder=6)
    ax.text(x + 50, y - 16, "0        50       100 mm", fontsize=5.6, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(x + 50, y + 8, "SCALE 1:1", fontsize=6, ha="center", fontweight="bold", **FONT, zorder=6)


# ═══════════════════════════════════════════════════════════════════════════════
# Sheet 1 — structural plates (foot / backing / pocket)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():
    fig, ax = plt.subplots(figsize=(16.5, 7.2))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-20, 1360); ax.set_ylim(-120, 430); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 405, "PLATE FABRICATION SCHEDULE — STRUCTURAL PLATES", fontsize=12,
            fontweight="bold", ha="center", **FONT)

    # ── PLATE 1 — IBC FLOOR FOOT (upright at the tote-side edge, 2× Ø14 in the corridor-side tab) ──
    FD = IBC_FOOT_PLATE_D
    _panel(ax, 20, 40, 420, 340, "PLATE 1 — IBC FLOOR FOOT", f"A36 · {FOOT_T} mm · ×{_QTY['Foot plate']} (2 back + 2 front-offset)")
    cx, cy = 175, 205
    fdx = IBC_FRONT_FOOT_DX
    y0, y1 = cy - FD/2, cy + FD/2
    ax.add_patch(Rectangle((cx - FOOT_W/2, y0), FOOT_W, FD, fc=C_STEEL, ec=C_OUT, lw=1.6, zorder=4))
    # upright footprint flush with the TOTE-SIDE edge (top); BACK ×2 centered in X, FRONT ×2 DX toward the tray
    ax.add_patch(Rectangle((cx - IBC_FRAME_RHS/2, y1 - IBC_FRAME_RHS), IBC_FRAME_RHS, IBC_FRAME_RHS,
                           fc="none", ec=C_CL, lw=0.9, ls=(0, (5, 3)), zorder=5))
    ax.text(cx + IBC_FRAME_RHS/2 + 4, y1 - IBC_FRAME_RHS/2, "BACK ×2\nupright", fontsize=4.3, ha="left", va="center", color=C_CL, **FONT, zorder=6)
    ax.add_patch(Rectangle((cx - fdx - IBC_FRAME_RHS/2, y1 - IBC_FRAME_RHS), IBC_FRAME_RHS, IBC_FRAME_RHS,
                           fc="none", ec="#B03030", lw=1.0, ls=(0, (2, 2)), zorder=6))
    ax.text(cx - FOOT_W/2 - 6, y1 - IBC_FRAME_RHS/2, "FRONT ×2", fontsize=4.3, ha="right", va="center", color="#B03030", **FONT, zorder=7)
    draw_dim_h(ax, cx - fdx, cx, y1 + 10, fmt_mm(fdx), fs=5, font=FONT)
    hy = y0 + IBC_FOOT_BOLT_EDGE
    for sx in (-1, 1):
        _hole(ax, cx + sx*FOOT_PCD/2, hy, HOLE_CLR)
    ax.text(cx, y1 + 64, "TOTE SIDE (upright outer face)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(cx, y0 - 58, "CORRIDOR-SIDE TAB\nplan, FAR column (near = mirror)", fontsize=5, va="top", ha="center", color=C_DIM, **FONT, zorder=6)
    draw_dim_h(ax, cx - FOOT_W/2, cx + FOOT_W/2, y1 + 34, fmt_mm(FOOT_W), fs=6, font=FONT)
    draw_dim_v(ax, cx + FOOT_W/2 + 22, y0, y1, fmt_mm(FD), fs=6, font=FONT)
    draw_dim_h(ax, cx - FOOT_PCD/2, cx + FOOT_PCD/2, y0 - 20, fmt_mm(FOOT_PCD), fs=6, font=FONT, above=False)
    draw_dim_v(ax, cx - FOOT_W/2 - 22, y0, hy, fmt_mm(IBC_FOOT_BOLT_EDGE), fs=6, font=FONT)
    _specbox(ax, 300, 308, [f"{FOOT_N}× {fmt_dia(HOLE_CLR)} (M{FOOT_BOLT_D})",
                            f"{fmt_mm(FOOT_PCD)} apart, {fmt_mm(IBC_FOOT_BOLT_EDGE)}",
                            "from the corridor edge",
                            "upright flush with the",
                            "tote-side edge",
                            "BACK ×2: upright @ X CL",
                            f"FRONT ×2: {fmt_mm(fdx)} to tray"])

    # ── PLATE 2 — WALL-HANGER BACKING (2× Ø14) ──
    _panel(ax, 460, 40, 420, 340, "PLATE 2 — WALL-HANGER BACKING", f"A36 · {BACK_T} mm · ×{_QTY['Exterior wall backing plate']} (exterior)")
    bx, by = 590, 130
    ax.add_patch(Rectangle((bx, by), BACK_W, BACK_H, fc=C_STEEL, ec=C_OUT, lw=1.6, zorder=4))
    hx = bx + BACK_W/2
    for hy in (by + BACK_EDGE, by + BACK_H - BACK_EDGE):
        _hole(ax, hx, hy, HOLE_CLR)
    draw_dim_h(ax, bx, bx + BACK_W, by - 20, fmt_mm(BACK_W), fs=6, font=FONT, above=False)   # plate width, below
    draw_dim_h(ax, bx, hx, by - 44, fmt_mm(BACK_W / 2), fs=5.5, font=FONT, above=False)    # hole-center CL from the left edge (centered)
    draw_dim_v(ax, bx + BACK_W + 22, by, by + BACK_H, fmt_mm(BACK_H), fs=6, font=FONT)
    draw_dim_v(ax, bx - 22, by + BACK_EDGE, by + BACK_H - BACK_EDGE, fmt_mm(BACK_BOLT_PITCH), fs=6, font=FONT)   # 18mm end-inset is in the spec box (sub-30mm — not dimensioned, P7)
    _specbox(ax, 720, 300, [f"2× {fmt_dia(HOLE_CLR)} (M12) —", "vertical CL,", f"{fmt_mm(BACK_BOLT_PITCH)} apart,", f"{fmt_mm(BACK_EDGE)} from each end",
                            "WH wall through-bolts", "(hex heads OUTSIDE)"])

    # ── PLATE 3 — WALL HANGER (4mm inside plate face + the welded L-cleat's drilled upstand face) ──
    _panel(ax, 900, 40, 440, 340, "PLATE 3 — WALL HANGER", f"A36 · {POCK_T}mm inside plate + {CLEAT_T}mm L-cleat (W5, PLATE 7) · ×{_QTY['Wall-hanger inside plate']}")
    # (1) INSIDE-PLATE face (60×205) — 2× WH holes on the vertical CL, SAME stock as Plate 2
    bpx, bpy = 950, 110
    ax.add_patch(Rectangle((bpx, bpy), POCK_W, POCK_H, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    hbx = bpx + POCK_W/2
    for hy in (bpy + POCK_BP_HOLE_EDGE, bpy + POCK_H - POCK_BP_HOLE_EDGE):
        _hole(ax, hbx, hy, HOLE_CLR)
    draw_dim_v(ax, bpx + POCK_W + 16, bpy, bpy + POCK_H, fmt_mm(POCK_H), fs=5.5, font=FONT, right=True)
    draw_dim_h(ax, bpx, bpx + POCK_W, bpy - 16, fmt_mm(POCK_W), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, bpx - 16, bpy + POCK_BP_HOLE_EDGE, bpy + POCK_H - POCK_BP_HOLE_EDGE, fmt_mm(BACK_BOLT_PITCH), fs=5.5, font=FONT)
    ax.text(bpx + POCK_W/2, bpy + POCK_H + 12, "INSIDE-PLATE FACE", fontsize=6.5, ha="center", fontweight="bold", **FONT, zorder=6)
    ax.text(bpx + POCK_W/2, bpy - 36, f"2× {fmt_dia(HOLE_CLR)} (WH) —\nsame stock as Plate 2", fontsize=5, ha="center", va="top", color=C_DIM, **FONT, zorder=6)
    # (2) L-CLEAT upstand face (HANGER_L_LEN × CLEAT_UP) — the welded end on the LEFT, 1 BC-W hole at the bar mid-height
    spx, spy = 1160, 158
    ax.add_patch(Rectangle((spx, spy), HANGER_L_LEN, CLEAT_UP, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    hsx, hsy = spx + HANGER_L_BOLT, spy + CLEAT_T + CLEAT_BOLT_Z
    _hole(ax, hsx, hsy, HOLE_CLR, cl=10)
    ax.text(spx + HANGER_L_LEN/2, spy + CLEAT_UP + 14, "L-CLEAT UPSTAND FACE", fontsize=6.5, ha="center", fontweight="bold", **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 40, f"1× {fmt_dia(HOLE_CLR)} (BC-W) — HORIZONTAL M12×{IBC_BC_BOLT_L}", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 52, "L-cleat cut + drilled per PLATE 7 (Sheet 3)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 70, "L plate end fillet-welded\nto the inside plate (W5)", fontsize=5, ha="center", va="top", color=C_CL, **FONT, zorder=6)

    _scale_bar(ax, 60, -70)
    draw_notes(ax, [
        "NOTES:",
        f"1. All holes {fmt_dia(HOLE_CLR)} = M12 clearance (Plates 1–3). Deburr both faces. A36 mild-steel plate.",
        f"2. Datums: hole centers ±1 mm, foot bolt pitch ±0.5 mm (§3.7). Backing (2) + inside plate (3) share the {fmt_mm(BACK_W)} stock; their WH holes align through the wall.",
    ], 470, 0, spacing=16, fs=6.2, font=FONT, width=860, wrap=140)

    title_block(ax, f"PLATE SHEET 1 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="PLATE FABRICATION SCHEDULE — STRUCTURAL PLATES",
                scale_note="1:1 — verify vs the 100 mm scale bar; dims in mm", height=0.065)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-plate-schedule-sheet1.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-plate-schedule-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Sheet 2 — welded angle brackets (cleat / tab / pipe-run L)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():
    fig, ax = plt.subplots(figsize=(16.5, 7.2))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-20, 1360); ax.set_ylim(-120, 430); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 405, "PLATE FABRICATION SCHEDULE — ANGLE BRACKETS", fontsize=12,
            fontweight="bold", ha="center", **FONT)

    # ── PLATE 4 — BAR-END L-CLEAT (angle; the bar DROPS INTO the corner, 1× horizontal M12 through the tall web) ──
    _panel(ax, 20, 40, 420, 340, "PLATE 4 — BAR-END L-CLEAT", f"A36 {CLEAT_T}mm L-angle · {CLEAT_LEG} long · bar drops in · 1× M12 horizontal · ×{_QTY['Bar-end L-cleat — corridor (BC-C)']}")
    barW, barH = CLEAT_W, IBC_FRONT_BAR_W                                                              # bar 20 (X) × 50 (Z)
    # END SECTION (looking along the bar): the L corner + the 50×20 bar dropped in + the horizontal bolt
    cx, cy = 120, 120
    ax.add_patch(Rectangle((cx, cy), CLEAT_T, CLEAT_UP, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=6))        # vertical leg (bar FRONT − welded to the upright, W3)
    ax.add_patch(Rectangle((cx, cy), CLEAT_T + barW, CLEAT_T, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=6))  # horizontal leg (bar sits on)
    ax.add_patch(Rectangle((cx + CLEAT_T, cy + CLEAT_T), barW, barH, fc=C_FRAME, ec=C_OUT, lw=1.0, alpha=0.35, zorder=5))  # bar, dropped in (ghost)
    leader(ax, cx + CLEAT_T + barW / 2, cy + CLEAT_T + barH / 8, cx + CLEAT_T + barW + CLEAT_T + 8, cy,
           f"bar {IBC_FRONT_BAR_W}×{IBC_FRONT_BAR_D} drops in", fs=4.6, font=FONT, ha="left", color=C_DIM)
    ax.add_patch(Rectangle((cx + CLEAT_T + barW, cy + CLEAT_T), CLEAT_T, barH, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))  # BACKING PLATE on the bar's far web (nut spreader)
    ax.text(cx + CLEAT_T + barW + CLEAT_T + 4, cy + CLEAT_T + barH - 4, "backing plate", fontsize=4.2, ha="left", va="center", color=C_DIM, **FONT, zorder=7)
    bz_ = cy + CLEAT_T + CLEAT_BOLT_Z                                                                  # bolt at the bar mid-height
    fastener(ax, cx - M12_WASHER_T, bz_, IBC_BC_BOLT_L, CLEAT_T + barW + CLEAT_T)                      # M12×65 18-8: washer each end + 18-8 nyloc on the backing plate
    draw_dim_v(ax, cx - 24, cy, cy + CLEAT_UP, fmt_mm(CLEAT_UP), fs=5.5, font=FONT)                  # vertical-leg height
    draw_dim_h(ax, cx, cx + CLEAT_T + barW, cy - 16, fmt_mm(CLEAT_T + barW), fs=5.5, font=FONT, above=True)   # horizontal-leg reach
    ax.text(cx - 6, cy + CLEAT_UP + 26, "END SECTION — bar drops into the L;\nvertical leg welds to the upright (W3)", fontsize=4.8, ha="left", color=C_DIM, **FONT, zorder=7)
    leader(ax, cx - M12_WASHER_T - M12_HEAD_H, bz_ + M12_HEAD_AF / 2, cx - 36, cy + CLEAT_UP + 22,
           f"1× M12×{IBC_BC_BOLT_L} 18-8\n(BC-C): 18-8\nwasher each end\n+ 18-8 nyloc", fs=4.6, font=FONT, ha="right", va="top", color=C_DIM)
    # FACE view of the vertical (drilled) leg — 90 long × 58 tall, 1 hole at the bar mid-height
    fx, fy = 290, 120
    ax.add_patch(Rectangle((fx, fy), CLEAT_LEG, CLEAT_UP, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    hxc, hyc = fx + cl.CLEAT_BOLT_C, fy + CLEAT_T + CLEAT_BOLT_Z                                        # hole CLEAT_BOLT_C from the upright end, bar mid-height
    _hole(ax, hxc, hyc, HOLE_CLR, cl=10)
    draw_dim_h(ax, fx, hxc, fy + CLEAT_T, fmt_mm(cl.CLEAT_BOLT_C), fs=5.5, font=FONT, lbl_bg=True)       # hole from the upright (welded) end
    ax.text(fx + 3, fy + CLEAT_UP - 3, "upright\nend", fontsize=4.2, ha="left", va="top", color=C_DIM, **FONT, zorder=6)
    draw_dim_h(ax, fx, fx + CLEAT_LEG, fy + CLEAT_UP + 16, fmt_mm(CLEAT_LEG), fs=6, font=FONT)
    draw_dim_v(ax, fx + CLEAT_LEG + 18, fy, fy + CLEAT_UP, fmt_mm(CLEAT_UP), fs=6, font=FONT)
    draw_dim_v(ax, fx - 16, fy + CLEAT_T, hyc, fmt_mm(CLEAT_BOLT_Z), fs=5.5, font=FONT)             # hole up from the bar seat (→ 18mm edge in the 50 web)
    ax.text(fx + CLEAT_LEG/2, fy - 16, "vertical (drilled) leg — face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    # PLAN VIEW (top-down) — the L's vertical leg ALSO welds to the corridor upright. FAR column shown (−Yd along +x,
    # X depth along +y → seen from above); the near-column cleat is its mirror
    px0, pyb = 130, 58
    ax.add_patch(Rectangle((px0 + CLEAT_LEG, pyb - 5), 24, barW + CLEAT_T + 10, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.0, zorder=4))  # upright (corridor end)
    ax.text(px0 + CLEAT_LEG + 12, pyb + barW/2, "upright", fontsize=4.2, ha="center", va="center", color=C_DIM, rotation=90, **FONT, zorder=7)
    ax.add_patch(Rectangle((px0, pyb + CLEAT_T), CLEAT_LEG, barW, fc=C_FRAME, ec=C_OUT, alpha=0.35, lw=1.0, zorder=5))   # bar on the horizontal leg (90 Yd × 20 X)
    ax.add_patch(Rectangle((px0, pyb), CLEAT_LEG, CLEAT_T, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))                      # vertical leg (front strip — the L side)
    ax.add_patch(Rectangle((px0 + CLEAT_LEG - cl.CLEAT_BOLT_C - cl.SPREADER[0] / 2, pyb + CLEAT_T + barW), cl.SPREADER[0], CLEAT_T,
                           fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=6))                                                  # BACKING PLATE on the bar's far web (nut side), centered on the bolt
    ax.text(px0 - 2, pyb + CLEAT_T, "L side", fontsize=4.0, ha="right", va="center", color=C_DIM, **FONT, zorder=7)
    ax.text(px0 - 2, pyb + CLEAT_T + barW + CLEAT_T, "backing plate", fontsize=4.0, ha="right", va="center", color=C_DIM, **FONT, zorder=7)
    bxp = px0 + CLEAT_LEG - cl.CLEAT_BOLT_C                                                         # bolt CLEAT_BOLT_C from the upright end
    ax.add_patch(Rectangle((bxp - 4, pyb - 6), 8, CLEAT_T + barW + CLEAT_T + 12, fc="#D8D8DC", ec=C_OUT, lw=0.7, zorder=8))  # horizontal bolt (along X → vertical here): leg → bar → backing plate
    ax.add_patch(Rectangle((bxp - 7, pyb - 6), 14, 5, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=9))                          # head (L side)
    ax.add_patch(Rectangle((bxp - 7, pyb + CLEAT_T + barW + CLEAT_T + 1, ), 14, 5, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=9))  # nut (backing-plate side)
    ax.text(px0 + CLEAT_LEG + 32, pyb + barW / 2, "PLAN (top-down), FAR column\n(near column = mirror) — L on the\nbar front + backing plate behind;\n1 horizontal bolt; L also welds\nto the upright (W3)", fontsize=4.0, ha="left", va="center", color=C_DIM, **FONT, zorder=7)
    _specbox(ax, 40, 306, [f"1× {fmt_dia(HOLE_CLR)} (M12×{IBC_BC_BOLT_L}) — BC-C, HORIZONTAL through",
                           f"the leg + the bar's {IBC_FRONT_BAR_W}mm web (~{fmt_mm(CLEAT_BOLT_Z - HOLE_CLR / 2)} edge)",
                           "end section (L) · drilled leg face (R) · plan (below)"])

    # ── PLATE 5 — REAR-PANEL TAB (1×1×3/16 angle, 1× Ø5.5/#10) ──
    _panel(ax, 460, 40, 420, 340, "PLATE 5 — REAR-PANEL TAB", f"1×1×3/16 angle · L{TAB_H} · ×{_QTY['Rear-panel bracket (RP)']}")
    tx, ty = 560, 130
    ax.add_patch(Polygon([(tx, ty), (tx + TAB_LEG, ty), (tx + TAB_LEG, ty + TAB_LEG), (tx + TAB_LEG - TAB_T, ty + TAB_LEG),
                          (tx + TAB_LEG - TAB_T, ty + TAB_T), (tx, ty + TAB_T)], closed=True, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=5))  # L-section end — one piece of angle
    ax.text(tx - 4, ty - 14, "weld leg — fillet to post (W7)", fontsize=5, **FONT, zorder=6)
    draw_dim_v(ax, tx + TAB_LEG + TAB_T + 24, ty, ty + TAB_LEG, fmt_in(TAB_LEG), fs=5.5, font=FONT)          # vertical TAB (leg) outside length (label clear of the TAB; thickness is in the subtitle)
    draw_dim_h(ax, tx, tx + TAB_LEG, ty + 18, fmt_in(TAB_LEG), fs=5.5, font=FONT)                        # horizontal weld-leg outside length (in the L opening)
    # face of the TAB (with its Ø9 hole) — to the right
    fx2, fy2 = 720, 130
    ax.add_patch(Rectangle((fx2, fy2), TAB_LEG, TAB_H, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    _hole(ax, fx2 + TAB_LEG/2, fy2 + TAB_H - TAB_HOLE_TOP, TAB_HOLE_D, cl=10)
    draw_dim_v(ax, fx2 + TAB_LEG + 20, fy2, fy2 + TAB_H, fmt_mm(TAB_H), fs=6, font=FONT)
    draw_dim_h(ax, fx2, fx2 + TAB_LEG, fy2 + TAB_H + 18, fmt_stock(TAB_LEG), fs=6, font=FONT)
    draw_dim_v(ax, fx2 - 20, fy2 + TAB_H - TAB_HOLE_TOP, fy2 + TAB_H, fmt_mm(TAB_HOLE_TOP), fs=5.5, font=FONT)
    ax.text(fx2 + TAB_LEG/2, fy2 - 16, "TAB face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    _specbox(ax, 560, 320, [f"1× {fmt_dia(TAB_HOLE_D)} (#10) — RP1 screw into the rear panel;",
                            f"{fmt_mm(TAB_HOLE_TOP)} from the tab top,", "centered on the leg; 1×1×3/16 angle stock"])

    # ── PLATE 6 — SIDE-PANEL L-BRACKET (1×1×3/16 angle, 1× Ø7/¼-20) ──
    _panel(ax, 900, 40, 440, 340, "PLATE 6 — SIDE-PANEL L-BRACKET", f"1×1×3/16 angle · L{PRUN_LEN} · ×{_QTY['Side-panel L-bracket (SP)']}")
    lx, ly = 1000, 150
    ax.add_patch(Polygon([(lx, ly), (lx + PRUN_LEG, ly), (lx + PRUN_LEG, ly + PRUN_T), (lx + PRUN_T, ly + PRUN_T),
                          (lx + PRUN_T, ly + PRUN_LEG), (lx, ly + PRUN_LEG)], closed=True, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=5))  # one piece of angle
    ax.text(lx - 6, ly + PRUN_LEG + 45, "screw leg: 2× 1/4in flat-head\nthread-cutting (SP2, drilled in place)", fontsize=5, **FONT, zorder=6)
    draw_dim_v(ax, lx - 13, ly, ly + PRUN_LEG, fmt_in(PRUN_LEG), fs=5.5, font=FONT)                 # vertical weld-leg outside length
    draw_dim_h(ax, lx, lx + PRUN_LEG, ly - 13, fmt_in(PRUN_LEG), fs=5.5, font=FONT, above=False)    # horizontal landing-leg outside length
    fx3, fy3 = 1070, 150
    ax.add_patch(Rectangle((fx3, fy3), PRUN_LEN, PRUN_LEG, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    _hole(ax, fx3 + PRUN_LEN/2, fy3 + PRUN_LEG/2, PRUN_HOLE_D, cl=8)
    draw_dim_h(ax, fx3, fx3 + PRUN_LEN, fy3 + PRUN_LEG + 18, fmt_mm(PRUN_LEN), fs=6, font=FONT)
    draw_dim_h(ax, fx3, fx3 + PRUN_LEN/2, fy3 - 16, fmt_mm(PRUN_LEN / 2), fs=5.5, font=FONT, above=False)
    ax.text(fx3 + PRUN_LEN/2, fy3 - 45, "landing (drilled) leg — face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    fx4, fy4 = 1180, 150                                                                             # SCREW-leg face: the 2 SP2 holes
    ax.add_patch(Rectangle((fx4, fy4), PRUN_LEN, PRUN_LEG, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=4))
    for hx_ in (fx4 + SP2_HOLE_END, fx4 + PRUN_LEN - SP2_HOLE_END):
        ax.add_patch(Circle((hx_, fy4 + SP2_HOLE_Y), SP2_SCREW_HEAD_D / 2, fc="none", ec=C_OUT, lw=0.8, ls=(0, (2, 1.5)), zorder=8))   # 82° csk Ø
        _hole(ax, hx_, fy4 + SP2_HOLE_Y, SP2_CLEAR_D, cl=8)
    draw_dim_h(ax, fx4, fx4 + PRUN_LEN, fy4 + PRUN_LEG + 18, fmt_mm(PRUN_LEN), fs=6, font=FONT)
    leader(ax, fx4 + PRUN_LEN - SP2_HOLE_END, fy4 + SP2_HOLE_Y - SP2_SCREW_HEAD_D / 2, lx, fy4 - 55,
           f"2× {fmt_dia(SP2_CLEAR_D)} (F) + 82° csk to {fmt_dia(SP2_SCREW_HEAD_D)} (SP2),\n{fmt_mm(SP2_HOLE_END)} from each end, {fmt_mm(SP2_HOLE_Y)} from the heel;\n#1 pilot on through the post wall — drilled in place",
           fs=4.6, font=FONT, ha="left", va="top")
    ax.text(fx4 + PRUN_LEN / 2, fy4 + PRUN_LEG + 36, "screw leg — face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    _specbox(ax, 1000, 320, [f"1× {fmt_dia(PRUN_HOLE_D)} + 82° csk (¼-20 flat-head) — SP1 board fixing,",
                             "mid-length, centered on the leg; 1×1×3/16 angle stock"])

    _scale_bar(ax, 60, -70)
    draw_notes(ax, [
        "NOTES:",
        f"1. Holes: Plate 4 {fmt_dia(HOLE_CLR)} (M12×{IBC_BC_BOLT_L}), Plate 5 {fmt_dia(TAB_HOLE_D)} (#10 screw), Plate 6 {fmt_dia(PRUN_HOLE_D)} + 82° csk (¼-20 flat-head, SP1) and 2× {fmt_dia(SP2_CLEAR_D)} + 82° csk to {fmt_dia(SP2_SCREW_HEAD_D)} (SP2). Cut square, deburr all edges. A36.",
        "2. Each plate shown twice: L-section end + drilled-leg face. Attach: Plate 4 upstand welds to the upright (W3); Plate 5 leg welds to the back upright (RP2/W7); Plate 6 screws to the post (SP2: 2× McMaster 92485A705 1/4in flat-head thread-cutting, holes drilled in place) — no weld.",
    ], 470, 0, spacing=16, fs=6.2, font=FONT, width=860)

    title_block(ax, f"PLATE SHEET 2 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="PLATE FABRICATION SCHEDULE — ANGLE BRACKETS",
                scale_note="1:1 — verify vs the 100 mm scale bar; dims in mm", height=0.065)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-plate-schedule-sheet2.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-plate-schedule-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Sheet 3 — wall-end L-cleat / floor sub-plate / ribbon cross-beam / nut backing plate (monochrome)
# ═══════════════════════════════════════════════════════════════════════════════
_WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
_MONO = dict(fc="white", ec=C_OUT, lw=1.5, zorder=4)


def _mono_hole(ax, cx, cy, d, *, cl=10):
    ax.add_patch(Circle((cx, cy), d / 2, fc="white", ec=C_OUT, lw=1.2, zorder=8))
    ax.plot([cx - cl, cx + cl], [cy, cy], color=C_OUT, lw=0.4, zorder=7)
    ax.plot([cx, cx], [cy - cl, cy + cl], color=C_OUT, lw=0.4, zorder=7)


def sheet3():
    fig, ax = plt.subplots(figsize=(16.5, 11.6))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-20, 1360); ax.set_ylim(-170, 800); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 778, "PLATE FABRICATION SCHEDULE — WALL L-CLEAT, SUB-PLATE, RIBBON BEAM, NUT PLATE", fontsize=12,
            fontweight="bold", ha="center", **FONT)
    lh, lv = _G["cleat_legs"]                                  # L legs: horizontal (incl. upstand) × upstand height
    hole_z = CLEAT_T + IBC_FRONT_BAR_W / 2                     # BC-W hole up from the L underside (bar mid-height)

    # ── PLATE 7 — WALL-END L-CLEAT (BC-W) ──
    _panel(ax, 20, 420, 420, 340, "PLATE 7 — WALL-END L-CLEAT (BC-W)",
           f"A36 {CLEAT_T}mm plate L · {cl.CLEAT_LEN_W} long · ×{_QTY['Bar-end L-cleat — wall (BC-W)']}")
    ex, ey = 70, 520                                           # END SECTION (looking along the bar)
    ax.add_patch(Polygon([(ex, ey), (ex + lh, ey), (ex + lh, ey + CLEAT_T), (ex + CLEAT_T, ey + CLEAT_T),
                          (ex + CLEAT_T, ey + lv), (ex, ey + lv)], closed=True, **_MONO))
    draw_dim_h(ax, ex, ex + lh, ey - 18, fmt_mm(lh), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, ex - 18, ey, ey + lv, fmt_mm(lv), fs=5.5, font=FONT)
    leader(ax, ex + lh * 0.75, ey + CLEAT_T, ex + lh + 22, ey + 34, f"{CLEAT_T}mm THK", fs=5, font=FONT)
    ax.text(ex + lh / 2, ey + lv + 16, "END SECTION", fontsize=5.6, ha="center", **FONT, zorder=6)
    fx, fy = 200, 520                                          # UPSTAND FACE (drilled) — wall end on the LEFT
    ax.add_patch(Rectangle((fx, fy), cl.CLEAT_LEN_W, lv, **_MONO))
    hx, hy = fx + cl.CLEAT_BOLT_W, fy + hole_z
    _mono_hole(ax, hx, hy, HOLE_CLR)
    draw_dim_h(ax, fx, fx + cl.CLEAT_LEN_W, fy + lv + 16, fmt_mm(cl.CLEAT_LEN_W), fs=5.5, font=FONT)
    draw_dim_h(ax, fx, hx, fy - 18, fmt_mm(cl.CLEAT_BOLT_W), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, fx + cl.CLEAT_LEN_W + 18, fy, hy, fmt_mm(hole_z), fs=5.5, font=FONT, right=True)
    ax.text(fx + cl.CLEAT_LEN_W / 2, fy - 50, "UPSTAND FACE (plate end left)", fontsize=5.2, ha="center", **FONT, zorder=6)
    _specbox(ax, 40, 690, [f"1× {fmt_dia(HOLE_CLR)} (M12×{IBC_BC_BOLT_L}, BC-W) — horizontal, through the",
                           f"upstand + the bar's {IBC_FRONT_BAR_W}mm web; the L starts at the",
                           f"{cl.HANGER_T}mm inside plate's face, fillet-welded to it (W5, PLATE 3)"])

    # ── PLATE 9 — RIBBON CROSS-BEAM ──
    rw, rt = cl.RIBBON_BAR
    rL = _G["ribbon_L"]
    _panel(ax, 460, 420, 440, 340, "PLATE 9 — RIBBON CROSS-BEAM",
           f"A36 {rw}×{rt} flat bar · {fmt_num(rL)} long · ×{_QTY['Ribbon cross-beam']}")
    bx, by = 560, 580
    ax.add_patch(Rectangle((bx, by), rL, rw, **_MONO))          # face (plan)
    draw_dim_h(ax, bx, bx + rL, by + rw + 16, fmt_mm(rL), fs=5.8, font=FONT)
    draw_dim_v(ax, bx - 18, by, by + rw, fmt_mm(rw), fs=5.5, font=FONT)
    ax.text(bx + rL / 2, by - 14, "FACE (plan)", fontsize=5.2, ha="center", **FONT, zorder=6)
    ax.add_patch(Rectangle((bx, by - 70), rL, rt, **_MONO))     # edge
    leader(ax, bx + rL, by - 70 + rt / 2, bx + rL + 24, by - 58, f"{rt}mm THK", fs=5, font=FONT)
    ax.text(bx + rL / 2, by - 88, "EDGE", fontsize=5.2, ha="center", **FONT, zorder=6)
    _specbox(ax, 480, 690, ["plain bar — no holes; square-cut both ends",
                            "butts between the right-walkway long beams' inner",
                            "faces; the ribbon lines rest on it; welded W6 both ends"])

    # ── PLATE 10 — L-CLEAT NUT BACKING PLATE ──
    sw, sh = cl.SPREADER
    _panel(ax, 920, 420, 420, 340, "PLATE 10 — L-CLEAT NUT BACKING PLATE",
           f"A36 {CLEAT_T}mm plate · {sw}×{sh} · ×{_QTY['L-cleat nut backing plate']}")
    nx, ny = 1080, 540
    ax.add_patch(Rectangle((nx, ny), sw, sh, **_MONO))
    nhy = IBC_FRONT_BAR_W / 2 - cl.SPREADER_Z0                  # hole up from the plate bottom = bar mid-height
    _mono_hole(ax, nx + sw / 2, ny + nhy, HOLE_CLR)
    draw_dim_h(ax, nx, nx + sw, ny + sh + 16, fmt_mm(sw), fs=5.8, font=FONT)
    draw_dim_v(ax, nx + sw + 18, ny, ny + sh, fmt_mm(sh), fs=5.8, font=FONT, right=True)
    draw_dim_h(ax, nx, nx + sw / 2, ny - 18, fmt_mm(sw / 2), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, nx - 18, ny, ny + nhy, fmt_mm(nhy), fs=5.5, font=FONT)
    _specbox(ax, 940, 690, [f"1× {fmt_dia(HOLE_CLR)} — the BC-C / BC-W M12 nut bears on it,",
                            "on the bar's FAR web (spreads the nut load off",
                            "the 3mm RHS wall); loose, not welded"])

    # ── PLATE 8 — FLOOR-ANCHOR SUB-PLATE (plan, near edge at the bottom) ──
    spL, spW, spT = _G["sub_plate"]
    _panel(ax, 20, -60, 880, 460, "PLATE 8 — FLOOR-ANCHOR SUB-PLATE (STRONGBACK)",
           f"A36 · {spT} mm · {fmt_num(spL)}×{fmt_num(spW)} · ×{_QTY['Floor-anchor sub-plate']}")
    px, py = 190, 100
    ax.add_patch(Rectangle((px, py), spL, spW, **_MONO))
    holes = _G["foot_bolts"]
    for hx_, hy_ in holes:
        _mono_hole(ax, px + hx_, py + hy_, HOLE_CLR, cl=12)
    xs = sorted({h[0] for h in holes})
    ys = sorted({h[1] for h in holes})
    draw_dim_h(ax, px, px + xs[0], py - 20, fmt_mm(xs[0]), fs=5.5, font=FONT, above=False)
    draw_dim_h(ax, px, px + xs[1], py - 45, fmt_mm(xs[1]), fs=5.5, font=FONT, above=False)
    draw_dim_h(ax, px, px + xs[2], py - 70, fmt_mm(xs[2]), fs=5.5, font=FONT, above=False)
    draw_dim_h(ax, px, px + xs[3], py - 95, fmt_mm(xs[3]), fs=5.5, font=FONT, above=False)
    draw_dim_h(ax, px, px + spL, py - 122, fmt_mm(spL), fs=6, font=FONT, above=False)
    for xx in xs:
        ax.plot([px + xx, px + xx], [py + ys[0], py - 95], **_WIT)
    draw_dim_v(ax, px - 22, py, py + ys[0], fmt_mm(ys[0]), fs=5.5, font=FONT)
    draw_dim_v(ax, px - 50, py, py + ys[1], fmt_mm(ys[1]), fs=5.5, font=FONT)
    draw_dim_v(ax, px + spL + 24, py, py + spW, fmt_mm(spW), fs=6, font=FONT, right=True)
    for yy in ys:
        ax.plot([px + xs[0], px - 50], [py + yy, py + yy], **_WIT)
    leader(ax, px + xs[1] + 5, py + ys[1] + 5, px + xs[1] + 70, py + ys[1] + 40,
           f"{len(holes)}× M12×1.75 TAPPED (FA2) —\n2 per foot, {fmt_mm(IBC_FOOT_BOLT_PCD)} pitch", fs=5.4, font=FONT)
    ax.text(px + 6, py + spW / 2, "FRONT\n(tray end)", fontsize=5, va="center", color=C_DIM, **FONT, zorder=6)
    ax.text(px + spL - 6, py + spW / 2, "BACK\n(sealed end)", fontsize=5, va="center", ha="right", color=C_DIM, **FONT, zorder=6)
    ax.text(px + spL / 2, py + spW + 12, "FAR-COLUMN EDGE", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(px + spL / 2, py + 10, "NEAR-COLUMN EDGE (datum)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)

    _scale_bar(ax, 1080, 20)
    draw_notes(ax, [
        "NOTES:",
        f"1. All holes {fmt_dia(HOLE_CLR)} = M12 clearance (Plates 7, 10); Plate 8 holes are TAPPED M12×1.75 for the foot bolts (FA2). Deburr; break sharp edges. A36.",
        "2. Plate 8: hole positions from the FRONT edge and the NEAR-COLUMN edge, ±0.5mm on each foot's 2-hole pitch (§3.7). The FA1 TEK clearance holes are drilled on site to the surveyed cross-members — not located here (§3.6).",
        "3. Plate 7 is the Plate 4 L section, cut shorter; its hole is located from the plate (welded) end.",
        "4. Plate 9 ends weld to the long beams (W6); no holes.",
    ], 930, 380, spacing=17, fs=6.2, font=FONT, width=400, wrap=62)

    title_block(ax, f"PLATE SHEET 3 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="PLATE FABRICATION SCHEDULE — WALL L-CLEAT, SUB-PLATE, RIBBON BEAM, NUT PLATE",
                scale_note="1:1 — verify vs the 100 mm scale bar; dims in mm", height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-plate-schedule-sheet3.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-plate-schedule-sheet3.png saved")


if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating IBC plate fabrication schedule...")
    sheet1()
    sheet2()
    sheet3()
    print("Done.")
