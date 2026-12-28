# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hose_def.py — the hoses at every pump, tank, filter, tap and tote cap: 5/8in bore clear PVC with a steel wire inside, pushed on a barb at each
end and clamped, led between the two in smooth curves.

    a = swivel("P-01 suction hose", port, FAR, DOWN)                              # a pump's elbow with its barb: an End
    b = threaded("BV-01", face, DOWN)                                             # a barb screwed into a valve or an adapter
    parts += hose("P-01 suction hose (BV-01 -> pump)", a, b, [((x, yd, z), way)])

A hose may pass through points of its own, each with the way it runs there. Between two ends it takes the curve with the widest bend that room allows.
Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import functools
import math
from dataclasses import dataclass

import numpy as np

import bought
import kernel as K
import tbs_constants as t
from part import Part
from route import FLEX, Route, go, unit

SIZE, M91, F98, NUT = t.HOSE_163, t.BARB_K91, t.BARB_K98, t.SWIVEL_ASSUMED
R, ENOUGH, STEPS = SIZE["OD"] / 2, 75.0, 48                   # past ENOUGH mm of bend radius the shorter curve is the better one
UP = (0, 0, 1)

back = lambda d: tuple(-q for q in d)                                             # noqa: E731
beside = lambda d: (0, 1, 0) if abs(d[2]) > 0.9 else UP                           # noqa: E731 — a way square to d, for d upright or level


@dataclass
class End:
    parts: list
    root: tuple                   # where the hose stops, at the barb's root
    way: tuple                    # the way it leaves


def threaded(label, face, way):
    """A male barb screwed into the port whose face is at `face`."""
    return End(bought.put("ibc-flex-barb-m", None, f"{label} hose barb", face, x=beside(way), z=way), go(face, way, M91["HEX_T"]), way)


def on_thread(label, tip, way):
    """A female barb screwed onto the male thread that ends at `tip`."""
    root = go(tip, way, F98["L"] - F98["BARB_L"] - F98["THR_ENG"])
    return End(bought.put("ibc-flex-barb-f", None, f"{label} hose barb", tip, x=beside(way), z=way), root, way)


def swivel(label, tip, out, way):
    """The pump maker's elbow on a port's thread that ends at `tip`, with its barb looking along `way`."""
    c = go(tip, out, NUT["C"])
    e = on_thread(label, go(c, way, NUT["LEG"] + F98["THR_ENG"]), way)
    return End(bought.put("pump-swivel-elbow", None, f"{label} swivel elbow", c, x=way, z=back(out)) + e.parts, e.root, way)


def swivel_in(label, face, out, way):
    """The same elbow the other way about, its thread in the port at `face`: → (parts, the mouth of its nut, which looks along `way`)."""
    c = go(face, out, NUT["LEG"])
    return bought.put("pump-swivel-elbow", None, f"{label} swivel elbow", c, x=back(out), z=way), go(c, way, 2 * NUT["C"])


def on_cap(label, port, way):
    """The threaded elbow in the bushing of a tote cap's port (x, yd, the bushing's top), with its barb."""
    e = threaded(label, go(go(port, UP, t.EL90_STREET_UP), way, t.EL90_STREET_NPT["H1"]), way)
    return End(bought.put("cap-street-elbow", None, f"{label} elbow", port, x=way, z=UP) + e.parts, e.root, way)


@functools.cache
def curve(p, d, q, e):
    """→ (the cubic curve from p, leaving along d, to q, reached against e; its least bend radius; its length)."""
    p, d, q, e = (np.array(w, float) for w in (p, d, q, e))
    far = np.linalg.norm(q - p)
    h = far * np.arange(4, 30) / 20
    h0, h1 = (w.reshape(-1, 1, 1) for w in np.meshgrid(h, h, indexing="ij"))
    u = np.linspace(0, 1, STEPS + 1).reshape(1, -1, 1)
    b, c = p + d * h0, q + e * h1
    at = (1 - u) ** 3 * p + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * q
    v = 3 * ((1 - u) ** 2 * (b - p) + 2 * u * (1 - u) * (c - b) + u * u * (q - c))
    a = 6 * ((1 - u) * (c - 2 * b + p) + u * (q - 2 * c + b))
    radius = (np.linalg.norm(v, axis=2) ** 3 / np.maximum(np.linalg.norm(np.cross(v, a), axis=2), 1e-6)).min(axis=1)
    length = np.linalg.norm(np.diff(at, axis=1), axis=2).sum(axis=1)
    k = np.lexsort((length, -np.minimum(radius, ENOUGH).round(3)))[0]
    return tuple(tuple(map(float, w)) for w in (p, b[k, 0], c[k, 0], q)), float(radius[k]), float(length[k])


@dataclass
class Hose(Route):
    """The line line_check.py reads: no straights, and the tightest bend with its place."""
    tightest: tuple = ()
    length: float = 0

    def _lay(self):
        at, radius = self.tightest
        return [("bend", at, at, None, 0, radius)]


def hose(name, a, b, via=()):
    """The hose from End a to End b through the points `via` [(point, the way it runs there)], with both ends' fittings and clamps."""
    short, on = name.split(" (")[0], M91["BARB_L"]
    ends = [(go(e.root, e.way, on), e.way) for e in (a, b)]
    spots = [ends[0], *(w for p, d in via for w in ((p, back(d)), (p, d))), ends[1]]
    laid = [curve(*spots[i], *spots[i + 1]) for i in range(0, len(spots), 2)]
    tight = min(laid, key=lambda c: c[1])
    mid = lambda u: tuple((1 - u) ** 3 * i + 3 * u * (1 - u) ** 2 * j + 3 * u * u * (1 - u) * k + u ** 3 * m for i, j, k, m in zip(*tight[0]))
    line = Hose(name, name, [a.root, *(p for p, _ in via), b.root], SIZE["OD"], "water-hose", FLEX, bend=SIZE["BEND"], tightest=(mid(0.5), tight[1]), length=sum(c[2] for c in laid) + 2 * on)
    thick, hollow = t.HOSE_ON_BARB_D / 2, M91["D_BARB"] / 2
    body = K.cut(K.join(K.tube([c for c, *_ in laid], R), *(K.rod(e.root, e.way, thick, on) for e in (a, b))), *(K.rod(go(e.root, e.way, -1), e.way, hollow, on + 1) for e in (a, b)))
    clamps = [p for e in (a, b) for p in bought.put("pump-flex-clamp", None, f"{short} clamp", e.root, x=beside(e.way), z=e.way)]
    return a.parts + b.parts + clamps + [Part(name, name, body, None, "water-hose", FLEX, make="bought", plain=True, line=line)]
