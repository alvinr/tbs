# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_web.py — the electrical system's 3D model: the board with its battery and inverter, the power panel outside, the solar panels, the
lights, and every cable from the fuse box to its load."""
import electrical_at as em
import electrical_def as D
import electrical_parts as EP
import kernel as K
import panel_def as LT
import scenery_def as SC
import shelf_def as SH
import tbs_constants as t
from electrical_labels import ELEC_POINT_LABELS
from part import Part
from webmodel import Model, pick

SHELL = "#EFEDE4"
TAGS = ["Context", "Context Loads", "Solar Array", "Power Core", "Battery", "External Panel", "Inverter", "Circuit Runs", "Clips", "Lighting", "Labels"]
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
    for comp, (tag, P, J) in EP.system().items():
        m.add(comp, tag, P, J, D.RHO)

    whole = [q for q in TAGS if q != "Labels"]
    inside = (-0.35, 0.85, 0.40)                              # the way the operator sees the board
    eye, at = m.iso(inside, 1.5)
    unit = lambda d: [q / sum(v * v for v in d) ** 0.5 for q in d]                # noqa: E731
    near = lambda c, d, far: [q + far * v for q, v in zip(c, unit(d))]            # noqa: E731
    board = [em.EP_X + t.EP_W / 2, 90, (em.BA_H_LO + em.EP_H_HI) / 2]
    outside = [em.PWR_PANEL_X + em.PWR_PANEL_W / 2, em.PWR_PANEL_FACE_Y, em.PWR_PANEL_Z + em.PWR_PANEL_H / 2]
    m.scene("Overview", whole, eye, at)
    m.scene("Power Core", ["Context", "Power Core", "Battery", "Inverter"], near(board, inside, 2600), board)
    m.scene("Distribution", ["Context", "Context Loads", "Power Core", "Battery", "Circuit Runs", "Clips"], eye, at)
    m.scene("External Panel", ["Context", "Solar Array", "External Panel"], near(outside, (0.72, -0.7, 0.5), 1600), outside)
    m.scene("Labeled", TAGS, eye, at)
    labels(m)
    return m.done()


def labels(m, tag="Labels", less=()):
    for row in ELEC_POINT_LABELS:
        name, text, *lead = row if isinstance(row[0], str) else (None, *row[3:])
        if not text.startswith(tuple(less)):
            m.label(m.middle_of(called(m, name)) if name else row[:3], text, lead, tag)
