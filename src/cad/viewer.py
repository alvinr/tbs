#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""viewer.py — self-hosted 3D viewer for the project's models: scenes, tags, labels, part picking, section cut and the
generator's own click-to-animate motion.

    python viewer.py MODEL --out DIR --bundle three-bundle.js        # any model in dependencies.yml

Writes <model>.html (one offline file) and web/ (viewer.html + viewer.js shared by every model, one <model>.bin each) for
a site: <iframe src="viewer.html?m=lighttrap&scene=Overview">.  web/ needs no third-party host.
"""
import argparse
import base64
import gzip
import hashlib
import importlib
import json
import math
import os
import re
import shutil
import struct
import time

import numpy as np

import assembly as A
import kernel as K
import models as M
from webmodel import pick

TOL, ANG = 0.4, 0.35
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def _js(formula, own):
    """A Dynamic Component formula as a JavaScript expression over at("Name.attr"); its angles are degrees."""
    if not re.fullmatch(r"[\w!.,<>=*/+\-() ]+", formula):
        raise ValueError(f"unsupported formula {formula!r}")
    if set(re.findall(r"([A-Z]{2,})\(", formula)) - {"SIN", "COS", "ABS"}:
        raise ValueError(f"unsupported function in {formula!r}")
    f = re.sub(r"--", "- -", formula)
    return re.sub(r"(?:(\w+)!)?\b([a-z_]\w*)\b", lambda m: f'at("{m[1] or own}.{m[2]}")', f"({f})")


# Panel swing in the order of the operating manual §5.5.8-5.5.50, and §1.3 in reverse: (caption, caption in reverse, component, what happens to it, seconds).
# The generator switches these parts at half swing; `lift` is the travel (mm) before a part fades out.
SWING_STEPS = [("Turn the drum to face the walkway and lock it", "Unlock the drum and turn it back", None,
                {"turn": "DrumRevolve.pos", "to": 2}, 1.6),
               ("Lift out the left film rails", "Refit the left film rails", "Lift-out Film Rail", {"lift": 40}, 1.2),
               ("Lift out the left walkway and near-deck section", "Refit the left walkway and near-deck section", "Lift-out Walkways", {"lift": 350}, 1.2),
               ("Take off the two apron strips", "Set the two apron strips back on", "Pull-out apron strips (removable)", {"lift": 200}, 1.2),
               ("Swing the panel 56°", "Swing the panel back 56°", "Fan B Cable", {"swing": True}, 2.0),     # the cable is drawn for the closed panel only
               ("Fit the two wall stays", "Take off the two wall stays", "Transport Stay Rods", {"fit": True}, 1.0)]


# [motion, the motion it depends on, where that one must be, what to say]: the deployed drum stands through the doorway
LOCKS = [["CargoDoors.shut", "PanelSwing.swing", 1, "Doors close only with the panel in transport"],
         ["PanelSwing.swing", "CargoDoors.shut", 0, "Open the cargo doors first"]]


def _swing_steps(nodes):
    at = {n["name"]: k for k, n in enumerate(nodes)}
    switched = {n["name"] for n in nodes if "PanelSwing!swing" in n["dc"].get("_hidden_formula", "")}
    if switched != {s[2] for s in SWING_STEPS if s[2]}:
        raise RuntimeError(f"swing steps do not cover the generator's switched parts: {switched ^ {s[2] for s in SWING_STEPS if s[2]}}")
    return {"PanelSwing.swing": [{"text": t, "back": b, "node": at.get(c), "sec": sec, **how} for t, b, c, how, sec in SWING_STEPS]}


def _turn_panel_drum(parts, nodes, loc):
    """The generator turns only the rotor of its "Drum revolve" scene and draws the panel's drum static: give the panel's
    copy the same formula, about the same axis, inside the panel so it still swings with it."""
    def key(p):
        b = p["solid"].moved(loc[p["node"]]).bounding_box()
        return p["name"], *(round(v, 1) + 0.0 for v in (*b.min, *b.max))
    panel = next(k for k, n in enumerate(nodes) if n["name"] == "Panel Swing")
    rotor = next(k for k, n in enumerate(nodes) if n["name"].startswith("Drum Rotor"))
    turning = {key(p) for p in parts if p["node"] == rotor}
    mine = [p for p in parts if p["node"] == panel and key(p) in turning]
    if {key(p) for p in mine} != turning:
        raise RuntimeError(f"panel drum differs from the rotor: {turning - {key(p) for p in mine}}")
    move = lambda x, y: [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, 0]]
    (ax, ay), (px, py) = ([row[3] for row in nodes[k]["T"][:2]] for k in (rotor, panel))
    dc = {k: nodes[rotor]["dc"][k] for k in ("_name", "_rotz_formula")}
    nodes.append({"name": "Panel drum rotor", "parent": panel, "T": move(ax - px, ay - py), "shift": move(-ax, -ay), "dc": dc})
    for p in mine:
        p["node"] = len(nodes) - 1


def lighttrap():
    import lighttrap_b3d as L
    ruby, nodes, parts = L.build()
    import generate_lighttrap_model as lt
    import tbs_draw as d
    for p in parts:
        if p["name"].startswith(("Corner skin", "Center-zone face skin")):                  # the generator means these for "Panel skin" but its name test is case-sensitive
            p["tag"] = "Panel skin"
    every = sorted({p["tag"] for p in parts})
    hide = lambda *t: [x for x in every if x not in t]
    main = hide("Drum Revolve")
    pages = re.findall(r'model\.pages\.add\("([^"]+)"\)', ruby)
    scenes = {      # the generator's five pages (generate_ruby's scene block), same tags and cameras
        "Overview": {"on": main, "eye": [-4200, -4600, 3900], "at": [500, 1180, 1150]},
        "Handle · Frame · Pivot": {"on": ["Door Frame", "Pivot Axle", "Panel Swing", "Drum shell", "Panel skin"], "eye": [3200, 250, 1950], "at": [120, 1150, 1080]},
        "Steel · Pivot · Frame · Cage": {"on": hide("Panel skin", "Fan B", "Drum shell", "Drum Revolve", "Walkways", "Bottom Apron", "Plywood"),
                                         "eye": [2600, 3300, 2000], "at": [-300, 1750, 1150]},
        "Drum revolve": {"on": ["Drum Revolve"], "eye": [1500, -1100, 2700], "at": [lt.DRUM_CX, lt.DRUM_CY, 1150]},
        "Labeled": {"on": main + ["Labels"], "eye": [-4200, -4600, 3900], "at": [500, 1180, 1150]},
    }
    if list(scenes) != pages:
        raise RuntimeError(f"viewer scenes {list(scenes)} are not the generator's {pages}")
    swing = ["Door Frame", "Pivot Axle", "Panel Swing", "Drum shell", "Panel skin", "Fan B"]
    for name, focus, zoom in (("Overview", main, .95), ("Labeled", main, .8), ("Handle · Frame · Pivot", swing, .9), ("Steel · Pivot · Frame · Cage", swing, .85),
                              ("Drum revolve", ["Drum Revolve"], .85)):
        scenes[name] |= {"focus": focus, "zoom": zoom}           # like the generator, each scene is zoomed to its own parts
    loc = {k: A.location(A.world(nodes, k)) for k in range(len(nodes))}

    def center(match, top=False):
        bb = [p["solid"].moved(loc[p["node"]]).bounding_box() for p in parts if match(p)]
        lo, hi = np.min([tuple(b.min) for b in bb], 0), np.max([tuple(b.max) for b in bb], 0)
        return [*(lo[:2] + hi[:2]) / 2, hi[2] if top else (lo[2] + hi[2]) / 2]
    labels = []
    vec = lambda *v: [float(q.replace(".mm", "")) for q in d.leader_vec(*v).split(",")]
    for name, text, *dv in lt.LIGHTTRAP_LABELS:
        labels.append([*center(lambda p: p["comp"] == name, True), *vec(*dv), text, "Labels", None])
    for row in lt.LIGHTTRAP_POINT_LABELS:
        if isinstance(row[0], str):
            first = next(p["id"] for p in parts if p["name"] == row[0])
            labels.append([*center(lambda p: p["id"] == first), *vec(*row[2:]), row[1], "Labels", None])
        else:
            labels.append([*row[:3], *vec(*row[4:]), row[3], "Labels", None])
    _turn_panel_drum(parts, nodes, loc)
    return parts, nodes, scenes, labels, {"title": "Light trap", "scene": "Overview", "source": M.source(ruby), "steps": _swing_steps(nodes), "locks": LOCKS}


# the generator's own drum, housing, hubs and cage: everything drum_def.py now defines
OLD_DRUM = re.compile(r"LT |Drum (frame|top|bottom|upper|lower) |Drum-lock ")


def drum():
    """The light trap with its drum, housing and cage taken from drum_def.py, in the generator's five scenes and motions."""
    import drum_def as D
    parts, nodes, scenes, labels, info = lighttrap()
    panel, rotor = (next(k for k, n in enumerate(nodes) if n["name"] == q) for q in ("Panel Swing", "Panel drum rotor"))
    gone = [p for p in parts if p["tag"] == "Drum Revolve" or p["node"] in (panel, rotor) and OLD_DRUM.match(p["name"])]
    if any(p["node"] == rotor for p in parts if p not in gone):
        raise RuntimeError("the generator's drum has parts drum_def.py would leave behind")
    parts = [p for p in parts if p not in gone]
    nodes[rotor]["shift"] = IDENT                                # drum_def.py is drawn about the drum axis already
    nodes.append({"name": "Drum housing", "parent": panel, "T": nodes[rotor]["T"], "shift": IDENT, "dc": {}})
    fixed = len(nodes) - 1

    made, js = D.build()
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

    def tag(p):
        if p.mat == "HDPE":
            return "Drum shell"
        return {"context": "Drum cage", "weld": "Drum welds"}.get(p.make, "Drum" if p.moves else "Drum housing + hubs")
    new = [{"name": p.name, "comp": f"{p.reg or 'hinged-panel frame'}" + (f" · {p.mat} · {K.volume(p.solid) * 1e-9 * D.RHO[p.mat]:.2f}kg" if p.mat and p.make == "made" else ""),
            "tag": tag(p), "node": rotor if p.moves else fixed, "rgb": rgb(p.color), "alpha": p.alpha, "solid": p.solid} for p in made]
    new += [{"name": f"{j.name}: {j.spec}", "comp": j.reg, "tag": "Fasteners, drum" if j.moves else "Fasteners, housing", "node": rotor if j.moves else fixed, "rgb": rgb("#D9A441"), "alpha": 1.0, "solid": j.solid} for j in js]
    mine = sorted({p["tag"] for p in new})
    for name, s in scenes.items():                               # each scene as the generator has it, the drum's parts split over more tags
        hides_shell = "Drum shell" not in s["on"]
        s["focus"] = mine if name == "Drum revolve" else s["focus"] + mine
        s["on"] = mine if name == "Drum revolve" else sorted((set(s["on"]) - {"Drum Revolve"}) | {q for q in mine if not (hides_shell and q == "Drum shell")})
    c = [D.t.DRUM_CX, D.t.DRUM_CY]
    look = {"eye": [c[0] - 2300, c[1] - 2600, 2700], "at": [*c, 1150]}
    look |= {"focus": mine, "zoom": .9}
    scenes |= {"Drum only": {"on": ["Drum", "Drum shell", "Fasteners, drum"]} | look, "Drum fasteners only": {"on": ["Fasteners, drum", "Fasteners, housing"]} | look,
               "Drum top hub": {"on": [q for q in mine if q != "Drum shell"], "eye": [c[0] - 700, c[1] - 900, 2750], "at": [*c, 2140]}}
    return parts + new, nodes, scenes, labels, info | {"title": "Light trap", "swapped": ["drum_def: the drum"]}


MOVES = ("x", "y", "z", "rotx", "roty", "rotz", "hidden")


def swapped(name, got):
    """Today's model with every part that a definition in SWAPS covers replaced by the defined one, in the same place, tag and node.
    The copies are found by the old anchor part; a definition is only ever moved, never turned."""
    parts, nodes, scenes, labels, info = got
    for module in filter(None, SWAPS):
        D = importlib.import_module(module)
        if hasattr(D, "swap"):                                   # a mechanism whose copies are posed or split over moving parts
            had = {id(p) for p in parts}
            parts, gone, came = D.swap(parts)
            parts = [p if id(p) in had else p | {"own": module} for p in parts]
            if came:
                info = info | {"swapped": info.get("swapped", []) + [f"{module}: {gone if isinstance(gone, int) else len(gone)} parts → {came if isinstance(came, int) else len(came)}"]}
            continue
        rule = D.SWAP | D.SWAP.get("in", {}).get(name, {})
        if rule.get("only", name) != name:
            continue
        old = re.compile(rule["old"])
        fit = lambda key, table: next((v for q, v in table.items() if key.startswith(q)), None)
        found = [p for p in parts if p["name"].startswith(rule["anchor"][0])]
        if not found:
            continue
        made, js = D.build(**rule.get("build", {}))
        if "keys" in rule:                                       # a model that shows only some of the system's assemblies
            made, js = pick(made, js, *rule["keys"])
        home = K.bounds(next(p.solid for p in made if p.key == rule["anchor"][1]))[0]
        gone = [p for p in parts if old.match(p["name"])]
        if not gone:
            continue
        new = []
        mid = lambda b: [(q + w) / 2 for q, w in zip(*K.bounds(b))]
        where = {id(p): mid(p["solid"]) for p in gone if p["solid"]}
        by_name = {q: [p for p in gone if p["name"].startswith(q) and p["solid"]] for q in rule["like"].values()}

        def near(q, k, at):
            """The old part whose tag and node a new one takes: of those called q in the k-th copy, the closest."""
            if not by_name.get(q):
                return found[k]
            n, odd = divmod(len(by_name[q]), len(found))         # a model draws its copies one after the other
            return min(by_name[q] if odd else by_name[q][k * n:(k + 1) * n], key=lambda p: math.dist(where[id(p)], at))

        def look(was, rgb, alpha):
            """A part shown see-through today (the finished work in a later build phase) stays so."""
            return {"rgb": was["rgb"], "alpha": was["alpha"]} if was["alpha"] < alpha else {"rgb": rgb, "alpha": alpha}
        for k, a in enumerate(found):
            d = [q - h for q, h in zip(K.bounds(a["solid"])[0], home)]
            for p in made:
                if p.key.startswith((*rule.get("skip", ()), *rule.get("skip_in", {}).get(name, ()), "?")):
                    continue
                body = K.shift(p.solid, d)
                was = near(fit(p.key, rule["like"]), k, mid(body))
                kg = f" · {p.mat} · {K.volume(p.solid) * 1e-9 * D.RHO[p.mat]:.2f}kg" if p.mat and p.make == "made" else ""
                new.append(was | {"name": p.name, "comp": (p.reg or was["comp"]) + kg, "solid": body, "own": module} | look(was, _rgb(rule.get("paint", {}).get(p.color, p.color)), p.alpha))
            for j in js:
                body = K.shift(j.solid, d)
                was = near(fit(j.name, rule["like"]), k, mid(body))
                new.append(was | {"name": f"{j.name}: {j.spec}", "comp": j.reg, "solid": body, "own": module} | look(was, _rgb(j.cat.get("color", "#B9BDC4")), 1.0))
        if len(gone) < rule.get("whole", 0) * len(found):        # a model showing only some of a system keeps showing only those
            boxes = [K.bounds(p["solid"]) for p in gone if p["solid"]]
            shown = lambda c: any(all(lo - 5 <= v <= hi + 5 for v, lo, hi in zip(c, *b)) for b in boxes)
            new = [p for p in new if shown(mid(p["solid"]))]
        # a model can hold one part of a definition once and another twice: a part placed twice in one spot is kept once
        new = list({(p["name"], p["node"], tuple(round(v, 1) for q in K.bounds(p["solid"]) for v in q)): p for p in new}.values())
        parts = [p for p in parts if not old.match(p["name"])] + new
        info = info | {"swapped": info.get("swapped", []) + [f"{module}: {len(gone)} parts → {len(new)}"]}
    return parts, nodes, scenes, labels, info


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# the definitions that fill the models, in this order; the variable tries some of them alone
def stamps(modules):
    """{file: sha256} of the definition files a model was drawn from; lint.py compares them with the files as they are."""
    here, todo, got = os.path.dirname(os.path.abspath(__file__)), list(modules), {}
    while todo:
        f = todo.pop() + ".py"
        if f not in got and os.path.exists(os.path.join(here, f)):
            text = open(os.path.join(here, f), encoding="utf-8").read()
            got[f] = hashlib.sha256(text.encode()).hexdigest()
            todo += re.findall(r"^\s*(?:import|from) (\w+)", text, re.M)
    return dict(sorted(got.items()))


SWAPS = os.environ["TBS_SWAPS"].split(",") if "TBS_SWAPS" in os.environ else [
    "disc_def", "spray_def", "spray_tray_def", "ibc_def", "tote_def", "drum_def", "panel_def", "film_motion", "walkway_def", "walkway_types_def", "walkway_left_def",
    "container_def", "mini_def", "shelf_def", "vent_def", "vent_fan_a_def", "vent_fan_b_def", "waterpanel_def", "waterpanel_skid_def", "water_kit_def", "water_lines_def", "water_clips_def", "scenery_def", "electrical_def", "electrical_pan_def", "electrical_trunk_def", "electrical_kit_def", "electrical_wires_def"]


def pack(parts, nodes, scenes, labels, info):
    """→ bytes: gzip of [u32 header length][header JSON, padded][positions f32][indices u32]. A solid used twice is stored once."""
    pos, idx, meta, seen = [], [], [], {}
    nv = ni = 0
    for p in parts:
        s = p["solid"]
        if s is None:
            continue
        if id(s) not in seen:
            v, tri = K.mesh(s, TOL, ANG)
            v = np.array(v, dtype=np.float32)
            tri = np.array(tri, dtype=np.uint32).ravel()
            lo, hi = K.bounds(s)
            seen[id(s)] = [nv, len(v), ni, tri.size, [round(b - a, 1) for a, b in zip(lo, hi)], round(K.volume(s) / 1000, 2)]
            pos.append(v)
            idx.append(tri)
            nv += len(v)
            ni += tri.size
        tags = p["tags"] if "tags" in p else [p["tag"]] if p["tag"] else []
        meta.append([p["name"], p["comp"], tags, p["node"], list(p["rgb"]), p["alpha"], *seen[id(s)], p.get("top", "")])
    out, calc = [], {}
    for n in nodes:
        dc = n["dc"]
        own = dc.get("_name")
        for k, f in dc.items():
            if k.endswith("_formula"):
                calc[f"{own}.{k[1:-8]}"] = _js(f, own)
        out.append({"name": n["name"], "parent": n["parent"], "T": n["T"], "shift": n["shift"],
                    **{k: _js(dc[f"_{k}_formula"], own) for k in MOVES if f"_{k}_formula" in dc}})
    motions = [{"node": k, "key": f'{nodes[k]["dc"]["_name"]}.{attr}', "stops": stops, "label": nodes[k]["name"]} for k, attr, stops in A.motions(nodes)]
    head = json.dumps({"nv": nv, "parts": meta, "nodes": out, "motions": motions, "calc": calc, "scenes": scenes, "labels": labels, **info}).encode()
    for q in info.get("swapped", ()):
        print("  from its definition,", q)
    head += b" " * (-(len(head) + 4) % 4)
    print(f"{info['title']}: {len(meta)} parts, {len(seen)} solids, {ni // 3:,} triangles, {len(motions)} motions, {len(scenes)} scenes, {len(labels)} labels")
    return gzip.compress(struct.pack("<I", len(head)) + head + np.concatenate(pos).tobytes() + np.concatenate(idx).tobytes(), 9)


def data(name):
    if name in WEB and any(SWAPS):
        *got, info = importlib.import_module(WEB[name]).model()
        return pack(*got, info | {"defs": stamps([WEB[name]])})
    *got, info = swapped(name, SPECIAL[name]() if name in SPECIAL else M.load(name))
    return pack(*got, info | {"defs": stamps(q.split(":")[0] for q in info.get("swapped", ()))})


WEB = {"walkway": "walkway_web", "spraybar": "spraybar_web", "mini-tbs": "mini_web", "film-plane-mechanism": "film_web", "electrical": "electrical_web", "water": "water_web"}                              # models that are built from definitions alone; same_model.py compares them with the old ones
SPECIAL = {"lighttrap": lambda: drum() if any(SWAPS) else lighttrap()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--site", action="store_true", help="also refresh docs/models3d, which publish.sh copies to the site")
    a = ap.parse_args()
    t = time.time()
    blob = data(a.model)
    web = os.path.join(a.out, "web")
    os.makedirs(web, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    page = open(os.path.join(here, "viewer.html"), encoding="utf-8").read()
    app = open(a.bundle, encoding="utf-8").read() + "\n" + open(os.path.join(here, "viewer.js"), encoding="utf-8").read()
    one = page.replace("<!--DATA-->", '<script id="blob" type="text/plain">' + base64.b64encode(blob).decode() + "</script>")
    one = one.replace('<script src="viewer.js"></script>', "<script>" + app.replace("</script", "<\\/script") + "</script>")
    for f, d in ((os.path.join(web, "viewer.html"), page.replace("<!--DATA-->", "").encode()), (os.path.join(web, "viewer.js"), app.encode()),
                 (os.path.join(web, a.model + ".bin"), blob), (os.path.join(a.out, a.model + ".html"), one.encode())):
        open(f, "wb").write(d)
        print(f"  {f}  {len(d) / 1e6:.2f} MB")
    if a.site:
        site = os.path.join(here, "..", "..", "docs", "models3d")
        os.makedirs(site, exist_ok=True)
        for f in ("viewer.html", "viewer.js", a.model + ".bin"):
            shutil.copy(os.path.join(web, f), site)
    print(f"  {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
