# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_base.py — what the walkway, routing-section, support-board and cut-plan sheets share: the sheet classes, the grating's mesh,
one part set out on a page, and the neighbors a section cuts through."""
import math

from matplotlib.patches import PathPatch

import walkway_def as D
import kernel as K
import sheet as S
import spray_def as BAR_DEF
import spray_tray_def as TR
import tbs_constants as t
from part import Part, build as drilled, move                              # noqa: F401  (the sheets take these from here)
from tbs_drawing import fmt_tube

WW = {r[0]: r[2] for r in D.weld_rows()}                                   # weld mark → size
S.HATCH.setdefault("GRP", None)                                            # the mesh is drawn bar by bar, not hatched
S.LOOK.setdefault("top-turned", (1, -1, 0, 1, 2, -1))                    # from above, turned on the page: X up, Yd right to left
S.LOOK.setdefault("top-side", (1, 1, 0, -1, 2, -1))                     # from above, turned the other way: Yd right, X down
BAR, MESH = t.GRP_BAR_W, t.GRP_MESH_P
RED, GREEN, ORANGE, SUPPORT = "#B00020", "#208020", "#C06000", "#D08020"
EDGE = dict(relpos=(0, 0.5), bbox=dict(fc="none", ec="none", pad=1))
WATER, TRAY = "#BFD8EA", "#A9BCAA"
ARM_TUBE = fmt_tube(t.WALKWAY_BRACKET_ARM_W, t.WALKWAY_BRACKET_ARM_H, t.WALKWAY_BRACKET_ARM_T, mm=False)
ARM_WIDE = fmt_tube(t.WALKWAY_BRACKET_ARM_W_WIDE, t.WALKWAY_BRACKET_ARM_H, t.WALKWAY_BRACKET_ARM_T, mm=False)
LEG_WIDE = fmt_tube(t.LEFT_WK_CANT_ARM_W_WIDE, t.WALKWAY_BRACKET_ARM_H, t.WALKWAY_BRACKET_ARM_T, mm=False)


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 11, "PERIMETER WALKWAY", "TBS-001 · Walkway"
    NEST_KEEP = {(10, "1387mm", "1162mm"): "two chains, the joints' and the riser holes', each on a line of its own"}


class Section(S.Sheet):
    SHEETS, TITLE, DOC = 6, "UNDER-WALKWAY ROUTING", "TBS-001 · Walkway routing sections"


def about(s, x, y, w, h, scale, cx, cz, title=None, look="far", **k):
    """A view of w × h paper mm centered on (cx, cz)."""
    flip = -1 if look in ("near", "right") else 1
    zflip = -1 if look in ("plan", "bottom") else 1
    return s.view(x, y, w, h, scale, cx - flip * w / 2 / scale, cz - zflip * h / 2 / scale, title, look=look, **k)


FLOOR, WELD_C = "#DDE3D6", "#CC4400"


def floor_line(v, a, b, z=0, deep=12, name=None):
    """The container floor under a section."""
    v.rect(a, z - deep, b - a, deep, fc=FLOOR, lw=1, hatch="///", zorder=3)


def typical(P, J, key, x, near=True, reach=t.WALKWAY_W):
    """A strip of deck over the bracket `key`, held by its clip: what every bracket section stands under."""
    s, y0 = (1, 0) if near else (-1, t.C_WID)
    a, b = y0 + s * D.GAP, y0 + s * (D.GAP + reach)
    P.append(Part("deck", "Deck", K.box(x - 60, min(a, b), D.GZ, 120, abs(b - a), D.GT), "GRP", "", D.GRP))
    J.append(D.clip_joint(x, b - s * D.CLIP_IN, f"{key}-arm"))


def bracket_section(v, x, reach, y1):
    """A wall bracket cut on its center line, with the deck, the shoes on it, the tray and the wash water; the lower bolts are turned into
    the cut. `reach`: deck depth; `y1`: where the view ends."""
    floor_line(v, -88, y1)
    v.see(["b-sleeve"], fasteners=False, faint=True)
    pan, step, near = (lambda yd: TR.floor(x, yd)), t.PROC_TRAY_YD_NEAR + t.tray_gutter_w(x), t.PROC_TRAY_YD_NEAR
    level = pan(step) + 15
    v.poly([(near, level), (y1, level), (y1, pan(y1)), (step, pan(step)), (step, TR.gutter(x, step)), (near, TR.gutter(x, near))], fc=WATER, ec="none", alpha=0.55, zorder=2.5)
    v.cut(x, skip=["deck", "shim-slope"], pull=60)
    strip = min(t.PROC_TRAY_SHIM_XS, key=lambda q: abs(q - x))
    v.cut(strip + t.PROC_TRAY_SHIM_W / 2, only=["shim-slope"], fasteners=False, zorder=3.5)
    grate_cut(v, D.GAP, D.GAP + reach)
    b = t.WALKWAY_DECK_BEVEL
    v.poly([(D.GAP, D.GZ), (D.GAP + b, D.GZ), (D.GAP, D.GZ + b)], fc="white", lw=0.7, zorder=5.4)
    for a in range(2):
        v.rect(D.GAP + (reach - 220) / 2 + a * 120, t.WALKWAY_H, 100, 15, fc="#FFD700", ec="#B89600", alpha=0.35, ls="--", zorder=3)
    return pan


def subset(*tests, P, J):
    """→ (parts, joints) whose keys start with any of `tests`; a joint comes with the first part it holds."""
    P = [p for p in P if p.key.startswith(tests)]
    keys = {p.key for p in P}
    return P, [j for j in J if (set(j.through) | {j.into}) & keys]


def bracket(wide=False, near=True, trans=False, x=0.0, wall=True, high=330):
    """One wall bracket on its own at X = x, bolted through a piece of wall."""
    P, J = [], []
    add = lambda *a, **k: P.append(Part(*a, **k))
    if wall:
        add("wall", "Container side wall", D.corrugated(x, near, high, x - 260, x + 260), "steel", "", "#C9C9C9", make="context")
    D.bracket(add, J, "b", x, near, wide, trans, wall="wall" if wall else None)
    return P, J


def grate(v, key, alpha=0.55, lw=0.45, pairs=False, color=None, zorder=11, ec="#1A1A1A", solid=None, origin=None, edge=1.1):
    """A deck piece seen from above: its outline cut from the solid, and the mesh bars inside it, see-through as the real grating is.
    `pairs` draws both edges of each bar, for a view large enough to show them."""
    p = None if solid is not None else v.s.by[key]
    body = solid if solid is not None else p.solid
    h, n = v.look[0], v.look[4]
    lo, hi = K.bounds(body)
    path = S.path_of([q for loops in K.slice(body, n, (lo[n] + hi[n]) / 2, h, v.look[2]) for q in loops])
    a, b, c, d = lo[h], hi[h], lo[v.look[2]], hi[v.look[2]]
    v.s.gratings.append((path, v.ax))
    clip = v.add(PathPatch(path, fc=color or (p.color if p else D.GRP), ec="none", alpha=alpha, zorder=zorder))
    x0, y0 = origin or (a, c)
    offs = (-BAR / 2, BAR / 2) if pairs else (0,)
    for base, lo_, hi_, vert in ((x0, a, b, True), (y0, c, d, False)):
        k = math.floor((lo_ - base) / MESH) - 1
        while base + BAR / 2 + k * MESH < hi_ + MESH:
            for o in offs:
                q = base + BAR / 2 + k * MESH + o
                if not lo_ < q < hi_:
                    continue
                ln = v.line(*(([q, q], [c, d]) if vert else ([a, b], [q, q])), lw=lw, color="#7E8874", zorder=zorder + 0.1)
                ln.set_clip_path(clip.get_path(), v.ax.transData)
            k += 1
    v.add(PathPatch(path, fc="none", ec=ec, lw=edge, zorder=zorder + 0.2))


def grate_cut(v, a0, a1, base=0.0, zorder=5, z0=None, exag=1.0, color=None):
    """The grating in section from a0 to a1: each bar cut across, standing in front of the bar that runs along the plane."""
    z0, z1 = (D.GZ if z0 is None else z0) * exag, t.WALKWAY_H * exag
    v.rect(a0, z0, a1 - a0, z1 - z0, fc="#DDE3D6", ec="#1A1A1A", lw=0.9, zorder=zorder)
    k = math.ceil((a0 - base) / MESH - 1e-6)
    while base + k * MESH < a1 - 0.5:
        q = base + k * MESH
        v.rect(q, z0, min(BAR, a1 - q), z1 - z0, fc=color or D.GRP, ec="#1A1A1A", lw=0.5, zorder=zorder + 0.1, hatch="xxxx")
        k += 1


_TRAY = {}


def tray(*keys):
    """The processing tray's defined parts, for a sheet that shows it as a neighbor."""
    if not _TRAY:
        P, J = TR.build()
        _TRAY.update(P=P, J=J)
    return [p for p in _TRAY["P"] if not keys or p.key.startswith(keys)]


def wash(v, lo, hi, floor, depth, zorder=3):
    """Wash water standing on the tray floor in a section: `floor` gives the sheet's top at a point of the view."""
    n = 20
    xs = [lo + (hi - lo) * k / n for k in range(n + 1)]
    v.poly([(x, floor(x)) for x in xs] + [(hi, floor(lo) + depth), (lo, floor(lo) + depth)], fc=WATER, ec="none", alpha=0.6, zorder=zorder)


def spray_beam(yd):
    """The spray bar's beam and left carriage rolled to `yd`, its wheels at the tray floor's height there."""
    P, J = BAR_DEF.build()
    P, J = [p for p in P if p.key == "beam" or p.key.startswith("cl-")], []
    return BAR_DEF.at(P, J, yd, t.tray_floor_z(0, yd))[0]


def container_floor(x0, x1, y, holes=(), w=80):
    """The ply floor under a section on Yd = y, with the reliefs drilled under the anchor plate's bolts: [(x, yd)]."""
    ply = t.CONTAINER_FLOOR_PLY_T
    body = K.cut(K.box(x0, y - w, -ply, x1 - x0, 2 * w, ply), *(K.rod((a, b, -t.FLOOR_RELIEF_DEPTH), (0, 0, 1), t.FLOOR_RELIEF_D / 2, t.FLOOR_RELIEF_DEPTH + 1) for a, b in holes),
                 *(K.rod((t.FLOOR_PLATE_MEMBER_X, q, -ply - 1), (0, 0, 1), t.LEFT_SUBPLATE_SCREW_HOLE_D / 2, ply + 2) for q in t.LEFT_SUBPLATE_SCREW_YDS))
    return Part("floor", "Container floor", body, "plywood", "", "#EDE3CC", make="context")


def floor_beam(y, w=80):
    """The cross-member assumed under the anchor plate's door side, a piece of it about Yd = y, bored for the plate's screws."""
    x, W, H, T = t.FLOOR_PLATE_MEMBER_X, t.CONTAINER_MEMBER_W, t.CONTAINER_MEMBER_H, t.CONTAINER_MEMBER_T
    a, z = x - W / 2, -t.CONTAINER_FLOOR_PLY_T
    body = K.join(K.box(a, y - w, z - T, W, 2 * w, T), K.box(a, y - w, z - H, T, 2 * w, H), K.box(a, y - w, z - H, W, 2 * w, T))
    body = K.cut(body, *(K.rod((x, q, z - T - 1), (0, 0, 1), t.FASTENERS[D.TEK]["d"] / 2, T + 2) for q in t.LEFT_SUBPLATE_SCREW_YDS))
    return Part("beam", "Container floor cross-member (assumed)", body, "steel", "", "#B9C0C4", make="context")


def arrow(v, x0, z0, x1, z1, color="#1A1A1A", lw=1.4):
    v.ax.annotate("", xy=(x1, z1), xytext=(x0, z0), arrowprops=dict(arrowstyle="-|>", color=color, lw=lw), zorder=32, annotation_clip=False)


def legend(s, x, y, rows, title="LEGEND", pitch=4.6, fs=6.2):
    s.text(x, y, title, fs=fs + 1, bold=True, va="center")
    for k, (color, style, text) in enumerate(rows, 1):
        z = y - k * pitch
        if style == "box":
            s.ax.add_patch(S.Rectangle((x + s.d[0], z - 1.3 + s.d[1]), 5, 2.6, fc=color, ec="#1A1A1A", lw=0.5, zorder=20))
        else:
            s.ax.plot([x + s.d[0], x + 5 + s.d[0]], [z + s.d[1]] * 2, color=color, lw=1.6, ls=style, zorder=20)
        s.text(x + 7, z, text, fs=fs, va="center")
