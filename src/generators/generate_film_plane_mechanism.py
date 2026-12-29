#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_film_plane_mechanism.py — the two film-plane sheets without part geometry.

Sheet E4 — Movement specification table & BOM
Sheet F1 — Corner build sequence + every corner fastener

Every other film-plane sheet is cut from the part definitions: src/cad/film_sheets.py. OPTION A, RIGID PLANE: the four corners are
pushed by hand in pairs, for single-axis tilt or swing; a rigid plane cannot warp, so there is no compound twist.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tbs_constants import FP_X_L, FP_X_R, FP_Y, FP_Y_MIN, FP_W, FP_H, MAX_TILT_DEG, MAX_SWING_DEG, DIAGRAMS_DIR, MUSLIN_CUT_W, MUSLIN_CUT_H, DRUM_CX
from tbs_constants import CORNER_PLATE_HOLE_EDGE
from tbs_constants import FP_BRAKE_SEAT_SCREW_L, FP_RACK_STOP_SCREW_L, FP_J1_SCREW_Z, FP_ZBAR_SCREW_Z, SKATE_AXLE_SCREW_L, FP_J1_SCREW_L
from tbs_constants import FP_ACM_SCREW_L, FP_ACM_SCREW_N, FP_BRIDGE_SCREW_L, FP_CLAMP_SCREW_L, FP_GIB_SCREW_N, FP_GIB_SCREW_L
from tbs_constants import FP_LOCK_STUD_L
from tbs_constants import FP_GUIDE_SCREW_L, FP_GUIDE_SCREW_Z
from tbs_constants import FP_LIP_SCREW_L, lip_pieces, lip_screw_yds
from tbs_constants import FP_FRAME_Z0, J2_FILLET
from tbs_constants import RAIL_X_L, FP_RAIL_WEB, FP_RAIL_ZC_BOT
from tbs_title_block import title_block
from tbs_drawing import draw_notes, reset_label_registry, fmt_num, fmt_mm

# ── Palette (white engineering style) ────────────────────────────────────────
GRID    = "#FFFFFF"   # container interior (white)
STRUCT2 = "#C8D8E8"   # aluminum / secondary structure
DIM     = "#404040"   # dimension lines and text (dark grey)
ANNO    = "#1A1A1A"   # annotation text (near black)
WHITE   = "#1A1A1A"   # outlines / text (was white-on-dark; now dark-on-white)

OUT     = "#1A1A1A"   # outlines / bold text

from tbs_constants import DIAGRAM_DPI, FONT, BG

# Carriage travel limits
D_NEAR = FP_Y_MIN
D_FAR  = FP_Y
D_CTR  = (D_NEAR + D_FAR) / 2   # = 1181 — mid-rail; Option A rotates the plane about here


# ── Geometry helpers ──────────────────────────────────────────────────────────
RAIL_X_L = FP_X_L       # left rail X position (mm) — tracks FP_X_L from constants
RAIL_X_R = FP_X_R       # right rail X position (mm) — tracks FP_X_R from constants

# ── LEFT-rail transport drop-in (Sheet E7). These MIRROR generate_film_plane_mechanism_model.py; promote
# both to tbs_constants at the FP_W/FP_H cascade so 2D + 3D single-source them (see TODO). ──
from tbs_constants import WALKWAY_H

# ── Option A rigid-plane geometry ────────────────────────────────────────────
# The film plane is a FIXED-SIZE rigid rectangle that rotates about its CENTRE
# (axis tilt / axis swing). A corner-depth difference Δd maps to the angle by
# asin (not the old stretching-model atan), and the projected edge FORESHORTENS
# (the corners move in Z for tilt, in X for swing) — it never grows. The plane is
# illustrated about the rail-travel centre (mid-rail depth) so the symmetric
# rotation fits inside the container; the film back-focuses along the rail.
CX_PLANE = (RAIL_X_L + RAIL_X_R) / 2     # plane centre X (width)


def rigid_corners3d(tilt_deg, swing_deg, d_c=D_CTR):
    """The four rigid-plane corners {cid:(x, y, z)} for tilt (about the X/width axis)
    then swing (about the Z/height axis), centred at (CX_PLANE, d_c, FP_H/2).
    x=length, y=optical depth, z=height. Edge lengths are preserved (no stretch)."""
    t = np.radians(tilt_deg); s = np.radians(swing_deg); zc = FP_H / 2
    out = {}
    for cid, (sw, sh) in (("TL", (-1, 1)), ("TR", (1, 1)),
                          ("BL", (-1, -1)), ("BR", (1, -1))):
        w = sw * FP_W / 2; h = sh * FP_H / 2
        x1, y1, z1 = w, -h * np.sin(t), h * np.cos(t)      # tilt about X
        x2 = x1 * np.cos(s) - y1 * np.sin(s)               # swing about Z
        y2 = x1 * np.sin(s) + y1 * np.cos(s)
        out[cid] = (CX_PLANE + x2, d_c + y2, zc + z1)
    return out


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E4 — MOVEMENT SPECIFICATION TABLE & BOM (Option A — rigid plane)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_e4():
    fig, ax = plt.subplots(figsize=(16, 13))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    ax.text(0.5, 0.968, "SHEET E4 — MOVEMENT SPECIFICATION",
            transform=ax.transAxes, color=WHITE, fontsize=13, ha="center",
            fontweight="bold", **FONT)
    ax.text(0.5, 0.948, f"TBS-001  ·  MOVEABLE FILM PLANE  ·  RAILS: X={RAIL_X_L}–{RAIL_X_R}mm  SPAN={RAIL_X_R-RAIL_X_L}mm  MAX SWING={MAX_SWING_DEG:.1f}deg",
            transform=ax.transAxes, color=DIM, fontsize=8.5, ha="center", **FONT)

    # row_h=0.022 fits 31 rows across 3 tables in the available page height.
    # At figsize height 13in: row height = 0.022×13×72 ≈ 20.6pt — comfortable for 7pt font.
    def draw_table(ax, x0, y0, headers, rows, col_widths, row_h=0.022,
                   hdr_col=STRUCT2, row_cols=(GRID, BG)):
        total_w = sum(col_widths)
        xc = x0
        ax.add_patch(Rectangle((x0, y0), total_w, row_h*1.2,
                               transform=ax.transAxes,
                               fc=hdr_col, ec=WHITE, lw=0.8, zorder=3, clip_on=False))
        for h, cw in zip(headers, col_widths):
            ax.text(xc+cw/2, y0+row_h*0.6, h,
                    transform=ax.transAxes, color=WHITE, fontsize=7.2,
                    ha="center", va="center", fontweight="bold", **FONT)
            xc += cw
        for ri, row in enumerate(rows):
            ry = y0 - (ri+1)*row_h
            fc = row_cols[ri % 2]
            ax.add_patch(Rectangle((x0, ry), total_w, row_h,
                                   transform=ax.transAxes,
                                   fc=fc, ec=GRID, lw=0.5, zorder=2, clip_on=False))
            xc = x0
            for cell, cw in zip(row, col_widths):
                col_text = WHITE if ri == 0 else ANNO
                ax.text(xc+cw/2, ry+row_h*0.5, str(cell),
                        transform=ax.transAxes, color=col_text, fontsize=6.8,
                        ha="center", va="center", **FONT)
                xc += cw

    # ── Table 1: Axis movement summary ────────────────────────────────────────
    # label sits 0.012 above header top: label_y = y0 + row_h*1.2 + 0.012
    # y0=0.895 → header top=0.895+0.026=0.921 → label at 0.933
    ax.text(0.05, 0.933, "TABLE 1 — MOVEMENT AXES",
            transform=ax.transAxes, color=DIM, fontsize=8, fontweight="bold", **FONT)

    axes_headers = ["AXIS", "DESCRIPTION", "CORNERS\nCONTROLLED", "MAX TRAVEL", "ACTUATOR", "LOCK"]
    _tmax = rigid_corners3d(MAX_TILT_DEG, 0.0, D_CTR)
    _smax = rigid_corners3d(0.0, MAX_SWING_DEG, D_CTR)
    axes_rows = [
        ["TILT (top)",    "Both top corners move equally",      "TL + TR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "TR knob brake"],
        ["TILT (bottom)", "Both bottom corners move equally",   "BL + BR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "2 toggle brakes"],
        ["SWING (left)",  "Both left corners move equally",     "TL + BL together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "BL toggle brake"],
        ["SWING (right)", "Both right corners move equally",    "TR + BR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "TR knob + BR toggle"],
        ["COMBINED",      "Limited tilt+swing — rigid, stays FLAT", "TL, TR, BL, BR", f"{FP_Y_MIN}–{FP_Y}mm", "4 depth slides, coordinated","3 rail brakes (BL, BR, TR)"],
        ["BACK FOCUS",    "All 4 corners together",             "All",              f"{FP_Y_MIN}–{FP_Y}mm","All 4 depth slides together", "3 brakes + 3 levers"],
        ["MAX TILT",      f"Top≈{round(_tmax['TL'][1])}mm, Bot≈{round(_tmax['BL'][1])}mm (axis tilt)",  "TL=TR, BL=BR",     f"{MAX_TILT_DEG:.0f}deg (Z-slide-lim.)",  "Top+top / Bot+bot",        "3 brakes + 3 levers"],
        ["MAX SWING",     f"Left≈{round(_smax['TL'][1])}mm, Right≈{round(_smax['TR'][1])}mm (axis swing)","TL=BL, TR=BR",    f"{MAX_SWING_DEG:.0f}deg (rail-lim.)", "Left+left / Right+right",  "3 brakes + 3 levers"],
    ]
    # y0=0.895; header top=0.895+0.026=0.921; bottom=0.895-8×0.022=0.719
    draw_table(ax, 0.05, 0.895, axes_headers, axes_rows,
               [0.12, 0.22, 0.15, 0.10, 0.22, 0.14])

    # ── Table 2: Config specs ─────────────────────────────────────────────────
    # T1 bottom=0.719; gap=0.025; label=0.694; y0=0.656; bottom=0.656-8×0.022=0.480
    ax.text(0.05, 0.694, "TABLE 2 — EXAMPLE TILT/SWING CONFIGURATION SPECS",
            transform=ax.transAxes, color=DIM, fontsize=8, fontweight="bold", **FONT)

    # Option A (rigid axis tilt/swing about the mid-rail centre). Corner depths are
    # DERIVED from the rotation; the plane stays a flat fixed-size rectangle, so no
    # compound TWIST and no growth. Combined tilt+swing is limited (corners on rails).
    config_defs = [
        ("Flat",            0.0,  0.0,  "Reference (flat, fixed size)"),
        ("Tilt mild",      11.0,  0.0,  "subtle keystone"),
        ("Tilt strong",    30.0,  0.0,  "strong keystone"),
        ("Tilt max",       40.0,  0.0,  "max tilt (cross-slide-Z limited)"),
        ("Swing mild",      0.0, 11.0,  "diagonal slant"),
        ("Swing strong",    0.0, 22.0,  "strong left-right skew"),
        ("Swing max",       0.0, 28.0,  "max swing (rail-depth limited)"),
        ("Tilt+Swing",     14.0, 10.0,  "limited combined — rigid, stays flat"),
    ]

    cfg_headers = ["CONFIG", "TL mm", "TR mm", "BL mm", "BR mm",
                   "TILT ANG.", "SWING ANG.", "PRINCIPAL EFFECT"]
    cfg_rows = []
    for (name, tdeg, sdeg, effect) in config_defs:
        C = rigid_corners3d(tdeg, sdeg, D_CTR)
        d = {k: round(C[k][1]) for k in ("TL", "TR", "BL", "BR")}
        cfg_rows.append([name, d["TL"], d["TR"], d["BL"], d["BR"],
                         f"{tdeg:.0f}°", f"{sdeg:.0f}°", effect])

    draw_table(ax, 0.05, 0.656, cfg_headers, cfg_rows,
               [0.13, 0.07, 0.07, 0.07, 0.07, 0.08, 0.09, 0.37])

    # ── Operating-modes note block ────────────────────────────────────────────
    # draw_notes uses data coordinates; sheet4 uses transAxes for layout,
    # so we render directly via ax.text with transAxes=True calls instead.
    modes_lines = [
        "FILM-PLANE TRAVEL",
        f"FILM MODE: with the LEFT rails in place, each carriage is free over the FULL travel (Yd {FP_Y_MIN}–{FP_Y})",
        "   for tilt / swing / back-focus — no drum interlock.",
        "TRANSPORT: the LEFT rails (top + bottom) LIFT OUT at the cut so the hinge panel swings (see Sheet E7).",
        f"DRUM: offset out via the hinge-panel punch-out bay (center X={DRUM_CX}mm), clearing the X={RAIL_X_L} left rail.",
        f"WALKWAY: bottom rails at Z{fmt_num(FP_RAIL_ZC_BOT - FP_RAIL_WEB / 2)}–{fmt_num(FP_RAIL_ZC_BOT + FP_RAIL_WEB / 2)}mm, film-frame bottom at Z={FP_FRAME_Z0}mm — clear of the Z{WALKWAY_H} walkway deck;",
        f"   active image = the muslin, {MUSLIN_CUT_W} × {MUSLIN_CUT_H}mm — the plane travels above the in-place walkway.",
    ]
    line_h = 0.030
    block_top = 0.46
    block_left = 0.05
    # Border background
    block_h = len(modes_lines) * line_h + 0.018
    ax.add_patch(Rectangle((block_left - 0.005, block_top - block_h + 0.005),
                            0.90, block_h,
                            transform=ax.transAxes,
                            fc=GRID, ec=DIM, lw=0.8, zorder=3, clip_on=False))
    for li, line in enumerate(modes_lines):
        ty = block_top - li * line_h
        fw = "bold" if li == 0 else "normal"
        col = WHITE if li == 0 else ANNO
        ax.text(block_left, ty, line,
                transform=ax.transAxes, color=col, fontsize=7,
                ha="left", va="top", fontweight=fw, **FONT)

    hw_lines = [
        "CORNER HARDWARE + FABRICATION:",
        "Every corner part, fastener and bought item: fabrication pack Sheets F1–F12 (F1 = build sequence + fastener schedule).",
        "Full bill of materials: film-plane-mechanism-report.md §9 (parts registry)",
    ]
    hw_top, hw_lh = 0.205, 0.026
    for li, line in enumerate(hw_lines):
        fw = "bold" if li == 0 else "normal"
        col = WHITE if li == 0 else ANNO
        st = "italic" if li == len(hw_lines) - 1 else "normal"
        ax.text(0.06, hw_top - li * hw_lh, line,
                transform=ax.transAxes, color=col, fontsize=6.6,
                ha="left", va="top", fontweight=fw, style=st, **FONT)

    # Title block
    title_block(ax, "SHEET E4 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Movement specification (corner hardware + BOM: Sheet F1)",
                scale_note="Not to scale",
                doc_id="TBS-FM01 · Film Plane Mechanism")

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e4.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e4.png")


# ── Run all sheets ─────────────────────────────────────────────────────────────


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F1 — CORNER ASSEMBLY (EXPLODED) + FASTENER SCHEDULE
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f1():
    reset_label_registry()
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — build sequence (one corner; the frame is hung last) ──────────────
    axA = fig.add_axes([0.05, 0.12, 0.42, 0.78]); axA.set_xlim(0, 100); axA.set_ylim(0, 100); axA.axis("off")
    draw_notes(axA, [
        "A — BUILD SEQUENCE (per corner ×4 unless noted):",
        "1. Wall seats: bolt the wall-seat saddles (F9), the far-left flanges (F10, before the hinged panel's pivot-post unit) and the BR combined plates (F11) through the walls, M12 + crush sleeves.",
        "2. Depth rails (F2): screw the right rails and the left stubs to their seats; seat the left lift-outs (near dowels, far L) + thumb-screw (F9/F10).",
        "3. Skate carriage (F3): axles, rollers, washers and circlips on the carriage plate; set it on the rail, fit the guide bracket through the channel opening (Detail G, M5 into the J1 spacer — fit the spacer first), match-drill the lips against the guides for 0.1–0.2mm play (F2 Detail L), then fit the rail brakes (toggle at BL + BR, star knob at TR, none at TL).",
        "4. Cross-slide (F4, F5): bolt the Z way to the carriage plate (J1, M8); fit the Z carriage with its welded X way (J2), then the X carriage; set the gibs and the way end stops.",
        "5. Hanger (F6): screw it into the X-carriage notch (M5 flat-head); run the rod end's ½-20 shank through its Ø13 hole, a jam nut each side, finger-tight.",
        "6. Frame corner (F7, F8, F12): bolt the gusset to the 6061 frame (J5), the clevis U to the gusset (flush M6), and pin the rod end into the clevis with the ½-13 bolt.",
        "7. Set each corner's depth on the shank jam nuts, then torque them (Loctite 243); fit the ACM backing (F8).",
        "Parts list: film-plane-mechanism-report.md §9 (parts registry). How it works: Sheets E1–E10.",
    ], 1, 98, 3.6, fs=6.4, title_fs=7.6, color=DIM, title_color=ANNO, font=FONT, width=90, wrap=74)

    # ── View B — fastener schedule ─────────────────────────────────────────────
    axB = fig.add_axes([0.52, 0.12, 0.45, 0.78]); axB.set_xlim(0, 100); axB.set_ylim(0, 100); axB.axis("off")
    axB.text(0, 99, "B — CORNER FASTENER SCHEDULE", fontsize=7.6, fontweight="bold", color=OUT, ha="left", **FONT)
    cols = [(0, "FASTENER"), (20, "JOINT"), (56, "QTY"), (68, "GRADE"), (84, "EDGE / SHEET")]
    hdr_y = 92
    for cx, t in cols:
        axB.text(cx, hdr_y, t, fontsize=5.8, fontweight="bold", color=OUT, ha="left", **FONT)
    axB.plot([0, 100], [hdr_y - 2, hdr_y - 2], color=OUT, lw=0.8)
    rows = [
        (f"M4×{FP_CLAMP_SCREW_L} hex, tapped ledge", "toggle-clamp base → seat angle (BL, BR)", "2", "18-8", "Sheet F3"),
        (f"M6×{SKATE_AXLE_SCREW_L} flat-head", "axle → carriage plate (flush)", "4", "A4", "Sheet F3"),
        (f"M4×{FP_BRAKE_SEAT_SCREW_L} flat-head", "brake seat → carriage plate (flush)", "2", "18-8", "Sheet F3"),
        ("DIN 471 Ø10 + washer", "axle free end → roller", "4", "SS", "Sheet F3"),
        (f"M4×{FP_GUIDE_SCREW_L} flat-head", "guide bracket → plate → J1 spacer (flush)", f"{len(FP_GUIDE_SCREW_Z)}", "18-8", "Sheet F3"),
        ("6001-2RS on Ø12 pin", "guide rollers (pin 638 + ring 641, bonded)", "2", "440C / 304", "Sheet F3"),
        (f"M3×{FP_LIP_SCREW_L} flat-head", "rail lips → flanges (flush)", f"{2 * sum(len(lip_screw_yds(*q)) for q in lip_pieces(True))}/left rail", "18-8", "Sheet F2"),
        ("M6×10 flat-head + nut", "J5 corner gusset → 6061 frame (flush press nut)", "4", "18-8", f"{fmt_mm(CORNER_PLATE_HOLE_EDGE)} · Sh F7"),
        (f"M8×{FP_J1_SCREW_L} flat-head", "J1 carriage → J1 spacer (flush)", f"{len(FP_J1_SCREW_Z)}", "18-8", "Sheet F3/F4"),
        ("M6×12 flat-head", "Z bar → J1 spacer (flush)", f"{len(FP_ZBAR_SCREW_Z)}", "A4", "Sheet F4"),
        (f"{J2_FILLET}mm fillet weld", "J2 X way → Z carriage", "all round", "308L", "Sheet F5"),
        ("M5 flat-head", "hanger → X carriage notch", "2", "304", "Sheet F6"),
        ("M6 clamping lever", "X / Z slide lock (BL, BR)", "1–2", f"stud cut {fmt_mm(FP_LOCK_STUD_L)}", "Sheet F5"),
        ("½-13 bolt + nyloc", "rod end → clevis (tilt axis)", "1", "Gr 5 / 18-8", "Sheet F12"),
        ("M6×25 flat-head + nyloc", "clevis U → gusset (flush)", "2", "18-8", "Sheet F12"),
        ("M6×8 set screw, flat tip", "way end stops (Z ×2, X ×1)", "3", "18-8", "Sheet F4"),
        (f"M6×{FP_GIB_SCREW_L} set screw, flat tip", "X-carriage gib adjusters", f"{FP_GIB_SCREW_N}", "18-8", "Sheet F5"),
        ("M12×75, sleeve, 2 shims", "right wall-seat saddle → wall", "4/seat", "8.8 zinc", "Sheet F9"),
        ("M12×70 countersunk, sleeve", "near left saddle → wall", "4/seat", "10.9 zinc", "Sheet F9"),
        ("M12×55 + sleeve", "far-left flange → tapped exterior plate", "4/brkt", "8.8", "Sheet F10"),
        ("M12 + sleeve", "BR combined plate → wall", "4/plate", "8.8 zinc", "Sheet F11"),
        ("M8×12 flat-head", "rail end → seat (flush)", "2/end", "18-8", "Sheet F9/F10/F11"),
        (f"M3×{FP_RACK_STOP_SCREW_L} flat-head", "rack-back stop → rail web (flush)", "2/rail", "18-8", "Sheet F2"),
        (f"M4×{FP_ACM_SCREW_L} flat-head + nyloc", "ACM → frame leg, through (head flush)", f"{FP_ACM_SCREW_N} total", "18-8", "Sheets F8 C / E9 A"),
        (f"M6×{FP_BRIDGE_SCREW_L} flat-head", "stub → lift-out L bracket, tapped (flush)", "2/brkt", "A4", "Sheet F10"),
        ("Ø8×20 dowel, pressed", "lift-out: saddle seat → rail (near end)", "2/rail", "18-8", "Sheet F9/F10"),
        ("M6×10 thumb screw", "seat gusset → web · L → bottom flange (tapped)", "2/rail", "plastic/SS", "Sheet F9/F10"),
    ]
    ry = hdr_y - 6
    for fastener, joint, qty, grade, ref in rows:
        axB.text(0, ry, fastener, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(20, ry, joint, fontsize=5.6, color=DIM, ha="left", **FONT)
        axB.text(56, ry, qty, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(68, ry, grade, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(84, ry, ref, fontsize=5.4, color="#777", ha="left", **FONT)
        ry -= 3.3
    axB.plot([0, 100], [ry + 2, ry + 2], color=OUT, lw=0.6)
    axB.text(0, ry - 3, "QTY = per corner unless noted. GRADE: 304 SS is the wet-zone default (no chloride → 316",
             fontsize=5.2, color=DIM, ha="left", **FONT)
    axB.text(0, ry - 6, "unneeded); the M12 wall seats are structural steel behind the wall. All edge distances",
             fontsize=5.2, color=DIM, ha="left", **FONT)
    axB.text(0, ry - 9, "confirmed against check_interference.py --bolts (precision/catalog fits exempt from 1.5×D).",
             fontsize=5.2, color=DIM, ha="left", **FONT)

    ax_tb = fig.add_axes([0.05, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F1 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Corner build sequence + every corner fastener",
                scale_note="Schematic",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f1.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f1.png")


if __name__ == "__main__":
    print("Generating film plane mechanism drawings (rigid plane)...")
    sheet_e4()
    sheet_f1()
    print("Done.")
