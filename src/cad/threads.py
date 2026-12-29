# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""threads.py — the threads on bought parts that are no catalog fastener: rod ends, spindles, weld studs, pump ports, valve ends.

A row names the part, the thread and the diameter of the round face that carries it on the solid. The drawing finds that face,
so the thread follows the part into any pose. A name that sounds threaded and has no row here is a fault on every sheet that cuts it.
"""
import re

IN = 25.4
UNC = {"1/4in": (6.35, IN / 20), "5/16in": (7.94, IN / 18), "3/8in": (9.53, IN / 16), "#8-32": (4.17, IN / 32)}
METRIC = {4: 0.7, 5: 0.8, 6: 1.0, 8: 1.25, 10: 1.5, 12: 1.75}

ROWS = [                                                      # (name, diameter mm, pitch mm, cut in a hole, diameter of the round face)
    (r"^Rod end 6960T25", 12.7, IN / 20, False, 12.7),
    (r"^Half-circle jet", 4.83, IN / 32, False, 4.8),
    (r"^Toggle clamp spindle M4", 4, METRIC[4], False, 4),
    (r"^Ball stud M10", 10, METRIC[10], False, 10),
    (r"^Encased ceramic magnet", 6, METRIC[6], False, 6),
    (r"^Two-arm knob M6", 6, METRIC[6], True, 6),
    (r"^Press-fit nut M6", 6, METRIC[6], True, 5),
    (r"male adapter thread$|^(Pump|ACC-).* port$|hose cap elbow$", 21.34, IN / 14, False, 21.3),
    (r"port bushing \(2in MNPT|(in|out)let reducer$", 21.34, IN / 14, True, 21.3),
    (r"bushing \(2in MNPT", 21.34, IN / 14, True, 21.3),
    (r"bushing \(2in MNPT", 60.3, IN / 11.5, False, 60.3),
    (r"terminal post \(1/4in\)", *UNC["1/4in"], False, 6.4),
    (r"^Battery [+-] post stud", 8, METRIC[8], False, 8),
]
NONE = [                                                      # sounds threaded, and is not: why
    (r"washer|sleeve|cap \(neoprene\)|handle|boot|seal", "no thread of its own"),
    (r"\bnuts?\b(?<!Press-fit nut)", "hex nuts stay whole; tee-nuts are drawn with their screw"),
    (r"screw: |tapped M12", "a catalog fastener, or the hole one goes in: drawn with the joint"),
    (r"->", "a cable or pipe run named after its ends"),
    (r"cable gland|bulkhead body|adapter ([+-]X |hex )?socket|post bolt M8", "drawn as its outer block; the thread inside it can't be seen"),
    (r"^Filter F\d (in|out) port", "the housing's port has its thread inside; drawn as a plain stub"),
    (r"X-port box|bulkhead flange|stud cover|charge fuse|\) elbow$", "named after what it serves"),
    (r"^Jaw end|^Turnbuckle body", "the stay's sheet is signed off without it: on the owner's list"),
]
SOUNDS = re.compile(r"\bscrews?\b|\bbolts?\b|\bM\d|\bstud|shank|spindle|thread|NPT|\bport\b|\bjaw\b|turnbuckle|male adapter|bulkhead|gland|\bposts?\b.*(1/4|3/8|5/16)|hood rod", re.I)


def of(name):
    """→ [(diameter, pitch, in a hole, diameter of its face)] for a part, or None where its name sounds threaded and no row says so."""
    got = [tuple(row) for q, *row in ROWS if re.search(q, name)]
    if not got and (m := re.search(r"(?:stud|[Rr]od) M(\d+)$", re.sub(r"[ #]+\d*$", "", name))):
        d = int(m.group(1))
        got = [(d, METRIC[d], False, d)]
    if not got and (m := re.search(r"stud (\d/\d+in)$", name)):
        got = [(*UNC[m.group(1)], False, UNC[m.group(1)][0])]
    if got or not SOUNDS.search(name) or any(re.search(q, name) for q, _ in NONE):
        return got
    return None
