# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_draw.py — what the hinged panel's sheets share: the built panel, plans with the door at the foot of the page, the
strip brush, slotted-hole and weld marks, and the fan and louvre that hang on the band."""
import functools
import math

import borrow                                                               # noqa: F401  (first: it installs the recorder)
import generate_lighttrap_model as LT
import kernel as K
import panel_def as D
import sheet as S
import tbs_constants as t
from part import Part
from sheet import TITLE, WELD                                               # noqa: F401  (the sheets read these here)
from tbs_constants import C_CL, C_DIM, C_OUT                                # noqa: F401
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock, fmt_tube      # noqa: F401

# plans laid across the page: from above with the darkroom at the top 
S.LOOK |= {"deck": (1, -1, 0, 1, 2, -1), "turned": (0, -1, 1, -1, 2, -1), "aside": (1, 1, 0, -1, 2, -1)}
EXT, INT, RED, WARN = "#5060A0", "#407040", "#A03020", "#C06000"
HIDE = ("ctx-", "df-", "w-df", "Header", "bn-back", "bn-sleeve")
BACKING, BRISTLE = "#8A8F98", "#1A1A1A"
RHS2 = fmt_tube(t.BRACE_RHS, t.BRACE_RHS, t.LT_FRAME_T)
r1 = lambda v: fmt_mm(round(v, 1))


@functools.lru_cache(2)
def built(drum=False):
    return D.build(with_drum=drum)


def fan():
    """Fan B with its louvre, adapter plate and duct, as the 3D model draws them."""
    return [Part("fn-" + q.key, q.name, q.solid, q.mat, q.reg, q.color, make="context", alpha=q.alpha, plain=True) for q in borrow.parts(LT.fan_b(), make="context")]


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 20, "HINGED LIGHT-TRAP PANEL", "TBS-001 · Hinged Light-Trap Panel"

    def __init__(self, n, subtitle, scale_note, drum=False, extra=(), **k):
        P, J = built(drum)
        super().__init__(n, subtitle, f"{scale_note} · ALL DIMS IN mm", [*P, *extra], J, **k)

    def view(self, x, y, w, h, scale, x0, z0, title=None, hatch=True, look="far"):
        return View(self, x, y, w, h, scale, x0, z0, title, hatch, look)


class View(S.View):
    def face(self, p, loops, **k):
        """Seals and rubber read solid; a strip brush as strokes in its backing."""
        if p.key != "ap-brush":
            return super().face(p, loops, **k)
        us, vs = zip(*(q for loop in loops for q in loop))
        n = max(2, round((max(us) - min(us)) * self.k / 0.45))
        for i in range(n + 1):
            u = min(us) + (max(us) - min(us)) * i / n
            self.line([u, u], [min(vs), max(vs)], color=BRISTLE, lw=0.7, zorder=5)

    def turned_part(self, key, deg, z, **k):
        """Section of a part at height z in a plan, the part swung by deg about the pivot."""
        h, _, v, _, _, _ = self.look
        p = self.s.by[key]
        for loops in K.slice(p.solid, 2, z, 0, 1):
            for n, q in enumerate(loops):
                q = [swung(*c, deg) for c in q]
                self.poly([(c[h], c[v]) for c in q], **({"fc": "white" if n else p.color, "lw": 1.0} | k))

    def pin(self, *names, at, pull=20):
        """The named fasteners within `pull` of the cut, whole, whatever their exact place along the run."""
        h, _, v, _, n, _ = self.look
        for j in self.s.js:
            if j.name in names and abs(j.at[n] - at) <= pull:
                S.symbol(self, j, (j.at[h], j.at[v]), (j.d[h], j.d[v]))

    def bristles(self, z0, z1, a, b, pitch=1.6):
        """Strip brush from the side: strokes across its run, broken where the view leaves off."""
        n = round((b - a) * self.k / pitch)
        for i in range(n + 1):
            u = a + (b - a) * i / n
            self.line([u, u], [z0, z1], color=BRISTLE, lw=0.35, zorder=5)

    def bands(self, *zones):
        """Tinted ground: (across a, across b, up a, up b, tint)."""
        for a, b, c, d, tint in zones:
            self.rect(a, c, b - a, d - c, fc=tint, ec="none", zorder=0)

    def ghost(self, key, color="#777777", lw=0.7, ls=(0, (4, 2.5)), at=None, turn=0, zorder=9):
        """Outline of a section elsewhere, dashed; `turn` swings it about the pivot."""
        h, _, v, _, n, _ = self.look
        for p in self.s.parts:
            if p.key.startswith(key):
                lo, hi = K.bounds(p.solid)
                for loops in K.slice(p.solid, n, (lo[n] + hi[n]) / 2 if at is None else at, h, v):
                    for q in loops:
                        q = [swung(*a, turn) for a in q] if turn else q
                        self.poly(q, fc="none", ec=color, lw=lw, ls=ls, zorder=zorder)


def swung(x, y, deg):
    """Plan point of the leaf (X, Yd) with the panel swung by deg about the pivot."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return t.PIVOT_X + (x - t.PIVOT_X) * c - (y - t.PIVOT_YD) * s, t.PIVOT_YD + (x - t.PIVOT_X) * s + (y - t.PIVOT_YD) * c


def arrow(v, a, b, color="#C07000", lw=1.8, **k):
    v.ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, **k), zorder=20, annotation_clip=False)


def neighbors(ruby, prefix):
    """A neighbor system's parts as its own 3D builder draws them, keys under `prefix`."""
    return [Part(prefix + q.key, q.name, q.solid, q.mat or "steel", q.reg, q.color, make="context", plain=True) for q in borrow.parts(ruby, make="context")]
