# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""borrow.py — solids of the parts another system's 3D builder draws, for a definition that needs them as they stand: bought
parts with a datasheet shape, pipes, and neighbors shown for context.

    import borrow                                   # before any generate_*_model import: it installs the recorder
    import generate_walkway_model as W
    parts = borrow.parts(W.cantilevers(), make="context")

Only for builder text that draws in absolute coordinates; a builder that places copies with a transformation needs models.load().
"""
import backend as B
from part import Part

B.install()


def parts(ruby, make="bought", mat=None, reg="", skip=()):
    """[Part] for everything drawn in a builder's output; keys are the names, numbered where a name repeats."""
    if "add_instance" in ruby or "transform" in ruby:
        raise ValueError("this builder moves its groups after drawing them; use models.load() for its parts")
    out, seen = [], {}
    for k in map(int, B.MARK.findall(ruby)):
        p = B.PARTS[k]
        if p["error"]:
            raise RuntimeError(f"{p['name']}: {p['error']}")
        if p["name"].startswith(tuple(skip) or "\0"):
            continue
        n = seen[p["name"]] = seen.get(p["name"], 0) + 1
        out.append(Part(p["name"] + (f" #{n}" if n > 1 else ""), p["name"], p["solid"], mat, reg, "#%02X%02X%02X" % tuple(p["rgb"]), make=make, alpha=p["alpha"] or 1.0))
    return out
