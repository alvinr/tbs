# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""vent_fan_a_def.py — Fan A as the 3D view swaps it in; the parts are vent_def's."""
import vent_def as V
from part import RHO                                                        # noqa: F401  (the viewer reads RHO here)


def build():
    return V.assembly("a", on_wall=False)


SWAP = {"old": r"Fan A \(exhaust\)", "anchor": ("Fan A (exhaust) louvre box flange bottom", "a-box"), "like": {}}
