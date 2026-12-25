# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""mini_def.py — the TBS-002 classroom camera, defined once: two cardboard boxes with their window, armholes and pinhole hole cut,
the film-plane panel, the shutter, the prep box's top flaps, the arm sleeves and the tape.

X runs from the pinhole face to the arm-sleeve wall, Yd across the box, Z up from the box floor. The three moving parts are drawn
at their hinge lines (HINGE), as the 3D model holds them; build() places them at the pose asked for.
"""
import math

import kernel as K
import mini_tbs_constants as m
from part import IN, RHO, Part                                              # noqa: F401  (the viewer reads RHO here)

D, W, H, T, L = m.BOX_D, m.BOX_W, m.BOX_H, m.WALL_T, m.TOTAL_D
CY, PZ = W / 2, m.HINGE_Y_ABS + m.PANEL_H / 2             # pinhole axis: center of the box, which is the center of the paper
FLAP_T, TAPE_T, TAPE_W, PAPER_T = 3, 1.5, 50, 1           # drawn sizes, as today's model: flap board, tape (2in wide), paper
HOLE_SQ, PLATE_SQ, PLATE_T = 2 * IN, 3 * IN, 0.1          # mini-tbs.md §9.4: hole in the box face, beverage-can plate
SHUTTER_SQ, SHUTTER_T = 4 * IN, 2                         # §9.5
PLATE_LAP = IN / 2                                        # §9.4: least tape overlap on the plate
SLEEVE_L, FABRIC_T, FOLD = 130, 2, 50                     # length of sleeve drawn, fabric (schematic), fold-back on the inside of the wall (§9.6)
TAPE_OUT = IN                                             # outer tape ring's lap on the wall and on the sleeve (§9.6)
BAND_X, CINCH = SLEEVE_L - 10, 8                          # rubber band: distance from the wall, how far it draws the sleeve in
ARMS = (CY - m.SLEEVE_SPACING / 2, CY + m.SLEEVE_SPACING / 2)
CARD, CARD2, TAPE, BLACK, PAPER, FABRIC, ALU = "#D2B48C", "#C4A882", "#8A8A8A", "#3A3A3A", "#FAF6E8", "#484060", "#C8D8E8"
WIN = (CY - m.PANEL_W / 2, m.HINGE_Y_ABS, m.PANEL_W, m.PANEL_H)           # window: Yd, Z, width, height

# moving parts by key prefix: hinge point, axis it turns about, degrees when fully moved
HINGE = {"shutter": ((-T - SHUTTER_T, CY, PZ + 45), "y", 110), "panel": ((D, CY, m.HINGE_Y_ABS), "y", 90),
         "top-near": ((D, 0, H), "x", 95), "top-far": ((D, W, H), "x", -95)}


def _x(profile, x, y, z):
    """[(radius, distance along +X)] turned about the axis through (x, y, z)."""
    return K.place(K.turned(profile), [[0, 0, 1], [1, 0, 0], [0, 1, 0]], (0, 0, 0), (x, y, z))


def fixed():
    P = []
    add = lambda key, name, solid, color, **k: P.append(Part(key, name, solid, None, "", color, **k))
    for box, x0, x1 in (("cam", 0, D), ("prep", D, L)):
        side = "Camera" if box == "cam" else "Prep"
        add(f"{box}-floor", f"{side} box floor", K.box(x0, 0, -T, x1 - x0, W, T), CARD)
        for k, y in (("near", -T), ("far", W)):
            add(f"{box}-side-{k}", f"{side} box side wall ({k})", K.box(x0, y, -T, x1 - x0, T, H + T), CARD)
    add("cam-front", "Pinhole face", K.cut(K.box(-T, 0, 0, T, W, H), K.box(-T - 1, CY - HOLE_SQ / 2, PZ - HOLE_SQ / 2, T + 2, HOLE_SQ, HOLE_SQ)), CARD)
    window = lambda x: K.box(x - 1, WIN[0], WIN[1], T + 2, WIN[2], WIN[3])
    add("cam-back", "Camera box junction wall, window cut out", K.cut(K.box(D - T, 0, 0, T, W, H - FLAP_T), window(D - T)), CARD)
    add("prep-front", "Prep box junction wall, panel cut on three sides", K.cut(K.box(D, 0, 0, T, W, H - FLAP_T), window(D)), CARD)
    add("prep-end", "Arm-sleeve wall", K.cut(K.box(L - T, 0, 0, T, W, H), *(K.rod((L - T - 1, y, H / 2), (1, 0, 0), m.SLEEVE_D / 2, T + 2) for y in ARMS)), CARD)
    add("cam-top-near", "Camera box top flap (near)", K.box(0, 0, H - FLAP_T, D, CY, FLAP_T), CARD)
    add("cam-top-far", "Camera box top flap (far)", K.box(0, CY, H - FLAP_T, D, CY, FLAP_T), CARD)
    add("seam-tape", "Tape on the camera box's top seam", K.box(0, CY - TAPE_W / 2, H, D, TAPE_W, TAPE_T), TAPE, make="bought")
    x0 = D - TAPE_W / 2
    add("join-floor", "Join tape (floor)", K.box(x0, 0, -T - TAPE_T, TAPE_W, W, TAPE_T), TAPE, make="bought")
    add("join-top", "Join tape (top)", K.box(x0, 0, H, TAPE_W, W, TAPE_T), TAPE, make="bought")
    add("join-near", "Join tape (near)", K.box(x0, -T - TAPE_T, 0, TAPE_W, TAPE_T, H), TAPE, make="bought")
    add("join-far", "Join tape (far)", K.box(x0, W + T, 0, TAPE_W, TAPE_T, H), TAPE, make="bought")
    add("hinge-tape", "Tape on the panel's fold line", K.box(D + T, WIN[0], WIN[1] - TAPE_W / 2, TAPE_T, m.PANEL_W, TAPE_W / 2), "#886644", make="bought")
    add("liner", "Duct-tape drip liner (optional)", K.box(D + T, 60, 0, m.PREP_D - 2 * T - 60, W - 120, 1), "#2A2A2A", make="bought", alpha=0.55)
    sq = lambda x, t, a: K.box(x, CY - a / 2, PZ - a / 2, t, a, a)
    add("plate", "Pinhole plate, beverage-can aluminum", K.cut(sq(0, PLATE_T, PLATE_SQ), K.rod((-1, CY, PZ), (1, 0, 0), m.PH_D / 2, 3)), ALU)
    add("plate-tape", "Tape round the pinhole plate", K.cut(sq(PLATE_T, TAPE_T, PLATE_SQ + 2 * PLATE_LAP), sq(PLATE_T - 1, 5, PLATE_SQ - 2 * PLATE_LAP)), BLACK, make="bought")
    r = m.SLEEVE_D / 2
    inside = L - T
    for k, y in enumerate(ARMS, 1):
        # the fabric lines the hole, folds flat onto the inside of the wall, and runs out to the operator
        skin = [(r - FABRIC_T, -FABRIC_T), (r + FOLD, -FABRIC_T), (r + FOLD, 0), (r, 0), (r, T + BAND_X - 25), (r - CINCH, T + BAND_X), (r, T + SLEEVE_L),
                (r - FABRIC_T, T + SLEEVE_L), (r - CINCH - FABRIC_T, T + BAND_X), (r - FABRIC_T, T + BAND_X - 25)]
        add(f"sleeve-{k}", "Arm sleeve, black cotton knit", _x(skin, inside, y, H / 2), FABRIC, alpha=0.9)
        add(f"arm-tape-in-{k}", "Tape ring inside, over the fold-back", _x([(r, -FABRIC_T - TAPE_T), (r + FOLD + 10, -FABRIC_T - TAPE_T), (r + FOLD + 10, 0), (r + FOLD, 0), (r + FOLD, -FABRIC_T), (r, -FABRIC_T)], inside, y, H / 2), "#886644", make="bought")
        add(f"arm-tape-out-{k}", "Tape ring outside, wall to sleeve", _x([(r, T), (r + TAPE_OUT, T), (r + TAPE_OUT, T + TAPE_T), (r + TAPE_T, T + TAPE_T), (r + TAPE_T, T + TAPE_OUT), (r, T + TAPE_OUT)], inside, y, H / 2), "#886644", make="bought")
        s = [(r - CINCH + 2 + 2 * math.cos(math.pi * q / 6), T + BAND_X + 3 * math.sin(math.pi * q / 6)) for q in range(12)]
        add(f"band-{k}", "Rubber band at the wrist", _x(s, inside, y, H / 2), "#CC2020", make="bought")
    return P


def moving():
    """The clicked parts, each drawn from its own hinge point."""
    P = []
    add = lambda key, name, solid, color: P.append(Part(key, name, solid, None, "", color, moves=True))
    add("shutter", "Shutter flap, black card", K.box(0, -SHUTTER_SQ / 2, -SHUTTER_SQ, SHUTTER_T, SHUTTER_SQ, SHUTTER_SQ), BLACK)
    add("panel-board", "Film-plane panel, cut from the box wall", K.box(-T, -m.PANEL_W / 2, 0, T, m.PANEL_W, m.PANEL_H), CARD2)
    add("panel-paper", "Coated paper, 10×14in", K.box(-T - PAPER_T, -m.PAPER_W / 2, (m.PANEL_H - m.PAPER_H) / 2, PAPER_T, m.PAPER_W, m.PAPER_H), PAPER)
    add("top-near", "Prep box top flap (near)", K.box(0, 0, -FLAP_T, m.PREP_D, CY, FLAP_T), CARD)
    add("top-far", "Prep box top flap (far)", K.box(0, -CY, -FLAP_T, m.PREP_D, CY, FLAP_T), CARD)
    return P


def pose(p, share):
    """A moving part at its hinge in the box, turned by `share` of its travel."""
    at, axis, full = next(v for k, v in HINGE.items() if p.key.startswith(k))
    a = math.radians(full * share)
    c, s = math.cos(a), math.sin(a)
    turn = [[c, 0, s], [0, 1, 0], [-s, 0, c]] if axis == "y" else [[1, 0, 0], [0, c, -s], [0, s, c]]
    return K.place(p.solid, turn, (0, 0, 0), at)


def build(shutter=1, panel=0, top=0, local=False):
    """→ (parts, no joints). shutter 1 = lifted; panel 0 = up for the exposure, 1 = folded down; top 1 = flaps open. `local` leaves
    the moving parts at their own hinge origins, where the 3D model's clickable components hold them."""
    M = moving()
    if not local:
        for p in M:
            p.solid = pose(p, {"shutter": shutter, "panel": panel, "top": top}[p.key.split("-")[0]])
    return fixed() + M, []


SWAP = {"only": "mini-tbs", "old": r"Floor$|Pinhole (wall|plate)|Duct-tape drip|(Camera|Prep) junction|Camera top|End wall|Arm sleeve|Join tape|Shutter flap|Panel board|Coated paper|Prep top flap",
        "anchor": ("Floor", "cam-floor"), "build": {"local": True}, "skip": ("cam-side", "prep-side"),
        "like": {"cam-front": "Pinhole wall", "liner": "Duct-tape drip", "cam-back": "Camera junction", "prep-front": "Prep junction", "cam-top": "Camera top flap", "seam-tape": "Camera top tape",
                 "prep-end": "End wall", "sleeve-": "Arm sleeve", "arm-tape": "Arm sleeve", "band-": "Arm sleeve", "join-": "Join tape", "hinge-tape": "Join tape", "plate": "Pinhole plate",
                 "shutter": "Shutter flap", "panel-board": "Panel board", "panel-paper": "Coated paper", "top-near": "Prep top flap (near)", "top-far": "Prep top flap (far)"}}
