# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""webmodel.py — a 3D model for the viewer, put together from definitions alone: components on their tags, scenes, labels, and the
click motions of the parts that move.

    m = Model("Walkway Model", ["Container", "Walkways", …])
    m.add("Left Walkway Support", "Left Support", parts, joints, D.RHO)
    m.scene("Overview", tags, eye, at)
    m.label((x, yd, z), "LEFT SUPPORT", (dx, dyd, dz), "Labels")
    return m.done()                                          # → (parts, nodes, scenes, labels, info), the form viewer.pack() takes

A definition's part or joint takes its place by the component it is added to, so a scene shows what its tags say and nothing else.
"""
import math
import re

import assembly as A
import kernel as K
from part import Part

IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
LEADER, LEADER_MAX = 0.6, 400                                # a label's offset is drawn at this scale, no longer than this
ARROW = "#E02828"
NEUTRAL = (190, 190, 195)                                    # the gray that context fades toward
rgb = lambda h: tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))                     # noqa: E731


def turn_arrow(key, name, at, up, start, toward, h, r, both=False):
    """A see-through arrow showing which way a quarter-turn lever swings: an arc of radius r about the axis `up` through `at`, h along
    it, from the lever's rest direction `start` to the direction `toward`; `both` puts a head on each end."""
    w, thick, head, n = 3.0, 1.5, 0.32, 12                   # band width, thickness, arrowhead angle (rad)
    a0, a1 = (head if both else 0.08), math.pi / 2 - head
    arc = lambda q, sweep: [(q, a) for a in sweep]           # noqa: E731
    out = arc(r + w / 2, [a0 + (a1 - a0) * k / n for k in range(n + 1)])
    back = arc(r - w / 2, [a1 - (a1 - a0) * k / n for k in range(n + 1)])
    pts = out + [(r + 2.2 * w, a1), (r, math.pi / 2), (r - 2.2 * w, a1)] + back + ([(r - 2.2 * w, a0), (r, 0), (r + 2.2 * w, a0)] if both else [])
    place = lambda q, a: tuple(c + h * u + q * (math.cos(a) * s + math.sin(a) * v) for c, u, s, v in zip(at, up, start, toward))     # noqa: E731
    return Part(key, name + " handle turn arrow (ghost)", K.bar([place(*p) for p in pts], tuple(thick * u for u in up)), None, "", ARROW, make="ghost", alpha=0.18)


class Model:
    def __init__(self, title, tags):
        self.title, self.tags = title, tags
        self.parts, self.nodes, self.scenes, self.labels = [], [], {}, []

    def hinge(self, comp, at, dc, parent=None, turn=0):
        """A component that moves on a click, its parts drawn from their own hinge point; `at` is that point (in the parent's frame) and
        `dc` its drive: _name, a value, a _rot?_formula, and onclick = ANIMATE("value", from, to) on the part that is clicked; `turn` = how far
        it stands turned about the vertical at rest (°)."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        up = next((k for k, n in enumerate(self.nodes) if n["name"] == parent), None)
        self.nodes.append({"name": comp, "parent": up, "T": [[c, -s, 0, at[0]], [s, c, 0, at[1]], [0, 0, 1, at[2]]], "shift": IDENT, "dc": dc})

    def add(self, comp, tag, parts, joints=(), rho=None, paint=None, alpha=1.0, top=None, faint=None, also=None, bolts=None):
        """One component on one tag. `paint` = {definition color: color in 3D}; `alpha` makes all of it see-through; `top` = the component
        it belongs to, for a part of a moving one; `faint` = (how far toward gray, alpha[, the gray]) for what only stands round the subject; `also` =
        {second tag: a pattern}: the parts whose name fits show only while both tags do; `bolts` = one color for all its fasteners."""
        at = next((k for k, n in enumerate(self.nodes) if n["name"] == comp), None)
        if at is None:
            self.nodes.append({"name": comp, "parent": None, "T": IDENT, "shift": IDENT, "dc": {}})
            at = len(self.nodes) - 1
        base = {"top": top or comp, "node": at}
        gray, alpha, neutral = (*(faint or (0, alpha)), NEUTRAL)[:3]
        color = lambda h: tuple(round(c * (1 - gray) + n * gray) for c, n in zip(rgb(h), neutral))          # noqa: E731
        tags = lambda name: [tag, *(q for q, names in (also or {}).items() if re.match(names, name))]       # noqa: E731
        for p in parts:
            kg = f" · {p.mat} · {K.volume(p.solid) * 1e-9 * rho[p.mat]:.2f}kg" if p.mat and rho and p.make == "made" else ""
            self.parts.append(base | {"name": p.name, "comp": (p.reg or comp) + kg, "rgb": color((paint or {}).get(p.color, p.color)), "alpha": min(alpha, p.alpha), "solid": p.solid, "tags": tags(p.name), "own": p.own})
        for j in joints:
            self.parts.append(base | {"name": f"{j.name}: {j.spec}", "comp": j.reg, "rgb": color(bolts or j.cat.get("color", "#B9BDC4")), "alpha": alpha, "solid": j.solid, "tags": tags(j.name), "own": j.own})

    def bounds(self, comp=None):
        b = [K.bounds(p["solid"]) for p in self.parts if comp in (None, p["top"])]
        return [min(q[0][i] for q in b) for i in range(3)], [max(q[1][i] for q in b) for i in range(3)]

    def iso(self, d=(-0.55, -0.7, 0.45), far=1.4):
        """→ (eye, at): the whole model seen from the direction d, `far` of its diagonals away."""
        lo, hi = self.bounds()
        at = [(a + b) / 2 for a, b in zip(lo, hi)]
        k = far * math.dist(lo, hi) / math.hypot(*d)
        return [c + k * q for c, q in zip(at, d)], at

    def scene(self, name, on, eye, at, fov=35.0, **k):
        self.scenes[name] = {"on": list(on), "eye": eye, "at": at, "up": [0.0, 0.0, 1.0], "fov": fov, **k}

    def label(self, at, text, lead, tag, full=False):
        k = 1 if full else min(LEADER, LEADER_MAX / math.hypot(*lead))
        self.labels.append([*at, *(k * v for v in lead), text, tag, None])

    def top_of(self, comp):
        """The point of a component under the middle of its box: where a label on the whole component lands."""
        (x0, y0, _), (x1, y1, z1) = self.bounds(comp)
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        down = [q for p in self.parts if p["top"] == comp for pair in K.along(p["solid"], (x, y, z1 + 1), (0, 0, -1), z1 + 1000) for q in pair]
        if not down:
            raise ValueError(f"nothing of {comp} under its middle: give the label a point")
        return x, y, z1 + 1 - min(down)

    def middle_of(self, name, high=False):
        """The middle of the first part whose name starts with `name`, or of the highest."""
        named = [p for p in self.parts if p["name"].startswith(name)]
        p = max(named, key=lambda p: K.bounds(p["solid"])[1][2]) if high else named[0]
        at = [(a + b) / 2 for a, b in zip(*K.bounds(p["solid"]))]
        return tuple(sum(u * v for u, v in zip(r, at)) + r[3] for r in A.world(self.nodes, p["node"]))

    def done(self, first=None):
        unknown = {q for s in self.scenes.values() for q in s["on"]} - set(self.tags)
        if unknown:
            raise RuntimeError(f"scenes name tags that do not exist: {unknown}")
        return self.parts, self.nodes, self.scenes, self.labels, {"title": self.title, "scene": first or next(iter(self.scenes)), "tags": self.tags}


def pick(P, J, keys, names=None):
    """The parts whose key matches `keys`, and the joints that go in from one of them or whose name matches `names`."""
    got = [p for p in P if re.match(keys, p.key)]
    held = {p.key for p in got}
    return got, [j for j in J if j.through and j.through[0] in held or names and re.match(names, j.name)]
