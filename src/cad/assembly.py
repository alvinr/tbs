# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""assembly.py — a 3D model's nodes: where each stands, and which of them move on a click."""
import re


def compose(a, b):
    """The 3×4 placement a after b."""
    return [[sum(r[k] * b[k][c] for k in range(3)) + (r[3] if c == 3 else 0) for c in range(4)] for r in a]


def world(nodes, k):
    """Placement of node k's contents in the model, as built."""
    n = nodes[k]
    T = compose(n["T"], n["shift"])
    # child instances already carry the parent's shift in their own T, so climb with bare placements
    p = n["parent"]
    while p is not None:
        T = compose(nodes[p]["T"], T)
        p = nodes[p]["parent"]
    return T


def location(T):
    from build123d import Location, Plane
    return Location(Plane(origin=[T[i][3] for i in range(3)], x_dir=[T[i][0] for i in range(3)], z_dir=[T[i][2] for i in range(3)]))


def motions(nodes):
    """The clickable nodes: [(node index, attribute, [stops])] from each onclick ANIMATE()."""
    out = []
    for k, n in enumerate(nodes):
        m = re.match(r'ANIMATE\("(\w+)",(.*)\)$', n["dc"].get("onclick", ""))
        if m:
            out.append((k, m.group(1), [float(v) for v in m.group(2).split(",")]))
    return out
