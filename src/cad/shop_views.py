# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""shop_views.py — a shop sheet's usual views: one part in true shape with its size, a chain of dimensions, a small part with every hole placed."""
import kernel as K
import sheet as S
from tbs_constants import C_OUT
from tbs_drawing import fmt_mm

mm = lambda q: fmt_mm(round(q + 1e-6, 1))
COLS, HEADS = [0, 9, 47, 64, 82], ["HOLE", "DRILL", "FROM LEFT", "FROM BELOW", "FOR"]


def face(s, x, y, k, key, look, name, over=0, under=6, side=6, sizes=True):
    """One part in true shape; x, y is its lower-left corner on the page."""
    lo, hi = K.bounds(s.by[key].solid)
    h, sh, u, sv, _, _ = S.LOOK[look]
    w, tall = hi[h] - lo[h], hi[u] - lo[u]
    v = s.view(x - 1, y - 1, w * k + 2, tall * k + 2, k, (lo[h] if sh > 0 else hi[h]) - sh / k, (lo[u] if sv > 0 else hi[u]) - sv / k, None, look=look)
    v.see([key], skip=(key + "-",), fasteners=False)
    if sizes:
        a, b = (lo[h], hi[h]) if sh > 0 else (hi[h], lo[h])
        v.dh(a, b, y - under, mm(w), ref=lo[u] if sv > 0 else hi[u], above=False)
        v.dv(x - side, lo[u], hi[u], mm(tall), ref=a)
    if name:
        s.title(x + w * k / 2, y + tall * k + 4 + over, name, fs=7.6)
    return v


def chain(v, stops, line, ref, up=False, right=False, above=True, fs=5.4):
    for a, b in zip(stops, stops[1:]):
        if up:
            v.dv(line, a, b, mm(abs(b - a)), ref=ref, right=right, fs=fs)
        else:
            v.dh(a, b, line, mm(abs(b - a)), ref=ref, above=above, fs=fs)


def small(s, x, y, k, key, look, name, sub="", up=True, sizes=True, across=True, under=13):
    """A small part with its size, and each hole's center from hole to hole and edge to edge; up=False: a note gives the holes' one line,
    across=False: the sheet places the dimensions across itself."""
    v = face(s, x, y, k, key, look, None, under=under, side=14, sizes=sizes)
    lo, hi = K.bounds(s.by[key].solid)
    h, u, n = v.look[0], v.look[2], v.look[4]
    at = {(round(c[h], 2), round(c[u], 2)): r for c, r in sorted(K.holes(s.by[key].solid, n), key=lambda q: -q[1])}
    for (a, b), r in at.items():
        v.circle(a, b, r, fc="white", ec=C_OUT, lw=0.8, zorder=9)
        s.given.setdefault((key, h), set()).add(a)
        s.given.setdefault((key, u), set()).add(b)
    if across:
        chain(v, sorted({lo[h], hi[h], *(q[0] for q in at)}, reverse=v.sx < 0), y - 6, lo[u] if v.sz > 0 else hi[u], above=False)
    ups, last = sorted({lo[u], hi[u], *(q[1] for q in at)}) if up else [], False
    for a, b in zip(ups, ups[1:]):                          # two short steps in a row: the second one's number goes to the other side
        far = last and (b - a) * k < 9
        last = (b - a) * k < 9 and not far
        v.dv(x + (hi[h] - lo[h]) * k + 6 if far else x - 6, a, b, mm(b - a), ref=(hi[h] if v.sx > 0 else lo[h]) if far else lo[h] if v.sx > 0 else hi[h], right=far, fs=5.4)
    w, tall = (hi[h] - lo[h]) * k, (hi[u] - lo[u]) * k
    s.title(x + w / 2, y + tall + 4 + 2.6 * (sub.count("\n") + 1) * bool(sub), name, fs=7)
    s.text(x + w / 2, y + tall + 2, sub, fs=5.8, ha="center", va="bottom")
    return v
