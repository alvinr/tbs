# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_parts.py — everything in the container from its definition, sorted into the components the whole-container 3D models show.

    P, J = part_of("Walkways")                               # the parts and joints of one component
"""
import re
from functools import lru_cache

import container_def as C
import drum_def as DRUM
import electrical_kit_def as EK
import electrical_parts as EP
import electrical_wall as EW
import film_def as F
import ibc_def as I
import kernel as K
import panel_def as PD
import scenery_def as SC
import shelf_def as SH
import spray_def as S
import spray_tray_def as TR
import tbs_constants as t
import tote_def as TOTE
import vent_def as V
import vent_fan_a_def as FA
import vent_fan_b_def as FB
import walkway_def as W
import water_parts as WP
import waterpanel_def as PANEL
from film_web import lock_arrows
from webmodel import pick

RHO = W.RHO | F.RHO | V.RHO | PANEL.RHO                     # every material in the container
# the water system's components, as the whole-container models name them
WATER = {"Corridor Rear Panel": "Corridor rear panel", "Corridor Equipment": "Corridor equipment", "Pinhole-Wall Kit": "Wet-end kit (raked)", "Skid row (P-04 · SV-02 · DV-02)": "Skid row (P-04 · SV-02 · DV-02)",
         "Skid plumbing": "Skid plumbing", "Corridor Plumbing": "Corridor plumbing", "Corridor Drains + X-ports": "Corridor drains + X-ports", "TAP-01 + Spray Supply": "TAP-01 + spray-bar supply",
         "Ribbon Support Cross-beams": "Ribbon support cross-beams"}
# the electrical system's: the first whose pattern fits a part's name
ELECTRIC = (("Solar Array", r"Solar Panel|Tilt Frame|PV cable"),
            ("Evap Cooler & Duct", r"Evap Cooler|Cct E cooler cord"),
            ("EP External Wiring (PV + E-stop)", r"PV-? feed|E-stop (trip|parallel)"),
            ("Corridor Pump Wiring (Cct C)", r"Cct C (feed|branch|P-0\d)|12V distribution|S-0\d "),
            ("Fan Wiring", r"Fan B (coiled|electrical box)|Circuit [AB] (\(|riser drop|P-clip|supply P-clip)"),
            ("Lighting & Wiring", r"White LED|Safelight|Pull(?!-switch loop)|Circuit [DF] (feed|ceiling|drop|return)|Circuit [AB] return|Cct C|5026 neg stud|\(\+\) busbar ->|Cable (Trunk|riser)|(Riser|Ceiling) trunk"),
            ("Electrical", r""))


def of(D, made):
    """→ (parts, joints) made by a definition, each marked with its name."""
    P, J = made if isinstance(made, tuple) else (made if isinstance(made, list) else [made], [])
    for q in (*P, *J):
        q.own = D.__name__
    return P, J


@lru_cache(None)
def electric(phased=False):
    """{component: (parts, joints)}; `phased` = the pump feed and circuit A in the two lengths the build order puts in."""
    got = {comp: ([], []) for comp, _ in ELECTRIC}
    for _, *things in EP.system(phased).values():
        for k, q in enumerate(things):
            for p in q:
                got[next(comp for comp, names in ELECTRIC if re.match(names, p.name))][k].append(p)
    got["Fan Wiring"][0].extend(of(EK, EK.fan_b_box())[0])
    P, J = of(V, V.build())
    return got | {"Evap Cooler & Duct": (got["Evap Cooler & Duct"][0] + P + of(V, V.flex_duct())[0] + of(V, V.coupling())[0], got["Evap Cooler & Duct"][1] + J)}


@lru_cache(None)
def water(halves=False):
    return {comp: (P, J) for comp, (_, P, J) in WP.system(halves).items()}


@lru_cache(None)
def panel():
    """The hinged panel → {component: (parts, joints)}: what does not swing with it is told by Part.moves."""
    P, J = of(PD, PD.build())
    P = [p for p in P if not p.key.startswith(("ctx-", "cg-", "dr-", "ty-", "fb-tee-6", "fb-tee-7"))]       # what it stands in, the stays of the swung leaf, and the nuts that come with fan B
    door = pick(P, J, r"df-|w-df|se-cast")
    door = door[0], [j for j in door[1] if j.name in ("Header plate bolt", "Sill screw")]
    bay = pick(P, J, r"by-|se-side|se-foot", r"(Cap|Side-wall|Mouth-edge|Post-leg|Surround) rivet")
    held = {id(q) for part in (door, bay) for things in part for q in things}
    return {"Light-Trap Door Frame": door, "Light-Trap Bay": bay, "Panel & Pivot Axle": ([p for p in P if id(p) not in held], [j for j in J if id(j) not in held])}


def whole_drum():
    """The drum in its housing about its own axis, the cage it hangs in under the panel's part key."""
    P, J = of(DRUM, DRUM.build())
    for p in P:
        p.reg = p.reg or ("hinged-panel frame" if p.make == "context" else "")
    return P, J


def in_place(P, J):
    """These parts where the drum stands: its definition draws it about its own axis."""
    for q in (*P, *J):
        q.solid = K.shift(q.solid, (t.DRUM_CX, t.DRUM_CY, 0))
    return P, J


@lru_cache(None)
def drum():
    P, J = in_place(*whole_drum())
    cage = [p for p in P if CAGE.match(p.key)]
    return {"Light-Trap Cage": (cage, []), "Light-Trap Drum": ([p for p in P if p not in cage], J)}


CAGE = re.compile(r"post|foot|rail|beam|plate|weld-plate|ring-seat|collar|bearing|block")


@lru_cache(None)
def film():
    P, J = of(F, F.build(ghost=True, plates=False))
    return [p for p in P if not p.key.startswith("wall-")] + lock_arrows(J), J


@lru_cache(None)
def walkway():
    P, J = of(W, W.build())
    plates = pick(P, J, "BR", r"BR|Beam lock screw, corner")
    return {"FP Combined Corner Plates": plates, "Walkways": ([p for p in P if p not in plates[0]], [j for j in J if j not in plates[1]])}


@lru_cache(None)
def totes():
    P, J = of(I, I.build(with_arms=False))
    P = [p for p in P if not p.key.startswith("wall-")]
    frame = pick(P, J, r"up-|rail-|sub|foot-|w[1279]-|rpb", "Foot bolt|RP1")
    return {"Corridor Frame (deep box)": frame, "IBC Tote Restraint": ([p for p in P if p not in frame[0]], [j for j in J if j not in frame[1]]),
            "IBC Stack": of(TOTE, TOTE.totes()), "IBC Top Caps": (of(TOTE, TOTE.caps())[0] + water()["IBC-3 dosing plug (9277K33)"][0], [])}


@lru_cache(None)
def shell():
    P = {p.key: p for p in of(C, C.build(frames=False))[0]}
    return {"Container Shell": ([P["near"], P["end"], next(p for p in SC.shared() if p.name.startswith("Container near top side rail"))], []),
            "Container Far Wall": ([P["far"]], []), "Container Floor": ([P["ply"]], [])}


def components():
    """The name of every component part_of() knows."""
    return [*WATER, "Wall backing (ply)", *dict(ELECTRIC), "Processing Tray", "Fans A & B", *(comp for group in GROUPS for comp in group()), *WHOLE]


GROUPS = (panel, drum, walkway, totes, shell)
WHOLE = {"Film Plane Mechanism": film, "Pinhole Assembly": lambda: of(EW.disc_def, EW.disc()), "Spray Bar": lambda: of(S, S.build()), "Chemistry Shelf": lambda: of(SH, SH.build()), "Cargo Doors": lambda: ([p for p in of(C, C.build("folded"))[0] if p.key.startswith("door-")], [])}


@lru_cache(None)
def part_of(comp, phased=False):
    """→ (parts, joints) of one component; `phased` = the lines and cables that go in in two goes, in their two lengths."""
    if comp in WATER:
        return water(phased)[WATER[comp]]
    if comp == "Wall backing (ply)":
        both = water()["Wall backing (ply)"], water()["Solar-panel rest rails (filter skid)"]
        return tuple(sum((q[k] for q in both), []) for k in (0, 1))
    if comp in dict(ELECTRIC):
        return electric(phased)[comp]
    if comp == "Processing Tray":
        P, J = of(TR, TR.build())
        return of(TR, TR.flat_bath())[0] + P, J
    if comp == "Fans A & B":
        return tuple(a + b for a, b in zip(of(FA, FA.build()), of(FB, FB.build())))
    for group in GROUPS:
        if comp in group():
            return group()[comp]
    return WHOLE[comp]()


def shown(comp, phased=False):
    """part_of() as the 3D models show it: the spray bar stands on the tray's slope, and the bath fills the tray down to its floor."""
    if comp == "Spray Bar":
        return of(S, S.parked())
    P, J = part_of(comp, phased)
    return (of(TR, TR.bath())[0] + P[1:] if comp == "Processing Tray" else P), J
