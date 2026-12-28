# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_base.py — the sheet class the film-plane sheets share, and how one part is set on a page."""
import film_def as D
import sheet as S

HID = dict(color="#555555", lw=0.6, ls=(0, (4, 2.5)))


class Sheet(S.Sheet):
    TITLE, DOC = "MOVEABLE FILM PLANE", "TBS-FM01 · Film Plane Mechanism"

    def __init__(self, n, *a, pack=False, **k):
        self.SHEETS, self.MONO = ("F12", True) if n[0] == "F" else ("E10", False)
        if pack:
            self.TITLE += " — FABRICATION PACK"
        super().__init__(n, *a, **k)

    def show(self, parts, js):
        """Views and leaders from here on draw these parts: the same corner in another pose, or another corner."""
        self.parts, self.js, self.by = parts, js, {p.key: p for p in parts}


def corner(tag, **k):
    """→ (numbers, parts, joints) of one corner with the frame."""
    P, J = D.build((tag,), **{"rails": False, "muslin": False} | k)
    return D.Corner(tag), P, J


def about(s, x, y, w, h, scale, cx, cz, title=None, look="far", **k):
    """A view of w × h paper mm centered on (cx, cz)."""
    flip = -1 if look in ("near", "right") else 1
    zflip = -1 if look == "plan" else 1
    return s.view(x, y, w, h, scale, cx - flip * w / 2 / scale, cz - zflip * h / 2 / scale, title, look=look, **k)
