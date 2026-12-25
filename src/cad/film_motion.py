# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_motion.py — the defined film-plane parts set into any of today's models: whole, one side only, split over build steps, or in
the nodes that roll, slide and turn when clicked.

swap(parts) works through the model node by node. A node takes an assembly of a corner (skate, Z carriage, X carriage, frame corner,
rail pieces, the frame) when it held that assembly's leading part, shifted to where that part stood in the node.
"""
import re
from functools import lru_cache

import film_def as D
import kernel as K
import tbs_constants as t

OLD = re.compile(D.SWAP["old"])
FAR = 1e5
# assembly: (its leading part's name today, the defined part that stands there, the keys that come with it)
LEAD = {"skate": (r"Carriage plate", "sk-plate", r"sk-"),
        "Z carriage": (r"Z \(tilt\) carriage(?!.*(UHMW|lever))", "zc-carriage", r"zc-"),
        "X carriage": (r"X \(swing\) carriage(?!.*(UHMW|lever|gib))", "xc-carriage", r"xc-"),
        "frame corner": (r"304 SS corner plate|Corner plate 304", "fr-gusset", r"fr-"),
        "stub": (r"U-rail STUB .*web", "rl-stub", r"rl-(stub|lip-.*-1|stop|L$)"),
        "far bracket": (r"Rail far flange [BT]L$", "rl-far-flange", r"rl-far"),
        "lift-out": (r"U-rail REMOVABLE .*web", "rl-removable", r"rl-(removable|lip-.*-0)"),
        "rail": (r"U-rail \((on its seat|FLANGED)\) web", "rl-rail", r"rl-(rail|lip|stop)"),
        "near saddle": (r"Saddle back-plate \w\w near", "rl-saddle-near-back", r"rl-saddle-near"),
        "far saddle": (r"Saddle back-plate \w\w far", "rl-saddle-far-back", r"rl-saddle-far")}
DEMO_RAIL = r"U-channel rail .*web"                           # the click demo's length of rail, away from any wall
WHOLE = r"Film frame.*bottom.*upstand"
SKIP = D.SWAP["skip"]


@lru_cache(None)
def high():
    """How far above the frame's top edge the model hangs its top corners (imported late: models.py must load first)."""
    import generate_film_plane_mechanism_model as today
    return today.PZ1 - t.FP_FRAME_Z1


@lru_cache(None)
def defined():
    """→ {key: Part}, [(owner key, Joint)]: a joint goes where the first part it passes goes, but the clevis screws go
    with the clevis and the stub's seat screws with the bracket: the light-trap model lifts that bracket out with the rail."""
    P, J = D.build(**D.SWAP["build"])
    own = lambda j: (j.name[:2] + "-fr-clevis" if "clevis" in j.name else
                     j.name[:2] + "-rl-far-flange" if j.name.endswith("L seat screw") else j.through[0])
    return {p.key: p for p in P if not p.key.startswith(SKIP)}, [(own(j), j) for j in J]


@lru_cache(None)
def moved(kind, key, d, keep=None):
    """A solid shifted by d, once per place so the copies share it; `keep` = ((x0, y0, z0), (x1, y1, z1)) cuts it to a window."""
    P, J = defined()
    s = K.shift(P[key].solid if kind == "part" else J[key][1].solid, d)
    if keep:
        (x0, y0, z0), (x1, y1, z1) = keep
        out = [((-FAR,) * 3, (x0, FAR, FAR)), ((x1, -FAR, -FAR), (FAR,) * 3), ((-FAR,) * 3, (FAR, y0, FAR)), ((-FAR, y1, -FAR), (FAR,) * 3), ((-FAR,) * 3, (FAR, FAR, z0)), ((-FAR, -FAR, z1), (FAR,) * 3)]
        a, b = K.bounds(s)
        if any(b[i] <= keep[0][i] or a[i] >= keep[1][i] for i in range(3)):
            return None
        if any(a[i] < keep[0][i] - 0.01 or b[i] > keep[1][i] + 0.01 for i in range(3)):
            s = K.cut(s, *(K.box(*lo, *(q - w for q, w in zip(hi, lo))) for lo, hi in out if all(w < q for q, w in zip(hi, lo))))
    return s


def tag_of(name):
    m = re.search(r"\b([BT][LR])\b", name)
    if m:
        return m[1]
    x, z = map(int, re.search(r"\((\d+),(\d+)\)", name).groups())
    return ("B" if z < t.C_HGT / 2 else "T") + ("L" if x < t.C_LEN / 2 else "R")


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def place(was, keys, d, keep=None):
    """The defined parts and joints whose key matches, as entries of the model, in the node and tags of the part `was`."""
    P, J = defined()
    d = tuple(0.0 if abs(q) < 1.5 else round(q, 3) for q in d)
    look = lambda rgb, alpha: {"rgb": was["rgb"], "alpha": was["alpha"]} if was["alpha"] < alpha else {"rgb": _rgb(rgb), "alpha": alpha}
    out = []                                                  # a part shown see-through today (finished work in a later step) stays so
    for key, p in P.items():
        if re.match(keys, key):
            kg = f" · {p.mat} · {K.volume(p.solid) * 1e-9 * D.RHO[p.mat]:.2f}kg" if p.mat and p.make == "made" else ""
            out.append(was | {"name": p.name, "comp": (p.reg or was["comp"]) + kg, "solid": moved("part", key, d, keep)} | look(p.color, p.alpha))
    for n, (own, j) in enumerate(J):
        if re.match(keys, own):
            out.append(was | {"name": f"{j.name}: {j.spec}", "comp": j.reg, "solid": moved("joint", n, d, keep)} | look(j.cat.get("color", "#B9BDC4"), 1.0))
    return [p for p in out if p["solid"] is not None]


def demo_rail(web):
    """The click demo's rail: a length cut from the middle of the defined one."""
    tag, (lo, hi) = tag_of(web["name"]), K.bounds(web["solid"])
    c, L = D.Corner(tag), hi[1] - lo[1]
    a = (t.LEFT_CUT_YD - L) / 2
    d = ((lo[0] if c.cin > 0 else hi[0]) - c.wo, lo[1] - a, 0)
    cut = place(web, rf"{tag}-rl-(removable|rail|lip-\w+-0)", d, ((-FAR, lo[1], -FAR), (FAR, hi[1], FAR)))
    return [p | {"alpha": web["alpha"]} for p in cut]


def node(parts):
    """What one node of the model becomes."""
    new, first = [], lambda pat: [p for p in parts if re.match(pat, p["name"])]
    P, _ = defined()
    for kind, (pat, key, keys) in LEAD.items():
        for was in first(pat):
            tag = tag_of(was["name"])
            d = [a - b for a, b in zip(K.bounds(was["solid"])[0], K.bounds(P[f"{tag}-{key}"].solid)[0])]
            if key.startswith("rl"):                          # today's rails are three boxes with square ends; they stand where the defined ones do
                d = [0, 0, 0]
            elif tag[0] == "T" and not key.startswith("sk"):
                d[2] -= high()
            new += place(was, f"{tag}-{keys}", d)
    for web in first(DEMO_RAIL):
        new += demo_rail(web)
    corner, whole = first("ACM film-panel corner"), first(WHOLE)
    if corner:                                                # the demo's frame corner: cut from the frame, in its own gusset's place
        gus = first(LEAD["frame corner"][0])[0]
        tag = tag_of(gus["name"])
        c, boxes = D.Corner(tag), [K.bounds(p["solid"]) for p in first("Film frame|ACM film-panel")]
        d = [a - b for a, b in zip(K.bounds(gus["solid"])[0], K.bounds(P[f"{tag}-fr-gusset"].solid)[0])]
        d[2] -= high() if tag[0] == "T" else 0
        far = max(q for b in boxes for q in (abs(b[0][0]), abs(b[1][0])))
        x, z = sorted((c.fcx + d[0] - c.cin, c.cin * far)), sorted((c.fz + d[2] - c.sz, c.sz * far))
        new += place(gus, r"frame-fr-(bottom|top|left|right|acm)", d, ((x[0], -FAR, z[0]), (x[1], FAR, z[1])))
    elif whole:
        was = whole[0]
        d = [a - b for a, b in zip(K.bounds(was["solid"])[0], K.bounds(P["frame-fr-bottom"].solid)[0])]
        new += place(was, r"frame-fr-" if first("Film Plane Screen") else r"frame-fr-(?!muslin)", d)
    return new


def swap(parts):
    """→ (the model's parts with every film-plane part replaced, how many went, how many came)."""
    nodes, out, gone, came = {}, [], 0, 0
    for p in parts:
        nodes.setdefault((p.get("top"), p["node"]), []).append(p)
    for ps in nodes.values():
        new = node(ps)
        keep = [p for p in ps if not (new and OLD.match(p["name"]))]
        out, gone, came = out + keep + new, gone + len(ps) - len(keep), came + len(new)
    return out, gone, came
