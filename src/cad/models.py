# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""models.py — any of the project's models as solids, with the tree, tags, scenes, labels and motions its generator gives it.

    parts, nodes, scenes, labels, info = load("walkway")

The generator runs unmodified: backend.py records a solid for everything it draws, and its script then runs in plain Ruby
against sketchup_standin.rb, so what is kept, hidden, tagged, labeled and framed is read back rather than restated here.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import backend as B
import kernel as K

HERE = os.path.dirname(os.path.abspath(__file__))
RUBY = "/usr/bin/ruby"                                       # the system Ruby: the script needs nothing but its json library
DEFAULT = "Layer0"


def scripts():
    import deps
    return {n: e["script"] for n, e in deps.ENTRIES.items() if e["kind"] == "model"}


def ruby_of(name):
    """The model's script with every solid marked. One model per process: the recorder is global."""
    if B.PARTS:
        raise RuntimeError("a model is already loaded in this process")
    B.install()
    m = __import__(os.path.splitext(os.path.basename(scripts()[name]))[0])
    lt = sys.modules.get("generate_lighttrap_model")
    if lt:
        B.install_lighttrap(lt)
    return getattr(m, "generate_ruby", None) and m.generate_ruby() or m.build()


def scene_graph(ruby):
    """What SketchUp would hold after running the script."""
    with tempfile.TemporaryDirectory() as d:
        rb, out = os.path.join(d, "model.rb"), os.path.join(d, "model.json")
        with open(rb, "w", encoding="utf-8") as f:
            f.write(ruby)
        subprocess.run([RUBY, os.path.join(HERE, "sketchup_standin.rb"), rb, out], check=True, capture_output=True)
        with open(out, encoding="utf-8") as f:
            return json.load(f)


def _drawn(n):
    """Solid of a shape the script draws by hand: a face with its holes, pushed; lines become thin rods."""
    got = []
    for f in n["faces"]:
        if f["vec"]:
            body = K.bar(f["loop"], f["vec"])
            got.append(K.cut(body, *(K.bar([[a - v for a, v in zip(p, f["vec"])] for p in h], [3 * v for v in f["vec"]]) for h in f["holes"])))
    if got:
        return K.join(*got) if len(got) > 1 else got[0]
    loops = [f["loop"] for f in n["faces"]]
    if loops:                                                # a closed surface with no thickness: a cone or a pyramid
        return K.shell(loops)
    return K.lines([(a, b) for a, b, _ in n["edges"]], 4) if n["edges"] else None


def load(name):
    """→ (parts, nodes, scenes, labels, info), the form viewer.pack() takes."""
    ruby = ruby_of(name)
    g = scene_graph(ruby)
    raw, nodes, parts, at = g["nodes"], [], [], {}
    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]

    def chain(k):
        got = []
        while k is not None:
            if raw[k]["tag"] not in got and raw[k]["tag"] != DEFAULT:
                got.append(raw[k]["tag"])
            k = raw[k]["parent"]
        return got[::-1]
    off = set()
    for k, n in enumerate(raw):
        fixed_off = n["hidden"] and "_hidden_formula" not in n.get("dc", {})
        if fixed_off or n["parent"] in off:
            off.add(k)
            continue
        leaf = "solid" in n
        up = at[n["parent"]] if n["parent"] is not None else None
        moved = [[round(v, 9) for v in r] for r in n["T"]] != ident
        if not leaf or moved or up is None:
            nodes.append({"name": n["name"] or n["defn"], "parent": up, "T": n["T"], "shift": ident, "dc": n.get("dc", {})})
            at[k] = up = len(nodes) - 1
        if not leaf:
            continue
        p = B.PARTS[n["solid"]] if n["solid"] is not None else None
        solid = p["solid"] if p else _drawn(n)
        if solid is None and not n.get("box"):
            continue                                         # an empty group
        top = k
        while raw[top]["parent"] is not None:
            top = raw[top]["parent"]
        comp = raw[n["parent"]]["name"] if n["parent"] is not None else n["name"]
        parts.append({"name": n["name"], "comp": comp or raw[n["parent"]]["defn"], "top": raw[top]["name"], "tags": chain(k), "node": up,
                      "rgb": tuple(n.get("rgb") or (200, 200, 200)), "alpha": n.get("alpha", 1.0), "solid": solid, "error": p and p["error"],
                      "id": n["solid"], "box": n.get("box"), "hex": bool(p and p["hex"]), "kind": p["kind"] if p else "drawn"})
    scenes = {}
    for s in g["scenes"]:
        v = {"on": [t for t in s["on"] if t != DEFAULT], "eye": s["eye"], "at": s["at"], "up": s["up"], "fov": s["fov"]}
        if not s["persp"]:
            v |= {"flat": True, "fit": "all", "zoom": .9}
        elif s["fit"]:
            v |= {"fit": s["fit"], "zoom": .8 if "Labels" in s["on"] else .92}
        scenes[s["name"]] = v
    labels = [[*q["at"], *(q["vec"] or (0, 0, 0)), q["text"], "" if q["tag"] == DEFAULT else q["tag"], None]
              for q in g["labels"] if not q["text"].startswith("© ")]
    return parts, nodes, scenes, labels, {"title": g["name"].replace("TBS-001 ", ""), "scene": next(iter(scenes)), "source": source(ruby), "tags": [q for q in g["tags"] if q != DEFAULT]}


def source(ruby):
    """The model's dependencies.yml source_hash, so lint.py can tell when a published model is behind its generator."""
    import manifest
    return "sha256:" + hashlib.sha256(manifest._canonicalize(B.MARK.sub("", ruby)).encode()).hexdigest()


def check(name):
    """Load a model and compare every solid with the box the script's own SketchUp geometry has."""
    from collections import Counter
    parts, nodes, scenes, labels, info = load(name)
    cause, odd = Counter(), []
    fails = [(p["name"], p["error"]) for p in parts if p["solid"] is None]
    bad = [p["name"] for p in parts if p["solid"] is not None and not K.valid(p["solid"])]
    for p in parts:
        if p["solid"] is None or not p["box"]:
            continue
        lo, hi = K.bounds(p["solid"])
        dev = max(abs(a - b) for a, b in zip((*lo, *hi), (*p["box"][0], *p["box"][1])))
        r = max(b - a for a, b in zip(lo, hi)) if not p["hex"] else sorted(b - a for a, b in zip(lo, hi))[1]
        why = ("same within 0.05mm" if dev <= 0.05 else "hexagon turned on its axis" if p["hex"] and dev < 0.16 * r + 0.1 else "round drawn as a polygon" if p["kind"] not in ("ruby_box", "ruby_prism", "ruby_tri", "_prism_xz") and dev < 0.06 * r
               else "stand-in does not follow the sweep" if p["kind"] in ("ruby_elbow", "ruby_sphere", "_dome_head") else "UNEXPLAINED")
        cause[why] += 1
        if why == "UNEXPLAINED":
            odd.append((round(dev, 2), p["kind"], p["comp"], p["name"]))
    print(f"{name}: {len(parts)} parts, {len(nodes)} nodes, {len(scenes)} scenes, {len(labels)} labels; no solid {fails[:3]}; invalid {bad[:4]}; {dict(cause)}")
    for q in sorted(odd, reverse=True)[:8]:
        print("   ", q)


if __name__ == "__main__":
    check(sys.argv[1])
