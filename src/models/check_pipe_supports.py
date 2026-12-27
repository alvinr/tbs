# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Pipe-support + connection audit for the water model (water.skp source, no SketchUp needed).

Three checks, all run against an in-process build of generate_pinhole_water_panel:

  floating_clips   — every P-clip strap must sit ON a pipe/tube centerline.  A clip whose pipe turned
                     away (an elbow/jog moved under it) is a support bracket holding nothing.
  ply_penetrations — a pipe may cross a plywood panel only along its thin axis, through a drilled
                     hole at least as big as the pipe; no hole, an undersized hole, or a pipe running
                     inside the ply fails (the clash checker treats ply as passable, so it can't see this).
  collapsed_elbows — (also: every ruby_pipe_run leg must be axis-aligned — a leg that moves on two axes
                     is drawn as a diagonal pipe no one can build.)
                     every elbow in a ruby_pipe_run needs straight leg on both sides (one tangent
                     length at a run end, two between elbows).  A shorter leg shrinks the swept elbow,
                     so the run no longer meets its port/fitting cleanly (how the pump connections broke
                     when the riser planes crowded the pump ports, 2026-11-18).  Ratchet: legs that were
                     already short are listed in pipe_elbow_allowlist.txt; anything NEW fails.
  fitting_spacing  — fittings need real pipe between them (they cannot overlap): a run that ends in a tee must
                     enter along one of the tee's port axes, with its last elbow clear of the tee's socket
                     (tee port reach + elbow tangent); a check valve must sit on straight pipe clear of the
                     elbows and tees at both ends of its leg.  Same ratchet allowlist ("fitting: …").

    python3 src/models/check_pipe_supports.py            # report; exit 1 on a failure
    python3 src/models/check_pipe_supports.py --baseline # rewrite the collapsed-elbow allowlist
"""
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_HERE, os.path.join(_HERE, "..", "generators")]
ALLOWLIST = os.path.join(_HERE, "pipe_elbow_allowlist.txt")
_NUM = r"(-?[\d.]+?)\.mm"


def build_instrumented():
    """Build water.rb in-process, recording every elbow whose legs are too short for it, every
    straight pipe segment, and every plywood part (with its drilled holes)."""
    import tbs_draw as d
    import generate_corridor_water_panel as cp
    short = set()
    segs, plies = [], []
    runs, tees, cvs = [], [], []
    orig_tee, orig_cv = cp.tee, cp.check_valve

    def wrap_tee(nm, cx, cy, cz, run="x", branch="z-", color=None, r=cp.RP):
        half, bl = (cp.TEE40_1IN["HALF"], cp.TEE40_1IN["H"]) if r > cp.RP else (cp.TEE40_HALF["HALF"], cp.TEE40_HALF["H"])
        tees.append((nm, (float(cx), float(cy), float(cz)), run, branch, half, bl))
        return orig_tee(nm, cx, cy, cz, run, branch, color, r)

    def wrap_cv(nm, px, py, pz, axis, color=None, size="1/2"):
        cvs.append((nm, (float(px), float(py), float(pz)), axis, cp.CV_SMC685["L"]))
        return orig_cv(nm, px, py, pz, axis, color, size)
    orig = d.ruby_pipe_run
    orig_pipe, orig_box = d.ruby_pipe, d.ruby_box

    def wrap_pipe(name, p1, p2, r, *a, **k):
        segs.append((name, tuple(map(float, p1)), tuple(map(float, p2)), float(r)))
        return orig_pipe(name, p1, p2, r, *a, **k)

    def wrap_box(name, x, y, z, w, dd, h, color=None, *a, **k):
        if color == d.C_PLY and "block" not in name:
            plies.append((name, (x, y, z), (x + w, y + dd, z + h), k.get("holes") or [], k.get("hole_axis"),
                          k.get("cutouts") or []))
        return orig_box(name, x, y, z, w, dd, h, color, *a, **k)

    def wrap(name, waypoints, r, color=None, alpha=None, elbow_r=None, n=16, seg=8, mute=0.0, min_bend=None):
        if min_bend:                                   # a flexible cable: ruby_pipe_run itself refuses a bend under its limit
            return orig(name, waypoints, r, color, alpha, elbow_r, n, seg, mute, min_bend)
        R = elbow_r if elbow_r is not None else 2.0 * r
        V = []
        for p in waypoints:
            q = tuple(float(c) for c in p)
            if not V or math.dist(q, V[-1]) > 1e-6:
                V.append(q)
        diag = [i for i in range(1, len(V)) if sum(abs(V[i][k] - V[i - 1][k]) > 0.5 for k in range(3)) > 1]
        W = [V[0]]                                     # merge collinear points (no elbow there — as ruby_pipe_run does)
        for i in range(1, len(V) - 1):
            u = [V[i][k] - W[-1][k] for k in range(3)]
            w = [V[i + 1][k] - V[i][k] for k in range(3)]
            cr = math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            if cr > 1e-6 * (math.hypot(*u) * math.hypot(*w) + 1e-9) or sum(u[k] * w[k] for k in range(3)) < 0:
                W.append(V[i])
        V = W + [V[-1]] if len(V) > 1 else V

        def turn(i):                                   # bend angle at interior vertex i (0 at the ends)
            if i <= 0 or i >= len(V) - 1:
                return 0.0
            u = [V[i][k] - V[i - 1][k] for k in range(3)]
            w = [V[i + 1][k] - V[i][k] for k in range(3)]
            return math.acos(max(-1.0, min(1.0, sum(u[k] * w[k] for k in range(3)) / (math.hypot(*u) * math.hypot(*w)))))
        Tn = [R * math.tan(turn(i) / 2.0) for i in range(len(V))]
        # A diagonal leg is allowed only as a standard 45° offset (both of its ends turn exactly 45°) or as a pipe leaning under a degree.
        for i in range(1, len(V)):
            if sum(abs(V[i][k] - V[i - 1][k]) > 0.5 for k in range(3)) > 1:
                lean = max(turn(i - 1), turn(i)) < d.PIPE_LEAN
                if not lean and not (abs(math.degrees(turn(i - 1)) - 45) < 1 and abs(math.degrees(turn(i)) - 45) < 1):
                    short.add(f"{name} @diagonal leg {i}")
        for i in range(1, len(V)):                     # each leg must hold the elbows at both of its ends
            if math.dist(V[i], V[i - 1]) < 0.98 * (Tn[i - 1] + Tn[i]):
                short.add(f"{name} @vertex {i - 1 if Tn[i - 1] >= Tn[i] else i}")
        runs.append((name, V, Tn))
        return orig(name, waypoints, r, color, alpha, elbow_r, n, seg, mute)

    d.ruby_pipe_run, d.ruby_pipe, d.ruby_box = wrap, wrap_pipe, wrap_box
    cp.tee, cp.check_valve = wrap_tee, wrap_cv
    try:
        import generate_pinhole_water_panel as pw
        ruby = pw.build()
    finally:
        d.ruby_pipe_run, d.ruby_pipe, d.ruby_box = orig, orig_pipe, orig_box
        cp.tee, cp.check_valve = orig_tee, orig_cv
    emitted = [(n, V, Tn) for n, V, Tn in runs if f'"{n}' in ruby]
    return ruby, short, segs, plies, fitting_spacing(emitted, [t for t in tees if f'"{t[0]}' in ruby],
                                                      [c for c in cvs if f'"{c[0]}' in ruby])


def fitting_spacing(runs, tees, cvs, tol=0.5):
    """Fittings that overlap: a run entering a tee off the tee's port axes or with its last elbow inside the
    tee's socket, and a check valve that runs into an elbow or tee at either end of its straight leg."""
    AX = {"x": 0, "y": 1, "z": 2}
    out = set()

    def tee_at(p):
        for t in tees:
            if math.dist(p, t[1]) <= t[4] + tol:
                return t
        return None

    def reach(t, u):                                   # the tee's port reach along unit vector u (out of the tee), None = no port there
        nm, c, run, branch, half, bl = t
        k = max(range(3), key=lambda i: abs(u[i]))
        if abs(u[k]) < 0.999:
            return None
        if k == AX[run]:
            return half
        if k == AX[branch[0]] and (u[k] > 0) == ("+" in branch):
            return bl
        return None
    for name, V, Tn in runs:
        if len(V) < 2:
            continue
        for e, prev in ((0, 1), (len(V) - 1, len(V) - 2)):
            t = tee_at(V[e])
            if not t:
                continue
            L = math.dist(t[1], V[prev])
            u = [(V[prev][i] - t[1][i]) / (L or 1e-9) for i in range(3)]
            rr = reach(t, u)
            if rr is None:
                out.add(f"{name} → {t[0]}: enters off the tee's port axes")
            elif L < 0.98 * (rr + (Tn[prev] if 0 < prev < len(V) - 1 else 0)):
                out.add(f"{name} → {t[0]}: elbow inside the tee socket ({L:.0f}mm, needs {rr + Tn[prev]:.0f}mm)")
    for nm, c, axis, cl in cvs:
        k = AX[axis]
        hit = None
        for name, V, Tn in runs:
            for i in range(1, len(V)):
                a, b = V[i - 1], V[i]
                if abs(abs(b[k] - a[k]) - math.dist(a, b)) > tol or _dseg(c, a, b) > tol:
                    continue
                hit = (name, V, Tn, i)
                break
            if hit:
                break
        if not hit:
            out.add(f"{nm}: not on a straight pipe leg along {axis}")
            continue
        name, V, Tn, i = hit
        for j in (i - 1, i):
            t = tee_at(V[j]) if j in (0, len(V) - 1) else None
            need = cl / 2 + (Tn[j] if 0 < j < len(V) - 1 else 0) + (t[4] if t else 0)
            if math.dist(c, V[j]) < 0.98 * need:
                out.add(f"{nm}: overlaps the {'tee ' + t[0] if t else 'elbow'} at the end of its leg on {name} "
                        f"({math.dist(c, V[j]):.0f}mm, needs {need:.0f}mm)")
    return sorted(out)


def _ring(c, d, r, n=36):
    """n points on the circle of radius r round c, square to the unit vector d."""
    k = min(range(3), key=lambda i: abs(d[i]))
    u = [(i == k) - d[k] * d[i] for i in range(3)]
    s = math.hypot(*u)
    u = [v / s for v in u]
    w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    return [[c[i] + r * (math.cos(a) * u[i] + math.sin(a) * w[i]) for i in range(3)] for a in (2 * math.pi * j / n for j in range(n))]


def ply_penetrations(segs, plies, bite=1.0):
    """Pipes that enter a plywood part.  A pipe may pass THROUGH a ply panel only along its thin axis
    and only through a drilled hole at least as big as the pipe; any other overlap (no hole, an
    undersized hole, or a pipe running inside/along the panel) is reported."""
    AX = {"x": 0, "y": 1, "z": 2}
    PLANE = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}
    out = {}
    for nm, a, b, r in segs:
        if "stripe" in nm or r <= 0:
            continue
        L = math.dist(a, b)
        if L < 1e-6:
            continue
        dirv = [(b[i] - a[i]) / L for i in range(3)]
        n = max(2, int(L / 2.0))
        for pn, lo, hi, holes, hax, cuts in plies:
            if any(max(a[i], b[i]) + r < lo[i] or min(a[i], b[i]) - r > hi[i] for i in range(3)):
                continue
            for k in range(n + 1):
                q = [a[i] + dirv[i] * L * k / n for i in range(3)]
                inside = True
                for i in range(3):
                    if abs(dirv[i]) > 0.99:            # along the pipe axis: the centerline itself
                        inside &= lo[i] < q[i] < hi[i]
                    else:                              # across it: the pipe wall bites in by > `bite`
                        inside &= lo[i] - (r - bite) < q[i] < hi[i] + (r - bite)
                if not inside:
                    continue
                if hax and max(map(abs, dirv)) < 0.99:   # on the slant the box above is too wide: test the wall itself
                    i0, i1 = PLANE[hax]
                    wall = [w for w in _ring(q, dirv, r - bite) if all(lo[i] < w[i] < hi[i] for i in range(3))]
                    if all(any(a0 <= w[i0] <= a1 and b0 <= w[i1] <= b1 for a0, a1, b0, b1 in cuts)
                           or any(math.hypot(w[i0] - ha, w[i1] - hb) <= hr for ha, hb, hr in holes) for w in wall):
                        continue
                if hax and cuts:                       # inside a routed cutout / edge notch: no ply there
                    i0, i1 = PLANE[hax]
                    sp = [(q[i], q[i]) if abs(dirv[i]) > 0.99 else (q[i] - r + 0.5, q[i] + r - 0.5) for i in (i0, i1)]
                    if any(a0 <= sp[0][0] and sp[0][1] <= a1 and b0 <= sp[1][0] and sp[1][1] <= b1 for a0, a1, b0, b1 in cuts):
                        continue
                ok = False
                if hax and abs(dirv[AX[hax]]) > 0.99:
                    i0, i1 = PLANE[hax]
                    ok = any(math.hypot(q[i0] - ha, q[i1] - hb) + r <= hr + 0.5 for ha, hb, hr in holes) or \
                        any(a0 <= q[i0] - r + 0.5 and q[i0] + r <= a1 + 0.5 and b0 <= q[i1] - r + 0.5 and q[i1] + r <= b1 + 0.5
                            for a0, a1, b0, b1 in cuts)
                if not ok:
                    key = (nm, pn)
                    if key not in out:
                        out[key] = f"{nm} → {pn} at ({q[0]:.0f},{q[1]:.0f},{q[2]:.0f})" + (
                            " — passes through with no/undersized hole" if hax and abs(dirv[AX[hax]]) > 0.99
                            else " — runs inside the ply")
                    break
    return sorted(out.values())


def _axes(ruby):
    """Centerline segments of every straight pipe (ruby_pipe) and round body/tube (ruby_cylinder)."""
    segs = []
    for m in re.finditer(r'grp\.name = "([^"]*)"\n\s*ge = grp\.entities\n\s*vec = Geom::Vector3d\.new\('
                         + _NUM + ", " + _NUM + ", " + _NUM + r"\)\n\s*circle = ge\.add_circle\(\["
                         + _NUM + "," + _NUM + "," + _NUM + r"\], vec, " + _NUM, ruby):
        v = [float(m.group(i)) for i in (2, 3, 4)]
        a = [float(m.group(i)) for i in (5, 6, 7)]
        segs.append((m.group(1), a, [a[i] + v[i] for i in range(3)]))
    for m in re.finditer(r'grp\.name = "([^"]*)"\n\s*ge = grp\.entities\n\s*circle = ge\.add_circle\(\['
                         + _NUM + "," + _NUM + "," + _NUM + r"\], \[([-\d,]+)\], " + _NUM
                         + r".*?cface\.pushpull\(" + _NUM + r"\)", ruby, re.S):
        c = [float(m.group(i)) for i in (2, 3, 4)]
        nrm = [float(x) for x in m.group(5).split(",")]
        h = float(m.group(7))
        segs.append((m.group(1), c, [c[i] + nrm[i] * h for i in range(3)]))
    return [s for s in segs if "stripe" not in s[0]]


def _dseg(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    L2 = sum(x * x for x in ab) or 1e-9
    t = max(0.0, min(1.0, sum((p[i] - a[i]) * ab[i] for i in range(3)) / L2))
    return math.dist(p, [a[i] + t * ab[i] for i in range(3)])


def floating_clips(ruby, tol=3.0):
    """P-clip straps (not shim blocks, not the Cct-C cable clips) with no pipe through them."""
    segs = _axes(ruby)
    out = []
    for m in re.finditer(r'grp\.name = "([^"]*P-clip)"\n\s*face = grp\.entities\.add_face\((.*?)\)\n.*?'
                         r"pushpull\(([-\d.]+)\.mm\)", ruby, re.S):
        nm = m.group(1)
        if nm.startswith("Cct"):
            continue
        P = [[float(v) for v in re.findall(_NUM, p)] for p in re.findall(r"\[([^\]]*)\]", m.group(2))]
        if len(P) > 4:                                  # a one-piece P-shaped clamp prism: the loop center is the
            ax = next(k for k in range(3) if max(q[k] for q in P) - min(q[k] for q in P) < 1e-6)   # extrusion axis
            arc = P[2:]                                  # its arc points (after the 2 tab corners)
            c0 = [sum(q[k] for q in arc) / len(arc) for k in range(3)]
            h = float(m.group(3))
            probe = [tuple(c0[k] + (h * j / 10 if k == ax else 0) for k in range(3)) for j in range(11)]
            best = min(min(_dseg(q, a, b) for q in probe) for _, a, b in segs)
            if best > tol:
                out.append(f"{nm} at X{c0[0]:.0f} Z{c0[2]:.0f} — nearest pipe {best:.1f}mm away")
            continue
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        cx, cz = (min(xs) + max(xs)) / 2, P[0][2] + float(m.group(3)) / 2
        probe = [(cx, min(ys) + k * (max(ys) - min(ys)) / 20, cz) for k in range(21)]
        best = min(min(_dseg(q, a, b) for q in probe) for _, a, b in segs)
        if best > tol:
            out.append(f"{nm} at X{cx:.0f} Z{cz:.0f} — nearest pipe {best:.1f}mm away")
    # loop clamps (a cylinder): the pipe runs along the loop's own axis
    for m in re.finditer(r'grp\.name = "([^"]*P-clip)"\n\s*ge = grp\.entities\n\s*circle = ge\.add_circle\(\[([^\]]*)\], '
                         r'\[([^\]]*)\].*?pushpull\(([-\d.]+)\.mm\)', ruby, re.S):
        nm = m.group(1)
        if nm.startswith("Cct"):
            continue
        c0 = [float(v) for v in re.findall(_NUM, m.group(2))]
        nv = [float(v) for v in m.group(3).split(",")]
        h = float(m.group(4))
        probe = [tuple(c0[i] + nv[i] * h * k / 10 for i in range(3)) for k in range(11)]
        best = min(min(_dseg(q, a, b) for q in probe) for _, a, b in segs)
        if best > tol:
            out.append(f"{nm} at X{c0[0]:.0f} Z{c0[2]:.0f} — nearest pipe {best:.1f}mm away")
    return out


def run(baseline=False):
    ruby, short, segs, plies, fits = build_instrumented()
    if baseline:
        ply = [f"ply: {m.split(' at (')[0]}" for m in ply_penetrations(segs, plies)]
        with open(ALLOWLIST, "w") as f:
            f.write("# Pre-existing short elbow legs + ply penetrations (ratchet baseline — shrink this, never grow it)\n")
            f.write("\n".join(sorted(short) + sorted(ply) + sorted(f"fitting: {m.split(' (')[0]}" for m in fits)) + "\n")
        return []
    allowed = set()
    if os.path.exists(ALLOWLIST):
        allowed = {ln.strip() for ln in open(ALLOWLIST) if ln.strip() and not ln.startswith("#")}
    msgs = [f"floating clip: {m}" for m in floating_clips(ruby)]
    msgs += [f"ply penetration: {m}" for m in ply_penetrations(segs, plies)
             if f"ply: {m.split(' at (')[0]}" not in allowed]
    msgs += [f"collapsed elbow (leg shorter than its elbow — bad connection): {s}"
             for s in sorted(short - allowed)]
    msgs += [f"fitting overlap: {m}" for m in fits if f"fitting: {m.split(' (')[0]}" not in allowed]
    return msgs


if __name__ == "__main__":
    msgs = run(baseline="--baseline" in sys.argv)
    for m in msgs:
        print("  " + m)
    print(f"{len(msgs)} pipe-support/connection problem(s)")
    sys.exit(1 if msgs else 0)
