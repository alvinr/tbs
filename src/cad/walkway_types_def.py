# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_types_def.py — the bracket catalog of the walkway 3D model ("Cantilevers" scene): one of each support, standing apart at
the stations below, each a shifted copy of the part as walkway_def defines it."""
import walkway_def as D
import kernel as K
import tbs_constants as t
from part import ST, build as _drilled, move, tube

RHO = D.RHO
X = dict(short=2000, long=3000, std=4000, wide=5000, cleat=6000, corner=7000, arm=8000)     # where each one stands along the wall


def build():
    whole, joints = D.build()
    P, J = [], []

    def take(tag, keys, d, also=()):
        """The parts whose keys start with `keys`, with their fasteners and the near-wall ones named in `also`, moved by d."""
        got = [p for p in whole if p.key.startswith(keys)]
        at = {p.key for p in got}
        for p in got:
            P.append(D.Part(f"{tag}-{p.key}", p.name, K.shift(p.solid, d), p.mat, p.reg, p.color, make=p.make))
        for j in joints:
            if set(j.through) & at or j.name.startswith(also or "\0") and j.at[1] < t.C_WID / 2:
                J.append(D.Joint(j.name, j.spec, j.reg, move(j.at, d, 1), j.d, [], j.grip, solid=K.shift(j.solid, d)))
    for tag, x, i in (("short", X["short"], 1), ("long", X["long"], 2)):
        fl, (_, fw) = t.LEFT_WK_CANT_FOOT[0], t.left_wk_leg(t.LEFT_WK_CANT_LEG_YDS[i - 1])
        take(tag, (f"lc{i}-",), (x - t.LEFT_WK_CANT_LEG_X, fw / 2 - t.LEFT_WK_CANT_LEG_YDS[i - 1], 0))
        x0 = x - t.LEFT_WK_CANT_LEG_X + t.LEFT_WK_CANT_FOOT_X0
        P.append(D.Part(f"{tag}-sub", "Left-walkway floor-anchor sub-plate, a piece", K.box(x0 - 10, -20, 0, fl + 20, fw + 40, D.SUB_T), "steel", "walkway-floor-plate", ST, make="context"))
    take("std", ("cn1-",), (X["std"] - D.STATIONS[0], 0, 0))
    take("wide", ("cn3-",), (X["wide"] - D.STATIONS[2], 0, 0))
    take("cleat", ("rc-n-",), (X["cleat"] - D.CLEAT_X, 0, 0), ("Beam lock screw, cleat",))
    take("corner", ("BR-rl-plate-near-",), (X["corner"] - t.RAIL_X_R, 0, 0), ("Beam lock screw, corner",))
    take("arm", ("arm-n", "cj-end-n", "cj-back-n", "cj-sleeve-n", "w8-n"), (X["arm"] - t.RWK_X_UP, -t.RWK_UP_YDS[0], 0))
    P.append(D.Part("arm-upright", "IBC corridor upright, a piece", tube(X["arm"], 0, 0, t.RWK_ARM_TOP + 220, t.IBC_FRAME_RHS, t.IBC_FRAME_RHS, t.IBC_FRAME_T, "z"), "steel", "", ST, make="context"))
    return P, J


SWAP = {"paint": {"#C08040": "#B0B0B8"},     # orange tells the outside plates apart on the sheets; in 3D they are steel
        "old": r"Type (FloorCant|Standard|Widened|RWk)|RWk .*\(Type ", "anchor": ("Type Standard plate", "std-cn1-plate"), "like": {}}
