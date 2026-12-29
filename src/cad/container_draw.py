# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_draw.py — what the whole-container drawings share: the parts worth drawing, zone bands, legends, labels on things."""
import re

import container_all as A
import container_def as C
import kernel as K
import sheet as S
import tbs_constants as t
from tbs_constants import C_DIM
from tbs_drawing import fmt_mm

S.FINENESS[:] = [0.5, 0.35]
L, W, H = C.L, C.W, C.H
LEFT, OPT, RIGHT = "#805000", "#006000", "#004080"                          # the three zones, as text
TINT = {LEFT: "#FFF0E0", OPT: "#E6F6E6", RIGHT: "#E0EAFF"}
RED, RAILC, CONE, GREEN = "#CC2020", "#3060A0", "#2F78B8", "#1A7D32"
BLUE, BROWN, WASTE = "#2D6DB5", "#6B4A2D", "#777777"                         # the totes, as the models color them
PH = f"Ø{t.PH_D}mm"
WHITE = dict(bbox=dict(fc="white", ec="none", pad=1.0))
OUTSIDE = ("Solar Array/", "Image Cone/", "Optical Cone/")                  # stands in front of the doors · the image and its rays
LOOKS = {"Muslin": "#E4ECF4", "ACM backing": "#B8D4E8", "Depth rail": None, "Rail lip": None}
RUN = re.compile(r"elbow|hose|cord|cable|wire|line|supply|ground|loop|trunk", re.I)     # one long run built from short pieces
FITTING = re.compile(r"clamp|clip|screw|stud|nut|bolt|washer|rivet|tie|strap|lug|gland|anchor", re.I)


def contents(small=40):
    """The assembled parts worth drawing at a scale of about 1:15. A run of hose or wire keeps its short pieces, or it shows gaps."""
    out = []
    for p in A.contents():
        run = RUN.search(p.name) and not FITTING.search(p.name)
        if p.key.startswith(OUTSIDE) or not run and max(b - a for a, b in zip(*K.bounds(p.solid))) < small:
            continue
        if p.alpha <= 0.35:                                  # what the 3D view shows see-through is left off, so that the gear behind it shows
            p.alpha = 0.3
        for q, color in LOOKS.items():
            if p.name.startswith(q):
                p.alpha, p.color = 1.0, color or p.color
        out.append(p)
    return out


class Sheet(S.Sheet):
    def __init__(self, n, of, title, doc, subtitle, scale, parts, js, number="TBS-001", **k):
        self.SHEETS, self.TITLE, self.DOC = of, title, f"{number} · {doc}"
        super().__init__(n, subtitle, scale, parts, js, **k)


def zones(v, py, name=("LEFT END ZONE", "OPTICAL ZONE", "RIGHT END ZONE"), extra=("", "", ""), h=7):
    """The three zones as a tinted band on the paper line py, their borders dashed through the view."""
    a, b = t.ZONE_L_END, t.ZONE_R_START
    lo, hi = v.Z(py), v.Z(py + h)
    for x0, x1, c in ((0, a, LEFT), (a, b, OPT), (b, L, RIGHT)):
        q = v.ax.add_patch(S.Rectangle((x0, lo), x1 - x0, hi - lo, fc=TINT[c], ec=C_DIM, lw=0.5, zorder=3))
        q.set_clip_on(False)
    for x in (a, b):
        v.line([x, x], [0, lo], clip=False, color="#404040", lw=0.9, ls=(0, (6, 4)), zorder=9)
    flat = v.sx > 0
    for x, c, n, e, (p, q) in zip((a, (a + b) / 2, (b + L) / 2), (LEFT, OPT, RIGHT), name, extra, ((0, a), (a, b), (b, L))):
        s = f"{n} {e}  X={p}–{fmt_mm(q)}".replace("  X", " X" if not e else "  X")
        if c == LEFT:                                                       # too narrow for its name: written beside the band
            v.text(-40, (lo + hi) / 2, s, fs=6.2, color=c, bold=True, ha="right" if flat else "left")
        else:
            v.text(x, (lo + hi) / 2, s, fs=6.2, color=c, bold=True)


def legend(s, x, y, items, cols=4, w=None, pitch=6):
    """Color swatches with their names, filled down the columns from (x, y)."""
    w = w or (s.w - 2 * x) / cols
    s.text(x, y + 2, "LEGEND", bold=True, fs=8, va="bottom")
    n = -(-len(items) // cols)
    for i, (c, name) in enumerate(items):
        a, b = x + (i // n) * w, y - 5 - (i % n) * pitch
        s.ax.add_patch(S.Rectangle((a, b), 7, 3.6, fc=c, ec="#1A1A1A", lw=0.6, zorder=20))
        s.text(a + 9, b + 1.8, name, fs=6.4, va="center")
    return y - 5 - n * pitch


def chip(v, x, z, text, fc, fs=6.6, color="white"):
    """A name on the thing itself, on its own color."""
    v.text(x, z, text, fs=fs, color=color, bold=True, bbox=dict(fc=fc, ec="none", pad=1.5))


def cone_top(yd):
    """Image cone at a distance from the wall: (X from, X to, Z from, Z to)."""
    f = (yd - t.PH_INBOARD) / (t.FP_Y - t.PH_INBOARD)
    e = lambda o, a: o + (a - o) * f
    return e(t.PH_X, t.FP_IMAGE_X_L), e(t.PH_X, t.FP_IMAGE_X_R), e(t.PH_H, t.FP_IMAGE_Z_LO), e(t.PH_H, t.FP_IMAGE_Z_HI)


def pinhole(v, at, r=45):
    v.circle(*at, r, fc="white", ec=RED, fill=True, lw=1.2, zorder=12)
    v.circle(*at, r / 5, fc=RED, ec=RED, fill=True, zorder=13)
    v.line([at[0] - 2 * r, at[0] + 2 * r], [at[1]] * 2, color=RED, lw=0.7, zorder=12)
    v.line([at[0]] * 2, [at[1] - 2 * r, at[1] + 2 * r], color=RED, lw=0.7, zorder=12)
