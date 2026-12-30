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
OD, SCREWS = t.PDH_PLATE_OD, f"{t.PDH_RS_N}× M{t.PDH_RS_D}"
WARM = "#8A5A00"


class Sheet(S.Sheet):
    SHEETS, DOC = 7, "TBS-PDH"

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
    at = r + 3.7 / v.k
    v.text(m * at * math.cos(math.radians(22)), at * math.sin(math.radians(22)), "45°", fs=6.4, color=C_DIM)


def axes(v, r):
    v.cl(-r, 0, r, 0)
    v.cl(0, -r, 0, r)


def sheet1():
    s = Sheet(1, "GENERAL ARRANGEMENT", "Two-plate front plate · washer · carrier · retaining ring · flanged socket head screws (section on Sheet 3)", "FRONT + SIDE VIEW 1.5:1", *D.build(on_wall=False))
    k, half = 1.5, 140
    v = front(s, 60, 120, half, k, "FRONT VIEW — CAMERA SIDE (1.5:1)")
    v.see()
    axes(v, 93)
    q, w = off(t.PDH_RS_PCD), off(t.PDH_MOUNT_BC)
    for bc in (t.PDH_RS_PCD, t.PDH_MOUNT_BC):
        pattern(v, bc, 3)
    rows(v, 113, [(2 * q, f"{fmt_mm(2 * q)} SCREW TO SCREW", -q), (2 * w, f"{fmt_mm(2 * w)} MOUNT BOLT TO MOUNT BOLT", -w), (t.PDH_RING_OD, f"{fmt_dia(t.PDH_RING_OD)} RETAINING RING")])
    for x, p, label in ((346, q, "SCREW TO SCREW"), (355, w, "MOUNT BOLT TO MOUNT BOLT")):
        v.dv(x, -p, p, f"{fmt_mm(2 * p)} {label}", ref=-p, right=True)
    v.dv(364, -OD / 2, OD / 2, f"Ø{fmt_stock(OD)}", ref=0, right=True)
    v.lead(-q - 2.5, q + 5.3, 272, 402, f"{SCREWS} FLANGED SOCKET HEAD SCREW,\nflange {fmt_dia(t.PDH_RS_FLANGE_D)}, {t.PDH_RS_KEY}mm hex key,\non a {fmt_dia(t.PDH_RS_PCD)} bolt circle, at 45°")
    for a in range(45, 360, 90):
        x, z, r = q * math.copysign(1, math.cos(math.radians(a))), q * math.copysign(1, math.sin(math.radians(a))), t.PDH_RS_KEY / math.sqrt(3)
        hexagon = [(x + r * math.cos(math.radians(60 * n)), z + r * math.sin(math.radians(60 * n))) for n in range(7)]
        v.poly(hexagon[:6], fc="none", ec="white", lw=0.8, zorder=20)
    v.lead(t.PDH_PINHOLE_D / 2, 0.4, 62, 330, f"Ø{t.PDH_PINHOLE_D} PINHOLE\n(in the disc)", ha="right")
    v.lead(t.PDH_MOUNT_BC / 2 * 0.7071 + 4, -t.PDH_MOUNT_BC / 2 * 0.7071 - 4, 62, 150, f"{t.PDH_MOUNT_N}× M6×{t.PDH_MOUNT_BOLT_L} PAN HEAD\n+ WASHER, on a {fmt_dia(t.PDH_MOUNT_BC)}\nbolt circle, at 45°", ha="right")
    w = s.view(420, 120, 90, 2 * half, k, -10, -half / k, "SIDE VIEW (1.5:1)", look="left")
    w.see()
    w.cl(-9, 0, 48, 0)
    top = OD / 2
    w.dh(0, D.PT, 113, f"PLATES {fmt_mm(D.PT)}", ref=-top, above=False)
    w.dh(-D.GT, D.CAR1 + t.PDH_RING_T + t.PDH_RS_HEAD_H, 100, f"OVERALL {fmt_mm(D.GT + D.CAR1 + t.PDH_RING_T + t.PDH_RS_HEAD_H)}", ref=(-top, -60), above=False)
    s.notes(["NOTES", "Section through the mount is on Sheet 3 · part drawings are on Sheets 2 and 5.",
             f"To change the disc: back the four ring screws off with a {t.PDH_RS_KEY}mm hex key, lift the ring and carrier out from the camera side. The mount screws, gasket and plates stay on the wall."])
    return s


def sheet2():
    s = Fab(2, "FABRICATION (WATERJET)", "Seat plate · aperture plate · retaining ring · interchangeable carrier", "A/B/C 1:1.5 · D 1.5:1", *D.build(on_wall=False))
    k, y, h = 1 / 1.5, 276, 60
    knob, mount = t.PDH_RS_PCD, t.PDH_MOUNT_BC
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
            a.thread_end(x, z, t.PDH_RS_D)
    m, n = off(mount), off(knob)
    a.lead(-m - 2.6, m + 2.6, 178, y + 2 * h + 13, f"{t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU (MOUNT)\non {fmt_dia(mount)} B.C. at 45°")
    a.lead(n + 2.5, n + 2, 50, y + 2 * h - 20, f"{SCREWS} TAP THRU (RING SCREWS)\non {fmt_dia(knob)} B.C. at 45°", ha="right")
    b.lead(-m - 2.6, m + 2.6, 362, y + 2 * h + 13, f"{t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU (MOUNT)\non {fmt_dia(mount)} B.C. at 45°")
    b.lead(n + 2.5, n + 2, 234, y + 2 * h - 20, f"{t.PDH_RS_N}× {fmt_dia(t.PDH_RS_B_CLR)} THRU (SCREW TAILS)\non {fmt_dia(knob)} B.C. at 45°", ha="right")
    c.lead(-n - 2.5, n + 2.5, 510, y + h + 46, f"{fmt_num(t.PDH_RS_N)}× {fmt_dia(t.PDH_RS_D + 1)} THRU\non {fmt_dia(knob)} B.C. at 45°")
    for v, q in ((a, f"{fmt_dia(t.PDH_DISC_SEAT_D)} THRU\ncarrier seat"), (b, f"{fmt_dia(t.PDH_APERTURE)} THRU\nlight bore"), (c, f"{fmt_dia(t.PDH_RING_ID)} THRU\nclamps the rim")):
        v.text(v.sx * 16, -12, q, fs=6.2, color=C_DIM)
    for x, line in ((108, f"6061-T6 {fmt_stock(t.PDH_PLATE_A_T)} plate · waterjet · tap {SCREWS}"), (292, f"6061-T6 {fmt_stock(t.PDH_PLATE_B_T)} plate · waterjet · its face is the seat floor"),
                    (474, f"6061-T6 {fmt_stock(t.PDH_RING_T)} plate · waterjet")):
        s.text(x, y - 36, line, ha="center")
    y, h, k = 98, 65, 1.5
    s.title(258, y + 2 * h + 3, f"PANEL D — ICP-02 CARRIER (1.5:1) · 6061-T6 {fmt_dia(t.PDH_DISC_OD)} × {fmt_mm(t.PDH_DISC_T)}")
    d = front(s, 118, y, h, k, None)
    d.see(["carrier", "shim"], fasteners=False)
    axes(d, 44)
    d.circle(0, 0, t.PDH_CARRIER_CSK_D / 2, ls="--", color="#555555", lw=0.7)
    d.dv(256, -t.PDH_DISC_OD / 2, t.PDH_DISC_OD / 2, fmt_dia(t.PDH_DISC_OD), ref=0, right=True)
    d.lead(0, 0, 112, 112, f"Ø{t.PDH_PINHOLE_D} PINHOLE, on both centerlines\n(in a {fmt_dia(t.PDH_SHIM_OD)} × {t.PDH_SHIM_T}mm aluminum\nshim, camera face)", ha="right")
    e = s.view(300, y, 50, 2 * h, k, D.CAR0 - 10, -h / k, None, look="left")
    e.cut(0, ["carrier", "shim"], fasteners=False)
    e.cl(D.CAR0 - 6, 0, D.CAR1 + 6, 0)
    e.dh(D.CAR0, D.CAR1, y - 1, fmt_mm(t.PDH_DISC_T), ref=-t.PDH_DISC_OD / 2, above=False)
    e.lead(D.CAR0 + 0.6, t.PDH_CARRIER_CSK_D / 2 - 0.6, 362, y + h + 34, f"{fmt_dia(t.PDH_CARRIER_BORE)} BORE · {t.PDH_CARRIER_CSK}° CSK TO {fmt_dia(t.PDH_CARRIER_CSK_D)}\n(scene face; shim bonds\non the camera face)")
    s.text(362, y + 2 * h - 4, "SECTION — scene left, camera right")
    s.text(362, y + 40, f"Interchangeable: Ø{t.PDH_PINHOLE_D} (std) · Ø{t.PH_D_ALTS[0]} (sharper) · Ø{t.PH_D_ALTS[1]} (brighter)\nor a Copal/Compur lens board (Sheet 5)")
    s.notes([*TOL, f"Waterjet profiles: OD + bores ±0.15 · {fmt_dia(t.PDH_DISC_SEAT_D)} seat +0.2/0 (the {fmt_dia(t.PDH_DISC_OD)} carrier has a 1mm radial gap) · {fmt_dia(t.PDH_APERTURE)} bore +0.2/0 · {fmt_dia(t.PDH_RING_ID)} ring bore ±0.15",
             "All center holes stand on both centerlines, and every hole pattern is square and centered on them.",
             f"PCDs: {fmt_dia(t.PDH_MOUNT_BC)} mount ±0.15 positional (A + B drilled as a pair) · {fmt_dia(t.PDH_RS_PCD)} ring-screw tap ±0.2 positional · taps ⊥ to face 0.1",
             "Plates: mill-flat 6061-T6 stock, no facing · deburr all waterjet edges, break 0.3×45° · no other machining",
             f"Datum A = plate B camera face (the seat floor) · B = {fmt_dia(t.PDH_DISC_SEAT_D)} seat axis · finish: black anodize after deburr"])
    return s


def light(v, x0, x1, *labels):
    v.ax.annotate("", xy=(x1, 0), xytext=(x0, 0), arrowprops=dict(arrowstyle="-|>", color="#C08000", lw=1.6), zorder=20, annotation_clip=False)
    for x, z, q, ha in labels:
        v.text(x, z, q, color=WARM, ha=ha, bold=True)


def sheet3():
    s = Sheet(3, "CONTAINER-WALL SECTION", "Shutter · wall-frame adapter · gasket · two-plate front plate · carrier stack · light path (shutter on Sheet 6, adapter fab on Sheet 5)",
              "SECTION 1:2 · DETAIL 3:1 · PLAN 1:3", *D.build(90))
    k = 1 / 2
    v = s.view(92, 98, 84, 258, k, -87, -235, "SECTION THROUGH THE PINHOLE WALL (1:2)\nfasteners turned into the cut · scene left → interior right", look="left")
    v.cut(0)
    v.cl(-80, 0, 74, 0)
    light(v, -149, -90, (-149, 14, "LIGHT\n(scene)", "left"))
    left, right = 84, 192
    v.lead(D.FRONT + 1, 187, left, 334, "DARK SLIDE\n(shown shut; lifts out)", ha="right")
    v.lead(D.SKIN + 0.7, 150.5, left, 304, "SHUTTER FRAME", ha="right")
    v.lead(D.END + 5, -t.PSH_PIPE_OD / 2 + 2, left, 146, "SHUTTER PIPE\n(10in Sch 10)", ha="right")
    v.lead(D.AD0 - 0.8, -155, left, 128, f"CORRUGATED WALL\n{fmt_dia(t.PDH_WALL_APT)} CUT", ha="right")
    v.lead(-D.GT / 2, t.PDH_PLATE_OD / 2 - 5, right, 300, f"3/32in NEOPRENE GASKET\n(full face, {fmt_dia(t.PDH_GASKET_ID)} bore)")
    v.lead(D.AD0 + 4, 155, right, 322, f"WALL-FRAME ADAPTER (welded)\n{fmt_dia(t.PDH_ADAPT_APT)} apt · {t.PDH_MOUNT_N}× M6 TAP @ {fmt_dia(t.PDH_MOUNT_BC)}")
    v.lead(12, 82, right, 278, f"PLATE B 3/8in ({fmt_dia(t.PDH_APERTURE)} bore)\n+ PLATE A 1/4in ({fmt_dia(t.PDH_DISC_SEAT_D)} seat)")
    v.lead(D.CAR1 + 5, 36.5, 178, 232, "RETAINING RING + CARRIER\n(pinhole / lens · swapped from inside)")
    v.lead(D.CAR1 + t.PDH_RING_T + t.PDH_RS_HEAD_H - 0.7, -52, right, 184, f"{SCREWS} × {t.PDH_RS_L} FLANGED SOCKET HEAD\n(92235A238, {t.PDH_RS_KEY}mm hex key)\n(ring → plate A tap @ {fmt_dia(t.PDH_RS_PCD)})")
    v.lead(21, -75, right, 154, f"{t.PDH_MOUNT_N}× M6×{t.PDH_MOUNT_BOLT_L} PAN HEAD + WASHER\n(plates + gasket → adapter,\n{fmt_mm(t.PDH_MOUNT_ENGAGE)} of thread)")
    k = 3
    w = s.view(330, 170, 170, 222, k, -14, 32, "DETAIL — SEAT, RING SCREW AND MOUNT SCREW (3:1)", look="left")
    w.cut(0)
    Z = 168
    w.dh(-D.GT, 0, Z, fmt_mm(D.GT), above=False, ref=OD / 2 - 40)
    w.dh(0, D.PB, Z - 8, fmt_stock(D.PB), above=False, ref=40)
    w.dh(D.PB, D.PT, 352, fmt_stock(t.PDH_PLATE_A_T), above=True, ref=OD / 2)
    w.dh(D.CAR1, D.CAR1 + t.PDH_RING_T, Z - 8, fmt_stock(t.PDH_RING_T), above=False, ref=36)
    w.lead(D.PB + 0.8, 38.5, 403, 149, f"LIGHT-SEAL WASHER 1/16in\n{fmt_dia(t.PDH_WASHER_OD)} × {fmt_dia(t.PDH_WASHER_ID)}", ha="center")
    w.lead(4, 53.6, 326, 240, f"{fmt_dia(t.PDH_RS_B_CLR)} clearance\nfor the screw's tail", ha="right")
    w.lead(D.CAR1, 39.2, 456, 166, f"carrier stands {fmt_mm(t.PDH_DISC_PROUD)} proud of plate A:\nthe ring loads the seal, not the plate")
    p = s.view(330, 88, 140, 42, 1 / 3, -210, -64, "PLAN SECTION AT THE PINHOLE (1:3) — the wall's corrugation, outside at the bottom", look="top")
    p.cut(0)
    p.cl(0, -56, 0, 50)
    p.dh(-t.PDH_WALL_APT / 2, t.PDH_WALL_APT / 2, 82, f"{fmt_dia(t.PDH_WALL_APT)} WALL CUT", above=False, ref=D.AD0 - 26)
    s.notes(["NOTES", f"The {fmt_dia(t.PDH_DISC_OD)} carrier sits in plate A's {fmt_dia(t.PDH_DISC_SEAT_D)} seat on the washer; the ring clamps its rim. The mount screws are never disturbed when the disc is changed.",
             f"Light path, slide out: {fmt_dia(t.PSH_OPEN_D)} shutter frame → {fmt_dia(t.PSH_PIPE_ID)} pipe → {fmt_dia(t.PDH_ADAPT_APT)} adapter → {fmt_dia(t.PDH_GASKET_ID)} gasket → {fmt_dia(t.PDH_APERTURE)} plate B → pinhole. All axial sizes are to scale."])
    return s


def sheet4():
    holder, J = D.build(90)
    s = Sheet(4, "COPAL/COMPUR LENS MOUNT", f"How the shutter fixes to the {fmt_dia(t.PDH_DISC_OD)} lens board (board fab on Sheet 5)", "LENS SECTION 2:1 · IN THE HOLDER 1:1.5",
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
    w = s.view(400, y - 40, 90, 260, 1 / 1.5, -72, -195, "IN THE HOLDER (1:1.5)", look="left")
    w.cut(0)
    w.lead(D.CAR0 + 2, 36, 478, 300, "board on the\nlight-seal washer", fs=6)
    w.lead(D.CAR1 + 4, -40, 478, 215, "holder ring\nclamps the rim", fs=6)
    s.notes(["NOTES", "Straight barrel · flange + retaining ring clamp the board. FRONT / REAR ELEMENT = the glass lens elements at the ends of the barrel.",
             f"The shutter's flange and ring ({fmt_dia(2 * fl)} drawn) pass plate B's {fmt_dia(t.PDH_APERTURE)} bore and the {fmt_dia(t.PDH_RING_ID)} ring. Shutter outline is representative; the board hole is the controlled size."])
    return s


def sheet5():
    parts, J = D.build()
    s = Fab(5, "FABRICATION: ADAPTER, LENS BOARD & GASKETS", f"Wall-frame adapter ({fmt_dia(t.PDH_ADAPT_OD)} × 1/4in A36) · {fmt_dia(t.PDH_DISC_OD)} lens board (Copal 0/1/3 hole options) · neoprene gasket + washer",
            "A 1:3 · B 1:1 · C 1:1.5", [*parts, *D.lens()], J)
    y, mount, m = 200, t.PDH_MOUNT_BC, off(t.PDH_MOUNT_BC)
    a = front(s, 40, y, 62, 1 / 3, None)
    b = front(s, 222, y + 17, 45, 1, None)
    c = front(s, 394, y, 62, 1 / 1.5, None)
    for x, q in ((102, "PANEL A — WALL-FRAME ADAPTER (1:3)"), (267, "PANEL B — LENS BOARD (1:1)\ndrill ONE hole to suit the shutter"), (456, "PANEL C — NEOPRENE GASKET + LIGHT-SEAL WASHER (1:1.5)")):
        s.title(x, y + 152, q)
    for v, x, keys, r in ((a, 40, ["adapter"], t.PDH_ADAPT_OD / 2), (c, 394, ["gasket", "washer"], OD / 2)):
        v.see(keys, fasteners=False)
        axes(v, r + 6)
        pattern(v, mount, 6)
        e = r * v.k + 8
        square(v, (mount,), y + 62 - e - (18 if v is c else 0), x + 62 + e, y + 62 + e, x + 62 - e)
        angle(v, 100 if v is a else 50, 118 if v is a else 83)
    for x in (-m, m):
        for z in (-m, m):
            a.thread_end(x, z, 6)
    a.lead(-m - 2.6, m + 2.6, 156, y + 118, f"{t.PDH_MOUNT_N}× M6 TAP THRU\non {fmt_dia(mount)} B.C. at 45°")
    a.text(a.sx * 28, -16, f"{fmt_dia(t.PDH_ADAPT_APT)} THRU\naperture", fs=6.2, color=C_DIM)
    a.dh(-t.PDH_ADAPT_OD / 2, t.PDH_ADAPT_OD / 2, y - 15, f"{fmt_dia(t.PDH_ADAPT_OD)} OD", above=False, ref=0)
    s.text(102, y - 48, f"A36 steel plate · {fmt_dia(t.PDH_ADAPT_OD)} × {fmt_stock(t.PDH_ADAPT_T)} · tap before the shutter's\npipe is welded to its wall side (Sheet 7) · then welded to the wall", ha="center", color=C_DIM)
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


def sheet6():
    shut, up = D.build(), D.build(lift=180)
    s = Sheet(6, "SHUTTER", "A dark slide that lifts out of a frame on the outside of the wall · felt behind the slide", "ELEVATIONS 1:3.5 · SECTION 1:2.5 · DETAILS 2:1", *shut)
    k = 1 / 3.5

    def outside(x, title, built):
        s.parts, s.js = built
        s.by = {p.key: p for p in s.parts}
        v = s.view(x, 150, 124, 244, k, -217, -217, title, look="far")
        v.see()
        return v
    hw = t.PSH_FRAME_W / 2
    v = outside(38, "FROM OUTSIDE, SHUT (1:3.5)", shut)
    v.dh(-t.PSH_SLIDE_W / 2, t.PSH_SLIDE_W / 2, 148, f"SLIDE {fmt_mm(t.PSH_SLIDE_W)}", ref=t.PSH_SLIDE_Z1 - 20, above=False)
    v.dh(-hw, hw, 139, f"FRAME {fmt_mm(t.PSH_FRAME_W)}", ref=t.PSH_FRAME_Z0, above=False)
    v.dv(34, t.PSH_FRAME_Z0, t.PSH_FRAME_Z1, f"FRAME {fmt_mm(t.PSH_FRAME_H)}", ref=-hw)
    v.dv(25, t.PSH_SLIDE_Z0, t.PSH_SLIDE_Z1, f"SLIDE {fmt_mm(t.PSH_SLIDE_H)}", ref=-t.PSH_SLIDE_W / 2)
    v.lead(t.PSH_HAND_W / 2 - 6, t.PSH_SLIDE_Z1 - t.PSH_HAND_TOP - 12, 124, 300, "Hand slot")
    v.lead(-5, t.PSH_SCREW_Z + 1, 52, 296, "Transport screw,\nout on shooting days", ha="right")
    v.cl(-200, 0, 200, 0)
    v.cl(0, -200, 0, 145)
    v = outside(196, "SLIDE ON ITS WAY OUT (1:3.5)", up)
    q = t.PSH_OPEN_D / 2 * math.sqrt(0.5)
    v.lead(q, -q, 322, 176, f"Opening\n{fmt_dia(t.PSH_OPEN_D)}")
    v.lead(-60, t.PSH_SLIDE_Z1 + 180 - 4, 204, 366, f"Raise the slide {fmt_mm(t.PSH_LIFT)}\nand it is out", ha="left")
    s.parts, s.js = shut
    s.by = {p.key: p for p in s.parts}
    v = s.view(348, 150, 66, 204, 0.4, -85, -215, "SECTION AT THE PINHOLE (1:2.5)", look="left")
    v.cut(0)
    v.cl(-80, 0, 70, 0)
    v.lead(D.FRONT + 1, 40, 344, 282, "Dark slide", ha="right")
    v.lead(D.AD0 - 18, -t.PSH_PIPE_OD / 2 + 2, 346, 198, "10in pipe", ha="right")
    v.lead(D.AD0 + 3, 160, 402, 312, "Adapter")
    v.lead(D.AD0 - 0.8, 250, 402, 342, "Wall")
    v.lead(D.CAR1, 0, 420, 262, "Pinhole")
    k = 2
    v = s.view(446, 280, 84, 104, k, -56, 132.3, "DETAIL — TOP (2:1)", look="left")
    v.cut(0)
    v.lead(D.SKIN + 0.7, 172, 442, 368, "16ga front sheet", ha="right")
    v.lead(D.END - 0.7, 173, 500, 372, "16ga back sheet")
    v.lead(D.BACK - 0.5, 150, 500, 330, f"1/16in black felt, squeezed\nto {fmt_mm(t.PSH_FELT_SET)}")
    v.lead(-24, t.PSH_PIPE_OD / 2 - 2, 500, 312, "10in pipe, welded to\nadapter, wall and frame")
    v.lead(D.FRONT + 1, 180, 442, 386, f"Slide, {fmt_mm(t.PSH_SLIDE_T)} aluminum", ha="right")
    v.lead(D.SKIN - 0.5, t.PSH_SCREW_Z - 2, 442, 346, "M5 security\nscrew", ha="right")
    v.lead(D.END + 3, t.PSH_SCREW_Z + 2, 500, 358, "Weld nut, outside the pipe")
    v = s.view(446, 156, 84, 88, k, -56, -187, "DETAIL — BOTTOM (2:1)", look="left")
    v.cut(0)
    v.dh(D.SKIN, D.END, 152, fmt_mm(t.PSH_PROUD), ref=t.PSH_FRAME_Z0, above=False)
    v.lead(D.FRONT + 1.5, t.PSH_SLIDE_Z0 - 10, 442, 184, "1/8in spacer,\nthe slide's stop", ha="right")
    s.notes(["NOTES", f"Closed: drop the slide in until it stands on the bottom spacer. It covers the opening by {fmt_mm(t.PSH_LAND)} on each side and at the bottom; the groove above the opening holds {fmt_mm(t.PSH_HEAD)} of it. Open: lift it right out.",
             f"The pipe ends level with the outer skin wherever the folds fall, so the frame always meets a flat, round end. A lens can stand up to {fmt_mm(t.PSH_LENS_ROOM)} in front of its board with the slide shut.",
             "Two gaps in the bottom spacer drain rain that gets in front of the felt. Transport: one M5 security screw holds the slide shut; its nut is welded behind the back sheet, outside the pipe and clear of the light.",
             f"Assumed until the container is measured: folds {fmt_mm(t.CONTAINER_CORRUGATION_DEPTH)} deep, and {fmt_mm(t.PSH_SKIN_TO_CASTING)} between the outer skin and the line of the corner castings."])
    return s


def sheet7():
    s = Fab(7, "FABRICATION: SHUTTER", f"Pipe on the adapter · frame sheets and spacers · dark slide ({fmt_mm(t.PSH_SLIDE_T)} 5052) · felt", "1:3.5, SEEN FROM OUTSIDE", *D.build())
    k, half, hw = 1 / 3.5, 54, t.PSH_FRAME_W / 2
    z0, z1, low, top, sw = t.PSH_FRAME_Z0, t.PSH_FRAME_Z1, t.PSH_SLIDE_Z0, t.PSH_SLIDE_Z1, t.PSH_SLIDE_W / 2

    def part(x, y, name, stock, *keys, h=2 * half):
        v = s.view(x, y, 2 * half, h, k, -half / k, -half / k, None, look="far")
        v.see(keys, fasteners=False)
        s.title(x + half, y + h + 15, name)
        s.text(x + half, y + h + 11, stock, ha="center", color=C_DIM)
        return v

    def middle(v, r):
        v.cl(-r, 0, r, 0)
        v.cl(0, -r, 0, r)
    up, dn = 258, 84
    a = part(44, up, "PANEL A — PIPE ON THE ADAPTER", "10in Schedule 10 steel pipe · adapter from Sheet 5", "adapter", "shutter-pipe", "shutter-weld-pipe")
    middle(a, 180)
    a.dh(-t.PSH_PIPE_OD / 2, t.PSH_PIPE_OD / 2, up - 2, f"{fmt_dia(t.PSH_PIPE_OD)} PIPE, CENTERED", above=False, ref=0)
    a.dh(-t.PDH_ADAPT_OD / 2, t.PDH_ADAPT_OD / 2, up - 11, f"{fmt_dia(t.PDH_ADAPT_OD)} ADAPTER", above=False, ref=0)
    e = s.view(164, up, 22, 2 * half, k, D.END - 14, -half / k, None, look="left")
    e.cut(0, ["adapter", "shutter-pipe", "shutter-weld-pipe"], fasteners=False)
    e.dh(D.END, D.AD0, up - 2, fmt_mm(t.PSH_PIPE_L), above=False, ref=-t.PSH_PIPE_OD / 2)
    e.lead(D.AD0 - 1.2, t.PSH_PIPE_ID / 2 - 1, 190, up + 80, f"{fmt_mm(t.PSH_PIPE_WELD)} fillet\nall round,\ninside")
    b = part(252, up, "PANEL B — BACK SHEET", f"16ga ({fmt_mm(t.PSH_SHEET_T)}) steel sheet", "shutter-back")
    middle(b, 146)
    c = part(420, up, "PANEL C — FRONT SHEET", f"16ga ({fmt_mm(t.PSH_SHEET_T)}) steel sheet", "shutter-front")
    middle(c, 187)
    for v, x, d in ((b, 252, t.PSH_BACK_D), (c, 420, t.PSH_OPEN_D)):
        v.dh(-hw, 0, up - 2, fmt_mm(hw), above=False, ref=z0)
        v.dh(-hw, hw, up - 11, fmt_mm(t.PSH_FRAME_W), above=False, ref=z0)
        v.dv(x - 3, z0, 0, fmt_mm(-z0), ref=-hw)
        v.dv(x - 12, z0, z1, fmt_mm(t.PSH_FRAME_H), ref=-hw)
        q = d / 2 * math.sqrt(0.5)
        v.text(48, -14, f"{fmt_dia(d)} THRU", color=C_DIM)
    b.dv(363, 0, t.PSH_SCREW_Z, fmt_mm(t.PSH_SCREW_Z), ref=0, right=True)
    b.lead(t.PSH_NUT_HOLE / 2, t.PSH_SCREW_Z + 1, 366, up + 112, f"{fmt_dia(t.PSH_NUT_HOLE)} THRU, M5 weld\nnut on the far face")
    c.dv(531, 0, t.PSH_SCREW_Z, fmt_mm(t.PSH_SCREW_Z), ref=0, right=True)
    c.lead(t.PSH_HEAD_HOLE / 2, t.PSH_SCREW_Z + 1, 534, up + 112, f"{fmt_dia(t.PSH_HEAD_HOLE)} THRU,\nscrew head")
    f = part(44, dn, "PANEL D — SPACERS, LAID OUT AS WELDED", f"1/8 × 3/4in ({fmt_mm(t.PSH_GROOVE)} × {fmt_mm(t.PSH_SPACER_W)}) steel flat bar", "shutter-spacer-left", "shutter-spacer-right", "shutter-spacer-bottom", "shutter-weld-frame")
    foot = t.PSH_SLOT_W / 2 - t.PSH_DRAIN
    f.dh(-hw, -t.PSH_SLOT_W / 2, dn + 112, fmt_mm(t.PSH_SPACER_W), ref=z1, shift=-10)
    f.dh(-t.PSH_SLOT_W / 2, t.PSH_SLOT_W / 2, dn + 104, f"{fmt_mm(t.PSH_SLOT_W)} CLEAR", ref=z1)
    f.dh(foot, t.PSH_SLOT_W / 2, dn - 2, f"{fmt_mm(t.PSH_DRAIN)} DRAIN", above=False, ref=z0, shift=12)
    f.dh(-foot, foot, dn - 2, fmt_mm(2 * foot), above=False, ref=z0)
    f.dv(41, z0, z1, fmt_mm(t.PSH_FRAME_H), ref=-hw)
    f.dv(156, z0, low, fmt_mm(t.PSH_SPACER_W), ref=foot, right=True, shift=9)
    f.lead(hw + 1, 0, 158, dn + 62, "Edge welds, 25mm,\nin 9 places")
    g = part(236, dn, "PANEL E — DARK SLIDE", f"{fmt_mm(t.PSH_SLIDE_T)} (0.080in) 5052-H32 aluminum · corners R{fmt_mm(t.PSH_SLIDE_R)} · black", "shutter-slide", h=128)
    g.cl(0, low - 8, 0, top + 8)
    g.dh(-sw, 0, dn - 2, fmt_mm(sw), above=False, ref=low)
    g.dh(-sw, sw, dn - 11, fmt_mm(t.PSH_SLIDE_W), above=False, ref=low)
    g.dv(233, low, top, fmt_mm(t.PSH_SLIDE_H), ref=-sw)
    y0 = top - t.PSH_HAND_TOP
    g.dv(343, y0, top, fmt_mm(t.PSH_HAND_TOP), ref=30, right=True, shift=9)
    g.dv(343, low, t.PSH_SCREW_Z, fmt_mm(t.PSH_SCREW_Z - low), ref=0, right=True)
    g.lead(t.PSH_HAND_W / 2 - 3, y0 - t.PSH_HAND_H / 2, 350, dn + 104, f"HAND SLOT\n{fmt_mm(t.PSH_HAND_W)} × {fmt_mm(t.PSH_HAND_H)}, R{fmt_mm(t.PSH_HAND_H / 2)}")
    g.lead(-t.PSH_SCREW_CLR / 2, t.PSH_SCREW_Z, 262, dn + 84, f"{fmt_dia(t.PSH_SCREW_CLR)} THRU", ha="center")
    h = part(420, dn, "PANEL F — FELT", "1/16in black synthetic felt, adhesive-backed", "shutter-felt")
    middle(h, 167)
    h.dh(-sw, 0, dn + 6, fmt_mm(sw), above=False, ref=low)
    h.dh(-sw, sw, dn - 3, fmt_mm(t.PSH_SLIDE_W), above=False, ref=low)
    h.dv(423, low, 0, fmt_mm(-low), ref=-sw)
    h.dv(414, low, z1, fmt_mm(z1 - low), ref=-sw)
    h.text(48, -14, f"{fmt_dia(t.PSH_OPEN_D)} THRU", color=C_DIM)
    h.dv(531, 0, t.PSH_SCREW_Z, fmt_mm(t.PSH_SCREW_Z), ref=0, right=True)
    h.lead(t.PSH_SCREW_CLR / 2, t.PSH_SCREW_Z + 1, 534, dn + 112, f"{fmt_dia(t.PSH_SCREW_CLR)} THRU")
    s.notes(["NOTES", f"Cut the pipe to the depth of the folds measured at the pinhole ({fmt_mm(t.CONTAINER_CORRUGATION_DEPTH)} assumed), ends square to 0.3mm. Weld it to the adapter in the shop, inside only, after the M6 holes are tapped.",
             "Frame: stack B, D and C with their outer edges level; edge-weld the three closed sides where Panel D shows, none in the groove. The slide must run free before it is painted. Weld the M5 nut (DIN 929) to B first.",
             "On site: adapter welded to the wall's inner flat; pipe welded all round to the edge of the wall cut from outside, ground level where the skin meets its end; frame welded to the pipe's end through its opening, in the step round B's hole.",
             "Then prime and paint matte black, inside the pipe too. Felt last: slide the loop in from the top, then pull its backing off through the opening. Linear ±0.5mm · holes ±0.3mm · deburr all edges."])
    return s


SHEETS = {f"pinhole-disc-holder-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5, sheet6, sheet7), 1)}
