# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""vent_fan_b_def.py — Fan B as the 3D view swaps it in; the parts are vent_def's."""
import vent_def as V
from part import RHO                                                        # noqa: F401  (the viewer reads RHO here)


def build():
    return V.assembly("b", on_wall=False)


SWAP = {"old": r"Fan B \(intake\)", "anchor": ("Fan B (intake) louvre adapter plate bottom", "b-adapter"), "like": {}}
