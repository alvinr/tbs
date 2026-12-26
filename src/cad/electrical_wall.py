# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_wall.py — the container as the layout drawings see it: the panels, shelf, skid, fans, pinhole holder and shell from
their definitions, everything else as its 3D builder draws it, in one coordinate frame."""
import functools
import re

import electrical_def as D                                  # first: it installs the recorder the builders below draw into
import borrow
import container_def as C
import disc_def
import generate_corridor_water_panel as cp
import generate_electrical_model as em
import generate_film_plane_mechanism_model as fp
import generate_ibc_model as ib
import generate_lighttrap_model as lt
import generate_pinhole_water_panel as pw
import generate_sketchup_model as ov
import generate_walkway_model as wm
import kernel as K
import shelf_def
import tbs_constants as t
import vent_def as V
import waterpanel_def as W

WIRING = re.compile(r"Cct C|S-0\d|12V distribution")


def group(tag, parts, J=()):
    """Parts under a common key prefix, so that a view can pick a system by it; → (parts, joints)."""
    for p in parts:
        p.key = f"{tag}:{p.key}"
    return parts, [j for j in J if setattr(j, "through", tuple(f"{tag}:{q}" for q in j.through)) is None]


def raw(tag, *builders, skip=()):
    return group(tag, [p for b in builders for p in borrow.parts(D.joined(b()), skip=skip)])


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
    lines = (em.power_core, em.battery, em.inverter, em.pv_disconnect, em.circuit_runs, em.conduit_clips, em.external_panel, em.light_fixtures, em.cable_trunking,
             em.near_top_rail, ov.lighting_wiring, ov.fan_wiring, ov.ep_external_wiring, lambda: pw.panel_power(include_switch=False))
    seen, wired = set(), []
    for p in D.fitted(*lines):
        spot = (p.name, tuple(round(q) for e in K.bounds(p.solid) for q in e))
        if spot not in seen and not p.name.startswith(("Cct E cooler cord", "Evap Cooler")):
            seen.add(spot)
            wired.append(p)
    skid = W.skid()
    got = [group("ep", *D.panel()), group("pan", *D.pan(on_wall=False)), group("line", wired), group("skid", *skid),
           group("water", [p for p in W.skid_fit() if not WIRING.match(p.name)]), group("shelf", *shelf_def.build()), group("cooler", *V.assembly("cooler", on_wall=False)),
           raw("evap", ov.evap_cooler, skip=("Cooler baffle", "Cooler b", "Cooler duct", "Cooler inlet")), group("disc", *disc()), group("shell", shell("near"))]
    return [p for g in got for p in g[0]], [j for g in got for j in g[1]]
