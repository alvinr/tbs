#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_pinhole_disc_holder_model.py — Pinhole Disc Holder 3D model (logical model: pinhole-disc-holder).

The former tilt-swing mechanism was retired (tilting a pinhole board is optically inert; perspective
is the film-plane's job). This is the simple quick-change holder: a Ø7in two-plate front plate (waterjet
aperture plate B + seat plate A) on a full-face neoprene gasket + a neoprene light-seal washer + an
interchangeable disc (pinhole or lens cell) + a circular retaining ring clamped by 4 star knobs.

Geometry is single-sourced from tbs_constants.py (PDH_* — shared with generate_pinhole_disc_holder.py).
Helpers/materials come from generate_sketchup_model (`ov`).

NOTE: --send builds into the ACTIVE SketchUp document (it clears it first). Open a NEW blank
document before sending, then save the result as models/pinhole-disc-holder.skp.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import tbs_draw as draw                          # shared drawing/material primitives

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "generators"))
from tbs_constants import PDH_PLATE_OD, PDH_PLATE_T, PDH_PLATE_A_T, PDH_PLATE_B_T, PDH_APERTURE, PDH_DISC_OD, PDH_DISC_T, PDH_DISC_SEAT_D, PDH_DISC_SEAT_DEP, PDH_WASHER_OD, PDH_WASHER_ID, PDH_WASHER_T, PDH_RING_OD, PDH_RING_ID, PDH_RING_T, PDH_TS_N, PDH_TS_PCD, PDH_TS_D, PDH_TS_KNOB_D, PDH_TS_KNOB_H, PDH_TS_HUB_D, PDH_TS_HUB_H, PDH_TS_B_CLR, PDH_MOUNT_BC, PDH_MOUNT_N, PDH_MOUNT_D, PDH_GASKET_T, PDH_GASKET_ID, PDH_PINHOLE_D

mm = draw.mm
TAGS = ["Plate", "Gasket", "Washer", "Disc", "Ring", "Star knobs", "Labels"]

# ── Convention: the plate lies in the X-Z plane; the optical axis is +Y. Scene (exterior) at Y=0,
#    camera/interior toward +Y. ────────────────────────────────────────────────────────────────
PLATE_Y0 = 0.0                          # scene face (plate B, on the gasket)
PLATE_Y1 = float(PDH_PLATE_T)           # camera face (plate A)
SEAT_Y   = PLATE_Y1 - PDH_DISC_SEAT_DEP  # carrier seat floor = plate B's camera face
DISC_Y0  = SEAT_Y + PDH_WASHER_T + 0.1   # disc underside — 0.1 gap above the washer (no coincident faces)
DISC_T   = float(PDH_DISC_T)             # carrier thickness — fills the seat + PDH_DISC_PROUD (single-sourced)
RING_Y0  = DISC_Y0 + DISC_T + 0.1        # ring sits just above the proud carrier rim it clamps (no z-fight)
RING_Y1  = RING_Y0 + PDH_RING_T
PULL_MM  = 250.0                         # DC pull-out travel (+Y, camera side) to reveal the disc

C_PLATE  = draw.C_ALUM
C_PLATE_A = "#BAC4CE"    # seat plate — a shade off plate B so the two layers read
C_WASHER = "#5A3020"     # neoprene
C_DISC   = "#2A2A2A"     # SS-302 disc
C_PIN    = "#101010"     # pinhole
C_RING   = "#BFC6D0"     # retaining ring (slightly cooler alu)
C_TS     = "#3B3B42"     # M6 star knob (2907T56)
C_STEEL  = draw.C_STEEL


def _mat(name, color, alpha=None):
    r, g, b = draw.hex_to_rgb(color)
    nm = draw.shared_mat_name(name, color, alpha)
    a = alpha if alpha is not None else 1.0
    return [f'  mat = model.materials["{nm}"] || model.materials.add("{nm}")',
            f'  mat.color = Sketchup::Color.new({r}, {g}, {b})', f'  mat.alpha = {a}', '  grp.material = mat']


def ruby_annulus(name, cx, cy, cz, r_out, r_in, height, axis="y", color=None, alpha=None, n=64):
    """A ring/tube (outer Ø with a concentric through-bore), extruded `height` along `axis`.
    Solid outer disc → drop the inner circle → erase the inner disc (smallest BOUNDS, so a thin ring
    is handled) → extrude the ring."""
    normal = {"z": "[0,0,1]", "y": "[0,1,0]", "x": "[1,0,0]"}[axis]
    comp = axis
    ctr = f'[{mm(cx)},{mm(cy)},{mm(cz)}]'
    lines = [
        f'  # {name}', '  grp = ents.add_group', f'  grp.name = "{name}"', '  ge = grp.entities',
        f'  oc = ge.add_circle({ctr}, {normal}, {mm(r_out)}, {n})',
        '  ge.add_face(oc)',
        f'  ge.add_circle({ctr}, {normal}, {mm(r_in)}, {n})',
        '  ge.grep(Sketchup::Face).min_by { |f| f.bounds.diagonal }.erase!',
        '  face = ge.grep(Sketchup::Face).first',
        f'  face.reverse! if face.normal.{comp} < 0',
        f'  face.pushpull({mm(height)})',
    ]
    if color:
        lines += _mat(name, color, alpha)
    lines.append('')
    return '\n'.join(lines)


# ── Parts ─────────────────────────────────────────────────────────────────────
def plate(o=(0, 0, 0)):
    """ICP-01 front plate — two waterjet-cut Ø7in 6061-T6 plates: B (3/8in, scene side) with the straight Ø72 light
    bore, 4× Ø7 mount holes @ Ø150 and 4× Ø7 star-knob stud clearance holes @ Ø100; A (1/4in, camera side) whose
    Ø82 through-hole is the carrier seat (B's face is its floor), with the 4× Ø7 mount holes and 4× M6 star-knob taps."""
    ox, oy, oz = o
    out = [ruby_annulus("ICP-01B Aperture plate (3/8in)", ox, oy + PLATE_Y0, oz, PDH_PLATE_OD / 2, PDH_APERTURE / 2,
                        PDH_PLATE_B_T, axis="y", color=C_PLATE, n=72),
           ruby_annulus("ICP-01A Seat plate (1/4in)", ox, oy + SEAT_Y, oz, PDH_PLATE_OD / 2, PDH_DISC_SEAT_D / 2,
                        PDH_PLATE_A_T, axis="y", color=C_PLATE_A, n=72)]
    for i in range(PDH_MOUNT_N):                 # mount holes (4× Ø7 @ Ø150) through both plates — markers
        a = math.radians(45 + i * 360.0 / PDH_MOUNT_N)
        out.append(draw.ruby_cylinder(f"M6 mount hole {i+1}", ox + (PDH_MOUNT_BC / 2) * math.cos(a), oy + PLATE_Y0,
                                    oz + (PDH_MOUNT_BC / 2) * math.sin(a), PDH_MOUNT_D / 2, PDH_PLATE_T,
                                    axis="y", color="#5A5A5A", n=16))
    # 4× M6 star-knob taps through plate A (dark bores revealed when the ring + knobs pull out in the DC), over
    # plate B's Ø7 clearance holes for the stud tail
    for i in range(PDH_TS_N):
        a = math.radians(45 + i * 360.0 / PDH_TS_N)
        tx, tz = ox + (PDH_TS_PCD / 2) * math.cos(a), oz + (PDH_TS_PCD / 2) * math.sin(a)
        out.append(draw.ruby_cylinder(f"M6 tapped hole {i+1}", tx, oy + SEAT_Y + 0.1, tz, PDH_TS_D / 2 + 0.3,
                                    PDH_PLATE_A_T - 0.2, axis="y", color="#1E1E1E", n=16))
        out.append(draw.ruby_cylinder(f"Stud clearance hole {i+1}", tx, oy + PLATE_Y0 + 0.1, tz, PDH_TS_B_CLR / 2,
                                    PDH_PLATE_B_T - 0.2, axis="y", color="#1E1E1E", n=16))
    return '\n'.join(out)


def gasket(o=(0, 0, 0), t=PDH_GASKET_T):
    """Full-face neoprene gasket (3/32in) on plate B's adapter face — seals the holder to the wall-frame adapter
    (light + weather), Ø7in × Ø125 with the 4 mount holes."""
    return ruby_annulus("Adapter gasket (3/32in neoprene)", o[0], o[1] + PLATE_Y0 - t, o[2], PDH_PLATE_OD / 2,
                        PDH_GASKET_ID / 2, t, axis="y", color="#141414", n=96)


def washer(o=(0, 0, 0)):
    """Neoprene light-seal washer — Ø82/Ø72 × 1/16in, on the carrier-seat floor (plate B's face)."""
    return ruby_annulus("Neoprene light-seal washer", o[0], o[1] + SEAT_Y, o[2], PDH_WASHER_OD / 2, PDH_WASHER_ID / 2,
                        PDH_WASHER_T, axis="y", color=C_WASHER, n=48)


def disc(o=(0, 0, 0)):
    """Interchangeable Ø80 carrier (SS-302 pinhole shim, or a lens board), seated on the washer with
    small clearances so no faces coincide (no orbit z-fighting); the pinhole marker sits fully INSIDE
    the disc rather than proud."""
    return '\n'.join([
        draw.ruby_cylinder("ICP-02 Disc (pinhole / lens)", o[0], o[1] + DISC_Y0, o[2], PDH_DISC_OD / 2, DISC_T, axis="y", color=C_DISC, n=48),
        draw.ruby_cylinder(f"Pinhole aperture (Ø{PDH_PINHOLE_D})", o[0], o[1] + DISC_Y0 + 0.2, o[2], 1.3, DISC_T - 0.4, axis="y", color=C_PIN, n=20),
    ])


def ring(o=(0, 0, 0)):
    """ICP-03 circular retaining ring — Ø120 × Ø70 × 1/4in, waterjet (straight bore); clamps the carrier rim,
    lifted 0.1 off the carrier so no annular faces coincide."""
    return ruby_annulus("ICP-03 Retaining ring", o[0], o[1] + RING_Y0, o[2], PDH_RING_OD / 2, PDH_RING_ID / 2, PDH_RING_T,
                        axis="y", color=C_RING, n=64)


def star_knobs(o=(0, 0, 0)):
    """4× M6 star knobs (hub + 7-lobe head) seated on the retaining ring — they ride OUT with the
    ring in the DC (0.1 gap above the ring top so no coincident faces), revealing the plate's tapped
    holes."""
    out = []
    for i in range(PDH_TS_N):
        a = math.radians(45 + i * 360.0 / PDH_TS_N)
        tx, tz = o[0] + (PDH_TS_PCD / 2) * math.cos(a), o[2] + (PDH_TS_PCD / 2) * math.sin(a)
        out.append(draw.ruby_cylinder(f"Star knob hub {i+1}", tx, o[1] + RING_Y1 + 0.1, tz, PDH_TS_HUB_D / 2, PDH_TS_HUB_H,
                                    axis="y", color=C_TS, n=20))
        lobes = [(tx + r * math.cos(b), tz + r * math.sin(b)) for n in range(14)          # 7-lobe star outline
                 for r, b in ((PDH_TS_KNOB_D / 2 - (5 if n % 2 else 0), math.radians(n * 360 / 14)),)]
        out.append(draw.ruby_prism(f"Star knob {i+1}", lobes, o[1] + RING_Y1 + 0.1 + PDH_TS_HUB_H, PDH_TS_KNOB_H - PDH_TS_HUB_H,
                                   axis="y", color=C_TS))
    return '\n'.join(out)


def holder(o=(0, 0, 0), gasket_t=PDH_GASKET_T):
    """The whole holder, static (no DC), with plate B's scene face at `o` — the aggregation entry: overview +
    construction place it on the wall-frame adapter (gasket_t = the installed, clamped gasket)."""
    return '\n'.join([plate(o), gasket(o, gasket_t), washer(o), disc(o), ring(o), star_knobs(o)])


def retainer_dc():
    """Click DC — the ICP-03 retaining ring pulls OUT (+Y, camera side) to reveal the interchangeable
    pinhole disc, and click again to re-seat. Parent 'Retainer pull' carries the lone onclick; the
    child 'Retainer slider' (the ring) slides on its _y_formula (driver relayed one level up — DC
    ancestor-refs resolve a single level). The star knobs, plate, washer and disc stay put."""
    return f'''
  # ═══ Retainer DC — CLICK the ring to pull it out (+Y) and reveal the pinhole disc ═══
  rs_def = model.definitions.add("Retainer slider")
  ents = rs_def.entities
{ring()}
{star_knobs()}
  rp_def = model.definitions.add("Retainer pull")
  rs_inst = rp_def.entities.add_instance(rs_def, Geom::Transformation.new)
  rs_inst.name = "Retainer slider"
  rp_inst = entities.add_instance(rp_def, Geom::Transformation.new)
  rp_inst.name = "ICP-03 Retainer (click: pull out)"
  rp_inst.layer = model.layers["Ring"]
  da = "dynamic_attributes"
  [rp_def, rp_inst].each do |e|
    e.set_attribute(da, "_name", "RetainerPull"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "pull", 0.0)
  end
  rp_inst.set_attribute(da, "_pull_access", "VIEW")
  rp_inst.set_attribute(da, "_pull_label", "Pull the retaining ring out to reveal the disc")
  rp_inst.set_attribute(da, "onclick", 'ANIMATE("pull", 0, 1)')
  rp_inst.set_attribute(da, "_onclick_access", "NONE")
  [rs_def, rs_inst].each do |e|
    e.set_attribute(da, "_name", "RetainerSlider"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "drive", 0.0); e.set_attribute(da, "y", 0.0)
  end
  rs_inst.set_attribute(da, "_drive_formula", "RetainerPull!pull")
  rs_inst.set_attribute(da, "_y_formula", "drive * {PULL_MM}")
  # click hint (Layer0 — visible in every scene)
  rhint = entities.add_text("CLICK the ring — pulls out to reveal the Ø{PDH_DISC_OD} pinhole carrier, click again to re-seat", Geom::Point3d.new({mm(PDH_RING_OD / 2)}, {mm(PLATE_Y1 + PDH_RING_T)}, 0), Geom::Vector3d.new({mm(75)}, {mm(45)}, {mm(-30)}))
  rhint.layer = model.layers[0]
'''


def labels_ruby():
    def lab(text, pt, vec):
        p = f'[{mm(pt[0])},{mm(pt[1])},{mm(pt[2])}]'
        v = f'[{draw.leader_vec(*vec)}]'
        return f'  t = entities.add_text("{text}", {p}, {v}); t.layer = model.layers["Labels"]'
    rows = [
        ("ICP-01 FRONT PLATE — Ø7in waterjet\nB 3/8in aperture + A 1/4in seat", (PDH_PLATE_OD / 2 - 15, PLATE_Y0, 0), (55, -20, 40)),
        ("ICP-03 RETAINING RING\n+ 4 star knobs", (PDH_RING_OD / 2, PLATE_Y1 + PDH_RING_T, 0), (60, 30, 40)),
        ("ICP-02 DISC — pinhole / lens\n(quick-change)", (0, DISC_Y0 + DISC_T, PDH_RING_ID / 2 - 4), (0, 45, 70)),   # disc front face, seen through the ring
        ("Ø72 LIGHT APERTURE", (0, PLATE_Y0, -PDH_APERTURE / 2), (-70, -20, -50)),
        ("3/32in NEOPRENE GASKET\n(seals the plate to the wall adapter)", (0, PLATE_Y0 - PDH_GASKET_T, -(PDH_GASKET_ID / 2 + PDH_PLATE_OD / 2) / 2), (-60, -30, -60)),
    ]
    return '\n'.join(lab(*r) for r in rows)


def generate_ruby():
    body = '\n'.join([
        draw.component("ICP-01 Front plate", "Plate", plate()),
        draw.component("Adapter gasket", "Gasket", gasket()),
        draw.component("Neoprene washer", "Washer", washer()),
        draw.component("ICP-02 Disc", "Disc", disc()),
        retainer_dc(),   # retaining ring + star knobs — click-to-pull-out DC (reveals the tapped holes)
    ])
    tags_ruby = '\n'.join(f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'
    scenes = [
        ("Assembled", ["Plate", "Gasket", "Washer", "Disc", "Ring", "Star knobs"]),
        ("Labeled", ["Plate", "Gasket", "Washer", "Disc", "Ring", "Star knobs", "Labels"]),
    ]
    def slit(s):
        name, tags = s
        return f'["{name}", [' + ', '.join(f'"{t}"' for t in tags) + ']]'
    scenes_ruby = '[' + ', '.join(slit(s) for s in scenes) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Pinhole Disc Holder",
        "The pinhole-wall front board of The Big Shoebox Project — a compact quick-change disc holder: "
        "an interchangeable pinhole disc (or lens cell) clamped against a light-seal washer by a "
        "circular retaining ring with four star knobs.",
        draw.model_uid("pinhole-disc-holder"), "tbs sketchup pinhole", force_name=True)

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Pinhole Disc Holder", true)
entities = model.active_entities
opts = model.options["UnitsOptions"]; opts["LengthUnit"]=2; opts["LengthFormat"]=0; opts["LengthPrecision"]=1

to_erase = entities.to_a.select {{ |e| e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text) || e.is_a?(Sketchup::SectionPlane) }}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
{tags_ruby}

{body}

# ── Labels (Labels tag — shown only in the "Labeled" scene) ──
{labels_ruby()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused
keep_tags = {keep}; dl = model.layers[0]
model.layers.to_a.each {{ |l| next if l==dl||keep_tags.include?(l.name); model.layers.remove(l,true) rescue nil }}

model.layers.each {{ |l| l.visible = true }}
bb = model.bounds; ctr = bb.center
dir = Geom::Vector3d.new(-0.5, 0.8, 0.35); dir.normalize!
eye = ctr.offset(dir, bb.diagonal * 1.6)
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents

{scenes_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == dl || tags.include?(l.name)) }}
  model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
  model.active_view.zoom_extents
  page = model.pages.add(name); page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}
model.layers["Labels"].visible = false

model.commit_operation

{{ success: true, model: "pinhole-disc-holder", scenes: model.pages.count,
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   plate_od: {PDH_PLATE_OD} }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate the TBS-001 Pinhole Disc Holder model")
    parser.add_argument("--save", action="store_true", help="Write Ruby to src/models/pinhole-disc-holder.rb")
    parser.add_argument("--send", action="store_true", help="Send to the ACTIVE SketchUp document (clears it first)")
    args = parser.parse_args()

    ruby = generate_ruby()
    if args.save:
        out = os.path.join(os.path.dirname(__file__), "pinhole-disc-holder.rb")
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
