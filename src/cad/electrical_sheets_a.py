# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_a.py — electrical Sheets 4 and 5: pump power on the corridor panel, and the main panel's layout."""
import functools

import electrical_def as D
import electrical_parts as EP
import corridor_at as cp
import electrical_at as em
import ibc_def as I
import sheet as S
import tbs_constants as t
import vent_sheets as VS
from tbs_drawing import fmt_dia
import water_parts as WP
import waterpanel_def as W
import waterpanel_sheets as WS
from electrical_sheets_b import Sheet
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_mm, fmt_num

PLYC, GREY, RED, CC = "#7A5A20", "#5A6066", "#B02A1E", em.CCT["C1"][0]
LUG = "#1F7A1F"


@functools.lru_cache(1)
def corridor():
    """The corridor boards, the pumps and everything on circuit C; pipes and valves left out."""
    parts, J = W.corridor()
    keep = ("Pump P-", "ACC-01 Acc", "ACC-01 head", "ACC-01 band", "S-0", "Cct C feed", "Cct C P-", "Cct C branch P-01", "Cct C branch P-02", "12V dist")
    seen, got = set(), []
    for p in WP.corridor_fit():
        spot = (p.name, tuple(round(q) for e in S.K.bounds(p.solid) for q in e))
        if p.name.startswith(keep) and spot not in seen:
            seen.add(spot)
            got.append(p)
    frame = [p for p in I.build(with_arms=False)[0] if p.key.startswith(("up-", "rail-", "sub"))]
    return [*parts, *got, *frame], J


def sheet4():
    parts, J = corridor()
    s = Sheet(4, "PUMP POWER — CIRCUIT C1 (CORRIDOR), SCALE ELEVATIONS", "1:7.5", parts, J)
    k, y, tall = 1 / 7.5, 74, 2430 / 7.5
    left = cp.YD_FAR + 31
    x = 96
    v = s.view(x, y, 48, tall, k, left, -12, None, look="right")
    s.title(x + 24, y + tall + 8, "FRONT ELEVATION (1:7.5)")
    s.text(x + 24, y + tall + 5.5, "from the walkway, looking into the corridor (+X)", fs=6.2, color=C_DIM, ha="center")
    v.see(past=4726, skip=("up-nf", "up-ff", "strap", "sub"), depth=420, fasteners=False)
    pumps = (("P-01", "P-01", "Blue supply"), ("P-02", "P-02", "Brown recycle"), ("P-05", "P-05", "Brown drain"), ("P-03", "P-03", "Waste drain"))
    zs = {n: cp.PSTACK[WS.SHOWN[n]] + cp.PVB_H / 2 for n, _, _ in pumps}
    for n, _, _ in pumps:
        v.text(cp.CTR_Y + (13 if n in ("P-03", "P-05") else 0), zs[n], n, fs=7.4, bold=True, bg=True)
    v.text(cp.CTR_Y, cp.ACC_Z0 + 60, "ACC-01", fs=6.4, bold=True, bg=True)
    names = {n: q for n, _, q in pumps}
    WS.column(v, x - 6, [
        (1230, 2150, f"REAR PANEL — {fmt_mm(W.E)} ply\n{fmt_mm(cp.YW_CUT)} × {fmt_mm(cp.PH_CUT)}, face X={fmt_num(cp.BACK_X)}", PLYC),
        (1222, 2050, "12V DIST. BLOCK on\nthe rear panel's face", C_OUT),
        *((1232, zs[n], f"{n}: {names[n]}", GREY) for n in zs),
        (1246, 460, "ACC-01: passive accumulator,\nunpowered", GREY),
        (cp.CTR_Y + 60, 345, f"PUMP SHIRT — {fmt_mm(W.E)} ply\n{fmt_mm(cp.YW_CUT)} × {fmt_mm(t.CPANEL_SHIRT_H)}, face X={fmt_num(cp.SHIRT_X)}\n(the pump cables run in the {fmt_mm(cp.BACK_X - cp.SHIRT_X - W.E)}\nchase behind it)", PLYC),
        (1290, 1210, "deep-box frame upright", GREY)], ha="right")
    WS.column(v, x + 54, [
        (1180, 2330, "CIRCUIT C1 · 14 AWG · 15A, switched at\nthe EP 2-pole master switch, via the\nceiling trunk", CC),
        (1108, 1812, "S-03: P-03 drain switch\n(near-upper side board,\nbeside BV-07)", C_OUT),
        (1108, 1425, "S-05: P-05 drain switch\n(near-upper side board,\nbeside BV-02)", C_OUT),
        (cp.YD_NEAR + 9, 1600, "near-upper side\nboard, edge-on", PLYC)])
    x2, x0 = 300, 4715
    w = s.view(x2, y, 62, tall, k, x0, -12, None, look="far")
    s.title(x2 + 31, y + tall + 8, "SIDE ELEVATION (1:7.5)")
    s.text(x2 + 31, y + tall + 5.5, "looking away from the pinhole wall (+Yd), near side boards taken off", fs=6.2, color=C_DIM, ha="center")
    w.see(past=1040, skip=("up-", "strap", "board-n", "brk-", "rail-", "sub", "spine", "mouth", "board-f"), depth=230, fasteners=False)
    w.hidden("board-n", color=PLYC)
    for n in zs:
        w.text(5003, zs[n], n, fs=7.4, bold=True, bg=True)
    w.text(5003, cp.ACC_Z0 + 60, "ACC-01", fs=6.4, bold=True, bg=True)
    L, R = x2 - 6, x2 + 72
    WS.column(w, L, [
        (4812, 1812, "S-03 SWITCH BOX:\nline in, load out\nthrough its two glands", C_OUT),
        (4812, 1425, "S-05 SWITCH BOX", C_OUT),
        (4830, 1290, "14 AWG load to P-05", CC),
        (4833, 1700, "14 AWG line to S-03", CC),
        (4728, 1560, "near side boards\n(dashed)", PLYC)], ha="right")
    WS.column(w, R, [
        (5099, 2300, "Cct C1 feed, down from\nthe ceiling trunk", CC),
        (5123, 2050, "12V DIST. BLOCK", C_OUT),
        (5103, 1640, "14 AWG, one cable per pump:\ndown the chase behind the\nshirt, into each pump's back", CC),
        (5100, 1030, "into P-02", CC),
        (5100, 707, "into P-01", CC),
        (5135, 1300, "REAR PANEL (edge-on)", PLYC),
        (5078, 420, "PUMP SHIRT (edge-on)", PLYC)])
    w.dh(cp.SHIRT_X + W.E, cp.BACK_X, y - 7, f"{fmt_mm(cp.BACK_X - cp.SHIRT_X - W.E)} chase", ref=cp.SHIRT_Z0, above=False)
    p = s.view(446, y + 200, 96, 62, 0.25, 4740, 1035, None, look="top")
    s.title(490, y + 270, "PLAN AT S-03 (1:4)")
    s.text(490, y + 267.5, "cut at Z1812, looking down", fs=6.2, color=C_DIM, ha="center")
    p.see(past=1812, depth=260, skip=("up-", "strap", "rail-", "sub", "spine", "mouth", "ACC"), fasteners=False, faint=True)
    p.cut(1812, fasteners=False, only=[q.key for q in parts if q.key.startswith(("rear", "shirt", "block", "board-n", "S-03", "Pump P-03", "Cct C"))])
    p.lead(4850, 1110, 452, y + 186, "S-03 on the near\nside board", color=C_OUT)
    p.lead(5005, 1181, 480, y + 272 - 11, "P-03", color=GREY, bbox=S.td.LBL_BG)
    p.lead(5103, 1190, 516, y + 186, "Cct C lines in\nthe chase", color=CC)
    s.notes(["CIRCUIT C1 — PUMP POWER",
             "The 14 AWG / 15A Circuit-C feed is switched at the MASTER pump switch on the EP (Sheet 5), runs the ceiling trunk down onto the 12V distribution block on the rear panel, then a 14 AWG marine bus down the shirt chase to each pump.",
             "The four pumps stack in a single column (bottom→top: ACC-01, P-01, P-02, P-05, P-03); P-04 (Tray drain) is on its own C2 feed (pole 2) to the pinhole-wall filter skid. C1 and C2 share one 4-core cable; C2's two cores leave it in the ceiling trunk above P-04.",
             f"The EP master switch is the circuit cutoff; the drain pumps also have local switches S-05 / S-03 (IP68 toggles in sealed boxes on the near-upper side board) so they stay off during a wash. C1 runs one pump at a time ({t.PUMP_DRAW_A}A) on its 15A fuse; C2 carries P-04 alone.",
             "Wet zone: sealed, above the spill line. See Plumbing Report §2.2 / Electrical §7.3. Pipes, valves and the frame's front uprights are left out here: Plumbing Panel Sheet 1."],
            ["12V DIST. BLOCK",
             "The switched Circuit-C feed lands here. The MASTER pump switch (one manual cutoff for the whole circuit) is on the EP: see Sheet 5.",
             "P-01 / P-02 run on their internal pressure switches; the spray selector BV-05 picks which one delivers. The drain pumps P-05 / P-03 are switched locally (S-05 / S-03), ON only for a pump-out.",
             "14 AWG marine-duplex branches: the bus drops down the chase behind the shirt and taps straight into each pump's back; the P-05 / P-03 leads loop out through the shirt to their switch."])
    return s


@functools.lru_cache(1)
def board():
    """The panel with everything mounted on it and every lead that reaches it."""
    parts, J = D.panel()
    return [*parts, *EP.board()], [*J, *EP.trunk_screws()]


FUSES = (("A", "Vent fan, exhaust", "10A", "12 AWG", t.FAN_DRAW_W), ("B", "Vent fan, intake", "10A", "12 AWG", t.FAN_DRAW_W), ("C1", "Corridor pumps", "15A", "14 AWG", t.PUMP_DRAW_W),
         ("C2", "Tray-drain P-04", "10A", "14 AWG", t.PUMP_DRAW_W), ("D", "Safelight", "5A", "12 AWG", t.SAFELIGHT_W), ("E", "Evap cooler (inv.)", "40A", "8 AWG", t.EVAP_COOLER_W_BUS),
         ("F", "White LED strip ×4", "15A", "12 AWG", t.WHITE_LIGHT_W))
BATTERY_FUSES = (("5005", "MPPT charge line", "60A", "6 AWG"), ("5045", "Shore charger", "20A", "factory"), ("5045", "Contactor supply", "10A", "its own"), ("5045", "E-stops", "2A", "14 AWG"))


def labels(v, big):
    """Names on the devices themselves; `big`: the ones only the enlarged view has room for."""
    X = t.EP_X
    if big:
        for n, dx, what in ((1, t.EP_MAIN_DX, "MAIN DISC."), (2, t.PV_DISC_DX, "PV DISC."), (3, em.INV_DISC_CX - X, "CCT E"), (4, em.MSW_X - X, "PUMPS")):
            v.text(X + dx, t.EP_DISC_Z + 47, str(n), fs=8.4, bold=True, bg=True)
            v.text(X + dx, t.EP_DISC_Z - 45, what, fs=6.4, bold=True, color=RED, bg=True)
    v.text(t.MPPT_XC, t.MPPT_Z + t.MPPT_H / 2, "MPPT 100/50", bold=True, bg=True, fs=6.4)
    if not big:
        v.text(t.FAN_SW_AT[0], t.FAN_SW_AT[1] - 45, "FAN A · FAN B", bold=True, bg=True, fs=5)
        for x, z, q in ((t.BA_X + t.BA_PACK_W / 2, t.BA_H_LO + 170, "BAT 1"), (t.BA_X + t.BA_PACK_W / 2, t.BA_STACK_Z2 + 165, "BAT 2\n(opt.)"),
                        (t.INVERTER_X + t.INVERTER_W / 2, t.INVERTER_Z + 110, "INVERTER\n12→120V\n(terminals up)"), (t.CONTACTOR_X + t.CONTACTOR_W / 2, t.EP_POST_Z + 66, "CONT."),
                        (t.EP_X + 24, t.AC_CHARGER_AT[1], "120V\nOUT"), (t.EP_X + t.EP_COL_W - 41, t.AC_INVERTER_AT[1] + 38, "120V\nIN")):
            v.text(x, z, q, fs=6, bold=True, bg=True)
        for x, z, r in [(*q, t.M5_WASHER_OD / 2) for q in t.INV_SCREWS] + [(*q, t.SMS14_HEAD_D / 2) for q in t.MPPT_SCREWS]:
            v.circle(x, z, r, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=20)


def sheet5():
    parts, J = board()
    s = Sheet(5, "MAIN PANEL — LAYOUT, FEED AND FUSE SCHEDULE", "ELEVATION + SECTION 1:6 · ENLARGED 1:2.2 · DETAILS 1:1", parts, J)
    y, k, top = 66, 1 / 6, t.EP_LIP_TOP_R + 14
    x, tall = 62, (top - D.Z0 + 14) / 6
    left = D.X1 + 12
    v = s.view(x, y, 448 * k, tall, k, left, D.Z0 - 14, None, look="near")
    s.title(x + 37, y + 312, "EP PANEL — FRONT ELEVATION (1:6)")
    s.text(x + 37, y + 309, "from inside, facing the pinhole wall", fs=6.2, color=C_DIM, ha="center")
    v.see(glass=EP.COVERS)
    v.hidden("box", color="#4A6A86")
    v.hidden("Battery 2", color="#5A48B0")
    labels(v, False)
    L = x - 5
    WS.column(v, L, [
        (t.EP_RISER_X, top - 6, "40×25 PVC riser trunk,\nbehind the MPPT, then up\nthe wall → ceiling: Cct\nA, B, C, D, F", GREY),
        (t.FAN_CONV_X["A"] + 70, t.FAN_CONV_Z + 20, "fan converters A and B and\ntheir 10A output fuses, on\ntheir own cross-member\n(Sheet 11)", GREY),
        (D.X1 - 5, 1300, "18mm side lip", PLYC),
        (D.ESTOP[0], D.ESTOP[1], "interior E-stop\non its steel plate", RED),
        (em.FUSE4_X0 + 90, em.FUSE4_Z0 + 25, "Blue Sea 5045: shore\n20A, contactor 10A,\nE-stops 2A", GREY),
        (em.CHG_FUSE_XC, em.CHG_FUSE_Z0 + 30, "60A 5005,\nMPPT charge line", GREY),
        (em.wire_points("battery -")[-2][0], 850, "battery − 2/0", C_OUT),
        (em.INV_FUSE_X0 + 20, 780, "40A ANL 5005,\nCct E", "#127A66"),
        (D.X1 - D.T18 / 2, t.EP_FASCIA_SCREW_Z[0], "fascia screws, #8 × 2in:\n2 here, 2 through the\nsplash wall", GREY),
        (2200, 668, "Cct E − return,\n8 AWG", "#127A66"),
        (*t.INV_SCREWS[3], "#6 × 5/8in screw +\nM5 washer, each foot", GREY)], ha="right", fs=6)
    v.lead(t.SHORE_CHG_X + 30, 838, x + 80, y + (838 - D.Z0 + 14) * k, "shore\ncharger", color=GREY, fs=6)
    v.dv(x - 45, D.Z0, t.EP_LIP_TOP_R, fmt_mm(t.EP_LIP_TOP_R - D.Z0), ref=D.X1)
    v.dh(D.X0, D.X1, y - 13, f"{fmt_mm(D.X1 - D.X0)} BACKBOARD", ref=D.Z0, above=False)
    v.dh(t.EP_X, t.EP_X + t.EP_COL_W, y - 6, f"{fmt_mm(t.EP_COL_W)}", ref=D.Z0, above=False)

    xs, cx = 156, D.ESTOP[0]
    w = s.view(xs, y, 280 * k, tall, k, -34, D.Z0 - 14, None, look="left")
    s.title(xs + 24, y + 312, "SECTION (1:6)")
    s.text(xs + 24, y + 309, f"X{fmt_num(cx)}, looking toward\nthe cargo doors", fs=6.2, color=C_DIM, ha="center", linespacing=1.1)
    w.see(past=cx, depth=240, fasteners=False, faint=True, glass=EP.COVERS)
    w.cut(cx, fasteners=False)
    w.dh(0, D.FACE, y - 6, fmt_mm(D.FACE), ref=D.Z0, above=False)
    w.dh(0, em.EP_SPLASH_D, y - 13, f"{fmt_mm(em.EP_SPLASH_D)} splash lip", ref=D.Z0, above=False)
    r = xs + 49
    WS.column(w, r, [
        (D.FACE + 20, t.FAN_CONV_Z + 60, "fan converter\nB beyond", GREY),
        (D.FACE - 6, t.FAN_XM_Z0 + 20, "fan converter\ncross-member", PLYC),
        (D.FACE - 6, 1420, "MPPT cross-\nmember", PLYC),
        (t.IP65_ENCL_YD + t.IP65_ENCL_D, 1260, "IP65 box", GREY),
        (D.FACE - 6, 980, "fascia", PLYC),
        (150 + t.EP_FACE_YD, D.ESTOP[1] + 4, "E-stop", RED),
        (t.EP_FACE_YD + t.INVERTER_D, 330, "inverter", GREY),
        (em.EP_SPLASH_D - 25, 700, "splash lip\nbeyond", PLYC),
        (t.EP_FACE_YD + 20, t.EP_POST_Z + 60, "contactor", RED)], fs=6)

    k2, x2, z0, y2 = 1 / 2.2, 296, 1026, 118
    d = s.view(x2, y2, 440 * k2, 548 * k2, k2, D.X1 + 8, z0, None, look="near")
    s.title(x2 + 100, y + 312, "FUSE GEAR, ENCLOSURE DOOR + 5026 COVER OFF (1:2.2)")
    s.text(x2 + 100, y + 309, "the box is dashed; leads as they run", fs=6.2, color=C_DIM, ha="center")
    d.see()
    d.hidden("box", color="#4A6A86")
    labels(d, True)
    for tag, q in (("+", "+"), ("-", "−")):
        d.text(em.BUS_AT[tag][0], em.BUS_Z0 + 78, q, fs=9, bold=True, bg=True)
    d.text(em.RM_X0 + t.RELAY_MOD_W / 2, em.RM_Z0 + t.RELAY_MOD_H / 2, "RELAYS D·F", fs=6, bold=True, bg=True)
    for c in t.FUSEBLK_SLOT:
        fx, _, fz = em.FUSE_POS[c]
        d.tag(fx, fz + (13 if t.FUSEBLK_SLOT[c] % 2 else -12), c, fs=5.4)
    WS.column(d, x2 - 6, [
        (em.RM_X0 + 60, em.RM_TOP + 14, "Relays D·F: one tab each,\n#6 × 5/8in screw + M5\nwasher (Detail 2)", GREY),
        (D.X1 - 5, 1400, "side lip, 18mm", PLYC),
        (2090, 1355, f"IP65 enclosure (DC\nterminals) {t.IP65_ENCL_W}×{fmt_num(t.IP65_ENCL_H)}×{fmt_mm(t.IP65_ENCL_D)}\nstainless", GREY),
        (em.wire_points("inverter ground")[-2][0], 1290, "inverter ground,\n10 AWG green", LUG),
        (em.PV_DROP_X, 1220, "PV+ in, 10 AWG", em.C_PV_POS),
        (em.BUS_AT["+"][0], 1225, "+ / − busbars (2301 /\n2303), upright (Detail 1)", RED),
        (D.X1 - 30, 1130, "fascia, 18mm", PLYC)], ha="right", fs=6)
    WS.column(d, x2 + 206, [
        (1860, 1520, "MPPT on its\ncross-member; the\nWireBox-M covers\nits terminals", GREY),
        (em.EP_GLANDS["B +"][2], t.IP65_ENCL_Z0 + t.IP65_ENCL_H + 10, f"{sum(g[0] == 'top' for g in em.EP_GLANDS.values())} glands in the top, one\nper cable (Sheet 10)", C_OUT),
        (em._FBLK_X0 + 4, 1240, f"Blue Sea 5026, cover off:\n− bus (12 screws + stud) ·\n12 ATO slots ({len(t.FUSEBLK_SLOT)} used) ·\n2× + stud", GREY),
        (em.FUSE_POS["C1"][0], 1166, f"C1·C2; {sum(g[0] == 'floor' for g in em.EP_GLANDS.values())} glands in\nthe floor (Sheet 10)", CC),
        (em.MSW_X + 20, 1112, "fascia switch row in\nstart-up order: 1 main ·\n2 PV · 3 Cct-E · 4 pumps\n(shut down 4→1)", RED)], fs=6)

    s.table(x2 - 40, 107, [0, 14, 60, 80, 102], ["POS", "CIRCUIT", "FUSE", "WIRE", "LOAD"], [[a, b, c, e, f"{q:g} W"] for a, b, c, e, q in FUSES] + [[*q, ""] for q in BATTERY_FUSES], pitch=4.8, fs=6.2, w=120)
    s.text(x2 - 40, 110.5, "FUSE SCHEDULE", fs=7.4, bold=True, va="bottom")
    px, pz = em.BUS_AT["+"][0], em.BUS_Z0 + t.BUSBAR_HOLE_INSET
    q = s.view(456, 69, 45, 32, 1, 6 + t.EP_FACE_YD, pz - 16, None, look="left")
    s.text(474, 106, "DETAIL 1 — BUSBAR SCREW (1:1)", fs=6.6, bold=True, ha="center")
    q.cut(px, [p.key for p in parts if p.key.startswith(("plate", "bus-spacer", "Busbar (+)"))], fasteners=False)
    VS.pins(q, "Busbar (+) screw")
    q.lead(t.IP65_PLATE_YD + t.BUSBAR_POS_SPACER + 4, pz + 10, 507, 97, "busbar base", fs=6)
    q.lead(t.IP65_PLATE_YD + 10, pz + 5, 507, 91, f"spacer {fmt_mm(t.BUSBAR_POS_SPACER)}", fs=6)
    q.lead(t.IP65_PLATE_YD - 1, pz - 12, 507, 73, f"removable back\nplate {fmt_mm(t.IP65_PLATE_T)}", fs=6)
    q.lead(t.IP65_PLATE_YD + t.BUSBAR_POS_SPACER + t.BUSBAR_FLANGE_T + 2, pz, 507, 82, f"M5×{t.BUSBAR_SCREW_L_POS} zinc pan\nhead ((−) bar:\n×{t.BUSBAR_SCREW_L}, no spacer)", fs=6)
    rx, rz = em.RM_X0 + t.RELAY_CX[0], em.RM_TOP + t.RELAY_TAB_L - t.RELAY_TAB_HOLE_IN
    q = s.view(384, 70, 36, 30, 1, 80 + t.EP_FACE_YD, rz - 19, None, look="left")
    s.text(402, 106, "DETAIL 2 — RELAY TAB (1:1)", fs=6.6, bold=True, ha="center")
    q.cut(rx, [p.key for p in parts if p.key.startswith(("cross", "Relay F mounting", "Relay block", "packer-F"))], fasteners=False)
    VS.pins(q, "Relay tab screw")
    q.lead(103 + t.EP_FACE_YD, rz - 4.5, 425, 79, f"{t.RELAY_PACKER_N} M5 washers\npack it out", fs=6)
    q.lead(108 + t.EP_FACE_YD, rz + 1, 425, 93, "#6 × 5/8in screw,\nM5 washer", fs=6)
    s.notes(["NOTES",
             "· Feed: 200A MRBF main fuse on the battery + post → contactor → main disconnect (Blue Sea m-Series) → (+) busbar → fuse block.",
             f"· Circuits A/B: each fan runs from its own converter, set to {t.FAN_SUPPLY_V}V, with a 10A fuse before and after it; switches FAN A and FAN B sit in the fascia below switch 4 (Sheet 11).",
             "· Circuits C1/C2 are switched at the on-panel 2-POLE MASTER PUMP SWITCH (one throw kills both) before they leave for the pumps (Sheet 4).",
             "· Charge: the MPPT and the shore charger join the battery on the contactor's battery stud, each through its own fuse there (60A 5005, 20A in the 5045), so switch 1 and the E-stops do not stop them. The 6 AWG link from the stud to the 5005 and the feed on to the 5045 run in a sleeve.",
             "· E-stops: two push-to-make contacts side by side (Sheet 7), 14 AWG marine duplex. Label beside each button: battery fire: switch 2 off and shore cord out.",
             "· Cct E: 6006 disconnect (3rd in the row) + 40A 5005 ANL below the fascia → inverter, 8 AWG.",
             "· 120V: the shore charger plugs into its own outlet box on the near side lip; the inverter's whole 2ft cord plugs up into an inlet box on the other lip, open at the bottom. 14/2 UF-B between the boxes, ground on every device.",
             f"· Backboard on the wall's inner flats: {len(t.EP_STUDS)}× M6 × 30 CD weld studs (X{t.EP_STUDS[0][0]}: Z{', '.join(str(z) for x, z in t.EP_STUDS if x == t.EP_STUDS[0][0])}; X{t.EP_STUDS[-1][0]}: Z{', '.join(str(z) for x, z in t.EP_STUDS if x == t.EP_STUDS[-1][0])}), {fmt_dia(t.WALL_STUD_HOLE_D)} board holes, Ø18 washer + nyloc each.",
             f"· Side lips: {len(t.EP_LIP_SCREW_Z)}× #8 × 2in each, from the board's back into the lip's edge, Z{fmt_num(t.EP_LIP_SCREW_Z[0])} up at {fmt_mm(t.EP_LIP_SCREW_Z[1] - t.EP_LIP_SCREW_Z[0])}, but the far lip's third at Z{fmt_num(t.EP_LIP_SCREW_Z_R[t.EP_LIP_SCREW_LOW[0]])}; drive them before the board is hung.",
             f"· Cross-members: {len(em.ep_clips())} clips behind the MPPT's, at Z{t.EP_XM_CLIP_Z[0]} and {t.EP_XM_CLIP_Z[1]}, and {len(em.fan_xm_clips())} behind the fan converters' (Z{t.FAN_XM_CLIP_Z['right'][0]} both sides, Z{t.FAN_XM_CLIP_Z['right'][1]} far side), 1 × 1 × 3/16in angle × {fmt_mm(t.EP_CLIP_L)}; #14 × 3/4in through the steel into the ply, 2 to the lip + 1 to the cross-member.",
             f"· Battery shelf on two angles of the same stock: {fmt_mm(t.BA_SHELF_SIDE[1])} on the side lip, {fmt_mm(t.BA_SHELF_BACK[1])} on the backboard; #14 × 3/4in, 10 in all. The backboard is notched over the walkway cantilever's wall plate."],
            ["MOUNTING",
             "· Inverter: 4 #6 × 5/8in + M5 washers into the backboard, 166 × 166mm centers. MPPT: 4 #14 × 3/4in through its slots and its aluminum sheet into the cross-member (Sheet 11); mark the holes from the unit.",
             f"· Inside the IP65 box everything mounts on its removable back plate, nothing through the box wall: each busbar by 2 zinc M5 pan heads (Detail 1) through its #10 holes ({fmt_mm(t.BUSBAR_HOLE_PITCH)} c/c) and the plate, M5 washer + nyloc behind.",
             f"· Both cross-members seat {fmt_mm(D.REBATE)} into each side lip; the fascia laps the far lip and butts against the splash wall on 4 #8 × 2in screws (Sheet 10); the interior E-stop's plate takes 4× #6 × 5/8in screws into the fascia round its window.",
             f"· Battery straps: one 1in cam-buckle strap round each pack at Z{' and '.join(fmt_num(z) for z in t.BA_STRAP_Z)}, through 2 slots in the backboard (X{fmt_num(t.BA_STRAP_SLOTS[0][0])}–{fmt_num(t.BA_STRAP_SLOTS[0][1])} and X{fmt_num(t.BA_STRAP_SLOTS[1][0])}–{fmt_num(t.BA_STRAP_SLOTS[1][1])}, {fmt_mm(t.BA_STRAP_SLOT_H)} tall); {fmt_mm(t.BA_STRAP_GROOVE)} deep grooves in the lip and across the board's back take the strap. Buckle in front.",
             f"· 5005 fuse blocks: 2 #10 × 1in each, {fmt_mm(t.ANL_HOLE_P)} apart. 5045: 2 #8 × 1in, {fmt_mm(t.FUSE4_HOLES[1] - t.FUSE4_HOLES[0])} apart. Tie the 60A line's drop to the Cct E feed with cable ties.",
             f"· 2/0 cables: no bend under {fmt_mm(t.CABLE_2_0_BEND)}. Bonding wire: lug on bare wall steel at X{fmt_num(em.BOND_LUG[0])}, Z{fmt_num(em.BOND_LUG[2])}. The solar charger's and the inverter's green 10 AWG ground wires end on the same screw.",
             "· Board positions are the 3D model's; the wall is left out of the section."])
    return s


SHEETS = {"electrical-sheet4.png": sheet4, "electrical-sheet5.png": sheet5}
