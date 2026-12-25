#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hanger.py — the IBC wall hanger (BC-W / W5 / WH) written natively in build123d (PoC): hollow stock, drilled plates,
a fillet weld as its own solid, threaded catalog bolts placed by joints, then fit, weight and a 2D section read off
the same solids.  Every size comes from tbs_constants / ibc_frame_cutlist.

    python hanger.py --out DIR
"""
import argparse
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(_HERE, "..", "models"), os.path.join(_HERE, "..", "generators")]

from build123d import (Align, Axis, Box, Color, Compound, Cylinder, Location, Plane, Polyline, Pos, Rectangle,   # noqa: E402
                       RegularPolygon, RigidJoint, extrude, export_gltf, export_step, make_face)
from bd_warehouse.thread import IsoThread                                                                       # noqa: E402
import tbs_constants as C                                                                                      # noqa: E402
import ibc_frame_cutlist as cut                                                                               # noqa: E402

BOLT, NUT = C.FASTENERS["91280A734"], C.FASTENERS["90591A181"]
FLAT, SPLIT, SCREW = C.FASTENERS["91166A290"], C.FASTENERS["91202A246"], C.FASTENERS["90822A580"]
T_FLAT, T_SPLIT = C.fastener_t("91166A290"), C.fastener_t("91202A246")
HOLE = cut.HOLE_CLR                                   # the project's M12 clearance hole
SKIN, CORR = C.CONTAINER_WALL_SHEET_T, C.CONTAINER_CORRUGATION_DEPTH
HT, ET = C.IBC_WH_HANGER_T, C.IBC_WH_BACKING_T
LT, D, H, T = C.IBC_BC_CLEAT_T, C.IBC_FRONT_BAR_D, C.IBC_FRONT_BAR_W, C.IBC_FRONT_BAR_T
Z_LO, Z_HI = -cut.WH_BOLT_BELOW, H + cut.WH_BOLT_ABOVE
P0, P1 = Z_LO - cut.WH_EDGE, Z_HI + cut.WH_EDGE       # both plates' bottom / top
PLATE_W = 60                                          # inside plate width (hanger blueprint, 60 × 205.8)
CX = D - PLATE_W / 2                                  # bolt line; x = 0 is the bar's front face, y = 0 the wall's inside face
STUB = 160                                            # length of bar shown
STEEL = 7.85e-6                                       # kg/mm³
MIN3 = (Align.MIN,) * 3
Y_DIR = Plane.XZ.offset(0)


def y_cyl(r, y0, y1, x, z):
    return Location(Plane((x, y0, z), z_dir=(0, 1, 0))) * Cylinder(r, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def plate(label, w, y0, t, extra=0.0):
    p = Pos(CX - w / 2, y0, P0 - extra) * Box(w, t, P1 - P0 + 2 * extra, align=MIN3)
    for i, z in enumerate((Z_LO, Z_HI)):
        p -= y_cyl(HOLE / 2, y0 - 1, y0 + t + 1, CX, z)
    p.label = label
    return p


def bolt():
    """M12 × 75 at catalog size, thread modeled; origin under the head, shank toward +Z."""
    thr = IsoThread(major_diameter=BOLT["d"], pitch=1.75, length=BOLT["thread_min"], external=True, end_finishes=("fade", "chamfer"))
    core = Cylinder(BOLT["d"] / 2, BOLT["L"] - BOLT["thread_min"], align=(Align.CENTER, Align.CENTER, Align.MIN))
    core += Pos(0, 0, BOLT["L"] - BOLT["thread_min"]) * Cylinder(thr.min_radius, BOLT["thread_min"], align=(Align.CENTER, Align.CENTER, Align.MIN))
    head = Pos(0, 0, -BOLT["head_h"]) * extrude(RegularPolygon(BOLT["head_af"] / 2, 6, major_radius=False), BOLT["head_h"])
    body = core + head
    b = Compound(label="M12×75 hex bolt 91280A734", children=[body.solid(), *(Pos(0, 0, BOLT["L"] - BOLT["thread_min"]) * thr).solids()])
    b.color = Color(0.32, 0.32, 0.36)
    RigidJoint("under_head", b, Location())
    return b


def ring(label, od, idia, t):
    r = Cylinder(od / 2, t, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(idia / 2, 3 * t)
    r.label, r.color = label, Color(0.75, 0.76, 0.8)
    RigidJoint("seat", r, Location())
    RigidJoint("top", r, Location((0, 0, t)))
    return r


def nut():
    n = extrude(RegularPolygon(NUT["af"] / 2, 6, major_radius=False), NUT["h"]) - Cylinder(NUT["d"] / 2, 60)
    n.label, n.color = "M12 hex nut 90591A181", Color(0.75, 0.76, 0.8)
    RigidJoint("seat", n, Location())
    return n


def build():
    parts = []
    wall = plate("Container wall skin (inner flat)", 130, -SKIN, SKIN, extra=30)
    backing = plate("Backing plate 5/16 × 2-1/2in A36", C.IBC_WH_BACKING_W, -CORR - ET, ET)
    inside = plate("Inside plate 3/16in A36", PLATE_W, 0, HT)
    bar = Pos(0, HT, 0) * Box(D, STUB, H, align=MIN3) - Pos(T, HT - 1, T) * Box(D - 2 * T, STUB + 2, H - 2 * T, align=MIN3)
    L = make_face(Polyline((-LT, -LT), (D, -LT), (D, 0), (0, 0), (0, H), (-LT, H), close=True))
    cleat = extrude(Plane((0, HT, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * L, -C.IBC_WH_CLEAT_LEN)
    ymid = HT + C.IBC_WH_CLEAT_LEN / 2
    screws = []
    for dy in (-C.IBC_BC_SCREW_PITCH / 2, C.IBC_BC_SCREW_PITCH / 2):
        at = Location(Plane((-LT, ymid + dy, H / 2), z_dir=(1, 0, 0)))
        drill = at * Pos(0, 0, -1) * Cylinder(SCREW["d"] / 2, LT + T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        cleat, bar = cleat - drill, bar - drill
        s = at * (Cylinder(SCREW["d"] / 2, SCREW["L"], align=(Align.CENTER, Align.CENTER, Align.MIN))
                  + Pos(0, 0, -SCREW["head_h"]) * extrude(RegularPolygon(SCREW["head_af"] / 2, 6, major_radius=False), SCREW["head_h"]))
        s.label, s.color = "#12-14 × 3/4in self-driller 90822A580", Color(0.32, 0.32, 0.36)
        screws.append(s)
    # W5: 45° fillet along the L's two outside faces where it lands on the inside plate
    leg = C.IBC_WELD_LEG["W5"]
    tri = lambda: make_face(Polyline((0, 0), (leg, 0), (0, leg), close=True))
    under = extrude(Plane((-LT, HT, -LT), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * (Plane.XY * tri()).mirror(Plane.XZ), LT + D)
    side = extrude(Plane((-LT, HT, -LT), x_dir=(0, 1, 0), z_dir=(0, 0, 1)) * tri(), LT + H)
    weld = Compound(label=f"Weld W5, {leg}mm fillet", children=[under.solid(), side.solid()])
    weld.color = Color(0.85, 0.45, 0.1)
    for p, lb, c in ((bar, "Front bar 2 × 1 × 0.120in RHS", (0.62, 0.66, 0.72)), (cleat, "L-cleat 5/16in A36", (0.55, 0.62, 0.7))):
        p.label, p.color = lb, Color(*c)
    wall.color, backing.color, inside.color = Color(0.8, 0.78, 0.7), Color(0.62, 0.66, 0.72), Color(0.62, 0.66, 0.72)
    parts += [wall, backing, inside, cleat, weld, bar] + screws

    n_head = 1 + C.WALL_BOLT_HEAD_SHIMS
    for i, z in enumerate((Z_LO, Z_HI)):
        out_face = Location(Plane((CX, -CORR - ET, z), z_dir=(0, 1, 0)))
        RigidJoint(f"head_{i}", backing, out_face * Location((0, 0, -n_head * T_FLAT)))
        RigidJoint(f"nut_{i}", inside, Location(Plane((CX, HT, z), z_dir=(0, 1, 0))))
        b = bolt()
        backing.joints[f"head_{i}"].connect_to(b.joints["under_head"])
        stack = [ring("M12 flat washer 91166A290", FLAT["od"], FLAT["id"], T_FLAT) for _ in range(n_head)]
        prev = backing.joints[f"head_{i}"]
        for w in stack:
            prev.connect_to(w.joints["seat"])
            prev = w.joints["top"]
        prev = inside.joints[f"nut_{i}"]
        inner = [ring("M12 flat washer 91166A290", FLAT["od"], FLAT["id"], T_FLAT),
                 ring("M12 split washer 91202A246", SPLIT["od"], SPLIT["id"], T_SPLIT), nut()]
        for w in inner:
            prev.connect_to(w.joints["seat"])
            prev = w.joints.get("top")
        sleeve = y_cyl(C.WALL_SLEEVE_OD / 2, -CORR, -SKIN, CX, z) - y_cyl(C.WALL_SLEEVE_ID / 2, -CORR - 1, 0, CX, z)
        sleeve.label, sleeve.color = "Crush sleeve 1in OD DOM", Color(0.7, 0.72, 0.62)
        parts += [b, *stack, *inner, sleeve]
    return parts


def fit(parts):
    """Exact pairwise fit: every overlap with its volume."""
    rows = []
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            ba, bb = a.bounding_box(), b.bounding_box()
            if any(min(x, y) - max(p, q) < 0.01 for x, y, p, q in zip(tuple(ba.max), tuple(bb.max), tuple(ba.min), tuple(bb.min))):
                continue
            v = sum(s.intersect(t).volume if not isinstance(s.intersect(t), (list, type(None))) else
                    sum(k.volume for k in (s.intersect(t) or [])) for s in a.solids() for t in b.solids())
            if v > 0.5:
                rows.append((v, a.label, b.label))
    return sorted(rows, reverse=True)


def section_sheet(parts, path):
    """The Yd–Z section on the bolt line, cut from the solids and dimensioned with the project's own helpers."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    import tbs_drawing as td
    fig, ax = plt.subplots(figsize=(13, 10))
    pl = Plane((CX, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    big = Plane((CX, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Rectangle(900, 900)

    def outline(w):
        pts = []
        for e in w.order_edges():
            n = 2 if e.geom_type.name == "LINE" else 24
            pts += [(e @ t) for t in np.linspace(0, 1, n)]
        return [(q.Y, q.Z) for q in pts]

    beyond = Compound(children=[p.moved(Location()) for p in parts if "bar" in p.label or "cleat" in p.label or "Weld" in p.label])
    view = beyond.project_to_viewport((-5000, HT, 0), (0, 0, 1), (0, HT, 0))
    shown = [e for e in view[0]]
    for e in shown:                                       # viewer stands at −X: view-right is −Yd
        q = [e @ t for t in np.linspace(0, 1, 2 if e.geom_type.name == "LINE" else 20)]
        ax.plot([HT - v.X for v in q], [v.Y for v in q], color="#5A6470", lw=0.9, ls=(0, (4, 2)), zorder=3)
    hatch = {"plate": "///", "cleat": "///", "wall": "xxx", "sleeve": "\\\\\\"}
    areas = 0
    for p in parts:
        cutf = [f for s in p.solids() for f in (s.intersect(big.face()) or []) if hasattr(f, "outer_wire")]
        for f in cutf:
            verts, codes = [], []
            for w in [f.outer_wire(), *f.inner_wires()]:
                q = outline(w)
                verts += q + [q[0]]
                codes += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
            c = tuple(p.color)[:3] if p.color else (0.7, 0.7, 0.7)
            h = next((v for k, v in hatch.items() if k in p.label.lower()), None)
            ax.add_patch(PathPatch(Path(verts, codes), fc=c, ec=td.C_OUT if hasattr(td, "C_OUT") else "#1A1A1A", lw=0.9, hatch=h, zorder=6))
            areas += 1
    td.draw_dim_v(ax, -95, Z_LO, Z_HI, f"{Z_HI - Z_LO:.1f}mm", perpendicular=False)
    td.draw_dim_v(ax, -118, P0, P1, f"{P1 - P0:.1f}mm")
    td.draw_dim_h(ax, -CORR - ET, HT, P1 + 22, f"GRIP {CORR + ET + HT:.1f}mm")
    td.draw_dim_h(ax, HT, HT + C.IBC_WH_CLEAT_LEN, -LT - 24, f"{C.IBC_WH_CLEAT_LEN}mm")
    td.draw_dim_v(ax, HT + STUB + 14, 0, H, f"{H:.1f}mm", right=True)
    tail = -CORR - ET - (1 + C.WALL_BOLT_HEAD_SHIMS) * T_FLAT + BOLT["L"]
    for (x, z), (tx, tz), s in (((-CORR - ET / 2, P1 - 8), (-120, P1 + 45), "Backing plate 5/16 × 2-1/2in"),
                                ((-CORR / 2, Z_HI + 11), (-40, P1 + 45), "Crush sleeve, 1in OD DOM"),
                                ((HT / 2, P1 - 4), (45, P1 + 45), "Inside plate 3/16in"),
                                ((tail - 2, Z_HI), (75, Z_HI + 12), f"M12×{BOLT['L']} 91280A734, tail {tail - HT - T_FLAT - T_SPLIT - NUT['h']:.1f}mm past the nut"),
                                ((HT + 2, -LT - 2), (75, -LT - 45), f"W5 fillet {C.IBC_WELD_LEG['W5']}mm"),
                                ((HT + 32, 8), (75, -LT - 65), "L-cleat front plate 5/16in (the bolt line cuts it)"),
                                ((HT + 120, H - 10), (100, H + 28), "Front bar 2 × 1 × 0.120in RHS (beyond)")):
        td.leader(ax, x, z, tx, tz, s, fs=8)
    ax.text(-80, P0 - 34, "OUTSIDE", ha="center", fontsize=9)
    ax.text(60, P0 - 34, "INSIDE", ha="center", fontsize=9)
    ax.set_title("IBC wall hanger: section on the bolt line, cut from the build123d solids (mm)", fontsize=11)
    ax.set_aspect("equal")
    ax.set_xlim(-150, 215)
    ax.set_ylim(P0 - 45, P1 + 60)
    ax.axis("off")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    print(f"section: {areas} cut faces, {len(shown)} projected edges beyond")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    parts = build()
    asm = Compound(label="IBC wall hanger", children=parts)
    print(f"{len(parts)} parts, all valid: {all(s.is_valid for p in parts for s in p.solids())}")
    for v, x, y in fit(parts):
        print(f"  overlap {v:9.1f} mm³  {x}  |  {y}")
    kg = {}
    for p in parts:
        kg[p.label] = kg.get(p.label, 0) + sum(s.volume for s in p.solids()) * STEEL
    for k, v in kg.items():
        print(f"  {v * 1000:8.1f} g  {k}")
    export_step(asm, os.path.join(a.out, "hanger.step"))
    export_gltf(asm, os.path.join(a.out, "hanger.glb"), binary=True, linear_deflection=0.05, angular_deflection=0.2)
    section_sheet(parts, os.path.join(a.out, "hanger-section.png"))


if __name__ == "__main__":
    main()
