#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
tbs_draw.py — Neutral drawing + material primitives for the TBS-001 SketchUp models.

The generic Ruby-emitting helpers (mm, ruby_box/cylinder/prism/pipe/pipe_run/..., component,
material + mute/ghost machinery, vector math) shared by EVERY model generator. Extracted from
generate_sketchup_model.py (Phase 0 of the model-aggregation plan) so no model imports the
"overview" module just to draw — overview becomes a pure aggregator.

Holds the SHARED mutable build state (_MAT_BY_COLOR material registry, the muted()/_CTX_* ghost
context). Import this module (e.g. `import tbs_draw as draw`) so every reader sees the one live
state; do NOT `from tbs_draw import _CTX_FORCE` (that copies a stale binding).
"""
import math
import contextlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "generators"))

def mm(val):
    """Render a millimeter value as a Ruby literal carrying the `.mm` suffix.

    SketchUp's geometry database is always inches internally, but the Ruby API
    converts on input: `2362.mm` yields the correct inch value. Emitting `.mm`
    keeps the generated Ruby readable in the project's native millimeters and
    lets SketchUp do the conversion, rather than baking in pre-divided floats.
    """
    # Drop a trailing ".0" so whole numbers read as 2362.mm, not 2362.0.mm.
    if isinstance(val, float) and val.is_integer():
        val = int(val)
    return f"{val}.mm"
_CANON_RGB = {
    # tight greys / near-blacks (Δ≤6)
    (32, 32, 32): (26, 26, 26),
    (34, 34, 40): (26, 26, 26), (34, 34, 34): (26, 26, 26),
    (43, 43, 48): (42, 42, 42), (44, 44, 44): (42, 42, 42),
    (58, 58, 58): (51, 52, 58), (58, 58, 66): (51, 52, 58),
    (80, 80, 88): (80, 80, 90),
    (96, 96, 104): (88, 96, 112),
    (122, 128, 136): (128, 128, 138),
    (126, 126, 118): (119, 119, 119), (128, 128, 128): (119, 119, 119),
    (154, 160, 160): (154, 160, 166), (154, 160, 168): (154, 160, 166),
    (192, 192, 200): (184, 188, 196),
    (200, 176, 106): (200, 176, 112),
    (216, 207, 188): (216, 208, 188),
    # same-hue color pairs (Δ≤10) — blue / yellow, imperceptible
    (41, 128, 185): (41, 121, 184),
    (245, 197, 24): (241, 196, 15),
}
def hex_to_rgb(h):
    """Convert '#RRGGBB' to (r, g, b), collapsing near-identical colors to a canonical value so
    they share a material (holds the Sketchfab material count down)."""
    h = h.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return _CANON_RGB.get(rgb, rgb)
MUTE_NEUTRAL = (190, 190, 195)
GHOST_HEX = "#8C929B"   # single neutral blue-gray for ALL forced-ghost context (construction prior phases)
def mute_hex(h, f, neutral=MUTE_NEUTRAL):
    """Blend a '#RRGGBB' color a fraction `f` toward `neutral` (0 = unchanged, 1 = full
    neutral).  Used to desaturate ghosted context (e.g. IBC tanks) so strong circuit
    colors don't bury the key components — matches the muted feel of overview.skp.
    Under a forced-muted (ghost) context, ALL colors collapse to the single GHOST_HEX so the
    faded prior-phase context reads as one uniform gray (easiest to read against the current
    phase's full-color additions) and shares ONE material (Sketchfab caps materials at ~100)."""
    if _CTX_FORCE:
        return GHOST_HEX
    if not f:
        return h
    r, g, b = hex_to_rgb(h)
    nr, ng, nb = neutral
    blend = lambda c, n: round(c * (1 - f) + n * f)
    return "#%02X%02X%02X" % (blend(r, nr), blend(g, ng), blend(b, nb))
_MAT_BY_COLOR = {}
def shared_mat_name(name, color, alpha):
    """Return a material name shared by every element of the same CANONICAL color + alpha.
    Under a forced-muted (ghost) context the name is namespaced ('ghost ' prefix) and keyed
    separately, so a ghosted static copy never collides on the same material as its full-color
    live twin (same group name, different color/alpha). Outside a forced context this is
    byte-identical to before (the key gains a constant False prefix; the returned name is unchanged)."""
    key = (_CTX_FORCE, hex_to_rgb(color), alpha if alpha is not None else 1.0)
    return _MAT_BY_COLOR.setdefault(key, ("ghost " + name) if _CTX_FORCE else name)
_CTX_MUTE, _CTX_ALPHA, _CTX_FORCE = 0.0, None, False
@contextlib.contextmanager
def muted(mute, alpha, force=False):
    """Within this block, drawing helpers build muted CONTEXT/backdrop geometry at source.
    force=True makes the context's mute/alpha WIN over whatever the caller passes — so builders
    that hardcode their own alpha/mute (e.g. ibc_stack(alpha=0.85)) are still fully ghosted."""
    global _CTX_MUTE, _CTX_ALPHA, _CTX_FORCE
    prev = (_CTX_MUTE, _CTX_ALPHA, _CTX_FORCE)
    _CTX_MUTE, _CTX_ALPHA, _CTX_FORCE = mute, alpha, force
    try:
        yield
    finally:
        _CTX_MUTE, _CTX_ALPHA, _CTX_FORCE = prev
def _mute_ctx(mute, alpha):
    """Resolve a helper's mute/alpha against the current muted() context (idempotent).
    Under force, the context values override the caller's; otherwise the caller's explicit
    (non-None) values win, so outside a muted() block this is byte-identical to passing them through."""
    if _CTX_FORCE:
        return (_CTX_MUTE, _CTX_ALPHA if _CTX_ALPHA is not None else alpha)
    return (_CTX_MUTE if mute is None else mute, _CTX_ALPHA if alpha is None else alpha)
def ruby_box(name, x, y, z, w, d, h, color=None, alpha=None, both_sides=False, mute=None,
             holes=None, hole_axis=None, cutouts=None, outline=None):
    """Generate Ruby to create a named box group inside the `ents` context.

    Parameters are in mm. x, y, z: origin corner (min X, min Yd, min Z).
    w, d, h: width (X), depth (Yd), height (Z). Boxes are added to `ents`,
    the entities collection of the enclosing component definition.
    `both_sides` paints the back faces too (so interior + exterior read the
    same — used for the container shell).

    `holes` cuts real drilled clearance holes THROUGH the panel (a void, not a
    part — so a pipe/cable reads as passing through a hole, not fused into the
    slab; see check_interference.py --pipes).  Each hole is `(a, b, r)` in mm
    world coords of the two in-plane axes, radius r, cut along `hole_axis`
    ("x"/"y"/"z" — the panel's thin axis): x→(yd,z), y→(x,z), z→(x,yd).  The
    cutter is oversized ±2mm so it cleanly penetrates both faces via
    Group#subtract; material is applied to the resulting solid.

    `cutouts` routes RECTANGULAR openings through the same thin axis: each `(a0, a1, b0, b1)` in the same
    in-plane world coords as `holes`.  One reaching (or within 5mm of) a panel edge is cut to that edge as a
    notch, so a single sheet carries every routed window instead of being drawn as strips.

    `outline` replaces the plan rectangle with an (x, y) polygon of the same extent (a chamfered long edge).
    """
    mute, alpha = _mute_ctx(mute, alpha)
    # Sum in millimeters first, then render each corner with the `.mm` suffix.
    z0, h_mm = mm(z), mm(h)

    corners = ", ".join(f"[{mm(px)},{mm(py)},{z0}]" for px, py in outline or ((x, y), (x + w, y), (x + w, y + d), (x, y + d)))
    lines = [
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  face = grp.entities.add_face({corners})',
        f'  face.reverse! if face.normal.z < 0',
        f'  face.pushpull({h_mm})',
    ]

    if cutouts:
        span = {"x": (x, x + w, w), "y": (y, y + d, d), "z": (z, z + h, h)}[hole_axis]
        inplane = {"x": ((y, y + d), (z, z + h)),
                   "y": ((x, x + w), (z, z + h)),
                   "z": ((x, x + w), (y, y + d))}[hole_axis]
        near, thick = span[0], span[2]

        def _edge(v, lo, hi):                          # snap within 5mm of an edge (or past it) onto the edge
            return lo if v < lo + 5.0 else hi if v > hi - 5.0 else v

        def _pt(a, b):
            q = {"x": (near, a, b), "y": (a, near, b), "z": (a, b, near)}[hole_axis]
            return "[" + ",".join(mm(c) for c in q) + "]"
        for a0, a1, b0, b1 in cutouts:
            (la, ha), (lb, hb) = inplane
            a0, a1, b0, b1 = _edge(a0, la, ha), _edge(a1, la, ha), _edge(b0, lb, hb), _edge(b1, lb, hb)
            if a1 - a0 < 1 or b1 - b0 < 1:
                continue
            lines += [
                f'  cface = grp.entities.add_face({_pt(a0, b0)}, {_pt(a1, b0)}, {_pt(a1, b1)}, {_pt(a0, b1)})',
                f'  cface.reverse! if cface.normal.{hole_axis} < 0',   # normal into the solid
                f'  cface.pushpull({mm(thick)})',                       # through to the far face → routed opening
            ]

    if holes:
        # Cut real drilled clearance holes by drawing each circle COPLANAR on the panel's NEAR face and
        # pushpulling it through the thickness.  (Group#subtract does NOT chain in this SketchUp — the 2nd
        # boolean silently collapses the solid to garbage; coplanar-face pushpull is robust and adds one
        # clean 24-segment hole each, staying manifold.)  Keep each hole a safe MARGIN inside the panel
        # on both in-plane axes so a near-edge razor sliver can't form.
        span = {"x": (x, x + w, w), "y": (y, y + d, d), "z": (z, z + h, h)}[hole_axis]
        inplane = {"x": ((y, y + d), (z, z + h)),
                   "y": ((x, x + w), (z, z + h)),
                   "z": ((x, x + w), (y, y + d))}[hole_axis]
        normal = {"x": "[1,0,0]", "y": "[0,1,0]", "z": "[0,0,1]"}[hole_axis]
        near, thick = span[0], span[2]
        MARGIN = 5.0

        def _clamp(v, lo, hi, r):
            return min(max(v, lo + r + MARGIN), hi - r - MARGIN)
        for a, b, r in holes:
            a = _clamp(a, inplane[0][0], inplane[0][1], r)
            b = _clamp(b, inplane[1][0], inplane[1][1], r)
            if hole_axis == "x":
                cc = f'[{mm(near)},{mm(a)},{mm(b)}]'
            elif hole_axis == "y":
                cc = f'[{mm(a)},{mm(near)},{mm(b)}]'
            else:
                cc = f'[{mm(a)},{mm(b)},{mm(near)}]'
            lines += [
                f'  hcirc = grp.entities.add_circle({cc}, {normal}, {mm(r)}, 24)',
                f'  hdisk = hcirc.map {{ |e| e.faces }}.flatten.uniq.min_by {{ |ff| ff.area }}',
                f'  hdisk.reverse! if hdisk.normal.{hole_axis} < 0',   # normal into the solid
                f'  hdisk.pushpull({mm(thick)})',                       # through to the far face → hole
            ]

    if color:
        color = mute_hex(color, mute)
        r, g, b = hex_to_rgb(color)
        # Reuse the material if it already exists so re-sends don't pile up
        # "Container Ceiling2", "Container Ceiling3", … duplicates.
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || '
                     f'model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({r}, {g}, {b})')
        # Always set alpha (default opaque) so a reused material can't keep a
        # stale translucency from an earlier run.
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append(f'  grp.material = mat')
        if both_sides:
            lines.append(f'  grp.entities.grep(Sketchup::Face).each '
                         f'{{ |f| f.material = mat; f.back_material = mat }}')

    lines.append('')
    return '\n'.join(lines)
def ruby_prism(name, pts, z, h, color=None, alpha=None, mute=None, holes=None, axis="z", x_slot=None, pockets=()):
    """A prism from an arbitrary polygon, pushpulled by h. Same material handling as ruby_box. Used for
    NOTCHED grates so the deck is ONE continuous piece (a bite cut out of one edge), and for flat L-plates
    (e.g. the film-plane corner gusset) so a bent/cut part reads as a SINGLE piece, not overlapping boxes.

    `axis` picks the extrude direction + the plane the `pts` live in: 'z' (default) = profile is (x, y) at
    height z, pushpulled +h in Z; 'y' = profile is (x, zc) in the X-Z plane at depth y=z, pushpulled +h in Y;
    'x' = profile is (y, zc) in the Y-Z plane at x=z, pushpulled +h in X. `holes`: Z-axis (round or slot), Y-axis (round (x, z, r))
    or X-axis (round (y, z, r), or a rectangular bore (y0, z0, y1, z1) end to end for a hollow section).

    `holes` cuts real drilled clearance cutouts THROUGH the slab (along its Z thickness) so a pipe
    reads as passing through a hole/slot, not fused into the deck (see check_interference.py --pipes).
    Each entry is either a ROUND hole `(cx, cy, r)` or a rectangular SLOT `(x0, y0, x1, y1)`, in mm
    XY world coords; each must sit strictly INSIDE the polygon (coplanar-face pushpull, same robust
    drill as ruby_box — Group#subtract chaining is unreliable in this SketchUp).
    `pockets` (Z prism) = blind cuts up into the underside, (x0, y0, x1, y1, depth)."""
    mute, alpha = _mute_ctx(mute, alpha)
    z0, h_mm = mm(z), mm(h)
    if axis == "y":                                          # profile (x, zc) in the X-Z plane at Y=z0, extrude +Y
        face_pts = ", ".join(f"[{mm(px)},{z0},{mm(py)}]" for px, py in pts)
    elif axis == "x":                                        # profile (y, zc) in the Y-Z plane at X=z0, extrude +X
        face_pts = ", ".join(f"[{z0},{mm(px)},{mm(py)}]" for px, py in pts)
    else:                                                    # 'z' (default): profile (x, y) at Z=z0, extrude +Z
        face_pts = ", ".join(f"[{mm(px)},{mm(py)},{z0}]" for px, py in pts)
    lines = [
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  face = grp.entities.add_face({face_pts})',
        f'  face.reverse! if face.normal.{axis} < 0',
        f'  face.pushpull({h_mm})',
    ]
    for hole in (holes or []):
        if len(hole) == 3 and axis == "y":                   # round hole (cx, cz, r) through a profiled X-Z slab
            cx, cz, r = hole
            lines.append(f'  hc = grp.entities.add_circle([{mm(cx)},{z0},{mm(cz)}], [0,1,0], {mm(r)}, 24)')
            lines.append('  hf = hc.map { |e| e.faces }.flatten.uniq.min_by { |ff| ff.area }')
            lines.append('  if hf; hf.reverse! if hf.normal.y < 0; hf.pushpull(%s); end' % h_mm)
            continue
        if len(hole) == 3 and axis == "x":                   # round hole (cy, cz, r) through a profiled Y-Z slab
            cy, cz, r = hole
            lines.append(f'  hc = grp.entities.add_circle([{z0},{mm(cy)},{mm(cz)}], [1,0,0], {mm(r)}, 24)')
            lines.append('  hf = hc.map { |e| e.faces }.flatten.uniq.min_by { |ff| ff.area }')
            lines.append('  if hf; hf.reverse! if hf.normal.x < 0; hf.pushpull(%s); end' % h_mm)
            continue
        if len(hole) == 4 and axis == "x":                   # rectangular bore (y0, z0, y1, z1) end to end — a hollow section
            hy0, hz0, hy1, hz1 = hole
            lines.append(f'  hf = grp.entities.add_face([{z0},{mm(hy0)},{mm(hz0)}], [{z0},{mm(hy1)},{mm(hz0)}], '
                         f'[{z0},{mm(hy1)},{mm(hz1)}], [{z0},{mm(hy0)},{mm(hz1)}])')
            lines.append('  if hf; hf.reverse! if hf.normal.x < 0; hf.pushpull(%s); end' % h_mm)
            continue
        if len(hole) == 3:                                   # round hole (cx, cy, r)
            cx, cy, r = hole
            lines.append(f'  hc = grp.entities.add_circle([{mm(cx)},{mm(cy)},{z0}], [0,0,1], {mm(r)}, 24)')
            lines.append('  hf = hc.map { |e| e.faces }.flatten.uniq.min_by { |ff| ff.area }')
        else:                                                # rectangular slot (x0, y0, x1, y1)
            x0, y0, x1, y1 = hole
            lines.append(f'  hf = grp.entities.add_face('
                         f'[{mm(x0)},{mm(y0)},{z0}], [{mm(x1)},{mm(y0)},{z0}], '
                         f'[{mm(x1)},{mm(y1)},{z0}], [{mm(x0)},{mm(y1)},{z0}])')
        lines.append('  if hf; hf.reverse! if hf.normal.z < 0; hf.pushpull(%s); end' % h_mm)   # through to the far face → cutout
    for x0, y0, x1, y1, deep in pockets:
        lines.append(f'  hf = grp.entities.add_face([{mm(x0)},{mm(y0)},{z0}], [{mm(x1)},{mm(y0)},{z0}], [{mm(x1)},{mm(y1)},{z0}], [{mm(x0)},{mm(y1)},{z0}])')
        lines.append(f'  if hf; hf.reverse! if hf.normal.z < 0; hf.pushpull({mm(deep)}); end')
    if x_slot is not None:                                   # Z prism only: a rectangular slot RUNNING ALONG X, end face → end face
        sx, y0, y1, zs0, zs1, depth = x_slot                 # (end-face x, y0, y1, z0, z1, length through)
        lines.append(f'  sf = grp.entities.add_face([{mm(sx)},{mm(y0)},{mm(zs0)}], [{mm(sx)},{mm(y1)},{mm(zs0)}], '
                     f'[{mm(sx)},{mm(y1)},{mm(zs1)}], [{mm(sx)},{mm(y0)},{mm(zs1)}])')
        lines.append(f'  if sf; sf.reverse! if sf.normal.x > 0; sf.pushpull(-{mm(depth)}); end')
    if color:
        color = mute_hex(color, mute)
        r, g, b = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({r}, {g}, {b})')
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append(f'  grp.material = mat')
    lines.append('')
    return '\n'.join(lines)

def ruby_hex_nut(name, x, y, z, af, h, axis="z", color=None, alpha=None, mute=None):
    """A hex nut: across-flats `af`, height `h` along `axis`, from the min face at (x, y, z) (like ruby_cylinder)."""
    i = "xyz".index(axis)
    cu, cv = [(x, y, z)[k] for k in range(3) if k != i]
    rc = af / math.sqrt(3)
    hexa = [(cu + rc * math.cos(math.radians(60 * n)), cv + rc * math.sin(math.radians(60 * n))) for n in range(6)]
    return ruby_prism(name, hexa, (x, y, z)[i], h, color=color, alpha=alpha, axis=axis, mute=mute)


def ruby_draw_latch_1590a13(name, x, y, z, along="z", asign=1, normal="x", nsign=1, color="#C0202A", mute=None, part="all"):
    """McMaster 1590A13 low-profile draw latch, drawn to its datasheet (58mm overall, 12.7mm proud, 23mm wide, 27mm
    latching distance): both halves screw FLAT to coplanar faces spanning a joint and the bail pulls them together.
    (x, y, z) = the joint point on the mounting face. KEEPER (1.6mm catch plate) on the +`along`*asign side, the
    BODY (2mm base + curved lever + wire bail) on the other; the latch stands proud along `normal`*nsign."""
    iu, iw = "xyz".index(along), "xyz".index(normal)
    iv = 3 - iu - iw
    o = (x, y, z)
    def W(u, v, w):                                   # local (along, width, proud) → world
        p = list(o); p[iu] += asign * u; p[iv] += v; p[iw] += nsign * w
        return p
    def box(nm, u0, u1, v0, v1, w0, w1):
        a, b = W(u0, v0, w0), W(u1, v1, w1)
        lo = [min(a[k], b[k]) for k in range(3)]; hi = [max(a[k], b[k]) for k in range(3)]
        return ruby_box(nm, *lo, *[hi[k] - lo[k] for k in range(3)], color=color, mute=mute)
    keeper = [box(f"{name} keeper", 2, 15, -11, 11, 0, 1.6), box(f"{name} keeper catch", 12.5, 15, -9, 9, 1.6, 5)]
    if part == "keeper":                              # the half on the part that comes away (emit it separately)
        return "\n".join(keeper)
    out = (keeper if part == "all" else []) + [box(f"{name} body base", -43, -2, -11.7, 11.7, 0, 2)]
    lever = [(-6, 2), (-34, 2), (-40, 5), (-44, 10), (-42, 12.7), (-34, 9.5), (-8, 9.5), (-6, 6)]
    pts = []
    for u, w in lever:
        p = W(u, 0, w)
        pts.append(tuple(p[k] for k in range(3) if k != iv))
    out.append(ruby_prism(f"{name} lever", pts, o[iv] - 8, 16, color=color, axis="xyz"[iv], mute=mute))
    for v in (-9, 9):                                 # wire bail: two side rods + the cross rod that hooks the catch
        a = W(-10, v, 5); b = W(13.5, v, 5)
        out.append(ruby_cylinder(f"{name} bail", *[min(a[k], b[k]) if k == iu else a[k] for k in range(3)], 1.2, 23.5, color="#8A8A92", axis=along, mute=mute))
    c0 = W(13.5, -9, 5)
    out.append(ruby_cylinder(f"{name} bail", *[c0[k] if k != iv else o[iv] - 9 for k in range(3)], 1.2, 18, color="#8A8A92", axis="xyz"[iv], mute=mute))
    return "\n".join(out)


HEX_KEY_AF = {2.0: 2.5, 2.5: 3.0, 3.0: 4.0, 4.0: 5.0}      # flat-head socket key size (mm A/F) by shank radius (M4/M5/M6/M8)


def ruby_flat_head(name, x, y, z, r, length, axis="z", head_end=1, color=None, mute=None, spec=None):
    """A countersunk flat-head screw seated flush: the shank (Ø2r × length along `axis`, from the min corner like
    ruby_cylinder), a Ø4r head face on the `head_end` end (+1 = max, −1 = min) standing 0.2mm proud of the part,
    and a dark hex socket on it so the screw reads as a flat-head at a glance.  `spec` = a FASTENERS flat-head
    part number: the head face stays where (x,y,z) + `length` put it, and the shank, head Ø and socket are drawn
    at catalog size — the shank runs the full catalog length L in from the head face."""
    i = "xyz".index(axis)
    start = (x, y, z)[i]
    face = start + length if head_end > 0 else start
    if spec is not None:
        B = FASTENERS[spec]
        r, length = B["d"] / 2, B["L"]
        start = face - length if head_end > 0 else face
        x, y, z = tuple(start if k == i else (x, y, z)[k] for k in range(3))
        out = [ruby_cylinder(name, x, y, z, r, length, color=color, axis=axis, mute=mute)]
        hd = (face - B["head_h"] + 0.2) if head_end > 0 else face - 0.2     # flush in its countersink, 0.2 proud so it shows
        out.append(ruby_cylinder(f"{name} head", *tuple(hd if k == i else (x, y, z)[k] for k in range(3)),
                                 B["head_d"] / 2, B["head_h"], color=color, axis=axis, mute=mute))
        cu, cv = [(x, y, z)[k] for k in range(3) if k != i]
        if B.get("drive") == "phillips":      # cross recess: arms 0.6 × head Ø long, 0.15 × head Ø wide
            a, w = 0.3 * B["head_d"], 0.075 * B["head_d"]
            recess = [(cu + du, cv + dv) for du, dv in ((w, w), (a, w), (a, -w), (w, -w), (w, -a), (-w, -a),
                                                        (-w, -w), (-a, -w), (-a, w), (-w, w), (-w, a), (w, a))]
            out.append(ruby_prism(f"{name} recess", recess, face + 0.2 if head_end > 0 else face - 0.25, 0.05, color="#1E1E22", axis=axis, mute=mute))
            return "\n".join(out)
        rh = B["key"] / math.sqrt(3)
        hexa = [(cu + rh * math.cos(math.radians(30 + 60 * n)), cv + rh * math.sin(math.radians(30 + 60 * n))) for n in range(6)]
        out.append(ruby_prism(f"{name} socket", hexa, face + 0.2 if head_end > 0 else face - 0.25, 0.05, color="#1E1E22", axis=axis, mute=mute))
        return "\n".join(out)
    at = lambda v: tuple(v if k == i else (x, y, z)[k] for k in range(3))
    out = [ruby_cylinder(name, x, y, z, r, length, color=color, axis=axis, mute=mute),
           ruby_cylinder(f"{name} head", *at(face - 0.2), 2 * r, 0.4, color=color, axis=axis, mute=mute)]
    rh = HEX_KEY_AF.get(r, 1.3 * r) / math.sqrt(3)
    cu, cv = [(x, y, z)[k] for k in range(3) if k != i]
    hexa = [(cu + rh * math.cos(math.radians(30 + 60 * n)), cv + rh * math.sin(math.radians(30 + 60 * n))) for n in range(6)]
    out.append(ruby_prism(f"{name} socket", hexa, face + 0.2 if head_end > 0 else face - 0.25, 0.05, color="#1E1E22", axis=axis, mute=mute))
    return "\n".join(out)

def component(defn_name, tag, body):
    """Wrap a body of ruby_box calls into a ComponentDefinition + instance.

    The body builds geometry into `ents`; we then place one instance and put
    it on `tag`.
    """
    return f'''  # ═══ {defn_name} ═══
  defn = model.definitions.add("{defn_name}")
  ents = defn.entities
{body}
  inst = entities.add_instance(defn, Geom::Transformation.new)
  inst.name = "{defn_name}"
  inst.layer = model.layers["{tag}"]
'''
def ruby_cone_wire(name, apex, base, tag):
    """Generate Ruby for a wireframe pyramid (edges only) in `ents`.

    apex: (x, y, z). base: 4 (x, y, z) corners. The edges are assigned to
    `tag`, whose line style is set to dashed in the main script — so the cone
    reads as dashed guidance geometry rather than a solid system.
    """
    a = f'[{mm(apex[0])},{mm(apex[1])},{mm(apex[2])}]'
    b = [f'[{mm(p[0])},{mm(p[1])},{mm(p[2])}]' for p in base]
    return '\n'.join([
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  ge = grp.entities',
        f'  apex = {a}',
        f'  b0 = {b[0]}; b1 = {b[1]}; b2 = {b[2]}; b3 = {b[3]}',
        f'  edges = []',
        f'  edges.concat(ge.add_edges(b0, b1, b2, b3, b0))',
        f'  edges << ge.add_line(apex, b0)',
        f'  edges << ge.add_line(apex, b1)',
        f'  edges << ge.add_line(apex, b2)',
        f'  edges << ge.add_line(apex, b3)',
        f'  lyr = model.layers["{tag}"]',
        f'  edges.each {{ |e| e.layer = lyr if e.is_a?(Sketchup::Edge) }}',
        '',
    ])
def ruby_cylinder(name, cx, cy, cz, radius, height, color=None, alpha=None,
                  n=24, axis="z", mute=None):
    """Generate Ruby for a cylinder in `ents`, axis along +x/+y/+z.

    (cx, cy, cz): center of the base circle. radius/height in mm. Used for
    round bodies (filters, drum, ducts, pipe stubs, fans).
    """
    mute, alpha = _mute_ctx(mute, alpha)
    normal = {"z": "[0,0,1]", "y": "[0,1,0]", "x": "[1,0,0]"}[axis]
    lines = [
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  ge = grp.entities',
        f'  circle = ge.add_circle([{mm(cx)},{mm(cy)},{mm(cz)}], '
        f'{normal}, {mm(radius)}, {n})',
        f'  cface = ge.add_face(circle)',
        f'  cface.reverse! if cface.normal.{axis} < 0',
        f'  cface.pushpull({mm(height)})',
    ]
    if color:
        color = mute_hex(color, mute)
        r, g, b = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || '
                     f'model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({r}, {g}, {b})')
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append(f'  grp.material = mat')
    lines.append('')
    return '\n'.join(lines)


def ruby_sphere(name, cx, cy, cz, radius, color=None, alpha=None, n=24, mute=None):
    """Generate Ruby for a sphere centered at (cx, cy, cz), radius in mm. Built by revolving a
    semicircle profile 360° about the vertical (Z) axis through the center. Used for round joints —
    e.g. the elbow that blends a bent round-bar handle into one continuous L-piece."""
    mute, alpha = _mute_ctx(mute, alpha)
    lines = [
        f'  # {name}',
        '  grp = ents.add_group',
        f'  grp.name = "{name}"',
        '  ge = grp.entities',
        f'  _c = Geom::Point3d.new([{mm(cx)},{mm(cy)},{mm(cz)}])',
        f'  _arc = ge.add_arc(_c, [0,0,1], [0,1,0], {mm(radius)}, 0, Math::PI, {n})',
        f'  _dia = ge.add_line([{mm(cx)},{mm(cy)},{mm(cz + radius)}], [{mm(cx)},{mm(cy)},{mm(cz - radius)}])',
        '  _pf = ge.add_face(_arc + [_dia])',
        f'  _path = ge.add_circle(_c, [0,0,1], {mm(radius)}, {n})',
        '  _pf.followme(_path)',
        '  _path.each { |e| e.erase! if e.valid? }',
    ]
    if color:
        color = mute_hex(color, mute)
        r, g, b = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || '
                     f'model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({r}, {g}, {b})')
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append('  grp.material = mat')
    lines.append('')
    return '\n'.join(lines)


def ruby_bolt(name, x, y, z, length, radius=6.0, axis="z", color=None, head="base", nut="far", mute=None,
              spec=None, grip=None, nut_spec=None, washer_spec=None, washers=(0, 0), lock_spec=None):
    """A fastener: an Ø(2·radius) shank from (x,y,z) along +`axis` by `length`, PLUS a hex HEAD and/or hex
    NUT drawn as 6-sided prisms so it reads as a real bolt, not a plain rod.  `head`/`nut` name the end each
    sits on: "base" = the (x,y,z) end, "far" = the (base+length) end, or None (omit — e.g. a nut-less anchor
    or self-drilling screw).  Hex circumradius ≈ 1.65·radius, thickness ≈ 1.35·radius (real hex proportions).
    The head/nut protrude just proud of the shank ends (against the clamped faces).

    `spec` = a FASTENERS part number: the fastener is drawn at TRUE size instead.  (x,y,z) + `length` then mark
    the clamped faces — the head bears on the `head` end's face, the joint is `grip` thick (default `length`)
    and the nut bears on its far face.  `washers` = (under the head, under the nut) of `washer_spec`, plus one
    `lock_spec` (split lock) next to the nut, or under the head when there is no nut; the head and nut stand off by the washer stack.  The shank is the
    catalog length L from under the head, so its tail shows where it really ends (past a nut, or into a tapped
    plate / rivet nut / weld nut when `nut` is None)."""
    if spec is not None:
        return _ruby_bolt_spec(name, x, y, z, length, axis, color, head, nut, mute,
                               spec, grip, nut_spec, washer_spec, washers, lock_spec)
    hex_r, hex_h = radius * 1.65, radius * 1.35
    ai = {"x": 0, "y": 1, "z": 2}[axis]
    out = [ruby_cylinder(name, x, y, z, radius, length, color=color, axis=axis, mute=mute)]
    for kind, end in (("head", head), ("nut", nut)):
        if not end:
            continue
        b = [x, y, z]
        b[ai] += length if end == "far" else -hex_h            # protrude outward past that shank end
        out.append(ruby_cylinder(f"{name} {kind}", b[0], b[1], b[2], hex_r, hex_h,
                                 color=color, axis=axis, n=6, mute=mute))
    return "\n".join(out)


# The house M12 wall-bolt nut side (plain nut + split lock over a flat washer) and its flat washer — every M12
# wall-sandwich and CJ bolt runs it (nut-m12-plain + washer-m12-split + washer-m12-flat).
M12_NUT_KIT = dict(nut_spec="90591A181", washer_spec="91166A290", lock_spec="91202A246")


def wall_bolt_spec(flush):
    """The M12 wall bolt: head flush in the outside plate behind a folded cargo door, else a hex head."""
    return "91263A945" if flush else "91280A734"


def wall_bolt(flush, shims=2):
    """The M12 wall bolt's ruby_bolt keywords, less the bolt itself (wall_bolt_spec): a washer and the shims under a hex head."""
    return dict(washers=(0, 1) if flush else (1 + shims, 1), **M12_NUT_KIT)


def _ruby_bolt_spec(name, x, y, z, length, axis, color, head, nut, mute, spec, grip, nut_spec, washer_spec,
                    washers, lock_spec):
    """ruby_bolt at catalog size — see ruby_bolt(spec=…)."""
    B = FASTENERS[spec]
    ai = {"x": 0, "y": 1, "z": 2}[axis]
    p0 = (x, y, z)
    g = length if grip is None else grip
    sgn = -1 if head == "far" else 1                          # +1: the bolt points +axis (head on the base face)
    face = p0[ai] + (length if head == "far" else 0)          # the head-side clamped face
    out = []

    def at(c):
        return tuple(c if k == ai else p0[k] for k in range(3))

    def slab(nm, c0, t, r, n=24):                              # a disk/prism of thickness t from c0 outward along −sgn
        lo = c0 - t if sgn > 0 else c0
        return ruby_cylinder(nm, *at(lo), r, t, color=color, axis=axis, n=n, mute=mute)

    def slab_in(nm, c0, t, r, n=24):                           # thickness t from c0 inward along +sgn
        lo = c0 if sgn > 0 else c0 - t
        return ruby_cylinder(nm, *at(lo), r, t, color=color, axis=axis, n=n, mute=mute)

    n_h, n_n = washers
    c = face
    if washer_spec:
        for k, w in enumerate([washer_spec] * n_h + ([lock_spec] if lock_spec and not nut else [])):
            out.append(slab(f"{name} washer {k + 1}", c, fastener_t(w), FASTENERS[w]["od"] / 2))
            c -= sgn * fastener_t(w)
    bearing = c                                               # under the head
    if head:
        if B["kind"] == "flat":
            out.append(slab_in(f"{name} head", bearing, B["head_h"], B["head_d"] / 2))
        elif B["kind"] == "pan":
            out.append(slab(f"{name} head", bearing, B["head_h"], B["head_d"] / 2))
        else:
            hb = bearing
            if B["kind"] == "flange_hex":
                ft = 0.25 * B["head_h"]
                out.append(slab(f"{name} head flange", hb, ft, B["flange_d"] / 2))
                hb -= sgn * ft
            hh = B["head_h"] - (bearing - hb) * sgn
            out.append(slab(f"{name} head", hb, hh, B["head_af"] / math.sqrt(3), n=6))
    lo = bearing if sgn > 0 else bearing - B["L"]
    out.insert(0, ruby_cylinder(name, *at(lo), B["d"] / 2, B["L"], color=color, axis=axis, mute=mute))
    if nut:
        c = face + sgn * g
        stack = [washer_spec] * n_n + ([lock_spec] if lock_spec else [])
        for k, w in enumerate(stack):
            out.append(slab_in(f"{name} nut washer {k + 1}", c, fastener_t(w), FASTENERS[w]["od"] / 2))
            c += sgn * fastener_t(w)
        if nut_spec:
            N = FASTENERS[nut_spec]
            out.append(slab_in(f"{name} nut", c, N["h"], N["af"] / math.sqrt(3), n=6))
    return "\n".join(out)
def ruby_tri(name, p1, p2, p3, thick, color=None, alpha=None, mute=None):
    """Triangular plate: a face through p1,p2,p3 pushpulled by `thick` along its
    normal (used for gusset plates)."""
    mute, alpha = _mute_ctx(mute, alpha)
    face = ', '.join(f'[{mm(p[0])},{mm(p[1])},{mm(p[2])}]' for p in (p1, p2, p3))
    out = [
        f'  # {name}',
        '  grp = ents.add_group',
        f'  grp.name = "{name}"',
        '  ge = grp.entities',
        f'  f = ge.add_face({face})',
        f'  f.pushpull({mm(thick)})',
    ]
    if color:
        color = mute_hex(color, mute)
        rr, gg, bb = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        out.append(f'  mat = model.materials["{mat_nm}"] || model.materials.add("{mat_nm}")')
        out.append(f'  mat.color = Sketchup::Color.new({rr}, {gg}, {bb})')
        out.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        out.append('  grp.material = mat')
    out.append('')
    return '\n'.join(out)
def ruby_arc_wall(name, cx, cy, r, wall_t, height, gap_center_deg, gap_deg,
                  color=None, alpha=None, n=48, z0=0, mute=None):
    """Hollow curved wall (annular sector, extruded in +Z) with a gap.

    The gap (an opening of `gap_deg` centerd on `gap_center_deg`) reads as a
    doorway/entry slot in the cylinder. Built as a closed band polygon (outer
    arc forward + inner arc back) at base height `z0` then pushpulled `height`.
    """
    ri = r - wall_t
    a0 = math.radians(gap_center_deg + gap_deg / 2.0)
    a1 = math.radians(gap_center_deg + 360.0 - gap_deg / 2.0)
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for i in range(n, -1, -1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + ri * math.cos(a), cy + ri * math.sin(a)))
    pts_ruby = ', '.join(f'[{mm(round(x, 2))},{mm(round(y, 2))},{mm(z0)}]' for x, y in pts)

    lines = [
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  ge = grp.entities',
        f'  face = ge.add_face([{pts_ruby}])',
        f'  face.reverse! if face.normal.z < 0',
        f'  face.pushpull({mm(height)})',
    ]
    mute, alpha = _mute_ctx(mute, alpha)   # honor a muted()/ghost context like ruby_box
    if color:
        color = mute_hex(color, mute)
        r_, g_, b_ = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || '
                     f'model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({r_}, {g_}, {b_})')
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append(f'  grp.material = mat')
    lines.append('')
    return '\n'.join(lines)
def tilted_slab(name, x, y_near, z_base, w, length, t, tilt_deg, color, alpha=None, mute=None):
    """Flat slab running `length` from its near edge (y_near, z_base) toward -Y, rising by tilt_deg; a negative tilt
    falls away, so the top faces away from the container."""
    th = math.radians(tilt_deg)
    dy, dz = -length * math.cos(th), length * math.sin(th)
    corners = [(x, y_near, z_base), (x + w, y_near, z_base),
               (x + w, y_near + dy, z_base + dz), (x, y_near + dy, z_base + dz)]
    pts = ', '.join(f'[{mm(px)},{mm(py)},{mm(pz)}]' for px, py, pz in corners)
    mute, alpha = _mute_ctx(mute, alpha)   # honor a muted()/ghost context like ruby_box
    color = mute_hex(color, mute)
    r, g, b = hex_to_rgb(color)
    mat_nm = shared_mat_name(name, color, alpha)
    return '\n'.join([
        f'  # {name}',
        '  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  face = grp.entities.add_face({pts})',
        f'  face.pushpull({mm(t)})',
        f'  mat = model.materials["{mat_nm}"] || model.materials.add("{mat_nm}")',
        f'  mat.color = Sketchup::Color.new({r}, {g}, {b})',
        f'  mat.alpha = {alpha if alpha is not None else 1.0}',
        '  grp.material = mat', ''])
def ruby_pipe(name, p1, p2, r, color=None, alpha=None, n=16, mute=None):
    """Straight cylindrical pipe between two arbitrary points p1, p2 (mm)."""
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    lines = [
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  ge = grp.entities',
        f'  vec = Geom::Vector3d.new({mm(x2 - x1)}, {mm(y2 - y1)}, {mm(z2 - z1)})',
        f'  circle = ge.add_circle([{mm(x1)},{mm(y1)},{mm(z1)}], vec, {mm(r)}, {n})',
        f'  pf = ge.add_face(circle)',
        f'  pf.reverse! if pf.normal.dot(vec) < 0',
        f'  pf.pushpull(vec.length)',
    ]
    mute, alpha = _mute_ctx(mute, alpha)   # honor a muted()/ghost context like ruby_box
    if color:
        color = mute_hex(color, mute)
        rr, gg, bb = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        lines.append(f'  mat = model.materials["{mat_nm}"] || '
                     f'model.materials.add("{mat_nm}")')
        lines.append(f'  mat.color = Sketchup::Color.new({rr}, {gg}, {bb})')
        lines.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        lines.append(f'  grp.material = mat')
    lines.append('')
    return '\n'.join(lines)
def ruby_flex_duct(name, p1, p2, r, color=None, alpha=None, ribs=None, mute=None):
    """Corrugated flex duct between p1 and p2 — a run of short pipe segments with
    alternating crest/valley radii so it reads as a ribbed flexible duct."""
    L = math.sqrt(sum((p2[i] - p1[i]) ** 2 for i in range(3)))
    if ribs is None:
        ribs = max(8, int(L / (r * 0.7)))            # rib pitch ≈ 0.7·r
    out = []
    for i in range(ribs):
        t0, t1 = i / ribs, (i + 1) / ribs
        a = tuple(p1[k] + (p2[k] - p1[k]) * t0 for k in range(3))
        b = tuple(p1[k] + (p2[k] - p1[k]) * t1 for k in range(3))
        rr = r if i % 2 == 0 else r * 0.8            # crest / valley
        out.append(ruby_pipe(name, a, b, rr, color=color, alpha=alpha, n=14, mute=mute))
    return '\n'.join(out)
def ruby_coil_cord(name, waypoints, r=5.0, color=None, alpha=None,
                   coil_r=None, pitch=None, pts_per_turn=8, mute=None, color2=None):
    """A 'soft' flexible cord — the visual opposite of the rigid `ruby_pipe_run`:
    a thin conductor that runs as a HELICAL COIL ('curly cord') along each straight
    leg, with short straight stubs at the ends / at each waypoint for termination.
    Color still encodes the circuit; the coiled geometry marks it as a flexible
    connector (the soft-connector analogue of the beaded pull-cord + corrugated
    flex-duct helpers). Tune `coil_r` (curl radius), `pitch` (axial advance per turn),
    and `r` (conductor radius — keep it thinner than the rigid conduit it replaces).
    `color2` stripes the coil: alternate half-turns take color2 (a MIXED Blue/Brown line)."""
    coil_r = coil_r if coil_r is not None else 5.6 * r      # curl radius (~28 @ r=5, tightened 20%)
    pitch = pitch if pitch is not None else 18.0 * r        # axial advance/turn (~90 @ r=5)
    V = [tuple(float(c) for c in p) for p in waypoints]
    out = []
    for i in range(1, len(V)):
        a, b = V[i - 1], V[i]
        axis = _vsub(b, a)
        L = _vlen(axis)
        if L < 1e-3:
            continue
        d = _vscale(axis, 1.0 / L)
        stub = min(max(0.10 * L, 3.0 * r), 0.30 * L)        # straight termination ends
        coil_L = L - 2.0 * stub
        p0 = _vadd(a, _vscale(d, stub))                     # coil start (on axis)
        out.append(ruby_pipe(name, a, p0, r, color=color, alpha=alpha, n=10, mute=mute))
        if coil_L > pitch * 0.5:
            ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
            u = _vunit(_vcross(d, ref))                      # perpendicular frame
            w = _vcross(d, u)
            turns = coil_L / pitch
            npts = max(8, int(round(turns * pts_per_turn)))
            prev = p0
            for k in range(1, npts + 1):
                t = k / npts
                ang = 2.0 * math.pi * turns * t
                axial = _vadd(p0, _vscale(d, coil_L * t))
                pt = _vadd(axial, _vadd(_vscale(u, coil_r * math.cos(ang)),
                                        _vscale(w, coil_r * math.sin(ang))))
                ck = color2 if (color2 and (2 * (k - 1) // pts_per_turn) % 2) else color
                out.append(ruby_pipe(name, prev, pt, r, color=ck, alpha=alpha, n=6, mute=mute))
                prev = pt
            p1 = _vadd(p0, _vscale(d, coil_L))              # coil end (back on axis)
            out.append(ruby_pipe(name, prev, p1, r, color=color, alpha=alpha, n=8, mute=mute))
            out.append(ruby_pipe(name, p1, b, r, color=color, alpha=alpha, n=10, mute=mute))
        else:
            out.append(ruby_pipe(name, p0, b, r, color=color, alpha=alpha, n=10, mute=mute))
    return '\n'.join(out)
def _vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def _vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def _vscale(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def _vdot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def _vcross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _vlen(a): return math.sqrt(_vdot(a, a))
def _vunit(a):
    L = _vlen(a)
    return (a[0]/L, a[1]/L, a[2]/L) if L > 1e-9 else (0.0, 0.0, 0.0)
def ruby_elbow(name, A, O, Rc, normal, d_in, theta, r,
               color=None, alpha=None, n=16, seg=8, mute=None):
    """Swept-torus elbow fitting: a pipe cross-section circle (radius r) at A is
    swept along an arc (centerline radius Rc, center O, plane normal `normal`,
    sweep `theta` rad) — a real 90deg/45deg elbow body, not a butt corner."""
    # Built as an explicit tube MESH: rings of n points placed exactly on the arc from A (k=0) to B (k=seg), every quad
    # filled. (A followme sweep left missing quads + open seams at the ends — the elbow read as detached from its pipes.)
    xa = _vunit(_vsub(A, O))
    yb = _vcross(normal, xa)
    dl = theta / seg
    rings = []
    for k in range(seg + 1):
        u = _vadd(_vscale(xa, math.cos(k * dl)), _vscale(yb, math.sin(k * dl)))      # radial direction at this ring
        c = _vadd(O, _vscale(u, Rc))
        rings += [_vadd(c, _vadd(_vscale(u, r * math.cos(2 * math.pi * j / n)), _vscale(normal, r * math.sin(2 * math.pi * j / n))))
                  for j in range(n)]
    pts = ", ".join(f"[{mm(p[0])},{mm(p[1])},{mm(p[2])}]" for p in rings)
    out = [
        f'  # {name}',
        '  grp = ents.add_group',
        f'  grp.name = "{name}"',
        '  ge = grp.entities',
        '  mesh = Geom::PolygonMesh.new',
        f'  ix = [{pts}].map {{ |q| mesh.add_point(Geom::Point3d.new(*q)) }}',
        f'  {seg}.times {{ |k| {n}.times {{ |j| a = k * {n} + j; b = k * {n} + (j + 1) % {n}; '
        f'mesh.add_polygon(ix[a], ix[b], ix[b + {n}], ix[a + {n}]) }} }}',
        '  ge.add_faces_from_mesh(mesh, 12)',     # AUTO_SOFTEN | SMOOTH_SOFT_EDGES — reads as one smooth bend
    ]
    mute, alpha = _mute_ctx(mute, alpha)   # honor a muted()/ghost context like ruby_box
    if color:
        color = mute_hex(color, mute)
        rr, gg, bb = hex_to_rgb(color)
        mat_nm = shared_mat_name(name, color, alpha)
        out.append(f'  mat = model.materials["{mat_nm}"] || model.materials.add("{mat_nm}")')
        out.append(f'  mat.color = Sketchup::Color.new({rr}, {gg}, {bb})')
        out.append(f'  mat.alpha = {alpha if alpha is not None else 1.0}')
        out.append('  grp.material = mat')
    out.append('')
    return '\n'.join(out)
# 3D label leaders — one rule for every model: each LABEL offset scaled by LEADER_SCALE, capped at LEADER_MAX (mm).
LEADER_SCALE = 0.6
LEADER_MAX = 400


def leader_vec(dx, dy, dz):
    """A label leader vector as Ruby mm args: the (dx, dy, dz) offset scaled by LEADER_SCALE, capped at LEADER_MAX."""
    k = LEADER_SCALE
    ln = math.sqrt(dx * dx + dy * dy + dz * dz) * k
    if ln > LEADER_MAX:
        k *= LEADER_MAX / ln
    return f"{mm(dx * k)},{mm(dy * k)},{mm(dz * k)}"


def ruby_part_label(part, text, dx, dy, dz, layer="Labels"):
    """Ruby for a leader label whose tip is the bounds centre of the first group/instance named exactly `part`
    (searched through the whole model), so the tip tracks the part instead of a hard-coded point."""
    return (
        f'_g = nil\n'
        f'_find = lambda {{ |ents, tr| ents.each {{ |e|\n'
        f'  next unless e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)\n'
        f'  t2 = tr * e.transformation\n'
        f'  if e.name == "{part}" then _g = [e, t2]; break end\n'
        f'  _find.call(e.definition.entities, t2); break if _g }} }}\n'
        f'_find.call(entities, Geom::Transformation.new)\n'
        f'if _g\n'
        f'  _b = Geom::BoundingBox.new; (0..7).each {{ |c| _b.add(_g[0].definition.bounds.corner(c).transform(_g[1])) }}\n'
        f'  tt = entities.add_text("{text}", _b.center, Geom::Vector3d.new({leader_vec(dx, dy, dz)}))\n'
        f'  tt.layer = model.layers["{layer}"] rescue nil\n'
        f'end')

def ruby_component_label(name, text, dx, dy, dz):
    """Ruby for a leader label on the top-level component instance `name`. The bbox top-centre is usually
    empty space, so the tip drops onto the component's own first surface below it (passing through any other
    component above), or failing that onto its nearest visible part box."""
    return (
        f'inst = entities.grep(Sketchup::ComponentInstance).find {{ |i| i.name == "{name}" }}\n'
        f'if inst\n'
        f'  bb = inst.bounds\n'
        f'  cx = bb.center.x; cy = bb.center.y; mz = bb.max.z\n'
        f'  anc = Geom::Point3d.new(cx, cy, mz)\n'
        f'  # The bbox top-centre is usually empty space: cast straight down and land the tip on the\n'
        f'  # first surface of THIS component, passing through any other component above it.\n'
        f'  org = Geom::Point3d.new(cx, cy, mz + 1.mm)\n'
        f'  snapped = false\n'
        f'  8.times do\n'
        f'    hit = model.raytest([org, Geom::Vector3d.new(0, 0, -1)])\n'
        f'    break unless hit\n'
        f'    if hit[1].include?(inst) then anc = hit[0]; snapped = true; break end\n'
        f'    org = hit[0].offset(Geom::Vector3d.new(0, 0, -1.mm))\n'
        f'  end\n'
        f'  # Nothing of it straight below (a hollow stack/frame): land on the nearest visible part box.\n'
        f'  unless snapped\n'
        f'    best = nil\n'
        f'    walk = lambda do |ents, tr|\n'
        f'      ents.each do |e|\n'
        f'        next unless (e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)) && e.visible?\n'
        f'        t2 = tr * e.transformation\n'
        f'        kids = e.definition.entities.select {{ |k| k.is_a?(Sketchup::Group) || k.is_a?(Sketchup::ComponentInstance) }}\n'
        f'        if kids.empty?\n'
        f'          next if e.name.to_s.downcase =~ /ghost|swing/\n'
        f'          b = Geom::BoundingBox.new\n'
        f'          (0..7).each {{ |c| b.add(e.definition.bounds.corner(c).transform(t2)) }}\n'
        f'          q = Geom::Point3d.new([[anc.x, b.min.x].max, b.max.x].min, [[anc.y, b.min.y].max, b.max.y].min, [[anc.z, b.min.z].max, b.max.z].min)\n'
        f'          d = q.distance(anc)\n'
        f'          best = [d, q] if best.nil? || d < best[0]\n'
        f'        else\n'
        f'          walk.call(e.definition.entities, t2)\n'
        f'        end\n'
        f'      end\n'
        f'    end\n'
        f'    walk.call(inst.definition.entities, inst.transformation)\n'
        f'    anc = best[1] if best\n'
        f'  end\n'
        f'  txt = entities.add_text("{text}", anc, Geom::Vector3d.new({leader_vec(dx, dy, dz)}))\n'
        f'  txt.layer = model.layers["Labels"] rescue nil\n'
        f'end')


PIPE_LEAN = math.radians(1)       # a turn this small is the pipe leaning, not an elbow


def ruby_pipe_run(name, waypoints, r, color=None, alpha=None,
                  elbow_r=None, n=16, seg=8, mute=None, min_bend=None):
    """Pipe run through axis-aligned `waypoints`: straight segments joined by a
    swept-torus elbow fitting at every interior vertex (short-radius elbow,
    centerline radius = 1x pipe diameter per skill_plumbing_drawing). Direction
    changes happen only at fittings — no diagonals, no butt corners.
    min_bend: the run is a flexible cable, free to lie at any angle; a bend squeezed by its legs below this centerline
    radius (mm) is an error."""
    R = elbow_r if elbow_r is not None else 2.0 * r
    V = []
    for p in waypoints:                  # drop repeated waypoints (a zero-length leg has no direction)
        q = tuple(float(c) for c in p)
        if not V or _vlen(_vsub(q, V[-1])) > 1e-6:
            V.append(q)
    out = []
    start = V[0]
    for i in range(1, len(V)):
        if i == len(V) - 1:
            if _vlen(_vsub(V[i], start)) > 0.5:
                out.append(ruby_pipe(name, start, V[i], r, color, alpha, n, mute=mute))
            break
        d_in = _vunit(_vsub(V[i], V[i-1]))
        d_out = _vunit(_vsub(V[i+1], V[i]))
        theta = math.acos(max(-1.0, min(1.0, _vdot(d_in, d_out))))
        if theta < 1e-3:                 # collinear — keep running straight
            continue
        if theta < PIPE_LEAN:            # the pipe itself gives this much: no fitting
            out.append(ruby_pipe(name, start, V[i], r, color, alpha, n, mute=mute))
            start = V[i]
            continue
        T = R * math.tan(theta / 2.0)
        # each bend may take the leg left over by the previous bend, and at most half of the next leg (two bends that
        # share a leg split it) — never 49% of a REMAINDER, which shrank the second of two bends below the pipe radius
        T = min(T, _vlen(_vsub(V[i], start)),
                _vlen(_vsub(V[i+1], V[i])) * (1.0 if i + 1 == len(V) - 1 else 0.5))
        Rc = T / math.tan(theta / 2.0)
        if min_bend and Rc < 0.99 * min_bend:
            raise ValueError(f"{name}: {Rc:.1f}mm bend at {V[i]}, under the cable's {min_bend:.0f}mm")
        A = _vadd(V[i], _vscale(d_in, -T))
        B = _vadd(V[i], _vscale(d_out, T))
        n_in = _vunit(_vsub(d_out, _vscale(d_in, _vdot(d_out, d_in))))
        O = _vadd(A, _vscale(n_in, Rc))
        normal = _vunit(_vcross(d_in, d_out))
        if _vlen(_vsub(A, start)) > 0.5:
            out.append(ruby_pipe(name, start, A, r, color, alpha, n, mute=mute))
        out.append(ruby_elbow(name + " elbow", A, O, Rc, normal, d_in, theta,
                              r, color, alpha, n, seg, mute=mute))
        start = B
    return '\n'.join(out)
def ruby_mixed_pipe_run(name, waypoints, r, band=60, pitch=120, **kw):
    """A MIXED-fluid line (Blue OR Brown, downstream of the BV-05 selector): a fresh-blue
    ruby_pipe_run with recycle-brown sleeve bands every `pitch` mm along each straight leg —
    the 3D twin of the 2D blue-with-brown-dash stripe.  Bands stop short of the elbows."""
    out = [ruby_pipe_run(name, waypoints, r, color=C_PIPE_FRESH, **kw)]
    V = [tuple(float(c) for c in p) for p in waypoints]
    keep = 2.5 * r
    for a, b in zip(V, V[1:]):
        L = _vlen(_vsub(b, a))
        if L < 1e-3:
            continue
        d = _vscale(_vsub(b, a), 1.0 / L)
        t = keep
        while t + band <= L - keep:
            out.append(ruby_pipe(name + " stripe", _vadd(a, _vscale(d, t)),
                                 _vadd(a, _vscale(d, t + band)), r + 0.6, color=C_PIPE_RECYCLE, n=16))
            t += pitch
    return '\n'.join(out)


def ruby_flex_run(name, waypoints, r, color=None, alpha=None,
                  elbow_r=None, n=16, seg=8, mute=None):
    """Like ruby_pipe_run but the straight legs are corrugated flex duct
    (ruby_flex_duct); bends use the same swept-torus elbow fitting so the run
    stays orthogonal (per skill_plumbing_drawing) — right-angle connections."""
    R = elbow_r if elbow_r is not None else 2.0 * r
    V = []
    for p in waypoints:                  # drop repeated waypoints (a zero-length leg has no direction)
        q = tuple(float(c) for c in p)
        if not V or _vlen(_vsub(q, V[-1])) > 1e-6:
            V.append(q)
    out = []
    start = V[0]
    for i in range(1, len(V)):
        if i == len(V) - 1:
            if _vlen(_vsub(V[i], start)) > 0.5:
                out.append(ruby_flex_duct(name, start, V[i], r, color, alpha, mute=mute))
            break
        d_in = _vunit(_vsub(V[i], V[i-1]))
        d_out = _vunit(_vsub(V[i+1], V[i]))
        theta = math.acos(max(-1.0, min(1.0, _vdot(d_in, d_out))))
        if theta < 1e-3:
            continue
        T = R * math.tan(theta / 2.0)
        # each bend may take the leg left over by the previous bend, and at most half of the next leg (two bends that
        # share a leg split it) — never 49% of a REMAINDER, which shrank the second of two bends below the pipe radius
        T = min(T, _vlen(_vsub(V[i], start)),
                _vlen(_vsub(V[i+1], V[i])) * (1.0 if i + 1 == len(V) - 1 else 0.5))
        Rc = T / math.tan(theta / 2.0)
        A = _vadd(V[i], _vscale(d_in, -T))
        B = _vadd(V[i], _vscale(d_out, T))
        n_in = _vunit(_vsub(d_out, _vscale(d_in, _vdot(d_out, d_in))))
        O = _vadd(A, _vscale(n_in, Rc))
        normal = _vunit(_vcross(d_in, d_out))
        if _vlen(_vsub(A, start)) > 0.5:
            out.append(ruby_flex_duct(name, start, A, r, color, alpha, mute=mute))
        out.append(ruby_elbow(name + " elbow", A, O, Rc, normal, d_in, theta,
                              r, color, alpha, n, seg, mute=mute))
        start = B
    return '\n'.join(out)
def run_boxes(waypoints, r):
    """Axis-aligned boxes (lo, hi) around each leg of a run of radius r — keep-out zones for ruby_clip_run."""
    V = [tuple(float(c) for c in p) for p in waypoints]
    return [(tuple(min(a[k], b[k]) - r for k in range(3)), tuple(max(a[k], b[k]) + r for k in range(3)))
            for a, b in zip(V, V[1:])]


def clip_spots(waypoints, spacing=None, band=None, thick=12.0, avoid=(), r=None, face=None, foot=40.0):
    """Where ruby_clip_run puts its clips: [((corner, size) of the clip, (corner, size) of its shim block or None)]."""
    from tbs_constants import CABLE_CLIP_SHIM_MIN
    if spacing is None:
        from tbs_constants import CABLE_CLIP_SP
        spacing = CABLE_CLIP_SP
    if band is None:      # sized to what it holds: the strap round a cable of radius r; 30mm for a 1/2in pipe
        from tbs_constants import CABLE_CLIP_STRAP
        band = 2.0 * (r + CABLE_CLIP_STRAP) if r is not None else 30.0
    V = [tuple(float(c) for c in p) for p in waypoints]
    out = []
    carry = spacing * 0.5
    last = len(V) - 2
    for k, (a, b) in enumerate(zip(V, V[1:])):
        d = _vsub(b, a)
        L = _vlen(d)
        if L < 1e-6:
            continue
        u = _vunit(d)
        lo = band if k > 0 else 0.0               # keep a clip one band-width off an interior bend (never ON the elbow)
        hi = L - band if k < last else L
        t = carry
        while t <= L:
            ax = max(abs(u[0]), abs(u[1]), abs(u[2]))
            size = tuple(thick if abs(q) == ax else band for q in u)
            half = tuple(q / 2 for q in size)

            def _clear(tt):          # the clip at tt overlaps no keep-out box (by more than 0.5mm)
                cc = _vadd(a, _vscale(u, tt))
                return all(any(cc[k] + half[k] <= lo_[k] + 0.5 or cc[k] - half[k] >= hi_[k] - 0.5 for k in range(3))
                           for lo_, hi_ in avoid)
            t0 = min(max(t, lo), hi) if lo <= hi else L / 2
            if avoid and not _clear(t0):     # slide along the run (nearest first) until clear of every keep-out
                for step in range(1, int(spacing / 10)):
                    cand = [tt for tt in (t0 - step * 10, t0 + step * 10) if (lo if lo <= hi else 0) <= tt <= (hi if lo <= hi else L)]
                    ok = [tt for tt in cand if _clear(tt)]
                    if ok:
                        t0 = ok[0]
                        break
            c = _vadd(a, _vscale(u, t0))
            block, fb = None, face(c) if face else None
            if fb:
                fa, plane = fb
                back = c[fa] - half[fa] if plane < c[fa] else c[fa] + half[fa]
                if abs(back - plane) > CABLE_CLIP_SHIM_MIN:
                    ext = [size[k] if size[k] == thick else max(foot, size[k]) for k in range(3)]
                    lo_ = [c[k] - ext[k] / 2 for k in range(3)]
                    lo_[fa], ext[fa] = min(back, plane), abs(back - plane)
                    block = tuple(lo_), tuple(ext)
            out.append(((tuple(q - h for q, h in zip(c, half)), size), block))
            t += spacing
        carry = t - L                                  # keep the cadence continuous across vertices
    return out


def ruby_clip_run(name, waypoints, color="#55575e", mute=None, **kw):
    """Saddle / P-clip pipe supports every ~`spacing` mm along a run's polyline, each thin along
    the LOCAL pipe axis and wider across (⊥ the run), bridging the run to its backing. Mirrors the
    plumbing-panel pipe-support-clips. Call it with the SAME point-list the run is drawn from, so
    the clips can never drift off the pipe. (The interference check treats 'clip' solids as intended
    pipe contact, not a clash.)  `face(center)` -> (axis 0/1/2, plane) names the backing behind a clip; a clip
    standing more than CABLE_CLIP_SHIM_MIN off it gets a ply-offcut shim block filling the gap: the clip's own width
    along the cable, `foot` across it (under the tab's screw)."""
    out = []
    for (at, size), block in clip_spots(waypoints, **kw):
        out.append(ruby_box(f"{name} P-clip", *at, *size, color=color, mute=mute))
        if block:
            out.append(ruby_box(f"{name} P-clip shim block (ply offcut)", *block[0], *block[1], color=C_PLY, mute=mute))
    return '\n'.join(out)
def ruby_tee(name, node, run_dir, branch_dir, r, color=None, alpha=None, n=16, mute=None):
    """Tee fitting body at a branch point: a fat run-through stub (along
    run_dir) plus a fat branch stub (along branch_dir), OD slightly larger than
    the pipe — a real tee, not a butt junction. The three pipe runs plug into
    its ports."""
    rt = r * 1.35
    L = r * 1.9
    ru = _vunit(run_dir)
    bu = _vunit(branch_dir)
    a = _vadd(node, _vscale(ru, -L))
    b = _vadd(node, _vscale(ru, L))
    c = _vadd(node, _vscale(bu, L))
    return '\n'.join([ruby_pipe(name, a, b, rt, color, alpha, n, mute=mute),
                      ruby_pipe(name, node, c, rt, color, alpha, n, mute=mute)])


# ── 3D model color palette (shared by every model) ──────────────────────────
# Colors shared with the 2D diagrams are single-sourced from tbs_constants
# (the path to src/generators is added above); the rest are model-material-only.
from tbs_constants import (WALL_STUD_D, WALL_STUD_L, WALL_STUD_WASHER_OD, WALL_STUD_NUT_AF, WALL_STUD_NUT_H, FILTER_WASHER_T,   # noqa: E402
                           C_STEEL, C_FILM, C_ALUM, C_PLASTIC, C_PUMP,
                           C_BATT, C_GASKT, C_EVAP, C_FAN,
                           C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE, C_PIPE_FITTING,
                           FASTENERS, fastener_t)
C_PINHOLE = "#CC6600"   # pinhole aperture + optical cone
C_RAIL = "#606068"      # HGR20 linear rail
C_CARR = "#C04010"      # HGH20CA carriage block
C_PLY = "#9C7B4D"       # exterior ply (plumbing panel + hinge-panel Fan B mount band)
C_ACC = "#5A9ACC"       # ACC-01 accumulator
C_FILTER = "#3A6EA5"    # Big Blue filter housings
C_DEMOUNT = "#E0902A"   # demountable left-rail segment (swings clear for drum)
C_WALKWAY = "#808080"   # walkway grating (lowered deck, in place for operation)
C_REMOVABLE = "#C06000" # left walkway — removable lift-out for transport
C_PALLET = "#3A3A3A"    # IBC pallet base
C_IBC_BLUE = "#2E6DB4"  # Blue circuit IBC contents
C_IBC_BROWN = "#6B4A2E" # Brown (developer) IBC contents
C_IBC_WASTE = "#777777" # Waste IBC contents
C_DRUM = "#E8E0D0"      # light-trap drum shell (cream)
C_VANE = "#778088"      # drum turnstile vanes
C_SHELF = "#C8B06A"     # chemistry prep shelf (warm gold)
C_TRUNK = "#9AA0A0"     # PVC cable trunking + conduit
C_LED_W = "#FFFFE0"     # white LED panel (Cct F)
C_SAFE = "#CC2222"      # red safelight strip (Cct D)
C_SWITCH = "#D8D8F0"    # pull-cord switch
C_CORD = "#3A3A3A"      # pull cord
C_DUCT = "#8090A0"      # vent ducting
C_BLUE = C_PIPE_FRESH   # Blue circuit supply pipe (fluid palette — tbs_constants)
C_VALVE = "#B8B840"     # valves / taps (brass)
C_FLEX = "#FFD500"      # flexible braided/corrugated connectors — BRIGHT yellow so a jumper stands out from the same-color pipe it splices (vs the olive C_VALVE)
C_SHELL = "#EFEDE4"     # container shell — off-white (shows systems clearly)
C_TRAY = "#9FB8C8"      # processing tray — 304 SS basin
C_BATH = "#2E6FA0"      # processing chemistry (translucent bath)


# ── Model metadata helpers (Sketchfab stamp, uid lookup, license credit) ──────
LICENSE_TEXT = "© 2026 Alvin Richards\nLicensed under GNU AGPLv3\nthebigshoebox.org"
def license_note(out=400):
    """Ruby: a leaderless © + license credit anchored at the model's front-bottom-left
    (offset `out` mm outboard of the near wall, toward the viewer), left on the DEFAULT
    layer so it shows in every scene. Emit AFTER all geometry (it reads model.bounds);
    the idempotent rebuild erases prior Text, so it re-adds cleanly each run.
    Shared via the `ov` module so every model gets the same credit."""
    return '\n'.join([
        '# ── In-model © + license credit (default layer → shown in every scene) ──',
        'lbb = model.bounds',
        f'lanc = Geom::Point3d.new(lbb.min.x, lbb.min.y - {mm(out)}, lbb.min.z)',
        f'entities.add_text("{LICENSE_TEXT}", lanc)',
    ])
def sketchfab_meta_ruby(title, description, model_id, tags="tbs sketchup", force_name=False):
    """Ruby that stamps the Sketchfab upload metadata onto the active model so a
    `--send` regen carries its identity — the `sketchfab` attribute dict (title,
    description, tags, and the stable `model_id`) plus model.name/description.

    Setting `model_id` is what makes the manual Sketchfab re-upload REUSE the same
    model (stable UID → the embedded iframe never has to change); without it a fresh
    doc uploads as a brand-new model and the name/description come up empty.

    `force_name=True` sets model.name/description UNCONDITIONALLY (the generator is the
    source of truth for the model's identity). Use it for models whose on-disk .skp keeps
    coming back with a blank/filename name so fill-if-blank never re-stamps it (water.skp).

    In the sketchfab dict: `model_id` is stamped only when we hold a REAL uid and the slot is
    blank or an all-zeros placeholder (never clobbering a real / UI-set id); `model_title` /
    `model_description` re-sync to the generator's current identity unless the value has been
    edited in the Sketchfab UI (tracked via the `_gen_*` shadow attributes). Every line this
    emits is stripped by `manifest.py`'s identity filter, so it never churns a `source_hash`.
    """
    import json
    t, d, mid, tg = (json.dumps(x) for x in (title, description, model_id, tags))
    name_guard = "" if force_name else " if model.name.to_s.strip.empty?"
    desc_guard = "" if force_name else " if model.description.to_s.strip.empty?"
    # model_id: only ever stamp a REAL uid, and only into a slot that is blank or an all-zeros
    # PLACEHOLDER. So a brand-new model (dependencies.yml uid still 0000…) uploads as a NEW model
    # instead of trying to UPDATE a nonexistent 0000… id, and a leftover all-zeros placeholder gets
    # replaced once a real uid exists — while a real / Sketchfab-UI-set model_id is never clobbered.
    id_line = ""
    if str(model_id).strip().strip("0"):   # non-empty and not all-zeros ⇒ a real uid
        id_line = (f'model.set_attribute("sketchfab", "model_id", {mid}) '
                   f'if model.get_attribute("sketchfab", "model_id").to_s.strip =~ /\\A0*\\z/\n')
    # sketchfab dict title/description: (re)stamp when blank OR still equal to what the generator last
    # stamped (`_gen_*`). This repairs a REPURPOSED doc's stale title/description (the generator's
    # identity changed — e.g. the old tilt-swing doc rebuilt as pinhole-disc-holder) WITHOUT clobbering
    # a genuine Sketchfab-UI edit, which makes the field diverge from the remembered `_gen_*` value.
    return ("# ── Sketchfab metadata — name/desc forced when asked; dict title/desc re-synced unless UI-edited; real model_id only ──\n"
            f"model.name = {t}{name_guard}\n"
            f"model.description = {d}{desc_guard}\n"
            f'model.set_attribute("sketchfab", "model_title", {t}) if model.get_attribute("sketchfab", "model_title").to_s.strip.empty? || model.get_attribute("sketchfab", "model_title") == model.get_attribute("sketchfab", "_gen_title")\n'
            f'model.set_attribute("sketchfab", "model_description", {d}) if model.get_attribute("sketchfab", "model_description").to_s.strip.empty? || model.get_attribute("sketchfab", "model_description") == model.get_attribute("sketchfab", "_gen_description")\n'
            f'model.set_attribute("sketchfab", "_gen_title", {t})\n'
            f'model.set_attribute("sketchfab", "_gen_description", {d})\n'
            + id_line +
            f'model.set_attribute("sketchfab", "model_tags", {tg}) if model.get_attribute("sketchfab", "model_tags").to_s.strip.empty?\n')
def model_uid(name):
    """The stable Sketchfab UID for logical model `name`, read from dependencies.yml —
    the single home for every model's uid. Generators pass `model_uid("<name>")` to
    sketchfab_meta_ruby instead of hardcoding the UID (which used to drift between the
    generator and models/sketchfab.json). Names match the `models:` keys in dependencies.yml."""
    import deps
    uid = deps.ENTRIES.get(name, {}).get("uid", "")
    if not uid:
        raise SystemExit(f"model_uid: no uid for model '{name}' in dependencies.yml")
    return uid


def ruby_d_ring_3028t31(name, to_world, color=C_STEEL):
    """McMaster 3028T31 weld-on D-ring: its rod as pipe segments along the bought ring's centerline. to_world(u, v)
    maps the ring's local frame (u along the straight leg, v away from it toward the D) to world (x, y, z). The clip
    is drawn by the caller (it sits on whatever face the ring is welded to)."""
    from tbs_drawing import d_ring_path
    from tbs_constants import LT_STAY_RING_ROD
    pts = [to_world(u, v) for u, v in d_ring_path(0.0, n_arc=12)]
    out = [ruby_pipe(f"{name} rod", a, b, LT_STAY_RING_ROD / 2, color=color, n=10) for a, b in zip(pts, pts[1:])]
    out.append(ruby_pipe(f"{name} straight leg", pts[-1], pts[0], LT_STAY_RING_ROD / 2, color=color, n=10))
    return "\n".join(out)


def wall_stud_m6(tag, x, z, face_yd):
    """An M6 CD weld stud on the wall's inner flat (Yd 0) with the washer and nyloc nut that hold a board whose room face is at `face_yd`."""
    nut_yd = face_yd + FILTER_WASHER_T
    return [ruby_cylinder(f"{tag} wall stud M6", x, 0, z, WALL_STUD_D / 2, WALL_STUD_L, color=C_STEEL, axis="y", n=12),
            ruby_cylinder(f"{tag} wall stud washer", x, face_yd, z, WALL_STUD_WASHER_OD / 2, FILTER_WASHER_T, color=C_STEEL, axis="y", n=20),
            ruby_cylinder(f"{tag} wall stud nut M6", x, nut_yd, z, WALL_STUD_NUT_AF / math.sqrt(3), WALL_STUD_NUT_H, color=C_STEEL, axis="y", n=6)]
