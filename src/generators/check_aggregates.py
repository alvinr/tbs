# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_aggregates.py — every part a subsystem model draws is also in overview AND construction.

overview + construction are the whole-system models, assembled from the subsystem models' own builders. A builder
added to a subsystem goes into both by default (owner rule, 2026-12-23); leaving one out must be a deliberate,
listed exclusion here. The check regenerates each model's .rb (`--save`, no SketchUp) and compares the named LEAF
parts (groups that carry geometry), case-folded.

  python3 src/generators/check_aggregates.py          # report; exit 1 on any unlisted gap
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
import deps  # noqa: E402
from tbs_constants import C_LEN  # noqa: E402

AGGREGATES = ("overview", "construction")
SUBSYSTEMS = ("water", "walkway", "ibc-stack", "spraybar", "lighttrap", "electrical", "film-plane-mechanism",
              "pinhole-disc-holder")   # mini-tbs is TBS-002, a separate camera

# Not parts: each subsystem model's own context, displays and catalogues.
IGNORE = [
    (r"\(movement|movement display|\(-?\d+,-?\d+\)|\bmove(bl|br|tl|tr)\b|\br(bl|br|tl|tr)\b",
     "film-plane pose grid + movement displays"),
    (r"^film frame — (top|bottom|left|right) (upstand|in-plane)$", "film-plane tilt/swing demo plane (display)"),
    (r"^type |\(type ", "walkway Type catalogue (exemplars laid out beside the container)"),
    (r"\b(context|ghost|ref|reference|partial|scale)\b|^floor$|^pinhole wall$|^person |^cargo door leaf|"
     r"^chemistry bath|^film plane$|^film panel \(near-invisible|^left walkway \(removable\)$|^tray rim left \(cargo end\)$|"
     r"^pinhole aperture$",
     "a subsystem model's own context"),
    (r"^epdm seal (left|right|top|bottom l|bottom r)$",
     "lighttrap's full-width panel strips, erased by its own swing split (superseded design)"),
    (r"^stay (rod|clevis)|^turnbuckle", "transport stays: drawn only in lighttrap's swung transport pose, not fitted in operation"),
]
EXCLUDE = {
    "construction": [
        (r"^solar panel |^tilt frame |^pv cable ", "solar array — owner exclusion 2026-12-23"),
        (r"top cap flex jumper$|^cct c feed \(ep master sw", "construction splits the run across its build steps (renamed pieces)"),
        (r"^circuit [ab] \((exhaust|intake) fan\)|^circuit [ab] p-clip$", "construction draws the fan feeds as ov.fan_wiring conduit (by design)"),
    ],
    "overview": [],
}
_NAME = re.compile(r'^\s*(\w+)\.name = "((?:[^"\\]|\\.)*)"')
_GEO = re.compile(r"\.(add_face|add_circle|pushpull|add_line|add_edges|followme)\b")
_X = re.compile(r"\bx(\d{4,})\b")


def _rb(name):
    e = deps.ENTRIES[name]
    rb = next(o for o in e["outputs"] if o.endswith(".rb"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, e["script"]), "--save"], capture_output=True, cwd=ROOT, text=True)
    if r.returncode != 0:
        raise SystemExit(f"check_aggregates: '{name}' failed to --save:\n{r.stderr[-1500:]}")
    return open(os.path.join(ROOT, rb), encoding="utf-8").read()


def leaves(rb_text):
    """Case-folded names of the groups that carry their own geometry (the parts, not wrapper groups)."""
    lines, out = rb_text.split("\n"), set()
    for i, ln in enumerate(lines):
        m = _NAME.match(ln)
        if not m:
            continue
        for nxt in lines[i + 1:i + 8]:
            if "add_group" in nxt or "add_instance" in nxt:
                break
            if _GEO.search(nxt):
                out.add(re.sub(r"\s+", " ", m.group(2).replace('\\"', '"').lower()).strip())
                break
    return out


def _skip(name, rules):
    if any(int(x) > C_LEN for x in _X.findall(name)):        # catalogue exemplars stand beyond the container
        return True
    return any(re.search(p, name) for p, _ in rules)


def gaps():
    """[(subsystem, aggregate, part), …] — subsystem parts missing from an aggregate and not listed above."""
    have = {a: leaves(_rb(a)) for a in AGGREGATES}
    out = []
    for s in SUBSYSTEMS:
        for name in sorted(leaves(_rb(s))):
            for a in AGGREGATES:
                if name not in have[a] and not _skip(name, IGNORE + EXCLUDE[a]):
                    out.append((s, a, name))
    return out


def main():
    g = gaps()
    for s, a, n in g:
        print(f"  {s:22s} → missing from {a:12s}: {n}")
    print(f"{'✓' if not g else '✗'} {len(g)} subsystem part(s) missing from overview/construction")
    return 1 if g else 0


if __name__ == "__main__":
    sys.exit(main())
