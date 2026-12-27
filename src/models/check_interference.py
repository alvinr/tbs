#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_interference.py — pipe-vs-solid interference audit for the live SketchUp model.

Hand-routing pipes in the dense corridor kept reintroducing collisions (pipe through frame,
through cantilever, through pump, pipe-on-pipe).  This queries the BUILT model, gets every leaf
group's world AABB, classifies them, and reports:
  1. PIPE-vs-SOLID — any pipe box that overlaps a solid it does not connect to.  Permitted
     penetrations (Rule 5 exceptions) are skipped: IBC tanks and ply panels.
  2. PIPE-on-PIPE CROSSINGS — any two pipe RUNS whose CENTERLINES pass within (r_a + r_b) of each
     other (the pipes physically share space), excluding the same run, runs joined end-to-end, and
     runs meeting at a shared junction fitting (tee/cross/diverter/valve).  Uses true segment-to-
     segment distance, not AABB overlap, so parallel neighbours and Z-staggered over/unders (a clear
     gap) do NOT flag — only pipes actually crossing through each other.
  3. VALVE CLASHES — every manual valve (BV-xx), diverter (3W-xx-xx), check valve (CV-x, the X1 one-way) and sampling valve (SV-xx) at catalog size: body, union nut, stem, handle and the
     hidden quarter-turn CLOSED-handle sweep, against boards, clips, frame, equipment, other valves and any
     pipe but its own run (valve boxes from vertices, so a rotated valve isn't inflated).
  4. SOLIDS INSIDE A PLYWOOD BACKING (advisory) — any solid sharing material with a ply board: the pipe pass skips
     ply as an obstacle, so a clip, bracket, filter or plate pushed into a backing was invisible.  Fasteners, pipe and
     cable runs, a support board's routed windows and the triaged _PLY_SANCTIONED joints are exempt (see ply_pass).
  5. PIPE OR CABLE THROUGH ANY OTHER PART — every straight run against the true shape of every part (enclosures, hoods,
     clips, blocks, decks). Intended contacts are listed one by one with a reason (_RUN_CONTACTS); real clashes waiting
     for a decision are listed in _RUN_AWAITING and printed on every run (see runs_pass).
  5b. PARTS THROUGH PARTS — every part's true shape against every other's (parts_pass). Bolts, screws, nuts, washers and
     rivets are left out. Intended contacts are named with a reason in _PART_ONE_UNIT and _PART_CONTACTS; real clashes
     waiting for a decision are in _PART_AWAITING.

    python3 src/models/check_interference.py          # clash audit (pipe-vs-solid + pipe-on-pipe)
    python3 src/models/check_interference.py --offline construction   # same audit, no SketchUp (regenerated .rb)

Run it after every geometry change (this is the discipline that stops the regression).

--offline <model|path.rb> [--no-regen] reads the model's generated .rb (rb_geometry.py) instead of the live model —
for a quick pre-send check. `--offline construction --write` writes the committed report on the `research` branch only
(OFFLINE_BRANCH: SketchUp is retired there); every other branch still attests the LIVE model. Limits: boxes come
from the emitted points (a followme revolve or a face with no orientation line is bounded generously); DC formulas
are not evaluated (as-built pose); no scenes (every tag pair counts as co-visible); the notch-aware inside tests of
the cantilever / film-walkway passes fall back to the box overlap; the label-tip pass is skipped.

Two READ-ONLY readability passes (advisory, non-gating) surface DRAWING defects where distinct parts
render as one fused piece because no seam line shows — a semantic-triage review list, not a clash:
  --solids  SAME-color solid<->solid interpenetrations (a member run THROUGH another, not a butt).
            Triage each: welded/cast → leave (a weld reads continuous); bolted/cleated → butt at the
            mating face so a seam shows.
  --pipes   pipes driven THROUGH a thin surface slab (panel/wall/plate) and emerging the far side with
            no drilled-hole seam.  Fix: a collar/grommet ring at the face, or split the pipe to butt it.
  --seams   both readability passes.

One READ-ONLY fastener-orientation pass (advisory) catches through-bolts that are dimensionally fine but
physically wrong — the class that only ever surfaced when a render was eyeballed:
  --bolts   for every grip bolt, find the members its centerline pierces and flag EDGE (hole < 1.5xD from
            a member edge — the BC-C/BC-W 3mm-edge class), FLOATING (pierces no structural member), and
            PROJECT (shank runs well past the grip — the "bolts projecting past the plates" class).
"""
import math
import sys, os, json, re, itertools
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketchup_client import send_ruby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'generators'))
from tbs_constants import PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, CEIL_TRUNK_Z0

# Pipe-on-pipe crossings whose midpoint is above this Z are in the ceiling cable-trunk band — conductors
# bundled in the 40x25 PVC trunk share the channel by design, so they're a bundle, not a collision.
TRUNK_BAND_Z = CEIL_TRUNK_Z0 - 3   # 2340 mm (just below the trunk, well above the EP riser heads ~1900)

RUBY = r'''
require 'json'
m = Sketchup.active_model
out = []
walk = nil
l0 = m.layers[0]
walk = lambda { |ents, t, parent, tg|
  ents.each { |e|
    etg = (e.respond_to?(:layer) && e.layer && e.layer != l0) ? e.layer.name : tg
    if e.is_a?(Sketchup::ComponentInstance)
      pn = (e.name.nil? || e.name.empty?) ? parent : e.name
      walk.call(e.definition.entities, t * e.transformation, pn, etg)
    elsif e.is_a?(Sketchup::Group)
      has_geom = e.entities.any? { |x| x.is_a?(Sketchup::Face) }
      has_sub  = e.entities.any? { |x| x.is_a?(Sketchup::Group) || x.is_a?(Sketchup::ComponentInstance) }
      walk.call(e.entities, t * e.transformation, parent, etg) if has_sub
      if has_geom
        xs = []; ys = []; zs = []
        if e.name.to_s =~ /\A(BV-\d\d \(|3W-[A-Z]{2}-\d\d |CV-\d \(|SV-\d\d |X1 one-way valve)/
          # valves are often rotated about their own axis: a rotated group's local bounds inflate a cylinder
          # by up to sqrt(2), so take the AABB of the actual vertices
          tt = t * e.transformation
          e.entities.grep(Sketchup::Face).each { |f| f.vertices.each { |v| p = tt * v.position; xs << p.x.to_mm; ys << p.y.to_mm; zs << p.z.to_mm } }
        else
          b = e.bounds
          (0..7).each { |i| p = t * b.corner(i); xs << p.x.to_mm; ys << p.y.to_mm; zs << p.z.to_mm }
        end
        # dominant COLOR — group material, else the first face's material (both_sides helpers
        # set face material only).  Two leaves that render as one fused piece share this RGB.
        mt = e.material
        if mt.nil?
          f = e.entities.find { |x| x.is_a?(Sketchup::Face) && x.material }
          mt = f ? f.material : nil
        end
        co = (mt && mt.color) ? [mt.color.red, mt.color.green, mt.color.blue] : nil
        out << {n: e.name.to_s, p: parent.to_s, tg: etg.to_s, co: co,
                mn: [xs.min, ys.min, zs.min], mx: [xs.max, ys.max, zs.max]}
      end
    end
  }
}
walk.call(m.entities, Geom::Transformation.new, "root", "")
# per scene: the tags it shows (a scene with use_hidden_layers lists its HIDDEN tags in page.layers)
names = m.layers.to_a.reject { |l| l == l0 }.map(&:name)
sc = m.pages.to_a.select(&:use_hidden_layers?).map { |pg| hid = pg.layers.map(&:name); names - hid }
({title: m.title.to_s, g: out, scenes: sc}).to_json
'''

# Canonical audit artifact — the lint gate requires this refreshed whenever a plumbing routing
# generator is committed.  It records which live model was audited and carries a routing-sources-sha
# (a hash of every src/models routing generator's content); the gate re-computes that sha from the
# to-be-committed sources and blocks unless the report's sha matches — so a reroute can't land
# without the crossing/clash audit having been re-run against the live model.
_ROOT_DIR   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interference-report.txt")  # beside this audit tool in src/models/
# CALL-syntax markers (a mention in a comment must NOT count) — keep in sync with lint.py.
ROUTING_MARKERS = ("ruby_pipe_run(", "ruby_flex_run(", "ribbon_run(", "spipe(")


OFFLINE_BRANCH = "research"   # the one branch whose commit gate accepts an offline report — keep in sync with lint.py
OFFLINE_SOURCE = f"source: OFFLINE — the generated construction .rb, no SketchUp model read (accepted on `{OFFLINE_BRANCH}` only)"
# Box overlaps the offline run cannot rule out (it has no faces to sample); the live audit of the same geometry cleared
# each one. (part, other part, deepest overlap in mm, why it is not a clash): a deeper overlap is a new finding.
_OFFLINE_KNOWN = [
    (r"Pump-mount ply shirt", r"ACC-01 band clamp", 12.7, "the band runs through its two slots in the shirt"),
    (r"Drain-riser upper spine", r"Fan A \(exhaust\) duct mouth flange bottom", 10.0, "the spine's top edge is cut down under the fan; only its riser tab reaches the box's top"),
    (r"Drain-riser upper spine", r"Fan A \(exhaust\) fan adapter plate bottom", 4.8, "the spine's top edge is cut down under the fan; only its riser tab reaches the box's top"),
    (r"Drain-riser upper spine", r"Fan A \(exhaust\) fan frame bottom", 2.8, "the spine's top edge is cut down under the fan; only its riser tab reaches the box's top"),
    (r"Drain-riser upper spine", r"Fan A \(exhaust\) fan blade right", 6.0, "the spine's top edge is cut down under the fan; only its riser tab reaches the box's top"),
    (r"Drain-riser lower spine \(18mm ply\)", r"Rear-panel bracket", 3.6, "the spine sits in the angle's open corner"),
    (r"Pump-run support board \(near, 18mm ply\)", r"Support L-bracket \(near,", 18.0, "the board sits in the angle's open corner, against its leg"),
    (r"Station riser P-clip \(draw IBC-1\) shim block", r"Support L-bracket \(far-upper", 9.0, "the block sits in the angle's open corner, on the board"),
    (r"EP plywood backing panel", r"Cantilever Near 4 \(widened\) plate", 9.6, "the board is notched over the plate"),
    (r"Cantilever Near 4 \(widened\) plate", r"EP plywood backing panel", 9.6, "the board is notched over the plate"),
    (r"Cantilever Near 4 \(widened\) bolt M12", r"EP plywood backing panel", 12.0, "the board is notched round the plate and its bolts"),
    (r"RWk center cantilever Yd1046 full", r".* 45° elbow", 2.0, "the leaning hub passes the bar's corner; its level hub lies on the bar"),
    (r"RWk center cantilever Yd1046 notch", r"Pipe cover screw M6", 1.5, "the rivet nut's Ø10 hole runs on into the arm under the screw's tip"),
]


def _offline_known(a, b, depth):
    """The reason an offline-only box overlap of `a` and `b` is not a clash, or None (live run, unlisted pair, or deeper
    than listed)."""
    if _OFFLINE is None:
        return None
    return next((why for pa, pb, mm, why in _OFFLINE_KNOWN
                 if re.match(pa, a) and re.match(pb, b) and depth <= mm + 0.1), None)


def _print_offline_known(rows):
    for a, b, depth, why in rows:
        print(f"  [OFFLINE-ONLY] {a:.44s} x {b:.44s}  {depth:.1f}mm of box — {why}")


_OFFLINE = None   # --offline: the model's generated .rb, read by rb_geometry, stands in for the live SketchUp model


def _dump(ruby):
    """The live-model query `ruby` (RUBY or LABEL_RUBY) — or, offline, the same payload read from the generated .rb."""
    if _OFFLINE is None:
        return json.loads(send_ruby(ruby))
    if ruby is LABEL_RUBY:
        return {"g": [[g["n"], g["mn"] + g["mx"]] for g in _OFFLINE["g"] if g["n"] and not g["hidden"]], "t": []}
    return {"title": f"{_OFFLINE['title']} (offline .rb)", "g": _OFFLINE["g"], "scenes": []}


def _load_offline(target, regen=True):
    """`target` = a registered model name (dependencies.yml) or a path to a .rb. A model is regenerated first
    (`<script> --save` rewrites its gitignored .rb from source — no SketchUp) unless regen=False."""
    import subprocess
    import rb_geometry
    path = target
    if not target.endswith(".rb"):
        sys.path.insert(0, os.path.join(_ROOT_DIR, "src", "generators"))
        import deps
        e = deps.ENTRIES.get(target)
        if not e or e["kind"] != "model":
            sys.exit(f"--offline: {target!r} is not a registered model ({', '.join(n for n, x in deps.ENTRIES.items() if x['kind'] == 'model')})")
        path = os.path.join(_ROOT_DIR, next(o for o in e["outputs"] if o.endswith(".rb")))
        if regen:
            r = subprocess.run([sys.executable, os.path.join(_ROOT_DIR, e["script"]), "--save"], capture_output=True, text=True, cwd=_ROOT_DIR)
            if r.returncode:
                sys.exit(f"--offline: {e['script']} --save failed:\n{r.stderr[-1500:]}")
    return rb_geometry.read(open(path, encoding="utf-8").read())


def routing_sources_sha(root):
    """sha of every src/models/*.py that CALLS a pipe-routing helper — identifies the routing
    source set the report attests to.  lint.py's gate recomputes this identically from the index."""
    import glob, hashlib
    parts = []
    for p in sorted(glob.glob(os.path.join(root, "src", "models", "*.py"))):
        if os.path.basename(p) == "check_interference.py":
            continue                      # the audit tool defines the markers as literals — not a generator
        try:
            t = open(p, encoding="utf-8").read()
        except OSError:
            continue
        if any(mk in t for mk in ROUTING_MARKERS):
            parts.append(os.path.relpath(p, root).replace(os.sep, "/") + "\0" + t)
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:12]

# ── classification ─────────────────────────────────────────────────────────
PUMP_KEYS = ["P-01", "P-02", "P-03", "P-04", "P-05"]


def _is_ply(n):
    """Plywood part ('ply', 'plywood') — as a word, so 'supply' is not mistaken for a panel."""
    return re.search(r"\bply", n) is not None


_HARDWARE_WORD = re.compile(r"\b(bolt|screw|nut|washer)s?\b")


def classify(name):
    n = name.lower()
    # SOLID obstacles a pipe must NOT pass through
    # The ceiling CABLE TRUNKING (a 40x25 PVC bundling channel) holds every circuit — cables running in
    # it are bundled, not colliding.  Skip it as an obstacle (its name matches the "trunk" pipe keyword).
    if "cable trunking" in n:
        return ("skip", None)
    # A routed run (ruby_pipe_run names it 'src -> dst', space-flanked arrow) is ALWAYS a pipe — even when
    # its DESTINATION name mentions a panel/ply/wall (e.g. '... -> panel GFCI', '... -> pinhole wall').
    # This must come BEFORE the solid-skip keywords below, or those swallow the conductor (the bug that
    # let the orange AC line cross the green PV feed unflagged).
    if (" ->" in name or " →" in name) and _HARDWARE_WORD.search(n) \
            and not n.startswith(("circuit ", "cct ")) and "awg" not in n:
        return ("other", None)                # a fastener named for what it joins ('plate → spacer'), not a routed run
    if " ->" in name or " →" in name or "awg" in n or "pigtail" in n or n.startswith(("circuit ", "cct ")):
        return ("pipe", None)                 # routed conductor (a 'Cct X ...' bus/branch/feed is a conductor whatever it names) — incl. arrow-less ones (battery AWG cables, fuse pigtails, 'Circuit X ...' runs)
    # A Cct-* POWER cable often NAMES its destination ("... -> pump wireway") — it is a cable, not the
    # pump solid it feeds; let it keep its normal (pipe/skip) classification below, never "pump".
    if "pump " in n and not n.startswith("cct "):
        key = next((k for k in PUMP_KEYS if k.lower() in n), None)
        return ("pump", key)
    if "accumulator" in n or n.startswith("acc-01"):
        return ("acc", "ACC-01")
    if "filter" in n and "->" not in name and not n.startswith("cct "):   # a Cct-* cable may name "filter skid" — it's a cable, not the filter
        import re
        m = re.search(r"\bf(\d)\b", n)           # key = "F1"/"F2"/"F3" so a pipe naming that
        return ("filter", f"F{m.group(1)}" if m else None)   # filter (it connects to) is excluded
    if "clip" in n and " ->" not in name and " →" not in name:
        return ("skip", None)          # pipe-support P-clips / saddle straps intentionally CONTACT the
                                       # pipe they carry — that is support, not a clash (as the plumbing panels)
    if any(k in n for k in ("upright", "frame rail", "foot plate", "foot anchor", "rear-panel bracket",
                            "front portal", "panel mount", "retaining bar", "wall hanger", "through-bolt",
                            "front bar", "d-ring")):
        return ("frame", None)
    if "grate" in n:                   # the walkway GRATE (a surface) — the sump drain may loop
        return ("grate", "sump")       # up THROUGH it and back down (key "sump" excludes the drain)
    if ("walkway near bracket" in n or "cantilever near" in n) and "gusset" in n:
        return ("skip", None)          # the bracket gusset is a TRIANGLE — its low-outer corner is open
                                       # (a pipe tucks under it against the tray rim); AABB would over-flag.
                                       # Cantilever Near N gussets: same triangle on the pinhole wall; the wall
                                       # trunk (Yd69, Z48) sits 22.8mm off the hypotenuse, ~12mm clear.
    if any(k in n for k in ("rwk", "cantilever", "long beam", "end beam", "bearer", "upright clamp",
                            "saddle", "gusset", "fp support beam", "walkway near bracket", "walkway bracket")):
        return ("cantilever", None)
    if ("tray" in n or "print on" in n) and "->" not in name:
        return ("skip", None)          # the real tray geometry is an OPEN basin; the footprint
                                       # exclusion is enforced by a synthetic box (see main)
    # PERMITTED penetrations / not obstacles (skip as obstacles)
    if any(k in n for k in ("ibc ", "tote", "pinhole wall", "floor", "ceiling", "end wall", "deck",
                            "walkway", "panel", "backing", "spine", "context", "scale", "person",
                            "depth ref", "label", " stripe")) or _is_ply(n):
        return ("skip", None)          # ' stripe' = the mixed-line color sleeves on a pipe, not a pipe
    # PIPE (a pipe run segment, elbow, or fitting on a line) — arrow-named runs incl. the unicode '→'
    if (" ->" in name or " →" in name or any(k in n for k in (" entry", "pickup", "suction", "equaliz", " tap ",
            "merge", "trunk", "fill ", "drain port", "riser", " inlet", "supply", "dead-leg",
            "spray bar", " port", "branch", "tap-0", "bv-0 riser"))):
        return ("pipe", None)
    return ("other", None)


def overlap(a, b, tol):
    """True if AABBs a,b overlap by more than `tol` mm on every axis (shrunk by tol)."""
    for i in range(3):
        if min(a["mx"][i], b["mx"][i]) - max(a["mn"][i], b["mn"][i]) <= tol:
            return False
    return True


def near(a, b, margin):
    """True if AABBs a,b overlap OR sit within `margin` mm of each other on every axis."""
    for i in range(3):
        if min(a["mx"][i], b["mx"][i]) - max(a["mn"][i], b["mn"][i]) < -margin:
            return False
    return True


def _pt_near_box(pt, box, margin):
    """True if point `pt` lies inside `box`'s AABB expanded by `margin` on every axis."""
    return all(box["mn"][k] - margin <= pt[k] <= box["mx"][k] + margin for k in range(3))


# ── centerline geometry (precise pipe-on-pipe crossing detection) ────────────
# AABB overlap can't tell a real crossing from two parallel neighbours or an end-to-end join, so the
# pipe-on-pipe pass reduces each pipe leaf to its CENTERLINE and measures the true distance between
# lines.  An axis-aligned segment's AABB is tight and its centerline exact; a sloped one uses its drawn axis.
def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _scl(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _len(a):    return _dot(a, a) ** 0.5
def _clip(x, lo, hi): return lo if x < lo else hi if x > hi else x


def rep_of(g):
    """Reduce a pipe leaf's AABB to a centerline primitive: a dominant-axis box → an axis-aligned
    segment ('seg', A, B, radius); a near-cubic box (elbow/fitting body) → a sphere ('pt', c, radius)."""
    mn, mx = g["mn"], g["mx"]
    dims = [mx[i] - mn[i] for i in range(3)]
    mid = [(mn[i] + mx[i]) / 2 for i in range(3)]
    order = sorted(range(3), key=lambda i: dims[i])          # ascending extent
    la = order[2]
    if dims[la] > 2 * dims[order[1]] + 1:                    # one axis clearly dominates → straight
        A = list(mid); B = list(mid); A[la] = mn[la]; B[la] = mx[la]
        r = (dims[order[0]] / 2) or (dims[order[1]] / 2)
        return ("seg", tuple(A), tuple(B), max(r, 3.0))
    return ("pt", tuple(mid), max(dims) / 2)


def _seg_seg(p1, q1, p2, q2):
    """Closest distance + points between two 3D segments (Ericson, Real-Time Collision Detection)."""
    d1 = _sub(q1, p1); d2 = _sub(q2, p2); r = _sub(p1, p2)
    a = _dot(d1, d1); e = _dot(d2, d2); f = _dot(d2, r)
    if a <= 1e-9 and e <= 1e-9:
        s = t = 0.0
    elif a <= 1e-9:
        s = 0.0; t = _clip(f / e, 0, 1)
    else:
        c = _dot(d1, r)
        if e <= 1e-9:
            t = 0.0; s = _clip(-c / a, 0, 1)
        else:
            b = _dot(d1, d2); denom = a * e - b * b
            s = _clip((b * f - c * e) / denom, 0, 1) if denom > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:   t = 0.0; s = _clip(-c / a, 0, 1)
            elif t > 1: t = 1.0; s = _clip((b - c) / a, 0, 1)
    c1 = _add(p1, _scl(d1, s)); c2 = _add(p2, _scl(d2, t))
    return _len(_sub(c1, c2)), c1, c2


def _seg_pt(p1, q1, p):
    d = _sub(q1, p1); a = _dot(d, d)
    s = 0.0 if a <= 1e-9 else _clip(_dot(_sub(p, p1), d) / a, 0, 1)
    c1 = _add(p1, _scl(d, s))
    return _len(_sub(c1, p)), c1, p


def closest(r1, r2):
    """Min distance + the two closest points between two centerline primitives (seg/pt)."""
    if r1[0] == "seg" and r2[0] == "seg":
        return _seg_seg(r1[1], r1[2], r2[1], r2[2])
    if r1[0] == "seg":
        return _seg_pt(r1[1], r1[2], r2[1])
    if r2[0] == "seg":
        d, c2, c1 = _seg_pt(r2[1], r2[2], r1[1]); return d, c1, c2
    return _len(_sub(r1[1], r2[1])), r1[1], r2[1]


def _radius(rep): return rep[3] if rep[0] == "seg" else rep[2]
def _ends(rep):   return [rep[1], rep[2]] if rep[0] == "seg" else [rep[1]]


# A pipe RUN (from ruby_pipe_run) is always named "A -> B"; fittings/valves never are.  JUNCTIONS are
# the points where pipes legitimately MEET — tees, crosses, diverters, and in-line valves (a run can
# end at a sample/ball valve where the next run begins).  Two runs overlapping at a shared junction are
# CONNECTED, not colliding, so they're excluded from the pipe-on-pipe check.
JUNCTION_KEYS = ("tee", " cross", "diverter", "3w-dv", "merge", "socket cuff", "tap t",
                 "valve", "bv-0", "sv-0", "sample")


def is_junction(name):
    if "->" in name:
        return False                  # that's a pipe run, not a fitting body
    n = name.lower()
    # a structural cross-MEMBER / panel / plate is NOT a pipe cross fitting — don't let " cross",
    # etc. match it, or real crossings near it get wrongly excused as "meeting at a junction".
    if any(k in n for k in ("member", "panel", "board", "plate", "backing", "lip")) or _is_ply(n):
        return False
    return any(k in n for k in JUNCTION_KEYS)


def run_base(name):
    """Collapse the leaves of ONE logical line (source→dest) to a single identity.  ruby_pipe_run
    names straights '<run>' and elbows '<run> elbow'; a connection is often modeled in parts that
    are co-located BY DESIGN ('<run> entry', '<run> flex jumper') — strip all such descriptor
    suffixes so those parts aren't reported as crossing each other.  A run that steps 1/2in -> 1in through a
    reducer is '<run>' + '<run> (1in)' (reduced_run) — one line."""
    import re
    cm = re.match(r"(Circuit [A-G])\b", name)   # all segments of one circuit (feed/ceiling spine/drop X…) = one run
    if cm:
        return cm.group(1)
    n = name
    changed = True
    while changed:
        changed = False
        for suf in (" elbow", " (second hub)", " 45°", " 45° street", " 90°", " flex jumper", " jumper", " entry", " (1in)"):
            if n.endswith(suf):
                n = n[:-len(suf)]; changed = True
    return n


def is_run(name):
    """A routed pipe/conductor RUN to test for crossings.  ruby_pipe_run / ruby_coil_cord name every
    run 'src -> dst' (ascii '->' OR unicode '→'); fittings/flanges are not runs.  Electrical conductors
    AND conduits ARE runs — they cross like any pipe — so only genuine FLANGES are excluded here (runs
    that legitimately MEET at a shared terminal/junction are handled by the join/junction exclusions in
    the crossing pass, not by dropping them from the candidate set)."""
    n = name.lower()
    if "flange" in n or n.endswith(" stripe"):     # a mixed-line color sleeve rides ON its pipe
        return False
    # routing arrow is space-flanked (NOT a '12->120V' spec); also catch arrow-less conductor runs
    # (battery AWG cables, fuse pigtails, 'Circuit X ...' circuit_runs conductors) that are still pipes.
    return (" ->" in name) or (" →" in name) or ("awg" in n) or ("pigtail" in n) or n.startswith("circuit ")


_FITTING_KEYS = ("port", "flange", "stripe", "barb", "stub", "adapter", "union", "nipple", "socket", "coupling")


def is_named_run(name):
    """Any OTHER pipe-class leaf that is not a fitting — the arrow-less runs is_run misses (a bottom
    pickup, a Cct-* bus/branch, a riser).  These are checked too, but an overlap at one of their ENDS is a
    tee/abutment onto the other line (a branch landing on its bus, a jumper over its run), not a crossing.
    (Caught the Cct C feed dropping through the X4 waste pickup, 2026-11-19.)"""
    n = name.lower()
    return (classify(name)[0] == "pipe" or (bool(_CABLE_RUN.search(name)) and "clip" not in n)) and not any(k in n for k in _FITTING_KEYS)


# ── readability seam audits (--solids / --pipes) ─────────────────────────────
# Two SAME-material solids that interpenetrate render with NO seam line, so distinct parts read as one
# fused piece; likewise a pipe driven THROUGH a panel/wall shows no drilled-hole seam.  Neither is a
# clash (the geometry is intentional) — they are DRAWING readability defects.  These two passes surface
# them as review WARNINGS for semantic triage (weld/cast → leave; bolted/cleated/drilled → butt or
# collar).  They do NOT gate and do NOT touch the default report.

# Fasteners legitimately sink into the parts they clamp — never a readability defect; excluded from
# --solids.  Also excluded: context/scale/label helpers and translucent ghosts (no seam to read).
_FASTENER_KEYS = ("bolt", "screw", " nut", "washer", "tek", "anchor", " lag", "rivet", "stud",
                  "threaded rod", "u-joint", "u joint", "gib", "pad", "shim", "dowel", " m6",
                  " m8", " m10", " m12", "coach", "hold-down", "holddown")
_NONSOLID_KEYS = ("context", "scale", "person", "label", "depth ref", "ghost", "dim", "leader",
                  "arrow", "text", "annotation")


def is_fastener(name):
    n = name.lower()
    return any(k in n for k in _FASTENER_KEYS)


def is_readable_solid(name):
    n = name.lower()
    return not (is_fastener(name) or any(k in n for k in _NONSOLID_KEYS))


def _ovl_vol(a, b):
    """Interpenetration volume (mm^3) of two AABBs, 0 if they only touch/clear."""
    v = 1.0
    for i in range(3):
        d = min(a["mx"][i], b["mx"][i]) - max(a["mn"][i], b["mn"][i])
        if d <= 0:
            return 0.0
        v *= d
    return v


# SANCTIONED same-color solid overlaps — NOT readability defects: the overlap is intentional and a
# butt would be WRONG.  Each entry is (pat_a, pat_b, reason); a hit matches if the two names contain the
# two patterns (either order).  Once the clean end-butts are done (posts↔plates, RWk end-beams), every
# remaining flagged overlap falls in one of these by-design classes.  (The CJ backing plate ↔ frame rail
# corner is deliberately NOT here — it is a real structural congestion to resolve in design, so it stays
# an OPEN flag.)
_SANCTIONED_SOLID = [
    # ONE-PIECE formed / welded parts drawn as overlapping primitives (no real seam exists):
    ("u-rail", "u-rail", "one formed U-channel (web + flanges)"),
    ("wall cleat plate", "wall cleat shelf", "one welded L-cleat (plate + shelf)"),
    ("wall cleat ext plate", "wall cleat shelf", "one welded L-cleat (ext plate + shelf)"),
    ("door frame", "door frame", "one welded door frame (stiles/top/threshold)"),
    ("fp combined", "fp combined", "one combined corner plate (seat + rail seat + plate)"),
    ("saddle", "saddle", "one welded film-plane wall-seat saddle (back/outside plate + seat + gusset)"),
    ("drum c-shell", "drum bottom cap", "one welded drum (shell + cap)"),
    ("drum c-shell", "drum top cap", "one welded drum (shell + cap)"),
    ("housing arc", "drum", "light-trap housing + drum assembly"),
    ("drum c-shell", "grab rail", "grab rail welded to the drum shell"),
    ("drum", "bay wall", "drum seated in the light-trap bay"),
    ("housing arc", "bay wall", "housing arc seated in the light-trap bay"),
    # ASSEMBLED fan unit (baffle duct + frame + plates + flange bolt/weld together):
    ("fan", "fan", "one fan assembly (duct/frame/baffle/flange)"),
    # COMPRESSION seals (must interpenetrate the frame/drum to seal — a butt would leave a gap):
    ("seal", "", "compression seal (EPDM/brush) squeezed into its frame"),
    ("brush seal", "", "compression brush seal"),
    ("gasket", "", "compression gasket"),
    # BEARING / shaft fits and shrink/press collars:
    ("bearing", "shaft", "bearing bore on its shaft (interference fit)"),
    ("thrust collar", "pivot post", "thrust collar clamped on the pivot post"),
    # LIQUID contents inside a vessel (not a solid seam):
    ("bath", "", "chemistry bath liquid inside the tray/spray/manifold"),
    ("water in manifold", "poly manifold", "concentric spray manifolds"),
    # SEATED structural connections — the member bears IN/ON a cleat/seat by design (the engagement
    # represents the bearing; a flush butt would float the beam off its seat):
    ("long beam", "wall cleat plate", "left long beam seated in its wall cleat"),
    ("long beam", "fp combined", "right long beam seated on the combined corner plate"),
    ("u-rail", "saddle seat", "film depth-rail bears on its wall-seat saddle (336)"),
    ("u-rail", "saddle upstand", "film depth-rail END butts/bolts to the saddle upstand (inside-face joint, 336)"),
    ("pivot post", "roof bracket", "roof bracket cap seated + bolted on the pivot post end"),
    # — Welded FRAME joints / bearing fits / one-piece parts — model-wide --solids pass (2026-10-22).
    #   Deliberately NOT here (left OPEN pending a seat/slot-depth design review): the light-trap HOUSING
    #   SKIN seats — H-mullion↔arc/band/cap, rim-angle↔cap/arc/edge-channel, edge-channel↔wiper.
    ("drum frame rail", "drum frame rail", "one welded drum frame (rail↔rail corner joints)"),
    ("drum frame rail", "drum frame post", "welded drum frame joint (rail↔post)"),
    ("drum frame rail", "axle beam", "drum axle beam welded across the frame rails"),
    ("drum frame rail", "channel support strip", "channel-support strip spans rail-to-rail, riveted/welded to the frame"),
    ("ep box shroud", "ep box shroud", "one-piece EP penetration-box shroud (faces drawn as boxes)"),
    ("wall hanger plate", "wall hanger l-upstand", "one welded wall-hanger L (plate + upstand)"),
    ("long beam", "ribbon support cross-beam", "ribbon-support cross-beam welded to the RWk long beam"),
    ("rear-panel bracket", "rear-panel bracket", "one formed rear-panel bracket (post leg + upstand)"),
    ("tilt frame", "tilt frame", "one welded film-plane tilt frame (rails + legs)"),
    ("bearing collar", "stub", "drum bearing collar on its stub / Ø160 stub flange (press/bolted fit)"),
    ("drum top shaft", "stub flange", "drum top shaft through its Ø160 stub flange"),
    ("drum bottom stub", "stub flange", "drum bottom stub through its Ø160 stub flange"),
    ("filter", "port", "molded Big Blue filter housing — cap + in/out ports are one piece"),
    ("channel support strip", "channel support strip", "one formed channel-support strip (web + flanges)"),
    ("feed hose", "feed hose", "one continuous feed-hose run (adjacent bend segments)"),
    ("retaining bar", "lash ring", "lash ring clip welded to the front retaining bar"),
    ("arm tube", "telescoping pole", "spray-bar arm — telescoping pole in a concentric sliding fit"),
    # — Light-trap HOUSING/DRUM skin — thin CONCENTRIC ARCS + seated slots (2026-10-22, Group-1 review).
    #   --solids is AABB-based (_ovl_vol); the LT is built from thin arcs at different radii (housing Ø800,
    #   drum/rim Ø755) + slotted/seated skin, so bounding boxes over-count massively while the real curved
    #   surfaces seat or clear. The owning 2D fab sheets (RLT Sheet 2 housing cut / 3 drum cut / 4 shell-cap
    #   lap / 7 seals / 9 housing→frame / 10 top-end lap) draw these as designed.
    ("rim-angle", "cap", "rim-angle lip (thin 280° arc) seats on the cap rim — AABB over-count vs the cap disc, no interpenetration"),
    ("rim-angle", "housing arc", "rim-angle (Ø755 drum) vs housing arc (Ø800) — concentric, ~22mm radial gap; AABB over-count, surfaces clear"),
    ("rim-angle", "header band", "rim-angle vs the concentric housing sill/header band — AABB over-count of thin arcs"),
    ("rim-angle", "edge channel", "rim-angle + drum edge channel both ride the drum rim (riveted) — AABB over-count"),
    ("rim-angle", "wiper", "rim-angle vs the drum wiper holder on the rim — AABB over-count, clear"),
    ("rim-angle", "h-mullion", "rim-angle (drum) vs H-mullion (housing opening edge) — different radii, AABB over-count"),
    ("h-mullion", "housing arc", "housing arc edge slides into the H-divider slot (weld-free seam, Sheet 2/9) — seated by design"),
    ("h-mullion", "header band", "sill/header band slides into the H-mullion opposite slot (Sheet 2) — seated by design"),
    ("h-mullion", "skin extension", "housing skin slides into the H-mullion slot — seated by design"),
    ("h-mullion", "extension band", "housing extension band slides into the H-mullion slot — seated by design"),
    ("h-mullion", "cap", "H-mullion (housing edge) vs drum cap — different radii, AABB over-count"),
    ("h-mullion", "edge channel", "H-mullion (housing edge) vs drum edge channel — different radii, AABB over-count"),
    ("h-mullion", "wiper", "H-mullion vs the drum wiper holder — different radii, AABB over-count"),
    ("cap", "header band", "drum cap vs the concentric housing sill/header band — AABB over-count"),
    ("cap", "edge channel", "drum cap vs its own drum edge channel on the rim (seated) — AABB over-count"),
    ("edge channel", "wiper", "drum edge channel + wiper holder both on the drum opening rim (riveted/bonded) — AABB over-count"),
    ("housing arc", "header band", "housing arc + its own sill/header band — one housing skin assembly, seated"),
    # — Film-plane perimeter frame corners (Group 2, 2026-10-27): the 4 corners are 45° MITERED + TIG-welded
    #   (MOVEABLE FILM PLANE Sheet 17 weldment). The 3D draws the 4 angle members as full-length box
    #   primitives, so their un-mitered ends overlap at each corner; the real miter removes that material.
    #   Welded joint, reads continuous — same class as the door-frame weldment above.
    ("film frame", "film frame", "45° mitered + TIG-welded perimeter-frame corner (Sheet 17); full-length box primitives overlap but the miter removes it"),
    # — Spray-bar wheel-carriage clamp stack (Group 3, 2026-10-27): the bottom/spacer/top beam clamp
    #   bolts together and deliberately sandwiches the beam AND the carriage plate vertically (SPRAY BAR
    #   ASSEMBLY Sheet 10), so the solid spacer seats against/through the plate in the bolted stack.
    ("carriage plate", "clamp spacer", "spray-bar wheel carriage — the bottom/spacer/top clamp sandwiches the beam AND the carriage plate vertically (Sheet 10); the spacer seats against the plate in the bolted stack, not a fused defect"),
    # — Light-trap / hinged-panel bay — unambiguous classes (2026-10-27, lighttrap-doc --solids pass):
    ("pivot post", "hub tube", "the moving swing hub tube rides concentrically on the fixed Ø89 pivot post (sleeve/bearing fit) — AABB over-count of concentric tubes, not a fused defect"),
    ("pull-out apron strip", "apron fixed base", "the removable pull-out strip seats on the fixed full-width base — intended box-on-box seating contact, not a fused defect"),
    ("chamfer seat", "pull-out apron strip", "the strip's 45° chamfered bottom seats on the base's 45° chamfer seat (Sheet 16 Detail D) — mating wedges sharing the chamfer face; the AABB check over-counts their Z112–130 bounding-box overlap, not a fused defect"),
    ("apron draw latch", "apron draw latch", "one apron draw-latch assembly (1590A13) — keeper + lever body + bail; intended internal overlaps, not fused defects"),
    ("apron draw latch", "pull-out apron strip", "the draw-latch lever body surface-mounts (screws) to the pull-out strip's interior face — intended mounting contact, not a fused defect"),
    ("apron draw latch", "apron fixed base", "the bottom draw-latch keeper surface-mounts (screws) to the fixed base's interior face just below the joint — intended mounting contact, not a fused defect"),
    ("apron span latch", "apron span latch", "one apron span-latch assembly (1590A13) — keeper + lever body + bail; intended internal overlaps, not fused defects"),
    ("apron span latch", "strip batten", "the exterior span-latch lever body surface-mounts (screws) to the strip's exterior batten B2 — intended mounting contact, not a fused defect"),
    ("apron span latch", "leaf lip cleat", "the exterior span-latch keeper surface-mounts (screws) to the leaf's lip batten B1 (the lip cleat) — intended mounting contact, not a fused defect"),
    ("strip batten", "pull-out apron strip", "the exterior batten B2 is lapped + screwed to the pull-out strip's exterior face (coplanar with the lip batten) — intended, not a fused defect"),
    ("fixed left box", "strike face", "one-piece fixed left box — flanges + web (strike face) drawn as separate primitives"),
    ("slot l-strip", "upstand", "one formed Slot L-strip — base leg + upstand leg (box-model L self-overlap)"),
    # — Film-plane mechanism (2026-12-05, film-plane-mechanism doc --solids pass):
    ("depth rail", "depth rail", "one formed depth-rail U-channel (web + flanges + lips drawn as boxes)"),
    ("u-channel rail", "u-channel rail", "one formed Movement-demo U-channel (web + flanges drawn as boxes)"),
    ("spin bushing", "input stub", "the 3/8 input stub turns in the flanged polymer bushing's bore — running fit"),
    ("x-carriage hanger", "input stub", "the input stub passes through the hanger plate's bushing bore"),
    ("shaft collar", "input stub", "the set-screw collar grips the 3/8 input stub — clamped bore fit"),
    ("cam latch 1619a74", "cam latch handle", "one 1619A74 lift-and-turn latch — head + handle arm are one part"),
    ("acetal roller", "wheel axle", "the acetal roller turns on its Ø10 axle — bearing bore fit"),
    ("locating pin", "welded bridge", "the locating pin sits in its drilled hole through the welded bridge — pin fit"),
    ("stay eye", "stay clevis", "the stay's jaw is pinned to its eye — a clevis/pin fit, intended contact"),
]


# Sub-features of ONE purchased valve/fitting (body + body block + outlet/spout + handle + its swing
# marker; a tee's run + socket cuff), plus the threaded adapters screwed into its ports — overlaps between
# features of the SAME tag are not seams. Matched only when both names reduce to the same part tag, never across two parts.
_COTS_SUBFEATURE = re.compile(r" (body block|sampling outlet|spout|handle swing|handle lever|handle|socket cuff|run|(?:recycle |waste )?(?:male|female) adapter)\b.*$")


def _cots_base(n):
    return _COTS_SUBFEATURE.sub("", n)


def is_sanctioned_solid(a_name, b_name):
    na, nb = a_name.lower(), b_name.lower()
    if na != nb and _cots_base(na) == _cots_base(nb) and (_COTS_SUBFEATURE.search(na) or _COTS_SUBFEATURE.search(nb)):
        return True
    for pa, pb, _r in _SANCTIONED_SOLID:
        if (pa in na and (pb == "" or pb in nb)) or (pa in nb and (pb == "" or pb in na)):
            return True
    return False


def co_visible(A, B, scenes):
    """True unless the two parts' tags are never shown together in any scene (e.g. the film-plane
    Movement demos and whole-plane Shell re-draw the Corners rails in scenes of their own)."""
    ta, tb = A.get("tg", ""), B.get("tg", "")
    if not scenes or not ta or not tb or ta == tb:
        return True
    return any(ta in sc and tb in sc for sc in scenes)


def solids_pass(data, min_overlap_mm=2.0, min_vol_mm3=1000.0, scenes=None):
    """SAME-color solid<->solid interpenetrations (a member passing THROUGH another, not merely
    butting a face) above a volume threshold.  Butted joints touch on one axis only (overlap ~0 on the
    mating axis) so they don't flag; a bar run THROUGH a post overlaps on all three axes and does.
    Same RGB is the trigger because that's exactly when the shared material erases the seam.
    Intentional by-design overlaps (compression seals, formed one-piece sections, seated connections,
    bearing fits) are partitioned off via is_sanctioned_solid so only OPEN defects are flagged."""
    sols = [g for g in data
            if g.get("co") and is_readable_solid(g["n"])
            and classify(g["n"])[0] not in ("pipe", "skip")]
    hits = []
    for i in range(len(sols)):
        A = sols[i]
        for j in range(i + 1, len(sols)):
            B = sols[j]
            if A["co"] != B["co"]:
                continue                              # different color → the seam already reads
            if run_base(A["n"]) == run_base(B["n"]):
                continue                              # parts of one logical member
            if not co_visible(A, B, scenes):
                continue                              # never on screen together
            if not overlap(A, B, min_overlap_mm):     # true 3-axis interpenetration, not a butt
                continue
            vol = _ovl_vol(A, B)
            if vol < min_vol_mm3:
                continue
            c = [round((max(A["mn"][k], B["mn"][k]) + min(A["mx"][k], B["mx"][k])) / 2) for k in range(3)]
            hits.append((vol, A, B, c))
    hits.sort(key=lambda h: -h[0])
    # partition: intentional by-design overlaps (sanctioned) vs OPEN readability defects.  Dedupe on the
    # sorted name pair so a phased/duplicated model doesn't multi-count the same joint.
    seen, open_hits, sanctioned = set(), [], 0
    for vol, A, B, c in hits:
        k = tuple(sorted((A["n"], B["n"])))
        if k in seen:
            continue
        seen.add(k)
        if is_sanctioned_solid(A["n"], B["n"]):
            sanctioned += 1
        else:
            open_hits.append((vol, A, B, c))
    print(f"same-color solid interpenetrations: {len(open_hits)} OPEN + {sanctioned} sanctioned(OK)  "
          f"(OPEN = a real fused-seam defect: butt at the mating face, or notch a true crossing)")
    for vol, A, B, c in open_hits:
        print(f"  OPEN  {A['n']:40.40s} ({A['p']})")
        print(f"    x   {B['n']:40.40s}  overlap {vol/1000:.1f}cm^3 @ ({c[0]},{c[1]},{c[2]})")
    return len(open_hits)


# Surfaces a pipe is drilled THROUGH (a hole + collar should show); the pipe reads as fused into the
# slab when it just interpenetrates.  A pipe that ENDS at / stops short of a face butts cleanly — only
# a pipe crossing the FULL thickness and emerging the far side is the no-seam defect.
_SURFACE_KEYS = ("panel", " wall", "plate", "deck", "backing", "grate", "floor", "ceiling",
                 "bulkhead", "baffle", "board")


def is_surface(name):
    n = name.lower()
    return (any(k in n for k in _SURFACE_KEYS) or _is_ply(n)) and not is_fastener(name)


# SANCTIONED pipe-through-surface penetrations — NOT readability defects.  --pipes tests the surface's
# AABB, which neither a drilled hole nor a thin tilted pan shrinks, so it can't tell these are fine; this
# is the fixed record.  Two kinds:
#   • DRILLED — the panel carries a real clearance hole (the `holes=` lists in
#     generate_corridor_water_panel.py rear_panel(), cut with ruby_box's coplanar-pushpull drill).  ADD a
#     pair here whenever a new penetration is drilled (mirror the generator's holes= entry).
#   • BY-DESIGN — the penetration is the component's own function through a razor-thin skin (e.g. the sump
#     drain through the 2mm SS tray pan — a real drain fitting; the "13mm slab" --pipes sees is only the
#     tilted pan's Z-AABB, not a real thickness, so a separate drawn hole adds nothing).
_SANCTIONED_PIPE = [
    ("seat dowel", "saddle seat"),                     # left-rail lift-out dowels are pressed into the saddle seat by design
    ("rail joint dowel", "rail joint l bracket"),      # far-joint dowels are pressed into the L bracket by design
    ("blue #1 -> p-01",        "pump-mount ply shirt"),
    ("p-05 -> x3 end-wall",    "pump-mount ply shirt"),
    ("x4 waste (p-03) pickup", "pump-mount ply shirt"),
    ("cct c branch p-02",      "pump-mount ply shirt"),
    ("cct c p-05 switch line", "pump-mount ply shirt"),
    ("cct c p-03 switch line", "pump-mount ply shirt"),
    ("cct c bus + p-01",       "pump-mount ply shirt"),
    ("dv-01 -> ibc-4 merge",   "rear panel"),
    ("dv-02 waste -> ibc-4",   "rear panel"),
    ("blue #1 -> p-01",        "rear panel"),
    ("p-05 -> x3 end-wall",    "rear panel"),
    ("x4 waste (p-03) pickup", "rear panel"),
    ("ibc-4 dip tube -> bv-15", "rear panel"),
    ("ibc-4 dip tube -> bv-15", "pump-mount ply shirt"),
    ("p-03 -> x4 end-wall",    "rear panel"),
    ("cct c branch p-02",      "rear panel"),
    ("cct c p-05 switch line", "rear panel"),
    ("cct c p-03 switch line", "rear panel"),
    ("cct c bus + p-01",       "rear panel"),
    ("blue equalization",      "drain-riser upper spine"),
    ("tray sump -> p-04",      "processing tray floor"),   # BY-DESIGN sump drain through the 2mm pan
    ("p-02 -> acc-02",         "mouth spine board"),       # crosses through the board's drilled clearance hole (supported by it)
    ("",                       "p-clip"),                  # a P-clip's loop wraps the pipe it carries (an X-face clip reads as a slab across it)
]


def is_sanctioned_pipe(pipe_name, surf_name):
    pn, sn = pipe_name.lower(), surf_name.lower()
    return any(pk in pn and sk in sn for pk, sk in _SANCTIONED_PIPE)


def pipes_pass(data, margin=1.0):
    """Pipes driven THROUGH a thin surface slab (perpendicular, emerging the far side) with no
    drilled-hole seam.  Flags only full-thickness through-penetrations — a pipe that stops at/within a
    face is a clean butt.  Fix per hit: draw a short collar/grommet ring at the face, or split the pipe
    at the surface so each side butts it."""
    pipes = [g for g in data if classify(g["n"])[0] == "pipe"]
    surfs = [g for g in data if is_surface(g["n"]) and classify(g["n"])[0] != "pipe"]
    hits = []
    for p in pipes:
        rep = rep_of(p)
        if rep[0] != "seg":
            continue                                  # elbow/fitting body, not a straight run
        A, B = rep[1], rep[2]
        la = max(range(3), key=lambda k: abs(B[k] - A[k]))    # pipe long axis
        pmin, pmax = min(A[la], B[la]), max(A[la], B[la])
        # pipe in-plane center (the two axes that are NOT the run axis)
        for s in surfs:
            dims = [s["mx"][k] - s["mn"][k] for k in range(3)]
            ta = min(range(3), key=lambda k: dims[k])         # surface thin axis
            if ta != la:
                # a run ALONG the slab is fine beside it, but not with its centerline buried inside the slab
                pc = [(A[k] + B[k]) / 2 for k in range(3)]
                ob = [k for k in range(3) if k != la]
                ov = min(pmax, s["mx"][la]) - max(pmin, s["mn"][la])
                if ov > margin and all(s["mn"][k] + margin < pc[k] < s["mx"][k] - margin for k in ob):
                    c = [round(pc[k]) if k != la else round((max(pmin, s["mn"][la]) + min(pmax, s["mx"][la])) / 2) for k in range(3)]
                    hits.append((dims[ta], p, s, c))
                continue
            # full-thickness crossing: pipe spans past BOTH faces on the thin axis
            if not (pmin < s["mn"][ta] - margin and pmax > s["mx"][ta] + margin):
                continue
            # pipe passes within the surface's in-plane footprint
            inplane = [k for k in range(3) if k != ta]
            pc = [(A[k] + B[k]) / 2 for k in range(3)]
            if all(s["mn"][k] - margin <= pc[k] <= s["mx"][k] + margin for k in inplane):
                thick = dims[ta]
                c = [round(pc[k]) if k != ta else round((s["mn"][ta] + s["mx"][ta]) / 2) for k in range(3)]
                hits.append((thick, p, s, c))
    hits.sort(key=lambda h: -h[0])
    seen = set()
    open_hits, sanctioned = [], 0
    for thick, p, s, c in hits:
        k = (p["n"], s["n"])
        if k in seen:
            continue
        seen.add(k)
        if is_sanctioned_pipe(p["n"], s["n"]):
            sanctioned += 1
        else:
            open_hits.append((thick, p, s, c))
    print(f"pipe-through-surface penetrations={len(open_hits)} open + {sanctioned} sanctioned(OK)  "
          f"(fix: drill a clearance hole via ruby_box holes=, or split the pipe so each side butts it)")
    for thick, p, s, c in open_hits:
        print(f"  PIPE  {p['n']:42.42s} ({p['p']})")
        print(f"    thru {s['n']:42.42s}  {thick:.0f}mm slab @ ({c[0]},{c[1]},{c[2]})")
    return len(open_hits)


# ── fastener orientation / grip audit (--bolts) ──────────────────────────────
# A through-bolt drawn with the wrong axis, through the wrong FACE, at the wrong length, or too near an
# edge is dimensionally "correct" but physically wrong — and it stays invisible until someone eyeballs a
# render (the BC-C 3mm-edge flaw, "bolts projecting past the plates", "bolt through the 20mm face").  This
# pass makes the computer catch what the eye was catching: for every grip bolt (a fastener cylinder that
# is NOT a head/nut/washer sub-part), it finds the structural members its centerline PIERCES and checks:
#   EDGE      center-to-edge distance in the gripped member < edge_factor·D  (1.5·D — the BC-C/BC-W class)
#   FLOATING  the bolt pierces NO structural member (placed in air / wrong spot)
#   PROJECT   the shank runs > proj_tol mm beyond the outermost member it grips (sticking out / wrong len)
# Bounding-box based (bolts are axis-aligned cylinders, so their AABB is tight + the axis unambiguous).
# READ-ONLY, advisory — a triage list, not a gate.  D is read from the shank's own cross-section.
# Fasteners that carry NO structural edge-distance rule (precision fits, seals, non-through parts) — the
# pass is scoped to structural STEEL through-bolts (the BC-C/BC-W/CJ/wall/flange class), so the film-plane
# skate/clamp precision mechanism and liquid vessels are out of scope on either the bolt OR the member.
_NON_BOLT_FASTENER = ("u-joint", "u joint", "gib", " pad", "shim", "dowel", "washer", "threaded rod",
                      "stud")
_MECH_KEYS = ("axle", "wheel", "skate", "carriage", "rail-brake", "rail brake", "ball-joint", "ball joint",
              "clamp bolt", "clamp csk", "roller", "socket", "manifold", "water in", "bath", "lever",
              "u-joint", "u joint", "gib", "cam ")
# Floor-level steel the pipe passes skip (a pipe may cross the floor) or misread as a fastener ("floor-anchor"),
# but which IS what a base bolt grips.
_BOLT_MEMBER_KEYS = ("mount plate", "sub-plate")
MAX_BOLT_D = 22.0        # a grip bolt AABB cross-section ≤ ~M20; a plate/lever/arm is wider (filters "…bolted…")
SLENDER_RATIO = 1.8      # the two cross-section dims must be within this (round shank, not a flat plate)


def _bolt_subpart(name):
    nl = name.lower()
    return ("head" in nl or nl.endswith(" nut") or " nut " in nl or "washer" in nl or "csk" in nl
            or nl.endswith(" recess"))


def is_grip_bolt(name):
    """A load-bearing structural through-bolt/screw/anchor with an edge-distance rule — not a head/nut/
    washer/CSK sub-part, not a non-through/precision fastener, not a mechanism part that merely says
    'bolted'."""
    n = name.lower()
    if not is_fastener(name) or _bolt_subpart(name):
        return False
    if any(k in n for k in _NON_BOLT_FASTENER) or any(k in n for k in _MECH_KEYS):
        return False
    return True


# SANCTIONED grip-bolt flags — triaged and ACCEPTED (not structural edge-distance defects), so the
# --bolts advisory can ratchet: it WARNS only on flags NOT listed here (a new/regressed joint).  Each
# entry = (bolt-name substring, member substring | None, kind, reason).  member=None matches any member
# (FLOATING/PROJECT have no gripped member).  Triaged 2026-10-22 against the live overview model.
_SANCTIONED_BOLT = [
    ("Grate clip screw M6", None, "FLOATING", "into a rivet nut in a deck end seat's or bracket arm's tube top wall, or a tapped transition plate (small walkway steel, not in the structural solid set); walkway_def.landing() proves the support under every clip"),
    ("Grate clip screw M6", None, "PROJECT", "the 28mm is the clip's crown and the 1in grating above the beam: the clamped stack, not in the structural solid set"),
    ("Cct E inlet box screw", None, "FLOATING", "#6-32 x 1/2in: through the steel inlet plate into the plastic box's own molded screw boss (not modeled)"),
    ("Inverter inlet box screw", None, "FLOATING", "#6 x 5/8in wood screw through the plastic box into the 18mm side lip (plywood, not in the structural solid set)"),
    ("Shore charger outlet box screw", None, "FLOATING", "#6 x 5/8in wood screw through the plastic box into the 18mm side lip (plywood, not in the structural solid set)"),
    ("Cct E inlet cover screw", None, "FLOATING", "the inlet's own #6-32 screws, tapped into the 3mm steel inlet plate"),
    ("Hood rod M6", None, "PROJECT",
     "power-panel cover hood: the rod is the standoff — clamped at the face plate by its cap nut and inner nut, it runs on 90mm to the nut on the hood's back"),
    ("Stay bolt M16", None, "PROJECT",
     "M16×90 (22TL84) on the 55.4mm stay grip (two 1/2in plates + the 30mm corrugation): ~10mm (5 threads) past the nut by design — the next stock length, M16×80, falls 0.2mm short of the nut"),
    ("Solar busbar", "M5 nyloc", "EDGE",
     "the screw threads through its own nyloc nut — the nut is not a member plate"),
    ("Cheek Wing Bolt", "Cheek Wing Nyloc", "EDGE",
     "the bolt threads through its own nyloc nut — the nut is not a member plate"),
    ("Cheek Through-Bolt", "Crush Tube", "EDGE",
     "the spray-bar cheek through-bolt runs INSIDE its crush tube (a sleeve between the beam walls), not through a plate edge"),
    ("Ceiling trunk screw #12", None, "FLOATING",
     "#12 drilling screw through the ceiling trunk's base into the container's near top side rail — the rail is context "
     "geometry, outside the structural solid set; the tip ends in its hollow"),
    ("Spine cleat screw #8", None, "FLOATING",
     "#8 wood screws (90031A205 / 90031A201) between the rear panel or a spine board and an 18mm ply cleat — ply is not in "
     "the structural-member list. Lengths asserted in generate_corridor_water_panel (no tip through the cleat)"),
    ("EP lip screw #8", None, "FLOATING",
     "#8 × 2in wood screws (90031A205) from the EP backboard's back into the edge of an 18mm ply side lip — ply is not in the structural-member list"),
    ("Fascia screw #8", None, "FLOATING",
     "#8 × 2in wood screws (90031A205) from the electrical fascia into the far lip's edge, and through the splash wall into the fascia's edge — ply is not in the structural-member list"),
    ("EP clip screw #14", None, "FLOATING",
     "#14 × 3/4in (90190A313) through a 1×1×3/16in angle clip into 18mm ply — ply is not in the structural-member list; tip 3.75mm inside (EP_CLIP_BITE)"),
    ("Battery shelf screw #14", None, "FLOATING",
     "#14 × 3/4in (90190A313) through the shelf's 1×1×3/16in angle into 18mm ply — ply is not in the structural-member list; tip 3.75mm inside (EP_CLIP_BITE)"),
    ("Inverter foot screw #6", None, "FLOATING",
     "#6 × 5/8in (91070A252) through the Inverter foot into the 18mm ply EP backboard — ply is not in the structural-member list; tip inside the ply (asserted at INV_SCREWS)"),
    ("Converter screw #6", None, "FLOATING",
     "#6 × 5/8in (91070A252) through the fan converter's ear into its 18mm ply cross-member — ply is not in the structural-member list; tip inside the ply (asserted at FAN_XM_Z0)"),
    ("MPPT foot screw #14", None, "FLOATING",
     "#14 × 3/4in (90190A313) through the MPPT foot and its aluminum sheet into the 18mm ply cross-member — ply is not in the structural-member list; tip inside the ply (MPPT_SCREW_BITE)"),
    ("screw #10 x 1in", None, "EDGE",
     "the battery switch's own corner holes, 55.25mm centers (eng-specs data sheet) — the maker's hole, not a drilled joint"),
    ("Contactor screw M6", "Battery Contactor", "EDGE",
     "the contactor's own foot holes, 76.2 × 114.3mm centers (eng-specs data sheet) — the maker's hole, not a drilled joint"),
    ("Fuse block screw #10", None, "FLOATING",
     "#10 × 1in through a 5005 fuse block's own base hole into the 18mm EP backboard — ply is not in the structural-member list; tip 3mm inside"),
    ("Fuse block screw #8", "Battery-side fuse block", "EDGE",
     "the 5045 fuse block's own ear holes, 65.1mm centers (maker's drawing) — the maker's hole, not a drilled joint"),
    ("Fuse block screw #8", None, "FLOATING",
     "#8 × 1in (90031A199) through the 5045 fuse block's ear into the 18mm EP backboard — ply is not in the structural-member list; tip 5mm inside"),
    ("Contactor block screw #8", None, "FLOATING",
     "#8 × 1-1/4in (90031A201) from the EP backboard's back into the 18mm ply contactor block — ply is not in the structural-member list; 13.75mm bite, tip inside the block"),
    ("tee-nut M6 barrel", None, "FLOATING",
     "captive tee-nut set flush in 18mm ply (EP backboard, contactor block), which is not in the structural solid set"),
    ("IP65 box screw M6", None, "FLOATING",
     "M6 × 25 through the fuse box's back and 3 washers into a tee-nut in the 18mm EP backboard — ply is not in the structural-member list; tip inside the ply"),
    ("Skid block back screw #8", None, "FLOATING",
     "#8 × 2in wood screw (90031A205) from the skid ply's back face into a ply-offcut mounting block — ply is not in "
     "the structural solid set; 32.8mm bite in the block (SKID_BLOCK_SCREW_BITE)"),
    ("Clip block back screw #8", None, "FLOATING",
     "#8 wood screw (90031A205 / 90031A201) from the back of an 18mm ply board into a pipe clip's glued ply block — ply is not in the structural solid set; block_fixing() keeps the tip inside the block"),
    ("Riser trunk screw #14", None, "FLOATING",
     "#14 sheet-metal screw through the wall riser's base into the 18mm EP backboard, which is not in the structural solid set"),
    ("Pivot roof bracket rail bolt", None, "PROJECT",
     "M10×50 (door-frame pack) through the bracket ear into a blind rivet nut in the container's hollow top side rail — the rail is not drawn, the tail ends in its hollow"),
    ("X-way stop set screw", None, "FLOATING",
     "M6 end-stop set screw threaded through the purple X way — the way is a mechanism part, outside the structural solid set"),
    ("Seat thumb screw", None, "FLOATING",
     "left-rail near-end thumb screw through the seat side plate into the tapped web of the removable rail — outside the structural solid set"),
    ("Rail joint thumb screw", None, "FLOATING",
     "left-rail lift-out thumb screw up through the L bracket into the tapped bottom flange of the removable rail — rail + bracket are outside the structural solid set"),
    ("Rod end shank", "Rod end body", "EDGE",
     "the ½-20 shank is the rod end's own threaded stem — it grows out of the eye housing (one forged part), not a bolt through a plate edge"),
    ("Rod end shank", None, "FLOATING",
     "the shank passes through the X-carriage hanger (Ø13 hole, a jam nut each side) — the hanger is a mechanism part, outside the structural solid set"),
    ("Rod end bolt locknut", None, "FLOATING",
     "a hex locknut, not a bolt — its name contains 'bolt'; it sits on the rod-end bolt outside the clevis leg"),
    ("Rod end bolt", "Rod end spacer", "EDGE",
     "film-plane rod-end bolt passes through its boot spacer — a round sleeve on the bolt, not a plate; no edge-distance rule"),
    ("Flange Self-Drilling Screw", "Pole Mount Flange", "EDGE",
     "the igus GFSM-10's own Ø5.3 holes on its 26mm pattern in the 38mm flange (eng-specs datasheet: m 26, h 38, N 5.3) — the maker's hole, not a drilled joint; the #10 self-driller grips the beam top wall"),
    ("Cheek Through-Bolt Nyloc", None, "FLOATING",
     "a nyloc nut, not a bolt — its name contains 'Bolt'; it sits on the through-bolt tail against the far cheek leg"),
    ("Clamp Screw M5", "Clamp Spacer", "EDGE",
     "spray-bar clamp screw through its ½in-square spacer block — a compression sleeve around the screw, not a bearing plate; no 1.5·D edge rule"),
    ("FP combined beam lock screw M6", "RWk Long beam", "EDGE",
     "M6 into a rivet nut centered on the 1in side of the closed 2×1 tube (12.7mm each way) — no free edge to tear"),
    ("Foot→plate bolt M12", "Foot plate", "EDGE",
     "short vertical anchor bolt — AABB axis/edge artifact; nominal edge = 25mm ≥ 1.5·D both ways ((IBC_FOOT_PLATE−PCD)/2 in X, IBC_FOOT_BOLT_EDGE in Yd)"),
    ("mount bolt", "Disc-holder retaining ring", "EDGE",
     "AABB artifact — the Ø150 mount bolts sit at r75, outside the Ø120 retaining ring (r60); the ring's square bounding box corners onto the bolt circle"),
    ("Door Frame sill screw #14", None, "PROJECT",
     "drives into the container's own door sill, which is assumed and not modeled — the tip runs ~33mm below the sill plate into open space"),
    ("Door Frame sill screw #14", None, "EDGE",
     "AABB artifact — the ghosted cargo-door leaf is built at its local origin; placed, its inner face is 24mm outboard of the screws"),
    ("IBC Wall Through-Bolt M12", "Wall Hanger Plate", "EDGE",
     "drawn-D14 conservative; at nominal M12 the 18mm edge = 1.5·D exactly — OK"),
    ("fan screw M4", "fan frame", "EDGE",
     "the fan's own Ø4.3 holes sit 5mm from its frame edge (datasheet 172 vs 162mm pattern) — the manufacturer's hole, not a drilled joint"),
    ("tee-nut M8 barrel", None, "FLOATING",
     "captive tee-nut set flush in the 18mm Fan-B ply band, which is not in the structural solid set"),
    ("flange bolt M8", None, "PROJECT",
     "Fan-B duct flange M8 threads into the captive tee-nut in the 18mm ply band (band not in the structural solid set)"),
    ("mount bolt", "M6 mount hole", "EDGE",
     "the pinhole-holder M6 sits in its own Ø7 clearance-hole marker (drawn through both plates) — the hole, not a member edge"),
    ("Box→frame bolt M8", "Box→frame spacer sleeve", "EDGE",
     "the M8 runs THROUGH its 16mm-OD SS spacer sleeve (the EPDM compression stop) — a sleeve round the bolt, not a bearing plate; no 1.5·D edge rule"),
    ("Hanger bolt M5", None, "FLOATING",
     "film-plane hanger M5 flat-heads thread into the X carriage notch floor; carriages are mechanism parts excluded from the structural solid set"),
    ("Frame-corner bolt", None, "FLOATING",
     "film-plane corner bracket is a precision-mechanism member excluded from the structural solid set → reads floating"),
    ("Cage roof rivet", None, "FLOATING", "light-trap drum cage rivet into the thin cage frame (excluded) — a rivet, not a grip bolt"),
    ("Cage floor rivet", None, "FLOATING", "light-trap drum cage rivet into the thin cage frame (excluded) — a rivet, not a grip bolt"),
    ("wall cage rivet", None, "FLOATING", "light-trap drum cage rivet into the thin cage frame (excluded) — a rivet, not a grip bolt"),
    ("wall mouth-edge rivet", None, "FLOATING", "B2 bay HDPE → mouth-edge L-angle upstand blind rivet (grips HDPE + angle only; tail sets in a clearance hole in the post wall) — the angle + skin are not in the structural solid set, a rivet, not a grip bolt"),
    ("Bay edge L post-leg rivet", None, "FLOATING", "mouth-edge L-angle post leg → cage post front face blind rivet into the thin cage frame (excluded) — a rivet, not a grip bolt"),
    ("wall cage rivet", None, "EDGE",
     "HDPE-skin blind rivet into the light-gauge cage/bay RHS frame — a pop rivet, not a structural grip bolt; the <1.5·D edge is the AABB worst-edge against an incidental beam face raised beside the rivet line by the apron rework"),
    ("wall rivet", None, "EDGE",
     "HDPE-skin blind rivet into the drum cage post — a pop rivet, not a structural grip bolt; the <1.5·D edge is the AABB worst-edge against an incidental frame post, not the rivet's own hole"),
    ("bay rivet", None, "FLOATING",
     "HDPE door-skin blind rivet on the exterior face (x=-6, ahead of the beam at x0) — the skin is excluded from the structural solid set so it reads floating; a rivet, not a grip bolt"),
    ("IBC Wall Through-Bolt M12", None, "PROJECT",
     "projection = the container-wall penetration length (the wall shell is not in the structural solid set) — by design"),
    ("Fixed left box wall tab bolt M12", None, "PROJECT",
     "M12×70 countersunk (bolt-m12x70-flush) through the 1/4in tab + 30mm corrugation + 8mm outside plate; the 30mm wall shell is not in the structural solid set, so the check reads it as projection — by design"),
    ("FP far-left bolt M12", None, "PROJECT",
     "M12×55 (bolt-m12x55) through the 3/8in flange + 30mm corrugation into the tapped 1/2in exterior plate, tip 2mm inside its outer face; "
     "the 30mm wall shell is not in the structural solid set, so the check reads it as projection — by design"),
    ("Thumb screw", None, "PROJECT", "muslin-clamp thumb screw — the projecting stem/knob is the hand-grip, by design"),
    ("Rail fixing bolt", None, "PROJECT", "rail-fixing bolt — the projecting stem is thread length, by design"),
]


def is_sanctioned_bolt(bolt_name, member_name, kind):
    bn, mn = bolt_name.lower(), (member_name or "").lower()
    for bsub, msub, bkind, _reason in _SANCTIONED_BOLT:
        if bkind == kind and bsub.lower() in bn and (msub is None or msub.lower() in mn):
            return _reason
    return None


def bolts_pass(data, edge_factor=1.5, proj_tol=25.0, grace_mm=1.0):
    # NOTE: D is the DRAWN shank AABB (radius 6-7 → D12-14), slightly larger than the nominal thread
    # (M12=12), so the 1.5·D bar is a touch conservative — a flag within a few mm of the bar may be
    # nominal-OK.  grace_mm suppresses exact-threshold boundary hits.  This is a TRIAGE list: when a bolt
    # pierces several members the WORST-edge member is named, which may be an incidental notched-beam
    # remnant rather than the primary gripped plate — a human confirms.
    shanks = [g for g in data if is_grip_bolt(g["n"]) and g.get("p") != "Cantilever Types"   # the catalog has no members to grip
              and "(Movement " not in g["n"]]   # Movement demos re-draw the Corners hardware, displaced, in a scene of their own
    solids = [g for g in data if g.get("co") and (
              (is_readable_solid(g["n"]) and not is_fastener(g["n"]) and classify(g["n"])[0] not in ("pipe", "skip"))
              or (any(k in g["n"].lower() for k in _BOLT_MEMBER_KEYS) and not re.search(r"\b(bolt|screw|nut|washer)\b", g["n"].lower())))
              and not any(k in g["n"].lower() for k in _MECH_KEYS)]   # structural members only (no axle/liquid)
    flags = []       # (kind, bolt, member|None, value, D)
    for s in shanks:
        dims = [s["mx"][i] - s["mn"][i] for i in range(3)]
        la = max(range(3), key=lambda i: dims[i])                     # bolt axis = dominant extent
        perp = [i for i in range(3) if i != la]
        p0, p1 = sorted((dims[perp[0]], dims[perp[1]]))
        D = p0 or 1.0                                                 # shank diameter (smaller cross dim)
        # SLENDERNESS gate: a real shank is round (perp dims ≈ equal) and ≤ ~M20; a plate/lever that merely
        # says "bolted" has a wide, lopsided cross-section — skip it.
        if p1 > MAX_BOLT_D or (p0 > 0.5 and p1 / p0 > SLENDER_RATIO):
            continue
        ctr = [(s["mn"][i] + s["mx"][i]) / 2 for i in range(3)]
        stack = []                                                    # members the centerline pierces
        for g in solids:
            if min(s["mx"][la], g["mx"][la]) - max(s["mn"][la], g["mn"][la]) <= 0:
                continue                                              # no depth overlap along the bolt axis
            if all(g["mn"][p] + 0.5 <= ctr[p] <= g["mx"][p] - 0.5 for p in perp):
                stack.append(g)                                       # centerline runs inside its cross-section
        if not stack:
            flags.append(("FLOATING", s, None, 0.0, D))
            continue
        we, wg = None, None                                          # worst (min) edge distance + its member
        for g in stack:
            ed = min(min(ctr[p] - g["mn"][p], g["mx"][p] - ctr[p]) for p in perp)
            if we is None or ed < we:
                we, wg = ed, g
        if we < edge_factor * D - grace_mm:
            flags.append(("EDGE", s, wg, we, D))
        lo = min(g["mn"][la] for g in stack); hi = max(g["mx"][la] for g in stack)
        over = max(lo - s["mn"][la], s["mx"][la] - hi)
        if over > proj_tol:
            flags.append(("PROJECT", s, None, over, D))
    # dedupe (phased/duplicated models repeat a joint)
    seen, uniq = set(), []
    for f in flags:
        k = (f[0], f[1]["n"], f[2]["n"] if f[2] else "")
        if k not in seen:
            seen.add(k); uniq.append(f)
    axis_nm = ("X", "Yd", "Z")
    tagged = [(kind, s, g, val, D, is_sanctioned_bolt(s["n"], g["n"] if g else None, kind))
              for kind, s, g, val, D in uniq]
    n_open = sum(1 for t in tagged if t[5] is None)
    print(f"grip-bolt orientation/grip flags: {len(uniq)}  ({n_open} OPEN, {len(uniq) - n_open} sanctioned)  "
          f"(EDGE = hole < {edge_factor}xD from a member edge; FLOATING = pierces nothing; "
          f"PROJECT = shank > {proj_tol:.0f}mm past the grip)")
    # OPEN first (the actionable ones), then sanctioned; within each, by kind then severity.
    for kind, s, g, val, D, reason in sorted(tagged, key=lambda f: (f[5] is not None, f[0], -f[3] if f[0] != "EDGE" else f[3])):
        dims = [s["mx"][i] - s["mn"][i] for i in range(3)]
        la = max(range(3), key=lambda i: dims[i])
        c = [round((s["mn"][i] + s["mx"][i]) / 2) for i in range(3)]
        tag = "[OK] " + reason if reason else "[OPEN]"
        if kind == "EDGE":
            print(f"  EDGE      {s['n']:40.40s} axis {axis_nm[la]:2s} D{D:.0f}  edge {val:.1f}mm < {edge_factor*D:.0f}mm  in {g['n']:28.28s}  {tag}")
        elif kind == "FLOATING":
            print(f"  FLOATING  {s['n']:40.40s} axis {axis_nm[la]:2s}  pierces no structural member @ ({c[0]},{c[1]},{c[2]})  {tag}")
        else:
            print(f"  PROJECT   {s['n']:40.40s} axis {axis_nm[la]:2s}  shank {val:.0f}mm past the grip @ ({c[0]},{c[1]},{c[2]})  {tag}")
    return n_open


def main():
    payload = _dump(RUBY)
    title = payload.get("title", "?")
    data = payload["g"]
    pipes, solids = [], []
    for g in data:
        cat, key = classify(g["n"])
        g["cat"], g["key"] = cat, key
        if cat == "pipe":
            pipes.append(g)
        elif cat in ("pump", "acc", "filter", "frame", "cantilever", "tray", "grate"):
            solids.append(g)

    # The processing tray is a TOTAL EXCLUSION ZONE: no pipe may cross its footprint at deck level.
    # (The real basin is open geometry, so enforce the footprint with a synthetic box.)  Only the
    # sump drain — which connects to the sump — is allowed (key "sump").
    solids.append({"n": "PROCESSING TRAY (exclusion zone)", "p": "synthetic", "cat": "tray", "key": "sump",
                   "mn": [PROC_TRAY_X_L, PROC_TRAY_YD_NEAR, 0], "mx": [PROC_TRAY_X_R, PROC_TRAY_YD_FAR, 130]})

    # SANCTIONED Rule 5a exception: the four corridor↔pinhole-wall lines run as a flat RIBBON in the
    # dead space UNDER the right-walkway grate (over the tray's outer margin, below the grate), by
    # design — they loop UP over the cantilevers (never through them).  Excluded from the tray box
    # only (still fully checked against every real solid: cantilevers, beams, frame, equipment).
    RIBBON_LINES = ("-> p-02 inlet", "single filtered line", "corridor -> ribbon", "p-04 suction",
                    "dv-02 waste -> ibc-4", "p-02 -> acc-02")

    TOL = 3.0   # mm — ignore mere touching
    hits = []
    for pipe in pipes:
        for sol in solids:
            # a pipe is allowed to meet the component it connects to (name references its key)
            if sol["key"] and sol["key"].lower() in pipe["n"].lower():
                continue
            # Cct-* POWER cables terminate INTO the pumps / master switch they feed (all "pump"-category
            # solids, incl. "Pump zone ghost" + "Master pump switch") — a connection, not a collision.
            if pipe["n"].lower().startswith("cct ") and sol["cat"] == "pump":
                continue
            # the sanctioned under-walkway ribbon may cross the tray footprint AND push up/down through
            # the grate (the loop-over penetrations) — but NOT any real structural solid
            if sol["cat"] in ("tray", "grate") and any(r in pipe["n"].lower() for r in RIBBON_LINES):
                continue
            if is_sanctioned_pipe(pipe["n"], sol["n"]):     # by-design pass-through / pressed-in (reasons in _SANCTIONED_PIPE)
                continue
            if overlap(pipe, sol, TOL):
                hits.append((pipe, sol))

    print(f"model={title}  pipes={len(pipes)} solids={len(solids)}  interferences={len(hits)}")
    seen = set()
    for pipe, sol in hits:
        k = (pipe["n"], sol["n"])
        if k in seen:
            continue
        seen.add(k)
        c = [round((pipe["mn"][i] + pipe["mx"][i]) / 2) for i in range(3)]
        print(f"  PIPE  {pipe['n']:42.42s} ({pipe['p']})")
        print(f"    x  {sol['cat'].upper():10s} {sol['n']:38.38s}  near ({c[0]},{c[1]},{c[2]})")

    # ── pipe-on-pipe CROSSINGS (precise centerline test) ─────────────────────
    # Two pipe RUNS COLLIDE when their centerlines pass within (r_a + r_b) — the pipes physically
    # share space — UNLESS: same run (adjacent segments), they meet at a shared junction fitting
    # (tee/cross/diverter/valve), or the near point is a JOIN (both leaves touch there at an endpoint =
    # an end-to-end connection, e.g. a run and its own flex jumper).  A properly Z-STAGGERED crossing
    # (a clear over/under gap) does NOT share space and is NOT flagged — only pipes actually crossing
    # THROUGH each other are.  This replaces the old whole-box AABB overlap (flagged parallel
    # neighbours + joins, missed thin crossings).
    leaves = [p for p in pipes if is_run(p["n"]) or is_named_run(p["n"])]
    for L in leaves:
        ax_ = _run_axis(L)
        sloped = ax_ and sum(abs(k) > 0.05 * ax_[3] for k in ax_[1]) > 1     # its box is far wider than the cable: use the drawn axis
        L["rep"] = ("seg", ax_[0], _add(ax_[0], ax_[1]), ax_[2]) if sloped else rep_of(L)
        L["arrowless"] = not is_run(L["n"])
    junctions = [g for g in data if is_junction(g["n"])]
    JTOL = 20.0   # mm — a run end "abuts" a junction if within this of its fitting body
    abut = defaultdict(set)
    for L in leaves:
        rb = run_base(L["n"])
        for ji, J in enumerate(junctions):
            if near(L, J, JTOL):
                abut[rb].add(ji)
    JOINTOL = 25.0        # a near point this close to an endpoint of BOTH leaves = an end-to-end join
    by_run = defaultdict(list)
    for L in leaves:
        by_run[run_base(L["n"])].append(L)

    def free_end_near(L, c):
        """True when the point c sits at an end of L that its OWN run does not continue from (a true
        terminus that can land on another line). An end shared with the run's next straight/elbow is a
        continuation, so an overlap there is a crossing, not a branch landing on a bus."""
        if "jumper" in L["n"].lower():
            return True                    # a flex-jumper sleeve rides ON the run it splices, by design
        e = min(_ends(L["rep"]), key=lambda q: _len(_sub(c, q)))
        if _len(_sub(c, e)) > JOINTOL:
            return False
        return not any(M is not L and M.get("p") == L.get("p") and _pt_near_box(e, M, 2.0)   # same copy only: construction
                       for M in by_run[run_base(L["n"])])                                     # draws each step built AND to-build
    worst = {}            # run-base pair -> (gap, midpoint, dist, clearance); keep the deepest overlap
    for i in range(len(leaves)):
        A = leaves[i]; ra = run_base(A["n"]); repA = A["rep"]; rA = _radius(repA)
        for j in range(i + 1, len(leaves)):
            B = leaves[j]; rb = run_base(B["n"])
            if ra == rb:                               # same run — adjacent segments
                continue
            repB = B["rep"]; rB = _radius(repB)
            d, cA, cB = closest(repA, repB)
            clear = rA + rB
            if d >= clear - 0.5:                       # not sharing space (incl. staggered crossings)
                continue
            nearA = min(_len(_sub(cA, e)) for e in _ends(repA))
            nearB = min(_len(_sub(cB, e)) for e in _ends(repB))
            if nearA <= JOINTOL and nearB <= JOINTOL:  # end-to-end JOIN, not a crossing
                continue
            if (A["arrowless"] or B["arrowless"]) and (free_end_near(A, cA) or free_end_near(B, cB)):
                # tee/abutment: a free end of either line landing on the other (a branch on its bus, a jumper over its run's end)
                continue
            # Shared junction: two runs that meet at a tee/valve are connected THERE — but only there.
            # Skip the overlap ONLY when the crossing point actually sits at a junction both runs abut;
            # if they cross elsewhere (away from the shared fitting) it's a real collision.  (The old
            # code dropped the whole pair whenever they shared ANY junction — it missed crossings like
            # two suction lines that both pass BV-03 but cross 36mm away from it.)
            mid = tuple((cA[k] + cB[k]) / 2 for k in range(3))
            # Conductors BUNDLED in the ceiling cable trunk share its narrow channel by design — a bundle,
            # not a collision (the 40x25 PVC trunk can't hold 6 fat conductors side by side).  Any two
            # runs meeting up in the ceiling-trunk band are bundled, so don't flag them.
            if mid[2] > TRUNK_BAND_Z:
                continue
            shared = abut[ra] & abut[rb]
            if shared and any(_pt_near_box(mid, junctions[ji], JTOL) for ji in shared):
                continue
            key = tuple(sorted((ra, rb)))
            gap = d - clear                            # negative = interpenetration depth
            if key not in worst or gap < worst[key][0]:
                worst[key] = (gap, tuple(round(x) for x in mid), round(d), round(clear))

    corners = butt_corners(pipes, junctions + [g for g in data if g["n"].startswith("Lug: ")])   # two cable lugs on one stud are no corner

    print(f"pipe-on-pipe crossings={len(worst)}")
    for key in sorted(worst, key=lambda k: worst[k][0]):
        gap, mid, d, clear = worst[key]
        print(f"  PIPE  {key[0]:44.44s}")
        print(f"    x  PIPE  {key[1]:44.44s}  cross ({mid[0]},{mid[1]},{mid[2]})  centerline {d}mm < {clear}mm")
    print(f"pipe butt corners (missing elbow)={len(corners)}")
    for na, nb, pt in corners:
        print(f"  PIPE  {na:44.44s}")
        print(f"    +  PIPE  {nb:44.44s}  corner ({pt[0]},{pt[1]},{pt[2]})  no elbow/fitting")
    plate_hits = subplate_pass(data)
    ply_pass(data)                    # advisory (see _PLY_SANCTIONED) — not in the exit code
    valve_hits = valves_pass(data)
    label_hits = labels_pass()
    elec_hits = electrical_pass()
    cant_hits = cantilever_pass()
    fpw_hits = film_walkway_pass()
    run_hits = runs_pass()
    part_hits = parts_pass()
    span_hits = span_pass()
    rail_hits = rail_pass()
    return 1 if (hits or worst or corners or plate_hits or valve_hits or label_hits or elec_hits or cant_hits or fpw_hits or run_hits or part_hits
                 or span_hits or rail_hits) else 0


LABEL_RUBY = r"""
m = Sketchup.active_model
gs = []
st = m.entities.to_a.map { |e| [e, Geom::Transformation.new] }
while (x = st.pop)
  e, t = x
  next unless e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
  tt = t * e.transformation
  ents = e.is_a?(Sketchup::Group) ? e.entities : e.definition.entities
  unless e.name.to_s.empty? || e.hidden?
    b = Geom::BoundingBox.new
    ents.grep(Sketchup::Face).each { |f| f.vertices.each { |v| b.add(tt * v.position) } }
    ents.grep(Sketchup::Edge).each { |g| g.vertices.each { |v| b.add(tt * v.position) } } if b.empty? && e.name.to_s =~ /cone/i   # wireframe guides (edges only)
    gs << [e.name, [b.min.x.to_mm, b.min.y.to_mm, b.min.z.to_mm, b.max.x.to_mm, b.max.y.to_mm, b.max.z.to_mm]] unless b.empty?
  end
  ents.each { |c| st << [c, tt] }
end
tx = m.entities.grep(Sketchup::Text).select { |t| t.vector.length > 0 }.map { |t| [t.text, [t.point.x.to_mm, t.point.y.to_mm, t.point.z.to_mm]] }
{ "g" => gs, "t" => tx }.to_json
"""


_ELEC_PART = re.compile(r"distribution block|fuse|switch box|rocker|busbar|battery\b|contactor|disconnect|"
                        r"inverter|mppt|charger|junction box|terminal|breaker|\bEP\b|electrical panel", re.I)
_ELEC_RUN = re.compile(r"^(Cct |Circuit |Battery|Charge line|PV|Main feed|Relay|Pull-switch)|cable|conduit|AWG", re.I)


def electrical_pass(bite=0.5):
    """No water pipe may pass through an electrical part (a distribution block, fuse, switch box, battery...).  Tests
    every straight piece of every water run (a 'src -> dst' run that is not a cable) against every electrical part's
    box; cables are excluded — they land on their terminals by design.  Elbows are skipped (their box over-reaches
    the swept bend)."""
    d = _dump(LABEL_RUBY)
    parts = [(n, b) for n, b in d["g"] if _ELEC_PART.search(n) and not _ELEC_RUN.search(n)
             and not any(k in n.lower() for k in ("label", "ghost", "swing"))]
    pipes = [(n, b) for n, b in d["g"] if "->" in n and not _ELEC_RUN.search(n) and not _ELEC_PART.search(n)
             and not n.endswith("elbow")]
    out = []
    for pn, pb in pipes:
        for en, eb in parts:
            ov_ = [min(pb[i + 3], eb[i + 3]) - max(pb[i], eb[i]) for i in range(3)]
            if all(o > bite for o in ov_):
                out.append((pn, en, min(ov_)))
    seen, uniq = set(), []
    for pn, en, o in out:
        if (pn, en) not in seen:
            seen.add((pn, en)); uniq.append((pn, en, o))
    print(f"pipes through an electrical part={len(uniq)}")
    for pn, en, o in uniq:
        print(f"  PIPE  {pn:44.44s}\n    x  ELEC  {en:44.44s}  overlap {o:.0f}mm")
    return uniq


# ── container top side rails ──────────────────────────────────────────────────
# The two top side rails (60x60 RHS along the top of each side wall, tbs_constants TOP_RAIL_*) are container steel and
# drawn in no model, so a part pushed into one overlapped nothing (the pinhole-wall filter heads cut 12mm into the near
# rail until 2026-12-21). Each rail is a synthetic solid here; anything inside it fails, except the parts fixed INTO
# the rail by design (_RAIL_FIXED: rivet nuts and the bolts threaded into them).
_RAIL_NOT_OBSTACLE = ("wall", "container", "ceiling", "roof", "floor", "context", "label", "ghost", "swing", "zone",
                      "envelope", "sweep", "scale", "person", "depth ref", "clearance", "cone", "exclusion",
                      "(movement ", "top side rail")
_RAIL_FIXED = re.compile(r"rivet nut|rail bolt|rail screw|trunk screw", re.I)
_RAIL_SANCTIONED = [   # (part-name pattern, reason) — triaged, by design
    (re.compile(r"^(U-rail .*\b(web|flange)\b.*\bT[LR]\b|Depth rail T[LR] (web|flange)\b)"),
     "the film-plane top depth rails' ends are coped under the side rails (FP_RAIL_COPE_YD, FP_COPE_RAIL_CLR) — the cope "
     "is not modeled, the drawn web runs full height to the wall"),
    (re.compile(r"^IBC tote strap [14] run 3[ab]\b"),
     "the wall-side straps' webbing is drawn as a flat triangle where it folds over the top tote's side edge; its corner "
     "reaches ~4mm into the assumed rail, while the taut strap runs down the tote's side face ~14mm clear of it "
     "(accepted 2026-12-21; recheck once the rail is measured)"),
]


def rail_boxes():
    from tbs_constants import (C_LEN, C_WID, C_HGT, TOP_RAIL_Z0, TOP_RAIL_YD0, TOP_RAIL_NEAR_YD0, TOP_RAIL_NEAR_YD1,
                               CONTAINER_CORRUGATION_DEPTH)
    return [("near top side rail", [0, TOP_RAIL_NEAR_YD0, TOP_RAIL_Z0, C_LEN, TOP_RAIL_NEAR_YD1, C_HGT]),
            ("far top side rail", [0, TOP_RAIL_YD0, TOP_RAIL_Z0, C_LEN, C_WID + CONTAINER_CORRUGATION_DEPTH, C_HGT])]


def rail_pass(bite=0.5):
    d = _dump(LABEL_RUBY)
    out = []
    for n, b in d["g"]:
        if _RAIL_FIXED.search(n) or n.startswith("Type ") or any(k in n.lower() for k in _RAIL_NOT_OBSTACLE) \
                or any(rx.search(n) for rx, _ in _RAIL_SANCTIONED):
            continue
        for rn, rb in rail_boxes():
            ov_ = [min(b[i + 3], rb[i + 3]) - max(b[i], rb[i]) for i in range(3)]
            if all(o > bite for o in ov_):
                out.append((n, rn, min(ov_), tuple(round((max(b[i], rb[i]) + min(b[i + 3], rb[i + 3])) / 2) for i in range(3))))
    seen, uniq = set(), []
    for n, rn, o, c in out:
        if (n, rn) not in seen:
            seen.add((n, rn)); uniq.append((n, rn, o, c))
    print(f"parts inside a container top side rail={len(uniq)}")
    for n, rn, o, c in uniq:
        print(f"  PART  {n:44.44s}\n    x  RAIL  {rn:22s} overlap {o:.0f}mm at ({c[0]},{c[1]},{c[2]})")
    return uniq


# ── unsupported spans ─────────────────────────────────────────────────────────
# A clash audit can't see a run hanging in free air — it overlaps nothing (the EP ceiling-circuit risers climbed
# 1.1m in the air, 175mm off the wall, from 2026-07-06 to 2026-12-09).  Every straight pipe/cable leaf longer than
# _SPAN_MAX is walked in _SPAN_STEP steps; a point is SUPPORTED when it is inside a small solid (a clip, trunk,
# enclosure, fitting: smallest side <= _SPAN_SMALL) or within its radius + _SPAN_GAP of any solid's surface (a
# wall, panel or board it is fixed against).  Any unsupported stretch > _SPAN_MAX is reported; a run not in
# span_allowlist.txt is NEW and fails.
_SPAN_MAX, _SPAN_STEP, _SPAN_GAP, _SPAN_SMALL = 500.0, 10.0, 10.0, 200.0
_SPAN_SUPPORT = re.compile(r"clip|saddle|strap|hanger|trunk|bracket|standoff|block|cleat|conduit", re.I)
_SPAN_NOT_SUPPORT = re.compile(r"context|label|scale|person|zone|envelope|swing|depth ref|exclusion|sweep|"
                               r"ghost load|clearance", re.I)
_SPAN_EXEMPT = re.compile(r"dip tube", re.I)          # hangs inside its tote from the cap, by design
SPAN_ALLOWLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "span_allowlist.txt")


def _span_allowed():
    if not os.path.exists(SPAN_ALLOWLIST):
        return set()
    return {ln.split("#")[0].strip() for ln in open(SPAN_ALLOWLIST, encoding="utf-8")} - {""}


def span_pass():
    d = _dump(LABEL_RUBY)
    leaves, sups = [], []
    for n, b in d["g"]:
        if _SPAN_SUPPORT.search(n) and not _SPAN_NOT_SUPPORT.search(n):
            sups.append(b)
            continue
        if classify(n)[0] == "pipe" or is_run(n):
            if not n.endswith("elbow") and not _SPAN_EXEMPT.search(n):
                rep = rep_of({"n": n, "mn": b[:3], "mx": b[3:]})
                if rep[0] == "seg":
                    leaves.append((n, rep))
        elif not _SPAN_NOT_SUPPORT.search(n):
            sups.append(b)

    def supported(p, r):
        for b in sups:
            out = [max(b[i] - p[i], 0, p[i] - b[i + 3]) for i in range(3)]
            dist = sum(o * o for o in out) ** 0.5
            if dist > 0:
                if dist <= r + _SPAN_GAP:
                    return True
            elif (min(b[i + 3] - b[i] for i in range(3)) <= _SPAN_SMALL
                  or min(min(p[i] - b[i], b[i + 3] - p[i]) for i in range(3)) <= r + _SPAN_GAP):
                return True
        return False

    found = {}
    for n, (_, A, B, r) in leaves:
        L = _len(_sub(B, A))
        if L <= _SPAN_MAX:
            continue
        run = best = 0.0
        start = bstart = None
        for j in range(int(L // _SPAN_STEP) + 2):
            p = _add(A, _scl(_sub(B, A), min(j * _SPAN_STEP, L) / L))
            if supported(p, r):
                run, start = 0.0, None
                continue
            start = start or p
            run += _SPAN_STEP
            if run > best:
                best, bstart = run, start
        key = run_base(n)
        if best > _SPAN_MAX and best > found.get(key, (0,))[0]:
            found[key] = (best, tuple(round(x) for x in bstart))
    allowed = _span_allowed()
    new = {k: v for k, v in found.items() if k not in allowed}
    print(f"unsupported spans (>{_SPAN_MAX:.0f}mm)={len(new)} new, {len(found) - len(new)} allowlisted")
    for k in sorted(found, key=lambda k: -found[k][0]):
        L, p = found[k]
        tag = "[SPAN-NEW]" if k in new else "[span-allowlisted]"
        print(f"  {tag} {k:48.48s} {L:5.0f}mm free from ({p[0]},{p[1]},{p[2]})")
    return new


# ── pipes and cables through ANY other part ───────────────────────────────────
# The first pass tests pipes only against the parts classify() has a class for (pumps, filters, frame, cantilevers…);
# every other part (enclosures, the inverter, hoods, shelves, clips of another line) was "other" or "skip" and never
# tested, and the electrical list left the IP65 box out by name, so a 120V cable ran through it unseen until 2026-12-25.
# This pass tests every straight pipe and cable against the TRUE shape of every part that is not a run itself. Nothing is
# left out by a word in its name except _RUN_NOT_A_PART (things with no material). Each intended contact is one line of
# _RUN_CONTACTS with its reason: "end" = allowed only where that straight begins or stops at the part, "thru" = anywhere.
_CABLE_RUN = re.compile(r"^(Circuit |Cct |Main feed|Battery [+−]|Charge line|PV(?! Array Disconnect)|Bonding wire|5026 neg stud|\(\+\) busbar ->|E-stop|Relay coil|Contactor (coil|control)|Pull-switch loop|Shore charger [+-]|Conduit to Fan)", re.I)
_RUN_NOT_A_PART = re.compile(r"\(ghost\)|turn arrow|handle swing \(|clearance hole|label|\(context\)|scale person|depth ref|\(Movement|^Type |^Chemistry Bath$", re.I)
_RUN_HARDWARE = re.compile(r"\b(bolt|screw|nut|washer|rivet|stud|dowel)s?\b", re.I)
_RUN_FITTING = re.compile(r"^(BV|SV|CV|3W|X1 one-way)\b|bulkhead", re.I)
_RUN_END_MM = 25.0
_IP65_CABLES = (r"^(Circuit [ABDF] (return|riser drop|feed|supply \(5026|\()|Circuit [DF] fuse -> relay|Bonding wire|Cct C return|Cct C[12] feed|Cct E [-+] |Charge line \(MPPT - |Contactor coil ground|Shore charger - lead"
                r"|5026 neg stud|\(\+\) busbar ->|Battery − cable|Main feed|Relay coil ground)")
_IP65_GLANDS = {     # gland (generate_electrical_model.EP_GLANDS) -> the one cable that may pass through it
    "main feed": r"^Main feed", "battery -": r"^Battery − cable", "bond": r"^Bonding wire", "inverter +": r"^Cct E \+ feed \(8 AWG, \(\+\)", "inverter -": r"^Cct E - ",
    "C1": r"^Cct C1 feed", "C2": r"^Cct C2 feed", "pump feed in": r"^Cct C feed", "pump feed out": r"^Cct C feed", "shore -": r"^Shore charger -",
    "coil ground": r"^Contactor coil ground", "charge -": r"^Charge line \(MPPT - ", "relay ground": r"^Relay coil ground",
    "A +": r"^Circuit A supply \(5026", "B +": r"^Circuit B supply \(5026", **{f"{c} -": rf"^Circuit {c} return" for c in "ABDF"}, **{f"{c} relay": rf"^Circuit {c} fuse" for c in "DF"}}
_STUD_CABLES = (     # (cable, the stud it ends on)
    (r"^Battery \+ ", r"^Battery contactor stud"), (r"^Battery \+ link", r"^Main fuse holder stud"), (r"^(Battery \+ cable|Main feed)", r"^Main Disconnect .* stud"),
    (r"^(Cct C feed|Cct C[12] )", r"^Master pump switch .* stud"), (r"^Cct E \+ ", r"^Inverter disconnect .* stud"), (r"^PV feed", r"^PV Array Disconnect .* stud"),
    (r"^(Bonding wire|Charge line|Battery − cable|Cct E - |5026 neg stud)", r"^Busbar \(-\) stud"), (r"^(Main feed|Charge line|Cct E \+ |\(\+\) busbar)", r"^Busbar \(\+\) stud"))
_RUN_CONTACTS = [   # (run, part, "end" | "thru", reason)
    *((cable, rf"^IP65 cable gland \S+ (nut )?\({re.escape(own)}\)", "thru", "through its own gland in the fuse box") for own, cable in _IP65_GLANDS.items()),
    (r"^Solar charger ground wire", r"^MPPT Controller", "end", "ends on the ground screw at the charger's left foot (the charger is drawn as a plain block)"),
    (r"^(Charge line \(MPPT|PV-? feed)", r"^MPPT terminal cover", "thru", "through the terminal cover's own cable entries"),
    (_IP65_CABLES, r"^IP65 enclosure", "end", "enters through its own gland and lands on the 5026 or a busbar inside"),
    (r"", r"^5026 (ring|output) terminal", "end", "crimped into its ring terminal, on its own screw"),
    (r"", r"^Lug: ", "end", "crimped into its lug"),
    *((cable, stud, "end", "lands on the stud in its lug") for cable, stud in _STUD_CABLES),
    (r"^(Battery − cable|5026 neg stud|Cct E - )", r"^Busbar \(-\)", "end", "lands on a stud of the (−) busbar"),
    (r"^(Charge line|\(\+\) busbar|Main feed|Cct E \+ )", r"^Busbar \(\+\)", "end", "lands on a stud of the (+) busbar"),
    (r"^Cct E AC line", r"^Cct E Inverter", "end", "leaves the inverter's AC terminals"),
    (r"^Battery \+ link", r"^Battery Contactor", "end", "lands on the contactor's input stud"),
    (r"^E-stop parallel link", r"E-stop contact body", "end", "lands on the E-stop's contact block"),
    (r"^Charge line", r"^Charge-line Fuse", "end", "lands on a stud of the charge fuse's block"),
    (r"^(Contactor (control|coil)|Charge line|Shore charger \+|E-stop trip)", r"^Battery-side fuse block", "end", "lands on its stud or one of its screws"),
    (r"^Contactor control", r"^Battery Contactor", "end", "the contactor's own wires"),
    (r"^Charge line \(charge fuse -> contactor", r"^Battery contactor stud", "end", "lands on the stud in its lug, under the 2/0 one"),
    (r"^Cct E cooler cord", r"^(Evap Cooler|WR duplex)", "end", "plugged into the outlet under its cover, wired into the cooler"),
    (r"^Cct C ", r"^Pump P-0\d .*body", "end", "wired into the pump"),
    (r"^Cct C branch P-0[12]", r"^12V distribution block", "end", "lands on the distribution block"),
    (r"^Fan B coiled cord", r"^Fan B ", "end", "from the fan's electrical box into its frame"),
    (r"^Pull-switch loop", r"^Pull-switch cord grip", "end", "enters the pull-switch box through its cord grip"),
    (r"^Cct C feed \(EP master", r"^IP65 enclosure", "thru", "routed up through the box by design: its return breaks out to the 5026 inside, and it leaves through the box top with the ceiling circuits"),
    (r"^ACC-02 -> BV-05", r"^3W-BV-05 ", "end", "made up into BV-05's branch"),
    (r"^DV-01 -> IBC-4 merge", r"^CV-2 ", "thru", "CV-2 sits in this line"),
    (r"^DV-02 waste -> IBC-4", r"^CV-3 ", "thru", "CV-3 sits in this line"),
    (r"^(Circuit [ABDF]|Cct C|Pull-switch loop)", r"^Cable (riser )?[Tt]runking", "thru", "carried inside the trunking"),
    (r"^Circuit A", r"^IBC tote strap", "thru", "drawing only: the flat webbing's corner stands 18mm above the cage it lies on, into the trunking the cable lies in"),
    (r"^(Circuit [ABDF]|Cct C) ", r"^Riser trunk \d CD weld stud", "thru", "loose in the trunking: the cable lies beside the stud's tip"),
    (r"^BV-05 -> BV-06", r"^(BV-06 |3W-BV-05 )", "thru", "BV-06 sits in this line, which starts at BV-05"),
    (r"^BV-05 fresh supply", r"^3W-BV-05 ", "end", "ends in BV-05"),
    (r"^Brown tap -> P-05", r"^BV-02 ", "thru", "BV-02 sits in this line"),
    (r"^Draw tee -> P-01", r"^BV-01 ", "thru", "BV-01 sits in this line"),
    (r"^IBC-3 tee -> P-02", r"^BV-03 ", "thru", "BV-03 sits in this line"),
    (r"^TAP-01 Branch", r"^BV-04 ", "thru", "BV-04 sits in this line"),
    (r"^IBC-4 dip tube -> BV-15", r"^BV-(07|15) ", "thru", "BV-15 and BV-07 sit in this line"),
    (r"^IBC-1 dip tube ->", r"^BV-12 ", "thru", "BV-12 sits in this line"),
    (r"^IBC-2 dip tube ->", r"^BV-13 ", "thru", "BV-13 sits in this line"),
    (r"^IBC-3 dip tube ->", r"^BV-14 ", "thru", "BV-14 sits in this line"),
    (r"^X1 fill ->", r"^(BV-16 |X1 one-way valve)", "thru", "BV-16 and the one-way valve sit in this line"),
    (r"^Fill tee -> IBC-2", r"^BV-17 ", "thru", "BV-17 sits in this line"),
    (r"^(IBC-[12] dip tube|Draw tee|Blue draw tee)", r"^Blue draw tee", "end", "made up into the Blue draw tee"),
    (r"^BV-05 fresh supply", r"^BV-05 trunk tee", "end", "glued into the trunk's tee"),
    (r"^Blue Supply Trunk", r"^BV-05 trunk tee", "thru", "the tee sits in this line"),
    (r"^(IBC-3 |Brown tap)", r"^IBC-3 draw tee", "end", "made up into the IBC-3 draw tee"),
    (r"^(DV-01 |SV-01 -> DV-01)", r"^3W-DV-01 ", "end", "made up into DV-01's adapter"),
    (r"^(DV-02 |SV-02 -> DV-02)", r"^3W-DV-02 ", "end", "made up into DV-02"),
    (r"SV-01", r"^SV-01 sample valve", "end", "made up into SV-01's adapter"),
    (r"SV-02", r"^SV-02 sample valve", "end", "made up into SV-02's adapter"),
    (r"^P-0\d -> ", r"^P-0\d discharge jumper", "thru", "clamped into the pump's flex jumper"),
    (r"^IBC-\d dip tube \(tote side\)", r"^IBC(-\d (draw|cap)| .*(bottle|top cap))", "thru", "the dip tube hangs in its tote through the cap"),
    (r"^Tray sump -> P-04", r"^Tray sump strainer", "end", "made up into the sump strainer"),
    (r"^Spray-bar supply hose", r"^Pole Handle", "end", "the hose starts at the spray bar's pole handle"),
]
_RUN_AWAITING = [   # real clashes found and not yet resolved: (run, part, decision). Printed on every run; delete a line with its fix.
]
_RUN_OPENING_MM = 1.0    # a run may touch the edge of the opening drilled for it by this much (the model's circles are polygons)


def _run_axis(g):
    """(start, vector, radius, length) of a straight pipe or cable, or None for anything else."""
    n = g["n"]
    if len(g.get("ext", ())) != 1 or len(g["ext"][0][0]) < 12 or "clip" in n.lower():
        return None
    cable = _CABLE_RUN.search(n)
    if not cable and (not (is_run(n) or classify(n)[0] == "pipe") or _RUN_HARDWARE.search(n) or ("->" not in n and _RUN_FITTING.search(n))):
        return None
    P, v = g["ext"][0]
    c = tuple(sum(p[i] for p in P) / len(P) for i in range(3))
    return c, v, math.dist(P[0], c), _len(v)


def _clip_holds(run, clip, c, v):
    """True when the run lies on the clip's centerline (a clip reaches further on its base side, so on one of the two
    cross axes) and inside its loop. A neighbor passing through the corner of the clip is off both."""
    la = max(range(3), key=lambda i: abs(v[i]))
    off = sorted(abs((clip["mn"][i] + clip["mx"][i]) / 2 - c[i]) for i in range(3) if i != la)
    inside = all(clip["mn"][i] < c[i] < clip["mx"][i] for i in range(3) if i != la)
    return inside and off[0] <= 1.0


def _elbow_rings(g):
    """The bend's cross-sections, 16 points each, drawn in by the same allowance as a straight run."""
    P = g["pts"]
    for i in range(0, len(P) - 15, 16):
        ring = P[i:i + 16]
        c = tuple(sum(p[k] for p in ring) / 16 for k in range(3))
        rad = _len(_sub(ring[0], c))
        s = max(0.0, rad - _RUN_OPENING_MM) / rad if rad else 0.0
        yield [c] + [tuple(c[k] + (p[k] - c[k]) * s for k in range(3)) for p in ring[::2]]


def _inside_test(g):
    import rb_geometry
    return rb_geometry.solid(g) or (lambda q: all(g["mn"][i] < q[i] < g["mx"][i] for i in range(3)))


def elbows_found(elbows, parts):
    """Every bend of a pipe or cable against the parts, by the straight runs' rules. An "end" contact also covers the bend at that end."""
    found = {}
    for r in elbows:
        near_ = [g for g in parts if run_base(g["n"]) != run_base(r["n"]) and all(g["mn"][i] < r["mx"][i] and g["mx"][i] > r["mn"][i] for i in range(3))]
        for g in near_:
            if any(re.search(a, r["n"]) and re.search(b, g["n"]) for a, b, _, _ in _RUN_CONTACTS):
                continue
            inside = _inside_test(g)
            rings = list(_elbow_rings(r))
            if "P-clip" in g["n"] and "shim" not in g["n"] and any(_clip_holds(r, g, a[0], _sub(b[0], a[0])) for a, b in (rings[:2], rings[:-3:-1])):
                continue                                         # its own clip, holding the pipe where the bend ends
            hits = [ring[0] for ring in rings if any(inside(q) for q in ring)]
            if hits:
                found[r["n"], g["n"]] = (_len(_sub(hits[0], hits[-1])), tuple(round(x) for x in hits[len(hits) // 2]))
    return found


def runs_pass():
    src = _OFFLINE or _load_offline("construction")      # the live model gives boxes only; the true shapes are in the .rb
    gs = [g for g in src["g"] if g["n"] and not g["hidden"]]
    axes = [(g, _run_axis(g)) for g in gs]
    runs = [(g, a) for g, a in axes if a]
    parts = [g for g, a in axes if not a and not _RUN_NOT_A_PART.search(g["n"])
             and not (g["mesh"] and g["n"].endswith("elbow"))]          # elbows belong to runs: pipe-on-pipe crossings has them
    found = {}
    for r, (c, v, rad, L) in runs:
        near_ = [g for g in parts if all(g["mn"][i] < r["mx"][i] and g["mx"][i] > r["mn"][i] for i in range(3))]
        if not near_:
            continue
        P, k = r["ext"][0][0], max(4, int(L // 4))
        s = max(0.0, rad - _RUN_OPENING_MM) / rad
        ring = [c] + [tuple(c[i] + (p[i] - c[i]) * s for i in range(3)) for p in P[::2]]
        for g in near_:
            if run_base(g["n"]) == run_base(r["n"]):
                continue
            inside = _inside_test(g)
            ks = [min(max(j / k, 1e-4), 1 - 1e-4) for j in range(k + 1)]
            hit = [u for u in ks if any(inside(_add(q, _scl(v, u))) for q in ring)]
            if not hit:
                continue
            end = min(hit[0], 1 - hit[-1]) * L
            if g["n"].endswith("P-clip") or " P-clip (" in g["n"]:
                if "shim" not in g["n"] and _clip_holds(r, g, c, v):
                    continue
            if any(re.search(a, r["n"]) and re.search(b, g["n"]) and (how == "thru" or end <= _RUN_END_MM) for a, b, how, _ in _RUN_CONTACTS):
                continue
            key, ln = (r["n"], g["n"]), len(hit) / len(ks) * L
            if ln > found.get(key, (0,))[0]:
                found[key] = (ln, tuple(round(x) for x in _add(c, _scl(v, hit[len(hit) // 2]))))
    elbows = [g for g, a in axes if g["mesh"] and g["n"].endswith("elbow")]
    found.update(elbows_found(elbows, parts))
    waiting = {k: why for k in found for a, b, why in _RUN_AWAITING if re.search(a, k[0]) and re.search(b, k[1])}
    new = {k: v for k, v in found.items() if k not in waiting}
    print(f"pipes and cables tested={len(runs)} and their {len(elbows)} bends, against {len(parts)} parts")
    print(f"pipes or cables through another part={len(new)}")
    for (rn, pn), (ln, q) in sorted(new.items()):
        print(f"  RUN   {rn:58.58s}\n    x  PART  {pn:52.52s} {ln:.0f}mm of it at ({q[0]},{q[1]},{q[2]})")
    print(f"clashes waiting for a decision={len(waiting)}")
    for (rn, pn), why in sorted(waiting.items()):
        ln, q = found[rn, pn]
        print(f"  [WAITING] {rn:.58s}\n    x  PART  {pn:52.52s} {ln:.0f}mm of it at ({q[0]},{q[1]},{q[2]}) — {why}")
    return new


# Part against part, true shapes. Hardware is left out (the bolt audit and the bolt drawings cover it), as are pipes and cables (above).
_PART_BITE_MM = 1.0
_PART_HARDWARE = re.compile(r"\b(bolt|screw|nut|washer|rivet|stud|nyloc|hook)s?\b|\bM\d+\b", re.I)
_PART_ONE_UNIT = [   # pieces of one bought unit or one weldment: every name on the pattern belongs to it
    (r"^(5026|Lug: 5026|Lug: .* on the \([-+]\) busbar|Fuse |Busbar|IP65 (?!cable gland))", "the fuse box: the enclosure is drawn solid, its contents sit inside"),
    (r"^Rod end ", "the rod-end joint: ball, race, body, clevis and pin"),
    (r"^IBC Blue #1 ", "one tote: bottle, cage, pallet and outlet"),
    (r"^IBC Blue #2 ", "one tote: bottle, cage, pallet and outlet"),
    (r"^IBC Brown \(developer\) ", "one tote: bottle, cage, pallet and outlet"),
    (r"^IBC Waste ", "one tote: bottle, cage, pallet and outlet"),
    (r"^Corner U-channel 9001K936 ", "one U-channel, drawn as a web and two legs"),
    (r"^Corner rib ", "one angle, drawn as two legs"),
    (r"^Cheek Angle ", "one angle, drawn as two legs"),
    (r"^Battery shelf angle ", "one angle, drawn as two legs"),
    (r"^Cross-member clip ", "one angle, drawn as two legs"),
    (r"^Cam latch ", "one latch: head, shank, handle arm and grip"),
    (r"^Lug: battery - post ", "one cable lug"),
    (r"^(End-wall D-ring|Lash ring) 3028T31 ", "one lashing ring and its clip"),
    (r"^(LT )?Pull handle ", "one pull handle"),
    (r"^3W-DV-01 ", "DV-01 and its adapters"),
    (r"^(Processing Tray|Tray Seam Lap|Tray Rim|Gutter Wheel Bridge)", "one fiberglass tray: floor, rims, gutter and seam laps are laminated together"),
    (r"^RWk Long beam inner", "one welded beam, mitered at the crank"),
    (r"^EPDM ", "seal strips butt at the corners"),
    (r"^(Arm Tube|Arm Adapter|Arm Clamp Collar)", "the spray arm: tube, adapter and clamp collar"),
    (r"^(Center Feed|Side Poly Manifold|Water in Manifold|Feed Hose|Nozzle Barb|Manifold )", "the spray manifold: barbs are pushed into the hose, the clamp grips the fold-back"),
    (r"^(Hub |Pivot |Drum lower bearing|LT Drum bottom stub)", "the pivot post, its bushings, bearings and socketed floor plate"),
    (r"^LT (Housing|Channel support strip|Handle stile|Rim-angle)", "the light-trap housing and drum: skins slotted and riveted to their strips"),
    (r"^IBC tote strap \d run", "one strap, drawn in straight lengths"),
    (r"^X\d .*(camlock adapter|dust cap)", "the dust cap closes over the camlock adapter"),
]
_PART_CONTACTS = [   # (part, part, reason): meant to touch or pass through
    (r"^IP65 cable gland", r"^IP65 enclosure", "screwed through the box: body outside, nut inside"),
    (r"^BV-05 trunk tee", r"^BV-05 trunk tee", "one bought tee"),
    (r"^Wheel ", r"^Processing Tray Floor", "the wheels stand on the tray floor, the bar parked mid-tray"),
    (r"^IP65 cable gland", r"^IP65 cable gland", "a gland's body and its own nut"),
    (r"^Battery \d strap", r"^(EP plywood backing|Plywood side lip)", "webbing runs in its slot and behind the board"),
    (r"^Battery \+ link bar", r"^(Battery Contactor|MRBF Main Fuse)", "bolted to both studs"),
    (r"(Box|box)→frame spacer sleeve", r"^EPDM ", "the sleeve passes through the foam"),
    (r"^Apron base brush bristle", r"^(Center-zone jamb . foot cap|Drum frame post foot cap)", "bristles bend under the welded foot caps"),
    (r"^Casting foam pad", r"^Leaf top rail", "soft foam: the pad's edge, past the casting, is squeezed against the rail's end"),
    (r"^Cam latch 1619A74 shank", r"^(Cam-latch strike doubler|Fixed left )", "through its drilled hole"),
    (r"^Center Feed Barbed Tee", r"^Spray Beam", "through its hole in the beam"),
    (r"^Axle Pin", r"^Wheel ", "the axle in its wheel"),
    (r"^Zip Tie", r"^(Arm Tube|Feed Hose|Zip Tie)", "pulled tight round the hose and tube; the ties each side of the pole joint touch"),
    (r"^Pole Handle", r"^(Feed Hose|Telescoping Pole)", "the pole ends in the handle, and the feed hose starts there"),
    (r"^(MPPT|Fan converter) cross-member", r"^Plywood side lip", "seated in its rebate"),
    (r"^(Lash ring|End-wall D-ring|IBC .* cage top rail)", r"^IBC tote strap", "the strap through its ring or over the cage"),
    (r"^Cable Trunking", r"^IBC tote strap", "drawing only: the flat webbing's corner stands 18mm above the cage it lies on"),
    (r"^Guide bracket", r"^Guide pin", "the pin in its bore"),
    (r"^Seat dowel", r"^(Saddle seat|U-rail )", "the dowel in its hole"),
    (r"^ICP-02 Disc", r"^Pinhole aperture", "the aperture is in the disc"),
]
_PART_AWAITING = []  # real clashes found and not yet resolved: (part, part, decision)


def _part_overlap(a, b):
    """Smallest side and center of the box the two share, when a grid of points in it is inside both true shapes."""
    lo = [max(a["mn"][i], b["mn"][i]) for i in range(3)]
    hi = [min(a["mx"][i], b["mx"][i]) for i in range(3)]
    A, B = _inside_test(a), _inside_test(b)
    for i, j, k in itertools.product(range(1, 12, 2), repeat=3):
        q = tuple(lo[n] + (hi[n] - lo[n]) * f / 12 for n, f in enumerate((i, j, k)))
        if A(q) and B(q):
            return min(h - l for l, h in zip(lo, hi)), tuple(round((l + h) / 2) for l, h in zip(lo, hi))
    return None


def _pair_reason(table, x, y):
    return next((why for a, b, why in table if (re.search(a, x) and re.search(b, y)) or (re.search(a, y) and re.search(b, x))), None)


def parts_pass():
    src = _OFFLINE or _load_offline("construction")
    uniq = {}
    for g in src["g"]:
        if g["n"] and not g["hidden"] and not g["mesh"] and not _RUN_NOT_A_PART.search(g["n"]) and not _PART_HARDWARE.search(g["n"]) and not _run_axis(g):
            uniq.setdefault((g["n"], tuple(round(v) for v in g["mn"] + g["mx"])), g)
    gs = sorted(uniq.values(), key=lambda g: g["mn"][0])
    found, waiting = {}, {}
    for i, a in enumerate(gs):
        for b in gs[i + 1:]:
            if b["mn"][0] >= a["mx"][0] - _PART_BITE_MM:
                break
            if any(a["mn"][k] >= b["mx"][k] - _PART_BITE_MM or a["mx"][k] <= b["mn"][k] + _PART_BITE_MM for k in (1, 2)):
                continue
            x, y = sorted((a["n"], b["n"]))
            why = _pair_reason(_PART_AWAITING, x, y)
            if not why and (any(re.search(p, x) and re.search(p, y) for p, _ in _PART_ONE_UNIT) or _pair_reason(_PART_CONTACTS, x, y) or is_sanctioned_solid(x, y)):
                continue
            hit = _part_overlap(a, b)
            if hit:
                into = waiting if why else found
                if hit[0] > into.get((x, y), ((0,),))[0][0]:
                    into[x, y] = (hit, why)
    print(f"parts tested against each other={len(gs)}")
    print(f"parts through another part={len(found)}")
    for (x, y), ((d, q), _) in sorted(found.items()):
        print(f"  PART  {x:58.58s}\n    x  PART  {y:52.52s} {d:.1f}mm at ({q[0]},{q[1]},{q[2]})")
    print(f"part clashes waiting for a decision={len(waiting)}")
    for (x, y), ((d, q), why) in sorted(waiting.items()):
        print(f"  [WAITING] {x:.58s}\n    x  PART  {y:52.52s} {d:.1f}mm at ({q[0]},{q[1]},{q[2]}) — {why}")
    return found


_CANT_PART = re.compile(r"^(Cantilever (Near|Far) \d|RWk center cantilever)")
_CANT_NOT_OBSTACLE = ("wall", "container", "grate", "walkway", "deck", "label", "ghost", "swing", "context", "scale",
                      "person", "depth ref", "floor", "rwk half-lap screw")   # the RWk arm's own half-lap screws (M5, threaded into the arm)


_INSIDE_RUBY = r"""
m = Sketchup.active_model
want = JSON.parse(%q(__PAIRS__))
def faces_of(e, t, out)
  tt = t * e.transformation
  ents = e.is_a?(Sketchup::Group) ? e.entities : e.definition.entities
  ents.grep(Sketchup::Face).each { |f| out << [f, tt] }
  ents.each { |c| faces_of(c, tt, out) if c.is_a?(Sketchup::Group) || c.is_a?(Sketchup::ComponentInstance) }
end
found = {}
st = m.entities.to_a.map { |e| [e, Geom::Transformation.new] }
names = want.flat_map { |w| [w[0], w[2]] }.uniq
while (x = st.pop)
  e, t = x
  next unless e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
  tt = t * e.transformation
  ents = e.is_a?(Sketchup::Group) ? e.entities : e.definition.entities
  if names.include?(e.name.to_s)
    b = Geom::BoundingBox.new
    ents.grep(Sketchup::Face).each { |f| f.vertices.each { |v| b.add(tt * v.position) } }
    unless b.empty?
      fs = []; faces_of(e, t, fs)
      (found[e.name.to_s] ||= []) << [[b.min.x.to_mm, b.min.y.to_mm, b.min.z.to_mm, b.max.x.to_mm, b.max.y.to_mm, b.max.z.to_mm], fs]
    end
  end
  ents.each { |c| st << [c, tt] }
end
dir = Geom::Vector3d.new(0.577, 0.611, 0.543)
inside = lambda do |fs, pt|
  n = 0
  fs.each do |f, tt|
    pl = f.plane.map(&:to_f)
    nrm = Geom::Vector3d.new(pl[0], pl[1], pl[2]).transform(tt)
    org = Geom::Point3d.new(0, 0, 0)
    org = f.vertices[0].position.transform(tt)
    ip = Geom.intersect_line_plane([pt, dir], [org, nrm])
    next unless ip && (ip - pt).length > 0 && (ip - pt).dot(dir) > 0
    n += 1 if [1, 2, 4].include?(f.classify_point(ip.transform(tt.inverse)))
  end
  n.odd?
end
pick = lambda { |nm, bx| (found[nm] || []).min_by { |b, _| b.zip(bx).map { |a, c| (a - c).abs }.max } }
res = want.map do |an, ab, bn, bb|
  a = pick.call(an, ab); b = pick.call(bn, bb)
  next false unless a && b
  lo = (0..2).map { |i| [ab[i], bb[i]].max }; hi = (0..2).map { |i| [ab[i + 3], bb[i + 3]].min }
  hit = false
  [0.15, 0.5, 0.85].product([0.15, 0.5, 0.85], [0.15, 0.5, 0.85]).each do |u, v, w|
    p = Geom::Point3d.new((lo[0] + u * (hi[0] - lo[0])).mm, (lo[1] + v * (hi[1] - lo[1])).mm, (lo[2] + w * (hi[2] - lo[2])).mm)
    if inside.call(a[1], p) && inside.call(b[1], p) then hit = true; break end
  end
  hit
end
res.to_json
"""


def _solid_overlap(pairs):
    """Of `pairs` (name_a, box_a, name_b, box_b) whose boxes overlap, which really share material: samples the
    box overlap and tests each point inside both solids (ray parity), so a routed notch or window clears."""
    if not pairs:
        return []
    if _OFFLINE is not None:
        return [True] * len(pairs)          # offline: no face solids to ray-test — the box overlap stands (generous)
    return json.loads(send_ruby(_INSIDE_RUBY.replace("__PAIRS__", json.dumps(pairs))))


def cantilever_pass(bite=0.5):
    """Nothing mounted on the walls may sit inside a walkway cantilever (its wall plate, arm, reinforcing plate or
    through-bolts) — clip blocks, washers, ply lips and boards included, which the pipe passes skip as obstacles.
    The under-arm gussets are triangles (their box over-reaches the open corner), so they are left out."""
    d = _dump(LABEL_RUBY)
    cants = [(n, b) for n, b in d["g"] if _CANT_PART.search(n) and "gusset" not in n]
    others = [(n, b) for n, b in d["g"] if not _CANT_PART.search(n) and not n.startswith("Type ")   # the bracket catalog has its own scene
              and "(Movement " not in n                     # the film-plane Movement demos never show with the walkway
              and not any(k in n.lower() for k in _CANT_NOT_OBSTACLE)]
    seen, out = set(), []
    for cn, cb in cants:
        for on, ob in others:
            ov_ = [min(cb[i + 3], ob[i + 3]) - max(cb[i], ob[i]) for i in range(3)]
            k = (cn, on) if _OFFLINE is None else (cn, on, round(min(ov_), 1))
            if all(o > bite for o in ov_) and k not in seen:
                seen.add(k); out.append((cn, on, min(ov_), cb, ob))
    real = _solid_overlap([[cn, cb, on, ob] for cn, on, _, cb, ob in out])
    out = [(cn, on, o) for (cn, on, o, _, _), r in zip(out, real) if r]
    known = [(cn, on, o, why) for cn, on, o in out if (why := _offline_known(cn, on, o))]
    out = [x for x in out if not _offline_known(*x)]
    print(f"parts inside a walkway cantilever={len(out)}")
    _print_offline_known(known)
    for cn, on, o in out:
        print(f"  CANT  {cn:44.44s}\n    x  PART  {on:44.44s}  overlap {o:.0f}mm")
    return out


_FP_CORNER_TAG = re.compile(r" (BL|BR|TL|TR)( |$|\d)")
_FP_FIXED = re.compile(r"^(FP |Rail far flange|Rail joint|Saddle|Seat |U-rail|Bridge )")   # wall/rail-fixed — don't travel
_WALKWAY_PART = re.compile(r"^(Walkway |Right walkway|RWk )")


def film_walkway_pass(bite=0.5):
    """Every film-plane part that rides the depth rails, SWEPT over the whole focus travel (Y FP_Y_MIN…FP_Y), against
    the walkway decks and structure. The model shows one parked focus position, so a carriage part that dips into a
    deck anywhere along its travel was invisible to every other pass (the BL carriage plate × left lift-out grating,
    2026-12-14). Each candidate is confirmed by sampling the swept box inside the walkway solid (a notch clears it)."""
    from tbs_constants import FP_Y_MIN, FP_Y
    from generate_film_plane_mechanism_model import FP_Y_PARK
    d = _dump(LABEL_RUBY)
    lo, hi = FP_Y_PARK - FP_Y_MIN, FP_Y - FP_Y_PARK
    moving = [(n, [b[0], b[1] - lo, b[2], b[3], b[4] + hi, b[5]]) for n, b in d["g"]
              if _FP_CORNER_TAG.search(n) and not _FP_FIXED.search(n) and "(Movement " not in n
              and not any(k in n.lower() for k in _NONSOLID_KEYS)]
    walk = [(n, b) for n, b in d["g"] if _WALKWAY_PART.search(n) and not is_fastener(n)
            and not any(k in n.lower() for k in _NONSOLID_KEYS)]
    cands = {}
    for fn, fb in moving:
        for wn, wb in walk:
            r = [max(fb[i], wb[i]) for i in range(3)] + [min(fb[i + 3], wb[i + 3]) for i in range(3)]
            if all(r[i + 3] - r[i] > bite for i in range(3)):
                k = (re.sub(r" (BL|BR|TL|TR)( .*|$)", r" \1", fn), wn)
                if k not in cands or (r[5] - r[2]) > cands[k][1][5] - cands[k][1][2]:
                    cands[k] = (fn, r)
    keys = list(cands)
    real = _solid_overlap([[wn, cands[(k, wn)][1], wn, cands[(k, wn)][1]] for k, wn in keys])
    out = [(k, wn, cands[(k, wn)][1]) for (k, wn), ok in zip(keys, real) if ok]
    print(f"film-plane parts in a walkway over the focus travel={len(out)}")
    for k, wn, r in out:
        print(f"  FP    {k:44.44s}\n    x  WALK  {wn:44.44s}  {r[5] - r[2]:.0f}mm deep at Y{r[1]:.0f}-{r[4]:.0f}")
    return out


def labels_pass(tol=1.0):
    """Every leader label's arrow TIP must land ON the part it names: on a group whose name contains the label's
    first word (BV-03 -> "BV-03 (P-02 suction)", P-01 -> "Pump P-01 ... body", F1 -> "Filter F1 sump"); a label whose
    first word names no group (CV-1, IBCs, PINHOLE) must at least land on some part.  Catches a tip left behind
    when its part moved (a hard-coded label coordinate) or parked on the neighboring pipe."""
    if _OFFLINE is not None:
        print("label tips off their part=skipped (offline: SketchUp places label anchors at build time)")
        return []
    d = _dump(LABEL_RUBY)
    groups = [(n, b) for n, b in d["g"] if "swing" not in n.lower()]   # a ghosted part (the IP65 box) is still a real, labeled part

    def dist(p, b):
        return math.sqrt(sum(max(b[i] - p[i], p[i] - b[i + 3], 0) ** 2 for i in range(3)))
    out = []
    for text, p in d["t"]:
        if text.startswith("CLICK"):
            continue                    # an instruction for a click-to-animate part, not a part callout
        first = text.split("\n")[0].strip()
        words = re.findall(r"[a-z0-9-]+", re.split(r"\(", first)[0].lower())
        own = [b for n, b in groups if all(w in n.lower() for w in words)]   # every word of the label, any case
        gap = min((dist(p, b) for b in own), default=1e9)
        if gap > tol:                    # no part named like the label under the tip — accept any part it lands on
            gap = min((dist(p, b) for _, b in groups), default=1e9)
        if gap > tol:
            near = min(groups, key=lambda g: dist(p, g[1]))[0] if groups else "-"
            out.append((first, gap, near, p))
    print(f"label tips off their part={len(out)}")
    for first, gap, near, p in out:
        print(f"  LABEL {first:30.30s}  tip ({p[0]:.0f},{p[1]:.0f},{p[2]:.0f}) {gap:.0f}mm off it — nearest: {near[:40]}")
    return out


def butt_corners(pipes, junctions, tol=1.5):
    """Two STRAIGHT pipe pieces that meet end-to-end at an angle with no elbow or fitting at the corner — a
    butt corner (two runs handed off at a turn). ruby_pipe_run sweeps an elbow at every turn inside one run,
    so this only happens where one run ends and another begins at a corner."""
    segs = []
    for g in pipes:
        if "jumper" in g["n"].lower() or " cord" in g["n"].lower():    # soft leads bend without a fitting
            continue
        if g["n"].lower().endswith(" elbow"):
            continue
        dims = [g["mx"][k] - g["mn"][k] for k in range(3)]
        o = sorted(range(3), key=lambda k: dims[k])
        if dims[o[2]] < dims[o[1]] + 3:           # no clear long axis (an elbow/fitting body)
            continue
        ax = o[2]
        mid = [(g["mn"][k] + g["mx"][k]) / 2 for k in range(3)]
        A = list(mid); B = list(mid); A[ax] = g["mn"][ax]; B[ax] = g["mx"][ax]
        r = ("seg", tuple(A), tuple(B))
        segs.append((g, r, ax))
    hits = []
    for i in range(len(segs)):
        gA, rA, axA = segs[i]
        for j in range(i + 1, len(segs)):
            gB, rB, axB = segs[j]
            if axA == axB:
                continue
            for ea in (rA[1], rA[2]):
                for eb in (rB[1], rB[2]):
                    if _len(_sub(ea, eb)) > tol:
                        continue
                    if any(_pt_near_box(ea, J, 5.0) for J in junctions):
                        continue
                    hits.append((gA["n"], gB["n"], tuple(round(x) for x in ea)))
    return hits


_VALVE_RE = re.compile(r"^(BV-\d\d(?= \()|3W-[A-Z]{2}-\d\d(?= )|CV-\d(?= \()|SV-\d\d(?= sample valve)|X1 one-way valve)")
# A diverter's three pipes end inside its port hubs (threaded in), not through its center: a pipe touching a port
# hub ("run +", "run -", "branch") is that port's connection; a pipe glued into a reducing adapter's "socket" likewise.
_PORT_RE = re.compile(r" (run [+-]|branch|socket)$")
# A valve seated in a notch cut for it: the board is one prism, so its box still covers the notch.
_VALVE_SEATED = {("X1 one-way valve", "Drain-riser upper spine (18mm ply)")}   # spine_profile() top notch
# Not obstacles for a valve: annotation/context, the totes (their AABB is the whole cage), and the room shell.
_VALVE_SKIP = ("label", "context", "scale", "person", "depth ref", "ghost", "ibc ", "tote", "cage", "pallet",
               "floor", "ceiling", "end wall", "pinhole wall", "tray", "print on", "cantilever types")


def _in_board_cutout(V, S, tol=0.5):
    """True when the overlap of valve part V with a single-sheet support board S lies inside one of the board's
    routed valve windows (cp.board_cutouts) — the board's box spans the window, the board itself does not."""
    m = re.match(r"Pump-run support board \(([a-z-]+),", S["n"])
    if not m:
        return False
    import generate_corridor_water_panel as cp
    x0, x1 = max(V["mn"][0], S["mn"][0]), min(V["mx"][0], S["mx"][0])
    z0, z1 = max(V["mn"][2], S["mn"][2]), min(V["mx"][2], S["mx"][2])
    return any(a0 - tol <= x0 and x1 <= a1 + tol and b0 - tol <= z0 and z1 <= b1 + tol
               for a0, a1, b0, b1 in cp.board_cutouts(m.group(1)))


def valves_pass(data, tol=0.5):
    """MANUAL VALVES at catalog size — body, union nut, stem, handle and the hidden quarter-turn CLOSED-handle
    sweep ('... handle swing (closed)') — must not overlap anything: boards, clips, frame, equipment, other
    valves, or any pipe but the valve's own run (a pipe whose AABB contains the valve center).  The main pass
    treats valves, clips and ply as non-obstacles, so without this a real-size valve can sit inside a board."""
    parts = [g for g in data if _VALVE_RE.match(g["n"]) and "ghost" not in g["n"]]   # a ghost turn arrow is annotation
    prim = {}                                  # each valve's primary group (the shortest name: its in-line body)
    for g in parts:
        tag = _VALVE_RE.match(g["n"]).group(1)
        if tag not in prim or len(g["n"]) < len(prim[tag]["n"]):
            prim[tag] = g
    ctr = {t: [(a + b) / 2 for a, b in zip(g["mn"], g["mx"])] for t, g in prim.items()}
    others = [g for g in data if not _VALVE_RE.match(g["n"]) and not is_fastener(g["n"])
              and not any(k in g["n"].lower() for k in _VALVE_SKIP)]
    seen, out = set(), []
    for V in parts:
        tag = _VALVE_RE.match(V["n"]).group(1)
        c = ctr.get(tag)
        for S in others + [P for P in parts if _VALVE_RE.match(P["n"]).group(1) != tag]:
            if c and _pt_near_box(c, S, 1.0):
                continue                     # the valve's own run (and its stripe sleeve) passes through it
            if any(V["n"].startswith(v) and S["n"] == o for v, o in _VALVE_SEATED):
                continue                     # a valve (any of its parts) seated in a notch by design
            if _in_board_cutout(V, S):
                continue                     # the valve sits in the window routed through that support board
            if _PORT_RE.search(V["n"]) and classify(S["n"])[0] == "pipe":
                continue                     # a pipe threaded into a diverter port
            if not overlap(V, S, tol):
                continue
            k = (V["n"], S["n"])
            if k in seen or (S["n"], V["n"]) in seen:
                continue
            seen.add(k)
            out.append((V, S))
    print(f"valve clashes (body, union nut, handle, closed-handle sweep)={len(out)}")
    for V, S in out:
        print(f"  VALVE {V['n']:44.44s}")
        print(f"    x  {S['n']:44.44s} ({S['p']})")
    return len(out)


def subplate_pass(data, tol=1.0):
    """FLOOR SUB-PLATES are laid first and everything above SITS on them, so nothing may pass THROUGH
    one (a 3-axis overlap) — a part standing on the plate only touches its top face.  Fasteners into the
    plate are excluded.  The same-color solids pass can't see this: the plate is steel, the parts that
    clash with it (ply apron base, pallets) are other colors."""
    # The walkway "Cantilever Types" catalog is a scene-only display (its sample brackets sit at catalog
    # stations that overlap the real wall cantilevers), not installed geometry.
    data = [g for g in data if g["p"] != "Cantilever Types"]
    plates = [g for g in data if "sub-plate" in g["n"].lower() and "bolt" not in g["n"].lower()]
    seen, out = set(), []
    for P in plates:
        for S in data:
            n = S["n"].lower()
            if S is P or "sub-plate" in n or is_fastener(S["n"]) or any(k in n for k in _NONSOLID_KEYS):
                continue
            if not overlap(P, S, tol):
                continue
            k = (P["n"], S["n"])
            if k in seen:
                continue
            seen.add(k)
            out.append((P, S))
    print(f"floor sub-plate penetrations={len(out)}")
    for P, S in out:
        c = [round((max(P["mn"][i], S["mn"][i]) + min(P["mx"][i], S["mx"][i])) / 2) for i in range(3)]
        print(f"  PLATE {P['n']:42.42s} ({P['p']})")
        print(f"    x  {S['n']:44.44s} ({S['p']})  near ({c[0]},{c[1]},{c[2]})")
    return len(out)


# ── solids inside a plywood backing ──────────────────────────────────────────
# The pipe pass skips ply as an obstacle (pipes pass through drilled holes in it, Rule 5) and the valve pass only sees
# valves, so any other solid pushed into a backing board overlapped nothing: the pinhole-wall ply's corner notch ran
# 42mm into the film-plane corner plate, and four Cct C cable clips sat 4mm inside its face, until 2026-12-22. This pass
# flags every solid that shares more than `bite` of material with a ply part (ply-on-ply included). Not checked:
# fasteners (screws, tee-nuts, bolts, shims and clip blocks are driven into or seated on the ply by design), pipe and
# cable RUNS and their flex-jumper sleeves (their holes are Rule 5; a clip on a run IS checked), annotation, the room
# shell, a valve seated in a notch cut for it (_VALVE_SEATED), and anything inside a support board's routed window.
# Live, each box overlap is confirmed by sampling inside both solids, so a routed notch, slot or window clears it.
# Offline (no faces) a box overlap counts only when a vertex of one part lies inside the other's box or one box spans
# the other across two axes (a through-piercing) — that drops the bare-box hits of an angle's open corner, but a part
# in a routed window still shows offline.
# ADVISORY: the count line is printed without '=' so resend_models' no-regress compare and main()'s exit code ignore it
# while the hits found on its first run (2026-12-22) are triaged; lint warns on any hit in the committed report.
_PLY_NOT_OBSTACLE = ("container", "end wall", "side wall", "pinhole wall", "door wall", "floor slab", "ceiling",
                     "roof", "tote", "ibc cage", "pallet", "swing", "zone", "envelope", "sweep", "clearance", "cone",
                     "exclusion", "(movement ", "flex jumper",
                     "cargo door leaf")   # the ghosted ISO door leaves are swung open by a DC (closed at its local pose)
_PLY_SANCTIONED = [   # (solid pattern, ply pattern, reason) — triaged, by design
    (re.compile(r"^(MPPT|Fan converter) cross-member"), re.compile(r"^Plywood side lip"),
     "each cross-member is housed 9mm into a rebate in each side lip; the rebate is not modeled"),
    (re.compile(r"^Plywood side lip"), re.compile(r"^(MPPT|Fan converter) cross-member"),
     "each cross-member is housed 9mm into a rebate in each side lip; the rebate is not modeled"),
    (re.compile(r"^Fan [AB] switch body"), re.compile(r"^EP access panel"),
     "the switch body sits in the fascia's fan switch window, behind its steel plate"),
    (re.compile(r"^Interior E-stop contact body"), re.compile(r"^EP access panel"),
     "the contact body sits in the fascia's routed E-stop window, behind its steel mounting plate"),
    (re.compile(r"^(Master pump switch|Main Disconnect|Inverter disconnect|PV Array Disconnect).* body"), re.compile(r"^EP access panel"),
     "the switch's body sits in its own drilled hole in the fascia"),
    (re.compile(r"^Battery \d strap 1in$"), re.compile(r"^EP plywood backing panel"),
     "the strap lies in a 2mm groove cut across the EP backboard's back and passes through its slots; the groove is not modeled"),
    (re.compile(r"^Cam latch 1619A74 shank"), re.compile(r"^Fixed left ply"),
     "the 1619A74 quarter-turn cam latch mounts through its hole in the fixed left ply (body one side, cam the other)"),
]


def _ply_evidence(P, S, bite):
    """Offline stand-in for the face test: a vertex of one part inside the other's box, or one box spanning the
    other across two axes."""
    def inside(p, g):
        return all(g["mn"][i] + bite < p[i] < g["mx"][i] - bite for i in range(3))
    if any(inside(p, P) for p in S.get("pts", ())) or any(inside(p, S) for p in P.get("pts", ())):
        return True
    for A, B in ((P, S), (S, P)):
        if sum(A["mn"][i] <= B["mn"][i] and B["mx"][i] <= A["mx"][i] for i in range(3)) >= 2:
            return True
    return False


def ply_pass(data, bite=1.0):
    data = [g for g in data if g["p"] != "Cantilever Types" and not g["n"].startswith("Type ")]
    plies = [g for g in data if _is_ply(g["n"]) and not any(k in g["n"].lower() for k in _NONSOLID_KEYS)]
    others = [g for g in data if not is_fastener(g["n"])
              and not (classify(g["n"])[0] == "pipe" and "clip" not in g["n"].lower())
              and not any(k in g["n"].lower() for k in _NONSOLID_KEYS + _PLY_NOT_OBSTACLE)]
    cands, seen = [], set()
    for P in plies:
        for S in others:
            if S is P or S["n"] == P["n"]:
                continue
            if any(rs.search(S["n"]) and rp.search(P["n"]) for rs, rp, _ in _PLY_SANCTIONED):
                continue
            if any(S["n"].startswith(v) and P["n"] == o for v, o in _VALVE_SEATED):
                continue
            if not overlap(P, S, bite) or _in_board_cutout(S, P):
                continue
            k = (P["n"], S["n"])
            if _OFFLINE is not None:            # every differing copy of a pair, so a listed one can't hide a deeper one
                k += (round(min(min(P["mx"][i], S["mx"][i]) - max(P["mn"][i], S["mn"][i]) for i in range(3)), 1),)
            if k in seen or (S["n"], P["n"]) in seen:
                continue
            if _OFFLINE is not None and not _ply_evidence(P, S, bite):
                continue
            seen.add(k)
            cands.append((P, S))
    real = _solid_overlap([[S["n"], S["mn"] + S["mx"], P["n"], P["mn"] + P["mx"]] for P, S in cands])
    out, known = [], []
    for (P, S), r in zip(cands, real):
        if r:
            depth = min(min(P["mx"][i], S["mx"][i]) - max(P["mn"][i], S["mn"][i]) for i in range(3))
            why = _offline_known(P["n"], S["n"], depth)
            known.append((P["n"], S["n"], depth, why)) if why else out.append((P, S))
    print(f"solids inside a plywood backing: {len(out)} (advisory)")
    _print_offline_known(known)
    for P, S in out:
        o = min(min(P["mx"][i], S["mx"][i]) - max(P["mn"][i], S["mn"][i]) for i in range(3))
        c = [round((max(P["mn"][i], S["mn"][i]) + min(P["mx"][i], S["mx"][i])) / 2) for i in range(3)]
        print(f"  PLY   {P['n']:44.44s}")
        print(f"    x  {S['n']:44.44s} ({S['p']})  {o:.1f}mm deep near ({c[0]},{c[1]},{c[2]})")
    return len(out)


def _readability(which):
    """Run the seam-readability passes against the live model (READ-ONLY query)."""
    payload = _dump(RUBY)
    title = payload.get("title", "?")
    data = payload["g"]
    print(f"model={title}  leaves={len(data)}")
    n = 0
    if which in ("solids", "all"):
        n += solids_pass(data, scenes=payload.get("scenes"))
    if which in ("pipes", "all"):
        n += pipes_pass(data)
    if which in ("bolts", "all"):
        n += bolts_pass(data)
    return 0 if n == 0 else 0   # advisory only — never a nonzero (non-gating) exit


if __name__ == "__main__":
    if "--offline" in sys.argv:
        i = sys.argv.index("--offline")
        if i + 1 >= len(sys.argv):
            sys.exit("usage: check_interference.py --offline <model|path.rb> [--no-regen] [--solids|--pipes|--bolts|--seams|--write]")
        if "--write" in sys.argv:
            import subprocess
            branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, cwd=_ROOT_DIR).stdout.strip()
            if branch != OFFLINE_BRANCH or sys.argv[i + 1] != "construction" or "--no-regen" in sys.argv:
                sys.exit(f"--offline --write: only `--offline construction --write`, freshly regenerated, on `{OFFLINE_BRANCH}` "
                         f"(this is `{branch}`): elsewhere the committed report attests the LIVE model")
        _OFFLINE = _load_offline(sys.argv[i + 1], regen="--no-regen" not in sys.argv)
    if "--solids" in sys.argv:
        sys.exit(_readability("solids"))
    if "--pipes" in sys.argv:
        sys.exit(_readability("pipes"))
    if "--bolts" in sys.argv:
        sys.exit(_readability("bolts"))
    if "--readability" in sys.argv or "--seams" in sys.argv:
        sys.exit(_readability("all"))
    if "--write" in sys.argv:
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main()
            print("\n── grip-bolt orientation/grip audit (--bolts, advisory) ──")
            bolts_pass(_dump(RUBY)["g"])
        sys.stdout.write(buf.getvalue())
        header = f"routing-sources-sha: {routing_sources_sha(_ROOT_DIR)}\n"
        if _OFFLINE is not None:
            header += OFFLINE_SOURCE + "\n"
        with open(REPORT_PATH, "w") as fh:
            fh.write(header + buf.getvalue())
        print(f"\n(written to {os.path.relpath(REPORT_PATH)})")
        sys.exit(rc)
    sys.exit(main())
