# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""rb_geometry.py — read a generated model .rb WITHOUT SketchUp: every named leaf group's world AABB, parent
component, tag and color, in the same shape as check_interference's live dumps (RUBY / LABEL_RUBY).

The generators emit a small, regular Ruby vocabulary (tbs_draw): a group per part, faces from literal mm points or
circles, an extrusion (`pushpull`) whose direction is fixed by the preceding `reverse! if <face>.normal…` line,
polygon meshes for elbows, `followme` for revolved boots, and a handful of instance transforms (the transport stay
rods, the panel-swing origin shift). This reads exactly that vocabulary.

Each part also carries its true solid (`shapes`: extrusions, their cuts, balls, faceted hulls) for the solid-clash check.

Limits (vs the live model): boxes come from the emitted points, so a `followme` revolve is bounded by its path circle
+ profile radius (slightly generous); a face with no `reverse!` line is extruded both ways (generous); Dynamic
Component formulas are NOT evaluated (each DC is read at its as-built pose, which is the deployed pose the models
draw); leader-label text anchors are computed by SketchUp at build time, so no text is returned.
"""
import math
import re

_NUM = r"\(?(-?[\d.]+(?:e-?\d+)?)\)?"
_PT = re.compile(r"\[\s*" + _NUM + r"\.mm\s*,\s*" + _NUM + r"\.mm\s*,\s*" + _NUM + r"\.mm\s*\]")
_ANY = r"(?:\(?-?[\d.]+(?:e-?\d+)?\)?(?:\.mm)?)"
_VEC3 = re.compile(r"\[\s*(" + _ANY + r")\s*,\s*(" + _ANY + r")\s*,\s*(" + _ANY + r")\s*\]")
_AXES = {"X_AXIS": (1.0, 0.0, 0.0), "Y_AXIS": (0.0, 1.0, 0.0), "Z_AXIS": (0.0, 0.0, 1.0)}
_IDENT = ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0))


def _f(tok: str) -> float:
    return float(tok.replace("(", "").replace(")", "").replace(".mm", "")) if tok.endswith(".mm") else \
        float(tok.replace("(", "").replace(")", ""))


def _vec(s: str):
    s = s.strip()
    if s in _AXES:
        return _AXES[s]
    m = _VEC3.search(s)
    return tuple(_f(m.group(i)) for i in (1, 2, 3)) if m else None


def _apply(T, p):
    return tuple(T[i][0] * p[0] + T[i][1] * p[1] + T[i][2] * p[2] + T[i][3] for i in range(3))


def _ext_apply(T, e):
    o = _apply(T, (0.0, 0.0, 0.0))
    return [_apply(T, p) for p in e[0]], tuple(a - b for a, b in zip(_apply(T, e[1]), o))


def _compose(A, B):
    """A ∘ B (apply B first)."""
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) + (A[i][3] if j == 3 else 0.0) for j in range(4))
                 for i in range(3))


def _rotation(p, a, deg):
    n = math.sqrt(sum(c * c for c in a)) or 1.0
    x, y, z = (c / n for c in a)
    c, s, t = math.cos(math.radians(deg)), math.sin(math.radians(deg)), 1 - math.cos(math.radians(deg))
    R = ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
         (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
         (t * x * z - s * y, t * y * z + s * x, t * z * z + c))
    off = tuple(p[i] - sum(R[i][k] * p[k] for k in range(3)) for i in range(3))
    return tuple(tuple(R[i]) + (off[i],) for i in range(3))


def _transform(expr: str, named: dict):
    expr = expr.strip()
    if expr in named:
        return named[expr]
    if expr.startswith("Geom::Transformation.new"):
        return _IDENT
    m = re.match(r"Geom::Transformation\.translation\((.*)\)$", expr)
    if m:
        v = _vec(m.group(1)) or (0.0, 0.0, 0.0)
        return ((1.0, 0.0, 0.0, v[0]), (0.0, 1.0, 0.0, v[1]), (0.0, 0.0, 1.0, v[2]))
    m = re.match(r"Geom::Transformation\.rotation\((\[[^\]]*\])\s*,\s*([^,]+?|\[[^\]]*\])\s*,\s*\(?(-?[\d.]+)\)?\.degrees\)$", expr)
    if m:
        return _rotation(_vec(m.group(1)), _vec(m.group(2)), float(m.group(3)))
    return _IDENT


def _apply_shape(T, shape):
    """A `shapes` entry moved by T (a direction only rotates)."""
    kind, cut, a, b = shape
    if kind == "ext":
        return kind, cut, [_apply(T, p) for p in a], tuple(sum(T[i][k] * b[k] for k in range(3)) for i in range(3))
    if kind == "ball":
        return kind, cut, _apply(T, a), b
    return kind, cut, [[_apply(T, p) for p in f] for f in a], b


def _circle(c, n, r, k=16):
    ln = math.sqrt(sum(v * v for v in n)) or 1.0
    n = tuple(v / ln for v in n)
    a = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])
    lu = math.sqrt(sum(v * v for v in u))
    u = tuple(v / lu for v in u)
    w = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    return [tuple(c[i] + r * (math.cos(2 * math.pi * j / k) * u[i] + math.sin(2 * math.pi * j / k) * w[i]) for i in range(3))
            for j in range(k)]


def _newell(P):
    n = [0.0, 0.0, 0.0]
    for a, b in zip(P, P[1:] + P[:1]):
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    ln = math.sqrt(sum(v * v for v in n))
    return tuple(v / ln for v in n) if ln else None


def _prism(e):
    """(profile, axis, u, w, 2D polygon) of one extrusion, for the inside test."""
    P, v = e
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    a = tuple(c / n for c in v)
    r = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = (a[1] * r[2] - a[2] * r[1], a[2] * r[0] - a[0] * r[2], a[0] * r[1] - a[1] * r[0])
    lu = math.sqrt(sum(c * c for c in u))
    u = tuple(c / lu for c in u)
    w = (a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0])
    o = P[0]
    return o, a, n, u, w, [(sum((p[i] - o[i]) * u[i] for i in range(3)), sum((p[i] - o[i]) * w[i] for i in range(3))) for p in P]


def _in_prism(q, f):
    o, a, n, u, w, poly = f
    d = (q[0] - o[0], q[1] - o[1], q[2] - o[2])
    h = d[0] * a[0] + d[1] * a[1] + d[2] * a[2]
    if not 0.0 < h < n:
        return False
    x, y = d[0] * u[0] + d[1] * u[1] + d[2] * u[2], d[0] * w[0] + d[1] * w[1] + d[2] * w[2]
    odd, (x1, y1) = False, poly[-1]
    for x2, y2 in poly:
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            odd = not odd
        x1, y1 = x2, y2
    return odd


def solid(g):
    """An `inside(point)` test for a part read by read(): its extruded bodies less the openings cut through them, or None
    when some of its faces are not extrusions. An extrusion that starts and ends within the first body is an opening."""
    if g["mesh"] or not g["ext"]:
        return None
    F = [_prism(e) for e in g["ext"]]
    bodies, cuts = [F[0]], []
    for f, (P, v) in zip(F[1:], g["ext"][1:]):
        c = [sum(p[i] for p in P) / len(P) for i in range(3)]
        (cuts if all(_in_prism([c[i] + k * v[i] for i in range(3)], F[0]) for k in (0.02, 0.5, 0.98)) else bodies).append(f)
    return lambda q: any(_in_prism(q, f) for f in bodies) and not any(_in_prism(q, f) for f in cuts)


_CUT = re.compile(r"if (\w+); \1\.reverse! if \1\.normal\.(?:([xyz]) ([<>]) 0|dot\((\w+)\) < 0); \1\.pushpull\((-?)(.+)\); end$")   # a hole, slot or bore cut into the part


def _statements(rb):
    for raw in rb.split("\n"):
        line = raw.strip()
        m = not _CUT.match(line) and re.match(r"if \w+; (.*); end$", line)          # ruby_prism's openings: 'if hf; hf.reverse! if …; hf.pushpull(…); end'
        yield from m.group(1).split("; ") if m else (line,)


def read(rb: str) -> dict:
    """Parse model Ruby → {"g": [{n, p, tg, co, mn, mx, hidden, pts, shapes}], "title": str}. pts = the part's world
    vertices; ext = its extrusions, each (profile points, extrusion vector), in drawing order; mesh = it also has faces that are not
    extruded; shapes = its true solid as (kind, cut, a, b): ("ext", cut, polygon, extrusion vector), ("ball", False, center,
    radius) or ("hull", False, faces, None) — the solid is the union of the entries less those with cut=True."""
    defs = {}                         # defn var -> its CURRENT definition id (the var `defn` is reused per component)
    nid = 0
    groups, insts = [], []            # insts: (parent defn var | None, child defn var, transform, name, tag)
    inst_by_var = {}
    named_t, vectors, arrays, circles = {}, {}, {}, {}
    cur_defn, g, color = None, None, None
    face_pts, face_dir = None, None
    face_true = ring_cut = ring = mesh_pts = None      # face_true: the face as drawn (face_pts rounds a circle to 16 sides)
    title = ""
    for line in _statements(rb):
        if not line or line.startswith("#"):
            continue
        m = re.match(r"(\w+) = model\.definitions\.add\(\"((?:[^\"\\]|\\.)*)\"\)", line)
        if m:
            nid += 1
            defs[m.group(1)] = cur_defn = nid
            continue
        m = re.match(r"ents = (\w+)\.entities$", line)
        if m:
            cur_defn = defs.get(m.group(1), cur_defn)
            continue
        m = re.match(r"model\.name = \"(.*)\"", line)
        if m:
            title = m.group(1)
        m = re.match(r"(\w+) = (\w+(?:\.entities)?)\.add_group$", line)
        if m:
            g = {"var": m.group(1), "n": "", "defn": None if m.group(2) == "entities" else cur_defn,
                 "pts": [], "ext": [], "mesh": False, "shapes": [], "loose": [], "faces": False, "hidden": False, "co": None, "tg": ""}
            groups.append(g)
            face_pts = face_dir = ring_cut = ring = mesh_pts = None
            continue
        m = re.match(r"(\w+) = Geom::Transformation\.(.*)$", line)
        if m:
            named_t[m.group(1)] = _transform("Geom::Transformation." + m.group(2), named_t)
            continue
        m = re.match(r"(\w+) = (\w+)(\.entities)?\.add_instance\((\w+), (.*)\)$", line)
        if m:
            parent = None if m.group(2) == "entities" else defs.get(m.group(2)) if m.group(3) else cur_defn
            rec = [parent, defs.get(m.group(4)), _transform(m.group(5), named_t), "", ""]
            insts.append(rec)
            inst_by_var[m.group(1)] = rec
            continue
        m = re.match(r"(\w+)\.name = \"((?:[^\"\\]|\\.)*)\"", line)
        if m:
            if g is not None and m.group(1) == g["var"]:
                g["n"] = m.group(2).replace('\\"', '"')
            elif m.group(1) in inst_by_var:
                inst_by_var[m.group(1)][3] = m.group(2)
            continue
        m = re.match(r"(\w+)\.layer = model\.layers\[\"(.*?)\"\]", line)
        if m:
            if g is not None and m.group(1) == g["var"]:
                g["tg"] = m.group(2)
            elif m.group(1) in inst_by_var:
                inst_by_var[m.group(1)][4] = m.group(2)
            continue
        m = re.match(r"(\w+)\.(?:hidden = true|visible = false)", line)
        if m and g is not None and m.group(1) == g["var"]:
            g["hidden"] = True
            continue
        m = re.match(r"(\w+)\.entities\.transform_entities\((\w+),", line)
        if m and m.group(2) in named_t:
            T, did = named_t[m.group(2)], defs.get(m.group(1))
            for G in groups:
                if G["defn"] == did:
                    G["pts"] = [_apply(T, p) for p in G["pts"]]
                    G["ext"] = [_ext_apply(T, e) for e in G["ext"]]
                    G["shapes"] = [_apply_shape(T, q) for q in G["shapes"]]
                    G["loose"] = [[_apply(T, p) for p in f] for f in G["loose"]]
            for rec in insts:
                if rec[0] == did:
                    rec[2] = _compose(T, rec[2])
            continue
        m = re.search(r"\.grep\(Sketchup::Group\)\[-1\]\.transform!\((.*)\)$", line)
        if m:
            last = next((G for G in reversed(groups) if G["defn"] == cur_defn), None)
            if last:
                T = _transform(m.group(1), named_t)
                last["pts"] = [_apply(T, p) for p in last["pts"]]
                last["ext"] = [_ext_apply(T, e) for e in last["ext"]]
                last["shapes"] = [_apply_shape(T, q) for q in last["shapes"]]
            continue
        m = re.match(r"mat\.color = Sketchup::Color\.new\((\d+), (\d+), (\d+)\)", line)
        if m:
            color = [int(m.group(i)) for i in (1, 2, 3)]
            continue
        if g is not None and re.match(re.escape(g["var"]) + r"\.material = mat$", line):
            g["co"] = color
            continue
        m = re.match(r"(\w+) = Geom::Vector3d\.new\((.*)\)$", line)
        if m:
            v = [_f(t.strip()) for t in m.group(2).split(",")]
            if len(v) == 3:
                vectors[m.group(1)] = tuple(v)
            continue
        if g is None:
            continue
        pts = [tuple(float(x) for x in t) for t in _PT.findall(line)]
        if ring_cut and ".erase!" in line and "min_by" in line:       # annulus: the inner disc is dropped before the extrusion
            face_pts, face_true, face_dir, ring = ring_cut[0], ring_cut[0], None, ring_cut[1]
            continue
        m = _CUT.match(line)
        if m:                                                          # a hole, slot or bore cut into the part
            if face_pts and (m.group(2) or m.group(4) in vectors):
                if m.group(2):
                    v = [0.0, 0.0, 0.0]
                    v["xyz".index(m.group(2))] = 1.0 if m.group(3) == "<" else -1.0
                else:
                    v = vectors[m.group(4)]
                ln = math.sqrt(sum(c * c for c in v)) or 1.0
                d = _f(m.group(6)) * (-1 if m.group(5) else 1)
                cut = tuple(c / ln * d for c in v)
                g["shapes"].append(("ext", True, face_true, cut))
                g["pts"] += [tuple(p[i] + cut[i] for i in range(3)) for p in face_pts]
                g["ext"].append((list(face_pts), cut))
            face_pts = None
            continue
        if line.startswith("ix = [") and "mesh.add_point" in line:
            mesh_pts = pts
        m = re.match(r"(\d+)\.times \{ \|k\| (\d+)\.times", line)
        if m and mesh_pts:                                             # elbow tube: rings of n points, one short prism per step
            n = int(m.group(2))
            rings = [mesh_pts[i:i + n] for i in range(0, len(mesh_pts), n)]
            mid = [tuple(sum(q[i] for q in R) / n for i in range(3)) for R in rings]
            g["shapes"] += [("ext", False, R, tuple(mid[k + 1][i] - mid[k][i] for i in range(3))) for k, R in enumerate(rings[:-1])]
            continue
        if line.startswith("_dia = ") and len(pts) == 2:
            g["shapes"].append(("ball", False, tuple((a + b) / 2 for a, b in zip(*pts)), math.dist(*pts) / 2))
        if re.match(r"ge\.add_face\(\[", line):
            g["loose"].append(pts)
        m = re.search(r"(?:(\w+) = )?\w+(?:\.entities)?\.add_circle\((\[[^\]]*\]|\w+),\s*(\[[^\]]*\]|\w+),\s*" + _NUM + r"\.mm(?:,\s*(\d+))?", line)
        if m:
            c = _vec(m.group(2)) if m.group(2).startswith("[") else None
            n = _vec(m.group(3)) if m.group(3).startswith("[") else vectors.get(m.group(3))
            if c and n:
                P = _circle(c, n, float(m.group(4)))
                fine = _circle(c, n, float(m.group(4)), (lambda k: k if k <= 12 else max(k, 96))(int(m.group(5) or 24)))      # a round part as round; few sides = a hex head
                g["pts"] += P
                if m.group(1) == "oc":
                    ring_cut = (fine,)
                elif ring_cut and len(ring_cut) == 1:
                    ring_cut += (fine,)
                if m.group(1):
                    circles[m.group(1)] = (P, fine)
            continue
        m = re.search(r"add_arc\((\[[^\]]*\]|\w+),.*?,\s*" + _NUM + r"\.mm", line)
        if m:
            c = _vec(m.group(1)) if m.group(1).startswith("[") else None
            if c:
                r = float(m.group(2))
                g["pts"] += [tuple(c[i] + (r if i == k else 0) * s for i in range(3)) for k in range(3) for s in (-1, 1)]
            continue
        m = re.match(r"(\w+) = (\[\[.*\]\])$", line)
        if m and pts:
            arrays[m.group(1)] = pts
        if pts:
            g["pts"] += pts
        m = re.search(r"(\w+) = \w+(?:\.entities)?\.add_face\((.*)\)$", line)
        if m:
            g["faces"] = True
            arg = m.group(2).strip()
            if pts:
                face_pts, face_dir = pts, None
                face_true = pts
            elif arg in circles:
                (face_pts, face_true), face_dir = circles[arg], None
            elif arg in arrays:
                face_pts, face_dir = arrays[arg], None
                face_true = face_pts
            else:
                face_pts = None
            continue
        m = re.match(r"\w+ = (\w+)\.map \{ \|e\| e\.faces \}", line)
        if m:
            (face_pts, face_true), face_dir = circles.get(m.group(1), (None, None)), None   # a drilled-hole disk
            continue
        if "add_faces_from_mesh" in line or "followme" in line or ".add_faces" in line:
            g["faces"] = g["mesh"] = True
            continue
        m = re.match(r"\w+\.reverse! if \w+\.normal\.([xyz]) ([<>]) 0", line)
        if m:
            d = [0.0, 0.0, 0.0]
            d["xyz".index(m.group(1))] = 1.0 if m.group(2) == "<" else -1.0
            face_dir = tuple(d)
            continue
        m = re.match(r"\w+\.reverse! if \w+\.normal\.dot\((\w+)\) < 0", line)
        if m and m.group(1) in vectors:
            v = vectors[m.group(1)]
            ln = math.sqrt(sum(c * c for c in v)) or 1.0
            face_dir = tuple(c / ln for c in v)
            continue
        m = re.search(r"(\w+)\.pushpull\((.+)\)$", line)
        if m and face_pts:
            fvar, arg = m.group(1), m.group(2).strip()
            mv = re.match(r"(\w+)\.length$", arg)
            if mv and mv.group(1) in vectors:
                d = math.sqrt(sum(c * c for c in vectors[mv.group(1)]))
            else:
                try:
                    d = _f(arg)
                except ValueError:
                    continue
            nv = face_dir or _newell(face_pts)
            dirs = [] if nv is None else [nv] if face_dir else [nv, tuple(-c for c in nv)]   # unknown sense: both ways
            if nv is not None:
                v = tuple(c * d for c in nv)
                g["shapes"].append(("ext", bool(g["shapes"]) and fvar in ("hdisk", "cface"), face_true, v))
                if ring:
                    g["shapes"].append(("ext", True, ring, v))
                    ring = None
            for nv in dirs:
                g["pts"] += [tuple(p[i] + nv[i] * d for i in range(3)) for p in face_pts]
                g["ext"].append((list(face_pts), tuple(c * d for c in nv)))

    # world transform + parent instance name + inherited tag for each definition, from the instance tree
    paths: dict = {None: [(_IDENT, "root", "")]}
    pending = list(insts)
    for _ in range(12):
        nxt = []
        for parent, child, T, name, tag in pending:
            if parent not in paths:
                nxt.append((parent, child, T, name, tag))
                continue
            for PT, pname, ptag in paths[parent]:
                paths.setdefault(child, []).append((_compose(PT, T), name or pname, tag or ptag))
        if not nxt or len(nxt) == len(pending):
            break
        pending = nxt
    out = []
    for G in groups:
        if G["loose"] and not G["shapes"]:
            G["shapes"] = [("hull", False, G["loose"], None)]
        if not (G["faces"] and G["pts"]):
            continue
        for T, pname, ptag in paths.get(G["defn"], [(_IDENT, "root", "")]):
            P = [_apply(T, p) for p in G["pts"]] if T is not _IDENT else G["pts"]
            out.append({"n": G["n"], "p": pname, "tg": G["tg"] or ptag, "co": G["co"], "hidden": G["hidden"], "pts": P,
                        "ext": [_ext_apply(T, e) for e in G["ext"]] if T is not _IDENT else G["ext"], "mesh": G["mesh"],
                        "shapes": [_apply_shape(T, q) for q in G["shapes"]] if T is not _IDENT else G["shapes"],
                        "mn": [min(p[i] for p in P) for i in range(3)], "mx": [max(p[i] for p in P) for i in range(3)]})
    return {"title": title, "g": out}
