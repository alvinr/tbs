#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_film_plane_motion.py — does the film-plane corner mechanism actually TILT and SWING?

The static clash audit (check_interference.py) only tests the parked pose. The rigid film plane turns about
each corner's U-joint, so anything that does not rotate with the frame but sits inside the frame's sweep is
hit as soon as the plane moves (the 2026-10-21 corner rebuild put both cross-slide bars behind the frame and
nothing noticed). This reads the LIVE film-plane-mechanism (or overview) model and, for each installed corner,
steps the plane through tilt × swing about that corner's U-joint centre, testing every moving/static pair with
an oriented-box separating-axis test. The round/hex rod-end parts (eye housing, ball, race, spacers, bolt, shank,
nuts) and the R-ended clevis legs are tested as their TRUE shapes instead — cylinders, hex prisms and the
clevis_leg_profile() prism, rebuilt from the part's kind (its name) + its bounding box: the smaller part's surface
is point-sampled and tested against the other's exact signed distance, since a box around a round part reports
clashes and clearances that are not there.

Each part near a corner is put in one group by its name:
  FRAME  — rotates with the plane: film frame angles, ACM, muslin, corner plate, output stub + U-joint output yoke, frame bolts
  JOINT  — rides the U-joint, no rotation: U-joint input yoke, input stub, spin bushing, collar, X-carriage hanger, X carriage
  ZCAR   — rides the joint in Z only: Z (tilt) carriage, X (purple) bar
  FIXED  — stays with the depth rail / walls: everything else (Z bar + spacer, skate, carriage plate, rail, saddles)

Two take-up cases:
  worst — the joint does not slide (nothing centres the plane), so the frame turns about a fixed point
  even  — the plane stays centred: each joint slides inboard by its share of the foreshortening
Depth: the plane is swept centred on its rails (--depth mid, the pose the rail-depth combined limit is defined at);
--depth park sweeps it where the model parks it (racked fully back, FP_Y), where the frame meets the far-wall seats.

    python3 src/models/check_film_plane_motion.py            # worst + even, all four corners
    python3 src/models/check_film_plane_motion.py --json F   # read a saved model dump instead of SketchUp
    python3 src/models/check_film_plane_motion.py --clearance 5   # also list each corner's 5 closest true-shape pairs
Exit status 1 when any pose clashes.
"""
import argparse, json, math, os, re, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "generators"))
from tbs_constants import MAX_TILT_DEG, MAX_SWING_DEG, FP_W, FP_H, FP_Y, FP_Y_MIN, UJOINT_ANGLE, clevis_leg_profile

RUBY = r'''
require 'json'
m = Sketchup.active_model
out = []
demo_tags = ["Movement", "Shell", "Plane Tilt", "Plane Swing", "Plane Combo", "Corner Display", "Labels"]
walk = lambda { |ents, t|
  ents.each { |e|
    next unless e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
    next if e.respond_to?(:hidden?) && e.hidden?
    next if demo_tags.include?(e.layer.name)          # demo copies (whole-plane DCs may sit posed) — not the real corners
    tt = t * e.transformation
    sub = e.is_a?(Sketchup::Group) ? e.entities : e.definition.entities
    pts = []
    sub.grep(Sketchup::Face).each { |f| f.vertices.each { |v| p = tt * v.position; pts << [p.x.to_mm, p.y.to_mm, p.z.to_mm] } }
    unless pts.empty? || e.name.to_s.empty?
      xs = pts.map { |p| p[0] }; ys = pts.map { |p| p[1] }; zs = pts.map { |p| p[2] }
      out << {n: e.name.to_s, mn: [xs.min, ys.min, zs.min], mx: [xs.max, ys.max, zs.max]}
    end
    walk.call(sub, tt)
  }
}
walk.call(m.entities, Geom::Transformation.new)
({title: m.title.to_s, g: out}).to_json
'''

TAGS = ("TL", "TR", "BL", "BR")
DEMO = re.compile(r"Movement|whole plane|\(\d+,\d+\)|LABEL|Labels|Rod end boot", re.I)
FRAME_SHARED = re.compile(r"^(Film frame 2x2|Film-plane ACM|Film Plane Screen)")
FRAME_CORNER = re.compile(r"^(Corner plate|Output stub|Frame-corner bolt|U-joint output yoke|Rod end (ball|spacer|bolt|clevis))")
JOINT = re.compile(r"^(U-joint|Input stub|Spin bushing|Shaft collar|X-carriage hanger|Hanger bolt|X \(swing\) carriage|X carriage gib|Rod end (body|shank|jam))")
ZCAR = re.compile(r"^(Z \(tilt\) carriage|Horizontal X|X-way stop)")
RIDE = re.compile(r"^(Acetal roller|Carriage plate|Cam-brake|TR brake|J1 screw|Keeper (axle|roller)|Load axle|Vertical Z|Way stop|Z-bar)")   # rides the skate along the rail
DESIGNED = [("Output stub", "U-joint"),        # the U-joint flexes about the output stub by design
            ("Corner plate", "U-joint"),       # its output yoke turns WITH the plate (1mm gap); only the input half stays put
            ("U-joint output yoke", "U-joint input yoke"),   # the two yokes flex about the joint centre
            ("Z (tilt) carriage", "Vertical Z"), ("Z (tilt) carriage", "Z-bar spacer"),   # the Z carriage rides its way
            ("Z (tilt) carriage", "Z-bar screw"),
            ("Horizontal X", "X-way stop"), ("Vertical Z", "Z-way stop"),   # the end-stop set screws thread through their own ways
            ("Rod end ball", "Rod end body"), ("Rod end bolt", "Rod end body"), ("Rod end ball race", "Rod end body")]   # the ball, its races and the bolt through it sit in the housing bore (modelled solid; the ±32.5° cone is checked analytically)
REGION = 450                                   # mm around the U-joint centre that can meet this corner's frame
SAMPLE = 0.5                                   # mm between surface samples on a true-shape part (distance error ≤ SAMPLE/√2)
NEAR = 25                                      # mm: --clearance tracks true-shape pairs whose boxes come this close
TRUE_SHAPE = [("Rod end ball race", "cyl", 0), ("Rod end ball", "cyl", 0), ("Rod end body", "cyl", 0),   # name prefix → kind, axis
              ("Rod end spacer", "cyl", 0), ("Rod end bolt head", "hex", 0), ("Rod end bolt locknut", "hex", 0),   # (0/1/2 = X/Y/Z);
              ("Rod end bolt", "cyl", 0), ("Rod end shank", "cyl", 1), ("Rod end jam nut", "hex", 1),            # first match wins
              ("Rod end clevis nut", "hex", 1), ("Rod end clevis screw", "cyl", 1), ("Rod end clevis U leg", "leg", 0)]


def tag_of(name):
    m = re.search(r" (TL|TR|BL|BR)( \d+| far| near)?$", name)
    return m.group(1) if m else None


def load(path=None):
    if path:
        return json.load(open(path))
    from sketchup_client import send_ruby
    return json.loads(send_ruby(RUBY))


def clip(b, c, r):
    lo = [max(b[0][i], c[i] - r) for i in range(3)]
    hi = [min(b[1][i], c[i] + r) for i in range(3)]
    return (lo, hi) if all(h > l for l, h in zip(lo, hi)) else None


def rot(tilt, swing):
    a, b = math.radians(tilt), math.radians(swing)
    rx = [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]
    rz = [[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]
    return [[sum(rz[i][k] * rx[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def obb(box, R=None, pivot=(0, 0, 0), shift=(0, 0, 0)):
    """(centre, axes, half-extents) of an AABB optionally rotated by R about `pivot`, then shifted."""
    lo, hi = box
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    h = [(hi[i] - lo[i]) / 2 for i in range(3)]
    if R is None:
        return [c[i] + shift[i] for i in range(3)], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], h
    d = [c[i] - pivot[i] for i in range(3)]
    c2 = [pivot[i] + sum(R[i][k] * d[k] for k in range(3)) + shift[i] for i in range(3)]
    axes = [[R[0][j], R[1][j], R[2][j]] for j in range(3)]
    return c2, axes, h


def penetration(A, B):
    """Smallest overlap along the 15 separating axes; <= 0 means the boxes are apart."""
    ca, ua, ea = A
    cb, ub, eb = B
    t = [cb[i] - ca[i] for i in range(3)]
    dot = lambda p, q: p[0] * q[0] + p[1] * q[1] + p[2] * q[2]
    cross = lambda p, q: [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
    best = float("inf")
    for L in ua + ub + [cross(a, b) for a in ua for b in ub]:
        n = math.sqrt(dot(L, L))
        if n < 1e-9:
            continue
        L = [x / n for x in L]
        ra = sum(ea[i] * abs(dot(ua[i], L)) for i in range(3))
        rb = sum(eb[i] * abs(dot(ub[i], L)) for i in range(3))
        best = min(best, ra + rb - abs(dot(t, L)))
        if best <= 0:
            return best
    return best


def _poly(sh, verts):
    """Attach a convex 2D profile (CCW) to an extruded shape: edge starts, vectors, outward normals, offsets."""
    V = np.array(verts, float)
    if np.sum(V[:, 0] * np.roll(V[:, 1], -1) - np.roll(V[:, 0], -1) * V[:, 1]) < 0:
        V = V[::-1]
    e = np.roll(V, -1, axis=0) - V
    n = np.stack([e[:, 1], -e[:, 0]], axis=1) / np.linalg.norm(e, axis=1)[:, None]
    sh.update(kind="poly", V=V, e=e, n=n, o=np.sum(n * V, axis=1))
    return sh


def shape_of(name, box, C):
    """A part's true shape in a local frame (origin c, rows E = u, v, w; w = the extrusion / cylinder axis) from its
    kind + its AABB; a plain box when it is not a round/hex rod-end part or its AABB does not fit the kind."""
    lo, hi = np.array(box[0], float), np.array(box[1], float)
    d, c = hi - lo, (lo + hi) / 2
    as_box = {"kind": "box", "c": c, "E": np.eye(3), "h": d / 2}
    kind, ax = next(((k, a) for p, k, a in TRUE_SHAPE if name.startswith(p)), (None, None))
    if kind is None:
        return as_box
    cu, cv = [i for i in range(3) if i != ax]
    if kind == "leg":                                  # profile (height from the base underside, across) — the base is
        P = np.array(clevis_leg_profile(24), float)    # the end of the long cross extent farther from the joint centre
        hu, hv = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        fit = [(i, j) for i, j in ((cu, cv), (cv, cu)) if abs(d[i] - hu) < 0.5 and abs(d[j] - hv) < 0.5]
        if not fit:
            return as_box
        cu, cv = fit[0]
        s = 1.0 if C[cu] > c[cu] else -1.0
        org = c.copy()
        org[cu] = lo[cu] if s > 0 else hi[cu]
        E = np.zeros((3, 3)); E[0, cu] = s; E[1, cv] = 1; E[2, ax] = 1
        return _poly({"c": org, "E": E, "hl": d[ax] / 2}, P - [0, (P[:, 1].min() + P[:, 1].max()) / 2])
    if kind == "hex":                                  # corners on the long cross extent, flats on the short
        if d[cv] > d[cu]:
            cu, cv = cv, cu
        if abs(d[cu] / d[cv] - 2 / math.sqrt(3)) > 0.05:
            return as_box
        E = np.zeros((3, 3)); E[0, cu] = 1; E[1, cv] = 1; E[2, ax] = 1
        rc = d[cu] / 2
        return _poly({"c": c, "E": E, "hl": d[ax] / 2}, [(rc * math.cos(math.radians(60 * k)), rc * math.sin(math.radians(60 * k))) for k in range(6)])
    if abs(d[cu] - d[cv]) > 0.1 * max(d[cu], d[cv]) + 0.2:
        return as_box
    E = np.zeros((3, 3)); E[0, cu] = 1; E[1, cv] = 1; E[2, ax] = 1
    return {"kind": "cyl", "c": c, "E": E, "hl": d[ax] / 2, "r": max(d[cu], d[cv]) / 2}


def samples(sh):
    """Surface points of a shape in its local frame (cached), ~SAMPLE apart."""
    if "S" in sh:
        return sh["S"]
    lin = lambda a, b: np.linspace(a, b, max(2, int(math.ceil(abs(b - a) / SAMPLE)) + 1))
    pts = []
    if sh["kind"] == "box":
        h = sh["h"]
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]
            U, W = np.meshgrid(lin(-h[i], h[i]), lin(-h[j], h[j]))
            for f in (-h[ax], h[ax]):
                q = np.zeros((U.size, 3)); q[:, ax] = f; q[:, i] = U.ravel(); q[:, j] = W.ravel(); pts.append(q)
    else:
        hl = sh["hl"]
        if sh["kind"] == "cyl":
            r = sh["r"]
            ring = lambda rr: np.linspace(0, 2 * math.pi, max(1, int(math.ceil(2 * math.pi * rr / SAMPLE))), endpoint=False)
            rim = np.array([(r * math.cos(t), r * math.sin(t)) for t in ring(r)])
            cap = np.array([(rr * math.cos(t), rr * math.sin(t)) for rr in lin(0, r) for t in ring(rr)])
        else:
            V, e = sh["V"], sh["e"]
            rim = np.vstack([V[k] + np.outer(lin(0, 1)[:-1], e[k]) for k in range(len(V))])
            U, W = np.meshgrid(lin(V[:, 0].min(), V[:, 0].max()), lin(V[:, 1].min(), V[:, 1].max()))
            g = np.stack([U.ravel(), W.ravel()], axis=1)
            cap = np.vstack([rim, g[np.all(g @ sh["n"].T - sh["o"] <= 0, axis=1)]])
        for w in lin(-hl, hl):
            pts.append(np.column_stack([rim, np.full(len(rim), w)]))
        for w in (-hl, hl):
            pts.append(np.column_stack([cap, np.full(len(cap), w)]))
    sh["S"] = np.vstack(pts)
    sh["A"] = len(sh["S"])
    return sh["S"]


def sdf(sh, P):
    """Exact signed distance (mm, < 0 inside) of local-frame points P to the shape."""
    if sh["kind"] == "box":
        q = np.abs(P) - sh["h"]
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0)
    ax = np.abs(P[:, 2]) - sh["hl"]
    if sh["kind"] == "cyl":
        d2 = np.hypot(P[:, 0], P[:, 1]) - sh["r"]
    else:
        Q = P[:, :2]
        d2 = (Q @ sh["n"].T - sh["o"]).max(axis=1)
        out = d2 > 0
        if out.any():
            R = Q[out, None, :] - sh["V"][None]
            t = np.clip(np.sum(R * sh["e"][None], axis=2) / np.sum(sh["e"] ** 2, axis=1)[None], 0, 1)
            d2[out] = np.linalg.norm(R - t[..., None] * sh["e"][None], axis=2).min(axis=1)
    return np.where((d2 > 0) | (ax > 0), np.hypot(np.maximum(d2, 0), np.maximum(ax, 0)), np.maximum(d2, ax))


def place(sh, R=None, pivot=(0, 0, 0), shift=(0, 0, 0)):
    """(origin, axes) of a shape optionally rotated by R about `pivot`, then shifted — as obb()."""
    if R is None:
        return sh["c"] + shift, sh["E"]
    R = np.array(R)
    return np.asarray(pivot) + R @ (sh["c"] - pivot) + shift, sh["E"] @ R.T


def true_gap(sa, pa, sb, pb):
    """Signed clearance (mm, < 0 = overlap depth) between two placed shapes: the part with fewer surface samples
    is sampled against the other's exact distance field."""
    samples(sa); samples(sb)
    if sa["A"] > sb["A"]:
        sa, pa, sb, pb = sb, pb, sa, pa
    (ca, Ea), (cb, Eb) = pa, pb
    return float(sdf(sb, sa["S"] @ (Ea @ Eb.T) + (ca - cb) @ Eb.T).min())


def designed(a, b):
    return any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p, q in DESIGNED)


def check_corner(parts, tag, mode, tol, poses, near=0):
    uj = [p for p in parts if (p["n"].startswith("U-joint") or p["n"].startswith("Rod end ball")) and tag_of(p["n"]) == tag and "boot" not in p["n"]]
    if not uj:
        return None
    C = [(min(p["mn"][i] for p in uj) + max(p["mx"][i] for p in uj)) / 2 for i in range(3)]
    cin = 1 if tag[1] == "L" else -1
    sz = 1 if tag[0] == "B" else -1
    groups = {"FRAME": [], "JOINT": [], "ZCAR": [], "FIXED": []}
    for p in parts:
        n, t = p["n"], tag_of(p["n"])
        if DEMO.search(n):
            continue
        box = clip((p["mn"], p["mx"]), C, REGION)
        if box is None:
            continue
        if FRAME_SHARED.match(n) or (t == tag and FRAME_CORNER.match(n)):
            groups["FRAME"].append((n, box, shape_of(n, box, C)))
        elif t == tag and JOINT.match(n):
            groups["JOINT"].append((n, box, shape_of(n, box, C)))
        elif t == tag and ZCAR.match(n):
            groups["ZCAR"].append((n, box, shape_of(n, box, C)))
        elif FRAME_CORNER.match(n) or JOINT.match(n) or ZCAR.match(n):
            continue                                   # another corner's moving parts
        else:
            groups["FIXED"].append((n, box, shape_of(n, box, C)))
    hits, close = {}, {}
    for tilt, swing in poses:
        R = rot(tilt, swing)
        dx = dz = 0.0
        if mode == "even":
            dx = cin * (FP_W / 2) * (1 - math.cos(math.radians(swing)))
            dz = sz * (FP_H / 2) * (1 - math.cos(math.radians(tilt)))
        moved = {
            "FRAME": [(n, obb(bx, R, C, (dx, 0, dz)), sh, place(sh, R, C, (dx, 0, dz))) for n, bx, sh in groups["FRAME"]],
            "JOINT": [(n, obb(bx, shift=(dx, 0, dz)), sh, place(sh, shift=(dx, 0, dz))) for n, bx, sh in groups["JOINT"]],
            "ZCAR": [(n, obb(bx, shift=(0, 0, dz)), sh, place(sh, shift=(0, 0, dz))) for n, bx, sh in groups["ZCAR"]],
            "FIXED": [(n, obb(bx), sh, place(sh)) for n, bx, sh in groups["FIXED"]],
        }
        pairs = [("FRAME", "JOINT"), ("FRAME", "ZCAR"), ("FRAME", "FIXED"), ("JOINT", "FIXED"), ("ZCAR", "FIXED")]
        for ga, gb in pairs:
            for na, A, sa, pa in moved[ga]:
                for nb, B, sb, pb in moved[gb]:
                    if designed(na, nb):
                        continue
                    d = penetration(A, B)
                    if sa["kind"] != "box" or sb["kind"] != "box":
                        if d <= 0 and -d >= (NEAR if near else 0):
                            continue                   # the boxes are apart, so the true shapes inside them are too
                        g = true_gap(sa, pa, sb, pb)
                        key = (na, nb)
                        if key not in close or g < close[key][2]:
                            close[key] = (tilt, swing, g)
                        d = -g
                    if d > tol:
                        key = (na, nb)
                        if key not in hits or abs(tilt) + abs(swing) < abs(hits[key][0]) + abs(hits[key][1]):
                            hits[key] = (tilt, swing, d)
    return C, hits, close


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", help="read a saved model dump instead of the live SketchUp model")
    ap.add_argument("--dump", help="write the live model dump to this file")
    ap.add_argument("--tol", type=float, default=0.5, help="ignore overlaps shallower than this (mm)")
    ap.add_argument("--step", type=float, default=10, help="angle step (deg)")
    ap.add_argument("--clearance", type=int, default=0, metavar="N", help="also list each corner's N closest true-shape (rod-end) pairs")
    ap.add_argument("--depth", choices=("mid", "park"), default="mid", help="sweep centred on the rails (mid) or where the model parks it (park)")
    a = ap.parse_args()
    data = load(a.json)
    if a.dump:
        json.dump(data, open(a.dump, "w"))
    parts = data["g"]
    if a.depth == "mid":
        dy = (FP_Y_MIN + FP_Y) / 2 - FP_Y
        moves = lambda n: not DEMO.search(n) and any(r.match(n) for r in (FRAME_SHARED, FRAME_CORNER, JOINT, ZCAR, RIDE))
        parts = [dict(p, mn=[p["mn"][0], p["mn"][1] + dy, p["mn"][2]], mx=[p["mx"][0], p["mx"][1] + dy, p["mx"][2]])
                 if moves(p["n"]) else p for p in parts]
    ang = lambda mx: sorted({round(mx * k / max(1, math.ceil(mx / a.step)), 1) for k in range(-math.ceil(mx / a.step), math.ceil(mx / a.step) + 1)})
    from film_plane_poses import on_rails
    poses = [(t, s) for t in ang(MAX_TILT_DEG) for s in ang(MAX_SWING_DEG)          # inside the published combined limit:
             if on_rails(abs(t), abs(s))                                             # every skate on its rail (rail depth)
             and math.cos(math.radians(t)) * math.cos(math.radians(s)) >= math.cos(math.radians(UJOINT_ANGLE)) - 1e-9]
    print(f"model={data['title']}  depth={a.depth}  poses={len(poses)} (tilt ±{MAX_TILT_DEG}°, swing ±{MAX_SWING_DEG}°, inside the rail-depth combined limit)")
    bad = 0
    for mode in ("worst", "even"):
        for tag in TAGS:
            r = check_corner(parts, tag, mode, a.tol, poses, a.clearance)
            if r is None:
                print(f"  [{mode}] {tag}: no U-joint found")
                continue
            C, hits, close = r
            bad += len(hits)
            print(f"  [{mode}] {tag} (U-joint centre X{C[0]:.0f} Y{C[1]:.0f} Z{C[2]:.0f}): {len(hits)} clashing pairs")
            for (na, nb), (t, s, d) in sorted(hits.items(), key=lambda kv: abs(kv[1][0]) + abs(kv[1][1])):
                print(f"      tilt {t:+5.1f}° swing {s:+5.1f}°  {d:5.1f}mm  {na[:58]}  ×  {nb[:58]}")
            if a.clearance:
                print(f"      closest true-shape pairs (min clearance over the sweep):")
                for (na, nb), (t, s, g) in sorted(close.items(), key=lambda kv: kv[1][2])[:a.clearance]:
                    print(f"      tilt {t:+5.1f}° swing {s:+5.1f}°  {g:5.1f}mm  {na[:58]}  ×  {nb[:58]}")
    print("PASS" if bad == 0 else f"FAIL — {bad} clashing pairs")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
