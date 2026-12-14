#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_support_detail.py — pump-run support-board fabrication detail (#29).

The corridor pump risers, drain-riser spine, and filter-skid runs land on three flush
18mm-ply support boards, each recessed in a post window on TEK-screwed steel L-brackets and
clamped with cushioned P-clips.  The panel-layout elevation shows the boards EDGE-ON only;
this is the dedicated fabrication sheet a shop builds from:

    Sheet 1  BOARD ELEVATIONS   — far / near / near-upper boards, face-on, fully dimensioned
    Sheet 2  MOUNTING DETAILS   — L-bracket flush-mount section + P-clip detail + schedule

Geometry is imported from generate_corridor_water_panel (the model's SB_* constants) so the
drawing tracks the 3D model and cannot drift.
"""
import os
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))

from tbs_constants import STEEL_ANGLE_LEG, STEEL_ANGLE_T, DIAGRAMS_DIR, DIAGRAM_DPI, FONT, C_OUT, C_DIM, C_STEEL, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes
from tbs_title_block import title_block
import generate_corridor_water_panel as cp

TOTAL_SHEETS = 2
C_BG = "#FAFAFA"

# palette (C_OUT/C_DIM from tbs_constants)
C_STEEL_D = "#6C6E76"
C_PLY = "#D8B78A"
C_PLY_E = "#A9843F"
C_BLUE = C_PIPE_FRESH
C_BROWN = C_PIPE_RECYCLE
C_WASTE = C_PIPE_WASTE
C_CLIP = "#55575E"
C_CUSH = "#2E2E34"
LBL_BG = dict(fc="white", ec="none", alpha=0.85, pad=1)

# ── geometry pulled from the model (no drift) ──────────────────────────────────
X0, X1 = cp.SB_X0, cp.SB_X1                 # board X window (post inner faces): 4704.8 → 5104
BW = X1 - X0                                # 399.2mm board width
EQT = cp.EQT                               # 18mm ply
S = cp.S                                   # 50.8mm post (2×2×0.120 RHS)
RP = cp.RP                                 # 10.5mm  (Ø21 riser)
YD_NEAR, YD_FAR = cp.YD_NEAR, cp.YD_FAR    # 1046 / 1316 corridor side walls
LT, LL, LH = STEEL_ANGLE_T, STEEL_ANGLE_LEG, 50   # 1×1×3/16 angle thickness / leg / bracket height

# board face-on specs: (title, subtitle, (z0,z1), risers[(x,label,color)], clamp_zs, horizontals[(z,label,color)], switches[(label,z0)])
BOARDS = [
    ("FAR BOARD", "film-plane wall (Yd 1298–1316)", cp.SB_FAR_Z,
     [(cp.SB_FAR_RISERS_X[0], "DV-01 recycle", C_BROWN), (cp.SB_FAR_RISERS_X[1], "P-02 discharge", C_BROWN), (cp.SB_FAR_RISERS_X[2], "P-01→ACC-01", C_BLUE)],
     cp.SB_FAR_CLAMP_Z, [], []),
    ("NEAR-LOWER BOARD", "walkway wall (Yd 1046–1064)", cp.SB_NEAR_Z,
     [(4825, "P-02 suction", C_BROWN), (5070, "P-05 inlet", C_BROWN)],
     cp.SB_NEAR_CLAMP_Z, [], []),
    ("NEAR-UPPER BOARD", "walkway wall — backs BV-02 / BV-07 + drain-pump switches S-05 / S-03", cp.SB_NEAR_UP_Z,
     [(cp.BV_FWD_X, "BV-02 / BV-07 risers", C_BROWN)],
     (1370, 1440, 1770, 1840),
     [(1300, "P-05-inlet brown", C_BROWN), (1902, "P-03 waste", C_WASTE)],
     [("S-05 (P-05 drain switch)", cp.DSW_Z0["P-05"]), ("S-03 (P-03 drain switch)", cp.DSW_Z0["P-03"])]),
]


def _save(fig, filename):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, filename)
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")


def _rect(ax, x, y, w, h, fc, ec=C_OUT, lw=1.4, z=3, hatch=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z, hatch=hatch))


# ─────────────────────────────────────────────────────────────────────────────
def draw_board(ax, spec):
    """One board, face-on (X across, Z up): ply + 4 L-brackets + risers + P-clips, dimensioned."""
    title, subtitle, (z0, z1), risers, clamp_zs, horizontals, switches = spec
    h = z1 - z0
    mx, mz = 120, 95
    ax.set_xlim(X0 - mx, X1 + mx)
    ax.set_ylim(z0 - mz, z1 + mz + 120)
    ax.set_aspect("equal")
    ax.axis("off")

    # ply board
    _rect(ax, X0, z0, BW, h, C_PLY, ec=C_PLY_E, lw=1.6, z=2)
    cx = (X0 + X1) / 2
    if not any(abs(r[0] - cx) < 60 for r in risers):   # skip the center label if a riser sits on it
        ax.text(cx, z0 + h / 2, "18mm ply", ha="center", va="center",
                fontsize=7, color="#5C4A28", zorder=4, **FONT)

    # 4 L-brackets (steel tabs) at the post inner faces, top & bottom
    for bx in (X0, X1):
        for bz in (z0 + 35, z1 - 35):
            tab_x = bx if bx == X0 else bx - 34
            _rect(ax, tab_x, bz - LH / 2, 34, LH, C_STEEL, ec=C_STEEL_D, lw=1.2, z=5)

    # risers (vertical pipes) + P-clips at each clamp row
    n = len(risers)
    for i, (rx, rlabel, rc) in enumerate(risers):
        ax.add_patch(Rectangle((rx - RP, z0 - 8), 2 * RP, h + 16, facecolor=rc,
                               edgecolor=C_OUT, linewidth=0.9, zorder=6, alpha=0.92))
        for cz in clamp_zs:
            _rect(ax, rx - RP - 5, cz - 8, 2 * RP + 10, 16, C_CLIP, ec=C_OUT, lw=0.8, z=8)
        # fan the labels across the top (spread X + alternate tier) so close risers don't collide
        tx = X0 + (i + 0.5) * BW / n
        ty = z1 + (72 if i % 2 == 0 else 112)
        leader(ax, rx, z1 + 6, tx, ty, rlabel, fs=6.2, color=rc,
               ha="center", va="bottom", font=FONT, bbox=LBL_BG)

    # horizontal runs on the near-upper board
    for hz, hlabel, hc in horizontals:
        ax.add_patch(Rectangle((X0 + 20, hz - RP), BW - 40, 2 * RP, facecolor=hc,
                               edgecolor=C_OUT, linewidth=0.9, zorder=6, alpha=0.92))
        leader(ax, X0 + 40, hz, X0 - 30, hz, hlabel, fs=6.0, color=hc,
               ha="right", va="center", font=FONT, bbox=LBL_BG)

    # drain-pump switches (3831N13 box, 8002K71 toggle seen end-on, 2 M20 glands under), located by their −X / bottom edges
    for i, (slabel, sz0) in enumerate(switches):
        pump = "P-05" if i == 0 else "P-03"
        _rect(ax, cp.DSW_X, sz0, cp.DSW_W, cp.DSW_H, "#8A8F94", ec=C_OUT, lw=1.0, z=7)
        ax.add_patch(Circle((cp.DSW_X + cp.DSW_W / 2, sz0 + cp.DSW_H / 2), cp.TOGGLE_BUSH_D / 2, fc="#B8BCC0", ec=C_OUT, lw=0.8, zorder=8))
        ax.add_patch(Circle((cp.DSW_X + cp.DSW_W / 2, sz0 + cp.DSW_H / 2), cp.TOGGLE_D / 2, fc="#C0392B", ec="none", zorder=9))
        for cable in ("line", "load"):
            gx = cp.dsw_gland_x(pump, cable)
            _rect(ax, gx - cp.DSW_GLAND_OD / 2, sz0 - cp.DSW_GLAND_L, cp.DSW_GLAND_OD, cp.DSW_GLAND_L, "#2C2C2C", ec=C_OUT, lw=0.6, z=7)
        leader(ax, cp.DSW_X + cp.DSW_W, sz0 + cp.DSW_H / 2, X1 + 80, sz0 + cp.DSW_H / 2 + (25 if i else -25), slabel,
               fs=6.0, color=C_OUT, ha="left", va="center", font=FONT, bbox=LBL_BG)
        draw_dim_v(ax, cp.DSW_X + cp.DSW_W + 20 + 40 * i, z0, sz0, f"{sz0 - z0:.0f}mm", offset=10, fs=6.0, right=True, font=FONT)
    if switches:
        draw_dim_h(ax, X0, cp.DSW_X, z0 - 30, f"{cp.DSW_X - X0:.0f}mm", offset=12, fs=6.0, above=False, font=FONT)
        draw_dim_h(ax, cp.DSW_X, cp.DSW_X + cp.DSW_W, z0 - 30, f"{cp.DSW_W}mm", offset=12, fs=6.0, above=False, font=FONT)

    # dimensions
    draw_dim_h(ax, X0, X1, z1 + 40, f"{BW:.0f}mm", offset=15, fs=6.6, above=True, font=FONT)
    draw_dim_v(ax, X0 - 62, z0, z1, f"{h:.0f}mm", offset=16, fs=6.6, right=False, font=FONT)
    # clamp-row Z dimension (first riser)
    if clamp_zs and risers:
        cz_lo, cz_hi = min(clamp_zs), max(clamp_zs)
        if cz_hi != cz_lo:
            draw_dim_v(ax, X1 + 40, cz_lo, cz_hi, f"{cz_hi - cz_lo:.0f}mm", offset=16, fs=6.2, right=True, font=FONT)

    ax.text((X0 + X1) / 2, z0 - mz - 42, title, ha="center", va="top",
            fontsize=9.5, fontweight="bold", color=C_OUT, zorder=10, **FONT)
    ax.text((X0 + X1) / 2, z0 - mz - 78, subtitle, ha="center", va="top",
            fontsize=6.8, color=C_DIM, zorder=10, **FONT)


def draw_sheet1():
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor(C_BG)
    # three panels, bottom-aligned; near-upper is taller so its axes box is taller
    boxes = [(0.045, 0.20, 0.27, 0.52),
             (0.365, 0.20, 0.27, 0.52),
             (0.685, 0.20, 0.27, 0.72)]
    for spec, box in zip(BOARDS, boxes):
        ax = fig.add_axes(box)
        ax.set_facecolor(C_BG)
        draw_board(ax, spec)

    # header
    fig.text(0.5, 0.955, "PUMP-RUN SUPPORT BOARDS — BOARD ELEVATIONS", ha="center",
             fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.925, "Face-on (looking at the corridor side wall) · each board 18mm ply · X–Z · all dims in mm",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_n = fig.add_axes([0.045, 0.065, 0.91, 0.10]); ax_n.axis("off")
    draw_notes(ax_n, [
        "NOTES:",
        "1. Board = 18mm exterior BC/ACX plywood, cut 399mm wide to fill the post window (X4705–5104); back face flush with the post wall-side face.",
        "2. Each board carried on 4 steel L-brackets — one-piece 1×1×3/16 angle, TEK-screwed to the post inner faces (top + bottom) — see Sheet 2.",
        "3. Risers clamped with cushioned 1/2\" loop clamps (P-clips, McMaster 3225T27) at the marked rows (" + f"{len(cp.SB_FAR_CLAMP_Z)} per riser on the far and near-lower boards; the near-upper board takes 4).",
        "4. Steel tab = L-bracket landing leg (face-on); brackets set 35mm in from each board edge.",
        f"5. Near-upper board: drain-pump switches S-05 / S-03 — McMaster 8002K71 IP68 toggles through the cover of {cp.DSW_W}×{cp.DSW_H}×{cp.DSW_D:.0f}mm-deep McMaster 3831N13 IP68 boxes (cables in through 2 × M20 7310K53 glands in the bottom face), screwed to the ply beside the valve each one works with (S-05 level with BV-02, S-03 level with BV-07).",
    ], 0.0, 1.0, 0.15, fs=7.2, title_fs=7.6, width=1.0, wrap=175, font=FONT)

    ax_tb = fig.add_axes([0.04, 0.008, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="PUMP-RUN SUPPORT DETAIL",
                subtitle="BOARD ELEVATIONS (far / near-lower / near-upper)",
                doc_id="TBS-001 · IBC Plumbing Corridor · #29",
                scale_note="EACH PANEL TO SCALE — ALL DIMS IN mm", height=0.7)
    _save(fig, "support-detail-sheet1.png")


# ─────────────────────────────────────────────────────────────────────────────
def draw_flush_section(ax):
    """L-bracket flush-mount PLAN SECTION (X–Yd, looking down) at one bracket — near-wall corner.

    Shows: post square → screw leg on the post inner X-face → landing leg → 18mm ply seated
    flush with the post wall-side face, with the through-bolt into a back-face tee-nut."""
    # near wall: post inner face (corridor side) at X0; post spans X4654-4704.8 in X, Yd 1046-1096.8.
    # ply back face flush at YD_NEAR (1046); ply corridor face at 1064.
    px1 = X0                    # front-post inner X-face (corridor side of the window)
    px0 = X0 - S                # front-post outer X-face
    yd_back = YD_NEAR           # ply back / post wall-side face
    yd_face = YD_NEAR + EQT     # ply corridor face
    yd_post_far = YD_NEAR + S   # post far Yd face

    ax.set_xlim(px0 - 60, X0 + 180)
    ax.set_ylim(yd_back - 70, yd_post_far + 55)
    ax.set_aspect("equal")
    ax.axis("off")

    # post (50.8 square, section — hatched steel)
    _rect(ax, px0, yd_back, S, S, C_STEEL, ec=C_OUT, lw=1.6, z=3, hatch="////")
    ax.text(px0 + S / 2, yd_back + S / 2, "post\n50.8", ha="center", va="center",
            fontsize=6.4, color="#2A2A2A", zorder=6, **FONT)

    # ply board (18mm), sits in the window (X ≥ X0), back face flush at yd_back
    _rect(ax, px1, yd_back, 150, EQT, C_PLY, ec=C_PLY_E, lw=1.6, z=3)
    ax.text(px1 + 92, yd_back + EQT / 2, "18mm ply", ha="center", va="center",
            fontsize=6.6, color="#5C4A28", zorder=6, **FONT)

    # L-bracket: ONE piece of 1×1×3/16 angle — screw leg on the post inner X-face + landing leg behind the ply
    ax.add_patch(Polygon([(px1, yd_back - LT), (px1 + LL, yd_back - LT), (px1 + LL, yd_back), (px1 + LT, yd_back),
                          (px1 + LT, yd_back - LT + LL), (px1, yd_back - LT + LL)], closed=True,
                         facecolor=C_STEEL_D, edgecolor=C_OUT, linewidth=1.2, zorder=5))

    # fastener (our conventional #30 ply-mount joint, SP1): 1/4-20 FLAT-HEAD machine screw from the
    # landing-leg side → captive pronged TEE-NUT in the ply corridor face.  Screw clamps leg→ply.
    bx = px1 + 26
    # shank through the landing leg + into the ply to the tee-nut barrel
    ax.add_patch(Rectangle((bx - 2.5, yd_back - LT), 5, EQT + LT - 4, facecolor=C_CUSH, edgecolor="none", zorder=8))
    # countersunk flat head, flush in the landing-leg back face (widens to the outer face)
    ax.add_patch(Polygon([(bx - 6, yd_back - LT), (bx + 6, yd_back - LT),
                          (bx + 2.5, yd_back - LT + 4), (bx - 2.5, yd_back - LT + 4)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.6, zorder=9))
    # pronged tee-nut captive in the ply: barrel into the ply + flange on the corridor face + 2 prongs
    ax.add_patch(Rectangle((bx - 3, yd_face - 11), 6, 11, facecolor=C_STEEL_D, edgecolor=C_OUT, lw=0.6, zorder=7))
    ax.add_patch(Rectangle((bx - 9, yd_face), 18, 2.6, facecolor=C_STEEL_D, edgecolor=C_OUT, lw=0.7, zorder=9))
    for pxp in (bx - 7.5, bx + 7.5):
        ax.add_patch(Polygon([(pxp - 1.6, yd_face), (pxp + 1.6, yd_face), (pxp, yd_face - 4.5)],
                             closed=True, facecolor=C_STEEL_D, edgecolor="none", zorder=8))


    # callouts
    leader(ax, px1 + 3, yd_back + EQT - 3, X0 + 120, yd_post_far + 20,
           f"screw leg {LT}mm thick\n(2× #14 TEK to post, SP2)", fs=6.0, color=C_OUT, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, px1 + LL - 4, yd_back - LT + 3, X0 + 120, yd_back - 40,
           f"landing leg {LL}mm\n(ply bolts here, SP1)", fs=6.0, color=C_OUT, ha="left", va="top", font=FONT, bbox=LBL_BG)
    leader(ax, bx, yd_back - LT + 1, px0 - 10, yd_back - 34,
           "1/4-20 flat-head screw\n(countersunk in leg, SP1)", fs=6.0, color=C_CUSH, ha="right", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, bx + 9, yd_face + 1.3, X0 + 132, yd_face + 30,
           "pronged tee-nut\n(captive in ply)", fs=6.0, color=C_STEEL_D, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, X0, yd_back, px0 - 10, yd_post_far + 20,
           "ply back face FLUSH\nwith post wall-side face", fs=6.0, color=C_PLY_E, ha="right", va="center", font=FONT, bbox=LBL_BG)

    draw_dim_v(ax, X0 + 165, yd_back, yd_face, f"{EQT}mm", offset=13, fs=6.2, right=True, font=FONT)
    draw_dim_h(ax, px1, px1 + LL, yd_back - LT - 30, f"{LL}mm", offset=12, fs=6.2, above=False, font=FONT)
    ax.text((px0 + X0 + 120) / 2, yd_post_far + 46, "L-BRACKET FLUSH-MOUNT — PLAN SECTION (near wall; far wall mirrored)",
            ha="center", va="bottom", fontsize=8, fontweight="bold", color=C_OUT, **FONT)


def draw_pclip(ax):
    """P-clip cross-section, drawn with the clip at RIGHT ANGLES to the board (board shown
    horizontal for the detail): cushioned clip around the Ø21 riser, screwed straight down to
    the ply with a #10 wood screw (pipe restraint only)."""
    ax.set_xlim(-42, 96)
    ax.set_ylim(-60, 46)
    ax.set_aspect("equal")
    ax.axis("off")

    # board — horizontal slab, face up (the clip mounts perpendicular to it)
    bx0, bx1, bz0 = -30, 90, -42
    bz1 = bz0 + EQT
    _rect(ax, bx0, bz0, bx1 - bx0, EQT, C_PLY, ec=C_PLY_E, lw=1.4, z=2)
    ax.text(bx1 - 16, bz0 + EQT / 2, "18mm ply", ha="center", va="center", fontsize=6.2, color="#5C4A28", zorder=4, **FONT)

    # riser Ø21 + EPDM cushion, sitting just above the board face
    pcx, pcz = 44, bz1 + RP + 5
    ax.add_patch(Circle((pcx, pcz), RP + 4, facecolor=C_CUSH, edgecolor="none", zorder=3))
    ax.add_patch(Circle((pcx, pcz), RP, facecolor=C_BROWN, edgecolor=C_OUT, lw=1.2, zorder=4))

    # P-clip band wrapping the cushion, one flat foot strap to the LEFT, screwed straight down
    rb = RP + 6.5
    ax.add_patch(Arc((pcx, pcz), 2 * rb, 2 * rb, angle=0, theta1=235, theta2=195, lw=3.0, edgecolor=C_CLIP, zorder=5))
    footx = 10
    band_end_x = pcx - 9.5                                        # the ~235° band end, sitting on the board face
    ax.plot([band_end_x, footx - 3], [bz1 + 2, bz1 + 2], color=C_CLIP, lw=3.0, zorder=5)   # foot strap along the board
    ax.add_patch(Rectangle((footx - 9, bz1 - 1), 18, 4, facecolor=C_CLIP, edgecolor=C_OUT, lw=0.6, zorder=6))  # flat foot on the board

    # fastener: #10 WOOD SCREW into the ply — the P-clip only restrains the pipe (near-zero
    # load), so unlike the weight-bearing L-bracket it needs no captive tee-nut
    tipz = bz0 + 3
    ax.add_patch(Polygon([(footx - 6, bz1 + 3), (footx + 6, bz1 + 3), (footx + 2.5, bz1 - 1), (footx - 2.5, bz1 - 1)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.6, zorder=9))                                   # countersunk head in the foot
    ax.add_patch(Polygon([(footx - 2.6, bz1 - 1), (footx + 2.6, bz1 - 1), (footx + 1.5, tipz + 3), (footx, tipz), (footx - 1.5, tipz + 3)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.5, zorder=7))                                   # tapered threaded shank → point (bites into ply, does NOT pass through)
    for tz in (bz1 - 4, bz1 - 9, bz1 - 14):
        ax.plot([footx - 2.4, footx + 2.4], [tz + 1.3, tz - 1.3], color="white", lw=0.7, zorder=8)                            # thread ticks

    leader(ax, pcx, pcz, pcx + 30, pcz + 26, "Ø21 riser", fs=6.2, color=C_BROWN, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, pcx + RP + 2, pcz - 4, pcx + 34, pcz - 2, "EPDM cushion", fs=6.2, color=C_CUSH, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, pcx - rb, pcz + 4, pcx - 8, pcz + 30, '1/2" loop clamp\n(3225T27)', fs=6.2, color=C_CLIP, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, footx + 2, bz0 + 8, footx - 28, bz0 - 4, "#10 wood screw\n(pipe restraint only —\nno tee-nut needed)", fs=6.0, color=C_CUSH, ha="right", va="center", font=FONT, bbox=LBL_BG)
    ax.text(34, 40, "P-CLIP DETAIL — MOUNTED AT RIGHT ANGLES TO THE BOARD", ha="center", va="bottom", fontsize=8, fontweight="bold", color=C_OUT, **FONT)


def draw_sheet2():
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor(C_BG)

    fig.text(0.5, 0.955, "PUMP-RUN SUPPORT BOARDS — MOUNTING DETAILS", ha="center",
             fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.925, "Flush-mount L-bracket section · P-clip detail · fabrication schedule · all dims in mm",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_sec = fig.add_axes([0.05, 0.42, 0.46, 0.46]); ax_sec.set_facecolor(C_BG)
    draw_flush_section(ax_sec)

    ax_clip = fig.add_axes([0.60, 0.50, 0.34, 0.38]); ax_clip.set_facecolor(C_BG)
    draw_pclip(ax_clip)

    # schedule table
    ax_t = fig.add_axes([0.05, 0.10, 0.52, 0.24]); ax_t.axis("off")
    ax_t.set_xlim(0, 1); ax_t.set_ylim(0, 1)
    rows = [
        ("ITEM", "QTY", "SIZE / MATERIAL"),
        ("Support board", f"{len(BOARDS)}", f"18mm exterior BC/ACX ply, {BW:.0f}mm × ("
         + " / ".join(f"{b[2][1] - b[2][0]:.0f}" for b in BOARDS) + ")mm"),
        ("L-bracket", f"{4 * len(BOARDS)}", f"1×1×3/16in steel angle ({LL}mm leg, {LT}mm thick), {LH}mm long, 4 per board"),
        ("P-clip (cushioned)", "39", '1/2" loop clamp, EPDM-lined (McMaster 3225T27)'),
        ("Board mount screw", "—", "1/4-20 CSK machine screw + captive pronged tee-nut (SP1, board->bracket)"),
        ("P-clip screw", "39", '#10 x 1" wood screw, one per clip (pipe restraint only — no tee-nut)'),
    ]
    y = 0.94
    ax_t.text(0.0, 1.0, "FABRICATION SCHEDULE", fontsize=8.6, fontweight="bold", color=C_OUT, **FONT)
    cols = (0.0, 0.34, 0.44)
    for i, (a, b, c) in enumerate(rows):
        yy = y - i * 0.135
        fw = "bold" if i == 0 else "normal"
        ax_t.text(cols[0], yy, a, fontsize=7.2, fontweight=fw, color=C_OUT, va="top", **FONT)
        ax_t.text(cols[1], yy, b, fontsize=7.2, fontweight=fw, color=C_OUT, va="top", **FONT)
        ax_t.text(cols[2], yy, c, fontsize=7.2, fontweight=fw, color=C_DIM, va="top", **FONT)
        if i == 0:
            ax_t.plot([0.0, 1.0], [yy - 0.055, yy - 0.055], color=C_OUT, lw=0.8)

    ax_nt = fig.add_axes([0.60, 0.14, 0.36, 0.30]); ax_nt.axis("off")
    draw_notes(ax_nt, [
        "NOTES:",
        "1. L-brackets TEK-screwed to the post inner faces (2× #14 self-drilling, SP2; no weld); ply back face seats flush with the post wall-side face.",
        "2. The weight-bearing board->L-bracket mounts use 1/4-20 machine screws into captive tee-nuts (SP1, re-torqueable); the P-clips carry only pipe restraint, so they take a simple #10 wood screw.",
        "3. P-clip cushion (EPDM) isolates the Ø21 riser and takes the pump vibration off the ply.",
        "4. All steel hot-dip galvanized or painted; the splash zone is chloride-free (no 316 needed).",
    ], 0.0, 1.0, 0.10, fs=6.9, title_fs=7.4, width=1.0, wrap=64, font=FONT)

    ax_tb = fig.add_axes([0.04, 0.008, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="PUMP-RUN SUPPORT DETAIL",
                subtitle="FLUSH-MOUNT SECTION + P-CLIP + SCHEDULE",
                doc_id="TBS-001 · IBC Plumbing Corridor · #29",
                scale_note="DETAILS NTS — ALL DIMS IN mm", height=0.7)
    _save(fig, "support-detail-sheet2.png")


if __name__ == "__main__":
    draw_sheet1()
    draw_sheet2()
