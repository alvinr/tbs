#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the TBS-001 Electrical / Power System SketchUp model (logical model: electrical).

The missing subsystem model: solar generation -> storage -> distribution -> loads.
REUSES the helpers and conventions from the Overview generator
(generate_sketchup_model.py) — same component/tag/scene structure, shared iso camera,
material-sharing-by-color, and `tbs_constants`. Higher fidelity than the overview's
coarse `ov.electrical()`: a ghosted enclosure + distinct internals, the (otherwise
unmodeled) ground solar array, and color-coded circuit runs to ghosted loads.

Tags / scenes:
    Context        ghost container — on in every scene
    Context Loads  faint ghost loads (Fan A, Fan B wall box) + chem-prep shelf + transport-stay locks (clearance refs) —
                   off in the close-up Power Core / External Panel scenes
    Solar Array    3x 200W panels on a 30deg ground tilt frame + PV run
    Power Core     ghosted enclosure + MPPT / fuse block / busbars / disconnect
    Battery        100Ah pack (+ ghost 2nd) + contactor + MRBF main fuse
    External Panel penetration box + MC4 / NEMA inlet / WR cooler outlet + E-stop
    Inverter       Circuit-E 12->120V inverter
    Circuit Runs   ceiling trunking spine + 7 color-coded circuits (A,B,C1,C2,D,E,F) to the loads
  Scenes: Overview, Power Core, Distribution, External Panel, Labeled.

Usage:
    python3 src/models/generate_electrical_model.py --save        # write electrical.rb
    python3 src/models/generate_electrical_model.py --save --send # + send to ACTIVE doc

NOTE: --send builds into the ACTIVE SketchUp document (it clears it first). Open a
NEW blank document before sending so the Overview model isn't overwritten, then save
the result as models/electrical.skp.
"""
import math
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path += [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", q) for q in ("cad", "generators")]
import generate_sketchup_model as ov   # helpers + conventions (Overview)
import tbs_draw as draw                          # shared drawing/material primitives
import electrical_ac as ac
import electrical_hoods as hoods
from tbs_constants import (BA_SHELF_FUSE_SLOT, BUSBAR_SCREW_L_POS, BUSBAR_POS_SPACER, CONTACTOR_BLOCK, CONTACTOR_BLOCK_SCREWS, CONTACTOR_FOOT_T, CONTACTOR_HOLES,
                           CONTACTOR_YD, EP_FASCIA_CLR, EP_FASCIA_SCREW_Z, IP65_SCREWS, IP65_WASHER_N, IP65_WASHER_T, M6006_FLANGE_T, M6006_HOLE_D, M6006_REAR_D,
                           M6006_SCREW_P, M6006_STUD_DX, MRBF_POST_IN, MRBF_TURN_DEG, TEENUT_M6_BARREL_D, TEENUT_M6_CBORE_DEPTH, TEENUT_M6_FLANGE_D, TEENUT_M6_FLANGE_T,
                           TEENUT_M6_L, BUSBAR_STUD_PROUD, BUSBAR_POS_SPACER_D, M6006_STUD_L, IP65_WASHER_OD, WS10_D, WS10_HEAD_D, WS10_HEAD_H, WS10_L, WS8_L)
from tbs_constants import ANL_BASE_T, ESTOP_BODY_UP, FUSE4_BODY, FUSE4_EAR_H, FUSE4_EAR_W, FUSE4_H, FUSE4_HOLE_IN, FUSE4_L, FUSE4_STUD_BOX, FUSE4_W, WS8_L_SHORT
from tbs_constants import RELAY_MOD_W, RELAY_MOD_D, RELAY_MOD_H, CORD_GRIP_D, CORD_GRIP_L, CABLE_2_0_R, ANL_BLK_L, ANL_BLK_W, ANL_BLK_H
from tbs_constants import (BA_SHELF_BACK, BA_SHELF_SIDE, EP_CLIP_L, EP_CLIP_LIP_DZ, EP_CLIP_SCREW_IN, EP_FACE_YD, EP_LIP_SCREW_Z, EP_LIP_SCREW_Z_R, EP_STUDS, SKID_BLOCK_SCREW_L, SMS14_L,
                           STEEL_ANGLE_LEG, STEEL_ANGLE_T, WS8_D)
from tbs_constants import (EP_LIP_TOP_L, EP_LIP_TOP_R, EP_TONGUE_YD, FAN_CONV_D, FAN_CONV_FOOT_T, FAN_CONV_H, FAN_CONV_W, FAN_CONV_X,
                           FAN_CONV_Z, FAN_HOLD_AT, FAN_HOLD_BASE, FAN_HOLD_COVER_H, FAN_HOLD_COVER_L, FAN_HOLD_L, FAN_HOLD_W, FAN_SW_AT, FAN_SW_DX, FAN_SW_PLATE_H,
                           FAN_SW_PLATE_T, FAN_SW_PLATE_W, FAN_XM_CUT_X, FAN_XM_H, FAN_XM_Z0, TOGGLE_BODY_D, TOGGLE_BODY_H, TOGGLE_BODY_W, TOGGLE_BUSH_D, TOGGLE_BUSH_L,
                           TOGGLE_D, TOGGLE_L)
from tbs_constants import C_PV_POS, BV05_Z, SWITCH_LOOP_CABLE_OD, EQPANEL_T, SAFE_XS
from tbs_constants import FUSEBLK_SLOT_X, FUSEBLK_SLOT, FUSEBLK_H
from tbs_constants import CABLE_2_0_BEND, IP65_ENCL_YD, EP_RISER_X, EP_RISER_W, EP_RISER_D
from tbs_constants import CEIL_TRUNK_YD0, CEIL_TRUNK_YD1, CEIL_TRUNK_Z0, CEIL_TRUNK_Z1, CEIL_TRUNK_SCREW_Z, TOP_RAIL_Z0, TOP_RAIL_NEAR_YD0, CONTAINER_TOP_RAIL
from tbs_constants import IP65_PLATE_YD, IP65_PLATE_T, IP65_PLATE_INSET, BUSBAR_BODY_INSET, BUSBAR_HOLE_INSET, BUSBAR_FLANGE_T, BUSBAR_SCREW_L
from tbs_constants import M5_PAN_HEAD_D, M5_PAN_HEAD_H, M5_WASHER_OD, M5_WASHER_T, M5_NYLOC_AF, M5_NYLOC_H
from tbs_constants import RELAY_TAB_W, RELAY_TAB_HOLE_D, RELAY_TAB_L, RELAY_TAB_HOLE_IN, RELAY_TAB_T, RELAY_PACKER_N, RELAY_CX, RELAY_SCREW_L, RELAY_SCREW_HEAD_D, RELAY_SCREW_HEAD_H
from tbs_constants import IBC_BC_SCREW_D, IBC_BC_SCREW_L, SMS14_D
from tbs_constants import DUCT_SHEET_T, DUCT_LIP_W, DUCT_LIP_HALF, DUCT_LIP_NOTCH, DUCT_LIP_SCR_R, DUCT_LIP_SCR_P, DUCT_LIP_WASHER_N
from tbs_constants import END_WALL_T, FAN_B_ADAPT_W, FAN_B_ADAPT_H, FAN_B_ADAPT_T, FAN_B_ADAPT_SCR_Y, FAN_B_ADAPT_SCR_Z, LOUVRE_STUD_TRIM
from tbs_constants import (PWR_HOOD_CAP_AF, PWR_HOOD_CAP_H, PWR_HOOD_NUT_H, PWR_HOOD_ROD_D, PWR_HOOD_ROD_HOLE, PWR_HOOD_ROD_IN, PWR_HOOD_ROD_L,
                           PWR_HOOD_ROD_Y0, PWR_HOOD_SEAL_OD, PWR_HOOD_SEAL_T, PWR_HOOD_WASHER_T)
from tbs_constants import FAN_B_DUCT_DEPTH, FAN_A_BOX_D, FAN_A_BOX_T, FAN_A_BOX_FACE, FAN_A_BOX_TEK, LOUVRE_W, LOUVRE_H, LOUVRE_T, LOUVRE_CUT_W, LOUVRE_CUT_H, LOUVRE_STUD_PX, LOUVRE_STUD_PZ, LOUVRE_STUD_D, LOUVRE_STUD_L, LOUVRE_HOOD, LOUVRE_FILTER_D, BA_X, BA_PACK_W, EP_CTRL_FACE_YD, ESTOP_BTN_D, ESTOP_BTN_L, ESTOP_NECK_D, ESTOP_PROUD, ESTOP_BODY_W, ESTOP_BODY_H, ESTOP_BODY_D, ESTOP_HOLE_D, ESTOP_PLATE_W, ESTOP_PLATE_H, ESTOP_PLATE_T, ESTOP_WINDOW_W, ESTOP_WINDOW_H, EP_ESTOP_DX, EP_ESTOP_Z, LED_CH_W, LED_CH_H, IP65_ENCL_W, IP65_ENCL_H, IP65_ENCL_D, IP65_ENCL_X, IP65_ENCL_Z0, SOLAR_ARRAY_Z, SOLAR_GAP, SOLAR_N, SOLAR_PANEL_L, SOLAR_PANEL_T, SOLAR_PANEL_W, SOLAR_TILT_DEG, WALL_T, C_LEN, FAN_DIAM, EP_X, EP_W, EP_H_LO, EP_H_HI, EP_POST_Z, PV_DISC_Z, EP_DISC_Z, BA_H_LO, BA_H_HI, BA_D, PWR_PANEL_X, PWR_PANEL_W, PWR_PANEL_H, PWR_PANEL_Z, PWR_PANEL_D, PWR_PANEL_BOX_D, PWR_PANEL_SHROUD_T, PWR_PANEL_FACE_Y, PWR_PANEL_FLANGE, PWR_PANEL_COVER_D, PWR_PANEL_COVER_T, PP_ESTOP_XY, PP_DUPLEX, PP_DUPLEX_COVER, INVERTER_X, INVERTER_Z, INVERTER_W, INVERTER_H, INVERTER_D, INV_TERM_DX, INV_TERM_UP, INV_TERM_W, INV_TERM_YD, SOLAR_ARRAY_X, SOLAR_ARRAY_YD, MPPT_W, MPPT_D, MPPT_H, FUSEBLK_W, FUSEBLK_D, BUSBAR_L, BUSBAR_W, BUSBAR_H, M6006_FACE, M6006_BODY_D, M6006_KNOB_L, M6006_DIAL_D, M6006_PADDLE_W, CONTACTOR_W, CONTACTOR_D, CONTACTOR_H, MRBF_L, MRBF_W, MRBF_H, CONTACTOR_X, SHORE_CHG_X, SHORE_CHG_Z, SHORE_CHG_W, SHORE_CHG_D, SHORE_CHG_H, BA_STACK_Z2, BA_SHELF_T, FAN_A_YD, FAN_A_H, FAN_A_EXT_FRAME, FAN_B_YD, FAN_B_H, FAN_BODY_D, FAN_FRAME_W, FAN_FRAME_H, FAN_VENTURI_D, FAN_HOLE_SP, FAN_HOLE_SP_V, FAN_FLANGE_T, DUCT_DEPTH, DUCT_HEIGHT, EVAP_W, EVAP_D, EVAP_H, EVAP_DUCT_X, EVAP_DUCT_Z, EVAP_DUCT_D, EVAP_BOX_X0, EVAP_BOX_X1, EVAP_BOX_Z0, EVAP_BOX_Z1, EVAP_BOX_D, EVAP_BOX_T, EVAP_BAFFLE_YD, EVAP_BAFFLE_GAP, EVAP_COUPLING_L, PULL_CORD_BOTTOM_Z, EVAP_BOX_FLANGE, EVAP_BOX_YD0, EVAP_WALL_BAR_T, EVAP_WALL_BAR_W, EVAP_WALL_BAR_L, EVAP_WALL_BOLT_DX, EVAP_WALL_BOLT_D, EVAP_STUB_OD, EVAP_STUB_RECESS, EVAP_STUB_L, EVAP_PLATE_HOLE_D, CONTAINER_CORRUGATION_DEPTH
from tbs_constants import (OUTLET_D, OUTLET_FACE, OUTLET_GASKET, OUTLET_L, OUTLET_SCREW_PITCH, OUTLET_STRAP_L, OUTLET_STRAP_T, OUTLET_STRAP_W, OUTLET_W, PP_DUPLEX_COVER_D,
                           PP_DUPLEX_COVER_T, PV_BUS_BASE_H, PV_BUS_BODY_L, PV_BUS_BOLT_HOLE, PV_BUS_COVER_L, PV_BUS_COVER_T, PV_BUS_H, PV_BUS_L, PV_BUS_MOUNT, PV_BUS_TERM,
                           PV_BUS_W, PV_CABLE_OD, PV_HOOD_HOLE, PV_PIGTAIL_SCREW, PV_PLUG_D, PV_PLUG_L, RING8_D)
from electrical_at import (BAR_LANDS, BATTERY_LUGS, BATTERY_NEG, BATTERY_POS, BOND_FOOT, BOND_LUG, BUS_AT, BUS_STUD_Z, BUS_Z0, CCT, CCT_BEND, CCT_FUSE, CCT_TRUNK_YD,  # noqa: E402, F401
                           CCT_TRUNK_Z, CCT_WALL_YD, CCT_WIRE_R, CHG_FUSE_X0, CHG_FUSE_Z0, CHG_LINE_R, CHG_LINK_LUG, CHG_LUG_BARREL, CHG_LUG_WAY, CHG_LUG_Z,
                           CONTACTOR_BODY_UP, CONTACTOR_FOOT_UP, CONTACTOR_STUDS, EP_CLIPS, EP_FASCIA_H, EP_FASCIA_HOLES, EP_FASCIA_W, EP_FASCIA_X0, EP_FASCIA_Z0, EP_GLANDS,
                           EP_LIP_D, EP_LIP_H, EP_LIP_VALVE_NOTCH_D, EP_LIP_VALVE_NOTCH_HALF, EP_PLY_X0, EP_PLY_X1, EP_SPLASH_D, EP_TOP_Z, EP_WIRES, FAN_SUP_WIRES, FUSE4_X0,
                           FUSE4_Z0, FUSE_STUD, GLAND_NUT_T, GLAND_SIZE, GND_R, INV_DISC_CX, INV_DISC_CZ, INV_FUSE_X0, INV_FUSE_Z0, IP65_SHEET_T, LED_ENDS, LED_PANELS,
                           LOADS, MC4_FEED_Z, MC4_PAIR_VF, MC4_STUB, MC4_STUB_OUT, MPPT_XM_HOLES, MSW_X, NEG_STUD, OUTLET_X, OUTLET_Z, POS_STUDS, PP_IN_Y, PUMP_FEED_BEND,
                           PUMP_FEED_R, PV_BUS_C, PV_DROP_X, PV_FEED_YD, PV_LINE_R, PV_LUG_REACH, RET_BEND, RM_TOP, RM_X0, RM_Y0, RM_Z0, SAFE_ENDS, SHORE_LEAD_R, TRUNK_Z,
                           WALL, _DISC_X, _FANB_BOX_X, _FAN_A_X, _FAN_FLT, _FAN_PT, _FBLK_FACE, _FBLK_X0, _FBLK_YD, _FBLK_Z0, _FBLK_Z1, _MC4M_X, _MC4P_X, _PVX, _TERM_YD,
                           _run_points, _slot_xz, anl_block_holes, battery_shelf_screws, bus_stud, cooler_cord_points, ep_backing_notches, ep_clips, ep_riser_pieces,
                           ep_strap_slots, fan_b_flex_points, fan_body_x, fan_conv_holes, fan_switch_window, fan_xm_clips, fuse4_holes, light_runs, neg_screw, off_trunk,
                           on_lip, pull_switch_glands, pull_switch_jumper_points, pv_bus_end, pv_bus_screw, relay_coil_points, riser_fix_zs, riser_top, run_phases,
                           solar_cable_points, terminal_lands, trunk_screw_xs, trunk_span, wall_backing, wire_points)
from electrical_labels import (ELEC_POINT_LABELS)  # noqa: E402, F401

TAGS = ["Context", "Context Loads", "Solar Array", "Power Core", "Battery", "External Panel",
        "Inverter", "Circuit Runs", "Clips", "Lighting", "Labels"]


OUTLET_BACK_YD = PWR_PANEL_FACE_Y - OUTLET_GASKET[2] - OUTLET_STRAP_T - OUTLET_FACE + OUTLET_D   # back of the cooler outlet, behind the face plate


# ── Load fixtures — geometry MATCHES the overview's lighting_wiring() (the plan) ──
# White LED (Cct F): 2 COB strips over the tray + 2 rotated 90° bracketing the plumbing corridor
# (tbs_constants WHITE_LED_*). (x0,y0,w_x,w_yd)
# Ceiling pull-cord switches (D, F) — in the ~80mm clear band ahead of the pinhole wall, left of the
# cooler-inlet take-off and right of the power panel's left edge, clear of the transport swing (tbs_constants PULL_SW_X). Single-sourced so electrical + overview draw the SAME switches.
from tbs_constants import PULL_SW_X, PULL_SW_YD    # noqa: E402 — single-sourced (3D + every 2D sheet)

# Fan A on the sealed end wall; Fan B terminates at a fixed WALL BOX (the fan itself is
# on the swing panel, reached by a flex connector — not part of the rigid conduit).
from tbs_constants import PANEL_FAN_PLY_T as FAN_B_BAND_T   # bare Fan-B ply band; exterior face X=0
from tbs_constants import MPPT_X, MPPT_Z, MPPT_XC, MPPT_XM_Z0, MPPT_XM_H, MPPT_PLATE, MPPT_PLATE_T, MPPT_COVER
from tbs_constants import INV_SCREWS, INV_FOOT_T, MPPT_SCREWS, MPPT_FOOT_T
from tbs_constants import BA_STRAP_W, BA_STRAP_T, BA_STRAP_Z, BA_FRONT_YD
from tbs_constants import TEENUT_M8_FLANGE_T, TEENUT_M8_FLANGE_D, TEENUT_M8_BARREL_L, TEENUT_M8_BARREL_D, FAN_B_ADAPT_SCR_L


# ── Blue Sea 5026 fuse block, drawn COVER OFF (eng-specs/5026.jpg): long axis along X, negative-bus end at −X
# (12 #8-32 screws + a stud), 12 ATO slots in 6 pairs, two + studs at +X. Odd slots land their circuit on a screw on
# the TOP edge, even slots on the BOTTOM edge — the ceiling circuits (A B D F) leave up, C1 C2 E leave down. ──
FUSE_ORDER = ["A", "B", "C1", "C2", "D", "E", "F"]




RM_FACE = RM_Y0 + RELAY_MOD_D


from tbs_constants import PP_INLET_HOLE  # noqa: E402
from tbs_constants import MSW_BOX_W, MSW_BOX_H, MSW_BOX_D, MSW_BOX_EAR_SPAN, MSW_BOX_EAR_T, MSW_BOX_ZC
from tbs_constants import CD_STUD_M4_D, CD_STUD_M4_L, CD_STUD_M4_WASHER_D, CD_STUD_M4_WASHER_T, CD_STUD_M4_NUT_AF, CD_STUD_M4_NUT_H
from tbs_constants import CD_STUD_M5_D, CD_STUD_M5_L, CD_NUT_M5_FLANGE_D, CD_NUT_M5_H, FASTENERS, SMS14_L, WS6_L


PV_MPPT_X = EP_X + 200                    # the MPPT's PV inputs sit about here (the PV leads' MPPT end, fixed)
_PVD_RZ = PV_DISC_Z + 35                  # PV-disconnect REAR terminal Z = box mid-height (rear-wired)


def gland(name, inside=False):
    """(x, yd, z) where a cable meets its gland: the gland's outer end, or its nut's inner face."""
    side, size, x, y = EP_GLANDS[name]
    out = GLAND_SIZE[size][2]
    d = -(IP65_SHEET_T + GLAND_NUT_T) if inside else out
    return x, y, IP65_ENCL_Z0 - d if side == "floor" else IP65_ENCL_Z0 + IP65_ENCL_H + d


def glands():
    """The box's cable glands: body outside, nut inside."""
    p = []
    for name, (side, size, x, y) in EP_GLANDS.items():
        rb, rn, h = GLAND_SIZE[size]
        z0 = (IP65_ENCL_Z0 - h, IP65_ENCL_Z0 + IP65_SHEET_T) if side == "floor" else (IP65_ENCL_Z0 + IP65_ENCL_H, IP65_ENCL_Z0 + IP65_ENCL_H - IP65_SHEET_T - GLAND_NUT_T)
        p.append(draw.ruby_cylinder(f"IP65 cable gland {size}in ({name})", x, y, z0[0], rb, h, color="#2B2B30", axis="z", n=12))
        p.append(draw.ruby_cylinder(f"IP65 cable gland {size}in nut ({name})", x, y, z0[1], rn, GLAND_NUT_T, color="#2B2B30", axis="z", n=6))
    return '\n'.join(p)


assert MRBF_TURN_DEG == 45


def ac_parts(rows):
    """Boxes and rods of electrical_ac as this model draws them."""
    out = []
    for name, _, color, alpha, (kind, (x, y, z), *how) in rows:
        if kind == "box":
            (w, d, h), axis, cutouts, holes = how
            out.append(draw.ruby_box(name, x, y, z, w, d, h, color=color, alpha=alpha, **(dict(hole_axis=axis, cutouts=cutouts, holes=holes) if cutouts or holes else {})))
        else:
            axis, r, length = how
            out.append(draw.ruby_cylinder(name, x, y, z, r, length, color=color, axis=axis))
    return out


def ep_cable_clips(*keys):
    lip = EP_PLY_X0 + EQPANEL_T
    out = []
    for key, c, ax in EP_CLIPS:
        if key in keys:
            d = [10 * (k == ax) for k in "xyz"]
            out.append(draw.ruby_clip_run(EP_WIRES[key][0].split(" (")[0], [[a - b for a, b in zip(c, d)], [a + b for a, b in zip(c, d)]], spacing=20, r=EP_WIRES[key][3], foot=1,
                                          face=(lambda _: (0, lip)) if on_lip(key, c, ax) else wall_backing))
    return '\n'.join(out)


def ep_run(key, **kw):
    label, _, _, r, color = EP_WIRES[key]
    return draw.ruby_pipe_run(label, wire_points(key), r, color=color, min_bend=CABLE_2_0_BEND if r == CABLE_2_0_R else 2 * r, **kw)


def elec_labels():
    rows = []
    rows = []
    for row in ELEC_POINT_LABELS:
        if isinstance(row[0], str):
            rows.append(draw.ruby_part_label(*row))
            continue
        x, y, z, text, dx, dy, dz = row
        rows.append(f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
                    f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
                    f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


PV_CLIP_SHIM_W = 2 * (EP_PLY_X1 - EQPANEL_T - PV_DROP_X)   # PV-feed clip shims: stop at the EP's right side lip beside the PV+ drop


def shore_charger_leads():
    return '\n'.join([*(ep_run(k, elbow_r=3 * SHORE_LEAD_R) for k in ("shore +", "shore -")), ep_cable_clips("shore +")])


def battery_side_fuses():
    """The 60A charge fuse in its Blue Sea 5005 block, and the 5045 with its feed stud's compartment and mounting ears."""
    x0, y0, z0, end = FUSE4_X0, EP_FACE_YD, FUSE4_Z0, FUSE4_X0 + FUSE4_L
    nm = "Battery-side fuse block (Blue Sea 5045)"
    return [draw.ruby_box("Charge-line Fuse (60A, MPPT to battery)", CHG_FUSE_X0, y0, CHG_FUSE_Z0, ANL_BLK_W, ANL_BLK_H, ANL_BLK_L, color="#222222"),
            draw.ruby_box(nm, end - FUSE4_BODY[1], y0, z0, FUSE4_BODY[1] - FUSE4_BODY[0], FUSE4_H, FUSE4_W, color="#222222"),
            draw.ruby_box(f"{nm} feed stud cover", end - FUSE4_BODY[0], y0, z0 + FUSE4_STUD_BOX[0], FUSE4_BODY[0], FUSE4_H, FUSE4_STUD_BOX[1] - FUSE4_STUD_BOX[0], color="#222222"),
            draw.ruby_box(f"{nm} ear", x0, y0, z0 + FUSE4_HOLE_IN - FUSE4_EAR_W / 2, FUSE4_L - FUSE4_BODY[1], FUSE4_EAR_H, FUSE4_EAR_W, color="#222222"),
            draw.ruby_box(f"{nm} ear", end - FUSE4_BODY[0], y0, z0 + FUSE4_HOLE_IN - FUSE4_EAR_W / 2, FUSE4_EAR_W, FUSE4_EAR_H, FUSE4_EAR_W, color="#222222")]


def terminal_lugs():
    """A right-angle (flag) ring terminal at every wire landing on the 5026: the ring flat on the terminal under its
    screw head, the crimp barrel turned 90° along the wire's last leg (up / down off the output screws, out from the
    face for the returns + bus links)."""
    face, p = _FBLK_FACE, []
    for tag, (x, _, z), (ax_, sgn), wr, pr in terminal_lands():
        ring_r, br, bl = pr + 2.4, wr + 0.7, (5 if ax_ == "z" else 9)
        p.append(draw.ruby_cylinder(f"5026 ring terminal ({tag}) ring", x, face, z, ring_r, 1.2, color="#C9A227", axis="y"))
        if ax_ == "z":
            z0 = z + pr if sgn > 0 else z - pr - bl
            p.append(draw.ruby_box(f"5026 ring terminal ({tag}) tongue", x - br, face, min(z, z0 + bl if sgn < 0 else z0),
                                   2 * br, 1.2, pr, color="#C9A227"))
            p.append(draw.ruby_cylinder(f"5026 ring terminal ({tag}) barrel", x, _TERM_YD, z0, br, bl, color="#C9A227", axis="z"))
        else:
            p.append(draw.ruby_cylinder(f"5026 ring terminal ({tag}) barrel", x, face + 1.2, z, br, bl, color="#C9A227", axis="y"))
    return '\n'.join(p)


def bar_lug(tag, at, d, wire_r, post_r=3.2, up=0.0):
    """A flat ring terminal on a busbar stud at (x, yd of the bar's face, z): the ring on the bar, `up` over any lug under it, the barrel
    lying along the bar's face in direction d (±x or ±z), or standing off it (+y)."""
    x, y, z = at
    i = next(k for k in range(3) if d[k])
    y0, br, bl = y + up, wire_r + 0.7, max(9, 2.2 * wire_r)
    out = [draw.ruby_cylinder(f"Lug: {tag} ring", x, y0, z, max(post_r + 3, wire_r + 1), 1.2, color="#C9A227", axis="y")]
    c = [x, y0 + wire_r, z]
    c[i] += (post_r + 3) * d[i] if i != 1 else 1.2 - wire_r
    c[i] -= bl if d[i] < 0 else 0
    out.append(draw.ruby_cylinder(f"Lug: {tag} barrel", *c, br, bl, color="#C9A227", axis="xyz"[i]))
    return '\n'.join(out)


def bond_lug():
    """The bonding wire's lug on the container wall: its ring flat on bare steel under one #12 drilling screw, the barrel toward the wire."""
    x, y, z = BOND_LUG
    return "\n".join([draw.ruby_cylinder("Lug: bond on the container wall ring", x, y, z, 6.1, 1.2, color="#C9A227", axis="y"),
                      draw.ruby_cylinder("Lug: bond on the container wall barrel", BOND_FOOT[0], BOND_FOOT[1], z, 5.7, x - 6 - BOND_FOOT[0], color="#C9A227", axis="x"),
                      draw.ruby_cylinder("Bonding lug screw #12 x 3/4in head", x, y + 1.2, z, 4.8, 4, color=draw.C_STEEL, axis="y")])


def busbars():
    """The two busbars, upright: base flange with its mounting holes, stud body, the 1/4in studs."""
    p = []
    for tag, col in (("+", "#C0392B"), ("-", "#2C2C2C")):
        x, y = BUS_AT[tag]
        p.append(draw.ruby_box(f"Busbar ({tag}) base flange", x - BUSBAR_H / 2, y, BUS_Z0, BUSBAR_H, BUSBAR_FLANGE_T, BUSBAR_L, color=col))
        p.append(draw.ruby_box(f"Busbar ({tag})", x - BUSBAR_H / 2, y + BUSBAR_FLANGE_T, BUS_Z0 + BUSBAR_BODY_INSET, BUSBAR_H, BUSBAR_W - BUSBAR_FLANGE_T,
                               BUSBAR_L - 2 * BUSBAR_BODY_INSET, color=col))
        p += [draw.ruby_cylinder(f"Busbar ({tag}) stud 1/4in", x, y + BUSBAR_W, z, 3.2, BUSBAR_STUD_PROUD, color=draw.C_STEEL, axis="y") for z in BUS_STUD_Z[tag]]
    return '\n'.join(p)


def busbar_lugs():
    """The ring terminals on the busbars' studs, each in the direction its cable leaves."""
    out = []
    for key, tag, k, first, post_r, up in BAR_LANDS:
        _, a, b, r, _ = EP_WIRES[key]
        pts = wire_points(key)
        q, n = (pts[0], pts[1]) if first else (pts[-1], pts[-2])
        i = max(range(3), key=lambda j: abs(n[j] - q[j]))
        d = [0, 0, 0]
        d[i] = 1 if n[i] > q[i] else -1
        out.append(bar_lug(f"{key} on the ({tag}) busbar", bus_stud(tag, k), d, r, post_r, up))
    return '\n'.join(out)


def busbar_fixings():
    """The IP65 box's removable back plate (ASSUMED size, thickness and standoff) and the 2 + 2 busbar screws: an M5 pan
    head from the front through each bar's mounting flange, the (+) bar's spacer and the plate, M5 washer + nylon-insert nut behind it."""
    px0, pz0 = EP_X + IP65_ENCL_X + IP65_PLATE_INSET, IP65_ENCL_Z0 + IP65_PLATE_INSET
    py0 = IP65_PLATE_YD - IP65_PLATE_T
    p = [draw.ruby_box("IP65 back plate (removable, ASSUMED 2mm)", px0, py0, pz0, IP65_ENCL_W - 2 * IP65_PLATE_INSET,
                       IP65_PLATE_T, IP65_ENCL_H - 2 * IP65_PLATE_INSET, color=draw.C_STEEL, alpha=0.35)]
    for tag, L in (("+", BUSBAR_SCREW_L_POS), ("-", BUSBAR_SCREW_L)):
        x, y = BUS_AT[tag]
        head_y = y + BUSBAR_FLANGE_T
        for z in (BUS_Z0 + BUSBAR_HOLE_INSET, BUS_Z0 + BUSBAR_L - BUSBAR_HOLE_INSET):
            nm = f"Busbar ({tag}) mounting screw M5x{L} pan head"
            p.append(draw.ruby_cylinder(nm, x, head_y - L, z, 2.5, L, color=draw.C_STEEL, axis="y"))
            p.append(draw.ruby_cylinder(f"{nm} head", x, head_y, z, M5_PAN_HEAD_D / 2, M5_PAN_HEAD_H, color=draw.C_STEEL, axis="y"))
            if tag == "+":
                p.append(draw.ruby_cylinder("Busbar (+) spacer 20mm", x, IP65_PLATE_YD, z, BUSBAR_POS_SPACER_D / 2, BUSBAR_POS_SPACER, color="#D8D8D0", axis="y"))
            p.append(draw.ruby_cylinder(f"Busbar ({tag}) M5 washer", x, py0 - M5_WASHER_T, z, M5_WASHER_OD / 2, M5_WASHER_T,
                                        color=draw.C_STEEL, axis="y"))
            p.append(draw.ruby_hex_nut(f"Busbar ({tag}) M5 nyloc", x, py0 - M5_WASHER_T - M5_NYLOC_H, z, M5_NYLOC_AF, M5_NYLOC_H,
                                       axis="y", color=draw.C_STEEL))
    return '\n'.join(p)


def relays():
    """The 2-relay block (D + F) on the MPPT cross-member, its power legs (fuse → relay 30) and its coil wiring."""
    p = [draw.ruby_box("Relay block (Cct D + F, 2x 9672K112 in 8228K14 sockets)", RM_X0, RM_Y0, RM_Z0, RELAY_MOD_W, RELAY_MOD_D,
                       RELAY_MOD_H, color="#3A3F48")]
    # Each relay's one tab rises past the body top, flat on the cross-member: a stack of M5 washers fills the ~5mm the
    # larger socket holds it off the board, then a #6 × 5/8in rounded-head screw with an M5 washer under its head.
    tab_y = RM_Y0 + RELAY_PACKER_N * M5_WASHER_T
    head_y = tab_y + RELAY_TAB_T + M5_WASHER_T
    for c, dx in zip(("F", "D"), RELAY_CX):
        cx, hz = RM_X0 + dx, RM_TOP + RELAY_TAB_L - RELAY_TAB_HOLE_IN
        p.append(draw.ruby_box(f"Relay {c} mounting tab", cx - RELAY_TAB_W / 2, tab_y, RM_TOP, RELAY_TAB_W, RELAY_TAB_T,
                               RELAY_TAB_L, color="#B8B8B8", hole_axis="y", holes=[(cx, hz, RELAY_TAB_HOLE_D / 2)]))
        p.append(draw.ruby_cylinder(f"Relay {c} tab packer ({RELAY_PACKER_N} M5 washers)", cx, RM_Y0, hz, M5_WASHER_OD / 2,
                                    RELAY_PACKER_N * M5_WASHER_T, color=draw.C_STEEL, axis="y"))
        p.append(draw.ruby_cylinder(f"Relay {c} M5 washer under the screw head", cx, tab_y + RELAY_TAB_T, hz, M5_WASHER_OD / 2,
                                    M5_WASHER_T, color=draw.C_STEEL, axis="y"))
        p.append(draw.ruby_cylinder(f"Relay {c} tab screw #6 x 5/8in", cx, head_y - RELAY_SCREW_L, hz, 1.75, RELAY_SCREW_L,
                                    color=draw.C_STEEL, axis="y"))
        p.append(draw.ruby_cylinder(f"Relay {c} tab screw head", cx, head_y, hz, RELAY_SCREW_HEAD_D / 2, RELAY_SCREW_HEAD_H,
                                    color=draw.C_STEEL, axis="y"))
    p += [ep_run(k, elbow_r=CCT_BEND) for k in ("D feed", "F feed")] + [ep_run("relay ground", elbow_r=RET_BEND)]
    ((ln, lpts),) = relay_coil_points().items()
    p.append(draw.ruby_pipe_run(ln, lpts, SWITCH_LOOP_CABLE_OD / 2, color="#6B7280", elbow_r=6))
    p.append(draw.ruby_clip_run("Pull-switch loop", lpts[2:5], r=SWITCH_LOOP_CABLE_OD / 2))   # up the wall + along it under the rail
    return '\n'.join(p)


def circuit_returns():
    """The − return of each ceiling circuit onto the 5026 negative-bus screws (the schematic's negative bus), each through its own
    box-top gland to its + wire at the riser's foot, and the block's own two links to the busbars."""
    return '\n'.join([*(ep_run(f"{c} -", elbow_r=RET_BEND) for c in "ABDF"), ep_run("5026 -"), ep_run("5026 +")])


def _run(cct, load, part="all"):
    """part (build-order model) = one of run_phases."""
    pts = _run_points(cct, load) if part == "all" else run_phases(cct, load)[part]
    on_board = ep_cable_clips(f"{cct} out")
    if part == "riser":
        return draw.ruby_pipe_run(f"Circuit {cct} riser drop ({CCT[cct][1]})", pts, CCT_WIRE_R, color=CCT[cct][0], elbow_r=CCT_BEND) + "\n" + on_board
    run = draw.ruby_pipe_run(f"Circuit {cct} ({CCT[cct][1]})", pts, CCT_WIRE_R, color=CCT[cct][0], elbow_r=CCT_BEND)
    clips = draw.ruby_clip_run(f"Circuit {cct}", off_trunk(pts, load), r=CCT_WIRE_R)
    return "\n".join(q for q in (run, clips, on_board if part == "all" else "") if q)


def _multi_run(cct, ends):
    """A lighting circuit in 3D: light_runs, with its P-clips."""
    runs, clipped = light_runs(cct, ends)
    return '\n'.join([*(draw.ruby_pipe_run(name, pts, CCT_WIRE_R, color=CCT[cct][0], elbow_r=bend) for name, pts, bend in runs),
                      *(draw.ruby_clip_run(f"Circuit {cct} drop", br, r=CCT_WIRE_R) for br in clipped)])


def context():
    """Full-length ghost container shell + faint ghost loads (the circuit endpoints
    that aren't modeled as their own components: fans, pump cluster, LED, safelight)."""
    t = WALL
    # Shell reduced to Floor + Pinhole Wall + its top side rail — the ceiling, the Far (film-plane) wall, and both end
    # walls (cargo-door + sealed) are dropped so the model orbits freely without them occluding the
    # electrical gear, which all lives on the pinhole wall.
    p = [
        draw.ruby_box("Floor (context)", 0, 0, -t, ov.C_LEN, ov.C_WID, t,
                    color=draw.C_SHELL, alpha=0.22),
        draw.ruby_box("Pinhole Wall (context)", 0, -t, 0, ov.C_LEN, t, ov.C_HGT,
                    color=draw.C_SHELL, alpha=0.10),
        near_top_rail(),
    ]
    return '\n'.join(p)


def context_loads():
    """Faint ghost LOADS at the far circuit ends (Fan A, Fan B, the Fan B wall box) — on their own 'Context Loads'
    tag with the chem shelf, so the close-up Power Core / External Panel scenes keep the container but drop them."""
    p = []
    # Ghost loads (faint) — geometry identical to the overview's lighting_wiring().
    for nm, fx, fy, fz, col in (("Fan A ghost (exhaust)", _FAN_A_X, FAN_A_YD, FAN_A_H, CCT["A"][0]),
                                ("Fan B ghost (intake)", fan_body_x(FAN_B_BAND_T, -1), FAN_B_YD, FAN_B_H, CCT["B"][0])):
        p.append(draw.ruby_box(nm, fx - FAN_BODY_D / 2, fy - FAN_FRAME_W / 2, fz - FAN_FRAME_H / 2,
                               FAN_BODY_D, FAN_FRAME_W, FAN_FRAME_H, color=col, alpha=0.18))   # the fan body, where its cable lands
    p.append(draw.ruby_box("Fan B wall box ghost (Cct B)", _FANB_BOX_X - 40, 0,
                         FAN_B_H - 45, 80, 60, 90, color=CCT["B"][0], alpha=0.20))
    # (The Cct-C pump-zone ghost was removed: circuit_runs() now draws the REAL corridor pump
    # distribution via pw.panel_power() — dist block + bus + branches — so the ghost was both
    # redundant and stale, sitting at a retired single-board layout rather than the real cp pumps.)
    # (The LED + safelight strips are now REAL fixtures — light_fixtures() — not ghosts; the fan
    # loads below stay ghosted since those fixtures live in other models.)
    return '\n'.join(p)


def master_switch():
    """The Cct-C master pump cutoff — a Blue Sea 6010 m-Series DUAL-circuit ON/OFF (C1 + C2 on one knob, no combine position),
    4th in the fascia switch row. SINGLE OWNER — power_core() and the water plumbing-panel's standalone view both call this.
    `MASTER_SW_POS` is its rear LOAD terminal (the switched Cct-C feed leaves here)."""
    return m6006("Master pump switch (Cct C, on EP)", MSW_X, MSW_BOX_ZC, EP_CTRL_FACE_YD, studs=[(x, z) for x in (-20, 20) for z in (-18, 18)])


def ep_interior(external_links=True):
    """The interior EP set — backboard core, battery bank, Cct-E inverter + its own 5005/6006 branch. SINGLE LIST that the
    overview's Electrical group and construction step 4.2 both call, so a part added to the EP can't reach one and miss
    the other (the inverter once went missing from construction that way)."""
    return '\n'.join([power_core(external_links=external_links), battery(), inverter(), cct_e_feed()])


def light_hoods():
    """The panel's lights and the five hoods that keep them off the film."""
    p = [draw.ruby_cylinder(f"Panel light ({unit})", *at, 2.5, 0.5, color="#39C45A", axis="z" if unit == "inverter" else "y") for unit, lights in hoods.LIGHTS.items() for at in lights]
    for unit, (sheet, tape) in hoods.HOODS.items():
        p += [draw.ruby_box(f"Light hood ({unit})", *b, color="#26282B") for b in sheet]
        p += [draw.ruby_box(f"Light hood tape ({unit})", *b, color="#101010") for b in tape]
    for x, z in hoods.SCREWS:
        p.append(draw.ruby_cylinder("Light screen screw #10 × 1in", x, EP_CTRL_FACE_YD - WS10_L, z, WS10_D / 2, WS10_L, color=draw.C_STEEL, axis="y"))
        p.append(draw.ruby_cylinder("Light screen screw #10 × 1in head", x, EP_CTRL_FACE_YD, z, WS10_HEAD_D / 2, WS10_HEAD_H, color=draw.C_STEEL, axis="y"))
    return p


def fan_supply(xl, xr):
    """Above the solar charger, on their own cross-member from xl to xr: for each fan a converter that holds its voltage inside the fan's range and a fuse on the
    converter's output, with the wires from the fuse box and between them. The output cables are the first stretch of circuits A and B (_run)."""
    steel, face = draw.C_STEEL, EP_CTRL_FACE_YD
    p = [draw.ruby_box("Fan converter cross-member (18mm ply, spans EP sides, rebated)", x0, face - EQPANEL_T, z0, xr - x0, EQPANEL_T, z1 - z0, color=draw.C_PLY, alpha=0.3)
         for x0, z0, z1 in ((xl, FAN_XM_Z0, EP_LIP_TOP_L), (FAN_XM_CUT_X, EP_LIP_TOP_L, FAN_XM_Z0 + FAN_XM_H))]
    for c in "AB":
        x, (hx, hy, hz) = FAN_CONV_X[c], FAN_HOLD_AT[c]
        p.append(draw.ruby_box(f"Fan {c} converter (Victron Orion-Tr 12/12-9)", x, face, FAN_CONV_Z, FAN_CONV_W, FAN_CONV_D, FAN_CONV_H, color="#2E6DB4"))
        p.append(draw.ruby_box(f"Fan {c} output fuse holder (10A)", hx - FAN_HOLD_W / 2, hy - FAN_HOLD_BASE / 2, hz, FAN_HOLD_W, FAN_HOLD_BASE, FAN_HOLD_L, color="#222222"))
        p.append(draw.ruby_box(f"Fan {c} output fuse holder (10A) cover", hx - FAN_HOLD_W / 2, hy + FAN_HOLD_BASE / 2, hz + (FAN_HOLD_L - FAN_HOLD_COVER_L) / 2, FAN_HOLD_W, FAN_HOLD_COVER_H, FAN_HOLD_COVER_L, color="#222222"))
        p += [draw.ruby_bolt("Converter screw #6 × 5/8in", hx, face, hz, FAN_CONV_FOOT_T, axis="y", color=steel, head="far", nut=None, spec="91070A252") for hx, hz in fan_conv_holes(c)]
    p += [ep_run(k, elbow_r=2 * EP_WIRES[k][3]) for k in FAN_SUP_WIRES]
    p += light_hoods()
    return [*p, ep_cable_clips("A fuse +", "B fuse +", "fan switches")]


def fan_switches():
    """The two fans' toggle switches on their steel plate over that window."""
    (x, z), y, w, h = FAN_SW_AT, EP_CTRL_FACE_YD, FAN_SW_PLATE_W, FAN_SW_PLATE_H
    lid = y + FAN_SW_PLATE_T
    p = [draw.ruby_box("Fan switch plate (3mm steel)", x - w / 2, y, z - h / 2, w, FAN_SW_PLATE_T, h, color=draw.C_STEEL)]
    for c, dx in (("A", FAN_SW_DX), ("B", -FAN_SW_DX)):
        p.append(draw.ruby_box(f"Fan {c} switch body", x + dx - TOGGLE_BODY_W / 2, y - TOGGLE_BODY_D, z - TOGGLE_BODY_H / 2, TOGGLE_BODY_W, TOGGLE_BODY_D, TOGGLE_BODY_H, color="#3A3A3A"))
        p.append(draw.ruby_cylinder(f"Fan {c} switch bushing", x + dx, lid, z, TOGGLE_BUSH_D / 2, TOGGLE_BUSH_L, color="#B8BCC0", axis="y"))
        p.append(draw.ruby_cylinder(f"Fan {c} switch toggle", x + dx, lid + TOGGLE_BUSH_L, z, TOGGLE_D / 2, TOGGLE_L, color="#C0202A", axis="y"))
    return p


def power_core(external_links=True, links_only=False):
    """EP internals on a PLYWOOD BACKING PANEL, with the DC gear inside a ghosted IP65 enclosure
    (its back IS the plywood): MPPT, fuse block,
    +/- busbars, rotary main disconnect (knob on the face). All components surface-mount
    on the ply; the MPPT sits forward on its own sub-panel to clear the fuse-stack risers."""
    p = []
    ez = EP_H_LO
    eh = EP_H_HI - EP_H_LO
    # EP access/control panel band (item: controls separated from wiring) — a ply fascia at the E-stop
    # height spanning the two EP side lips; the E-stop, master lever + disconnect handle poke through it.
    _ACCESS_YB, _ACCESS_YF = EP_CTRL_FACE_YD - EQPANEL_T, EP_CTRL_FACE_YD   # fascia back + front Yd
    _ACCESS_Z0, _ACCESS_Z1 = EP_FASCIA_Z0, EP_FASCIA_Z0 + EP_FASCIA_H   # just below the enclosure down past the switch row + E-stop
    # Plywood backing panel (18mm) — a single tall NARROW board (the panel is now a skinny column in
    # the clear band, right of the external panel, so no step is needed). The DC gear sits inside a
    # ghosted IP65 enclosure (added below) whose back panel is this plywood.
    _ply_x0, _ply_r = EP_PLY_X0, EP_PLY_X1
    _ply_h = EP_LIP_H
    # The MPPT cross-member spans the two EP side lips, seated in a 9mm rebate in each.
    _xm_reb = 9
    _xm_l = _ply_x0 + 18 - _xm_reb
    _xm_r = (_ply_r - 18) + _xm_reb
    p.append(draw.ruby_box("EP plywood backing panel (18mm)", _ply_x0, 0, BA_H_LO - 12,
                         _ply_r - _ply_x0, 18, _ply_h, color=draw.C_PLY, alpha=0.3,   # transparent — see the gear mounted on it
                         cutouts=ep_backing_notches() + ep_strap_slots(), hole_axis="y"))
    # 100mm wooden LIPS (returns) down both vertical sides — a mounting surface for the switches +
    # stiffens the skinny board.
    # The lip on the chem-shelf side (−X) runs out to the shelf's full depth: a splash wall between the shelf's chemistry
    # and the DC gear (UV-coated white ply like the shelf work surface, wipeable, sealed to the wall).
    for side, lx, ld in (("left", _ply_x0, EP_SPLASH_D), ("right", _ply_r - 18, EP_LIP_D)):
        nm = "Plywood side lip (left, 18mm, shelf splash wall)" if side == "left" else f"Plywood side lip ({side}, 18mm)"
        z_lo, z_hi = BA_H_LO - 12, BA_H_LO - 12 + _ply_h
        if side == "right":                                # one board, its front edge relieved where the BV-05 handle swings
            nz0, nz1 = BV05_Z - EP_LIP_VALVE_NOTCH_HALF, BV05_Z + EP_LIP_VALVE_NOTCH_HALF   # ... and cut back where the fascia laps it
            z_hi = EP_LIP_TOP_R
            spans = [(z_lo, nz0, ld), (nz0, nz1, ld - EP_LIP_VALVE_NOTCH_D), (nz1, _ACCESS_Z0 - EP_FASCIA_CLR, ld), (_ACCESS_Z0 - EP_FASCIA_CLR, _ACCESS_Z1 + EP_FASCIA_CLR, ld - EQPANEL_T), (_ACCESS_Z1 + EP_FASCIA_CLR, z_hi, ld)]
        else:
            spans = [(z_lo, z_hi, ld)]
        for z0_, z1_, d_ in spans:
            p.append(draw.ruby_box(nm, lx, EP_FACE_YD, z0_, 18, d_, z1_ - z0_, color=draw.C_PLY, alpha=0.3))
        if side == "left":                                 # the same board's tongue, up to the fans' cross-member
            p.append(draw.ruby_box(nm, lx, EP_TONGUE_YD, z_hi, 18, _ACCESS_YF - EP_TONGUE_YD, EP_LIP_TOP_L - z_hi, color=draw.C_PLY, alpha=0.3))
    # IP65 enclosure — ghosted weatherproof box over the fuse block + busbars (the DC
    # distribution terminals that need sealing), mounted ON the plywood (its back IS the plywood). The
    # MPPT, main disconnect, battery and inverter mount on the plywood outside it.
    p.append(draw.ruby_box("IP65 enclosure (ghosted, fuse block + busbars)", EP_X + IP65_ENCL_X, IP65_ENCL_YD, IP65_ENCL_Z0,
                         IP65_ENCL_W, IP65_ENCL_D, IP65_ENCL_H, color=draw.C_STEEL, alpha=0.12))
    p.append(glands())
    # MPPT mounts on a plywood CROSS MEMBER that SPANS the two EP side lips (housed in a 9mm rebate in
    # each), exactly like the access panel below — NOT its own little sub-panel. Transparent, so the gear
    # behind reads through; the MPPT body surface-mounts on its front face (Yd = EP_CTRL_FACE_YD).
    _sp_z0, _sp_h = MPPT_XM_Z0, MPPT_XM_H
    p.append(draw.ruby_box("MPPT cross-member (18mm ply, spans EP sides, rebated)",
                         _xm_l, _ACCESS_YB, _sp_z0, _xm_r - _xm_l, 18, _sp_h, color=draw.C_PLY, alpha=0.3,
                         holes=MPPT_XM_HOLES, hole_axis="y"))
    p += fan_supply(_xm_l, _xm_r)
    _px, _pz, _pw, _ph = MPPT_PLATE
    p.append(draw.ruby_box("MPPT aluminum sheet (1/8in)", _px, EP_CTRL_FACE_YD, _pz, _pw, MPPT_PLATE_T, _ph, color=draw.C_ALUM))
    p.append(draw.ruby_box("MPPT Controller (100/50)", MPPT_X, EP_CTRL_FACE_YD + MPPT_PLATE_T, MPPT_Z, MPPT_W, MPPT_D, MPPT_H, color="#3A5BA0"))
    _cw, _ch, _cd, _cb = MPPT_COVER
    p.append(draw.ruby_box("MPPT terminal cover (WireBox-M)", MPPT_XC - _cw / 2, EP_CTRL_FACE_YD + MPPT_PLATE_T + _cb, MPPT_Z - _ch, _cw, _cd, _ch, color="#2A2A2E"))
    p.append(ep_run("mppt ground", elbow_r=3 * GND_R))
    # The solar feeds + the E-stop link run OUT to the external panel; ext_links lets the overview draw them on a SEPARATE tag.
    ext_links = [ep_run("PV + in"), ep_run("PV + out"), ep_run("PV -")]
    ext_links.append(ep_cable_clips("PV + in", "PV + out", "PV -"))
    # Blue Sea 5026, cover off (eng-specs/5026.jpg): base, center + bus between the slot rows, 12 ATO slots (used ones
    # coloured to their circuit, spares grey), an output screw per slot on its edge, the 12-screw negative bus + stud at
    # −X, the two + studs at +X. Circuits land on the screws (circuit_runs / cct_c_feed / cct_e_feed / circuit_returns).
    by0, bface = _FBLK_YD, _FBLK_FACE
    p.append(draw.ruby_box("Fuse Block base (Blue Sea 5026)", _FBLK_X0, by0, _FBLK_Z0,
                           FUSEBLK_W, FUSEBLK_D - 9, FUSEBLK_H, color="#2B2B30"))
    zmid = (_FBLK_Z0 + _FBLK_Z1) / 2
    xs0, xs1 = _FBLK_X0 + FUSEBLK_SLOT_X[0] - 6, POS_STUDS[0][0] + 6
    p.append(draw.ruby_box("5026 + bus (center strip)", xs0, bface - 9, zmid - 4, xs1 - xs0, 3, 8, color="#C0392B"))
    used = {n: c for c, n in FUSEBLK_SLOT.items()}
    for n in range(1, 13):
        x, zs = _slot_xz(n)
        zf = _FBLK_Z1 - 18 if n % 2 else _FBLK_Z0 + 18
        c = used.get(n)
        nm = f"Fuse {c} ({CCT_FUSE[c]} — {CCT[c][1]})" if c else f"Fuse slot {n} (spare)"
        p.append(draw.ruby_box(nm, x - 2.3, bface - 9, zf - 8.5, 4.6, 9, 17, color=CCT[c][0] if c else "#8A8A8A"))
        p.append(draw.ruby_cylinder(f"5026 output terminal {n} (#8-32)", x, bface - 9, zs, 2.4, 9, color="#C8C8C8", axis="y"))
    for col in range(3):
        for row in range(4):
            x, _, z = neg_screw(col, row)
            p.append(draw.ruby_cylinder("5026 neg bus terminal (#8-32)", x, bface - 9, z, 2.4, 9, color="#5A5A5A", axis="y"))
    for nm, (x, _, z), col in [("5026 neg terminal post (1/4in)", NEG_STUD, "#202020")] + [("5026 + terminal post (1/4in)", q, "#C0392B") for q in POS_STUDS]:
        p.append(draw.ruby_cylinder(nm, x, bface - 9, z, 3.2, 11, color=col, axis="y"))
    p.append(terminal_lugs())
    p.append(relays())
    # MASTER PUMP SWITCH — Cct-C single cutoff on the EP, at the Circuit-C fuse (red-lever disconnect,
    # mounted on the panel at Yd0). The switched Cct-C feed runs the ceiling trunk to the pump wireway.
    p.append(master_switch())
    p.append(busbars())
    p.append(busbar_lugs())
    p.append(busbar_fixings())
    p.append(m6006("Main Disconnect (m-Series)", _DISC_X, EP_DISC_Z, _ACCESS_YF))
    p.append(ep_run("main feed"))
    p += battery_side_fuses()
    p += [ep_run(k, elbow_r=2.5 * CHG_LINE_R) for k in ("charge +", "charge link", "fuse feed", "charge -")] + [ep_run("bond", elbow_r=12), bond_lug()]
    p += [ep_run("control"), ep_run("coil ground"), ep_cable_clips("charge +", "coil ground")]
    # Interior E-stop — 8382K265 on a steel plate over a fascia window, paralleled with the exterior one (D5). Relocated to
    # a CLEAR spot (left-center, in the gap between the contactor top ~Z714 and the inverter ~Z1180,
    # left of the wiring risers) so it isn't buried under the cables.
    ies_cx, ies_cz = EP_X + EP_ESTOP_DX, EP_ESTOP_Z
    # EP access/control panel: a SINGLE ply fascia, lapped over the far lip and butted to the splash wall, screwed to both (ep_fixings). The
    # switches and the E-stop sit in it, all WIRED FROM THE REAR; the distribution wiring stays in the enclosure above.
    p.append(draw.ruby_box("EP access panel (18mm ply, between the EP sides)",
                         EP_FASCIA_X0, _ACCESS_YB, _ACCESS_Z0, EP_FASCIA_W,
                         _ACCESS_YF - _ACCESS_YB, _ACCESS_Z1 - _ACCESS_Z0, color=draw.C_PLY, alpha=0.3,
                         holes=EP_FASCIA_HOLES, hole_axis="y",
                         cutouts=[(ies_cx - ESTOP_WINDOW_W / 2, ies_cx + ESTOP_WINDOW_W / 2,
                                   ies_cz - ESTOP_WINDOW_H / 2, ies_cz + ESTOP_WINDOW_H / 2), fan_switch_window()]))
    p += fan_switches()
    p.append(draw.ruby_box("Interior E-stop mounting plate (3mm steel)", ies_cx - ESTOP_PLATE_W / 2, _ACCESS_YF,
                           ies_cz - ESTOP_PLATE_H / 2, ESTOP_PLATE_W, ESTOP_PLATE_T, ESTOP_PLATE_H, color=draw.C_STEEL,
                           holes=[(ies_cx, ies_cz, ESTOP_HOLE_D / 2)], hole_axis="y"))
    p.append(estop_8382k265("Interior E-stop", ies_cx, _ACCESS_YF + ESTOP_PLATE_T, ies_cz, ESTOP_PLATE_T, 1))
    # E-stop trip wiring: two push-to-make contacts side by side. One core brings 12V from the 5045's 2A fuse to the interior button, the other
    # takes it back to the contactor's OPEN wire when the button is pressed; the link puts the exterior button across the same two terminals.
    ext_links += [ep_run("estop trip"), ep_run("estop link"), ep_cable_clips("estop trip", "estop link")]
    # ext_links = the two circuits OUT to the external panel (red PV + grey E-stop). links_only returns
    # JUST them (the overview's separate "EP Ext Wiring" component); external_links=False omits them
    # entirely (the water model); external_links=True folds them back inline (legacy default).
    if links_only:
        return '\n'.join(ext_links)
    if external_links:
        p.extend(ext_links)
    return '\n'.join(p)


def ep_angle(name, x, y, z, legs, L, axis):
    """A length of 1×1×3/16in angle, heel at (x, y, z): `legs` are its two outer directions as unit vectors, L along `axis`."""
    run = {"x": (L, 0, 0), "y": (0, L, 0), "z": (0, 0, L)}[axis]
    out = []
    for a, b in (legs, legs[::-1]):
        size = [STEEL_ANGLE_LEG * abs(p) + STEEL_ANGLE_T * abs(q) + r for p, q, r in zip(a, b, run)]
        at = [c + min(0, STEEL_ANGLE_LEG * p + STEEL_ANGLE_T * q) for c, p, q in zip((x, y, z), a, b)]
        out.append(draw.ruby_box(name, *at, *size, color=draw.C_STEEL))
    return out


def ep_clip_screw(name, x, y, z, d):
    """#14 × 3/4in through the angle leg whose far face is at (x, y, z), driven along unit vector d into the ply."""
    i = next(k for k in range(3) if d[k])
    at = [x, y, z]
    at[i] -= d[i] * STEEL_ANGLE_T                      # under the head
    at[i] = min(at[i], at[i] + d[i] * SMS14_L)
    return draw.ruby_bolt(name, *at, SMS14_L, radius=SMS14_D / 2, axis="xyz"[i], color=draw.C_STEEL, head="near" if d[i] > 0 else "far", nut=None, spec="90190A313")


def ep_fixings():
    """What holds the EP's ply together and to the wall: 8 weld studs, the lips' back screws, the cross-member's clips, the fascia's screws, the battery shelf's angles."""
    p, m, back = [], EP_CLIP_SCREW_IN, EP_CTRL_FACE_YD - EQPANEL_T
    for x, z in EP_STUDS:
        p += draw.wall_stud_m6("EP backboard", x, z, EP_FACE_YD)
    for x, zs in ((EP_PLY_X0 + EQPANEL_T / 2, EP_LIP_SCREW_Z), (EP_PLY_X1 - EQPANEL_T / 2, EP_LIP_SCREW_Z_R)):
        p += [draw.ruby_flat_head("EP lip screw #8 × 2in", x, 0, z, WS8_D / 2, SKID_BLOCK_SCREW_L, axis="y", head_end=-1, color=draw.C_STEEL, spec="90031A205") for z in zs]
    for x, d, z in ep_clips() + fan_xm_clips():
        p += ep_angle("Cross-member clip (1×1×3/16in angle)", x, back, z - EP_CLIP_L / 2, ((d, 0, 0), (0, -1, 0)), EP_CLIP_L, "z")
        p.append(ep_clip_screw("EP clip screw #14 (cross-member)", x + d * m, back, z, (0, 1, 0)))
        p += [ep_clip_screw("EP clip screw #14 (lip)", x, back - m, z + s * EP_CLIP_LIP_DZ, (-d, 0, 0)) for s in (-1, 1)]
    for z in EP_FASCIA_SCREW_Z:
        p.append(draw.ruby_flat_head("Fascia screw #8 × 2in, far lip", EP_PLY_X1 - EQPANEL_T / 2, EP_CTRL_FACE_YD - SKID_BLOCK_SCREW_L, z, WS8_D / 2, SKID_BLOCK_SCREW_L, axis="y", head_end=1, color=draw.C_STEEL, spec="90031A205"))
        p.append(draw.ruby_flat_head("Fascia screw #8 × 2in, splash wall", EP_PLY_X0, EP_CTRL_FACE_YD - EQPANEL_T / 2, z, WS8_D / 2, SKID_BLOCK_SCREW_L, axis="x", head_end=-1, color=draw.C_STEEL, spec="90031A205"))
    under, (y0, ly), (x0, lx) = BA_STACK_Z2 - BA_SHELF_T, BA_SHELF_SIDE, BA_SHELF_BACK
    p += ep_angle("Battery shelf angle (side)", BA_X, y0, under, ((1, 0, 0), (0, 0, -1)), ly, "y")
    p += ep_angle("Battery shelf angle (back)", x0, EP_FACE_YD, under, ((0, 1, 0), (0, 0, -1)), lx, "x")
    side, wall = battery_shelf_screws()
    p += [ep_clip_screw("Battery shelf screw #14", BA_X + m, y, under, (0, 0, 1)) for y in side[0]]
    p += [ep_clip_screw("Battery shelf screw #14 (lip)", BA_X, y, under - m, (-1, 0, 0)) for y in side[1]]
    p += [ep_clip_screw("Battery shelf screw #14", x, EP_FACE_YD + m, under, (0, 0, 1)) for x in wall[0]]
    p += [ep_clip_screw("Battery shelf screw #14 (backboard)", x, EP_FACE_YD, under - m, (0, -1, 0)) for x in wall[1]]
    return p


def ep_gear_fixings():
    """What holds the packs, inverter, contactor, fuse box and MPPT to the EP's boards."""
    p, steel = [], draw.C_STEEL
    x, z, w, h = CONTACTOR_BLOCK
    p.append(draw.ruby_box("Contactor block (18mm ply)", x, EP_FACE_YD, z, w, EQPANEL_T, h, color=draw.C_PLY))
    p += [draw.ruby_flat_head("Contactor block screw #8 × 1-1/4in", x, 0, z, WS8_D / 2, WS8_L, axis="y", head_end=-1, color=steel, spec="90031A201") for x, z in CONTACTOR_BLOCK_SCREWS]
    for nm, holes, back, face, foot in (("Contactor", CONTACTOR_HOLES, EP_FACE_YD, CONTACTOR_YD, CONTACTOR_FOOT_T), ("IP65 box", IP65_SCREWS, 0, IP65_ENCL_YD, IP65_SHEET_T)):
        tn = back + TEENUT_M6_CBORE_DEPTH - TEENUT_M6_FLANGE_T
        for x, z in holes:
            p.append(draw.ruby_bolt(f"{nm} screw M6 × 25", x, face, z, foot, axis="y", color=steel, head="far", nut=None,
                                    spec="92005A430", washer_spec="93475A250" if nm == "Contactor" else "91100A150", washers=(1, 0)))
            p.append(draw.ruby_cylinder(f"{nm} tee-nut M6 flange", x, tn, z, TEENUT_M6_FLANGE_D / 2, TEENUT_M6_FLANGE_T, color=steel, axis="y"))
            p.append(draw.ruby_cylinder(f"{nm} tee-nut M6 barrel", x, tn + TEENUT_M6_FLANGE_T, z, TEENUT_M6_BARREL_D / 2, TEENUT_M6_L - TEENUT_M6_FLANGE_T, color=steel, axis="y"))
    p += [draw.ruby_cylinder(f"IP65 box washers behind the corner ({IP65_WASHER_N} × Ø18)", x, EP_FACE_YD, z, IP65_WASHER_OD / 2, IP65_WASHER_N * IP65_WASHER_T, color=steel, axis="y") for x, z in IP65_SCREWS]
    p += [draw.ruby_bolt("Inverter foot screw #6 × 5/8in", x, EP_FACE_YD, z, INV_FOOT_T, axis="y", color=steel, head="far", nut=None,
                         spec="91070A252", washer_spec="93475A240", washers=(1, 0)) for x, z in INV_SCREWS]
    p += [draw.ruby_bolt("MPPT foot screw #14 × 3/4in", x, EP_CTRL_FACE_YD + MPPT_FOOT_T + MPPT_PLATE_T - SMS14_L, z, SMS14_L, radius=SMS14_D / 2, axis="y", color=steel, head="far", nut=None,
                         spec="90190A313") for x, z in MPPT_SCREWS]
    for x, z in anl_block_holes():
        p.append(draw.ruby_cylinder("Fuse block screw #10 × 1in", x, EP_FACE_YD + ANL_BASE_T - WS10_L, z, WS10_D / 2, WS10_L, color=steel, axis="y"))
        p.append(draw.ruby_cylinder("Fuse block screw #10 × 1in head", x, EP_FACE_YD + ANL_BASE_T, z, WS10_HEAD_D / 2, WS10_HEAD_H, color=steel, axis="y"))
    p += [draw.ruby_flat_head("Fuse block screw #8 × 1in", x, EP_FACE_YD + FUSE4_EAR_H - WS8_L_SHORT, z, WS8_D / 2, WS8_L_SHORT, axis="y", color=steel, spec="90031A199") for x, z in fuse4_holes()]
    x0, x1, g, s = BA_X, BA_X + BA_PACK_W, BA_STRAP_T, BA_STRAP_W
    for n, zc in enumerate(BA_STRAP_Z, 1):
        nm, zb, a = f"Battery {n} strap 1in", zc - s / 2, 1.0 if n == 1 else 0.28
        p += [draw.ruby_box(nm, *at, zb, *size, s, color="#2F5D8A", alpha=a) for at, size in (
            ((x0 - g, 0), (g, BA_FRONT_YD + g)), ((x1, 0), (g, BA_FRONT_YD + g)), ((x0, 0), (BA_PACK_W, g)), ((x0, BA_FRONT_YD), (BA_PACK_W, g)))]
        p.append(draw.ruby_box(f"{nm} cam buckle", (x0 + x1) / 2 - 22, BA_FRONT_YD + g, zb - 3, 44, 14, s + 6, color=steel, alpha=a))
    return p


def battery():
    """2x 100Ah Mini packs STACKED at the column's left (pack 2 = optional, ghosted, on a ply shelf) with the inverter beside them; contactor
    above the inverter, shore charger above the stack. The main fuse sits on pack 1's + post, under a slot in the shelf: its cable goes to the
    contactor, a second one on to the main disconnect. The − cable rises to the box from below."""
    p = []
    for z0, nm, al in [(BA_H_LO, "Battery 1 (12V 100Ah LiFePO4)", 1.0),
                       (BA_STACK_Z2, "Battery 2 (optional 2nd pack, ghosted)", 0.28)]:
        p.append(draw.ruby_box(nm, BA_X, EP_FACE_YD, z0, BA_PACK_W, BA_D, BA_H_HI - BA_H_LO, color=draw.C_BATT, alpha=al))
    p.append(draw.ruby_box("Battery shelf (18mm ply, carries pack 2)", BA_X, EP_FACE_YD, BA_STACK_Z2 - BA_SHELF_T,
                           BA_PACK_W, BA_D, BA_SHELF_T, color=draw.C_PLY, cutouts=[BA_SHELF_FUSE_SLOT], hole_axis="z"))
    p.append(draw.ruby_box("Battery Contactor (ML-RBS)", CONTACTOR_X, CONTACTOR_YD, EP_POST_Z + CONTACTOR_BODY_UP,
                         CONTACTOR_W, CONTACTOR_D, CONTACTOR_H - CONTACTOR_BODY_UP, color="#C42B1C"))
    p.append(draw.ruby_box("Battery Contactor feet", CONTACTOR_X, CONTACTOR_YD, EP_POST_Z + CONTACTOR_FOOT_UP, CONTACTOR_W, CONTACTOR_FOOT_T, CONTACTOR_BODY_UP - CONTACTOR_FOOT_UP, color="#C42B1C"))
    p += [draw.ruby_cylinder("Battery contactor stud 3/8in", x, y, EP_POST_Z, 4.76, CONTACTOR_BODY_UP, color=draw.C_STEEL, axis="z") for x, y, _ in CONTACTOR_STUDS]
    p.append(main_fuse())
    p += [*ac_parts(ac.charger_outlet()), ep_run("shore AC"), ep_cable_clips("shore AC")]
    p.append(draw.ruby_box("Shore charger (Victron Blue Smart IP65 12/15)", SHORE_CHG_X, EP_FACE_YD, SHORE_CHG_Z,
                           SHORE_CHG_W, SHORE_CHG_D, SHORE_CHG_H, color="#2E7D5A"))
    p.append(shore_charger_leads())
    p += ep_fixings()
    p += ep_gear_fixings()
    neg_x, neg_y, lug_z = BATTERY_NEG
    p += [ep_run(k, elbow_r=300) for k in ("battery +", "contactor out", "battery -")]   # one smooth curve each: every bend takes all the length its points leave it
    for tag, (x, y, z), d in BATTERY_LUGS:
        p.append(draw.ruby_cylinder(f"Lug: {tag} ring", x, y, z + CABLE_2_0_R - 2.4 if tag.startswith("contactor") else z - CABLE_2_0_R, 11, 2.4, color="#C9A227"))
        b = (x + 12 * d[0], y + 12 * d[1], z)
        p.append(draw.ruby_cylinder(f"Lug: {tag} barrel", *b, CABLE_2_0_R + 0.7, 26, color="#C9A227", axis="x" if d[0] else "y"))
    x, y, _ = CONTACTOR_STUDS[0]
    p.append(draw.ruby_cylinder("Lug: charge line on the contactor ring", x, y, CHG_LUG_Z, 7, 1.8, color="#C9A227"))
    p.append(draw.ruby_pipe("Lug: charge line on the contactor barrel", CHG_LINK_LUG, tuple(a + CHG_LUG_BARREL * b for a, b in zip(CHG_LINK_LUG, (*CHG_LUG_WAY, 0))), CHG_LINE_R + 0.7, color="#C9A227"))
    p.append(draw.ruby_cylinder("Battery - post stud", neg_x, neg_y, BA_H_HI, 4, lug_z - CABLE_2_0_R - BA_H_HI, color="#8A8A8A"))
    return '\n'.join(p)


def main_fuse():
    """The main fuse on pack 1's + post: the Blue Sea 5191 strip (raised at its fuse end), turned 45° toward the room, its 200A MRBF fuse and stud
    (eng-specs/5191.jpg; the fuse's own size scaled off the maker's picture)."""
    (px, py), u, h = BATTERY_POS, math.sqrt(0.5), MRBF_W / 2
    def strip(a, b):
        return [(px + u * (q - w), py + u * (q + w)) for q, w in ((a, -h), (b, -h), (b, h), (a, h))]
    end = MRBF_L - MRBF_POST_IN
    fx, fy, _ = FUSE_STUD
    return '\n'.join([draw.ruby_prism("Main fuse holder strip (Blue Sea 5191)", strip(-MRBF_POST_IN, end), BA_H_HI, 2.5, color="#B87333"),
                      draw.ruby_prism("Main fuse holder base (Blue Sea 5191)", strip(end - 29, end), BA_H_HI + 2.5, 8.5, color="#222222"),
                      draw.ruby_prism("MRBF Main Fuse (200A)", strip(end - 28.5, end - 0.5), BA_H_HI + 11, 10, color="#C8A060"),
                      draw.ruby_cylinder("Main fuse holder stud 5/16in", fx, fy, BA_H_HI + 11, 3.97, MRBF_H - 11, color=draw.C_STEEL),
                      draw.ruby_cylinder("Main fuse holder post bolt M8", px, py, BA_H_HI + 2.5, 6.5, 5.3, color=draw.C_STEEL, n=6)])


def estop_8382k265(name, cx, y_face, cz, panel_t, out):
    """McMaster 8382K265 22mm E-stop: collar + Ø1-9/16in button standing ESTOP_PROUD off the panel face at y_face
    (`out` = +1/-1, the side the button faces), contact body behind the panel_t-thick panel."""
    n0, n1 = y_face, y_face + out * (ESTOP_PROUD - ESTOP_BTN_L)
    b1 = y_face + out * ESTOP_PROUD
    k0, k1 = y_face - out * panel_t, y_face - out * (panel_t + ESTOP_BODY_D)
    return '\n'.join([
        draw.ruby_cylinder(f"{name} neck + bezel", cx, min(n0, n1), cz, ESTOP_NECK_D / 2, abs(n1 - n0),
                           color="#3A3A3A", axis="y"),
        draw.ruby_cylinder(f"{name} button (red, 8382K265)", cx, min(n1, b1), cz, ESTOP_BTN_D / 2, ESTOP_BTN_L,
                           color="#C42B1C", axis="y"),
        draw.ruby_box(f"{name} contact body", cx - ESTOP_BODY_W / 2, min(k0, k1), cz + ESTOP_BODY_UP - ESTOP_BODY_H,
                      ESTOP_BODY_W, ESTOP_BODY_D, ESTOP_BODY_H, color="#2E2E2E"),
    ])


def external_estop():
    """The exterior E-stop (McMaster 8382K265) in the recessed pan's face plate. Broken out so the construction
    sequence can reveal it WITH the interior EP rather than with the empty panel shell."""
    return estop_8382k265("E-stop", PWR_PANEL_X + PP_ESTOP_XY[0], PWR_PANEL_FACE_Y, PWR_PANEL_Z + PP_ESTOP_XY[1],
                         PWR_PANEL_D, -1)


def m6006(name, cx, cz, y0, studs=(-M6006_STUD_DX, M6006_STUD_DX)):
    """Blue Sea m-Series switch in its front-panel mounting (eng-specs/6006 data sheet, eng-specs/M_Switch_Knob.pdf): the square face on the
    fascia front (y0) with the rotary knob — a dial with its grip paddle —, the round body in the fascia's Ø67 hole, the cable studs behind."""
    h, yk = M6006_FACE / 2, y0 + M6006_BODY_D - M6006_REAR_D
    out = [draw.ruby_box(name, cx - h, y0, cz - h, M6006_FACE, M6006_BODY_D - M6006_REAR_D, M6006_FACE, color="#D43A2F"),
           draw.ruby_cylinder(f"{name} body in the fascia", cx, y0 - M6006_REAR_D, cz, M6006_HOLE_D / 2 - 0.5, M6006_REAR_D, color="#D43A2F", axis="y"),
           draw.ruby_cylinder(f"{name} knob dial", cx, yk, cz, M6006_DIAL_D / 2, 10, color="#C0202A", axis="y"),
           draw.ruby_box(f"{name} knob paddle", cx - M6006_PADDLE_W / 2, yk + 10, cz - M6006_DIAL_D / 2,
                         M6006_PADDLE_W, M6006_KNOB_L - 10, M6006_DIAL_D, color="#C0202A")]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z, y = cx + sx * M6006_SCREW_P / 2, cz + sz * M6006_SCREW_P / 2, y0 + M6006_FLANGE_T
            out.append(draw.ruby_cylinder(f"{name} screw #10 x 1in", x, y - WS10_L, z, WS10_D / 2, WS10_L, color=draw.C_STEEL, axis="y"))
            out.append(draw.ruby_cylinder(f"{name} screw #10 x 1in head", x, y, z, WS10_HEAD_D / 2, WS10_HEAD_H, color=draw.C_STEEL, axis="y"))
    out += [draw.ruby_cylinder(f"{name} stud 3/8in", cx + dx, y0 - M6006_REAR_D - M6006_STUD_L, cz + dz, 4.76, M6006_STUD_L, color=draw.C_STEEL, axis="y")
            for dx, dz in ((d if isinstance(d, tuple) else (d, 0)) for d in studs)]
    return '\n'.join(out)


def pv_disconnect():
    """PV array disconnect — a Blue Sea 6006 load-break switch on the PV path (array -> MPPT), on
    the skinny column at OPERATOR REACH (PV_DISC_Z) (NEC 690.13). Broken out so the construction model reveals it with
    the interior EP rather than with the empty panel shell."""
    return m6006("PV Array Disconnect (Blue Sea 6006)", _PVX, PV_DISC_Z + 35, EP_CTRL_FACE_YD)   # in the access panel


def pv_inner_terminals():
    """INTERIOR half of the solar entry (inside the cover hood): the bulkheads' inner halves with the cable plugs in them, the + and −
    busbars (Blue Sea 2314) and three pigtails to each. The feeds leave from the busbars, so these must show wherever the feeds do
    (the electrical Power Core scene), not only with the exterior panel."""
    p = []
    white, plug, turn = "#F2F2EE", "#2A2A2A", PV_CABLE_OD
    for pole, (sym, bx, col) in enumerate((("+", _MC4P_X, C_PV_POS), ("-", _MC4M_X, "#9AA0A6"))):
        cx, cz = PV_BUS_C[pole]
        x0, lip = cx - PV_BUS_W / 2, PV_BUS_TERM - 3
        mounts = [(cx, cz + d * PV_BUS_MOUNT / 2, PV_BUS_BOLT_HOLE / 2) for d in (-1, 1)]
        p.append(draw.ruby_box(f"Solar busbar ({sym}) base (Blue Sea 2314)", x0, PP_IN_Y, cz - PV_BUS_L / 2, PV_BUS_W, PV_BUS_BASE_H, PV_BUS_L, color=white, hole_axis="y", holes=mounts))
        p.append(draw.ruby_box(f"Solar busbar ({sym}) insulator", cx - 7, PP_IN_Y + PV_BUS_BASE_H, cz - PV_BUS_BODY_L / 2, 14, lip - PV_BUS_BASE_H, PV_BUS_BODY_L, color=white))
        p.append(draw.ruby_box(f"Solar busbar ({sym}) bar", cx - 6, PP_IN_Y + lip, cz - PV_BUS_BODY_L / 2, 12, PV_BUS_TERM - lip, PV_BUS_BODY_L, color="#B87333"))
        p.append(draw.ruby_box(f"Solar busbar ({sym}) cover", x0, PP_IN_Y + PV_BUS_H - PV_BUS_COVER_T, cz - PV_BUS_COVER_L / 2, PV_BUS_W, PV_BUS_COVER_T, PV_BUS_COVER_L, color="#D6E6F5", alpha=0.45))
        for x, z, _ in mounts:
            y0, washer, nut = PWR_PANEL_FACE_Y - PWR_HOOD_SEAL_T, PP_IN_Y + PV_BUS_BASE_H, PP_IN_Y + PV_BUS_BASE_H + 1
            name = f"Solar busbar ({sym}) mounting screw M5x{BUSBAR_SCREW_L_POS}"
            p.append(draw.ruby_cylinder(name, x, y0, z, 2.5, BUSBAR_SCREW_L_POS, color=draw.C_STEEL, axis="y"))
            p.append(draw.ruby_cylinder(f"{name} pan head", x, y0 - M5_PAN_HEAD_H, z, M5_PAN_HEAD_D / 2, M5_PAN_HEAD_H, color=draw.C_STEEL, axis="y"))
            p.append(draw.ruby_cylinder(f"Solar busbar ({sym}) sealing washer M6", x, y0, z, PWR_HOOD_SEAL_OD / 2, PWR_HOOD_SEAL_T, color="#3A3A3A", axis="y"))
            p.append(draw.ruby_cylinder(f"Solar busbar ({sym}) M5 washer", x, washer, z, 5, 1, color=draw.C_STEEL, axis="y"))
            p.append(draw.ruby_hex_nut(f"Solar busbar ({sym}) M5 nyloc", x, nut, z, 8, 5, axis="y", color=draw.C_STEEL))
        for i, vf in enumerate(MC4_PAIR_VF):
            z, screw = PWR_PANEL_Z + vf * PWR_PANEL_H, PV_PIGTAIL_SCREW[pole][i]
            p.append(draw.ruby_cylinder(f"MC4 PV{i + 1} ({sym}) inner", bx, PP_IN_Y, z, 8, MC4_STUB, color=col, axis="y"))
            out = PP_IN_Y + MC4_STUB + PV_PLUG_L
            p.append(draw.ruby_cylinder(f"MC4 PV{i + 1} ({sym}) inner plug", bx, PP_IN_Y + MC4_STUB, z, PV_PLUG_D / 2, PV_PLUG_L, color=plug, axis="y"))
            ex, ey, ez = pv_bus_end(pole, screw)
            lane, deep = ex + turn, out + turn
            p.append(draw.ruby_pipe_run(f"PV{sym} pigtail {i + 1} (MC4 -> {sym} busbar)", [(bx, out, z), (bx, deep, z), (lane, deep, ez), (lane, ey, ez), (ex, ey, ez)], PV_LINE_R, color=col, min_bend=turn))
        for tag, i in [(f"PV{k + 1}", n) for k, n in enumerate(PV_PIGTAIL_SCREW[pole])] + [("feed", 0)]:
            x, y, z = pv_bus_screw(pole, i)
            p.append(draw.ruby_cylinder(f"Lug: solar {sym} {tag} ring", x, y, z, RING8_D / 2, 1.2, color="#C9A227", axis="y"))
            p.append(draw.ruby_cylinder(f"Lug: solar {sym} {tag} barrel", x + RING8_D / 2, y + PV_LINE_R, z, PV_LINE_R + 0.2, PV_LUG_REACH - RING8_D / 2, color="#E3C53A", axis="x"))
    return '\n'.join(p)


def external_panel(include_estop=True, include_disconnect=True, include_inner=True, include_cooler=True):
    """Fabricated wall-penetration box (exterior flange front face + shroud open to the
    interior) + MC4 PV bulkheads, NEMA weatherproof shore inlet, WR duplex cooler outlet
    (Circuit E) under an in-use cover, the exterior E-stop, and the PV disconnect.
    include_estop / include_disconnect = False omit those devices (the construction model
    reveals them a step later, with the interior EP).  include_inner=False leaves out the INTERIOR
    MC4 stubs + pigtails + PV buses (pv_inner_terminals()) so a model can tag them with the power core."""
    p = []
    face_y = PWR_PANEL_FACE_Y                 # exterior surface of the face plate (just inside the room)
    x0, z0, w, h, t = PWR_PANEL_X, PWR_PANEL_Z, PWR_PANEL_W, PWR_PANEL_H, PWR_PANEL_SHROUD_T
    # ── Recessed pan: the face plate (devices mount to it) + 4 walls welded round its edge out to the wall skin
    #    + a flange lapping the skin, so every exterior device sits inside the ISO envelope.
    rods = [(x0 + a, z0 + b) for a in (PWR_HOOD_ROD_IN, w - PWR_HOOD_ROD_IN) for b in (PWR_HOOD_ROD_IN, h - PWR_HOOD_ROD_IN)]
    p.append(draw.ruby_box("EP box front face (flange)", x0, face_y, z0, w, PWR_PANEL_D, h, color=draw.C_STEEL,
                           hole_axis="y", cutouts=[outlet_opening()],
                           holes=[(ac.AT["shore inlet"][0], ac.AT["shore inlet"][2], PP_INLET_HOLE / 2)] + [(x, z, PWR_HOOD_ROD_HOLE / 2) for x, z in rods] + [(x, z + s * PV_BUS_MOUNT / 2, PV_BUS_BOLT_HOLE / 2) for x, z in PV_BUS_C for s in (-1, 1)]))
    ys, d = -WALL, PWR_PANEL_BOX_D
    p.append(draw.ruby_box("EP pan wall (left)", x0 - t, ys, z0 - t, t, d, h + 2 * t, color=draw.C_STEEL))
    p.append(draw.ruby_box("EP pan wall (right)", x0 + w, ys, z0 - t, t, d, h + 2 * t, color=draw.C_STEEL))
    p.append(draw.ruby_box("EP pan wall (bottom)", x0, ys, z0 - t, w, d, t, color=draw.C_STEEL))
    p.append(draw.ruby_box("EP pan wall (top)", x0, ys, z0 + h, w, d, t, color=draw.C_STEEL))
    f = PWR_PANEL_FLANGE
    p.append(draw.ruby_box("EP pan flange", x0 - t - f, ys - PWR_PANEL_D, z0 - t - f, w + 2 * (t + f), PWR_PANEL_D,
                           h + 2 * (t + f), color=draw.C_STEEL, hole_axis="y",
                           cutouts=[(x0 - t, x0 + w + t, z0 - t, z0 + h + t)]))
    # ── Interior cover hood (back + top + sides, OPEN at the bottom for the cable entries): encloses the device
    #    bodies, MC4 stubs/pigtails/buses and the GFCI terminals behind the face plate.
    ct, yi, cd = PWR_PANEL_COVER_T, PP_IN_Y, PWR_PANEL_COVER_D
    p.append(draw.ruby_box("Power-panel cover hood (back)", x0, yi + cd - ct, z0, w, ct, h, color=draw.C_STEEL,
                           hole_axis="y", holes=[(x, z, PWR_HOOD_ROD_HOLE / 2) for x, z in rods]))
    p.append(draw.ruby_box("Power-panel cover hood (top)", x0, yi, z0 + h - ct, w, cd - ct, ct, color=draw.C_STEEL))
    p.append(draw.ruby_box("Power-panel cover hood (left)", x0, yi, z0, ct, cd - ct, h - ct, color=draw.C_STEEL))
    p.append(draw.ruby_box("Power-panel cover hood (right)", x0 + w - ct, yi, z0, ct, cd - ct, h - ct, color=draw.C_STEEL,
                           hole_axis="x", holes=[(PV_FEED_YD, MC4_FEED_Z, PV_HOOD_HOLE / 2)]))
    # hood fixing: 4 M6 rods through the plate's corners, closed outside by a cap nut on a bonded sealing washer
    for rx, rz in rods:
        rod = lambda n, y, r, ln, c="#B8BCC0", sides=16: p.append(draw.ruby_cylinder(f"Hood rod {n}", rx, y, rz, r, ln, color=c, axis="y", n=sides))
        hexr = PWR_HOOD_CAP_AF / 2 / math.cos(math.pi / 6)
        rod("M6", PWR_HOOD_ROD_Y0, PWR_HOOD_ROD_D / 2, PWR_HOOD_ROD_L)
        rod("cap nut M6", face_y - PWR_HOOD_SEAL_T - PWR_HOOD_CAP_H, hexr, PWR_HOOD_CAP_H, sides=6)
        rod("sealing washer M6", face_y - PWR_HOOD_SEAL_T, PWR_HOOD_SEAL_OD / 2, PWR_HOOD_SEAL_T, "#3A3A3A")
        for y in (yi, yi + cd):
            rod("washer M6", y, 6, PWR_HOOD_WASHER_T)
            rod("nyloc M6", y + PWR_HOOD_WASHER_T, hexr, PWR_HOOD_NUT_H, sides=6)

    def px(uf): return PWR_PANEL_X + uf * PWR_PANEL_W
    def pz(vf): return PWR_PANEL_Z + vf * PWR_PANEL_H

    # MC4 PV bulkheads — 3 pairs (+ red, − gray), bare (no cover): the EXTERIOR stubs mate the array;
    # the interior stubs + pigtails + collector buses are pv_inner_terminals().
    for i, vf in enumerate(MC4_PAIR_VF):
        p.append(draw.ruby_cylinder(f"MC4 PV{i + 1} (+)", _MC4P_X, face_y - MC4_STUB_OUT, pz(vf),
                                  8, MC4_STUB_OUT, color=C_PV_POS, axis="y"))
        p.append(draw.ruby_cylinder(f"MC4 PV{i + 1} (-)", _MC4M_X, face_y - MC4_STUB_OUT, pz(vf),
                                  8, MC4_STUB_OUT, color="#9AA0A6", axis="y"))
    if include_inner:
        p.append(pv_inner_terminals())
    p += ac_parts(ac.shore_inlet() + ac.box("cooler outlet"))
    # Cooler AC feed — Leviton W5320 WR duplex under a 5981-UCL bubble in-use cover
    p.append(cooler_outlet())
    # E-stop on the exterior face.
    if include_estop:
        p.append(external_estop())
    # PV array disconnect on the skinny column.
    if include_disconnect:
        p.append(pv_disconnect())

    # Evap cooler BODY + its Cct-E 120V cooler cord (GFCI -> cooler) — SINGLE OWNER (cooler()),
    # also composed by the overview's evap_cooler(). The DC feed + inverter->GFCI AC line are
    # their own components; this closes the Cct E chain: GFCI outlet -> cord -> cooler.
    if include_cooler:
        p.append(cooler())
    return '\n'.join(p)


def outlet_opening():
    """The cooler outlet's opening in the face plate: (x0, x1, z0, z1)."""
    w, h = PP_DUPLEX[2:]
    return OUTLET_X - w / 2, OUTLET_X + w / 2, OUTLET_Z - h / 2, OUTLET_Z + h / 2


def cooler_outlet():
    """Cct E's outlet on the face plate, lying on its side: a Leviton W5320 through the plate, its strap outside on a neoprene gasket, and the
    5981-UCL in-use cover over it, open at the bottom for the cord. The cover is off, and a blank plate on, for transport."""
    x, z, (gw, gh, gt) = OUTLET_X, OUTLET_Z, OUTLET_GASKET
    strap = PWR_PANEL_FACE_Y - gt - OUTLET_STRAP_T                       # strap's outer face
    box = lambda name, w, y, d, h, color, **k: draw.ruby_box(name, x - w / 2, y, z - h / 2, w, d, h, color=color, **k)
    hole = lambda w, h: dict(hole_axis="y", cutouts=[(x - w / 2, x + w / 2, z - h / 2, z + h / 2)])
    p = [box("WR duplex outlet (Cct E cooler)", OUTLET_L, strap - OUTLET_FACE, OUTLET_D, OUTLET_W, "#FFF0CC"),
         box("Cooler outlet strap", OUTLET_STRAP_L, strap, OUTLET_STRAP_T, OUTLET_STRAP_W, draw.C_STEEL, **hole(OUTLET_L, OUTLET_W)),
         box("Cooler outlet gasket (neoprene)", gw, strap + OUTLET_STRAP_T, gt, gh, "#2A2A2A", **hole(OUTLET_L, OUTLET_W))]
    for s in (-1, 1):
        p.append(draw.ruby_cylinder("Cooler outlet screw #6-32", x + s * OUTLET_SCREW_PITCH / 2, strap - 2, z, 1.75, 2 + OUTLET_STRAP_T + gt + PWR_PANEL_D + 8, color=draw.C_STEEL, axis="y"))
    (w, h), d, t = PP_DUPLEX_COVER, PP_DUPLEX_COVER_D, PP_DUPLEX_COVER_T
    clear = dict(color="#D6E6F5", alpha=0.35)
    y0 = PWR_PANEL_FACE_Y - d
    p.append(draw.ruby_box("WR duplex in-use cover", x - w / 2, y0, z - h / 2, w, t, h, **clear))
    p.append(draw.ruby_box("WR duplex in-use cover top", x - w / 2, y0 + t, z + h / 2 - t, w, d - t, t, **clear))
    for side, x0 in (("left", x - w / 2), ("right", x + w / 2 - t)):
        p.append(draw.ruby_box(f"WR duplex in-use cover {side}", x0, y0 + t, z - h / 2, t, d - t, h - t, **clear))
    return '\n'.join(p)


def cooler():
    """SINGLE OWNER of the external evap-cooler BODY + its Cct-E 120V cooler cord (panel GFCI ->
    cooler). external_panel() and the overview's evap_cooler() both call this, so neither can
    drift. The Ø200 supply duct stays with the overview (no ventilation sub-model owns it)."""
    return '\n'.join([draw.ruby_box("Evap Cooler (Hessaire MC18M, external)", EVAP_DUCT_X - EVAP_W / 2, -WALL - EVAP_D - 100, 0,      # 100mm off the wall
                                    EVAP_W, EVAP_D, EVAP_H, color=draw.C_EVAP),
                      draw.ruby_coil_cord("Cct E cooler cord (panel GFCI -> cooler, flexible)", cooler_cord_points(), r=5, color="#E8884A")])


def inverter_box():
    """The Cct-E 12->120V inverter BODY on the EP ply. SINGLE OWNER — inverter() + the overview
    model both call this, so the box can't drift between models."""
    return draw.ruby_box("Cct E Inverter (12->120V AC)", INVERTER_X, EP_FACE_YD, INVERTER_Z,
                       INVERTER_W, INVERTER_D, INVERTER_H, color="#404848")


def inverter():
    """Circuit-E 12->120V inverter, mounted on the EP plywood panel (lower section, below
    the main gear), its short cord to the inlet box, + the 120V cable from there to the box behind the cooler outlet."""
    p = [inverter_box()]
    p += [draw.ruby_box(f"Cct E Inverter (12->120V AC) battery terminal ({s})", INVERTER_X + dx - INV_TERM_W / 2, EP_FACE_YD + INV_TERM_YD[0], INVERTER_Z + INVERTER_H, INV_TERM_W, INV_TERM_YD[1] - INV_TERM_YD[0], INV_TERM_UP, color="#2A2A2A") for s, dx in INV_TERM_DX.items()]
    p += [*ac_parts(ac.inverter_inlet()), ep_run("AC cord"), ep_run("120V"), ep_cable_clips("120V")]
    return '\n'.join(p)


def cct_e_ac_points():
    """The 120V cable from the inverter's inlet box to the cooler outlet's box (x, yd, z) — the 3D run and the 2D sheets draw THIS."""
    return wire_points("120V")


def light_fixtures():
    """Physical lighting hardware — white LED strips (Cct F), red safelight strips (Cct D), and the two
    ceiling pull-cord switches (with beaded pull cords). SINGLE OWNER — electrical + overview both draw
    this (from the shared LED_PANELS/SAFE_XS/PULL_SW_* data), so the fixtures can't drift. The circuit
    CONDUCTORS to them are _multi_run('F'/'D')."""
    cz = ov.C_HGT
    p = []
    for x0, y0, wx, wyd in LED_PANELS:                   # each run in a 981ASL channel, centered on its 40mm lane
        if wx <= wyd:
            x0, wx = x0 + (wx - LED_CH_W) / 2, LED_CH_W
        else:
            y0, wyd = y0 + (wyd - LED_CH_W) / 2, LED_CH_W
        p.append(draw.ruby_box("White LED Strip (Cct F)", x0, y0, cz - LED_CH_H, wx, wyd, LED_CH_H,
                             color=draw.C_LED_W, alpha=0.4))
    for sx in SAFE_XS:
        p.append(draw.ruby_box("Safelight Strip (Cct D)", sx + (40 - LED_CH_W) / 2, 100, cz - LED_CH_H, LED_CH_W, 1667,
                             LED_CH_H, color=draw.C_SAFE, alpha=0.4))
    # each pull switch (relay coil only) in its own 6515N11 box, cover down, ears along Yd (clear of the trunk), held by
    # its ears on 2 CD-welded M4 studs on a roof flat (washer + nut under each ear); the chain through a hole in the cover
    for k, swx in enumerate(PULL_SW_X):
        cx, cy = swx + 20, PULL_SW_YD + 20
        nm = "Pull Switch (ceiling)" + ("" if k == 0 else " F")
        p.append(draw.ruby_box(nm, cx - MSW_BOX_W / 2, cy - MSW_BOX_H / 2, cz - MSW_BOX_D, MSW_BOX_W, MSW_BOX_H, MSW_BOX_D,
                               color=draw.C_SWITCH))
        for sgn in (-1, 1):
            y0 = cy + sgn * MSW_BOX_H / 2
            p.append(draw.ruby_box(f"{nm} mounting ear", cx - MSW_BOX_W / 2 + 6, min(y0, y0 + sgn * (MSW_BOX_EAR_SPAN - MSW_BOX_H) / 2),
                                   cz - MSW_BOX_EAR_T, MSW_BOX_W - 12, (MSW_BOX_EAR_SPAN - MSW_BOX_H) / 2, MSW_BOX_EAR_T,
                                   color=draw.C_SWITCH))
            sy = cy + sgn * (MSW_BOX_H + MSW_BOX_EAR_SPAN) / 4             # stud through the ear's hole, mid-ear
            zn = cz - MSW_BOX_EAR_T - CD_STUD_M4_WASHER_T
            p.append(draw.ruby_cylinder(f"{nm} CD weld stud M4", cx, sy, cz - CD_STUD_M4_L, CD_STUD_M4_D / 2, CD_STUD_M4_L,
                                        color=draw.C_STEEL, axis="z", n=10))
            p.append(draw.ruby_cylinder(f"{nm} stud washer M4", cx, sy, zn, CD_STUD_M4_WASHER_D / 2, CD_STUD_M4_WASHER_T,
                                        color=draw.C_STEEL, axis="z", n=12))
            p.append(draw.ruby_cylinder(f"{nm} stud nut M4", cx, sy, zn - CD_STUD_M4_NUT_H, CD_STUD_M4_NUT_AF / math.sqrt(3),
                                        CD_STUD_M4_NUT_H, color=draw.C_STEEL, axis="z", n=6))
    for nm, (x, y, z), ax_, sgn in pull_switch_glands():        # 69915K47 PG-7 cord grips
        p.append(draw.ruby_cylinder(nm, x if sgn > 0 else x - CORD_GRIP_L, y if sgn > 0 or ax_ == "x" else y - CORD_GRIP_L,
                                    z, CORD_GRIP_D / 2, CORD_GRIP_L, color="#2B2B30", axis=ax_, n=6))
    p.append(draw.ruby_pipe_run("Pull-switch jumper (18/4 cut from the loop roll, D box -> F box)", pull_switch_jumper_points(),
                                SWITCH_LOOP_CABLE_OD / 2, color="#6B7280", elbow_r=4.4))
    for swx in PULL_SW_X:
        cordx, cordy = swx + 20, PULL_SW_YD + 20
        z0, z1 = PULL_CORD_BOTTOM_Z, cz - MSW_BOX_D      # bottom clears the deployed chem shelf below
        nb = max(8, int((z1 - z0) / 20)); bh = (z1 - z0) / nb
        for k in range(nb):
            rr = 3.5 if k % 2 == 0 else 2.0
            p.append(draw.ruby_cylinder("Pull Cord", cordx, cordy, z0 + k * bh, rr, bh, color=draw.C_CORD, axis="z", n=8))
        p.append(draw.ruby_cylinder("Pull Cord Knob", cordx, cordy, z0 - 16, 6, 16, color=draw.C_CORD, axis="z", n=10))
    return '\n'.join(p)


# _pump_circuit() RETIRED (Phase: circuit_runs reconciliation) — the Cct-C pump distribution
# is single-sourced from pw.panel_power() (the water model owns the corridor pump panel);
# circuit_runs() now draws cct_c_feed() + pw.panel_power(include_switch=False).


def cct_c_feed():
    """Fuses C1 + C2 → the master pump switch's two LINE studs, and its C2 LOAD wire into the pump cable. SINGLE OWNER: electrical and the
    overview both call this. (The switched pump cable itself is pw.panel_power, off `pump_feed_head`.)"""
    return "\n".join(ep_run(k) for k in ("C1", "C2", "C2 out", "C -"))


def cable_trunking():
    """The 40x25 PVC ceiling trunk bundling every circuit, base on the near top side rail's inner face (no hole in the
    wall or roof sheet), and the vertical riser from the IP65 box, in two pieces. SINGLE OWNER — circuit_runs() + the
    overview model both call this."""
    tx0, tx1 = trunk_span()
    return '\n'.join([draw.ruby_box("Cable Trunking (40x25 PVC)", tx0, CEIL_TRUNK_YD0, CEIL_TRUNK_Z0, tx1 - tx0,
                                    CEIL_TRUNK_YD1 - CEIL_TRUNK_YD0, CEIL_TRUNK_Z1 - CEIL_TRUNK_Z0, color=draw.C_TRUNK),
                       *(draw.ruby_box(f"Cable riser trunking (40x25 PVC, on the {on})", EP_RISER_X - EP_RISER_W / 2, y, z0, EP_RISER_W,
                                       EP_RISER_D, z1 - z0, color=draw.C_TRUNK) for on, y, z0, z1 in ep_riser_pieces())])


def near_top_rail():
    """The container's near (pinhole-wall) top side rail, 60x60 RHS (tbs_constants TOP_RAIL_*, assumed — measure) —
    context: the ceiling trunk is screwed to its inner face and the filter heads pass under it."""
    return draw.ruby_box("Container near top side rail (context, 60x60 RHS)", 0, TOP_RAIL_NEAR_YD0, TOP_RAIL_Z0, ov.C_LEN,
                         CONTAINER_TOP_RAIL, CONTAINER_TOP_RAIL, color=draw.C_SHELL, alpha=0.35)


def conduit_clips():
    """The ceiling trunk's rail screws and the wall riser's base fixings. Every cable P-clip is emitted by its own run
    (ruby_clip_run on the run's point-list), so it can't drift off the conductor."""
    C_CLIP = "#55575e"
    p = []
    yh = CEIL_TRUNK_YD0 + 1.5                           # the screw head on the trunk base's inner face
    for i, sx in enumerate(trunk_screw_xs()):
        p.append(draw.ruby_bolt(f"Ceiling trunk screw #12 {i + 1} (into the top side rail)", sx, yh - IBC_BC_SCREW_L,
                                CEIL_TRUNK_SCREW_Z, IBC_BC_SCREW_L, radius=IBC_BC_SCREW_D / 2, axis="y", color=C_CLIP,
                                head="far", nut=None, spec="90822A580"))
    # The riser, each piece fixed through its base near both ends: #6 screws into the EP backboard, M5 CD-welded studs on the
    # wall's inner flat with a flange nut inside.
    for i, sz in enumerate(riser_fix_zs()):
        if sz <= EP_TOP_Z:
            p.append(draw.ruby_bolt(f"Riser trunk screw #6 {i + 1} (EP backboard)", EP_RISER_X, EP_FACE_YD + 1.5 - WS6_L, sz, WS6_L,
                                    radius=FASTENERS["91070A252"]["d"] / 2, axis="y", color=C_CLIP, head="far", nut=None, spec="91070A252"))
        else:
            p += cd_stud_m5(f"Riser trunk {i + 1}", EP_RISER_X, 0, sz, "y", C_CLIP, base_t=1.5)
    return '\n'.join(p)


def cd_stud_m5(tag, x, y, z, axis, color, base_t=1.0):
    """An M5 CD-welded stud and its serrated flange nut over a base_t thick clip tab / trunk base: axis "y" stands it off
    a wall flat at Yd y into the room; axis "z" hangs it from a roof flat at Z z."""
    if axis == "y":
        return [draw.ruby_cylinder(f"{tag} CD weld stud M5", x, y, z, CD_STUD_M5_D / 2, CD_STUD_M5_L, color=color, axis="y", n=10),
                draw.ruby_cylinder(f"{tag} stud flange nut M5", x, y + base_t, z, CD_NUT_M5_FLANGE_D / 2, CD_NUT_M5_H,
                                   color=color, axis="y", n=12)]
    return [draw.ruby_cylinder(f"{tag} CD weld stud M5", x, y, z - CD_STUD_M5_L, CD_STUD_M5_D / 2, CD_STUD_M5_L, color=color,
                               axis="z", n=10),
            draw.ruby_cylinder(f"{tag} stud flange nut M5", x, y, z - base_t - CD_NUT_M5_H, CD_NUT_M5_FLANGE_D / 2, CD_NUT_M5_H,
                               color=color, axis="z", n=12)]


def cct_e_feed():
    """Cct E (inverter) DC branch, off the busbars: (+) busbar → 5005 40A ANL → 6006 disconnect → inverter +, and (−) busbar
    → inverter −, 8 AWG. The 6006 is on the EP fascia; the 5005 on the backboard just below the fascia. SINGLE OWNER — the electrical model,
    the overview's Electrical group and construction 4.2 all call this."""
    return '\n'.join([draw.ruby_box("Inverter fuse (Blue Sea 5005, 40A ANL)", INV_FUSE_X0, EP_FACE_YD, INV_FUSE_Z0, ANL_BLK_W, ANL_BLK_H, ANL_BLK_L, color="#222222"),
                      m6006("Inverter disconnect (Blue Sea 6006)", INV_DISC_CX, INV_DISC_CZ, EP_CTRL_FACE_YD),
                      *(ep_run(k) for k in ("inverter +", "inverter link", "inverter out", "inverter -")), ep_cable_clips("inverter -", "inverter out")])


def solar_array():
    """3x 200W panels on a 30deg ground tilt frame, exterior of the pinhole wall,
    door-end so the right edge clears the pinhole sightline; + PV run to the panel.
    Shared with the focused electrical model (generate_electrical_model.py)."""
    p = []
    th = math.radians(SOLAR_TILT_DEG)
    pitch = SOLAR_PANEL_W + SOLAR_GAP
    top_z = SOLAR_ARRAY_Z + 120 + SOLAR_PANEL_L * math.sin(th)      # high edge on the container side: the glass faces away from it, to the sun
    for i in range(SOLAR_N):
        x = SOLAR_ARRAY_X + i * pitch
        p.append(draw.tilted_slab(f"Solar Panel {i + 1} (200W)", x, SOLAR_ARRAY_YD,
                             top_z, SOLAR_PANEL_W, SOLAR_PANEL_L,
                             SOLAR_PANEL_T, -SOLAR_TILT_DEG, "#1B3A6B", alpha=0.3))
    span = (SOLAR_N - 1) * pitch + SOLAR_PANEL_W
    low_yd = SOLAR_ARRAY_YD - SOLAR_PANEL_L * math.cos(th)
    p.append(draw.ruby_box("Tilt Frame front rail", SOLAR_ARRAY_X, low_yd - 20,
                      SOLAR_ARRAY_Z, span, 40, 120, color=draw.C_STEEL))
    p.append(draw.ruby_box("Tilt Frame back rail", SOLAR_ARRAY_X, SOLAR_ARRAY_YD - 20,
                      SOLAR_ARRAY_Z, span, 40, 60, color=draw.C_STEEL))
    for x in (SOLAR_ARRAY_X, SOLAR_ARRAY_X + span - 40):
        p.append(draw.ruby_box("Tilt Frame back leg", x, SOLAR_ARRAY_YD - 20, SOLAR_ARRAY_Z,
                          40, 40, top_z - SOLAR_ARRAY_Z, color=draw.C_STEEL))
    for sym, col in (("+", C_PV_POS), ("-", "#1A1A1A")):
        for i in range(SOLAR_N):
            pts = solar_cable_points(i, sym)
            p.append(draw.ruby_pipe_run(f"PV cable {i + 1} ({sym}) (panel -> power panel)", pts, PV_CABLE_OD / 2, color=col, min_bend=4 * PV_CABLE_OD, elbow_r=4 * PV_CABLE_OD))
            p.append(draw.ruby_cylinder(f"PV cable {i + 1} ({sym}) plug", pts[-1][0], pts[-1][1], pts[-1][2], PV_PLUG_D / 2, PV_PLUG_L, color="#2A2A2A", axis="y"))
    return '\n'.join(p)


def circuit_runs():
    """Ceiling cable-trunking spine + the 7 color-coded circuits (A,B,C1,C2,D,E,F) to their loads.
    Single-load circuits (A,B,C,E) trace fuse-block→load; the lighting circuits
    (F white LED, D safelight) fan out to ALL of their ceiling fixtures."""
    p = [cable_trunking()]
    for cct in ("A", "B"):
        p.append(_run(cct, LOADS[cct]))
    p.append(cct_e_feed())                 # Cct E: short fuse-E → inverter DC feed (local, not a ceiling loop)
    # Cct C: fuse → master switch (shared leg), then the switched feed to the CORRIDOR PUMP PANEL is
    # single-sourced from the water model (pw.panel_power) — the SAME pump distribution the overview +
    # construction draw, so electrical can't drift to a stale pump layout (retired em._pump_circuit).
    p.append(cct_c_feed())
    import generate_pinhole_water_panel as pw   # late: pw owns the Cct-C pump distribution (water panel)
    p.append(pw.panel_power(include_switch=False))
    p.append(_multi_run("F", LED_ENDS))    # 4× white LED (2 tray + 2 corridor)
    p.append(_multi_run("D", SAFE_ENDS))   # 3× safelight
    p.append(fan_b_flex())
    p.append(circuit_returns())
    return '\n'.join(p)


def fan_b_flex():
    """SINGLE OWNER of the Fan B flexible connector — the SOFT jumper (curly coil cord) from the
    fixed wall box out to Fan B on the swinging panel, unplugged before the panel swings. em owns
    the Cct-B conductor; the overview + construction models call THIS rather than keep a copy, so
    the flex can't drift from the box (`_FANB_BOX_X`) the way it did (overview at 420, em at 300)."""
    return draw.ruby_coil_cord("Fan B coiled cord (box -> fan, Cct B)", fan_b_flex_points(), r=5, color=CCT["B"][0])


# ── Ventilation fans + light-safe baffle ducts (Phase 1: owner = electrical; Cct A/B) ──
def cooler_inlet():
    """The evaporative cooler's supply inlet on the pinhole wall — owned here like the fans' baffle ducts (fans() /
    fan_duct()); the overview composes it. A fabricated light-trap BAFFLE BOX on the wall's inside face (Ventilation
    Sheet 5): air enters through the Ø8in stub in the back plate, hits the baffle hung from the lid, runs DOWN the
    back channel, under the baffle and UP the front channel, out a slot in the top — two 180° turns, no line of sight.
    The back plate's top + bottom flanges bolt (2× M8 each) into tapped flat bars stitch-welded to the wall's inner
    flats, so the box stands off the wall by the bar thickness; the stub runs from the seat through the wall hole to
    just inside the outer crests, sealed to the hole from outside. Outside: the Ø200 flex rises off the cooler, turns
    90° and plugs into the stub on a gasketed push-in coupling."""
    x0, x1, z0, z1 = EVAP_BOX_X0, EVAP_BOX_X1, EVAP_BOX_Z0, EVAP_BOX_Z1
    d, t, by, w, y0 = EVAP_BOX_D, EVAP_BOX_T, EVAP_BAFFLE_YD, EVAP_BOX_X1 - EVAP_BOX_X0, EVAP_BOX_YD0
    fl, yi = EVAP_BOX_FLANGE, EVAP_BOX_YD0 + EVAP_BOX_T
    cx, cz, r = EVAP_DUCT_X, EVAP_DUCT_Z, EVAP_DUCT_D / 2
    C = draw.C_DUCT
    p = [draw.ruby_box("Cooler baffle box back plate (+ wall flanges)", x0, y0, z0 - fl, w, t, z1 - z0 + 2 * fl, color=C,
                       hole_axis="y", holes=[(cx, cz, EVAP_PLATE_HOLE_D / 2)]),
         draw.ruby_box("Cooler baffle box side (left)", x0, yi, z0, t, d - t, z1 - z0, color=C),
         draw.ruby_box("Cooler baffle box side (right)", x1 - t, yi, z0, t, d - t, z1 - z0, color=C),
         draw.ruby_box("Cooler baffle box floor", x0 + t, yi, z0, w - 2 * t, d - 2 * t, t, color=C),
         draw.ruby_box("Cooler baffle box front", x0 + t, y0 + d - t, z0, w - 2 * t, t, z1 - z0, color=C),
         draw.ruby_box("Cooler baffle box lid (over the back channel)", x0 + t, yi, z1 - t, w - 2 * t, by, t, color=C),
         draw.ruby_box("Cooler baffle box baffle", x0 + t, y0 + by, z0 + EVAP_BAFFLE_GAP, w - 2 * t, t,
                       z1 - z0 - EVAP_BAFFLE_GAP, color=C)]
    # Ø8in stub (seat → just inside the outer crests): a 1mm-wall tube drawn as a 48-gon with a round bore
    ro, sy0 = EVAP_STUB_OD / 2, -(CONTAINER_CORRUGATION_DEPTH - EVAP_STUB_RECESS)
    ring = [(cx + ro * math.cos(2 * math.pi * k / 48), cz + ro * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    p.append(draw.ruby_prism("Cooler inlet stub (Ø8in galvanized, seam-sealed to the back plate)", ring, sy0, EVAP_STUB_L,
                             color=C, axis="y", holes=[(cx, cz, ro - 1)]))
    # wall bars + flange bolts: a bar behind each flange, 2× M8×20 + washer from the room into its taps
    bx0 = (x0 + x1) / 2 - EVAP_WALL_BAR_L / 2
    for nm, zc in (("bottom", z0 - fl / 2), ("top", z1 + fl / 2)):
        p.append(draw.ruby_box(f"Cooler box wall bar ({nm}, 5/16 x 1in, welded)", bx0, 0, zc - EVAP_WALL_BAR_W / 2,
                               EVAP_WALL_BAR_L, EVAP_WALL_BAR_T, EVAP_WALL_BAR_W, color=draw.C_STEEL))
        for sx in (-1, 1):
            bx = (x0 + x1) / 2 + sx * EVAP_WALL_BOLT_DX
            p.append(draw.ruby_bolt("Cooler box flange bolt M8x20", bx, 0, zc, yi,   # bar + flange (Yd 0..yi); the washer + head stand on the flange
                                    radius=EVAP_WALL_BOLT_D / 2, axis="y", color="#3A3A42", head="far", nut=None,
                                    spec="91280A083", washer_spec="91166A270", washers=(1, 0)))
    # Outside: Ø200 flex off the cooler top → 90° → plugs into the stub on the gasketed push-in coupling.
    ext, cd, ch = -WALL_T, EVAP_D, EVAP_H
    cpl_y0 = sy0 + EVAP_STUB_L - EVAP_COUPLING_L
    p.append(draw.ruby_cylinder("Cooler flex push-in coupling (8in, gasketed)", cx, cpl_y0, cz, ro - 3, EVAP_COUPLING_L,
                                color=draw.C_STEEL, axis="y"))
    p.append(draw.ruby_flex_run("Evap Flex Duct", [(cx, ext - 100 - cd / 2, ch), (cx, ext - 100 - cd / 2, cz), (cx, cpl_y0, cz)],
                                r, color=C))
    return '\n'.join(p)


def fans(which="both"):
    """Cross-ventilation fans + light-safe baffle ducts on OPPOSITE end walls,
    diagonal low-in / high-out:
      Fan A (exhaust) — sealed/IBC end wall (X=C_LEN), in the plumbing corridor
        directly ABOVE the X1 fill port (Yd=1181, Z=2000) — the only full-height
        clear channel past the 1000L direct-stack.
      Fan B (intake)  — cargo-door panel (X=0, left), low (Z=600).

    Each fan sits at the INTERIOR mouth of a box-section baffle duct bolted to
    the wall interior: DUCT_DEPTH (Fan A) or FAN_B_DUCT_DEPTH (along the fan axis) x DUCT_W (200mm,
    Yd) x DUCT_HEIGHT (200mm, Z), translucent galvanized steel. Inside, two
    150x150mm flat baffle plates are offset top/bottom at 1/3 and 2/3 depth to
    break the line of sight (light-safe S-path) while passing full airflow.
    """
    # Fan A: far end wall (X=C_LEN, exterior on +X); duct projects -X into container.
    # Fan B: cargo-door panel (X=0, exterior on -X); duct projects +X into container.
    # `which`: "both" (default), "A", or "B" — the construction model installs Fan A early
    # (before the far IBC column buries it) and Fan B later.
    out = []
    if which in ("both", "A"):
        out += fan_duct("Fan A (exhaust)", C_LEN, +1, FAN_A_YD, FAN_A_H, END_WALL_T)
    if which in ("both", "B"):
        out += fan_duct("Fan B (intake)", FAN_B_BAND_T, -1, FAN_B_YD, FAN_B_H, FAN_B_BAND_T, mount="teenut")
    return '\n'.join(out)


def fan_duct(tag, wall_x, ext, yc, zc, sub_t, mount="bracket"):
    """One axial panel fan + light-safe baffle duct opening into the container.

    `ext` = +1 if the exterior is on +X, -1 on -X. `wall_x` is the substrate's INTERIOR face and `sub_t`
    its thickness toward the exterior (Fan A: the end wall; Fan B: the ply band). Stack, interior →
    exterior: fan on its adapter plate, duct, 5mm mount leg, substrate, 5708N17 louvre. mount="bracket" (Fan A,
    ventilation Sheet 2): L-bracket leg + wrap lip through the hole, 4× #12 × 3/4in drilling screws from the interior; a 380mm
    exterior louvre box (Sheet 4) carries the louvre. mount="teenut" (Fan B, Sheet 3): duct mounting flange on the
    panel's interior face, 2× M8 into captive tee-nuts; louvre on a 3mm adapter plate screwed to the ply.
    Returns a list of ruby strings. Shared single source of truth for the
    Overview fans() and the focused Light-Trap model (Fan B on the hinge panel).
    """
    r, bd = FAN_VENTURI_D / 2, FAN_BODY_D     # Ø144.5 venturi, 51mm body (Orion OD172SAP-12HB)
    fw, fh = FAN_FRAME_W, FAN_FRAME_H         # 172 × 150 frame
    pt = _FAN_PT                              # fan adapter plate on the duct mouth flange
    dd, dh = DUCT_DEPTH if mount == "bracket" else FAN_B_DUCT_DEPTH, DUCT_HEIGHT
    dw = DUCT_HEIGHT                          # 200 wide (Yd) — square section
    bf, bft = 125, 8                          # baffle plates: FULL height (Z, welded top +
                                              # bottom) × 125 wide (Yd) — leaves a 75mm airflow
                                              # gap on one SIDE; the two plates take opposite
                                              # sides so air winds left↔right (horizontal S-path)
                                              # while the overlap blocks the line of sight
    flo, flt = 30, _FAN_FLT                   # flange overhang past the duct, + plate thickness
    epw = FAN_A_EXT_FRAME                     # louvre box back flange, square (ventilation Sheet 4)
    xi, xo = wall_x, wall_x + ext * sub_t     # substrate interior / exterior faces

    if True:
        mouth_x = xi - ext * (flt + dd)
        x0 = min(xi - ext * flt, mouth_x)
        out = [draw.ruby_box(f"{tag} baffle duct", x0, yc - dw / 2, zc - dh / 2,
                        dd, dw, dh, color=draw.C_DUCT, alpha=0.5)]
        # baffle plates — full height (welded top + bottom), offset left/right in Yd,
        # leaving a 75mm airflow gap on one side each (horizontal S-path)
        out.append(draw.ruby_box(f"{tag} baffle plate 1", x0 + dd / 3 - bft / 2,
                            yc - dw / 2, zc - dh / 2, bft, bf, dh, color=draw.C_FAN))
        out.append(draw.ruby_box(f"{tag} baffle plate 2", x0 + 2 * dd / 3 - bft / 2,
                            yc + dw / 2 - bf, zc - dh / 2, bft, bf, dh, color=draw.C_FAN))
        # ── duct mouth: the duct walls turn out 90° into a 10mm flange; a 5mm ADAPTER plate (Ø150 bore) butts it
        #    with 4× M5 + nut, and the fan's 3mm front flange screws to the plate with 4× M4 into taps through its
        #    Ø4.3 holes (162 × 133.3) — the fan sits OUTSIDE the duct, on the plate (ventilation Sheets 2/3) ──
        sk, fl_w, pr = 10, dw + 2 * flo, FAN_DIAM / 2
        for nm, y0, z0, w, h in (("top", yc - fl_w / 2, zc + dh / 2, fl_w, flo), ("bottom", yc - fl_w / 2, zc - fl_w / 2, fl_w, flo),
                                 ("left", yc - fl_w / 2, zc - dh / 2, flo, dh), ("right", yc + dw / 2, zc - dh / 2, flo, dh)):
            out.append(draw.ruby_box(f"{tag} duct mouth flange {nm}", min(mouth_x, mouth_x + ext * sk), y0, z0,
                                sk, w, h, color=draw.C_STEEL))
        ax0 = min(mouth_x, mouth_x - ext * pt)
        for nm, y0, z0, w, h in (("top", yc - fl_w / 2, zc + pr, fl_w, fl_w / 2 - pr), ("bottom", yc - fl_w / 2, zc - fl_w / 2, fl_w, fl_w / 2 - pr),
                                 ("left", yc - fl_w / 2, zc - pr, fl_w / 2 - pr, 2 * pr), ("right", yc + pr, zc - pr, fl_w / 2 - pr, 2 * pr)):
            out.append(draw.ruby_box(f"{tag} fan adapter plate {nm}", ax0, y0, z0, pt, w, h, color=draw.C_ALUM))
        for by in (yc - dw / 2 - flo / 2, yc + dw / 2 + flo / 2):
            for bz in (zc - dh / 2 - flo / 2, zc + dh / 2 + flo / 2):
                out.append(draw.ruby_bolt(f"{tag} adapter bolt M5", min(mouth_x - ext * pt, mouth_x + ext * sk), by, bz,
                                    pt + sk, radius=2.5, axis="x", color="#3A3A42",            # flat head flush in the plate's fan face, nyloc on the duct flange
                                    head="base" if ext > 0 else "far", nut="far" if ext > 0 else "base",
                                    spec="92125A212", nut_spec="93625A200"))
        fan_x = mouth_x - pt - bd if ext > 0 else mouth_x + pt   # fan body seats on the adapter plate
        for sy in (-1, 1):
            for sz in (-1, 1):
                out.append(draw.ruby_bolt(f"{tag} fan screw M4", min(mouth_x, mouth_x - ext * (pt + FAN_FLANGE_T)),
                                    yc + sy * FAN_HOLE_SP / 2, zc + sz * FAN_HOLE_SP_V / 2, pt + FAN_FLANGE_T, radius=2,
                                    axis="x", color="#3A3A42", head="base" if ext > 0 else "far", nut=None, spec="92005A218"))
        fr_y0, fr_y1 = yc - fw / 2, yc + fw / 2
        fr_z0, fr_z1 = zc - fh / 2, zc + fh / 2
        out.append(draw.ruby_box(f"{tag} fan frame top", fan_x, fr_y0, zc + r,
                            bd, fw, fr_z1 - (zc + r), color=draw.C_FAN))
        out.append(draw.ruby_box(f"{tag} fan frame bottom", fan_x, fr_y0, fr_z0,
                            bd, fw, (zc - r) - fr_z0, color=draw.C_FAN))
        out.append(draw.ruby_box(f"{tag} fan frame left", fan_x, fr_y0, zc - r,
                            bd, (yc - r) - fr_y0, 2 * r, color=draw.C_FAN))
        out.append(draw.ruby_box(f"{tag} fan frame right", fan_x, yc + r, zc - r,
                            bd, fr_y1 - (yc + r), 2 * r, color=draw.C_FAN))
        hub_r = r * 0.26
        out.append(draw.ruby_cylinder(f"{tag} fan hub", fan_x, yc, zc, hub_r, bd,
                                 color=draw.C_STEEL, axis="x"))
        bt, bw = 6, 30                                 # impeller blade thickness/width
        bx, bl = fan_x + bd * 0.45, r * 0.88 - hub_r   # blade plane + length
        out.append(draw.ruby_box(f"{tag} fan blade up", bx, yc - bw / 2, zc + hub_r,
                            bt, bw, bl, color=draw.C_ALUM))
        out.append(draw.ruby_box(f"{tag} fan blade down", bx, yc - bw / 2,
                            zc - hub_r - bl, bt, bw, bl, color=draw.C_ALUM))
        out.append(draw.ruby_box(f"{tag} fan blade left", bx, yc - hub_r - bl,
                            zc - bw / 2, bt, bl, bw, color=draw.C_ALUM))
        out.append(draw.ruby_box(f"{tag} fan blade right", bx, yc + hub_r,
                            zc - bw / 2, bt, bl, bw, color=draw.C_ALUM))
        # ── wall side, as ventilation Sheet 2 (Fan A, mount="bracket") / Sheet 3 (Fan B, mount="teenut") ──
        fl_w, br = dw + 2 * flo, FAN_DIAM / 2
        C_FIX, C_TEE = "#3A3A42", "#A8763A"

        def ring(name, x0, t, half, color):           # square plate of half-width `half` with the Ø150 bore (square-cut)
            for nm, y0, z0, w, h in (("top", yc - half, zc + br, 2 * half, half - br),
                                     ("bottom", yc - half, zc - half, 2 * half, half - br),
                                     ("left", yc - half, zc - br, half - br, 2 * br),
                                     ("right", yc + br, zc - br, half - br, 2 * br)):
                out.append(draw.ruby_box(f"{name} {nm}", x0, y0, z0, t, w, h, color=color))

        def hex_screw(name, face_x, into, y, z, rad, length):   # shank `length` from face_x INTO the stack (`into` = ±1), hex head outside the face
            out.append(draw.ruby_cylinder(name, min(face_x, face_x + into * length), y, z, rad, length,
                                          color=C_FIX, axis="x"))
            out.append(draw.ruby_cylinder(f"{name} head", min(face_x, face_x - into * rad * 1.35), y, z, rad * 1.65,
                                          rad * 1.35, color=C_FIX, axis="x", n=6))

        leg_face = xi - ext * flt                       # interior face of the bracket leg / duct mounting flange
        seat = leg_face - ext * DUCT_SHEET_T            # duct's wall lip: each side turned out, corners cut away, M4 screws tapped into the leg
        r0, lh = dw / 2, DUCT_LIP_HALF
        halves = ((-lh, -DUCT_LIP_NOTCH), (DUCT_LIP_NOTCH, lh)) if mount == "teenut" else ((-lh, lh),)
        for s1, side in ((-1, "low"), (1, "high")):
            e0 = min(s1 * r0, s1 * (r0 + DUCT_LIP_W))
            out.append(draw.ruby_box(f"{tag} duct wall lip side {side}", min(leg_face, seat), yc + e0, zc - lh, DUCT_SHEET_T, DUCT_LIP_W, 2 * lh, color=draw.C_STEEL))
            for a, b in halves:
                out.append(draw.ruby_box(f"{tag} duct wall lip {side}", min(leg_face, seat), yc + a, zc + e0, DUCT_SHEET_T, b - a, DUCT_LIP_W, color=draw.C_STEEL))
            for s2 in (-1, 1):
                for y, z in ((s1 * DUCT_LIP_SCR_R, s2 * DUCT_LIP_SCR_P), (s2 * DUCT_LIP_SCR_P, s1 * DUCT_LIP_SCR_R)):
                    out.append(draw.ruby_bolt(f"{tag} duct screw M4", min(seat, xi), yc + y, zc + z, flt + DUCT_SHEET_T, radius=2, axis="x", color=C_FIX,
                                              head="base" if ext > 0 else "far", nut=None, spec="92005A218", washer_spec="91166A230", washers=(DUCT_LIP_WASHER_N, 0)))
        corners = [(yc + sy * (dw / 2 + flo / 2), zc + sz * (dh / 2 + flo / 2)) for sy in (-1, 1) for sz in (-1, 1)]
        if mount == "bracket":
            ring(f"{tag} wall bracket leg", min(xi, leg_face), flt, fl_w / 2, draw.C_ALUM)
            for nm, y0, z0, w, h in (("top", yc - br - flt, zc + br, 2 * (br + flt), flt),       # wrap lip lining the hole edge
                                     ("bottom", yc - br - flt, zc - br - flt, 2 * (br + flt), flt),
                                     ("left", yc - br - flt, zc - br, flt, 2 * br),
                                     ("right", yc + br, zc - br, flt, 2 * br)):
                out.append(draw.ruby_box(f"{tag} wall bracket wrap lip {nm}", min(xi, xo), y0, z0, sub_t, w, h,
                                         color=draw.C_ALUM))
            for y, z in corners:                        # bracket leg → wall: #12 drilling screws from the interior
                hex_screw(f"{tag} wall bracket drilling screw #12", leg_face, ext, y, z, IBC_BC_SCREW_D / 2, IBC_BC_SCREW_L)
            bt, bd_, bf = FAN_A_BOX_T, FAN_A_BOX_D, FAN_A_BOX_FACE / 2     # hat-section louvre box (ventilation Sheet 4)
            ho, hi = epw / 2, bf - bt                                         # back flange outer / inner half-widths
            for nm, y0, z0, w, h in (("top", yc - ho, zc + hi, 2 * ho, ho - hi), ("bottom", yc - ho, zc - ho, 2 * ho, ho - hi),
                                     ("left", yc - ho, zc - hi, ho - hi, 2 * hi), ("right", yc + hi, zc - hi, ho - hi, 2 * hi)):
                out.append(draw.ruby_box(f"{tag} louvre box flange {nm}", min(xo, xo + ext * bt), y0, z0, bt, w, h, color=draw.C_ALUM))
            for nm, y0, z0, w, h in (("top", yc - bf, zc + hi, 2 * bf, bt), ("bottom", yc - bf, zc - bf, 2 * bf, bt),
                                     ("left", yc - bf, zc - hi, bt, 2 * hi), ("right", yc + hi, zc - hi, bt, 2 * hi)):
                out.append(draw.ruby_box(f"{tag} louvre box wall {nm}", min(xo + ext * bt, xo + ext * (bd_ - bt)), y0, z0,
                                         bd_ - 2 * bt, w, h, color=draw.C_ALUM))
            cw, ch = LOUVRE_CUT_W / 2, LOUVRE_CUT_H / 2
            for nm, y0, z0, w, h in (("top", yc - bf, zc + ch, 2 * bf, bf - ch), ("bottom", yc - bf, zc - bf, 2 * bf, bf - ch),
                                     ("left", yc - bf, zc - ch, bf - cw, 2 * ch), ("right", yc + cw, zc - ch, bf - cw, 2 * ch)):
                out.append(draw.ruby_box(f"{tag} louvre box face {nm}", min(xo + ext * (bd_ - bt), xo + ext * bd_), y0, z0,
                                         bt, w, h, color=draw.C_ALUM))
            for sy in (-1, 1):                          # back flange → wall crests: #12 drilling screws at the corners
                for sz in (-1, 1):
                    hex_screw(f"{tag} louvre box drilling screw #12", xo + ext * bt, -ext, yc + sy * FAN_A_BOX_TEK, zc + sz * FAN_A_BOX_TEK, IBC_BC_SCREW_D / 2, IBC_BC_SCREW_L)
            g_face = xo + ext * bd_
        else:
            ring(f"{tag} duct mounting flange", min(xi, leg_face), flt, fl_w / 2, draw.C_STEEL)
            for z in (zc - dh / 2 - flo / 2, zc + dh / 2 + flo / 2):     # 2× M8 into captive tee-nuts, top + bottom (clear of the louvre's mid studs)
                tn = xo - ext * TEENUT_M8_FLANGE_T                      # flange counterbored flush in the exterior face
                tb = tn - ext * TEENUT_M8_BARREL_L                      # barrel end, inside the ply
                hex_screw(f"{tag} flange bolt M8", leg_face, ext, yc, z, 4, abs(tb - leg_face))
                out.append(draw.ruby_cylinder(f"{tag} tee-nut M8 barrel", min(tn, tb), yc, z, TEENUT_M8_BARREL_D / 2, TEENUT_M8_BARREL_L,
                                              color=C_TEE, axis="x"))
                out.append(draw.ruby_cylinder(f"{tag} tee-nut M8 flange", min(xo, tn), yc, z, TEENUT_M8_FLANGE_D / 2, TEENUT_M8_FLANGE_T,
                                              color=C_TEE, axis="x", n=16))
            aw, ah, at = FAN_B_ADAPT_W / 2, FAN_B_ADAPT_H / 2, FAN_B_ADAPT_T   # louvre adapter plate on the exterior skin
            cw, ch = LOUVRE_CUT_W / 2, LOUVRE_CUT_H / 2
            for nm, y0, z0, w, h in (("top", yc - aw, zc + ch, 2 * aw, ah - ch), ("bottom", yc - aw, zc - ah, 2 * aw, ah - ch),
                                     ("left", yc - aw, zc - ch, aw - cw, 2 * ch), ("right", yc + cw, zc - ch, aw - cw, 2 * ch)):
                out.append(draw.ruby_box(f"{tag} louvre adapter plate {nm}", min(xo, xo + ext * at), y0, z0, at, w, h, color=draw.C_ALUM))
            for sy in (-1, 1):                          # adapter plate → ply: #14 sheet-metal screw at the corners
                for sz in (-1, 1):
                    hex_screw(f"{tag} adapter screw #14 sheet-metal", xo + ext * at, -ext, yc + sy * FAN_B_ADAPT_SCR_Y,
                              zc + sz * FAN_B_ADAPT_SCR_Z, SMS14_D / 2, FAN_B_ADAPT_SCR_L)
            g_face = xo + ext * at
        plate_t, stud_l = (FAN_A_BOX_T, LOUVRE_STUD_L) if mount == "bracket" else (FAN_B_ADAPT_T, LOUVRE_STUD_TRIM)
        lw2, lh2 = LOUVRE_W / 2, LOUVRE_H / 2           # McMaster 5708N17 louvre: plate, hoods, 6 studs + nuts, filter
        out.append(draw.ruby_box(f"{tag} louvre plate (5708N17)", min(g_face, g_face + ext * LOUVRE_T), yc - lw2, zc - lh2,
                                 LOUVRE_T, LOUVRE_W, LOUVRE_H, color="#8E9296"))
        hood_x = g_face + ext * LOUVRE_T
        for col in (-1, 1):
            for k in range(7):
                hz = zc - lh2 + 40 + k * (LOUVRE_H - 80) / 6
                out.append(draw.ruby_box(f"{tag} louvre hood", min(hood_x, hood_x + ext * LOUVRE_HOOD), yc + col * 50 - 40, hz - 4,
                                         LOUVRE_HOOD, 80, 8, color="#8E9296"))
        out.append(draw.ruby_box(f"{tag} louvre mesh filter", min(g_face, g_face - ext * LOUVRE_FILTER_D), yc - LOUVRE_CUT_W / 2 + 2,
                                 zc - LOUVRE_CUT_H / 2 + 2, LOUVRE_FILTER_D, LOUVRE_CUT_W - 4, LOUVRE_CUT_H - 4,
                                 color="#B8BCC0", alpha=0.6))
        for sy in (-1, 1):
            for sz in (-1, 0, 1):
                y, z = yc + sy * LOUVRE_STUD_PX / 2, zc + sz * LOUVRE_STUD_PZ / 2
                out.append(draw.ruby_cylinder(f"{tag} louvre stud 1/4in", min(g_face, g_face - ext * stud_l), y, z,
                                              LOUVRE_STUD_D / 2, stud_l, color=C_FIX, axis="x"))
                nb = g_face - ext * plate_t             # nut on the stud, against the back of the box face / adapter plate
                out.append(draw.ruby_cylinder(f"{tag} louvre stud nut", min(nb, nb - ext * 5.6), y, z, 5.6, 5.6,
                                              color=C_FIX, axis="x", n=6))
        return out


def generate_ruby():
    import generate_lighttrap_model as lt   # transport-stay wall anchors (the transport "locks")
    comps = [
        draw.component("Container (ghost)", "Context", context()),
        draw.component("Transport Locks (context)", "Context Loads", lt.wall_anchors()),
        draw.component("Chem Prep Shelf (context)", "Context Loads", ov.shelf()),
        draw.component("Circuit-end loads (context)", "Context Loads", context_loads()),
        draw.component("Solar Array", "Solar Array", solar_array()),
        draw.component("Power Core", "Power Core", power_core()),
        draw.component("Battery Bank", "Battery", battery()),
        draw.component("External Power Panel", "External Panel", external_panel(include_inner=False, include_disconnect=False)),
        draw.component("PV Interior Terminals + Disconnect", "Power Core", pv_inner_terminals() + "\n" + pv_disconnect()),
        draw.component("Circuit-E Inverter", "Inverter", inverter()),
        draw.component("Circuit Runs", "Circuit Runs", circuit_runs()),
        draw.component("Conduit Clips", "Clips", conduit_clips()),
        draw.component("Lighting Fixtures", "Lighting", light_fixtures()),
    ]
    body = '\n'.join(comps)
    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    comp_tags = [t for t in TAGS if t != "Labels"]
    scenes = [
        ("Overview", comp_tags),
        ("Power Core", ["Power Core", "Battery", "Inverter"]),
        ("Distribution", ["Circuit Runs", "Clips", "Power Core", "Battery", "Context Loads"]),
        ("External Panel", ["External Panel", "Solar Array"]),
        ("Labeled", TAGS),
    ]
    scenes_ruby = '[' + ', '.join(
        '["%s", [%s]]' % (n, ', '.join(f'"{t}"' for t in tags))
        for n, tags in scenes) + ']'
    # Scenes that get a tight per-scene camera on a sub-volume (else shared extents).
    zoom = {"Power Core": (EP_X + EP_W / 2, 90, (BA_H_LO + EP_H_HI) / 2, 2600),
            "External Panel": (PWR_PANEL_X + PWR_PANEL_W / 2, PWR_PANEL_FACE_Y,
                               PWR_PANEL_Z + PWR_PANEL_H / 2, 1600)}
    zoom_ruby = '{' + ', '.join(
        '"%s" => [%s, %s, %s, %s]' % (n, draw.mm(x), draw.mm(y), draw.mm(z), draw.mm(d))
        for n, (x, y, z, d) in zoom.items()) + '}'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Electrical Model",
        "There are a number of discrete systems, color-coded in the diagram below. This view is "
        "shown from the optical axis, looking through the container wall. Each of these sub-systems, "
        "has a detailed breakdown of construction, schematic and other diagrams to show how each "
        "system it built, installed, used and maintained. The 3d model below provides a simply way "
        "to view the whole system.",
        draw.model_uid("electrical"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Electrical", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# ── Idempotent rebuild: clear prior groups/instances/text ──
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
# ── Tags ──
{tags_ruby}

# ── Subsystems ──
{body}

# ── In-model labels (Labels tag; visible only in the "Labeled" scene) ──
{elec_labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

# ── Remove stale tags from earlier versions ──
keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── Scenes ── shared iso camera from INSIDE the container, facing the pinhole-wall board (the operator's view); the
#    External Panel scene looks from outside. A tighter eye for the zoom scenes. ──
model.layers.each {{ |l| l.visible = (l.name != "Labels") }}
bb = model.bounds
ctr = bb.center
dir_in = Geom::Vector3d.new(-0.35, 0.85, 0.40); dir_in.normalize!
dir_out = Geom::Vector3d.new(0.72, -0.7, 0.5); dir_out.normalize!
dir = dir_in
eye = ctr.offset(dir, bb.diagonal * 1.5)
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents

zoom = {zoom_ruby}
{scenes_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == default_layer || l.name == "Context" || tags.include?(l.name)) }}
  # A Page captures the active_view camera at add-time (Page has no camera= setter),
  # so set the camera FIRST — zoomed for the detail scenes, shared otherwise.
  if zoom[name]
    zx, zy, zz, zd = zoom[name]
    tgt = Geom::Point3d.new(zx, zy, zz)
    zeye = tgt.offset(name == "External Panel" ? dir_out : dir_in, zd)
    model.active_view.camera = Sketchup::Camera.new(zeye, tgt, Z_AXIS)
  else
    model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
  end
  page = model.pages.add(name)
  page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}

model.commit_operation
{{ success: true, model: "Electrical",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the TBS-001 Electrical SketchUp model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/electrical.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send to the ACTIVE SketchUp document "
                             "(clears it first - open a NEW blank doc before sending)")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "electrical.rb")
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
