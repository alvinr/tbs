# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_all.py — everything in the container, assembled, for the drawings that show the whole of it.

The parts are the overview model's, each finished system taken from its own definition exactly as the 3D viewer takes it, standing
in the container of container_def. Assembling takes over a minute, so the solids are kept in the temporary folder until a source changes.
"""
import glob
import hashlib
import os
import pickle
import subprocess
import sys
import tempfile
import time

import container_def as C
import kernel as K
import models
import viewer
from part import Part

_HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = ("Pinhole Wall (Yd=0)", "Film Plane Wall", "Far End Wall", "Container ")            # today's plain slabs, and a rail the container has


def _key():
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(_HERE, "*.py")) + glob.glob(os.path.join(_HERE, "..", "models", "*.py")) + glob.glob(os.path.join(_HERE, "..", "generators", "*.py"))):
        if not os.path.basename(f).startswith("container_sheets"):
            h.update(open(f, "rb").read())
    return h.hexdigest()[:16]


def _assemble(path):
    today = not any(viewer.SWAPS)
    got = [p for p in viewer.swapped("overview", models.load("overview"))[0] if p["solid"] and (today or not p["name"].startswith(SHELL))]
    own = f"{path}.{os.getpid()}"
    K.save([p["solid"] for p in got], own)
    with open(own + ".names", "wb") as f:
        pickle.dump([(p["tags"][-1] if p["tags"] else "", p["name"], p["rgb"], p["alpha"], p.get("own", "")) for p in got], f)
    os.replace(own + ".names", path + ".names")
    os.replace(own, path)
    for old in glob.glob(os.path.join(tempfile.gettempdir(), "tbs-contents-*")):
        if os.path.getmtime(old) < time.time() - 86400:
            os.remove(old)


def stored(today=False):
    """→ (file of solids, [(tag, name, rgb, alpha, the definition it comes from or "")]), in the same order. `today`: as the old scripts draw it, shell and all."""
    path = os.path.join(tempfile.gettempdir(), f"tbs-contents-{_key()}{'-today' if today else ''}")
    if not os.path.exists(path):                             # in a process of its own: a model loads only where no builder has run yet
        subprocess.run([sys.executable, os.path.abspath(__file__), path], check=True, env=os.environ | ({"TBS_SWAPS": ""} if today else {}))
    with open(path + ".names", "rb") as f:
        return path, pickle.load(f)


def contents():
    """[Part] of everything but the container: key "tag/name", tag the 3D view's."""
    path, rows = stored()
    return [Part(f"{tag}/{name}", name, body, None, "", "#%02X%02X%02X" % tuple(rgb), make="context", alpha=alpha, tag=tag)
            for (tag, name, rgb, alpha, _), body in zip(rows, K.load(path), strict=True)]


def container(stand="closed"):
    """The container's parts, keys starting "c-"."""
    parts, js = C.build(stand)
    for p in parts:
        p.key = "c-" + p.key
    return parts, js


if __name__ == "__main__":
    _assemble(sys.argv[1])
