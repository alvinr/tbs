# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_web.py — the walkway's 3D model: the perimeter walkway with its supports, the tray under it, the film-plane corners and the
tote frame it is bolted to, and the catalog of its bracket types."""
import film_def as F
import ibc_def as I
import kernel as K
import spray_tray_def as TR
import tbs_constants as t
import walkway_def as D
import walkway_types_def as TY
from part import Part
from webmodel import Model, pick, turn_arrow

SHELL, BATH = "#EFEDE4", "#2E6FA0"
OUTSIDE = {D.REINF: "#B0B0B8"}                                # orange tells the outside plates apart on the sheets; in 3D they are steel
TAGS = ["Container", "Processing Tray", "Walkways", "Cantilevers", "Cantilever Types", "Right Cantilever", "Film Plane", "Film Plane Left", "IBC Frame", "Left Support", "Labels"]


def container():
    """The floor and the far wall only: the roof and the near wall would stand in the way."""
    return [Part("floor", "Floor (ghost)", K.box(0, 0, -t.WALL_T, t.C_LEN, t.C_WID, t.WALL_T), None, "", SHELL, make="context", alpha=0.22),
            Part("wall-far", "Side wall far (ghost)", K.box(0, t.C_WID, 0, t.C_LEN, t.WALL_T, t.C_HGT), None, "", SHELL, make="context", alpha=0.14)]


def bath():
    """The chemistry in the tray, 8mm below the rim."""
    x0, y0, x1, y1, s = t.PROC_TRAY_X_L, t.PROC_TRAY_YD_NEAR, t.PROC_TRAY_X_R, t.PROC_TRAY_YD_FAR, 2
    z = t.tray_floor_z((x0 + x1) / 2, (y0 + y1) / 2)
    return Part("bath", "Chemistry Bath", K.box(x0 + s, y0 + s, z, x1 - x0 - 2 * s, y1 - y0 - 2 * s, t.PROC_TRAY_RIM - t.SPRAY_BAR_TRAY_FLOOR - 8), None, "", BATH, make="context", alpha=0.45)


def lock_arrows(J):
    """Which way each clamping lever tightens."""
    out = []
    for j in J:
        if j.name.endswith("lock lever"):
            up = tuple(-q for q in j.d)
            arm = {"X": (1, 0, 0), "Z": (0, -1, 0)}[j.name[3]]
            turn = (j.d[1] * arm[2] - j.d[2] * arm[1], j.d[2] * arm[0] - j.d[0] * arm[2], j.d[0] * arm[1] - j.d[1] * arm[0])
            out.append(turn_arrow(j.name, f"{j.name[:2]} {j.name[3]} carriage lock lever", j.at, up, arm, turn, t.FP_LOCK_LEVER_HUB_H + 2, 30))
    return out


def model():
    m = Model("Walkway Model", TAGS)
    m.add("Container (ghost)", "Container", container())
    P, J = TR.build()
    m.add("Processing Tray", "Processing Tray", [bath(), *P], J, TR.P.RHO)
    P, J = D.build()
    m.add("Walkway Decks (near/far/left + right grate)", "Walkways", pick(P, J, "deck-")[0], (), D.RHO)
    for comp, tag, keys, names in (("Wall Cantilevers", "Cantilevers", r"c[nf]\d", "Bracket wall"), ("Right Walkway (cantilever rectangle)", "Right Cantilever", r"rb-|rc-|arm-|cj-|w8-|BR-|es-\w+-right", "Beam lock|BR seat"),
                                   ("Left Walkway Support", "Left Support", r"lc|sub-left|es-\w+-left", None)):
        m.add(comp, tag, *pick(P, J, keys, names), D.RHO, OUTSIDE)
    m.add("Cantilever Types", "Cantilever Types", *TY.build(), TY.RHO, OUTSIDE)
    P, J = F.build(ghost=True, plates=False)
    P = [p for p in P if not p.key.startswith(("wall-", "frame-"))]
    for side, tag in (("right", "Film Plane"), ("left", "Film Plane Left")):
        of = r"[BT]" + side[0].upper()
        parts, joints = pick(P, J, of, of)
        m.add(f"Film-Plane Support Beams ({side})", tag, parts + lock_arrows(joints), joints, F.RHO)
    P, J = I.build(with_arms=False)
    m.add("IBC Corridor Frame (deep box)", "IBC Frame", *pick(P, J, r"up-|rail-|sub|foot-|rpb|w[1279]-"), I.RHO)

    eye, at = m.iso()
    whole = [q for q in TAGS if q not in ("Cantilever Types", "Labels")]
    for name, on in (("Overview", whole), ("Walkway", ["Container", "Processing Tray", "Walkways", "Right Cantilever", "Film Plane", "Film Plane Left", "IBC Frame"]),
                     ("Near/Far Cantilevers", ["Container", "Processing Tray", "Cantilevers"]), ("Left Support", ["Container", "Processing Tray", "Left Support"]),
                     ("Right Cantilever", ["Container", "Processing Tray", "Right Cantilever", "IBC Frame"])):
        m.scene(name, on, eye, at, fit="all", zoom=0.92)
    types = [5000.0, -100.0, 450.0]
    d = (-0.18, -0.84, 0.38)
    m.scene("Cantilevers", ["Cantilever Types"], [c + 8800 * q / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5 for c, q in zip(types, d)], types, 46)
    m.scene("Labeled", whole + ["Labels"], eye, at, fit="all", zoom=0.8)
    labels(m)
    return m.done()


def labels(m):
    top, seat = t.WALKWAY_H, D.GZ
    say = lambda at, text, lead: m.label(at, text, lead, "Labels")                # noqa: E731
    say(m.top_of("Processing Tray"), "PROCESSING TRAY", (400, -700, 700))
    say((2400, 150, top), "NEAR WALKWAY", (0, -900, 550))
    say((710, 150, top), "NEAR LIFT-OUT\n(removable for transport)", (-350, -800, 700))
    say((2400, 2212, top), "FAR WALKWAY", (300, 500, 900))
    say((4479, 1181, top), "RIGHT WALKWAY", (750, -200, 650))
    say((320, 1181, top), "LEFT WALKWAY\n(removable)", (-800, -300, 800))
    say((t.RWK_X_L + t.RWK_BEARER_W / 2, 400, t.RWK_ARM_TOP), "RIGHT CANTILEVER\n(IBC-end support)", (700, -300, 700))
    say((D.LX, 1181, 100), "LEFT SUPPORT\n(floor-leg cantilevers)", (-850, -200, 600))
    say((D.STATIONS[3], 30, seat), "NEAR/FAR CANTILEVERS", (-300, -1000, 450))
    w, reach = t.WALKWAY_TRANSITION_PLATE_W, t.WALKWAY_ARM_REACH_WIDE - t.WALKWAY_WIDE_BRACKET_T
    say((D.TRANS[0] - w / 4, (t.WALKWAY_W + t.WALKWAY_NEAR_WIDE_W) / 2, seat),
        f"TRANSITION PLATE ×2 ({w}×{reach:.0f}×{t.WALKWAY_TRANSITION_PLATE_T:.1f}mm)\ngrate panels butt on it (X{D.TRANS[0]} / X{D.TRANS[1]})", (-350, 600, 500))
    X = TY.X
    say = lambda x, z, text, lead: m.label((X[x], 0, z), text, lead, "Cantilever Types")                # noqa: E731
    std, wide = int(t.LEFT_WK_CANT_STD_REACH), int(t.LEFT_WK_CANT_WIDE_REACH)
    say("short", seat, f"FLOOR-LEG CANTILEVER — standard reach\n2x2 post on bare floor + 2x1 arm to the\ngrate inner edge (X={std})", (-200, -300, 800))
    say("long", seat, f"FLOOR-LEG CANTILEVER — extended reach\n{len(D.TAB_LEGS)} of the {len(t.LEFT_WK_CANT_LEG_YDS)} brackets reach to X={wide} on a\n4x1 arm (drum-exit punch-out; IBC/OSHA SF 1.99)", (-200, -300, 800))
    say("std", t.WALKWAY_BRACKET_H, "STANDARD CANTILEVER\n8mm plate / 200 leg / 2x1 tube arm\n3x M12 (triangular)", (0, -300, 720))
    say("wide", t.WALKWAY_WIDE_BRACKET_H, "WIDENED CANTILEVER (EP / battery zone)\n10mm plate / 200 leg / 3x1 tube arm\n4x M12 (rectangular)", (200, -300, 850))
    say("cleat", t.RWK_ARM_TOP, "RIGHT WALKWAY — WALL CLEAT (left corners)\nback-plate + ext plate + shelf,\nthe long beam lands on it; M12 through-bolts", (-150, -300, 800))
    say("corner", t.FP_RAIL_ZC_BOT, "RIGHT WALKWAY — COMBINED CORNER PLATE (right corners)\ninterior + exterior plate, carries the walkway right beam "
        f"(Z{t.RWK_ARM_BOT:g} seat)\n+ the BR film rail (web-vertical: Z232 seat / Z{t.FP_RAIL_ZC_BOT:g} bolt); 4x M12", (0, -300, 850))
    say("arm", t.RWK_ARM_TOP, "RIGHT WALKWAY — CENTER CANTILEVER ARM\nsolid 2x1 flat bar off an IBC corridor upright\n(half-lapped at the long beams); CJ end-plate, 2x M12", (150, -300, 820))
