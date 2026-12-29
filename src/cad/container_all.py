# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_all.py — everything in the container, assembled, for the drawings that show the whole of it.

The parts are the overview model's (overview_web.py), standing in the container of container_def. Assembling takes most of a minute, so the
solids are kept in the temporary folder until a source changes.
"""
import contextlib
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
import overview_web
from container_parts import part_of
from part import Part

_HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = {"Container Shell", "Container Floor", "Container Far Wall"}                       # container() draws it whole


def _key():
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(_HERE, "*.py")) + glob.glob(os.path.join(_HERE, "old", "*.py")) + glob.glob(os.path.join(_HERE, "..", "models", "*.py")) + glob.glob(os.path.join(_HERE, "..", "generators", "*.py"))):
        if not os.path.basename(f).startswith("container_sheets"):
            h.update(open(f, "rb").read())
    return h.hexdigest()[:16]


def _assemble(path):
    if path.endswith("-today"):                              # clash.py --both: the same test on what the old script draws
        sys.path.insert(0, os.path.join(_HERE, "old"))
        import models
        got = [p for p in models.load("overview")[0] if p["solid"]]
    else:
        got = [p for p in overview_web.model(part_of)[0] if p["top"] not in SHELL]
    own = f"{path}.{os.getpid()}"
    K.save([p["solid"] for p in got], own)
    with open(own + ".names", "wb") as f:
        pickle.dump([(p["tags"][-1] if p["tags"] else "", p["name"], p["rgb"], p["alpha"], p.get("own", "")) for p in got], f)
    os.replace(own + ".names", path + ".names")
    os.replace(own, path)
    for old in glob.glob(os.path.join(tempfile.gettempdir(), "tbs-contents-*")):
        with contextlib.suppress(FileNotFoundError):         # another check, run at the same time, took it first
            if os.path.getmtime(old) < time.time() - 86400:
                os.remove(old)


def stored(today=False):
    """→ (file of solids, [(tag, name, rgb, alpha, the definition it comes from or "")]), in the same order. `today`: as the old scripts draw it, shell and all."""
    path = os.path.join(tempfile.gettempdir(), f"tbs-contents-{_key()}{'-today' if today else ''}")
    if not os.path.exists(path):                             # in a process of its own: a model loads only where no builder has run yet
        subprocess.run([sys.executable, os.path.abspath(__file__), path], check=True)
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
