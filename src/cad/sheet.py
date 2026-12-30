# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""sheet.py — the drawing layer under every system's sheets: true-scale views cut and projected from the solids.

A sheet is ANSI C and is laid out in paper mm; its notes always run across the bottom, above the title block. A view has its
own axes in real mm at a stated scale, so a view at 2:1 is 2:1 on the printed sheet. Labels are placed in paper mm.

A view looks along one container axis (LOOK). `cut(at)` is the section on the plane at `at`, `see()` is the elevation with
hidden lines removed, and they stack: cut(at, beyond=True) draws what stands behind the plane first. Fasteners in a section
come from the joints: symbol() draws the thread, countersink, nut and washers from the joint's catalog entry, because none of
that is in the solids.
"""
import collections
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                             # noqa: E402
import numpy as np                                                          # noqa: E402
from matplotlib.artist import Artist                                          # noqa: E402
from matplotlib.axes import Axes                                              # noqa: E402
from matplotlib.collections import LineCollection                           # noqa: E402
from matplotlib.colors import to_rgb, to_rgba                                        # noqa: E402
from matplotlib.figure import Figure                                          # noqa: E402
from matplotlib.lines import Line2D                                          # noqa: E402
from matplotlib.patches import Circle, Patch, PathPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path                                            # noqa: E402
from matplotlib.transforms import Bbox                                      # noqa: E402
from matplotlib.text import Annotation, Text                                # noqa: E402

import part as P                                                            # noqa: E402
import kernel as K                                                          # noqa: E402
import kernel_tri as KT                                                     # noqa: E402
import tbs_drawing as td                                                    # noqa: E402
import threads as TH                                                        # noqa: E402
from tbs_constants import C_CL, C_DIM, C_OUT                                # noqa: E402
from tbs_title_block import title_block                                     # noqa: E402

FONT = {"fontfamily": "monospace"}
TITLE, WELD, GLUE = "#0F2D5E", "#CC4422", "#8A5A2B"
STACK = 24.0                                          # paper mm: dimension lines further apart than this are no stack
SCHEMATIC, THREAD_GAP = 5.0, 1.6                      # paper mm: a thread this wide or wider gets a line at every crest and root, these far apart at least
ROOT_GAP = 0.7                                        # paper mm between crest and root line, the least ISO 6410-1 allows
SCREW, RIVNUT = "#8A8F98", "#A8763A"
HATCH = {"steel": "////", "stainless": "////", "6061": "\\\\\\\\", "6063": "\\\\\\\\", "plywood": "----"}
PLAIN = ["////", "\\\\\\\\", "//////", "\\\\\\\\\\\\", "///", "\\\\\\"]          # black and white sheets: a part takes the first its neighbors in the section leave
SOFT = ["xxxx", "xxxxxx", "xx"]                         # the same for plastics and rubber
W, H = 558.8, 431.8                                      # ANSI C, landscape (mm)
MM = 1 / 25.4
PX = 7                                                   # hidden-line pixels per paper mm

# where the viewer looks → (axis across the page, its direction to the right, axis up the page, its direction up, axis looked along, sign)
LOOK = {"top": (0, 1, 1, 1, 2, -1),                      # from above: X right, Yd up
        "plan": (0, 1, 1, -1, 2, -1),                    # X right, Yd DOWN the page, as today's plans draw it: a mirror image of the view from above
        "near": (0, -1, 2, 1, 1, -1),                    # at the pinhole wall from inside: X runs right to left
        "far": (0, 1, 2, 1, 1, 1),                       # at the far wall from inside
        "left": (1, 1, 2, 1, 0, -1),                     # toward the cargo doors
        "right": (1, -1, 2, 1, 0, 1),                    # toward the IBC end
        "bottom": (0, 1, 1, -1, 2, 1),                   # from below
        "down": (1, -1, 0, 1, 2, -1),                    # from above with X up the page: Yd runs right to left
        "over": (0, -1, 1, -1, 2, -1)}                   # from above, facing the pinhole wall: X right to left, Yd down the page


def path_of(loops):
    v, c = [], []
    for q in loops:
        v += q + [q[0]]
        c += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    return Path(v, c)


LEAD_OK, LEAD_CUT, LEAD_MAX, LEAD_SAVE = 40, 0.5, 80, 20    # leaders, sheet mm: see Sheet.needless
TIP_REACH = 1.2                                       # sheet mm round a leader's tip in which something must be drawn
EDGE, EDGE_SHARE, COVERED = 40, 0.015, 0.03             # a label across a part's edge: how far two colors must differ (of 255), the share of the label on the second · the share of a label something may cover
PAPER, BOX_SHARE = 248, 0.01                                      # share of a white box that may stand on parts
DPI = 150
LINE_W, PART_SHARE, READS, FAINT = 1.6, 0.08, 4, 3.3          # a label on a part: mm, the widest thing that counts as a line · share of its box on parts · contrast it is set for · contrast that is a fault
LEAD_CLEAR = 0.6                                      # sheet mm a leader keeps from other labels
LINE_COST, LABEL_GAP = 6, 6                                 # mm of leader that crossing one drawn line is worth · mm between labels side by side


def _near(p, x0, y0, x1, y1):
    """The point of a box nearest p."""
    return min(max(p[0], x0), x1), min(max(p[1], y0), y1)


def _name(q):
    return q.get_text().split("\n")[0][:44]


def _over(p, b):
    return ((p[:, 0] > b[0]) & (p[:, 0] < b[2]) & (p[:, 1] > b[1]) & (p[:, 1] < b[3])).any()


def _through(a, z, b, clear):
    """Does the line from a to z come within `clear` of the box b? (clipped against the box's four sides)"""
    lo, hi = 0.0, 1.0
    for p, d, u, v in ((a[0], z[0] - a[0], b.x0 - clear, b.x1 + clear), (a[1], z[1] - a[1], b.y0 - clear, b.y1 + clear)):
        if abs(d) < 1e-9:
            if not u < p < v:
                return False
            continue
        s, e = sorted(((u - p) / d, (v - p) / d))
        lo, hi = max(lo, s), min(hi, e)
    return lo < hi


def _crossing(a, b, c, d):
    side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def _boxed(q):
    """The label's white box, if it has one. A numbered balloon or an outlined tag is a mark of its own, not a box."""
    b = q.get_bbox_patch()
    return b if b is not None and b.get_visible() and min(b.get_facecolor()) > 0.93 and not b.get_edgecolor()[3] else None


def _bright(rgb):
    """Relative luminance of a color of 0 to 1 (WCAG)."""
    return sum(w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for w, c in zip((0.2126, 0.7152, 0.0722), rgb[:3]))


def _contrast(a, b):
    a, b = sorted((_bright(a), _bright(b)))
    return (b + 0.05) / (a + 0.05)


class Sheet:
    SHEETS, TITLE, DOC = 1, "", ""                      # a system's own Sheet class sets these three
    LEAD_KEEP = {}                                      # {(sheet, start of the label): why its leader has to be this long}
    TIP_KEEP = {}                                       # {(sheet, start of the label): why its tip stands in a space}
    NEST_KEEP = {}                                      # {(sheet, inner label, outer label): why a longer dimension stands inside a shorter one}
    SPECK = 0.1                                         # pixels: an edge piece shorter than this is left out; a small round hole is made of such pieces
    MONO = False                                        # True: a shop drawing, white parts and black lines
    HATCHED = False                                     # True: cut parts in color keep the black and white hatching, each unlike its neighbor's, for a black and white print
    SHORTEN = True                                      # False: labels stay where the sheet puts them, so the check shows what it finds there

    def __init__(self, n, subtitle, scale_note, parts, js, size=(W, H)):
        self.n, self.parts, self.js, (self.w, self.h) = n, parts, js, size
        self.by = {p.key: p for p in parts}
        self.d, self.said, self.moved, self.breaks = (0, 0), [], [], []
        self.dims, self.bare, self.hatched = [], set(), {}
        self.given = {}                                 # {(part, axis): hole positions a table or an ordinate on the sheet states}
        self.views = []
        self.gratings = []                              # (outline, axes) of every deck drawn with its bars: a label there cuts a slot in them
        self.wiped = []                                 # colored marks that black and white turned into white patches
        self.symbolic = False                           # True once a thread is drawn with fewer lines than it has turns
        self.fig = plt.figure(figsize=(self.w * MM, self.h * MM), facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1], zorder=5)
        self.ax.set_xlim(0, self.w)
        self.ax.set_ylim(0, self.h)
        self.ax.axis("off")
        self.ax.patch.set_alpha(0)
        b = self.block = self.fig.add_axes([8 / self.w, 5 / self.h, 1 - 16 / self.w, 20 / self.h])
        b.axis("off")
        title_block(b, f"SHEET {n} OF {self.SHEETS}", drawing_title=self.TITLE, subtitle=subtitle, scale_note=scale_note,
                    doc_id=self.DOC, height=0.98, scale=0.85)

    def move(self, dx=0, dy=0):
        """Shift everything placed from here on by (dx, dy) paper mm: a view goes with its labels and dimensions."""
        self.d = (dx, dy)

    def joint(self, name):
        return next(j for j in self.js if j.name == name)

    def view(self, x, y, w, h, scale, x0, z0, title=None, hatch=True, look="far", shop=None):
        """Window with its lower-left corner at paper (x, y), showing part coordinates from (x0, z0) at that corner. `shop`: the name of a view that is
        black and white on a colored sheet, because a shop makes the part from it."""
        self.views.append(self.VIEW(self, x, y, w, h, scale, x0, z0, title, hatch, look, shop))
        return self.views[-1]

    def text(self, x, y, s, fs=7, color=C_OUT, ha="left", va="top", bold=False, **k):
        return self.ax.text(x + self.d[0], y + self.d[1], s, fontsize=fs, color=color, ha=ha, va=va, fontweight="bold" if bold else "normal", zorder=20, **FONT, **k)

    def title(self, x, y, s, fs=9, ha="center"):
        self.text(x, y, s, fs=fs, color=TITLE, ha=ha, va="bottom", bold=True)

    def notes(self, *blocks, fs=6.4):
        """The sheet's notes, one block or several side by side. finish() places them: a sheet cannot."""
        self.said, self.said_fs = blocks, fs

    def _note(self, k, top):
        n, gap = len(self.said), 6
        w = (self.w - 16 - gap * (n - 1)) / n
        td.draw_notes(self.ax, self.said[k], 8 + k * (w + gap) + 3, top - 4, self.said_fs * 0.46, fs=self.said_fs, font=FONT, width=w - 3, title_color=TITLE)
        return next(q for q in reversed(self.ax.get_children()) if type(q).__name__ == "_NotesBlock")

    def _ink(self):
        """Highest and lowest drawn paper mm."""
        self.fig.canvas.draw()
        rows = (np.asarray(self.fig.canvas.buffer_rgba())[:, :, :3].min(axis=2) < 250).any(axis=1).nonzero()[0]
        return tuple((1 - q / self.fig.bbox.height) * self.h for q in (rows[0], rows[-1] + 1))

    def _leaders(self):
        return [q for q in self.fig.findobj(Annotation) if q.get_visible() and q.get_text().strip() and q.arrow_patch is not None]

    def leaders(self):
        """[(mm of dotted line outside the label, label)], longest first."""
        self.fig.canvas.draw()
        R, out = self.fig.canvas.get_renderer(), []
        for q in self._leaders():
            tip, b = q._get_position_xy(R), Text.get_window_extent(q, R)
            out.append((math.dist(tip, _near(tip, b.x0, b.y0, b.x1, b.y1)) / (MM * self.fig.dpi), _name(q)))
        return sorted(out, key=lambda q: -q[0])

    def needless(self, fix=False):
        """[(label, its leader's mm, the mm from a clear spot)] of every leader that is longer than it has to be; `fix` moves their labels there.

        Up to LEAD_OK mm passes. Longer, it is needless when a clear spot stands at LEAD_CUT of the length or less; past LEAD_MAX, when one
        saves LEAD_SAVE. A clear spot is off the drawing and off every label, and its line crosses no more than today's does. A leader with
        no such spot is long because the drawing round its feature is full: it passes. LEAD_KEEP lists the exceptions, each with its reason."""
        from scipy.ndimage import binary_fill_holes, maximum_filter
        px, fig = MM * self.fig.dpi, self.fig
        long = {name for mm, name in self.leaders() if mm > LEAD_OK and not any(n == self.n and name.startswith(k) for n, k in self.LEAD_KEEP)}
        lab = self._leaders()
        if not long:
            return []
        R = fig.canvas.get_renderer()
        texts = [q for q in fig.findobj(Text) if q.get_visible() and q.get_text().strip() and q.axes is not None and q.get_window_extent(R).width > 0]
        box = lambda q: (lambda b: np.array([b.x0, b.y0, b.x1, b.y1]))(Text.get_window_extent(q, R))
        fixed = [box(q) for q in texts if q not in lab]
        for q in texts:
            q.set_visible(False)
        fig.canvas.draw()
        ink = np.asarray(fig.canvas.buffer_rgba())[::-1, :, :3].min(axis=2) < 230          # row 0 at the foot of the page; a pale background tint is not drawing
        for q in texts:
            q.set_visible(True)
        body = binary_fill_holes(ink)
        n, m = body.shape
        near = maximum_filter(body, size=int(2.4 * px))
        tip, at = {q: np.array(q._get_position_xy(R)) for q in lab}, {q: box(q) for q in lab}
        for b in fixed:
            near[max(0, int(b[1] - 1.5 * px)):int(b[3] + 1.5 * px), max(0, int(b[0] - 2.5 * px)):int(b[2] + 2.5 * px)] = True
        rows, _ = np.nonzero(near)
        x0, x1, y0, y1 = int(8 * px), m - 8 * px, rows.min(), rows.max()
        total = np.zeros((n + 1, m + 1), np.int32)
        total[1:, 1:] = near.cumsum(0).cumsum(1)
        sample = np.linspace(0, 1, 60)[:, None]

        def cost(q, b):
            """mm of line, twice where it runs over the drawing, and a price on every line, label and leader it crosses."""
            t0, a = tip[q], np.array(_near(tip[q], *b))
            p = t0 + (a - t0) * sample
            on = lambda g: g[np.clip(p[:, 1].astype(int), 0, n - 1), np.clip(p[:, 0].astype(int), 0, m - 1)]
            c = math.dist(t0, a) / px * (1 + on(body).mean()) + LINE_COST * np.count_nonzero(np.diff(on(ink).astype(int)) > 0) + 60 * any(_over(p, f) for f in fixed)
            for o in lab:
                if o is not q:
                    e, g = at[o], np.array(_near(tip[o], *at[o]))
                    c += 60 * bool(_over(p, e)) + 60 * bool(_over(tip[o] + (g - tip[o]) * sample, b)) + 40 * _crossing(t0, a, tip[o], g)
                    c += 200 * (min(b[2], e[2]) - max(b[0], e[0]) > -LABEL_GAP * px and min(b[3], e[3]) - max(b[1], e[1]) > -2 * px)
            return c

        def spot(q):
            (w, h), mm = at[q][2:] - at[q][:2], math.dist(tip[q], _near(tip[q], *at[q])) / px
            if mm <= LEAD_OK:
                return None
            x, y = np.arange(x0, int(x1 - w), step), np.arange(int(y0), int(y1 - h), step)
            if not len(x) or not len(y):
                return None
            X, Y = np.meshgrid(x, y)
            u, v = X + int(w) + 1, Y + int(h) + 1
            free = total[v, u] - total[Y, u] - total[v, X] + total[Y, X] == 0
            far = np.hypot(np.maximum(np.maximum(X - tip[q][0], tip[q][0] - X - w), 0), np.maximum(np.maximum(Y - tip[q][1], tip[q][1] - Y - h), 0)) / px
            most = max(mm * LEAD_CUT, mm - LEAD_SAVE if mm > LEAD_MAX else 0)
            r = np.nonzero(free & (far > 5) & (far <= most))
            best = (cost(q, at[q]) * most / mm, None)
            for i in np.argsort(far[r])[:900]:
                k = (r[0][i], r[1][i])
                if far[k] >= best[0]:
                    break
                b = np.array([X[k], Y[k], X[k] + w, Y[k] + h])
                c = cost(q, b)
                if c < best[0]:
                    best = (c, b, far[k])
            return None if best[1] is None else (_name(q), mm, best[2], best[1])

        step = max(1, int(1.2 * px))
        look = [q for q in lab if _name(q) in long]
        look.sort(key=lambda q: -math.dist(tip[q], _near(tip[q], *at[q])))
        if not fix:
            return [r[:3] for r in map(spot, look) if r]
        done = {}
        for _ in range(6):                                                       # one label's move can open or close another's spot
            got = 0
            for q in look:
                if r := spot(q):
                    at[q], got = r[3], got + 1
                    done.setdefault(q, r)
            if not got:
                break
        for q in done:
            b, t0 = at[q], tip[q]
            q.set_ha("left" if b[0] > t0[0] else "right" if b[2] < t0[0] else "center")
            q._arrow_relpos = tuple(np.clip((t0 - b[:2]) / (b[2:] - b[:2]), 0, 1))
            e, to = box(q), q.axes.transData
            q.set_position(to.inverted().transform(to.transform(q.get_position()) + b[:2] - e[:2]))
        return [r[:3] for r in done.values()]

    def _under(self):
        """[(label, its box in canvas pixels, the picture under it with every thin line taken out, the share of it those lines took)] of every label on a part;
        the whole picture is left in self.pic.

        A part is anything darker than a page tint. Taking the lines out leaves each part's own color."""
        from scipy.ndimage import grey_closing
        fig = self.fig
        fig.canvas.draw()
        R, out = fig.canvas.get_renderer(), []
        texts = [q for q in fig.findobj(Text) if q.get_visible() and q.get_text().strip() and q.axes is not None and q.axes is not self.block and q.get_window_extent(R).width > 0]
        box = {q: (_boxed(q).get_window_extent(R) if _boxed(q) else Text.get_window_extent(q, R)) for q in texts}
        hidden = texts + [q for q in self.ax.get_children() if type(q).__name__ == "_NotesBlock"]
        for q in hidden:
            q.set_visible(False)
        fig.canvas.draw()
        pic = np.asarray(fig.canvas.buffer_rgba())[::-1, :, :3].copy()
        for q in hidden:
            q.set_visible(True)
        self.pic = pic
        n, m, s = *pic.shape[:2], int(LINE_W * MM * fig.dpi)
        for q, b in box.items():
            x0, x1, y0, y1 = max(0, int(b.x0)), min(m, int(b.x1) + 1), max(0, int(b.y0)), min(n, int(b.y1) + 1)
            if x1 - x0 < 2 or y1 - y0 < 2:
                continue
            a, e = max(0, x0 - 3 * s), max(0, y0 - 3 * s)
            p = grey_closing(pic[e:y1 + 3 * s, a:x1 + 3 * s], size=(s, s, 1))[y0 - e:y1 - e, x0 - a:x1 - a]
            own = q.get_bbox_patch()
            if own is not None and own.get_visible() and own.get_facecolor()[3] == 1 and not _boxed(q):      # a balloon or tag brings its own ground
                p = np.full_like(p, [round(255 * k) for k in own.get_facecolor()[:3]])
                out.append((q, (x0, y0, x1, y1), p, 0))
            elif (p.min(axis=2) < 230).mean() > (BOX_SHARE if _boxed(q) else PART_SHARE) or self._worst(q.get_color(), p) < FAINT:
                out.append((q, (x0, y0, x1, y1), p, (p.astype(int) - pic[y0:y1, x0:x1] > 60).any(axis=2).mean()))
        return out

    def unbox(self):
        """No white box on a part: it reads as a slot cut in it. The part keeps its own color under the label, and only its lines and hatching stop there."""
        from matplotlib.image import AxesImage
        for q, (x0, y0, x1, y1), p, _ in self._under():
            if _boxed(q):
                ax, z = q.axes, q.get_zorder()
                (a, b), (c, d) = ax.transData.inverted().transform([(x0, y0), (x1, y1)])
                im = AxesImage(ax, extent=(a, c, b, d), origin="lower", interpolation="nearest", zorder=z + 0.4)
                im.set_data(p)
                im.set_clip_on(False)
                ax.add_artist(im)
                im.set_clip_on(False)
                self.breaks.append(im)
                q.set_zorder(z + 0.5)
                q.set_bbox(None)
            if self._worst(q.get_color(), p) < READS:
                q.set_color(max((C_OUT, "white"), key=lambda k: self._worst(k, p)))
            if q.get_color() == "white":                                         # its lines too, those that run on the dark part
                lines = [q.arrow_patch] if isinstance(q, Annotation) and q.arrow_patch is not None else getattr(q, "mates", [])
                if lines and self._on_dark(lines[0]):
                    lines[0].set_color("white")
                    for a in lines[1:]:                                          # tbs_drawing's arrows take their color from here when they are drawn
                        a._kw["color"] = "white"

    def _crossing(self, texts, box):
        """[(label, share)] of every label that runs across a part's edge, and of every label something is drawn over."""
        from scipy.ndimage import grey_closing
        fig = self.fig
        shot = lambda: (fig.canvas.draw(), np.asarray(fig.canvas.buffer_rgba())[::-1, :, :3].astype(int))[1]
        full, seen, own = shot(), [q for q in fig.findobj(Artist) if q.get_visible()], {}
        for q in seen:
            if q in texts or type(q).__name__ == "_NotesBlock" or q in self.breaks:
                q.set_visible(False)
        bare = shot()
        for q in seen:
            q.set_visible(isinstance(q, (Text, Axes, Figure)))
        for q in texts:
            own[q] = [p for p in (q.get_bbox_patch(), getattr(q, "arrow_patch", None)) if p is not None and p.get_visible()]
            for p in own[q]:
                p.set_visible(False)
        ground = fig.patch.get_facecolor()
        fig.patch.set(visible=True, facecolor="#FF00FF")
        alone = shot()
        fig.patch.set_facecolor(ground)
        for q in [*seen, *(p for v in own.values() for p in v)]:
            q.set_visible(True)
        s, (n, m), cross, cover = int(LINE_W * MM * fig.dpi), full.shape[:2], [], []
        for q, b in zip(texts, box):
            x0, x1, y0, y1 = max(0, int(b.x0)), min(m, int(b.x1) + 1), max(0, int(b.y0)), min(n, int(b.y1) + 1)
            if x1 - x0 < 2 or y1 - y0 < 2 or q.axes is self.block:
                continue
            tone = 255 * np.array(to_rgb(q.get_color()))
            ink = np.abs(alone[y0:y1, x0:x1] - tone).max(axis=2) < 12
            if ink.any() and (gone := (np.abs(full[y0:y1, x0:x1] - tone).max(axis=2)[ink] > 90).mean()) > COVERED:
                cover.append((q, gone))
            if q.get_bbox_patch() is not None and not _boxed(q):
                continue
            a, e = max(0, x0 - 3 * s), max(0, y0 - 3 * s)
            p = grey_closing(bare[e:y1 + 3 * s, a:x1 + 3 * s], size=(s, s, 1))[y0 - e:y1 - e, x0 - a:x1 - a]
            _, k, c = np.unique((p // 24).reshape(-1, 3), axis=0, return_inverse=True, return_counts=True)
            most = np.median(p.reshape(-1, 3)[k.ravel() == c.argmax()], axis=0)
            other, letters = np.abs(p - most).max(axis=2) > EDGE, len("".join(q.get_text().split()))
            if (off := other.mean()) > EDGE_SHARE or (ink & other).sum() > ink.sum() / letters / 3:
                cross.append((q, off))
        return cross, cover

    def _on_dark(self, a):
        """True when nearly all of a line, arrow or dimension runs on something dark."""
        p = a.get_path().interpolated(30).vertices
        p = a.get_transform().transform(p)
        n, m = self.pic.shape[:2]
        g = self.pic[np.clip(p[:, 1].astype(int), 0, n - 1), np.clip(p[:, 0].astype(int), 0, m - 1)]
        return np.mean([_bright(c / 255) < 0.18 for c in g]) > 0.85

    @staticmethod
    def _worst(color, p):
        """Contrast of a label's color with the palest or darkest tenth of what it stands on, whichever is worse."""
        g = np.asarray(p, float).reshape(-1, 3) / 255
        g = g[g.sum(axis=1).argsort()]
        k = len(g) // 10
        c = to_rgb(color)
        return min(_contrast(c, g[k]), _contrast(c, g[-1 - k]))

    def pale_mark(self, fc, ec, lw, zorder):
        """Remembers a colored mark that has turned white with no outline: over a part it only wipes out the lines behind it."""
        if zorder > 2 and np.ptp(to_rgb(fc)) > 0.05 and (not lw or to_rgba(ec)[3] == 0):
            self.wiped.append(str(fc))

    def _black_and_white(self):
        """A shop drawing's own marks: colored outlines, lines and words in black, colored faces white; center lines and titles stay blue."""
        colored = lambda c: (q := to_rgba(c))[3] > 0 and max(q[:3]) - min(q[:3]) > 0.05 and not any(np.allclose(q[:3], to_rgb(b), atol=0.01) for b in (C_CL, TITLE))
        center = lambda c: np.allclose(to_rgb(c), to_rgb(C_CL), atol=0.01)
        for ax in [self.ax] * self.MONO + [v.ax for v in self.views if v.mono and v.ax.figure]:
            for q in ax.findobj(lambda q: isinstance(q, (Text, Line2D, Patch))):
                if not isinstance(q, Patch):
                    if colored(q.get_color()) or isinstance(q, Text) and center(q.get_color()):
                        q.set_color(C_OUT)
                    if (a := getattr(q, "arrow_patch", None)) is not None and (colored(a.get_edgecolor()) or center(a.get_edgecolor())):
                        a.set_color(C_OUT)
                    continue
                if colored(q.get_edgecolor()):
                    q.set_edgecolor(C_OUT)
                if colored(q.get_facecolor()):
                    self.pale_mark(q.get_facecolor(), q.get_edgecolor(), q.get_linewidth(), q.get_zorder())
                    q.set_facecolor("white")

    def finish(self):
        """Notes under the lowest view, title block under the notes, page closed up to its content; the scales stay true."""
        self.block.set_visible(False)
        self._black_and_white()
        if self.SHORTEN:
            self.moved = self.needless(fix=True)
            self.unbox()
        top, low = self._ink()
        if self.symbolic:
            self.said = [*(self.said or [["NOTES"]])]
            self.said[-1] = [*self.said[-1], "Threads are symbolic: evenly spaced lines at crests and roots over the threaded length, fewer than the real turns."]
        if self.said:
            shown = [q for q in self.fig.axes if q is not self.block]
            old = [q for q in self.ax.get_children() if q.get_visible()]
            for q in shown[1:] + old:
                q.set_visible(False)
            trial = [self._note(k, self.h - 4) for k in range(len(self.said))]
            tall = (self.h - 4 - self._ink()[1]) * 1.06 + 1          # the saved file sets the text slightly taller than the screen
            for q in trial:
                q.remove()
            for q in shown[1:] + old:
                q.set_visible(True)
            low -= 5
            for k in range(len(self.said)):
                self._note(k, low)
            low -= tall
        self.block.set_visible(True)
        self.foot = low - 27
        self.block.set_position([8 / self.w, (self.foot + 3) / self.h, 1 - 16 / self.w, 20 / self.h])
        self.top = min(self.h, top + 8)

    def scale_bar(self, x, y, mm, scale, label):
        n, x, y = mm * scale, x + self.d[0], y + self.d[1]
        self.ax.plot([x, x + n], [y, y], color=C_OUT, lw=1.4)
        for q in (0, 0.5, 1):
            self.ax.plot([x + n * q] * 2, [y - 1.4, y + 1.4], color=C_OUT, lw=1)
        self.text(x + n / 2 - self.d[0], y - 2.4 - self.d[1], label, fs=6.2, ha="center")

    def table(self, x, y, cols, heads, rows, pitch=5.4, fs=6.6, w=None):
        """rows of strings; a one-string row is a group heading."""
        for c, q in zip(cols, heads):
            self.text(x + c, y, q, fs=fs + 0.4, va="center", bold=True)
        w = w or self.w - 2 * x
        self.ax.plot([x, x + w], [y - pitch / 2] * 2, color=C_OUT, lw=0.8)
        for r in rows:
            y -= pitch
            if len(r) == 1:
                self.text(x, y, r[0], fs=fs + 0.4, color=TITLE, va="center", bold=True)
                continue
            for c, q in zip(cols, r):
                self.text(x + c, y, q, fs=fs, va="center")
            self.ax.plot([x, x + w], [y - pitch / 2] * 2, color="#DDDDDD", lw=0.4)
        return y

    def _on_a_part(self, x, y):
        """A pixel of the page on a part's face: a white one shows no ink."""
        for ax in self.fig.axes:
            if any(q.contains_point((x, y)) for q in ax.patches):
                return True
            u, w = ax.transData.inverted().transform((x, y))
            for q in ax.images:
                (x0, x1, z0, z1), g = q.get_extent(), q.get_array()
                i, j = int((w - z0) / (z1 - z0) * g.shape[0]), int((u - x0) / (x1 - x0) * g.shape[1])
                if 0 <= i < g.shape[0] and 0 <= j < g.shape[1] and g[i, j, 3] > 0:
                    return True
        return False

    def nested(self):
        """Dimensions on one side of a view, shortest inside: [(longer label, shorter label that stands outside it)]."""
        out = []
        for g in {q[0] for q in self.dims}:
            rows = sorted((q for q in self.dims if q[0] == g), key=lambda q: q[3] if g[2] else -q[3])
            lines = []
            for q in rows:
                if lines and abs(lines[-1][-1][3] - q[3]) < 1.5:
                    lines[-1].append(q)
                else:
                    lines.append([q])
            for i, inner in enumerate(lines):
                for outer in lines[i + 1:]:
                    hit = [(a, b) for a in inner for b in outer if min(a[2], b[2]) - max(a[1], b[1]) > 0.5]
                    if not hit:
                        continue
                    a, b = max((p[0] for p in hit), key=lambda q: q[2] - q[1]), max((p[1] for p in hit), key=lambda q: q[2] - q[1])
                    if abs(a[3] - b[3]) < STACK and a[2] - a[1] > 1.05 * (b[2] - b[1]) + 0.3 and (self.n, a[4], b[4]) not in self.NEST_KEEP:
                        out.append((a[4].replace("\n", " "), b[4].replace("\n", " ")))
        return out

    def _on_gratings(self, texts, box, name):
        """Labels that stand on a grating: with or without a box, they stop its bars, which reads as a hole."""
        from matplotlib.transforms import Bbox as Box
        out = []
        for q, b in zip(texts, box):
            for g, ax in self.gratings:
                if (c := Box.intersection(b, ax.bbox)) and min(c.width, c.height) > 2 and g.intersects_bbox(Box(ax.transData.inverted().transform(c.get_points())), filled=True):
                    out.append(f"on a grating: {name(q)}")
                    break
        return out

    def _pale(self, texts, box, name):
        """White boxes on a part so pale that _under() takes it for paper; a black and white sheet has none."""
        if self.MONO:
            return []
        boxed = [(q, b) for q, b in zip(texts, box) if _boxed(q)]
        for q, _ in boxed:
            q.set_visible(False)
        self.fig.canvas.draw()
        pic, out = np.asarray(self.fig.canvas.buffer_rgba())[::-1, :, :3].min(axis=2), []
        for q, b in boxed:
            q.set_visible(True)
            c = pic[max(0, int(b.y0)):int(b.y1) + 1, max(0, int(b.x0)):int(b.x1) + 1]
            if c.size and ((c >= 230) & (c < PAPER)).mean() > 0.1:
                out.append(f"white box on a pale part: {name(q)}")
        return out

    def _crossed(self, R, texts, box, name):
        """Leaders that run over a label (its white box included), nearer than LEAD_CLEAR to one, or over another leader."""
        px, out, seen = MM * self.fig.dpi, [], []
        for q in self._leaders():
            p = q.arrow_patch.get_transform().transform(q.arrow_patch.get_path().vertices)
            a, z = p[0], np.array(q._get_position_xy(R))
            for m, b in zip(texts, box):
                if m is not q and _through(a, z, b, LEAD_CLEAR * px):
                    out.append(f"leader of '{name(q)}' crosses: {name(m)}")
            out += [f"leader of '{name(q)}' crosses the leader of '{who}'" for who, c, d in seen if _crossing(a, z, c, d)]
            seen.append((name(q), a, z))
        return out

    def faults(self):
        """Labels that overlap each other, sit on the drawing without a white backing, leave the page or stand needlessly far from their feature."""
        self.fig.set_dpi(DPI)                            # at the saved size: letters are a little wider there than on the screen
        self.fig.canvas.draw()
        R, ink = self.fig.canvas.get_renderer(), []
        page = self.fig.bbox
        texts = [q for q in self.fig.findobj(Text) if q.get_visible() and q.get_text().strip() and q.axes is not None and q.get_window_extent(R).width > 0]
        box = [Text.get_window_extent(q, R) for q in texts]
        name = lambda q: q.get_text().split("\n")[0][:40]
        for i, a in enumerate(box):
            if a.x0 < page.x0 or a.x1 > page.x1 or a.y0 < self.foot * MM * self.fig.dpi or a.y1 > page.y1:
                ink.append(f"off the page: {name(texts[i])}")
            for k in range(i + 1, len(box)):
                b = box[k]
                if min(a.x1, b.x1) - max(a.x0, b.x0) > 1.5 and min(a.y1, b.y1) - max(a.y0, b.y0) > 1.5:
                    ink.append(f"overlap: {name(texts[i])} | {name(texts[k])}")
        ink += self._crossed(R, texts, box, name)
        ink += [f"a longer dimension stands inside a shorter one: {a} inside {b}" for a, b in self.nested()]
        ink += [f"a mark in {c} is a white patch without an outline here" for c in sorted(set(self.wiped))]
        ink += [f"bought part without its thread (threads.py): {q}" for q in sorted(self.bare)]
        ink += [f"long leader ({mm:.0f}mm, a clear spot stands {spot:.0f}mm away): {name}" for name, mm, spot in self.needless()]
        on = self._under()
        for q, _, p, lines in on:
            if _boxed(q):
                ink.append(f"white box on a part: {name(q)}")
            elif lines > 0.012 and q.get_bbox_patch() is None:
                ink.append(f"on the drawing's lines ({lines:.0%}): {name(q)}")
            elif (c := self._worst(q.get_color(), p)) < FAINT:
                ink.append(f"faint on the part it stands on (contrast {c:.1f}): {name(q)}")
        ink += self._on_gratings(texts, box, name) + self._pale(texts, box, name)
        cross, cover = self._crossing(texts, box)
        ink += [f"across a part's edge ({a:.0%} on the other side): {name(q)}" for q, a in cross]
        ink += [f"partly covered ({a:.0%}): {name(q)}" for q, a in cover]
        blocks = [q for q in self.ax.get_children() if type(q).__name__ == "_NotesBlock"]
        tips = [(name(q), q._get_position_xy(R)) for q in self._leaders()]
        for q in texts + blocks:
            q.set_visible(False)
        self.fig.canvas.draw()
        g = np.asarray(self.fig.canvas.buffer_rgba())[:, :, :3].min(axis=2)
        n, near = g.shape[0], max(1, int(TIP_REACH * MM * self.fig.dpi))
        for who, (x, y) in tips:
            c = g[max(0, int(n - y) - near):max(0, int(n - y) + near + 1), max(0, int(x) - near):max(0, int(x) + near + 1)]
            if (not c.size or c.min() > 250) and not (any(v.mono for v in self.views) and self._on_a_part(x, y)) and not any(k == self.n and who.startswith(w) for k, w in self.TIP_KEEP):
                ink.append(f"leader points at nothing: {who}")
        for q in blocks:
            q.set_visible(True)
        for q, b in zip(texts, box):
            q.set_visible(True)
            if any(q is k[0] for k in on):
                continue
            c = g[max(0, int(n - b.y1) + 1):int(n - b.y0) - 1, max(0, int(b.x0) + 1):int(b.x1) - 1]
            if c.size and q.get_bbox_patch() is None and (c < 110).mean() > 0.012:
                ink.append(f"on the drawing ({(c < 110).mean():.0%}): {name(q)}")
        return ink

    def save(self, path, check=True):
        self.finish()
        self.led = self.leaders()
        bad = self.faults() if check else []
        if self.top - self.foot > self.h + 0.5:
            bad.append(f"sheet is {self.top - self.foot - self.h:.0f}mm taller than ANSI C")
        self.fig.savefig(path, dpi=DPI, facecolor="white", bbox_inches=Bbox([[0, self.foot * MM], [self.w * MM, self.top * MM]]))
        plt.close(self.fig)
        return bad


class View:
    def __init__(self, s, x, y, w, h, scale, x0, z0, title, hatch, look="far", shop=None):
        self.shop = shop
        self.s, self.x, self.y, self.w, self.h, self.k, self.x0, self.z0, self.hatch = s, x, y, w, h, scale, x0, z0, hatch
        self.look = LOOK[look]
        self.sx, self.sz = self.look[1], self.look[3]                    # +1, or -1 where the axis runs right to left or downward
        self.ax = s.fig.add_axes([(x + s.d[0]) / s.w, (y + s.d[1]) / s.h, w / s.w, h / s.h], zorder=2)
        self.x1, self.z1 = x0 + self.sx * w / scale, z0 + self.sz * h / scale
        self.ax.set_xlim(x0, self.x1)
        self.ax.set_ylim(z0, self.z1)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.ax.patch.set_alpha(0)
        self.turned = set()
        if title:
            s.title(x + w / 2, y + h + 3, title)

    @property
    def mono(self):
        return bool(self.s.MONO or self.shop)

    # paper mm → this view's part coordinates
    def X(self, px):
        return self.x0 + self.sx * (px - self.x) / self.k

    def Z(self, py):
        return self.z0 + self.sz * (py - self.y) / self.k

    def add(self, patch):
        self.ax.add_patch(patch)
        patch.set_clip_path(self.ax.patch)
        return patch

    def poly(self, pts, fc="white", ec=C_OUT, lw=0.8, zorder=4, **k):
        fc = self._plain(fc, {"ec": ec, "lw": lw, "zorder": zorder})
        return self.add(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=zorder, **k))

    def _plain(self, fc, k):
        """A mark's fill as this view draws it: in black and white a weld is solid black and any other color white."""
        if not self.mono or fc in ("none", C_OUT):
            return fc
        if fc == WELD:
            return C_OUT
        self.s.pale_mark(fc, k["ec"], k["lw"], k["zorder"])
        return "white"

    def rect(self, x, z, w, h, **k):
        return self.poly([(x, z), (x + w, z), (x + w, z + h), (x, z + h)], **k)

    def circle(self, x, z, r, **k):
        k = {"fill": False, "ec": C_OUT, "lw": 0.8, "zorder": 6} | k
        return self.add(Circle((x, z), r, **k | ({"fc": self._plain(k.get("fc"), k)} if k["fill"] else {})))

    def line(self, xs, zs, clip=True, **k):
        q, = self.ax.plot(xs, zs, **{"color": C_OUT, "lw": 0.7, "zorder": 7} | k)
        q.set_clip_on(clip)
        return q

    def cl(self, *a):
        """Center line between two points."""
        self.line(a[::2], a[1::2], clip=False, color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=9)

    def face(self, p, loops, hatch=None, color=None, zorder=4, lw=1.0, breaks=True):
        weld = p.make == "weld"
        hatched = (self.hatch if hatch is None else hatch) and not p.plain
        h = HATCH.get(p.mat) if hatched and not weld else None
        mono = self.mono
        if mono and hatched:
            h = "xxxxxxxx" if weld else self._own_hatch(p)
        elif hatched and not weld and self.s.HATCHED:
            h = self._own_hatch(p)
        self.add(PathPatch(path_of(loops), fc="white" if mono else color or p.color, ec=WELD if weld and not mono else C_OUT, lw=lw, hatch=h, zorder=zorder))
        if breaks:
            self.breaks(loops, zorder)

    def _own_hatch(self, p):
        """A hatch no part touching this one has on the sheet."""
        done = self.s.hatched
        if p.key not in done:
            a, b = K.bounds(p.solid)
            near = {h for q, h in done.items() if q in self.s.by and all(lo - 0.5 < d and hi + 0.5 > c for lo, hi, c, d in zip(a, b, *K.bounds(self.s.by[q].solid)))}
            pool = ["----"] if p.mat == "plywood" else PLAIN if p.mat in HATCH or p.mat == "brass" else SOFT
            done[p.key] = next((h for h in pool if h not in near), pool[0])
        return done[p.key]

    def _bought_threads(self, p, at):
        """The thread a bought part carries, where the section runs through its middle."""
        rows = TH.of(p.name)
        if rows is None:
            self.s.bare.add(p.name)
        h, _, v, _, n, _ = self.look
        for d, pitch, hole, face in rows or ():
            turned = K.rounds(p.solid)
            for inner, r, a, c, length in turned:
                if inner == hole and abs(r - face / 2) < 0.06 and abs(c[n]) < 0.05 and abs(a[n] - at) < 0.6 and length > pitch:
                    T = lambda u, w, a=a, c=c: (a[h] + u * c[h] - w * c[v], a[v] + u * c[v] + w * c[h])
                    minor = d / 2 - 0.6134 * pitch
                    bored = not hole and any(q[0] and q[1] < r and K.coaxial((q[2], q[3]), (a, c)) for q in turned)
                    if d * self.k >= SCHEMATIC and not bored:    # a line right across would cross the bore
                        _threads(self, T, (d / 2, minor), pitch, 0, length, 4.2 if hole else 4.4)
                    else:
                        root = min(minor, max(d / 2 - ROOT_GAP / self.k, d / 4))
                        for w in (-root, root):
                            (x0, y0), (x1, y1) = T(0, w), T(length, w)
                            self.line([x0, x1], [y0, y1], color=C_OUT, lw=0.4, ls="-", zorder=4.7)

    def breaks(self, loops, zorder):
        """Break line wherever cut material runs out of the window."""
        for axis, edge in ((0, self.x0), (0, self.x1), (1, self.z0), (1, self.z1)):
            hit = sorted(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * (edge - a[axis]) / (b[axis] - a[axis])
                         for q in loops for a, b in zip(q, q[1:] + q[:1]) if (a[axis] - edge) * (b[axis] - edge) < 0)
            lo, hi = sorted((self.z0, self.z1) if axis == 0 else (self.x0, self.x1))
            for a, b in ((max(a, lo), min(b, hi)) for a, b in zip(hit[::2], hit[1::2]) if min(b, hi) - max(a, lo) > 0.2):
                e, m, n = 1.2 / self.k, (a + b) / 2, min(1.4 / self.k, (b - a) * 0.3)
                run = [(edge, a - e), (edge, m - n), (edge + e, m - n / 2), (edge - e, m + n / 2), (edge, m + n), (edge, b + e)]
                self.line([q[axis] for q in run], [q[1 - axis] for q in run], clip=False, lw=0.8, zorder=zorder + 0.5)

    # ── drawing from the solids ──
    def _picked(self, only, skip):
        for p in self.s.parts:
            if not (only and not any(p.key.startswith(q) for q in only) or any(p.key.startswith(q) for q in skip)):
                yield p

    def _axis(self, u):
        return tuple(1.0 if k == u else 0.0 for k in range(3))

    def cut(self, at, only=None, skip=(), fasteners=True, beyond=None, pull=0.6, leave=(), **k):
        """Section on the plane at `at` along the axis looked along. `beyond`: how much of what stands behind the plane to draw
        first (True = all). `pull`: fasteners this far off the plane are turned into it (their pattern goes to self.turned),
        but the ones named in `leave` (they would seem to touch another)."""
        h, _, v, _, n, sg = self.look
        if beyond:
            self.see(only, skip, past=at, depth=None if beyond is True else beyond, fasteners=fasteners, faint=True)
        got = set()
        for p in self._picked(only, skip):
            lo, hi = K.bounds(p.solid)
            if lo[n] < at < hi[n]:
                for loops in K.slice(p.solid, n, at, h, v):
                    got.add(p.key)
                    self.face(p, loops, **k)
                self._bought_threads(p, at)
        self.pins(at, got, pull, fasteners, leave)
        return got

    def pins(self, at, got, pull, fasteners=True, leave=()):
        """Fasteners lying in the section plane; of several in line behind each other, the nearest. Without them, the threads of the tapped holes they go into."""
        h, _, v, _, n, _ = self.look
        best = {}
        for j in self.s.js:
            off = abs(j.at[n] - at)
            if off <= pull and j.name not in leave and abs(j.d[n]) < 0.05 and ((set(j.through) | {j.into}) & got if fasteners else set(_tapped(j)) & got):
                row = (j.name, round(j.at[h]), round(j.at[v]), round(j.d[h]), round(j.d[v]))
                if off < best.get(row, (1e9,))[0]:
                    best[row] = (off, j)
        lo, hi = sorted((self.x0, self.x1)), sorted((self.z0, self.z1))
        for off, j in best.values():
            if lo[0] - 60 < j.at[h] < lo[1] + 60 and hi[0] - 60 < j.at[v] < hi[1] + 60:
                symbol(self, j, (j.at[h], j.at[v]), (j.d[h], j.d[v]), bare=not fasteners)
                if off > 0.6 and fasteners:
                    self.turned.add(j.name)

    def see(self, only=None, skip=(), past=None, depth=None, fasteners=True, faint=False, mono=False, solids=(), lw=0.7, zorder=2, alpha=1, glass=()):
        """Elevation with hidden lines removed: the parts' own colors (or white, mono) and the edges a viewer would see.
        `past`: only what lies beyond this coordinate, `depth` mm of it. `solids`: extra (solid, color) pairs. `alpha`: under 1 = see-through.
        `glass`: parts drawn see-through, their outlines and what stands behind them both shown."""
        h, sh, v, sv, n, sg = self.look
        panes = [(p.solid, p.color) for p in self._picked(only, skip) if any(p.key.startswith(q) for q in glass)]
        items = [(p.solid, p.color) for p in self._picked(only, skip) if p.alpha > 0.3 and not any(p.key.startswith(q) for q in glass)]
        if fasteners:
            keys = {p.key for p in self._picked(only, skip)}
            items += [(j.solid, j.cat.get("color", "#D0D3D8")) for j in self.s.js if set(j.through) & keys]
        x0, x1 = sorted((self.x0, self.x1))
        z0, z1 = sorted((self.z0, self.z1))
        keep = []
        for body, color in [*items, *solids, *panes]:
            lo, hi = K.bounds(body)
            near, far = (lo[n], hi[n]) if sg > 0 else (-hi[n], -lo[n])           # distance along the look, small = close to the viewer
            a = None if past is None else past * sg
            if hi[h] < x0 or lo[h] > x1 or hi[v] < z0 or lo[v] > z1 or a is not None and (far <= a + 0.01 or depth and near > a + depth):
                continue
            keep.append((body, color))
        if not keep:
            return
        shot = lambda some: _hidden_line(some, (h, v, n, sg), (x0, x1, z0, z1), self.k * PX, None if past is None else past * sg, depth, self.s.SPECK)   # noqa: E731
        img, segs, dist = shot(keep)
        through = [(body, color) for body, color in keep if not any(body is q for q, _ in panes)]
        if len(through) < len(keep) and through:
            inner, more, dist = shot(through)
            img, segs = np.where(inner[..., 3:] > 0, 0.72 * inner + 0.28 * img, img), [*segs, *more]
        if mono or self.mono:
            weld = (np.abs(img[..., :3] / np.maximum(img[..., :3].max(axis=2, keepdims=True), 1e-9) - np.array(to_rgb(WELD)) / max(to_rgb(WELD))) < 0.02).all(axis=2) & (img[..., 3] > 0)
            img[..., :3] = 1
            if self.mono:                                # a weld: close black strokes
                r, q = np.indices(weld.shape)
                img[weld & ((r + q) % 9 < 2), :3] = 0.1
        elif faint:
            img[..., :3] = 1 - (1 - img[..., :3]) * 0.45
        img[..., 3] *= alpha
        q = self.ax.imshow(img, extent=(x0, x1, z0, z1), origin="lower", interpolation="nearest", zorder=zorder, aspect="equal")
        q.set_clip_path(self.ax.patch)
        self.ax.set_xlim(self.x0, self.x1)
        self.ax.set_ylim(self.z0, self.z1)
        c = LineCollection(segs, colors="#8A8F96" if faint else C_OUT, linewidths=lw * (0.7 if faint else 1), zorder=zorder + 0.3, capstyle="round")
        self.ax.add_collection(c, autolim=False)
        c.set_clip_path(self.ax.patch)
        if not faint and alpha == 1:
            self._side_threads(self._picked(only, skip), fasteners, dist, (x0, z0), zorder)

    def _side_threads(self, parts, fasteners, dist, corner, zorder):
        """The thread on every length of screw, bolt or stud that an elevation leaves in sight, in the sections' own form."""
        h, _, v, _, n, sg = self.look
        k, (nz, nx), keys, rods = self.k * PX, dist.shape, {p.key for p in parts}, []
        for j in self.s.js if fasteners else ():
            if set(j.through) & keys and j.cat["kind"] != "rivet":
                rows, lift = P.shank(j.spec), sum(P.thick(q) for q in j.under)
                rows, (minor, pitch, first) = [(u - lift, q) for u, q in rows], _thread_of(j)
                rods.append((j.at, j.d, j.cat["d"] / 2, minor, pitch, first - lift, rows[1][0], rows[-1][0] if len(rows) == 3 and rows[-1][1] == 0 else None))
        for p in parts:
            for d, pitch, hole, face in TH.of(p.name) or ():
                for inner, r, a, c, length in K.rounds(p.solid) if d * self.k >= 2.5 and not hole else ():
                    if not inner and abs(r - face / 2) < 0.06 and length > pitch:
                        rods.append((a, c, d / 2, d / 2 - 0.6134 * pitch, pitch, 0, length, None))
        for at, d, r, minor, pitch, first, full, tip in rods:
            if 2 * r * self.k < 2.5 or abs(d[n]) > 0.05:
                continue
            T = lambda u, w, at=at, d=d: (at[h] + u * d[h] - w * d[v], at[v] + u * d[v] + w * d[h])               # noqa: E731

            def bare(u, r=r, at=at, d=d, T=T):
                for w in (-0.75, 0, 0.75):
                    a, b = T(u, w * r)
                    i, m = int((b - corner[1]) * k), int((a - corner[0]) * k)
                    near = (at[n] + u * d[n]) * sg - r * math.sqrt(1 - w * w)
                    if not (0 <= i < nz and 0 <= m < nx) or abs(dist[i, m] - near) > 0.15 * r + 0.05:
                        return False
                return True
            m = max(2, math.ceil((full - first) * k))
            seen = [bare(first + (full - first) * (i + 0.5) / m) for i in range(m)]
            on = np.nonzero(np.diff(np.r_[False, seen, False].astype(int)))[0]
            for a, b in zip(on[::2], on[1::2]):
                a, b = (first + (full - first) * q / m for q in (a, b))
                if (b - a) * self.k < 0.6:
                    continue
                on_rod(self, T, (r, minor), pitch, a, b, zorder + 0.05)
                if tip and b > full - 1 / k and 2 * r * self.k >= SCHEMATIC:
                    _threads(self, T, (r, minor), pitch, full, tip, zorder + 0.05, lambda u, full=full, tip=tip: (tip - u) / (tip - full))

    def hidden(self, *keys, color="#555555", lw=0.6, zorder=8, ls=(0, (4, 2.5))):
        """Every edge of these parts, dashed: what stands behind something else."""
        h, _, v, _, n, sg = self.look
        for key in keys:
            for p in self.s.parts:
                if p.key.startswith(key):
                    segs = [((a[h], a[v]), (b[h], b[v])) for a, b in _edges(p.solid, n)]
                    c = LineCollection(segs, colors=color, linewidths=lw, linestyles=[ls], zorder=zorder)
                    self.ax.add_collection(c, autolim=False)
                    c.set_clip_path(self.ax.patch)

    def at(self, key, a=0.5, b=0.5):
        """A point of a part in view coordinates: fractions of its extent across and up (for leader tips that follow the part)."""
        p = self.s.by.get(key) or next(q for q in self.s.parts if q.key.startswith(key))
        lo, hi = K.bounds(p.solid)
        h, v = self.look[0], self.look[2]
        return lo[h] + a * (hi[h] - lo[h]), lo[v] + b * (hi[v] - lo[v])

    def ext(self, key):
        """(across min, across max, up min, up max) of a part in this view, for dimensions."""
        return (*(self.at(key, q, 0)[0] for q in (0, 1)), *(self.at(key, 0, q)[1] for q in (0, 1)))

    # labels: the point is in part mm, the text position in paper mm
    def lead(self, x, z, px, py, s, ha="left", color=C_OUT, fs=6.6, **k):
        td.leader(self.ax, x, z, self.X(px), self.Z(py), s, **{"fs": fs, "color": color, "ha": ha, "arrow_style": "->", "font": FONT, "zorder": 30} | k)
        self.ax.texts[-1].set_annotation_clip(False)

    def dh(self, x0, x1, py, s, fs=6.4, shift=0, **k):
        """Horizontal dimension on the paper line py, with witness lines when they are asked for (from=z); `shift` moves the label sideways, mm of paper."""
        self._measured("h", x0, x1, py, k.get("ref"), s)
        self._witness([x0, x1], k.pop("ref", None), self.Z(py), False)
        td.draw_dim_h(self.ax, x0, x1, self.Z(py), s, **{"fs": fs, "font": FONT, "zorder": 30} | k)
        self._unclip()
        self.ax.texts[-1].set_x((x0 + x1) / 2 + self.sx * shift / self.k)
        self.ax.texts[-1].mates = [self.ax.lines[-1], self.ax.artists[-1]]

    def dv(self, px, z0, z1, s, fs=6.4, shift=0, **k):
        self._measured("v", z0, z1, px, k.get("ref"), s)
        self._witness([z0, z1], k.pop("ref", None), self.X(px), True)
        td.draw_dim_v(self.ax, self.X(px), z0, z1, s, **{"fs": fs, "font": FONT, "zorder": 30} | k)
        self._unclip()
        self.ax.texts[-1].set_y((z0 + z1) / 2 + self.sz * shift / self.k)
        self.ax.texts[-1].mates = [self.ax.lines[-1], self.ax.artists[-1]]

    def _measured(self, way, a, b, line, ref, label):
        """Keeps a dimension's span and line, in paper mm, and the side of the part it stands on, for nested()."""
        px, pz = (lambda q: self.x + self.sx * (q - self.x0) * self.k), (lambda q: self.y + self.sz * (q - self.z0) * self.k)
        along, over = (px, pz) if way == "h" else (pz, px)
        part = (self.y + self.h / 2 if way == "h" else self.x + self.w / 2) if ref is None else sum(over(q) for q in (ref if isinstance(ref, tuple) else (ref,))) / (len(ref) if isinstance(ref, tuple) else 1)
        self.s.dims.append(((id(self), way, line > part), *sorted((along(a), along(b))), line, label))

    def _witness(self, ends, ref, at, vert):
        if ref is None:
            return
        for e, r in zip(ends, ref if isinstance(ref, tuple) else (ref, ref)):
            xs, zs = ([r, at], [e, e]) if vert else ([e, e], [r, at])
            self.line(xs, zs, clip=False, color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=8)

    def _unclip(self):
        for q in self.ax.lines[-3:] + self.ax.artists[-1:]:
            q.set_clip_on(False)

    def text(self, x, z, s, fs=6.6, color=C_OUT, bg=False, bold=False, **k):
        self.ax.text(x, z, s, fontsize=fs, color=color, fontweight="bold" if bold else "normal", zorder=31,
                     **({"bbox": td.LBL_BG} if bg else {}), **{"ha": "center", "va": "center"} | FONT | k)

    def tag(self, x, z, s, fs=6.4):
        """A letter on the drawing, in an outlined tag of its own."""
        self.text(x, z, s, fs=fs, bold=True, bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=C_OUT, lw=0.6))

    def cross(self, x, z, r):
        self.line([x - r, x + r], [z, z], color=C_CL, lw=0.5, zorder=9)
        self.line([x, x], [z - r, z + r], color=C_CL, lw=0.5, zorder=9)

    def thread(self, p, q, d, hole=False, zorder=12):
        """The thread symbol from p to q on a part that is no catalog fastener: a stud's own thread, or with `hole` the one it goes into."""
        n = math.dist(p, q)
        c, s = (q[0] - p[0]) / n, (q[1] - p[1]) / n
        pitch = P.PITCH[d]
        _threads(self, lambda u, w: (p[0] + u * c - w * s, p[1] + u * s + w * c), (d / 2, d / 2 - 0.6134 * pitch), pitch, 0, n, zorder, hole=hole)

    def thread_end(self, x, z, d):
        """Tapped hole seen end-on: tap-drill circle (cut in the solid) and three quarters of the major diameter."""
        a = [math.radians(q) for q in range(20, 291, 5)]
        self.line([x + d / 2 * math.cos(q) for q in a], [z + d / 2 * math.sin(q) for q in a], lw=0.6, zorder=8)


# ── hidden-line removal ──
_MESH = {}
FINENESS = [0.05, 0.09]                                    # mesh deviation in mm and radians; a sheet of thousands of small parts sets it coarser


Sheet.VIEW = View


def _tri(body):
    """Mesh of a solid and its feature edges: (points, triangles, unit normals, edge ends, the two triangles at each edge)."""
    if id(body) not in _MESH:
        v, tri = KT.triangles(body, *FINENESS)
        _, first, inv = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True)
        v, tri = v[first], inv.reshape(-1)[tri]
        nm = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
        size = np.linalg.norm(nm, axis=1)
        ok = size > 1e-9
        tri, nm = tri[ok], nm[ok] / size[ok, None]
        e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
        own = np.tile(np.arange(len(tri)), 3)
        order = np.lexsort((e[:, 1], e[:, 0]))
        e, own = e[order], own[order]
        same = np.r_[(e[1:] == e[:-1]).all(axis=1), False]
        lead = np.r_[True, ~same[:-1]]
        i = np.nonzero(lead)[0]
        _MESH[id(body)] = (v, tri, nm, e[i], np.stack([own[i], np.where(same[i], own[np.minimum(i + 1, len(own) - 1)], -1)], 1), body)
    return _MESH[id(body)][:5]


def _edges(body, n, turn=0.94):
    """Edges worth drawing when looking along axis n: corners, and where a curved face turns away from the viewer."""
    v, _, nm, e, two = _tri(body)
    a, b = nm[two[:, 0]], nm[np.maximum(two[:, 1], 0)]
    sa, sb = a[:, n], b[:, n]
    show = (two[:, 1] < 0) | ((a * b).sum(1) < turn) | ((sa * sb <= 0) & (np.abs(sa - sb) > 1e-4))
    return v[e[show]]


BOX = 4000                                                 # pixels: a triangle with a larger box is painted by itself
BATCH = 1_000_000                                          # pixels tested at once


def _spans(tri, cols, rows):
    """→ (columns, rows) of the pixels a triangle can touch, with one to spare at each side."""
    lo, hi = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    for q in range(3):
        (xa, za), (xb, zb) = tri[q, :2], tri[(q + 1) % 3, :2]
        # the edge over the strip half a pixel to each side of the row, so that a level edge counts too
        za, zb, xa, xb = (za, zb, xa, xb) if za <= zb else (zb, za, xb, xa)
        u0, u1 = np.maximum(rows - 0.5, za), np.minimum(rows + 0.5, zb)
        on = u0 <= u1
        g = (xb - xa) / (zb - za) if zb - za > 1e-9 else 0
        e = np.stack([xa + g * (u0 - za), xa + g * (u1 - za)] if g or zb - za > 1e-9 else [np.full(len(rows), xa), np.full(len(rows), xb)])
        lo, hi = np.where(on, np.minimum(lo, e.min(0)), lo), np.where(on, np.maximum(hi, e.max(0)), hi)
    ok = lo <= hi
    rows, lo, hi = rows[ok], np.maximum(np.floor(lo[ok]).astype(int) - 1, cols[0]), np.minimum(np.ceil(hi[ok]).astype(int) + 1, cols[-1])
    size = np.maximum(hi - lo + 1, 0)
    return np.arange(size.sum()) - np.repeat(np.cumsum(size) - size - lo, size), np.repeat(rows, size)


def _paint(T, area, shade, dist, img, a, b, t, past, stop):
    """Paint the triangles t, in order, on the pixels of their boxes (columns a, rows b): the nearest wins, and of two as near the first."""
    wide, tall = a[1] - a[0] + 1, b[1] - b[0] + 1
    if len(t) == 1:
        of, box = t[0], (slice(b[0][0], b[1][0] + 1), slice(a[0][0], a[1][0] + 1))
        if T[of, :, 2].min() - 1e-3 > dist[box].max():             # all of it lies behind what is painted
            return
        X, Z = np.arange(a[0][0], a[1][0] + 1)[None, :], np.arange(b[0][0], b[1][0] + 1)[:, None]
        if abs(area[of]) < 0.4 * wide[0] * tall[0]:                # a sliver: only the columns it spans in each row
            X, Z = _spans(T[of], X[0], Z[:, 0])
    else:
        size = wide * tall
        nr = np.repeat(np.arange(len(t)), size)
        at = np.arange(size.sum()) - np.repeat(np.cumsum(size) - size, size)
        X, Z, of = a[0][nr] + at % wide[nr], b[0][nr] + at // wide[nr], t[nr]
    A, B, C = (np.moveaxis(T[of, q], -1, 0) for q in range(3))
    w1 = ((X - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Z - A[1])) / area[of]
    w2 = ((B[0] - A[0]) * (Z - A[1]) - (X - A[0]) * (B[1] - A[1])) / area[of]
    D = A[2] + w1 * (B[2] - A[2]) + w2 * (C[2] - A[2])
    hit = (w1 >= -1e-9) & (w2 >= -1e-9) & (w1 + w2 <= 1 + 1e-9) & (D < dist[Z, X])
    if past is not None:
        hit &= D >= past - 1e-6
    if stop is not None:
        hit &= D <= stop
    if not hit.any():
        return
    X, Z, D, of = np.broadcast_to(X, D.shape)[hit], np.broadcast_to(Z, D.shape)[hit], D[hit], np.broadcast_to(of, D.shape)[hit]
    pix = Z * dist.shape[1] + X
    order = np.lexsort((D, pix))
    first = order[np.r_[True, pix[order][1:] != pix[order][:-1]]]
    dist[Z[first], X[first]] = D[first]
    img[Z[first], X[first]] = shade[of[first]]


def _hidden_line(items, look, win, k, past, depth, speck=0.3):
    """→ (RGBA image of the nearest faces, [visible edge runs], how far off each pixel is) over the window, k pixels per part mm."""
    h, v, n, sg = look
    x0, x1, z0, z1 = win
    nx, nz = max(2, round((x1 - x0) * k)), max(2, round((z1 - z0) * k))
    dist = np.full((nz, nx), np.inf)
    img = np.zeros((nz, nx, 4))
    stop = None if past is None or not depth else past + depth
    for body, color in items:
        p, tri, nm, *_ = _tri(body)
        q = np.stack([(p[:, h] - x0) * k - 0.5, (p[:, v] - z0) * k - 0.5, p[:, n] * sg], 1)
        T = q[tri]
        lo, hi = T[..., :2].min(1), T[..., :2].max(1)
        area = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])
        shade = np.c_[np.array(to_rgb(color)) * (0.8 + 0.2 * np.abs(nm[:, n]))[:, None], np.ones(len(nm))]
        a0, b0 = np.maximum(0, np.ceil(lo - 1e-6)).astype(int).T
        a1, b1 = np.minimum([nx - 1, nz - 1], np.floor(hi + 1e-6)).astype(int).T
        t = np.nonzero((np.abs(area) > 1e-9) & (hi[:, 0] >= 0) & (lo[:, 0] <= nx - 1) & (hi[:, 1] >= 0) & (lo[:, 1] <= nz - 1) & (a1 >= a0) & (b1 >= b0))[0]
        if past is not None:
            t = t[T[t, :, 2].max(1) >= past - 1e-3]
        if stop is not None:
            t = t[T[t, :, 2].min(1) <= stop + 1e-3]
        size = (a1[t] - a0[t] + 1) * (b1[t] - b0[t] + 1)
        big = size > BOX
        run = np.cumsum(np.where(big, 0, size)) // BATCH + 2 * BATCH * np.cumsum(big | np.r_[False, big[:-1]])
        for some in np.split(t, np.nonzero(np.diff(run))[0] + 1) if len(t) else ():
            _paint(T, area, shade, dist, img, (a0[some], a1[some]), (b0[some], b1[some]), some, past, stop)
    # a pixel's own depth, or its neighbors': an edge lies on the border between two faces
    pad = np.pad(dist, 1, mode="edge")
    far = np.max([pad[1 + i:nz + 1 + i, 1 + j:nx + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)
    segs = []
    for body, _ in items:
        ends = _edges(body, n)
        A, B = (np.stack([ends[:, q, h], ends[:, q, v], ends[:, q, n] * sg], 1) for q in (0, 1))
        long = np.hypot(*(B - A)[:, :2].T) * k
        m = np.maximum(2, (long / 1.5).astype(int) + 1)
        keep = (m > 2) | (long >= speck)
        A, B, m = A[keep], B[keep], m[keep]
        if not len(m):
            continue
        nr, last = np.repeat(np.arange(len(m)), m), np.cumsum(m) - 1
        s = (np.arange(len(nr)) - np.repeat(last + 1 - m, m)) * np.repeat(1 / (m - 1), m)
        s[last] = 1
        Q = A[nr] + (B - A)[nr] * s[:, None]
        i, j = np.floor((Q[:, 1] - z0) * k).astype(int), np.floor((Q[:, 0] - x0) * k).astype(int)
        ok = (i >= -1) & (i <= nz) & (j >= -1) & (j <= nx)
        i, j = i.clip(0, nz - 1), j.clip(0, nx - 1)
        ok &= Q[:, 2] <= far[i, j] + 0.25
        if past is not None:
            ok &= Q[:, 2] >= past - 0.01
        if stop is not None:
            ok &= Q[:, 2] <= stop
        new = np.r_[True, nr[1:] != nr[:-1]]
        start = np.nonzero(ok & (new | ~np.r_[False, ok[:-1]]))[0]
        end = np.nonzero(ok & (np.r_[new[1:], True] | ~np.r_[ok[1:], False]))[0]
        segs += [(Q[u][:2], Q[w][:2]) for u, w in zip(start, end) if w > u]
    return img, segs, dist


def _wall(blank, j):
    """Thickness of the wall the fastener goes into."""
    if j.wall:
        return j.wall
    return next(b - max(a, 0) for a, b in K.along(blank, P.move(j.at, j.d, j.grip + 0.01), j.d, 200) if b > 0.05)


def _tapped(j):
    """The parts a machine thread is cut in: no nut, no rivet nut, no screw that makes its own hole."""
    if j.cat["kind"] == "set" or 0 < j.hole < j.cat["d"]:           # it runs in the thread of the wall it passes through
        return j.through
    return [j.into] if j.into and not j.nut and j.cat["kind"] != "rivet" and j.spec not in P.POINT else []


def _threads(v, T, radii, pitch, a, b, zo, at=lambda u: 1, hole=False):
    """The schematic form from a to b along T's axis: long thin lines at the crests, shorter thick ones at the roots."""
    r, minor = radii
    gap = max(pitch, THREAD_GAP / v.k)
    v.s.symbolic |= gap > pitch
    n = max(1, round((b - a) / gap))
    gap = (b - a) / n
    if hole:
        v.poly([T(a, -r), T(b, -r), T(b, r), T(a, r)], fc="white", lw=0.8, zorder=zo)

    def line(u, w, lw):
        (x0, y0), (x1, y1) = T(u, -w * at(u)), T(u, w * at(u))
        v.line([x0, x1], [y0, y1], color=C_OUT, lw=lw, ls="-", zorder=zo + 0.3)

    for i in range(n):
        if i:
            line(a + i * gap, r, 0.35)
        line(a + (i + 0.5) * gap, minor, 0.9)


def on_rod(v, T, radii, pitch, a, b, zo):
    """The thread on a rod from a to b along T's axis: a line at every crest and root, or the two root lines alone where it is too narrow on paper."""
    r, minor = radii
    if 2 * r * v.k >= SCHEMATIC:
        return _threads(v, T, radii, pitch, a, b, zo)
    root = min(minor, max(r - ROOT_GAP / v.k, r / 2))
    for w in (-root, root):
        (x0, y0), (x1, y1) = T(a, w), T(b, w)
        v.line([x0, x1], [y0, y1], color=C_OUT, lw=0.4, ls="-", zorder=zo + 0.3)


def _thread_of(j):
    """→ its root radius, its pitch (0: not known) and where it starts, from the seat of the head."""
    c, (tpi, long) = j.cat, P.THREAD.get(j.spec, (None, None))
    pitch = 25.4 / tpi if tpi else 0 if j.spec in P.POINT or j.spec in P.THREAD else P.PITCH.get(c["d"], 0)
    minor = c["d"] / 2 - 0.6134 * (pitch or P.PITCH.get(c["d"], c["d"] * 0.16))
    return minor, pitch, max(0, c["L"] - long * 25.4 if long else c["L"] - c.get("thread_min", c["L"]))


def symbol(v, j, at, d, z=8, bare=False):
    """The fastener in section, thread and all, from its catalog sizes; `at` and `d` are its head and direction in the view. `bare`: only the thread of
    the hole it goes into. Threads after ASME Y14.6 and ISO 6410-1: lines at crests and roots where the thread is wide enough on paper, else the root lines alone."""
    c, r = j.cat, j.cat["d"] / 2
    n = math.hypot(*d)
    dr, dz = d[0] / n, d[1] / n

    base = [at]

    def T(u, w):
        return base[0][0] + u * dr - w * dz, base[0][1] + u * dz + w * dr

    def poly(pts, fc, lw=0.8, zo=z):
        v.poly([T(*p) for p in pts], fc=fc, lw=lw, zorder=zo)

    def line(u0, v0, u1, v1, lw=0.5, ls="-", color=C_OUT, zo=z + 2):
        (x0, y0), (x1, y1) = T(u0, v0), T(u1, v1)
        v.line([x0, x1], [y0, y1], color=color, lw=lw, ls=ls, zorder=zo)

    def block(u0, u1, w, fc, **k):
        poly([(u0, -w), (u1, -w), (u1, w), (u0, w)], fc, **k)

    if c["kind"] == "rivet":
        hd, hh = c["head_d"] / 2, c["head_h"]
        n, w = P.tail(j)
        body = j.grip
        if j.washer:
            block(j.grip - j.washer, j.grip, 0.312 * 25.4 / 2, P.ST)
        block(0, body, r, P.SS)
        poly([(0, -hd)] + [(-hh * math.sin(math.pi * k / 12), -hd * math.cos(math.pi * k / 12)) for k in range(13)] + [(0, hd)], P.SS, zo=z + 1)
        poly([(body, -r)] + [(body + n * math.sin(math.pi * k / 12), -w / 2 * math.cos(math.pi * k / 12)) for k in range(13)] + [(body, r)], P.SS, zo=z + 1)
        if v.k > 0.8:
            for q in (-1, 1):                            # the broken mandrel left in the hollow body
                line(0, q * c["mandrel"] / 2, body + n * 0.6, q * c["mandrel"] / 2, lw=0.4)
        return
    tip, (minor, pitch, thread) = c["L"], _thread_of(j)
    big, under = SCHEMATIC <= c["d"] * v.k, sum(P.thick(q) for q in j.under)

    def threads(a, b, zo, at=lambda u: 1, hole=False):
        _threads(v, T, (r, minor), pitch, a, b, zo, at, hole)

    if j.into and not j.nut and len(P.POINT.get(j.spec, ())) != 1:     # the hole's own thread: past the screw's tip, right through a plate
        end = j.grip + (j.tap or _wall(v.s.by[j.into].blank, j))
        if not big:
            for q in (-1, 1):
                line(j.grip, q * r, end, q * r, lw=0.4, zo=z - 1)
        elif bare or end > tip - under + 0.2:
            threads(j.grip if bare else max(tip - under, j.grip), end, z - 0.5, hole=True)
    elif not j.into and _tapped(j) and (bare or j.grip > tip + 0.2):
        if big:
            threads(0 if bare else tip, j.grip, z - 0.5, hole=True)
        else:
            for q in (-1, 1):
                line(0, q * r, j.grip, q * r, lw=0.4, zo=z - 1)
    if bare:
        return
    if j.nut and P.CATALOG[j.nut]["kind"] == "teenut":
        n, u = P.CATALOG[j.nut], j.grip + j.wall - j.sink
        b, f = n["body_d"] / 2, n["flange_d"] / 2
        poly([(u - n["L"] + n["flange_t"], -b), (u, -b), (u, -f), (u + n["flange_t"], -f), (u + n["flange_t"], f), (u, f), (u, b), (u - n["L"] + n["flange_t"], b)], RIVNUT)
        for q in (-1, 1):                                # the prongs driven into the ply
            poly([(u, q * f), (u - 0.45 * n["L"], q * f * 0.93), (u, q * f * 0.8)], RIVNUT, lw=0.5)
    elif j.nut:
        n, u = P.CATALOG[j.nut], j.grip
        wall = u + n["flange_t"] + _wall(v.s.by[j.into].blank, j)
        end, b = u + n["flange_t"] + n["set_L"], n["body_d"] / 2
        poly([(u, -n["flange_d"] / 2), (u + n["flange_t"], -n["flange_d"] / 2), (u + n["flange_t"], -b), (wall, -b), (wall, -b * 1.35), (wall + 2.4, -b * 1.35), (wall + 2.4, -b),
              (end, -b), (end, b), (wall + 2.4, b), (wall + 2.4, b * 1.35), (wall, b * 1.35), (wall, b), (u + n["flange_t"], b), (u + n["flange_t"], n["flange_d"] / 2), (u, n["flange_d"] / 2)], RIVNUT)
    out = P.shank(j.spec)
    full = out[1][0]                                     # where the full thread ends and the point begins

    def body(u0=0):
        rows = [(u0, r), *out[1:]]
        poly([(u, -q) for u, q in rows] + [(u, q) for u, q in reversed(rows)], SCREW, zo=z + 1)

    lift = 0
    for q in reversed(j.under):
        block(lift - P.thick(q), lift, P.CATALOG[q]["od"] / 2, P.ST)
        lift -= P.thick(q)
    u = j.grip
    for q in j.back:
        w = P.CATALOG[q]
        block(u, u + P.thick(q), w.get("od", w.get("af", 0)) / 2, P.ST, zo=z + 2)
        if w["kind"] == "nyloc" and v.k > 0.4:
            block(u + P.thick(q) * 0.78, u + P.thick(q) * 0.95, w["af"] * 0.36, "#4060A0", zo=z + 2.2, lw=0.4)
        if w["kind"] == "split" and v.k > 0.4:
            for m in (-1, 1):
                line(u, m * w["od"] * 0.42, u + P.thick(q), m * w["od"] * 0.34, zo=z + 2.3)
        u += P.thick(q)
    if lift:
        base[0] = T(lift, 0)
    if c["kind"] == "flat":
        h, cone = c["head_d"] / 2, c["head_d"] / 2 - r
        body(cone)
        poly([(0, -h), (cone, -r), (cone, r), (0, h)], SCREW, zo=z + 1)
        line(cone, -r, cone, r, lw=1.2, color="white" if v.mono else SCREW, zo=z + 1.1)
        socket, start = 0.55 * c["head_h"], cone
    elif c["kind"] == "hex":
        block(0, tip, r, SCREW, zo=z + 1)
        block(-c["head_h"], 0, c["head_af"] / 2, P.ST, zo=z + 1)
        socket, start = 0, 0
    elif c["kind"] == "knob":
        block(0, tip, r, SCREW, zo=z + 1)
        block(-c["hub_h"], 0, c["hub_d"] / 2, "#5A5A62", zo=z + 1)
        block(-c["head_h"], -c["hub_h"], c["head_d"] / 2, "#5A5A62", zo=z + 1)
        socket, start = 0, 0
    elif c["kind"] == "cap":
        block(0, tip, r, SCREW, zo=z + 1)
        block(-c["head_h"], 0, c["head_d"] / 2, P.ST, zo=z + 1)
        block(-c["flange_t"], 0, c["flange_d"] / 2, P.ST, zo=z + 1.1)
        socket, start = 0, 0
    elif c["kind"] == "eye":
        block(0, tip, r, SCREW, zo=z + 1)
        rod, mid = (c["head_d"] - c["bore"]) / 4, T(-(c["head_h"] - c["head_d"] / 2), 0)
        block(-(c["head_h"] - c["head_d"] + rod), 0, c["collar_d"] / 2, P.ST, zo=z + 1)
        for q in (c["head_d"] / 2, c["bore"] / 2):
            v.circle(*mid, q, fill=True, fc=P.ST if q > c["bore"] / 2 else "white", zorder=z + 1.2)
        socket, start = 0, 0
    elif c["kind"] in ("flange_hex", "pan"):
        body()
        block(-c["head_h"], 0, c.get("head_af", c.get("head_d")) / 2, P.ST, zo=z + 1)
        if "flange_d" in c:
            block(-c["head_h"] / 4, 0, c["flange_d"] / 2, P.ST, zo=z + 1.1)
        socket, start = 0, 0
    else:
        block(0, tip, r, SCREW, zo=z + 1)
        socket, start = 0.45 * tip, 0
    if v.k < 0.4 and c["d"] * v.k < 2.5:
        return
    first = max(start, thread)
    if first > start:
        line(first, -r, first, r, lw=0.8)                # where the thread ends
    if big:
        threads(first, full, z + 1.5)
        if len(out) == 3 and out[-1][1] == 0:            # on into the point
            threads(full, tip, z + 1.5, at=lambda u: (tip - u) / (tip - full))
        if j.nut:
            n = P.CATALOG[j.nut]
            end = under + j.grip + (j.wall - j.sink + n["flange_t"] if n["kind"] == "teenut" else n["flange_t"] + n["set_L"])
            if end > tip + 0.2:
                threads(tip, end, z + 0.5, hole=True)
    for q in (-1, 1):
        if not big:                                      # thread root, clear of the outline on paper
            root = min(minor, max(r - ROOT_GAP / v.k, r / 2))
            line(first, q * root, full, q * root, lw=0.4)
        if socket and c.get("key"):
            line(0, q * c["key"] / 2, socket, q * c["key"] / 2, ls=(0, (3, 2)))
    if socket and c.get("key"):
        line(socket, -c["key"] / 2, socket, c["key"] / 2, ls=(0, (3, 2)))
    line(-c.get("head_h", 0) - 3, 0, tip + 4, 0, lw=0.6, ls="-.", color=C_CL)
