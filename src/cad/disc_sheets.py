# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_sheets.py — the pinhole disc holder's sheets, from disc_def.py."""
import math

import disc_def as D
import sheet as S
import tbs_constants as t
from tbs_constants import C_CL, C_DIM
from tbs_drawing import fmt_dia, fmt_mm, fmt_num, fmt_stock

GENERATOR = "generate_pinhole_disc_holder.py"
TOL = ["GENERAL TOLERANCES (unless noted)", "Linear ≤6mm ±0.1 · ≤30mm ±0.2 · >30mm ±0.3    Angular ±0.5°"]
OD, KNOBS = t.PDH_PLATE_OD, f"{t.PDH_TS_N}× M{t.PDH_TS_D}"
WARM = "#8A5A00"


class Sheet(S.Sheet):
    SHEETS, DOC = 5, "TBS-PDH"

    def __init__(self, n, title, *a, **k):
        self.TITLE, self.DOC = f"PINHOLE DISC HOLDER — {title}", f"TBS-PDH-0{n}"
        super().__init__(n, *a, **k)


class Fab(Sheet):
    MONO = True


def front(s, x, y, half, k, title, look="near", w=None):
    """A square view centered on the optical axis, its lower-left corner at (x, y)."""
    a = half / k
    return s.view(x, y, 2 * half, 2 * half, k, a if look == "near" else -a, -a, title, look=look)


def rows(v, py, items, pitch=9, fs=6.4):
    """Concentric diameters, stacked downward from py. A third entry is where the extension lines start: (across, up) of the feature."""
    for i, (d, label, *ref) in enumerate(items):
        v.dh(-d / 2, d / 2, py - i * pitch, label, fs=fs, above=False, ref=ref[0] if ref else 0)


def off(bc):
    """How far each hole of a four-hole circle at 45° stands from the centerlines."""
    return bc / 2 * math.sqrt(0.5)


def pattern(v, bc, r):
    """The bolt circle as a thin center line, with a center mark on each of its four holes."""
    v.circle(0, 0, bc / 2, ls="-.", ec=C_CL, lw=0.5, zorder=9)
    for x in (-off(bc), off(bc)):
        for z in (-off(bc), off(bc)):
            v.cross(x, z, r)


def square(v, bcs, below, right, above=None, left=None, pitch=9):
    """Hole centers from hole to hole, below and on the right, the smallest circle innermost; with `above` and `left`, from the centerlines too:
    the first circle on one half of that line, the second on the other."""
    m = v.sx
    for i, bc in enumerate(sorted(bcs)):
        q = off(bc)
        v.dh(-q, q, below - i * pitch, fmt_mm(2 * q), above=False, ref=-q)
        v.dv(right + i * pitch, -q, q, fmt_mm(2 * q), ref=m * q, right=True)
        h = -1 if i == 0 else 1
        if above:
            v.dh(*sorted((0, m * h * q)), above, fmt_mm(q), ref=q)
        if left:
            v.dv(left, *sorted((0, -h * q)), fmt_mm(q), ref=-m * q)


def angle(v, r, reach):
    """The 45° ray through the holes, and its angle from the horizontal centerline."""
    m, c = v.sx, math.sqrt(0.5)
    v.cl(0, 0, m * reach * c, reach * c)
    a = [math.radians(q) for q in range(0, 46, 3)]
    v.line([m * r * math.cos(q) for q in a], [r * math.sin(q) for q in a], color=C_DIM, lw=0.7, zorder=9)
    v.text(m * (r + 5.5) * math.cos(math.radians(22)), (r + 5.5) * math.sin(math.radians(22)), "45°", fs=6.4, color=C_DIM)


def axes(v, r):
    v.cl(-r, 0, r, 0)
    v.cl(0, -r, 0, r)


def sheet1():
    s = Sheet(1, "GENERAL ARRANGEMENT", "Two-plate front plate · washer · carrier · retaining ring · star knobs (section on Sheet 3)", "FRONT + SIDE VIEW 1.5:1", *D.build(on_wall=False))
    k, half = 1.5, 140
    v = front(s, 60, 120, half, k, "FRONT VIEW — CAMERA SIDE (1.5:1)")
    v.see()
    axes(v, 98)
    q, w = off(t.PDH_TS_PCD), off(t.PDH_MOUNT_BC)
    for bc in (t.PDH_TS_PCD, t.PDH_MOUNT_BC):
        pattern(v, bc, 3)
    rows(v, 113, [(2 * q, f"{fmt_mm(2 * q)} KNOB TO KNOB", -q), (2 * w, f"{fmt_mm(2 * w)} MOUNT BOLT TO MOUNT BOLT", -w), (t.PDH_RING_OD, f"{fmt_dia(t.PDH_RING_OD)} RETAINING RING")])
    for x, p, label in ((346, q, "KNOB TO KNOB"), (355, w, "MOUNT BOLT TO MOUNT BOLT")):
        v.dv(x, -p, p, f"{fmt_mm(2 * p)} {label}", ref=-p, right=True)
    v.dv(364, -OD / 2, OD / 2, f"Ø{fmt_stock(OD)}", ref=0, right=True)
    v.lead(-q - 3, q + 11, 272, 396, f"{KNOBS} STAR KNOB {fmt_dia(t.PDH_TS_KNOB_D)}\non a {fmt_dia(t.PDH_TS_PCD)} bolt circle, at 45°")
    v.lead(t.PDH_PINHOLE_D / 2, 0.4, 62, 330, f"Ø{t.PDH_PINHOLE_D} PINHOLE\n(in the disc)", ha="right")
    v.lead(t.PDH_MOUNT_BC / 2 * 0.7071 + 4, -t.PDH_MOUNT_BC / 2 * 0.7071 - 4, 62, 150, f"{t.PDH_MOUNT_N}× M6×{t.PDH_MOUNT_BOLT_L} PAN HEAD\n+ WASHER, on a {fmt_dia(t.PDH_MOUNT_BC)}\nbolt circle, at 45°", ha="right")
    w = s.view(420, 120, 90, 2 * half, k, -10, -half / k, "SIDE VIEW (1.5:1)", look="left")
    w.see()
    w.cl(-9, 0, 48, 0)
    top = OD / 2
    w.dh(0, D.PT, 113, f"PLATES {fmt_mm(D.PT)}", ref=-top, above=False)
    w.dh(-D.GT, D.CAR1 + t.PDH_RING_T + t.PDH_TS_KNOB_H, 100, f"OVERALL {fmt_mm(D.GT + D.CAR1 + t.PDH_RING_T + t.PDH_TS_KNOB_H)}", ref=(-top, -60), above=False)
    s.notes(["NOTES", "Section through the mount is on Sheet 3 · part drawings are on Sheets 2 and 5.",
             "To change the disc: back the star knobs off, lift the ring and carrier out from the camera side. The mount screws, gasket and plates stay on the wall."])
    return s


def sheet2():
    s = Fab(2, "FABRICATION (WATERJET)", "Seat plate · aperture plate · retaining ring · interchangeable carrier", "A/B/C 1:1.5 · D 1.5:1", *D.build(on_wall=False))
    k, y, h = 1 / 1.5, 276, 60
    knob, mount = t.PDH_TS_PCD, t.PDH_MOUNT_BC
    a = front(s, 48, y, h, k, None)
    b = front(s, 232, y, h, k, None)
    c = front(s, 414, y, h, k, None)
    for x, q in ((108, "PANEL A — ICP-01A SEAT PLATE (camera side)"), (292, "PANEL B — ICP-01B APERTURE PLATE (scene side, on the gasket)"), (474, "PANEL C — ICP-03 RETAINING RING")):
        s.title(x, y + 2 * h + 22, q)
    for v, x, key, bcs, r in ((a, 48, "plate-a", (knob, mount), OD / 2), (b, 232, "plate-b", (knob, mount), OD / 2), (c, 414, "ring", (knob,), t.PDH_RING_OD / 2)):
        v.see([key], fasteners=False)
        axes(v, r + 6)
        for bc in bcs:
            pattern(v, bc, 6)
        e = r * k + 8
        square(v, bcs, y + h - e, x + h + e, y + h + e, x + h - e)
        angle(v, 66, t.PDH_MOUNT_BC / 2 + 8 if key != "ring" else 72)
        v.dh(-r, r, y + h - e - 9 * len(bcs), f"Ø{fmt_stock(OD)} OD" if key != "ring" else f"{fmt_dia(t.PDH_RING_OD)} OD", above=False, ref=0)
    for x in (-off(knob), off(knob)):
        for z in (-off(knob), off(knob)):
            a.thread_end(x, z, t.PDH_TS_D)
    m, n = off(mount), off(knob)
    a.lead(-m - 2.6, m + 2.6, 178, y + 2 * h + 13, f"{t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU (MOUNT)\non {fmt_dia(mount)} B.C. at 45°")
    a.lead(n + 2.5, n + 2, 50, y + 2 * h - 20, f"{KNOBS} TAP THRU (STAR KNOBS)\non {fmt_dia(knob)} B.C. at 45°", ha="right")
    b.lead(-m - 2.6, m + 2.6, 362, y + 2 * h + 13, f"{t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU (MOUNT)\non {fmt_dia(mount)} B.C. at 45°")
    b.lead(n + 2.5, n + 2, 234, y + 2 * h - 20, f"{t.PDH_TS_N}× {fmt_dia(t.PDH_TS_B_CLR)} THRU (KNOB STUD TAILS)\non {fmt_dia(knob)} B.C. at 45°", ha="right")
    c.lead(-n - 2.5, n + 2.5, 510, y + h + 46, f"{fmt_num(t.PDH_TS_N)}× {fmt_dia(t.PDH_TS_D + 1)} THRU\non {fmt_dia(knob)} B.C. at 45°")
    for v, q in ((a, f"{fmt_dia(t.PDH_DISC_SEAT_D)} THRU\ncarrier seat"), (b, f"{fmt_dia(t.PDH_APERTURE)} THRU\nlight bore"), (c, f"{fmt_dia(t.PDH_RING_ID)} THRU\nclamps the rim")):
        v.text(v.sx * 16, -12, q, fs=6.2, color=C_DIM)
    for x, line in ((108, f"6061-T6 {fmt_stock(t.PDH_PLATE_A_T)} plate · waterjet · tap {KNOBS}"), (292, f"6061-T6 {fmt_stock(t.PDH_PLATE_B_T)} plate · waterjet · its face is the seat floor"),
                    (474, f"6061-T6 {fmt_stock(t.PDH_RING_T)} plate · waterjet")):
        s.text(x, y - 36, line, ha="center")
    y, h, k = 98, 65, 1.5
    s.title(258, y + 2 * h + 3, f"PANEL D — ICP-02 CARRIER (1.5:1) · 6061-T6 {fmt_dia(t.PDH_DISC_OD)} × {fmt_mm(t.PDH_DISC_T)}")
    d = front(s, 118, y, h, k, None)
    d.see(["carrier", "shim"], fasteners=False)
    axes(d, 44)
    d.circle(0, 0, t.PDH_CARRIER_CSK_D / 2, ls="--", color="#555555", lw=0.7)
    d.dv(256, -t.PDH_DISC_OD / 2, t.PDH_DISC_OD / 2, fmt_dia(t.PDH_DISC_OD), ref=0, right=True)
    d.lead(0, 0, 112, 112, f"Ø{t.PDH_PINHOLE_D} PINHOLE, on both centerlines\n(SS-302 shim, camera face)", ha="right")
    e = s.view(300, y, 50, 2 * h, k, D.CAR0 - 10, -h / k, None, look="left")
    e.cut(0, ["carrier", "shim"], fasteners=False)
    e.cl(D.CAR0 - 6, 0, D.CAR1 + 6, 0)
    e.dh(D.CAR0, D.CAR1, y - 1, fmt_mm(t.PDH_DISC_T), ref=-t.PDH_DISC_OD / 2, above=False)
    e.lead(D.CAR0 + 0.6, t.PDH_CARRIER_CSK_D / 2 - 0.6, 362, y + h + 34, f"{fmt_dia(t.PDH_CARRIER_BORE)} BORE · {t.PDH_CARRIER_CSK}° CSK TO {fmt_dia(t.PDH_CARRIER_CSK_D)}\n(scene face; shim bonds\non the camera face)")
    s.text(362, y + 2 * h - 4, "SECTION — scene left, camera right")
    s.text(362, y + 40, f"Interchangeable: Ø{t.PDH_PINHOLE_D} (std) · Ø{t.PH_D_ALTS[0]} (sharper) · Ø{t.PH_D_ALTS[1]} (brighter)\nor a Copal/Compur lens board (Sheet 5)")
    s.notes([*TOL, f"Waterjet profiles: OD + bores ±0.15 · {fmt_dia(t.PDH_DISC_SEAT_D)} seat +0.2/0 (the {fmt_dia(t.PDH_DISC_OD)} carrier has a 1mm radial gap) · {fmt_dia(t.PDH_APERTURE)} bore +0.2/0 · {fmt_dia(t.PDH_RING_ID)} ring bore ±0.15",
             "All center holes stand on both centerlines, and every hole pattern is square and centered on them.",
             f"PCDs: {fmt_dia(t.PDH_MOUNT_BC)} mount ±0.15 positional (A + B drilled as a pair) · {fmt_dia(t.PDH_TS_PCD)} star-knob tap ±0.2 positional · taps ⊥ to face 0.1",
             "Plates: mill-flat 6061-T6 stock, no facing · deburr all waterjet edges, break 0.3×45° · no other machining",
             f"Datum A = plate B camera face (the seat floor) · B = {fmt_dia(t.PDH_DISC_SEAT_D)} seat axis · finish: black anodize after deburr"])
    return s


def light(v, x0, x1, *labels):
    v.ax.annotate("", xy=(x1, 0), xytext=(x0, 0), arrowprops=dict(arrowstyle="-|>", color="#C08000", lw=1.6), zorder=20, annotation_clip=False)
    for x, z, q, ha in labels:
        v.text(x, z, q, color=WARM, ha=ha, bold=True)


def sheet3():
    s = Sheet(3, "CONTAINER-WALL SECTION", "Wall-frame adapter · gasket · two-plate front plate · carrier stack · light path (adapter fab on Sheet 5)", "SECTION 1:1 · DETAIL 3:1 · PLAN 1:2", *D.build(90))
    x, y, h = 70, 110, 270
    v = s.view(x, y, 100, h, 1, -45, -h / 2, "SECTION THROUGH THE PINHOLE WALL (1:1)\nfasteners turned into the cut · scene left → interior right", look="left")
    v.cut(0)
    v.cl(-44, 0, 54, 0)
    light(v, -78, -42, (-78, 9, "LIGHT\n(scene)", "left"))
    a = t.PDH_ADAPT_OD / 2
    for q in (-1, 1):                                         # the weld all round the adapter's rim, at the size today's sheet shows
        v.poly([(D.AD0, q * a), (D.AD0, q * (a + 4)), (D.AD0 + 4, q * a)], fc=S.WELD, zorder=9)
    lead = lambda x, z, px, py, q, **k: v.lead(x, z, px, py, q, **k)
    lead(D.AD0 - 0.8, 112, 62, 352, f"CORRUGATED WALL\n{fmt_dia(t.PDH_WALL_APT)} CUT, {fmt_mm((t.PDH_WALL_APT - t.PDH_MOUNT_BC - 6) / 2)} CLEAR\nOF THE M6 HOLES", ha="right")
    lead(-D.GT / 2, -t.PDH_PLATE_OD / 2 + 6, 62, 150, f"3/32in NEOPRENE GASKET\n(full face, {fmt_dia(t.PDH_GASKET_ID)} bore)", ha="right")
    right = 182
    lead(D.AD0 + 4, 104, right, 366, f"WALL-FRAME ADAPTER (welded)\n{fmt_dia(t.PDH_ADAPT_APT)} apt · {t.PDH_MOUNT_N}× M6 TAP @ {fmt_dia(t.PDH_MOUNT_BC)}")
    lead(12, 86, right, 340, f"PLATE B 3/8in ({fmt_dia(t.PDH_APERTURE)} bore)\n+ PLATE A 1/4in ({fmt_dia(t.PDH_DISC_SEAT_D)} seat)")
    lead(D.CAR1 + 3, 37, right, 268, "RETAINING RING + CARRIER\n(pinhole / lens · swapped from inside)")
    lead(D.CAR1 + 26, -52, right, 196, f"{KNOBS} STAR KNOB (2907T56)\n(ring → plate A tap @ {fmt_dia(t.PDH_TS_PCD)})")
    lead(21, -75, right, 158, f"{t.PDH_MOUNT_N}× M6×{t.PDH_MOUNT_BOLT_L} PAN HEAD + WASHER\n(plates + gasket → adapter, {fmt_mm(t.PDH_MOUNT_ENGAGE)} of thread)")
    k = 3
    w = s.view(330, 170, 170, 222, k, -14, 32, "DETAIL — SEAT, KNOB AND MOUNT SCREW (3:1)", look="left")
    w.cut(0)
    Z = 168
    w.dh(-D.GT, 0, Z, fmt_mm(D.GT), above=False, ref=OD / 2 - 40)
    w.dh(0, D.PB, Z - 8, fmt_stock(D.PB), above=False, ref=40)
    w.dh(D.PB, D.PT, 352, fmt_stock(t.PDH_PLATE_A_T), above=True, ref=OD / 2)
    w.dh(D.CAR1, D.CAR1 + t.PDH_RING_T, Z - 8, fmt_stock(t.PDH_RING_T), above=False, ref=36)
    w.lead(D.PB + 0.8, 38.5, 403, 149, f"LIGHT-SEAL WASHER 1/16in\n{fmt_dia(t.PDH_WASHER_OD)} × {fmt_dia(t.PDH_WASHER_ID)}", ha="center")
    w.lead(4, 53.6, 326, 240, f"{fmt_dia(t.PDH_TS_B_CLR)} clearance\nfor the stud tail", ha="right")
    w.lead(D.CAR1, 39.2, 456, 166, f"carrier stands {fmt_mm(t.PDH_DISC_PROUD)} proud of plate A:\nthe ring loads the seal, not the plate")
    p = s.view(330, 88, 139, 44, 0.5, -139, -42, "PLAN SECTION AT THE PINHOLE (1:2) — the wall's corrugation", look="top")
    p.cut(0)
    p.cl(0, -46, 0, 50)
    p.dh(-t.PDH_WALL_APT / 2, t.PDH_WALL_APT / 2, 84, f"{fmt_dia(t.PDH_WALL_APT)} WALL CUT", above=False, ref=D.AD0 - 26)
    s.notes(["NOTES", f"The {fmt_dia(t.PDH_DISC_OD)} carrier sits in plate A's {fmt_dia(t.PDH_DISC_SEAT_D)} seat on the washer; the ring clamps its rim. The mount screws are never disturbed when the disc is changed.",
             f"Light path: {fmt_dia(t.PDH_WALL_APT)} wall cut → {fmt_dia(t.PDH_ADAPT_APT)} adapter → {fmt_dia(t.PDH_GASKET_ID)} gasket → {fmt_dia(t.PDH_APERTURE)} plate B → pinhole. All axial sizes are to scale."])
    return s


def sheet4():
    holder, J = D.build(90)
    s = Sheet(4, "COPAL/COMPUR LENS MOUNT", f"How the shutter fixes to the {fmt_dia(t.PDH_DISC_OD)} lens board (board fab on Sheet 5)", "LENS SECTION 2:1 · IN THE HOLDER 1:1",
              [*D.lens(), *(p for p in holder if p.key not in ("carrier", "shim"))], J)
    k, h = 2, 190
    y = 170
    mine = ["board", "barrel", "lens-ring", "front-glass", "rear-glass"]
    v = s.view(90, y, 150, h, k, D.CAR0 - 40, -h / 2 / k, "LENS CROSS-SECTION (2:1) — Copal 1 shown", look="left")
    v.cut(0, mine, fasteners=False)
    r, fl = t.PDH_LENS_COPAL1 / 2, t.PDH_LENS_COPAL1 / 2 + 13
    light(v, D.CAR0 - 46, D.CAR1 + 24, (D.CAR0 - 50, 6, "SUBJECT", "left"), (D.CAR1 + 24, 6, "FILM", "right"))
    v.lead(D.CAR0 - 1.5, fl - 3, 100, y + h - 12, "BARREL FLANGE —\nseats on the SUBJECT face", ha="right")
    v.lead(D.CAR1 + 1, fl - 3, 232, y + h - 12, "RETAINING RING — threads on\nfrom the BACK, clamps the board")
    v.lead(D.CAR0 + 4.6, -r, 232, y + 44, f"{fmt_dia(t.PDH_LENS_COPAL1)} board hole\n(barrel through)")
    v.lead(D.CAR0 + 2.5, -38, 232, y + 14, f"board ({fmt_dia(t.PDH_DISC_OD)}) then seats + clamps in the\nholder's {fmt_dia(t.PDH_DISC_SEAT_D)} counterbore (Sheets 1/2)")
    v.text(D.CAR0 - 22, -r - 6, "FRONT\nELEMENT", color="#2060A0", fs=6)
    v.text(D.CAR1 + 11, -r - 6, "REAR\nELEMENT", color="#2060A0", fs=6)
    v.text(D.CAR0 - 11, -r - 4, "LENS BARREL", fs=6)
    w = s.view(400, y - 40, 90, 260, 1, -45, -130, "IN THE HOLDER (1:1)", look="left")
    w.cut(0)
    w.lead(D.CAR0 + 2, 36, 494, 330, "board on the\nlight-seal washer", fs=6)
    w.lead(D.CAR1 + 4, -40, 494, 175, "holder ring\nclamps the rim", fs=6)
    s.notes(["NOTES", "Straight barrel · flange + retaining ring clamp the board. FRONT / REAR ELEMENT = the glass lens elements at the ends of the barrel.",
             f"The shutter's flange and ring ({fmt_dia(2 * fl)} drawn) pass plate B's {fmt_dia(t.PDH_APERTURE)} bore and the {fmt_dia(t.PDH_RING_ID)} ring. Shutter outline is representative; the board hole is the controlled size."])
    return s


def sheet5():
    parts, J = D.build()
    s = Fab(5, "FABRICATION: ADAPTER, LENS BOARD & GASKETS", f"Wall-frame adapter ({fmt_dia(t.PDH_ADAPT_OD)} × 1/4in A36) · {fmt_dia(t.PDH_DISC_OD)} lens board (Copal 0/1/3 hole options) · neoprene gasket + washer",
            "A 1:2 · B 1:1 · C 1:1.5", [*parts, *D.lens()], J)
    y, mount, m = 200, t.PDH_MOUNT_BC, off(t.PDH_MOUNT_BC)
    a = front(s, 40, y, 62, 0.5, None)
    b = front(s, 222, y + 17, 45, 1, None)
    c = front(s, 394, y, 62, 1 / 1.5, None)
    for x, q in ((102, "PANEL A — WALL-FRAME ADAPTER (1:2)"), (267, "PANEL B — LENS BOARD (1:1)\ndrill ONE hole to suit the shutter"), (456, "PANEL C — NEOPRENE GASKET + LIGHT-SEAL WASHER (1:1.5)")):
        s.title(x, y + 152, q)
    for v, x, keys, r in ((a, 40, ["adapter"], t.PDH_ADAPT_OD / 2), (c, 394, ["gasket", "washer"], OD / 2)):
        v.see(keys, fasteners=False)
        axes(v, r + 6)
        pattern(v, mount, 6)
        e = r * v.k + 8
        square(v, (mount,), y + 62 - e - (18 if v is c else 0), x + 62 + e, y + 62 + e, x + 62 - e)
        angle(v, 86 if v is a else 50, 98 if v is a else 83)
    for x in (-m, m):
        for z in (-m, m):
            a.thread_end(x, z, 6)
    a.lead(-m - 2, m + 2, 176, y + 134, f"{t.PDH_MOUNT_N}× M6 TAP THRU\non {fmt_dia(mount)} B.C. at 45°")
    a.text(a.sx * 28, -16, f"{fmt_dia(t.PDH_ADAPT_APT)} THRU\naperture", fs=6.2, color=C_DIM)
    a.dh(-t.PDH_ADAPT_OD / 2, t.PDH_ADAPT_OD / 2, y - 15, f"{fmt_dia(t.PDH_ADAPT_OD)} OD", above=False, ref=0)
    s.text(102, y - 48, f"A36 steel plate · {fmt_dia(t.PDH_ADAPT_OD)} × {fmt_stock(t.PDH_ADAPT_T)} · welded to the corrugation\nthe wall's {fmt_dia(t.PDH_WALL_APT)} cut stands {fmt_mm((t.PDH_WALL_APT - t.PDH_MOUNT_BC - 6) / 2)} outside the M6 holes", ha="center", color=C_DIM)
    b.see(["board"], fasteners=False)
    axes(b, 44)
    for d in (t.PDH_LENS_COPAL0, t.PDH_LENS_COPAL3):
        b.circle(0, 0, d / 2, ls="--", color="#555555", lw=0.6)
    b.dv(320, -t.PDH_DISC_OD / 2, t.PDH_DISC_OD / 2, f"{fmt_dia(t.PDH_DISC_OD)} CARRIER", ref=0, right=True)
    rows(b, y + 11, [(t.PDH_LENS_COPAL0, f"{fmt_dia(t.PDH_LENS_COPAL0)} COPAL 0"), (t.PDH_LENS_COPAL1, f"{fmt_dia(t.PDH_LENS_COPAL1)} COPAL 1 (shown)"), (t.PDH_LENS_COPAL3, f"{fmt_dia(t.PDH_LENS_COPAL3)} COPAL 3")])
    s.text(267, y - 48, f"6061-T6 {fmt_dia(t.PDH_DISC_OD)} × {fmt_mm(t.PDH_DISC_T)} — same carrier envelope\nas a pinhole board (fills the seat) · the hole is on both centerlines", ha="center", color=C_DIM)
    e = y + 62 - OD / 2 * c.k - 8
    rows(c, e, [(t.PDH_WASHER_ID, f"{fmt_dia(t.PDH_WASHER_ID)} WASHER ID"), (t.PDH_WASHER_OD, f"{fmt_dia(t.PDH_WASHER_OD)} WASHER OD (1/16in)")])
    rows(c, e - 27, [(t.PDH_GASKET_ID, f"{fmt_dia(t.PDH_GASKET_ID)} GASKET BORE"), (OD, f"Ø{fmt_stock(OD)} GASKET OD")])
    c.lead(-m - 2.6, m + 2.6, 530, y + 134, f"{t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU\non {fmt_dia(mount)} B.C. at 45°", ha="center")
    s.text(456, y - 48, "gasket: 3/32in neoprene sheet · washer: 1/16in neoprene sheet (shown nested)\ncut with a knife / punch to a printed template", ha="center", color=C_DIM)
    s.notes([*TOL, f"PCD: {fmt_dia(t.PDH_MOUNT_BC)} adapter M6 tap ±0.15 positional (matches the front plates) · tapped holes ⊥ to face 0.1",
             "Surfaces: mating faces Ra 1.6 · bores Ra 3.2 · others Ra 6.3 · break sharp edges 0.3×45°", "Finish: black hard-anodize (Al) after machining"])
    return s


SHEETS = {f"pinhole-disc-holder-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5), 1)}
