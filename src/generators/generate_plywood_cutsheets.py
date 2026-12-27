#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_plywood_cutsheets.py — the ONE plywood cut-sheet / nesting drawing for TBS-001.

Plywood is used in many subsystems (IBC-corridor plumbing panel, pump-mount shirt, pinhole-wall
filter-skid backing, the EP electrical backboard, the hinged panel's Fan-B mount band + pull-out
corner apron (base + strips + lip battens B1 + strip battens B2), and the chem-prep shelf). Each consumer sheet used to cut its own ad-hoc rectangle;
this generator is the SINGLE cut-sheet the buyer/fabricator works from — every plywood part in one
schedule + nesting layout, grouped by grade + thickness so same-stock parts nest on one sheet.

SINGLE SOURCE: the cut dimensions come from `tbs_constants` wherever the piece is geometry-driven
(pinhole panel width, apron widths/heights from the floor gap, chem-shelf) and are literals only where
the spec fixes them (EP backboard, pump-mount shirt, side boards, Fan-B band, cooler base). Cost /
supplier / SKU stay single-sourced in `parts.py` (cross-referenced by the `key` column). So the cut
figures can't drift from the geometry, and the money can't drift from the registry.

    python3 src/generators/generate_plywood_cutsheets.py     # → docs/assets/plywood-cutsheets-sheet1/2/3.png
"""
import os
import sys
import textwrap

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, ConnectionPatch, Rectangle

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cad"))
from tbs_constants import DIAGRAMS_DIR, DIAGRAM_DPI, FONT, C_OUT, C_DIM, C_WOOD
from ply_cut import (BADGE_MASK, BADGE_R, BANDS, CUTOUTS, CUT_MARGIN, C_CUT, C_STOCK, C_STUB, GROUPS, INF, OPT_TOTAL, PACKED, _BINS, _DERIVED, _E,
                     _SHEET_LETTERS, _group_pieces, _is_fixed, _letter_span, cut_plan)  # noqa: E402
from tbs_drawing import draw_notes, draw_dim_h, draw_dim_v, leader, fmt_num   # noqa: E402
from tbs_title_block import title_block                        # noqa: E402

TOTAL_SHEETS = 3
C_BG = "white"
def _save(fig, fname, tight=True):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, fname)
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches="tight" if tight else None, facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")


def _d(v):
    """format a mm value, tagging ᴰ if it derives from a constant."""
    return f"{fmt_num(v)}ᴰ" if v in _DERIVED else fmt_num(v)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — PLYWOOD SCHEDULE (one row per cut piece; grouped by stock)
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet1():
    fig = plt.figure(figsize=(20, 14))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.88])
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 98, "PLYWOOD SCHEDULE — ALL SUBSYSTEMS", ha="center", fontsize=14,
            fontweight="bold", color=C_OUT, **FONT)
    ax.text(50, 95.3, "one cut list, grouped by grade + thickness · ᴰ = dimension derived from a "
            "tbs_constants value (cannot drift) · cost/SKU per parts.py key",
            ha="center", fontsize=8, color=C_DIM, **FONT)

    # columns
    CX = {"grp": 2, "piece": 8, "wh": 41, "qty": 55, "where": 60}
    HDR_Y = 91
    ax.text(CX["grp"], HDR_Y, "SHEET", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["piece"], HDR_Y, "CUT PIECE", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["wh"], HDR_Y, "W × H (mm)", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["qty"], HDR_Y, "QTY", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["where"], HDR_Y, "WHERE USED", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.plot([1, 99], [HDR_Y - 0.9, HDR_Y - 0.9], color=C_OUT, lw=1.1)

    y = HDR_Y - 2.6
    n_rows = sum(1 + sum(len(p["pieces"]) + 0.85 for p in g["parts"]) for g in GROUPS)
    ROW = min(1.95, (y - 31) / n_rows)          # shrink the pitch so the last row stays above the notes box
    for g in GROUPS:
        # group band
        ax.plot([1, 99], [y + 1.1, y + 1.1], color=C_DIM, lw=0.5)
        span = _letter_span(g["gid"])
        ax.text(CX["grp"], y, span, fontsize=9, fontweight="bold", color=C_OUT, **FONT)
        opt = len(_BINS[g["gid"]])
        npieces = len(_group_pieces(g))
        ax.text(CX["piece"], y, f"{g['grade']}  ·  {g['sku']}  ·  "
                f"{npieces} pieces → sheet{'s' if opt != 1 else ''} {span} "
                f"({opt}× {g['stock'][0]}×{g['stock'][1]})",
                fontsize=7.4, fontweight="bold", color=C_DIM, **FONT)
        y -= ROW
        for p in g["parts"]:
            for (label, w, h, q, where) in p["pieces"]:
                ax.text(CX["piece"], y, label, fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["wh"], y, f"{_d(w)} × {_d(h)}", fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["qty"], y, f"{q}", fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["where"], y, (where[:52] + "…") if len(where) > 53 else where,
                        fontsize=6.8, color=C_DIM, **FONT)
                ax.text(CX["piece"] - 3.4, y, f"({p['key']})" if False else "", fontsize=5, color=C_DIM, **FONT)
                y -= ROW
            # parts.py key line (cost/supplier source)
            ax.text(CX["piece"], y + ROW * 0.02, f"        └ parts.py: {p['key']}",
                    fontsize=6.0, color="#7A7A7A", **FONT)
            y -= ROW * 0.85

    draw_notes(ax, [
        "READ THIS SHEET:",
        f"• Buy the sheet count in each group band — {OPT_TOTAL} stock sheets total. Pieces from different subsystems share a sheet within one grade+thickness; you can't cut across grades.",
        "• ᴰ dims derive from tbs_constants and update with the geometry; plain dims are spec/report literals. Cost, supplier and SKU live in parts.py (the key on each part's └ line).",
        "• The optimized cut LAYOUT (which pieces nest on each sheet) is Sheet 2. Fabrication detail for a piece (hole positions, edge seal, hinge line) stays on its owning subsystem sheet.",
    ], 2, 27, spacing=2.6, fs=7.2, title_fs=8.0, width=96, wrap=150,
       color=C_OUT, title_color=C_OUT, border_color=C_DIM, font=FONT)

    ax_tb = fig.add_axes([0.03, 0.012, 0.94, 0.055])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle="PLYWOOD SCHEDULE — ALL SUBSYSTEMS",
                scale_note="SCHEDULE · ALL DIMS IN mm", doc_id="TBS-001 · Plywood Cut Sheets",
                height=0.92)
    _save(fig, "plywood-cutsheets-sheet1.png", tight=False)


# ── Sheet-2 label helpers (measure real text extents so a label wraps to fit its box, else leads out) ──
_LBL_FS = 7.0              # in-box piece name
_DIM_FS = 6.5              # in-box W×H
_LEAD_FS = 7.0             # leader callout (name + W×H)
_BADGE_FS = 6.0            # cut-order number
_LBL_SHRINK = (1.0, 0.93, 0.86)   # in-box label font steps (7 → 6pt floor) when badges hem it in
_HEAD_FS, _SUB_FS = 11.0, 7.5
LEAD_WRAP = 20             # characters per leader-callout line (keeps the label column narrow)
LEAD_STUB_PT = 10          # leader run from the sheet edge out to its label column
LEAD_GAP_LINES = 1.0       # clear space between stacked leader callouts, in callout lines
SHEET_GAP_PT = 22          # clear space between a sheet (or its label column) and the next sheet
ROW_GAP_PT = 28            # clear space between rows of sheets
_PAD_PT = 6                # breathing room inside a box before a label is deemed not to fit
INF_COST = 1e9             # a leader crossing another leader outweighs any amount of leader length
BADGE_HIT_MM = 250         # a leader through a badge or cut-out costs as much as this much extra drop


def _txt_wh(renderer, s, fs):
    w, h, _dsc = renderer.get_text_width_height_descent(s, FontProperties(family="monospace", size=fs), False)
    return w, h


def _block_wh(renderer, text, fs, linespacing=1.3):
    lines = text.split("\n")
    lh = _txt_wh(renderer, "Ag", fs)[1]
    return max(_txt_wh(renderer, ln, fs)[0] for ln in lines), lh * (1 + linespacing * (len(lines) - 1))


def _wrap_fit(renderer, label, fs, avail_line_px, avail_stack_px, extra_lines=1):
    """Fewest-line wrap of `label` whose widest line fits `avail_line_px` and whose stack
    (lines + extra_lines for the dims) fits `avail_stack_px`. None if it can't fit at all."""
    pad = renderer.points_to_pixels(_PAD_PT)
    aw, ah = avail_line_px - pad, avail_stack_px - pad
    if aw < 14 or ah < 14:
        return None
    lh = _txt_wh(renderer, "Ag", fs)[1] * 1.35
    chosen = None
    for ncols in range(4, len(label) + 1):
        lines = textwrap.wrap(label, ncols) or [label]
        if max(_txt_wh(renderer, ln, fs)[0] for ln in lines) <= aw:
            chosen = lines                                     # keep the widest (fewest-line) fit
    if chosen is None or (len(chosen) + extra_lines) * lh > ah:
        return None
    return chosen


def _label_plan(renderer, pl, mm_px):
    """Split one sheet's pieces at a scale of `mm_px` (mm per px) into in-box labels and leader callouts."""
    inside, leads = [], []
    for (x, yb, w, h, label, rot) in pl:
        short = ("↻ " if rot else "") + label.split(" (")[0]
        dims = f"{fmt_num(w)}×{fmt_num(h)}"
        rotate = h > w * 1.5
        bw, bh = w / mm_px, h / mm_px
        lines = _wrap_fit(renderer, short, _LBL_FS, bh if rotate else bw, bw if rotate else bh)
        if lines is None:
            leads.append((x + w, yb, h, "\n".join(textwrap.wrap(short, LEAD_WRAP, break_on_hyphens=False) + [dims])))
        else:
            inside.append((x, yb, w, h, lines, dims, rotate))
    return inside, leads


def _seg_hits(rect, p, q):
    """True if segment p→q passes through rect (x0, y0, x1, y1) — Liang–Barsky clip."""
    (x0, y0, x1, y1), (px, py), (dx, dy) = rect, p, (q[0] - p[0], q[1] - p[1])
    t0, t1 = 0.0, 1.0
    for d, lo, hi, v in ((dx, x0, x1, px), (dy, y0, y1, py)):
        if d == 0:
            if not lo <= v <= hi:
                return False
            continue
        a, b = sorted(((lo - v) / d, (hi - v) / d))
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1:
            return False
    return True


def _clash(rect, rects, segs):
    """How badly `rect` is blocked: summed overlap area with `rects` plus a full-area penalty per crossing segment."""
    x0, y0, x1, y1 = rect
    area = sum(max(0, min(x1, a1) - max(x0, a0)) * max(0, min(y1, b1) - max(y0, b0)) for a0, b0, a1, b1 in rects)
    return area + sum((x1 - x0) * (y1 - y0) for p, q in segs if _seg_hits(rect, p, q))


def _slide_spot(box, bw, bh, rects, segs):
    """(clash, cx, cy) for a bw×bh label inside piece `box`: the clearest spot, nearest the piece center first."""
    x, y, w, h = box
    sx, sy = max(0, w - bw), max(0, h - bh)
    steps = (0, 0.08, -0.08, 0.16, -0.16, 0.25, -0.25, 0.33, -0.33, 0.42, -0.42, 0.5, -0.5)
    cands = sorted(((fx, fy) for fx in steps for fy in steps), key=lambda f: abs(f[0] * sx) + abs(f[1] * sy))
    best = None
    for fx, fy in cands:
        cx, cy = x + w / 2 + fx * sx, y + h / 2 + fy * sy
        c = _clash((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), rects, segs)
        if best is None or c < best[0]:
            best = (c, cx, cy)
        if c == 0:
            break
    return best


def _crosses(p1, p2, q1, q2):
    o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, q1) * o(p1, p2, q2) < 0 and o(q1, q2, p1) * o(q1, q2, p2) < 0


def _stack_leaders(stack, lx, gap, rects):
    """Stack leader labels down the column at `lx`: each level with its piece where it can be, the tip slid along the
    piece's edge to miss the badges, and the label order shuffled until no leader crosses another."""
    def place(order):
        out, prev, cost = [], INF, 0
        for tipx, yb, h, txt, half in order:
            best = None
            for f in (0.5, 0.3, 0.7, 0.15, 0.85, 0.05, 0.95):
                tip = (tipx, yb + f * h)
                ly = min(tip[1], prev - half)
                on_tip = sum(_seg_hits(b, tip, tip) for b in rects)
                hits = sum(_seg_hits(b, tip, (lx, ly)) for b in rects) - on_tip
                c = (hits + on_tip / 2) * BADGE_HIT_MM + (tip[1] - ly)
                if best is None or c < best[0]:
                    best = (c, tip, ly)
            c, tip, ly = best
            prev = ly - half - gap
            cost += c + sum(_crosses(tip, (lx, ly), t, (lx, y)) for t, y, _ in out) * INF_COST
            out.append((tip, ly, txt))
        return cost, out
    order = sorted(stack, key=lambda t: -(t[1] + t[2] / 2))
    cost, out = place(order)
    improved = True
    while improved:                                             # move any one label to any other slot while it helps
        improved = False
        for i in range(len(order)):
            for j in range(len(order)):
                rest = order[:i] + order[i + 1:]
                trial = rest[:j] + [order[i]] + rest[j:]
                c, o = place(trial)
                if c < cost:
                    order, cost, out, improved = trial, c, o, True
    return out


def _layout(renderer, sheets, mm_px, nrows, pt_px):
    """Lay the sheets out in `nrows` rows at `mm_px`, each followed by its leader-label column;
    returns (width, height, header band, origins, label plans), all in mm."""
    pt_mm = pt_px * mm_px
    plans = [_label_plan(renderer, s[3], mm_px) for s in sheets]
    col_mm = [(LEAD_STUB_PT * pt_mm + max(_block_wh(renderer, t, _LEAD_FS)[0] for *_box, t in leads) * mm_px)
              if leads else 0 for _inside, leads in plans]
    head_mm = (_HEAD_FS + _SUB_FS) * 1.6 * pt_mm
    per_row = -(-len(sheets) // nrows)
    row_h = max(s[2][1] for s in sheets) + head_mm
    origins, width = [], 0
    for i, s in enumerate(sheets):
        if i % per_row == 0:
            x = 0
        origins.append((x, -(i // per_row) * (row_h + ROW_GAP_PT * pt_mm)))
        x += s[2][0] + col_mm[i] + SHEET_GAP_PT * pt_mm
        width = max(width, x)
    height = nrows * row_h + (nrows - 1) * ROW_GAP_PT * pt_mm
    return width, height, head_mm, origins, plans


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — OPTIMIZED NESTING (bin-packed stock sheets, pieces mixed across subsystems)
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet2():
    fig = plt.figure(figsize=(22, 9))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.035, 0.11, 0.93, 0.82])
    ax.set_facecolor(C_BG)
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")

    # every physical sheet, in group order, with its sequential buyer letter (A, B, C…)
    #    — the detailed band drawn as ONE offcut, its own cuts left to Sheet 3
    sheets = []
    for g, bins in PACKED:
        letters = _SHEET_LETTERS[g["gid"]]
        for i, pl in enumerate(bins):
            shown, skip = pl, set()
            for b_letter, _g, _pl, (x0, y0, x1, y1), pcs, band_cuts, name in BANDS:
                if b_letter == letters[i]:
                    label = f"Band {name}: {len(pcs)} pieces, see Sheet 3"
                    shown = [p for p in shown if p not in pcs] + [(x0, y0, x1 - x0, y1 - y0, label, False)]
                    skip |= {n for n, _sg in band_cuts}
            sheets.append((letters[i], g["thick"], g["stock"], shown, (pl, skip)))

    # 1) scale: the largest that fits the axes — the label columns are sized in points, so iterate to a fixed point,
    #    and take the row count (1–3) that gives the biggest drawing
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    pt_px = fig.dpi / 72
    ax_w, ax_h = ax.bbox.width, ax.bbox.height
    best = None
    for nrows in range(1, min(3, len(sheets)) + 1):
        mm_px = sum(s[2][0] for s in sheets) / ax_w
        for _ in range(8):
            width, height, head_mm, origins, plans = _layout(r, sheets, mm_px, nrows, pt_px)
            fit = max(width / ax_w, height / ax_h)
            if abs(fit - mm_px) < 1e-3 * mm_px:
                break
            mm_px = fit
        if best is None or mm_px < best[0]:
            best = (mm_px, width, height, head_mm, origins, plans)
    mm_px, width, height, head_mm, origins, plans = best
    pt_mm = pt_px * mm_px
    top = max(s[2][1] for s in sheets) + head_mm
    xl = (width - ax_w * mm_px) / 2 - SHEET_GAP_PT * pt_mm / 2
    yt = top + (ax_h * mm_px - height) / 2
    ax.set_xlim(xl, xl + ax_w * mm_px)
    ax.set_ylim(yt - ax_h * mm_px, yt)

    # 2) grounds + piece rectangles + guillotine cut lines + sheet headers
    total_cuts = 0
    obstacles = []                                              # per sheet: badge + cut-out boxes an in-box label must dodge
    for (letter, thick, stock, pl, (pl_cut, skip)), (ox, oy) in zip(sheets, origins):
        w0, h0 = stock
        rects = []
        obstacles.append(rects)
        used = sum(w * h for (_x, _y, w, h, _l, _r) in pl)
        util = 100 * used / (w0 * h0)
        ncuts, segs = cut_plan(w0, h0, pl_cut)
        total_cuts += ncuts
        ax.add_patch(Rectangle((ox, oy), w0, h0, fc=C_STOCK, ec=C_OUT, lw=1.6, zorder=2))
        for (x, yb, w, h, label, rot) in pl:
            fc = C_STUB if _is_fixed(label) else C_WOOD
            ax.add_patch(Rectangle((ox + x, oy + yb), w, h, fc=fc, ec=C_OUT, lw=1.0, zorder=3))
            for u0, u1, v0, v1 in CUTOUTS.get(label, ()):          # routed valve windows (white = removed)
                cx0, cy0, cw, ch = (v0, u0, v1 - v0, u1 - u0) if rot else (u0, v0, u1 - u0, v1 - v0)
                ax.add_patch(Rectangle((ox + x + cx0, oy + yb + cy0), cw, ch, fc=C_STOCK, ec=C_OUT, lw=0.7,
                                       ls=(0, (3, 1.5)), zorder=4))
                rects.append((ox + x + cx0, oy + yb + cy0, ox + x + cx0 + cw, oy + yb + cy0 + ch))
        placed_badges = []                                      # nudge a badge off any already placed on this sheet
        for n, (sx0, sy0, sx1, sy1) in enumerate(segs, 1):      # guillotine saw cuts, in cut order
            if n in skip:
                continue
            ax.plot([ox + sx0, ox + sx1], [oy + sy0, oy + sy1], color=C_CUT, lw=0.9,
                    ls=(0, (5, 2)), zorder=6)
            vert = abs(sx1 - sx0) < 1                            # slide the badge ALONG its own cut (stays on-sheet)
            lo, hi = (min(sy0, sy1), max(sy0, sy1)) if vert else (min(sx0, sx1), max(sx0, sx1))
            cands = [lo + f * (hi - lo) for f in (0.5, 0.35, 0.65, 0.22, 0.78, 0.1, 0.9, 0.04, 0.96)]
            spots = [(ox + sx0, oy + c) if vert else (ox + c, oy + sy0) for c in cands]
            off = 2 * BADGE_R + 6                                # second tier: just beside the cut, still on its line's side
            spots += [(sx + d, sy) if vert else (sx, sy + d) for sx, sy in spots[:3] for d in (off, -off)]
            end = BADGE_R + 6                                    # third tier: just past either end, on the cut's own line
            spots += [(ox + sx0, oy + v) if vert else (ox + v, oy + sy0) for v in (lo - end, hi + end)
                      if 0 <= v <= (h0 if vert else w0)]
            gap = lambda s: min(((s[0] - px) ** 2 + (s[1] - py) ** 2 for px, py in placed_badges), default=INF)
            bx, by = next((s for s in spots if gap(s) > (2 * BADGE_R + 8) ** 2), max(spots, key=gap))
            placed_badges.append((bx, by))
            rects.append((bx - BADGE_R, by - BADGE_R, bx + BADGE_R, by + BADGE_R))
            ax.add_patch(Circle((bx, by), BADGE_R, fc="white", ec=C_CUT, lw=0.8, zorder=7))
            ax.text(bx, by, str(n), ha="center", va="center", fontsize=_BADGE_FS,
                    fontweight="bold", color=C_CUT, zorder=8, bbox=BADGE_MASK, **FONT)
        sub_y = oy + h0 + _SUB_FS * 0.6 * pt_mm
        ax.text(ox + w0 / 2, sub_y, f"{thick}mm · {w0}×{h0} · {util:.0f}% used · {ncuts} cuts",
                ha="center", va="bottom", fontsize=_SUB_FS, color=C_DIM, **FONT)
        ax.text(ox + w0 / 2, sub_y + _SUB_FS * 1.5 * pt_mm, f"SHEET {letter}", ha="center", va="bottom",
                fontsize=_HEAD_FS, fontweight="bold", color=C_OUT, **FONT)

    # 3) piece labels — leaders first (to the sheet's label column), then the in-box labels slid clear of the
    #    badges, the routed cut-outs and those leader lines
    lh = _txt_wh(r, "Ag", _LBL_FS)[1] * 1.3 * mm_px
    for (letter, thick, stock, _pl, _cut), (ox, oy), (inside, leads), rects in zip(sheets, origins, plans, obstacles):
        w0, h0 = stock
        lx = ox + w0 + LEAD_STUB_PT * pt_mm
        stack = [(ox + tipx, oy + yb, h, txt, _block_wh(r, txt, _LEAD_FS)[1] * mm_px / 2) for tipx, yb, h, txt in leads]
        segs = []
        for tip, ly, txt in _stack_leaders(stack, lx, _LEAD_FS * LEAD_GAP_LINES * pt_mm, rects):
            segs.append((tip, (lx, ly)))
            leader(ax, *tip, lx, ly, txt, fs=_LEAD_FS, color=C_OUT, ha="left",
                   va="center", arrow_style="-", lw=0.6, font=FONT, relpos=(0, 0.5))
        for (x, yb, w, h, lines, dims, rotate) in inside:
            body = "\n".join(lines)
            pad = _PAD_PT * pt_mm
            for k in _LBL_SHRINK:                               # a label boxed in by badges steps its font down
                lfs, dfs = _LBL_FS * k, _DIM_FS * k
                tw = max(_block_wh(r, body, lfs)[0], _txt_wh(r, dims, dfs)[0]) * mm_px + pad
                body_h, dims_h = len(lines) * lh * k, lh * k * _DIM_FS / _LBL_FS
                th = body_h + dims_h + pad
                c, cx, cy = _slide_spot((ox + x, oy + yb, w, h), th if rotate else tw, tw if rotate else th, rects, segs)
                if c == 0:
                    break
            split = (body_h - dims_h) / 2                       # name block above the split, W×H line below it
            if rotate:
                ax.text(cx - split, cy, body, rotation=90, ha="left", va="center",
                        linespacing=1.3, fontsize=lfs, color=C_OUT, **FONT)
                ax.text(cx - split, cy, dims, rotation=90, ha="right", va="center",
                        fontsize=dfs, color=C_DIM, **FONT)
            else:
                ax.text(cx, cy - split, body, ha="center", va="bottom",
                        linespacing=1.3, fontsize=lfs, color=C_OUT, **FONT)
                ax.text(cx, cy - split, dims, ha="center", va="top",
                        fontsize=dfs, color=C_DIM, **FONT)

    fig.text(0.5, 0.975, "PLYWOOD NESTING — OPTIMIZED CUT LAYOUT",
             ha="center", fontsize=14, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.952, f"guillotine nest (every cut is a 90° edge-to-edge panel-saw cut) · "
             f"{OPT_TOTAL} stock sheets · {total_cuts} cuts total · ↻ = rotated · "
             f"dashed red = saw cut, circled number = cutting order · shaded = FIXED piece",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_tb = fig.add_axes([0.035, 0.02, 0.93, 0.08])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle=f"GUILLOTINE NESTING — {OPT_TOTAL} SHEETS · {total_cuts} CUTS",
                scale_note="PIECES TO SCALE ON 4×8 STOCK · ALL DIMS IN mm",
                doc_id="TBS-001 · Plywood Cut Sheets", height=0.92)
    _save(fig, "plywood-cutsheets-sheet2.png", tight=False)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — ENLARGED BANDS (thin guillotine strips of small pieces, each cut apart in its sheet's order)
# ═══════════════════════════════════════════════════════════════════════════════
_D_FS, _D_DIM_FS, _D_BADGE_FS = 9.0, 8.0, 8.0
D_BADGE_PT = 9             # enlarged-detail badge radius
D_SIDE_IN = 1.1            # detail axes margin either side of the band (room for the height dim)
D_BAND_FRAC = 0.4          # an enlarged band fills at most this share of its panel's height
D_BREAK_FRAC = 0.6         # a band whose pieces fill less than this share of its length is drawn broken past them
D_BREAK_TAIL = 0.25        # waste shown past the last piece before the break, as a share of the pieces' run


def _band_panel(fig, band, row, notes):
    """One enlarged band in the figure-fraction rectangle `row` (left, bottom, width, height): the band with its
    cuts, badges and dims on the right, a locator of its stock sheet on the left, level with the band."""
    letter, g, pl, (ox0, oy0, ox1, oy1), opcs, ocuts, name = band
    w0, h0 = g["stock"]
    rl, rb, rw, rh = row
    turned = oy1 - oy0 > ox1 - ox0              # a tall band is drawn turned 90° so its long side runs across the panel
    if turned:
        x0, y0, x1, y1 = 0.0, 0.0, oy1 - oy0, ox1 - ox0
        pcs = [(yb - oy0, ox1 - (x + w), h, w, label, rot) for (x, yb, w, h, label, rot) in opcs]
        cuts = [(n, (sy0 - oy0, ox1 - sx0, sy1 - oy0, ox1 - sx1)) for n, (sx0, sy0, sx1, sy1) in ocuts]
    else:
        x0, y0, x1, y1, pcs, cuts = ox0, oy0, ox1, oy1, opcs, ocuts
    run = max(p[0] + p[2] for p in pcs) - x0
    xb = x0 + run * (1 + D_BREAK_TAIL) if run < D_BREAK_FRAC * (x1 - x0) else x1   # drawn length (break past the pieces)
    cuts = [(n, (sx0, sy0, min(sx1, xb), sy1)) if abs(sy1 - sy0) < _E else (n, (sx0, sy0, sx1, sy1)) for n, (sx0, sy0, sx1, sy1) in cuts]
    ax = fig.add_axes([rl + rw * 0.22, rb, rw * 0.78, rh])
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    aw_in, ah_in = ax.bbox.width / fig.dpi, ax.bbox.height / fig.dpi
    bw, bh = x1 - x0, y1 - y0
    mm_in = max((xb - x0) / (aw_in - 2 * D_SIDE_IN), bh / (ah_in * D_BAND_FRAC))
    pt_mm = mm_in / 72
    mm_px = mm_in / fig.dpi
    top = max(y1, max(p[1] + p[3] for p in pcs))
    ax.set_xlim((x0 + xb) / 2 - aw_in * mm_in / 2, (x0 + xb) / 2 + aw_in * mm_in / 2)
    ax.set_ylim(top - ah_in * mm_in, top)

    ax.add_patch(Rectangle((x0, y0), xb - x0, bh, fc=C_STOCK, ec=C_OUT if xb == x1 else "none", lw=1.6, zorder=2))
    if xb < x1:                                 # broken band: three outline sides + a zigzag break at the drawn end
        ax.plot([xb, x0, x0, xb], [y0, y0, y1, y1], color=C_OUT, lw=1.6, zorder=2)
        zz = bh / 4
        ax.plot([xb, xb, xb + zz / 2, xb - zz / 2, xb, xb], [y0, y0 + bh / 2 - zz, y0 + bh / 2 - zz / 3,
                                                            y0 + bh / 2 + zz / 3, y0 + bh / 2 + zz, y1],
                color=C_OUT, lw=1.0, zorder=2)
    for (x, yb, w, h, label, rot) in pcs:
        ax.add_patch(Rectangle((x, yb), w, h, fc=C_STUB if _is_fixed(label) else C_WOOD, ec=C_OUT, lw=1.2, zorder=3))
        name_txt = ("↻ " if rot else "") + label
        rotate = h > w * 1.5
        fit = _wrap_fit(r, name_txt, _D_FS, (h if rotate else w) / mm_px, (w if rotate else h) / mm_px)
        lines = fit or textwrap.wrap(name_txt, LEAD_WRAP)
        cx, cy = x + w / 2, yb + h / 2
        if rotate:
            ax.text(cx, cy, "\n".join(lines), rotation=90, ha="left", va="center", linespacing=1.2,
                    fontsize=_D_FS, color=C_OUT, **FONT)
            ax.text(cx, cy, f"{fmt_num(w)}×{fmt_num(h)}", rotation=90, ha="right", va="center",
                    fontsize=_D_DIM_FS, color=C_DIM, **FONT)
        else:
            ax.text(cx, cy, "\n".join(lines), ha="center", va="bottom", linespacing=1.2,
                    fontsize=_D_FS, color=C_OUT, **FONT)
            ax.text(cx, cy, f"{fmt_num(w)}×{fmt_num(h)}", ha="center", va="top",
                    fontsize=_D_DIM_FS, color=C_DIM, **FONT)

    # cuts, numbered in the sheet's own order; each badge sits just past an end of its cut — alternate ends by
    # position so cuts one kerf apart never share a side
    br = D_BADGE_PT * pt_mm
    lo_y, hi_x = y0 - 2 * br, xb
    for k, (n, (sx0, sy0, sx1, sy1)) in enumerate(sorted(cuts, key=lambda c: (c[1][0], c[1][1]))):
        ax.plot([sx0, sx1], [sy0, sy1], color=C_CUT, lw=1.4, ls=(0, (6, 2)), zorder=6)
        vert = abs(sx1 - sx0) < _E
        far = k % 2 == 0
        if vert:
            end = max(sy0, sy1, top) if far else min(sy0, sy1)
            bx, by = sx0, end + (1.5 * br if far else -1.5 * br)
            ax.plot([sx0, bx], [max(sy0, sy1) if far else end, by], color=C_CUT, lw=0.8, ls=(0, (2, 2)), zorder=6)
        else:
            end = max(sx0, sx1) if far else min(sx0, sx1)
            bx, by = end + (1.5 * br if far else -1.5 * br), sy0
            ax.plot([end, bx], [sy0, by], color=C_CUT, lw=0.8, ls=(0, (2, 2)), zorder=6)
        ax.add_patch(Circle((bx, by), br, fc="white", ec=C_CUT, lw=1.0, zorder=7))
        ax.text(bx, by, str(n), ha="center", va="center", fontsize=_D_BADGE_FS, fontweight="bold",
                color=C_CUT, zorder=8, bbox=BADGE_MASK, **FONT)
        lo_y, hi_x = min(lo_y, by - br), max(hi_x, bx + br)

    # dimensions along the band's long side (each piece, then the band), the short side beside it
    dim_y = lo_y - _D_DIM_FS * 1.5 * pt_mm
    if bw >= bh:
        for (x, yb, w, h, label, rot) in sorted(pcs):
            draw_dim_h(ax, x, x + w, dim_y, f"{fmt_num(w)}mm", fs=_D_DIM_FS, above=False, font=FONT)
        dim_y -= _D_DIM_FS * 3.5 * pt_mm
        draw_dim_h(ax, x0, xb, dim_y, f"{fmt_num(bw)}mm BAND" + (" (broken — waste past the pieces)" if xb < x1 else ""),
                   fs=_D_DIM_FS, above=False, font=FONT)
        draw_dim_v(ax, hi_x + _D_DIM_FS * 3 * pt_mm, y0, y1, f"{fmt_num(bh)}mm", fs=_D_DIM_FS, right=True, font=FONT)
    else:
        dim_x = hi_x + _D_DIM_FS * 1.5 * pt_mm
        for (x, yb, w, h, label, rot) in sorted(pcs, key=lambda p: p[1]):
            draw_dim_v(ax, dim_x, yb, yb + h, f"{fmt_num(h)}mm", fs=_D_DIM_FS, right=True, font=FONT)
        draw_dim_v(ax, dim_x + _D_DIM_FS * 5 * pt_mm, y0, y1, f"{fmt_num(bh)}mm BAND", fs=_D_DIM_FS, right=True,
                   font=FONT)
        draw_dim_h(ax, x0, x1, dim_y, f"{fmt_num(bw)}mm", fs=_D_DIM_FS, above=False, font=FONT)

    if notes:
        draw_notes(ax, notes, min(x0, (x0 + xb) / 2 - aw_in * mm_in * 0.35), dim_y - _D_DIM_FS * 4 * pt_mm,
                   _D_FS * 1.5 * pt_mm, fs=7.5, title_fs=8.0, width=max(xb - x0, aw_in * mm_in * 0.7), color=C_OUT,
                   title_color=C_OUT, border_color=C_DIM, font=FONT)

    # center the panel's content in its axes
    fig.canvas.draw()
    frame = {ax.patch, ax.xaxis, ax.yaxis, ax.title, ax._left_title, ax._right_title, *ax.spines.values()}
    ext = [a.get_window_extent(r) for a in ax.get_children() if a not in frame]
    lo, hi = min(e.y0 for e in ext), max(e.y1 for e in ext)
    shift = ((ax.bbox.y0 + ax.bbox.y1) / 2 - (lo + hi) / 2) * mm_px
    ax.set_ylim(ax.get_ylim()[0] - shift, ax.get_ylim()[1] - shift)
    ax.set_title(f"BAND {name} — SHEET {letter}, cuts {cuts[0][0]}–{cuts[-1][0]} of {len(cut_plan(w0, h0, pl)[1])} "
                 f"· {fmt_num(ox1 - ox0)}×{fmt_num(oy1 - oy0)}mm offcut" + (" (shown turned 90°)" if turned else ""), fontsize=_HEAD_FS, fontweight="bold", color=C_OUT,
                 y=(hi + shift / mm_px - ax.bbox.y0) / ax.bbox.height, pad=_HEAD_FS, **FONT)

    # locator: the whole stock sheet, the band picked out, its callout box level with the enlarged band
    m = BADGE_R * 2
    loc_top = ax.transData.transform((x0, top))[1] / fig.bbox.height
    ax_l = fig.add_axes([rl, rb, rw * 0.18, loc_top - rb], anchor="NW")
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.axis("off")
    ax_l.add_patch(Rectangle((0, 0), w0, h0, fc=C_STOCK, ec=C_OUT, lw=1.2, zorder=2))
    for (x, yb, w, h, label, _rot) in pl:
        if (x, yb, w, h, label, _rot) not in opcs:
            ax_l.add_patch(Rectangle((x, yb), w, h, fc=C_STUB if _is_fixed(label) else C_WOOD, ec=C_OUT, lw=0.6,
                                     zorder=3))
    ax_l.add_patch(Rectangle((ox0, oy0), ox1 - ox0, oy1 - oy0, fc=C_CUT, ec=C_CUT, lw=1.2, zorder=4))
    ax_l.add_patch(Rectangle((ox0 - m / 2, oy0 - m / 2), ox1 - ox0 + m, oy1 - oy0 + m, fill=False, ec=C_CUT, lw=1.0,
                             ls=(0, (4, 2)), zorder=5))
    ax_l.set_xlim(-m, w0 + m)
    ax_l.set_ylim(-m, max(h0, oy1 + m / 2))
    ax_l.set_title(f"SHEET {letter} — LOCATOR\n{g['thick']}mm · {w0}×{h0}", fontsize=_HEAD_FS - 1,
                   fontweight="bold", color=C_OUT, **FONT)
    fig.add_artist(ConnectionPatch(xyA=(ox1 + m / 2, oy1 + m / 2), coordsA=ax_l.transData, xyB=(x0, top),
                                   coordsB=ax.transData, color=C_CUT, lw=0.8, ls=(0, (4, 3)), zorder=1))


def draw_sheet3():
    fig = plt.figure(figsize=(22, 9))
    fig.patch.set_facecolor(C_BG)
    rows = len(BANDS)
    band_top, band_bot = 0.89, 0.13
    rh = (band_top - band_bot) / rows
    notes = [
        "CUTTING A BAND:",
        "1. Each band is an offcut freed by its stock sheet's earlier cuts (Sheet 2). Saw it apart in the numbered "
        "order; the numbers continue that sheet's sequence.",
        f"2. Cuts paired {CUT_MARGIN}mm apart bracket the saw-kerf allowance between neighboring pieces.",
    ]
    for k, band in enumerate(BANDS):
        _band_panel(fig, band, (0.035, band_top - (k + 1) * rh, 0.93, rh), notes if k == rows - 1 else None)

    names = ", ".join(b[6] for b in BANDS)
    fig.text(0.5, 0.975, "PLYWOOD NESTING — ENLARGED BANDS",
             ha="center", fontsize=14, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.952, f"thin strips of small pieces shown on Sheet 2 as one offcut each ({names}) · "
             f"dashed red = saw cut, circled number = cutting order · shaded = FIXED piece",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_tb = fig.add_axes([0.035, 0.02, 0.93, 0.08])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 3 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle=f"ENLARGED BANDS — {names}",
                scale_note="ENLARGED DETAIL · PIECES TO SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Plywood Cut Sheets", height=0.92)
    _save(fig, "plywood-cutsheets-sheet3.png", tight=False)

if __name__ == "__main__":
    print("Generating plywood cut sheets...")
    draw_sheet1()
    draw_sheet2()
    if BANDS:
        draw_sheet3()
    print("Done.")
