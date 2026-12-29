#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_solid_clash.py — true-shape solid-vs-solid clash check across ALL materials, no SketchUp needed.

check_interference.py --solids compares bounding boxes of SAME-color parts (a drawing-readability check), so a steel
part through an aluminum one was never reported, and a thin arc's box over-reads. This check reads each part's real
shape from the generated .rb (rb_geometry `shapes`: extrusions, the holes / slots / bores cut in them, balls, faceted
hulls) and reports every pair that shares material deeper than ~1mm, whatever the colors.

    python3 src/models/check_solid_clash.py                 # every model
    python3 src/models/check_solid_clash.py lighttrap       # one model (its .rb is regenerated first)
    python3 src/models/check_solid_clash.py lighttrap --no-regen --all   # list the triaged pairs too

METHOD. Two solids overlap only if an edge of one runs inside the other (or one holds the other whole), so every edge of
A, moved ~0.6mm into A's own material (which also catches two bars crossing flush), is cut at each face of A and B and
the pieces between cuts are tested for depth inside both. Exact for flat faces; a circle is its drawn polygon.

NOT CHECKED: fasteners (drawn through undrilled parts by design; `--bolts` checks them), pipe and cable runs (the
pipe passes own them), annotation, ghosts, liquids, hidden parts. Moving parts are read in the pose drawn.

TRIAGE: solid_clash_allowlist.txt lists the accepted pairs, one `part regex | part regex | reason` a line. A reason
starting OPEN is a real clash waiting for a decision: printed every run. Anything else is NEW and exits 1. The depth is to the
nearest surface, so a 3mm sheet passed right through reads 1.5mm.
"""
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

try:
    import numpy as np
except ImportError:
    print("solid clash check SKIPPED: numpy isn't available in this python")
    sys.exit(0)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_interference as ci  # noqa: E402

ALLOWLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solid_clash_allowlist.txt")
_DISPLAY = re.compile(r"^(Type |Cargo door leaf|IMAGE CIRCLE)|handle swing", re.I)
# the swing component builds the leaf with its old full-width seals, then erases them in Ruby (generate_lighttrap_model)
_ERASED = re.compile(r"^EPDM seal (left|right|bottom L|bottom R|top)$")
INSET = 0.6                       # mm an edge is moved into its own part before testing
DEPTH = 0.5                       # mm inside the other part that counts as shared material
_NOT_SOLID = re.compile(r"\b(water in|bath|liquid|swing zone|zone|envelope|sweep|exclusion|clearance|cone|mount hole|recess|socket)\b"
                        r"|\bM\d+ tap\b", re.I)


class Extrusion:
    """A polygon swept along a vector, in its own (u, v, w) frame."""

    def __init__(self, poly, vec, cut):
        P, V = np.asarray(poly, float), np.asarray(vec, float)
        keep = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-6
        P = P[keep]
        self.cut, self.o = cut, P[0]
        n = np.cross(P, np.roll(P, -1, 0)).sum(0)
        n /= np.linalg.norm(n)
        self.h = float(V @ n)
        if self.h < 0:
            n, self.h = -n, -self.h
        u = P[1] - P[0]
        u = u - (u @ n) * n
        u /= np.linalg.norm(u)
        self.M = np.array([u, np.cross(n, u), n])
        self.shear = (self.M @ V)[:2] / self.h               # zero unless swept off-square
        self.p = ((P - self.o) @ self.M.T)[:, :2]
        x, y = self.p.T
        if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() < 0:
            self.p = self.p[::-1]
        self.q = np.roll(self.p, -1, 0)
        self.pts = np.vstack([P, P + V])

    def local(self, X):
        L = (X - self.o) @ self.M.T
        L[..., :2] -= L[..., 2:3] * self.shear
        return L

    def world(self, uv, w):
        uvw = np.column_stack([uv + w * self.shear, np.full(len(uv), w)])
        return uvw @ self.M + self.o

    def depth(self, X):
        """Signed depth of points X inside (+) or outside (−)."""
        L = self.local(X)
        a, d = self.p, self.q - self.p
        r = L[:, None, :2] - a
        t = np.clip((r * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
        e = np.sqrt(((r - t[..., None] * d) ** 2).sum(-1)).min(1)
        y, ay, by = L[:, None, 1], a[:, 1], self.q[:, 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = a[:, 0] + (y - ay) * d[:, 0] / d[:, 1]
        inside = (((ay > y) != (by > y)) & (L[:, None, 0] < xc)).sum(1) % 2 == 1
        return np.minimum(np.where(inside, e, -e), np.minimum(L[:, 2], self.h - L[:, 2]))

    def crossings(self, S, E):
        """Parameters t where each segment S→E meets a side plane or a cap."""
        s, e = self.local(S), self.local(E)
        g = e - s
        d = self.q - self.p
        nx, ny = d[:, 1], -d[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            side = ((self.p[:, 0] - s[:, None, 0]) * nx + (self.p[:, 1] - s[:, None, 1]) * ny) / (g[:, None, 0] * nx + g[:, None, 1] * ny)
            caps = np.stack([-s[:, 2], self.h - s[:, 2]], 1) / g[:, 2:3]
        return np.hstack([side, caps])

    def edges(self):
        """The part's edges moved INSET into the material (outward from the bore for a cut), plus its center line."""
        d = self.q - self.p
        ln = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
        nrm = np.column_stack([-d[:, 1], d[:, 0]]) / ln[:, None]            # inward (counter-clockwise outline)
        size = min(self.h, *np.ptp(self.p, axis=0))
        k = min(INSET, 0.35 * size) * (-1 if self.cut else 1)
        prev = np.roll(nrm, 1, 0)
        ring = self.p + k * (nrm + prev) / np.maximum(1 + (nrm * prev).sum(1), 0.3)[:, None]
        c = min(INSET, 0.35 * self.h)
        a, b = self.world(ring, c), self.world(ring, self.h - c)
        S, E = [a, a, b], [b, np.roll(a, -1, 0), np.roll(b, -1, 0)]
        if not self.cut:
            m = self.p.mean(0)[None]
            S.append(self.world(m, c)), E.append(self.world(m, self.h - c))
        return np.vstack(S), np.vstack(E)


class Ball:
    cut = False

    def __init__(self, c, r):
        self.c, self.r = np.asarray(c, float), r
        self.pts = np.vstack([self.c - r, self.c + r])

    def depth(self, X):
        return self.r - np.linalg.norm(X - self.c, axis=1)

    def crossings(self, S, E):
        g, f = E - S, S - self.c
        a, b, c = (g * g).sum(1), 2 * (f * g).sum(1), (f * f).sum(1) - self.r ** 2
        disc = np.sqrt(np.maximum(b * b - 4 * a * c, 0))
        a = np.maximum(a, 1e-12)
        return np.column_stack([(-b - disc) / (2 * a), (-b + disc) / (2 * a)])

    def edges(self):
        t = np.linspace(0, 2 * np.pi, 13)
        k = self.r - min(INSET, 0.35 * self.r)
        S, E = [], []
        for i, j in ((0, 1), (1, 2), (0, 2)):
            P = np.tile(self.c, (13, 1))
            P[:, i] += k * np.cos(t)
            P[:, j] += k * np.sin(t)
            S.append(P[:-1]), E.append(P[1:])
        return np.vstack(S), np.vstack(E)


class Hull:
    """A convex faceted part (a domed screw head)."""
    cut = False

    def __init__(self, faces):
        self.pts = np.unique(np.round(np.vstack([np.asarray(f, float) for f in faces]), 4), axis=0)
        c = self.pts.mean(0)
        self.n, self.d = [], []
        for f in faces:
            f = np.asarray(f, float)
            n = np.cross(f, np.roll(f, -1, 0)).sum(0)
            ln = np.linalg.norm(n)
            if ln < 1e-9:
                continue
            n /= ln
            if n @ (c - f[0]) > 0:
                n = -n
            self.n.append(n), self.d.append(n @ f[0])
        self.n, self.d = np.array(self.n), np.array(self.d)
        self.c = c

    def depth(self, X):
        return (self.d - X @ self.n.T).min(1)

    def crossings(self, S, E):
        with np.errstate(divide="ignore", invalid="ignore"):
            return (self.d - S @ self.n.T) / ((E - S) @ self.n.T)

    def edges(self):
        S = self.pts + (self.c - self.pts) * 0.1
        return S, np.tile(self.c, (len(S), 1))


class Part:
    def __init__(self, g):
        self.n, self.p, self.tg = g["n"], g["p"], g["tg"]
        self.prims = [Extrusion(a, b, cut) if k == "ext" else Ball(a, b) if k == "ball" else Hull(a)
                      for k, cut, a, b in g["shapes"] if k != "ext" or np.linalg.norm(b) > 1e-6]
        pts = np.vstack([q.pts for q in self.prims if not q.cut])
        self.mn, self.mx = pts.min(0), pts.max(0)

    def depth(self, X):
        add = np.max([q.depth(X) for q in self.prims if not q.cut], axis=0)
        cuts = [-q.depth(X) for q in self.prims if q.cut]
        return np.minimum(add, np.min(cuts, axis=0)) if cuts else add


def _edges_inside(A, B):
    """Deepest shared point found on A's edges: (depth, point) or None."""
    lo, hi = np.maximum(A.mn, B.mn) - 1, np.minimum(A.mx, B.mx) + 1
    S, E = (np.vstack(x) for x in zip(*(q.edges() for q in A.prims)))
    keep = ((np.minimum(S, E) <= hi) & (np.maximum(S, E) >= lo)).all(1)
    S, E = S[keep], E[keep]
    if not len(S):
        return None
    best = None
    for i in range(0, len(S), 200):
        s, e = S[i:i + 200], E[i:i + 200]
        T = np.hstack([q.crossings(s, e) for q in A.prims + B.prims])
        T = np.where(np.isfinite(T), np.clip(T, 0, 1), 0)
        T = np.sort(np.hstack([np.zeros((len(s), 1)), T, np.ones((len(s), 1))]), axis=1)
        w = T[:, 1:] - T[:, :-1]
        row, col = np.nonzero(w * np.linalg.norm(e - s, axis=1)[:, None] > 0.2)
        if not len(row):
            continue
        for f in (0.5, 0.15, 0.85):
            t = T[row, col] + f * w[row, col]
            X = s[row] + t[:, None] * (e - s)[row]
            X = X[((X >= lo) & (X <= hi)).all(1)]
            if not len(X):
                continue
            db = B.depth(X)
            hit = db > 0.05
            if not hit.any():
                continue
            X, db = X[hit], db[hit]
            ok = A.depth(X) > 0.05
            if ok.any():
                k = np.argmax(np.where(ok, db, -1))
                if best is None or db[k] > best[0]:
                    best = (float(db[k]), X[k])
    return best


def clash(A, B):
    """(depth, point) when A and B share material, else None."""
    lim = [min(DEPTH, 0.3 * min(np.ptp(np.vstack([q.pts for q in P.prims if not q.cut]), axis=0))) for P in (A, B)]
    hits = [h for h in (_edges_inside(A, B), _edges_inside(B, A)) if h]
    hits = [h for h in hits if h[0] >= min(lim)]
    return max(hits, key=lambda h: h[0]) if hits else None


def checked(g):
    n = g["n"].lower()
    return bool(n and g["shapes"]) and not g["hidden"] and ci.is_readable_solid(n) and not _NOT_SOLID.search(n) \
        and ci.classify(g["n"])[0] not in ("pipe", "skip")


def installed(data):
    """Drop what isn't installed geometry: the bracket catalog, the Movement demos, the ghosted door leaves (closed at
    their built pose) and a part drawn twice in one place (the drum inside its revolving component)."""
    seen, out = set(), []
    for g in data:
        k = (g["n"], tuple(round(v) for v in g["mn"] + g["mx"]))
        if k in seen or "(Movement " in g["n"] or _DISPLAY.search(g["n"]) or _ERASED.search(g["n"]) or g["p"] == "Cantilever Types":
            continue
        seen.add(k)
        out.append(g)
    return out


def one_part(a, b):
    """Sub-features of one purchased valve or fitting (body, block, spout, handle)."""
    return ci._cots_base(a.lower()) == ci._cots_base(b.lower()) and a != b


def family(name):
    """A part name with its station numbers dropped, so ×8 of one joint report once."""
    return re.sub(r"(?<![\w.×/-])\d+(?![\w.×/-])", "#", re.sub(r" (BL|BR|TL|TR)$", " <corner>", name)).strip()


def candidates(parts):
    mn, mx = np.array([p.mn for p in parts]), np.array([p.mx for p in parts])
    out = []
    for i in range(len(parts) - 1):
        o = np.minimum(mx[i], mx[i + 1:]) - np.maximum(mn[i], mn[i + 1:])
        out += [(i, i + 1 + j) for j in np.nonzero((o > 0.3).all(1))[0]]
    return out


def check_model(name, regen=True):
    data = ci._load_offline(name, regen=regen)["g"]
    parts = [Part(g) for g in installed(data) if checked(g)]
    found, pairs = {}, candidates(parts)
    for i, j in pairs:
        A, B = parts[i], parts[j]
        k = tuple(sorted((family(A.n), family(B.n))))
        h = None if one_part(A.n, B.n) else clash(A, B)
        if h:
            e = found.setdefault(k, {"n": 0, "depth": 0.0})
            e["n"] += 1
            if h[0] > e["depth"]:
                e.update(depth=h[0], at=[round(float(c)) for c in h[1]], ex=(A.n, B.n))
    return name, len(parts), len(pairs), found


def allowed():
    rows = []
    if os.path.exists(ALLOWLIST):
        for line in open(ALLOWLIST, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                a, b, why = (c.strip() for c in line.split(" | ", 2))
                rows.append((a, b, why))
    return rows


def reason(k, rows):
    """The allowlist line that covers the pair k, or None. A back-reference in one pattern reads the other's group."""
    for i, (a, b, _) in enumerate(rows):
        for x, y in (k, k[::-1]):
            m = re.search(a, x)
            if m and re.search(re.sub(r"\\1", lambda _: re.escape(m.group(1)), b), y):
                return i
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.path.insert(0, os.path.join(ci._ROOT_DIR, "src", "generators"))
    import deps
    models = args or [n for n, e in deps.ENTRIES.items() if e["kind"] == "model"]
    rows, used, new = allowed(), set(), 0
    is_open = [why.startswith("OPEN") for *_, why in rows]
    opened = {}
    with ProcessPoolExecutor(max_workers=min(4, len(models))) as pool:
        for name, np_, nc, found in pool.map(check_model, models, ["--no-regen" not in sys.argv] * len(models)):
            row = {k: reason(v["ex"], rows) for k, v in found.items()}
            fresh = [k for k in found if row[k] is None]
            used |= {i for i in row.values() if i is not None}
            new += len(fresh)
            for k, i in row.items():
                if i is not None and is_open[i]:
                    opened.setdefault(i, (name, k, found[k]))
            print(f"{name}: {np_} parts, {len(found)} joints share material: {len(fresh)} NEW, {len(found) - len(fresh)} on the allowlist")
            for k in sorted(found if "--all" in sys.argv else fresh, key=lambda k: -found[k]["depth"]):
                v = found[k]
                print(f"  {'NEW' if row[k] is None else 'ok '} {v['depth']:5.1f}mm ×{v['n']:<3d} {v['ex'][0]}  ×  {v['ex'][1]}   @ {tuple(v['at'])}")
    for i, (name, k, v) in sorted(opened.items()):
        print(f"  {rows[i][2]}   [{name}, near {tuple(v['at'])}]")
    if not args:
        for i in sorted(set(range(len(rows))) - used):
            print(f"  UNUSED allowlist line: {rows[i][0]} | {rows[i][1]}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
