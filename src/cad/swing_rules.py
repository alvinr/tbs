# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""swing_rules.py — what the hinged panel's swing is tested against, for sweep.py and the old check_swing_sweep.py."""
import re

REGION = (-1000, 2700, -45, 2400, 0, 2400)   # X, Yd, Z window the swing can reach at the door end (both walls)
LT_DESIGNED_CONTACT = re.compile(r"EPDM|brush|bristle|^Casting foam pad", re.I)
LT_START_DEG = 0.5                           # the first fraction of a degree is the seal and butt line opening


def stowed():
    """Items carried INSIDE for transport, at their stowed positions (tbs_constants) — the swing must clear them too."""
    import tbs_constants as t
    n, th, foam = t.SOLAR_N, t.SOLAR_PANEL_T, t.SOLAR_STOW_FOAM
    sy0 = t.SOLAR_REST_FACE_YD
    return {"Solar panels (stowed, on edge)": [t.SOLAR_STOW_X0, sy0, t.SOLAR_STOW_Z0, t.SOLAR_STOW_X0 + t.SOLAR_PANEL_L,
                                               sy0 + n * th + (n - 1) * foam, t.SOLAR_STOW_Z0 + t.SOLAR_PANEL_W],
            "Left rail sections (stowed on the far walkway)": [t.FP_RAIL_STOW_X0, t.FP_RAIL_STOW_YD[0], t.WALKWAY_H,
                                                              t.FP_RAIL_STOW_X0 + t.LEFT_CUT_YD - t.FP_CORNER_SEAT_PLATE_T, t.FP_RAIL_STOW_YD[1] + t.FP_RAIL_WEB,
                                                              t.WALKWAY_H + t.FP_RAIL_FLANGE]}
