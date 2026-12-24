# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Transport-swing clearance check: the hinged panel + drum bay swing SWING_LOCK_DEG about the pivot post for
transport, but every model draws them deployed, so the clash checker never sees the swept volume.

Builds the swinging assembly in-process (generate_lighttrap_model — the "Panel Swing" dynamic component), samples
its faces into a point cloud, and sweeps every point through 0..SWING_LOCK_DEG about (PIVOT_X, PIVOT_YD). Each FIXED
part near the pinhole wall (built in-process from the overview) is tested against the sweep; a part is hit when
any swept point passes inside its box. Parts that are removed, stowed or folded for transport are excluded by name; the left film-rail STUBS + their L brackets
stay (only the removable sections lift out), so they are tested. A part in scope whose shape can't be read is an error,
never a silent skip (unread_parts).

    python3 src/models/check_swing_sweep.py            # report; exit 1 on a hit
    python3 src/models/check_swing_sweep.py --margin 25  # also flag parts the sweep passes within 25mm of
"""
import bisect
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_HERE, os.path.join(_HERE, "..", "generators")]
_NUM = r"(-?[\d.]+?)\.mm"

# Overview components holding FIXED parts that live in the swing's reach (pinhole wall / ceiling / floor near the
# cargo-door end). The swinging assembly itself, its door frame + seals, and the shell are not obstacles.
OBSTACLE_COMPONENTS = ("Lighting & Wiring", "Electrical", "EP External Wiring (PV + E-stop)", "Evap Cooler & Duct",
                       "TAP-01 + Spray Supply", "Skid plumbing", "Pinhole Assembly", "Corridor Pump Wiring (Cct C)",
                       "Processing Tray", "Walkways", "Film Plane Mechanism", "Chemistry Shelf")
# Removed, stowed or folded for transport (operating manual §5.5) — not in the room when the panel swings.
TRANSPORT_AWAY = re.compile(r"removable|evap cooler \(|flex duct|push-in coupling|cooler cord|lift-?out|left walkway|"
                            r"\bTL\b|\bBL\b|film rail .*left|shelf board|shelf lip|chem.*shelf (board|top)|"
                            r"apron strip|label|ghost|leader", re.I)
# Parts drawn inside the swing component that are NOT on the panel while it swings: the removable walkway grates and
# pull-out apron strips (+ their latches) come out first, and the transport stays go on only once it is swung.
TRANSPORT_STAYS = re.compile(r"U-rail STUB|Rail far flange|FP far-left|Rail joint L bracket|Rail joint thumb screw", re.I)   # TL/BL film-rail parts that stay put for transport: the stub, its far-wall flange + bolts, its far-joint L + thumb screw
# the swing DC builds the full panel then ERASES the un-split corners + full-width seals (generate_lighttrap_model), and the
# fixed film-plane left rig is emitted inside the same ruby block — neither swings
SWING_ERASED = re.compile(r"^(EPDM seal left|EPDM seal right|EPDM seal bottom L$|EPDM seal bottom R$|EPDM seal top$)"
                          r"|^(U-rail|Rail far flange|Rail joint|Bridge |Saddle|Seat |FP |Hub )")
SWING_NOT_MOVING = re.compile(r"removable|apron strip|draw latch|latch keeper|latch bail|\bstay\b|clevis|turnbuckle", re.I)
_REGION = (-1000, 2700, -45, 2400, 0, 2400)   # X, Yd, Z window the swing can reach at the door end (both walls)
# The light trap's OWN fixed parts (lighttrap ruby): the door frame, the fixed left box + ply, the fixed far strip.
# Their EPDM / brush seals are designed contacts; and a part the closed leaf already touches is only a hit if the
# swing still runs into it past LT_START_DEG (the first fraction of a degree is the seal/butt line opening).
LT_FIXED_COMPONENTS = ("Fixed Door Frame", "Fixed left panel", "Fixed far box")
LT_DESIGNED_CONTACT = re.compile(r"EPDM|brush|bristle", re.I)
LT_START_DEG = 0.5
LT_SWING_THROUGH = re.compile(r"Cam latch", re.I)   # leaf parts that pass THROUGH the fixed box by design (the released cam + shank leave by its slot)


_SEG = 40.0   # skew pipes are cut to this length (mm), so each piece's box stays close to the pipe


def _ring(c, n, r, k=24):
    """k points on the circle of radius r about c, normal n (any direction)."""
    ln = math.hypot(*n)
    n = [q / ln for q in n]
    a = min(range(3), key=lambda j: abs(n[j]))
    e = [1.0 if j == a else 0.0 for j in range(3)]
    u = [n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0]]
    lu = math.hypot(*u)
    u = [q / lu for q in u]
    w = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
    return [tuple(c[i] + r * (math.cos(2 * math.pi * j / k) * u[i] + math.sin(2 * math.pi * j / k) * w[i]) for i in range(3))
            for j in range(k)]


def _round_part(name, line, vec, center):
    """Faces of the round shapes tbs_draw emits off the principal axes: ruby_pipe (a circle pushed along `vec`),
    ruby_elbow (a mesh of 16-point rings) and ruby_sphere (a half disc revolved about `_c`)."""
    m = re.search(r"add_circle\(\[([^\]]*)\],\s*vec,\s*([\d.]+)\.mm", line)
    if m and vec:
        c, r = [float(v) for v in re.findall(_NUM, m.group(1))], float(m.group(2))
        k = 1 if sum(abs(q) > 1e-6 for q in vec) == 1 else max(1, math.ceil(math.hypot(*vec) / _SEG))
        d = tuple(q / k for q in vec)
        return [(name, _ring([c[i] + d[i] * j for i in range(3)], vec, r), d) for j in range(k)]
    if re.match(r"\s*ix = \[\[", line):
        Q = [tuple(map(float, q)) for q in re.findall(r"\[\s*" + _NUM + r"\s*,\s*" + _NUM + r"\s*,\s*" + _NUM + r"\s*\]", line)]
        return [(name, Q[j:j + 32], (0.0, 0.0, 0.0)) for j in range(0, len(Q) - 16, 16)]
    m = re.search(r"add_arc\(_c,.*?([\d.]+)\.mm, 0, Math::PI", line)
    if m and center:
        r, k = float(m.group(1)), 6
        zs = [-r + 2 * r * j / k for j in range(k + 1)]
        return [(name, _ring((center[0], center[1], center[2] + a), (0, 0, 1), math.sqrt(r * r - min(abs(a), abs(b)) ** 2 if a * b > 0 else r * r)),
                 (0.0, 0.0, b - a)) for a, b in zip(zs, zs[1:])]
    return []


def _faces(ruby):
    """(name, [corner points], extrude_vec) for every ruby_box/prism face + circles, pipes, elbows and spheres as polygons."""
    out, name, vec, center = [], None, None, None
    lines = ruby.split("\n")
    for i, line in enumerate(lines):
        m = re.search(r'grp\.name = "([^"]*)"', line)
        if m:
            name, vec, center = m.group(1), None, None; continue
        if name is None:
            continue
        m = re.search(r"\b(vec = Geom::Vector3d|_c = Geom::Point3d)\.new\((.*)\)", line)
        if m:
            q = tuple(float(v) for v in re.findall(_NUM, m.group(2)))
            if m.group(1).startswith("vec"): vec = q
            else: center = q
            continue
        rnd = _round_part(name, line, vec, center)
        if rnd:
            out += rnd
            continue
        m = re.search(r"add_face\((\[.*\])\)", line)
        if m:
            P = [tuple(map(float, t)) for t in re.findall(r"\[\s*" + _NUM + r"\s*,\s*" + _NUM + r"\s*,\s*" + _NUM + r"\s*\]", m.group(1))]
            ax, d = None, 0.0
            for nxt in lines[i + 1:i + 4]:
                a = re.search(r"face\.normal\.([xyz]) < 0", nxt)
                if a: ax = "xyz".index(a.group(1))
                p = re.search(r"pushpull\((-?[\d.]+)\.mm\)", nxt)
                if p: d = float(p.group(1)); break
            v = [0.0, 0.0, 0.0]
            if ax is not None: v[ax] = d
            if len(P) >= 3: out.append((name, P, tuple(v)))
            continue
        m = re.search(r"add_circle\(\[([^\]]*)\],\s*\[([^\]]*)\],\s*([\d.]+)\.mm", line)
        if m:
            c = [float(v) for v in re.findall(_NUM, m.group(1))]
            n = [float(v) for v in m.group(2).split(",")]
            r = float(m.group(3))
            k = max(range(3), key=lambda j: abs(n[j]))
            u, w = [j for j in range(3) if j != k]
            P = []
            for a in range(0, 360, 15):
                q = list(c); q[u] += r * math.cos(math.radians(a)); q[w] += r * math.sin(math.radians(a)); P.append(tuple(q))
            h = 0.0
            for nxt in lines[i + 1:i + 6]:
                p = re.search(r"pushpull\((-?[\d.]+)\.mm\)", nxt)
                if p: h = float(p.group(1)); break
            v = [0.0, 0.0, 0.0]; v[k] = h * (1 if n[k] >= 0 else -1)
            out.append((name, P, tuple(v)))
    return out


def _sample(P, v, step=40.0):
    """Points over a planar polygon (fan-triangulated) and its extruded copy."""
    pts = []
    for off in (0.0, 1.0):
        Q = [tuple(p[i] + v[i] * off for i in range(3)) for p in P]
        for a, b in zip(Q, Q[1:] + Q[:1]):
            n = max(1, int(math.dist(a, b) / 15))
            pts += [tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3)) for k in range(n)]
        o = Q[0]
        for j in range(1, len(Q) - 1):
            b, c = Q[j], Q[j + 1]
            nb, nc = max(1, int(math.dist(o, b) / step)), max(1, int(math.dist(o, c) / step))
            for s in range(nb + 1):
                for t in range(nc + 1 - int(s * nc / nb)):
                    pts.append(tuple(o[i] + (b[i] - o[i]) * s / nb + (c[i] - o[i]) * t / nc for i in range(3)))
    return pts


def _bbox(P, v):
    Q = P + [tuple(p[i] + v[i] for i in range(3)) for p in P]
    return [min(q[i] for q in Q) for i in range(3)] + [max(q[i] for q in Q) for i in range(3)]


def _moves(name):
    return not SWING_NOT_MOVING.search(name) and not SWING_ERASED.search(name)


def _unread(ruby, in_scope):
    """Named parts (groups) of `ruby` that pass in_scope(component, name) but give _faces nothing to test."""
    read, comp, var, out = {n for n, _, _ in _faces(ruby)}, None, None, set()
    for line in ruby.split("\n"):
        m = re.match(r"\s*# ═══ (.*) ═══", line)
        if m: comp = m.group(1)
        m = re.match(r"\s*(\w+) = \w+(?:\.entities)?\.add_group\b", line)
        if m: var = m.group(1)
        m = re.match(r'\s*(\w+)\.name = "([^"]*)"', line)
        if m and m.group(1) == var and m.group(2) not in read and in_scope(comp, m.group(2)):
            out.add((comp, m.group(2)))
    return out


def unread_parts():
    """Every part the sweep should cover whose geometry it can't read: must be empty, or the check is blind there."""
    import generate_lighttrap_model as lt
    import generate_sketchup_model as ov
    ruby = lt.generate_ruby()
    blk = ruby[ruby.index("# ═══ Panel Swing — DYNAMIC COMPONENT"):ruby.index("# ═══ Cargo Doors — DYNAMIC COMPONENT")]
    return sorted(_unread(blk, lambda c, n: _moves(n))
                  | _unread(ruby, lambda c, n: c in LT_FIXED_COMPONENTS and not LT_DESIGNED_CONTACT.search(n))
                  | _unread(ov.generate_ruby(), lambda c, n: c in OBSTACLE_COMPONENTS
                            and (not TRANSPORT_AWAY.search(n) or TRANSPORT_STAYS.search(n))))


def swing_points(skip=None):
    import generate_lighttrap_model as lt
    ruby = lt.generate_ruby()
    blk = ruby[ruby.index("# ═══ Panel Swing — DYNAMIC COMPONENT"):ruby.index("# ═══ Cargo Doors — DYNAMIC COMPONENT")]
    pts = []
    for name, P, v in _faces(blk):
        if _moves(name) and not (skip and skip.search(name)):
            pts += _sample(P, v)
    return pts


def obstacles():
    import generate_sketchup_model as ov
    import tbs_constants as t
    ruby = ov.generate_ruby()
    comp_of, comp = {}, None
    for line in ruby.split("\n"):
        m = re.match(r"\s*# ═══ (.*) ═══", line)
        if m: comp = m.group(1)
        m = re.search(r'grp\.name = "([^"]*)"', line)
        if m: comp_of.setdefault(m.group(1), comp)
    boxes = {}
    for name, P, v in _faces(ruby):
        if comp_of.get(name) not in OBSTACLE_COMPONENTS or (TRANSPORT_AWAY.search(name) and not TRANSPORT_STAYS.search(name)):
            continue
        b = _bbox(P, v)
        if name.startswith("Walkway Near"):                  # its door-end lift-out section is out for transport
            b[0] = max(b[0], t.WALKWAY_NEAR_LIFTOUT_X_R)
            if b[0] >= b[3]: continue
        x0, x1, y0, y1, z0, z1 = _REGION
        if b[3] < x0 or b[0] > x1 or b[4] < y0 or b[1] > y1 or b[5] < z0 or b[2] > z1:
            continue
        boxes[(comp_of[name], name, *map(round, b))] = b
    for name, b in stowed().items():                         # transport cargo no model draws in its stowed spot
        boxes[("Transport stowage", name, round(b[0]), round(b[1]), round(b[2]))] = b
    return boxes


def lt_obstacles():
    """The light trap's own fixed parts (LT_FIXED_COMPONENTS), from the lighttrap ruby, minus the designed seal contacts."""
    import generate_lighttrap_model as lt
    ruby = lt.generate_ruby()
    comp_of, comp = {}, None
    for line in ruby.split("\n"):
        m = re.match(r"\s*# ═══ (.*) ═══", line)
        if m: comp = m.group(1)
        m = re.search(r'grp\.name = "([^"]*)"', line)
        if m: comp_of.setdefault(m.group(1), comp)
    boxes = {}
    for name, P, v in _faces(ruby):
        if comp_of.get(name) not in LT_FIXED_COMPONENTS or LT_DESIGNED_CONTACT.search(name):
            continue
        b = _bbox(P, v)
        boxes[(comp_of[name], name, *map(round, b))] = b
    return boxes


def stowed():
    """Items carried INSIDE for transport, at their stowed positions (tbs_constants) — the swing must clear them too."""
    import tbs_constants as t
    n, th, foam = t.SOLAR_N, t.SOLAR_PANEL_T, t.SOLAR_STOW_FOAM
    sy0 = t.SOLAR_REST_FACE_YD
    return {"Evap cooler (stowed)": [t.EVAP_STOW_X, t.EVAP_STOW_YD, t.EVAP_STOW_Z,
                                     t.EVAP_STOW_X + t.EVAP_W, t.EVAP_STOW_YD + t.EVAP_D, t.EVAP_STOW_Z + t.EVAP_H],
            "Solar panels (stowed, on edge)": [t.SOLAR_STOW_X0, sy0, t.SOLAR_STOW_Z0, t.SOLAR_STOW_X0 + t.SOLAR_PANEL_L,
                                               sy0 + n * th + (n - 1) * foam, t.SOLAR_STOW_Z0 + t.SOLAR_PANEL_W],
            "Left rail sections (stowed on the far walkway)": [t.FP_RAIL_STOW_X0, t.FP_RAIL_STOW_YD[0], t.WALKWAY_H,
                                                              t.FP_RAIL_STOW_X0 + t.LEFT_CUT_YD - t.FP_CORNER_SEAT_PLATE_T, t.FP_RAIL_STOW_YD[1] + t.FP_RAIL_WEB,
                                                              t.WALKWAY_H + t.FP_RAIL_FLANGE]}


def swing_boxes():
    """The swinging parts' boxes in the leaf's closed-pose coords (each built axis-aligned there): the reverse test
    rotates fixed-part points back through the swing into this frame, which catches a small fixed part buried
    inside a big moving solid (its faces never pass through the small part, so the surface sampling misses it)."""
    import generate_lighttrap_model as lt
    ruby = lt.generate_ruby()
    blk = ruby[ruby.index("# ═══ Panel Swing — DYNAMIC COMPONENT"):ruby.index("# ═══ Cargo Doors — DYNAMIC COMPONENT")]
    return [(name, _bbox(P, v)) for name, P, v in _faces(blk) if _moves(name)]


def _arc_hits_rect(px, py, r, a_lo, a_hi, x0, y0, x1, y1):
    """True when the arc of radius r about (px, py), from angle a_lo to a_hi (a_hi - a_lo < 2π), touches the
    closed rectangle [x0, x1] × [y0, y1]: a connected arc meets it only if an end lies inside or it crosses an edge."""
    for a in (a_lo, a_hi):
        X, Y = px + r * math.cos(a), py + r * math.sin(a)
        if x0 <= X <= x1 and y0 <= Y <= y1:
            return True
    if r <= 0.0:
        return False
    span, tau = a_hi - a_lo, 2 * math.pi
    for xe in (x0, x1):
        c = (xe - px) / r
        if -1.0 <= c <= 1.0:
            t = math.acos(c)
            for a in (t, -t):
                if y0 <= py + r * math.sin(a) <= y1 and (a - a_lo) % tau <= span:
                    return True
    for ye in (y0, y1):
        c = (ye - py) / r
        if -1.0 <= c <= 1.0:
            t = math.asin(c)
            for a in (t, math.pi - t):
                if x0 <= px + r * math.cos(a) <= x1 and (a - a_lo) % tau <= span:
                    return True
    return False


def _buried(b, boxes, px, py, ang, margin, a_start=0.0):
    """True when a point of fixed box b, swept back through a_start..ang about the pivot, lies inside a swinging box (+margin)."""
    x0, y0, z0, x1, y1, z1 = b
    pts = [(x0 + (x1 - x0) * i / 3, y0 + (y1 - y0) * j / 3, z0 + (z1 - z0) * k / 3) for i in range(4) for j in range(4) for k in range(4)]
    near = [q for _, q in boxes if q[2] - margin <= z1 and q[5] + margin >= z0]
    for x, y, z in pts:
        r, a0 = math.hypot(x - px, y - py), math.atan2(y - py, x - px)
        for q in near:
            if q[2] - margin <= z <= q[5] + margin and _arc_hits_rect(px, py, r, a0 - ang, a0 - a_start, q[0] - margin,
                                                                      q[1] - margin, q[3] + margin, q[4] + margin):
                return True
    return False


def run(margin=0.0):
    import tbs_constants as t
    px, py, ang = t.PIVOT_X, t.PIVOT_YD, math.radians(t.SWING_LOCK_DEG)
    boxes = swing_boxes()
    pol = lambda pts: sorted({(z, math.hypot(x - px, y - py), math.atan2(y - py, x - px)) for x, y, z in pts})   # by height
    polar_all, polar_lt = pol(swing_points()), pol(swing_points(LT_SWING_THROUGH))
    hits = []
    boxes_lt = [(n, q) for n, q in boxes if not LT_SWING_THROUGH.search(n)]
    obs = ([(k, b, 0.0, polar_all, boxes) for k, b in obstacles().items()]
           + [(k, b, math.radians(LT_START_DEG), polar_lt, boxes_lt) for k, b in lt_obstacles().items()])
    for (comp, name, *_), b, a_s, polar, bxs in obs:
        x0, y0, z0, x1, y1, z1 = b[0] - margin, b[1] - margin, b[2], b[3] + margin, b[4] + margin, b[5]
        cs = [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]
        rmax = max(math.hypot(cx - px, cy - py) for cx, cy in cs)
        dx = max(x0 - px, 0, px - x1); dy = max(y0 - py, 0, py - y1)
        rmin = math.hypot(dx, dy)
        for i in range(bisect.bisect_left(polar, (z0,)), bisect.bisect_right(polar, (z1, math.inf))):
            _, r, a0 = polar[i]
            if not rmin <= r <= rmax:
                continue
            if _arc_hits_rect(px, py, r, a0 + a_s, a0 + ang, x0, y0, x1, y1):
                hits.append((comp, name, b)); break
        else:
            if (b[4] - b[1]) * (b[3] - b[0]) < 400 * 400 and _buried(b, bxs, px, py, ang, margin, a_s):   # small fixed parts only
                hits.append((comp, name, b))
    return hits


if __name__ == "__main__":
    margin = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 0.0
    hits = run(margin)
    for comp, name, b in hits:
        print(f"  SWING HIT  {name:52.52s} [{comp}]  X{b[0]:.0f}-{b[3]:.0f} Yd{b[1]:.0f}-{b[4]:.0f} Z{b[2]:.0f}-{b[5]:.0f}")
    print(f"transport-swing hits (fixed parts the {int(__import__('tbs_constants').SWING_LOCK_DEG)}° panel swing passes through"
          f"{f', +{margin:g}mm margin' if margin else ''})={len(hits)}")
    blind = unread_parts()
    for comp, name in blind:
        print(f"  UNREAD     {name:52.52s} [{comp}]")
    print(f"parts in scope the sweep can't read={len(blind)}")
    sys.exit(1 if hits or blind else 0)
