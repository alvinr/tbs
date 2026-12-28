# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_tray_def.py — the processing tray the spray bar rolls in, defined once: three formed pan panels with their two bolted
seam laps, the slope and gutter shims under them, and the loose wheel bridges over the gutter.

The floor surface is tray_sheet_z() in tbs_constants: a 1:200 fall in Yd, a near-rim gutter falling 1:400 both ways to the
pressed well, and the floor's edge dipping with it. Every solid is the space between two such surfaces.
"""
import kernel as K
import part as P
import tbs_constants as t
from part import RHO, SS, Joint, Part                                       # noqa: F401  (the viewer reads RHO here)

XL, XR, YN, YF = t.PROC_TRAY_X_L, t.PROC_TRAY_X_R, t.PROC_TRAY_YD_NEAR, t.PROC_TRAY_YD_FAR
YG = YN + t.PROC_TRAY_GUTTER_W                            # gutter's inboard edge: the floor starts here
YB = YG + t.PROC_TRAY_DIP_BLEND                           # the floor edge's dip has blended out
TS, RIM, WX = t.PROC_TRAY_SHEET_T, t.PROC_TRAY_RIM, t.PROC_TRAY_DRAIN_X
W0, W1 = WX - t.PROC_TRAY_SUMP_W / 2, WX + t.PROC_TRAY_SUMP_W / 2
SEAMS, YDS = t.PROC_TRAY_SEAMS_X, [YN + q for q in t.PROC_TRAY_SEAM_BOLT_YDS]
SEAM_X = (SEAMS[0][1] - t.PROC_TRAY_SEAM_BOLT_EDGE, SEAMS[1][0] + t.PROC_TRAY_SEAM_BOLT_EDGE)     # bolt row, in from each end panel's cut edge
WHEELS = (t.SPRAY_WHEEL_X_L, t.SPRAY_WHEEL_X_R)
BED, CLIMB = t.PROC_TRAY_SEAM_BED, t.PROC_TRAY_LAP_CLIMB
YE = YN + t.PROC_TRAY_GUTTER_W_END                        # an end panel's step, nested outside the middle panel's

# Drawn sizes that no constant gives
BEAD = 4                                                  # top bead along the lap edge
FEATHER = 6                                               # thinned lead edge of a wheel bridge
SILICONE, HDPE = "#C88070", "#D8CFBC"


def rim_z(x, y):
    return t.tray_rim_top_z(x, y)


def floor(x, y):
    """Top of the sheet inboard of the gutter; carried level to the gutter's step."""
    return t.tray_sheet_z(x, max(y, YG + 1e-6))


def gutter(x, y):
    return t.tray_gutter_floor_z(x)


def between(xs, ys, lo, hi):
    """The solid between two surfaces z = lo(x, y) and z = hi(x, y) over a grid of plan lines."""
    faces = []
    v = lambda f, i, k: (xs[i], ys[k], f(xs[i], ys[k]))
    for f, up in ((lo, False), (hi, True)):
        for i in range(len(xs) - 1):
            for k in range(len(ys) - 1):
                a, b, c, d = v(f, i, k), v(f, i + 1, k), v(f, i + 1, k + 1), v(f, i, k + 1)
                flat = abs(a[2] + c[2] - b[2] - d[2]) < 1e-9
                faces += [[a, b, c, d]] if flat else [[a, b, c], [a, c, d]] if xs[i] < WX else [[a, b, d], [b, c, d]]
    n, m = len(xs) - 1, len(ys) - 1
    for i in range(n):
        for k in (0, m):
            faces.append([v(lo, i, k), v(lo, i + 1, k), v(hi, i + 1, k), v(hi, i, k)])
    for k in range(m):
        for i in (0, n):
            faces.append([v(lo, i, k), v(lo, i, k + 1), v(hi, i, k + 1), v(hi, i, k)])
    return K.shell(faces)


def breaks(a, b, *extra):
    return sorted({a, b, *(q for q in (WX, *extra) if a < q < b)})


def panel(k):
    """One formed panel: 0 left end, 1 middle, 2 right end. An end panel climbs onto the middle one at its lap."""
    a, b = t.PROC_TRAY_PANEL_X0[k], t.PROC_TRAY_PANEL_X0[k] + t.PROC_TRAY_PANEL_WS[k]
    g, ys = (YG, [YG, YB]) if k == 1 else (YE, [YE, YG, YB])
    s0, s1 = SEAMS[0] if k == 0 else SEAMS[1]
    rise = (lambda x: 0) if k == 1 else lambda x: lift(k // 2, x)
    xs = breaks(a, b, *(() if k == 1 else (s0 - CLIMB, s0) if k == 0 else (s1, s1 + CLIMB)))
    far = lambda x, y: rim_z(x, y) + 20
    top = lambda f, dz=0: lambda x, y: f(x, y) + rise(x) + dz
    outer = K.join(between(xs, [*ys, YF], top(floor, -TS), rim_z), between(xs, [YN, g], top(gutter, -TS), rim_z))
    inside = [a + TS if k == 0 else a, *xs[1:-1], b - TS if k == 2 else b]
    tools = [between(inside, [g - TS, *ys, YF - TS], top(floor), far), between(inside, [YN + TS, g - TS], top(gutter), far)]
    if k == 1:
        outer = K.join(outer, K.box(W0 - TS, YN, 0, W1 - W0 + 2 * TS, YG - YN, 30))
        tools.append(K.box(W0, YN + TS, TS, W1 - W0, YG - YN - 2 * TS, 60))
    else:                                                 # the end panel's rims stop at the lap; the middle panel's run through
        tools += [K.box(s0, y, -5, s1 - s0, TS + 0.3, 120) for y in (YN - 0.01, YF - TS - 0.29)]
    body = K.cut(outer, *tools)
    return K.join(body, *(ear(a if k == 0 else b, 1 if k == 0 else -1, y, s) for y, s in ((YN, -1), (YF, 1)))) if k != 1 else body


def lift(k, x):
    """How far seam k's end panel stands above its own flat run at x: it climbs onto the lap."""
    s0, s1 = SEAMS[k]
    q = (x - s0 if k == 0 else s1 - x) + CLIMB
    return (TS + BED) * min(1, max(0, q / CLIMB)) if q <= CLIMB + s1 - s0 else 0.0


def water_path(k, back, on):
    """The metal the gutter's water runs over at seam k → [(x, z)] from `back` mm before the lap to `on` mm past its edge, in the
    direction of flow, with the bead's slope; and the level the water stands at there once the flow stops."""
    (s0, s1), d = SEAMS[k], 1 if k == 0 else -1
    lap, edge = (s0, s1) if k == 0 else (s1, s0)
    n = int(2 * (back + s1 - s0))
    xs = [lap - d * back + d * i * (back + s1 - s0) / n for i in range(n + 1)]
    run = [(x, gutter(x, 0) + lift(k, x)) for x in xs] + [(edge + d * q, gutter(edge + d * q, 0) + (0.1 if q == BEAD else 0)) for q in (BEAD, BEAD + 0.5, on)]
    level, top = [], -1e9
    for x, z in reversed(run):
        top = max(top, z)
        level.append((x, top))
    return run, level[::-1]


def held(k):
    """→ (depth mm, length mm, liters) of the water that stays behind seam k's lap."""
    run, level = water_path(k, 1300, 60)
    deep = [w - z for (_, z), (_, w) in zip(run, level)]
    wet = [x for (x, _), q in zip(run, deep) if q > 0.01]
    area = sum((a + b) / 2 * abs(p[0] - q[0]) for a, b, p, q in zip(deep, deep[1:], run, run[1:]))
    return max(deep), (max(wet) - min(wet) if wet else 0), area * (t.PROC_TRAY_GUTTER_W_END - 2 * TS) / 1e6


def ear(x, sx, y, sy):
    """Pinch corner: the corner square folded into a doubled triangle, laid flat outside the near or far rim."""
    z0, z1 = (gutter(x, y) if sy < 0 else floor(x, y)), rim_z(x, y)
    return K.bar([(x, y - sy * 0.2, z0), (x, y - sy * 0.2, z1), (x + sx * (z1 - z0), y - sy * 0.2, z1)], (0, sy * (2 * TS + 0.2), 0))


def bed(k):
    """Silicone between the two sheets of a lap, and the bead along the end panel's cut edge."""
    s0, s1 = SEAMS[k]
    e, d = (s1, 1) if k == 0 else (s0, -1)
    out = []
    xs = sorted((e, e + d * BEAD))
    out += [between([s0, s1], [YE, YE + BED], gutter, floor), between(xs, [YE - TS, YE + BED], gutter, floor)]      # between the two steps
    for f, ys in ((floor, [YE, YG, YB, YF - TS]), (gutter, [YN + TS, YE])):
        out.append(between([s0, s1], ys, f, lambda x, y, f=f: f(x, y) + BED))
        out.append(between(xs, ys, f, lambda x, y, f=f: f(x, y) + (BED + TS if x == e else 0.1)))
    return K.join(*out)


def bridge(xc):
    """Loose 16 ga wheel bridge: one leg in the gutter against the rim, the top lapping onto the floor."""
    x0, w, y0, z = xc - t.PROC_TRAY_BRIDGE_W / 2, t.PROC_TRAY_BRIDGE_W, YN + TS, floor(xc, YG)
    y1 = y0 + t.PROC_TRAY_BRIDGE_L
    side = [(y0, gutter(xc, 0)), (y0 + TS, gutter(xc, 0)), (y0 + TS, z), (y1, z), (y1, z + 0.3), (y1 - FEATHER, z + TS), (y0, z + TS)]
    return K.bar([(x0, a, b) for a, b in side], (w, 0, 0))


def gutter_shims():
    a, b = (XL + W0 - TS) / 2, (XR + W1 + TS) / 2
    return [(XL, a), (a, W0 - TS), (W1 + TS, b), (b, XR)]


def tray():
    out = []
    add = lambda *a, **k: out.append(Part(*a, **k))
    zero = lambda x, y: 0.0
    for k, x in enumerate(t.PROC_TRAY_SHIM_XS):
        add(f"shim-slope-{k + 1}", "Slope shim, tapered", between([x, x + t.PROC_TRAY_SHIM_W], [YG, YB, YF], zero, lambda x, y: floor(x, y) - TS), "HDPE", "tray-hdpe-shim", HDPE)
    for k, (a, b) in enumerate(gutter_shims()):
        add(f"shim-gutter-{k + 1}", "Gutter shim, tapered", between([a, b], [YN, YG], zero, lambda x, y: gutter(x, y) - TS), "HDPE", "tray-gutter-shim", "#CBBE9F")
    for k, (key, name, color) in enumerate((("panel-l", "Tray panel, left end", SS), ("panel-m", "Tray panel, middle", "#B4C2CC"), ("panel-r", "Tray panel, right end", SS))):
        add(key, name, panel(k), "stainless", "tray-ss-sheet", color)
    for k in (0, 1):
        add(f"bed-{k + 1}", "Seam lap silicone bed + bead", bed(k), None, "tray-silicone-gasket", SILICONE)
    for key, x in zip(("bridge-l", "bridge-r"), WHEELS):
        add(key, "Gutter wheel bridge", bridge(x), "stainless", "tray-ss-sheet", "#A9B0B8")
    return out


GRIP = 2 * TS + BED                                       # sheet, bed, sheet


def joints():
    J = []
    for k, x in enumerate(SEAM_X):
        P.bolt_row(J, [(x, y, t.tray_sheet_z(x, y) + BED + TS) for y in YDS], f"Seam {k + 1} bolt", "93635A210", "bolt-m6-tray", (0, 0, -1),
                   ["panel-l" if k == 0 else "panel-r", f"bed-{k + 1}", "panel-m"], GRIP, hole=t.SPRAY_CARRIAGE_HOLE_D, back=("95211A160", "94205A250"))
    return J


def build():
    return P.build(tray(), joints())


def bath(alpha=0.45):
    """The chemistry in the tray, 8mm below the rim: shown in the 3D models, never drawn."""
    x0, y0, x1, y1, s = t.PROC_TRAY_X_L, t.PROC_TRAY_YD_NEAR, t.PROC_TRAY_X_R, t.PROC_TRAY_YD_FAR, 2
    z = t.tray_floor_z((x0 + x1) / 2, (y0 + y1) / 2)
    return Part("bath", "Chemistry Bath", K.box(x0 + s, y0 + s, z, x1 - x0 - 2 * s, y1 - y0 - 2 * s, t.PROC_TRAY_RIM - t.SPRAY_BAR_TRAY_FLOOR - 8), None, "", "#2E6FA0", make="context", alpha=alpha)


# ── the same three panels before forming, laid up as the pan with the rims folded flat ──
def flat():
    """→ (blanks, joints): outline, rim notches, seam holes and the pressed well's outline, at sheet thickness."""
    out = []
    y0, d = YN - RIM, t.PROC_TRAY_BLANK_D
    for k, key in enumerate(("panel-l", "panel-m", "panel-r")):
        a = t.PROC_TRAY_PANEL_X0[k] - (RIM if k == 0 else 0)
        body = K.box(a, y0, 0 if k == 1 else TS + BED, t.PROC_TRAY_BLANK_W, d, TS)
        if k != 1:
            s0, s1 = SEAMS[0 if k == 0 else 1]
            body = K.cut(body, *(K.box(s0 - (0 if k == 0 else 1), y, -1, s1 - s0 + 1, RIM, 20) for y in (y0, YF)))
        out.append(Part(key, key, body, "stainless", "tray-ss-sheet", "#E3E9EE" if k == 1 else "#D3DCE4"))
    J = []
    for k, x in enumerate(SEAM_X):
        P.bolt_row(J, [(x, y, 2 * TS + BED) for y in YDS], f"Seam {k + 1} bolt", "93635A210", "bolt-m6-tray", (0, 0, -1), ["panel-l" if k == 0 else "panel-r", "panel-m"], GRIP,
                   hole=t.SPRAY_CARRIAGE_HOLE_D)
    return P.build(out, J)


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"Tray Shim Base|Processing Tray (Floor|Gutter)|Tray Seam|Gutter Wheel Bridge|Tray Rim",
        "anchor": ("Tray Shim Base (gutter, left)", "shim-gutter-1"), "like": {}}
