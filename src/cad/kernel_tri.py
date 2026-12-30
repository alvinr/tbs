# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""kernel_tri.py — a solid's triangles as arrays, for the sheets.

The same points and triangles, in the same order, as kernel.mesh, read from the kernel's own arrays: build123d makes a Python object of
every point, which is slow. It stands beside kernel.py because every web 3D model carries that file's hash."""
import numpy as np
from nanocct.BRep import BRep_Tool
from nanocct.OSD import OSD_ThreadPool
from nanocct.TopAbs import TopAbs_Orientation
from nanocct.TopLoc import TopLoc_Location


def one_thread():
    """Mesh on one core: for a process that shares the machine with others drawing sheets."""
    OSD_ThreadPool.DefaultPool_s(1)


def triangles(body, tol, ang):
    """→ (points n×3, triangles m×3)."""
    body.mesh(tol, ang)
    pts, tris, offset = [np.empty((0, 3))], [np.empty((0, 3), int)], 0
    for face in body.faces():
        loc = TopLoc_Location()
        poly = BRep_Tool.Triangulation_s(face.wrapped, loc)
        if poly is None:
            continue
        p = np.array(poly.InternalNodes(), dtype=float).reshape(-1, 3)
        if not loc.IsIdentity():
            t = loc.Transformation()
            m, d = t.VectorialPart(), t.TranslationPart()
            m = np.array([[m.Value(r, c) for c in (1, 2, 3)] for r in (1, 2, 3)])
            if np.isin(m, (-1, 0, 1)).all():
                p = p @ m.T + [d.X(), d.Y(), d.Z()]
            else:                                                  # numpy rounds a tilted face otherwise in the last bit, which can swap two faces at one depth
                p = np.array([(v.X(), v.Y(), v.Z()) for v in (poly.Node(i).Transformed(t) for i in range(1, poly.NbNodes() + 1))])
        q = np.array(poly.InternalTriangles(), dtype=int).reshape(-1, 3) + (offset - 1)
        if face.wrapped.Orientation() == TopAbs_Orientation.TopAbs_REVERSED:
            q = q[:, [0, 2, 1]]
        pts.append(p)
        tris.append(q)
        offset += len(p)
    return np.concatenate(pts), np.concatenate(tris)
