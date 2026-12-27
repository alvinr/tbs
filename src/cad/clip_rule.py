# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""clip_rule.py — how far apart a line's clips may stand and where they go, and the lean of a pipe on its clips."""
import math


def _vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def _vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def _vscale(a, s): return (a[0]*s, a[1]*s, a[2]*s)


def _vdot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def _vlen(a): return math.sqrt(_vdot(a, a))


def _vunit(a):
    L = _vlen(a)
    return (a[0]/L, a[1]/L, a[2]/L) if L > 1e-9 else (0.0, 0.0, 0.0)


PIPE_LEAN = math.radians(1)       # a turn this small is the pipe leaning, not an elbow


def run_boxes(waypoints, r):
    """Axis-aligned boxes (lo, hi) around each leg of a run of radius r — keep-out zones for ruby_clip_run."""
    V = [tuple(float(c) for c in p) for p in waypoints]
    return [(tuple(min(a[k], b[k]) - r for k in range(3)), tuple(max(a[k], b[k]) + r for k in range(3)))
            for a, b in zip(V, V[1:])]


def clip_spots(waypoints, spacing=None, band=None, thick=12.0, avoid=(), r=None, face=None, foot=40.0):
    """Where ruby_clip_run puts its clips: [((corner, size) of the clip, (corner, size) of its shim block or None)]."""
    from tbs_constants import CABLE_CLIP_SHIM_MIN
    if spacing is None:
        from tbs_constants import CABLE_CLIP_SP
        spacing = CABLE_CLIP_SP
    if band is None:      # sized to what it holds: the strap round a cable of radius r; 30mm for a 1/2in pipe
        from tbs_constants import CABLE_CLIP_STRAP
        band = 2.0 * (r + CABLE_CLIP_STRAP) if r is not None else 30.0
    V = [tuple(float(c) for c in p) for p in waypoints]
    out = []
    carry = spacing * 0.5
    last = len(V) - 2
    for k, (a, b) in enumerate(zip(V, V[1:])):
        d = _vsub(b, a)
        L = _vlen(d)
        if L < 1e-6:
            continue
        u = _vunit(d)
        lo = band if k > 0 else 0.0               # keep a clip one band-width off an interior bend (never ON the elbow)
        hi = L - band if k < last else L
        t = carry
        while t <= L:
            ax = max(abs(u[0]), abs(u[1]), abs(u[2]))
            size = tuple(thick if abs(q) == ax else band for q in u)
            half = tuple(q / 2 for q in size)

            def _clear(tt):          # the clip at tt overlaps no keep-out box (by more than 0.5mm)
                cc = _vadd(a, _vscale(u, tt))
                return all(any(cc[k] + half[k] <= lo_[k] + 0.5 or cc[k] - half[k] >= hi_[k] - 0.5 for k in range(3))
                           for lo_, hi_ in avoid)
            t0 = min(max(t, lo), hi) if lo <= hi else L / 2
            if avoid and not _clear(t0):     # slide along the run (nearest first) until clear of every keep-out
                for step in range(1, int(spacing / 10)):
                    cand = [tt for tt in (t0 - step * 10, t0 + step * 10) if (lo if lo <= hi else 0) <= tt <= (hi if lo <= hi else L)]
                    ok = [tt for tt in cand if _clear(tt)]
                    if ok:
                        t0 = ok[0]
                        break
            c = _vadd(a, _vscale(u, t0))
            block, fb = None, face(c) if face else None
            if fb:
                fa, plane = fb
                back = c[fa] - half[fa] if plane < c[fa] else c[fa] + half[fa]
                if abs(back - plane) > CABLE_CLIP_SHIM_MIN:
                    ext = [size[k] if size[k] == thick else max(foot, size[k]) for k in range(3)]
                    lo_ = [c[k] - ext[k] / 2 for k in range(3)]
                    lo_[fa], ext[fa] = min(back, plane), abs(back - plane)
                    block = tuple(lo_), tuple(ext)
            out.append(((tuple(q - h for q, h in zip(c, half)), size), block))
            t += spacing
        carry = t - L                                  # keep the cadence continuous across vertices
    return out
