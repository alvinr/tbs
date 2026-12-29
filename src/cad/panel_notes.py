# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_notes.py — the long notes of the hinged panel's Sheets 16 to 20; every number comes from the constants or the definition."""
import math

import panel_def as D
import tbs_constants as t
from door_end_load import frame_check, stay_check
from panel_draw import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock, fmt_tube, r1


def sheet16():
    (y0, YJ), (YR, STUB) = D.STRIPS.values()
    return [
        "PULL-OUT CORNER APRON — operation",
        f"• FIXED full-width base (Z0–{int(t.APRON_BASE_TOP)}, floor→cage), continuous across the door bottom, never moves. 18mm exterior SYP ply, flat-black interior. Top is a 45° chamfer, exterior-LOW → interior-HIGH — the interior shoulder backs the strip bottom.",
        f"• Two REMOVABLE PULL-OUT STRIPS at the corner zones (near Yd 0–{fmt_num(YJ)}, far Yd {fmt_num(YR)}–{int(STUB)}), Z{fmt_num(t.APRON_BASE_TOP)}–{int(t.PANEL_FLOOR_GAP_SIDE)}, 18mm ply. Each locates in the base chamfer at the bottom (EPDM — Detail D) and BUTTS the exterior LIP at the top (Detail E).",
        f"• LIP cleat B1 (Detail E): an 18mm ply downstand UNDER the leaf's bottom beam (X4–22, Z{fmt_num(D.LIP0)}–{int(t.PANEL_FLOOR_GAP_SIDE)}) — no lap on the leaf face; M6 × 45mm flat-head screws (90° csk in the B1 underside) go UP through it into M6 rivnuts in the leaf's 2×2 bottom beam (tapped M6 in the fixed box's 4mm bottom plate). The near leaf cleat starts at the free-edge stile; under the fixed left box (Yd0–{fmt_num(t.HP_FIXED_BOX_YD1)}) a FIXED cleat of the same section screws up into the box bottom, so the leaf cleat never runs under the fixed box. The strip's exterior top butts the downstand (EPDM); the register sits on the exterior (door) side.",
        "• STRIP batten B2: a SECOND ply cleat on the pull-out strip's EXTERIOR face, COPLANAR with the lip batten B1 and just below it. The coplanar B1/B2 pair gives the exterior span latches a flat common plane (no shim), and sits entirely on the door side — clear of the darkroom.",
        "• DRAW LATCHES (Detail F): McMaster 1590A13 toggle draw latches, 4 per strip. TWO BOTTOM latches on the INTERIOR (darkroom) face (one at each strip END) span the strip↔base joint (keeper on the fixed base) and draw the strip DOWN onto its 45° chamfer seat. TWO EXTERIOR SPAN latches (one at each strip END) bridge B1↔B2 on the DOOR side (keeper on B1/leaf, body on B2/strip) and draw the strip UP against the leaf/lip. Keeping the top-joint clamp on the coplanar exterior battens keeps it OFF the darkroom face — clear of the film-plane beam that an interior top latch fouled (no shim, no darkroom reach). Nothing passes through the strip or the lip. Light-duty + cheap (1× 10-pack, $9.85, covers all 8 + 2 spare).",
        "• DATUM: the leaf's repeatable hard close-stop sets the strip's top datum (lip on the leaf exterior); the bottom locates in the fixed chamfer. The lip + chamfer LOCATE the strip; the draw latches CLAMP it (2 bottom inside + 2 exterior span). Released, nothing captures the strip — it simply slips up out of the chamfer.",
        "• TRANSPORT: release all four latches (2 bottom from inside + 2 span from the door side), lift each strip up off its chamfer seat and strap it inside; the empty corner lets the leaf sweep through. No floor hinge — nothing folds onto the tray.",
        f"• PIVOT CORNER (Detail H, Yd {fmt_num(D.PIVOT_LEAF[0])}–{fmt_num(t.C_WID)}): no strip fits beside the pivot post. A {fmt_num(D.PIVOT_LEAF[1] - D.PIVOT_LEAF[0])} × {fmt_mm(t.PANEL_FLOOR_GAP_SIDE - t.APRON_BASE_TOP - t.APRON_PIVOT_SEAL_T)} ply plate, Z{fmt_num(t.APRON_BASE_TOP + t.APRON_PIVOT_SEAL_T)}–{fmt_num(t.PANEL_FLOOR_GAP_SIDE)}, swings with the leaf: 2× #8 screws into the far B1, which runs on to the pivot line, over an EPDM strip that wipes the base top. A black HDPE backing on its door side laps the end of the pull-out strip. Past the pivot line a FIXED {fmt_num(t.APRON_PIVOT_FIXED[1] - t.APRON_PIVOT_FIXED[0])} × {fmt_mm(t.PANEL_FLOOR_GAP_SIDE - t.APRON_BASE_TOP)} plate stands on the base under the far box, on a cleat screwed to both, black sealant along its top. EPDM closes the joint between the two plates.",
        f"• CENTER (drum bay, Yd {fmt_num(YJ)}–{fmt_num(YR)}, jamb to jamb): NO pull-out — the fixed base closes Z0–{int(t.APRON_BASE_TOP)} and the drum's own cage seals Z{fmt_num(t.APRON_BASE_TOP)}→{int(t.PANEL_FLOOR_GAP)} (bay cap) as it sweeps. Base continuous under the bay. The {fmt_mm(t.LT_CAGE_BOT - t.APRON_BASE_TOP)} base↔cage gap is closed by a 1in strip brush (74715T207) in an 8813T54 side-flange holder screwed to the base's interior face (Yd {fmt_num(t.APRON_BRUSH_YD[0])}–{fmt_num(t.APRON_BRUSH_YD[1])}, on to the jambs' foot caps), bristles sweeping the cage's back bottom rail (Detail G).",
        "• LIGHT SEAL: light-tight joints with EPDM at every seam — the 45° base↔strip chamfer, the strip↔lip butt, and the strip ends↔jambs. The strip lifts straight off its chamfer seat — no binding.",
    ]


def sheet17():
    return [
        "TRANSPORT LOCK — SPEC",
        f"1. Two stays (panel eyes centered on the near bay top / bottom beam face, ≈Z{round(t.LT_STAY_Z[1])} / Z{round(t.LT_STAY_Z[0])}; wall anchors Z{t.LT_STAY_ANCHOR_Z[1]} / Z{t.LT_STAY_ANCHOR_Z[0]}), each: panel eye ↔ 3/4in jaw-jaw turnbuckle ↔ near-wall anchor eye. Pinned at both ends, so each stay pushes as well as pulls: one alone holds the panel both ways.",
        f"2. Turnbuckle: McMaster 2996T533 body (3/4in-10, 12in take-up) with a 3001T514 RH jaw at the panel and a 3001T714 LH jaw at the wall (5/8in pins, a 1/4in spacer washer each side of each eye), one 3000T757 jam-nut pair (RH + LH) per stay. {fmt_mm(round(D.STAY_L[1]))} pin to pin.",
        "3. Eyes, near-wall anchor plates, through-bolts + crush sleeves: SHEET 18.",
        "4. PIN the stays only after the panel is swung to the transport angle; take the slack out, then LOCK BOTH JAM NUTS (the load reverses on the road). RELEASE both before swinging back.",
        "5. The revolving drum is locked separately BEFORE the swing (opening facing the walkway): lock-out plunger in its bottom cap → receiver block on the bottom axle beam — Light-Trap Sheet 8 DETAIL L.",
    ]


def sheet18():
    sc = stay_check()
    return [
        "PLATE NOTES",
        "1. Material A36 mild steel throughout; break all edges; prime + matte-black paint after welding.",
        f"2. Detail A: post fillet-welded all round, centered on the plate; 4× M12×{t.PIVOT_FLOOR_BOLT_L} Gr.8.8 down through the left floor-anchor sub-plate into M12 hex weld nuts welded under it, each in a {fmt_dia(t.PIVOT_CBORE_D)} × {fmt_mm(t.PIVOT_CBORE_DEPTH)} counterbore in the floor ply (Detail E): the full {fmt_mm(t.PIVOT_WELD_NUT_H)} nut is engaged and the tip runs {t.PIVOT_FLOOR_BOLT_PAST:.1f}mm past it, clear of the cross-member under the ply (Walkway Report §5.2). The post axis is {fmt_mm(t.C_WID - t.PIVOT_YD)} off the far wall, so the plate is rectangular.",
        f"3. Detail B: a Detail D eye welded edge-on, horizontal, on the exterior face of the near bay top and bottom beams at Yd{fmt_num(t.LT_STAY_PANEL_YD)}, centered on the beam: clear of the corner skins' bonded edge channels, so no skin is cut. It is fixed and the jaw pins to it, so the stay pushes as well as pulls. Checked for one stay alone at 0.8 g, {sc['P'] / 1e3:.1f} kN either way: weld SF {sc['sf_weld']:.0f}, beam wall SF {sc['sf_wall']:.0f}, stay buckling SF {sc['sf_buckle']:.1f} (hingepanel report §5.2).",
        f"4. Detail C: plate pair clamps the near wall with 4× M16×{t.LT_STAY_BOLT_L} Gr.8.8, 225 N·m. Each bolt carries a CRUSH SLEEVE ({fmt_stock(t.LT_STAY_SLEEVE_OD)} OD × {fmt_stock((t.LT_STAY_SLEEVE_OD - t.LT_STAY_SLEEVE_ID) / 2)} wall DOM, L≈{fmt_mm(round(t.WALL_SLEEVE_L))}, cut to the measured corrugation hollow) so the preload cannot fold the single wall sheet. The stay eye (Detail D) welds to the inside plate at its center.",
        f"5. Detail D: {fmt_stock(t.LT_STAY_EYE_T)} A36 eye, 4 off from one 2½ × 12in bar: {4 * t.LT_STAY_EYE_L}mm + 3 kerfs. On the wall anchors: {fmt_mm(t.LT_STAY_EYE_WELD)} fillet all round its root onto the inside plate center (E70), standing HORIZONTAL so the 5/8in jaw pin is vertical and the stay's plan angle swings free. Two 1/4in spacer washers fill each 0.938in jaw. "
        f"Checked to AISC 360-16 §D5/§J7 (A36, Fy 250 / Fu 400 MPa): pin bearing {sc['eye_rb'] / 1e3:.0f} kN governs (tension rupture {sc['eye_rt'] / 1e3:.0f} kN, shear rupture {sc['eye_rs'] / 1e3:.0f} kN, root weld 163 kN) against {sc['P'] / 1e3:.1f} kN, and its ASD allowable ({sc['eye_rb'] / 2e3:.0f} kN) exceeds the 23 kN turnbuckle rating.",
        f"6. Detail F: the container's top side rail is ASSUMED ({t.CONTAINER_TOP_RAIL} × {t.CONTAINER_TOP_RAIL} × {fmt_mm(t.CONTAINER_TOP_RAIL_T)} RHS, outer face flush with the wall crests, top at the ceiling): MEASURE its section, inner face and underside before the ear is welded to the cap, and set the ear to suit. Plug the post end first: plug welded all round, ground flush with the post end and the post OD so the hub passes over it. The hub goes on before the bracket. At install: bolt the bracket to the post, mark the 3 rail holes through the ear, take the bracket off, drill and set the rivet nuts (drill size from the nut's drawing), then refit with M10 flat washers over each nut flange to fill the gap. The bracket holds the post top in plan only; it stays clear of the roof sheet.",
    ]


def sheet19():
    fc = frame_check()
    return [
        "FIXED DOOR FRAME — CUT LIST + DRILLING",
        f"1. {fmt_tube(t.DOOR_FRAME_FACE, t.DOOR_FRAME_DEPTH, t.DOOR_FRAME_T)} steel RHS (the same tube as the leaf top rail): threshold 1× {round(t.DOOR_FRAME_W)}mm, stiles 2× {round(t.DOOR_FRAME_STILE_L)}mm "
        f"standing on it. Header plate: {fmt_in(t.HEADER_PLATE_T)[:-2]} × {fmt_in(t.HEADER_PLATE_H)} A36 flat bar 1× {round(t.DOOR_FRAME_W)}mm, and from the same bar 2 wall tabs {fmt_mm(t.DOOR_TAB_L)} long. Square cuts ±0.5mm.",
        f"2. One weldment, {fmt_mm(t.HP_FRAME_WELD)} fillets all round. The plate stands on the stile tops with its room face flush with theirs (the seal plane). Cap the rest of "
        "each open stile end with box-plate offcut; every weld CONTINUOUS (light-tight). Diagonals equal within 2mm. Matte black finish.",
        f"3. Plate: {t.HEADER_PLATE_BOLT_N}× {fmt_dia(t.LT_FRAME_ANCHOR_D + 1)} at Z{t.HEADER_PLATE_BOLT_Z}, M10×{t.LT_FRAME_ANCHOR_L} (91280A642) + washer, heads in the room, into M10 rivet nuts in the header's "
        f"inside face. The header must stop at least {math.ceil(-t.DOOR_HEADER_X_MAX)}mm outboard of the panel plane (X0). Bed the plate and its ends in Sikaflex-1a (black polyurethane; paints over). Notch both top corners {fmt_mm(t.HEADER_PLATE_NOTCH)} long from Z{fmt_num(t.HP_CORNER_Z_TOP)} up.",
        f"4. Threshold: {len(t.DOOR_SILL_SCREW_YDS)}× Ø7 through both walls on the 1in side's centerline, #14 × 3½in self-drilling screws (90822A536) down into the door sill. They hold the foot of both stiles.",
        f"5. Box bolts, both stiles: {len(t.HP_BOX_BOLT_ZS)}× {fmt_dia(t.HP_BOX_BOLT_D + 1)} through both walls on the face centerline at Z{', '.join(str(z) for z in t.HP_BOX_BOLT_ZS)}: "
        f"M{t.HP_BOX_BOLT_D}×{t.HP_BOX_BOLT_L} (91280A550) + zinc washer (91166A270), {fmt_stock(t.HP_BOX_SLEEVE_OD)} OD × {fmt_mm(t.HP_BOX_SLEEVE_L)} DOM sleeve (cut from 7767T236), weld nut (93975A740) in the box.",
        f"6. Wall tabs, welded to the box before it goes in: 2 × Ø13.5 match-drilled at install on a corrugation flat, inner or outer, X{t.DOOR_TAB_BOLT_X_RANGE[0]}–{t.DOOR_TAB_BOLT_X_RANGE[1]}. M12 as every near-wall joint: 90 N·m, a crush sleeve per bolt, outside plate and heads bedded in sealant, heads flush so the cargo door folds back over them. "
        f"Tie bolt: M10×{t.LT_FRAME_ANCHOR_L} through the header plate into a rivet nut in the box; it stops the latch pull twisting the box. At {t.LATCH_PULL_N / 1000:g} kN per latch the box moves about {math.ceil(fc['move'] + fc['twist_mm'])}mm.",
        f"7. MEASURE BEFORE CUTTING: doorway width and height, header depth, sill thickness, that the corner posts stop by the panel plane (X{t.DOOR_POST_X_MAX}), and where the corner castings and the wall folds fall. The cargo doors' inner face is not flat "
        "(lock rods, cam keepers, hinges, seals): keep the seal face flat and plumb, 10mm clear of the closed leaves.",
        "8. Hole positions ±0.5mm · holes +0.2/0 · deburr.",
    ]


def sheet20():
    zr = lambda bay: ", Z".join(f"{fmt_num(a - t.HP_NOTCH_CLR_Z[bay])}–{fmt_num(b + t.HP_NOTCH_CLR_Z[bay])}" for a, b in t.HP_SKIN_NOTCHES[bay])
    rows = []
    for name, y0, y1, z0, z1 in t.HP_CORNER_BAYS:
        w, h = y1 - y0, z1 - z0
        gy, gz = t.hp_skin_gap(w + 2 * t.HP_UCH_LEG), t.hp_skin_gap(h + 2 * t.HP_UCH_LEG)
        rows.append(f"{name}: skin {r1(w + 2 * (t.HP_UCH_LEG - gy))} × {r1(h + 2 * (t.HP_UCH_LEG - gz))} (the {r1(w)} × {r1(h)} bay, edges {gy}mm off the channel web "
                    f"each side and {gz}mm each end); 2 ribs × {round(h - t.HP_RIB_TOP_GAP)}mm; {2 * len(D.rib_zs(z0, z1))} rib rivets")
    return [
        "CORNER-ZONE SKINS — FABRICATION",
        f"1. Skins: 1/8in black HDPE (panel-pp-skins), both faces of each corner — 4 pieces. {rows[0]}. {rows[1]}.",
        f"2. HOW THE SKIN IS HELD: by the channels round its four edges, not by rivets into the frame. An Al U-channel (McMaster 9001K936, panel-u-channel; {fmt_in(t.HP_UCH_SLOT)} slot) runs round every skin "
        "edge, its inner leg BONDED flat on the frame face with DP8010 along its full length, open end flush with the "
        "frame's bay edge — no rivets (a rivet head would sit in the slot the skin slides in). Bond to clean, primed "
        f"steel. Black felt tape ({r1(t.HP_FELT_W)} × {fmt_mm(t.HP_FELT_T)}, panel-skin-felt) on the outer leg takes up the play, so the skin lies {r1(t.HP_SKIN_STANDOFF)} off the frame face and can't rattle. It is cut short "
        f"(note 1) so it floats — it moves ~10× steel ({t.HP_SKIN_CTE * 1e6:.0f}e-6/K over a {t.HP_SKIN_DT}K swing).",
        f"3. Ribs: one 1×1×1/8in Al angle per skin on the corner CL, no end fixing. The rib STANDS on the "
        "bottom beam (NEAR: on the band's ply and cleat) and carries the skin's weight by the round-hole rivet; it stops " + f"{fmt_mm(t.HP_RIB_TOP_GAP)} short of the beam above, so it can grow. Rivet the skin "
        f"to it at {t.HP_SKIN_RIVET_P}mm: ROUND Ø3.3 hole at the middle rivet (the datum), Ø3.3 × {t.HP_SKIN_SLOT_L}mm VERTICAL "
        "slots at the rest, so the skin grows both ways from mid-height.",
        "4. No horizontal ribs: the bays are more than 3:1 tall, so a horizontal rib would cut the mid-bay deflection by "
        "under 15%.",
        "5. Rivets (skin → rib only): 1/8in 18-8 SS blind, grip 0.188–0.250in (97525A425, panel-surround-rivets), "
        "drill #30 (Ø3.3); interior faces matte black.",
        f"6. Interior skins only: the stile-side channel stops short of each fitting welded to the stile, {t.HP_NOTCH_CLR_Z['NEAR']}mm at the latch bar and {t.HP_NOTCH_CLR_Z['FAR']}mm at the hinge brackets (clear of their 6mm welds), "
        f"and the skin edge is notched round it to {t.HP_NOTCH_CLR}mm inside the bay edge — NEAR: the cam-latch stand-off bar "
        f"(Z{zr('NEAR')}); FAR: the 3 hub hinge brackets (Z{zr('FAR')}). "
        "The exterior skin is unbroken.",
        "7. NEAR bottom edge (Z" + fmt_num(t.PANEL_FAN_BAND_Z) + ", the Fan-B band top): no steel behind it — the exterior channel "
        "bonds to the ply face and the interior one to the band's top cleat, both with G/flex 650 epoxy (panel-gflex), "
        "not DP8010 (Sheet 13 Detail C).",
    ]


def fitting():
    return [
        "ORDER OF FITTING — on the bench, before the drum bay's skins go on",
        "1. Stick the felt to the outer legs of all four channels. Glue three of them to the frame: top, bottom and, for an INTERIOR skin, the outer edge (the stile); for an EXTERIOR skin, the drum side. Let the adhesive set.",
        "2. Stand the rib in the bay, loose.",
        "3. Slide the skin in sideways from the open side. INTERIOR: from the drum side, so its notches run onto the latch bar or the hinge brackets. EXTERIOR: from the outer edge, because the drum bay stands in the way.",
        "4. Glue the last channel to the frame, its slot over the skin's edge. No adhesive on the skin: it must slide.",
        "5. Rivet the skin to the rib: the round hole first, then the others in the middle of their slots.",
        "Try the felt first on an offcut of skin and channel: the skin must slide by hand.",
    ]
