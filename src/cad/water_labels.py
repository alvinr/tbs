# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_labels.py — the water model's labels: (x, y, z, text, leader)."""
import corridor_at as cp
from skid_at import (ACC2_X, ACC2_Z0, BV04_Z, DIST_BLOCK_X, DIST_BLOCK_Z, DV01_CX, DV01_CY, DV01_CZ, SKID_FACE_YD, SROW_YD, SROW_Z0, SV01_CZ, SV01_X, TAP_YD, _FILT_CZ, _FILT_FCY)
from tbs_constants import (ACC_BODY_H, BV05_X, BV05_Z, BV06_Z, C_LEN, DSW_BOX_D as DSW_D, DSW_BOX_H as DSW_H, DSW_BOX_W as DSW_W, EXT_DRAIN_3_H, EXT_DRAIN_4_H, PROC_TRAY_YD_NEAR,
                           PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_YD, PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_Z0, SIDE_ANGLE_LEG, STEEL_ANGLE_LEG, STEEL_ANGLE_T,
                           TAP_X, TAP_Z)

LABEL_POINTS = [  # (x, y, z, text, leader dx,dy,dz) — (x,y,z) is the arrow TIP = component CENTER
    # ── pinhole-wall FILTER sub-loop (leaders point +Yd, out toward the operator) ──
    (ACC2_X, PWP_FILTER_YD, ACC2_Z0 + 87, "ACC-02\n(recycle spray)", 0, 470, 330),   # relocated to panel center-bottom
    (3300, _FILT_FCY, _FILT_CZ, "F1 (5um)",   0, 560, 215),
    (3638, _FILT_FCY, _FILT_CZ, "F2 (KDF-55)", 0, 560, 215),
    (3976, _FILT_FCY, _FILT_CZ, "F3 (GAC)",    0, 560, 215),
    (SV01_X, 110, SV01_CZ, "SV-01\n(sample)", -430, 430, 250),   # relocated under DV-02, raised
    (DV01_CX, DV01_CY, DV01_CZ, "DV-01\n(3-way)",  -700, 0, 650),   # relocated to the corridor mouth (see kit())
    ((cp.MOUTH_SPINE_X[0] + cp.MOUTH_SPINE_X[1]) / 2, cp.MOUTH_SPINE_YD0 + cp.EQT / 2, 60, "Mouth spine", -900, 0, -40),   # low on the board, under the two mouth crossings
    # ── plywood boards (tip on the board's open face) ──
    ((PWP_PANEL_X0 + PWP_PANEL_X1) / 2, SKID_FACE_YD, PWP_PANEL_Z0 + 120, "Wall backing\n(filter skid)", 0, 500, -150),   # low strip, under the skid row
    (cp.BACK_X, cp.YD_NEAR + cp.S + cp.YW_CUT / 2, cp.PANEL_TOP_Z + 150, "Rear panel", -700, 0, 350),   # above the pump shirt, the panel's only open face
    (cp.SHIRT_X, cp.YD_NEAR + cp.S + 20, (cp.SHIRT_Z0 + cp.PANEL_TOP_Z) / 2, "Pump-mount shirt", -900, 0, 0),   # near edge, beside the pump column
    ((cp.BACK_X + cp.SPINE_X_END) / 2, cp.SPINE_FACE_NEAR, (cp.SPINE_Z0 + cp.SPINE_Z1) / 2, "Drain-riser\nupper spine", 300, 0, 450),
    ((cp.LOW_SPINE_X[0] + cp.LOW_SPINE_X[1]) / 2, cp.LOW_SPINE_YD0, sum(cp.LOW_SPINE_Z) / 2, "Drain-riser\nlower spine", 300, 0, 400),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_NEAR + cp.EQT, sum(cp.SB_NEAR_Z) / 2, "Pump-run board\n(near)", -700, 0, -250),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_NEAR + cp.EQT, sum(cp.SB_NEAR_UP_Z) / 2, "Pump-run board\n(near-upper)", -700, 0, 250),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_FAR - cp.EQT, sum(cp.SB_FAR_Z) / 2, "Pump-run board\n(far)", -800, 0, -200),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_FAR - cp.EQT, sum(cp.SB_FAR_UP_Z) / 2, "Pump-run board\n(far-upper)", -800, 0, 300),
    # ── steel L-brackets (tip on the bracket) ──
    (cp.BACK_X + cp.EQT + STEEL_ANGLE_LEG / 2, cp.YD_NEAR + cp.S + STEEL_ANGLE_T / 2, cp.SHIRT_CLEAT_Z[0] + cp.SHIRT_CLEAT_H / 2, "Rear-panel L-bracket\n(RP1-3, x6)", 300, 0, -400),
    (cp.SB_X0 + SIDE_ANGLE_LEG / 2, cp.YD_NEAR - STEEL_ANGLE_T / 2, cp.SB_NEAR_Z[0] + 35, "Support L-bracket\n(SP1/SP2, x16)", -600, 0, -300),
    # ── Phase-2 skid row under the filters (P-04 · SV-02 · DV-02, relocated from the corridor) — leaders +Yd ──
    (PWP_FILTER_X1, SROW_YD, SROW_Z0 + cp.PVB_H / 2, "P-04\n(tray drain)", 0, 470, -180),
    (PWP_FILTER_X2, SROW_YD, SROW_Z0 + 162, "SV-02\n(sample)", 0, 470, -120),
    (PWP_FILTER_X3, SROW_YD, SROW_Z0 + 162, "DV-02 (3-way)", 0, 470, -180),
    # ── corridor plumbing panel: single-column pumps + ACCs (leaders point −X, out the mouth) ──
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-01"] + cp.PVB_H / 2, "P-01 (Blue supply)", -700, 0, -150),
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-04"] + cp.PVB_H / 2, "P-02 (recycle pump)", -800, 0, -150),   # relocated into P-04's vacated slot
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-05"] + cp.PVB_H / 2, "P-05 (Brown drain)", -900, 0,  150),
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-03"] + cp.PVB_H / 2, "P-03 (Waste drain)", -1000, 0, 150),
    (cp.PXC, cp.CTR_Y, cp.ACC_Z0 + ACC_BODY_H / 2, "ACC-01\n(accumulator)", -700, 0, 250),   # + acc_h/2 (body 174)
    (DIST_BLOCK_X, cp.CTR_Y, DIST_BLOCK_Z, "12V DIST BLOCK\n(Cct C)", 300, 0, 400),   # rear-of-panel Circuit-C distribution block (behind the pump column; feed lands here, bus fans out to the pumps)
    # ── ball valves (in-panel pump-suction isolation; BV-01/02 on the BACK-of-panel risers) ──
    (cp.FRONT_X + 221, cp.VALVE_STANDOFF_YD, cp.BV01_Z, "BV-01", -600, 0, 250),   # tip = BV-01 valve center, on its stand-off lane
    (cp.BV_FWD_X, cp.BV02_YD, cp.BV02_Z, "BV-02", -350, 0, 200),   # tip = BV-02 valve center (walkway-edge loop); text on the −X operator side
    (cp.IBC3_TEE[0], cp.VALVE_STANDOFF_YD, cp.BV03_Z, "BV-03", -600, 0, 250),   # tip = BV-03 valve center, on its stand-off jog
    (cp.BV_FWD_X, cp.BV02_YD, cp.BV07_Z, "BV-07", -350, 0, 150),    # tip = BV-07 valve center (walkway-edge loop); text on the −X operator side
    (cp.IBC3_DRAW_X, cp.IBC3_TEE[1], cp.BV14_Z, "BV-14\n(IBC-3 draw)", -450, 0, -350),
    (cp.BV15_X, cp.BV02_YD, cp.X4_WRAP_Z, "BV-15\n(IBC-4 draw)", -500, 0, 250),
    # ── Blue valve station (one plane, far-upper board) — leaders −X out the mouth, staggered in Z ──
    (cp.STN_X["fill IBC-1"], cp.STN_FILL_YD, cp.STN_VALVE_ZS["fill IBC-1"], "BV-16\n(IBC-1 fill)", -600, 0, -250),
    (cp.STN_X["fill IBC-2"], cp.STN_FILL_YD, cp.STN_VALVE_ZS["fill IBC-2"], "BV-17\n(IBC-2 fill)", -750, 0, -80),
    (cp.STN_X["draw IBC-1"], cp.STN_DRAW_YD, cp.STN_VALVE_ZS["draw IBC-1"], "BV-12\n(IBC-1 draw)", -500, 0, 120),
    (cp.STN_X["draw IBC-2"], cp.STN_DRAW_YD, cp.STN_VALVE_ZS["draw IBC-2"], "BV-13\n(IBC-2 draw)", -850, 0, 300),
    (cp.DSW_X + DSW_W / 2, cp.YD_NEAR + cp.EQT + DSW_D, cp.DSW_Z0["P-05"] + DSW_H / 2, "S-05\n(P-05 drain sw)", -450, 0, -150),
    (cp.DSW_X + DSW_W / 2, cp.YD_NEAR + cp.EQT + DSW_D, cp.DSW_Z0["P-03"] + DSW_H / 2, "S-03\n(P-03 drain sw)", -450, 0, 150),
    # ── per-tank anti-siphon check valves ──
    (C_LEN - 200, cp.X1_TEE_Y, cp.X1_TEE_Z, "CV-1\n(X1 fill)", -600, 300, 0),   # only CV-1 — pumps' integral checks cover the returns
    # ── end-wall bulkhead ports (tip at the port-body center, 30mm in from the wall) ──
    (cp.XPORT_CAP_X, cp.X1_TEE_Y, cp.X1_TEE_Z, "X1\n(fresh fill)", -550, 250, 0),
    (cp.XPORT_CAP_X, cp.COL_R, EXT_DRAIN_3_H, "X3\n(brown drain out)", -550, 0, -250),   # tip = the X3 end-wall port, stacked under X4
    (cp.XPORT_CAP_X, cp.COL_R, EXT_DRAIN_4_H, "X4\n(waste drain out)", -550, 0, 250),
    (BV05_X, PROC_TRAY_YD_NEAR - 11, BV05_Z, "3W-BV-05\n(Blue/Brown selector)", 0, 380, 250),   # the wall-mounted spray-bar source selector
    (BV05_X, PROC_TRAY_YD_NEAR - 11, BV06_Z, "BV-06\n(spray on/off)", 0, 300, 200),   # the 2-way on/off, WALL-mounted above the selector
]

# Off-panel / context labels — shown ONLY in the full "Labeled" scene (Labels Context tag), kept
# OUT of the "Plumbing (labeled)" scene so their leaders don't clutter the plumbing view.
LABEL_CONTEXT_POINTS = [
    (TAP_X, TAP_YD + 100, TAP_Z, "TAP-01\n(chem tap)", 0, 450, 300),   # tip = the tap outlet
    (TAP_X, TAP_YD, BV04_Z, "BV-04", -450, 0, 250),   # tip = BV-04 valve center
    (cp.IBC3_DOSE_HOLE[0], cp.IBC3_DOSE_HOLE[1], cp.IBC3_DOSE_HOLE[2] + 13, "IBC-3 citric-acid\ndosing plug", -450, -300, 250),
]
LABEL_INSTANCES = [
    ("Pinhole Assembly", "PINHOLE\n(optical ref)", 0, 700, 350),
    ("Other pinhole-wall equipment", "ELECTRICAL\n(panel/inverter/batteries)", 0, 850, 500),
    ("IBC Tanks (full)", "IBCs\n(space NOT available)", -300, 900, 300),
]
