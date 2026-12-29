# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_k.py — Support detail Sheets 4 and 5, shop sheets: the pinhole wall's two backing boards, and the corridor's boards, spines and blocks."""
import collections
import functools

import corridor_at as cp
import hole_table as HT
import kernel as K
import skid_at as pw
import tbs_constants as t
import water_clips_def as WC
import waterpanel_def as WP
from part import CATALOG
from shop_views import chain, face, mm, small
from tbs_drawing import fmt_dia, fmt_num
from walkway_sheets_i import Sheet

HEADS = ["HOLE", "DRILL", "FROM LEFT", "FROM BELOW", "FOR"]
FOR = {"Clip block screw": "pipe-clip block", "Rest-rail screw": "solar rest rail", "Skid block screw": "mounting block", "RP3 screw": "spacer block",
       "Spine cleat screw, rear panel": "spine cleat", "Spine cleat screw, spine": "spine cleat"}
PIPES = {"rear": ("DV-01 waste pipe", "DV-02 waste pipe", "X3 drain hose", "X4 drain hose", "X4 waste pipe"),
         "shirt": ("X4 waste pipe", "P-02 cable", "S-05 cable", "S-03 cable", "pump cable, P-01")}        # in the order of corridor_at's REAR_HOLES and SHIRT_HOLES


def made(s, key, n, at, way):
    """hole_table.made() for these boards: what it cannot know is a tee-nut's seat, the wall studs and the pipes' holes."""
    here = lambda q: all(abs(q[a] - c) < 0.15 for a, c in at.items())
    j = next((j for j in s.js if key in (*j.through, j.into) and here(j.at)), None)
    if j and j.nut and key == j.into:
        return f"{fmt_dia(CATALOG[j.nut]['drill'])}, Ø{fmt_num(CATALOG[j.nut]['flange_d'] + 1)} × {mm(j.sink)} behind", "tee-nut, filter bracket"
    what, use = HT.made(s, key, n, at, way, FOR)
    if key in PIPES and not use:
        use = next(name for name, (y, z, _) in zip(PIPES[key], cp.REAR_HOLES if key == "rear" else cp.SHIRT_HOLES) if here((0, y, z)))
    return what, use or ("wall stud" if key.startswith("back-") else "")


def sheet4():
    s = Sheet(4, "Pinhole wall backings — shop sheet", "1:6.5", *WP.skid())
    s.MONO = True
    k, y, rows = 1 / 6.5, 74, []
    for key, x, tag, half in (("back-2", 56, "A", "IBC SIDE"), ("back-1", 250, "B", "EP SIDE")):
        v = face(s, x, y, k, key, "near", f"PINHOLE BACKING, {half} — 1 OFF  (1:6.5)")
        rows += [[f"{tag} · Pinhole backing, {half.replace('SIDE', 'side')}"], *HT.holes(s, v, key, tag, made, fs=4.8)]
    s.table(388, 396, [0, 9, 53, 72, 93], HEADS, rows, pitch=4.4, fs=5.2, w=138)
    s.notes(["NOTES", "1. 18mm exterior plywood, seen from the room; the IBC end is on the left. Hole positions are to the hole's center, from the board's own left end and lower edge.",
             "2. Small holes are drawn larger than they are, so they show. Drill to the table."],
            ["FROM BEHIND", "3. Behind = from the wall side. Every countersink and tee-nut seat is on that side: fit those screws and tee-nuts before the boards go up.",
             "4. The two boards meet edge to edge."])
    return s


@functools.lru_cache(1)
def clip_blocks():
    """The pipe clips' plywood blocks, alike ones together: {(along, across, thick, hole from its nearer end, hole from its nearer side, screw length): how many}."""
    n = collections.Counter()
    for p in WC.build():
        if p.held:
            (x, _, z), _, _, long = p.held
            lo, hi = K.bounds(p.solid)
            wide, thick, tall = (b - a for a, b in zip(lo, hi))
            ends, sides = sorted(((wide, min(x - lo[0], hi[0] - x)), (tall, min(z - lo[2], hi[2] - z))), reverse=True)
            n[tuple(round(q, 1) for q in (ends[0], sides[0], thick, ends[1], sides[1], long))] += 1
    return n


def sheet5():
    P, J = WP.corridor()
    P2, J2 = WP.skid()
    keep = [p for p in P2 if p.key.startswith("mount-")]
    s = Sheet(5, "Corridor boards, spines and blocks — shop sheet", "AS MARKED", P + keep, J + [j for j in J2 if j.into and j.into.startswith("mount-")])
    s.MONO = True
    k, y, faint = 1 / 6.5, 82, dict(color="#555555", lw=0.6, ls=(0, (4, 2.5)), zorder=8)
    cuts, (y0, y1), sz = cp.SHIRT_CUTS, (WP.YN, WP.YN + cp.YW_CUT), cp.SHIRT_Z0
    v = face(s, 46, y, k, "rear", "right", "REAR BOARD\n1 OFF (1:6.5)", side=16)
    for q in (y0 + t.W7_PLY_CHAMFER, y1 - t.W7_PLY_CHAMFER):
        v.line([q, q], [t.CPANEL_Z0, K.bounds(s.by["rear"].solid)[1][2]], **faint)
    z0 = low = t.CPANEL_Z0
    for (a, b, c, d), name, up in zip(cp.REAR_CUTS, ("X3", "X4"), (9, 14)):
        r = (d - c) / 2
        v.dv(39, low, c, mm(c - low), ref=b, fs=5.2)
        v.dv(39, c, d, mm(d - c), ref=b, fs=5.2)
        v.dh(b, a - r, y + (c - z0) * k - 3, mm(b - a + r), ref=c, above=False, fs=5, shift=9)
        v.lead(a - r, (c + d) / 2, 73.5, y + ((c + d) / 2 - z0) * k + up, f"NOTCH FOR THE\n{name} HOSE: {fmt_dia(2 * r)}\nhole, sawn\nopen to\nthe edge", ha="left", fs=5)
        low = d
    rows = [["C · Rear board"], *HT.holes(s, v, "rear", "C", made, fs=4.8)]
    v = face(s, 104, y, k, "shirt", "right", "PUMP-MOUNT SHIRT\n1 OFF (1:6.5)", side=16, under=23)
    a, b = (sorted(c for c in cuts if (c[0] > y0 and c[1] < y1)), sorted((c for c in cuts if c[1] >= y1), key=lambda c: c[2]))
    HT.along(s, v, ("shirt", "slots"), [q for c in a for q in c[:2]], y1, y - 2, lambda q: a[0][2], fs=5.2)
    v.dv(97, sz, a[0][2], mm(a[0][2] - sz), ref=y1, fs=5.2)
    v.dv(97, a[0][2], a[0][3], mm(a[0][3] - a[0][2]), ref=a[1][1], fs=5.2)
    prev = a[0][3]
    for c in b:
        v.dv(97, prev, c[2], mm(c[2] - prev), ref=y1, fs=5.2)
        v.dv(97, c[2], c[3], mm(c[3] - c[2]), ref=y1, fs=5.2)
        v.dh(y1, c[0], y + (c[3] - sz) * k + 3, mm(y1 - c[0]), ref=c[3], fs=5, shift=9)
        prev = c[3]
    rows += [["D · Pump-mount shirt"], *HT.holes(s, v, "shirt", "D", made, fs=4.8)]

    x = 172
    v = face(s, x, y, k, "spine-low", "far", "LOWER SPINE — 1 OFF  (1:6.5)", side=16, under=16, over=4)
    place_holes(s, v, "spine-low", x - 7, y - 8, x + 33, y + 205)
    x = 290
    v = face(s, x, 282, k, "spine-up", "far", "UPPER SPINE — 1 OFF  (1:6.5)", side=17, under=16, over=-8 - 4)
    top = cp.spine_profile()
    lo, hi = K.bounds(s.by["spine-up"].solid)
    zs = sorted({q[1] for q in top})
    corner, dip = min(q[0] for q in top if lo[0] < q[0]), sorted({q[0] for q in top if q[1] == zs[1]})
    chain(v, [corner, dip[0], dip[1], hi[0]], 282 + (zs[2] - lo[2]) * k + 6, zs[2])
    v.dv(x + (hi[0] - lo[0]) * k + 7, lo[2], zs[2], mm(zs[2] - lo[2]), ref=hi[0], right=True, fs=5.4)
    v.dv(x + (dip[0] - lo[0]) * k - 5, zs[1], zs[2], mm(zs[2] - zs[1]), ref=dip[0], fs=5.4)
    v.dh(lo[0], corner, 282 + (hi[2] - lo[2]) * k + 3, mm(corner - lo[0]), ref=hi[2], fs=5.4)
    place_holes(s, v, "spine-up", x - 8, 282 - 8, x + 45, 382)
    x = 290
    v = face(s, x, 208, k, "mouth", "far", "MOUTH BOARD — 1 OFF  (1:6.5)", side=17, under=16, over=4)
    place_holes(s, v, "mouth", x - 7, 208 - 8, x + 30, 252)

    small(s, 168, 330, 0.4, "block-n1-1", "right", "SPACER BLOCK\n12 OFF (1:2.5)", "2× #8 pilot")
    small(s, 214, 330, 0.4, "spine-cleat-1", "right", "", "", across=False)
    small(s, 242, 330, 0.4, "spine-cleat-1", "far", "", "", sizes=False)
    s.title(233, 382, "SPINE CLEAT, 6 OFF (1:2.5)\n3 AS DRAWN, 3 MIRRORED", fs=7)
    s.text(233, 379, "2× #8 pilot, each face", fs=5.8, ha="center", va="bottom")
    for key, bx, name in (("mount-1", 280, "SV-02 BLOCK"), ("mount-2", 326, "3W-DV-02 BLOCK"), ("mount-3", 372, "ACC-02 CRADLE")):
        lo, hi = K.bounds(s.by[key].solid)
        small(s, bx, 92, 0.4, key, "near", f"{name}\n1 OFF (1:2.5)", f"back · {mm(hi[1] - lo[1])} deep", across=False)
    lo, hi = K.bounds(s.by["mount-3"].solid)
    c0, c1, e0, e1 = pw.ACC_CRADLE_SLOT
    v = face(s, 412, 92, 0.4, "mount-3", "left", "", sizes=False)
    chain(v, [lo[1], c0], 92 - 6, lo[2], above=False)
    v.dh(c1, hi[1], 92 - 6, mm(hi[1] - c1), ref=lo[2], above=False, fs=5.4, shift=4)
    chain(v, [lo[2], e0, e1, hi[2]], 412 + (hi[1] - lo[1]) * 0.4 + 6, hi[1], up=True, right=True)
    s.text(412 + (hi[1] - lo[1]) * 0.2, 92 + 42, f"end · slot {mm(c1 - c0)} wide, right through", fs=5.8, ha="center", va="bottom")
    s.table(404, 404, [0, 9, 50, 68, 88], HEADS, rows, pitch=4.05, fs=5, w=130)
    blocks = [[str(n), f"{mm(a)} × {mm(b)}", mm(c), f"{mm(e)}, {mm(f)}", f"{fmt_dia(3)} × {mm(int(long - WP.E))}"] for (a, b, c, e, f, long), n in sorted(clip_blocks().items(), key=lambda q: (q[0][2], q[0]))]
    s.table(404, 404 - 4.05 * (len(rows) + 3), [0, 9, 40, 58, 92], ["OFF", "CLIP BLOCK", "DEEP", "HOLE FROM END, SIDE", "PILOT, #8"], blocks, pitch=4.05, fs=5, w=130)
    s.notes(["NOTES", "1. All 18mm exterior plywood. Rear board and shirt seen from the corridor; the spines and mouth board from the pinhole wall. Hole positions are to the hole's center.",
             "2. Small holes are drawn larger than they are in the two boards with a table. Behind = from the side you don't see.",
             f"3. Rear board: its two long back edges are chamfered {mm(t.W7_PLY_CHAMFER)} at 45° (dashed), its two bottom corners cut {mm(t.CPANEL_CORNER_CUT)} × {mm(t.CPANEL_CORNER_CUT)}."],
            ["BLOCKS", "4. Blocks deeper than 18mm are offcuts glued to depth. A spacer is two loose plies glued face to face.",
             "5. Clip blocks: the pilot goes in the back, the face against the board. Which block goes where: Sheets 1 to 3.",
             "6. Every pilot is Ø3 for a #8 screw, in the middle of the block's width where no dimension says otherwise. The slot in the ACC-02 cradle takes its band clamp."])
    return s


def place_holes(s, v, key, px, py, tx, tz):
    """Every hole of a board that has only a few: chains from its left end and its lower edge, and the drills at tx, tz."""
    lo, hi = K.bounds(s.by[key].solid)
    h, u, n = v.look[0], v.look[2], v.look[4]
    H = K.holes(s.by[key].solid, n)
    for c, r in H:
        v.circle(c[h], c[u], max(r, 0.5 / v.k), fc="white", ec=t.C_OUT, lw=0.7, zorder=9)
        s.given.setdefault((key, h), set()).add(c[h])
        s.given.setdefault((key, u), set()).add(c[u])
    drills = collections.Counter(made(s, key, n, {h: c[h], u: c[u]}, v.look[5])[0] for c, _ in H)
    s.text(tx, tz, " · ".join(f"{many}× {what}" for what, many in drills.items()), fs=5.8, ha="center", va="bottom")
    chain(v, [lo[h], *sorted({round(c[h], 1) for c, _ in H})], py, lo[u], above=False)
    chain(v, [lo[u], *sorted({round(c[u], 1) for c, _ in H})], px, lo[h], up=True)
