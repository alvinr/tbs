# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_left_def.py — the left walkway's floor legs and sub-plate alone, for a 3D model that shows only that part of the walkway
(the light trap). In a model with the whole walkway, walkway_def has already taken their place and this rule finds nothing."""
import walkway_def as D
from part import build as _drilled

RHO = D.RHO


def build():
    P, J = [], []
    D.left_support(lambda *a, **k: P.append(D.Part(*a, **k)), J)
    return _drilled(P, J)


SWAP = {"old": r"Left (cantilever \d|floor-anchor sub-plate)", "anchor": ("Left floor-anchor sub-plate", "sub-left"), "like": {"lc": "Left cantilever", "Foot bolt": "Left cantilever", "Sub-plate screw": "Left floor-anchor"}}
