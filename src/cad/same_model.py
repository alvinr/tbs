#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""same_model.py — does a 3D model built from definitions alone match the one its old SketchUp script gives, with the definitions swapped in?

    python same_model.py walkway                             # exit 1 on a difference that ACCEPTED does not explain

Compares every part (component, tags, name, registry key, box, volume, color), every scene and every label. Kept until the old scripts go.
"""
import importlib
import math
import os
import re
import sys
from collections import Counter

import assembly as A
import kernel as K
import viewer as V

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "old"))
import old_model                                             # noqa: E402

UP = [0.0, 0.0, 1.0]                                          # a camera that names no way up stands upright
NEAR = 0.1                                                    # mm
# model: [(what, a pattern in the difference, why it is right)]
ACCEPTED = {"walkway": [("only old", r"IBC Corridor Frame.*(Bar cleat packer|Weld W3|BC-U screw)", "the old set-in left these floating where it leaves the retaining bars out"),
                        ("moved", r"Beam lock screw, corner plate", "the old set-in hung the near one on the bracket catalog's tag"),
                        ("label", r"TRANSITION PLATE", "its sizes are rounded"),
                        ("look", r"Processing Tray: ", "the old set-in gave the whole tray the color of the plastic shims"),
                        ("look", r"lip screw", "the old set-in made these screws see-through with the rail")],
            "spraybar": [("only old", r"Axle Pin head", "the clevis pin is defined with its head"),
                         ("look", r"Processing Tray: ", "the old set-in gave the whole tray the color of the plastic shims"),
                         ("label", r"FEED POLE|CENTER FEED|MANIFOLD TIES", "it points at the middle of the defined part")],
            "mini-tbs": [("look", r"Tape|Rubber band", "the old set-in gave the tape and the bands the color of the sleeve or box they sit on"),
                         ("only (old|new)", r"^Light cone", "a true cone in place of 32 flat sides, and see-through blue: the old viewer missed its color")],
            "electrical": [
                ("moved", r"Battery Bank → Power Core", "the old set-in hung all the board's screws and clips on the battery's tag"),
                ("only (old|new)", r"Transport Locks", "the stays' anchors are the light trap's own parts; the old script drew each bolt in five pieces"),
                ("comp", r"shim block|inlet plate", "a cut piece shows its weight"),
                ("look", r"", "a bought part has one color in every model; the old scripts each picked their own shade"),
                ("scene", r"(Overview|Labeled|Distribution): (eye|at)", "aimed at the middle of the parts, 200mm further in: the old one also counted what is not drawn"),
                ("label", r"BUSBARS", "it points at the middle of the bar")],
            "water": [
                ("look", r"0\.18\)$", "all that is not water is muted by one rule"),
                ("look", r"", "a bought part has one color in every model; the old scripts each picked their own shade"),
                ("comp", r"(shim block|back layer|inlet plate|riser block|cross-beam|X-port box).*kg$", "a cut piece shows its weight"),
                ("comp|moved", r"End wall|Riser P-clip \(near\)|Wall-standoff (pipe|riser) (P-clip|block)", "with the others of its kind"),
                ("moved", r"RP3 screw|Clip block screw|Filter board wall stud|Spine cleat screw|Riser trunk|Ceiling trunk screw", "the boards' screws stay in view when the boards are put away"),
                ("moved", r"Weld WW11|Deck end seat|Grate clip", "they show with the deck they carry"),
                ("only old", r"BR (wall bolt|seat screw)|Beam lock screw, corner plate", "the old set-in left these floating where it leaves the corner plate out"),
                ("label", r"PINHOLE|ELECTRICAL", "it points at the middle of the defined parts")],
            "film-plane-mechanism": [
                ("look", r"lip screw", "the old set-in made these screws see-through with the rail"),
                ("shifted", r"Whole plane \w+: .*, 0\.8mm", "the old set-in stood the frame 0.8mm behind its corner brackets"),
                ("shifted", r"Whole plane \w+: .*, 1\.0mm", "the old script stood the skates 1mm off in these three scenes"),
                ("only old", r"Film panel \(near-invisible", "the defined board takes the clicks"),
                ("only old", r"Container shell.*Depth rail \w\w (web|flange)", "each rail is one piece, not three boxes"),
                ("only new", r"Container shell.*Depth rail \w\w at", "each rail is one piece, not three boxes"),
                ("name|comp", r"Depth rail \w\w (top|bottom) lip", "the lip bars carry their part key"),
                ("comp", r"Movement (base \()?\w\w.*(rail|lip|angle|board)", "a cut piece shows no weight"),
                ("only (old|new)", r"Movement T[LR]: (Film frame angle|ACM)", "the old model's frame is 12mm too tall, so its cut pieces ended 12mm higher"),
                ("motion", r"(PanelTiltB\w|Plane\w+): numbers differ by up to [1-6]$", "each turns about the true joint: the old model's frame is 12mm too tall and its joint 0.8mm off"),
                ("motion", r"PanelTiltT\w: numbers differ by up to 12$", "each turns about the true joint: the old model's frame is 12mm too tall and its joint 0.8mm off"),
                ("label", r"^'CLICK.*12\.0mm", "it hangs from the frame's true top edge"),
                ("label", r"PINHOLE|Film plane \d+ x|as far as the rails|U-joint limit", "its words were wrong: pinhole on the far wall, frame 1985mm tall, a limit set by the U-joint"),
                ("label", r"only new: .*the rails' limit; less on most sides", "the old model still names the U-joint's 45° limit"),
                ("label", r"only new: .*(TILT|SWING|ROD END)", "in the old model it hung on a U-joint part that is gone, so it no longer showed")]}
SHADE = ("look", r"", "a bought part has one color in every model, and no part is see-through because of what it replaced; the old scripts each picked their own shade")
CUT = ("comp", r"(shim block|back layer|inlet plate|riser block|cross-beam|X-port box).*kg$", "a cut piece shows its weight")
KEYED = ("comp|name", r"Drum side|Cage |axle beam|Flex Duct|Cargo door leaf", "it carries its part key and the name its sheets use")
WATER = [("comp|moved", r"End wall|Riser P-clip \(near\)|Wall-standoff (pipe|riser) (P-clip|block)", "with the others of its kind"),
         ("moved", r"Clip block screw|Spine cleat screw", "with the clip or the board it holds")]
STOP = ("only new", r"Rack-back stop pack|Saddle side plate weld", "decisions 126 and 127: the stop's packing and the side plate's weld")
DIP = ("only (old|new)|comp", r"dip tube|bushing \(2in MNPT|top cap \(Cary|3W-DV-01 \w+ male adapter", "decision 125: the dip tube hangs from an adapter; bushings, caps and adapters are drawn with their bores")
LIGHTS = ("comp|name", r"converter light|Panel light|\) light \(", "decision 115: each light is a part of its own unit")
GROUND = ("only new", r"Inverter ground wire|ground lug at", "the inverter's case ground, which the old script left out")
HANDLE = ("only new", r"Pull handle \(1871A65\)", "the drum's handle, which the old script left out")
POINTS = ("label", r"stands", "it points at the middle or the top of the defined part")
ACCEPTED |= {
    "ibc-stack": [DIP, SHADE, CUT, *WATER, POINTS, ("label", r"RIGHT-WALKWAY SUPPORT", "without the number of the revision that brought it")],
    "construction": [STOP, DIP, LIGHTS, SHADE, CUT, KEYED, *WATER, HANDLE],
    "lighttrap": [
        KEYED, HANDLE, ("look", r"", "the panel's screws, seals and latches in their own colors; the old set-in gave them the color of the plywood"),
        ("only (old|new)|name|comp", r"\((partial|cargo end|door-end, removable)\)|Left walkway|Left deck, lift-out|Deck end seat|Left-walkway floor-leg|Walkways|Lift-out Walkways", "the tray and the walkways are the defined ones, cut off at the same place, with their clips, shims and end seats"),
        ("only (old|new)|name|comp", r"Stay (rod|clevis)|Turnbuckle|Clevis pin|Jaw end", "the wall stays are the defined turnbuckles"),
        ("moved", r"EPDM fold strip, far", "on the far box, which it seals"),
        ("moved", r"Apron base packer bar", "it is screwed to the base and stays on it when the strips come off"),
        ("moved|scene", r"Cargo door leaf|^(Overview|Labeled|Steel .*): (on|focus)", "the doors have a tag of their own"), POINTS],
    "overview": [
        STOP, DIP, LIGHTS, SHADE, CUT, KEYED, *WATER, HANDLE, ("only (old|new)", r"Evap Cooler & Duct", "the flexible duct is one hose, not fourteen rings, and its coupling has the defined name"), POINTS,
        ("label", r"Labels Water Systems|TAP-01|BV-04|PINHOLE\\n\(optical", "each valve, pump and tank is named once; the old scene printed the water and the tote model's labels over each other"),
        ("label", r"PINHOLE \(far wall|Film plane \d+ x|TRANSITION PLATE", "its words were wrong: pinhole on the far wall, frame 1985mm tall, sizes not rounded"),
        ("label", r"only new: .*(TILT|SWING|ROD END|LOWER rails|DOOR FRAME|HINGE PANEL)", "in the old scene it hung on a part that is gone, so it no longer showed")]}

ACCEPTED["water"] += [DIP, LIGHTS]
ACCEPTED["electrical"][:0] = [LIGHTS, ("moved", r"Panel light", LIGHTS[2]), GROUND]
for _whole in ("overview", "construction"):
    ACCEPTED[_whole].insert(0, GROUND)
ACCEPTED["film-plane-mechanism"].append(STOP)
for _moving in ("mini-tbs", "pinhole-disc-holder"):
    ACCEPTED.setdefault(_moving, []).append(("label|moved", r"(?i)double-click|\bclick(:| the ring)", "the viewer moves a part on a double-click, SketchUp on one"))


def facts(p, nodes):
    T = A.world(nodes, p["node"])                            # where its node stands, before anything is clicked: nothing is turned
    lo, hi = ([q + r[3] for q, r in zip(b, T)] for b in K.bounds(p["solid"]))
    return {"name": p["name"], "top": p["top"], "tags": tuple(p["tags"]), "comp": p["comp"], "box": (*lo, *hi), "v": K.volume(p["solid"]), "look": (tuple(p["rgb"]), round(p["alpha"], 2))}


def parts(old, new, was, now):
    out, left = [], [facts(p, now) for p in new]
    for a in (facts(p, was) for p in old if p["solid"] is not None):
        off = lambda b: max(map(abs, map(float.__sub__, map(float, a["box"]), map(float, b["box"]))))          # noqa: B023, E731
        same = lambda b, far: off(b) <= far and abs(a["v"] - b["v"]) <= max(5, 0.002 * a["v"])     # noqa: B023, E731
        fit = [b for b in left if same(b, NEAR)]
        if not fit:
            fit = sorted((b for b in left if (b["name"], b["top"]) == (a["name"], a["top"]) and same(b, 1)), key=off)[:1]
            out += [("shifted", f'{a["top"]}: {a["name"]}, {off(b):.1f}mm') for b in fit]
        if not fit:
            out.append(("only old", f'{a["top"]}: {a["name"]} at {[round(v, 1) for v in a["box"]]}'))
            continue
        b = min(fit, key=lambda b: (b["top"] != a["top"], b["name"] != a["name"], b["look"] != a["look"]))     # noqa: B023
        left.remove(b)
        if (a["top"], a["tags"]) != (b["top"], b["tags"]):
            out.append(("moved", f'{a["name"]}: {a["top"]} → {b["top"]}'))
        for what in ("comp", "look"):
            if a[what] != b[what]:
                out.append((what, f'{b["top"]}: {b["name"]}: {a[what]} → {b[what]}'))
        if a["name"] != b["name"] and "arrow" not in a["name"]:
            out.append(("name", f'{a["name"]} → {b["name"]}'))
    return out + [("only new", f'{b["top"]}: {b["name"]} at {[round(v, 1) for v in b["box"]]}') for b in left]


def scenes(old, new):
    out = [("scene", f"{n} in one model only") for n in old.keys() ^ new.keys()]
    if [*old] != [*new]:
        out.append(("scene", f"order {[*old]} → {[*new]}"))
    for n in old.keys() & new.keys():
        a, b = old[n], new[n]
        for k in a.keys() | b.keys():
            if k in ("eye", "at"):
                if k == "eye" and a.get("fit") == b.get("fit") == "all":      # the viewer sets the distance and the middle itself: only the direction counts
                    ways = [[(q - w) / math.dist(s["eye"], s["at"]) for q, w in zip(s["eye"], s["at"])] for s in (a, b)]
                    if math.dist(*ways) > 0.001:
                        out.append(("scene", f"{n}: seen from {ways[0]} → {ways[1]}"))
                elif a.get("fit") != "all" and math.dist(a[k], b[k]) > 1:
                    out.append(("scene", f"{n}: {k} {a[k]} → {b[k]}"))
            elif ({*a[k]} != {*b[k]}) if k in ("on", "focus") and k in a and k in b else a.get(k, UP) != b.get(k) if k == "up" else a.get(k) != b.get(k):
                out.append(("scene", f"{n}: {k} {a.get(k)} → {b.get(k)}"))
    return out


def labels(old, new):
    out, left = [], list(new)
    for a in old:
        b = next((b for b in left if b[6:] == a[6:]), None)
        if b is None:
            out.append(("label", f"only old: {a[6:8]}"))
            continue
        left.remove(b)
        if math.dist(a[:3], b[:3]) > 1 or math.dist(a[3:6], b[3:6]) > 1:
            out.append(("label", f"{b[6]!r} stands {math.dist(a[:3], b[:3]):.1f}mm from its old point"))
    return out + [("label", f"only new: {b[6:8]}") for b in left]


def motions(old, new):
    """The click motions: the same moving nodes, and every formula the same but for numbers, whose largest difference is given."""
    drive = lambda nodes: {n["dc"]["_name"]: {"at": f"{[r[3] for r in n['T']]}"} | {k: str(v) for k, v in n["dc"].items() if not k.endswith(("_access", "_label", "_lengthunits"))} for n in nodes if n["dc"]}     # noqa: E731
    a, b, out = drive(old), drive(new), []
    if [*a] != [*b]:
        out.append(("motion", f"moving nodes {[*a]} → {[*b]}"))
    num = r"(?<![A-Za-z_\d])\d+(?:\.\d+)?"
    for n in a.keys() & b.keys():
        for k in a[n].keys() | b[n].keys():
            p, q = a[n].get(k, ""), b[n].get(k, "")
            if p == q:
                continue
            bare = lambda f: re.sub(r"\s|(?<=[,(\[])-", "", re.sub(num, "#", f)).replace("+-", "-").replace("*-", "*")     # noqa: E731
            far = [abs(float(u) - float(v)) for u, v in zip(re.findall(num, p), re.findall(num, q))]
            if bare(p) == bare(q) and max(far) < 1e-6:        # written 0 or 0.0
                continue
            out.append(("motion", f"{n}.{k}: {p} → {q}" if bare(p) != bare(q) else f"{n}: numbers differ by up to {math.ceil(max(far))}"))
    return sorted(set(out))


def main():
    name = sys.argv[1]
    old = old_model.load(name)                               # first: the recorder must be in place before a builder draws
    new = importlib.import_module(V.WEB[name]).model()
    diff = parts(old[0], new[0], old[1], new[1]) + scenes(old[2], new[2]) + labels(old[3], new[3])
    diff += motions(old[1], new[1])
    why = lambda d: next((q[2] for q in ACCEPTED.get(name, ()) if re.fullmatch(q[0], d[0]) and re.search(q[1], d[1])), None)     # noqa: E731
    odd = [d for d in diff if not why(d)]
    for d, n in Counter(odd).most_common(60):
        print("  ", f"{n}×" if n > 1 else "", *d)
    known = {}
    for d in diff:
        if why(d):
            known[why(d)] = known.get(why(d), 0) + 1
    print(f"{name}: {len(old[0])} parts from the old script, {len(new[0])} from definitions; {len(new[2])} scenes, {len(new[3])} labels; {len(odd)} unexplained difference(s)")
    for w, n in known.items():
        print(f"   known, {n}: {w}")
    sys.exit(bool(odd))


if __name__ == "__main__":
    main()
