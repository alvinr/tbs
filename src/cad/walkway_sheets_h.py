# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_h.py — the cut plans: grating pieces nested on their two panels, plywood pieces on their five sheets and the enlarged
band. The nesting is the shop's packing of the blanks; every piece's finished outline, holes and windows come from its defined part."""
import functools

import electrical_def                                      # before electrical_sheets_a: it installs the recorder the builders draw into
import electrical_sheets_a
import grp_cut as G
import kernel as K
import panel_def
import ply_cut as W
import sheet as S
import shelf_def
import tbs_constants as t
import corridor_at as cp
import walkway_def as D
import walkway_notes as N
import waterpanel_def
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, Rectangle
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num, fmt_stock
from walkway_base import BAR, MESH

INCH, MM = "\"", 25.4
WASTE = dict(fc="white", ec="#9A9A9A", hatch="///", lw=0)
BLANK = dict(fc="white", ec="#9A9A9A", hatch="....", lw=0)


class CutPlan(S.Sheet):
    MONO = True
    SHEETS, TITLE, DOC = 1, "GRP WALKWAY GRATING CUT PLAN", "TBS-001 · Walkway"


class Ply(S.Sheet):
    MONO = True
    SHEETS, TITLE, DOC = 3, "PLYWOOD CUT SHEETS", "TBS-001 · Plywood Cut Sheets"


def turn(pts, n):
    """The points a quarter turn counterclockwise, n times."""
    for _ in range(n):
        pts = [(-b, a) for a, b in pts]
    return pts


# ── grating ──
LABEL = {"deck-near-lift": "Near — door-end removable band", "deck-near-widened": "Near — fixed, widened", "deck-near-right": "Near — fixed, right",
         "deck-far-1": "Far deck (A, seam →)", "deck-far-2": "Far deck (B, ← seam)", "deck-left": "Left lift-out — punch-out + notch integral",
         "deck-right-near": "Right — near", "deck-right-center": "Right — center (corridor bridge)", "deck-right-far": "Right — far"}


def grating():
    """[[(label, points on the panel, holes, slots, pockets)]] per panel: each piece as defined, turned (never mirrored) to where the nest puts it."""
    items = []
    for key, (_, pts, holes, slots, _c) in D.DECKS.items():
        wide = max(p[0] for p in pts) - min(p[0] for p in pts) >= max(p[1] for p in pts) - min(p[1] for p in pts)
        items.append((LABEL[key], G._norm(pts, swap=not wide)))
    byname = {LABEL[k]: v for k, v in D.DECKS.items()}
    near = lambda a, b: len(a) == len(b) and all(min(abs(x - u) + abs(y - v) for u, v in b) < 0.1 for x, y in a)
    out = []
    for panel in G.nest(items):
        rows = []
        for label, shape, ox, oy in panel:
            _, pts, holes, slots, _c = byname[label]
            for n in range(4):
                q = turn(pts, n)
                dx, dy = min(p[0] for p in q), min(p[1] for p in q)
                put = lambda r, n=n, dx=dx, dy=dy: [(x - dx + ox, y - dy + oy) for x, y in turn(r, n)]
                if near(put(pts), [(x + ox, y + oy) for x, y in shape]):
                    break
            else:
                raise ValueError(f"{label}: the nest changed its outline")
            rows.append((label, put(pts), [(*put([(x, y)])[0], r) for x, y, r in holes], [put([(a, b), (c, b), (c, d), (a, d)]) for a, b, c, d in slots],
                         [put([q])[0] for key, q in D.LOCK_POCKETS.items() if LABEL[key] == label]))
        out.append(rows)
    return out


def cutplan():
    panels = grating()
    size = f"{G.PANEL_W / MM:.0f}{INCH} × {G.PANEL_L / MM:.0f}{INCH}"
    s = CutPlan(1, f"{len(panels)}× {size} molded-FRP panels · grit face up", "1:9 · ALL PIECES SEEN FROM ABOVE, GRIT FACE UP", [], [])
    k, x0, n = 1 / 9, 26, 1
    s.title(279, 408, f"TBS-001 · GRP WALKWAY GRATING CUT PLAN · {len(panels)}× {size} MOLDED-FRP PANELS · GRIT FACE UP", fs=10.5)
    for i, rows in enumerate(panels):
        y0 = 272 - i * 158
        v = s.view(x0, y0, G.PANEL_L * k, G.PANEL_W * k, k, 0, 0, look="top")
        s.title(x0, y0 + G.PANEL_W * k + 12, f"PANEL {chr(65 + i)} — {size} ({fmt_num(G.PANEL_W)} × {fmt_num(G.PANEL_L)} mm)", ha="left")
        v.rect(0, 0, G.PANEL_L, G.PANEL_W, zorder=1, **WASTE)
        for c in range(int((G.PANEL_L - BAR / 2) // MESH) + 1):
            v.line([BAR / 2 + c * MESH] * 2, [0, G.PANEL_W], color="#B4B4B4", lw=0.4, zorder=2)
        s.text(420, y0 + G.PANEL_W * k + 2, "PIECES", fs=7.4, bold=True)
        for m, (label, pts, holes, slots, pockets) in enumerate(rows):
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            clip = v.add(Polygon(pts, closed=True, fc="white", ec=C_OUT, lw=1.3, zorder=3))
            for base, lo, hi, up in ((BAR / 2, min(xs), max(xs), True), (BAR / 2, min(ys), max(ys), False)):
                q = base + max(0, (lo - base) // MESH + 1) * MESH
                while q < hi:
                    ln = v.line(*(([q, q], [min(ys), max(ys)]) if up else ([min(xs), max(xs)], [q, q])), lw=0.3, color="#D9DDD6", zorder=3.1)
                    ln.set_clip_path(clip)
                    q += MESH
            v.add(Polygon(pts, closed=True, fc="none", ec=C_OUT, lw=1.3, zorder=4))
            for a, b, r in holes:
                v.circle(a, b, r, fc="white", ec=C_OUT, lw=0.9, ls=(0, (3, 1.5)), zorder=4.5)
            for q in pockets:
                v.circle(*q, t.RWK_LOCK_POCKET_D / 2, fc="none", ec=C_OUT, lw=0.8, ls=(0, (2, 1)), zorder=4.5)
            for q in slots:
                v.add(Polygon(q, closed=True, fc="white", ec=C_OUT, lw=0.9, ls=(0, (3, 1.5)), zorder=4.5))
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            low = min(ys) + min(h, 290) / 2 + (h - min(h, 290)) * (min(ys) > 0)
            cx = min(xs) + w / 2
            if label == "Near — fixed, right":
                cx += 60
            v.ax.text(cx, low, str(n), fontsize=9, fontweight="bold", ha="center", va="center", zorder=30, bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec=C_OUT, lw=0.9))
            if label in G.REGISTERED:
                for a, b in G._strips(label, [(x - min(xs), 0) for x in xs]):
                    for q in (a, b):
                        v.poly([(min(xs) + q - 14, max(ys) + 32), (min(xs) + q + 14, max(ys) + 32), (min(xs) + q, max(ys) + 6)], fc=C_OUT, zorder=30)
                v.dh(0, min(xs), y0 - 5, "", ref=(0, min(ys) + h / 2))
                s.text(x0 + min(xs) * k + 5, y0 - 5, f"{fmt_num(round(min(xs), 2))}mm — piece {n} from the datum (outer face of the LEFT edge bar)", fs=6.4, va="center", color=C_DIM)
            if "seam" in label:
                q = max(xs) if "(A" in label else min(xs)
                v.line([q, q], [min(ys), max(ys)], lw=2.8, ls=(0, (4, 2)), zorder=5)
            y = y0 + G.PANEL_W * k - 6 - m * 12.5
            cuts = [f"{len(holes)} riser hole{'s' if len(holes) > 1 else ''} " + "/".join(fmt_dia(2 * r) for *_, r in holes)] if holes else []
            for q in slots:
                a, b = max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q)
                cuts.append(f"slot {fmt_num(round(min(a, b)))} × {fmt_mm(round(max(a, b)))}" if "Right" in label else f"pole slit {fmt_mm(round(min(a, b)))} wide")
            cuts += [f"pocket {fmt_dia(t.RWK_LOCK_POCKET_D)} × {fmt_mm(t.RWK_LOCK_POCKET_DEPTH)}, underside"] * len(pockets)
            s.text(420, y, f"{n}  {label}", fs=7)
            s.text(424, y - 3.8, f"{fmt_num(round(w, 1))} × {fmt_num(round(h, 1))} mm ({w / MM:.1f}{INCH} × {h / MM:.1f}{INCH})" + "".join("\n+ " + "; ".join(cuts[z:z + 2]) for z in range(0, len(cuts), 2)), fs=6.2, color=C_DIM)
            n += 1
        s.ax.add_patch(Rectangle((x0, y0), G.PANEL_L * k, G.PANEL_W * k, fc="none", ec=C_OUT, lw=2, zorder=20))
        v.dv(x0 + G.PANEL_L * k + 9, 0, G.PANEL_W, fmt_mm(G.PANEL_W))
        v.dh(0, G.PANEL_L, y0 + G.PANEL_W * k + 6, fmt_mm(G.PANEL_L))
    s.notes(["MESH REGISTRATION",
             f"Datum: the outer face of each panel's LEFT edge bar; bar centers every {fmt_stock(MESH)} (bar {fmt_stock(BAR)} — check both on the delivered panel). Place the widened near piece at the dimension shown so each ▼ ear edge"
             f" falls at least {fmt_num(t.GRP_EDGE_CLR)}mm outside a bar face: each {fmt_num(t.WALKWAY_NEAR_WIDE_EAR)}mm ear then holds two whole bars. If the delivered bars differ, slide the piece to keep that rule before marking out."],
            ["ALL PIECES DRAWN GRIT FACE UP (the walking face, seen from above)",
             "Mark out and cut with the grit face up; a flipped piece is a mirror-image part. Piece outlines come from the defined walkway decks. White = cut piece (tabs, ears + notches integral) · hatched = offcut · heavy dashed"
             " line = seam, on a wall bracket within the 10 ft panel length · light dashed = riser holes, screw-head pockets in the underside, ribbon slots + pole slits, field-cut at fit-up."], fs=6.2)
    return s


# ── plywood ──
PLY_PARTS = {"Corridor rear backing board": "rear", "Pump-mount shirt": "shirt", "Drain-riser upper spine": "spine-up", "Drain-riser lower spine": "spine-low", "Drain-riser spine cleat": "spine-cleat-1",
             "Pump-run side board (far)": "board-far", "Pump-run side board (near-lo)": "board-near", "Pump-run side board (near-hi)": "board-near-upper", "Pump-run side board (far-hi)": "board-far-upper",
             "Mouth spine board": "mouth", "Mouth spine rear cleat": "mouth-cleat", "Apron fixed base (full width)": "ap-base", "Near pull-out apron strip": "ap-strip-near",
             "Far pull-out apron strip": "ap-strip-far", "Near leaf lip cleat B1": "ap-lip-near", "Far leaf lip cleat B1": "ap-lip-far", "Fixed lip cleat": "ap-lip-fixed", "Near strip batten B2": "ap-b2-near",
             "Far strip batten B2": "ap-b2-far", "Fan-B swinging mount panel": "fb-ply", "Chem-prep shelf board": "board"}
EP_PARTS = {"EP electrical backboard": "back", "EP side lip, shelf side (splash wall)": "lip-l", "EP side lip, far side": "lip-r", "EP fascia (switch panel)": "fascia", "EP MPPT cross-member": "cross",
            "EP fan converter cross-member": "fan-cross", "EP battery shelf": "shelf", "EP contactor block": "block"}
STRIP = "Shirt standoff cleat strip"
SHOP = {"Support detail 3": ("Pump-run side board",), "Support detail 4": ("Pinhole backing",), "Support detail 5": ("Corridor rear", "Pump-mount shirt", "Drain-riser", "Mouth spine", STRIP, "Pipe-clip standoff"),
        "Hinged panel 11": ("Fan-B swinging",), "Hinged panel 23": ("Apron fixed base", "Near ", "Far ", "Fixed lip"), "Shelf 4": ("Chem-prep",),
        "Electrical 10": ("EP contactor",), "Electrical 13": ("EP electrical backboard", "EP side lip"), "Electrical 14": ("EP ",)}     # the sheet that dimensions each board


@functools.lru_cache(1)
def boards():
    """{piece label: (loops, width, height)}: the finished board's face, cut from its defined part at mid-thickness, from its lower-left corner."""
    P = {}
    for m, build in ((waterpanel_def, "corridor"), (panel_def, "build"), (shelf_def, "build")):
        for p in getattr(m, build)()[0]:
            P.setdefault(p.key, p)
    skid = {p.key: p for p in waterpanel_def.skid()[0]}
    ep = {p.key: p for p in electrical_sheets_a.board()[0]}
    out = {}
    for label, key in [*[(label, (key,)) for label, key in EP_PARTS.items()], *PLY_PARTS.items(), ("Pinhole backing, EP side", ("back-1",)), ("Pinhole backing, IBC side", ("back-2",))]:
        faces = []
        for body in [P[key].solid] if isinstance(key, str) else [(ep if label in EP_PARTS else skid)[q].solid for q in key]:
            lo, hi = K.bounds(body)
            n = min(range(3), key=lambda i: hi[i] - lo[i])
            h, v = [(1, 2), (0, 2), (0, 1)][n]
            loops = [q for group in K.slice(body, n, (lo[n] + hi[n]) / 2, h, v) for q in group]
            faces.append([[(a - lo[h], b - lo[v]) for a, b in q] for q in loops])
        out[label] = faces
    return out


def face(ax, label, x, y, w, h, rot, seat, k=1.0):
    """The finished board inside its blank: cut-outs open, drilled holes round."""
    faces = boards().get(label)
    if faces is None:                                      # a plain blank, or a strip cut to equal blocks
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="none", zorder=3.5))
        for n in range(1, cp.SHIRT_CLEAT_N if label == STRIP else 1):
            ax.add_line(Line2D([x, x + w], [y + n * cp.SHIRT_CLEAT_H] * 2, color=C_OUT, lw=0.7, zorder=3.6))
        return []
    loops = faces[seat % len(faces)]
    if rot:
        tall = max(b for q in loops for _, b in q)
        loops = [[(tall - b, a) for a, b in q] for q in loops]
    loops = [[(a + x, b + y) for a, b in q] for q in loops]
    path = S.path_of(loops)
    box = Rectangle((x, y), w, h, fc="none", ec="none")
    ax.add_patch(box)
    patch = S.PathPatch(path, fc="white", ec=C_OUT, lw=0.7, zorder=3.5)
    ax.add_patch(patch)
    patch.set_clip_path(box)
    area = lambda q: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
    inner = sorted(loops, key=area)[:-1]
    return [(min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q)) for q in inner if area(q) > 200]


def badge(ax, x, y, n, r=W.BADGE_R, fs=5.6):
    ax.add_patch(Circle((x, y), r, fc="white", ec=C_OUT, lw=0.8, zorder=9, clip_on=False))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=fs, fontweight="bold", color=C_OUT, zorder=10)


def cuts(ax, segs, skip, w0, h0):
    """Every saw cut with its number riding on it, clear of the numbers before it. → the numbers' places"""
    placed, r = [], W.BADGE_R
    for n, (x0, y0, x1, y1) in enumerate(segs, 1):
        if n in skip:
            continue
        ax.add_line(Line2D([x0, x1], [y0, y1], color=C_OUT, lw=1.3, ls=(0, (5, 2)), zorder=8))
        up = abs(x1 - x0) < 1
        lo, hi = sorted((y0, y1) if up else (x0, x1))
        at = lambda c, d=0: (x0 + d, c) if up else (c, y0 + d)
        spots = [at(lo + f * (hi - lo)) for f in (0.5, 0.35, 0.65, 0.22, 0.78, 0.1, 0.9, 0.04, 0.96)]
        spots += [at(lo + f * (hi - lo), d) for f in (0.5, 0.2, 0.8) for d in (2 * r + 6, -2 * r - 6)] + [at(c) for c in (lo - r - 6, hi + r + 6) if 0 <= c <= (h0 if up else w0)]
        gap = lambda q: min(((q[0] - a) ** 2 + (q[1] - b) ** 2 for a, b in placed), default=1e9)
        spot = next((q for q in spots if gap(q) > (2 * r + 8) ** 2), max(spots, key=gap))
        placed.append(spot)
        badge(ax, *spot, n)
    return placed


def stock_sheets():
    """[(letter, group, pieces with bands folded in, all pieces, cut numbers left to a band)]"""
    out = []
    for g, bins in W.PACKED:
        for letter, pl in zip(W._SHEET_LETTERS[g["gid"]], bins):
            shown, skip = list(pl), set()
            for b, _, _, (x0, y0, x1, y1), pcs, bc, name in W.BANDS:
                if b == letter:
                    shown = [p for p in shown if p not in pcs] + [(x0, y0, x1 - x0, y1 - y0, f"Band {name}: {len(pcs)} pieces, see Sheet 3", False)]
                    skip |= {n for n, _ in bc}
            out.append((letter, g, shown, pl, skip))
    return out


def short(w, h):
    return f"{fmt_num(w)}×{fmt_num(h)}"


def ply2():
    stock = stock_sheets()
    total = sum(W.cut_plan(*g["stock"], pl)[0] for _, g, _, pl, _ in stock)
    s = Ply(2, f"Guillotine nesting — {len(stock)} sheets · {total} cuts", "1:13 · PIECES TO SCALE ON 4×8 STOCK", [], [])
    k, y0, pitch, x = 1 / 13, 188, 104.5, 20
    s.title(279, 410, "PLYWOOD NESTING — OPTIMIZED CUT LAYOUT", fs=10.5)
    s.text(279, 407, f"guillotine nest (every cut is a 90° edge-to-edge panel-saw cut) · {len(stock)} stock sheets · {total} cuts total · ↻ = rotated · dashed = saw cut, circled number = cutting order · hatched = waste\n"
                     "each blank carries its finished board: outline, windows and drilled holes from the defined part; dotted = cut away from the blank · the sheet that dimensions each board stands beside its size", fs=6.6, ha="center", color=C_DIM)
    seats = {}
    for i, (letter, g, shown, pl, skip) in enumerate(stock):
        w0, h0 = g["stock"]
        n, segs = W.cut_plan(w0, h0, pl)
        px = x + i * pitch
        v = s.view(px, y0, w0 * k, h0 * k, k, 0, 0, look="top")
        s.title(px + w0 * k / 2, y0 + h0 * k + 12, f"SHEET {letter}")
        s.text(px + w0 * k / 2, y0 + h0 * k + 10.5, f"{g['thick']}mm · {w0}×{fmt_mm(h0)} · {100 * sum(p[2] * p[3] for p in shown) / (w0 * h0):.0f}% used · {n} cuts", fs=6, ha="center", color=C_DIM)
        ax = v.ax
        ax.add_patch(Rectangle((0, 0), w0, h0, zorder=2, **WASTE))
        ax.add_patch(Rectangle((0, 0), w0, h0, fc="none", ec=C_OUT, lw=1.6, zorder=8.2, clip_on=False))
        spots = cuts(ax, segs, skip, w0, h0)
        s.text(px, y0 - 5, f"SHEET {letter} — PIECES (blank, mm)", fs=6.6, bold=True)
        for m, (a, b, w, h, label, rot) in enumerate(sorted(shown, key=lambda p: -p[2] * p[3]), 1):
            band = label.startswith("Band")
            seats[label] = seats.get(label, -1) + 1
            ax.add_patch(Rectangle((a, b), w, h, zorder=3, **(BLANK | (dict(hatch="") if band else {}))))
            ax.add_patch(Rectangle((a, b), w, h, fc="none", ec=C_OUT, lw=0.9, zorder=3.6))
            open_ = [] if band else face(ax, label, a, b, w, h, rot, seats[label])
            tag = f"{letter}{m}"
            name = ("↻ " if rot else "") + label
            made_on = next((f" · {q}" for q, starts in SHOP.items() if label.startswith(starts)), "")
            s.text(px, y0 - 5 - m * 7.4, f"{tag}", fs=6, bold=True)
            s.text(px + 8, y0 - 5 - m * 7.4, f"{name}\n{short(w, h)}{made_on}", fs=5.7, color=C_OUT, linespacing=1.05)
            mark(ax, a, b, w, h, tag, name, spots, open_, [p[:4] for p in shown], w0)
    s.text(20, 62, "Blanks are rounded to the shop's 5mm; a board that goes between two members is cut to its opening. The Drain-riser lower spine and the Mouth spine board are cut under their opening on purpose.", fs=6.2, color=C_DIM)
    return s


def mark(ax, a, b, w, h, tag, name, badges, windows, pieces, edge):
    """The piece's tag (and its name where there is room) on a spot of the piece clear of the cut numbers and windows."""
    r = W.BADGE_R + 8
    if min(w, h) <= 46:                                   # too thin to write on: the tag stands beside it
        cx, cy = a + w / 2, b + h / 2
        taken = [(x, y, x + u, y + z) for x, y, u, z in pieces] + [(x - r, y - r, x + r, y + r) for x, y in badges]
        spots = [(x, y) for x in range(int(cx) - 300, int(cx) + 301, 20) for y in range(int(max(b, cy - 400)), int(cy) + 401, 20)
                 if (x < edge - 60 or x > edge + 52) and x > 60 and not any(x - 50 < x1 and x0 < x + 50 and y - 32 < y1 and y0 < y + 32 for x0, y0, x1, y1 in taken)]
        if spots:
            x, y = min(spots, key=lambda q: abs(q[0] - cx) + 1.5 * abs(q[1] - min(max(q[1], b + 10), b + h - 10)) + 0.05 * abs(q[1] - cy))
            tip = (a if x < cx else a + w, min(max(y, b + 10), b + h - 10))
            ax.add_line(Line2D([tip[0], x], [tip[1], y], color=C_OUT, lw=0.6, zorder=8.5, clip_on=False))
            ax.text(x, y, tag, ha="center", va="center", fontsize=6, fontweight="bold", color=C_OUT, zorder=11, bbox=dict(fc="white", ec="none", pad=0.4))
            badges.append((x, y))
            return
    up = h > 1.3 * w
    long_, wide = (h, w) if up else (w, h)
    full = f"{tag} {name}"
    text = full if len(full) * 34 < long_ - 90 and wide > 100 else tag
    tl, tw = len(text) * (34 if text != tag else 40), 66
    best = None
    for f in (0.5, 0.35, 0.65, 0.25, 0.75, 0.15, 0.85):
        for g in (0.5, 0.3, 0.7, 0.2, 0.8):
            cu, cv = f * long_, g * wide
            if not (tl / 2 <= cu <= long_ - tl / 2 or text == tag):
                continue
            x, y = (a + cv, b + cu) if up else (a + cu, b + cv)
            ex, ey = (tw / 2, tl / 2) if up else (tl / 2, tw / 2)
            hits = sum(abs(p - x) < ex + r and abs(q - y) < ey + r for p, q in badges) + sum(x - ex < x1 and x0 < x + ex and y - ey < y1 and y0 < y + ey for x0, y0, x1, y1 in windows)
            if best is None or hits < best[0]:
                best = (hits, x, y)
    _, x, y = best
    ax.text(x, y, text, rotation=90 if up else 0, ha="center", va="center", fontsize=6 if text == tag else 5.6, fontweight="bold" if text == tag else "normal", color=C_OUT, zorder=11,
            bbox=dict(fc="white", ec="none", alpha=0.75 if text == tag else 0.35, pad=0.6))


def band_view(s, spec, lx, ly, bx, by, kb, k):
    """One band: its place on the stock sheet at (lx, ly), scale k, and the band enlarged at (bx, by), scale kb. A band
    that stands on its stock sheet is drawn turned a quarter clockwise."""
    letter, g, pl, (x0, y0, x1, y1), pcs, band, name = spec
    w0, h0 = g["stock"]
    n, _ = W.cut_plan(w0, h0, pl)
    stands = y1 - y0 > x1 - x0
    long_, wide = (y1 - y0, x1 - x0) if stands else (x1 - x0, y1 - y0)
    laid = sorted((b - y0, x1 - a - w, h, w, label) if stands else (a - x0, b - y0, w, h, label) for a, b, w, h, label, rot in pcs)
    cuts = [(q, (p1 - y0, x1 - p0, p3 - y0, x1 - p2) if stands else (p0 - x0, p1 - y0, p2 - x0, p3 - y0)) for q, (p0, p1, p2, p3) in sorted(band)]
    v = s.view(lx, ly, w0 * k, h0 * k, k, 0, 0, look="top")
    s.title(lx + w0 * k / 2, ly + h0 * k + 7, f"SHEET {letter} — LOCATOR")
    s.text(lx + w0 * k / 2, ly + h0 * k + 5.5, f"{g['thick']}mm · {w0}×{fmt_mm(h0)}", fs=6.2, ha="center", color=C_DIM)
    v.ax.add_patch(Rectangle((0, 0), w0, h0, zorder=2, **WASTE))
    v.ax.add_patch(Rectangle((0, 0), w0, h0, fc="none", ec=C_OUT, lw=1.6, zorder=5))
    for a, b, w, h, label, rot in pl:
        v.ax.add_patch(Rectangle((a, b), w, h, fc="white", ec=C_OUT, lw=0.8, zorder=3))
    v.ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=C_OUT, lw=2.6, zorder=6))
    run = max(a + w for a, _, w, *_ in laid)
    broken = run * 1.25 < long_
    drawn = run * 1.25 if broken else long_
    u = s.view(bx, by, (drawn + 14) * kb, wide * kb, kb, 0, 0, look="top")
    nums = [q for q, _ in band]
    s.title(bx + drawn * kb / 2, by + wide * kb + 19, f"BAND {name} — SHEET {letter}, cuts {min(nums)}–{max(nums)} of {n} · {fmt_num(wide)}×{fmt_mm(long_)} offcut" + (" (shown turned 90°)" if stands else ""))
    ax = u.ax
    zz = wide / 5 if broken else 0
    end = [(drawn - zz / 2, 0), (drawn - zz / 2, wide / 2 - zz), (drawn, wide / 2 - zz / 3), (drawn - zz, wide / 2 + zz / 3), (drawn - zz / 2, wide / 2 + zz), (drawn - zz / 2, wide)]
    ax.add_patch(Polygon([(0, 0), *end, (0, wide)], closed=True, zorder=2, **WASTE))
    u.line([end[0][0], 0, 0, end[-1][0]], [0, 0, wide, wide], lw=1.8, zorder=2.5, clip=False)
    u.line(*zip(*end), lw=1 if broken else 1.8, zorder=5, clip=False)
    fs = 7.4 if wide * kb > 60 else 5.8
    spans = set()
    for a, b, w, h, label in laid:
        ax.add_patch(Rectangle((a, b), w, h, fc="white", ec=C_OUT, lw=1.3, zorder=3))
        if w * kb < 20 < h * kb:                           # a narrow piece reads up the sheet
            u.text(a + w * 0.36, b + h / 2, label, fs=fs - 0.8, rotation=90)
            u.text(a + w * 0.72, b + h / 2, f"{short(w, h)}mm", fs=fs - 0.8, color=C_DIM, rotation=90)
        else:
            u.text(a + w / 2, b + h * 0.64, label, fs=fs)
            u.text(a + w / 2, b + h * 0.28, f"{short(w, h)}mm", fs=fs - 0.6, color=C_DIM)
        if (a, w) not in spans:                            # pieces side by side share one dimension
            spans.add((a, w))
            u.dh(a, a + w, by - 16, fmt_mm(w), ref=0, above=False)
    u.dh(0, drawn, by - 26, f"{fmt_mm(long_)} BAND" + (" (broken — waste past the pieces)" if broken else ""), ref=0, above=False)
    u.dv(bx + (drawn + 34) * kb if broken else bx + drawn * kb + 20, 0, wide, fmt_mm(wide), ref=drawn)
    r = 4.2 / kb
    across = [q for q, (p0, p1, p2, p3) in cuts if abs(p0 - p2) < 1]
    starts = {p[0] for p in laid}
    right = []                                             # badge heights at the right-hand end
    for q, (p0, p1, p2, p3) in cuts:
        pa, pb = (p0, p1), (p2, p3)
        if q not in across:                                # a cut along the band may run into the waste
            pb = (min(pb[0], drawn), pb[1])
        u.line([pa[0], pb[0]], [pa[1], pb[1]], color=C_OUT, lw=2, ls=(0, (6, 2)), zorder=6, clip=False)
        if q in across:
            top = p0 not in starts
            end = (pa[0], wide + 1.6 * r if top else -1.6 * r)
            u.line([pa[0], pa[0]], [wide if top else 0, end[1]], color=C_OUT, lw=0.8, ls=(0, (2, 2)), zorder=6, clip=False)
        else:
            left = any(abs(p1 - z) < 2.2 * r for z in right)
            if not left:
                right.append(p1)
            end = (-1.8 * r if left else drawn + 1.8 * r, pa[1])
            u.line([0 if left else drawn, end[0]], [pa[1], pa[1]], color=C_OUT, lw=0.8, ls=(0, (2, 2)), zorder=6, clip=False)
        ax.add_patch(Circle(end, r, fc="white", ec=C_OUT, lw=1.1, zorder=9, clip_on=False))
        ax.text(*end, str(q), ha="center", va="center", fontsize=7, fontweight="bold", color=C_OUT, zorder=10)
    for z in (y0, y1):                                      # from the locator to the enlarged band
        s.ax.add_line(Line2D([lx + x1 * k, bx], [ly + z * k, by + (wide * kb if z == y1 else 0)], color=C_OUT, lw=0.9, ls=(0, (4, 3)), zorder=1.5))


def ply3():
    names = ", ".join(b[6] for b in W.BANDS)
    s = Ply(3, f"Enlarged bands — {names}", "BANDS 1:2.5 · LOCATORS 1:30 · PIECES TO SCALE", [], [])
    s.title(279, 402, "PLYWOOD NESTING — ENLARGED BANDS", fs=10.5)
    s.text(279, 399, f"thin strips of small pieces shown on Sheet 2 as one offcut each ({names}) · heavy dashed = saw cut, circled number = cutting order · hatched = waste", fs=6.6, ha="center", color=C_DIM)
    kb, k, top = 1 / 2.5, 1 / 30, 390
    for spec in W.BANDS:
        x0, y0, x1, y1 = spec[3]
        wide = min(x1 - x0, y1 - y0) * kb
        band_view(s, spec, 26, top - 12 - spec[1]["stock"][1] * k, 128, top - 24 - wide, kb, k)
        top -= max(spec[1]["stock"][1] * k + 16, wide + 54)
    assert top > 62, f"{len(W.BANDS)} bands run past the bottom of the sheet"
    s.notes(N.p3())
    return s
