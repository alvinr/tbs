# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_parts.py — every electrical part from its definition, sorted into the components of the 3D model; the drawings take what they show from here."""
import re

import electrical_def as D
import electrical_kit_def as KIT
import electrical_pan_def as PAN
import electrical_trunk_def as TRUNK
import electrical_wires_def as WIRES
from part import numbered

# which component (and tag) a part of the system belongs to, by its name: the first that fits
WHERE = (("Solar Array", "Solar Array", r"Solar Panel|Tilt Frame|PV cable"),
         ("PV Interior Terminals + Disconnect", "Power Core", r"MC4 PV.*inner|Solar busbar|PV Array Disconnect|PV[+-] pigtail|Lug: solar"),
         ("External Power Panel", "External Panel", r"MC4 PV|Cooler outlet|NEMA|WR duplex|E-stop (neck|button|contact)|Evap Cooler|Hood rod|EP (box|pan)|Power-panel cover|Cct E cooler cord"),
         ("Circuit-E Inverter", "Inverter", r"Cct E (Inverter|AC |inlet)|Inverter inlet box"),
         ("Battery Bank", "Battery", r"Battery(?!-side)|Shore charger|Main fuse|MRBF|Contactor (?!control|coil)|Lug: (battery - (ring|barrel)|main fuse|contactor)"),
         ("Conduit Clips", "Clips", r"Ceiling trunk screw|Riser trunk "),
         ("Lighting Fixtures", "Lighting", r"White LED Strip|Safelight Strip|Pull Cord|Pull Switch|Pull-switch (cord grip|jumper)"),
         ("Circuit Runs", "Circuit Runs", r"Cable (Trunking|riser)|Inverter (disconnect|fuse)|S-0\d |Fan B coiled cord|Circuit [ABDF] (?!fuse|supply)|Circuit [AB] supply P-clip|Cct [CE]|5026 neg stud|\(\+\) busbar ->|12V distribution"),
         ("Power Core", "Power Core", r""))
SOLAR_INSIDE = r"MC4 PV.*inner|Solar busbar|PV[+-] pigtail|Lug: solar"          # behind the power panel, not on the board


COVERS = ("WR duplex in-use cover", "NEMA inlet weatherproof cover", "Shore charger outlet cover", "Cct E inlet cover")     # drawn see-through


def component(p):
    return next(comp for comp, _, names in WHERE if re.match(names, p.name))


def system(phased=False):
    """→ {component: (tag, parts, joints)}: every electrical part, sorted by WHERE; `phased` = some cables in the lengths the build order puts in."""
    got = {comp: (tag, [], []) for comp, tag, _ in WHERE}
    for M in (D, KIT, PAN, TRUNK, WIRES):
        for k, things in enumerate(M.build(phased) if M is WIRES else M.build(), 1):
            for p in things:
                got[component(p)][k].append(p)
                p.own = M.__name__
    return got


def fitted(*comps, made=(KIT, TRUNK, WIRES)):
    """The bought parts and cables of these components (all of them, with none named), numbered by name; the made boards and pans are D.panel() and D.pan()."""
    return numbered(p for M in made for p in M.build()[0] if not comps or component(p) in comps)


def trunk_screws():
    """The cable trunk's screws, through its parts as fitted() numbers them."""
    parts, J = TRUNK.build()
    name = {p.key: p.name for p in parts}
    for j in J:
        j.through = [name.get(k, k) for k in j.through]
    return J


def board():
    """What the electrical panel carries, inside: gear, cables, clips and the trunk overhead."""
    return [p for p in fitted("Power Core", "Battery Bank", "Circuit-E Inverter", "PV Interior Terminals + Disconnect", "Circuit Runs", "Conduit Clips") if not re.match(SOLAR_INSIDE, p.name)]


def power_panel():
    """What the power panel in the wall carries, both sides, without the cooler and its cord."""
    return [p for p in fitted("External Power Panel", "PV Interior Terminals + Disconnect") if not p.name.startswith(("Evap Cooler", "Cct E cooler cord", "PV Array", "PV feed", "PV- feed"))]
