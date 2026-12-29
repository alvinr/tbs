# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_j.py — Sheets 11 and 12, shop sheets: the floor plates and exterior plates, and every arm, beam, seat and post cut to length."""
import re

import hole_table as HT
import kernel as K
import tbs_constants as t
import walkway_def as D
from shop_views import chain, face, mm, small
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_stock
from walkway_base import ARM_TUBE, ARM_WIDE, LEG_WIDE, Sheet

HEADS = ["HOLE", "DRILL", "FROM LEFT", "FROM BELOW", "FOR"]
RIVNUT = f"Ø{t.WALKWAY_CLIP_RIVNUT_DRILL:g}, top wall, M6 rivet nut"


def across(s, v, key, base, datum, extra=()):
    """The holes and notch edges along a piece, each from its left end."""
    lo, hi = K.bounds(s.by[key].solid)
    at = sorted({round(c[1], 1) for c, r in K.holes(s.by[key].solid, 2)} | set(extra))
    for (x, y, _), r in K.holes(s.by[key].solid, 2):
        v.circle(y, x, r, fc="white", ec="#1A1A1A", lw=0.8, zorder=9)
        s.given.setdefault((key, 0), set()).add(x)
    HT.along(s, v, (key, 1), at, datum, base, lambda q: hi[0])


def sheet11():
    P, J = D.build()
    s = Sheet(11, "Floor and exterior plates — shop sheet", "FLOOR PLATE 1:5 · EXTERIOR PLATES 1:4 · BEARING PLATE 1:2.5", P, J)
    s.MONO = True
    # floor plate: the screw line is drilled on site, so its holes are filled here
    key, x, y, k = "sub-left", 62, 318, 1 / 5
    plate, line = s.by[key], t.FLOOR_PLATE_MEMBER_X
    r = t.LEFT_SUBPLATE_SCREW_HOLE_D / 2
    plate.solid = K.join(plate.solid, *(K.box(line - r - 0.5, q - r - 0.5, 0, 2 * r + 1, 2 * r + 1, t.FLOOR_PLATE_T) for q in t.LEFT_SUBPLATE_SCREW_YDS))
    v = face(s, x, y, k, key, "top-side", f"FLOOR PLATE, LEFT WALKWAY — 1 OFF  (1:5), from above, {fmt_in(t.FLOOR_PLATE_T)} steel")
    lo, hi = K.bounds(plate.solid)
    v.line([lo[1], hi[1]], [line, line], color="#555555", lw=0.8, ls=(0, (6, 3)), zorder=8)
    v.dv(x + (hi[1] - lo[1]) * k + 6, lo[0], line, mm(line - lo[0]), ref=hi[1], right=True, fs=5.4)
    s.text(x, y - 13, f"dashed: line of the {len(t.LEFT_SUBPLATE_SCREW_YDS)} floor screws, not drilled in the shop (note 2)", fs=5.8, ha="left", va="top")
    def words(s_, key_, n, at, way):
        d = next(2 * r_ for c, r_ in K.holes(plate.solid, 2) if abs(c[0] - at[0]) < 0.15 and abs(c[1] - at[1]) < 0.15)
        if d > 12:
            return fmt_dia(round(d, 1)), "hinged panel's post plate"
        leg = min(range(5), key=lambda i: abs(t.LEFT_WK_CANT_LEG_YDS[i] - at[1])) + 1
        return f"{fmt_dia(round(d, 1))}, tap M12 through", f"floor leg {leg}"
    rows = HT.holes(s, v, key, "A", words)
    half = (len(rows) + 1) // 2
    for i, part in enumerate((rows[:half], rows[half:])):
        s.table(300 + 122 * i, 190, [0, 9, 45, 63, 82], HEADS, part, pitch=4.4, fs=5, w=116)
    # exterior plates, as seen from outside the wall
    k = 1 / 4
    kinds = [("cn1-reinf", "far", "EXTERIOR PLATE, NEAR WALL, DOOR END — 1 OFF  (1:4)"), ("cf1-reinf", "near", "EXTERIOR PLATE, FAR WALL, DOOR END — 1 OFF  (1:4)"), ("cn7-reinf", "far", "EXTERIOR PLATE, RIGHT-HAND END, BOTH WALLS — 2 OFF  (1:4)")]
    for i, (key, look, name) in enumerate(kinds):
        a, b = K.bounds(s.by[key].solid)
        flush = any(key in j.through and j.cat["kind"] == "flat" for j in J)
        sub = f"{fmt_in(b[1] - a[1])} × {fmt_in(b[2] - a[2])} A36 bar · {fmt_dia(D.HOLE)}" + (", countersunk on this face for M12" if flush else "")
        small(s, (34, 219, 396)[i], 222, k, key, look, name, sub)
        if flush:
            for c, r_ in K.holes(s.by[key].solid, 1):
                s.views[-1].circle(c[0], c[2], 12, fc="none", ec="#555555", lw=0.6, ls=(0, (3, 1.5)), zorder=9)
    # bearing plate
    small(s, 40, 140, 1 / 2.5, "cn2-tplate", "top-side", "TRANSITION BEARING PLATE — 1 OFF AS DRAWN, 1 MIRRORED  (1:2.5), from above", f"{fmt_in(t.WALKWAY_TRANSITION_PLATE_T)} steel · {fmt_dia(5)}, tap M6 through")
    s.notes(["FLOOR PLATE", "1. The tray's edge is at the bottom of the view, the door side at the top, the near wall on the left. FROM LEFT starts at the plate's near end.",
             f"2. The {len(t.LEFT_SUBPLATE_SCREW_YDS)} floor screws ({fmt_dia(t.LEFT_SUBPLATE_SCREW_HOLE_D)}) follow a cross-member that is still an assumption. Find the real one, then drill them on site: list on Sheet 5, note 7.",
             "3. Cut the length to the measured container (checkpoint 2)."],
            ["OTHER PLATES", "4. Exterior plates are seen from outside the wall. The single 350mm plates have the holes of their bracket's plate, centered: Sheet 10.",
             "5. Bearing plate: weld it to its bracket's arm first, then drill and tap plate and arm together. The wall end is on the left; its top edge is chamfered for the arm's weld."])
    return s


def sheet12():
    P, J = D.build()
    s = Sheet(12, "Arms, beams, seats and posts — shop sheet", "BEAMS 1:5 · SHORT PIECES 1:2.5", P, J)
    s.MONO = True
    k, H, W = 1 / 5, D.AH, D.BW
    tube = f"{ARM_TUBE} tube"
    laps = [q for y in D.ARM_YDS for q in (y, y + t.RWK_ARM_W)]

    def beam(key, x, y, name, sub, notch):
        lo, hi = K.bounds(s.by[key].solid)
        v = face(s, x, y + 16, k, key, "top-side", None, sizes=False)
        across(s, v, key, y + 13, lo[1], [q for q in notch if lo[1] + 1 < q < hi[1] - 1])
        right = x + (hi[1] - lo[1]) * k
        rows = sorted({round(c[0] - lo[0], 1) for c, _ in K.holes(s.by[key].solid, 2)})
        two = rows[-1] - rows[0] > 0.5                                       # the lock screw stands 0.4mm off the others' line: one dimension serves
        if two:
            v.dv(x - 5, lo[0], lo[0] + rows[0], mm(rows[0]), ref=lo[1], fs=5.4)
        v.dv(x - (11 if two else 5), lo[0], hi[0], mm(hi[0] - lo[0]), ref=lo[1])
        v.dv(right + 5, lo[0], lo[0] + rows[-1], mm(rows[-1]), ref=hi[1], right=True, fs=5.4)
        u = face(s, x, y - 14, k, key, "left", None, sizes=False)
        u.dh(lo[1], hi[1], y - 20, mm(hi[1] - lo[1]), ref=lo[2], above=False)
        side = K.holes(s.by[key].solid, 0)
        u.dv(x - (11 if any(b < (lo[1] + hi[1]) / 2 for (_, b, _), _ in side) else 5), lo[2], hi[2], mm(hi[2] - lo[2]), ref=lo[1])
        for (_, b, c), r in side:
            end = min(lo[1], hi[1], key=lambda q: abs(q - b))
            u.dh(*sorted((end, b)), y - 6, mm(abs(b - end)), ref=hi[2], fs=5.4)
            u.dv(x - 5 if end == lo[1] else right + 5, lo[2], c, mm(c - lo[2]), ref=end, right=end != lo[1], fs=5.4)
            s.given.setdefault((key, 1), set()).add(b)
            s.given.setdefault((key, 2), set()).add(c)
        s.title(x + (hi[1] - lo[1]) * k / 2, y + 16 + (hi[0] - lo[0]) * k + 7, name, fs=7.2)
        s.text(x + (hi[1] - lo[1]) * k / 2, y + 16 + (hi[0] - lo[0]) * k + 5, sub, fs=5.8, ha="center", va="top")
        return u
    deep = lambda split: mm(split - t.RWK_ARM_BOT)
    beam("rb-in-1", 40, 350, "INNER LONG BEAM, NEAR RUN — 1 OFF  (1:5)", f"{tube} · two notches {deep(t.RWK_HL_TIP)} up from the underside · far end mitered: Sheet 3", laps)
    beam("rb-in-5", 450, 350, "INNER LONG BEAM, FAR RUN — 1 OFF", "near end mitered: Sheet 3", ())
    beam("rb-out-1", 40, 268, "OUTER LONG BEAM, NEAR RUN — 1 OFF  (1:5)", f"{tube} · notch {deep(t.RWK_HL_POST)} up from the underside at the far end", laps)
    beam("rb-out-2", 300, 268, "OUTER LONG BEAM, FAR RUN — 1 OFF  (1:5)", f"{tube} · notch {deep(t.RWK_HL_POST)} up from the underside at the near end", laps)
    # arms and seats with holes, from above
    k = 1 / 2.5
    small(s, 52, 176, k, "cf6-arm", "top-side", "ARM UNDER THE FAR DECK'S JOINT — 1 OFF  (1:2.5)", f"{tube} · 4 holes {RIVNUT}")
    small(s, 216, 176, k, "cn2-arm", "top-side", "WIDENED ARM AT A TRANSITION — 1 OFF AS DRAWN, 1 MIRRORED  (1:2.5)", f"{ARM_WIDE} tube · {fmt_dia(5)}, tap M6 through, drilled with its bearing plate (Sheet 11)")
    small(s, 462, 176, k, "es-near-left", "top-side", "DECK END SEAT — 4 OFF  (1:2.5)", f"{tube} · 2 holes {RIVNUT}")
    # the rest: square cuts, no holes
    tubes = {(50.8, 25.4): ARM_TUBE, (76.2, 25.4): ARM_WIDE, (101.6, 25.4): LEG_WIDE}
    posts = {50.8: "2×2×1/4in", 101.6: "4×2×1/4in"}
    plain = {}
    for p in P:
        if not re.fullmatch(r"(c[nf]|lc)\d+-(arm|post)|rb-(seat|end-.)", p.key) or any(K.holes(p.solid, n) for n in range(3)):
            continue
        lo, hi = K.bounds(p.solid)
        a, b, c = (round(hi[i] - lo[i], 1) for i in range(3))
        long, wide = (c, max(a, b)) if p.key.endswith("post") else (max(a, b), min(a, b))
        plain.setdefault((p.name, posts[wide] if p.key.endswith("post") else tubes[wide, c], long), []).append(p.key)
    s.title(150, 138, "CUT SQUARE, NO HOLES", fs=7.6)
    rows = [[name, stock, mm(long), str(len(keys))] for (name, stock, long), keys in plain.items()]
    s.table(40, 130, [0, 78, 122, 158], ["PIECE", "TUBE", "CUT LENGTH", "OFF"], rows, pitch=5.2, fs=5.6, w=175)
    s.notes(["HOLES", f"1. Seen from above, and each beam from the totes' side below that; the near wall is on the left. {fmt_dia(t.WALKWAY_CLIP_RIVNUT_DRILL)}: top wall only, for an M6 rivet nut; the outer beams' side holes too, in the wall toward the totes.",
             f"2. {fmt_dia(5.5)} with a countersink: the half-laps' screws, top wall. {fmt_dia(6.6)}: the beam's lock screw, through both walls.",
             "3. Distances along a beam start at its left end."],
            ["ELSEWHERE", "4. The inner beam's three cranked pieces and their miters: Sheet 3. The two solid cantilever arms: IBC frame Sheet 5. Feet, caps and ribs of the floor legs: Sheet 10."])
    return s
