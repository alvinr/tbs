# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""contact_rules.py — what may touch or pass through what: the names that tell a pipe, cable or fastener from a part, the parts of one
bought unit, and every intended contact with its reason. clash.py tests the solids by these lists; the old check_interference.py reads them too."""
import re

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


# ── pipes and cables ─────────────────────────────────────────────────────────
# Every straight pipe and cable is tested against the true shape of every part that is not a run itself. Nothing is left out by a word in its
# name except _RUN_NOT_A_PART (things with no material). Each intended contact is one line of _RUN_CONTACTS with its reason: "end" = allowed
# only where that straight begins or stops at the part, "thru" = anywhere along it.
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
    (r"^Inverter ground wire", r"^Cct E Inverter .* ground lug", "end", "its bare end sits in the lug's screw clamp"),
    (r"^Cct E (\+ feed|- return)", r"^Cct E Inverter .* battery terminal", "end", "its ferrule sits in the inverter's screw clamp"),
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
    (r"^IBC-\d dip tube \(tote side\)", r"^IBC-\d (draw|cap)", "thru", "made up into its bushing, with the flex jumper in it"),
    (r"^IBC-\d dip tube \(tote side\)", r"^IBC .*(bottle|top cap)", "thru", "the SketchUp models run it on down into the tote"),
    (r"^IBC-\d dip tube \(in the tote\)", r"^IBC(-\d dip tube| .* bottle)", "thru", "the dip tube hangs in its tote from its adapter"),
    (r"^Tray sump -> P-04", r"^Tray sump strainer", "end", "made up into the sump strainer"),
    (r"^Spray-bar supply hose", r"^Pole Handle", "end", "the hose starts at the spray bar's pole handle"),
]
_RUN_AWAITING = [   # real clashes found and not yet resolved: (run, part, decision). Printed on every run; delete a line with its fix.
]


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
    (r"^(Center Feed|Side Poly Manifold|Water in Manifold|Feed Hose|Nozzle Tail|Manifold )", "the spray manifold: barbs are pushed into the hose, the jets screw into its wall, the clamp grips the fold-back"),
    (r"^(Hub |Pivot |Drum lower bearing|LT Drum bottom stub)", "the pivot post, its bushings, bearings and socketed floor plate"),
    (r"^LT (Housing|Channel support strip|Handle stile|Rim-angle)", "the light-trap housing and drum: skins slotted and riveted to their strips"),
    (r"^IBC tote strap \d run", "one strap, drawn in straight lengths"),
    (r"^X\d .*(camlock adapter|dust cap)", "the dust cap closes over the camlock adapter"),
]
_PART_CONTACTS = [   # (part, part, reason): meant to touch or pass through
    (r"^IP65 cable gland", r"^IP65 enclosure", "screwed through the box: body outside, nut inside"),
    (r"^BV-05 trunk tee", r"^BV-05 trunk tee", "one bought tee"),
    (r"^Light hood ", r"^(Light hood tape|MPPT Controller|Fan [AB] converter|Cct E Inverter|EP access panel)", "on its tape, its edges against the unit's case; the screen against the back of the fascia"),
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


def _pair_reason(table, x, y):
    return next((why for a, b, why in table if (re.search(a, x) and re.search(b, y)) or (re.search(a, y) and re.search(b, x))), None)
