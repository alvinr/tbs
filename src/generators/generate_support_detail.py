#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_support_detail.py — pump-run support-board fabrication detail (#29).

The corridor pump risers, the drain runs and the Blue valve-station risers land on four flush 18mm-ply
support boards (far-lower, near-lower, near-upper, far-upper), each recessed in a post window on
steel L-brackets (countersunk thread-cutting screws) and clamped with cushioned P-clips.  The panel-layout elevation shows the
boards EDGE-ON only; this is the dedicated fabrication sheet a shop builds from:

    Sheet 1  BOARD ELEVATIONS   — the four boards, face-on, dimensioned
    Sheet 2  MOUNTING DETAILS   — L-bracket flush-mount section + P-clip detail + schedule
    Sheet 3  P-CLIP SETTING-OUT — every P-clip screw hole, ordinate-dimensioned from each board's datum corner

Every board, bracket, cutout and clip is read from generate_corridor_water_panel.support_board_specs()
— the list the 3D builder support_boards() is built from — so the drawing cannot drift from the model.
check_support_boards() compares that list against the parts.py quantities.
"""
import os
import re
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))

from tbs_constants import SP1_SCREW_L, SMS14_D, SMS14_L, SMS14_HEAD_D, SMS14_HEAD_H
from tbs_constants import LC_3225T27, SIDE_ANGLE_LEG, SP1_HOLE_IN, STEEL_ANGLE_T, SP2_SCREW_D, SP2_SCREW_HEAD_D, SP2_SCREW_HEAD_H, SP2_SCREW_L, SP2_PILOT_D, SP2_CLEAR_D, DIAGRAMS_DIR, DIAGRAM_DPI, FONT, C_OUT, C_DIM, C_STEEL, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE
from tbs_constants import CD_NUT_M5_FLANGE_D, CD_NUT_M5_H, CD_STUD_M5_D, CD_STUD_M5_L, CLIP_STUD_POCKET_D, CLIP_STUD_SEAT, CONTAINER_CORR_VALLEY, CONTAINER_CORR_WEB, CONTAINER_CORRUGATION_DEPTH, CONTAINER_WALL_SHEET_T, FASTENERS, WS8_HEAD_D
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, fmt_mm, fmt_num, fmt_in, fmt_stock, _data_per_pt
from tbs_title_block import title_block
import generate_corridor_water_panel as cp
import corridor_at      # the defined parts' boards: what parts.py buys for

TOTAL_SHEETS = 3
C_BG = "white"

# palette (C_OUT/C_DIM from tbs_constants)
C_STEEL_D = "#6C6E76"
C_PLY = "#D8B78A"
C_PLY_E = "#A9843F"
C_BLUE = C_PIPE_FRESH
C_BROWN = C_PIPE_RECYCLE
C_WASTE = C_PIPE_WASTE
C_FLUID = {"blue": C_BLUE, "brown": C_BROWN, "waste": C_WASTE}
C_CLIP = "#55575E"
C_CUSH = "#2E2E34"
LBL_BG = dict(fc="white", ec="none", alpha=0.85, pad=1)

# ── geometry pulled from the model (no drift) ──────────────────────────────────
X0, X1 = cp.SB_X0, cp.SB_X1                 # post window (post inner faces) — the flush-section datum
EQT = cp.EQT                               # 18mm ply
S = cp.S                                   # 50.8mm post (2×2×0.120 RHS)
RP = cp.RP                                 # 10.5mm  (Ø21 riser)
YD_NEAR, YD_FAR = cp.YD_NEAR, cp.YD_FAR    # corridor side walls
LT, LL, LH = STEEL_ANGLE_T, SIDE_ANGLE_LEG, cp.SB_BRK_H   # 1-1/4×1-1/4×3/16 angle thickness / leg / bracket height
TEK_PER_BRACKET = 2                        # 1/4in flat-head thread-cutting screws per L-bracket (SP2)
BOARDS = cp.support_board_specs()          # the 3D builder's own list — far-lower, near-lower, near-upper, far-upper
SHEET1_ORDER = ("far", "far-upper", "near", "near-upper")   # grouped by wall on Sheet 1


def board_clips(b):
    """Every P-clip on a board: its riser clamp rows, the other clips support_boards() builds, and the run clips."""
    return b["clips"] + b["extra_clips"] + b["run_clips"] + b["valve_clips"]


def board_totals(boards=BOARDS):
    """(boards, L-brackets, P-clips) implied by support_board_specs()."""
    return len(boards), sum(len(b["brackets"]) for b in boards), sum(len(board_clips(b)) for b in boards)


def _washered(b):
    """Clips on a board whose tab stands on nylon spacer washers (the 3D clip builder decides)."""
    return sum("spacer washer" in cp.clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"])
               for c in board_clips(b))


def check_support_boards():
    """Problems where parts.py disagrees with the defined parts' support_board_specs(): board count (corridor-panel-ply-18 spec),
    L-bracket count (pump-support-brackets desc + spec), TEK screws (bracket-tek-screws qty = 2 per bracket),
    the 3225T27 clip packs covering the board clips (pipe-support-clips), and the nylon spacer-washer split
    (clip-spacer-washer spec).  Empty list = in step."""
    import parts
    pk = {p.key: p for p in parts.PARTS}
    boards = corridor_at.support_board_specs()
    n_boards, n_brk, n_clips = board_totals(boards)
    by = {b["side"]: b for b in boards}
    probs = []

    def num(key, field, pat):
        m = re.search(pat, getattr(pk[key], field)) if key in pk else None
        if not m:
            probs.append(f"parts.py {key}.{field}: pattern {pat!r} not found")
        return int(m.group(1)) if m else None

    v = num("corridor-panel-ply-18", "spec", r"(\d+)× pump-run side support boards")
    if v is not None and v != n_boards:
        probs.append(f"corridor-panel-ply-18 spec: {v}× pump-run side boards, model has {n_boards}")
    v = num("pump-support-brackets", "desc", r"^(\d+)× steel L-brackets")
    if v is not None and v != n_brk:
        probs.append(f"pump-support-brackets desc: {v}× L-brackets, model has {n_brk} ({n_boards} boards)")
    v = num("pump-support-brackets", "spec", r"^(\d+)× steel L-brackets")
    if v is not None and v != n_brk:
        probs.append(f"pump-support-brackets spec: {v}× L-brackets, model has {n_brk}")
    v = num("pump-support-brackets", "spec", r"× (\d+) side-panel boards")
    if v is not None and v != n_boards:
        probs.append(f"pump-support-brackets spec: {v} side-panel boards, model has {n_boards}")
    if "bracket-tek-screws" in pk and pk["bracket-tek-screws"].qty != TEK_PER_BRACKET * n_brk:
        probs.append(f"bracket-tek-screws qty {pk['bracket-tek-screws'].qty:g}, model needs {TEK_PER_BRACKET} × {n_brk} = {TEK_PER_BRACKET * n_brk}")
    v = num("bracket-tek-screws", "desc", r"^(\d+)× 1/4in")
    if v is not None and v != TEK_PER_BRACKET * n_brk:
        probs.append(f"bracket-tek-screws desc: {v}×, model needs {TEK_PER_BRACKET * n_brk}")
    clip_pack = num("pipe-support-clips", "desc", r"(\d+)-pack")
    if clip_pack and pk["pipe-support-clips"].qty * clip_pack < n_clips:
        probs.append(f"pipe-support-clips: {pk['pipe-support-clips'].qty:g} × {clip_pack} < the {n_clips} clips on the support boards alone")
    v = num("clip-spacer-washer", "spec", r"far side board \((\d+) clips?\)")
    if v is not None and v != _washered(by["far"]):
        probs.append(f"clip-spacer-washer spec: far side board {v} clips on washers, model has {_washered(by['far'])}")
    v = num("clip-spacer-washer", "spec", r"near / near-upper side boards \((\d+)\)")
    nn = _washered(by["near"]) + _washered(by["near-upper"])
    if v is not None and v != nn:
        probs.append(f"clip-spacer-washer spec: near / near-upper side boards {v} clips on washers, model has {nn}")
    return probs


def _save(fig, filename):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, filename)
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")


def _rect(ax, x, y, w, h, fc, ec=C_OUT, lw=1.4, z=3, hatch=None, ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z, hatch=hatch, linestyle=ls))


# ─────────────────────────────────────────────────────────────────────────────
MX_L, MX_R, MZ_LO, MZ_HI = 200, 200, 250, 170
SIDE_LABEL = {"BV-02 riser (P-05 suction)"}   # low risers labelled from the left, clear of the windows above them   # panel margins around each board (mm)


def _board_outline(ax, box, cutouts, tol=0.5):
    """The ply's true outline: the board rectangle less any span a notch opens onto it, plus each cutout's edges that
    lie inside the board (a notch's open sides are free space, not an edge)."""
    bx0, bx1, z0, z1 = box
    kw = dict(color=C_PLY_E, lw=1.6, zorder=4, solid_capstyle="butt")

    def gaps(lo, hi, spans):
        segs, cur = [], lo
        for s0, s1 in sorted(spans):
            if s0 > cur:
                segs.append((cur, s0))
            cur = max(cur, s1)
        if cur < hi:
            segs.append((cur, hi))
        return segs

    for zc, side in ((z0, "lo"), (z1, "hi")):
        spans = [(a0, a1) for a0, a1, c0, c1 in cutouts if abs((c0 if side == "lo" else c1) - zc) < tol]
        for s0, s1 in gaps(bx0, bx1, spans):
            ax.plot([s0, s1], [zc, zc], **kw)
    for xc, side in ((bx0, "lo"), (bx1, "hi")):
        spans = [(c0, c1) for a0, a1, c0, c1 in cutouts if abs((a0 if side == "lo" else a1) - xc) < tol]
        for s0, s1 in gaps(z0, z1, spans):
            ax.plot([xc, xc], [s0, s1], **kw)
    for a0, a1, c0, c1 in cutouts:
        for (xa, za), (xb, zb), on_edge in (((a0, c0), (a1, c0), abs(c0 - z0) < tol), ((a0, c1), (a1, c1), abs(c1 - z1) < tol),
                                            ((a0, c0), (a0, c1), abs(a0 - bx0) < tol), ((a1, c0), (a1, c1), abs(a1 - bx1) < tol)):
            if not on_edge:
                ax.plot([xa, xb], [za, zb], color=C_PLY_E, lw=1.0, zorder=4, solid_capstyle="butt")


def draw_board(ax, b):
    """One board, face-on (X across, Z up), straight from its spec: ply + routed windows + L-brackets +
    pipe runs + every P-clip, dimensioned."""
    (bx0, bx1), (z0, z1) = b["x"], b["z"]
    bw, h = bx1 - bx0, z1 - z0
    ax.set_xlim(bx0 - MX_L, bx1 + MX_R)
    ax.set_ylim(z0 - MZ_LO, z1 + MZ_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    _rect(ax, bx0, z0, bw, h, C_PLY, ec="none", lw=0, z=2)
    _board_outline(ax, (bx0, bx1, z0, z1), b["cutouts"])
    for a0, a1, c0, c1 in b["cutouts"]:            # routed windows (through)
        _rect(ax, a0, c0, a1 - a0, c1 - c0, C_BG, ec="none", lw=0, z=3)
        ax.text((a0 + a1) / 2, c0 - 6, f"{fmt_num(a1 - a0)}×{fmt_num(c1 - c0)}", ha="center", va="top",
                fontsize=4.8, color=C_PLY_E, zorder=9, bbox=LBL_BG, **FONT)

    for px, xdir, bz in b["brackets"]:             # L-bracket landing legs (steel tabs)
        _rect(ax, px if xdir > 0 else px - LL, bz - LH / 2, LL, LH, C_STEEL, ec=C_STEEL_D, lw=1.2, z=5)

    clips = board_clips(b)
    runs = {}                                     # (vertical, x or z, line) -> [clip]
    for c in clips:
        runs.setdefault((c["vertical"], round(c["x"]) if c["vertical"] else round(c["z"]), c["line"]), []).append(c)
    for (vert, pos, line), cs in runs.items():
        col = C_FLUID[cs[0]["fluid"]]
        if vert:
            lo = max(min(c["z"] for c in cs) - 60, z0 - 8)
            hi = min(max(c["z"] for c in cs) + 60, z1 + 8)
            ax.add_patch(Rectangle((pos - RP, lo), 2 * RP, hi - lo, facecolor=col, edgecolor=C_OUT, linewidth=0.9, zorder=6, alpha=0.92))
        else:
            ax.add_patch(Rectangle((bx0 + 20, pos - RP), bw - 40, 2 * RP, facecolor=col, edgecolor=C_OUT, linewidth=0.9, zorder=6, alpha=0.92))
    for c in clips:
        if c["vertical"]:
            _rect(ax, c["x"] - RP - 5, c["z"] - 8, 2 * RP + 10, 16, C_CLIP, ec=C_OUT, lw=0.8, z=8)
        else:
            _rect(ax, c["x"] - 8, c["z"] - RP - 5, 16, 2 * RP + 10, C_CLIP, ec=C_OUT, lw=0.8, z=8)

    # one callout per line: risers fanned across the top (two tiers), horizontals to the left
    vlines, hlines = {}, {}
    for (vert, pos, line), cs in runs.items():
        (vlines if vert else hlines).setdefault(line, (pos, max(c["z"] for c in cs) if vert else min(c["x"] for c in cs), cs[0]["fluid"]))
    for line in SIDE_LABEL & set(vlines):
        rx, ztop, fl = vlines.pop(line)
        leader(ax, rx - RP, ztop - 40, bx0 - 30, ztop - 40, line.replace(" (", "\n("), fs=6.0, color=C_FLUID[fl],
               ha="right", va="center", font=FONT, bbox=LBL_BG)
    vl = sorted(vlines.items(), key=lambda kv: kv[1][0])
    for i, (line, (rx, ztop, fl)) in enumerate(vl):
        tx = bx0 + (i + 0.5) * bw / len(vl)
        ty = z1 + (55 if i % 2 == 0 else 105)
        leader(ax, rx, min(ztop + 60, z1 + 8), tx, ty, line, fs=6.0, color=C_FLUID[fl], ha="center", va="bottom", font=FONT, bbox=LBL_BG)
    for line, (hz, hx, fl) in sorted(hlines.items(), key=lambda kv: kv[1][0]):
        leader(ax, bx0 + 30, hz, bx0 - 30, hz, line, fs=6.0, color=C_FLUID[fl], ha="right", va="center", font=FONT, bbox=LBL_BG)

    if b["side"] == "near-upper":
        # drain-pump switches (3831N13 box, 8002K71 toggle end-on, 2 M20 glands under), located by their −X / bottom edges
        for i, (pump, slabel) in enumerate((("P-05", "S-05 (P-05 drain switch)"), ("P-03", "S-03 (P-03 drain switch)"))):
            sz0 = cp.DSW_Z0[pump]
            _rect(ax, cp.DSW_X, sz0, cp.DSW_W, cp.DSW_H, "#8A8F94", ec=C_OUT, lw=1.0, z=7)
            ax.add_patch(Circle((cp.DSW_X + cp.DSW_W / 2, sz0 + cp.DSW_H / 2), cp.TOGGLE_BUSH_D / 2, fc="#B8BCC0", ec=C_OUT, lw=0.8, zorder=8))
            ax.add_patch(Circle((cp.DSW_X + cp.DSW_W / 2, sz0 + cp.DSW_H / 2), cp.TOGGLE_D / 2, fc="#C0392B", ec="none", zorder=9))
            for cable in ("line", "load"):
                gx = cp.dsw_gland_x(pump, cable)
                _rect(ax, gx - cp.DSW_GLAND_OD / 2, sz0 - cp.DSW_GLAND_L, cp.DSW_GLAND_OD, cp.DSW_GLAND_L, "#2C2C2C", ec=C_OUT, lw=0.6, z=7)
            leader(ax, cp.DSW_X + cp.DSW_W, sz0 + cp.DSW_H / 2, bx1 + 175, sz0 + cp.DSW_H / 2 + (25 if i else -25), slabel,
                   fs=6.0, color=C_OUT, ha="left", va="center", font=FONT, bbox=LBL_BG)
            draw_dim_v(ax, bx1 + 95 + 45 * i, z0, sz0, f"{fmt_mm(sz0 - z0)}", fs=6.0, right=True, font=FONT)
        draw_dim_h(ax, bx0, cp.DSW_X, z0 - 30, f"{fmt_mm(cp.DSW_X - bx0)}", fs=6.0, above=False, font=FONT)
        draw_dim_h(ax, cp.DSW_X, cp.DSW_X + cp.DSW_W, z0 - 30, f"{fmt_mm(cp.DSW_W)}", fs=6.0, above=False, font=FONT)

    # dimensions: board size + the clip-row span
    draw_dim_h(ax, bx0, bx1, z0 - (80 if b["side"] == "near-upper" else 35), f"{fmt_mm(bw)}", fs=6.6, above=False, font=FONT)
    draw_dim_v(ax, bx0 - 165, z0, z1, f"{fmt_mm(h)}", fs=6.6, right=False, font=FONT)
    czs = [c["z"] for c in clips if c["vertical"]]
    if czs and max(czs) != min(czs):
        draw_dim_v(ax, bx1 + 45, min(czs), max(czs), f"{fmt_mm(max(czs) - min(czs))}", fs=6.2, right=True, font=FONT)

    wall = "film-plane wall" if b["ddir"] < 0 else "walkway wall"
    ax.text((bx0 + bx1) / 2, z0 - 135, f"{b['name'].upper()} BOARD", ha="center", va="top",
            fontsize=9.5, fontweight="bold", color=C_OUT, zorder=10, **FONT)
    ax.text((bx0 + bx1) / 2, z0 - 190, f"{wall} · {len(b['brackets'])} L-brackets · {len(clips)} P-clips", ha="center", va="top",
            fontsize=6.8, color=C_DIM, zorder=10, **FONT)


def draw_sheet1():
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor(C_BG)
    # four panels at ONE scale (each axes box sized to its data range), bottom-aligned, grouped by wall
    by = {b["side"]: b for b in BOARDS}
    order = [by[s] for s in SHEET1_ORDER if s in by] + [b for b in BOARDS if b["side"] not in SHEET1_ORDER]
    spans = [((b["x"][1] - b["x"][0]) + MX_L + MX_R, (b["z"][1] - b["z"][0]) + MZ_LO + MZ_HI) for b in order]
    fw, fh, gap = 20.0, 13.0, 0.015                  # figure inches · gap between panels (figure fraction)
    k = min(fw * (0.96 - gap * (len(order) - 1)) / sum(w for w, _ in spans), fh * 0.64 / max(h for _, h in spans))   # inches per mm
    x = (1 - k * sum(w for w, _ in spans) / fw - gap * (len(order) - 1)) / 2
    for b, (w, h) in zip(order, spans):
        ax = fig.add_axes([x, 0.235, k * w / fw, k * h / fh])
        ax.set_facecolor(C_BG)
        draw_board(ax, b)
        x += k * w / fw + gap

    n_boards, n_brk, n_clips = board_totals()
    fig.text(0.5, 0.955, "PUMP-RUN SUPPORT BOARDS — BOARD ELEVATIONS", ha="center",
             fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.925, f"Face-on (looking at the corridor side wall) · {n_boards} boards, each 18mm ply · X–Z · all dims in mm",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    bw = BOARDS[0]["w"]
    ax_n = fig.add_axes([0.045, 0.08, 0.91, 0.14]); ax_n.axis("off")
    draw_notes(ax_n, [
        "NOTES:",
        f"1. Board = 18mm exterior BC/ACX plywood, cut {fmt_mm(bw)} long to fit between the bracket screw legs in the {fmt_mm(X1 - X0)} post window; back face flush with the post wall-side face. Routed windows (marked W×H) clear the valves and the P-01 → ACC-01 drop; positions on the Plywood Cut Sheets.",
        f"2. {n_brk} steel L-brackets in all — one-piece 1-1/4×1-1/4×3/16in angle, {fmt_mm(LH)} long, screwed (SP2) to the post inner faces, 35mm in from each board edge (the near-lower board's back-post lower bracket sits above its notch; the far-upper board's lower pair sits beside the IBC-2 pallet deck) — see Sheet 2.",
        f"3. {n_clips} cushioned 1/2in loop clamps (P-clips, McMaster 3225T27) at the marked positions — screw holes set out on Sheet 3; pipes are drawn over their clamped length.",
        f"4. Far-upper board: the Blue valve-station risers (BV-12 / BV-13 / BV-16 / BV-17 lanes + the X1 drop), on standoff blocks (two side by side share one block); the X1 fill run rides just over its top edge on {len(by['far-upper']['run_clips'])} flush P-clips." if "far-upper" in by else "4. —",
        f"5. Near-upper board: drain-pump switches S-05 / S-03 — McMaster 8002K71 IP68 toggles through the cover of {cp.DSW_W}×{fmt_num(cp.DSW_H)}×{fmt_mm(cp.DSW_D)}-deep McMaster 3831N13 IP68 boxes (cables in through 2 × M20 7310K53 glands in the bottom face), screwed to the ply beside the valve each one works with (S-05 level with BV-02, S-03 level with BV-07).",
    ], 0.0, 1.0, 0.125, fs=7.0, title_fs=7.6, width=1.0, wrap=240, font=FONT)

    ax_tb = fig.add_axes([0.04, 0.008, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="PUMP-RUN SUPPORT DETAIL",
                subtitle="BOARD ELEVATIONS (" + " / ".join(b["name"] for b in order) + ")",
                doc_id="TBS-001 · IBC Plumbing Corridor · #29",
                scale_note="ALL PANELS ONE SCALE — ALL DIMS IN mm", height=0.7)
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
    ax.text(px0 + 0.74 * S, yd_back + 0.8 * S, "post\n50.8", ha="center", va="center",
            fontsize=6.4, color="#2A2A2A", zorder=6, bbox=LBL_BG, **FONT)

    # ply board (18mm), butts the bracket's screw leg (X ≥ X0 + LT), back face flush at yd_back
    _rect(ax, px1 + LT, yd_back, 150 - LT, EQT, C_PLY, ec=C_PLY_E, lw=1.6, z=3)
    ax.text(px1 + 92, yd_back + EQT / 2, "18mm ply", ha="center", va="center",
            fontsize=6.6, color="#5C4A28", zorder=6, **FONT)

    # L-bracket: ONE piece of 1-1/4×1-1/4×3/16 angle — screw leg on the post inner X-face + landing leg behind the ply
    ax.add_patch(Polygon([(px1, yd_back - LT), (px1 + LL, yd_back - LT), (px1 + LL, yd_back), (px1 + LT, yd_back),
                          (px1 + LT, yd_back - LT + LL), (px1, yd_back - LT + LL)], closed=True,
                         facecolor=C_STEEL_D, edgecolor=C_OUT, linewidth=1.2, zorder=5))

    # SP2: 1/4in flat-head thread-cutting screw through the screw leg into the post wall, head countersunk flush in the leg
    sy = yd_back - LT + LL / 2
    ax.add_patch(Rectangle((px1 + LT - SP2_SCREW_L, sy - SP2_SCREW_D / 2), SP2_SCREW_L - SP2_SCREW_HEAD_H, SP2_SCREW_D,
                           facecolor=C_CUSH, edgecolor=C_OUT, lw=0.5, zorder=9))
    ax.add_patch(Polygon([(px1 + LT, sy - SP2_SCREW_HEAD_D / 2), (px1 + LT, sy + SP2_SCREW_HEAD_D / 2),
                          (px1 + LT - SP2_SCREW_HEAD_H, sy + SP2_SCREW_D / 2), (px1 + LT - SP2_SCREW_HEAD_H, sy - SP2_SCREW_D / 2)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.6, zorder=10))
    # fastener (our conventional #30 ply-mount joint, SP1): M6 FLAT-HEAD (ISO 10642) machine screw from the
    # landing-leg side → captive pronged TEE-NUT in the ply corridor face.  Screw clamps leg→ply.
    bx = px1 + SP1_HOLE_IN                          # from the post face: the tee-nut flange clears the board's end
    # shank through the landing leg + into the ply to the tee-nut barrel
    r6 = 2.5                                        # M6 minor radius
    ax.add_patch(Rectangle((bx - r6, yd_back - LT), 2 * r6, SP1_SCREW_L, facecolor=C_CUSH, edgecolor="none", zorder=8))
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
           f"screw leg {fmt_in(LT)} thick — {TEK_PER_BRACKET}× 1/4in flat-head\nthread-cutting to the post, CSK flush (SP2)", fs=6.0, color=C_OUT, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, px1 + LL - 4, yd_back - LT + 3, X0 + 120, yd_back - 40,
           f"landing leg {fmt_in(LL)}\n(ply bolts here, SP1)", fs=6.0, color=C_OUT, ha="left", va="top", font=FONT, bbox=LBL_BG)
    leader(ax, bx, yd_back - LT + 1, px0 - 10, yd_back - 34,
           f"M6 × {SP1_SCREW_L} flat-head screw\n(countersunk in leg, SP1)", fs=6.0, color=C_CUSH, ha="right", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, bx + 9, yd_face + 1.3, X0 + 132, yd_face + 30,
           "pronged tee-nut\n(captive in ply)", fs=6.0, color=C_STEEL_D, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, X0, yd_back, px0 - 10, yd_post_far + 20,
           "ply back face FLUSH\nwith post wall-side face", fs=6.0, color=C_PLY_E, ha="right", va="center", font=FONT, bbox=LBL_BG)

    draw_dim_v(ax, X0 + 165, yd_back, yd_face, f"{fmt_mm(EQT)}", fs=6.2, right=True, font=FONT)
    draw_dim_h(ax, px1, px1 + LL, yd_back - LT - 30, fmt_stock(LL), fs=6.2, above=False, font=FONT)
    ax.text((px0 + X0 + 120) / 2, yd_post_far + 46, "DETAIL A — L-BRACKET FLUSH-MOUNT — PLAN SECTION (near wall; far wall mirrored)",
            ha="center", va="bottom", fontsize=8, fontweight="bold", color=C_OUT, **FONT)


def draw_pclip(ax):
    """P-clip cross-section, drawn with the clip at RIGHT ANGLES to the board (board shown
    horizontal for the detail): cushioned clip around the Ø21 riser, screwed straight down to
    the ply with a #14 zinc rounded-head sheet-metal screw, no washer (pipe restraint only)."""
    ax.set_xlim(-42, 96)
    ax.set_ylim(-60, 46)
    ax.set_aspect("equal")
    ax.axis("off")

    # board — horizontal slab, face up (the clip mounts perpendicular to it)
    bx0, bx1, bz0 = -30, 90, -42
    bz1 = bz0 + EQT
    _rect(ax, bx0, bz0, bx1 - bx0, EQT, C_PLY, ec=C_PLY_E, lw=1.4, z=2)
    ax.text(bx1 - 16, bz0 + EQT / 2, "18mm ply", ha="center", va="center", fontsize=6.2, color="#5C4A28", zorder=4, **FONT)

    # McMaster 3225T27 per its drawing (LC_3225T27): the band (0.032in) loops the 22.2 EPDM cushion bore to a
    # 28.9 overall height with its loop bottom ON the board face; both band ends run out as a double-layer tab whose
    # 0.266in hole sits 22.2 from the loop CL, 43.1 overall. Nothing enters the ply but the screw.
    LC = LC_3225T27
    CT, Ro = LC["T"], LC["H"] / 2                                   # band thickness · loop outer radius
    pcx, pcz = 44, bz1 + Ro
    hx = pcx - LC["HOLE_C"]                                         # mounting-hole CL
    tab_x0 = pcx - (LC["L"] - Ro)                                   # tab end
    ax.add_patch(Circle((pcx, pcz), Ro - CT, facecolor=C_CUSH, edgecolor="none", zorder=3))                    # EPDM cushion
    ax.add_patch(Circle((pcx, pcz), LC["ID"] / 2, facecolor="white", edgecolor="none", zorder=3.5))           # cushion bore
    ax.add_patch(Circle((pcx, pcz), RP, facecolor=C_BROWN, edgecolor=C_OUT, lw=1.2, zorder=4))                # Ø21 riser
    ax.add_patch(Arc((pcx, pcz), 2 * Ro - CT, 2 * Ro - CT, angle=0, theta1=275, theta2=255, lw=2.0, edgecolor=C_CLIP, zorder=5))
    ax.add_patch(Rectangle((tab_x0, bz1), pcx - tab_x0, 2 * CT, facecolor=C_CLIP, edgecolor=C_OUT, lw=0.5, zorder=6))   # double-layer tab ON the board
    footx = hx

    # fastener: #14 × 3/4in ROUNDED-HEAD sheet-metal screw, zinc (90190A313) — the 0.242in shank fills the 0.266in tab hole, so no washer; pipe
    # restraint only (near-zero load), so no captive tee-nut; 3/4in stays inside the 18mm board
    SCR_D, SCR_HD, SCR_HH, SCR_L = SMS14_D, SMS14_HEAD_D, SMS14_HEAD_H, SMS14_L         # 90190A313: #14, shank 0.242in, head 0.476 × 0.169in, 3/4in long (datasheet)
    ht = bz1 + 2 * CT
    tipz = ht - SCR_L
    ax.add_patch(Polygon([(footx - SCR_HD / 2, ht), (footx + SCR_HD / 2, ht), (footx + SCR_HD / 2, ht + SCR_HH * 0.6),
                          (footx + SCR_HD / 3, ht + SCR_HH), (footx - SCR_HD / 3, ht + SCR_HH), (footx - SCR_HD / 2, ht + SCR_HH * 0.6)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.6, zorder=9))                                   # pan head on the tab
    ax.add_patch(Polygon([(footx - SCR_D / 2, ht), (footx + SCR_D / 2, ht), (footx + SCR_D / 2, tipz + SCR_D),
                          (footx, tipz), (footx - SCR_D / 2, tipz + SCR_D)],
                         closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.5, zorder=7))                                   # threaded shank → point (stays in the ply)
    for tz in (bz1 - SCR_D * 0.6, bz1 - SCR_D * 1.4, bz1 - SCR_D * 2.2):
        ax.plot([footx - SCR_D / 2, footx + SCR_D / 2], [tz + SCR_D / 4, tz - SCR_D / 4], color="white", lw=0.7, zorder=8)   # thread ticks
    draw_dim_h(ax, hx, pcx, pcz + Ro + 4, f"{fmt_mm(LC['HOLE_C'])}", fs=5.8, font=FONT)
    draw_dim_v(ax, pcx + Ro + 6, bz1, bz1 + LC["H"], f"{fmt_mm(LC['H'])}", fs=5.8, font=FONT, right=True)
    rb = Ro
    leader(ax, pcx, pcz, pcx + 30, pcz + 26, "Ø21 riser", fs=6.2, color=C_BROWN, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, pcx + RP + 2, pcz - 4, pcx + 34, pcz - 2, "EPDM cushion", fs=6.2, color=C_CUSH, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, pcx - rb, pcz + 4, pcx - 8, pcz + 30, '1/2" loop clamp\n(3225T27)', fs=6.2, color=C_CLIP, ha="left", va="center", font=FONT, bbox=LBL_BG)
    leader(ax, footx + 2, bz0 + 8, footx - 28, bz0 - 4, "#14 × 3/4in zinc rounded-head sheet-metal screw\nin the 0.266in tab hole, no washer\n(pipe restraint only — no tee-nut)", fs=6.0, color=C_CUSH, ha="right", va="center", font=FONT, bbox=LBL_BG)
    ax.text(34, 40, "DETAIL B — P-CLIP, MOUNTED AT RIGHT ANGLES TO THE BOARD", ha="center", va="bottom", fontsize=8, fontweight="bold", color=C_OUT, **FONT)


def draw_clip_blocks(ax):
    """Details C and D: plan sections through a clip on its block, on a plywood board and on the container's own wall."""
    ax.set_xlim(-60, 190)
    ax.set_ylim(-38, 92)
    ax.set_aspect("equal")
    ax.axis("off")
    LC, spec = LC_3225T27, FASTENERS["90031A205"]
    ro = LC["H"] / 2
    half, reach = cp.CLIP_FOOT / 2, LC["HOLE_C"] + LC["HOLE"] / 2 + 4          # the block either side of the pipe

    def clip(x, y):
        """The clamp and its pipe, the tab on the block's face at y."""
        ax.add_patch(Circle((x, y + ro), ro, facecolor=C_CLIP, edgecolor=C_OUT, lw=0.8, zorder=5))
        ax.add_patch(Circle((x, y + ro), ro - LC["T"], facecolor=C_CUSH, edgecolor="none", zorder=5.1))
        ax.add_patch(Circle((x, y + ro), RP, facecolor=C_BROWN, edgecolor=C_OUT, lw=0.8, zorder=5.2))
        hx = x + LC["HOLE_C"]
        _rect(ax, x, y, LC["L"] - ro, 2 * LC["T"], C_CLIP, lw=0.6, z=6)
        _rect(ax, hx - SMS14_D / 2, y + 2 * LC["T"] - SMS14_L, SMS14_D, SMS14_L, C_CUSH, lw=0.5, z=7)
        _rect(ax, hx - SMS14_HEAD_D / 2, y + 2 * LC["T"], SMS14_HEAD_D, SMS14_HEAD_H, C_CUSH, lw=0.5, z=7)

    def layers(x, depth, first=0):
        _rect(ax, x - half, first, half + reach, depth - first, C_PLY, ec=C_PLY_E, lw=1.2, z=3)
        for k in range(1, int(depth // EQT) + 1):
            if first < k * EQT < depth:
                ax.plot([x - half, x + reach], [k * EQT] * 2, color=C_PLY_E, lw=0.7, zorder=3.5)
    note = dict(fs=5.8, font=FONT, bbox=LBL_BG, va="center")

    x, depth = 0, 34
    _rect(ax, x - 2 * half, -EQT, 2 * (half + reach), EQT, C_PLY, ec=C_PLY_E, lw=1.4, z=2)
    layers(x, depth)
    clip(x, depth)
    ax.add_patch(Polygon([(x - spec["head_d"] / 2, -EQT), (x + spec["head_d"] / 2, -EQT), (x + spec["d"] / 2, -EQT + spec["head_h"]), (x + spec["d"] / 2, spec["L"] - EQT - 4),
                          (x, spec["L"] - EQT), (x - spec["d"] / 2, spec["L"] - EQT - 4), (x - spec["d"] / 2, -EQT + spec["head_h"])], closed=True, facecolor=C_CUSH, edgecolor=C_OUT, lw=0.5, zorder=7))
    ax.text(x + 38, -EQT / 2, "18mm ply", ha="center", va="center", fontsize=5.6, color="#5C4A28", zorder=6, **FONT)
    leader(ax, x, -EQT + 3, x - 26, -30, "#8 × 2in flat-head, from the back", ha="left", color=C_CUSH, **note)
    leader(ax, x - half + 6, EQT / 2, x - half - 9, depth - 9, "block,\nglued", ha="right", color=C_PLY_E, **note)
    draw_dim_v(ax, x + 40, 0, depth, f"{fmt_mm(depth)}", fs=5.6, font=FONT, right=True)
    ax.text(x, 86, "DETAIL C — A CLIP'S BLOCK ON PLY", ha="center", va="center", fontsize=7.4, fontweight="bold", color=C_OUT, **FONT)

    x, depth = 128, 50
    a, web, dip = CONTAINER_CORR_VALLEY / 2, CONTAINER_CORR_WEB, CONTAINER_CORRUGATION_DEPTH - CONTAINER_WALL_SHEET_T
    ax.plot([x - a - web * 0.4, x - a, x + a, x + a + web * 0.4], [-0.8 - dip * 0.4, -0.8, -0.8, -0.8 - dip * 0.4], color=C_OUT, lw=2.6, zorder=2)
    layers(x, depth)
    _rect(ax, x - CLIP_STUD_POCKET_D / 2, CLIP_STUD_SEAT, CLIP_STUD_POCKET_D, EQT - CLIP_STUD_SEAT, C_BG, lw=0.7, z=4)
    _rect(ax, x - CD_STUD_M5_D / 2, 0, CD_STUD_M5_D, CD_STUD_M5_L, C_CUSH, lw=0.5, z=7)
    _rect(ax, x - CD_NUT_M5_FLANGE_D / 2, CLIP_STUD_SEAT, CD_NUT_M5_FLANGE_D, CD_NUT_M5_H, C_CLIP, lw=0.5, z=6)
    clip(x, depth)
    leader(ax, x - 4, CLIP_STUD_SEAT + 3, x - half - 9, 2 * EQT, f"M5 flange nut in a\nØ{CLIP_STUD_POCKET_D} pocket", ha="right", color=C_CUSH, **note)
    leader(ax, x, 1, x - 18, -24, f"M5 × {CD_STUD_M5_L} weld stud on an inner flat", ha="left", color=C_CUSH, **note)
    leader(ax, x + reach - 4, depth - 9, x + reach + 9, depth + 9, "glued on\nover the nut", ha="left", color=C_PLY_E, **note)
    draw_dim_v(ax, x + 36, 0, EQT, f"{fmt_mm(EQT)}", fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, x + 50, 0, depth, f"{fmt_mm(depth)}", fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, x - 26, 0, CLIP_STUD_SEAT, f"{fmt_mm(CLIP_STUD_SEAT)}", fs=5.6, font=FONT, right=False)
    ax.text(x, 86, "DETAIL D — ON THE CONTAINER WALL", ha="center", va="center", fontsize=7.4, fontweight="bold", color=C_OUT, **FONT)


def draw_sheet2():
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor(C_BG)

    fig.text(0.5, 0.955, "PUMP-RUN SUPPORT BOARDS — MOUNTING DETAILS", ha="center",
             fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.925, "Detail A: flush-mount L-bracket section · Detail B: P-clip · Details C, D: a clip's block on ply and on the container wall · fabrication schedule · all dims in mm",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_sec = fig.add_axes([0.05, 0.42, 0.46, 0.46]); ax_sec.set_facecolor(C_BG)
    draw_flush_section(ax_sec)

    ax_clip = fig.add_axes([0.60, 0.53, 0.34, 0.35]); ax_clip.set_facecolor(C_BG)
    draw_pclip(ax_clip)
    ax_blk = fig.add_axes([0.55, 0.265, 0.42, 0.265]); ax_blk.set_facecolor(C_BG)
    draw_clip_blocks(ax_blk)

    # schedule table — every row from support_board_specs()
    n_boards, n_brk, n_clips = board_totals()
    ax_t = fig.add_axes([0.05, 0.08, 0.48, 0.30]); ax_t.axis("off")
    ax_t.set_xlim(0, 1); ax_t.set_ylim(0, 1)
    rows = [("ITEM", "QTY", "SIZE / MATERIAL")]
    for b in BOARDS:
        nw = len(b["cutouts"])
        rows.append((f"Support board — {b['name']}", "1",
                     f"18mm exterior BC/ACX ply, {fmt_mm(b['w'])} × {fmt_mm(b['z'][1] - b['z'][0])}; {len(b['brackets'])} L-brackets, "
                     f"{len(board_clips(b))} P-clips" + (f", {nw} routed window{'s' if nw != 1 else ''}" if nw else "")))
    rows += [
        ("L-bracket", f"{n_brk}", f"{fmt_in(LL).removesuffix('in')}×{fmt_in(LL).removesuffix('in')}×{fmt_in(LT)} steel angle, {fmt_mm(LH)} long"),
        ("Bracket screw", f"{TEK_PER_BRACKET * n_brk}", f"1/4in-20 × 3/4in 82° flat-head thread-cutting (Type F), 410 SS, {TEK_PER_BRACKET} per bracket (SP2)"),
        ("Board mount screw", "—", f"M6 × {SP1_SCREW_L} ISO 10642 flat-head, 18-8 (film-pack share) + captive M6 pronged tee-nut (SP1, board->bracket)"),
        ("P-clip (cushioned)", f"{n_clips}", '1/2" loop clamp, EPDM-lined (McMaster 3225T27)'),
        ("P-clip screw", f"{n_clips}", "#14 × 3/4in zinc rounded-head sheet-metal screw, one per clip, no washer"),
        ("Clip block", f"{sum(cp.sb_block_screw(c) is not None for b in BOARDS for c in board_clips(b))}", "18mm ply offcuts glued to depth, one #8 × 2in flat-head screw each (90031A205)"),
        *((who, str(n), text) for who, n, text in cp.wall_strip_schedule()),
    ]
    y = 0.93
    step = 0.86 / len(rows)
    ax_t.text(0.0, 1.0, "FABRICATION SCHEDULE", fontsize=8.6, fontweight="bold", color=C_OUT, **FONT)
    cols = (0.0, 0.30, 0.37)
    for i, (a, b, c) in enumerate(rows):
        yy = y - i * step
        fw = "bold" if i == 0 else "normal"
        ax_t.text(cols[0], yy, a, fontsize=7.0, fontweight=fw, color=C_OUT, va="top", **FONT)
        ax_t.text(cols[1], yy, b, fontsize=7.0, fontweight=fw, color=C_OUT, va="top", **FONT)
        ax_t.text(cols[2], yy, c, fontsize=7.0, fontweight=fw, color=C_DIM, va="top", **FONT)
        if i == 0:
            ax_t.plot([0.0, 1.0], [yy - step * 0.55, yy - step * 0.55], color=C_OUT, lw=0.8)

    ax_nt = fig.add_axes([0.55, 0.07, 0.42, 0.185]); ax_nt.axis("off")
    draw_notes(ax_nt, [
        "NOTES:",
        f"1. L-brackets screwed to the post inner faces (2× 1/4in-20 410 SS flat-head thread-cutting, Type F, SP2: drill #1 (Ø{SP2_PILOT_D}) through leg + post wall, open the leg to F (Ø{SP2_CLEAR_D}) and countersink 82° flush in the {fmt_in(LT)} leg; no weld); the board butts the screw legs; ply back face seats flush with the post wall-side face.",
        "2. The weight-bearing board->L-bracket mounts use M6 flat-head screws into captive M6 tee-nuts (SP1, re-torqueable); the P-clips carry only pipe restraint, so they take a plain #14 × 3/4in rounded-head sheet-metal screw that fills the 0.266in clamp hole.",
        "3. P-clip cushion (EPDM) isolates the Ø21 riser and takes the pump vibration off the ply.",
        "4. All steel hot-dip galvanized or painted; the splash zone is chloride-free (no 316 needed).",
        "5. Clip blocks: 18mm ply offcuts glued to depth. On a board (Detail C): glued, plus one #8 flat-head from the board's back behind the pipe, before the board is hung: 2in long, or 1-1/4in for a block under 33mm deep. On the container wall (Detail D): the first layer goes on an M5 weld stud on an inner flat, its nut sunk; the rest is glued on over the nut. The wall folds away behind the TAP-01 and BV-05 risers: their first layer is a long strip reaching a flat, on two studs (schedule).",
    ], 0.0, 1.0, 0.075, fs=6.2, title_fs=7.0, width=1.0, wrap=112, font=FONT)

    ax_tb = fig.add_axes([0.04, 0.008, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="PUMP-RUN SUPPORT DETAIL",
                subtitle="FLUSH-MOUNT SECTION + P-CLIP + SCHEDULE",
                doc_id="TBS-001 · IBC Plumbing Corridor · #29",
                scale_note="DETAILS NTS — ALL DIMS IN mm", height=0.7)
    _save(fig, "support-detail-sheet2.png")


# ─────────────────────────────────────────────────────────────────────────────
WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
ORD_FS = 5.6
ORD_X_GAP, ORD_Z_GAP = 28, 28                 # board edge → ordinate tick row / column (mm)
SO_MX_L, SO_MX_R, SO_MZ_LO, SO_MZ_HI = 120, 150, 290, 40   # setting-out panel margins round each board (mm)
ORD_JOG, ORD_TXT = 12, 14                     # ordinate tick jog to its (spread) label · label offset past the tick (mm)
DATUM_TRI_L, DATUM_TRI_H, DATUM_LBL = 24, 14, 30   # datum arrowhead length / half-height · label gap (mm)
SO_DIM_W_DZ, SO_DIM_H_DX, SO_TITLE_DZ, SO_SUB_DZ = 165, 100, 215, 250   # board-size dims + panel title below the board (mm)


def _spread(vals, pitch):
    """Label positions for sorted ordinate values: each at its value, pushed apart to at least `pitch`, the group
    re-centred on its values so a cluster fans both ways."""
    pos = list(vals)
    for _ in range(50):
        moved = False
        groups, cur = [], [0]
        for i in range(1, len(pos)):
            if pos[i] - pos[cur[-1]] < pitch - 1e-6:
                cur.append(i)
            else:
                groups.append(cur); cur = [i]
        groups.append(cur)
        for g in groups:
            if len(g) > 1:
                mid = sum(vals[i] for i in g) / len(g)
                start = mid - pitch * (len(g) - 1) / 2
                for k, i in enumerate(g):
                    if abs(pos[i] - (start + k * pitch)) > 1e-6:
                        pos[i] = start + k * pitch; moved = True
        if not moved:
            break
    return pos


def draw_setting_out(ax, b):
    """One board face-on, black and white: outline, routed windows, every P-clip tab (outline) with its screw hole,
    and ordinate dimensions to each hole from the board's bottom-left corner (X along the bottom, Z up the right)."""
    (bx0, bx1), (z0, z1) = b["x"], b["z"]
    ax.set_xlim(bx0 - SO_MX_L, bx1 + SO_MX_R)
    ax.set_ylim(z0 - SO_MZ_LO, z1 + SO_MZ_HI)
    ax.set_aspect("equal")
    ax.axis("off")
    _board_outline(ax, (bx0, bx1, z0, z1), b["cutouts"])
    for ln in ax.lines:
        ln.set_color(C_OUT)

    holes = []
    for c in board_clips(b):
        hx, hz = cp.sb_clip_hole(c)
        assert bx0 < hx < bx1 and z0 < hz < z1, f"{b['name']}: {c['name']} screw hole ({hx:.1f}, {hz:.1f}) is off the board"
        assert not any(a0 < hx < a1 and c0 < hz < c1 for a0, a1, c0, c1 in b["cutouts"]), f"{c['name']}: hole in a window"
        holes.append((hx, hz))
        if c["vertical"]:
            ax.add_patch(Rectangle((min(c["x"], hx) - 4, c["z"] - LC_3225T27["W"] / 2), abs(hx - c["x"]) + 8, LC_3225T27["W"],
                                   facecolor="none", edgecolor=C_DIM, lw=0.6, zorder=6))
        else:
            ax.add_patch(Rectangle((c["x"] - LC_3225T27["W"] / 2, min(c["z"], hz) - 4), LC_3225T27["W"], abs(hz - c["z"]) + 8,
                                   facecolor="none", edgecolor=C_DIM, lw=0.6, zorder=6))
        ax.add_patch(Circle((hx, hz), LC_3225T27["HOLE"] / 2, facecolor="white", edgecolor=C_OUT, lw=0.9, zorder=8))
        ax.plot([hx - 6, hx + 6], [hz, hz], color=C_OUT, lw=0.4, zorder=9)
        ax.plot([hx, hx], [hz - 6, hz + 6], color=C_OUT, lw=0.4, zorder=9)

    for c in board_clips(b):
        if c["kw"].get("block"):
            u0, u1, w0, w1 = c["kw"]["block"]
            ax.add_patch(Rectangle((u0, w0), u1 - u0, w1 - w0, facecolor="none", edgecolor=C_DIM, lw=0.7, ls=(0, (4, 2)), zorder=5))
        if cp.sb_block_screw(c):
            ax.add_patch(Circle(cp.sb_block_screw(c), WS8_HEAD_D / 2, facecolor="none", edgecolor=C_OUT, lw=0.7, ls=(0, (2, 1.5)), zorder=8))

    pitch = ORD_FS * 1.25 * _data_per_pt(ax)
    # X ordinates along the bottom: one witness line per X, from its highest hole down to the tick row
    xs = sorted({round(h[0], 1) for h in holes})
    ty = z0 - ORD_X_GAP
    for x, lx in zip(xs, _spread(xs, pitch)):
        ax.plot([x, x], [max(h[1] for h in holes if round(h[0], 1) == x), ty], **WIT)
        ax.plot([x, lx], [ty, ty - ORD_JOG], color=C_DIM, lw=0.5, zorder=7)
        ax.text(lx, ty - ORD_TXT, fmt_mm(x - bx0), rotation=90, ha="center", va="top", fontsize=ORD_FS, color=C_OUT, zorder=10, **FONT)
    # Z ordinates up the right: one witness line per Z, from its left-most hole out to the tick column
    zs = sorted({round(h[1], 1) for h in holes})
    tx = bx1 + ORD_Z_GAP
    for z, lz in zip(zs, _spread(zs, pitch)):
        ax.plot([min(h[0] for h in holes if round(h[1], 1) == z), tx], [z, z], **WIT)
        ax.plot([tx, tx + ORD_JOG], [z, lz], color=C_DIM, lw=0.5, zorder=7)
        ax.text(tx + ORD_TXT, lz, fmt_mm(z - z0), ha="left", va="center", fontsize=ORD_FS, color=C_OUT, zorder=10, **FONT)
    # datum: the board's bottom-left corner = 0, 0
    ax.add_patch(Polygon([(bx0, z0), (bx0 - DATUM_TRI_L, z0 - DATUM_TRI_H), (bx0 - DATUM_TRI_L, z0 + DATUM_TRI_H)], closed=True, facecolor=C_OUT, edgecolor="none", zorder=9))
    ax.text(bx0 - DATUM_LBL, z0, "DATUM\n0, 0", ha="right", va="center", fontsize=5.8, fontweight="bold", color=C_OUT, zorder=10, **FONT)
    draw_dim_h(ax, bx0, bx1, z0 - SO_DIM_W_DZ, f"{fmt_mm(bx1 - bx0)}", fs=6.4, above=False, font=FONT)
    draw_dim_v(ax, bx0 - SO_DIM_H_DX, z0, z1, f"{fmt_mm(z1 - z0)}", fs=6.4, right=False, font=FONT)
    ax.text((bx0 + bx1) / 2, z0 - SO_TITLE_DZ, f"{b['name'].upper()} BOARD", ha="center", va="top",
            fontsize=9.5, fontweight="bold", color=C_OUT, zorder=10, **FONT)
    ax.text((bx0 + bx1) / 2, z0 - SO_SUB_DZ, f"{len(holes)} P-clip screw holes", ha="center", va="top",
            fontsize=6.8, color=C_DIM, zorder=10, **FONT)


def draw_sheet3():
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor(C_BG)
    by = {b["side"]: b for b in BOARDS}
    order = [by[s] for s in SHEET1_ORDER if s in by] + [b for b in BOARDS if b["side"] not in SHEET1_ORDER]
    spans = [((b["x"][1] - b["x"][0]) + SO_MX_L + SO_MX_R, (b["z"][1] - b["z"][0]) + SO_MZ_LO + SO_MZ_HI) for b in order]
    fw, fh, gap = 20.0, 13.0, 0.02
    k = min(fw * (0.96 - gap * (len(order) - 1)) / sum(w for w, _ in spans), fh * 0.68 / max(h for _, h in spans))
    x = (1 - k * sum(w for w, _ in spans) / fw - gap * (len(order) - 1)) / 2
    for b, (w, h) in zip(order, spans):
        ax = fig.add_axes([x, 0.215, k * w / fw, k * h / fh])
        ax.set_facecolor(C_BG)
        draw_setting_out(ax, b)
        x += k * w / fw + gap

    n_boards, n_brk, n_clips = board_totals()
    fig.text(0.5, 0.955, "PUMP-RUN SUPPORT BOARDS — P-CLIP SETTING-OUT", ha="center",
             fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.925, f"Face-on (looking at the corridor side wall), as Sheet 1 · {n_clips} P-clip screw holes on {n_boards} boards · ordinates from each board's bottom-left corner · all dims in mm",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)
    ax_n = fig.add_axes([0.045, 0.075, 0.91, 0.12]); ax_n.axis("off")
    draw_notes(ax_n, [
        "NOTES:",
        "1. Each ⊕ is a P-clip screw hole (the clamp tab's hole center); the thin outline is the clamp tab. X ordinates read along the bottom, Z ordinates up the right, both from the DATUM corner (board bottom-left, face-on).",
        f"2. Mark out on the board's corridor face before it goes in; screw each clamp with one #14 × 3/4in rounded-head sheet-metal screw (Sheet 2). Where a pipe stands off the face, the tab lands on a ply-offcut block or nylon washers (Sheet 2, Detail B) — the hole position is unchanged. Dashed outline = one block carrying two clips, their tabs turned apart. Small dashed circle = the block's own #8 × 2in screw from the board's back: on the pipe's line, level with the clip's hole, or midway on a shared block (Sheet 2, Detail C).",
        "3. Positions are the 3D model's own clip list (support_board_specs), so this sheet, Sheet 1 and the model cannot disagree.",
    ], 0.0, 1.0, 0.18, fs=7.0, title_fs=7.6, width=1.0, wrap=240, font=FONT)
    ax_tb = fig.add_axes([0.04, 0.008, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 3 OF {TOTAL_SHEETS}",
                drawing_title="PUMP-RUN SUPPORT DETAIL",
                subtitle="P-CLIP SETTING-OUT (" + " / ".join(b["name"] for b in order) + ")",
                doc_id="TBS-001 · IBC Plumbing Corridor · #29",
                scale_note="ALL PANELS ONE SCALE — ALL DIMS IN mm", height=0.7)
    _save(fig, "support-detail-sheet3.png")


if __name__ == "__main__":
    if "--check" in sys.argv:
        problems = check_support_boards()
        print("\n".join(problems) if problems else "support boards: parts.py in step")
        sys.exit(1 if problems else 0)
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
