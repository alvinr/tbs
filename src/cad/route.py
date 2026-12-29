# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""route.py — every pipe, hose and cable as one type: a line through its corner points at its real outside diameter, with a round
bend at each corner, and the clamps that hold it.

    run = Route("tap", "TAP-01 Branch (3/4in)", [(x, yd, z), …], t.TAP_PIPE_OD, "pvc-three-quarter", C_PIPE_FRESH)
    parts += run.parts() + clamp("tap-clip-1", "Wall-standoff riser P-clip", t.TAP_PIPE_OD, (x, yd, z), (x, 0, z), side=(1, 0, 0))

`bend` is the centerline radius a corner is asked for: a fitting's center to its socket bottom, or a cable's least radius. A corner
without the room for it is drawn tighter and listed by tight().
"""
import math
from dataclasses import dataclass, field

import bought
import kernel as K
import tbs_constants as t
from part import PLY, Part
from clip_rule import PIPE_LEAN

FLEX = "#FFD500"                                              # bright yellow, so a hose stands out from its line

sub = lambda a, b: tuple(p - q for p, q in zip(a, b))                             # noqa: E731
go = lambda p, d, s: tuple(a + b * s for a, b in zip(p, d))                       # noqa: E731
dot = lambda a, b: sum(p * q for p, q in zip(a, b))                               # noqa: E731
unit = lambda a: go((0, 0, 0), a, 1 / math.hypot(*a))                             # noqa: E731
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])     # noqa: E731


@dataclass
class Route:
    key: str
    name: str
    pts: list
    od: float
    reg: str                      # parts.py key of the pipe, hose or cable
    color: str
    bend: float = 0               # 0 = one outside diameter
    fitting: str = ""             # parts.py key of the elbow at each corner; without one the line itself bends
    tag: str = ""
    hub: tuple = (0, 0)           # how far the fitting at each end, whose socket holds it, reaches along the line
    _pieces: list = field(default=None, repr=False)

    def pieces(self):
        """[("leg", start, end) | ("bend", start, center, normal, degrees, radius)] in order along the line."""
        if self._pieces is None:
            self._pieces = self._lay()
        return self._pieces

    def _lay(self):
        ask, v = self.bend or self.od, []
        for p in self.pts:
            p = tuple(map(float, p))
            if not v or math.dist(p, v[-1]) > 1e-6:
                v.append(p)
        out, at = [], v[0]
        for i in range(1, len(v) - 1):
            d, e = unit(sub(v[i], v[i - 1])), unit(sub(v[i + 1], v[i]))
            turn = math.acos(max(-1, min(1, dot(d, e))))
            if turn < 1e-3:
                continue
            if turn < PIPE_LEAN:                              # the pipe itself gives this much: no fitting
                out.append(("leg", at, v[i]))
                at = v[i]
                continue
            last = i + 2 == len(v)
            # two corners sharing a leg take half of it each; one that ends the line may use the whole leg
            run = min(ask * math.tan(turn / 2), math.dist(v[i], at), math.dist(v[i], v[i + 1]) * (1 if last else 0.5))
            r = run / math.tan(turn / 2)
            a = go(v[i], d, -run)
            inward = unit(sub(e, go((0, 0, 0), d, dot(e, d))))
            if math.dist(a, at) > 0.5:
                out.append(("leg", at, a))
            out.append(("bend", a, go(a, inward, r), unit(cross(d, e)), math.degrees(turn), r))
            at = go(v[i], e, run)
        if math.dist(at, v[-1]) > 0.5:
            out.append(("leg", at, v[-1]))
        return out

    def tight(self):
        """[(corner center, radius)] of the bends drawn tighter than asked for."""
        return [(q[2], q[5]) for q in self.pieces() if q[0] == "bend" and q[5] < (self.bend or self.od) - 0.05]

    def parts(self):
        out, n = [], 0
        for q in self.pieces():
            n += 1
            r = self.od / 2
            if q[0] == "leg":
                d = sub(q[2], q[1])
                body, name, reg = K.rod(q[1], unit(d), r, math.hypot(*d)), self.name, self.reg
            else:
                body = K.bend(q[1], q[2], q[3], r, q[4]) if q[5] > r else K.ball(go(q[1], sub(q[2], q[1]), 0.3), r)     # tighter than its own radius: a mitered corner
                name, reg = self.name + " elbow", self.fitting or self.reg
            out.append(Part(f"{self.key}-{n}", name, body, None, reg, self.color, make="bought", plain=True, tag=self.tag, line=self))
        return out


def clamp_radius(od):
    """Outside radius of the loop of the clamp for a line of this diameter."""
    c = bought.clamp_for(od)
    return (od + c["H"] - c["ID"]) / 2


def clamp(key, name, od, at, back, side, foot=40.0, block=True):
    """The cushioned loop clamp at the point `at` of a line of diameter `od`, and what it stands on: a ply block, or one or two nylon washers on
    its screw where the gap is too thin for ply. `back` = a point of the face behind the line; `side` = the way the clamp's tab points. Without `block`, a
    neighbor's block carries it."""
    away = unit(sub(at, back))
    along = cross(unit(side), away)
    c = bought.clamp_for(od)
    gap, w, out = math.dist(at, back) - clamp_radius(od), t.WASHER_90295A218, []
    if gap > 2 * w["T_MAX"] and not block:
        pass
    elif gap > 2 * w["T_MAX"]:
        reach = max(foot / 2, c["HOLE_C"] + c["HOLE"] / 2 + 4)      # past the screw hole
        a = go(go(back, side, -foot / 2), along, -foot / 2)
        b = go(go(go(a, side, foot / 2 + reach), along, foot), away, gap)
        lo = [min(p, q) for p, q in zip(a, b)]
        block = name + " shim block (ply offcut)"
        out.append(Part(key + "-block" if key else block, block, K.box(*lo, *(abs(p - q) for p, q in zip(a, b))), "plywood", "", PLY))
    elif gap > 0.5:
        n = 1 if gap <= w["T_MAX"] + 0.5 else 2
        for k in range(n):
            washer = f"{name} spacer washer {k + 1} (nylon, 90295A218)"
            out.append(Part(f"{key}-washer-{k + 1}" if key else washer, washer, K.rod(go(go(back, side, c["HOLE_C"]), away, k * gap / n), away, w["OD"] / 2, gap / n), None,
                            "clip-spacer-washer", "#EDE8DA", make="bought", plain=True))
    return out + bought.put("pipe-support-clips", key, name, at, x=side, y=away, od=od)


BAND = 60                                                    # length of a colored band on a hose or pipe that carries either water


def coil(name, pts, r, reg, color, stripe=None):
    """A coiled cord or hose of radius r: on every leg a helix between two straight ends, in short straight pieces; `stripe` = the color of every
    second half turn, and of every second BAND of its straight ends. A part's key is its name."""
    radius, pitch, per_turn, out = 5.6 * r, 18.0 * r, 8, []

    def piece(a, b, k=0):
        out.append(Part(name, name, K.rod(a, unit(sub(b, a)), r, math.dist(a, b)), None, reg, stripe if stripe and k // (per_turn // 2) % 2 else color, make="bought", plain=True))

    def straight(a, b):
        n = max(1, round(math.dist(a, b) / BAND)) if stripe else 1
        at = [go(a, unit(sub(b, a)), math.dist(a, b) * k / n) for k in range(n + 1)]
        for k in range(n):
            piece(at[k], at[k + 1], k * (per_turn // 2))

    for a, b in zip(pts, pts[1:]):
        n, d = math.dist(a, b), unit(sub(b, a))
        end = min(max(0.10 * n, 3.0 * r), 0.30 * n)
        p, length = go(a, d, end), n - 2 * end
        straight(a, p)
        if length > pitch / 2:
            u = unit(cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
            w, steps, last = cross(d, u), max(8, round(length / pitch * per_turn)), p
            for k in range(1, steps + 1):
                q = 2 * math.pi * length / pitch * k / steps
                at = go(go(go(p, d, length * k / steps), u, radius * math.cos(q)), w, radius * math.sin(q))
                piece(last, at, k - 1)
                last = at
            p = go(p, d, length)
            piece(last, p)
        straight(p, b)
    return out
