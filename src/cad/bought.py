# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""bought.py — the parts the project buys, one definition each: the outer shape from the maker's drawing, found by parts.py key.

    parts += put("valve-v050fp-supply", "bv-04", "BV-04 (chem tap isolation)", (x, yd, z), z=(0, 0, 1), y=(0, 1, 0))

Each shape is drawn about its own origin (its docstring says where) and put() turns it to the axes it is given; two of x, y and z are
enough. Sizes come from tbs_constants, where each is listed with its drawing in eng-specs/. A shape function returns
[(name ending, solid, color[, how solid it looks])], so replacing one with a library part changes nothing outside this file.
"""
import math

import kernel as K
import tbs_constants as t
from part import SS, ST, Part

RED, VALVE, CLAMP, WEB = "#C0202A", "#80808A", "#55575E", "#2F5D8A"
DARK, HEAD, FITTING, PUMP, ACC, FILTER = "#33343A", "#1A1A1A", "#9AA0A6", "#E8884A", "#5A9ACC", "#3A6EA5"
PUMP_R, PORT_DROP = 50, 18                                    # pump body as modeled; its port centers below the body's top
ACC_PORT_Z, ACC_PORT_L = 28, 30                               # accumulator ports as modeled: height above the base, length
TEE_CUFF, BRASS = 12, "#B8B840"                              # tee socket cuffs as modeled
SNAP = "#C9CCCF"                                              # light gray copolymer
BARB = "#F2F2EC"                                              # white nylon and polypropylene
BB_CAP_H = 78                                                 # filter housing's head as modeled
PALLET = "#3A3A3A"
OUTLET_FACE = 6                                               # the outlet valve stands this far inside the pallet's front
Z = (0, 0, 1)


def ball_valve(swing=False):
    """1/2in PVC ball valve, SMC PVC250-8F8F-B. Origin: center of the bore; z along the pipe, y up the stem, lever along +z (open).
    `swing` adds the room the lever takes to close, a quarter turn toward -x."""
    d = t.BV_SMC250
    top, stem = d["H_TOP"] - d["HT"], (0, 1, 0)
    return [("", K.rod((0, 0, -d["L"] / 2), Z, d["D_BODY"] / 2, d["L"]), VALVE),
            (" body block", K.box(-d["BLK_W"] / 2, -d["BLK_DN"], -d["BLK_L"] / 2, d["BLK_W"], d["BLK_DN"] + d["BLK_UP"], d["BLK_L"]), VALVE),
            (" handle stem", K.rod((0, d["BLK_UP"], 0), stem, 6, top - d["BLK_UP"]), RED),
            (" handle", K.box(-d["HW"] / 2, top, -d["HW"] / 2, d["HW"], d["HT"], d["REACH"] + d["HW"] / 2), RED),
            *([(" lever swing", _swing(d, top), RED)] if swing else [])]


def _swing(d, top):
    r, h = d["REACH"], d["HW"] / 2
    return K.cut(K.rod((0, top, 0), (0, 1, 0), math.hypot(r, h), d["HT"]), K.box(h, top - 1, -2 * r, 2 * r, d["HT"] + 2, 4 * r), K.box(-2 * r, top - 1, -2 * r, 4 * r, d["HT"] + 2, 2 * r - h))


def clamp_for(od):
    """The loop clamp for a line of this outside diameter: 1/2in pipe, 3/4in pipe, 1in pipe or hose."""
    return t.LC_3225T27 if od < 24 else t.LC_3225T251 if od < 30 else t.LC_3225T34


def loop_clamp(od):
    """Cushioned loop clamp closed on a line of diameter `od`. Origin: center of the line; z along it, x along the tab, y away from
    the face the tab lies on."""
    c = clamp_for(od)
    ro, n = (od + c["H"] - c["ID"]) / 2, 24
    top = 2 * c["T"] - ro
    a0 = math.atan2(top, math.sqrt(max(ro * ro - top * top, 0)))
    end = c["L"] - c["H"] / 2
    ring = [(ro * math.cos(a), ro * math.sin(a)) for a in (a0 + (1.5 * math.pi - a0) * k / n for k in range(n + 1))]
    return [("", K.prism([(end, -ro), (end, top), *ring], -c["W"] / 2, c["W"]), CLAMP)]


def snap_clip():
    """1/2in snap clip, shut on its pipe. Origin: center of the pipe; z along it, y away from the foot."""
    c, r = t.SNAP_CLIP, t.PUMP_PIPE_OD / 2
    a, foot, wall = c["A"] / 2, -c["B"], c["C"] - c["B"] - r
    low, pivot = foot + c["F"], (r + wall) * math.sin(math.radians(-20))
    ring = K.cut(K.rod((0, 0, -c["E"] / 2), Z, r + wall, c["E"]), K.rod((0, 0, -c["E"] / 2 - 1), Z, r, c["E"] + 2), K.prism([(0, 0), (-r, -2 * r), (r, -2 * r)], -c["E"], 2 * c["E"]))
    sides = [K.prism([(s * a, foot), (s * a, pivot), (s * (r + 0.6), pivot), (s * (a - 2.6), low), (s * (a - 2.6), foot)], -c["D"] / 2, c["D"]) for s in (-1, 1)]
    floor = K.cut(K.box(-a, foot, -c["D"] / 2, c["A"], c["F"], c["D"]), K.rod((0, foot - 1, 0), (0, 1, 0), c["ROD"] / 2, c["F"] + 2))
    return [("", K.cut(K.join(floor, *sides, ring), K.rod((0, 0, -c["D"]), Z, r, 2 * c["D"])), SNAP)]


def battery():
    """Renogy 100Ah Mini pack. Origin: lower corner at its back; x across it, y out from the wall, z up."""
    return [("", K.box(0, 0, 0, t.BA_PACK_W, t.BA_D, t.BA_H_HI - t.BA_H_LO), t.C_BATT)]


def battery_strap():
    """1in cam-buckle strap round one pack and the board behind it. Origin: the pack's corner on the board's back face, at mid strap;
    x across the pack, y out from the wall, z up."""
    w, d, g, s = t.BA_PACK_W, t.BA_FRONT_YD, t.BA_STRAP_T, t.BA_STRAP_W
    return [*(("", K.box(x, y, -s / 2, a, b, s), WEB) for x, y, a, b in ((-g, 0, g, d + g), (w, 0, g, d + g), (0, 0, w, g), (0, d, w, g))),
            (" cam buckle", K.box(w / 2 - 22, d + g, -s / 2 - 3, 44, 14, s + 6), "#B0B0B8")]


def cooler():
    """Hessaire MC18M evaporative cooler. Origin: lower corner; x along its depth, y along its width, z up."""
    return [("", K.box(0, 0, 0, t.EVAP_D, t.EVAP_W, t.EVAP_H), t.C_EVAP)]


def tote(liquid, clear, cut=None):
    """1,000 L caged tote. Origin: lower corner of its pallet; x along its 1,200mm, z up; the outlet faces -x. `liquid` colors the bottle,
    `clear` is how solid it looks. `cut` ("-Yd" or "+Yd") is the side whose rear cage corner is cut off, under the container's casting."""
    L, D, w, deck, pal, c = t.IBC_W, t.IBC_D, t.IBC_PALLET_RUNNER_W, t.IBC_PALLET_DECK_OFF, t.IBC_PALLET_H, t.IBC_CAGE_INSET
    ix, iy, r, top = t.IBC_BOTTLE_INSET_X, t.IBC_BOTTLE_INSET_Y, t.IBC_CAGE_RAIL_W / 2, t.IBC_H_1000 - t.IBC_CAGE_RAIL_W / 2
    q, z0, face, see = t.IBC_OUTLET_RECESS_W / 2, t.IBC_OUTLET_RECESS_Z0, OUTLET_FACE, max(clear, 0.5)
    arc = [math.radians(a) for a in range(0, 181, 10)]
    recess = [(D / 2 - q, z0), (D / 2 + q, z0)] + [(D / 2 + q * math.cos(a), z0 + t.IBC_OUTLET_RECESS_H - q + q * math.sin(a)) for a in arc]
    runners = (("deck", 0, 0, L, D, deck, pal - deck), ("runner -Yd", 0, 0, L, w, 0, deck), ("runner +Yd", 0, D - w, L, w, 0, deck),
               ("runner -X", 0, w, w, D - 2 * w, 0, deck), ("runner +X", L - w, w, w, D - 2 * w, 0, deck))
    rails = (("-Yd", c, c, (1, 0, 0), L), ("+Yd", c, D - c, (1, 0, 0), L), ("-X", c, c, (0, 1, 0), D), ("+X", L - c, c, (0, 1, 0), D))
    corners = ((c, c), (L - c, c), (c, D - c), (L - c, D - c))
    off = lambda n: t.IBC_CUT_RAIL - c if cut and n in (cut, "+X") else 0
    start = lambda n: off(n) if n == "+X" and cut == "-Yd" else 0
    post = lambda i: t.IBC_CUT_POST_Z if i == {"-Yd": 2, "+Yd": 4}.get(cut) else top
    return [*((f" pallet {n}", K.box(x, y, z, a, b, h), PALLET) for n, x, y, a, b, z, h in runners),
            (" bottle", K.box(ix, iy, pal, L - 2 * ix, D - 2 * iy, t.IBC_BOTTLE_TOP_Z - pal), liquid, clear),
            (" outlet recess (D)", K.bar([(ix - 2, y, z) for y, z in dict.fromkeys(recess)], (2, 0, 0)), PALLET),
            (" outlet fitting DN50", K.rod((face, D / 2, t.IBC_VALVE_Z), (1, 0, 0), t.IBC_OUTLET_FIT_D / 2, ix + t.IBC_OUTLET_RECESS_DEPTH - face), ST),
            *((f" cage top rail {n}", K.rod((x, y + start(n), top), d, r, run - 2 * c - off(n)), ST, see) for n, x, y, d, run in rails),
            *((f" cage corner bar {i}", K.rod((x, y, pal), Z, t.IBC_CAGE_TUBE_D / 2, post(i) - pal), ST, see) for i, (x, y) in enumerate(corners, 1))]


def friction_pad():
    """1/4in rubber under a pallet runner. Origin: lower corner; x along the runner."""
    return [("", K.box(0, 0, 0, t.IBC_MAT_STRIP_L, t.IBC_MAT_STRIP_W, t.IBC_MAT_T), "#2B2B2B")]


def tote_corner_tube(far):
    """1in square tube across an upper tote's cut cage corner. Origin: the tote's."""
    return [("", K.bar([(x, y, t.IBC_CUT_TUBE_Z) for x, y in t.ibc_cut_tube(far)], (0, 0, t.IBC_CUT_TUBE)), ST)]


def tote_cap():
    """6in fill cap with two 2in ports, along y. Origin: its center on the bottle's top."""
    ports = [K.rod((0, y, -1), Z, t.CAP_NPT_D / 2, t.IBC_CAP_H + 2) for y in (-t.IBC_CAP_PORT_OFF, t.IBC_CAP_PORT_OFF)]
    return [("", K.cut(K.rod((0, 0, 0), Z, t.IBC_CAP_D / 2, t.IBC_CAP_H), *ports), "#2F6FB5")]


def breather():
    """2in pressure and vacuum vent, the part above the bottle. Origin: its center on the bottle's top."""
    return [("", K.rod((0, 0, 0), Z, t.IBC_BREATHER_HEAD_D / 2, t.IBC_BREATHER_HEAD_H), "#202020")]


def pump():
    """Shurflo 2088 pump standing on its base. Origin: center of the base; z up, x toward the outlet."""
    r, h, tip = PUMP_R, t.PUMP_BODY_H, t.PUMP_YD_SPAN / 2
    return [(" body", K.rod((0, 0, 0), Z, r, h), PUMP), (" head", K.rod((0, 0, h), Z, r + 3, t.PUMP_CAP_H), DARK),
            *((f" {n} port", K.rod((s * r, 0, h - PORT_DROP), (s, 0, 0), t.PUMP_PIPE_OD / 2, tip - r), FITTING) for n, s in (("in", -1), ("out", 1)))]


def accumulator():
    """SeaFlo 0.75 L accumulator, its two ports low on opposite sides. Origin: center of the base; z up, x toward the inlet."""
    r, h = t.ACC_D / 2, t.ACC_BODY_H
    return [(" Accumulator", K.rod((0, 0, 0), Z, r, h), ACC), (" head", K.rod((0, 0, h), Z, r + 2, t.ACC_CAP_H), DARK),
            *((f" {n} port", K.rod((s * r, 0, ACC_PORT_Z), (s, 0, 0), t.PUMP_PIPE_OD / 2, ACC_PORT_L), FITTING) for n, s in (("in", 1), ("out", -1)))]


def band_clamp(reach):
    """1/2in worm-drive band round an accumulator and behind its backing. Origin: center of the body, mid band; z along the body, x toward
    the backing, where the band lies flat `reach` from the center."""
    r, k, half = t.ACC_D / 2, t.HOSE_CLAMP_BAND_T, t.ACC_CRADLE_W / 2 + 1
    a, a0 = math.atan2(half, reach) + math.acos(r / math.hypot(reach, half)), math.pi - 0.005      # where the band leaves the body; the front, where it closes
    side = [(r * math.cos(q), r * math.sin(q)) for q in (a0 - i * (a0 - a) / 24 for i in range(25))] + [(reach, half)]
    inner = side + [(u, -v) for u, v in reversed(side)]
    outer = [(u + k, v + math.copysign(k, v)) if u == reach else (u * (1 + k / r), v * (1 + k / r)) for u, v in inner]
    return [("", K.prism(inner + outer[::-1], -t.HOSE_CLAMP_BAND_W / 2, t.HOSE_CLAMP_BAND_W), ST)]


def filter_housing(ports=("in", "out")):
    """Big Blue 4.5 x 20in housing with a 1in stub in the `ports` given. Origin: center of the head's top; z up, x toward the outlet."""
    r, h, cap = t.BB_OD / 2, t.BB_H, BB_CAP_H
    return [(" sump", K.rod((0, 0, -h), Z, r, h - cap), FILTER), (" cap", K.rod((0, 0, -cap), Z, t.BB_CAP_OD / 2, cap), HEAD),
            *((f" {n} port", K.rod((s * (r - 6), 0, -cap / 2), (s, 0, 0), t.PVC40_OD["1"] / 2, 36), FITTING) for n, s in (("in", -1), ("out", 1)) if n in ports),
            (" PR button", K.rod((0, 0, 0), Z, 6, 9), ST)]


def three_way(lever=1):
    """SMC 639 three-way ball valve. Origin: its center; x toward the inlet, y up the stem, z along the run. The lever lies over the "+"
    port, the one at +z, or at -z with `lever` -1."""
    d = t.DV_SMC639
    b, r, top = d["BODY"] / 2, d["HUB_D"] / 2, d["H_TOP"] - d["HT"]
    return [(" body", K.box(-b, -r, -b, 2 * b, 2 * r, 2 * b), BRASS),
            *((f" run {n}", K.rod((0, 0, s * b), (0, 0, s), r, d["RUN_L"] / 2 - b), BRASS) for n, s in (("+", lever), ("-", -lever))),
            (" branch", K.rod((b, 0, 0), (1, 0, 0), r, d["BR_L"] - b), BRASS), (" handle stem", K.rod((0, r, 0), (0, 1, 0), 6, top - r), RED),
            (" handle lever", K.box(-d["HW"] / 2, top, min(-lever * d["HW"] / 2, lever * d["REACH"]), d["HW"], d["HT"], d["REACH"] + d["HW"] / 2), RED)]


def sample_valve():
    """McMaster 3525N13 in-line sampling valve. Origin: center of the line; x along the line, y up the stem, z away from the outlet. The
    line stays open; a quarter turn of the lever opens the outlet."""
    d = t.SV_3525N13
    h, w, top = d["BODY_H"] / 2, d["BODY_W"], d["H_TOP"] - d["HT"]
    return [("", K.rod((-d["L"] / 2, 0, 0), (1, 0, 0), d["D_THR"] / 2, d["L"]), BRASS),
            (" body block", K.box(-w / 2, -h, -d["BACK"] - h, w, 2 * h, 2 * d["BACK"] + h), BRASS),
            (" sampling outlet", K.rod((0, 0, -d["OUT_FACE"]), Z, d["D_OUT"] / 2, d["OUT_FACE"] - h), BRASS),
            (" handle stem", K.rod((0, h, 0), (0, 1, 0), 5, top - h), RED),
            (" handle", K.box(-d["HW"] / 2, top, d["BACK"] - d["HL"], d["HW"], d["HT"], d["HL"]), RED)]


def spout():
    """2in PVC nipple in the sampling valve's outlet. Origin: the valve's outlet face; z away from the valve."""
    d = t.NIP_9173K31
    return [(" spout", K.rod((0, 0, -d["THR_ENG"]), Z, d["D"] / 2, d["L"]), "#3C3F44")]


def check_valve():
    """SMC 685 one-way valve. Origin: its center; z the way the water flows."""
    d = t.CV_SMC685
    a, b = -d["L"] / 2, d["BODY_OFF"] - d["L"] / 2
    c = b + d["BODY_L"]
    return [("", K.rod((0, 0, b), Z, d["D"] / 2, c - b), "#8A2BE2"), *((" hex end", K.rod((0, 0, u), Z, d["D_HEX"] / 2, v - u), "#8A2BE2") for u, v in ((a, b), (c, d["L"] / 2)))]


def tee():
    """1/2in slip tee. Origin: where its bores cross; z along the run, x toward the branch."""
    body, sock, h, b, cuff = t.TEE40_HALF["D_BODY"] / 2, t.TEE40_HALF["D_SOCK"] / 2, t.TEE40_HALF["HALF"], t.TEE40_HALF["H"], TEE_CUFF
    x = (1, 0, 0)
    return [(" run", K.rod((0, 0, -h), Z, body, 2 * h), FITTING), (" branch", K.rod((0, 0, 0), x, body, b), FITTING),
            *((" socket cuff", K.rod(p, q, sock, cuff), FITTING) for p, q in (((0, 0, -h), Z), ((0, 0, h - cuff), Z), ((b - cuff, 0, 0), x)))]


def gauge_tee():
    """1/2in slip tee with a 1/4in threaded branch. Origin: where its bores cross; z along the run, x toward the branch."""
    d, x, (mouth, seat) = t.GAUGE_TEE, (1, 0, 0), (q / 2 for q in t.PVC40_SOCKET_HALF)
    h, s = d["HALF"], d["SOCK_DEPTH"]
    body = K.join(K.rod((0, 0, -h), Z, d["D_BODY"] / 2, 2 * h), K.rod((0, 0, 0), x, d["D_BRANCH"] / 2, d["H"]))
    return [("", K.cut(body, K.rod((0, 0, -h - 1), Z, t.PVC40_BORE_HALF / 2, 2 * h + 2), K.cone((0, 0, h - s), Z, seat, mouth, s + 0.01), K.cone((0, 0, s - h), (0, 0, -1), seat, mouth, s + 0.01),
                       K.rod((d["H"] - t.GAUGE_G20["THR_ENG"], 0, 0), x, t.GAUGE_G20["D_THR"] / 2, t.GAUGE_G20["THR_ENG"] + 1), K.rod((0, 0, 0), x, 4, d["H"])), FITTING)]


def gauge():
    """2in pressure gauge, its thread at the back. Origin: the face of the port it is screwed into; z out toward the dial."""
    d = t.GAUGE_G20
    back, front = d["L"] - d["THR_ENG"] - d["CASE"], d["L"] - d["THR_ENG"]
    return [("", K.join(K.rod((0, 0, -d["THR_ENG"]), Z, d["D_THR"] / 2, d["THR_ENG"]), K.rod((0, 0, 0), Z, d["FLATS"] / 2, back), K.rod((0, 0, back), Z, d["D"] / 2, d["CASE"])), "#2B2B2B"),
            (" dial", K.rod((0, 0, front), Z, d["D"] / 2 - 3, 0.3), "#FFFFFF")]


def female_adapter():
    """1/2in slip x female adapter on a threaded end. Origin: that end; z out along the line."""
    d = t.FA_4880K81
    end, (mouth, seat) = d["L"] - d["THR_ENG"], (q / 2 for q in t.PVC40_SOCKET_HALF)
    return [(" socket", K.cut(K.rod((0, 0, -d["THR_ENG"]), Z, d["D"] / 2, d["L"]), K.rod((0, 0, -d["THR_ENG"] - 1), Z, t.SV_3525N13["D_THR"] / 2, d["THR_L"] + 1),
                              K.rod((0, 0, 0), Z, t.PVC40_BORE_HALF / 2, end), K.cone((0, 0, end - d["SOCK_DEPTH"]), Z, seat, mouth, d["SOCK_DEPTH"] + 0.01)), FITTING)]


def barb_male():
    """1/2in NPT male x 5/8in hose barb, 48315K91. Origin: the face of the port it is screwed into; z out along the hose."""
    d = t.BARB_K91
    thread = d["L"] - d["HEX_T"] - d["BARB_L"]
    return [("", K.join(K.rod((0, 0, -thread), Z, t.MA_4880K61["D_THR"] / 2, thread), K.rod((0, 0, 0), Z, d["D_HEX"] / 2, d["HEX_T"]),
                        K.rod((0, 0, d["HEX_T"]), Z, d["D_BARB"] / 2, d["BARB_L"])), BARB)]


def barb_female():
    """1/2in NPT female x 5/8in hose barb, 48315K98. Origin: the end of the thread it is screwed onto; z out along the hose."""
    d = t.BARB_K98
    e = d["THR_ENG"]
    nut = d["L"] - d["BARB_L"]
    return [("", K.cut(K.join(K.rod((0, 0, -e), Z, d["D_NUT"] / 2, nut), K.rod((0, 0, nut - e), Z, d["D_BARB"] / 2, d["BARB_L"])), K.rod((0, 0, -e - 1), Z, t.MA_4880K61["D_THR"] / 2, e + 1)), BARB)]


def swivel_elbow():
    """Shurflo 244-3366, a loose nut on one leg and a 1/2in male thread on the other; every size is assumed. Origin: where the legs cross; z toward the nut, x along the thread."""
    d, x, thread = t.SWIVEL_ASSUMED, (1, 0, 0), t.BARB_K98["THR_ENG"]
    r, mouth = d["D"] / 2, d["C"] * 2
    return [(" nut", K.cut(K.rod((0, 0, mouth - d["NUT_L"]), Z, d["D_NUT"] / 2, d["NUT_L"]), K.rod((0, 0, d["C"]), Z, t.MA_4880K61["D_THR"] / 2, d["C"] + 1), K.rod((0, 0, 0), Z, r, d["C"] + 1)), BARB),
            ("", K.join(K.ball((0, 0, 0), r), K.rod((0, 0, 0), Z, r, d["C"]), K.rod((0, 0, 0), x, r, d["LEG"] + thread)), BARB)]


def street_elbow():
    """1/2in threaded street elbow, Spears 412-005, on a tote cap's bushing. Origin: the bushing's top; z up, x toward its female end."""
    d, x, up = t.EL90_STREET_NPT, (1, 0, 0), t.EL90_STREET_UP
    c, r, bore = (0, 0, up), t.MA_4880K61["D_THR"] / 2, t.PVC40_BORE_HALF / 2
    return [("", K.cut(K.join(K.rod((0, 0, -d["THR_ENG"]), Z, r, d["H"]), K.rod((0, 0, up - d["G"]), Z, d["M1"] / 2, d["G"]), K.ball(c, d["M1"] / 2), K.rod(c, x, d["M1"] / 2, d["H1"])),
                       K.rod((d["H1"] - d["THR_L"], 0, up), x, r, d["THR_L"] + 1), K.rod((0, 0, -d["THR_ENG"] - 1), Z, bore, d["H"] + 1), K.ball(c, bore), K.rod(c, x, bore, d["H1"])), FITTING)]


def hose_clamp():
    """Worm-drive clamp closed on a hose where its barb is. Origin: the barb's root; z along the hose."""
    d = t.HOSE_CLAMP
    return [("", K.cut(K.rod((0, 0, d["IN"]), Z, d["D"] / 2, d["W"]), K.rod((0, 0, 0), Z, t.HOSE_ON_BARB_D / 2, 2 * d["IN"] + d["W"])), ST)]


def reducer():
    """1 x 1/2in threaded bushing in a filter's port. Origin: the port's face; z out along the line. Its head is estimated."""
    d = t.REDUCER_1_HALF
    return [("", K.cut(K.join(K.rod((0, 0, -d["THR"]), Z, d["D_THR"] / 2, d["THR"]), K.rod((0, 0, 0), Z, d["D_HEAD"] / 2, d["HEAD"])), K.rod((0, 0, -d["THR"] - 1), Z, t.MA_4880K61["D_THR"] / 2, d["THR"] + d["HEAD"] + 2)), FITTING)]


def male_adapter():
    """1/2in slip x male adapter in a threaded port. Origin: the port's face; z out along the line."""
    d = t.MA_4880K61
    a = d["L"] - d["SOCK_L"] - d["HEX_T"] - d["THR_ENG"]
    b = a + d["HEX_T"]
    end, (mouth, seat) = b + d["SOCK_L"], (q / 2 for q in t.PVC40_SOCKET_HALF)
    bore = K.join(K.rod((0, 0, -d["THR_ENG"] - 1), Z, t.PVC40_BORE_HALF / 2, d["L"] + 1), K.cone((0, 0, end - d["SOCK_DEPTH"]), Z, seat, mouth, d["SOCK_DEPTH"] + 0.01))
    return [(end, K.cut(body, bore), FITTING) for end, body in ((" thread", K.rod((0, 0, -d["THR_ENG"]), Z, d["D_THR"] / 2, a + d["THR_ENG"])),
                                                                (" hex socket", K.rod((0, 0, a), Z, d["D_HEX"] / 2, b - a)), (" socket", K.rod((0, 0, b), Z, d["D_SOCK"] / 2, d["SOCK_L"])))]


def cap_bushing(tapped=False):
    """2 x 1/2in reducing bushing in a tote cap's port; `tapped` = 1/2in thread from below too, for the dip tube. Origin: center of the port on the cap's top."""
    d, low, r = t.BUSH_4596K437, -t.BUSH_BODY_L, t.MA_4880K61["D_THR"] / 2
    holes = [K.rod((0, 0, low - 1), Z, t.BUSH_TAP_DRILL / 2, d["L"] + 2), K.rod((0, 0, d["HEAD_T"] - t.BUSH_TAP_L), Z, r, t.BUSH_TAP_L + 1)]
    holes += [K.rod((0, 0, low - 1), Z, r, t.BUSH_TAP_L + 1)] * tapped
    return [("", K.cut(K.join(K.rod((0, 0, 0), Z, d["AF"] / 2, d["HEAD_T"]), K.rod((0, 0, low), Z, t.CAP_NPT_D / 2, -low + 0.01)), *holes), FITTING)]


def bulkhead(plate):
    """Banjo TF200 2in tank fitting through a plate this thick. Origin: center of the flange's bearing face, outside; z outward."""
    out, nut, r = t.XPORT_BULK_FLANGE_T, t.XPORT_BULK_NUT_T, t.XPORT_BULK_FLANGE_D / 2
    return [(" bulkhead body (TF200)", K.rod((0, 0, out - t.XPORT_BULK_L), Z, 38, t.XPORT_BULK_L - out), FITTING),
            (" bulkhead nut", K.hexagon((0, 0, -plate - nut), Z, r * math.sqrt(3), nut), FITTING), (" bulkhead flange", K.rod((0, 0, 0), Z, r, out), FITTING)]


def camlock():
    """2in male cam adapter in a tank fitting, the part outside it. Origin: the fitting's outer face; z outward."""
    return [(" camlock adapter", K.rod((0, 0, 0), Z, t.XPORT_ADAPTER_D / 2, t.XPORT_ADAPTER_L - t.XPORT_NPT_ENGAGE), FITTING)]


def dust_cap(beyond):
    """2in dust cap on a male cam adapter. Origin: the adapter's outer end; z outward; it stands `beyond` past that end."""
    back = (t.XPORT_CAP_L - beyond) / 2
    return [(" dust cap", K.rod((0, 0, -back), Z, t.XPORT_CAP_D / 2, back + beyond), ST)]


def dosing_plug():
    """Tapered rubber plug, its taper drawn in two steps. Origin: center of its small end, on the bottle's top."""
    h, d = t.IBC_DOSE_PLUG_L / 2, t.IBC_DOSE_PLUG_D_TOP
    return [("", K.rod((0, 0, 0), Z, (t.IBC_DOSE_HOLE_D + d) / 4, h), "#E02020"), (" top", K.rod((0, 0, h), Z, d / 2, h), "#E02020")]


def strainer():
    """Lifegard strainer face down in the tray's well. Origin: center of its underside."""
    d = t.LG_R441008
    return [("", K.rod((0, 0, 0), Z, d["DISC_D"] / 2, d["DISC_T"]), FITTING)]


def cam_latch(what, grip=0):
    """4955N11 cam latch, one of its three pieces: `body` with its flange and nut on a panel `grip` thick, `handle`, or `cam` with its screw.
    Origin: the turning axis on the mounting face; z toward the operator, y the way the handle and the cam point."""
    d = t.CAM_LATCH
    if what == "body":
        nut = K.rod((0, 0, -grip), (0, 0, -1), d["nut_d"] / 2, d["nut_t"])
        return [("", K.join(K.rod((0, 0, 0), (0, 0, 1), d["flange_d"] / 2, d["flange_t"]), latch_shank(d["body_in"]), nut,
                            K.rod((0, 0, -d["boss_in"]), (0, 0, 1), d["boss_d"] / 2, d["boss_in"] - d["body_in"])), "#8B93A5")]
    side = lambda pts, w: K.bar([(-w / 2, y, z) for z, y in pts], (w, 0, 0))
    if what == "handle":
        f, o, L = d["flange_t"], d["out"], d["handle_l"]
        return [("", K.join(K.rod((0, 0, f), (0, 0, 1), d["head_d"] / 2, o - f), side([(f, 0), (o, 0), (o, L - 4.5), (1.1, L), (1.1, 11.5), (f, 11.5)], d["handle_w"])), "#6D7587")]
    a, b, c, e, L = d["boss_in"], d["cam_t"], d["cam_in"], d["cam_far"], d["cam_l"]
    crank = [(-a - b, -6), (-a, -6), (-a, 12.2), (-c, 12.2), (b - e, L), (-e, L), (-c - b, 12.2 - b), (-a - b, 12.2 - b)]
    return [("", K.join(side(crank, d["cam_w"]), K.rod((0, 0, -d["screw_in"]), (0, 0, 1), d["screw_d"] / 2, d["screw_in"] - a - b)), "#E0A03C")]


def latch_shank(length, clr=0, up=0):
    """The latch's M16 body with its four flats, from `up` above the mounting face to `length` below it; `clr` larger across makes its hole."""
    d = t.CAM_LATCH
    r, q = (d["body_d"] + clr) / 2, (d["body_af"] + clr) / math.sqrt(2)
    rod = lambda e: K.rod((0, 0, -length), (0, 0, 1), e, length + up)
    return K.cut(rod(r), K.cut(rod(2 * q), K.bar([(q, 0, -length - 1), (0, q, -length - 1), (-q, 0, -length - 1), (0, -q, -length - 1)], (0, 0, length + up + 2))))


def coupling():
    """1/2in slip coupling. Origin: center of its lower end."""
    return [("", K.rod((0, 0, 0), Z, t.COUPLING_HALF["D"] / 2, t.COUPLING_HALF["L"]), FITTING)]


ITEMS = {"pump-swivel-elbow": swivel_elbow, "cap-street-elbow": street_elbow, "ibc-flex-barb-m": barb_male, "ibc-flex-barb-f": barb_female, "pump-flex-clamp": hose_clamp,
         "bushing-reducer": reducer, "valve-3way-1in": three_way, "valve-3way-half": three_way, "sample-tap-sv01": sample_valve, "sample-tap-sv02": sample_valve, "sv-spout": spout,
         "check-valve-half": check_valve, "tee-half": tee, "tee-gauge": gauge_tee, "pressure-gauge": gauge, "pvc-female-adapter-half": female_adapter, "pvc-adapter-half": male_adapter, "ibc-npt-bushing": cap_bushing,
         "bulkhead-2in": bulkhead, "camlock-2in-male": camlock, "camlock-dust-cap-2in": dust_cap, "ibc-cap-vent-stopper": dosing_plug, "tray-pickup-strainer": strainer,
         "coupling-half": coupling, "snap-clip-half": snap_clip, "shelf-transport-latch": cam_latch,
         "shurflo-2088": pump, "seaflo-accumulator": accumulator, "acc-band-clamp": band_clamp, "bigblue-housing": filter_housing, "valve-v050fp-supply": ball_valve, "valve-v050fp-wall": ball_valve, "valve-v050fp-corridor": ball_valve, "pipe-support-clips": loop_clamp,
         "ibc-tote-1000l": tote, "tote-corner-tube": tote_corner_tube, "ibcf-antislip-mat": friction_pad, "ibc-top-cap": tote_cap, "ibc-breather": breather, "lifepo4-100ah": battery, "solar-stow-straps": battery_strap, "evap-cooler-mc18m": cooler}
SIZED = {"pipe-support-clips": lambda od: "pipe-support-clips" if od < 24 else "pipe-support-clips-3q"}


def put(reg, key, name, at, x=None, y=None, z=None, alpha=1.0, make="bought", **size):
    """[Part] of one bought item, its origin at `at` and its axes along the unit vectors given. Without a key, each part's name is its key."""
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    if x is y is z is None:
        x, y = (1, 0, 0), (0, 1, 0)
    x, y, z = x or cross(y, z), y or cross(z, x), z or cross(x, y)
    m = [[a[i] for a in (x, y, z)] for i in range(3)]
    own = SIZED[reg](**size) if reg in SIZED else reg
    return [Part(key + (f"-{n}" if n else "") if key else name + end, name + end, K.place(body, m, (0, 0, 0), at), None, own, color, make=make, alpha=see[0] if see else alpha, plain=True)
            for n, (end, body, color, *see) in enumerate(ITEMS[reg](**size))]


def stand_in(parts, new, what, some=False):
    """A model's parts with each one in `new` exchanged for its definition, found by name where it stands: (parts, how many). The model
    keeps its own paint and see-through, and a definition that is not where, or not what, the model has is refused. With `some`, `new` holds only some of the parts called by a name: the model keeps
    the others, and each of `new` must still find its own."""
    by, used, n, out = {}, set(), 0, []
    for q in new:
        by.setdefault(q.name, []).append((q, [v for c in K.bounds(q.solid) for v in c]))
    for p in parts:
        if p["solid"] and p["name"] in by:
            b = [v for c in K.bounds(p["solid"]) for v in c]
            q, far = min(((q, max(abs(u - v) for u, v in zip(b, w))) for q, w in by[p["name"]]), key=lambda c: c[1])
            same = far <= 0.1 and math.isclose(K.volume(p["solid"]), K.volume(q.blank or q.solid), rel_tol=0.001)
            if some and not same:
                out.append(p)
                continue
            if not same:
                raise RuntimeError(f"{what}: {q.name} is {far:.2f}mm from where the model has it, {K.volume(q.solid):.0f}mm³ against {K.volume(p['solid']):.0f}mm³")
            used.add(id(q))
            p, n = p | {"solid": q.solid, "comp": q.reg or p["comp"]}, n + 1
        out.append(p)
    lost = [q.name for q in new if some and id(q) not in used and any(p["name"] == q.name for p in parts)]
    if lost:
        raise RuntimeError(f"{what}: {len(lost)} parts stand where the model has none, first {lost[0]}")
    return out, n
