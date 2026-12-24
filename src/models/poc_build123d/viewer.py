#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""viewer.py — self-hosted 3D viewer for the build123d models: scenes, tags, labels, part picking, section cut and the
generator's own click-to-animate motion (PoC).

    python viewer.py water|lighttrap|drum --out DIR --bundle three-bundle.js

Writes <model>.html (one offline file) and web/ (viewer.html + viewer.js shared by every model, one <model>.bin each) for
a site: <iframe src="viewer.html?m=lighttrap&scene=Overview">.  web/ needs no third-party host.
"""
import argparse
import base64
import gzip
import json
import os
import re
import shutil
import struct
import time

import numpy as np

import assembly as A
import kernel as K

TOL, ANG = 0.4, 0.35
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def _js(formula, own):
    """A Dynamic Component formula as a JavaScript expression over st["Name.attr"]."""
    if not re.fullmatch(r"[\w!.<>*+\-() ]+", formula):
        raise ValueError(f"unsupported formula {formula!r}")
    return re.sub(r"(?:(\w+)!)?\b([a-z_]\w*)\b", lambda m: f'st["{m[1] or own}.{m[2]}"]', f"({formula})")


def _source(ruby):
    """The model's dependencies.yml source_hash, so lint.py can tell when a published model is behind its generator."""
    import hashlib
    import backend as B
    import manifest
    return "sha256:" + hashlib.sha256(manifest._canonicalize(B.MARK.sub("", ruby)).encode()).hexdigest()


def water():
    import water_b3d as W
    import tbs_draw as d
    ruby, parts, pw = W.build()
    comps = {}
    for p in parts:
        p["node"] = comps.setdefault(p["comp"], len(comps))
    nodes = [{"name": c, "parent": None, "T": IDENT, "shift": IDENT, "dc": {}} for c in comps]
    scenes = {m[0]: {"on": json.loads(m[1])} for m in re.findall(r'^scene\(model, "([^"]+)", (\[.*?\])\)$', ruby, re.M)}
    vec = lambda *v: [float(q.replace(".mm", "")) for q in d.leader_vec(*v).split(",")]
    labels = [[x, y, z, *vec(dx, dy, dz), text, tag, None]
              for rows, tag in ((pw.LABEL_POINTS, "Labels"), (pw.LABEL_CONTEXT_POINTS, "Labels Context"))
              for x, y, z, text, dx, dy, dz in rows]
    return parts, nodes, scenes, labels, {"title": "Water model", "scene": "Plumbing (labeled)", "source": _source(ruby),
                                          "eye": [800, 6000, 2300], "at": [2950, 200, 1100]}


# Panel swing in the order of the operating manual §5.5.8-5.5.45, and §1.3 in reverse: (caption, caption in reverse, component, what happens to it, seconds).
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
        if p["name"].startswith("Corner skin"):                  # the generator means these for "Panel skin" but its name test is case-sensitive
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
    return parts, nodes, scenes, labels, {"title": "Light trap", "scene": "Overview", "source": _source(ruby), "steps": _swing_steps(nodes), "locks": LOCKS}


# the generator's own drum, housing, hubs and cage: everything drum_def.py now defines
OLD_DRUM = re.compile(r"LT |Drum (frame|top|bottom|upper|lower) |Drum-lock ")


def drum():
    """The light trap with its drum, housing and cage taken from drum_def.py, in the generator's five scenes and motions."""
    import hashlib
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
    src = info["source"] + "".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding="utf-8").read() for f in ("drum_def.py", "kernel.py"))
    return parts + new, nodes, scenes, labels, info | {"title": "Light trap (drum from its definition)", "source": "sha256:" + hashlib.sha256(src.encode()).hexdigest()}


def pack(parts, nodes, scenes, labels, info):
    """→ bytes: gzip of [u32 header length][header JSON, padded][positions f32][indices u32]."""
    pos, idx, meta = [], [], []
    nv = ni = 0
    for p in parts:
        s = p["solid"]
        if s is None:
            continue
        v, tri = K.mesh(s, TOL, ANG)
        v = np.array(v, dtype=np.float32)
        tri = np.array(tri, dtype=np.uint32).ravel()
        lo, hi = K.bounds(s)
        meta.append([p["name"], p["comp"], p["tag"], p["node"], list(p["rgb"]), p["alpha"], nv, len(v), ni, tri.size,
                     [round(b - a, 1) for a, b in zip(lo, hi)], round(K.volume(s) / 1000, 2)])
        pos.append(v)
        idx.append(tri)
        nv += len(v)
        ni += tri.size
    out = []
    for n in nodes:
        dc = n["dc"]
        own = dc.get("_name")
        out.append({"name": n["name"], "parent": n["parent"], "T": n["T"], "shift": n["shift"],
                    **{k: _js(dc[f"_{k}_formula"], own) for k in ("rotz", "hidden") if f"_{k}_formula" in dc}})
    motions = [{"node": k, "key": f'{nodes[k]["dc"]["_name"]}.{attr}', "stops": stops, "label": nodes[k]["name"]} for k, attr, stops in A.motions(nodes)]
    head = json.dumps({"nv": nv, "parts": meta, "nodes": out, "motions": motions, "scenes": scenes, "labels": labels, **info}).encode()
    head += b" " * (-(len(head) + 4) % 4)
    print(f"{info['title']}: {len(meta)} parts, {ni // 3:,} triangles, {len(motions)} motions")
    return gzip.compress(struct.pack("<I", len(head)) + head + np.concatenate(pos).tobytes() + np.concatenate(idx).tobytes(), 9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", choices=("water", "lighttrap", "drum"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--site", action="store_true", help="also refresh docs/models3d, which publish.sh copies to the site")
    a = ap.parse_args()
    t = time.time()
    data = pack(*globals()[a.model]())
    web = os.path.join(a.out, "web")
    os.makedirs(web, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    page = open(os.path.join(here, "viewer.html"), encoding="utf-8").read()
    app = open(a.bundle, encoding="utf-8").read() + "\n" + open(os.path.join(here, "viewer.js"), encoding="utf-8").read()
    one = page.replace("<!--DATA-->", '<script id="blob" type="text/plain">' + base64.b64encode(data).decode() + "</script>")
    one = one.replace('<script src="viewer.js"></script>', "<script>" + app.replace("</script", "<\\/script") + "</script>")
    for f, d in ((os.path.join(web, "viewer.html"), page.replace("<!--DATA-->", "").encode()), (os.path.join(web, "viewer.js"), app.encode()),
                 (os.path.join(web, a.model + ".bin"), data), (os.path.join(a.out, a.model + ".html"), one.encode())):
        open(f, "wb").write(d)
        print(f"  {f}  {len(d) / 1e6:.2f} MB")
    if a.site:
        site = os.path.join(here, "..", "..", "..", "docs", "models3d")
        os.makedirs(site, exist_ok=True)
        for f in ("viewer.html", "viewer.js", a.model + ".bin"):
            shutil.copy(os.path.join(web, f), site)
    print(f"  {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
