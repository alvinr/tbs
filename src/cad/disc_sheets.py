# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_sheets.py — the pinhole disc holder's sheets, from disc_def.py."""
import disc_def as D
import sheet as S
import tbs_constants as t
from tbs_constants import C_DIM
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


def front(s, x, y, half, k, title, look="near", w=None):
    """A square view centered on the optical axis, its lower-left corner at (x, y)."""
    a = half / k
    return s.view(x, y, 2 * half, 2 * half, k, a if look == "near" else -a, -a, title, look=look)


def rows(v, py, items, pitch=9, fs=6.4):
    """Concentric diameters, stacked downward from py."""
    for i, (d, label) in enumerate(items):
        v.dh(-d / 2, d / 2, py - i * pitch, label, fs=fs, above=False, ref=0)


def axes(v, r):
    v.cl(-r, 0, r, 0)
    v.cl(0, -r, 0, r)


def sheet1():
    s = Sheet(1, "GENERAL ARRANGEMENT", "Two-plate front plate · washer · carrier · retaining ring · star knobs (section on Sheet 3)", "FRONT + SIDE VIEW 1.5:1", *D.build(on_wall=False))
    k, half = 1.5, 140
    v = front(s, 60, 120, half, k, "FRONT VIEW — CAMERA SIDE (1.5:1)")
    v.see()
    axes(v, 98)
    rows(v, 113, [(t.PDH_TS_PCD, f"{fmt_dia(t.PDH_TS_PCD)} B.C. · {KNOBS} STAR KNOB"), (t.PDH_RING_OD, f"{fmt_dia(t.PDH_RING_OD)} RETAINING RING"),
                  (t.PDH_MOUNT_BC, f"{fmt_dia(t.PDH_MOUNT_BC)} B.C. · {t.PDH_MOUNT_N}× M6 MOUNT BOLT")])
    v.dv(346, -OD / 2, OD / 2, f"Ø{fmt_stock(OD)}", ref=0, right=True)
    q = t.PDH_TS_PCD / 2 * 0.7071
    v.lead(-q - 8, q + 11, 330, 396, f"{KNOBS} STAR KNOB {fmt_dia(t.PDH_TS_KNOB_D)}\n@ {fmt_dia(t.PDH_TS_PCD)}")
    v.lead(t.PDH_PINHOLE_D / 2, 0.4, 62, 330, f"Ø{t.PDH_PINHOLE_D} PINHOLE\n(in the disc)", ha="right")
    v.lead(t.PDH_MOUNT_BC / 2 * 0.7071 + 4, -t.PDH_MOUNT_BC / 2 * 0.7071 - 4, 62, 150, f"{t.PDH_MOUNT_N}× M6×{t.PDH_MOUNT_BOLT_L} PAN HEAD\n+ WASHER", ha="right")
    w = s.view(400, 120, 90, 2 * half, k, -10, -half / k, "SIDE VIEW (1.5:1)", look="left")
    w.see()
    w.cl(-9, 0, 48, 0)
    top = OD / 2
    w.dh(0, D.PT, 113, f"PLATES {fmt_mm(D.PT)}", ref=-top, above=False)
    w.dh(-D.GT, D.CAR1 + t.PDH_RING_T + t.PDH_TS_KNOB_H, 100, f"OVERALL {fmt_mm(D.GT + D.CAR1 + t.PDH_RING_T + t.PDH_TS_KNOB_H)}", ref=(-top, -60), above=False)
    s.notes(["NOTES", "Section through the mount is on Sheet 3 · part drawings are on Sheets 2 and 5.",
             "To change the disc: back the star knobs off, lift the ring and carrier out from the camera side. The mount screws, gasket and plates stay on the wall."])
    return s


def sheet2():
    s = Sheet(2, "FABRICATION (WATERJET)", "Seat plate · aperture plate · retaining ring · interchangeable carrier", "A/B/C 1:1.5 · D 1.5:1", *D.build(on_wall=False))
    k, y = 1 / 1.5, 285
    a = front(s, 18, y, 65, k, "PANEL A — ICP-01A SEAT PLATE (camera side)")
    b = front(s, 178, y, 65, k, "PANEL B — ICP-01B APERTURE PLATE (scene side, on the gasket)")
    c = front(s, 338, y, 65, k, "PANEL C — ICP-03 RETAINING RING")
    for v, key in ((a, "plate-a"), (b, "plate-b"), (c, "ring")):
        v.see([key], fasteners=False, mono=True)
        axes(v, 66 if key == "ring" else 96)
    q = t.PDH_TS_PCD / 2 * 0.7071
    for x in (-q, q):
        for z in (-q, q):
            a.thread_end(x, z, t.PDH_TS_D)
    mount = (t.PDH_MOUNT_BC, f"{fmt_dia(t.PDH_MOUNT_BC)} B.C. · {t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)} THRU (MOUNT)")
    rows(a, y - 4, [(t.PDH_DISC_SEAT_D, f"{fmt_dia(t.PDH_DISC_SEAT_D)} THRU — CARRIER SEAT"), (t.PDH_TS_PCD, f"{fmt_dia(t.PDH_TS_PCD)} B.C. · {KNOBS} TAP THRU (STAR KNOBS)"), mount])
    rows(b, y - 4, [(t.PDH_APERTURE, f"{fmt_dia(t.PDH_APERTURE)} THRU — LIGHT BORE (straight)"),
                    (t.PDH_TS_PCD, f"{fmt_dia(t.PDH_TS_PCD)} B.C. · {t.PDH_TS_N}× {fmt_dia(t.PDH_TS_B_CLR)} THRU (STAR-KNOB STUD TAIL)"), mount])
    rows(c, y - 4, [(t.PDH_RING_ID, f"{fmt_dia(t.PDH_RING_ID)} BORE (clamps disc rim)"), (t.PDH_TS_PCD, f"{fmt_dia(t.PDH_TS_PCD)} B.C. · {fmt_num(t.PDH_TS_N)}× {fmt_dia(t.PDH_TS_D + 1)} CLR"),
                    (t.PDH_RING_OD, f"{fmt_dia(t.PDH_RING_OD)} OD")])
    for v, x in ((a, 150), (b, 310)):
        v.dv(x, -OD / 2, OD / 2, f"Ø{fmt_stock(OD)} OD", ref=0, right=True)
    for x, line in ((83, f"6061-T6 {fmt_stock(t.PDH_PLATE_A_T)} plate · waterjet · tap {KNOBS}"), (243, f"6061-T6 {fmt_stock(t.PDH_PLATE_B_T)} plate · waterjet\nits face is the seat floor"),
                    (403, f"6061-T6 {fmt_stock(t.PDH_RING_T)} plate · waterjet")):
        s.text(x, y - 34, line, ha="center")
    y, h, k = 98, 65, 1.5
    s.title(258, y + 2 * h + 3, f"PANEL D — ICP-02 CARRIER (1.5:1) · 6061-T6 {fmt_dia(t.PDH_DISC_OD)} × {fmt_mm(t.PDH_DISC_T)}")
    d = front(s, 118, y, h, k, None)
    d.see(["carrier", "shim"], fasteners=False, mono=True)
    axes(d, 44)
    d.circle(0, 0, t.PDH_CARRIER_CSK_D / 2, ls="--", color="#555555", lw=0.7)
    d.dv(256, -t.PDH_DISC_OD / 2, t.PDH_DISC_OD / 2, fmt_dia(t.PDH_DISC_OD), ref=0, right=True)
    d.lead(0, 0, 112, 112, f"Ø{t.PDH_PINHOLE_D} PINHOLE\n(SS-302 shim, camera face)", ha="right")
    e = s.view(300, y, 50, 2 * h, k, D.CAR0 - 10, -h / k, None, look="left")
    e.cut(0, ["carrier", "shim"], fasteners=False)
    e.cl(D.CAR0 - 6, 0, D.CAR1 + 6, 0)
    e.dh(D.CAR0, D.CAR1, y - 1, fmt_mm(t.PDH_DISC_T), ref=-t.PDH_DISC_OD / 2, above=False)
    e.lead(D.CAR0 + 0.6, t.PDH_CARRIER_CSK_D / 2 - 0.6, 362, y + h + 34, f"{fmt_dia(t.PDH_CARRIER_BORE)} BORE · {t.PDH_CARRIER_CSK}° CSK TO {fmt_dia(t.PDH_CARRIER_CSK_D)}\n(scene face; shim bonds\non the camera face)")
    s.text(362, y + 2 * h - 4, "SECTION — scene left, camera right")
    s.text(362, y + 40, f"Interchangeable: Ø{t.PDH_PINHOLE_D} (std) · Ø{t.PH_D_ALTS[0]} (sharper) · Ø{t.PH_D_ALTS[1]} (brighter)\nor a Copal/Compur lens board (Sheet 5)")
    s.notes([*TOL, f"Waterjet profiles: OD + bores ±0.15 · {fmt_dia(t.PDH_DISC_SEAT_D)} seat +0.2/0 (the {fmt_dia(t.PDH_DISC_OD)} carrier has a 1mm radial gap) · {fmt_dia(t.PDH_APERTURE)} bore +0.2/0 · {fmt_dia(t.PDH_RING_ID)} ring bore ±0.15",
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
    lead(D.AD0 - 0.8, 112, 62, 352, f"CORRUGATED WALL\n{fmt_dia(t.PDH_WALL_APT)} CUT", ha="right")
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
    w.dh(D.PB, D.PT, Z, fmt_stock(t.PDH_PLATE_A_T), above=False, ref=44)
    w.dh(D.CAR1, D.CAR1 + t.PDH_RING_T, Z - 8, fmt_stock(t.PDH_RING_T), above=False, ref=36)
    w.lead(D.PB + 0.8, 38.5, 326, 200, f"LIGHT-SEAL WASHER 1/16in\n{fmt_dia(t.PDH_WASHER_OD)} × {fmt_dia(t.PDH_WASHER_ID)}", ha="right")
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
    s = Sheet(5, "FABRICATION: ADAPTER, LENS BOARD & GASKETS", f"Wall-frame adapter ({fmt_dia(t.PDH_ADAPT_OD)} × 1/4in A36) · {fmt_dia(t.PDH_DISC_OD)} lens board (Copal 0/1/3 hole options) · neoprene gasket + washer",
              "A 1:2 · B 1:1 · C 1:1.5", [*parts, *D.lens()], J)
    y = 200
    a = front(s, 14, y, 72, 0.5, "PANEL A — WALL-FRAME ADAPTER (1:2)")
    a.see(["adapter"], fasteners=False, mono=True)
    axes(a, 132)
    a.circle(0, 0, t.PDH_WALL_APT / 2, ls="--", color="#777777", lw=0.6)
    q = t.PDH_MOUNT_BC / 2 * 0.7071
    for x in (-q, q):
        for z in (-q, q):
            a.thread_end(x, z, 6)
            a.cross(x, z, 6)
    rows(a, y - 3, [(t.PDH_ADAPT_APT, f"{fmt_dia(t.PDH_ADAPT_APT)} APERTURE"), (t.PDH_MOUNT_BC, f"{fmt_dia(t.PDH_MOUNT_BC)} B.C. · {t.PDH_MOUNT_N}× M6 TAP"), (t.PDH_ADAPT_OD, f"{fmt_dia(t.PDH_ADAPT_OD)} OD")])
    s.text(86, y - 52, f"A36 steel plate · {fmt_dia(t.PDH_ADAPT_OD)} × {fmt_stock(t.PDH_ADAPT_T)} · welded to the corrugation\n(dashed: the {fmt_dia(t.PDH_WALL_APT)} cut in the wall behind)", ha="center", color=C_DIM)
    b = front(s, 196, y + 12, 60, 1, "PANEL B — LENS BOARD (1:1) · drill ONE hole to suit the shutter")
    b.see(["board"], fasteners=False)
    axes(b, 46)
    for d in (t.PDH_LENS_COPAL0, t.PDH_LENS_COPAL3):
        b.circle(0, 0, d / 2, ls="--", color="#777777", lw=0.6)
    b.dv(306, -t.PDH_DISC_OD / 2, t.PDH_DISC_OD / 2, f"{fmt_dia(t.PDH_DISC_OD)} CARRIER", ref=0, right=True)
    rows(b, y + 18, [(t.PDH_LENS_COPAL0, f"{fmt_dia(t.PDH_LENS_COPAL0)} COPAL 0"), (t.PDH_LENS_COPAL1, f"{fmt_dia(t.PDH_LENS_COPAL1)} COPAL 1 (shown)"), (t.PDH_LENS_COPAL3, f"{fmt_dia(t.PDH_LENS_COPAL3)} COPAL 3")])
    s.text(256, y - 52, f"6061-T6 {fmt_dia(t.PDH_DISC_OD)} × {fmt_mm(t.PDH_DISC_T)} — same carrier envelope\nas a pinhole board (fills the seat)", ha="center", color=C_DIM)
    c = front(s, 386, y, 72, 1 / 1.5, "PANEL C — NEOPRENE GASKET + LIGHT-SEAL WASHER (1:1.5)")
    c.see(["gasket", "washer"], fasteners=False)
    axes(c, 98)
    rows(c, y - 3, [(t.PDH_WASHER_ID, f"{fmt_dia(t.PDH_WASHER_ID)} WASHER ID"), (t.PDH_WASHER_OD, f"{fmt_dia(t.PDH_WASHER_OD)} WASHER OD (1/16in)"), (t.PDH_GASKET_ID, f"{fmt_dia(t.PDH_GASKET_ID)} GASKET BORE"),
                    (t.PDH_MOUNT_BC, f"{fmt_dia(t.PDH_MOUNT_BC)} B.C. · {t.PDH_MOUNT_N}× {fmt_dia(t.PDH_MOUNT_D)}"), (OD, f"Ø{fmt_stock(OD)} GASKET OD")])
    s.text(458, y - 52, "gasket: 3/32in neoprene sheet · washer: 1/16in neoprene sheet (shown nested)\ncut with a knife / punch to a printed template", ha="center", color=C_DIM)
    s.notes([*TOL, f"PCD: {fmt_dia(t.PDH_MOUNT_BC)} adapter M6 tap ±0.15 positional (matches the front plates) · tapped holes ⊥ to face 0.1",
             "Surfaces: mating faces Ra 1.6 · bores Ra 3.2 · others Ra 6.3 · break sharp edges 0.3×45°", "Finish: black hard-anodize (Al) after machining"])
    return s


SHEETS = {f"pinhole-disc-holder-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5), 1)}
