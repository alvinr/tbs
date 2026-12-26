# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_pan_def.py — the external power panel as the 3D view swaps it in; the parts are electrical_def's."""
import electrical_def as D
from part import RHO                                                        # noqa: F401  (the viewer reads RHO here)


def build():
    return D.pan(on_wall=False)


SWAP = {"old": D.PAN_COVERED, "anchor": ("EP box front face", "face"),
        "like": {"wall-left": "EP pan wall (left)", "wall-right": "EP pan wall (right)", "wall-bottom": "EP pan wall (bottom)", "wall-top": "EP pan wall (top)", "flange": "EP pan flange",
                 "hood-back": "Power-panel cover hood (back)", "hood-top": "Power-panel cover hood (top)", "hood-left": "Power-panel cover hood (left)", "hood-right": "Power-panel cover hood (right)",
                 "stud": "Power-panel cover hood (back)", "Solar": "Solar busbar (+) mounting screw"}}
