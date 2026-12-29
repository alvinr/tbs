# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_hose.py — the shape the spray bar's feed hose takes between the center tee and its first tie on the arm, at any lean of the arm.

A springy hose of a fixed length bends as evenly as it can: the curve below has the least bending of all that leave the tee straight up, reach the
tie along the arm and stay on the arm's far side. It is worked out, not measured: the real hose is tried over the whole travel (build checkpoints).
Lengths in mm from the ball center: y away from the pinhole wall, z up; a lean is in degrees from upright, away from the wall."""
import functools
import math

import numpy as np
from scipy.optimize import minimize

N = 20


@functools.lru_cache(maxsize=None)
def curve(start, tie, off, length, lean):
    """→ ([(point, direction)] from the tee's barb to the tie, the least bend radius)."""
    a = math.radians(lean)
    u, w = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    end, d, begin = tie * u + off * w, length / N, np.linspace(0, a, N)

    def points(th):
        return np.vstack([start, start + np.cumsum(np.c_[np.sin(th), np.cos(th)], 0) * d])
    rules = [dict(type="eq", fun=lambda th: points(th)[-1] - end), dict(type="ineq", fun=lambda th: points(th)[2:] @ w - off + 0.3)]
    tries = [minimize(lambda th: np.sum(np.diff(np.r_[0, th, a]) ** 2), begin + k * np.sin(np.linspace(0, 2 * math.pi, N)), constraints=rules,
                      method="SLSQP", options=dict(maxiter=150)) for k in (0, 0.8, -0.8)]
    best = min((r for r in tries if r.success), key=lambda r: r.fun)
    th = np.r_[0, best.x, a]
    turn = np.r_[0, (th[1:-2] + th[2:-1]) / 2, a]
    return [((round(float(y), 1), round(float(z), 1)), round(float(q), 3)) for (y, z), q in zip(points(best.x), turn)], float(d / abs(np.diff(th)).max())
