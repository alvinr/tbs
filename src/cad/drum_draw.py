# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_draw.py — the light trap's own views: sections on planes through the drum axis, which no container axis gives.
Everything else its sheets use is sheet.py's."""
import math

import drum_def as D
import kernel as K
import sheet as S
import tbs_constants as t
from sheet import FONT, GLUE, TITLE, WELD, symbol                           # noqa: F401  (the sheets read these here)
from tbs_constants import C_CL

BACKING, BRISTLE = "#8A8F98", "#1A1A1A"
NEAR = 9                                                 # a fastener this close to the cut (deg) is turned into it


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 13, "REVOLVING LIGHT-TRAP", "TBS-001 · Revolving Light-Trap"
    TIP_KEEP = {(8, "TOP AXLE BEAM"): "inside the hollow beam", (8, "BOTTOM AXLE BEAM"): "inside the hollow beam", (8, "SPRING"): "between two coils",
                (10, "A"): "inside the detail circle", (10, "B"): "inside the detail circle", (10, "SKF 6215"): "the white ball",
                (10, "RUNNING GAP"): "it names the gap"}
    NEST_KEEP = {(1, "663.6mm (cap inner edge → grip CL)", "13 1/16in (331mm) handle"): "signed off this way: on the owner's list",
                 (5, "38.7mm RING H", "30mm SHAFT L"): "signed off this way: on the owner's list"}

    def view(self, x, y, w, h, scale, x0, z0, title=None, hatch=True):
        return View(self, x, y, w, h, scale, x0, z0, title, hatch)


class View(S.View):
    def brush(self, p, loops, u):
        """Strip brush in section: solid backing, then the bristles as strokes along u, the way out from the drum axis."""
        s, n = zip(*((x * u[0] + z * u[1], z * u[0] - x * u[1]) for x, z in loops[0]))
        P = lambda a, b: (a * u[0] - b * u[1], a * u[1] + b * u[0])
        tip = [b for a, b in zip(s, n) if a > max(s) - 0.5]
        self.face(p, [[P(min(s), min(n)), P(D.BRUSH_R, min(n)), P(D.BRUSH_R, max(n)), P(min(s), max(n))]], color=BACKING)
        k = max(2, round((max(tip) - min(tip)) * self.k / 1.1))
        for i in range(k + 1):
            b = min(tip) + (max(tip) - min(tip)) * i / k
            q = [P(D.BRUSH_R, b), P(max(s), b)]
            self.line(*zip(*q), color=BRISTLE, lw=0.7, zorder=5)

    def cut(self, az, only=None, skip=(), fasteners=True, off=0, **k):
        """Vertical section on the plane through the drum axis at angle az: right of the axis is az, left is az + 180."""
        got = set()
        for p in self.s.parts:
            if only and not any(p.key.startswith(q) for q in only) or any(p.key.startswith(q) for q in skip):
                continue
            for loops in K.section(p.solid, az, off):
                got.add((p.key, sum(q[0] for q in loops[0]) > 0))
                got |= {(p.key, True), (p.key, False)} if min(q[0] for q in loops[0]) < 0 < max(q[0] for q in loops[0]) else set()
                if p.key.startswith("bearing"):
                    continue
                if p.key.startswith("brush"):
                    self.brush(p, loops, (1 if loops[0][0][0] > 0 else -1, 0))
                    continue
                self.face(p, loops, **k)
            if p.key.startswith("bearing"):
                self.bearing(p)
        if fasteners:
            self.pins(az, got, only)

    def pins(self, az, got, only=None):
        """Fasteners in the cut: of each pattern's row, the one nearest the plane, turned into it when close."""
        best = {}
        for j in self.s.js:
            on_axis = math.hypot(*j.at[:2]) < 1
            for sg in (1, -1):
                off = 0 if on_axis else abs((j.az - az - (0 if sg > 0 else 180) + 180) % 360 - 180)
                row = (j.name, round(j.at[2]), round(math.hypot(*j.at[:2])), sg)
                if off <= NEAR and all((k, sg > 0) in got for k in j.through) and off < best.get(row, (99,))[0] and not (on_axis and sg < 0):
                    best[row] = (off, j)
        for (_, _, _, sg), (off, j) in best.items():
            a = math.radians(j.az)
            p = (sg * math.hypot(*j.at[:2]), j.at[2])
            if not (self.x0 - 12 < p[0] < self.x1 + 12 and self.z0 - 60 < p[1] < self.z1 + 60):
                continue
            symbol(self, j, p, (sg * (j.d[0] * math.cos(a) + j.d[1] * math.sin(a)), j.d[2]))
            if off > 0.3:
                self.turned.add(j.name)

    def level(self, z, only=None, skip=(), fasteners=True, page=0, turn=0, **k):
        """Horizontal section at height z, seen from above, the page rotated by `page` and the drum turned by `turn`."""
        for p in self.s.parts:
            if only and not any(p.key.startswith(q) for q in only) or any(p.key.startswith(q) for q in skip):
                continue
            a = page + (turn if p.moves else 0)
            body = K.spin(p.solid, a) if a else p.solid
            for loops in K.section_level(body, z):
                if p.key.startswith("brush") and self.k > 0.5:
                    az = math.radians(D.wiper_degs()[int(p.key[-1])] + a)
                    self.brush(p, loops, (math.cos(az), math.sin(az)))
                    continue
                self.face(p, loops, **k)
        if fasteners:
            for j in self.s.js:
                a = math.radians(page + (turn if j.moves else 0))
                c, q = math.cos(a), math.sin(a)
                if abs(j.at[2] - z) < 0.6 and abs(j.d[2]) < 0.1 and (not only or any(k2.startswith(o) for k2 in j.through for o in only)):
                    symbol(self, j, (j.at[0] * c - j.at[1] * q, j.at[0] * q + j.at[1] * c), (j.d[0] * c - j.d[1] * q, j.d[0] * q + j.d[1] * c))

    def ghost(self, key, az, dx=0, color=C_CL, lw=0.9, zorder=12):
        """Outline of a part behind the section plane: its own section at az, shifted by dx, dashed."""
        for loops in K.section(self.s.by[key].solid, az):
            for q in loops:
                self.poly([(a + dx, b) for a, b in q], fc="none", ec=color, lw=lw, ls=(0, (3, 2)), zorder=zorder)

    def beyond(self, key, plane, color=None, zorder=3, lw=0.8):
        """Silhouette of a straight stock member seen square-on: plane 'yz' (elevation) or 'xy' (plan)."""
        p = self.s.by[key]
        lo, hi = K.bounds(p.solid)
        a, b = (1, 2) if plane == "yz" else (0, 1)
        self.rect(lo[a], lo[b], hi[a] - lo[a], hi[b] - lo[b], fc=color or p.color, lw=lw, zorder=zorder)

    def bearing(self, p):
        """Sealed deep-groove bearing in section: races, ball, seals. The solid is its datasheet envelope."""
        (_, _, z0), (r1, _, z1) = K.bounds(p.solid)
        r0, m, w = t.LT_BRG_BORE / 2, (z0 + z1) / 2, 7.5
        for g in (1, -1):
            for a in (r0, r1 - w):
                self.rect(min(g * a, g * (a + w)), z0, w, z1 - z0, fc=D.ST, zorder=6, hatch="////" if self.hatch else None)
            self.rect(min(g * (r0 + w), g * (r1 - w)), z0, r1 - r0 - 2 * w, z1 - z0, fc="white", lw=0.4, zorder=5.5)
            self.circle(g * (r0 + r1) / 2, m, 8, fill=True, fc="white", zorder=7)
            for z in (z0 + 1.2, z1 - 1.2):
                self.line([g * (r0 + w), g * (r1 - w)], [z, z], color="#1A1A1A", lw=1.6, zorder=6)
