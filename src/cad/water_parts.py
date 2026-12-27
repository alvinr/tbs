# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_parts.py — every part of the water system from its definition, sorted into the components of the 3D model; the drawings take what they show from here."""
import re

import electrical_kit_def as EK
import electrical_wires_def as EW
import kernel as K
import water_clips_def as CLIPS
import water_kit_def as KIT
import water_lines_def as LINES
import waterpanel_def as PANEL
import waterpanel_skid_def as SKID
from part import Part, numbered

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


def component(p):
    return next(comp for comp, _, names in WHERE if re.match(names, p.name))


def system(halves=False):
    """→ {component: (tag, parts, joints)}: every part of the water system, sorted by WHERE; a valve both its line and the kit place is kept once.
    `halves` = in two halves, the lines the build order puts in one half after the other."""
    got, seen = {comp: (tag, [], []) for comp, tag, _ in WHERE}, set()
    for M in (LINES, KIT, CLIPS, PANEL, SKID):
        made = [p for p in LINES.build(halves) if not (halves and p.tag == "whole")] if M is LINES else M.build()
        for k, things in enumerate(made if isinstance(made, tuple) else (made,), 1):
            for p in things:
                at = (p.name, *(round(v) for q in K.bounds(p.solid) for v in q))
                if at not in seen:
                    seen.add(at)
                    got[component(p)][k].append(p)
                    p.own = M.__name__
    return got


SKID_SIDE = ("Skid plumbing", "Skid row (P-04 · SV-02 · DV-02)", "Wet-end kit (raked)", "TAP-01 + spray-bar supply")
BESIDE = ("Ribbon support cross-beams", "IBC-3 dosing plug (9277K33)")


def lines(*comps, less=()):
    """The pumps, filters, valves, pipes and clips of these components, one of each, numbered by name; without the arrows on the valves."""
    got, seen, hoses = [], set(), {}
    for M in (LINES, KIT, CLIPS):
        for p in M.build():
            at = (p.name, *(round(v) for q in K.bounds(p.solid) for v in q))
            comp = component(p)
            if at not in seen and "arrow" not in p.name and comp not in less and (not comps or comp in comps):
                seen.add(at)
                hoses.setdefault(p.name, []).append(p) if p.name.endswith("flex jumper") else got.append(p)
    for name, ribs in hoses.items():                         # ribs flush with the pipe they cover: a drawing shows the hose as one round body
        ends = [K.bounds(q.solid) for q in ribs]
        lo, hi = [min(e[0][k] for e in ends) for k in range(3)], [max(e[1][k] for e in ends) for k in range(3)]
        n = max(range(3), key=lambda k: hi[k] - lo[k])
        at = [lo[k] if k == n else (lo[k] + hi[k]) / 2 for k in range(3)]
        got.append(Part(name, name, K.rod(at, tuple(float(k == n) for k in range(3)), PANEL.HOSE_D / 2, hi[n] - lo[n]), None, "", ribs[0].color, make="bought"))
    return numbered(got)


def corridor_fit():
    """Everything the corridor boards carry, up to the X-port box in the end wall, with the pumps' cables and switches."""
    return numbered(lines(less=(*BESIDE, "Skid row (P-04 · SV-02 · DV-02)")) + EW.pumps() + EK.drain_switches())


def skid_fit():
    return numbered(lines(*SKID_SIDE) + EW.pumps())
