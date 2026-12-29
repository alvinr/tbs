# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hole_table.py — number a part's holes on a view and list where each one is, for boards with too many to dimension one by one."""
import kernel as K
import tbs_constants as t
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm

PILOT = {4.17: ("#8", 3), 3.51: ("#6", 2.5), 4.83: ("#10", t.WS10_PILOT_D), 6.15: ("#14", t.SMS14_PILOT_D)}


def spot(s, v, taken, x, z, r, wide, edge):
    """The nearest place beside a hole for its number, in page mm, clear of the other holes, numbers and edges of the part."""
    far = lambda q: min((max(abs(q[0] - a) - wa, abs(q[1] - b) - wb) for a, b, wa, wb in taken), default=99)
    best = None
    for d in (0, 0.8, 1.8, 3, 4.5, 6.5):
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            q = (x + sx * (r + wide / 2 + 0.5 + d), z + sz * (r + 1.5 + d))
            room = min(far((q[0] + a, q[1] + b)) for a in (-wide / 2, 0, wide / 2) for b in (-0.8, 0, 0.8))
            near = min((abs(q[n] - e) - (wide / 2 if n == 0 else 1) for n, e in edge), default=9)
            score = (min(room, 0.3) + min(near, 0.3), -d)
            if best is None or score > best[0]:
                best = (score, q)
    return best[1]


def spread(vals, gap):
    """The values pushed apart to at least `gap`, each group staying centered on its own."""
    groups = []
    for q in vals:
        groups.append([q])
        while len(groups) > 1:
            a, b = groups[-2], groups[-1]
            if sum(b) / len(b) - sum(a) / len(a) >= gap * (len(a) + len(b)) / 2:
                break
            groups[-2:] = [a + b]
    return [sum(g) / len(g) + gap * (i - (len(g) - 1) / 2) for g in groups for i in range(len(g))]


def along(s, v, key, xs, datum, base, foot, fs=5.8, gap=3.1):
    """Distances from `datum` to each x, in one line under the view at page height `base`; `foot(x)` is the lowest point the witness line starts from."""
    page = lambda q: v.x + (q - v.x0) * v.sx * v.k
    xs = sorted(xs, key=page)
    for q, at in zip(xs, spread([page(q) for q in xs], gap)):
        v.line([q, q], [foot(q), v.Z(base)], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4, clip=False)
        v.line([q, v.X(at)], [v.Z(base), v.Z(base - 3)], color=C_DIM, lw=0.5, zorder=7, clip=False)
        s.text(at, base - 3.6, fmt_mm(round(abs(q - datum), 1)), fs=fs, rotation=90, ha="center", va="top", color=C_DIM)
    s.given.setdefault(key, set()).update(xs)


def drilled(s, v, key, tag, first=1, use=None, fs=5, mark=0, place=None):
    """The holes of a part that face the view, numbered from the top down: [number, diameters on that line, from its left end as drawn, from its lower edge, what it is for]. mark: half the size of a symbol drawn over each hole, mm. place: {number: page mm from the hole} where
    the nearest clear place is on another line of the sheet."""
    p = s.by[key]
    h, u, n = v.look[0], v.look[2], v.look[4]
    lo, hi = K.bounds(p.solid)
    px = lambda q: v.x + (q - v.x0) * v.sx * v.k
    pz = lambda q: v.y + (q - v.z0) * v.sz * v.k
    ends, feet = sorted((px(lo[h]), px(hi[h]))), sorted((pz(lo[u]), pz(hi[u])))
    at = {}
    for c, r in K.holes(p.solid, n):
        at.setdefault((round(c[h], 1), round(c[u], 1)), set()).add(round(2 * r, 2))
    order = sorted(at, key=lambda q: (-round(pz(q[1]) / v.k), px(q[0])))
    half = {q: max(mark, *(d / 2 for d in at[q])) * v.k for q in order}
    mine = [(px(a), pz(b), half[a, b], half[a, b]) for a, b in order]
    taken = s.__dict__.setdefault("numbered", []) + mine
    rows = []
    for i, q in enumerate(order, first):
        a, b = px(q[0]), pz(q[1])
        word = f"{tag}{i}"
        wide = len(word) * fs * 0.215
        x, z = (a + place[word][0], b + place[word][1]) if word in (place or {}) else spot(s, v, taken, a, b, half[q], wide, [(0, e) for e in ends] + [(1, e) for e in feet])
        s.text(x, z, word, fs=fs, ha="center", va="center")
        taken.append((x, z, wide / 2, 0.9))
        for axis, c in ((h, q[0]), (u, q[1])):
            s.given.setdefault((key, axis), set()).add(c)
        rows.append([word, " + ".join(f"Ø{d:g}" for d in sorted(at[q])), fmt_mm(round((a - ends[0]) / v.k, 1)), fmt_mm(round((b - feet[0]) / v.k, 1))]
                    + ([next((j.name for j in s.js if key in (*j.through, j.into) and abs(j.at[h] - q[0]) < 0.1 and abs(j.at[u] - q[1]) < 0.1), "")] if use else []))
    s.numbered = taken
    return rows


def made(s, key, n, at, way, use, bits=PILOT):
    """(the hole in words, what it is for) at `at`, {axis: coordinate}, of a hole along axis n seen looking `way` along it. use: {fastener: what it holds}. bits: {screw size: (its name, its drill)}."""
    here = lambda q: all(abs(q[a] - c) < 0.15 for a, c in at.items())
    j = next((j for j in s.js if key in (*j.through, j.into) and here(j.at)), None)
    if j and key in j.through:
        return fmt_dia(round(j.hole or j.cat["d"] + 0.5, 1)) + (", countersunk" + ("" if j.d[n] * way > 0 else " behind") if j.cat["kind"] == "flat" else ""), use[j.name]
    if j:
        name, d = min(bits.items(), key=lambda q: abs(q[0] - j.cat["d"]))[1]
        return f"{fmt_dia(d)} × {fmt_mm(int(j.cat['L'] - j.grip))} pilot, {name}", use[j.name]
    return fmt_dia(round(next(2 * r for c, r in K.holes(s.by[key].solid, n) if here(c)), 1)), ""


def holes(s, v, key, tag, made, first=1, **k):
    """Rows for the sheet's hole table, each hole drawn and numbered on the view: [number, drill, from the left end as drawn, from the lower edge, what it is for]. made: made() of this module, or the sheet's own."""
    n, h, u = v.look[4], v.look[0], v.look[2]
    lo, hi = K.bounds(s.by[key].solid)
    rows = drilled(s, v, key, tag, first, **k)
    left, out = lo[h] if v.sx > 0 else hi[h], []
    small = 0.5 / v.k
    for word, _, a, b in rows:
        up = float(b[:-2].replace(",", ""))
        at = {h: left + v.sx * float(a[:-2].replace(",", "")), u: lo[u] + up if v.sz > 0 else hi[u] - up}
        *wide, r = sorted((q for c, q in K.holes(s.by[key].solid, n) if all(abs(c[i] - e) < 0.15 for i, e in at.items())), reverse=True)
        v.circle(at[h], at[u], max(small, r), fc="white", ec=C_OUT, lw=0.7, zorder=9)
        for q in wide:
            v.circle(at[h], at[u], q, fc="none", ec="#555555", lw=0.6, ls=(0, (3, 1.5)), zorder=9)
        what, use = made(s, key, n, at, v.look[5])
        out.append([word, what, a, b, use])
    return out
