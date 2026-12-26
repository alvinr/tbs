#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""IBC Support Frame — PLATE FABRICATION SCHEDULE.

Every plate/bracket in the IBC + corridor metal, drawn 1:1 (verify against the 100 mm
scale bar) with its outline dimensions, hole diameters, and hole-center positions from a
datum edge — a shop can cut/drill each from this sheet.

Sheet 1 — structural plates: IBC foot, wall-hanger backing, wall hanger (inside plate + welded L-cleat).
Sheet 2 — bar-end cleat (fabricated 5/16in-plate L, front plate welded to the upright) + angle brackets: rear-panel
          tab, side-panel L-bracket.
Sheet 3 — wall-end L-cleat (BC-W), floor-anchor sub-plate (+ its FA2 anchor section), ribbon cross-beam.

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

from tbs_constants import IBC_BAR_PACKER_T, IBC_BU_N, IBC_BU_SCREW_L
from tbs_constants import STEEL_ANGLE_LEG, STEEL_ANGLE_T, SIDE_ANGLE_LEG, SP1_HOLE_IN, SP2_CLEAR_D, SP2_SCREW_HEAD_D, SMS14_CLR_D
from tbs_constants import (IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_T, IBC_ENDWALL_PLATE_H, IBC_ENDWALL_PLATE_EDGE, IBC_ENDWALL_BOLT_DZ,
                           IBC_ENDWALL_BACKING_W, IBC_ENDWALL_BACKING_T, IBC_ENDWALL_BOLT_L, IBC_ENDWALL_DRING_OFF,
                           LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W)
from tbs_constants import M12_D, M12_HEAD_AF, M12_HEAD_H, M12_WASHER_OD, M12_WASHER_T, M12_NYLOC_SS_AF, M12_NYLOC_SS_H, IBC_BC_SCREW_D, IBC_BC_SCREW_L, IBC_BC_SCREW_HEAD_D, IBC_BC_SCREW_HEAD_H, IBC_BC_SCREW_N, IBC_FRONT_BAR_T, FLOOR_BOLT_L, FLOOR_RELIEF_D, FLOOR_RELIEF_DEPTH, FLOOR_PLATE_T, CONTAINER_FLOOR_PLY_T
from tbs_constants import (IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, IBC_FOOT_BOLT_EDGE, IBC_FOOT_BOLT_D, IBC_FOOT_BOLT_PCD,
                           IBC_FOOT_BOLT_N, IBC_FRAME_RHS, IBC_FRONT_BAR_D, IBC_FRONT_BAR_W,
                           IBC_FRONT_FOOT_DX, DIAGRAM_DPI, FONT, BG, DIAGRAMS_DIR,
                           C_OUT, C_DIM, C_STEEL)   # C_STEEL: fastener() washers, drawn on the color IBC frame sheets
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, draw_notes, leader, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock, fmt_tube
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
BACK_W, BACK_H, BACK_T = cl.k.IBC_WH_BACKING_W, _G["wh_plate_h"], cl.EXT_PLATE_T
BACK_EDGE              = cl.WH_EDGE                    # hole center inset from each end
BACK_BOLT_PITCH        = BACK_H - 2 * BACK_EDGE              # vertical center-to-center (bolt_hi − bolt_lo)

# Wall hanger = a 4mm INSIDE plate (60 wide — the Plate 2 backing stock) + the bar's L-cleat welded to it (W5). The
# L matches the corridor-end cleat section (Plate 4) but runs HANGER_L_LEN along the bar; the bar drops into its
# corner and the front plate is screwed to the bar's front wall (2 self-drillers at SCREW_YD_W from the plate); the L
# starts at the plate's face (3D: generate_corridor_water_panel.tote_restraint).
POCK_W, POCK_H, POCK_T = cl.WH_PLATE_W, _G["wh_plate_h"], cl.HANGER_T
HANGER_L_LEN  = cl.CLEAT_LEN_W   # L-cleat length along the bar (Yd), from the inside plate
POCK_BP_HOLE_EDGE = cl.WH_EDGE   # WH holes on the inside plate, from each end (align with the Plate 2 backing)

# Bar-end cleat — corridor end (BC-C). Matches the 3D model (generate_corridor_water_panel.tote_restraint): a
# horizontal leg the bar sits on + a FRONT PLATE on the bar's −X face that runs on past the bar end across the
# upright's whole front face, screwed there through a packer (BC-U). The bar drops into the L; 2
# self-drillers through clearance holes in the front plate fix it to the bar's front wall only.
CLEAT_LEG   = cl.CLEAT_LEN_C           # leg length ALONG the bar (Yd)
CLEAT_FP    = cl.CLEAT_FP_LEN_C        # front-plate length: the leg + the upright width
CLEAT_T     = cl.CLEAT_T               # plate thickness (5/16in)
CLEAT_UP    = _G["cleat_legs"][1]      # front-plate height (covers the bar front + the leg)
CLEAT_W     = IBC_FRONT_BAR_D          # horizontal-leg reach under the bar (= bar depth)
SCREW_Z     = IBC_FRONT_BAR_W / 2      # self-drillers at the bar mid-height
SCREWS      = f"{IBC_BC_SCREW_N}× #12-14 × ¾in hex-washer-head self-drillers"


# Rear-panel bracket / TAB (angle leg welded to the post, RP2/W7; RP1: 1× #14 × 3/4in sheet-metal screw through the tab into
# the rear panel).
TAB_LEG, TAB_T, TAB_H = STEEL_ANGLE_LEG, STEEL_ANGLE_T, cl.REAR_BRK_H   # 1×1×3/16in angle (bracket-angle-stock)
TAB_HOLE_D            = SMS14_CLR_D   # #14 clearance
TAB_HOLE_TOP          = 25        # hole center down from the tab top

# Side-panel L-bracket (1-1/4×1-1/4×3/16in angle, side-bracket-angle; SP1: 1× M6 flat-head into a captive M6 tee-nut).
PRUN_LEG, PRUN_T, PRUN_LEN = SIDE_ANGLE_LEG, STEEL_ANGLE_T, cl.SIDE_BRK_H
PRUN_HOLE_D                = 6.6  # Ø6.6 clearance for M6 (ISO 273 medium)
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
    ax.plot([cx - cl, cx + cl], [cy, cy], color=C_OUT, lw=0.5, zorder=7)
    ax.plot([cx, cx], [cy - cl, cy + cl], color=C_OUT, lw=0.5, zorder=7)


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


def self_driller(ax, x, y, *, k=1.0, zo=9):
    """A BC #12-14 self-drilling screw in SECTION along +x at k× scale: the hex-washer head bearing at x (outside, −x),
    the shank running IBC_BC_SCREW_L in +x to the drill point. Returns the head's outer x."""
    L, d, hd, hh = IBC_BC_SCREW_L * k, IBC_BC_SCREW_D * k, IBC_BC_SCREW_HEAD_D * k, IBC_BC_SCREW_HEAD_H * k
    pt = d * 0.9
    ax.add_patch(Rectangle((x, y - d / 2), L - pt, d, fc=C_SHANK, ec=C_OUT, lw=0.6, zorder=zo + 0.5))
    ax.add_patch(Polygon([(x + L - pt, y - d / 2), (x + L - pt, y + d / 2), (x + L, y)], closed=True,
                         fc=C_SHANK, ec=C_OUT, lw=0.6, zorder=zo + 0.5))
    ax.add_patch(Rectangle((x - hh, y - hd / 2), hh, hd, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=zo + 1))
    return x - hh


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
    _panel(ax, 20, 40, 420, 340, "PLATE 1 — IBC FLOOR FOOT", f"A36 · {fmt_stock(FOOT_T)} · ×{_QTY['Foot plate']} (2 back + 2 front-offset)")
    cx, cy = 175, 205
    fdx = IBC_FRONT_FOOT_DX
    y0, y1 = cy - FD/2, cy + FD/2
    ax.add_patch(Rectangle((cx - FOOT_W/2, y0), FOOT_W, FD, fc="white", ec=C_OUT, lw=1.6, zorder=4))
    # upright footprint flush with the TOTE-SIDE edge (top); BACK ×2 centered in X, FRONT ×2 DX toward the tray
    ax.add_patch(Rectangle((cx - IBC_FRAME_RHS/2, y1 - IBC_FRAME_RHS), IBC_FRAME_RHS, IBC_FRAME_RHS,
                           fc="none", ec=C_OUT, lw=0.9, ls=(0, (5, 3)), zorder=5))
    ax.text(cx + IBC_FRAME_RHS/2 + 4, y1 - IBC_FRAME_RHS/2, "BACK ×2\nupright", fontsize=4.3, ha="left", va="center", color=C_OUT, **FONT, zorder=6)
    ax.add_patch(Rectangle((cx - fdx - IBC_FRAME_RHS/2, y1 - IBC_FRAME_RHS), IBC_FRAME_RHS, IBC_FRAME_RHS,
                           fc="none", ec=C_OUT, lw=1.0, ls=(0, (2, 2)), zorder=6))
    ax.text(cx - FOOT_W/2 - 6, y1 - IBC_FRAME_RHS/2, "FRONT ×2", fontsize=4.3, ha="right", va="center", color=C_OUT, **FONT, zorder=7)
    draw_dim_h(ax, cx - fdx, cx, y1 + 10, fmt_mm(fdx), fs=5, font=FONT)
    hy = y0 + IBC_FOOT_BOLT_EDGE
    for sx in (-1, 1):
        _hole(ax, cx + sx*FOOT_PCD/2, hy, HOLE_CLR)
    ax.text(cx, y1 + 64, "TOTE SIDE (upright outer face)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(cx, y0 - 58, "CORRIDOR-SIDE TAB\nplan, FAR column (near = mirror)", fontsize=5, va="top", ha="center", color=C_DIM, **FONT, zorder=6)
    draw_dim_h(ax, cx - FOOT_W/2, cx + FOOT_W/2, y1 + 34, fmt_stock(FOOT_W), fs=6, font=FONT)
    draw_dim_v(ax, cx + FOOT_W/2 + 22, y0, y1, fmt_stock(FD), fs=6, font=FONT)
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
    _panel(ax, 460, 40, 420, 340, "PLATE 2 — WALL-HANGER BACKING", f"A36 · {fmt_stock(BACK_T)} · ×{_QTY['Exterior wall backing plate']} (exterior)")
    bx, by = 590, 130
    ax.add_patch(Rectangle((bx, by), BACK_W, BACK_H, fc="white", ec=C_OUT, lw=1.6, zorder=4))
    hx = bx + BACK_W/2
    for hy in (by + BACK_EDGE, by + BACK_H - BACK_EDGE):
        _hole(ax, hx, hy, HOLE_CLR)
    draw_dim_h(ax, bx, bx + BACK_W, by - 20, fmt_mm(BACK_W), fs=6, font=FONT, above=False)   # plate width, below
    draw_dim_h(ax, bx, hx, by - 44, fmt_mm(BACK_W / 2), fs=5.5, font=FONT, above=False)    # hole-center CL from the left edge (centered)
    draw_dim_v(ax, bx + BACK_W + 22, by, by + BACK_H, fmt_mm(BACK_H), fs=6, font=FONT)
    draw_dim_v(ax, bx - 22, by + BACK_EDGE, by + BACK_H - BACK_EDGE, fmt_mm(BACK_BOLT_PITCH), fs=6, font=FONT)   # 18mm end-inset is in the spec box (sub-30mm — not dimensioned, P7)
    _specbox(ax, 720, 300, [f"2× {fmt_dia(HOLE_CLR)} (M12) —", "vertical CL,", f"{fmt_mm(BACK_BOLT_PITCH)} apart,", f"{fmt_mm(BACK_EDGE)} from each end",
                            "WH wall through-bolts", "(hex heads OUTSIDE)"])

    # ── PLATE 3 — WALL HANGER (4mm inside plate face + the welded L-cleat's drilled front-plate face) ──
    _panel(ax, 900, 40, 440, 340, "PLATE 3 — WALL HANGER", f"A36 · {fmt_stock(POCK_T)} inside plate + {fmt_in(CLEAT_T)} L-cleat (W5, PLATE 7) · ×{_QTY['Wall-hanger inside plate']}")
    # (1) INSIDE-PLATE face (60×205) — 2× WH holes on the vertical CL, SAME stock as Plate 2
    bpx, bpy = 950, 110
    ax.add_patch(Rectangle((bpx, bpy), POCK_W, POCK_H, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    hbx = bpx + POCK_W/2
    for hy in (bpy + POCK_BP_HOLE_EDGE, bpy + POCK_H - POCK_BP_HOLE_EDGE):
        _hole(ax, hbx, hy, HOLE_CLR)
    draw_dim_v(ax, bpx + POCK_W + 16, bpy, bpy + POCK_H, fmt_mm(POCK_H), fs=5.5, font=FONT, right=True)
    draw_dim_h(ax, bpx, bpx + POCK_W, bpy - 16, fmt_mm(POCK_W), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, bpx - 16, bpy + POCK_BP_HOLE_EDGE, bpy + POCK_H - POCK_BP_HOLE_EDGE, fmt_mm(BACK_BOLT_PITCH), fs=5.5, font=FONT)
    ax.text(bpx + POCK_W/2, bpy + POCK_H + 12, "INSIDE-PLATE FACE", fontsize=6.5, ha="center", fontweight="bold", **FONT, zorder=6)
    ax.text(bpx + POCK_W/2, bpy - 36, f"2× {fmt_dia(HOLE_CLR)} (WH) —\nsame stock as Plate 2", fontsize=5, ha="center", va="top", color=C_DIM, **FONT, zorder=6)
    # (2) L-CLEAT front-plate face (HANGER_L_LEN × CLEAT_UP) — the welded end on the LEFT, 2 BC-W screw holes at the bar mid-height
    spx, spy = 1160, 158
    ax.add_patch(Rectangle((spx, spy), HANGER_L_LEN, CLEAT_UP, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    for sy_ in cl.SCREW_YD_W:
        _hole(ax, spx + sy_, spy + CLEAT_T + SCREW_Z, cl.SCREW_CLR, cl=6)
    ax.text(spx + HANGER_L_LEN/2, spy + CLEAT_UP + 14, "L-CLEAT FRONT-PLATE FACE", fontsize=6.5, ha="center", fontweight="bold", **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 40, f"{IBC_BC_SCREW_N}× Ø{cl.SCREW_CLR:g} (BC-W) — #12-14 self-drillers", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 52, "L-cleat cut + drilled per PLATE 7 (Sheet 3)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    ax.text(spx + HANGER_L_LEN/2, spy - 70, "L plate end fillet-welded\nto the inside plate (W5)", fontsize=5, ha="center", va="top", color=C_OUT, **FONT, zorder=6)

    _scale_bar(ax, 60, -70)
    draw_notes(ax, [
        "NOTES:",
        f"1. Holes {fmt_dia(HOLE_CLR)} = M12 clearance (Plates 1–3); the L-cleat's Ø{cl.SCREW_CLR:g} = #12 clearance (Plate 7). Deburr both faces. A36 mild-steel plate.",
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

    # ── PLATE 4 — BAR-END L-CLEAT (BC-C): leg under the bar + a front plate lapping onto the upright, screwed there (BC-U) ──
    S = IBC_FRAME_RHS
    _panel(ax, 20, 40, 420, 340, "PLATE 4 — BAR-END L-CLEAT (BC-C)",
           f"A36 {fmt_in(CLEAT_T)} plate L · leg {fmt_mm(CLEAT_LEG)} + front plate {fmt_mm(CLEAT_FP)} · ×{_QTY['Bar-end L-cleat — corridor (BC-C)']}")
    barW, barH, barT = CLEAT_W, IBC_FRONT_BAR_W, IBC_FRONT_BAR_T
    # END SECTION (looking along the bar): the L corner + the bar dropped in + one self-driller into its front wall
    cx, cy = 120, 165
    ax.add_patch(Rectangle((cx, cy), CLEAT_T, CLEAT_UP, fc="white", ec=C_OUT, lw=1.5, zorder=6))        # front plate (bar FRONT, −X)
    ax.add_patch(Rectangle((cx, cy), CLEAT_T + barW, CLEAT_T, fc="white", ec=C_OUT, lw=1.5, zorder=6))  # horizontal leg (bar sits on)
    ax.add_patch(Rectangle((cx + CLEAT_T, cy + CLEAT_T), barW, barH, fc="none", ec=C_OUT, ls=(0, (4, 2)), lw=1.0, alpha=0.35, zorder=5))  # bar, dropped in
    ax.add_patch(Rectangle((cx + CLEAT_T + barT, cy + CLEAT_T + barT), barW - 2 * barT, barH - 2 * barT, fc=BG, ec=C_OUT, lw=0.6, zorder=5.5))  # its hollow
    ax.text(cx + CLEAT_T + barW / 2, cy + CLEAT_T + barH * 0.72, "BAR", fontsize=4.2, ha="center", va="center", rotation=90,
            color=C_DIM, **FONT, zorder=7)
    sz_ = cy + CLEAT_T + SCREW_Z                                                                        # screw at the bar mid-height
    self_driller(ax, cx, sz_)                                                                           # through the front plate + the bar's front wall only
    draw_dim_h(ax, cx, cx + CLEAT_T + barW, cy - 16, fmt_mm(CLEAT_T + barW), fs=5.5, font=FONT, above=True)   # horizontal-leg reach
    ax.text(cx - 6, cy + CLEAT_UP + 14, "END SECTION", fontsize=4.8, ha="left", color=C_DIM, **FONT, zorder=7)
    leader(ax, cx - IBC_BC_SCREW_HEAD_H, sz_ - IBC_BC_SCREW_HEAD_D / 2, cx - 26, cy + 6,
           "#12-14 × ¾in\nself-driller\n(BC-C)", fs=4.6, font=FONT, ha="right", va="center", color=C_DIM)
    # FACE of the front plate — the upright lap on the LEFT (6 holes, BC-U), the L leg to the right, 2 holes
    fx, fy = 235, 165
    ax.add_patch(Rectangle((fx, fy), CLEAT_FP, CLEAT_UP, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    ax.plot([fx + S, fx + S], [fy, fy + CLEAT_UP], color=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=5)   # upright edge / bar end
    hy_ = fy + CLEAT_T + SCREW_Z
    for sy_ in cl.SCREW_YD_C:
        _hole(ax, fx + S + sy_, hy_, cl.SCREW_CLR, cl=6)
    ux, uz = [fx + S - o for o in reversed(cl.SCREW_YD_U)], [fy + CLEAT_T + o for o in cl.SCREW_Z_U]
    for x_ in ux:
        for y_ in uz:
            _hole(ax, x_, y_, cl.SCREW_CLR, cl=5)
    row, col_a, col_b = fy - 32, fx - 14, fx - 30                          # the dimension lines, below and left of the plate
    for x0_, x1_ in ((fx, ux[0]), (ux[0], ux[1])):
        draw_dim_h(ax, x0_, x1_, row, fmt_mm(x1_ - x0_), fs=4.4, font=FONT, above=False)
    for x_ in ux:
        ax.plot([x_, x_], [uz[0], row], **_WIT)
    draw_dim_v(ax, col_a, uz[0], uz[-1], f"2 × {fmt_mm(uz[1] - uz[0])}", fs=5.2, font=FONT)
    draw_dim_v(ax, col_b, fy, uz[0], fmt_mm(uz[0] - fy), fs=4.4, font=FONT)
    for y_ in uz:
        ax.plot([col_b, ux[0]], [y_, y_], **_WIT)
    draw_dim_h(ax, fx, fx + CLEAT_FP, fy + CLEAT_UP + 30, fmt_mm(CLEAT_FP), fs=6, font=FONT)
    draw_dim_h(ax, fx, fx + S, fy + CLEAT_UP + 12, fmt_stock(S), fs=5.2, font=FONT)
    for sy_ in cl.SCREW_YD_C:
        ax.plot([fx + S + sy_, fx + S + sy_], [hy_, fy - 18], **_WIT)
    draw_dim_h(ax, fx, fx + S + cl.SCREW_YD_C[0], fy - 18, fmt_mm(S + cl.SCREW_YD_C[0]), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, fx + S + cl.SCREW_YD_C[0], fx + S + cl.SCREW_YD_C[1], fy - 18, fmt_mm(cl.SCREW_YD_C[1] - cl.SCREW_YD_C[0]), fs=5.2, font=FONT, above=False)
    draw_dim_v(ax, fx + CLEAT_FP + 16, fy, fy + CLEAT_UP, fmt_mm(CLEAT_UP), fs=5.5, font=FONT)
    draw_dim_v(ax, fx + CLEAT_FP + 40, fy + CLEAT_T, hy_, fmt_mm(SCREW_Z), fs=5.2, font=FONT)        # holes up from the bar seat
    ax.plot([fx + CLEAT_FP, fx + CLEAT_FP + 40], [fy + CLEAT_T, fy + CLEAT_T], **_WIT)
    ax.text(fx + CLEAT_FP / 2 + 8, fy - 52, "front plate — face (dashed: upright edge)", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    # PLAN VIEW (top-down) — FAR column (−Yd along +x, X depth along +y → seen from above); the near-column cleat mirrors it
    px0, pyb = 70, 62
    pk_y = pyb + CLEAT_T
    up_y = pk_y + IBC_BAR_PACKER_T
    ax.add_patch(Rectangle((px0 + CLEAT_LEG, pk_y), S, IBC_BAR_PACKER_T, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=6))                        # packer
    ax.add_patch(Rectangle((px0 + CLEAT_LEG, up_y), S, S, fc="none", ec=C_OUT, ls=(0, (4, 2)), alpha=0.5, lw=1.0, zorder=4))     # upright (corridor end)
    ax.text(px0 + CLEAT_LEG + S / 2, up_y + S * 0.75, "upright", fontsize=4.2, ha="center", va="center", color=C_DIM, **FONT, zorder=7)
    ax.add_patch(Rectangle((px0, pyb + CLEAT_T), CLEAT_LEG, barW, fc="none", ec=C_OUT, ls=(0, (4, 2)), alpha=0.35, lw=1.0, zorder=5))   # bar on the leg
    ax.add_patch(Rectangle((px0, pyb), CLEAT_FP, CLEAT_T, fc="white", ec=C_OUT, lw=1.2, zorder=6))                       # front plate: L length + the upright lap
    for sy_, L_ in [(-o, IBC_BC_SCREW_L) for o in cl.SCREW_YD_C] + [(o, IBC_BU_SCREW_L) for o in cl.SCREW_YD_U]:
        sxp = px0 + CLEAT_LEG + sy_
        ax.add_patch(Rectangle((sxp - IBC_BC_SCREW_D / 2, pyb), IBC_BC_SCREW_D, L_, fc=C_SHANK, ec=C_OUT, lw=0.6, zorder=8))
        ax.add_patch(Rectangle((sxp - IBC_BC_SCREW_HEAD_D / 2, pyb - IBC_BC_SCREW_HEAD_H), IBC_BC_SCREW_HEAD_D, IBC_BC_SCREW_HEAD_H,
                               fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=9))
    ax.text(px0 - 2, pyb + CLEAT_T / 2, "front\nplate", fontsize=4.0, ha="right", va="center", color=C_DIM, **FONT, zorder=7)
    ax.text(px0 + CLEAT_FP + 10, pyb + S / 2 - 6, "PLAN (top-down), FAR column\n(near column = mirror) — the front\nplate is screwed to the upright\n(BC-U) and to the bar's front\nwall (BC-C), none through it",
            fontsize=4.0, ha="left", va="center", color=C_DIM, **FONT, zorder=7)
    _specbox(ax, 40, 318, [f"bar {fmt_tube(IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T)} drops into the L;",
                           f"{IBC_BC_SCREW_N}× 15/64in (Ø{cl.SCREW_CLR:.1f}, #12 clearance) in the front plate, bar mid-height;",
                           f"{IBC_BU_N}× more on the upright, through the packer too (BC-U);",
                           f"BC-U screws #12-14 × {fmt_in(IBC_BU_SCREW_L)}; plan view below"])

    # ── PLATE 5 — REAR-PANEL TAB (1×1×3/16in angle, 1× #14 clearance hole) ──
    _panel(ax, 460, 40, 420, 340, "PLATE 5 — REAR-PANEL TAB", f"1×1×3/16in angle · {fmt_mm(TAB_H)} long · ×{_QTY['Rear-panel bracket (RP)']}")
    tx, ty = 560, 130
    ax.add_patch(Polygon([(tx, ty), (tx + TAB_LEG, ty), (tx + TAB_LEG, ty + TAB_LEG), (tx + TAB_LEG - TAB_T, ty + TAB_LEG),
                          (tx + TAB_LEG - TAB_T, ty + TAB_T), (tx, ty + TAB_T)], closed=True, fc="white", ec=C_OUT, lw=1.5, zorder=5))  # L-section end — one piece of angle
    ax.text(tx - 4, ty - 14, "weld leg — fillet to post (W7)", fontsize=5, **FONT, zorder=6)
    draw_dim_v(ax, tx + TAB_LEG + TAB_T + 24, ty, ty + TAB_LEG, fmt_in(TAB_LEG), fs=5.5, font=FONT)          # vertical TAB (leg) outside length (label clear of the TAB; thickness is in the subtitle)
    draw_dim_h(ax, tx, tx + TAB_LEG, ty + 18, fmt_in(TAB_LEG), fs=5.5, font=FONT)                        # horizontal weld-leg outside length (in the L opening)
    # face of the TAB (with its Ø9 hole) — to the right
    fx2, fy2 = 720, 130
    ax.add_patch(Rectangle((fx2, fy2), TAB_LEG, TAB_H, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    _hole(ax, fx2 + TAB_LEG/2, fy2 + TAB_H - TAB_HOLE_TOP, TAB_HOLE_D, cl=10)
    draw_dim_v(ax, fx2 + TAB_LEG + 20, fy2, fy2 + TAB_H, fmt_mm(TAB_H), fs=6, font=FONT)
    draw_dim_h(ax, fx2, fx2 + TAB_LEG, fy2 + TAB_H + 18, fmt_stock(TAB_LEG), fs=6, font=FONT)
    draw_dim_v(ax, fx2 - 20, fy2 + TAB_H - TAB_HOLE_TOP, fy2 + TAB_H, fmt_mm(TAB_HOLE_TOP), fs=5.5, font=FONT)
    ax.text(fx2 + TAB_LEG/2, fy2 - 16, "TAB face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    _specbox(ax, 560, 320, [f"1× {fmt_dia(TAB_HOLE_D)} (#14) — RP1 screw into the rear panel;",
                            f"{fmt_mm(TAB_HOLE_TOP)} from the tab top,", "centered on the leg; 1×1×3/16in angle stock"])

    # ── PLATE 6 — SIDE-PANEL L-BRACKET (1-1/4×1-1/4×3/16in angle, 1× Ø6.6/M6) ──
    _panel(ax, 900, 40, 440, 340, "PLATE 6 — SIDE-PANEL L-BRACKET", f"1-1/4×1-1/4×3/16in angle · {fmt_mm(PRUN_LEN)} long · ×{_QTY['Side-panel L-bracket (SP)']}")
    lx, ly = 1000, 150
    ax.add_patch(Polygon([(lx, ly), (lx + PRUN_LEG, ly), (lx + PRUN_LEG, ly + PRUN_T), (lx + PRUN_T, ly + PRUN_T),
                          (lx + PRUN_T, ly + PRUN_LEG), (lx, ly + PRUN_LEG)], closed=True, fc="white", ec=C_OUT, lw=1.5, zorder=5))  # one piece of angle
    ax.text(lx - 6, ly + PRUN_LEG + 45, "screw leg: 2× 1/4in flat-head\nthread-cutting (SP2, drilled in place)", fontsize=5, **FONT, zorder=6)
    draw_dim_v(ax, lx - 13, ly, ly + PRUN_LEG, fmt_in(PRUN_LEG), fs=5.5, font=FONT)                 # vertical weld-leg outside length
    draw_dim_h(ax, lx, lx + PRUN_LEG, ly - 13, fmt_in(PRUN_LEG), fs=5.5, font=FONT, above=False)    # horizontal landing-leg outside length
    fx3, fy3 = 1070, 150
    ax.add_patch(Rectangle((fx3, fy3), PRUN_LEN, PRUN_LEG, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    _hole(ax, fx3 + PRUN_LEN/2, fy3 + SP1_HOLE_IN, PRUN_HOLE_D, cl=8)
    draw_dim_v(ax, fx3 - 12, fy3, fy3 + SP1_HOLE_IN, fmt_mm(SP1_HOLE_IN), fs=5.5, font=FONT)
    draw_dim_h(ax, fx3, fx3 + PRUN_LEN, fy3 + PRUN_LEG + 18, fmt_mm(PRUN_LEN), fs=6, font=FONT)
    draw_dim_h(ax, fx3, fx3 + PRUN_LEN/2, fy3 - 16, fmt_mm(PRUN_LEN / 2), fs=5.5, font=FONT, above=False)
    ax.text(fx3 + PRUN_LEN/2, fy3 - 45, "landing leg — face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    fx4, fy4 = 1190, 150                                                                             # SCREW-leg face: the 2 SP2 holes
    ax.add_patch(Rectangle((fx4, fy4), PRUN_LEN, PRUN_LEG, fc="white", ec=C_OUT, lw=1.5, zorder=4))
    for hx_ in (fx4 + SP2_HOLE_END, fx4 + PRUN_LEN - SP2_HOLE_END):
        ax.add_patch(Circle((hx_, fy4 + SP2_HOLE_Y), SP2_SCREW_HEAD_D / 2, fc="none", ec=C_OUT, lw=0.8, ls=(0, (2, 1.5)), zorder=8))   # 82° csk Ø
        _hole(ax, hx_, fy4 + SP2_HOLE_Y, SP2_CLEAR_D, cl=8)
    draw_dim_h(ax, fx4, fx4 + PRUN_LEN, fy4 + PRUN_LEG + 18, fmt_mm(PRUN_LEN), fs=6, font=FONT)
    leader(ax, fx4 + PRUN_LEN - SP2_HOLE_END, fy4 + SP2_HOLE_Y - SP2_SCREW_HEAD_D / 2, lx, fy4 - 55,
           f"2× {fmt_dia(SP2_CLEAR_D)} (F) + 82° csk to {fmt_dia(SP2_SCREW_HEAD_D)} (SP2),\n{fmt_mm(SP2_HOLE_END)} from each end, {fmt_mm(SP2_HOLE_Y)} from the heel;\n#1 pilot on through the post wall — drilled in place",
           fs=4.6, font=FONT, ha="left", va="top")
    ax.text(fx4 + PRUN_LEN / 2, fy4 + PRUN_LEG + 36, "screw leg — face", fontsize=5, ha="center", color=C_DIM, **FONT, zorder=6)
    _specbox(ax, 1000, 320, [f"1× {fmt_dia(PRUN_HOLE_D)} + 90° csk (M6 flat-head) — SP1 board fixing,",
                             f"mid-length, {SP1_HOLE_IN}mm from the heel; 1-1/4×1-1/4×3/16in angle"])

    _scale_bar(ax, 60, -70)
    draw_notes(ax, [
        "NOTES:",
        f"1. Holes: Plate 4 Ø{cl.SCREW_CLR:g} (#12 self-drillers), Plate 5 {fmt_dia(TAB_HOLE_D)} (#14 screw), Plate 6 {fmt_dia(PRUN_HOLE_D)} + 90° csk (M6 flat-head, SP1) and 2× {fmt_dia(SP2_CLEAR_D)} + 82° csk to {fmt_dia(SP2_SCREW_HEAD_D)} (SP2). Cut square, deburr all edges. A36.",
        "2. Each plate shown twice: L-section end + drilled-leg face. Attach: Plate 4 front plate screws to the upright's front face through its packer, after the totes are in (BC-U; the packer takes the same 6 holes); Plate 5 leg welds to the back upright (RP2/W7); Plate 6 screws to the post (SP2: 2× McMaster 92485A705 1/4in flat-head thread-cutting, holes drilled in place) — no weld.",
    ], 470, 0, spacing=16, fs=6.2, font=FONT, width=860)

    title_block(ax, f"PLATE SHEET 2 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="PLATE FABRICATION SCHEDULE — ANGLE BRACKETS",
                scale_note="1:1 — verify vs the 100 mm scale bar; dims in mm", height=0.065)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-plate-schedule-sheet2.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-plate-schedule-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Sheet 3 — wall-end L-cleat / floor sub-plate (+ FA2 section) / ribbon cross-beam (monochrome)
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
    ax.text(670, 778, "PLATE FABRICATION SCHEDULE — WALL L-CLEAT, SUB-PLATE, RIBBON BEAM, END-WALL D-RING", fontsize=12,
            fontweight="bold", ha="center", **FONT)
    lh, lv = _G["cleat_legs"]                                  # L legs: horizontal (incl. front plate) × front-plate height
    hole_z = CLEAT_T + SCREW_Z                                 # BC-W screw holes up from the L underside (bar mid-height)

    # ── PLATE 7 — WALL-END L-CLEAT (BC-W) ──
    _panel(ax, 20, 420, 420, 340, "PLATE 7 — WALL-END L-CLEAT (BC-W)",
           f"A36 {fmt_in(CLEAT_T)} plate L · {fmt_mm(cl.CLEAT_LEN_W)} long · ×{_QTY['Bar-end L-cleat — wall (BC-W)']}")
    ex, ey = 70, 520                                           # END SECTION (looking along the bar)
    ax.add_patch(Polygon([(ex, ey), (ex + lh, ey), (ex + lh, ey + CLEAT_T), (ex + CLEAT_T, ey + CLEAT_T),
                          (ex + CLEAT_T, ey + lv), (ex, ey + lv)], closed=True, **_MONO))
    draw_dim_h(ax, ex, ex + lh, ey - 18, fmt_mm(lh), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, ex - 18, ey, ey + lv, fmt_mm(lv), fs=5.5, font=FONT)
    leader(ax, ex + lh * 0.75, ey + CLEAT_T, ex + lh + 22, ey + 34, f"{fmt_stock(CLEAT_T)} THK", fs=5, font=FONT)
    ax.text(ex + lh / 2, ey + lv + 16, "END SECTION", fontsize=5.6, ha="center", **FONT, zorder=6)
    fx, fy = 260, 520                                          # FRONT-PLATE FACE (drilled) — wall end on the LEFT
    ax.add_patch(Rectangle((fx, fy), cl.CLEAT_LEN_W, lv, **_MONO))
    hy = fy + hole_z
    for sy_ in cl.SCREW_YD_W:
        _mono_hole(ax, fx + sy_, hy, cl.SCREW_CLR, cl=6)
        ax.plot([fx + sy_, fx + sy_], [hy, fy - 38], **_WIT)
    draw_dim_h(ax, fx, fx + cl.CLEAT_LEN_W, fy + lv + 16, fmt_mm(cl.CLEAT_LEN_W), fs=5.5, font=FONT)
    draw_dim_h(ax, fx, fx + cl.SCREW_YD_W[0], fy - 18, fmt_mm(cl.SCREW_YD_W[0]), fs=5.5, font=FONT, above=False)
    draw_dim_h(ax, fx, fx + cl.SCREW_YD_W[1], fy - 38, fmt_mm(cl.SCREW_YD_W[1]), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, fx + cl.CLEAT_LEN_W + 18, fy, hy, fmt_mm(hole_z), fs=5.5, font=FONT, right=True)
    ax.text(fx + cl.CLEAT_LEN_W / 2, fy - 66, "FRONT-PLATE FACE (plate end left)", fontsize=5.2, ha="center", **FONT, zorder=6)
    _specbox(ax, 40, 690, [f"{IBC_BC_SCREW_N}× Ø{cl.SCREW_CLR:g} (BC-W) — #12-14 self-drillers through the",
                           "front plate into the bar's front wall only; the L starts at the",
                           f"{fmt_in(cl.HANGER_T)} inside plate's face, fillet-welded to it (W5, PLATE 3)"])

    # ── PLATE 9 — RIBBON CROSS-BEAM ──
    rw, rt = cl.RIBBON_BAR
    rL = _G["ribbon_L"]
    _panel(ax, 460, 420, 440, 340, "PLATE 9 — RIBBON CROSS-BEAM",
           f"A36 {rw}×{rt}mm flat bar · {fmt_mm(rL)} long · ×{_QTY['Ribbon cross-beam']}")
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
                            "faces; the ribbon lines rest on it; welded W6 both ends;",
                            f"tops at Z{fmt_num(cl.A.RIBBON_SUP_TOPS[0])}, the one at Yd{fmt_num(cl.A.RIBBON_SUP_YD[-1])} at Z{fmt_num(cl.A.RIBBON_SUP_TOPS[-1])}"])

    # ── PLATE 8 — FA2 ANCHOR SECTION (×2): foot plate → tapped sub-plate → floor-ply relief ──
    _panel(ax, 920, 420, 420, 340, "PLATE 8 — FA2 ANCHOR SECTION",
           f"section through one tapped hole · ×2 scale · ×{len(_G['foot_bolts'])} holes")
    K = 2.0
    ox, oy = 1050, 530                                         # sub-plate underside / ply top at the bolt CL
    ply, pt, ft = CONTAINER_FLOOR_PLY_T, FLOOR_PLATE_T, IBC_FOOT_PLATE_T
    half = 50                                                  # half-width of the cut shown

    def sbox(x0, x1, z0, z1, **kw):
        ax.add_patch(Rectangle((ox + x0 * K, oy + z0 * K), (x1 - x0) * K, (z1 - z0) * K, **kw))
    sbox(-half, half, -ply, 0, fc="white", ec=C_OUT, lw=1.0, hatch="///", zorder=4)                      # floor ply
    sbox(-FLOOR_RELIEF_D / 2, FLOOR_RELIEF_D / 2, -FLOOR_RELIEF_DEPTH, 0, fc="white", ec=C_OUT, lw=1.0, zorder=5)   # relief hole
    sbox(-half, half, 0, pt, fc="white", ec=C_OUT, lw=1.4, hatch="xx", zorder=5)                         # sub-plate (tapped)
    sbox(-half * 0.8, half * 0.8, pt, pt + ft, fc="white", ec=C_OUT, lw=1.4, zorder=5)                   # foot plate
    sbox(-M12_D / 2, M12_D / 2, pt + ft - FLOOR_BOLT_L, pt + ft, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=7)  # M12×30 shank
    sbox(-M12_HEAD_AF / 2, M12_HEAD_AF / 2, pt + ft, pt + ft + M12_HEAD_H, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=8)   # head
    tail = FLOOR_BOLT_L - pt - ft                                                                      # shank past the plate underside
    draw_dim_v(ax, ox + (FLOOR_RELIEF_D / 2 + 12) * K, oy - FLOOR_RELIEF_DEPTH * K, oy, fmt_mm(FLOOR_RELIEF_DEPTH), fs=5.5, font=FONT, right=True, lbl_bg=True)
    draw_dim_h(ax, ox - FLOOR_RELIEF_D / 2 * K, ox + FLOOR_RELIEF_D / 2 * K, oy - (ply + 6) * K, fmt_dia(FLOOR_RELIEF_D), fs=5.5, font=FONT, above=False)
    draw_dim_v(ax, ox - (half + 8) * K, oy + (pt + ft - FLOOR_BOLT_L) * K, oy + (pt + ft) * K, fmt_mm(FLOOR_BOLT_L), fs=5.5, font=FONT)
    leader(ax, ox + half * 0.8 * K, oy + (pt + ft * 0.6) * K, ox + (half + 14) * K, oy + (pt + ft + 22) * K,
           f"FOOT PLATE {fmt_stock(ft)} (PLATE 1)", fs=5, font=FONT)
    leader(ax, ox + half * K, oy + pt / 2 * K, ox + (half + 14) * K, oy + (pt + 4) * K,
           f"SUB-PLATE {fmt_stock(pt)}, M12×1.75 TAPPED", fs=5, font=FONT)
    leader(ax, ox + half * K, oy - ply * 0.6 * K, ox + (half + 14) * K, oy - ply * 0.5 * K,
           f"FLOOR PLY {fmt_mm(ply)}", fs=5, font=FONT)
    leader(ax, ox + M12_D / 2 * K, oy - tail * 0.5 * K, ox + (half + 14) * K, oy - (ply + 4) * K,
           f"M12×{FLOOR_BOLT_L} tail {fmt_mm(tail)}\ninto the RELIEF", fs=5, font=FONT, va="top")
    _specbox(ax, 940, 690, [f"{fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} RELIEF drilled in the floor ply under",
                            "each tapped hole BEFORE the plate is laid — the FA2",
                            f"M12×{FLOOR_BOLT_L} runs on through the plate's thread into it"])

    # ── PLATE 8 — FLOOR-ANCHOR SUB-PLATE (plan, near edge at the bottom) ──
    spL, spW, spT = _G["sub_plate"]
    _panel(ax, 20, -60, 880, 460, "PLATE 8 — FLOOR-ANCHOR SUB-PLATE (STRONGBACK)",
           f"A36 · {spT} mm · {fmt_num(spL)}×{fmt_num(spW)}mm · ×{_QTY['Floor-anchor sub-plate']}")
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

    # ── PLATE 10 — END-WALL D-RING INSIDE PLATE + EXTERIOR BACKING PLATE (drawn lying along X; vertical in service) ──
    p10x, p10y, p10w, p10h = 920, -165, 420, 240
    _panel(ax, p10x, p10y, p10w, p10h, "PLATE 10 — END-WALL D-RING PLATES",
           f"inside A36 {fmt_in(IBC_ENDWALL_PLATE_W)} × {fmt_in(IBC_ENDWALL_PLATE_T)} bar · backing {fmt_in(IBC_ENDWALL_BACKING_T)} · ×{_QTY['End-wall D-ring inside plate']} each")
    L10, e10, dz10 = IBC_ENDWALL_PLATE_H, IBC_ENDWALL_PLATE_EDGE, IBC_ENDWALL_BOLT_DZ
    ix, iy = p10x + 60, p10y + 132                                   # inside plate face (length along X)
    iw = IBC_ENDWALL_PLATE_W
    ax.add_patch(Rectangle((ix, iy), L10, iw, **_MONO))
    ax.add_patch(Rectangle((ix + L10 / 2 - LT_STAY_RING_BASE_L / 2, iy + iw / 2 - LT_STAY_RING_BASE_W / 2), LT_STAY_RING_BASE_L,
                           LT_STAY_RING_BASE_W, fc="none", ec=C_OUT, lw=0.9, ls="--", zorder=6))   # 3028T31 clip, welded W4
    for hx_ in (e10, L10 - e10):
        _mono_hole(ax, ix + hx_, iy + iw / 2, HOLE_CLR, cl=9)
    draw_dim_h(ax, ix, ix + e10, iy - 14, fmt_mm(e10), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, ix + e10, ix + L10 - e10, iy - 14, fmt_mm(2 * dz10), fs=5.2, font=FONT, above=False)
    draw_dim_h(ax, ix, ix + L10, iy + iw + 12, fmt_mm(L10), fs=5.5, font=FONT)
    draw_dim_v(ax, ix - 14, iy, iy + iw, fmt_in(iw), fs=5.2, font=FONT)
    leader(ax, ix + L10 / 2 + LT_STAY_RING_BASE_L / 2, iy + iw / 2, ix + L10 + 22, iy + iw / 2,
           f"3028T31 clip, W4\n({fmt_in(LT_STAY_RING_BASE_L)} side along\nthe plate)", fs=5, font=FONT)
    ax.text(ix + L10 / 2, iy - 34, "INSIDE PLATE — 2 holes on the CL", fontsize=5.2, ha="center", **FONT, zorder=6)
    bxx, byy = ix, p10y + 12                                         # exterior backing plate
    bw10 = IBC_ENDWALL_BACKING_W
    hole_e = IBC_ENDWALL_DRING_OFF                                   # hole line off the corner-side edge (= the ring CL off the side wall)
    ax.add_patch(Rectangle((bxx, byy), L10, bw10, **_MONO))
    for hx_ in (e10, L10 - e10):
        _mono_hole(ax, bxx + hx_, byy + hole_e, HOLE_CLR, cl=9)
    draw_dim_v(ax, bxx - 14, byy, byy + hole_e, fmt_mm(hole_e), fs=5.2, font=FONT)
    draw_dim_v(ax, bxx + L10 + 14, byy, byy + bw10, fmt_stock(bw10), fs=5.2, font=FONT, right=True)
    ax.text(bxx + L10 / 2, byy + bw10 + 6, "BACKING PLATE — corner-side edge at the bottom", fontsize=5.2, ha="center", **FONT, zorder=6)
    _scale_bar(ax, 60, -140)
    draw_notes(ax, [
        "NOTES:",
        f"1. Plate 7 holes Ø{cl.SCREW_CLR:g} = #12 clearance; Plate 8 holes are TAPPED M12×1.75 for the foot bolts (FA2), each over a {fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply first. Deburr; break sharp edges. A36.",
        "2. Plate 8: hole positions from the FRONT edge and the NEAR-COLUMN edge, ±0.5mm on each foot's 2-hole pitch (§3.7). The FA1 TEK clearance holes are drilled on site to the surveyed cross-members — not located here (§3.6).",
        "3. Plate 7 is the Plate 4 L section, cut shorter (no upright lap); its holes are located from the plate (welded) end.",
        "4. Plate 9 ends weld to the long beams (W6); no holes.",
        f"5. Plate 10: 2× {fmt_dia(HOLE_CLR)} (M12×{IBC_ENDWALL_BOLT_L}), same spacing on both plates; the backing plate's holes sit {fmt_mm(IBC_ENDWALL_DRING_OFF)} off its corner-side edge.",
    ], 930, 380, spacing=17, fs=6.2, font=FONT, width=400, wrap=62)

    title_block(ax, f"PLATE SHEET 3 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="PLATE FABRICATION SCHEDULE — WALL L-CLEAT, SUB-PLATE, RIBBON BEAM, END-WALL D-RING PLATES",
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
