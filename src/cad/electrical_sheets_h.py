# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_h.py — electrical Sheet 12: the five hoods that keep the main panel's lights off the film, in place and as flat blanks."""
import electrical_def as D                                  # first: it installs the recorder the builders below draw into
import electrical_hoods as H
import electrical_sheets_a as A
import tbs_constants as t
import waterpanel_sheets as WS
from electrical_sheets_b import Sheet
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

PLYC, GREY, RED, TAPE, IN = "#7A5A20", "#5A6066", "#C42B1C", "#6A3FA0", "#2060A0"
mm = lambda q: fmt_mm(round(q, 1))
CHG = "solar charger"


def lights(v, unit, flat):
    """The unit's lights, `flat` = the two axes the view shows."""
    for n, p in enumerate(H.LIGHTS[unit]):
        v.circle(p[flat[0]], p[flat[1]], 2.5, fill=True, fc=RED if unit == "inverter" and not n else "#39C45A", ec=C_OUT, lw=0.6, zorder=20)


def where(s, x, y):
    k, z0, h = 1 / 5, 400, 1430
    v = s.view(x, y, 440 * k, h * k, k, D.X1 + 8, z0, None, look="near")
    s.title(x + 220 * k, y + h * k + 8, "WHERE THEY GO (1:5)")
    s.text(x + 220 * k, y + h * k + 5, "from inside, facing the pinhole wall", fs=6.2, color=C_DIM, ha="center")
    v.see()
    v.hidden("hood-shore charger", "hood-inverter", color=RED)
    mid = lambda u: sum(p[0] for p in H.LIGHTS[u]) / len(H.LIGHTS[u])
    WS.column(v, x + 440 * k + 6, [
        (mid("fan B converter") + 8, t.FAN_CONV_Z + 34, "POCKET on each fan\nconverter", C_OUT), (mid(CHG) + 8, t.MPPT_Z + 30, "POCKET on the\nsolar charger", C_OUT),
        (t.HOOD_SCREEN_X[0] + 6, 720, "SCREEN in front of the\nshore charger, behind\nits outlet box", C_OUT),
        (t.HOOD_COLLAR_X[0] + 4, H._INV_TOP + 12, "COLLAR on the end\nof the inverter", C_OUT)], fs=6)


def pocket(s, x, y):
    lx, ly, lz = H.LIGHTS[CHG][1]
    x0, x1, z0, z1 = lx - H.W / 2, lx + H.W / 2, lz - H.DOWN, lz + H.UP
    keys = [f"hood-{CHG}"]
    s.title(x + 118, y + 72, "POCKET, 3 OFF — SHOWN ON THE SOLAR CHARGER (1:1)")
    v = s.view(x, y, 52, 52, 1, x1 + H.LIP + 4, z0 - 6, None, look="near")
    s.text(x + 26, y + 60, "FRONT", fs=6.8, bold=True, ha="center")
    v.see(keys, fasteners=False)
    v.dh(x1 + H.LIP, x1, y - 4, mm(H.LIP), ref=z0, above=False)
    v.dh(x1, x0, y - 4, mm(H.W), ref=z0, above=False)
    v.dv(x - 4, z0, z1, mm(z1 - z0), ref=x1 + H.LIP)
    a = x + 88
    w = s.view(a, y, 46, 52, 1, ly - 14, z0 - 6, None, look="left")
    s.text(a + 23, y + 60, "SECTION THROUGH THE MIDDLE LIGHT", fs=6.8, bold=True, ha="center")
    w.cut(lx, [*keys, "MPPT Controller (100/50)"], fasteners=False)
    lights(w, CHG, (1, 2))
    w.line([ly + 1, ly + 1 + 20 * 0.72], [lz + 1, lz + 1 + 34], color=IN, lw=0.8, ls=(0, (4, 2)), zorder=21)
    w.dh(ly, ly + H.D, y - 4, mm(H.D), ref=z0, above=False)
    w.dv(a + 40, z0, lz, mm(H.DOWN), ref=(ly + H.D, ly + 2), right=True)
    w.dv(a + 40, lz, z1, mm(H.UP), ref=(ly + 2, ly + H.D), right=True)
    WS.column(w, a + 54, [(ly + 1 + 14.4 * 23 / 34, lz + 24, "you look down into it", IN), (ly + 1.5, lz, "light", GREY), (ly + H.D - 0.5, lz + 8, "closed at the front", C_OUT), (ly + 12, z0 + 0.5, "floor touches the case;\nblack silicone in its corners", C_OUT)], fs=6)
    b = x + 200
    u = s.view(b, y + 4, 52, 38, 1, x0 - 6, ly - 8, None, look="top")
    s.text(b + 26, y + 60, "SECTION FROM ABOVE", fs=6.8, bold=True, ha="center")
    u.cut(lz + 6, [*keys, f"hood-{CHG}-tape1", "MPPT Controller (100/50)"], fasteners=False)
    lights(u, CHG, (0, 1))
    WS.column(u, b + 58, [(x1 + 6, ly + H.PAD / 2, f"tape {fmt_num(t.HOOD_TAPE_W)} × {fmt_mm(H.PAD)}, black,\nunder the lip and the wall's edge", TAPE), (x0 + 0.5, ly + 12, "this wall is cut to the\ncase's round corner", C_OUT)], fs=6)


def collar(s, x, y):
    (x0, x1), (y0, y1), z = t.HOOD_COLLAR_X, t.HOOD_COLLAR_YD, H._INV_TOP
    keys = ["hood-inverter", "Cct E Inverter (12->120V AC)"]
    s.title(x + 60, y + 60, "COLLAR — ON THE INVERTER'S UPPER END (1:1)")
    v = s.view(x, y, 58, 40, 1, x0 - 18, y0 - 12, None, look="top")
    s.text(x + 29, y + 48, "SECTION FROM ABOVE", fs=6.8, bold=True, ha="center")
    v.cut(z + 8, ["hood-inverter"], fasteners=False)
    v.see(["Cct E Inverter (12->120V AC)"], fasteners=False, faint=True, zorder=1)
    lights(v, "inverter", (0, 1))
    v.dh(x0, x1, y + 34, mm(x1 - x0), ref=y1)
    v.dv(x - 4, y0, y1, mm(y1 - y0), ref=x0)
    v.dh(x0 - H.LIP, x0, y - 4, mm(H.LIP), ref=y0, above=False)
    v.dh(x1, x1 + H.PAD + H.T, y - 4, mm(H.PAD + H.T), ref=y0, above=False)
    a = x + 92
    w = s.view(a, y, 56, 40, 1, x0 - 18, z - 8, None, look="far")
    s.text(a + 28, y + 48, "SECTION THROUGH THE LIGHTS", fs=6.8, bold=True, ha="center")
    w.cut(H.LIGHTS["inverter"][0][1], keys, fasteners=False)
    lights(w, "inverter", (0, 2))
    w.dv(a + 50, z, z + t.HOOD_COLLAR_H, mm(t.HOOD_COLLAR_H), ref=x1, right=True)
    WS.column(w, a + 62, [(x0 - 6, z + H.PAD + 0.5, "lip on tape", TAPE), (x1 + H.PAD / 2, z + 18, "lap closed\nwith tape", TAPE)], fs=6)


def screen(s, x, y):
    (sx, sw), (z0, z1), k = t.HOOD_SCREEN_X, t.HOOD_SCREEN_Z, 1 / 3
    s.title(x + 44, y + 90, "SCREEN (1:3)")
    v = s.view(x, y, 52, 78, k, sx + sw + 12, z0 - 14, None, look="near")
    s.text(x + 26, y + 82, "FRONT", fs=6.8, bold=True, ha="center")
    v.see(["hood-shore charger"], fasteners=False)
    v.hidden("Shore charger (Victron", color=GREY)
    v.line([sx + sw + 10, sx - 10], [D.FAS_Z0, D.FAS_Z0], color=PLYC, lw=0.8, ls=(0, (6, 3)), zorder=12)
    v.dh(sx + sw, sx, y - 4, mm(sw), ref=z0, above=False)
    v.dv(x - 13, z0, z1, mm(z1 - z0), ref=sx + sw)
    v.dv(x - 4, D.FAS_Z0, z1, mm(z1 - D.FAS_Z0), ref=sx + sw, fs=5.8)
    a = x + 66
    w = s.view(a, y, 32, 78, k, 42, z0 - 14, None, look="left")
    s.text(a + 16, y + 82, "SECTION", fs=6.8, bold=True, ha="center")
    w.cut(H.SCREWS[0][0], ["hood-shore charger", "fascia", "Shore charger (Victron Blue Smart IP65 12/15)"])
    w.dh(D.FACE - D.T18 - t.HOOD_SCREEN_BACK, D.FACE - D.T18, y - 4, mm(t.HOOD_SCREEN_BACK), ref=z0, above=False)
    WS.column(w, a + 38, [(D.FACE - 5, 890, "fascia, 18mm", PLYC), (D.FACE + 2, t.HOOD_SCREW_Z, f"2 #10 × 1in from the room,\n{mm(abs(H.SCREWS[1][0] - H.SCREWS[0][0]))} apart, {fmt_mm(t.HOOD_SCREW_Z - D.FAS_Z0)} up", GREY),
                          (D.FACE - D.T18 - 0.5, 760, "screen", C_OUT), (60, 725, "shore charger", GREY)], fs=6)


def blank(s, x, y, k, got, name, dims):
    outline, folds = got
    us, vs = [q[0] for q in outline], [q[1] for q in outline]
    v = s.view(x, y, (max(us) - min(us) + 2) * k, (max(vs) - min(vs) + 2) * k, k, min(us) - 1, min(vs) - 1, None, look="far", shop=name.split(" (")[0].split(",")[0].lower() + " blank")
    s.text(x + (max(us) + 2) * k / 2, y + (max(vs) - min(vs)) * k + 16, name, fs=6.8, bold=True, ha="center")
    v.poly(outline, fc="white", lw=1.0)
    for (a, b), way in folds:
        v.line([a[0], b[0]], [a[1], b[1]], color=C_OUT, lw=0.9, ls=(0, (5, 2)) if way > 0 else (0, (6, 2, 1, 2)), zorder=9)
    dims(v, outline, folds)
    return v


def runs(v, stops, line, ref, above):
    for a, b in zip(stops, stops[1:]):
        v.dh(a, b, line, mm(b - a), ref=ref, above=above, fs=5.6)


def blanks(s, x, y):
    ways = lambda got, *w: (got[0], list(zip(got[1], w)))

    def turned(got):
        """The same blank from its other face: right to left."""
        end = max(q[0] for q in got[0])
        flip = lambda p: (end - p[0], p[1])
        return [flip(p) for p in got[0]], [(flip(b), flip(a)) for a, b in got[1]]

    def of_pocket(v, o, f):
        top_, end = y + 60 + 3, o[5][0]
        runs(v, [0, f[0][0][0][0], f[1][0][0][0], f[2][0][0][0], end], top_, o[6][1], True)
        v.dv(x - 4, 0, o[6][1], mm(o[6][1]), ref=0, fs=5.8)
        v.dv(x - 4, o[2][1], 0, mm(-o[2][1]), ref=(o[2][0], 0), fs=5.8)
        v.dh(o[1][0], o[4][0], y - 4, mm(o[4][0] - o[1][0]), ref=o[2][1], above=False, fs=5.8)
    blank(s, x, y, 1, ways(H.pocket_blank(), 1, 1, -1, 1), "POCKET, 3 OFF (1:1)", of_pocket)

    def of_collar(v, o, f):
        runs(v, [0, *(q[0][0][0] for q in reversed(f[:4])), o[0][0]], y + 36, o[6][1], True)
        v.dv(x + 104, 0, o[6][1], mm(o[6][1]), ref=0, fs=5.8)
        v.dv(x + 104, o[2][1], 0, mm(-o[2][1]), ref=(o[3][0], 0), fs=5.8)
        v.dh(o[4][0], o[1][0], y - 4, mm(o[1][0] - o[4][0]), ref=o[2][1], above=False, fs=5.8)
    blank(s, x + 108, y, 1, ways(turned(H.collar_blank()), 1, 1, 1, 1, -1), "COLLAR (1:1)", of_collar)

    def of_screen(v, o, f):
        a, (w, h) = x + 232, o[2]
        runs(v, [0, f[0][0][0][0], w], y - 4, 0, False)
        v.dv(a - 4, 0, h, mm(h), ref=0, fs=5.8)
        for sx, z in H.SCREWS:
            v.circle(sx - t.HOOD_SCREEN_X[0], z - t.HOOD_SCREEN_Z[0], t.HOOD_SCREW_PILOT / 2, fc="white", ec=C_OUT, lw=0.8, zorder=10)
        xs = sorted(q[0] - t.HOOD_SCREEN_X[0] for q in H.SCREWS)
        up = H.SCREWS[0][1] - t.HOOD_SCREEN_Z[0]
        runs(v, [0, *xs], y + h / 3 + 3, h, True)
        v.dv(a + (w + 2) / 3 + 5, up, h, mm(h - up), ref=xs[1], right=True, fs=5.8)
        v.lead(xs[1], up, a + (w + 2) / 3 + 14, y + 40, f"2 × {fmt_dia(t.HOOD_SCREW_PILOT)} THRU", fs=6)
    blank(s, x + 232, y, 1 / 3, ways(H.screen_blank(), 1), "SCREEN (1:3)", of_screen)
    s.title(x + 150, y + 90, "FLAT BLANKS")
    s.text(x + 150, y + 87, "all seen from the unit's side · dashed: fold toward you · dash and dot: fold away", fs=6.2, color=C_DIM, ha="center")


def sheet12():
    parts, J = A.board()
    s = Sheet(12, "MAIN PANEL — HOODS OVER THE UNITS' LIGHTS", "AS MARKED", parts, J)
    where(s, 40, 98)
    pocket(s, 222, 314)
    collar(s, 222, 212)
    screen(s, 418, 200)
    blanks(s, 222, 100)
    s.notes(["NOTES",
             "1. The film sees none of these lights past the hoods in any position it can take, by straight sight lines. The operator can still look down into the pockets.",
             "2. Cut the hoods after the units arrive: the lights' places are scaled off the makers' pictures. Mark each light on the real unit, and move or resize its hood to keep the lights in the middle.",
             "3. The solar charger's face steps down about 2mm under the pocket's lip and rounds off on the other side. Leave both walls 5mm deep and trim them to the case.",
             "4. The collar stands between the inverter's on/off switch and the edge of its case. Its lip covers a few of the air slots.",
             "5. To take the fascia off, undo the screen's 2 screws first. The screen stays behind the outlet box; lift it out afterwards.",
             "The panel's own boards and plates are set out on Sheets 13 and 14."],
            ["MAKING",
             f"6. All five from one 12 × 12in sheet of 0.040in 5052-H32 aluminum. Folds 90°, inside radius {fmt_mm(t.HOOD_BEND_R)}. Finished sizes are over the outside; the blanks allow {fmt_mm(t.HOOD_BEND_OFF)} a fold.",
             "7. Scuff and spray flat black both sides, with the strips that take tape masked.",
             "8. Tape: 3M VHB 5952, 0.045 × 1/2in, black. Wipe the case and the lip with 70/30 isopropyl alcohol and water, press on firmly (about 100kPa, 15psi) at 21 to 38°C, leave 72 hours for full strength. It holds at 93°C for weeks; the solar charger is rated to 60°C air.",
             "9. Check in the dark, from where the film hangs, square, tilted and swung: no light may show."])
    return s


SHEETS = {"electrical-sheet12.png": sheet12}
