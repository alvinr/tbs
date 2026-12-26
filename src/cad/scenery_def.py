# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""scenery_def.py — what the 3D models show round the parts: a person for scale, the bare walls and floor of the water model, the container's
top rail over the pinhole wall, the chemistry in the tray, and the arrows that show which way the film plane's lock levers turn. Nothing
here is made or bought.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. A part's key is its name.
"""
import borrow                                               # noqa: F401  (first: the module below holds the end wall's opening)
import generate_corridor_water_panel as cp

import bought
import film_def as F
import kernel as K
import spray_tray_def as TR
import tbs_constants as t
from film_web import lock_arrows
from part import Part

SHELL, SKIN = "#EFEDE4", "#806040"
PERSON_AT, PERSON_H = (3050, 200, t.WALKWAY_H), (850, 600, 230)                # stands on the near walkway, facing the totes; legs, body, head


def _show(name, body, color, alpha):
    return Part(name, name, body, None, "", color, make="context", alpha=alpha)


def person():
    (x, y, z), (legs, torso, head) = PERSON_AT, PERSON_H
    return [_show("Person legs", K.box(x - 100, y - 80, z, 200, 160, legs), SKIN, 0.28), _show("Person torso", K.box(x - 90, y - 150, z + legs, 180, 300, torso), SKIN, 0.28),
            _show("Person head (scale 1.75m)", K.rod((x, y, z + legs + torso), (0, 0, 1), 100, head), SKIN, 0.32)]


def room():
    """The water model's own walls and floor; the other models draw the container."""
    y0, y1, z0, z1, th, w = cp.XPORT_BOX_Y0, cp.XPORT_BOX_Y1, t.XPORT_BOX_Z0, t.XPORT_BOX_Z1, t.XPORT_BOX_T, cp.END_WALL_T
    end = K.cut(K.box(t.C_LEN, 0, 0, w, t.C_WID, t.C_HGT), K.box(t.C_LEN - 1, y0 - th, z0 - th, w + 2, y1 - y0 + 2 * th, z1 - z0 + 2 * th))
    return [_show("Pinhole wall", K.box(0, -t.WALL_T, 0, t.C_LEN, t.WALL_T, t.C_HGT), SHELL, 0.30), _show("Floor", K.box(0, 0, -t.WALL_T, t.C_LEN, t.C_WID, t.WALL_T), SHELL, 0.16),
            _show("End wall (context)", end, SHELL, 0.12)]


def shared():
    """What several models show."""
    r, turns = t.CONTAINER_TOP_RAIL, lock_arrows(F.build()[1])
    for p in turns:                                          # named as the models name the lever: "BL X carriage lock lever" → "X (swing) carriage lock lever M6 BL"
        corner, way = p.name[:2], p.name[3]
        p.name = p.key = f"{way} ({'swing' if way == 'X' else 'tilt'}) carriage lock lever M6 {corner} handle turn arrow (ghost)"
    return [_show("Container near top side rail (context, 60x60 RHS)", K.box(0, t.TOP_RAIL_NEAR_YD0, t.TOP_RAIL_Z0, t.C_LEN, r, r), SHELL, 0.35), TR.bath(), *turns]


def swap(parts):
    in_water = any(p["name"] == "Person legs" for p in parts)
    out, n = bought.stand_in(parts, shared() + (person() + room() if in_water else []), "scenery_def", some=True)
    return out, n, n
