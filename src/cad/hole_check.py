# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hole_check.py — is every hole on the fab sheets located both ways?

    python hole_check.py [system ...] [--jobs 6]          # exit 1 when a hole's center has no dimension across or up

Every round hole of every part that a fab sheet shows in outline or cuts through the hole's axis, inside the view, whichever way the hole
runs; and every circle drawn on a flat pattern, a view that shows no part of the 3D model. Each of its center's two coordinates has to be
the end of a dimension in some view of that part on that sheet, or lie on a center line drawn there, or be one of a row: whole steps of a
dimension that runs from hole to hole, or be stated in the sheet's hole table or ordinates. A chain counts only when it starts from something that is not a hole (an edge, a center line). Holes
that a note or another view locates are in ELSEWHERE with the reason. A sheet that sends the reader to another one is in POINT: its holes
pass only when it names that sheet and that sheet locates a hole on the same line, or its mirror image across the container. A hole
seen only in section also passes when another sheet of the set locates it, and one on a flat pattern when it is of an even bolt circle whose
diameter the sheet writes.
"""
import argparse
import importlib
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import container_all  # noqa: F401 — first: it sets the path to the constants
import kernel as K
import sheet as S
import sheets
from tbs_constants import C_OUT, C_WID

FAB = {
    "disc": ["holder-sheet2.", "holder-sheet5.", "holder-sheet7."], "film": ["plane-f"], "shelf": ["sheet4.", "sheet5."],
    "drum": ["sheet2.", "sheet3.", "sheet6.", "sheet11.", "sheet14."], "panel": ["sheet6.", "sheet11.", "sheet12.", "sheet18.", "sheet19.", "sheet20.", "sheet21.", "sheet22.", "sheet23."],
    "walkway": ["cutsheets", "support-detail", "walkway-sheet9.", "walkway-sheet10.", "walkway-sheet11.", "walkway-sheet12.", "grp-cutplan"],
    "spray": ["bar-sheet10.", "bar-sheet11.", "bar-sheet12.", "bar-sheet13.", "bar-sheet14."], "ibc": ["frame-sheet4.", "frame-sheet5.", "frame-sheet8.", "plate-schedule", "stacking-sheet7."],
    "electrical": ["sheet8.", "sheet9.", "sheet10.", "sheet11.", "sheet12.", "sheet13.", "sheet14."], "vent": ["sheet3.", "sheet4.", "sheet5.", "sheet6.", "sheet7."],
}
ELSEWHERE = [                                             # (start of the PNG name, part key, diameter or None): holes a note or another view locates
    ("lighttrap-sheet2", r"^flat [12]$", 18),              # "both panels are drilled alike": the ring rivets on one, the mullion rivets on the other
    ("film-plane-f2", r"-rl-rail$|-rl-stub$", 3.4),       # match-drilled from the stop; the text under Detail S gives where they come
    ("film-plane-f2", r"-rl-(rail|stub)$", 9.0), ("film-plane-f2", r"-rl-stub$", 6.6),          # "on its centerline"
    ("film-plane-f2", r"-rl-removable$", 5.0),            # the thumb screw's tap: "on its centerline"
    ("film-plane-f2", r"-rl-removable$", 8.2),            # "9mm inboard of its centerline"
    ("film-plane-f2", r"-rl-lip-(bottom|top)-", 2.5),     # Detail L: "on the bar's centerline"
    ("film-plane-f3", r"-axle$", None),                   # on the axle's own axis
    ("film-plane-f8", r"^frame-fr-(left|right)$", 3.3),   # View C's "25mm (all 28)"
    ("film-plane-f9", r"^TL-rl-saddle-near-back$", None), # the same plate as View A's
    ("hingepanel-sheet19", r"^bn-(spacer|sleeve)", None),   # the bore of a sleeve cut from tube, on its own axis
    ("hingepanel-sheet19", r"^bn-out$", None),            # the box's outer wall takes the frame's box and tie bolts: the elevation, where the box is dashed
    ("hingepanel-sheet20", r"^rib-far-int$", None),       # the exterior rib over again, seen in the fitting steps
    ("hingepanel-sheet20", r"^(lf|hb)-", None),           # the frame the skins hang on, shown for place
    ("walkway-sheet9", r"^flat 1$", 8.6),                 # Detail H's screws: the same grate holes as in the table
    ("walkway-sheet10", r"^rc-n-shelf$", 5.0),            # dashed on the plate's face, in line with its bolt holes
    ("support-detail-sheet2", r"^(ply-board|board-near)$", None),   # the boards' holes are set out on Sheet 3
    ("support-detail-sheet2", r"^brk-near-1$", 6.6),      # the bracket of Plate Schedule Sheet 2
    ("lighttrap-sheet11", r"^cap-top$", 11.0),            # the cap's own plan, Sheet 6: R356.8mm on the stile's axis
    ("ibc-frame-sheet8", r"^rpb-", 6.8),                  # the same bracket as Plate Schedule Sheet 2's
    ("electrical-sheet1", r"^clip-[2-7]$", 6.8),         # seven clips alike: the first is drawn, Sheet 14
    ("electrical-sheet1", r"^Cct E inlet plate", None),   # the inverter outlet's plate, Sheet 9
    ("electrical-sheet1", r"^hood-shore charger$", None), # the screen's own blank, Sheet 12
    ("shelf-sheet5", r"^leaf-wall$", 6.55),               # the bought hinge's own pin bore, not drilled
    ("spray-bar-sheet13", r"^cl-saddle-", 6.6),           # across the strap on the blank, View B; 32mm apart on View A
]
POINT = {                                                 # {sheet: {the sheet it points to: the words that say so}}; itself when a view stands for its mirror image
    "ibc-frame-sheet4.png": {"ibc-frame-sheet4.png": "mirror"},
    "ibc-frame-sheet8.png": {"ibc-frame-sheet4.png": "on Sheet 4", "ibc-plate-schedule-sheet1.png": "Plate Schedule Sheet 1", "ibc-plate-schedule-sheet2.png": "Plate Schedule Sheet 2"},
    "support-detail-sheet1.png": {"support-detail-sheet3.png": "set out on Sheet 3"},
    "hingepanel-sheet20.png": {"hingepanel-sheet11.png": "(Sheet 11)"},
    "hingepanel-sheet12.png": {"hingepanel-sheet19.png": "bolt holes: Sheet 19"},
    "electrical-sheet9.png": {"electrical-sheet8.png": "cutouts: Sheet 8"},
    **{f"electrical-sheet{n}.png": {f"electrical-sheet{m}.png": "Sheets 13 and 14" for m in (13, 14)} for n in (10, 11, 12)},
    "ibc-plate-schedule-sheet1.png": {"ibc-plate-schedule-sheet3.png": "PLATE 7 (Sheet 3)"},
}
ONLY = ", in section only"
NEAR = 0.25                                               # mm of paper


def check(job):
    system, png = job
    seen, sliced, lines, views, cuts, rounds = [], [], [], [], {}, []
    see, cut, cl, circle, drawn = S.View.see, S.View.cut, S.View.cl, S.View.circle, S.View.line
    strokes = {}

    def noted(v, only=None, skip=(), *a, **k):
        seen.extend(v._picked(only, skip))
        views.append((v, {p.key for p in v._picked(only, skip)}))
        return see(v, only, skip, *a, **k)

    def opened(v, at, only=None, skip=(), *a, **k):
        views.append((v, {p.key for p in v._picked(only, skip)}))
        cuts[id(views[-1][1])] = at
        sliced.extend(v._picked(only, skip))
        return cut(v, at, only, skip, *a, **k)

    def ruled(v, *a):
        lines.append((v, a))
        return cl(v, *a)

    def ringed(v, x, z, r, **k):
        if not k.get("ls") and k.get("fc", "white") in ("white", "none", C_OUT):       # dashed: a circle for reference; colored: a part
            rounds.append((v, round(x, 2), round(z, 2), r))
        return circle(v, x, z, r, **k)

    def stroked(v, xs, zs, *a, **k):
        if len(xs) == 2 and 0 < abs(xs[1] - xs[0]) < 20 and abs(abs(xs[1] - xs[0]) - abs(zs[1] - zs[0])) < 0.01:
            at = (v, round(sum(xs) / 2, 2), round(sum(zs) / 2, 2), abs(xs[1] - xs[0]) / 2)
            strokes[at] = strokes.get(at, 0) + 1
            if strokes[at] == 2:                           # an x marks a hole
                rounds.append(at)
        return drawn(v, xs, zs, *a, **k)
    S.View.see, S.View.cut, S.View.cl, S.View.circle, S.View.line = noted, opened, ruled, ringed, stroked
    S.Sheet.SHORTEN = False
    sheets_ = importlib.import_module(system + "_sheets").SHEETS
    if system == "drum":                                   # its own section, by the angle round the drum; at 0 it is the X-Z plane
        import drum_draw
        turned = drum_draw.View.cut

        def swung(v, az, only=None, skip=(), *a, **k):
            if az % 180 == 0:
                views.append((v, {p.key for p in v._picked(only, skip)}))
                cuts[id(views[-1][1])] = 0
                sliced.extend(v._picked(only, skip))
            return turned(v, az, only, skip, *a, **k)
        drum_draw.View.cut = swung
    s = sheets_[png]()

    at_holes = {}                                                # (part key, axis): the centers of its holes there
    known = {}

    def anchored(key, axis):
        """Along one axis of a part: what its dimensions fix, starting from anything that is not a hole, and the dimensions from hole to hole."""
        if (key, axis) not in known:
            spans, fixed = [], {(q, 0.06) for q in s.given.get((key, axis), ())}
            frames = [(key, *axis)] if isinstance(key, S.View) else [(v, w, n) for v, keys in views for w, i, n in (("h", 0, 0), ("v", 2, 1)) if key in keys and v.look[i] == axis]
            for v, w, n in frames:
                o, sg, z = (v.x, v.sx, v.x0) if w == "h" else (v.y, v.sz, v.z0)
                for d in s.dims:
                    if d[0][:2] == (id(v), w):
                        a, b = (z + (e - o) / v.k / sg for e in d[1:3])
                        m = int(q[1]) if (q := re.match(r"(\d+)× [\d.]+mm", d[4])) else 1          # "4× 150mm = 600mm": one step of the row
                        spans += [(a, a + (b - a) / m, NEAR / v.k), (a, b, NEAR / v.k)]
                fixed |= {(a[n], NEAR / v.k) for u, a in lines if u is v and abs(a[n] - a[n + 2]) < 0.01}
            hole = lambda q, tol: any(abs(q - c) < tol for c in at_holes[key, axis])
            fixed |= {(e, tol) for a, b, tol in spans for e in (a, b) if not hole(e, tol)}
            hops = [(a, b, tol) for a, b, tol in spans if hole(a, tol) and hole(b, tol)]
            on = lambda q, tol: any(abs(q - f) < max(tol, u) for f, u in fixed)
            size = -1
            while size < len(fixed):
                size = len(fixed)
                fixed |= {(e, tol) for a, b, tol in spans if on(a, tol) or on(b, tol) or on((a + b) / 2, tol) for e in (a, b)}
            known[key, axis] = fixed, [(a, b, tol) for a, b, tol in hops if any(on(c, tol) and abs((c - a) / (b - a) - round((c - a) / (b - a))) * abs(b - a) < tol for c in at_holes[key, axis])]
        return known[key, axis]

    def located(key, axis, q):
        fixed, hops = anchored(key, axis)
        return any(abs(q - f) < tol for f, tol in fixed) or any(abs((q - a) / (b - a) - round((q - a) / (b - a))) * abs(b - a) < tol for a, b, tol in hops)
    def in_a_window(key, n, c):
        """A view cropped short of a hole does not show it, nor does a section beside it."""
        for v, keys in views:
            if key in keys and (v.look[4] == n or abs(cuts.get(id(keys), c[v.look[4]]) - c[v.look[4]]) < 0.6):
                (a, b), (d, e) = sorted(v.ax.get_xlim()), sorted(v.ax.get_ylim())
                if (v.look[0] == n or a <= c[v.look[0]] <= b) and (v.look[2] == n or d <= c[v.look[2]] <= e):
                    return True
        return False

    def on_its_axis(p, n, c):
        """The bore of a sleeve or a turned part."""
        lo, hi = K.bounds(p.solid)
        a, b = (k for k in range(3) if k != n)
        return abs(hi[a] - lo[a] - hi[b] + lo[b]) < 0.3 and all(abs(c[k] - (lo[k] + hi[k]) / 2) < 0.1 for k in (a, b)) and p.key not in outlined
    out, held = set(), set()
    outlined = {p.key for p in seen}
    for p in [*sliced, *seen]:
        if p.make not in ("bought", "context"):
            got = [(n, c) for n in range(3) for c, _ in K.holes(p.solid, n)]
            at_holes.update({(p.key, k): {round(c[k], 2) for n, c in got if k != n} for k in range(3)})
    for p in {p.key: p for p in [*sliced, *seen] if p.make not in ("bought", "context")}.values():
        for n in range(3):
            for c, r in K.holes(p.solid, n):
                if not in_a_window(p.key, n, c) or on_its_axis(p, n, c):
                    continue
                line = (n, *(round(q, 1) for k, q in enumerate(c) if k != n))
                lost = [k for k in range(3) if k != n and not located(p.key, k, c[k])]
                if not lost or any(png.startswith(w) and re.search(q, p.key) and (d is None or abs(2 * r - d) < 0.05) for w, q, d in ELSEWHERE):
                    held.add(line)
                else:
                    out.add((line, p.key, p.name + ("" if p.key in outlined else ONLY), round(2 * r, 2), tuple(round(q, 1) if k != n else "XYZ"[n] for k, q in enumerate(c)), " and ".join("XYZ"[k] for k in lost)))
    s.finish()                                             # sets the notes
    said = " ".join(sheets.words(s.fig)).replace("\n", " ")

    def on_circle(x, z, like):
        """One of a set evenly spaced on a bolt circle about the view's origin, or alone at a radius, that the sheet writes; one stands on an axis."""
        d = math.hypot(x, z)
        if d < 1:
            return False
        ring = sorted(math.degrees(math.atan2(b, a)) % 360 for a, b in like if abs(math.hypot(a, b) - d) < 0.05)
        steps = [round((b - a) % 360, 1) for a, b in zip(ring, ring[1:] + ring[:1])]
        words = [f"R{q}mm" for q in (f"{d:.1f}", f"{d:.0f}")] if len(ring) == 1 else [f"Ø{q} PCD" for q in (f"{2 * d:.1f}", f"{2 * d:.0f}")]
        return max(steps) - min(steps) < 0.2 and any(min(a % 90, 90 - a % 90) < 0.1 for a in ring) and any(q in said for q in words)
    shown = {id(v) for v, _ in views}
    flat = {}
    for v, x, z, r in rounds:
        if id(v) not in shown:
            flat.setdefault(id(v), (v, []))[1].append((x, z, r))
    for i, (v, got) in enumerate(flat.values(), 1):
        at_holes.update({(v, ("h", 0)): {q[0] for q in got}, (v, ("v", 1)): {q[1] for q in got}})
        for x, z, r in got:
            if on_circle(x, z, [q[:2] for q in got if q[2] == r]):
                continue
            lost = [w for w, n, q in (("h", 0, x), ("v", 1, z)) if not located(v, (w, n), q)]
            if lost and not any(png.startswith(w) and re.search(q, f"flat {i}") and abs(2 * r - d) < 0.05 for w, q, d in ELSEWHERE if d):
                out.add(((png, i, x, z), f"flat {i}", "hole mark on a flat pattern", round(2 * r, 2), (x, z), " and ".join({"h": "across", "v": "up"}[w] for w in lost)))
    return png, sorted(out, key=str), held, said


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("systems", nargs="*")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    jobs = [(q, p) for q in a.systems or FAB for p in importlib.import_module(q + "_sheets").SHEETS if any(w in p for w in FAB[q])]
    bad, system_of = 0, {p: q for q, p in jobs}
    flip = lambda y: round(C_WID - y, 1)
    across = lambda q: (0, flip(q[1]), q[2]) if q[0] == 0 else (2, q[1], flip(q[2])) if q[0] == 2 else q
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=1) as pool:
        got = {png: q for png, *q in pool.map(check, jobs)}
        for png, (lost, _, said) in got.items():
            there = {q for to, words in POINT.get(png, {}).items() if to in got and words in said for q in got[to][1]}
            lost = [q for q in lost if not {q[0], across(q[0])} & there]
            made = {h for other in got if system_of[other] == system_of[png] for h in got[other][1]}
            lost = [q[1:] for q in lost if not (q[2].endswith(ONLY) and {q[0], across(q[0])} & made)]        # cut on a detail: another sheet of the set makes the part
            bad += len(lost)
            print(f"{png}: {len(lost)} holes not located" if lost else f"{png}: ok")
            by = {}
            for key, name, d, c, way in lost:
                by.setdefault((key, name, d, way), []).append(c)
            for (key, name, d, way), cs in by.items():
                print(f"    {key} ({name}) {len(cs)}× Ø{d}, no {way}: {' '.join(map(str, cs[:6]))}{' …' if len(cs) > 6 else ''}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
