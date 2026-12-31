# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""construction_web.py — the 3D model of the build order: one scene for each phase, its steps going in one after the other on a click, and what
the phases before it built standing round them as a gray ghost."""
import re

import container_parts as CP
import kernel as K
import tbs_constants as t
import tote_def as TOTE
import walkway_def as W
from part import Part
from webmodel import Model

CORRIDOR = "Corridor Plumbing", "Corridor Drains + X-ports"


def at_tote(n):
    """A tote's dip tube, the fittings on its cap and its two hoses: they go in with the tote, the hoses pushed on their barbs in the corridor."""
    names = rf"IBC-{n} (dip tube|cap |draw hose|fill hose|recycle hose)"
    return [(comp, names) for comp in (*CORRIDOR, "Pinhole-Wall Kit")]


SKATE = "(?!.*zway).*@{}R-sk-"                                # a right skate goes on its rail on the bench: with both lips on the rail it can't go in later


# (step, tag, what goes in, the components it is made of). A component with a pattern gives only the parts whose "name @key" fits (a fastener's keys
# are the parts it goes through, then what it goes into); a component without one gives all that no pattern asks for.
EP_FRONT = (r"PV Array Disconnect|(Inverter d|Main D)isconnect|Master pump switch|Interior E-stop|EP access panel|MPPT|Fan converter cross-member|Cross-member clip|Fan [AB] |"
            r"Fan switch plate|Relay |Light hood.*\((solar|fan|shore)|Battery \+ cable|Main feed|Cct E \+ (link|feed \(8 AWG, 6006)|Circuit [AB] supply|Circuit [DF] fuse|Charge line \(MPPT|"
            r"Solar charger ground|Pull-switch loop|Lug: (contactor out|main feed|charge - )|5026 ring terminal \(([AB]( -)?|D|F|relay coil gnd)\)|"
            r"(Switch|E-stop plate|Light screen|Converter|Fascia) screw|Clip screw, (cross-member|lip)")      # the electrical panel's fascia and two cross-members, what they carry, and the wires that end there


STEPS = (
    ("1.1", "P1 IBC Frame", "IBC frame (shop-welded, both rings) + plumbing-panel backing + the four end-wall D-ring plates (the totes hide them from 1.2 on)",
     ("Corridor Frame (deep box)", ("IBC Tote Restraint", r"End-wall |Clip weld"), ("Corridor Rear Panel", r"(?!Spine (far-side|riser)|.*[@/]mouth)"))),
    ("1.2", "P1 IBC-3", "IBC-3 (Brown, near column bottom) + what goes on its cap — dip tube, bushings, two threaded elbows, the citric-acid dosing plug — and its two hoses",
     (("IBC Stack", "IBC Brown"), ("IBC Top Caps", "IBC Brown|IBC-3 citric"), *at_tote(3))),
    ("1.3", "P1 Blue IBC-1", "Blue IBC-1 stacked on IBC-3 + what goes on its cap — dip tube, bushings, two threaded elbows — and its two hoses",
     (("IBC Stack", "IBC Blue #1"), ("IBC Top Caps", "IBC Blue #1"), *at_tote(1))),
    ("1.4", "P1 IBC Plumbing", "Corridor plumbing + equipment + NEAR support boards + drains + filter recycle/waste returns + Cct-C corridor wiring",
     (*CORRIDOR, "Corridor Equipment", "Corridor Rear Panel", ("Pinhole-Wall Kit", r"DV-01 |CV-2"), ("Skid plumbing", r"DV-02 waste.*merge stub|DV-02 waste -> IBC-4 male|CV-3"), "Corridor Pump Wiring (Cct C)")),
    ("1.5", "P1 Fan A", "Fan A (exhaust) + its Cct-A cable to the ceiling trunk above the riser, left coiled there + far pump-run support boards",
     (("Fans A & B", r".*[@/]a-"), ("Fan Wiring", r"Circuit A (\(|P-clip)"), ("Corridor Equipment", r"Riser P-clip \(far\)|Station riser|.*(\(far|[@/](brk|board)-far)"))),
    ("1.6", "P1 IBC-4", "IBC-4 (Waste, far column bottom) + what goes on its cap — dip tube, bushings, two threaded elbows — and its two hoses",
     (("IBC Stack", "IBC Waste"), ("IBC Top Caps", "IBC Waste"), *at_tote(4))),
    ("1.7", "P1 Blue IBC-2", "Blue IBC-2 stacked on IBC-4 + what goes on its cap (dip tube, bushings, two threaded elbows) and its two hoses, then the restraint bars and the straps",
     (("IBC Stack", "IBC Blue #2"), ("IBC Top Caps", "IBC Blue #2"), *at_tote(2), "IBC Tote Restraint")),
    ("1.8 + 1.9", "P1 Sub-Plate + Flanges", "Left-walkway floor-anchor sub-plate (strongback), laid + self-tapped on the surveyed cross-members, and the film-plane far-left flanges (the pivot post blocks their bolts later)",
     (("Walkways", ".*@sub-left"), ("Film Plane Mechanism", ".*@[BT]L-rl-far-"))),
    ("1.10 (post)", "P1 Pivot Post", "Pivot post on its floor plate + the roof bracket on its top (shown alone; on site the post, hub + leaf frame are stood as one unit)",
     (("Panel & Pivot Axle", r"Pivot floor bolt|Roof (cap|ear) bolt|.*@(pv-|w-(post|collar|ear))"),)),
    ("1.10 (panel)", "P1 Hinge Panel", "Hub + leaf frame of the hinge panel (excl. light-trap drum), then the transport-stay anchors",
     ("Panel & Pivot Axle",)),
    ("1.11", "P1 Door Frame", "Fixed door frame from outside, then its two fixed boxes and their wall tabs",
     ("Light-Trap Door Frame", ("Panel & Pivot Axle", r"Wall-tab bolt|.*[@/]((w-)?b[fn]-|w-tab-\d|se-(cut|fix|fold)|ap-lip-fixed|al-keep-ex-near0$)"))),
    ("3.1", "P3 Wall Backing", "Pinhole-wall ply backing (semi-transparent backdrop for the plumbing build)",
     ("Wall backing (ply)",)),
    ("3.2", "P3 Far+Right Cantilevers", "Cantilevers — far wall + right-end rectangle with its combined corner plates",
     (("Walkways", r"(?!Grate clip|Pipe cover).*[@/](cf|rb-|rc-|arm-|cj-|w8-|es-\w+-right)"), "FP Combined Corner Plates")),
    ("3.3", "P3 Near Cantilevers", "Cantilevers — near wall",
     (("Walkways", ".*@cn"),)),
    ("3.4", "P3 Ribbons + Filter Skid", "Under-grate ribbons (sump + brown suction) + pipe supports + pinhole filter skid (F-1..F-3 + P-04/SV-02/DV-02 + ACC-02) + skid-side plumbing",
     ("Skid plumbing", "Ribbon Support Cross-beams", "Pinhole-Wall Kit", "Skid row (P-04 · SV-02 · DV-02)", ("Corridor Equipment", "Clip block screw.*@back"))),
    ("3.5", "P3 Pinhole Plumbing", "Extend plumbing to the pinhole-wall panel",
     ("TAP-01 + Spray Supply",)),
    ("3.6", "P3 Film-Plane Top Beams", "Film-plane top beams (left stub onto its far-left flange of 1.9; the right one with its skate already on it), before the tray is in the way",
     (("Film Plane Mechanism", "(?!.*-stop).*@T[LR]-rl-|" + SKATE.format("T")),)),
    ("3.7", "P3 Processing Tray", "Processing tray",
     ("Processing Tray",)),
    ("3.8", "P3 Left Cantilevers", "Left-walkway floor-leg cantilevers (bolt onto the Phase-1 sub-plate)",
     (("Walkways", r".*@(lc|es-\w+-left)"),)),
    ("3.9", "P3 Walkway", "Walkway grating (all sections)",
     ("Walkways",)),
    ("3.10", "P3 Wall Hole", "Pinhole wall hole cut, wall adapter with the shutter's pipe welded in, shutter frame welded on outside, sealed and painted — the shut slide closes the hole from here on",
     (("Pinhole Assembly", ".*@(adapter$|shutter-)"),)),
    ("4.1", "P4 External Panel", "External power panel (yellow box)",
     (("Electrical", r"Cooler outlet|EP (box|pan)|Hood rod|Lug: solar|MC4|NEMA|PV[+-] pigtail|Power-panel|Solar busbar|WR duplex"),)),
    ("4.2", "P4 EP Back Board", "Electrical panel, back board: fuse box, fuses, contactor, inverter, shore charger + batteries; the outside E-stop",
     ("Electrical", ("EP External Wiring (PV + E-stop)", "E-stop parallel link"))),
    ("4.3", "P4 EP Front", "Electrical panel, front: the fascia with the switches + E-stop, and the solar charger's and fan converters' cross-members, wired up",
     (("Electrical", EP_FRONT), "EP External Wiring (PV + E-stop)")),
    ("4.4", "P4 Corridor Wiring", "Connect the Cct-C corridor wiring and Fan A's Cct-A cable to the EP (down the riser)",
     (("Corridor Pump Wiring (Cct C)", r"Cct C feed \(EP"), ("Fan Wiring", r"Circuit A (riser|supply)"))),
    ("4.5", "P4 Lights", "Lights",
     ("Lighting & Wiring",)),
    ("4.6", "P4 Wiring + Fit-out", "Fan B + its Cct-B wiring + shelf",
     ("Fans A & B", "Fan Wiring", "Chemistry Shelf")),
    ("5.1", "P5 Pinhole", "Pinhole mechanism on its wall adapter of 3.10 (gasket + two front plates + washer + carrier + ring)",
     ("Pinhole Assembly",)),
    ("5.2", "P5 Film-Plane Bottom Beams", "Film-plane bottom beams (left stub onto its far-left flange of 1.9, right beam, its skate already on it, onto the combined corner plates of 3.2)",
     (("Film Plane Mechanism", "(?!.*-stop).*@B[LR]-rl-|" + SKATE.format("B")), ("FP Combined Corner Plates", "BR seat screw"))),
    ("5.3", "P5 Film Plane", "Film plane + left skates + cross-slides (screen + frame) + rack-back stops",
     ("Film Plane Mechanism",)),
    ("5.4", "P5 Drum Cage", "Light-trap drum support cage + axle beams + SKF 6215 bearings + mount plates + floor HDPE",
     ("Light-Trap Cage", ("Light-Trap Bay", "Bay floor"))),
    ("5.5", "P5 Drum Skins", "Light-trap HDPE skins — rotating drum shell + fixed Ø800 housing panels + H-mullions",
     ("Light-Trap Drum",)),
    ("5.6", "P5 Surround", "Light-trap outer HDPE surround/bay (walls + roof) + cage rivets",
     ("Light-Trap Bay",)),
    ("5.7", "P5 Spray Bar", "Spray bar (over the processing tray)",
     ("Spray Bar",)),
)
LEFT_OUT = {"Container Shell", "Container Far Wall", "Container Floor", "Cargo Doors", "Solar Array", "Evap Cooler & Duct"}      # the bought container, and what stands outside it
PHASES = {"1": "Phase 1 — Geometry Set-Out", "3": "Phase 3 — Framing", "4": "Phase 4 — Electrical", "5": "Phase 5 — Photo System"}      # phase 2 measures; it builds nothing
BOARD = (0.30, 0.35)                                          # the wall's plywood, seen through: the plumbing goes up in front of it
GHOST = (1, 0.15, (140, 146, 155))
STATIC = "P{}-static".format
TAGS = ["Context", *(tag for _, tag, _, _ in STEPS), *map(STATIC, "134")]


def text(q):
    return f"{q.name} @{q.key}" if hasattr(q, "key") else f"{q.name} @{'/'.join([*q.through, q.into or ''])}"


def sorted_out():
    """→ {step: [(component, parts, joints)]}: every part of the container in the one step it goes in at."""
    asked = [(step, *c) for step, _, _, comps in STEPS for c in comps if isinstance(c, tuple)]
    rest = {c: step for step, _, _, comps in STEPS for c in comps if isinstance(c, str)}
    out = {step: [] for step, *_ in STEPS}
    for comp in CP.components():
        if comp in LEFT_OUT:
            continue
        ours = [(step, re.compile(names)) for step, c, names in asked if c == comp]
        got = {}
        for k, things in enumerate((TOTE.totes(alpha=0.85), []) if comp == "IBC Stack" else CP.part_of(comp, True)):
            for q in things:
                step = next((s for s, names in ours if names.match(text(q))), None) or rest.get(comp)
                if step is None:
                    raise RuntimeError(f"no step puts in {comp}: {text(q)}")
                got.setdefault(step, ([], []))[k].append(q)
        for step, things in got.items():
            out[step].append((comp, *things))
    return out


def model():
    m = Model("Construction Sequence", TAGS)
    m.add("Container (ghost)", "Context", [Part("floor", "Floor (context)", K.box(0, 0, -t.WALL_T, t.C_LEN, t.C_WID, t.WALL_T), None, "", "#EFEDE4", make="context", alpha=0.18)])
    built = sorted_out()

    def put(node, tag, step, faint=None, top=None):
        for _, parts, joints in built[step]:
            m.add(node, tag, parts, joints, CP.RHO, {W.REINF: "#B0B0B8"}, top=top, faint=faint)
    for step, _, label, _ in STEPS:
        if step[0] != "5":                                    # the last phase is never behind another
            put(f"[built] Step {step} — {label}", STATIC(step[0]), step, GHOST)
    for phase in PHASES:
        steps = [q for q in STEPS if q[0][0] == phase]
        m.hinge(f"Phase {phase} Build", (0, 0, 0), {"_name": f"Phase{phase}Build", "step": 1.0, "onclick": f'ANIMATE("step",{",".join(str(k + 1) for k in range(len(steps)))})'})
        for k, (step, tag, label, _) in enumerate(steps, 1):
            node = f"Step {step} — {label}"
            m.hinge(node, (0, 0, 0), {"_name": f"P{phase}Step{re.sub(r'[^0-9a-z]+', '_', step).strip('_')}", "hidden": float(k > 1), "_hidden_formula": f"Phase{phase}Build!step<{k}"}, f"Phase {phase} Build")
            put(node, tag, step, BOARD if step == "3.1" else None, f"Phase {phase} Build")
    eye, at = m.iso((-0.72, 0.7, 0.5), 1.5)
    for phase, name in PHASES.items():
        m.scene(name, ["Context", *(tag for step, tag, _, _ in STEPS if step[0] == phase), *(STATIC(p) for p in "134" if p < phase)], eye, at, fit="all", zoom=0.76)
    return m.done()
