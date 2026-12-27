# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""build123d backend for the tbs_draw primitives (PoC).

install() replaces the LEAF primitives of tbs_draw with versions that still return the original Ruby, plus a marker
comment naming the B-rep solid recorded for it.  The model generators run unmodified: whatever they join, filter or
drop as text carries its markers along, so the solids kept are exactly the groups the Ruby would have built.
"""
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(_HERE, "..", "..", "models"), os.path.join(_HERE, "..", "..", "generators"), os.path.join(_HERE, "..")]

from build123d import Axis, Color, Compound, Edge, Face, Plane, Solid, Vector, Wire   # noqa: E402
import tbs_draw as d                                                        # noqa: E402

MARK = re.compile(r"^  #@b3d:(\d+)\n", re.M)
PARTS: list = []          # {name, kind, solid, rgb, alpha, error}
COMPONENTS: list = []     # (component name, tag, [part ids])
_ORIG = {}
_AX = {"x": Vector(1, 0, 0), "y": Vector(0, 1, 0), "z": Vector(0, 0, 1)}


def _at(axis, a, b, c):
    """World point from in-plane (a, b) + axial c, in tbs_draw's per-axis plane order."""
    return {"x": (c, a, b), "y": (a, c, b), "z": (a, b, c)}[axis]


def polygon(pts):
    return Face(Wire.make_polygon([Vector(*p) for p in pts], close=True))


def cylinder(c, axis_vec, r, h):
    return Solid.make_cylinder(r, h, Plane(origin=c, z_dir=axis_vec))


def _cut(body, tools):
    """The result of a cut as one shape: a Solid, or a Compound when the cut splits the part."""
    out = body.cut(*tools)
    sols = out.solids()
    if not sols:
        raise ValueError("cut removed the whole solid")
    return sols[0] if len(sols) == 1 else Compound(sols)


def s_box(name, x, y, z, w, d, h, holes=None, hole_axis=None, cutouts=None, **_):
    dd = d
    if min(abs(w), abs(dd), abs(h)) < 1e-6:
        raise ValueError(f"zero-thickness box {w}×{dd}×{h}")
    lo = (min(x, x + w), min(y, y + dd), min(z, z + h))
    body = Solid.make_box(abs(w), abs(dd), abs(h), Plane(lo))
    if not (holes or cutouts):
        return body
    span = {"x": ((y, y + dd), (z, z + h), x, w), "y": ((x, x + w), (z, z + h), y, dd),
            "z": ((x, x + w), (y, y + dd), z, h)}[hole_axis]
    ia, ib, near, thick = span
    tools = []
    for a0, a1, b0, b1 in cutouts or []:
        edge = lambda v, l, u: l - 1 if v < l + 5 else u + 1 if v > u - 5 else v
        a0, a1, b0, b1 = edge(a0, *ia), edge(a1, *ia), edge(b0, *ib), edge(b1, *ib)
        if a1 - a0 < 1 or b1 - b0 < 1:
            continue
        f = polygon([_at(hole_axis, a, b, near - 1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
        tools.append(Solid.extrude(f, _AX[hole_axis] * (thick + 2)))
    for a, b, r in holes or []:
        a = min(max(a, ia[0] + r + 5), ia[1] - r - 5)
        b = min(max(b, ib[0] + r + 5), ib[1] - r - 5)
        tools.append(cylinder(_at(hole_axis, a, b, near - 1), _AX[hole_axis], r, thick + 2))
    return _cut(body, tools) if tools else body


def s_prism(name, pts, z, h, holes=None, axis="z", x_slot=None, **_):
    body = Solid.extrude(polygon([_at(axis, a, b, z) for a, b in pts]), _AX[axis] * h)
    tools = []
    lo, thick = min(z, z + h) - 1, abs(h) + 2
    for q in holes or []:
        if len(q) == 3:
            tools.append(cylinder(_at(axis, q[0], q[1], lo), _AX[axis], q[2], thick))
        else:
            a0, b0, a1, b1 = q
            f = polygon([_at(axis, a, b, lo) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
            tools.append(Solid.extrude(f, _AX[axis] * thick))
    if x_slot is not None:
        sx, y0, y1, z0, z1, depth = x_slot
        f = polygon([(sx - 1, y0, z0), (sx - 1, y1, z0), (sx - 1, y1, z1), (sx - 1, y0, z1)])
        tools.append(Solid.extrude(f, Vector(depth + 2, 0, 0)))
    return _cut(body, tools) if tools else body


def s_cylinder(name, cx, cy, cz, radius, height, n=24, axis="z", **_):
    if n == 6:                                   # hex heads and nuts are drawn as 6-segment cylinders
        i = "xyz".index(axis)
        u, v = [k for k in range(3) if k != i]
        P = []
        for k in range(6):
            p = [cx, cy, cz]
            p[u] += radius * math.cos(math.pi / 3 * k)
            p[v] += radius * math.sin(math.pi / 3 * k)
            P.append(p)
        return Solid.extrude(polygon(P), _AX[axis] * height)
    return cylinder((cx, cy, cz), _AX[axis], radius, height) if height > 0 else \
        cylinder((cx, cy, cz), _AX[axis] * -1, radius, -height)


def s_sphere(name, cx, cy, cz, radius, **_):
    return Solid.make_sphere(radius, Plane((cx, cy, cz)), -90, 90, 360)


def s_tri(name, p1, p2, p3, thick, **_):
    f = polygon([p1, p2, p3])
    n = (Vector(*p2) - Vector(*p1)).cross(Vector(*p3) - Vector(*p1)).normalized()
    return Solid.extrude(f, n * thick)


def s_arc_wall(name, cx, cy, r, wall_t, height, gap_center_deg, gap_deg, z0=0, **_):
    ring = _cut(cylinder((cx, cy, z0), _AX["z"], r, height), [cylinder((cx, cy, z0 - 1), _AX["z"], r - wall_t, height + 2)])
    if gap_deg <= 0:
        return ring
    p = Plane(origin=(cx, cy, z0 - 1), x_dir=(math.cos(math.radians(gap_center_deg - gap_deg / 2)),
                                               math.sin(math.radians(gap_center_deg - gap_deg / 2)), 0), z_dir=(0, 0, 1))
    return _cut(ring, [Solid.make_cylinder(r + 5, height + 2, p, gap_deg)])


def s_slab(name, x, y_near, z_base, w, length, t, tilt_deg, *_a, **_):
    th = math.radians(tilt_deg)
    dy, dz = -length * math.cos(th), length * math.sin(th)
    P = [(x, y_near, z_base), (x + w, y_near, z_base), (x + w, y_near + dy, z_base + dz), (x, y_near + dy, z_base + dz)]
    n = (Vector(*P[1]) - Vector(*P[0])).cross(Vector(*P[2]) - Vector(*P[0])).normalized()
    return Solid.extrude(polygon(P), n * t)


def s_pipe(name, p1, p2, r, **_):
    v = Vector(*p2) - Vector(*p1)
    return cylinder(p1, v.normalized(), r, v.length)


def s_elbow(name, A, O, Rc, normal, d_in, theta, r, **_):
    if Rc <= r:                                                     # bent tighter than its own radius: a mitered corner with a round heel
        return s_sphere(name, *[a + (o - a) * 0.3 for a, o in zip(A, O)], r)
    tangent = Vector(*normal).cross(Vector(*A) - Vector(*O))        # some callers pass no d_in
    f = Face(Wire([Edge.make_circle(r, Plane(origin=A, z_dir=tangent))]))
    return Solid.revolve(f, math.degrees(theta), Axis(O, normal))


LEAVES = {"ruby_box": s_box, "ruby_prism": s_prism, "ruby_cylinder": s_cylinder, "ruby_sphere": s_sphere,
          "ruby_tri": s_tri, "ruby_arc_wall": s_arc_wall, "tilted_slab": s_slab, "ruby_pipe": s_pipe,
          "ruby_elbow": s_elbow}


def _record(kind, name, make, color, alpha, mute, hexagon=False, args=None):
    mute, alpha = d._mute_ctx(mute, alpha)
    rgb = d.hex_to_rgb(d.mute_hex(color, mute)) if color else (200, 200, 200)
    part = {"name": name, "kind": kind, "solid": None, "rgb": rgb, "alpha": 1.0 if alpha is None else alpha, "error": None,
            "hex": hexagon}
    try:
        part["solid"] = make()
    except Exception as e:                       # a primitive the kernel refuses is a finding, reported by the caller
        part["error"] = f"{type(e).__name__}: {e}"
        part["args"] = args
    PARTS.append(part)
    return f"  #@b3d:{len(PARTS) - 1}\n"


def _leaf(fname, solid_fn):
    import inspect
    orig = getattr(d, fname)
    sig = inspect.signature(orig)
    _ORIG[fname] = orig

    def wrapped(*a, **k):
        b = sig.bind(*a, **k)
        b.apply_defaults()
        kw = dict(b.arguments)
        ruby = orig(*a, **k)
        return ruby + _record(fname, kw["name"], lambda: solid_fn(**kw), kw.get("color"), kw.get("alpha"), kw.get("mute"),
                              fname == "ruby_cylinder" and kw["n"] == 6, kw)
    setattr(d, fname, wrapped)


def install():
    if _ORIG:
        return
    early = [m for m in sys.modules if re.match(r"generate_\w+$", m) and hasattr(sys.modules[m], "draw")]
    if early:                                    # they copied the unwrapped primitives: their parts would go missing
        raise RuntimeError(f"install() must run before importing {', '.join(early)}")
    for fname, fn in LEAVES.items():
        _leaf(fname, fn)
    comp = d.component

    def component(name, tag, body):
        COMPONENTS.append((name, tag, [int(i) for i in MARK.findall(body)]))
        return comp(name, tag, body)
    d.component = component
    _install_spraybar()


def _install_spraybar():
    """generate_spraybar_model emits two shapes as raw Ruby; give each its solid."""
    import generate_spraybar_model as sb
    o_axial, o_dome = sb._axial, sb._dome_head

    def axial(name, B, u, s0, s1, prof, color, bores=(), boss=None):
        w = (0.0, u[2], -u[1])
        P = lambda a, b, s: tuple(B[i] + s * u[i] + a * (1.0 if i == 0 else 0.0) + b * w[i] for i in range(3))
        U = Vector(*u)

        def make():
            body = Solid.extrude(polygon([P(a, b, s0) for a, b in prof]), U * (s1 - s0))
            sgn = 1 if s1 > s0 else -1
            tools = []
            for shape, depth in bores:
                if isinstance(shape, (int, float)):
                    tools.append(cylinder(P(0, 0, s0 - sgn), U * sgn, shape, depth + 1))
                else:
                    tools.append(Solid.extrude(polygon([P(a, b, s0 - sgn) for a, b in shape]), U * sgn * (depth + 1)))
            if tools:
                body = _cut(body, tools)
            if boss:
                body = body.fuse(Solid.extrude(polygon([P(a, b, s1) for a, b in boss[0]]), U * sgn * boss[1]))
                body = body.solids()[0] if len(body.solids()) == 1 else body
            return body
        return o_axial(name, B, u, s0, s1, prof, color, bores, boss) + _record("_axial", name, make, color, None, None)

    def dome(name, cx, cy, z0, dia, h, color, n=16, k=4):
        R = (dia * dia / 4 + h * h) / (2 * h)

        def make():
            ball = Solid.make_sphere(R, Plane((cx, cy, z0 + h - R)), -90, 90, 360)
            return ball.intersect(cylinder((cx, cy, z0), _AX["z"], dia, h + 1)).solids()[0]
        out = o_dome(name, cx, cy, z0, dia, h, color, n, k)
        return [out[0] + _record("_dome_head", name, make, color, None, None)] + out[1:]
    sb._axial, sb._dome_head = axial, dome


def install_lighttrap(lt):
    """generate_lighttrap_model has two helpers of its own that emit raw Ruby."""
    o_rod, o_prism = lt._ruby_rod, lt._prism_xz

    def rod(name, p0, p1, radius, color, alpha=1.0, n=16):
        return o_rod(name, p0, p1, radius, color, alpha, n) + _record("_ruby_rod", name, lambda: s_pipe(name, p0, p1, radius), color, alpha, None)

    def prism(name, xz, y0, ylen, color, alpha=1.0):
        return o_prism(name, xz, y0, ylen, color, alpha) + _record("_prism_xz", name, lambda: s_prism(name, xz, y0, ylen, axis="y"), color, alpha, None)
    lt._ruby_rod, lt._prism_xz = rod, prism


def color_of(p):
    r, g, b = p["rgb"]
    return Color(r / 255, g / 255, b / 255, p["alpha"])
