#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""light_check.py — can light get into the closed container? A manual check, not a commit gate.

    python light_check.py                       # every region, the drum in 8 positions
    python light_check.py --region door --drum 0
    python light_check.py --without 82A          # with that known path left open (repeat for more)

Needs scipy as well as build123d. Each region (the door end; a window round every opening in a wall) is cut into small cubes, `cell` mm on a side. Light floods in from
every face that is outdoors and may turn any corner. The region is dark when it never reaches the container's side. Two solid faces up
to BEAD mm apart count as joined: that is the bead, gasket or press fit between them.

What it cannot tell: whether a bead or weld is really continuous, how well bristles and foam close (both count as solid), light through
a material, seams between two sheets drawn as one, and how much light a path carries. A real dark-room test settles those.
"""
import argparse
import math
import re
import time

import numpy as np
from scipy import ndimage

import container_all
import kernel as K
import tbs_constants as t

BEAD = 3.0
DRUM_AXIS = (t.DRUM_CX, t.DRUM_CY)
DRUM_AT = (0, 40, 90, 140, 180, 220, 270, 320)
ROTOR = re.compile(r"^(Drum shell|Top cap|Bottom cap|Rim angle|Opening-edge channel|Handle stile|Stile end plug|Pull handle \(1871|Brush holder|Strip brush|Drum-lock)")
NOT_SOLID = re.compile(r"ghost|arrow|label|cone|bath|water in|ruler|figure|muslin", re.I)
INSIDE = ((0, t.C_LEN), (0, t.C_WID), (0, t.C_HGT))
SHELL = 45                                                 # the corrugated walls, floor and roof stand within this of the inside faces
SIGHT = 400_000
OFF = (0.23, 0.37, 0.41)                                   # cell centers kept off round-number faces


class Grid:
    def __init__(self, box, cell):
        self.lo, self.hi, self.h = np.array(box[0], float), np.array(box[1], float), float(cell)
        self.n = np.ceil((self.hi - self.lo) / self.h).astype(int)
        self.solid = np.zeros(self.n, bool)
        self.axis = [self.lo[a] + (np.arange(self.n[a]) + OFF[a]) * self.h for a in range(3)]

    def touches(self, lo, hi):
        return all(lo[a] < self.hi[a] and hi[a] > self.lo[a] for a in range(3))

    def spans(self, tris, ax):
        """[(column, from, to)] where lines along `ax` through the cell centers run inside the mesh."""
        b, c = [a for a in range(3) if a != ax]
        U, W = self.axis[b], self.axis[c]
        C, X = [], []
        for q in tris:
            u, w = q[:, b], q[:, c]
            i0, i1 = np.searchsorted(U, u.min()), np.searchsorted(U, u.max())
            k0, k1 = np.searchsorted(W, w.min()), np.searchsorted(W, w.max())
            d = (u[1] - u[0]) * (w[2] - w[0]) - (u[2] - u[0]) * (w[1] - w[0])
            if i0 >= i1 or k0 >= k1 or abs(d) < 1e-9:
                continue
            A, B = U[i0:i1, None], W[None, k0:k1]
            p = ((A - u[0]) * (w[2] - w[0]) - (u[2] - u[0]) * (B - w[0])) / d
            s = ((u[1] - u[0]) * (B - w[0]) - (A - u[0]) * (w[1] - w[0])) / d
            m = (p >= 0) & (s >= 0) & (p + s < 1)
            i, k = np.nonzero(m)
            C.append((i + i0) * self.n[c] + k + k0)
            X.append(q[0, ax] + p[m] * (q[1, ax] - q[0, ax]) + s[m] * (q[2, ax] - q[0, ax]))
        if not C:
            return np.empty((0, 3))
        C, X = np.concatenate(C), np.concatenate(X)
        o = np.lexsort((X, C))
        C, X = C[o], X[o]
        # pair each line's crossings; a line with an odd count is dropped
        start = np.r_[0, np.flatnonzero(np.diff(C)) + 1]
        count = np.diff(np.r_[start, len(C)])
        pos = np.arange(len(C)) - np.repeat(start, count)
        ok = np.repeat(count % 2 == 0, count)
        even = ok & (pos % 2 == 0)
        i = np.flatnonzero(even)
        return np.column_stack([C[i], X[i], X[i + 1]])

    def fill(self, meshes):
        for ax in range(3):
            rows = [self.spans(m, ax) for m in meshes]
            rows = np.concatenate([r for r in rows if len(r)] or [np.empty((0, 3))])
            if not len(rows):
                continue
            rows = rows[np.lexsort((rows[:, 1], rows[:, 0]))]
            col, a, b = rows[:, 0].astype(np.int64), rows[:, 1], rows[:, 2]
            far = np.maximum.accumulate(b + col * 1e5) - col * 1e5     # the furthest any earlier span on the line has reached
            same = np.r_[col[1:] == col[:-1], False]
            gap = np.r_[a[1:] - far[:-1], 1e9]
            join = same & (gap <= BEAD)
            b = np.where(join, np.maximum(b, np.r_[a[1:], 0]), b)
            i0 = np.searchsorted(self.axis[ax], a)
            i1 = np.searchsorted(self.axis[ax], b)
            thin = i1 <= i0                                # a sheet between two cell centers still takes the nearer cell
            i0 = np.where(thin, np.round((((a + b) / 2) - self.lo[ax]) / self.h - OFF[ax]).astype(int), i0)
            i1 = np.where(thin, i0 + 1, i1)
            i0, i1 = np.clip(i0, 0, self.n[ax]), np.clip(i1, 0, self.n[ax])
            others = [self.n[q] for q in range(3) if q != ax]
            d = np.zeros((others[0] * others[1], self.n[ax] + 1), np.int16)
            np.add.at(d, (col, i0), 1)
            np.add.at(d, (col, i1), -1)
            full = (np.cumsum(d[:, :-1], axis=1, dtype=np.int16) > 0).reshape(others[0], others[1], self.n[ax])
            self.solid |= np.moveaxis(full, 2, ax)

    def block(self, box):
        s = tuple(slice(np.searchsorted(self.axis[a], box[a][0]), np.searchsorted(self.axis[a], box[a][1])) for a in range(3))
        self.solid[s] = True


def box(x0, x1, y0, y1, z0, z1):
    return lambda x, y, z: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1) & (z >= z0) & (z <= z1)


def ring(c, r0, r1, a0, a1, axis="z"):
    """Between two radii about a line along `axis` through c, from a0 to a1 on it."""
    k = "xyz".index(axis)

    def f(*p):
        u, w = [p[q] - c[i] for i, q in enumerate(q for q in range(3) if q != k)]
        d = np.hypot(u, w)
        return (d >= r0) & (d <= r1) & (p[k] >= a0) & (p[k] <= a1)
    return f


Y1 = t.C_WID


def both(x0, x1, y0, y1, z0, z1):
    """The box and its mirror image across the container's width."""
    a, b = box(x0, x1, y0, y1, z0, z1), box(x0, x1, Y1 - y1, Y1 - y0, z0, z1)
    return lambda *p: a(*p) | b(*p)


# What the model leaves out because it is a bead, a bought part's own seal or a joint of the container itself. Always counted as closed.
ASSUMED = [
    ("the container's own joints: wall to roof, side rail, floor, door post and corner castings", [
        box(-200, 6000, -80, Y1 + 80, t.C_HGT - 8, t.C_HGT + 24), both(-12, 6000, -80, 1, t.TOP_RAIL_Z0 - 8, t.C_HGT + 24), both(-10, 6000, -80, 1, -80, 12),
        both(-12, 6, -80, 12, -80, t.C_HGT + 24), both(-112, 70, -80, 126, 2294, 2416), both(-112, 70, -80, 126, -180, -57)]),
    ("black sealant, door frame stile to corner post (panel report path 1)", [box(-41, -14, 9, 17, -4, 2364), box(-41, -14, 2345, 2353, -4, 2364)]),
    ("sealant round the cooler stub, along the wall's folds", [ring((t.EVAP_DUCT_X, t.EVAP_DUCT_Z), t.EVAP_STUB_OD / 2 - 4, t.EVAP_WALL_HOLE_D / 2 + 8, -38, 2, "y")]),
    ("the six MC4 bulkheads in their holes in the power panel", [
        ring((t.PWR_PANEL_X + x, t.PWR_PANEL_Z + z), 0, 10, t.PWR_PANEL_FACE_Y - 1, t.PWR_PANEL_FACE_Y + 4, "y") for x in t.PP_MC4_XS for z in t.PP_MC4_ZS]),
]
# The fan ducts must let air through, so the flood is stopped inside each and sight() looks for a straight line instead.
AIR = [box(t.C_LEN - t.DUCT_DEPTH / 2 - 12, t.C_LEN - t.DUCT_DEPTH / 2 - 2, t.FAN_A_YD - 100, t.FAN_A_YD + 100, t.FAN_A_H - 100, t.FAN_A_H + 100),
       box(t.DUCT_DEPTH / 2 + 18, t.DUCT_DEPTH / 2 + 28, t.FAN_B_YD - 100, t.FAN_B_YD + 100, t.FAN_B_H - 100, t.FAN_B_H + 100)]
# Paths already found, each closed here as its decision in docs/build123d-decisions.md proposes, so that a run shows only new ones.
KNOWN = {
    "2": ("round the pinhole adapter, at the wall's folds", [ring((t.PH_X, t.PH_H), 85, 128, -31, 4, "y")]),
    "82A": ("under each center-zone jamb", [both(-3, 54, 644, 703, -1, 220)]),
    "82B": ("under the drum's side seals", [both(-432, -408, 740, 785, 174, 196)]),
    "82C": ("at both ends of the drum brushes", [ring(DRUM_AXIS, 372, 404, 226, 262), ring(DRUM_AXIS, 372, 404, 2084, 2122)]),
    "82D": ("up the open cage posts and jambs", [both(-3, 54, 646, 754, 136, 145)]),
    "83A": ("in the side walls' folds beside the fixed boxes and the apron", [both(3, 42, -40, 1, 0, 2310)]),
    "83B": ("under the ends of the apron base", [box(20, 42, -1, 192, 0, 10), box(20, 42, 2355, Y1 + 1, 0, 10)]),
    "83C": ("through the top seal at the near swing cut", [box(-16, 2, 172, 182, 2255, 2303)]),
    "84": ("round the power panel's outlet", [box(1700, 1790, 16, 21, 1855, 1947)]),
}


def around(x, z, w, h, m=60):
    return (x - w / 2 - m, x + w / 2 + m), (z - h / 2 - m, z + h / 2 + m)


def regions():
    """name: (box low, box high, cell, face the container's inside is on: axis and side)."""
    xb = (t.C_LEN - 420, t.C_LEN + 190)
    out = {"door": ((-930, -70, -70), (200, 2432, 2440), 4, (0, 1))}
    cx, cz = t.PWR_PANEL_X + t.PWR_PANEL_W / 2, t.PWR_PANEL_Z + t.PWR_PANEL_H / 2
    for name, x, z, w, h in (("pinhole", t.PH_X, t.PH_H, 700, 700), ("power panel", cx, cz, t.PWR_PANEL_W, t.PWR_PANEL_H + 100),
                             ("cooler", t.EVAP_DUCT_X, 1850, 300, 700)):
        (x0, x1), (z0, z1) = around(x, z, w, h)
        out[name] = ((x0, -260, z0), (x1, 330, z1), 2, (1, 1))
    (y0, y1), (z0, z1) = around(t.FAN_A_YD, t.FAN_A_H, 380, 380)
    out["fan A"] = ((xb[0], y0, z0), (xb[1], y1, z1), 2, (0, -1))
    (y0, y1), (z0, z1) = around((container_all.C.XPORT_BOX_Y0 + container_all.C.XPORT_BOX_Y1) / 2, (t.XPORT_BOX_Z0 + t.XPORT_BOX_Z1) / 2,
                                container_all.C.XPORT_BOX_Y1 - container_all.C.XPORT_BOX_Y0, t.XPORT_BOX_Z1 - t.XPORT_BOX_Z0)
    out["hose ports"] = ((xb[0], y0, z0), (xb[1], y1, z1), 2, (0, -1))
    return out


def outdoors(g, inside):
    """Cells on the region's faces that stand outside the shell, and the face on the container's side."""
    out, home = np.zeros(g.n, bool), np.zeros(g.n, bool)
    within = [(g.axis[a] > INSIDE[a][0]) & (g.axis[a] < INSIDE[a][1]) for a in range(3)]
    near = [(g.axis[a] > INSIDE[a][0] - SHELL * (a > 0)) & (g.axis[a] < INSIDE[a][1] + SHELL) for a in range(3)]
    for ax in range(3):
        for end in (0, -1):
            pick = [slice(None)] * 3
            pick[ax] = end
            others = [q for q in range(3) if q != ax]
            room = within[others[0]][:, None] & within[others[1]][None, :] & bool(within[ax][end])
            if ax == inside[0] and (end == -1) == (inside[1] > 0):
                home[tuple(pick)] = room
            out[tuple(pick)] |= ~(near[others[0]][:, None] & near[others[1]][None, :] & bool(near[ax][end]))
    return out, home


def route(g, free, start, goal):
    """The shortest way through, as cells."""
    f = np.pad(free, 1)
    step = np.array([f.shape[1] * f.shape[2], f.shape[2], 1])
    F, T = f.ravel(), np.pad(goal, 1).ravel()
    D = np.full(F.size, -1, np.int32)
    edge = np.flatnonzero(np.pad(start & free, 1).ravel())
    D[edge] = k = 0
    while edge.size and not T[edge].any():
        k += 1
        c = np.concatenate([edge + s * q for s in step for q in (-1, 1)])
        edge = np.unique(c[F[c] & (D[c] < 0)])
        D[edge] = k
    p = int(edge[T[edge]][0])
    way = [p]
    while D[p] > 0:
        p = next(int(p + s * q) for s in step for q in (-1, 1) if D[p + s * q] == D[p] - 1)
        way.append(p)
    return [tuple(int(v) - 1 for v in np.unravel_index(q, f.shape)) for q in way[::-1]]


def width(g, free, cell):
    """Free run through a cell along each axis, mm."""
    out = []
    for ax in range(3):
        line = free[tuple(slice(None) if q == ax else cell[q] for q in range(3))]
        i = j = cell[ax]
        while i > 0 and line[i - 1]:
            i -= 1
        while j < len(line) - 1 and line[j + 1]:
            j += 1
        out.append((j - i + 1) * g.h)
    return out


def tell(g, free, way):
    """The narrowest places on the route."""
    at = [(sorted(width(g, free, c))[:2], c) for c in way[2:-2]]
    seen = []
    for (u, w), c in sorted(at, key=lambda q: q[0][0] * q[0][1]):
        pos = [g.axis[a][c[a]] for a in range(3)]
        if all(math.dist(pos, q) > 120 for _, q in seen):
            seen.append(((u, w), pos))
        if len(seen) == 3:
            break
    print("      narrowest: " + "; ".join(f"about {u:.0f} × {w:.0f}mm at X{p[0]:.0f} Yd{p[1]:.0f} Z{p[2]:.0f}" for (u, w), p in seen))
    pts = [way[i] for i in np.linspace(0, len(way) - 1, 14).astype(int)]
    print("      route: " + " > ".join("(" + ", ".join(f"{g.axis[a][c[a]]:.0f}" for a in range(3)) + ")" for c in pts))


def close(g, without):
    x, y, z = g.axis[0][:, None, None], g.axis[1][None, :, None], g.axis[2][None, None, :]
    for f in [f for _, l in ASSUMED for f in l] + AIR + [f for k, (_, l) in KNOWN.items() if k not in without for f in l]:
        g.solid |= f(x, y, z)


def sight(P, box, ax, way, at, reach, center, r):
    """Straight lines into the room from a duct's outdoor mouth (a disc of radius r at `at` on axis `ax`), out of SIGHT random ones."""
    g = Grid(box, 2.5)
    g.fill([triangles(q) for q in P if g.touches(q[2], q[3])])
    rng, others = np.random.default_rng(1), [q for q in range(3) if q != ax]
    a, d = rng.uniform(0, 2 * np.pi, SIGHT), r * np.sqrt(rng.uniform(0, 1, SIGHT))
    p, v = np.empty((SIGHT, 3)), rng.normal(size=(SIGHT, 3))
    p[:, others[0]], p[:, others[1]], p[:, ax] = center[0] + d * np.cos(a), center[1] + d * np.sin(a), at
    v /= np.linalg.norm(v, axis=1)[:, None]
    v[:, ax] = way * abs(v[:, ax])
    live, through = np.arange(SIGHT), 0
    clear = 1 - g.solid[tuple(np.floor((p - g.lo) / g.h).astype(int).T)].mean()
    while len(live):
        p[live] += 2 * v[live]
        i = np.floor((p[live] - g.lo) / g.h).astype(int)
        gone = ((i < 0) | (i >= g.n)).any(1)
        through += int(((p[live[gone], ax] - at) * way > reach).sum())
        live, i = live[~gone], i[~gone]
        live = live[~g.solid[tuple(i.T)]]
    return f"{through} of {SIGHT:,} straight lines get through ({clear:.0%} started in the open)"


def flood(g, inside, verbose=True):
    out, home = outdoors(g, inside)
    free = ~g.solid
    lab, _ = ndimage.label(free)
    ids = np.unique(lab[out & free])
    lit = np.isin(lab, ids[ids > 0]) & home & free
    if not lit.any():
        return "dark"
    if verbose:
        tell(g, free, route(g, free, out, home))
    return f"LIT, {lit.sum() / max(1, (home & free).sum()):.0%} of the inside face"


def parts():
    """[(name, solid, low, high)] of the closed, working container, cargo doors folded back."""
    out = []
    for p in container_all.container("folded")[0] + container_all.contents():
        if NOT_SOLID.search(p.name) or (p.tag in ("Optical Cone", "Image Cone", "Solar Array", "Cargo Doors")):
            continue
        out.append((p.name, p.solid, *K.bounds(p.solid)))
    return out


def triangles(q):
    v, tri = K.mesh(q[1], 0.4, 0.2)
    return np.array(v)[np.array(tri)]


def turned(m, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    q = m - np.array([*DRUM_AXIS, 0])
    return np.stack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c, q[..., 2]], -1) + np.array([*DRUM_AXIS, 0])


DUCTS = {"fan A": (((5400, 900, 1880), (5960, 1460, 2380)), 0, -1, t.C_LEN + 43, 330, (t.FAN_A_YD, t.FAN_A_H), 70),
         "fan B": (((-60, 180, 480), (460, 650, 920)), 0, 1, -20, 330, (t.FAN_B_YD, t.FAN_B_H), 70),
         "cooler box": (((1050, -60, 1420), (1610, 330, 2270)), 1, 1, 32, 190, (t.EVAP_DUCT_X, t.EVAP_DUCT_Z), 90)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", action="append")
    ap.add_argument("--drum", type=float, action="append")
    ap.add_argument("--without", action="append", default=[])
    ap.add_argument("--cell", type=float)
    a = ap.parse_args()
    t0 = time.time()
    P = parts()
    for k in a.without:
        print(f"left open: {k}, {KNOWN[k][0]}")
    print(f"{len(P)} parts, {time.time() - t0:.0f}s", flush=True)
    for name, (lo, hi, cell, inside) in regions().items():
        if a.region and name not in a.region:
            continue
        g = Grid((lo, hi), a.cell or cell)
        near = [q for q in P if g.touches(q[2], q[3])]
        spins = [name == "door" and bool(ROTOR.search(q[0])) and q[3][0] < DRUM_AXIS[0] + 410 for q in near]     # not the apron's brush
        rotor = [triangles(q) for q, k in zip(near, spins) if k]
        g.fill([triangles(q) for q, k in zip(near, spins) if not k])
        still = g.solid.copy()
        for deg in (a.drum or DRUM_AT) if rotor else (None,):
            g.solid = still.copy()
            if rotor:
                g.fill([turned(m, deg) for m in rotor])
            close(g, a.without)
            print(f"{name}{'' if deg is None else f', drum {deg:g}°'}: {flood(g, inside)}   ({len(near)} parts, {time.time() - t0:.0f}s)", flush=True)
    for name, duct in DUCTS.items():
        if not a.region or name in a.region:
            print(f"{name}, line of sight: {sight(P, *duct)}", flush=True)


if __name__ == "__main__":
    main()
