# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_sheets_d.py — hinged panel Sheets 21 to 23, shop sheets for its small parts. Outlines are cut from the solids; only label positions are authored here."""
import hole_table as HT
import kernel as K
import panel_def as D
import tbs_constants as t
from panel_draw import C_OUT, Sheet, fmt_dia, fmt_mm, fmt_num, fmt_stock
from shop_views import chain, face, mm, small

PX, PY = D.PX, D.PY


def head(s, x, y, name, sub):
    s.title(x, y + 1 + 3 * (sub.count("\n") + 1) * bool(sub) + 3 * name.count("\n") / 2, name, fs=7.4)
    s.text(x, y, sub, fs=5.8, ha="center", va="bottom")


HOLD = "HOLD: not to be made\nuntil decision 119 is settled"


def sheet21():
    s = Sheet(21, "PIVOT POST AND HUB — SHOP SHEET", "LENGTHS 1:8 · HUB END AND COLLAR 1:2 · PLUG 1:1")
    s.MONO = True
    k, y, r = 1 / 8, 112, t.PIVOT_POST_OD / 2
    # post
    x, z0 = 60, t.FLOOR_PLATE_T
    top = t.PIVOT_ROOF_CAP_Z0
    v = face(s, x, y, k, "pv-post", "far", None, side=24)
    head(s, x + r * k, y + (top - z0) * k + 5, "FIXED POST — 1 OFF  (1:8)", "3-1/2in × 1/4in wall steel tube")
    bands = [q for z in t.PIVOT_BUSH_Z for q in (z, z + t.PIVOT_BUSH_L)]
    for q in bands:
        v.line([PX - r, PX + r], [q, q], lw=0.7)
    chain(v, [z0, *bands, top], x - 8, PX - r, up=True)
    v.lead(PX + r, bands[2] + 50, x + 24, y + 262, "journal band: polish\nto Ra 0.4µm, both", fs=5.8)
    low = t.PIVOT_COLLAR_Z0
    v.line([PX - r, PX + r], [low, low], lw=0.7, ls=(0, (4, 3)))
    v.dv(x + 2 * r * k + 8, z0, low, mm(low - z0), ref=PX + r, right=True, fs=5.4)
    v.lead(PX + r, low, x + 27, y + 38, f"dashed: thrust collar's\nunderside, {fmt_mm(t.PIVOT_COLLAR_WELD)} fillet\nweld all round (note 6)", fs=5.8)
    s.text(x + 24, y + 272, HOLD.replace("not", "bands not"), fs=6.4, bold=True, ha="left", va="bottom")
    # hub
    x, (h0, h1), R = 142, t.PIVOT_HUB_Z, t.PIVOT_HUB_OD / 2
    v = face(s, x, y, k, "hb-tube", "far", None, side=24)
    head(s, x + R * k, y + (h1 - h0) * k + 5, "HUB TUBE — 1 OFF  (1:8)", "4-1/2in × 1/2in wall DOM steel tube")
    for q in t.HP_HINGE_BRKT_ZS:
        for z in (q, q + t.HP_HINGE_BRKT_H):
            v.line([PX - R, PX + R], [z, z], lw=0.5, ls=(0, (4, 3)))
    chain(v, [h0, *(z for q in t.HP_HINGE_BRKT_ZS for z in (q, q + t.HP_HINGE_BRKT_H))], x - 8, PX - R, up=True)
    v.dv(x + 2 * R * k + 8, t.HP_HINGE_BRKT_ZS[-1] + t.HP_HINGE_BRKT_H, h1, mm(h1 - t.HP_HINGE_BRKT_ZS[-1] - t.HP_HINGE_BRKT_H), ref=PX + R, right=True, fs=5.4)
    v.lead(PX + R, t.HP_HINGE_BRKT_ZS[1] + 35, x + 24, y + 150, "dashed: where a hinge\nbracket is welded on\n(Sheet 14), three", fs=5.8)
    s.text(x + 24, y + 200, HOLD, fs=6.4, bold=True, ha="left", va="bottom")
    s.given["hb-tube", 1] = s.given["pv-post", 1] = {PY}                       # their bores: on the tubes' own axis
    s.given["pv-post", 0] = {PX}
    # hub end
    x, k, L = 250, 1 / 2, 170
    v = s.view(x, y, 2 * R * k + 4, L * k, k, PX - R - 4, h0 - 6, None, look="far")
    v.cut(PY, ["hb-tube"], fasteners=False)
    a = x + 2
    v.dh(PX - D.HUB_BORE / 2, PX + D.HUB_BORE / 2, y + L * k + 5, fmt_dia(D.HUB_BORE), ref=h0 + L - 8)
    v.dh(PX - t.PIVOT_BUSH_OD / 2, PX + t.PIVOT_BUSH_OD / 2, y - 6, f"{fmt_dia(t.PIVOT_BUSH_OD)} H7", ref=h0, above=False)
    v.dh(PX - R, PX + R, y - 14, fmt_dia(t.PIVOT_HUB_OD), ref=h0, above=False)
    v.dv(a - 7, h0, h0 + t.PIVOT_BUSH_L, fmt_mm(t.PIVOT_BUSH_L), ref=PX - t.PIVOT_BUSH_OD / 2)
    v.cl(PX, h0 - 5, PX, h0 + L - 8)
    head(s, x + 30, y + L * k + 13, "HUB — LOWER END, SECTION  (1:2)", "the upper end is the same")
    s.text(x + 62, y + L * k / 2, HOLD, fs=6.4, bold=True, ha="left", va="center")
    # collar
    x, c0, c1, q = 250, t.PIVOT_COLLAR_Z0, t.PIVOT_COLLAR_Z0 + t.PIVOT_COLLAR_H, t.PIVOT_COLLAR_OD / 2
    small(s, x, y + 160, k, "pv-collar", "top", "THRUST COLLAR — 1 OFF  (1:2)", "steel · bore to slide on the post you have")
    v = s.view(x + 104, y + 190, 2 * q * k + 4, 18, k, PX - q - 4, c0 - 4, None, look="far")
    v.cut(PY, ["pv-collar"], fasteners=False)
    v.dv(x + 104 + 2 * q * k + 9, c0, c1, fmt_mm(t.PIVOT_COLLAR_H), ref=PX + q, right=True)
    v.dh(PX - r, PX + r, y + 184, fmt_dia(t.PIVOT_POST_OD), ref=c0, above=False)
    v.lead(PX + 60, c1, x + 160, y + 222, "bearing face: square\nto the bore", fs=5.8)
    head(s, x + 143, y + 230, "SECTION", "")
    # plug
    x, p0, p1, q = 376, top - t.PIVOT_ROOF_PLUG_T, top, t.PIVOT_ROOF_PLUG_D / 2
    small(s, x, y + 14, 1, "pv-plug", "top", "POST-END PLUG — 1 OFF  (1:1), from above", "steel · 3× M12 through, Ø10.2 drill")
    v = s.view(x + 92, y + 40, 2 * q + 2, 15, 1, PX - q - 1, p0 - 1, None, look="far")
    v.cut(PY + t.PIVOT_ROOF_CAP_BOLTS[1][1], ["pv-plug"], fasteners=False)
    for dx, dy in t.PIVOT_ROOF_CAP_BOLTS[1:]:
        v.thread((PX + dx, p0), (PX + dx, p1), 12, hole=True)
    v.dv(x + 92 + 2 * q + 8, p0, p1, fmt_mm(t.PIVOT_ROOF_PLUG_T), ref=PX + 30, right=True)
    head(s, x + 92 + q, y + 60, "SECTION THROUGH TWO HOLES", "")
    s.notes(["POST AND PLUG", "1. Cut the post square. Weld the plug all round, flush in the upper end, and grind it flat (Sheet 18 Detail F). The holes stand to the plug's center: far wall at the top of the view.",
             f"2. The bands are where the hub's bushings run. The lower one starts {mm(bands[0] - z0)} from the lower end."],
            ["HUB AND COLLAR", f"3. HOLD: the hub and the post's bands are not to be made until decision 119 is settled. Turn the hub to {fmt_dia(t.PIVOT_HUB_OD)} over its whole length, then bore both ends in line for the two pressed bushings (JFM-9095-100).",
             "4. Weld the hinge brackets on before the last pass on the bores, or check them after: welding pulls the tube.",
             "5. Collar: turn, bore and face in one setting.",
             f"6. Collar to post, after the floor plate: stand it on three equal spacers {mm(t.PIVOT_COLLAR_Z0 - t.FLOOR_PLATE_T - t.PIVOT_PLATE_T)} long on the plate, tack, take them out, weld the underside only. No weld on the bearing face: check it square to the post after welding, within 0.1mm across the bearing."])
    return s


def slot(v, y0, y1, z0, z1):
    v.poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], fc="white", ec=C_OUT, lw=0.8, zorder=9)


def sheet22():
    s = Sheet(22, "FRAME FITTINGS AND FIXED BOXES — SHOP SHEET", "BOX PLATES 1:8 · FITTINGS 1:2")
    s.MONO = True
    k, y, z0, h = 1 / 8, 110, D.ZB, D.ZC - D.ZB
    W, SW, SH = t.HP_FIXED_BOX_YD1, *t.HP_LATCH_SLOT
    a = t.HP_LATCH_YD - SW / 2
    lows = [q - t.HP_LATCH_SHANK_D / 2 - 1 for q in t.HP_LATCH_ZS]
    # box plates
    gauge = "steel, 8 ga"
    b, c = t.HP_BOX_BOLT_YD, t.DOOR_TIE_YD
    v = small(s, 38, y, k, "bn-out", "right", None, across=False, under=20)
    v.dh(c, 0, y - 13, mm(c), ref=z0, above=False, fs=5.4)
    v.dh(b, 0, y - 6, mm(b), ref=z0, above=False, fs=5.4)
    head(s, 49, y + h * k + 4, "LEFT BOX,\nEXTERIOR WALL", f"{gauge}\nfrom outside")
    v = small(s, 98, y, k, "bf-out", "right", None, across=False)
    v.dh(t.C_WID, t.C_WID - b, y - 6, mm(b), ref=z0, above=False, fs=5.4)
    head(s, 103, y + h * k + 4, "FAR BOX,\nEXTERIOR WALL", f"{gauge}\nfrom outside")
    for x, key, name, sub in ((148, "bn-in", "LEFT BOX,\nROOM WALL", f"{gauge}\nfrom the room"), (208, "bn-ply", "LEFT BOX,\nPLYWOOD", "12mm ply\nfrom the room")):
        v = face(s, x, y, k, key, "left", None, under=20, side=14)
        cuts = [(b, b + SH) for b in lows]
        for b, c in cuts:
            slot(v, a, a + SW, b, c)
        if key == "bn-ply":
            ny, nz = t.DOOR_TAB_PLY_NOTCH
            v.dh(0, ny, y - 6, mm(ny), ref=z0, above=False, fs=5.4)
            notch = [(q - nz / 2, q + nz / 2) for q in t.DOOR_TAB_ZS]
            chain(v, [z0, *(q for n in notch for q in n), D.ZC], x - 6, 0, up=True)
            v.dh(0, a, y - 13, mm(a), ref=z0, above=False, fs=5.4)
        chain(v, [z0, *(q for n in cuts for q in n), D.ZC], x + W * k + 6 if key == "bn-ply" else x - 6, W if key == "bn-ply" else 0, up=True, right=key == "bn-ply")
        v.dh(a, a + SW, y - 6, mm(SW), ref=z0, above=False, fs=5.4)
        if key == "bn-in":
            v.dh(0, a, y - 13, mm(a), ref=z0, above=False, fs=5.4)
        head(s, x + W * k / 2, y + h * k + 4, name, sub)
    # fittings
    k = 1 / 2
    small(s, 288, 118, k, "la-tab-0", "left", "LATCH BRIDGE TAB — 2 OFF", f"{fmt_stock(t.HP_LATCH_TAB_T)} steel · {fmt_dia(t.HP_LATCH_SHANK_D + 0.5)}")
    face(s, 374, 118, k, "la-bar-0", "left", None)
    head(s, 384, 157, "STAND-OFF BAR — 2 OFF", f"{fmt_stock(t.HP_LATCH_STANDOFF)} steel, plain")
    q = t.HP_LATCH_ZS[0]
    v = face(s, 288, 200, k, "bn-strike-0", "left", None, under=20, side=14)
    lo, hi = K.bounds(s.by["bn-strike-0"].solid)
    for q0, q1, line in ((lo[1], a, 194), (a + SW, hi[1], 194), (a, a + SW, 187)):
        v.dh(q0, q1, line, mm(q1 - q0), ref=lo[2], above=False, fs=5.4)
    v.dv(282, lo[2], lows[0], mm(lows[0] - lo[2]), ref=a, fs=5.4)
    v.dv(282, lows[0], hi[2], mm(hi[2] - lows[0]), ref=lo[1], fs=5.4)
    head(s, 305, 239, "STRIKE DOUBLER — 2 OFF", f"{gauge}, notch open at the top")
    small(s, 374, 200, k, "fb-tab-stile0", "left", "FAN B FRAME TAB — 6 OFF", f"{fmt_stock(t.HP_BAND_TAB_T)} steel · Ø9")
    small(s, 456, 118, k, "bn-back-0", "far", "WALL TAB, OUTSIDE PLATE — 2 OFF", f"{fmt_stock(t.DOOR_TAB_BACK_T)} steel · 2× Ø13.5, countersunk\nfor M12 flat heads on this face, the outside")
    small(s, 456, 212, k, "bn-tab-0", "far", "WALL TAB — 2 OFF", "1/4 × 4in flat bar · 2× Ø13.5")
    small(s, 288, 292, k, "bn-bot", "down", "LEFT BOX, BOTTOM PLATE — 1 OFF", f"{gauge} · 2× M6 through, Ø5 drill")
    w = K.bounds(s.by["bn-end"].solid)
    f = K.bounds(s.by["bf-in"].solid)
    c = K.bounds(s.by["lf-jamb-cap-near"].solid)
    s.table(400, 322, [0, 52, 62, 104], ["PLAIN PIECES", "QTY", "SIZE", "STOCK"],
            [["Far box, room wall", "1", f"{mm(f[1][1] - f[0][1])} × {mm(h)}", gauge], ["Box webs, both boxes", "4", f"{mm(w[1][0] - w[0][0])} × {mm(h)}", gauge],
             ["Jamb foot cap", "2", f"{mm(c[1][0] - c[0][0])} × {mm(c[1][1] - c[0][1])}", f"{fmt_stock(c[1][2] - c[0][2])} steel"]], pitch=6, fs=5.8, w=130)
    s.notes(["BOXES", f"1. Each box is a closed welded tube: two walls with a web between them at each edge, {mm(t.HP_FAR_BOX_D)} deep. Cut the height after checkpoint 2.",
             "2. Exterior walls: weld an M8 nut inside behind each Ø9 hole. The Ø13.5 hole in the left one takes an M10 rivet nut.",
             "3. Plywood: the edge away from the wall is chamfered 45° through its thickness, wide side to the steel; the slots match the steel's."],
            ["FITTINGS", "4. Doubler: inside the room wall, its notch on the wall's slot. Bridge tab, stand-off bar and doubler: Sheet 12.",
             f"5. Wall tab: drilled on site once the wall is measured, {mm(t.DOOR_TAB_BOLT_X_RANGE[0] - t.DOOR_TAB_X0)} to {mm(t.DOOR_TAB_BOLT_X_RANGE[1] - t.DOOR_TAB_X0)} from the welded edge, where the wall is flat; {mm(t.DOOR_TAB_BOLT_X - t.DOOR_TAB_X0)} as drawn. The outside plate follows it.",
             "6. Frame tabs for fan B's board: three on the stile, three on the jamb (Sheet 13)."])
    return s


APRON_FOR = {"Latch screw": "draw latch", "Batten screw": "batten to strip", "Holder screw": "brush holder", "Fixed-plate screw": "to the cleat L", "Lip screw, leaf plate": "J to G",
             "Lip screw, backing": "M to J", "Lip screw": "leaf's beam", "Fixed lip screw": "left box"}



def made(s, key, n, at, way):
    """hole_table.made(), with the side a hole is made from when it is not the one shown."""
    what, use = HT.made(s, key, n, at, way, APRON_FOR, HT.PILOT | {3.51: ("#6", round(t.WS6_PILOT_D, 1))})
    j = next(j for j in s.js if key in (*j.through, j.into) and all(abs(j.at[a] - c) < 0.15 for a, c in at.items()))
    return what.removesuffix(" behind") + ("" if j.d[n] * way > 0 else ", door side" if n == 0 else ", from below"), use


def sheet23():
    s = Sheet(23, "CORNER APRON — SHOP SHEET FOR EVERY PLYWOOD PIECE", "PIECES 1:5 · SECTIONS 1:1")
    s.MONO = True
    k, Z, blocks = 1 / 5, t.APRON_BASE_TOP, []

    def piece(x, y, key, tag, name, over=0, under=6, plan=False, side=6):
        lo, hi = K.bounds(s.by[key].solid)
        v = face(s, x, y, k, key, "left", None, under=under, side=side)
        rows = HT.holes(s, v, key, tag, made, fs=4.6)
        top = y + (hi[2] - lo[2]) * k
        if plan:
            p = s.view(x - 1, top + 3, (hi[1] - lo[1]) * k + 2, (hi[0] - lo[0]) * k + 2, k, lo[1] - 5, hi[0] + 5, None, look="aside")
            p.see([key], skip=(key + "-",), fasteners=False)
            rows += HT.holes(s, p, key, tag, made, first=len(rows) + 1, fs=4.6)
            top += 5 + (hi[0] - lo[0]) * k
        s.text(x, top + 2 + over, f"{tag}   {name}", fs=6.4, bold=True, va="bottom")
        blocks.append([(f"{tag} · {name}",), *rows])
        return v

    v = piece(44, 372, "ap-base", "A", "BASE — 1 OFF, 18mm ply, from the room", over=2, under=18)
    (a, b), (c, d) = D.STRIPS.values()
    chain(v, [a, b, c, d, t.C_WID], 361, t.FLOOR_PLATE_T, above=False)
    piece(44, 306, "ap-strip-near", "B", "PULL-OUT STRIP, NEAR — 1 OFF, 18mm ply", under=6)
    piece(206, 306, "ap-strip-far", "C", "PULL-OUT STRIP, FAR — 1 OFF, 18mm ply")
    piece(44, 278, "ap-b2-near", "D", "BATTEN, NEAR — 1 OFF, 18mm ply")
    piece(206, 278, "ap-b2-far", "E", "BATTEN, FAR — 1 OFF, 18mm ply")
    piece(44, 244, "ap-lip-near", "F", "LEAF LIP, NEAR — 1 OFF, 18mm ply", plan=True)
    piece(172, 244, "ap-lip-far", "G", "LEAF LIP, FAR — 1 OFF, 18mm ply", plan=True)
    piece(320, 244, "ap-lip-fixed", "H", "FIXED LIP — 1 OFF, 18mm ply", plan=True)
    piece(328, 306, "ap-lip-plate", "J", "LEAF PLATE", side=8)
    piece(376, 306, "ap-base-plate", "K", "FIXED PLATE", side=8)
    piece(412, 306, "ap-base-cleat", "L", "CLEAT", side=8)
    piece(444, 306, "ap-lip-back", "M", "BACKING, HDPE", side=8)
    # the 45 degree seat
    for x, key, z0, z1, name in ((420, "ap-base", 96, Z + 2, "A: TOP EDGE"), (468, "ap-strip-near", D.Z_CHAM - 2, 146, "B, C: LOWER EDGE")):
        v = s.view(x, 226, 22, z1 - z0, 1, D.AX - 2, z0, None, look="far")
        v.cut(300, [key], fasteners=False)
        v.dv(x + 25, D.Z_CHAM, Z, mm(Z - D.Z_CHAM), ref=D.AX + D.AT, right=True)
        v.dh(D.AX, D.AX + D.AT, 222, mm(D.AT), ref=D.Z_CHAM if key != "ap-base" else 98, above=False)
        s.title(x + 12, 230 + z1 - z0, name, fs=6.4)
    s.text(462, 210, "45° · the low side of the seat faces the cargo doors", fs=5.6, ha="center")
    # one table over four columns
    lines, cols, n = [r for q in blocks for r in q], [], 23
    while lines:
        cut = min(n, len(lines))
        cols.append(lines[:cut])
        lines = lines[cut:]
    for i, rows in enumerate(cols):
        s.table(30 + 130 * i, 196, [0, 9, 47, 64, 82], ["HOLE", "DRILL", "FROM LEFT", "FROM BELOW", "FOR"], rows, pitch=4, fs=5, w=124)
    s.notes(["NOTES", "1. Every piece is seen from the room, the near wall on the left. A dashed ring is a hole's countersink. The upper views of F, G and H look down on them. 'Door side' and 'from below': drill from there.",
             "2. J, K, L and M: 1 off each, J to L in the same 18mm ply. Plywood: standard exterior grade, cut edges sealed, room side flat black."],
            ["PLACE", "3. Sheet 16 shows each piece in place, with its seals, latches and brush. Drill the latch screws' pilots through the latches' own holes: a pilot for every screw.",
             "4. Cut A to the measured inside width of the container (checkpoint 2)."])
    return s
