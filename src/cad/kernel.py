# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""kernel.py — the project's own solid-modeling layer, and the only file a part definition needs that imports build123d.

Definitions, checks, sheets and the viewer call these functions and treat a solid as opaque; replacing the kernel means
rewriting this file. Coordinates are mm; angles are degrees from +X, counter-clockwise seen from above.
"""
import math

from build123d import Axis, Compound, Edge, Face, Location, Matrix, Plane, Rectangle, Shell, Solid, Vector, Wire


def _one(shape):
    s = shape.solids() if shape is not None else []
    return s[0] if len(s) == 1 else Compound(s) if s else None


def _face(pts):
    return Face(Wire.make_polygon([Vector(*p) for p in pts], close=True))


def box(x, y, z, w, d, h):
    return Solid.make_box(w, d, h, Plane((x, y, z)))


def rod(p, d, r, length):
    """Cylinder of radius r from point p along unit vector d."""
    return Solid.make_cylinder(r, length, Plane(origin=p, z_dir=d))


def cone(p, d, r0, r1, length):
    """Truncated cone from radius r0 at p to r1 at the far end."""
    return Solid.make_cone(r0, r1, length, Plane(origin=p, z_dir=d))


def ball(p, r):
    return Solid.make_sphere(r, Plane(p), -90, 90, 360)


def hexagon(p, d, af, length):
    r = af / math.sqrt(3)
    pl = Plane(origin=p, z_dir=d)
    pts = [pl.from_local_coords((r * math.cos(math.pi / 3 * k), r * math.sin(math.pi / 3 * k), 0)) for k in range(6)]
    return Solid.extrude(_face([tuple(q) for q in pts]), Vector(*d) * length)


def prism(pts, z, h):
    """Plan outline [(x, y)] raised from z by h."""
    return Solid.extrude(_face([(x, y, z) for x, y in pts]), Vector(0, 0, h))


def bar(section, run):
    """Section corners [(x, y, z)] pushed along the vector `run`: tube walls, angles, fillet welds."""
    return Solid.extrude(_face(section), Vector(*run))


def shell(loops):
    """Closed surface from its flat faces."""
    return _one(Solid(Shell([_face(q) for q in loops])))


def lines(pairs, d):
    """Straight lines as rods of diameter d, for guide geometry that has no thickness."""
    return Compound([Solid.make_cylinder(d / 2, math.dist(a, b), Plane(origin=a, z_dir=Vector(*b) - Vector(*a))) for a, b in pairs])


def turned(profile, a0=0, a1=360):
    """Profile [(radius, z)] swept about the Z axis from angle a0 to a1: anything turned or rolled."""
    c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    return Solid.revolve(_face([(r * c, r * s, z) for r, z in profile]), a1 - a0, Axis.Z)


def hose(pts, r, bend):
    """Round bar of radius r along the corner points, each corner rounded to the centerline radius `bend`."""
    v = [Vector(*p) for p in pts]
    edges, at = [], v[0]
    for a, b, c in zip(v, v[1:], v[2:]):
        p, q = (a - b).normalized(), (c - b).normalized()
        run = bend / math.tan(math.acos(max(-1, min(1, p.dot(q)))) / 2)
        s, e = b + p * run, b + q * run
        mid = b + (p + q).normalized() * (math.hypot(run, bend) - bend)
        edges += [Edge.make_line(at, s), Edge.make_three_point_arc(s, mid, e)]
        at = e
    edges.append(Edge.make_line(at, v[-1]))
    ring = Face(Wire([Edge.make_circle(r, Plane(origin=v[0], z_dir=(v[1] - v[0]).normalized()))]))
    return Solid.sweep(ring, Wire(edges))


def course(runs):
    """Smooth runs as one line, each [(point, direction), …] and going on from the one before; two points in line make a straight."""
    edges = []
    for run in runs:
        pts, dirs = [Vector(*p) for p, _ in run], [Vector(*d) for _, d in run]
        straight = len(run) == 2 and (pts[1] - pts[0]).normalized().dot(dirs[0]) > 1 - 1e-9
        edges.append(Edge.make_line(*pts) if straight else Edge.make_spline(pts, tangents=(dirs[0], dirs[-1])))
    return Wire(edges)


def cord(runs, r):
    """Round bar of radius r along course(runs)."""
    line = course(runs)
    return Solid.sweep(Face(Wire([Edge.make_circle(r, Plane(origin=line @ 0, z_dir=line % 0))])), line)


def spans(runs, first, long, pitch):
    """The parts of course(runs) from `first` along it, `long` each and `pitch` apart, as runs of their own."""
    line, out = course(runs), []
    at = lambda s: (line @ (s / line.length), line % (s / line.length))                # noqa: E731
    while first + long <= line.length:
        run = [at(first + long * i / 4) for i in range(5)]
        a, b = run[0][0], run[-1][0]
        if (b - a).length > long - 1e-4:
            run = [(a, (b - a).normalized()), (b, (b - a).normalized())]
        out.append([(tuple(p), tuple(d)) for p, d in run])
        first += pitch
    return out


def tube(curves, r):
    """Round bar of radius r along cubic curves, each [start, handle, handle, end] and going on from the one before."""
    a, b = (Vector(*p) for p in curves[0][:2])
    ring = Face(Wire([Edge.make_circle(r, Plane(origin=a, z_dir=(b - a).normalized()))]))
    return Solid.sweep(ring, Wire([Edge.make_bezier(*(Vector(*p) for p in c)) for c in curves]))


def bend(a, center, normal, r, deg):
    """Round bar of radius r starting at point a and turning `deg` about the axis through `center` along the unit vector `normal`."""
    ring = Face(Wire([Edge.make_circle(r, Plane(origin=a, z_dir=Vector(*normal).cross(Vector(*a) - Vector(*center))))]))
    return Solid.revolve(ring, deg, Axis(center, normal))


def cut(body, *tools):
    return _one(body.cut(*tools)) if tools else body


def join(*bodies):
    return _one(bodies[0].fuse(*bodies[1:]))


def spin(body, deg):
    return body.moved(Location((0, 0, 0), (0, 0, 1), deg))


def shift(body, d):
    return body.moved(Location(d))


def place(body, m, about, to):
    """Turned by the 3×3 rotation m about the point `about`, which lands on `to`."""
    c = [sum(m[i][k] * about[k] for k in range(3)) for i in range(3)]
    pl = Plane(origin=tuple(q - w for q, w in zip(to, c)), x_dir=tuple(m[i][0] for i in range(3)), z_dir=tuple(m[i][2] for i in range(3)))
    return body.moved(Location(pl))


def laid(body):
    """Something turned about the Z axis, laid along +Yd: its z becomes Yd."""
    return body.moved(Location((0, 0, 0), (1, 0, 0), -90))


def bounds(body):
    b = body.bounding_box()
    return tuple(b.min), tuple(b.max)


def volume(body):
    return body.volume


def shape_of(body):
    """(volume, surface, the three main moments of inertia): the same however the body is turned, another as soon as a hole is moved, added or left out."""
    return body.volume, body.area, *sorted(m for _, m in body.principal_properties)


def mesh(body, tol, ang):
    """Triangles for the web view: (vertices, index triples)."""
    v, tri = body.tessellate(tol, ang)
    return [tuple(q) for q in v], tri


def valid(body):
    return body is not None and body.is_valid


def overlap(a, b):
    """Common volume of two solids, mm³."""
    got = a.intersect(b)
    got = [q for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None]
    return sum(s.volume for q in got for s in q.solids())


def common(a, b):
    """What two solids share: (volume, low corner, high corner), or None."""
    got = a.intersect(b)
    got = [s for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None for s in q.solids()]
    if not got:
        return None
    box = [bounds(s) for s in got]
    return sum(s.volume for s in got), tuple(min(b[0][k] for b in box) for k in range(3)), tuple(max(b[1][k] for b in box) for k in range(3))


def pieces(body):
    """The separate solids of a body."""
    return list(body.solids()) if body is not None else []


def common_body(a, b):
    """What two solids share, as a solid, or None."""
    c = a & b
    return c if c is not None and c.solids() else None


def shared(a, b):
    """The boxes of the separate places where two solids meet: [(low corner, high corner)]."""
    got = a.intersect(b)
    got = [s for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None for s in q.solids()]
    return [bounds(s) for s in got]


def round_bar(body):
    """True for a plain cylinder: a straight pipe, cable or pin."""
    kinds = sorted(f.geom_type.name for f in body.faces())
    return kinds == ["CYLINDER", "PLANE", "PLANE"]


def along(body, p, d, length):
    """Where the line from p along d runs inside the solid: [(from, to)] in mm from p."""
    p, d = Vector(*p), Vector(*d)
    got = Edge.make_line(p, p + d * length).intersect(body)
    got = [q for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None]
    return sorted(tuple(sorted(((e @ 0 - p).dot(d), (e @ 1 - p).dot(d)))) for q in got for e in q.edges())


def _loops(face, uv):
    out = []
    for w in [face.outer_wire(), *face.inner_wires()]:
        runs = []
        for e in w.order_edges():
            n = 2 if e.geom_type.name == "LINE" else 2 + int(math.sqrt(e.length) * 6)
            runs.append([uv(e @ (k / (n - 1))) for k in range(n)])
        if len(runs) > 1 and min(math.dist(runs[0][-1], q) for q in (runs[1][0], runs[1][-1])) > 1e-4:
            runs[0].reverse()
        pts = runs[0]
        for q in runs[1:]:                                 # the kernel may return an edge against the loop's direction
            pts = pts + (q if math.dist(pts[-1], q[0]) <= math.dist(pts[-1], q[-1]) else q[::-1])
        out.append(pts)
    return out


def _section(body, plane, uv):
    got = body.intersect((plane * Rectangle(30000, 30000)).face())
    return [_loops(f, uv) for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None for f in q.faces()]


def stretch(body, x=1, y=1, z=1):
    """The body with its sizes along each axis multiplied from the origin: for a fall too slight to see at true scale."""
    return body.transform_geometry(Matrix([[x, 0, 0, 0], [0, y, 0, 0], [0, 0, z, 0]]))


def section(body, az, off=0):
    """Cut faces on the plane through the Z axis at angle az, each a list of loops [(r, z)]; r < 0 is the far side.
    `off` moves the plane sideways, toward az + 90."""
    s = spin(body, -az)
    lo, hi = bounds(s)
    return _section(s, Plane((0, off, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)), lambda v: (v.X, v.Z)) if lo[1] < off < hi[1] else []


def slice(body, n, at, h, v):
    """Cut faces on the plane where axis n (0 X, 1 Yd, 2 Z) equals `at`, each a list of loops in the (h, v) axes."""
    o, z, x = ([1.0 if k == q else 0.0 for k in range(3)] for q in (n, n, h))
    return _section(body, Plane([c * at for c in o], x_dir=x, z_dir=z), lambda p: (tuple(p)[h], tuple(p)[v]))


def slice_across(body, p, d):
    """Cut faces on the plane through point p square to the unit vector d, each a list of loops [(x, y)] in the plane, p at (0, 0)."""
    pl = Plane(origin=p, z_dir=d)
    return _section(body, pl, lambda v: tuple(pl.to_local_coords(v))[:2])


def in_plane(o, d, p):
    """Point p in the coordinates slice_across() gives for the plane through o."""
    return tuple(Plane(origin=o, z_dir=d).to_local_coords(Vector(*p)))[:2]


def section_level(body, z):
    """Cut faces on the horizontal plane at height z, each a list of loops [(x, y)]."""
    lo, hi = bounds(body)
    return _section(body, Plane((0, 0, z)), lambda v: (v.X, v.Y)) if lo[2] < z < hi[2] else []


def bores(body):
    """Every vertical round hole: [(x, y, radius, z low, z high)], measured from the finished solid."""
    out = []
    for f in body.faces():
        if f.geom_type.name != "CYLINDER":
            continue
        ax, b = f.axis_of_rotation, f.bounding_box()
        mid = f.position_at(0.5, 0.5)
        inward = f.normal_at(mid).dot(Vector(ax.position.X, ax.position.Y, mid.Z) - mid) > 0
        if abs(ax.direction.Z) > 0.999 and inward:
            out.append((ax.position.X, ax.position.Y, f.radius, b.min.Z, b.max.Z))
    return out


def rounds(body):
    """Every round face, whichever way it points: [(is a hole, radius, start, direction, length)]."""
    out = set()
    for f in body.faces():
        ax = f.axis_of_rotation if f.geom_type.name == "CYLINDER" else None
        if ax is None:
            continue
        p, d, mid = ax.position, ax.direction, f.position_at(0.5, 0.5)
        if max(d, key=abs) < 0:
            d = d * -1
        hole = f.normal_at(mid).dot(p + d * (mid - p).dot(d) - mid) > 0
        along = [(v.center() - p).dot(d) for v in f.vertices()] or [0]
        out.add((hole, round(f.radius, 4), tuple(p + d * min(along)), tuple(d), max(along) - min(along)))
    return sorted(out)


def gap(a, b):
    """The least distance between two solids, 0 where they meet."""
    return a.distance_to(b)


def holes(body, n):
    """The full round holes that run along axis n (0 to 2): [(center, radius)]; a rounded corner or a slot's end is none."""
    got = {}
    for f in body.faces():
        ax = f.axis_of_rotation if f.geom_type.name == "CYLINDER" else None
        if ax is None or abs(tuple(ax.direction)[n]) < 0.999:
            continue
        p, d, mid = ax.position, ax.direction, f.position_at(0.5, 0.5)
        if f.normal_at(mid).dot(p + d * (mid - p).dot(d) - mid) <= 0:
            continue
        along = [tuple(v.center())[n] for v in f.vertices()]
        c = tuple(round(q, 2) for k, q in enumerate(tuple(p)) if k != n)
        got.setdefault((c, round(f.radius, 3)), []).append((f.area, min(along), max(along)))
    out = []
    for (c, r), faces in got.items():
        long, end = 0, -math.inf                                                       # through a tube's two walls, only the walls count
        for _, a, b in sorted(faces, key=lambda q: q[1]):
            long, end = long + max(0, b - max(a, end)), max(end, b)
        if sum(a for a, _, _ in faces) > 0.7 * 2 * math.pi * r * long:                # 0.7: a cross hole takes some of the wall away
            out.append((c[:n] + (0,) + c[n:], r))
    return out


def coaxial(one, two, near=0.05):
    """Do two axes, each (a point on it, its direction), lie on one line?"""
    (p, d), (q, e) = ((Vector(*a), Vector(*b)) for a, b in (one, two))
    return d.cross(e).length < 1e-4 and (q - p).cross(d).length < near


def unrolled(body, r, mid=0):
    """Flat pattern of a cylindrical shell about the Z axis, read off its face of radius r: [(developed length from angle mid, z)] loops."""
    out = []
    for f in body.faces():
        if f.geom_type.name != "CYLINDER" or abs(f.radius - r) > 1e-3 or f.area < 1e4:
            continue
        dev = lambda v: (math.radians((math.degrees(math.atan2(v.Y, v.X)) - mid + 180) % 360 - 180) * r, v.Z)
        out.append(_loops(f, dev))
    return out


def save(bodies, path):
    """Solids to one file, in order."""
    from nanocct.BinTools import BinTools
    BinTools.Write_s(Compound(bodies).wrapped, path)


def load(path):
    """The solids save() wrote, in the same order."""
    from nanocct.BinTools import BinTools
    from nanocct.TopoDS import TopoDS_Iterator, TopoDS_Shape
    got, out = TopoDS_Shape(), []
    BinTools.Read_s(got, path)
    it = TopoDS_Iterator(got)
    while it.More():
        out.append(Solid.cast(it.Value()))
        it.Next()
    return out
