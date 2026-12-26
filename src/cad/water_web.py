# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_web.py — the water system's 3D model: the filter board on the pinhole wall, the pumps and valves in the corridor between the totes, the
lines between them, and everything they stand on or pass, shown faint."""
import re

import borrow                                               # noqa: F401  (first: the module below holds the label tables)
import generate_pinhole_water_panel as pw

import electrical_wall as EW
import electrical_web as EL
import film_def as F
import film_web as FW
import ibc_def as I
import kernel as K
import scenery_def as SC
import spray_def as S
import spray_tray_def as TR
import tote_def as TOTE
import walkway_def as D
import water_clips_def as CLIPS
import water_kit_def as KIT
import water_lines_def as LINES
import waterpanel_def as PANEL
import waterpanel_skid_def as SKID
from webmodel import Model, pick

FAINT = (0.65, 0.18)                                          # what is not water: this far toward gray, and this see-through
THIN = r"MC4|PV feed|PV[+-] |Solar busbar|Lug: solar|E-stop (trip|parallel)"              # the solar wiring and the stop's thin leads, which the water model leaves out
PLY = {"Plywood": r".*(\(\d+mm( exterior)? ply|ply offcut|ply shirt|Shirt-to-panel spacer block|Pump-run support board)"}         # a tag of its own: the Plumbing scene shows the lines without the boards
TAGS = ["Backing", "Backing Solid", "Context", "Corridor Drains", "Corridor Equipment", "Corridor Frame", "Corridor Panel", "Corridor Plumbing", "Film Plane", "IBC", "IBC Frame", "IBC Outlet Adapters",
        "IBC Top Caps", "Kit", "Labels", "Labels Context", "Pinhole", "Pinhole Equipment", "Power", "Processing Tray", "Ribbon Supports", "Scale", "Spray Bar", "Supply", "Walkway", "Walkway Perimeter", "Plywood"]
# which component (and tag) a part of the water system belongs to, by its name: the first that fits
WHERE = (("Skid plumbing", "Kit", r"ACC-02 ->|DV-02 (feed|waste)|P-04 ->|SV-02 (->|sample valve female)|Tray sump|CV-3|P-02 (->|discharge)|Skid (pipe|riser)"),
         ("Skid row (P-04 · SV-02 · DV-02)", "Kit", r"Pump P-04|ACC-02|3W-DV-02|SV-02|P-04 |Skid block"),
         ("Wall backing (ply)", "Backing", r"Wall backing|Filter board"),
         ("Solar-panel rest rails (filter skid)", "Backing", r"Solar rest rail|Rest-rail"),
         ("Wet-end kit (raked)", "Kit", r"3W-DV-01|CV-2|DV-01|Filter |SV-01|F\d (out|->)"),
         ("TAP-01 + spray-bar supply", "Supply", r"3W-BV-05|BV-0[456]|Blue Supply Trunk|Blue trunk: |Spray-bar supply|TAP-01|Wall-standoff"),
         ("Ribbon support cross-beams", "Ribbon Supports", r"Ribbon support"),
         ("IBC-3 dosing plug (9277K33)", "IBC Top Caps", r"IBC-3 citric"),
         ("Corridor plumbing", "Corridor Plumbing", r"BV-(01|12|13)|Blue draw tee|Blue supply trunk|Blue trunk rear|IBC-[12] (cap draw|dip|draw)|IBC-4 waste merge|Waste merge|Draw tee|P-01 "),
         ("Corridor drains + X-ports", "Corridor Drains", r"BV-|IBC-\d (cap|draw|dip|tee)|X\d|X-port|Brown tap|Fill tee|P-0[235] "),
         ("Corridor rear panel", "Corridor Panel", r"Spine (far-side|riser|cleat)|Rear panel|Pump-mount|Shirt|Drain-riser|RP3"),
         ("Corridor equipment", "Corridor Equipment", r""))


def system():
    """→ {component: (tag, parts, joints)}: every part of the water system, sorted by WHERE; a valve both its line and the kit place is kept once."""
    got, seen = {comp: (tag, [], []) for comp, tag, _ in WHERE}, set()
    for M in (LINES, KIT, CLIPS, PANEL, SKID):
        made = M.build()
        for k, things in enumerate(made if isinstance(made, tuple) else (made,), 1):
            for p in things:
                at = (p.name, *(round(v) for q in K.bounds(p.solid) for v in q))
                if at not in seen:
                    seen.add(at)
                    got[next(comp for comp, _, names in WHERE if re.match(names, p.name))][k].append(p)
    return got


def model():
    m = Model("Water Model", TAGS)
    m.add("Context", "Context", [*SC.room(), next(p for p in SC.shared() if p.name.startswith("Container near top side rail"))])
    P, J = D.build(corner=False)
    P = [p for p in P if not p.key.startswith(("deck-far", "BR"))]
    comp, right = "Walkways + cantilevers + brackets", r"deck-right|rb-|rc-|arm-|cj-|w8-|es-\w+-right|cover|rest-"
    ours, held = pick(P, J, right, r"CJ|Half-lap|Cleat|Beam lock screw, cleat|Pipe cover screw")
    m.add(comp, "Walkway", ours, held, D.RHO, {D.REINF: "#B0B0B8"}, faint=FAINT)
    m.add(comp, "Walkway", [p for p in P if p not in ours], [j for j in J if j not in held and not j.name.startswith(("BR", "Beam lock"))], D.RHO, {D.REINF: "#B0B0B8"}, faint=FAINT, also={"Walkway Perimeter": ""})
    P, J = F.build(ghost=True, plates=False)
    P, J = pick([p for p in P if not p.key.startswith(("wall-", "frame-"))], J, r"[BT]R", r"[BT]R")
    m.add("Film-plane support beams", "Film Plane", P + FW.lock_arrows(J), J, F.RHO, faint=FAINT)
    P, J = TR.build()
    m.add("Processing tray (ghost)", "Processing Tray", [TR.bath(), *P], J, TR.P.RHO, faint=FAINT)
    m.add("Spray Bar", "Spray Bar", *S.build(), S.P.RHO)
    totes = TOTE.totes()
    pale = [p for p in totes if re.search(r"bottle$|pallet", p.name)]
    m.add("IBC Tanks (full)", "IBC", pale, faint=FAINT)
    m.add("IBC Tanks (full)", "IBC", [p for p in totes if p not in pale])
    m.add("IBC top caps (Cary 26WA34)", "IBC Top Caps", TOTE.caps())
    P, J = I.build(with_arms=False)
    P = [p for p in P if not p.key.startswith("wall-")]
    frame, brackets = pick(P, J, r"up-|rail-|sub|foot-|w[129]-", "Foot bolt"), pick(P, J, r"rpb|w7", "RP1")
    m.add("IBC restraint (bars + wall anchors)", "IBC Frame", [p for p in P if p not in frame[0] + brackets[0]], [j for j in J if j not in frame[1] + brackets[1]], I.RHO, faint=FAINT)
    m.add("Pinhole Assembly", "Pinhole", *EW.disc(), EW.disc_def.RHO, faint=FAINT)
    m.add("Person (scale)", "Scale", SC.person())
    electric = EL.system()
    ours = r"Cct C (?!-|return, pump)|Cable|S-0\d|12V distribution"
    _, runs, _ = electric.pop("Circuit Runs")
    _, clips, screws = electric.pop("Conduit Clips")
    board = [p for comp in ("Battery Bank", "Power Core", "PV Interior Terminals + Disconnect", "Circuit-E Inverter") for p in electric[comp][1] if not re.match(THIN, p.name)] + [p for p in runs if re.match(r"Cct E|Inverter", p.name)]
    bolts = [j for comp in ("Battery Bank", "Power Core") for j in electric[comp][2]]
    pack = [p for p in board if p.name.startswith("Battery 1")]          # the pack stays in full color
    m.add("Other pinhole-wall equipment", "Pinhole Equipment", pack)
    m.add("Other pinhole-wall equipment", "Pinhole Equipment", [p for p in board if p not in pack], bolts, EL.D.RHO, faint=FAINT, also=PLY)
    m.add("Corridor frame (deep box)", "Corridor Frame", *frame, I.RHO, faint=FAINT)
    m.add("Corridor rear-panel brackets", "Corridor Panel", *brackets, I.RHO)
    ours = [p for p in runs if re.match(ours, p.name)] + clips
    trunk = [p for p in ours if p.name.startswith("Cable")]
    m.add("Circuit-C power + cabling (both panels)", "Power", [p for p in ours if p not in trunk])
    m.add("Ceiling cable trunk + wall riser (Cct C runs in it)", "Power", trunk, screws)
    for comp, (tag, P, J) in system().items():
        m.add(comp, tag, P, J, PANEL.RHO, faint=FAINT if tag == "Backing" else None, also=PLY)
        if comp == "Wall backing (ply)":                      # and in full color for the labeled plumbing scene
            m.add("Wall backing (solid)", "Backing Solid", P, J, PANEL.RHO, also=PLY)

    eye, at = [800.0, 6000.0, 2300.0], [2950.0, 200.0, 1100.0]
    plumbing = ["Kit", "Supply", "Corridor Equipment", "Corridor Plumbing", "Corridor Drains", "Power", "Corridor Panel"]
    whole = [q for q in TAGS if q not in ("Backing Solid", "Labels", "Labels Context", "Ribbon Supports")]
    for name, on in (("Overview", whole), ("Plumbing", plumbing), ("Plumbing (labeled)", [*plumbing, "Plywood", "Labels", "Backing Solid"]),
                     ("Plumbing + IBC", [*plumbing, "Plywood", "IBC Outlet Adapters", "IBC Top Caps", "IBC", "IBC Frame", "Corridor Frame", "Walkway"]), ("Labeled", [*whole, "Labels", "Labels Context"])):
        m.scene(name, on, eye, at, 52)
    for rows, tag in ((pw.LABEL_POINTS, "Labels"), (pw.LABEL_CONTEXT_POINTS, "Labels Context")):
        for x, y, z, text, *lead in rows:
            m.label((x, y, z), text, lead, tag)
    for comp, text, *lead in pw.LABEL_INSTANCES:
        (x0, y0, z0), (x1, _, z1) = m.bounds(comp)
        m.label(((x0 + x1) / 2, y0, (z0 + z1) / 2), text, lead, "Labels Context")
    return m.done()
