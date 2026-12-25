# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_draw.py — the drawing layer under drum_sheets.py: a sheet of true-scale views cut from the solids.

A sheet is ANSI C and is laid out in paper mm; its notes always run across the bottom, above the title block. A view has its own axes in real part mm at a stated scale, so a view at 2:1 is
2:1 on the printed sheet. Labels are placed in paper mm. A fastener's internals (thread, countersink, tapped hole, rivet nut,
rivet tail) are not in the solids: symbol() draws them from the joint's catalog entry at the joint's own position.
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                             # noqa: E402
import numpy as np                                                          # noqa: E402
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle        # noqa: E402
from matplotlib.path import Path                                            # noqa: E402
from matplotlib.transforms import Bbox                                  # noqa: E402
from matplotlib.text import Annotation, Text                                # noqa: E402

import drum_def as D                                                        # noqa: E402
import kernel as K                                                          # noqa: E402
import tbs_constants as t                                                   # noqa: E402
import tbs_drawing as td                                                    # noqa: E402
from tbs_constants import C_CL, C_DIM, C_OUT                                # noqa: E402
from tbs_title_block import title_block                                     # noqa: E402

FONT = {"fontfamily": "monospace"}
TITLE, WELD, GLUE = "#0F2D5E", "#CC4422", "#8A5A2B"
SCREW, RIVNUT = "#8A8F98", "#A8763A"
BACKING, BRISTLE = "#8A8F98", "#1A1A1A"
HATCH = {"steel": "////", "6061": "\\\\\\\\", "6063": "\\\\\\\\"}
W, H = 558.8, 431.8                                      # ANSI C, landscape (mm)
MM = 1 / 25.4
SHEETS = 13
NEAR = 9                                                 # a fastener this close to the cut (deg) is turned into it


def path_of(loops):
    v, c = [], []
    for q in loops:
        v += q + [q[0]]
        c += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    return Path(v, c)


class Sheet:
    def __init__(self, n, subtitle, scale_note, parts, js, size=(W, H)):
        self.n, self.parts, self.js, (self.w, self.h) = n, parts, js, size
        self.by = {p.key: p for p in parts}
        self.d, self.said = (0, 0), []
        self.fig = plt.figure(figsize=(self.w * MM, self.h * MM), facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1], zorder=5)
        self.ax.set_xlim(0, self.w)
        self.ax.set_ylim(0, self.h)
        self.ax.axis("off")
        self.ax.patch.set_alpha(0)
        b = self.block = self.fig.add_axes([8 / self.w, 5 / self.h, 1 - 16 / self.w, 20 / self.h])
        b.axis("off")
        title_block(b, f"SHEET {n} OF {SHEETS}", drawing_title="REVOLVING LIGHT-TRAP", subtitle=subtitle, scale_note=scale_note,
                    doc_id="TBS-001 · Revolving Light-Trap", height=0.98, scale=0.85)

    def move(self, dx=0, dy=0):
        """Shift everything placed from here on by (dx, dy) paper mm: a view goes with its labels and dimensions."""
        self.d = (dx, dy)

    def joint(self, name):
        return next(j for j in self.js if j.name == name)

    def view(self, x, y, w, h, scale, x0, z0, title=None, hatch=True, bg=None):
        """Window with its lower-left corner at paper (x, y), showing part coordinates from (x0, z0)."""
        return View(self, x, y, w, h, scale, x0, z0, title, hatch, bg)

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

    def finish(self):
        """Notes under the lowest view, title block under the notes, page closed up to its content; the scales stay true."""
        self.block.set_visible(False)
        top, low = self._ink()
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

    def faults(self):
        """Labels that overlap each other, sit on the drawing without a white backing, or leave the page."""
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
        for q in texts:
            if isinstance(q, Annotation) and q.arrow_patch is not None:
                p = q.arrow_patch.get_path().interpolated(40).vertices
                p = q.arrow_patch.get_transform().transform(p) if q.arrow_patch.get_transform() is not None else p
                for m, b in zip(texts, box):
                    if m is not q and ((p[:, 0] > b.x0 + 2) & (p[:, 0] < b.x1 - 2) & (p[:, 1] > b.y0 + 2) & (p[:, 1] < b.y1 - 2)).any():
                        ink.append(f"leader of '{name(q)}' crosses: {name(m)}")
        blocks = [q for q in self.ax.get_children() if type(q).__name__ == "_NotesBlock"]
        for q in texts + blocks:
            q.set_visible(False)
        self.fig.canvas.draw()
        g = np.asarray(self.fig.canvas.buffer_rgba())[:, :, :3].min(axis=2)
        n = g.shape[0]
        for q in blocks:
            q.set_visible(True)
        for q, b in zip(texts, box):
            q.set_visible(True)
            c = g[max(0, int(n - b.y1) + 1):int(n - b.y0) - 1, max(0, int(b.x0) + 1):int(b.x1) - 1]
            if c.size and q.get_bbox_patch() is None and (c < 110).mean() > 0.012:
                ink.append(f"on the drawing ({(c < 110).mean():.0%}): {name(q)}")
        return ink

    def save(self, path, check=True):
        self.finish()
        bad = self.faults() if check else []
        if self.top - self.foot > self.h + 0.5:
            bad.append(f"sheet is {self.top - self.foot - self.h:.0f}mm taller than ANSI C")
        self.fig.savefig(path, dpi=150, facecolor="white", bbox_inches=Bbox([[0, self.foot * MM], [self.w * MM, self.top * MM]]))
        plt.close(self.fig)
        return bad


class View:
    def __init__(self, s, x, y, w, h, scale, x0, z0, title, hatch, bg):
        self.s, self.x, self.y, self.w, self.h, self.k, self.x0, self.z0, self.hatch = s, x, y, w, h, scale, x0, z0, hatch
        self.ax = s.fig.add_axes([(x + s.d[0]) / s.w, (y + s.d[1]) / s.h, w / s.w, h / s.h], zorder=2)
        self.ax.set_xlim(x0, x0 + w / scale)
        self.ax.set_ylim(z0, z0 + h / scale)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.ax.patch.set_alpha(0)
        self.x1, self.z1 = x0 + w / scale, z0 + h / scale
        self.turned = set()
        if title:
            s.title(x + w / 2, y + h + 3, title)

    # paper mm → this view's part coordinates
    def X(self, px):
        return self.x0 + (px - self.x) / self.k

    def Z(self, py):
        return self.z0 + (py - self.y) / self.k

    def add(self, patch):
        self.ax.add_patch(patch)
        patch.set_clip_path(self.ax.patch)
        return patch

    def poly(self, pts, fc="white", ec=C_OUT, lw=0.8, zorder=4, **k):
        return self.add(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=zorder, **k))

    def rect(self, x, z, w, h, **k):
        return self.poly([(x, z), (x + w, z), (x + w, z + h), (x, z + h)], **k)

    def circle(self, x, z, r, **k):
        return self.add(Circle((x, z), r, **{"fill": False, "ec": C_OUT, "lw": 0.8, "zorder": 6} | k))

    def line(self, xs, zs, clip=True, **k):
        q, = self.ax.plot(xs, zs, **{"color": C_OUT, "lw": 0.7, "zorder": 7} | k)
        q.set_clip_on(clip)
        return q

    def cl(self, *a):
        """Center line between two points."""
        self.line(a[::2], a[1::2], clip=False, color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=9)

    def face(self, p, loops, hatch=None, color=None, zorder=4, lw=1.0, breaks=True):
        weld = p.make == "weld"
        h = HATCH.get(p.mat) if (self.hatch if hatch is None else hatch) and not weld else None
        self.add(PathPatch(path_of(loops), fc=color or p.color, ec=WELD if weld else C_OUT, lw=lw, hatch=h, zorder=zorder))
        if breaks:
            self.breaks(loops, zorder)

    def breaks(self, loops, zorder):
        """Break line wherever cut material runs out of the window."""
        for axis, edge in ((0, self.x0), (0, self.x1), (1, self.z0), (1, self.z1)):
            hit = sorted(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * (edge - a[axis]) / (b[axis] - a[axis])
                         for q in loops for a, b in zip(q, q[1:] + q[:1]) if (a[axis] - edge) * (b[axis] - edge) < 0)
            lo, hi = (self.z0, self.z1) if axis == 0 else (self.x0, self.x1)
            for a, b in ((max(a, lo), min(b, hi)) for a, b in zip(hit[::2], hit[1::2]) if min(b, hi) - max(a, lo) > 0.2):
                e, m, n = 1.2 / self.k, (a + b) / 2, min(1.4 / self.k, (b - a) * 0.3)
                run = [(edge, a - e), (edge, m - n), (edge + e, m - n / 2), (edge - e, m + n / 2), (edge, m + n), (edge, b + e)]
                self.line([q[axis] for q in run], [q[1 - axis] for q in run], clip=False, lw=0.8, zorder=zorder + 0.5)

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

    # labels: the point is in part mm, the text position in paper mm
    def lead(self, x, z, px, py, s, ha="left", color=C_OUT, fs=6.6, **k):
        td.leader(self.ax, x, z, self.X(px), self.Z(py), s, **{"fs": fs, "color": color, "ha": ha, "arrow_style": "->", "font": FONT, "zorder": 30} | k)
        self.ax.texts[-1].set_annotation_clip(False)

    def dh(self, x0, x1, py, s, fs=6.4, **k):
        """Horizontal dimension on the paper line py, with witness lines when they are asked for (from=z)."""
        self._witness([x0, x1], k.pop("ref", None), self.Z(py), False)
        td.draw_dim_h(self.ax, x0, x1, self.Z(py), s, **{"fs": fs, "font": FONT, "zorder": 30} | k)
        self._unclip()

    def dv(self, px, z0, z1, s, fs=6.4, **k):
        self._witness([z0, z1], k.pop("ref", None), self.X(px), True)
        td.draw_dim_v(self.ax, self.X(px), z0, z1, s, **{"fs": fs, "font": FONT, "zorder": 30} | k)
        self._unclip()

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

    def cross(self, x, z, r):
        self.line([x - r, x + r], [z, z], color=C_CL, lw=0.5, zorder=9)
        self.line([x, x], [z - r, z + r], color=C_CL, lw=0.5, zorder=9)

    def thread_end(self, x, z, d):
        """Tapped hole seen end-on: tap-drill circle (cut in the solid) and three quarters of the major diameter."""
        a = [math.radians(q) for q in range(20, 291, 5)]
        self.line([x + d / 2 * math.cos(q) for q in a], [z + d / 2 * math.sin(q) for q in a], lw=0.6, zorder=8)


def symbol(v, j, at, d, z=8):
    """The fastener in section, thread and all, from its catalog sizes; `at` and `d` are its head and direction in the view."""
    c, r = j.cat, j.cat["d"] / 2
    n = math.hypot(*d)
    dr, dz = d[0] / n, d[1] / n

    def T(u, w):
        return at[0] + u * dr - w * dz, at[1] + u * dz + w * dr

    def poly(pts, fc, lw=0.8, zo=z):
        v.poly([T(*p) for p in pts], fc=fc, lw=lw, zorder=zo)

    def line(u0, v0, u1, v1, lw=0.5, ls="-", color=C_OUT, zo=z + 2):
        (x0, y0), (x1, y1) = T(u0, v0), T(u1, v1)
        v.line([x0, x1], [y0, y1], color=color, lw=lw, ls=ls, zorder=zo)

    def block(u0, u1, w, fc, **k):
        poly([(u0, -w), (u1, -w), (u1, w), (u0, w)], fc, **k)

    if c["kind"] == "rivet":
        hd, hh = c["head_d"] / 2, c["head_h"]
        n, w = D.tail(j)
        body = j.grip
        if j.washer:
            block(j.grip - j.washer, j.grip, 0.312 * 25.4 / 2, D.ST)
        block(0, body, r, D.SS)
        poly([(0, -hd)] + [(-hh * math.sin(math.pi * k / 12), -hd * math.cos(math.pi * k / 12)) for k in range(13)] + [(0, hd)], D.SS, zo=z + 1)
        poly([(body, -r)] + [(body + n * math.sin(math.pi * k / 12), -w / 2 * math.cos(math.pi * k / 12)) for k in range(13)] + [(body, r)], D.SS, zo=z + 1)
        if v.k > 0.8:
            for q in (-1, 1):                            # the broken mandrel left in the hollow body
                line(0, q * c["mandrel"] / 2, body + n * 0.6, q * c["mandrel"] / 2, lw=0.4)
        return
    tip, minor = c["L"], r - 0.6134 * D.PITCH[c["d"]]
    if j.into and not j.nut:                             # tapped hole: thread major diameter past the screw's tip
        p = v.s.by[j.into]
        deep = j.tap or (t.LT_STUB_FLANGE_T if j.into == "stub-top" else K.bounds(p.blank)[1][2] - K.bounds(p.blank)[0][2])
        for q in (-1, 1):
            line(j.grip, q * r, j.grip + deep, q * r, lw=0.5, zo=z - 1)
    if j.nut:
        n, u = D.CATALOG[j.nut], j.grip
        wall = u + n["flange_t"] + t.LT_HANDLE_STILE_T
        end, b = u + n["flange_t"] + n["set_L"], n["body_d"] / 2
        poly([(u, -n["flange_d"] / 2), (u + n["flange_t"], -n["flange_d"] / 2), (u + n["flange_t"], -b), (wall, -b), (wall, -b * 1.35), (wall + 2.4, -b * 1.35), (wall + 2.4, -b),
              (end, -b), (end, b), (wall + 2.4, b), (wall + 2.4, b * 1.35), (wall, b * 1.35), (wall, b), (u + n["flange_t"], b), (u + n["flange_t"], n["flange_d"] / 2), (u, n["flange_d"] / 2)], RIVNUT)
    if c["kind"] == "flat":
        h, cone = c["head_d"] / 2, c["head_d"] / 2 - r
        poly([(0, -h), (cone, -r), (tip, -r), (tip, r), (cone, r), (0, h)], SCREW, zo=z + 1)
        socket, start = 0.55 * c["head_h"], cone
    elif c["kind"] == "hex":
        block(0, tip, r, SCREW, zo=z + 1)
        block(-c["head_h"], 0, c["head_af"] / 2, D.ST, zo=z + 1)
        socket, start = 0, 0
    else:
        block(0, tip, r, SCREW, zo=z + 1)
        socket, start = 0.45 * tip, 0
    if v.k < 0.4:
        return
    for q in (-1, 1):
        line(start, q * minor, tip, q * minor)           # thread root
        if socket:
            line(0, q * c["key"] / 2, socket, q * c["key"] / 2, ls=(0, (3, 2)))
    if socket:
        line(socket, -c["key"] / 2, socket, c["key"] / 2, ls=(0, (3, 2)))
    line(-c.get("head_h", 0) - 3, 0, tip + 4, 0, lw=0.6, ls="-.", color=C_CL)
