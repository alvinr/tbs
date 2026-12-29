#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""coil_path.py — the center line of a coiled hose or cord: on every leg a helix between two straight ends. The parts drawn and the stated
length both come from it. Lengths in mm."""
import math

TURN = 8                                                      # short straight pieces to one turn


def coil_path(pts, radius, pitch, end):
    """→ [(start, end, k)] in order along the line: k counts a leg's helix pieces from 0 and is None on its straight ends, each at least `end` long."""
    out = []
    go = lambda p, d, s: tuple(a + b * s for a, b in zip(p, d))                    # noqa: E731
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])   # noqa: E731
    for a, b in zip(pts, pts[1:]):
        n = math.dist(a, b)
        d, e = tuple((q - p) / n for p, q in zip(a, b)), min(max(0.10 * n, end), 0.30 * n)
        p, length = go(a, d, e), n - 2 * e
        out.append((a, p, None))
        if length > pitch / 2:
            u = cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
            u = tuple(q / math.hypot(*u) for q in u)
            w, steps, last = cross(d, u), max(8, round(length / pitch * TURN)), p
            for k in range(1, steps + 1):
                q = 2 * math.pi * length / pitch * k / steps
                at = go(go(go(p, d, length * k / steps), u, radius * math.cos(q)), w, radius * math.sin(q))
                out.append((last, at, k - 1))
                last = at
            p = go(p, d, length)
            out.append((last, p, steps))
        out.append((p, b, None))
    return out


def path_length(path):
    return sum(math.dist(a, b) for a, b, _ in path)


def self_gap(path, r, step=3):
    """→ (clear distance, point) where a hose of radius r along the path comes nearest to itself; stretches within four diameters along it don't count."""
    at, run = [], 0.0
    for a, b, _ in path:
        n = math.dist(a, b)
        m = max(1, int(n / step))
        at += [(run + n * i / m, tuple(p + (q - p) * i / m for p, q in zip(a, b))) for i in range(m)]
        run += n
    d, p = min(((math.dist(p, q), p) for i, (s, p) in enumerate(at) for v, q in at[i + 1:] if v - s > 8 * r), default=(math.inf, None))
    return d - 2 * r, p
