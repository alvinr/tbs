#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""viewer.py — self-hosted 3D viewer for the project's models: scenes, tags, labels, part picking, section cut and
click-to-animate motion.

    python viewer.py MODEL --out DIR --bundle three-bundle.js        # any model in WEB

Writes <model>.html (one offline file) and web/ (viewer.html + viewer.js shared by every model, one <model>.bin each) for
a site: <iframe src="viewer.html?m=lighttrap&scene=Overview">.  web/ needs no third-party host.
"""
import argparse
import base64
import gzip
import hashlib
import importlib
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


def _js(formula, own):
    """A Dynamic Component formula as a JavaScript expression over at("Name.attr"); its angles are degrees."""
    if not re.fullmatch(r"[\w!.,<>=*/+\-() ]+", formula):
        raise ValueError(f"unsupported formula {formula!r}")
    if set(re.findall(r"([A-Z]{2,})\(", formula)) - {"SIN", "COS", "ABS"}:
        raise ValueError(f"unsupported function in {formula!r}")
    f = re.sub(r"--", "- -", formula)
    return re.sub(r"(?:(\w+)!)?\b([a-z_]\w*)\b", lambda m: f'at("{m[1] or own}.{m[2]}")', f"({f})")


MOVES = ("x", "y", "z", "rotx", "roty", "rotz", "hidden")


def stamps(modules):
    """{file in src/: sha256} of the files a model is drawn from, the constants included; lint.py compares them with the files as they are."""
    src, todo, got = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."), list(modules), {}
    while todo:
        name = todo.pop() + ".py"
        f = next((q for q in ("cad/" + name, "generators/" + name) if os.path.exists(os.path.join(src, q))), None)
        if f and f not in got:
            text = open(os.path.join(src, f), encoding="utf-8").read()
            got[f] = hashlib.sha256(text.encode()).hexdigest()
            todo += re.findall(r"^\s*(?:import|from) (\w+)", text, re.M)
    return dict(sorted(got.items()))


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
        meta.append([p["name"], p["comp"], p["tags"], p["node"], list(p["rgb"]), p["alpha"], *seen[id(s)], p.get("top", "")])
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
    head += b" " * (-(len(head) + 4) % 4)
    print(f"{info['title']}: {len(meta)} parts, {len(seen)} solids, {ni // 3:,} triangles, {len(motions)} motions, {len(scenes)} scenes, {len(labels)} labels")
    return gzip.compress(struct.pack("<I", len(head)) + head + np.concatenate(pos).tobytes() + np.concatenate(idx).tobytes(), 9)


def data(name):
    *got, info = importlib.import_module(WEB[name]).model()
    return pack(*got, info | {"defs": stamps([WEB[name]])})


# model (its name in dependencies.yml and on the page) → the module that puts it together
WEB = {"overview": "overview_web", "construction": "construction_web", "lighttrap": "lighttrap_web", "film-plane-mechanism": "film_web", "walkway": "walkway_web", "ibc-stack": "ibc_web", "water": "water_web",
       "electrical": "electrical_web", "spraybar": "spraybar_web", "pinhole-disc-holder": "disc_web", "mini-tbs": "mini_web"}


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
