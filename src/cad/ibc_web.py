# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_web.py — the tote stack's 3D model: the four totes, the frame between them, and the plumbing the frame carries."""
import re
from collections import defaultdict

import corridor_at as cp
import kernel as K
import skid_at as pw
import tbs_constants as t
import tote_def as TOTE
import walkway_def as W
from container_parts import RHO, WATER, part_of
from part import Part
from water_labels import LABEL_POINTS
from webmodel import Model, pick

TAGS = ["Context", "IBC Tanks", "IBC Frame", "Plumbing & Panel", "Walkway Cantilever", "Tote Straps", "Labels"]
STRAPS = r"strap-|dr-|w4e-|End-wall"                          # the straps and the end-wall rings they hook to
X0 = 4300                                                     # the floor and the far wall are shown from here to the sealed end
SHELL = "#EFEDE4"


def wall(key, name, *box, alpha):
    return Part(key, name, K.box(*box), None, "", SHELL, make="context", alpha=alpha)


def model():
    m = Model("IBC Model", TAGS)
    T, L, D, H = t.WALL_T, t.C_LEN, t.C_WID, t.C_HGT
    ghost = "Container (ghost)"
    m.add(ghost, "Context", [wall("floor", "Floor (context)", X0, 0, -T, L - X0, D, T, alpha=0.25), wall("far", "Side Wall far (context)", X0, D, 0, L - X0, T, H, alpha=0.16)])
    m.add("Pinhole Wall (ghost)", "Context", [wall("near", "Side Wall near (context)", 0, -T, 0, L, T, H, alpha=0.16)])
    m.add("IBC Tanks", "IBC Tanks", TOTE.totes(alpha=0.25))
    for comp in ("Corridor Frame (deep box)", "IBC Tote Restraint"):
        P, J = part_of(comp)
        for tag, held in (("IBC Frame", False), ("Tote Straps", True)):
            p, j = [q for q in P if bool(re.match(STRAPS, q.key)) == held], [q for q in J if bool(re.match(STRAPS, q.name)) == held]
            if p or j:
                m.add(comp, tag, p, j, RHO)
    for comp in (*WATER, "Wall backing (ply)"):
        m.add(comp, "Plumbing & Panel", *part_of(comp), RHO)
    m.add("Right Walkway Support", "Walkway Cantilever", *pick(*W.build(corner=False), r"rb-|rc-|arm-|cj-|w8-|es-\w+-right", "Beam lock screw, cleat"), RHO, {W.REINF: "#B0B0B8"})

    lo, hi = m.bounds(ghost)
    at, d = [(a + b) / 2 for a, b in zip(lo, hi)], (0.5, 0.72, 0.45)
    far = 1.45 * sum((b - a) ** 2 for a, b in zip(lo, hi)) ** 0.5 / sum(q * q for q in d) ** 0.5
    eye = [c + far * q for c, q in zip(at, d)]
    for name, on in (("Overview", TAGS[:-1]), ("IBC Frame", ["Context", "IBC Frame", "Walkway Cantilever"]), ("Plumbing & Panel", ["Context", "Plumbing & Panel"]), ("Labeled", TAGS)):
        m.scene(name, on, eye, at, 38)
    m.label((t.RWK_X_L + t.RWK_BEARER_W / 2, 400, t.RWK_ARM_TOP), "RIGHT-WALKWAY SUPPORT\n(2 cantilever arms off the IBC\ncorridor uprights + inner/outer\nbeams the ribbon pipes cross)", (-350, -900, 700), "Labels")
    tote_labels(m)
    port_labels(m)
    plumbing_labels(m)
    return m.done()


def tote_labels(m, tag="Labels"):
    for name, text, lead in (("IBC Brown (developer)", "BROWN IBC\n(developer)", (-1550, -900, -500)), ("IBC Blue #1", "BLUE IBC #1\n(fresh water)", (-1550, -900, 550)),
                             ("IBC Waste", "WASTE IBC", (1550, -250, 250)), ("IBC Blue #2", "BLUE IBC #2\n(fresh water)", (1550, -250, 400))):
        m.label(m.middle_of(f"{name} bottle"), text, lead, tag)
    m.label((t.PROC_TRAY_DRAIN_X, pw.SROW_YD, t.PROC_TRAY_FLOOR_Z_LOW - t.PROC_TRAY_SUMP_Z + 21), "SUMP PICKUP\n(tray drain)", (-650, -900, 950), tag)


def port_labels(m):
    port = {text[:2]: at for *at, text, _, _, _ in LABEL_POINTS if re.match(r"X[134]\b", text)}
    m.label((cp.BLUE_TRUNK_HANDOFF_X, cp.GAP_CORR_Y, cp.BLUE_TRUNK_HANDOFF_Z), "TO SPRAY BAR", (-1250, -650, -150), "Labels")
    for key, text, lead in (("X1", "X1 (fresh fill)", (1007, -400, 450)), ("X3", "X3 (Brown drain-out)", (1007, -500, -50)), ("X4", "X4 (Waste drain-out)", (1007, -500, -100))):
        m.label(port[key], text, lead, "Labels")


def plumbing_labels(m):
    """The water model's labels; those in the corridor led out into the aisle, one column behind the other, 180mm apart or more."""
    column = defaultdict(list)
    for x, y, z, text, *lead in LABEL_POINTS:
        if text.startswith(("X1", "X3", "X4", "S-05", "S-03", "12V DIST")):
            continue
        if 4700 <= x <= 5300:
            column[round(y / 60)].append((x, y, z, text))
        else:
            m.label((x, y, z), text, lead, "Labels")
    for n, key in enumerate(sorted(column, reverse=True)):
        up = -1e9
        for x, y, z, text in sorted(column[key], key=lambda r: r[2]):
            up = max(z, up + 180)
            m.label((x, y, z), text, (-850 - 300 * n, 0, up - z), "Labels")
