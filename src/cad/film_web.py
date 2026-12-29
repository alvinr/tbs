# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_web.py — the film plane's 3D model: the plane on its four rails with the steel round it, the four corner mechanisms side by side,
one corner at a time in motion, and the whole plane tilting, swinging and doing both.

Everything stands where film_def.py puts it; a copy elsewhere in the scene is that part moved, and a moving copy hangs in the nodes that
turn and slide it.
"""
import copy
import math
import re
from functools import lru_cache

import film_def as D
import ibc_def as I
import kernel as K
import tbs_constants as t
import walkway_def as W
from part import Part
from webmodel import Model, turn_arrow

TAGS = ["Corners", "Rails", "Corner Display", "Film Plane", "Pinhole", "Context", "Movement", "Shell", "Plane Tilt", "Plane Swing", "Plane Combo", "Labels"]
MECH = r"{0}-(sk|zc|xc|fr)-"                                  # a corner without its rail
STEEL = "#B0B0B8"
VIEW = (0.5, -0.7, 0.4)
SIDE_BY_SIDE = (1000, 1300)                                   # corner spacing in the display copy: X, Z
DEMO_X = 2200                                                 # where the one-corner demos draw the right-hand rails: beside the left ones
ROLL, TAKE_UP, TURN = 320, 50, 30                             # one-corner demo: travel along the rail, take-up on the way, degrees
PIECE = 720                                                   # length of film frame each demo corner carries
RAIL_BACK, RAIL_LEN = 520, 1320                               # demo rail: starts this far short of the corner, length
MID = t.C_WID / 2
CX, CZ = (t.FP_FRAME_X_L + t.FP_FRAME_X_R) / 2, (t.FP_FRAME_Z0 + t.FP_FRAME_Z1) / 2
FAR = 1e5


def lock_arrows(J):
    """Which way each clamping lever tightens: (the key its lever goes with, arrow)."""
    out = []
    for j in J:
        if j.name.endswith("lock lever"):
            up = tuple(-q for q in j.d)
            arm = {"X": (1, 0, 0), "Z": (0, -1, 0)}[j.name[3]]
            turn = (j.d[1] * arm[2] - j.d[2] * arm[1], j.d[2] * arm[0] - j.d[0] * arm[2], j.d[0] * arm[1] - j.d[1] * arm[0])
            out.append(turn_arrow(f"{j.name[:2]}-{j.name[3].lower()}c-arrow", f"{j.name[:2]} {j.name[3]} carriage lock lever", j.at, up, arm, turn, t.FP_LOCK_LEVER_HUB_H + 2, 30))
    return out


@lru_cache(None)
def whole():
    """→ (parts, joints) of the film plane at rest, each joint under the key of the part it moves with."""
    P, J = D.build(ghost=True, plates=False)
    for j in J:                                               # the clevis screws pass the frame first, but turn with the clevis
        j.home = j.name[:2] + "-fr-clevis" if "clevis" in j.name else j.through[0]
    return [p for p in P if not p.key.startswith("wall-")] + lock_arrows(J), J


@lru_cache(None)
def solid(kind, n, d, window):
    """One solid moved by d and cut to a window, made once, so that the copies in a scene share it."""
    s = K.shift(whole()[kind][n].solid, d)
    if window:
        (lo, hi), (a, b) = window, K.bounds(s)
        if any(b[i] <= lo[i] or a[i] >= hi[i] for i in range(3)):
            return None
        for i in range(3):
            for near, far, out in ((-FAR, lo[i], a[i] < lo[i] - 0.01), (hi[i], FAR, b[i] > hi[i] + 0.01)):
                if out:
                    at, size = [-FAR] * 3, [2 * FAR] * 3
                    at[i], size[i] = near, far - near
                    s = K.cut(s, K.box(*at, *size))
    return s


def copies(keys, d=(0, 0, 0), window=None):
    """→ (parts, joints) whose key matches, as the definition has them but for the place."""
    P, J = whole()
    d = tuple(round(q, 3) for q in d)
    out = [], []
    for kind, (every, key) in enumerate(((P, lambda p: p.key), (J, lambda j: j.home))):
        for n, q in enumerate(every):
            if re.match(keys, key(q)):
                body = solid(kind, n, d, window)
                if body is not None:
                    out[kind].append(copy.copy(q))
                    out[kind][-1].solid = body
    return out


def ghost(key, name, *box, color=STEEL, alpha):
    return Part(key, name, K.box(*box), None, "", color, make="context", alpha=alpha)


def corner_demo(m, tag):
    """One corner on a click: it rolls along its rail and the frame corner turns with it; the left ones tilt, the right ones swing."""
    c, swing = D.Corner(tag), tag[1] == "R"
    d = (DEMO_X - c.cx if swing else 0, t.FP_Y - D.PARK, 0)
    top, on = f"Movement {tag}", "Movement"
    y0 = t.FP_Y - RAIL_BACK
    back = (t.LEFT_CUT_YD - RAIL_LEN) / 2                     # a length out of the middle of the real rail
    P, J = copies(rf"{tag}-rl-(removable|rail|lip-\w+-0)$", (d[0], y0 - back, 0), ((-FAR, y0, -FAR), (FAR, y0 + RAIL_LEN, FAR)))
    for p in P:
        p.alpha = 1.0                                         # the lift-out piece is see-through on the rails themselves
    m.add(f"Movement base ({tag} corner)", on, P, J)                # no weights on cut pieces
    ax, turn = ("x", "rotz") if swing else ("z", "rotx")
    slide = c.cin * TAKE_UP if swing else c.sz * TAKE_UP
    m.hinge(top, (0, 0, 0), {"_name": f"Movement{tag}", "move": 0.0, "onclick": 'ANIMATE("move", 0, 1, -1)'})
    m.hinge(f"Carriage {tag}", (0, 0, 0), {"_name": f"Carriage{tag}", "drive": 0.0, "y": 0.0, "_drive_formula": f"Movement{tag}!move", "_y_formula": f"drive * {ROLL}"}, top)
    m.hinge(f"Float {tag}", (0, 0, 0), {"_name": f"Float{tag}", "drive": 0.0, ax: 0.0, "_drive_formula": f"Carriage{tag}!drive", f"_{ax}_formula": f"ABS(drive) * {slide}"}, f"Carriage {tag}")
    joint = (c.jx + d[0], c.jy + d[1], c.jz)
    m.hinge(f"Panel tilt {tag}", joint, {"_name": f"PanelTilt{tag}", "drive": 0.0, turn: 0.0, "_drive_formula": f"Float{tag}!drive",
                                         f"_{turn}_formula": f"drive * {TURN if swing else c.sz * TURN}"}, f"Float {tag}")
    m.add(f"Carriage {tag}", on, *copies(f"{tag}-(sk|zc)-" if swing else f"{tag}-sk-", d), D.RHO, top=top)
    m.add(f"Float {tag}", on, *copies(f"{tag}-xc-" if swing else f"{tag}-(zc|xc)-", d), D.RHO, top=top)
    d = tuple(a - b for a, b in zip(d, joint))
    x, z = (sorted((a + s, a + e * PIECE)) for a, s, e in ((c.fcx + d[0], -c.cin, c.cin), (c.fz + d[2], -c.sz, c.sz)))
    m.add(f"Panel tilt {tag}", on, *copies(f"{tag}-fr-", d), D.RHO, top=top)
    m.add(f"Panel tilt {tag}", on, *copies(r"frame-fr-(bottom|top|left|right|acm)", d, ((x[0], -FAR, z[0]), (x[1], FAR, z[1]))), top=top)
    way = "purple X" if swing else "green Z"
    m.label((c.cx + (DEMO_X - c.cx if swing else 0) + c.cin * 420, t.FP_Y + 500, c.fz + c.sz * 520),
            f"DOUBLE-CLICK {tag}: the 1st {'swings' if swing else 'tilts'} it toward the PINHOLE, the 2nd toward the FAR WALL — the {way} slider foreshortens the SAME both ways",
            (c.cin * 300, -400, c.sz * 300), on, full=True)


def plane_demo(m, mode, tilt, swing, say):
    """The whole plane on a click, to its limit one way and then the other. The frame turns about its center through three nested turns
    (about Z, X, Z: any direction); each joint follows its corner exactly, the Z carriages follow in Yd and Z, the skates in Yd."""
    M, p, q, _ = D.pose(tilt, swing)
    b = math.degrees(math.acos(max(-1.0, min(1.0, M[2][2]))))
    a, c = (math.degrees(math.atan2(M[1][0], M[0][0])), 0.0) if b < 1e-6 else (math.degrees(math.atan2(M[0][2], -M[1][2])), math.degrees(math.atan2(M[2][0], M[2][1])))
    top, on, move = f"Whole plane {mode}", f"Plane {mode}", f"WholePlane{mode}!move"
    m.hinge(top, (0, 0, 0), {"_name": f"WholePlane{mode}", "move": 0.0, "onclick": 'ANIMATE("move", 0, 1, -1)'})
    turn = lambda name, src, rot, deg: {"_name": name, "drive": 0.0, rot: 0.0, "_drive_formula": src, f"_{rot}_formula": f"drive * {deg:.4f}"}           # noqa: E731
    at = {"x": 0.0, "y": 0.0, "z": 0.0, "_x_formula": f"{CX:.3f} + drive * {p:.3f}", "_y_formula": f"{MID:.3f}", "_z_formula": f"{CZ:.3f} + drive * {q:.3f}"}
    m.hinge(f"Plane frame {mode} A", (CX, MID, CZ), turn(f"PlaneFS{mode}", move, "rotz", a) | at, top)
    m.hinge(f"Plane frame {mode} B", (0, 0, 0), turn(f"PlaneFT{mode}", f"PlaneFS{mode}!drive", "rotx", b), f"Plane frame {mode} A")
    m.hinge(f"Plane frame {mode}", (0, 0, 0), turn(f"PlaneFR{mode}", f"PlaneFT{mode}!drive", "rotz", c), f"Plane frame {mode} B")
    m.add(f"Plane frame {mode}", on, *copies(r"[BT][LR]-fr-|frame-fr-(?!muslin)", (-CX, -D.PARK, -CZ)), D.RHO, top=top)
    A, B, C = (f"({v:.4f}*{move})" for v in (a, b, c))
    for n, tag in enumerate(D.CORNERS):
        k = D.Corner(tag)
        x, y, z = k.jx - CX, k.jy - D.PARK, k.jz - CZ
        v1x, v1y = f"({x:.3f}*COS({C})-{y:.3f}*SIN({C}))", f"({x:.3f}*SIN({C})+{y:.3f}*COS({C}))"
        v2y, v2z = f"({v1y}*COS({B})-{z:.3f}*SIN({B}))", f"({v1y}*SIN({B})+{z:.3f}*COS({B}))"
        go = {"x": f"{v1x}*COS({A})-{v2y}*SIN({A})-{x:.3f}+{p:.3f}*{move}", "y": f"{v1x}*SIN({A})+{v2y}*COS({A})-{y:.3f}", "z": f"{v2z}-{z:.3f}+{q:.3f}*{move}"}
        for name, group, axes in (("ZCar", "zc", "yz"), ("Joint", "xc", "xyz"), ("Car", "sk", "y")):
            node = f"Plane {name} {mode} {n}"
            m.hinge(node, (0, 0, 0), {"_name": f"Plane{name}{mode}{n}"} | {e: 0.0 for e in axes} | {f"_{e}_formula": go[e] for e in axes}, top)
            m.add(node, on, *copies(f"{tag}-{group}-", (0, MID - D.PARK, 0)), D.RHO, top=top)
    m.label((CX, MID + 300, t.FP_FRAME_Z1 + 150), f"DOUBLE-CLICK: {say} — the joints slide on their ways, each carriage rolls on its rail", (300, -300, 300), on, full=True)


def full_rails():
    """The four rails from wall to wall, plain: what the whole plane rolls on."""
    out = []
    for tag in D.CORNERS:
        c, b, w = D.Corner(tag), t.FP_LIP_BAR, t.FP_RAIL_WALL_T
        out.append(Part(f"shell-{tag}", f"Depth rail {tag}", D.channel(c, 0, t.C_WID), None, "fp-u-channel", D.AL))
        for y0, y1 in t.lip_pieces(c.left):
            for side, z in (("bottom", c.zb + w), ("top", c.zt - w - b)):
                out.append(Part(f"shell-{tag}-{side}-{y0}", f"Depth rail {tag} {side} lip", D.bx(c.toe, c.toe - c.cin * b, y0, y1, z, z + b), None, "fp-rail-lip-bar", D.AL))
    return out


def model():
    m = Model("Articulated Film Plane Model", TAGS)
    m.add("Corners", "Corners", *copies(MECH.format("[BT][LR]")), D.RHO)
    m.add("Rails", "Rails", *copies(r"[BT][LR]-rl-"), D.RHO)
    m.add("Rails", "Rails", [ghost("floor", "Floor", t.RAIL_X_L - 250, 0, -12, 4864, t.FP_Y + 250, 12, alpha=0.05)])
    for tag in ("BL", "BR", "TL", "TR"):
        c = D.Corner(tag)
        m.hinge(f"Corner display {tag}", ((t.RAIL_X_L + D.Corner("BR").cx) / 2 - c.cin * SIDE_BY_SIDE[0] / 2 - c.cx, 0, c.sz * ((t.FP_FILM_TOP - t.FP_FRAME_Z0) - SIDE_BY_SIDE[1]) / 2), {})
        m.add(f"Corner display {tag}", "Corner Display", *copies(MECH.format(tag)), D.RHO)
    m.add("Film Plane", "Film Plane", *copies(r"frame-fr-(?!muslin)"), D.RHO)
    m.add("Pinhole", "Pinhole", [Part("aperture", "Pinhole aperture", K.box(t.PH_X - 11, -18, t.PH_H - 11, 22, 22, 22), None, "", "#101014", make="context")])
    around = "Context (walkway + IBC cantilever/beams)"
    m.add(around, "Context", *W.build(), W.RHO, {W.REINF: STEEL})
    P, J = I.build(pulled=False, with_arms=False)
    straps = r"strap-|dr-|w4e-|End-wall"
    m.add(around, "Context", [p for p in P if not p.name.startswith("Container ") and not re.match(straps, p.key)], [j for j in J if not re.match(straps, j.name)], I.RHO)
    for tag in ("BL", "TL", "BR", "TR"):
        corner_demo(m, tag)
    m.add("Container shell (no ceiling)", "Shell", [ghost("shell-floor", "Floor (reference)", -300, 0, -12, 5164, t.C_WID, 12, alpha=0.08), *full_rails()])
    lim = t.MAX_TILT_DEG, t.MAX_SWING_DEG, t.MAX_SWING_AT_FULL_TILT
    plane_demo(m, "Tilt", lim[0], 0, f"tilt ±{lim[0]:g}°")
    plane_demo(m, "Swing", 0, lim[1], f"swing ±{lim[1]:g}°")
    plane_demo(m, "Combo", lim[0], lim[2], f"tilt ±{lim[0]:g}° + swing ±{lim[2]:g}° (the rails' limit; less on most sides, see the report)")
    scenes(m)
    labels(m)
    return m.done()


def scenes(m):
    def see(name, on, at, far):
        k = far / math.hypot(*VIEW)
        m.scene(name, on, [a + k * q for a, q in zip(at, VIEW)], list(at))
    half, plane = t.C_HGT / 2, ["Corners", "Rails", "Film Plane", "Pinhole"]
    see("Overview", plane + ["Context"], (2400.0, t.FP_Y - 700.0, half), 9500)
    see("Corner detail", plane, (t.RAIL_X_L, t.FP_Y, t.FP_FRAME_Z0 + 30), 620)
    see("Corner mechanisms", ["Corner Display"], ((t.RAIL_X_L + D.Corner("BR").cx) / 2, D.PARK, (t.FP_FRAME_Z0 + t.FP_FILM_TOP) / 2), 3000)
    m.scene("Tilt (side)", plane, [t.RAIL_X_L - 4200.0, t.FP_Y, half], [t.RAIL_X_L, t.FP_Y, half])
    m.scene("Swing (top)", plane, [t.PH_X, t.FP_Y / 2, 9500.0], [t.PH_X, t.FP_Y / 2, 0.0])
    m.scenes["Swing (top)"]["up"] = [0.0, 1.0, 0.0]
    see("Movement", ["Movement"], ((t.RAIL_X_L + DEMO_X) / 2, t.FP_Y + 250.0, half), 4400)
    for name, tag in (("tilt", "Tilt"), ("swing", "Swing"), ("tilt + swing", "Combo")):
        see(f"Whole plane — {name}", ["Shell", f"Plane {tag}"], (2400.0, MID, half), 6800)
    see("Labeled", plane + ["Labels"], (2400.0, t.FP_Y - 400.0, half), 7200)


def labels(m, tag="Labels", less=()):
    say = lambda at, text, lead: text.startswith(tuple(less)) or m.label(at, text, lead, tag)                # noqa: E731
    on = lambda key: tuple((a + b) / 2 for a, b in zip(*K.bounds(next(p.solid for p in whole()[0] if p.key == key))))         # noqa: E731
    say((t.PH_X, 0, t.PH_H), "PINHOLE — the film plane faces it across the throw", (60, -50, 30))
    say(on("frame-fr-top"), f"Film plane {t.FP_FRAME_W} x {t.FP_FRAME_H} (bottom @Z{t.FP_FRAME_Z0} above the walkway, weight on the bottom rails; the top rails only guide)", (60, 45, 20))
    say(on("TL-xc-rod-end"), "TOP pair vs BOTTOM pair depth = TILT", (-60, -40, 30))
    say(on("BR-xc-rod-end"), "LEFT pair vs RIGHT pair depth = SWING", (60, 40, -20))
    c = D.Corner("TR")
    say((c.wo, t.FP_Y - 350, c.zc), "UPPER rails (ceiling) — TOP corners hang (tension)", (45, -40, 12))
    c = D.Corner("BR")
    say((c.wo, t.FP_Y - 350, c.zc), "LOWER rails (floor) — BOTTOM corners bear (compression)", (45, -40, -12))
    c = D.Corner("BL")
    say((c.wo + 1.65, (t.LEFT_CUT_YD + t.C_WID - t.FP_RAIL_END_FLANGE_T) / 2, c.zc), "DEPTH slide (Y, GREY) — drives tilt + swing", (-55, -40, -10))
    say(on("BL-sk-zway"), "VERTICAL slide (Z, GREEN) — absorbs TILT", (-60, -40, 10))
    say((t.RAIL_X_L + 120, t.FP_Y, t.FP_FRAME_Z0 + 10), "HORIZONTAL slide (X, PURPLE) — absorbs SWING", (55, -40, 5))
    say(on("BL-xc-rod-end"), "ROD END — lets the corner tilt and swing", (-55, -45, 15))
