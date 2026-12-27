# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_labels.py — the electrical model's labels: (part or x, y, z; text; leader)."""
from electrical_at import (CCT_FUSE, LOADS)
from tbs_constants import (FUSEBLK_SLOT)

# ── Labels (project rule: every .skp gets a Labeled scene) ───────────────────
ELEC_POINT_LABELS = [   # (part name, text, leader) — tip at the part's center; or (x, y, z, text, leader) on a computed run end
    ("Solar Panel 2 (200W)", "SOLAR ARRAY\n3x 200W (30deg tilt)", -200, -700, 700),
    ("MPPT Controller (100/50)", "MPPT 100/50", -228, 150, 175),
    ("Fan A converter (Victron Orion-Tr 12/12-9)", "FAN CONVERTERS A / B\n12.8V, each with its own 10A fuse", 330, 150, 130),
    ("Fan B switch toggle", "FAN SWITCHES A / B", -160, 150, -40),
    ("Fuse Block base (Blue Sea 5026)", "FUSE BLOCK (Blue Sea 5026)\n" + " ".join(f"{c} {CCT_FUSE[c]}" for c in sorted(FUSEBLK_SLOT, key=FUSEBLK_SLOT.get)), -230, 150, 80),
    ("Busbar (+)", "+/- BUSBARS", -202, 150, 103),
    ("Main Disconnect (m-Series)", "MAIN DISCONNECT", 157, 150, 83),
    ("Master pump switch (Cct C, on EP)", "MASTER PUMP SWITCH\nBlue Sea 6010 dual circuit, C1 + C2", -155, 150, 50),
    ("Battery Contactor (ML-RBS)", "BATTERY CONTACTOR", 389, 150, -24),
    ("MRBF Main Fuse (200A)", "MAIN FUSE 200A MRBF\n(5191 on the battery + post)", 434, 150, 85),
    ("Shore charger (Victron Blue Smart IP65 12/15)", "SHORE CHARGER\n(Blue Smart IP65 12/15 -> 20A fuse)", -146, 150, 78),
    ("IP65 enclosure (ghosted, fuse block + busbars)", "IP65 ENCLOSURE\n(fuse block, busbars)", -300, 150, 125),
    ("Inverter disconnect (Blue Sea 6006)", "CCT-E DISCONNECT\n(Blue Sea 6006)", -293, 150, 183),
    ("Inverter fuse (Blue Sea 5005, 40A ANL)", "CCT-E 40A FUSE\n(Blue Sea 5005 ANL)", 227, 150, 114),
    ("Cable riser trunking (40x25 PVC, on the wall)", "CABLE RISER\n40x25 PVC -> ceiling", 380, 600, 300),
    ("Battery 1 (12V 100Ah LiFePO4)", "BATTERY 1x 100Ah\n(2nd pack ghosted)", -173, 150, 256),
    ("Cct E Inverter (12->120V AC)", "CCT-E INVERTER\n12->120V AC (cooler)", 213, 150, 108),
    ("EP box front face (flange)", "EXTERNAL PANEL\nMC4 PV / shore / WR cooler / E-STOP", 220, -520, 380),
    ("Evap Cooler (Hessaire MC18M, external)", "EVAP COOLER\n(Hessaire MC18M, Cct E)", -260, -520, 520),
    ("12V distribution block (Cct C, rear)", "CCT-C PUMP DISTRIBUTION\ndist block → pumps (master sw on EP)", -350, -700, 250),
    ("S-05 drain-pump switch box (P-05)", "S-05 DRAIN SWITCH (P-05)", -350, -500, 200),
    ("S-03 drain-pump switch box (P-03)", "S-03 DRAIN SWITCH (P-03)", -350, -500, 450),
    ("PV Array Disconnect (Blue Sea 6006)", "PV DISCONNECT\n(load-break, array->MPPT)", 316, 150, 200),
    ("Charge-line Fuse (60A, MPPT to battery)", "60A CHARGE FUSE\n(MPPT to battery)", 298, 150, 63),
    ("Battery-side fuse block (Blue Sea 5045)", "BATTERY-SIDE FUSES (Blue Sea 5045)\nshore charger 20A, contactor 10A, E-stops 2A", 330, 150, 40),
    ("Interior E-stop button (red, 8382K265)", "INTERIOR E-STOP\n(parallel)", 349, 150, 150),
    ("Relay block (Cct D + F, 2x 9672K112 in 8228K14 sockets)", "RELAYS D / F\n(2x 9672K112, coils on the pull switches)", 128, 150, 109),
    ("Pull Switch (ceiling)", "PULL SWITCHES D / F (6969N11\nin 6515N11 boxes) -> relays", 300, 560, -500),
    ("White LED Strip (Cct F)", "WHITE LED STRIP (Cct F)", 300, 520, -350),
    ("Safelight Strip (Cct D)", "SAFELIGHT STRIP (Cct D)", -300, 520, -350),
    ("Cable Trunking (40x25 PVC)", "CABLE TRUNK\n40x25 PVC, ceiling", 400, 420, -300),
    ("Fan B coiled cord (box -> fan, Cct B)", "FAN B FEED (Cct B)\nwall box -> flex jumper", 320, 650, 760),
    (*LOADS["A"], "FAN A FEED (Cct A)\nlands on the fan, sealed end", 400, -550, -400),   # the run's computed end (the fan itself is a ghost here)
]
