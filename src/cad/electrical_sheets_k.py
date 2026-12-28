# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_k.py — electrical Sheets 13 and 14: every hole and cut-out of the main panel's own boards, plates and angles, for the shop."""
import electrical_def as D                                  # first: it installs the recorder the builders below draw into
import electrical_sheets_a as A
import hole_table as HT
import kernel as K
import sheet as S
import tbs_constants as t
from electrical_sheets_b import Sheet
from part import CATALOG
from tbs_constants import C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

mm = lambda q: fmt_mm(round(q, 1))
PILOT = {4.17: ("#8", 3), 3.51: ("#6", 2.5), 4.83: ("#10", t.WS10_PILOT_D), 6.15: ("#14", t.SMS14_PILOT_D)}
FOR = {"Lip screw": "backboard screw", "Shelf angle screw": "battery shelf angle", "Contactor block screw": "contactor block", "Inverter foot screw": "inverter foot",
       "Fuse block screw #8": "4-way fuse block", "Fuse block screw #10": "main fuse block", "Clip screw, lip": "cross-member clip", "Clip screw, cross-member": "clip to the lip",
       "Fascia screw, splash wall": "fascia screw", "Fascia screw, far lip": "fascia screw", "MPPT foot screw": "solar charger", "Relay tab screw": "relay tab", "Converter screw": "fan converter",
       "Switch screw": "battery switch", "Fan switch plate screw": "fan switch plate", "E-stop plate screw": "E-stop plate", "Light screen screw": "light screen"}


def made(s, key, n, at, way):
    """(the hole in words, what it is for) at `at`, {axis: coordinate}, of a hole along axis n seen looking `way` along it."""
    here = lambda q: all(abs(q[a] - c) < 0.15 for a, c in at.items())
    j = next((j for j in s.js if key in (*j.through, j.into) and here(j.at)), None)
    if j and j.nut and key == j.into:
        return f"{fmt_dia(CATALOG[j.nut]['drill'])}, Ø{fmt_num(CATALOG[j.nut]['flange_d'] + 1)} × {mm(j.sink)} behind", "tee-nut, " + ("contactor" if "Contactor" in j.name else "fuse box")
    if j and key in j.through:
        return fmt_dia(round(j.hole or j.cat["d"] + 0.5, 1)) + (", countersunk" + ("" if j.d[n] * way > 0 else " behind") if j.cat["kind"] == "flat" else ""), FOR[j.name]
    if j:
        name, d = min(PILOT.items(), key=lambda q: abs(q[0] - j.cat["d"]))[1]
        return f"{fmt_dia(d)} × {fmt_mm(int(j.cat['L'] - j.grip))} pilot, {name}", "fascia, FRONT edge" if key == "lip-r" and "far lip" in j.name else FOR[j.name]
    if key == "back":
        tip = any(here((x, 0, z)) for x, z in t.CONTACTOR_HOLES)
        return (f"Ø8 × {mm(t.CONTACTOR_TIP_RELIEF)} deep, front", "contactor screw tips") if tip else ("Ø8", "wall stud")
    lo, hi = K.bounds(s.by[key].solid)
    d = next(2 * r for c, r in K.holes(s.by[key].solid, n) if here(c))
    return fmt_dia(round(d, 1)), {"fascia": "battery switch", "cross": "solar cable"}.get(key, "")


def holes(s, v, key, tag, first=1, **k):
    n, h, u = v.look[4], v.look[0], v.look[2]
    lo, hi = K.bounds(s.by[key].solid)
    rows = HT.drilled(s, v, key, tag, first, **k)
    left, out = lo[h] if v.sx > 0 else hi[h], []
    small = 0.5 / v.k
    for word, _, a, b in rows:
        at = {h: left + v.sx * float(a[:-2].replace(",", "")), u: lo[u] + float(b[:-2].replace(",", ""))}
        *wide, r = sorted((q for c, q in K.holes(s.by[key].solid, n) if all(abs(c[i] - e) < 0.15 for i, e in at.items())), reverse=True)
        v.circle(at[h], at[u], max(small, r), fc="white", ec=C_OUT, lw=0.7, zorder=9)
        for q in wide:
            v.circle(at[h], at[u], q, fc="none", ec="#555555", lw=0.6, ls=(0, (3, 1.5)), zorder=9)
        what, use = made(s, key, n, at, v.look[5])
        out.append([word, what, a, b, use])
    return out


def face(s, x, y, k, key, look, name, over=0, under=6, side=6, sizes=True):
    """One part in true shape; x, y is its lower-left corner on the page."""
    lo, hi = K.bounds(s.by[key].solid)
    h, sh, u, sv, _, _ = S.LOOK[look]
    w, tall = hi[h] - lo[h], hi[u] - lo[u]
    v = s.view(x - 1, y - 1, w * k + 2, tall * k + 2, k, (lo[h] if sh > 0 else hi[h]) - sh / k, (lo[u] if sv > 0 else hi[u]) - sv / k, None, look=look)
    v.see([key], skip=(key + "-",), fasteners=False)
    if sizes:
        a, b = (lo[h], hi[h]) if sh > 0 else (hi[h], lo[h])
        v.dh(a, b, y - under, mm(w), ref=lo[u] if sv > 0 else hi[u], above=False)
        v.dv(x - side, lo[u], hi[u], mm(tall), ref=a)
    if name:
        s.title(x + w * k / 2, y + tall * k + 4 + over, name, fs=7.6)
    return v


def chain(v, stops, line, ref, up=False, right=False, above=True, fs=5.4):
    for a, b in zip(stops, stops[1:]):
        if up:
            v.dv(line, a, b, mm(abs(b - a)), ref=ref, right=right, fs=fs)
        else:
            v.dh(a, b, line, mm(abs(b - a)), ref=ref, above=above, fs=fs)


COLS, HEADS = [0, 9, 47, 64, 82], ["HOLE", "DRILL", "FROM LEFT", "FROM BELOW", "FOR"]


def sheet13():
    parts, J = A.board()
    s = Sheet(13, "MAIN PANEL — BACKBOARD AND SIDE LIPS, HOLES AND CUT-OUTS", "1:6", parts, J)
    s.MONO = True
    k, y, half = 1 / 6, 104, t.BA_STRAP_SLOT_H / 2
    straps = [z + d for z in t.BA_STRAP_Z for d in (-half, half)]
    x = 62
    v = face(s, x, y, k, "back", "near", "BACKBOARD — FRONT", over=20, under=16, side=22)
    (n0, n1, _, nh), = D.em.ep_backing_notches()
    chain(v, [D.X1, n1, n0, D.X0], y - 8, D.Z0, above=False)
    v.dv(x + 80, D.Z0, nh, mm(nh - D.Z0), ref=n0, right=True, fs=5.4)
    (a0, a1), (b0, b1) = t.BA_STRAP_SLOTS
    chain(v, [D.X1, b1, a1, D.X0], y + 1424 * k + 13, straps[-1])
    for p, q in ((b1, b0), (a1, a0)):
        v.dh(p, q, y + 1424 * k + 6, mm(p - q), ref=straps[-1], fs=5.4)
    chain(v, [D.Z0, *straps], x - 9, D.X1, up=True)
    for lo, hi in (straps[:2], straps[2:]):
        for q in (lo, hi):
            v.line([a1, b0], [q, q], color="#555555", lw=0.6, ls=(0, (4, 2.5)), zorder=8)
    s.table(166, 380, COLS, HEADS, [["Backboard"], *holes(s, v, "back", "A", place={"A33": (-3.4, 0), "A35": (-3.4, 0), "A42": (-3.4, 0), "A43": (0.5, 2.2)})], pitch=4.55, fs=5.4, w=112)

    x = 314
    wide = K.bounds(s.by["lip-l"].solid)[1][1]
    v = face(s, x, y, k, "lip-l", "left", "SHELF-SIDE LIP\nINSIDE FACE", over=12, under=16, side=20)
    chain(v, [D.T18, D.FACE, wide], y - 8, D.Z0, above=False)
    chain(v, [D.T18, t.EP_TONGUE_YD, D.FACE], y + 1540 * k + 7, t.EP_LIP_TOP_L)
    chain(v, [D.Z0, *straps, D.XM_Z0, D.XM_Z0 + D.XM_H, t.FAN_XM_Z0, t.EP_LIP_TOP_L], x - 8, D.T18, up=True)
    v.dv(x + 37.5 + 6, D.Z1, t.EP_LIP_TOP_L, mm(t.EP_LIP_TOP_L - D.Z1), ref=D.FACE, right=True, fs=5.4)
    v.dh(D.FACE - D.T18, D.FACE, y + (D.XM_Z0 - D.Z0) * k - 5, fmt_mm(D.T18), ref=D.XM_Z0, above=False, fs=5.4)
    rows = holes(s, v, "lip-l", "B", place={f"B{i}": (-3, 0) for i in range(1, 7)})
    e = face(s, x + 54, y, k, "lip-l", "far", "BACK\nEDGE", sizes=False)
    rows += holes(s, e, "lip-l", "B", len(rows) + 1)

    x = 402
    v = face(s, x, y, k, "lip-r", "right", "FAR LIP\nINSIDE FACE", under=16, side=16)
    n = [t.BV05_Z - D.em.EP_LIP_VALVE_NOTCH_HALF, t.BV05_Z + D.em.EP_LIP_VALVE_NOTCH_HALF, D.FAS_Z0 - t.EP_FASCIA_CLR, D.FAS_Z0 + D.FAS_H + t.EP_FASCIA_CLR]
    front = D.T18 + D.em.EP_LIP_D
    chain(v, [D.Z0, *n, D.XM_Z0, D.XM_Z0 + D.XM_H, t.FAN_XM_Z0, t.EP_LIP_TOP_R], x - 7, front, up=True)
    v.dh(front, front - D.em.EP_LIP_VALVE_NOTCH_D, y + (n[0] - D.Z0) * k - 5, mm(D.em.EP_LIP_VALVE_NOTCH_D), ref=n[0], above=False, fs=5.4, shift=8)
    v.dh(front, D.FACE - D.T18, y + (n[3] - D.Z0) * k + 5, mm(front - D.FACE + D.T18), ref=n[3], fs=5.4, shift=8)
    r2 = holes(s, v, "lip-r", "C")
    e = face(s, x + 30, y, k, "lip-r", "far", "BACK\nEDGE", sizes=False)
    r2 += holes(s, e, "lip-r", "C", len(r2) + 1, place={"C9": (3.9, 0)})
    s.table(444, 380, COLS, HEADS, [["Shelf-side lip"], *rows, ["Far lip"], *r2], pitch=4.55, fs=5.4, w=108)
    s.notes(["NOTES",
             "1. 18mm exterior plywood, one of each. Hole positions are to the hole's center, from the left end and the lower edge of the part as drawn here.",
             "2. Small holes are drawn larger than they are, so they show. Drill to the table.",
             "3. Behind = from the side you don't see. The backboard's screws and tee-nuts all go in from behind, before the board is hung."],
            ["CUT-OUTS",
             f"4. Backboard: a groove {fmt_mm(t.BA_STRAP_GROOVE)} deep and {fmt_mm(t.BA_STRAP_SLOT_H)} high across its back joins each pair of strap slots (dashed). Shelf-side lip: the same groove runs across its inside face at both heights.",
             f"5. Rebates for the two cross-members: {fmt_mm(D.T18)} wide, {fmt_mm(D.REBATE)} deep, in the inside face of both lips.",
             "6. Drill the pilots no larger than the table says, or the thread has little plywood to bite on."])
    return s


def small(s, x, y, k, key, look, name, sub="", up=True, sizes=True):
    """A small part with its size, and each hole's center from hole to hole and edge to edge; up=False: a note gives the holes' one line."""
    v = face(s, x, y, k, key, look, None, under=13, side=14, sizes=sizes)
    lo, hi = K.bounds(s.by[key].solid)
    h, u, n = v.look[0], v.look[2], v.look[4]
    at = {(round(c[h], 1), round(c[u], 1)): r for c, r in sorted(K.holes(s.by[key].solid, n), key=lambda q: -q[1])}
    for (a, b), r in at.items():
        v.circle(a, b, r, fc="white", ec=C_OUT, lw=0.8, zorder=9)
        s.given.setdefault((key, h), set()).add(a)
        s.given.setdefault((key, u), set()).add(b)
    chain(v, sorted({lo[h], hi[h], *(q[0] for q in at)}, reverse=v.sx < 0), y - 6, lo[u] if v.sz > 0 else hi[u], above=False)
    ups, last = sorted({lo[u], hi[u], *(q[1] for q in at)}) if up else [], False
    for a, b in zip(ups, ups[1:]):                          # two short steps in a row: the second one's number goes to the other side
        far = last and (b - a) * k < 9
        last = (b - a) * k < 9 and not far
        v.dv(x + (hi[h] - lo[h]) * k + 6 if far else x - 6, a, b, mm(b - a), ref=(hi[h] if v.sx > 0 else lo[h]) if far else lo[h] if v.sx > 0 else hi[h], right=far, fs=5.4)
    w, tall = (hi[h] - lo[h]) * k, (hi[u] - lo[u]) * k
    s.title(x + w / 2, y + tall + 4 + 2.6 * (sub.count("\n") + 1) * bool(sub), name, fs=7)
    s.text(x + w / 2, y + tall + 2, sub, fs=5.8, ha="center", va="bottom")
    return v


def sheet14():
    parts, J = A.board()
    s = Sheet(14, "MAIN PANEL — FASCIA, CROSS-MEMBERS AND SMALL PARTS, HOLES", "AS MARKED", parts, J)
    s.MONO = True
    k, x, table = 1 / 3, 62, []
    for key, y, tag, name in (("fascia", 286, "D", "FASCIA — FRONT (1:3)"), ("cross", 194, "E", "SOLAR CHARGER CROSS-MEMBER — FRONT (1:3)"), ("fan-cross", 104, "F", "FAN CONVERTER CROSS-MEMBER — FRONT (1:3)")):
        v = face(s, x, y, k, key, "near", name)
        rows = holes(s, v, key, tag, place={"D21": (5.2, 0), "D30": (5.2, 0)})
        if key == "fascia":
            e = face(s, x + 147, y, k, key, "right", "EDGE", sizes=False)
            rows += holes(s, e, key, tag, len(rows) + 1)
        table += [[name.split(" — ")[0].capitalize()], *rows]
    s.table(236, 384, COLS, HEADS, table, pitch=4.5, fs=5.4, w=112)
    toe = mm(t.STEEL_ANGLE_LEG - t.EP_CLIP_SCREW_IN)
    small(s, 398, 292, k, "shelf", "bottom", "BATTERY SHELF — UNDERSIDE (1:3)", f"5× {fmt_dia(t.SMS14_PILOT_D)} × 14mm pilot, #14 · slot: Sheet 10")
    small(s, 490, 304, 0.8, "estop", "near", "E-STOP PLATE (1:1.25)", f"4× {fmt_dia(D.ESTOP_SCREW_HOLE)}, 1× {fmt_dia(t.ESTOP_HOLE_D)}")
    small(s, 398, 214, 0.7, "fan-plate", "near", "FAN SWITCH PLATE (1:1.4)", f"4× {fmt_dia(D.ESTOP_SCREW_HOLE)}, 2× {fmt_dia(D.TOGGLE_HOLE)}")
    small(s, 480, 214, k, "mppt-plate", "near", "SOLAR CHARGER SHEET (1:3)", f"4× {fmt_dia(t.SMS14_CLR_D)}")
    small(s, 398, 122, 0.7, "clip-1", "near", "", "")
    small(s, 430, 122, 0.7, "clip-1", "left", "", "", sizes=False)
    s.title(422, 165, "CLIP, 7 OFF (1:1.4)", fs=7)
    s.text(422, 162, "both legs", fs=5.8, ha="center", va="bottom")
    small(s, 476, 172, 0.35, "shelf-side", "left", "SHELF ANGLE, SIDE (1:2.9)", "leg on the lip, then leg under the shelf", up=False)
    small(s, 476, 146, 0.35, "shelf-side", "down", "", "", up=False, sizes=False)
    small(s, 476, 108, 0.35, "shelf-back", "near", "", "", up=False)
    small(s, 518, 108, 0.35, "shelf-back", "top", "", "", up=False, sizes=False)
    s.title(514, 123, "SHELF ANGLE, BACK (1:2.9)", fs=7)
    s.text(514, 120, "leg on the backboard, then leg under the shelf", fs=5.8, ha="center", va="bottom")
    s.notes(["NOTES",
             "1. Hole positions are to the hole's center, from the left end and the lower edge of the part as drawn here. Small holes are drawn larger than they are: drill to the table.",
             "2. The fascia's two windows are placed on Sheet 10. The contactor block and the fuse box are on Sheet 10 too.",
             "3. Drill the pilots no larger than the table says, or the thread has little plywood to bite on. Only 3mm of plywood is left between a battery switch's screw and its hole."],
            ["ANGLES AND PLATES",
             f"4. Clips and shelf angles: 1 × 1 × 3/16in steel angle, every hole {fmt_dia(t.SMS14_CLR_D)} and {toe} from the leg's free edge.",
             f"5. E-stop and fan switch plates: {fmt_mm(t.ESTOP_PLATE_T)} steel. Solar charger sheet: 1/8in 5052 aluminum.",
             "6. The fan converters' holes are scaled from a photo: mark them from the unit (Sheet 11)."])
    return s


SHEETS = {"electrical-sheet13.png": sheet13, "electrical-sheet14.png": sheet14}
