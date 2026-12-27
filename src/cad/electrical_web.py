# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_web.py — the electrical system's 3D model: the board with its battery and inverter, the power panel outside, the solar panels, the
lights, and every cable from the fuse box to its load."""
import re

import borrow                                               # noqa: F401  (first: the module below holds the label table)
import generate_electrical_model as em

import electrical_def as D
import electrical_kit_def as KIT
import electrical_pan_def as PAN
import electrical_trunk_def as TRUNK
import electrical_wires_def as WIRES
import kernel as K
import panel_def as LT
import scenery_def as SC
import shelf_def as SH
import tbs_constants as t
from part import Part
from webmodel import Model, pick

SHELL = "#EFEDE4"
TAGS = ["Context", "Context Loads", "Solar Array", "Power Core", "Battery", "External Panel", "Inverter", "Circuit Runs", "Clips", "Lighting", "Labels"]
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


def system():
    """→ {component: (tag, parts, joints)}: every electrical part, sorted by WHERE."""
    got = {comp: (tag, [], []) for comp, tag, _ in WHERE}
    for M in (D, KIT, PAN, TRUNK, WIRES):
        for k, things in enumerate(M.build(), 1):
            for p in things:
                got[next(comp for comp, _, names in WHERE if re.match(names, p.name))][k].append(p)
    return got


def container():
    """The floor and the pinhole wall, which carries nearly all of it; the other walls and the roof would stand in the way."""
    return [Part("floor", "Floor (context)", K.box(0, 0, -t.WALL_T, t.C_LEN, t.C_WID, t.WALL_T), None, "", SHELL, make="context", alpha=0.22),
            Part("wall", "Pinhole Wall (context)", K.box(0, -t.WALL_T, 0, t.C_LEN, t.WALL_T, t.C_HGT), None, "", SHELL, make="context", alpha=0.10),
            next(p for p in SC.shared() if p.name.startswith("Container near top side rail"))]


def far_loads():
    """Faint boxes where the fans' cables end: both fans and fan B's wall box."""
    d, w, h = em.FAN_BODY_D, em.FAN_FRAME_W, em.FAN_FRAME_H
    fan = lambda name, x, y, z, color: Part(name, name, K.box(x - d / 2, y - w / 2, z - h / 2, d, w, h), None, "", color, make="context", alpha=0.18)     # noqa: E731
    return [fan("Fan A ghost (exhaust)", em.LOADS["A"][0], t.FAN_A_YD, t.FAN_A_H, em.CCT["A"][0]), fan("Fan B ghost (intake)", em.fan_body_x(em.FAN_B_BAND_T, -1), t.FAN_B_YD, t.FAN_B_H, em.CCT["B"][0]),
            Part("wall-box", "Fan B wall box ghost (Cct B)", K.box(em.LOADS["B"][0] - 40, 0, t.FAN_B_H - 45, 80, 60, 90), None, "", em.CCT["B"][0], make="context", alpha=0.20)]


def called(m, name):
    """The label table's part as the definitions name it: the same name, or the same up to its bracket."""
    names = [p["name"] for p in m.parts]
    return next(q for want in (name, name.split(" (")[0]) for q in names if q.startswith(want))


def model():
    m = Model("Electrical Model", TAGS)
    m.add("Container (ghost)", "Context", container())
    P, J = LT.build()
    m.add("Transport Locks (context)", "Context Loads", *pick(P, J, r"st-|w-st-", "Stay anchor bolt"), LT.RHO)
    m.add("Chem Prep Shelf (context)", "Context Loads", *SH.build(), SH.RHO)
    m.add("Circuit-end loads (context)", "Context Loads", far_loads())
    for comp, (tag, P, J) in system().items():
        m.add(comp, tag, P, J, D.RHO)

    whole = [q for q in TAGS if q != "Labels"]
    inside = (-0.35, 0.85, 0.40)                              # the way the operator sees the board
    eye, at = m.iso(inside, 1.5)
    unit = lambda d: [q / sum(v * v for v in d) ** 0.5 for q in d]                # noqa: E731
    near = lambda c, d, far: [q + far * v for q, v in zip(c, unit(d))]            # noqa: E731
    board = [em.EP_X + em.EP_W / 2, 90, (em.BA_H_LO + em.EP_H_HI) / 2]
    outside = [em.PWR_PANEL_X + em.PWR_PANEL_W / 2, em.PWR_PANEL_FACE_Y, em.PWR_PANEL_Z + em.PWR_PANEL_H / 2]
    m.scene("Overview", whole, eye, at)
    m.scene("Power Core", ["Context", "Power Core", "Battery", "Inverter"], near(board, inside, 2600), board)
    m.scene("Distribution", ["Context", "Context Loads", "Power Core", "Battery", "Circuit Runs", "Clips"], eye, at)
    m.scene("External Panel", ["Context", "Solar Array", "External Panel"], near(outside, (0.72, -0.7, 0.5), 1600), outside)
    m.scene("Labeled", TAGS, eye, at)
    for row in em.ELEC_POINT_LABELS:
        name, text, *lead = row if isinstance(row[0], str) else (None, *row[3:])
        m.label(m.middle_of(called(m, name)) if name else row[:3], text, lead, "Labels")
    return m.done()
