#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the TBS-001 Spray-Bar Gantry SketchUp model (logical model: spraybar).

A focused model of the spray-bar gantry: the 38×38×1.6mm (1½in sq) 304-SS RHS beam (its
side-mounted 3/4" LDPE manifold carries the wash water), the two wheel carriages
that roll on the tray floor, the spray jets, the feed hose, and the telescoping
push pole. REUSES the ruby helpers from the Overview generator
(generate_sketchup_model.py). Three scenes:
    1. Beam               (the open-ended SHS beam + spray jets)
    2. Carriage Assembly  (beam + the two wheel carriages, on a tray-floor patch)
    3. Combined           (everything + feed hose + push pole)

Usage (build into a SketchUp document — open a NEW blank doc first):
    python3 src/models/generate_spraybar_model.py --save        # write spraybar.rb
    python3 src/models/generate_spraybar_model.py --save --send # + send to the ACTIVE doc
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import tbs_draw as draw                          # shared drawing/material primitives
from tbs_constants import SPRAY_CARRIAGE_AXLE_HEAD_D, SPRAY_CARRIAGE_AXLE_HEAD_T, SPRAY_WING_NOTCH_D, SPRAY_WING_NOTCH_W

from tbs_constants import (SPRAY_JET_HEAD_D, SPRAY_JET_THREAD_D, SPRAY_JET_TAIL_L, SPRAY_JET_SLOT_Y, SPRAY_JET_SLOT_W,
                           SPRAY_JET_CORE_D, SPRAY_JET_L)
from tbs_constants import SPRAY_POLE_HAND_YD, SPRAY_POLE_HAND_Z, SPRAY_HOSE_LEAVE, SPRAY_MANIFOLD_TIE_X0, SPRAY_FEED_TEE_OFF, SPRAY_FEED_HOSE_ARM_DY, SPRAY_FEED_HOSE_RISE
from tbs_constants import SPRAY_JOINT_SCREW_HEAD_D, SPRAY_JOINT_SCREW_HEAD_H, SPRAY_JOINT_SCREW_D, SPRAY_JOINT_SCREW_L
from tbs_constants import SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_HOLE_PITCH, SPRAY_JOINT_STUD_D, SPRAY_JOINT_DOME_D, SPRAY_JOINT_BALL_Z
from tbs_constants import (SPRAY_ARM_STUD_TIP, SPRAY_ARM_STUD_ENGAGE, SPRAY_ARM_JAMNUT_H, SPRAY_ARM_ADAPTER_BODY_D,
                           SPRAY_ARM_ADAPTER_BODY_L, SPRAY_ARM_ADAPTER_SPIGOT_D, SPRAY_ARM_ADAPTER_SPIGOT_L,
                           SPRAY_ARM_TAP_DRILL_D, SPRAY_ARM_TAP_L, SPRAY_ARM_TUBE_OD, SPRAY_ARM_TUBE_ID, SPRAY_ARM_TUBE_L,
                           SPRAY_ARM_SLIT_L, SPRAY_ARM_SLIT_W, SPRAY_ARM_COLLAR_W, SPRAY_ARM_COLLAR_OD, SPRAY_ARM_JAMNUT_AF)
from tbs_constants import (SPRAY_CARRIAGE_AXLE_D, SPRAY_CARRIAGE_AXLE_L, SPRAY_CARRIAGE_X_C, SPRAY_CARRIAGE_SLOT_W,
                           SPRAY_CARRIAGE_SLOT_L, SPRAY_CARRIAGE_STRAP_T, SPRAY_CARRIAGE_STRAP_W, SPRAY_CARRIAGE_HOLE_D, SPRAY_CARRIAGE_SADDLE_DX, SPRAY_CARRIAGE_SADDLE_DY, SPRAY_CARRIAGE_BOLT_D,
                           SPRAY_CARRIAGE_WING_W, SPRAY_CARRIAGE_WING_L, SPRAY_CARRIAGE_WING_Y0, SPRAY_CHEEK_HOLE_D,
                           spray_saddle_profile)
from tbs_constants import (SPRAY_MANIFOLD_X_L, SPRAY_MANIFOLD_X_R, SPRAY_MANIFOLD_FOLD_L, SPRAY_MANIFOLD_CLIP_T, SPRAY_MANIFOLD_CLIP_WALL, SPRAY_MANIFOLD_TAIL,
                           SPRAY_NOZZLE_X_L, SPRAY_MANIFOLD_TIES, SPRAY_MANIFOLD_TIE_PITCH, SPRAY_MANIFOLD_TIE_W,
                           SPRAY_MANIFOLD_TIE_T, spray_manifold_tie_xs, spray_tie_loop,
                           SPRAY_FEED_HOSE_OD, SPRAY_FEED_HOSE_ID, SPRAY_FEED_TEE_L, SPRAY_FEED_TEE_D,
                           SPRAY_FEED_TEE_BRANCH, SPRAY_FEED_BARB_IN, SPRAY_FEED_STUB_L, SPRAY_FEED_ELBOW_LEG,
                           SPRAY_FEED_ELBOW_D, SPRAY_FEED_ELBOW_Y)
from tbs_constants import SPRAY_CARRIAGE_PLATE_T, SPRAY_CARRIAGE_PLATE_RISE, SPRAY_CARRIAGE_FOOT_W, SPRAY_CARRIAGE_X0, SPRAY_CHEEK_LEG, SPRAY_CHEEK_T, SPRAY_CHEEK_L, SPRAY_CHEEK_BOLT_D, SPRAY_CHEEK_BOLT_EDGE, SPRAY_CHEEK_BOLT_XP, SPRAY_CHEEK_BOLT_RISE, SPRAY_CHEEK_GRIP, SPRAY_CHEEK_BOLT_L, SPRAY_CRUSH_TUBE_OD, SPRAY_CRUSH_TUBE_L, SPRAY_CHEEK_WING_Y, SPRAY_CHEEK_WING_BOLT_L, SPRAY_M5_AF, SPRAY_M5_HEAD_H, SPRAY_M5_NYLOC_H
from tbs_constants import SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_L
from tbs_constants import SPRAY_BAR_BEAM, SPRAY_BAR_BEAM_H, SPRAY_BAR_BEAM_T, SPRAY_BAR_POLY_OD, SPRAY_BAR_POLY_ID, SPRAY_BAR_BEAM_BOT_RISE, SPRAY_BAR_BEAM_TOP_RISE, SPRAY_BAR_AXLE_RISE, SPRAY_PARK_FLOOR_Z, SPRAY_PARK_YD, SPRAY_BAR_WHEEL_DIA, SPRAY_BAR_WHEEL_W, SPRAY_BAR_WHEEL_SP, SPRAY_BAR_N_NOZZLES, SPRAY_BAR_NOZZLE_PITCH, SPRAY_BEAM_X_L, SPRAY_BEAM_X_R, C_ALUM, C_STEEL

TAGS = ["Beam", "Carriage L", "Carriage R", "Tray Ref", "Feed & Pole", "Tray", "Labels"]

# Representative gantry Yd position (it travels in Yd; park it mid-tray).
GY = SPRAY_PARK_YD

# Colors
C_NYLON  = "#33343A"   # acetal (Delrin) wheels
C_TRAY   = "#9FB8C8"   # tray-floor reference patch
C_POLY   = "#2A2A2A"   # LDPE irrigation poly pipe (side-mounted manifold)
C_NOZZLE = "#3B7A3B"   # flat-fan spray nozzles
C_SS     = "#B8BCC4"   # 304 stainless RHS beam
C_CLAMP  = "#C0C0C8"   # saddle / U-clamps
C_BOLT   = "#80808A"   # axle + bolts

# The beam spans the FULL TRAY width; the side manifold and its jets stop short of each carriage
# (SPRAY_MANIFOLD_X_L..X_R, Sheet 9) so the pipe never passes through a wing, spacer or clamp plate.
XL, XR = SPRAY_BEAM_X_L, SPRAY_BEAM_X_R                  # station datums (310..4598); the tube runs to SPRAY_BEAM_TUBE_X_L/R
MXL, MXR = SPRAY_MANIFOLD_X_L, SPRAY_MANIFOLD_X_R        # manifold fold apexes (366..4542)
C_FITTING = "#9A9AA2"  # neutral grey barbed fittings
C_TIE = "#1E1E1E"      # UV-black nylon cable ties
S = SPRAY_BAR_BEAM                                       # 38.1 (Yd width — 1½in sq)
FLOOR = SPRAY_PARK_FLOOR_Z                              # tray floor under the parked bar's wheels
ZB, ZT = FLOOR + SPRAY_BAR_BEAM_BOT_RISE, FLOOR + SPRAY_BAR_BEAM_TOP_RISE


def _fold_back(xa, sgn, cy, cz):
    """The manifold's fold-back end closure, outermost at apex X `xa` (`sgn` = +1 left end, the pipe runs +X; -1 right
    end): the pipe doubles back on itself level, on the side away from the beam (+Yd), and a figure-8 clamp
    SPRAY_MANIFOLD_FOLD_L in from the apex holds both legs."""
    r, od = SPRAY_BAR_POLY_OD / 2, SPRAY_BAR_POLY_OD
    xo = xa + sgn * od                                   # bend center X (the bend's outer face is the apex)
    tail = SPRAY_MANIFOLD_TAIL - od
    parts = [draw.ruby_elbow("Manifold Fold-Back", (xo, cy, cz), (xo, cy + r, cz), r, (0, 0, -sgn), None, math.pi,
                             r, color=C_POLY),
             draw.ruby_cylinder("Manifold Fold-Back Tail", min(xo, xo + sgn * tail), cy + od, cz, r, tail,
                                color=C_POLY, axis="x")]
    cx0 = xa + sgn * SPRAY_MANIFOLD_FOLD_L - (SPRAY_MANIFOLD_CLIP_T if sgn < 0 else 0)
    rim = r + SPRAY_MANIFOLD_CLIP_WALL
    cyc = cy + SPRAY_MANIFOLD_CLIP_WALL                  # clamp shifted +Yd by its wall so it bears on the beam face, not inside it
    outline = ([(cyc + od + rim * math.cos(math.radians(a)), cz + rim * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
               + [(cyc + rim * math.cos(math.radians(a)), cz + rim * math.sin(math.radians(a))) for a in range(90, 271, 15)])
    parts.append(draw.ruby_prism("Manifold Figure-8 Clamp", outline, cx0, SPRAY_MANIFOLD_CLIP_T, color=C_FITTING, axis="x",
                                 holes=[(cyc, cz, r), (cyc + od, cz, r)]))
    return parts


def _manifold_tie(x, cy_beam, zb):
    """One UV-black cable tie round the beam + side manifold at X `x`, as two C-half bands + the head on the
    beam's outboard (-Yd) face."""
    t, w = SPRAY_MANIFOLD_TIE_T, SPRAY_MANIFOLD_TIE_W
    inner, outer = spray_tie_loop(cy_beam, zb), spray_tie_loop(cy_beam, zb, t)
    n = len(inner)
    parts = []
    for idx in (list(range(0, n // 2 + 1)), list(range(n // 2, n)) + [0]):
        prof = [outer[i] for i in idx] + [inner[i] for i in reversed(idx)]
        parts.append(draw.ruby_prism("Manifold Tie", prof, x - w / 2, w, color=C_TIE, axis="x"))
    parts.append(draw.ruby_box("Manifold Tie Head", x - 4, cy_beam - S / 2 - t - 5, zb + SPRAY_BAR_BEAM_H / 2 - 4,
                               8, 5, 8, color=C_TIE))
    return parts


def manifold_bow(x):
    """How far the manifold stands off the beam face at X (mm): SPRAY_FEED_TEE_OFF along the tee, zero from the first ties out."""
    d, d0, d1 = abs(x - (MXL + MXR) / 2), SPRAY_FEED_TEE_L / 2, SPRAY_MANIFOLD_TIE_X0 - SPRAY_MANIFOLD_TIE_W / 2
    return SPRAY_FEED_TEE_OFF * min(1.0, max(0.0, (d1 - d) / (d1 - d0)))


def build_beam():
    parts = []
    BH = SPRAY_BAR_BEAM_H                       # 38.1 — beam height in Z (1½in sq)
    poly_cy = GY + S / 2 + SPRAY_BAR_POLY_OD / 2   # poly on the beam's inboard (+Yd) side face
    poly_cz = ZB + BH / 2                          # poly center at beam mid-height
    # 38×38×1.6 (1½in sq) 304-SS RHS beam (deep square section — holds the full-width span to ~11mm sag), hollow,
    # open at both ends (no end caps)
    bt = SPRAY_BAR_BEAM_T
    parts.append(draw.ruby_prism("Spray Beam 38×38×1.6 304-SS SQ RHS",
                                 [(GY - S / 2, ZB), (GY + S / 2, ZB), (GY + S / 2, ZT), (GY - S / 2, ZT)],
                                 SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_L,
                                 color=C_SS, axis="x", holes=[(GY - S / 2 + bt, ZB + bt, GY + S / 2 - bt, ZT - bt)]))
    # 3/4" LDPE poly manifold — SIDE-mounted on the beam's inboard face (+ water core), fold apex to fold apex
    od = SPRAY_BAR_POLY_OD
    # it bows SPRAY_FEED_TEE_OFF off the beam at the CL to pass the fatter tee body, between the first pair of ties
    cl, bow = (MXL + MXR) / 2, SPRAY_MANIFOLD_TIE_X0 - SPRAY_MANIFOLD_TIE_W / 2
    path = [(x, poly_cy + manifold_bow(x), poly_cz) for x in
            (MXL + od, cl - bow, cl - SPRAY_FEED_TEE_L / 2, cl + SPRAY_FEED_TEE_L / 2, cl + bow, MXR - od)]
    for a, b in zip(path, path[1:]):
        parts.append(draw.ruby_pipe("Side Poly Manifold (3/4 LDPE)", a, b, od / 2, color=C_POLY))
        parts.append(draw.ruby_pipe("Water in Manifold", a, b, SPRAY_BAR_POLY_ID / 2, color=draw.C_PIPE_FRESH, alpha=0.55))
    parts += _fold_back(MXL, 1, poly_cy, poly_cz)
    parts += _fold_back(MXR, -1, poly_cy, poly_cz)
    # half-circle jets: 10-32 tail through the manifold's wall at 3 o'clock, slot between collar and cap facing down
    wall_y = poly_cy + SPRAY_BAR_POLY_OD / 2
    slot0, slot1 = SPRAY_JET_SLOT_Y - SPRAY_JET_SLOT_W / 2, SPRAY_JET_SLOT_Y + SPRAY_JET_SLOT_W / 2
    for i in range(SPRAY_BAR_N_NOZZLES):
        nx = SPRAY_NOZZLE_X_L + i * SPRAY_BAR_NOZZLE_PITCH
        for part, y0, y1, d in (("Tail", -SPRAY_JET_TAIL_L, 0, SPRAY_JET_THREAD_D), ("Body Collar", 0, slot0, SPRAY_JET_HEAD_D),
                                ("Body Core", slot0, slot1, SPRAY_JET_CORE_D), ("Body Cap", slot1, SPRAY_JET_L, SPRAY_JET_HEAD_D)):
            parts.append(draw.ruby_cylinder(f"Nozzle {part}", nx, wall_y + manifold_bow(nx) + y0, poly_cz, d / 2, y1 - y0, color=C_NOZZLE, axis="y"))
    for tx in spray_manifold_tie_xs():
        parts += _manifold_tie(tx, GY, ZB)
    return '\n'.join(parts)


def _dome_head(name, cx, cy, z0, d, h, color, n=16, k=4):
    """A rounded (pan/dome) screw head: a spherical cap Ø`d` × `h` standing on z0, with a Phillips cross recessed in
    its crown so it reads as a screw, not a disk."""
    R = (d * d / 4 + h * h) / (2 * h)                      # sphere radius through the rim + crown
    zc = z0 + h - R
    rings = []
    for m in range(k + 1):
        rr = d / 2 * (1 - m / (k + 0.5))
        zz = zc + math.sqrt(max(R * R - rr * rr, 0))
        rings.append([(cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n), zz)
                      for i in range(n)])
    P = lambda p: f'[{draw.mm(p[0])},{draw.mm(p[1])},{draw.mm(p[2])}]'
    L = [f'  # {name}', '  grp = ents.add_group', f'  grp.name = "{name}"', '  ge = grp.entities']
    base = rings[0]                                        # the cap's rim lies on z0
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            L.append(f'  ge.add_face({P(a_[i])}, {P(a_[j])}, {P(b_[j])}, {P(b_[i])})')
    L.append('  ge.add_face(' + ', '.join(P(p) for p in rings[-1]) + ')')
    L.append('  ge.add_face(' + ', '.join(P(p) for p in base) + ')')
    r, g, b = draw.hex_to_rgb(color)
    L += [f'  mat = model.materials["{name}"] || model.materials.add("{name}")',
          f'  mat.color = Sketchup::Color.new({r}, {g}, {b})',
          '  grp.material = mat', '']
    slot_l, slot_w = d * 0.55, d * 0.12
    out = ['\n'.join(L)]
    for k_, (w_, d_) in enumerate(((slot_l, slot_w), (slot_w, slot_l))):
        out.append(draw.ruby_box(f"{name} Phillips recess {k_}", cx - w_ / 2, cy - d_ / 2, z0 + h - 0.6, w_, d_, 0.65,
                                 color="#1A1A1A"))
    return out


def _carriage(xend, side, din):
    """One wheel carriage (2D Sheet 5 = the reference arrangement; `din` = +1 left beam end, -1 right).
    Two separate 0.190in 6061 wings, one each side of the beam, each carrying a Ø32 acetal wheel that pokes up
    through a slot in the wing. The Ø10 axle runs in X under the wing and bears on its underside; a formed saddle
    strap each side of the wheel cradles it, bolted up through the foot and the wing (M6 head under the foot,
    nyloc on the wing top).
    Each wing hangs on a 304 angle cheek through-bolted across the beam (SPRAY_CHEEK_*). Wheel and axle share one
    X station, SPRAY_CARRIAGE_X_C in from the beam end; the wings and the cheeks share one X footprint, SPRAY_CARRIAGE_X0 past the open beam end to SPRAY_CARRIAGE_X_IN in from it."""
    parts = []
    ww, wd, az = SPRAY_BAR_WHEEL_W, SPRAY_BAR_WHEEL_DIA, FLOOR + SPRAY_BAR_AXLE_RISE  # 20, 32, 36
    half = SPRAY_BAR_WHEEL_SP / 2          # 100 — wheel offset in Yd
    plate_z = FLOOR + SPRAY_CARRIAGE_PLATE_RISE   # wing underside = the axle top
    plate_t = SPRAY_CARRIAGE_PLATE_T
    plate_top = plate_z + plate_t
    cxc = xend + din * SPRAY_CARRIAGE_X_C   # wheel / axle CL
    clx0 = xend + din * SPRAY_CARRIAGE_X0 - (SPRAY_CARRIAGE_FOOT_W if din < 0 else 0)   # cheek + wing outboard X (one footprint)
    wx0, wx1 = clx0, clx0 + SPRAY_CARRIAGE_WING_W
    clamp_xs = [xend + din * (SPRAY_CARRIAGE_X0 + SPRAY_CHEEK_BOLT_EDGE + k * SPRAY_CHEEK_BOLT_XP) for k in (0, 1)]
    hr, chr_ = SPRAY_CARRIAGE_HOLE_D / 2, SPRAY_CHEEK_HOLE_D / 2
    sx_s = (cxc - SPRAY_CARRIAGE_SADDLE_DX, cxc + SPRAY_CARRIAGE_SADDLE_DX)

    for s in (-1, 1):                       # near (-Yd) + far (+Yd) wing
        cy = GY + s * half
        y_in, y_out = GY + s * SPRAY_CARRIAGE_WING_Y0, GY + s * (SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L)
        wy0, wy1 = min(y_in, y_out), max(y_in, y_out)
        holes = [(cxc - SPRAY_CARRIAGE_SLOT_W / 2, cy - SPRAY_CARRIAGE_SLOT_L / 2,
                  cxc + SPRAY_CARRIAGE_SLOT_W / 2, cy + SPRAY_CARRIAGE_SLOT_L / 2)]
        holes += [(sx_, cy + k * SPRAY_CARRIAGE_SADDLE_DY, hr) for sx_ in sx_s for k in (-1, 1)]
        holes += [(bx, GY + s * SPRAY_CHEEK_WING_Y, chr_) for bx in clamp_xs]
        inb, outb = (wx1, wx0) if din > 0 else (wx0, wx1)      # the inboard edge is notched round the axle head
        ny, nx = SPRAY_WING_NOTCH_W / 2, inb - din * SPRAY_WING_NOTCH_D
        outline = [(outb, wy0), (inb, wy0), (inb, cy - ny), (nx, cy - ny), (nx, cy + ny), (inb, cy + ny), (inb, wy1), (outb, wy1)]
        parts.append(draw.ruby_prism(f"Carriage Wing {side}", outline,
                                     plate_z, plate_t, color=C_ALUM, holes=holes))
        parts.append(draw.ruby_cylinder(f"Wheel {side}", cxc - ww / 2, cy, az, wd / 2, ww,
                                        color=C_NYLON, axis="x"))
        parts.append(draw.ruby_cylinder(f"Axle Pin 10mm {side}", cxc - SPRAY_CARRIAGE_AXLE_L / 2, cy, az,
                                        SPRAY_CARRIAGE_AXLE_D / 2, SPRAY_CARRIAGE_AXLE_L, color=C_BOLT, axis="x"))
        hx = cxc + din * SPRAY_CARRIAGE_AXLE_L / 2
        parts.append(draw.ruby_cylinder(f"Axle Pin head {side}", min(hx, hx + din * SPRAY_CARRIAGE_AXLE_HEAD_T), cy, az,
                                        SPRAY_CARRIAGE_AXLE_HEAD_D / 2, SPRAY_CARRIAGE_AXLE_HEAD_T, color=C_BOLT, axis="x"))
        for sx_ in sx_s:                    # a saddle either side of the wheel, 2 bolts straddling the axle
            parts.append(draw.ruby_prism(f"Axle Saddle {side}", spray_saddle_profile(cy, az, plate_z),
                                         sx_ - SPRAY_CARRIAGE_STRAP_W / 2, SPRAY_CARRIAGE_STRAP_W,
                                         color=C_CLAMP, axis="x"))
            for k in (-1, 1):
                by = cy + k * SPRAY_CARRIAGE_SADDLE_DY
                foot_z = plate_z - SPRAY_CARRIAGE_STRAP_T
                parts.append(draw.ruby_bolt(f"Axle Saddle Bolt M6 {side}", sx_, by, foot_z, plate_top - foot_z,   # head under the foot, nyloc on the wing top
                                            radius=SPRAY_CARRIAGE_BOLT_D / 2, color=C_BOLT, head="base", nut="far",
                                            spec="91287A137", nut_spec="93625A250"))

    # ── cheeks (Sheet 12): a 304 angle per wing — vertical leg on the beam face, through-bolted across the hollow beam
    # to the opposite cheek over a crush tube; horizontal leg on the wing top, bolted to it (head under the wing, nyloc on the leg top). Nothing sits under the beam. ──
    bw2, ct, cl = SPRAY_BAR_BEAM / 2, SPRAY_CHEEK_T, SPRAY_CHEEK_LEG
    cz0 = plate_top
    for s_ in (-1, 1):
        y_face = GY + s_ * bw2
        parts.append(draw.ruby_box(f"Cheek Angle Vertical Leg {side}", clx0, min(y_face, y_face + s_ * ct), cz0,
                                   SPRAY_CHEEK_L, ct, cl, color=C_CLAMP))
        parts.append(draw.ruby_box(f"Cheek Angle Horizontal Leg {side}", clx0, min(y_face, y_face + s_ * cl), cz0,
                                   SPRAY_CHEEK_L, cl, ct, color=C_CLAMP))
        for bx_ in clamp_xs:
            wy = GY + s_ * SPRAY_CHEEK_WING_Y
            parts.append(draw.ruby_flat_head(f"Cheek Wing Bolt M5 {side}", bx_, wy, plate_z,
                                             SPRAY_CHEEK_BOLT_D / 2, SPRAY_CHEEK_WING_BOLT_L, axis="z", head_end=-1, color=C_BOLT, spec="92125A212"))   # flat head, csk flush in the wing underside
            parts.append(draw.ruby_hex_nut(f"Cheek Wing Nyloc M5 {side}", bx_, wy, cz0 + ct, SPRAY_M5_AF,
                                           SPRAY_M5_NYLOC_H, color=C_BOLT))
    bz = FLOOR + SPRAY_CHEEK_BOLT_RISE
    g2 = SPRAY_CHEEK_GRIP / 2
    for bx_ in clamp_xs:
        parts.append(draw.ruby_cylinder(f"Cheek Through-Bolt M5 {side}", bx_, GY - g2, bz, SPRAY_CHEEK_BOLT_D / 2,
                                        SPRAY_CHEEK_BOLT_L, color=C_BOLT, axis="y"))
        parts.append(draw.ruby_hex_nut(f"Cheek Through-Bolt Head M5 {side}", bx_, GY - g2 - SPRAY_M5_HEAD_H, bz, SPRAY_M5_AF, SPRAY_M5_HEAD_H,
                                       axis="y", color=C_BOLT))
        parts.append(draw.ruby_hex_nut(f"Cheek Through-Bolt Nyloc M5 {side}", bx_, GY + g2, bz, SPRAY_M5_AF, SPRAY_M5_NYLOC_H, axis="y",
                                       color=C_BOLT))
        parts.append(draw.ruby_cylinder(f"Crush Tube {side}", bx_, GY - SPRAY_CRUSH_TUBE_L / 2, bz,
                                        SPRAY_CRUSH_TUBE_OD / 2, SPRAY_CRUSH_TUBE_L, color=C_CLAMP, axis="y"))
    return parts


def build_carriages(include_floor=True):
    parts = []
    parts += _carriage(XL, "L", 1)
    parts += _carriage(XR, "R", -1)
    if include_floor:
        # tray-floor reference patch (the wheels roll on this 2mm SS tray floor).
        # Omitted when embedded in the overview, which has its own processing tray.
        parts.append(draw.ruby_box("Tray Floor (ref)",
                                 XL - 60, GY - half_band(), 0,
                                 (XR - XL) + 120, 2 * half_band(), 2,
                                 color=C_TRAY, alpha=0.25))
    return '\n'.join(parts)


def half_band():
    return SPRAY_BAR_WHEEL_SP / 2 + 60                    # 160 — patch half-width in Yd


def build_carriage_one(xend, side, din):
    """One wheel carriage on its own tag (so a scene can show just one)."""
    return '\n'.join(_carriage(xend, side, din))


def tray_ref_patch():
    """The small tray-floor reference patch the wheels roll on — its OWN tag, shown
    only in the carriage-only scenes (the Combined / Processing Tray scenes have the
    REAL tray, so the ref patch would double up under the beam)."""
    return draw.ruby_box("Tray Floor (ref)",
                       XL - 60, GY - half_band(), FLOOR - 2,
                       (XR - XL) + 120, 2 * half_band(), 2,
                       color=C_TRAY, alpha=0.25)


# ── "Labeled" scene callouts (project rule: every .skp gets a Labeled scene) ──
SPRAYBAR_LABELS = [   # (instance name, text, leader Δx,Δy,Δz mm)
    ("Processing Tray", "PROCESSING TRAY", 500, -700, 700),
]
SPRAYBAR_POINT_LABELS = [   # (x,y,z,text,Δx,Δy,Δz), or (part name,text,Δx,Δy,Δz) for a tip on that part
    (1400, 1180,  ZT, "SPRAY BEAM\n(38 sq RHS, open ends + side 3/4-in LDPE manifold)", 0, -900,  650),
    (  XL, 1180,  60, "WHEEL CARRIAGE\n(saddle clamp + 2 wheels)", -750, -350, 600),
    (  XR, 1180,  60, "WHEEL CARRIAGE",                          700, -350,  600),  # 2nd (right) carriage
    ( 950, 1180,  18, f"SPRAY NOZZLES\n({SPRAY_BAR_N_NOZZLES} half-circle jets @ {SPRAY_BAR_NOZZLE_PITCH}mm)", 250, -950,  380),
    ("Ball-Joint Housing (igus GFSM-10)", "FEED POLE + BALL JOINT\n(igus GFSM-10, M10)",     700, -250,  800),
    ("Center Feed 90deg Barb Elbow", "CENTER FEED\n(barbed tee + 90-deg barbed elbow)", -600, -700,  650),
    ("Manifold Tie", f"MANIFOLD TIES\n({SPRAY_MANIFOLD_TIES} nylon @ {SPRAY_MANIFOLD_TIE_PITCH}mm)", -300, -600, 500),
    ("Manifold Figure-8 Clamp", "FOLD-BACK END\n(figure-8 clamp)", 300, 500, 400),
    (4550,   80,   0, "DRAIN SUMP",                             200, -600,  450),  # tray drain sump (near-right corner)
]


def spraybar_labels():
    """Ruby that adds in-model text callouts (with leaders) on the major parts, on
    the 'Labels' tag — instance-anchored at bounds top-centre + point-anchored."""
    rows = []
    for name, text, dx, dy, dz in SPRAYBAR_LABELS:
        rows.append(
            f'inst = entities.grep(Sketchup::ComponentInstance).find {{ |i| i.name == "{name}" }}\n'
            f'if inst\n'
            f'  bb = inst.bounds\n'
            f'  anc = Geom::Point3d.new(bb.center.x, bb.center.y, bb.max.z)\n'
            f'  txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'  txt.layer = model.layers["Labels"] rescue nil\n'
            f'end')
    for row in SPRAYBAR_POINT_LABELS:
        if isinstance(row[0], str):
            rows.append(draw.ruby_part_label(*row))
            continue
        x, y, z, text, dx, dy, dz = row
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


C_ANODIZED = "#8E9CB0"  # clear-anodized turned 6061 (arm adapter)


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _circle(r, n=24):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _hexagon(af):
    rc = af / math.sqrt(3)
    return [(rc * math.cos(math.pi / 3 * k), rc * math.sin(math.pi / 3 * k)) for k in range(6)]


def _axial(name, B, u, s0, s1, prof, color, bores=(), boss=None):
    """A prism on the arm axis `u` from station s0 to s1 (mm from the ball center B): `prof` is the section in the
    (X, u × X) plane. Each bore (shape, depth) is cut from the s0 face along the axis — shape a radius (round) or a
    section polygon (e.g. a slit); `boss` (prof, length) is a narrower prism grown on from the s1 face."""
    w = (0.0, u[2], -u[1])
    P = lambda a, b, s_: tuple(B[i] + s_ * u[i] + a * (1.0 if i == 0 else 0.0) + b * w[i] for i in range(3))
    pt = lambda p: f"[{draw.mm(p[0])},{draw.mm(p[1])},{draw.mm(p[2])}]"
    L = [f"  # {name}", "  grp = ents.add_group", f'  grp.name = "{name}"', "  ge = grp.entities",
         f"  vec = Geom::Vector3d.new({draw.mm((s1 - s0) * u[0])}, {draw.mm((s1 - s0) * u[1])}, {draw.mm((s1 - s0) * u[2])})",
         "  pf = ge.add_face(" + ", ".join(pt(P(a, b, s0)) for a, b in prof) + ")",
         "  pf.reverse! if pf.normal.dot(vec) < 0",
         "  pf.pushpull(vec.length)"]
    for shape, depth in bores:
        if isinstance(shape, (int, float)):
            L += [f"  hc = ge.add_circle({pt(P(0, 0, s0))}, vec, {draw.mm(shape)}, 24)",
                  "  hf = hc.map { |e| e.faces }.flatten.uniq.min_by { |ff| ff.area }"]
        else:
            L += ["  hf = ge.add_face(" + ", ".join(pt(P(a, b, s0)) for a, b in shape) + ")"]
        L += [f"  if hf; hf.reverse! if hf.normal.dot(vec) < 0; hf.pushpull({draw.mm(depth)}); end"]
    if boss:
        bprof, blen = boss
        L += ["  sf = ge.add_face(" + ", ".join(pt(P(a, b, s1)) for a, b in bprof) + ")",
              "  sf.reverse! if sf.normal.dot(vec) < 0",
              f"  sf.pushpull({draw.mm(blen)})"]
    rr, gg, bb = draw.hex_to_rgb(color)
    mat = draw.shared_mat_name(name, color, None)
    L += [f'  mat = model.materials["{mat}"] || model.materials.add("{mat}")',
          f"  mat.color = Sketchup::Color.new({rr}, {gg}, {bb})", "  mat.alpha = 1.0", "  grp.material = mat", ""]
    return "\n".join(L)


def build_feed_pole():
    parts = []
    cx = (XL + XR) / 2          # pole/joint X — beam center (POLE_X)
    by = GY                      # gantry Yd
    c_bolt = "#50505A"           # bolts / U-bolt
    c_ss = "#D8D0BC"             # SS ball + M12 stud

    # ── pole connection: igus igubal GFSM-10-AG-ES flange ball joint on the beam TOP face ──
    # 38mm square flange (= the beam width), 4 #10 self-drilling screws on a 26mm square into the beam top wall (no
    # internal beam access for nuts); M10 stainless ball stud, 40° pivot — nothing overhangs the ball.
    fw, ft, hp = SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_HOLE_PITCH / 2
    parts.append(draw.ruby_box("Pole Mount Flange (igus GFSM-10)",
                             cx - fw / 2, by - fw / 2, ZT, fw, fw, ft, color="#3A3A40"))
    for sxx in (cx - hp, cx + hp):
        for syy in (by - hp, by + hp):
            parts.append(draw.ruby_cylinder("Flange Self-Drilling Screw",
                                          sxx, syy, ZT + ft - SPRAY_JOINT_SCREW_L, SPRAY_JOINT_SCREW_D / 2,
                                          SPRAY_JOINT_SCREW_L, color=c_bolt, axis="z"))
            parts += _dome_head("Flange Screw Head (#10 rounded Phillips)", sxx, syy, ZT + ft,
                                SPRAY_JOINT_SCREW_HEAD_D, SPRAY_JOINT_SCREW_HEAD_H, c_bolt)
    # housing dome around the ball (igumid G)
    parts.append(draw.ruby_cylinder("Ball-Joint Housing (igus GFSM-10)",
                                  cx, by, ZT + ft, SPRAY_JOINT_DOME_D / 2, SPRAY_JOINT_BALL_Z + 8 - ft, color="#3A3A40", axis="z"))

    # ── articulated stud + arm (Sheet 14) + telescoping pole to the operator ──
    # One axis from the ball center to the operator's hand: the M10 stud, the jam nut, the turned adapter on the
    # stud's last SPRAY_ARM_STUD_ENGAGE of thread, the slit arm tube over the adapter spigot (butting its shoulder),
    # the clamp collar centered on the spigot, then the pole from the tube's top end.
    op_y, op_z = SPRAY_POLE_HAND_YD, SPRAY_POLE_HAND_Z
    ball_z = ZT + SPRAY_JOINT_BALL_Z    # ball center inside the housing
    B = (cx, by, ball_z)
    O = (cx, op_y, op_z)
    u = _unit((0.0, op_y - by, op_z - ball_z))
    at = lambda s_: tuple(B[i] + s_ * u[i] for i in range(3))
    s_nut = SPRAY_ARM_STUD_TIP - SPRAY_ARM_STUD_ENGAGE - SPRAY_ARM_JAMNUT_H
    s_adp = SPRAY_ARM_STUD_TIP - SPRAY_ARM_STUD_ENGAGE            # adapter bottom face
    s_sh = s_adp + SPRAY_ARM_ADAPTER_BODY_L                        # adapter shoulder = tube bottom end
    s_col = s_sh + (SPRAY_ARM_ADAPTER_SPIGOT_L - SPRAY_ARM_COLLAR_W) / 2
    s_top = s_sh + SPRAY_ARM_TUBE_L                                # tube top end = pole joint
    parts.append(draw.ruby_pipe("Ball-Joint Stud (M10)", B, at(SPRAY_ARM_STUD_TIP), SPRAY_JOINT_STUD_D / 2, color=c_ss))
    parts.append(_axial("Arm M10 Jam Nut", B, u, s_nut, s_adp, _hexagon(SPRAY_ARM_JAMNUT_AF), c_bolt,
                        bores=[(SPRAY_JOINT_STUD_D / 2, SPRAY_ARM_JAMNUT_H)]))
    parts.append(_axial("Arm Adapter (turned 6061)", B, u, s_adp, s_sh, _circle(SPRAY_ARM_ADAPTER_BODY_D / 2),
                        C_ANODIZED, bores=[(SPRAY_ARM_TAP_DRILL_D / 2, SPRAY_ARM_TAP_L)],
                        boss=(_circle(SPRAY_ARM_ADAPTER_SPIGOT_D / 2), SPRAY_ARM_ADAPTER_SPIGOT_L)))
    ro, ri, hw = SPRAY_ARM_TUBE_OD / 2, SPRAY_ARM_TUBE_ID / 2, SPRAY_ARM_SLIT_W / 2
    slit = [(-ro, -hw), (-ri, -hw), (-ri, hw), (-ro, hw)]            # through the wall on the -X side (hose on +X)
    parts.append(_axial("Arm Tube (25 OD Al)", B, u, s_sh, s_top, _circle(ro), C_ALUM,
                        bores=[(ri, s_top - s_sh), (slit, SPRAY_ARM_SLIT_L)]))
    parts.append(_axial("Arm Clamp Collar (Ruland CL-16)", B, u, s_col, s_col + SPRAY_ARM_COLLAR_W,
                        _circle(SPRAY_ARM_COLLAR_OD / 2), C_FITTING, bores=[(SPRAY_ARM_TUBE_OD / 2, SPRAY_ARM_COLLAR_W)]))
    # telescoping pole (thinner) continuing to the operator's hand
    parts.append(draw.ruby_pipe("Telescoping Pole", at(s_top), O, 11, color=C_ALUM))
    # T-handle at the operator end
    parts.append(draw.ruby_cylinder("Pole Handle",
                                  cx - 90, op_y, op_z, 9, 180, color=C_STEEL, axis="x"))

    # ── water feed: the blue hose runs down the pole and makes a SINGLE center feed
    #    into the side poly manifold at the beam center (Option 1 — the ¾" manifold is
    #    over-bored for the 3.5 GPM flow, so pressure holds uniform end-to-end from one
    #    feed; no distribution manifold or feed-tube fan needed). ──
    BH = SPRAY_BAR_BEAM_H
    poly_cy = GY + S / 2 + SPRAY_BAR_POLY_OD / 2 + SPRAY_FEED_TEE_OFF   # manifold Yd at the tee
    poly_cz = ZB + BH / 2                            # side manifold Z (beam mid-height)
    # hose down the pole, over the beam top and DOWN onto the 1/2in x 1/2in 90° barbed elbow, which turns it into a
    # short hose stub on the branch of the reducing barbed tee spliced into the manifold at the beam CL (Sheet 7).
    # The branch points +Yd, level with the manifold, so nothing stands above the beam top but the hose itself.
    M = at(s_top)                            # tube top = pole joint
    A = (cx, by - SPRAY_FEED_HOSE_ARM_DY, ball_z + SPRAY_FEED_HOSE_RISE)   # arm base, near the ball joint
    hr = SPRAY_FEED_HOSE_OD / 2
    hoff = SPRAY_ARM_COLLAR_OD / 2 + hr      # clamp-collar radius + hose radius — the hose clears the collar
    ey = poly_cy + SPRAY_FEED_ELBOW_Y        # elbow corner Yd
    barb_r = SPRAY_FEED_HOSE_ID / 2 + 1.5    # 1/2in barb ridge
    parts.append(draw.ruby_mixed_pipe_run("Feed Hose (upper)",
                              [feed_hose_top(), (cx + hoff, M[1], M[2])], hr))
    parts.append(draw.ruby_mixed_pipe_run("Feed Hose (lower)",
                              [(cx + hoff, M[1], M[2]), (cx + hoff, A[1], A[2]), (cx + hoff, by + 5, A[2]),
                               (cx, by + 5 + hoff, A[2]), (cx, ey, A[2]),
                               (cx, ey, poly_cz + SPRAY_FEED_ELBOW_LEG - SPRAY_FEED_BARB_IN)], hr))
    # reducing barbed tee: run body on the manifold, 1/2in branch barb pointing +Yd
    parts.append(draw.ruby_cylinder("Center Feed Barbed Tee", cx - SPRAY_FEED_TEE_L / 2, poly_cy, poly_cz,
                                    SPRAY_FEED_TEE_D / 2, SPRAY_FEED_TEE_L, color=C_FITTING, axis="x"))
    parts.append(draw.ruby_cylinder("Center Feed Tee Outlet Barb", cx, poly_cy, poly_cz, barb_r, SPRAY_FEED_TEE_BRANCH,
                                    color=C_FITTING, axis="y"))
    stub_y0 = poly_cy + SPRAY_FEED_TEE_BRANCH - SPRAY_FEED_BARB_IN
    parts.append(draw.ruby_mixed_pipe_run("Feed Hose Stub", [(cx, stub_y0, poly_cz),
                                                              (cx, stub_y0 + SPRAY_FEED_STUB_L, poly_cz)], hr))
    # 90° barbed elbow: body round the corner, a 1/2in barb each leg (into the stub -Yd, into the supply hose +Z)
    body = SPRAY_FEED_ELBOW_LEG - SPRAY_FEED_BARB_IN
    parts.append(draw.ruby_pipe_run("Center Feed 90deg Barb Elbow",
                                    [(cx, ey - body, poly_cz), (cx, ey, poly_cz), (cx, ey, poly_cz + body)],
                                    SPRAY_FEED_ELBOW_D / 2, color=C_FITTING, elbow_r=SPRAY_FEED_ELBOW_D / 2))
    parts.append(draw.ruby_cylinder("Center Feed Elbow Barb", cx, ey - SPRAY_FEED_ELBOW_LEG, poly_cz, barb_r,
                                    SPRAY_FEED_BARB_IN, color=C_FITTING, axis="y"))
    parts.append(draw.ruby_cylinder("Center Feed Elbow Barb", cx, ey, poly_cz + body, barb_r,
                                    SPRAY_FEED_BARB_IN, color=C_FITTING, axis="z"))
    # UV-black zip-tie loops binding the hose to the pole at ~200mm intervals (report §3.12)
    for q1, q2 in ((feed_hose_top(), M), (M, A)):
        dd = (0.0, q2[1] - q1[1], q2[2] - q1[2])
        seg_l = math.sqrt(dd[1] ** 2 + dd[2] ** 2)
        vl = math.sqrt(dd[2] ** 2 + dd[1] ** 2)
        vh = (0.0, dd[2] / vl, -dd[1] / vl)          # in-plane axis ⟂ to pole and to X
        nt = max(1, int(round(seg_l / 200)))
        for s in range(nt):
            t = (s + 0.5) / nt
            # loop centerd on the combined bundle (shifted toward the larger pole),
            # with enough perpendicular radius to clear the Ø25 arm tube
            cyz = (cx + (hoff + hr - 12.7) / 2, q1[1] + t * dd[1], q1[2] + t * dd[2])
            loop = []
            for k in range(10):
                th = 2 * math.pi * k / 10
                ca, sb = (hoff + hr + 12.7) / 2 + 1.5, 16.5 * math.sin(th)
                ca *= math.cos(th)
                loop.append((cyz[0] + ca, cyz[1] + sb * vh[1], cyz[2] + sb * vh[2]))
            for k in range(10):
                parts.append(draw.ruby_pipe("Zip Tie", loop[k], loop[(k + 1) % 10], 1.2,
                                          color=C_TIE, n=6))
    return '\n'.join(parts)


def feed_hose_top():
    """Where the feed hose leaves the pole for the coiled supply hose: beside the pole, SPRAY_HOSE_LEAVE below the T-handle bar."""
    cx = (MXL + MXR) / 2
    ball, hand = (GY, ZT + SPRAY_JOINT_BALL_Z), (SPRAY_POLE_HAND_YD, SPRAY_POLE_HAND_Z)
    t = SPRAY_HOSE_LEAVE / math.dist(ball, hand)
    return (cx + (SPRAY_ARM_COLLAR_OD + SPRAY_FEED_HOSE_OD) / 2, hand[0] + t * (ball[0] - hand[0]), hand[1] + t * (ball[1] - hand[1]))


def build_tray():
    """The 304 SS processing tray the gantry rolls in, drawn as a faint CONTEXT ghost so the
    spray bar reads inside it. OWNED by overview (ov.processing_tray) — call it ghosted so the
    spray-bar model shows the SAME sloped pan the overview does (was a flat simplified
    copy here, which drifted from the real sloped tray)."""
    import generate_pinhole_water_panel as pw   # late import breaks the sb<->pw cycle (pw imports sb)
    return pw.processing_tray(alpha=0.35)


def spray_bar():
    """The spray-bar gantry as ONE context blob (beam + carriages + feed pole). SINGLE OWNER —
    overview, water (pw), and construction all draw it via sb.spray_bar() (was duplicated as
    identical ov.spray_bar / pw.spray_bar wrappers). This model's own generate_ruby() draws the
    pieces as separate tagged components for the focused spray-bar view."""
    return '\n'.join([build_beam(), build_carriages(include_floor=False), build_feed_pole()])


def generate_ruby():
    comps = [
        draw.component("Spray Beam", "Beam", build_beam()),
        draw.component("Wheel Carriage L", "Carriage L", build_carriage_one(XL, "L", 1)),
        draw.component("Wheel Carriage R", "Carriage R", build_carriage_one(XR, "R", -1)),
        draw.component("Tray Floor Ref", "Tray Ref", tray_ref_patch()),
        draw.component("Feed & Push Pole", "Feed & Pole", build_feed_pole()),
        draw.component("Processing Tray", "Tray", build_tray()),
    ]
    body = '\n'.join(comps)
    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'
    full = ["Beam", "Carriage L", "Carriage R", "Feed & Pole", "Tray"]  # no Tray Ref
    # (name, visible tags, optional close-up target [x,y,z,standoff] mm or None)
    scenes = [
        ("Overview", full, None),   # full assembly — listed first (was "Combined")
        ("Beam", ["Beam"], None),
        ("Carriage Assembly", ["Beam", "Carriage L", "Carriage R", "Tray Ref"], None),
        ("One Carriage", ["Carriage L"], (XL, GY, 55, 480)),
        ("Pole & Ball Joint", ["Beam", "Feed & Pole"], None),
        ("Processing Tray", ["Tray", "Beam", "Carriage L", "Carriage R"], None),
        ("Labeled", full + ["Labels"], None),
    ]

    def scene_lit(n, tags, tgt):
        tg = '[' + ', '.join(f'"{t}"' for t in tags) + ']'
        cam = 'nil' if tgt is None else \
            f'[{draw.mm(tgt[0])}, {draw.mm(tgt[1])}, {draw.mm(tgt[2])}, {draw.mm(tgt[3])}]'
        return f'["{n}", {tg}, {cam}]'
    scenes_ruby = '[' + ', '.join(scene_lit(*s) for s in scenes) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Spraybar Model",
        "The processing tray provides the containment surface and the spray bar delivers even "
        "water distribution across the full print width.",
        draw.model_uid("spraybar"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Spray-Bar Gantry", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# Idempotent rebuild: erase all prior groups/instances.
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
{tags_ruby}

{body}

# ── "Labeled" scene callouts (Labels tag — shown only in the "Labeled" scene) ──
{spraybar_labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

dir = Geom::Vector3d.new(0.5, -0.78, 0.38); dir.normalize!

{scenes_ruby}.each {{ |name, tags, tgt|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  if tgt
    # close-up: aim at the target with a tight standoff (no zoom_extents); use a
    # direction nearly PERPENDICULAR to the beam (mostly −Y) so the carriage reads
    # rather than the beam vanishing down the line of sight.
    t = Geom::Point3d.new(tgt[0], tgt[1], tgt[2])
    cdir = Geom::Vector3d.new(0.18, -0.88, 0.44); cdir.normalize!
    model.active_view.camera = Sketchup::Camera.new(t.offset(cdir, tgt[3]), t, Z_AXIS)
  else
    # frame just this scene's visible geometry (the tray is much larger than the bar)
    ctr = model.bounds.center
    eye = ctr.offset(dir, model.bounds.diagonal * 1.4)
    model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
    model.active_view.zoom_extents
  end
  page = model.pages.add(name)
  page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}

model.commit_operation
{{ success: true, model: "Spray-Bar Gantry",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the TBS-001 Spray-Bar Gantry SketchUp model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/spraybar.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby to the ACTIVE SketchUp document "
                             "(clears it first - open a NEW doc before sending)")
    args = parser.parse_args()

    ruby = generate_ruby()
    if args.save:
        out = os.path.join(os.path.dirname(__file__), "spraybar.rb")
        with open(out, "w") as f:
            f.write(ruby)
        print(f"  {out} saved ({len(ruby)} bytes)")
    if args.send:
        from sketchup_client import send_model, SketchupError
        try:
            print(f"  SketchUp: {send_model(ruby)}")
        except SketchupError as e:
            print(f"  error: {e}", file=sys.stderr)
            sys.exit(1)
    if not args.save and not args.send:
        print(ruby)
