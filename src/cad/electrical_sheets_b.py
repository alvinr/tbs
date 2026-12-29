# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_b.py — electrical Sheets 6, 8 and 9: the external power panel, from electrical_def.pan()."""
import functools
import math
import re

import electrical_def as D
import electrical_parts as EP
import electrical_at as em
import sheet as S
import tbs_constants as t
from matplotlib.patches import FancyBboxPatch
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

AMBER, ORANGE, RED, PURPLE = "#8A6206", "#B4561A", "#C42B1C", "#5A38A0"
FAR_Y = D.IN_Y + D.HOOD_D


class Sheet(S.Sheet):
    SHEETS, TITLE = 14, "ELECTRICAL & SYSTEMS"
    DOC = "TBS-ELEC · Electrical & Systems"


@functools.lru_cache(1)
def assembly():
    """The pan in its wall with every device and lead the 3D model puts in it (the cooler outside left out)."""
    parts, J = D.pan()
    links = [p for p in EP.fitted("Power Core", "Circuit-E Inverter", "Circuit Runs") if re.match(r"E-stop (parallel|trip)|PV-? ?feed|Cct E (AC|inlet)", p.name)]
    return [*parts, *EP.power_panel(), *links], J


def box(s, x, y, w, h, name, sub, fc):
    """One block of the wiring schematic; → its (left, right, middle height)."""
    s.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", fc=fc, ec=C_OUT, lw=1, zorder=12))
    s.text(x + w / 2, y + h / 2 + 2.2, name, fs=6.2, bold=True, ha="center", va="center")
    s.text(x + w / 2, y + h / 2 - 2.4, sub, fs=5.6, color=C_DIM, ha="center", va="center")
    return x, x + w, y + h / 2


def wire(s, *pts, color, ls="-", lw=1.5):
    if len(pts) > 2:
        s.ax.plot([p[0] for p in pts[:-1]], [p[1] for p in pts[:-1]], color=color, lw=lw, ls=ls, zorder=11)
    s.ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=11, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=8))


def schematic(s, x, y):
    """VIEW C: who feeds whom through the box."""
    s.title(x + 235, y + 78, "VIEW C — WIRING SCHEMATIC (not to scale)")
    col = [x, x + 94, x + 212, x + 330]
    s.ax.plot([col[1] + 47] * 2, [y - 1, y + 68], color="#B9BCC4", lw=4, zorder=5)
    s.text(col[1] + 47, y - 3, "CONTAINER WALL (penetration box)", fs=5.8, color=C_DIM, ha="center")
    s.text(col[0] + 24, y + 74, "EXTERIOR", fs=7, color=C_DIM, bold=True, ha="center")
    s.text(col[2] + 100, y + 74, "CONTAINER INTERIOR", fs=7, color=C_DIM, bold=True, ha="center")
    blue = "#CBD8E6"
    rows = (("SOLAR PANELS", t.SOLAR_ARRAY_TXT, "#DDF0DD", "MC4 bulkhead ×3", "MPPT CONTROLLER", "Victron 100/50", "#FBF2CC", t.C_PV_POS, "MC4", "10 AWG PV", 1),
            ("SHORE POWER", "120V AC grid", "#FBEFC8", "NEMA 5-15P inlet", "SHORE CHARGER", "Victron IP65 12/15", "#F3ECCB", AMBER, "GFCI, AC cord", "14/2 UF-B", 1),
            ("EVAP COOLER", "120V AC · 82W", "#FBDDC2", "120V AC WR outlet", "INVERTER + FUSE", "12→120V · Cct E 40A DC", "#FBF2CC", ORANGE, "AC cord", "14/2 UF-B", -1),
            ("EMERGENCY E-STOP", "McMaster 8382K265", "#F3D3D0", "E-stop button", "BATTERY CONTACTOR", "ML-RBS, in battery + feed", "#F3D3D0", PURPLE, "", "14/2 marine, 2A", 1))
    got = []
    for i, (a, a2, fc, mid, b, b2, fb, c, t1, t2, way) in enumerate(rows):
        yy = y + 54 - i * 17
        left, wall, right = box(s, col[0], yy, 48, 12, a, a2, fc), box(s, col[1], yy, 48, 12, "PENETRATION BOX", mid, blue), box(s, col[2], yy, 54, 12, b, b2, fb)
        ls = "--" if c == PURPLE else "-"
        for p, q in ((left, wall), (wall, right)):
            ends = [(p[1], p[2]), (q[0], q[2])][::way]
            wire(s, *ends, color=c, ls=ls)
        s.text((left[1] + wall[0]) / 2, yy + 9.4, t1, fs=5.6, color=c, ha="center")
        s.text((wall[1] + right[0]) / 2, yy + 9.4, t2, fs=5.6, color=c, ha="center")
        got.append(right)
    s.text(col[0] + 71, y + 70, "15A fuse per string · 3 strings to the wall", fs=5.6, color=t.C_PV_POS, ha="center")
    bat = box(s, col[3], y + 51, 58, 16, "BATTERY 1×100Ah", "standard · 2nd pack: plug-in", "#E0E4F5")
    foot = y + 51
    wire(s, (got[0][1], got[0][2]), (bat[0], got[0][2]), color="#2060A0")
    wire(s, (got[1][1], got[1][2]), (col[3] + 14, got[1][2]), (col[3] + 14, foot), color=AMBER)
    wire(s, (col[3] + 29, foot), (col[3] + 29, got[2][2]), (got[2][1], got[2][2]), color=ORANGE)
    wire(s, (got[3][1], got[3][2]), (col[3] + 44, got[3][2]), (col[3] + 44, foot), color=C_OUT)
    s.text(col[3] + 12, got[1][2] + 6, "12V DC\ncharge", fs=5.6, color=AMBER, ha="right")
    s.text(col[3] + 46, got[2][2], "main +", fs=5.6)


SOCKET, PIN = "#3A3A3A", "#C9A24A"


def outlet_faces(v, cx, cz):
    """The two sockets of the W5320 on its side, their ground holes to the left; shapes scaled from Leviton's drawing."""
    T = lambda a, b: (cx + b, cz - a)                                                     # noqa: E731
    r, flat = t.OUTLET_W / 2, 14
    for mid in (-19.5, 19.5):
        arc = [(r * math.cos(q), r * math.sin(q)) for q in (math.radians(k) for k in range(0, 360, 4))]
        v.poly([T(a, mid + max(-flat, min(flat, b))) for a, b in arc], fc="#FFF6DD", zorder=12)
        for a, w, tall in ((-6.35, 2.2, 9.5), (6.35, 2.2, 8)):
            v.poly([T(a + i * w / 2, mid + 3.2 + j * tall / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fc=SOCKET, lw=0.4, zorder=13)
        hole = [(3 * math.cos(q), -3 * math.sin(q)) for q in (math.radians(k) for k in range(0, 181, 12))]
        v.poly([T(a, mid - 8.4 + b) for a, b in [(3, 2.8), *hole, (-3, 2.8)]], fc=SOCKET, lw=0.4, zorder=13)
    for b in (-t.OUTLET_SCREW_PITCH / 2, 0, t.OUTLET_SCREW_PITCH / 2):
        v.circle(*T(0, b), 3, fill=True, fc="#D0D3D8", zorder=13)
        v.line([T(-2, b)[0], T(2, b)[0]], [T(-2, b)[1], T(2, b)[1]], lw=0.8, zorder=14)


def inlet_face(v, cx, cz):
    """The 5278-CWP on its side, hinge to the left: flange, four screws, the inlet's male blades and ground pin, and its flip cover drawn
    see-through. Shapes scaled from Leviton's drawing."""
    T = lambda a, b: (cx - b, cz + a)                                                     # noqa: E731
    box = lambda a, b, w, tall, **k: v.poly([T(a + i * w / 2, b + j * tall / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], **k)   # noqa: E731
    (long, wide), (sl, sw) = t.PP_INLET_COVER, t.PP_INLET_SCREWS
    box(0, 0, wide, long, fc="#D9DDE2", zorder=12)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        v.circle(*T(i * sw / 2, j * sl / 2), 3.4, fill=True, fc="#B0B4BA", zorder=13)
        x, z = T(i * sw / 2, j * sl / 2)
        v.line([x - 2.2, x + 2.2], [z, z], lw=0.7, zorder=14)
        v.line([x, x], [z - 2.2, z + 2.2], lw=0.7, zorder=14)
    for r, fc in ((31, "#C3C8CE"), (22, "#8A8F96"), (18.3, "#4A4E54")):
        v.circle(cx, cz, r, fill=True, fc=fc, zorder=13)
    for a in (-6.35, 6.35):
        box(a, -3.4, 1.6, 6.4, fc=PIN, lw=0.4, zorder=14)
    v.circle(*T(0, 8.5), 2.4, fill=True, fc=PIN, lw=0.4, zorder=14)
    lid = dict(fc=(0.84, 0.90, 0.96, 0.28), lw=0.9, zorder=16)
    box(0, 0, 69.5, 69, **lid)
    for a in (-13.6, 13.6):
        box(a, 39.5, 11.3, 35, **lid)
    box(0, -39.5, 31, 30, **lid)


def sheet6():
    parts, J = assembly()
    s = Sheet(6, "EXTERNAL POWER PANEL — PENETRATION BOX: SOLAR + SHORE INPUT · COOLER OUTPUT · WIRING SCHEMATIC", "ELEVATION 1:2 · SECTION 1:1.75", parts, J)
    y = 172
    x, k = 46, 0.5
    v = s.view(x, y, 225, 168, k, D.RIM[0] - 22, D.RIM[2] - 15, None, look="far")
    s.title(x + 112, y + 182, "VIEW A — FRONT ELEVATION, EXTERIOR FACE (1:2)")
    s.text(x + 112, y + 179, "from outside, looking in through the pinhole wall (+Yd)", fs=6.4, color=C_DIM, ha="center")
    v.see(past=-60, skip=EP.COVERS[1:2], glass=EP.COVERS)
    outlet_faces(v, D.PX + t.PP_DUPLEX[0], D.PZ + t.PP_DUPLEX[1])
    inlet_face(v, D.PX + t.PP_INLET[0], D.PZ + t.PP_INLET[1])
    px, pz = D.PX, D.PZ
    for zf in t.PP_MC4_ZS:
        for q, c in zip(t.PP_MC4_XS, ("white", C_OUT)):
            v.line([px + q - 3, px + q + 3], [pz + zf] * 2, color=c, lw=1.6, zorder=30)
        v.line([px + t.PP_MC4_XS[0]] * 2, [pz + zf - 3, pz + zf + 3], color="white", lw=1.6, zorder=30)
    for i, zf in enumerate(t.PP_MC4_ZS, 1):
        v.text(px + t.PP_MC4_XS[1] + 24, pz + zf, f"PV{i}", color=t.C_PV_POS, bold=True, bg=True)
    ex, ez = px + t.PP_ESTOP_XY[0], pz + t.PP_ESTOP_XY[1]
    v.text(ex, ez - 24, "STOP", color=RED, bold=True, bg=True)
    L, R, T = x - 6, x + 232, y + 174
    v.lead(px + t.PP_MC4_XS[0], pz + t.PP_MC4_ZS[-1] + 6, x + 20, T - 4, "SOLAR PV INPUTS (×3 PAIRS): 3×200W array (parallel) → MPPT, IP67 MC4 bulkheads", color=t.C_PV_POS, bbox=S.td.LBL_BG)
    v.lead(ex + 12, ez - 8, R, y + 34, f"EMERGENCY CUT-OFF (E-STOP)\nMcMaster 8382K265 · 22mm mount ·\n{fmt_in(t.ESTOP_BTN_D)} button · OPENS BATTERY CONTACTOR", color=RED)
    v.lead(px + D.PW - D.STUD_IN, pz + D.PH - D.STUD_IN, R, y + 158, "M6 COVER-HOOD RODS (×4):\ncap nut on a sealing washer", color=C_DIM)
    ix, iy = t.PP_INLET
    v.lead(px + ix + t.PP_INLET_COVER[0] / 2, pz + iy, R, y + 128, "NEMA 5-15P INLET, on its side\n(Leviton 5278-CWP), 120V AC SHORE\nPOWER, male blades; its gray flip\ncover is drawn see-through", color=AMBER)
    v.lead(px + t.PP_DUPLEX[0] + t.PP_DUPLEX_COVER[0] / 2, pz + t.PP_DUPLEX[1], R, y + 86, "WEATHERPROOF AC OUTLET (120V WR duplex\non its side; GFCI at inverter), CIRCUIT E\nCOOLER, under its clear in-use cover:\ncover off, travel plate on for transport", color=AMBER)
    v.lead(D.RIM[1] - 10, D.RIM[2] + 12, R, y + 14, f"PAN FLANGE {fmt_mm(D.FL)}, on the wall skin", color=C_DIM)
    v.lead(D.RIM[0] - 8, pz + 20, L, y + 10, "corrugated\ncontainer wall", ha="right", color=C_DIM)
    v.dh(px, px + D.PW, y - 7, f"{fmt_mm(D.PW)} FACE PLATE", ref=pz, above=False)
    v.dh(*D.RIM[:2], y - 15, f"{fmt_mm(D.RIM[1] - D.RIM[0])} OVER THE FLANGE", ref=D.RIM[2], above=False)
    v.dv(x - 6, pz, pz + D.PH, fmt_mm(D.PH), ref=px)

    x2, k2, cut_x = 384, 1 / 1.75, px + ix + 2
    w = s.view(x2 - 7, y - 14, 115, 184, k2, D.SKIN - 38, D.RIM[2] - 5, None, look="left")
    s.title(x2 + 50, y + 190, "VIEW B — CROSS-SECTION, RECESSED PAN (1:1.75)")
    s.text(x2 + 50, y + 187, f"vertical cut through the inlet and the outlet (X{fmt_num(cut_x)}), looking toward the cargo doors", fs=6.4, color=C_DIM, ha="center")
    w.see(past=cut_x, depth=250, skip=("hull",), faint=False, glass=EP.COVERS)
    w.cut(cut_x, skip=("NEMA inlet", "WR duplex in"), fasteners=False)
    for z in (-6.35, 6.35):
        w.rect(D.FACE_Y - 16, pz + iy + z - 0.8, 16, 1.6, fc=PIN, lw=0.6, zorder=14)
    w.rect(D.FACE_Y - 19, pz + iy - 2.4, 19, 4.8, fc=PIN, lw=0.6, zorder=13)
    top = y + 174
    s.text(x2 - 6, top + 6, "EXTERIOR", fs=7.4, bold=True, color=C_DIM, ha="center")
    s.text(x2 + 78, top + 6, "INTERIOR", fs=7.4, bold=True, color=C_DIM, ha="center")
    l, r = x2 - 12, x2 + 113
    mz = pz + D.PH
    w.lead(D.SKIN + 24, mz + 1.5, l, y + 158, f"PAN WALLS {fmt_mm(D.WT)} × {fmt_mm(t.PWR_PANEL_BOX_D)} deep,\nwelded round the plate edge;\nFLANGE {fmt_mm(D.FL)} on the crests", ha="right")
    w.lead(D.SKIN - 1.5, D.RIM[3] - 14, l, y + 173, "pan flange", ha="right")
    w.lead(-18, D.RIM[2] + 1.5, l, y - 4, f"VALLEY CLOSURES {fmt_mm(D.CLOSURE)} steel,\nwelded in at the flange edge;\nSikaflex-1a at the weld toes\n(water- + light-tight)", ha="right")
    w.lead(D.FACE_Y + 1.5, mz - 12, r, y + 158, f"FACE PLATE {fmt_mm(D.FT)}, {fmt_mm(D.FACE_Y)} inside\nthe wall (devices surface-\nmounted + gasketed)")
    w.lead(FAR_Y - 0.7, mz - 60, r, y + 122, f"COVER HOOD {fmt_mm(D.HT)}, {fmt_mm(D.HOOD_D)} deep\n(back + top + sides;\nopen bottom)")
    w.lead(D.FACE_Y - 20, pz + iy + 20, l, y + 128, "shore inlet +\nits flip cover", ha="right", color=AMBER)
    w.lead(D.FACE_Y - t.PP_DUPLEX_COVER_D + 2, pz + t.PP_DUPLEX[1], l, y + 74, f"cooler outlet +\nin-use cover,\n{fmt_mm(round(t.PP_DUPLEX_COVER_D - t.PWR_PANEL_BOX_D))} past the wall", ha="right", color=AMBER)
    w.lead(D.IN_Y + 14, pz + 140, r, y + 108, "PV− busbar → MPPT", color=C_DIM)
    w.lead(em.PV_FEED_YD + 3, em.MC4_FEED_Z, r, y + 44, "PV+ busbar → solar\nswitch → MPPT", color=t.C_PV_POS)
    w.lead(D.IN_Y + 30, pz + t.PP_DUPLEX[1] + t.AC_BOX[1] / 2 + 4, r, y + 92, "E-stop contact body\n(beyond)", color=RED)
    w.lead(D.IN_Y + 72, mz - D.STUD_IN, r, y + 138, "M6 hood rod, bolted through\nthe plate and the hood's back,\nwasher + nyloc nut at each", color=C_DIM)
    w.lead(D.IN_Y + 50, pz + t.PP_DUPLEX[1], r, y + 72, "one-gang box behind each\n120V device; the plate\ncloses it", color=C_DIM)
    s.text(r, y + 10, "cables enter the hood from below;\nonly PV+ comes through its side", fs=6.2, color=C_DIM)
    w.dh(D.SKIN, D.FACE_Y, y - 21, f"{fmt_mm(t.PWR_PANEL_BOX_D)} RECESS", ref=D.RIM[2], above=False)
    w.dh(D.IN_Y, FAR_Y, y - 21, f"{fmt_mm(D.HOOD_D)} HOOD", ref=pz, above=False)
    w.dv(x2 + 103, pz, mz, f"{fmt_mm(D.PH)} PLATE", ref=FAR_Y, right=True)
    w.lead(em.wire_points("120V")[-1][1] + 3, em.wire_points("120V")[-1][2] - 10, r, y + 26, "14/2 UF-B up from the\ninverter's inlet box", color=ORANGE)
    schematic(s, 60, 44)
    s.notes(["NOTES",
             f"1. In transport the deepest device (the E-stop's head, {fmt_mm(t.PWR_PANEL_PROUD)}) ends {fmt_mm(t.PWR_PANEL_SKIN_CLR)} inside the skin: within the ISO envelope. The cooler outlet's cover comes off first; the travel plate (Sheet 9) goes on in its place.",
             "2. Every device is surface-mounted and gasketed to the face plate and wired from the interior side. Face plate cut-outs: Sheet 8; pan, flange and hood pieces: Sheet 9.",
             "3. The wall's corrugation is drawn with an inner flat on the pinhole; its phase and pitch are to be measured before the closures are cut."])
    return s


def sheet8():
    parts, J = assembly()
    s = Sheet(8, "EXTERNAL POWER PANEL — FACE PLATE FABRICATION", "1:1.25 · pan, flange + hood pieces on Sheet 9", parts, J)
    s.MONO = True
    k, x, y = 0.8, 126, 142
    px, pz, W, H = D.PX, D.PZ, D.PW, D.PH
    v = s.view(x, y, (W + 16) * k, (H + 16) * k, k, px - 8, pz - 8, None, look="far")
    s.title(x + 136, y + 218, "FACE PLATE — FRONT (EXTERIOR)")
    s.text(x + 136, y + 215, "every hole, cutout and stud located X + Y from the datum", fs=6.6, color=C_DIM, ha="center")
    v.see(["face"], fasteners=False, mono=True, lw=1.4)
    a, b, c, d = D.CUT
    v.poly([(a, c), (b, c), (b, d), (a, d)], fc="none", ec="#808080", lw=0.9, ls=(0, (6, 4)))
    v.text(px + W / 2 - 20, pz + H - 9, "WALL CUTOUT (HIDDEN)", color="#707070", style="italic", bg=True)
    v.rect(px - 2, pz - 2, 4, 4, zorder=20)
    rounds, squares = D.openings()
    for cx, cy, q in rounds:
        v.cross(px + cx, pz + cy, q / 2 + 3)
    ((dx, dy, dw, dh),), (nx, ny), (sw, sh) = squares, t.PP_INLET, t.PP_INLET_SCREWS
    ex, ey = t.PP_ESTOP_XY
    m1, m2 = t.PP_MC4_XS
    z1, z2, z3 = t.PP_MC4_ZS
    I, half = D.STUD_IN, t.PV_BUS_MOUNT / 2
    (b1, c1), (b2, c2) = t.PP_PV_BUS
    ox, oy = t.PP_DUPLEX[:2]
    s1, s2 = ox - t.OUTLET_SCREW_PITCH / 2, ox + t.OUTLET_SCREW_PITCH / 2
    low, left, right = y - 2, x - 2, x + (W + 8) * k + 8
    size = lambda q: fmt_mm(round(q, 1))
    for i, (q, at) in enumerate([(I, I), (m1, z1), (m2, z1), (b2, c2 - half), (ex, ey), (s1, oy), (dx, dy), (nx, ny), (s2, oy), (W - I, I)]):
        v.dh(px, px + q, low - 6.4 * (i + 1), size(q), ref=(pz, pz + at), above=False)
    v.dh(px, px + W, low - 71, f"{fmt_mm(W)} OVERALL", ref=pz, above=False, fs=7.4)
    for i, (q, at) in enumerate([(I, I), (c1 - half, b1), (z1, m1), (c2 - half, b2), (z2, m1), (z3, m1), (c1 + half, b1), (c2 + half, b2), (H - I, I)]):
        v.dv(left - 8 * (i + 1), pz, pz + q, size(q), ref=(px, px + at))
    v.dv(left - 82, pz, pz + H, f"{fmt_mm(H)} OVERALL", ref=px, fs=7.4)
    for i, (q, at) in enumerate([(dy, dx + dw), (oy, s2), (ey, ex), (ny, nx + t.AC_BOX_SCREW_PITCH / 2)]):
        v.dv(right + 8 * i, pz, pz + q, size(q), ref=(px + W, px + at), right=True)
    for (ax, ay, aw, ah) in squares:
        v.dh(px + ax, px + ax + aw, v.y + (ay - 10 + 8) * k, fmt_mm(aw), above=False, lbl_bg=True)
        v.dv(v.x + (ax - 12) * k, pz + ay, pz + ay + ah, fmt_mm(ah), lbl_bg=True)
    v.dh(px + nx - sw / 2, px + nx + sw / 2, v.y + (ny - sh / 2 - 4) * k, fmt_mm(sw), above=False, lbl_bg=True)
    box_ = t.AC_BOX_SCREW_PITCH / 2
    v.dh(px + nx - box_, px + nx + box_, v.y + (ny - sh / 2 - 13) * k, fmt_mm(2 * box_), above=False, lbl_bg=True)
    v.dv(v.x + (nx - sw / 2 - 4) * k, pz + ny - sh / 2, pz + ny + sh / 2, fmt_mm(sh), lbl_bg=True)
    v.dh(a, b, y + 207, f"{fmt_mm(b - a)} WALL CUTOUT · {fmt_mm(d - c)} tall", ref=d)
    R = right + 36
    v.lead(px + m1 - D.MC4_HOLE / 2, pz + z3 + 2, x - 4, y + 212, f"6× {fmt_dia(D.MC4_HOLE)} MC4 PANEL HOLE ({fmt_mm(m2 - m1)} pitch)", ha="right")
    v.lead(px + b2 + 2, pz + c2 + half + 2, x + 226, y + 212, f"4× {fmt_dia(t.PV_BUS_BOLT_HOLE)} SOLAR BUSBAR SCREW (M5), {fmt_mm(t.PV_BUS_MOUNT)} apart in each pair")
    v.lead(px + nx + t.PP_INLET_HOLE / 2 - 2, pz + ny + 10, R, y + 178, f"SHORE INLET: {fmt_dia(t.PP_INLET_HOLE)} hole,\n4× {fmt_dia(t.OUTLET_SCREW_TAP)}, tap #6-32")
    v.lead(px + nx + t.AC_BOX_SCREW_PITCH / 2 + 2, pz + ny - 1, R, y + 148, f"2× {fmt_dia(t.PP_BLANK_HOLE)}, countersunk, {fmt_mm(t.AC_BOX_SCREW_PITCH)}\napart: the box behind the inlet")
    v.lead(px + dx + dw, pz + dy + dh - 5, R, y + 118, f"COOLER OUTLET, on its side:\n{fmt_mm(dw)} × {fmt_mm(dh)}")
    v.lead(px + s2 + 1, pz + oy, R, y + 62, f"2× {fmt_dia(t.PP_BLANK_HOLE)}, {fmt_mm(t.OUTLET_SCREW_PITCH)} apart: one pair of\nscrews holds cover, outlet + box")
    v.lead(px + ex, pz + ey + t.ESTOP_HOLE_D / 2, x + 128, y + 126, f"{fmt_dia(t.ESTOP_HOLE_D)} E-STOP\n(22mm mount)", ha="center")
    v.lead(px + W - I + 3, pz + I, R, y + 22, f"4× {fmt_dia(D.STUD_D)} HOOD ROD HOLE (M6) ·\n{fmt_mm(I)} inset TYP")
    v.lead(px - 1.6, pz - 1.6, x - 20, y - 14, "DATUM (0, 0)", ha="right", bbox=S.td.LBL_BG)
    s.notes(["NOTES", f"1. One plate, {fmt_mm(W)} × {fmt_mm(H)} × {fmt_mm(D.FT)} mild steel. Deburr every edge; the gasket faces stay flat and free of weld.",
             "2. Holes are located by their center, rectangular cutouts by their lower-left corner.",
             "3. The four pan walls are welded round the plate's edge (Sheet 9); paint matte black after welding.",
             f"4. Before cutting, get Leviton's drawing of the cover (5981-UCL, about {fmt_mm(round(t.PP_DUPLEX_COVER[0]))} × {fmt_mm(round(t.PP_DUPLEX_COVER[1]))} × {fmt_mm(round(t.PP_DUPLEX_COVER_D))}): it must clear the shore inlet's cover and share the outlet's two screws."])
    return s


def piece(s, x, y, k, key, look, name, up=8, shop=None):
    """One flat piece in true shape with its two overall sizes; x, y is its lower-left corner on the page."""
    p = s.by[key]
    lo, hi = S.K.bounds(p.solid)
    h, sh, u, _, _, _ = S.LOOK[look]
    w, tall = hi[h] - lo[h], hi[u] - lo[u]
    v = s.view(x - 1, y - 1, w * k + 2, tall * k + 2, k, (lo[h] if sh > 0 else hi[h]) - sh / k, lo[u] - 1 / k, None, look=look, shop=shop or key)
    v.see([key], fasteners=False, mono=True, lw=1.2)
    v.dh(lo[h], hi[h], y - 7, fmt_mm(round(w, 1)), ref=lo[u], above=False)
    v.dv(x - 6, lo[u], hi[u], fmt_mm(round(tall, 1)), ref=lo[h] if sh > 0 else hi[h])
    s.text(x, y + tall * k + up, name, fs=6.8, bold=True)
    return v


def sheet9():
    parts, J = assembly()
    plate = next(p for p in EP.fitted("Circuit-E Inverter") if p.name.startswith("Cct E inlet plate"))
    s = Sheet(9, "EXTERNAL POWER PANEL — RECESSED PAN & WALL MOUNT", "PIECES 1:4 · SECTIONS 1:1.67, 1:1", [*parts, *D.blank()[0], plate], J)
    k = 0.25
    W, H = D.PW, D.PH
    ox, oy = 34, 366
    s.title(126, oy + 24, "PANEL A — PAN, FLANGE + HOOD PIECES (CUT LIST), 1:4", fs=8.6)
    a = piece(s, ox, oy - 62, k, "face", "far", f"1) FACE PLATE — {W}×{H}×{fmt_mm(D.FT)}\n   (cutouts: Sheet 8)")
    f = piece(s, ox + 116, oy - 78, k, "flange", "far", f"2) FLANGE — {fmt_mm(D.FT)}, {fmt_mm(D.FL)} wide")
    f.dh(D.CUT[0], D.CUT[1], oy - 78 + 50, f"{fmt_mm(D.CUT[1] - D.CUT[0])} INSIDE", above=False)
    f.dv(ox + 116 + 60, D.CUT[2], D.CUT[3], fmt_mm(D.CUT[3] - D.CUT[2]), right=True)
    piece(s, ox, oy - 106, k, "wall-top", "top", f"3) PAN TOP + BOTTOM (×2), {fmt_mm(D.WT)}")
    v = s.view(ox + 115, oy - 117, 64, 14, k, D.PZ - D.WT - 4, D.SKIN - 4, None, look="far", shop="pan side")
    v.poly([(D.CUT[2], D.SKIN), (D.CUT[3], D.SKIN), (D.CUT[3], D.FACE_Y), (D.CUT[2], D.FACE_Y)], lw=1.2)
    v.dh(D.CUT[2], D.CUT[3], oy - 122, fmt_mm(D.CUT[3] - D.CUT[2]), ref=D.SKIN, above=False)
    v.dv(ox + 110, D.SKIN, D.FACE_Y, fmt_mm(t.PWR_PANEL_BOX_D), ref=D.CUT[2])
    s.text(ox + 116, oy - 97, f"4) PAN SIDE (×2), {fmt_mm(D.WT)}", fs=6.8, bold=True)
    hb = piece(s, ox, oy - 194, k, "hood-back", "far", f"5) HOOD BACK, {fmt_mm(D.HT)}", up=12)
    hb.lead(D.PX + D.STUD_IN + 3, D.PZ + D.PH - D.STUD_IN, ox + 34, oy - 162, f"4× {fmt_dia(D.STUD_D)}, {fmt_mm(D.STUD_IN)} inset", color=C_DIM)
    for q, r, d in D.openings()[0]:
        if d < D.MC4_HOLE:
            a.circle(D.PX + q, D.PZ + r, d / 2, lw=0.9)
        if d == D.STUD_D:
            hb.circle(D.PX + q, D.PZ + r, d / 2, lw=0.9)
    a0, a1, b0, b1, i = D.PX, D.PX + W, D.PZ, D.PZ + H, D.STUD_IN
    for p, q in ((a0, a0 + i), (a0 + i, a1 - i)):
        hb.dh(p, q, oy - 194 + H * k + 4, fmt_mm(q - p), ref=b1, fs=5.4)
    for p, q in ((b0, b0 + i), (b0 + i, b1 - i)):
        hb.dv(ox + W * k + 5, p, q, fmt_mm(q - p), ref=a1, right=True, fs=5.4)
    piece(s, ox, oy - 240, k, "hood-top", "top", f"6) HOOD TOP, {fmt_mm(D.HT)}")
    piece(s, ox + 116, oy - 200, k, "hood-left", "left", f"7) HOOD SIDE (×2), {fmt_mm(D.HT)}")
    slots = piece(s, ox + 162, oy - 200, k, "hood-right", "left", "   the +X one")
    slots.lead(em.PV_FEED_YD, em.MC4_FEED_Z, ox + 190, oy - 176, f"{fmt_dia(t.PV_HOOD_HOLE)} for PV+,\nrubber grommet", color=C_DIM)
    lo, hi = S.K.bounds(s.by["hood-right"].solid)
    slots.dh(lo[1], em.PV_FEED_YD, oy - 200 - 2.5, fmt_mm(round(em.PV_FEED_YD - lo[1], 1)), ref=(lo[2], em.MC4_FEED_Z), above=False, fs=5.4)
    slots.dv(ox + 162 + 27, lo[2], em.MC4_FEED_Z, fmt_mm(round(em.MC4_FEED_Z - lo[2], 1)), ref=em.PV_FEED_YD, right=True, fs=5.4)
    s.text(ox + 116, oy - 220, f"Pan = face plate + 4 walls ({fmt_mm(D.WT)}, {fmt_mm(t.PWR_PANEL_BOX_D)} deep)\nwelded round its EDGE, out to the wall skin; flange\nwelded to the pan mouth. Hood hangs on 4 M6 rods\nthrough the plate; bottom left OPEN.",
           fs=6.4, color=C_DIM)

    q = piece(s, ox + 206, oy - 126, k, plate.key, "top", f"9) CCT E INLET PLATE, {fmt_mm(t.PWR_PANEL_D)}", up=10, shop="inlet plate")
    (cx, _, _), cy = em.ac.FRONT["inverter inlet"][0], t.AC_INVERTER_AT[0]
    for i in (-1, 1):
        q.circle(cx, cy + i * t.AC_BOX_SCREW_PITCH / 2, t.PP_BLANK_HOLE / 2, lw=0.9)
        for j in (-1, 1):
            q.circle(cx + j * t.PP_INLET_SCREWS[1] / 2, cy + i * t.PP_INLET_SCREWS[0] / 2, t.OUTLET_SCREW_TAP / 2, lw=0.9)
    (la, lb, _), (ha, hb_, _) = S.K.bounds(plate.solid)
    q.cl(la, cy, ha, cy)
    q.cl(cx, lb, cx, hb_)
    q.dh(cx - t.PP_INLET_SCREWS[1] / 2, cx + t.PP_INLET_SCREWS[1] / 2, oy - 126 + (hb_ - lb) * k + 4, fmt_mm(t.PP_INLET_SCREWS[1]), ref=cy + t.PP_INLET_SCREWS[0] / 2, fs=5.4)
    for line, p in ((5, t.PP_INLET_SCREWS[0]), (12, t.AC_BOX_SCREW_PITCH)):
        q.dv(ox + 206 + (ha - la) * k + line, cy - p / 2, cy + p / 2, fmt_mm(p), ref=cx, right=True, fs=5.4)
    s.text(ox + 192, oy - 140, f"{fmt_dia(t.PP_INLET_HOLE)} hole; 4× {fmt_dia(t.OUTLET_SCREW_TAP)}, tap\n#6-32, {fmt_mm(t.PP_INLET_SCREWS[0])} × {fmt_mm(t.PP_INLET_SCREWS[1])};\n2× {fmt_dia(t.PP_BLANK_HOLE)}, {fmt_mm(t.AC_BOX_SCREW_PITCH)} apart;\nall centered", fs=6.2, color=C_DIM)
    p = piece(s, ox + 200, oy - 242, k, "blank", "far", f"8) TRAVEL PLATE, {fmt_mm(t.PP_BLANK_T)}")
    for q in (-1, 1):
        p.circle(em.OUTLET_X + q * t.OUTLET_SCREW_PITCH / 2, em.OUTLET_Z, t.PP_BLANK_HOLE / 2, lw=0.9)
    (la, _, lb), (ha, _, hb_) = S.K.bounds(s.by["blank"].solid)
    p.cl(la, em.OUTLET_Z, ha, em.OUTLET_Z)
    p.cl(em.OUTLET_X, lb, em.OUTLET_X, hb_)
    p.dh(em.OUTLET_X - t.OUTLET_SCREW_PITCH / 2, em.OUTLET_X + t.OUTLET_SCREW_PITCH / 2, oy - 242 + 12, fmt_mm(t.OUTLET_SCREW_PITCH), above=False, fs=5.4, shift=5.5)
    p.lead(em.OUTLET_X - t.OUTLET_SCREW_PITCH / 2, em.OUTLET_Z - 3, ox + 184, oy - 254, f"2× {fmt_dia(t.PP_BLANK_HOLE)}, {fmt_mm(t.OUTLET_SCREW_PITCH)} apart", color=C_DIM, ha="right")
    x, y, kb, zs = 280, 262, 0.6, D.PZ + D.STUD_IN
    v = s.view(x, y, 268, 122, kb, D.RIM[0] - 20, D.SKIN - 20, None, look="top")
    s.title(x + 134, oy + 24, "PANEL B — PAN THROUGH THE WALL (plan section, 1:1.67)", fs=8.6)
    s.text(x + 134, oy + 21, f"horizontal cut through the lower hood rods (Z{fmt_num(zs)}), looking down; the closures of the bottom run stand below the plane", fs=6.2, color=C_DIM, ha="center")
    v.see(["closure-bottom"], fasteners=False)
    v.cut(zs, [p.key for p in parts if p.key.startswith(("face", "wall-", "flange", "hood", "hull", "stud"))], fasteners=False)
    v.text(D.PX + 8, FAR_Y + 34, "INTERIOR", bold=True, color=C_DIM, ha="left")
    v.text(D.PX + 218, -22, "EXTERIOR", bold=True, color=C_DIM)
    c0 = t.CONTAINER_FLAT_X - ((t.CONTAINER_FLAT_X - D.PX - 40) // t.CONTAINER_CORR_PITCH) * t.CONTAINER_CORR_PITCH   # the first valley inside the pan
    crest, web = t.CONTAINER_CORR_CREST, t.CONTAINER_CORR_WEB
    v.lead(c0 + 2, -14, x + 60, y - 14, f"VALLEY CLOSURE (beyond): {fmt_mm(D.CLOSURE)} plate cut to the valley\nprofile, welded in at the flange's top + bottom edges;\nSikaflex-1a at the toes")
    v.lead(D.RIM[0] + 14, D.SKIN - 1.5, x + 4, y - 14, f"{fmt_mm(D.FL)} FLANGE on the\ncrests, fillet-welded")
    v.lead(D.RIM[1] - 12, D.SKIN - 1.5, x + 186, y - 14, "this side run stands over a valley:\nclose its edge with a flat strip")
    v.lead(D.CUT[1] - 1.5, -6, x + 170, y + 40, f"PAN WALL {fmt_mm(D.WT)} through the wall\ncutout ({fmt_mm(t.PWR_PANEL_BOX_D)}: skin → face plate)", ha="right", bbox=S.td.LBL_BG)
    v.lead(D.PX + 90, D.FACE_Y + 1.5, x + 84, y + 70, f"FACE PLATE — {fmt_mm(D.FACE_Y)} inside the wall's interior face", bbox=S.td.LBL_BG)
    v.lead(D.PX + 110, FAR_Y - 0.7, x + 96, y + 108, f"COVER HOOD {fmt_mm(D.HT)}", bbox=S.td.LBL_BG)
    v.lead(D.PX + D.PW - D.STUD_IN - 3, 66, x + 196, y + 54, f"HOOD ROD M6 × {fmt_mm(t.PWR_HOOD_ROD_L)}: cap nut + sealing washer\noutside; washer + nyloc at plate and hood", ha="right", bbox=S.td.LBL_BG)
    v.lead(c0 - crest / 2 - web * 0.72, -21, x + 14, y + 62, f"CORRUGATED\nWALL: crest {fmt_num(crest)} ·\nweb {fmt_num(web)} ·\nvalley {fmt_mm(t.CONTAINER_CORR_VALLEY)}\n(depth {fmt_mm(t.CONTAINER_CORRUGATION_DEPTH)},\nto scale)", ha="center")
    v.dh(*D.CUT[:2], y - 4, f"{fmt_mm(D.CUT[1] - D.CUT[0])} WALL CUTOUT", ref=D.SKIN, above=False, lbl_bg=True)
    xx, yy = 366, 128
    d = s.view(xx, yy, 106, 92, 1, D.SKIN - 20, D.RIM[2] - 12, None, look="left")
    s.title(xx + 50, yy + 100, "PANEL C — THE LOWER EDGE, VERTICAL SECTION (1:1)", fs=8.6)
    s.text(xx + 50, yy + 97, f"in a valley of the wall (X{fmt_num(c0)}), looking toward the cargo doors", fs=6.2, color=C_DIM, ha="center")
    d.cut(c0, [p.key for p in s.parts if p.key.startswith(("face", "wall-", "flange", "hood", "hull", "closure"))], fasteners=False)
    d.lead(D.SKIN - 1.5, D.RIM[2] + 24, xx - 12, yy + 62, "flange, welded to\nthe pan wall", ha="right")
    d.lead(-16, D.RIM[2] + 1.5, xx - 12, yy + 10, "closure in the valley,\nwelded all round +\nSikaflex-1a bead", ha="right")
    d.lead(-0.8, D.RIM[2] + 10, xx + 104, yy + 16, "wall sheet, cut off\nat the opening")
    d.lead(D.SKIN + 38, D.PZ - 1.5, xx + 104, yy + 38, "pan bottom wall, welded\nto the plate and the flange")
    d.lead(D.FACE_Y + 1.5, D.PZ + 30, xx + 104, yy + 66, "face plate")
    d.dv(xx + 8, D.RIM[2], D.CUT[2], fmt_mm(D.FL), ref=D.SKIN)
    d.dh(D.SKIN, D.FACE_Y, yy - 6, f"{fmt_mm(t.PWR_PANEL_BOX_D)} recess", ref=(D.RIM[2], D.PZ), above=False)
    s.notes(["GENERAL TOLERANCES (unless noted)",
             "Linear ±0.5mm · hole positions ±0.4mm · deburr all cut edges.",
             f"Material: mild steel — {fmt_mm(D.FT)} face plate, {fmt_mm(D.WT)} pan walls + flange, {fmt_mm(D.HT)} hood; pan welds continuous.",
             f"Recess: the face plate sits {fmt_mm(D.FACE_Y)} inside the room; the deepest device ({fmt_mm(t.PWR_PANEL_PROUD)}) stops {fmt_mm(t.PWR_PANEL_SKIN_CLR)} inside the wall skin (ISO envelope).",
             "Finish: matte-black, LIGHT-TIGHT inside and out (pinhole camera: any leak fogs the print); paint the exterior to match.",
             f"Travel plate (8): goes on in place of the cooler outlet's cover for transport, on the outlet's own two screws. Stick {fmt_stock(t.PP_BLANK_FOAM_W)}-wide strips of the {fmt_mm(round(t.PP_BLANK_FOAM_T))} EPDM foam round its edge and one across each end of the outlet's strap; tighten until the foam is about {fmt_mm(t.PP_BLANK_GAP)} thick."],
            ["WALL",
             f"Cut a {fmt_mm(D.CUT[1] - D.CUT[0])} × {fmt_mm(D.CUT[3] - D.CUT[2])} opening. Weld the flange to the crests; weld a {fmt_mm(D.CLOSURE)} steel closure, cut to the measured corrugation profile, into every valley the flange's top and bottom runs bridge, at the flange edge; run a Sikaflex-1a bead along every weld toe: water- AND light-tight, all steel.",
             "Where a side run of the flange stands over a valley instead of a crest, as the one toward the sealed end does here, close that edge the same way with a flat strip.",
             "Every device is gasketed to the face plate with an opaque light-baffle behind its cavity; the hood closes the back."])
    return s


SHEETS = {"electrical-sheet6.png": sheet6, "electrical-sheet8.png": sheet8, "electrical-sheet9.png": sheet9}
