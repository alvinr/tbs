# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hole_check.py — is every hole on the fab sheets located both ways?

    python hole_check.py [system ...] [--jobs 6]          # exit 1 when a hole's center has no dimension across or up

Every round hole of every part that a fab sheet shows in outline, whichever way the hole runs. Each of its center's two coordinates has to be
the end of a dimension in some view of that part on that sheet, or lie on a center line drawn there, or be one of a row: whole steps of a
dimension that runs from hole to hole. Holes that another sheet, a note or a table locates are in ELSEWHERE with the reason.
"""
import argparse
import importlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import container_all  # noqa: F401 — first: it sets the path to the constants
import kernel as K
import sheet as S

FAB = {
    "disc": ["holder-sheet2.", "holder-sheet5."], "film": ["plane-f"], "shelf": ["sheet4.", "sheet5."],
    "drum": ["sheet2.", "sheet3.", "sheet6.", "sheet11."], "panel": ["sheet6.", "sheet11.", "sheet12.", "sheet18.", "sheet19.", "sheet20."],
    "walkway": ["cutsheets", "support-detail", "walkway-sheet10.", "walkway-sheet11.", "grp-cutplan"],
    "spray": ["bar-sheet10.", "bar-sheet11.", "bar-sheet12.", "bar-sheet13.", "bar-sheet14."], "ibc": ["frame-sheet4.", "frame-sheet5.", "frame-sheet8.", "plate-schedule"],
    "electrical": ["sheet8.", "sheet9.", "sheet10.", "sheet11.", "sheet12."], "vent": ["sheet3.", "sheet4.", "sheet5."],
}
ELSEWHERE = [                                             # (start of the PNG name, part key, diameter or None): holes a note or another view locates
    ("film-plane-f2", r"-rl-rail$|-rl-stub$", 3.4),       # match-drilled from the stop; the text under Detail S gives where they come
    ("film-plane-f2", r"-rl-(rail|stub)$", 9.0), ("film-plane-f2", r"-rl-stub$", 6.6),          # "on its centerline"
    ("film-plane-f2", r"-rl-removable$", 5.0),            # the thumb screw's tap: "on its centerline"
    ("film-plane-f2", r"-rl-removable$", 8.2),            # "9mm inboard of its centerline"
    ("film-plane-f3", r"-axle$", None),                   # on the axle's own axis
    ("film-plane-f8", r"^frame-fr-(left|right)$", 3.3),   # View C's "25mm (all 28)"
    ("film-plane-f9", r"^TL-rl-saddle-near-back$", None), # the same plate as View A's
    ("spray-bar-sheet13", r"^cl-saddle-", 6.6),           # across the strap on the blank, View B; 32mm apart on View A
]
NEAR = 0.25                                               # mm of paper


def check(job):
    system, png = job
    seen, lines, views = [], [], []
    see, cut, cl = S.View.see, S.View.cut, S.View.cl

    def noted(v, only=None, skip=(), *a, **k):
        seen.extend(v._picked(only, skip))
        views.append((v, {p.key for p in v._picked(only, skip)}))
        return see(v, only, skip, *a, **k)

    def opened(v, at, only=None, skip=(), *a, **k):
        views.append((v, {p.key for p in v._picked(only, skip)}))
        return cut(v, at, only, skip, *a, **k)

    def ruled(v, *a):
        lines.append((v, a))
        return cl(v, *a)
    S.View.see, S.View.cut, S.View.cl = noted, opened, ruled
    S.Sheet.SHORTEN = False
    s = importlib.import_module(system + "_sheets").SHEETS[png]()

    at_holes = {}                                                # (part key, axis): the centers of its holes there

    def located(key, axis, q):
        for v, keys in views:
            for w, i, n in (("h", 0, 0), ("v", 2, 1)):
                if key not in keys or v.look[i] != axis:
                    continue
                at = v.x + v.sx * (q - v.x0) * v.k if w == "h" else v.y + v.sz * (q - v.z0) * v.k
                ends = [(d[1], d[2]) for d in s.dims if d[0][:2] == (id(v), w)]
                rule = [a[n] for u, a in lines if u is v and abs(a[n] - a[n + 2]) < 0.01]
                if any(abs(at - e) < NEAR for d in ends for e in d) or any(abs(q - e) * v.k < NEAR for e in rule):
                    return True
                on = [v.x + v.sx * (c - v.x0) * v.k if w == "h" else v.y + v.sz * (c - v.z0) * v.k for c in at_holes[key, axis]]
                pitch = [(a, b) for a, b in ends if b - a > 1 and all(any(abs(e - c) < NEAR for c in on) for e in (a, b))]
                if any(abs((at - a) / (b - a) - round((at - a) / (b - a))) * (b - a) < NEAR for a, b in pitch):
                    return True
        return False
    out = set()
    for p in seen:
        if p.make not in ("bought", "context"):
            got = [(n, c) for n in range(3) for c, _ in K.holes(p.solid, n)]
            at_holes.update({(p.key, k): {round(c[k], 2) for n, c in got if k != n} for k in range(3)})
    for p in {p.key: p for p in seen if p.make not in ("bought", "context")}.values():
        for n in range(3):
            for c, r in K.holes(p.solid, n):
                lost = [k for k in range(3) if k != n and not located(p.key, k, c[k])]
                if lost and not any(png.startswith(w) and re.search(q, p.key) and (d is None or abs(2 * r - d) < 0.05) for w, q, d in ELSEWHERE):
                    out.add((p.key, p.name, round(2 * r, 2), tuple(round(q, 1) if k != n else "XYZ"[n] for k, q in enumerate(c)), " and ".join("XYZ"[k] for k in lost)))
    return png, sorted(out, key=str)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("systems", nargs="*")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    jobs = [(q, p) for q in a.systems or FAB for p in importlib.import_module(q + "_sheets").SHEETS if any(w in p for w in FAB[q])]
    bad = 0
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=1) as pool:
        for png, lost in pool.map(check, jobs):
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
