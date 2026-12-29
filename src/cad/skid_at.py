# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""skid_at.py — where the filter skid on the pinhole wall, its valves, lines and wires stand, in container coordinates; no drawing."""
import clip_rule as draw
import corridor_at as cp
import electrical_at as em
from tbs_constants import (ACC_BODY_H, ACC_CRADLE_H, ACC_CRADLE_SLOT_D, ACC_CRADLE_SLOT_IN, ACC_CRADLE_W, ACC_SLOT_H, BB_H, BV05_X, CABLE_CLIP_STRAP, CONTAINER_CORR_PITCH,
                           CONTAINER_FLAT_X, DSW_GLAND_L, DV_SMC639, EQPANEL_T, IBC_FRAME_RHS, PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD, PWP_ACC2_X, PWP_ACC2_Z0, PWP_FILTER_TOP_Z,
                           PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_YD, PWP_PANEL_X0, PWP_PANEL_X1, PWP_SROW_Z0, PWP_SV01_X, PWP_SV01_Z, PWP_SV02_Z,
                           SKID_BLOCK_SCREW_BITE, SUMP_SUCTION_WALL_RUN_Z, SV_3525N13, TAP_X, TRUNK_WALL_YD, WALKWAY_BRACKET_XS)

# 3W-DV-01 center — single source for the geometry (kit()) AND the label anchor, so the
# callout can never drift off the diverter again when DV-01 is relocated.
DV01_CX, DV01_CY, DV01_CZ = 4775, cp.CTR_Y + 60, cp.MOUTH_WASTE_Z   # nudged 25mm −X toward the walkway; still +X enough that the port turns run square (DCY drives the filtered-line ribbon notch — don't nudge in Yd without decoupling it)

DIST_BLOCK_Z = cp.PANEL_TOP_Z + 150   # Cct-C busbar center: on the rear panel's FRONT face above the pump shirt (top Z1900),

#   facing the operator; its cables run down the shirt/rear-panel chase
DIST_BLOCK_X = cp.BACK_X - 24          # busbar center X (48 deep off the rear panel's front face)


def dist_block_box():
    """(x0, y0, z0, dx, dy, dz) of the Cct-C 12V distribution block on the rear panel's front face: it spans
    every cable lane leaving its bottom face (the bus drop at the corridor center + the S-05 / S-03 line leads)."""
    ys = [cp.CTR_Y] + [cp.DSW_LINE_YD[k] for k in ("P-05", "P-03")]
    y0, y1 = min(ys) - 25, max(ys) + 12
    return DIST_BLOCK_X - 24, y0, DIST_BLOCK_Z - 45, 48, y1 - y0, 90


P04_DROP_X = PWP_PANEL_X0 + 20       # P-04's Cct-C2 branch drops at the skid backing's pinhole-side edge, clear of the filters
P04_BODY_X = PWP_FILTER_X1 + 30      # P-04 body-center X on the filter skid
TAP_YD = TRUNK_WALL_YD     # 64 — blue trunk / TAP-01 / BV-04 lane: just off the tray near rim (Yd80)
BV04_Z = 1010                          # BV-04 (TAP-01 isolation) center Z

# ── "Labeled" scene callouts (point-anchored on the kit; instance-anchored on pinhole/elec) ──
_FILT_FCY = PWP_FILTER_YD               # 147 — filter body center Yd
_FILT_CZ  = PWP_FILTER_TOP_Z - BB_H / 2    # 2023 — Big-Blue filter body center Z

# Phase-2 skid row (P-04 · SV-02 · DV-02, under the filters) — single-sourced for skid_row/plumbing/labels
SROW_YD, SROW_Z0 = PROC_TRAY_PICKUP_YD, PWP_SROW_Z0   # Yd111 — the skid-row lane (surface-mounted on the ply), straight above the sump pickup
SKID_FACE_YD = 18                          # skid-panel ply front face
SKID_CLIP_YD = SKID_FACE_YD + cp.CLIP_SHIM + cp.RP   # 46.5 — skid riser/run plane: one clip block off the ply (= the F3→SV-01 wall lane)
SV01_Y = SKID_CLIP_YD + 75                         # SV-01 valve lane: 75mm forward of the wall lane (cup access); further out the film frame would touch its handle at full swing
DROP_YD = SKID_CLIP_YD + 2 * cp.RP + 1.5     # 69 — the three corridor drops (SV-01→DV-01, DV-02 waste, P-02→ACC-02):

#   just clear of the skid lane, still inside the tray near-rim strip (rim Yd80)
EDGE_CLIP_FOOT = 2 * (PWP_PANEL_X1 - cp.RIBBON_LANE_X[0])   # 34 — the lane-0 drop clip block ends flush with the ply edge

# Blue-trunk wall clips sit on the wall flats between the near-walkway brackets, so every clip has a flat to
# screw to and none lands on a bracket's wall plate.
TRUNK_CLIP_XS = tuple(x for x in (CONTAINER_FLAT_X + n * CONTAINER_CORR_PITCH for n in range(-6, 7)) if x not in WALKWAY_BRACKET_XS and TAP_X + 40 <= x <= cp.RIBBON_LANE_X[1] - 90)   # off the end elbows

BV05_DROP_X = BV05_X + cp.DV_REACH + 138      # the ACC-02→BV-05 line's way down to BV-05: clears BV-06's handle
ACC2_DROP_CLIP_Z = 920                           # its clip, on the wall's flat above BV-05's own

SW_CLIP_Z = 1780   # the clip on S-05's line cable, behind the rear panel

ACC2_X  = PWP_ACC2_X                          # 3857 — panel center + 180 toward the IBCs (clears SV-02)
ACC2_Z0 = PWP_ACC2_Z0                         # ACC-02 base (Z970 — clear of the stowed solar panels)
# Where the filter board's pipes end and a hose begins
P04_HOSE_Z = 1025                                  # the sump line, under P-04
ACC2_HOSE_X = 4085                                 # P-02's line, before ACC-02
F1_HOSE_X = 2985                                   # DV-02's feed, before filter F1
SV01_HOSE_Z = 955                                  # the filtered line, under SV-01
WASTE_HOSE_ZS = (934, 725)                         # DV-02's waste: off the board's own lane, onto the drop's
SV01_X  = PWP_SV01_X                            # 4250 — SV-01: 300mm left toward F-3, then 300mm back toward the IBC totes
SV01_CZ = PWP_SV01_Z                            # 1610 — valve center = filtered-line in-line height (single-sourced)

# The coiled spray hose after the riser-top elbow: forward and low to the pole area (below the pinhole, Z1024), a long droop for slack, up beside the pole and over to the top of the hose behind it
SPRAY_HOSE_PTS = [(2380, 480, 720), (2330, 660, 440), (2330, 640, 1370), (2380, 625, 1430), (2438, 634, 1382), (2454, 672, 1291)]

PUMP_WIRE_R = 4                                                      # a pump's own 2-core cable, and P-04's two cores in their loom: radius
PUMP_TAP_X = cp.PXC + cp.PVB_R - 10                                  # 5024 — tap tip, 10mm into each pump's back
PUMP_BUS_X = (cp.SHIRT_X + cp.EQT + cp.BACK_X) / 2                   # bus lane: the middle of the shirt / rear-panel chase

P01_LANE_DY = 12                                                     # P-01's cable passes P-02's this far to one side, center to center


def pump_routes():
    """{run: (x, yd, z) points} of the pump cables: the feed from the panel's master switch to the distribution block, from there one cable
    to each corridor pump ("branch P-01", "branch P-02"; the drain pumps' go through their switches: "line P-05", "load P-05", …), and the branch to P-04. The 3D
    runs, their clips and the build123d definitions all draw THESE.

    The corridor's part lies in the chase between the pump-mount shirt and the rear panel, a clear vertical channel behind the pump bodies,
    so no cable crosses a pipe (plumbing-skill rule)."""
    TY, TZ = em.CCT_TRUNK_YD["C1"], em.CCT_TRUNK_Z["C1"]       # pinhole-wall ceiling trunking line — the Cct C lane of electrical.skp's trunk
    by, zc = cp.CTR_Y, DIST_BLOCK_Z                  # 1181 — corridor center (tote-free, between back uprights)
    # The busbar sits on the rear panel's FRONT face above the pump shirt, facing the corridor.  The feed crosses at
    # the ceiling, passes UNDER the frame's top ring rail at the busbar Yd, and drops straight onto the busbar top.
    drop = DIST_BLOCK_X                              # over the busbar, just −X of the rear uprights (5104+)
    urz = cp.TOP_Z - IBC_FRAME_RHS - 60           # 2185 — under the top ring rail (bottom 2245), above the panel/pumps
    z_lo = cp.PSTACK['P-01'] + 90                    # 705  — lowest pump tap
    z_p02 = cp.PSTACK["P-04"] + 90                   # 1030 — P-02 stands in P-04's vacated slot
    assert abs(by - P01_LANE_DY - cp.IBC4_DRAW_YD) >= cp.RP + PUMP_WIRE_R      # both pass beside the X4 waste pickup, which crosses the back of the panel
    out = {"feed": [*em.pump_feed_head(), (P04_DROP_X, TY, TZ), (drop, TY, TZ), (drop, by, TZ), (drop, by, urz), (drop, by, zc + 45)],
           "branch P-01": [(PUMP_BUS_X, by - P01_LANE_DY, zc - 45), (PUMP_BUS_X, by - P01_LANE_DY, z_p02 - 30), (PUMP_BUS_X, by, z_p02 - 30 - P01_LANE_DY), (PUMP_BUS_X, by, z_lo),
                   (PUMP_TAP_X, by, z_lo)]}      # P-01's own cable, beside P-02's to below that pump's tap
    # P-04 (on the filter skid), AROUND the filters: down out of the ceiling trunk at the pinhole-side plywood edge, back under the top side
    # rail onto the ply face, DROP the edge (clear of F-1/F-2/F-3 at X3161+), run +X below the filter sumps to under P-04, then tap +Yd into
    # its body from the wall side: Cct C2's two cores of the shared cable, whose jacket is slit in the trunk here.  Never passes through a filter or the skid row's plumbing plane.
    z, face = SROW_Z0 + cp.PVB_R, EQPANEL_T + PUMP_WIRE_R + CABLE_CLIP_STRAP   # on its P-clips on the backing's face (the strap stands it off)
    out["branch P-04"] = [(P04_DROP_X, TY, TZ), (P04_DROP_X, TY, em.WALL_DROP_Z + 4), (P04_DROP_X, face, em.WALL_DROP_Z + 4 - (TY - face)), (P04_DROP_X, face, z), (P04_BODY_X, face, z), (P04_BODY_X, SROW_YD - 14, z)]
    # Drain pumps P-05 / P-03 are switched locally: bus → through the panel + shirt → the S-05 / S-03
    # switch on the near-upper board (line) → back behind the pump → pump tap (load).
    X, YC, YL = cp.DSW_CABLE_X, cp.DSW_CABLE_YD, cp.DSW_LOAD_YD
    for pump in ("P-05", "P-03"):
        ly = cp.DSW_LINE_YD[pump]                     # own riser lane off the block, clear of the feed drop (by)
        zg = cp.DSW_Z0[pump] - DSW_GLAND_L          # gland mouths, under the box
        zl, zd = (zg - cp.DSW_RUN_DZ[0 if cp.DSW_UPPER[pump] == c else 1] for c in ("line", "load"))
        ztap, zp = cp.PSTACK[pump] + 90, cp.DSW_PANEL_Z[pump]
        gl, gd = cp.dsw_gland_x(pump, "line"), cp.dsw_gland_x(pump, "load")
        out[f"line {pump}"] = [(PUMP_BUS_X, ly, zc - 45), (PUMP_BUS_X, ly, zp), (X, ly, zp), (X, YC, zp), *([(X, YC, zl)] if zl != zp else []), (gl, YC, zl), (gl, YC, zg)]
        out[f"load {pump}"] = [(gd, YC, zg), (gd, YC, zd), (X, YC, zd), (X, YL, zd), *([(X, YL, ztap)] if ztap != zd else []), (PUMP_TAP_X, YL, ztap)]
    z = z_p02
    out["branch P-02"] = [(PUMP_BUS_X, by, zc - 45), (PUMP_BUS_X, by, z), (PUMP_TAP_X, by, z)]
    return out


def pump_clips():
    """{run: (the stretch of it that is clipped, what its clips stay clear of)}; the rest lies in the trunk, the riser or the panel's own box."""
    R, r = pump_routes(), cp.PVB_R
    bodies = [((cp.PXC - r, cp.CTR_Y - r, z0), (cp.PXC + r, cp.CTR_Y + r, z0 + cp.PVB_H + cp.PCAP_H)) for z0 in cp.PSTACK.values()]          # the pump bodies the switch cables run beside
    band, ly = PUMP_WIRE_R + CABLE_CLIP_STRAP, cp.DSW_LINE_YD["P-05"]
    beside = ((PUMP_BUS_X - band, ly - band, SW_CLIP_Z - 4 * band), (PUMP_BUS_X + band, ly + band, SW_CLIP_Z + 6))   # P-03's line runs 12mm beside P-05's: its clip steps up past that one
    return {"feed": (R["feed"][-4:], ()), "branch P-04": (R["branch P-04"][2:], draw.run_boxes(p04_suction_pts(), cp.RP)), "branch P-01": (R["branch P-01"], ()),
            "line P-05": (R["line P-05"], bodies), "load P-05": (R["load P-05"], bodies), "line P-03": (R["line P-03"], bodies + [beside]), "load P-03": (R["load P-03"], bodies),
            "branch P-02": (R["branch P-02"], [(c, tuple(q + w for q, w in zip(c, size))) for (c, size), _ in draw.clip_spots(R["branch P-01"], r=PUMP_WIRE_R)])}


PUMP_RUN_NAMES = {"feed": ("Cct C feed (EP master sw -> corridor dist block)", "Cct C feed"), "branch P-04": ("Cct C branch P-04 (filter skid)", "Cct C branch P-04"),
                  "branch P-01": ("Cct C branch P-01",) * 2, "branch P-02": ("Cct C branch P-02",) * 2,
                  **{f"line {p}": (f"Cct C {p} switch line (bus -> {p.replace('P', 'S')})", f"Cct C {p} switch line") for p in ("P-05", "P-03")},
                  **{f"load {p}": (f"Cct C {p} switch load ({p.replace('P', 'S')} -> {p})", f"Cct C {p} switch load") for p in ("P-05", "P-03")}}      # run, its clips
FEED_PART_NAMES = {"ep_link": "Cct C feed (EP master sw -> pinhole-wall ceiling)", "corridor": "Cct C feed (pinhole-wall ceiling -> corridor dist block)"}


def feed_parts():
    """The feed in its two building phases: up the panel to the ceiling trunk (phase 4), and from there to the corridor (phase 1). They meet
    mid-span on the ceiling, not at a corner."""
    feed, n = pump_routes()["feed"], len(em.pump_feed_head())
    mid = ((feed[n - 1][0] + feed[n][0]) / 2, *feed[n][1:])
    return {"ep_link": feed[:n] + [mid], "corridor": [mid] + feed[n:]}


# ── Phase 2: relocated tray-sump processing ROW, mounted on the FILTER SKID under the filters ──
# P-04 (sump pump) · SV-02 (sample tap) · 3W-DV-02 diverter, in a row under F1 / F2 / F3.
# Facing the pinhole wall, right→left = P-04 (low X, beside F1) → SV-02 → DV-02 (high X).
# The sump pickup feeds P-04 directly here.  SROW_YD/SROW_Z0 single-sourced above (near LABEL_POINTS).
def p04_suction_pts():
    """Tray sump → the hose under P-04 (1/2in Sch40) — the run and the clip keep-outs both use THIS."""
    fv_top = cp.sump_pipe_end()
    p04_in = cp.pump_in(PWP_FILTER_X1, SROW_YD, SROW_Z0, "x", face=+1)
    wall_run_z = SUMP_SUCTION_WALL_RUN_Z              # along-wall run ABOVE the near-walkway cantilever wall-plates
    return [fv_top,                                      # out of the strainer coupling in the sump
            (PROC_TRAY_DRAIN_X, SROW_YD, wall_run_z),  # straight up out of the sump to the wall-run height
            (PROC_TRAY_DRAIN_X, SKID_CLIP_YD, wall_run_z),  # −Yd onto the wall lane
            (p04_in[0] - 40, SKID_CLIP_YD, wall_run_z),
            (p04_in[0] - 40, SKID_CLIP_YD, P04_HOSE_Z)]


def skid_blocks():
    """(name, x0, z0, width X, depth Yd off the skid face, height Z) of every block glued + screwed to the skid ply
    from its back: the SV-02 and 3W-DV-02 mounting blocks (face = the valve body's back) and the ACC-02 cradle
    (face = the accumulator body's back, its band clamp threaded through a slot behind the body)."""
    sv, dvb, dvd = SV_3525N13, cp.DVB, DV_SMC639["HUB_D"]
    acc_back = PWP_FILTER_YD - cp.ACC_R
    return [("SV-02 mounting block (ply offcut)", PWP_FILTER_X2 - sv["BODY_W"] / 2, PWP_SV02_Z - sv["BACK"] - sv["BODY_H"] / 2,
             sv["BODY_W"], (SROW_YD - sv["BODY_H"] / 2) - SKID_FACE_YD, 2 * sv["BACK"] + sv["BODY_H"] / 2),
            ("3W-DV-02 mounting block (ply offcut)", PWP_FILTER_X3 - dvb / 2, SROW_Z0 + 162 - dvb / 2,
             dvb, (SROW_YD - dvd / 2) - SKID_FACE_YD, dvb),
            ("ACC-02 cradle block (ply offcut)", ACC2_X - ACC_CRADLE_W / 2, ACC2_Z0 + ACC_BODY_H / 2 - ACC_CRADLE_H / 2,
             ACC_CRADLE_W, acc_back - SKID_FACE_YD, ACC_CRADLE_H)]


ACC_CRADLE_SLOT = (PWP_FILTER_YD - cp.ACC_R - ACC_CRADLE_SLOT_IN - ACC_CRADLE_SLOT_D, PWP_FILTER_YD - cp.ACC_R - ACC_CRADLE_SLOT_IN,
                   ACC2_Z0 + ACC_BODY_H / 2 - ACC_SLOT_H / 2, ACC2_Z0 + ACC_BODY_H / 2 + ACC_SLOT_H / 2)   # (Yd0, Yd1, Z0, Z1), through the block along X
assert ACC_CRADLE_SLOT[0] - SKID_FACE_YD > SKID_BLOCK_SCREW_BITE, "cradle slot clear of the block's back screws"

assert all(SKID_BLOCK_SCREW_BITE < d for *_, d, _h in skid_blocks()), "a skid block screw would run out of its block's face"


def skid_block_clips():
    """DV-02's own pipes clipped beside it (the vertical waste run below, the feed riser above): (cz) stations."""
    dvz = SROW_Z0 + 162
    off = DV_SMC639["RUN_L"] / 2 + 36                      # past the adapter in the port
    return dvz - off, dvz + off
