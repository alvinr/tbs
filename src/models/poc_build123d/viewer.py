#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""viewer.py — one self-contained HTML file for the build123d water model: scenes, tags, labels, part picking and a
section cut, with no server, account or upload (PoC).

    python viewer.py --out DIR --bundle three-bundle.js
"""
import argparse
import base64
import gzip
import json
import os
import re
import time

import numpy as np

import water_b3d as W

TOL, ANG = 0.4, 0.35


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--reuse", action="store_true", help="keep the last mesh payload, only re-wrap the HTML")
    a = ap.parse_args()
    cache = os.path.join(a.out, "viewer-payload.json.gz")
    if not a.reuse:
        with gzip.open(cache, "wt") as f:
            json.dump(payload(), f)
    wrap(a, json.load(gzip.open(cache, "rt")))


def payload():
    ruby, parts, pw = W.build()
    scenes = {m[0]: json.loads(m[1]) for m in re.findall(r'^scene\(model, "([^"]+)", (\[.*?\])\)$', ruby, re.M)}
    t = time.time()
    pos, idx, meta = [], [], []
    nv = ni = 0
    for p in parts:
        s = p["solid"]
        if s is None:
            continue
        v, tri = s.tessellate(TOL, ANG)
        v = np.array([tuple(q) for q in v], dtype=np.float32)
        tri = np.array(tri, dtype=np.uint32)
        bb = s.bounding_box()
        meta.append([p["name"], p["comp"], p["tag"], p["kind"].replace("ruby_", "").strip("_"), list(p["rgb"]), p["alpha"],
                     nv, len(v), ni, tri.size, [round(c, 1) for c in tuple(bb.size)], round(s.volume / 1000, 2)])
        pos.append(v)
        idx.append(tri.ravel())
        nv += len(v)
        ni += tri.size
    import tbs_draw as d
    labels = [[x, y, z, *[float(q.replace(".mm", "")) for q in d.leader_vec(dx, dy, dz).split(",")], text, tag]
              for rows, tag in ((pw.LABEL_POINTS, "Labels"), (pw.LABEL_CONTEXT_POINTS, "Labels Context"))
              for x, y, z, text, dx, dy, dz in rows]
    raw = np.concatenate(pos).tobytes() + np.concatenate(idx).astype(np.uint32).tobytes()
    blob = base64.b64encode(gzip.compress(raw, 6)).decode()
    print(f"tessellated {len(meta)} parts, {ni // 3:,} triangles, {len(labels)} labels, {len(scenes)} scenes in {time.time() - t:.1f}s")
    return {"head": {"nv": nv, "parts": meta, "scenes": scenes, "labels": labels}, "blob": blob}


def wrap(a, data):
    here = os.path.dirname(os.path.abspath(__file__))
    html = open(os.path.join(here, "viewer.html"), encoding="utf-8").read()
    head = json.dumps(data["head"]).replace("</", "<\\/")
    for key, val in (("/*THREE*/", open(a.bundle, encoding="utf-8").read().replace("</script", "<\\/script")),
                     ("/*HEAD*/", head), ("/*BLOB*/", data["blob"])):
        html = html.replace(key, val)
    f = os.path.join(a.out, "water-viewer.html")
    open(f, "w", encoding="utf-8").write(html)
    print(f"{f}: {os.path.getsize(f) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
