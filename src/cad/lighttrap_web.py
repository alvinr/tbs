# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""lighttrap_web.py — the light trap's 3D model: the hinged panel with the drum in it, what comes out before it swings, the cargo doors, and as
much of the container round them as they pass."""
import copy
import math
import re

import container_def as C
import container_parts as CP
import electrical_kit_def as EK
import electrical_parts as EP
import kernel as K
import panel_def as D
import tbs_constants as t
import vent_fan_b_def as FB
import walkway_def as W
from lighttrap_labels import LIGHTTRAP_LABELS, LIGHTTRAP_POINT_LABELS
from part import Part
from webmodel import Model, pick

TAGS = ["Context", "Processing Tray", "Walkways", "Film Plane Rails", "Fan B Cable", "Door Frame", "Near Leaf", "Plywood", "Far Leaf", "Pivot Axle", "Panel Swing", "Panel skin", "Fan B", "Lock anchor", "Bottom Apron",
        "Drum", "Drum shell", "Drum welds", "Drum cage", "Drum housing + hubs", "Fasteners, drum", "Fasteners, housing", "Cargo Doors", "Labels"]
DRUM = [q for q in TAGS if q.startswith(("Drum", "Fasteners"))]
X1 = 1600                                                     # the tray and the decks are shown up to here
SWING = "Panel Swing"
SHUT = (t.DOOR_HINGE_X, t.DOOR_REVEAL)
GOLD, AMBER = "#D9A441", "#C06000"                            # the drum's rivets and screws; what is lifted out before the panel swings
LIFT_RAIL = r"TL-rl-(removable|lip-\w+-0)|BL-rl-(removable|lip-\w+-0)"
SKIN = r"sk-|cs-|by-(near|far|roof|floor)|fb-ply|se-top"
# the panel's fixed parts: component, tag, keys, joints it also holds
FIXED = (("Fixed left panel", "Near Leaf", r"bn-|w-tab-|se-cut$|se-fix-(top|near)|se-fold-near|ap-lip-fixed", "Box bolt|Tie bolt"),
         ("Fixed far box", "Far Leaf", r"bf-|se-cut-far|se-fix-(far|corner)|se-fold-far", "Far box bolt"),
         ("Pivot Axle (Ø89 post + bearings)", "Pivot Axle", r"pv-|w-ear|w-post", None), ("Transport stay wall anchors", "Lock anchor", r"st-|w-st-", None),
         ("Apron fixed full-width base", "Bottom Apron", r"ap-(base|pack|holder|brush)", None), ("Fixed Door Frame", "Door Frame", r"df-|w-df|se-cast", None))

# Panel swing in the order of the operating manual §5.5.8-5.5.50, and §1.3 in reverse: (caption, caption in reverse, component, what happens to it, seconds); `lift` is the travel (mm) before a part fades out
STEPS = (("Turn the drum to face the walkway and lock it", "Unlock the drum and turn it back", None, {"turn": "DrumRevolve.pos", "to": 2}, 1.6),
         ("Lift out the left film rails", "Refit the left film rails", "Lift-out Film Rail", {"lift": 40}, 1.2),
         ("Lift out the left walkway and near-deck section", "Refit the left walkway and near-deck section", "Lift-out Walkways", {"lift": 350}, 1.2),
         ("Take off the two apron strips", "Set the two apron strips back on", "Pull-out apron strips (removable)", {"lift": 200}, 1.2),
         (f"Swing the panel {t.SWING_LOCK_DEG}°", f"Swing the panel back {t.SWING_LOCK_DEG}°", "Fan B Cable", {"swing": True}, 2.0),     # the cable is drawn for the closed panel only
         ("Fit the two wall stays", "Take off the two wall stays", "Transport Stay Rods", {"fit": True}, 1.0))
# [motion, the motion it depends on, where that one must be, what to say]: the deployed drum stands through the doorway
LOCKS = [["CargoDoors.shut", "PanelSwing.swing", 1, "Doors close only with the panel in transport"], ["PanelSwing.swing", "CargoDoors.shut", 0, "Open the cargo doors first"]]


def up_to(things, x):
    """These parts or joints as far as x, cut there."""
    out = []
    for q in things:
        lo, hi = K.bounds(q.solid)
        if lo[0] < x:
            out.append(q if hi[0] <= x else copy.copy(q))
            if hi[0] > x:
                out[-1].solid = K.cut(q.solid, K.box(x, -1e4, -1e4, 1e5, 2e4, 2e4))
    return out


def model():
    m = Model("Light trap", TAGS)
    m.add("Context", "Context", [Part("floor", "Floor (context)", K.box(t.DOOR_HINGE_X, 0, -t.WALL_T, 2000 - t.DOOR_HINGE_X, t.C_WID, t.WALL_T), None, "", "#EFEDE4", make="context", alpha=0.25)])
    P, J = CP.part_of("Processing Tray")
    m.add("Processing Tray (partial)", "Processing Tray", up_to(P, X1), up_to(J, X1))
    P, J = W.build()
    P, J = up_to([p for p in P if re.match(r"deck-|lc|sub-left|es-\w+-left", p.key)], X1), up_to([j for j in J if not j.name.startswith("Bracket wall")], X1)
    out = r"deck-left|deck-near-lift"
    lifted = pick(P, J, out)
    m.add("Walkways (near + far, partial)", "Walkways", *pick(P, J, r"deck-(?!left|near-lift)"), CP.RHO)
    m.add("Left-walkway floor-leg cantilevers + sub-plate", "Walkways", *pick(P, J, r"lc|sub-left|es-"), CP.RHO)
    P, J = CP.film()
    lift_rail = pick(P, J, LIFT_RAIL)
    m.add("Film-plane left (fixed rig: stub + cradle + hangers)", "Film Plane Rails", [p for p in P if re.match(r"[BT]L-", p.key) and p not in lift_rail[0]], [j for j in J if re.match(r"[BT]L ", j.name) and j not in lift_rail[1]], CP.RHO)
    m.add("Fan B electrical box", "Fan B Cable", [EK.fan_b_box()])

    P, J = D.build()
    P = [p for p in P if not p.key.startswith(("ctx-", "cg-", "dr-", "fb-tee-6", "fb-tee-7"))]
    left = [j for j in J if not j.moves]
    for comp, tag, keys, names in FIXED:
        got, held = pick([p for p in P if not p.moves], left, keys, names)
        left = [j for j in left if j not in held]
        ply = [p for p in got if p.key == "bn-ply"]
        m.add(comp, tag, [p for p in got if p not in ply], held, CP.RHO)
        m.add(comp, "Plywood", ply, (), CP.RHO)
    moving(m, P, J, lifted, lift_rail)
    doors(m)
    drum(m)
    scenes(m)
    labels(m)
    at = {n["name"]: k for k, n in enumerate(m.nodes)}
    steps = [{"text": text, "back": back, "node": at.get(comp), "sec": sec, **how} for text, back, comp, how, sec in STEPS]
    *got, info = m.done()
    return *got, info | {"steps": {"PanelSwing.swing": steps}, "locks": LOCKS}


def moving(m, P, J, lifted, lift_rail):
    """What swings with the panel, and what is out of its way by then."""
    axis = (t.PIVOT_X, t.PIVOT_YD, 0)
    home = tuple(-q for q in axis)                            # a component of the panel whose parts keep the container's coordinates
    m.hinge(SWING, axis, {"_name": "PanelSwing", "swing": 0.0, "rotz": 0.0, "_rotz_formula": f"{t.SWING_LOCK_DEG}*swing", "onclick": 'ANIMATE("swing", 0, 1)'})
    away = lambda name, comp, when=">", turn=0: m.hinge(comp, turned(home, turn), {"_name": name, "hidden": float(when == "<"), "_hidden_formula": f"PanelSwing!swing{when}0.5"}, SWING, turn)     # noqa: E731
    local = lambda things: [shifted(q, home) for q in things]                      # noqa: E731
    strips = pick(P, J, r"ap-strip|ap-b2|al-")
    cleats = pick(P, J, r"ap-lip-(near|far|plate|back|seal)")
    stays = pick(P, J, r"ty-")
    held = {id(q) for group in (strips, cleats, stays) for things in group for q in things}
    P, J = [p for p in P if p.moves and id(p) not in held], [j for j in J if j.moves and id(j) not in held]
    skin, fan = pick(P, [], SKIN)[0], pick(P, J, r"fb-(cleat|tab|tee)", "Cleat screw")
    rest = [p for p in P if p not in skin and p not in fan[0]], [j for j in J if j not in fan[1]]
    m.add(SWING, "Panel Swing", *map(local, rest), CP.RHO)
    m.add(SWING, "Panel skin", local(skin), (), CP.RHO)
    for got in (fan, FB.build()):
        m.add(SWING, "Fan B", *map(local, got), CP.RHO)
    away("LiftoutWalkways", "Lift-out Walkways")
    m.add("Lift-out Walkways", "Walkways", *lifted, CP.RHO, {p.color: AMBER for p in lifted[0]}, alpha=0.6)
    away("TransportStayRods", "Transport Stay Rods", "<", -t.SWING_LOCK_DEG)
    m.add("Transport Stay Rods", "Lock anchor", *stays, CP.RHO)
    away("FanBCable", "Fan B Cable")
    m.add("Fan B Cable", "Fan B Cable", [p for p in EP.fitted("Circuit Runs") if p.name.startswith("Fan B coiled")])
    away("LiftoutFilmRail", "Lift-out Film Rail")
    m.add("Lift-out Film Rail", "Film Plane Rails", *lift_rail, CP.RHO)
    away("PullOutApronStrips", "Pull-out apron strips (removable)")
    m.add("Pull-out apron strips (removable)", "Bottom Apron", *strips, CP.RHO)
    m.hinge("Leaf lip cleats", home, {}, SWING)
    m.add("Leaf lip cleats", "Bottom Apron", *cleats, CP.RHO)


def turned(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])


def shifted(q, d):
    q = copy.copy(q)
    q.solid = K.shift(q.solid, d)
    return q


def drum(m):
    """The drum in its housing, drawn about its own axis; it hangs in the panel, and turns there in four quarter turns."""
    axis = (t.DRUM_CX, t.DRUM_CY, 0)
    turn = {"_name": "DrumRevolve", "_rotz_formula": "90*pos"}
    m.hinge("Drum Rotor (revolve)", axis, turn | {"pos": 0.0, "rotz": 0.0, "onclick": 'ANIMATE("pos", 0, 1, 2, 3)'})
    at = (axis[0] - t.PIVOT_X, axis[1] - t.PIVOT_YD, 0)
    m.hinge("Panel drum rotor", at, turn, SWING)
    m.hinge("Drum housing", at, {}, SWING)
    P, J = CP.whole_drum()
    tag = lambda p: "Drum shell" if p.mat == "HDPE" else {"context": "Drum cage", "weld": "Drum welds"}.get(p.make, "Drum" if p.moves else "Drum housing + hubs")     # noqa: E731
    for moves, comp, screws in ((True, "Panel drum rotor", "Fasteners, drum"), (False, "Drum housing", "Fasteners, housing")):
        for q in DRUM:
            m.add(comp, q, [p for p in P if p.moves == moves and tag(p) == q], [j for j in J if j.moves == moves and q == screws], CP.RHO, bolts=GOLD)


def doors(m):
    """The two leaves, folded back along the side walls and shut on a click."""
    m.hinge("Cargo Doors", (0, 0, 0), {"_name": "CargoDoors", "shut": 0.0, "onclick": 'ANIMATE("shut", 0, 1)'})
    for part, y, deg in zip((p for p in C.build("closed")[0] if p.key.startswith("door-")), (t.CARGO_DOOR_PIN_YD, t.C_WID - t.CARGO_DOOR_PIN_YD), (270, -270)):
        comp = f"Leaf {part.key[5:].title()}"
        m.hinge(comp, (t.CARGO_DOOR_PIN_X, y, 0), {"_name": comp.replace(" ", ""), "rotz": float(deg), "_rotz_formula": f"{deg}*(1-CargoDoors!shut)"}, "Cargo Doors")
        m.add(comp, "Cargo Doors", [shifted(part, (-t.CARGO_DOOR_PIN_X, -y, 0))], alpha=0.25)


def scenes(m):
    doors_shown = [q for q in TAGS if q != "Labels"]
    swing = ["Door Frame", "Pivot Axle", "Panel Swing", "Panel skin", "Fan B", *DRUM]
    hide = lambda *less: [q for q in doors_shown if q not in less]                 # noqa: E731
    cx, cy = t.DRUM_CX, t.DRUM_CY
    far, near, only = ([-4200, -4600, 3900], [500, 1180, 1150]), ([1500, -1100, 2700], [cx, cy, 1150]), ([cx - 2300, cy - 2600, 2700], [cx, cy, 1150])
    m.scene("Overview", doors_shown, *far, None, focus=doors_shown, zoom=0.95)
    m.scene("Handle · Frame · Pivot", [q for q in swing if q != "Fan B"], [3200, 250, 1950], [120, 1150, 1080], None, focus=swing, zoom=0.9)
    m.scene("Steel · Pivot · Frame · Cage", hide("Panel skin", "Fan B", "Drum shell", "Walkways", "Bottom Apron", "Plywood"), [2600, 3300, 2000], [-300, 1750, 1150], None, focus=swing, zoom=0.85)
    m.scene("Drum revolve", DRUM, *near, None, focus=DRUM, zoom=0.85)
    m.scene("Labeled", TAGS, *far, None, focus=doors_shown, zoom=0.8)
    m.scene("Drum only", ["Drum", "Drum shell", "Fasteners, drum"], *only, None, focus=DRUM, zoom=0.9)
    m.scene("Drum fasteners only", ["Fasteners, drum", "Fasteners, housing"], *only, None, focus=DRUM, zoom=0.9)
    m.scene("Drum top hub", [q for q in DRUM if q != "Drum shell"], [cx - 700, cy - 900, 2750], [cx, cy, 2140], None)


def labels(m, tag="Labels", less=()):
    """The label table's texts, each at its part; `less` = those another model names itself."""
    say = {"DOOR FRAME": m.middle_of("Door frame header plate"), "HINGE PANEL": m.middle_of("Leaf top rail"), "PROCESSING TRAY": (940, t.C_WID / 2, 66), "LIGHT-TRAP DRUM": (t.DRUM_CX, t.DRUM_CY, 1700),
           "FAN B": (150, t.FAN_B_YD, t.FAN_B_H), "PIVOT POST": (t.PIVOT_X, t.PIVOT_YD, 1600), "CARGO DOORS": (t.CONTAINER_DOOR_END_X + t.DOOR_OPENING_W / 4, t.CARGO_DOOR_FOLD_YD - t.CARGO_DOOR_LEAF_T, t.C_HGT / 2),
           "WALKWAYS": ((t.WALKWAY_NEAR_LIFTOUT_X_R + X1) / 2, t.WALKWAY_W / 2, t.WALKWAY_H), "FILM-PLANE RAILS": m.middle_of("Depth rail — removable section", high=True), "TRANSPORT STAY": m.middle_of("Stay anchor, inside plate")}
    for *_, text, dx, dy, dz in LIGHTTRAP_LABELS + LIGHTTRAP_POINT_LABELS:
        if not text.startswith(tuple(less)):
            m.label(next(at for start, at in say.items() if text.startswith(start)), text, (dx, dy, dz), tag)
