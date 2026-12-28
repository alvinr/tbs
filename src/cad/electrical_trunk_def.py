# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_trunk_def.py — the 40×25 PVC cable trunk under the roof and its riser up the wall from the electrical panel, with what fixes them, and the
screw that bonds the panel to the wall. The trunk is drawn as its closed outside.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import electrical_at as em

import kernel as K
import part as P
import tbs_constants as t
from bought_electric import LUG_T
from part import RHO, ST, Joint, Part                       # noqa: F401  (the viewer reads RHO here)

BASE, INTO_WALL = 1.5, (0, -1, 0)                           # the trunk's base, under a screw head


def build():
    lo, hi = em.trunk_span()
    pvc = lambda key, name, *box: Part(key, name, K.box(*box), None, "pvc-trunking", "#C8C8D0", make="bought")            # noqa: E731
    out = [pvc("trunk", "Cable Trunking (40x25 PVC)", lo, t.CEIL_TRUNK_YD0, t.CEIL_TRUNK_Z0, hi - lo, t.CEIL_TRUNK_YD1 - t.CEIL_TRUNK_YD0, t.CEIL_TRUNK_Z1 - t.CEIL_TRUNK_Z0)]
    J = [Joint("Ceiling trunk screw (into the top side rail)", "90822A580", "ibcf-bc-screws", (x, t.CEIL_TRUNK_YD0 + BASE, t.CEIL_TRUNK_SCREW_Z), INTO_WALL, [], BASE) for x in em.trunk_screw_xs()]
    for k, (on, y, z0, z1) in enumerate(em.ep_riser_pieces()):
        out.append(pvc(f"riser-{k}", f"Cable riser trunking (40x25 PVC, on the {on})", em.EP_RISER_X - t.EP_RISER_W / 2, y, z0, t.EP_RISER_W, t.EP_RISER_D, z1 - z0))
    for i, z in enumerate(em.riser_fix_zs(), 1):
        if z <= em.EP_TOP_Z:
            J.append(Joint("Riser trunk screw (EP backboard)", "91070A252", "panel-apron-latch-screws", (em.EP_RISER_X, t.EP_FACE_YD + BASE, z), INTO_WALL, [], BASE, hole=4))
            continue
        rod = lambda y, r, length: K.rod((em.EP_RISER_X, y, z), (0, 1, 0), r, length)      # noqa: E731, B023
        fix = lambda name, y, r, length, reg: out.append(Part(f"riser-{i} {name}", f"Riser trunk {i} {name}", rod(y, r, length), None, reg, ST, make="bought", plain=True))     # noqa: E731, B023
        fix("CD weld stud M5", -t.WALL_SLEEVE_L, t.CD_STUD_M5_D / 2, t.CD_STUD_M5_LONG_L, "cd-weld-stud-m5-long")
        out.append(Part(f"riser-{i} sleeve", f"Riser trunk {i} stud sleeve", K.cut(rod(-t.WALL_SLEEVE_L, t.RISER_SLEEVE_OD / 2, t.WALL_SLEEVE_L), rod(-t.WALL_SLEEVE_L - 1, t.RISER_SLEEVE_ID / 2, t.WALL_SLEEVE_L + 2)),
                        "acetal", "fp-axle-spacer", "#E8E8E0", make="bought", plain=True))
        fix("stud flange nut M5", BASE, t.CD_NUT_M5_FLANGE_D / 2, t.CD_NUT_M5_H, "cd-stud-nut-m5")
    x, y, z = em.BOND_LUG
    J.append(Joint("Bonding lug screw", "90822A580", "ibcf-bc-screws", (x, y + LUG_T, z), INTO_WALL, [], LUG_T))
    return P.build(out, J)


SWAP = {"old": r"Cable Trunking \(|Cable riser trunking|Ceiling trunk screw|Riser trunk |Bonding lug screw", "anchor": ("Cable Trunking (", "trunk"),
        "like": {"riser-0": "Cable riser trunking", "riser-1": "Cable riser trunking", "riser-3": "Riser trunk 3", "riser-4": "Riser trunk 4", "Ceiling trunk screw": "Ceiling trunk screw", "Riser trunk screw": "Riser trunk screw", "Bonding": "Bonding lug screw"}}
