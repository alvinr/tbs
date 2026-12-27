# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_wall.py — the container as the layout drawings see it: the panels, shelf, skid, fans, pinhole holder and shell from
their definitions, with the wiring and the water lines, in one coordinate frame."""
import functools
import re

import electrical_def as D
import electrical_kit_def as KIT
import electrical_parts as EP
import container_def as C
import disc_def
import kernel as K
import scenery_def as SC
import shelf_def
import tbs_constants as t
import vent_def as V
import water_parts as WP
import waterpanel_def as W

WIRING = re.compile(r"Cct C|S-0\d|12V distribution")


def group(tag, parts, J=()):
    """Parts under a common key prefix, so that a view can pick a system by it; → (parts, joints)."""
    for p in parts:
        p.key = f"{tag}:{p.key}"
    return parts, [j for j in J if setattr(j, "through", tuple(f"{tag}:{q}" for q in j.through)) is None]


def disc():
    parts, J = disc_def.build()
    parts = [p for p in parts if p.key != "wall"]
    lo, hi = K.bounds(next(p for p in parts if p.key == "plate-a").solid)
    d = (t.PH_X - (lo[0] + hi[0]) / 2, -disc_def.AD0, t.PH_H - (lo[2] + hi[2]) / 2)            # the adapter on the wall's face
    for q in (*parts, *J):
        q.solid = K.shift(q.solid, d)
    return parts, J


def shell(*keys):
    return [p for p in C.build(frames=False)[0] if p.key in keys]


@functools.lru_cache(1)
def gear():
    """What the pinhole wall carries, and the wiring overhead."""
    wired = [p for p in EP.fitted() if EP.component(p) != "Solar Array" and not p.name.startswith(("Cct E cooler cord", "Evap Cooler"))]
    wired.append(KIT.fan_b_box())
    wired.append(next(p for p in SC.shared() if p.name.startswith("Container near top side rail")))
    skid = W.skid()
    got = [group("ep", *D.panel()), group("pan", *D.pan(on_wall=False)), group("line", wired, EP.trunk_screws()), group("skid", *skid),
           group("water", [p for p in WP.skid_fit() if not WIRING.match(p.name)]), group("shelf", *shelf_def.build()), group("cooler", *V.assembly("cooler", on_wall=False)),
           group("evap", [p for p in EP.fitted("External Power Panel") if p.name.startswith("Evap Cooler")]), group("disc", *disc()), group("shell", shell("near"))]
    return [p for g in got for p in g[0]], [j for g in got for j in g[1]]
