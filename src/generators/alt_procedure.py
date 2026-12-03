# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""alt_procedure.py — generate the Alternative Process procedure (alternative-process.md §7) from the
Operating Manual plus a change file, so the two can never drift.

The manual is the single source of every operating step. `alt_process_changes.txt` holds ONLY the
Alternative Process differences, each anchored to an exact manual line. For each mirrored phase this
script copies the manual phase body, applies the changes, renumbers the steps with the A prefix, rewrites
references to mirrored steps to their A numbers, and writes the result between
`<!-- BEGIN altproc:<phase> -->` / `<!-- END altproc:<phase> -->` markers in alternative-process.md.

Anchors are compared as whole lines (a step's own number is ignored, so manual renumbering does not
break them). An anchor that no longer matches exactly one manual line is an error: the commit gate
(lint.py) fails until the change file is updated to the reworded manual.

  python3 src/generators/alt_procedure.py            # check (exit 1 on drift or a broken anchor)
  python3 src/generators/alt_procedure.py --inject   # regenerate the blocks
"""
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_DOCS = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "docs")
MANUAL = os.path.join(_DOCS, "operating-manual.md")
ALT = os.path.join(_DOCS, "alternative-process.md")
CHANGES = os.path.join(_HERE, "alt_process_changes.txt")

# (block key, the manual's phase heading) — the phases the Alternative Process mirrors in full.
PHASES = [
    ("phase0", "## 3. Phase 0 — Pre-Departure"),
    ("phase2", "## 5. Phase 2 — Loading the Image Plane"),
    ("phase4", "## 7. Phase 4 — Development"),
    ("topup", "## 8. Extended Deployment — On-Site Water Top-Up (optional)"),
    ("phase5", "## 9. Phase 5 — Cleanup and Close-Down"),
]

_STEP = re.compile(r"^- \[ \] (?:(TU\.\d+|\d+\.\d+\.\d+|[A-Z]\.\d+) — )?(.*)$")
_SUB = re.compile(r"^### (\d+\.\d+) (.*)$")
_REF = re.compile(r"(§?)\b(TU\.\d+|\d+\.\d+\.\d+|\d+\.\d+)\b")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")


class ChangeError(Exception):
    pass


def _key(line: str) -> str:
    """A line's identity for anchoring: a step loses its own number."""
    m = _STEP.match(line)
    return f"- [ ] {m.group(2)}" if m else line


def manual_ids() -> set:
    """Every step id and §subsection id the manual defines (references to anything else are left alone)."""
    ids = set()
    for line in open(MANUAL, encoding="utf-8").read().split("\n"):
        s, m = _STEP.match(line), _SUB.match(line)
        if s and s.group(1):
            ids.add(s.group(1))
        if m:
            ids.add("§" + m.group(1))
    return ids


def manual_phases() -> dict:
    lines = open(MANUAL, encoding="utf-8").read().split("\n")
    out = {}
    for key, heading in PHASES:
        if heading not in lines:
            raise ChangeError(f"manual phase heading not found: {heading!r}")
        i = lines.index(heading) + 1
        j = next((k for k in range(i, len(lines)) if lines[k].startswith("## ")), len(lines))
        body = lines[i:j]
        while body and body[-1].strip() in ("", "---"):
            body.pop()
        out[key] = body
    return out


def load_changes() -> dict:
    """Parse the change file: `== <phase>` selects a phase; `>> after|before|replace|delete: <anchor>`
    starts an op whose content runs to the next `>>`/`==` line. `;;` lines are comments."""
    ops, phase, cur = {}, None, None
    for raw in open(CHANGES, encoding="utf-8").read().split("\n"):
        if raw.startswith(";;"):
            continue
        if raw.startswith("== "):
            phase = raw[3:].strip()
            ops.setdefault(phase, [])
            cur = None
            continue
        if raw.startswith(">> "):
            if phase is None:
                raise ChangeError(f"op before any '== phase' line: {raw!r}")
            verb, _, anchor = raw[3:].partition(": ")
            if verb not in ("after", "before", "replace", "delete"):
                raise ChangeError(f"unknown op {verb!r}")
            cur = {"verb": verb, "anchor": anchor, "lines": []}
            ops[phase].append(cur)
            continue
        if cur is not None:
            cur["lines"].append(raw)
    for plist in ops.values():
        for op in plist:
            while op["lines"] and op["lines"][-1] == "":
                op["lines"].pop()
    return ops


def _apply(body: list, ops: list, phase: str) -> list:
    """Return [(line, source)] where source is 'manual' (rewrite refs) or 'alt' (written final)."""
    keyed = [_key(l) for l in body]
    plan = {}
    for op in ops:
        hits = [i for i, k in enumerate(keyed) if k == _key(op["anchor"])]
        if len(hits) != 1:
            raise ChangeError(f"[{phase}] anchor matches {len(hits)} manual lines (needs exactly 1): {op['anchor']!r}")
        plan.setdefault(hits[0], []).append(op)
    out = []
    for i, line in enumerate(body):
        here = plan.get(i, [])
        for op in here:
            if op["verb"] == "before":
                out += [(l, "alt") for l in op["lines"]]
        verbs = {op["verb"] for op in here}
        if "replace" in verbs:
            old = _STEP.match(line)
            carried = False
            for op in here:
                if op["verb"] != "replace":
                    continue
                for l in op["lines"]:
                    if old and old.group(1) and not carried and _STEP.match(l):
                        out.append((l, "alt", old.group(1)))   # the replacement step inherits the manual id
                        carried = True
                    else:
                        out.append((l, "alt"))
        elif "delete" not in verbs:
            out.append((line, "manual"))
        for op in here:
            if op["verb"] == "after":
                out += [(l, "alt") for l in op["lines"]]
    return out


def _number(phase: str, pairs: list) -> tuple:
    """Demote headings, give every numbered or unnumbered step its A number. Returns (lines, idmap)."""
    idmap, sub, n, out = {}, None, 0, []
    for item in pairs:
        line, src = item[0], item[1]
        inherited = item[2] if len(item) == 3 else None
        m = _SUB.match(line)
        if m:
            sub, n = m.group(1), 0
            idmap["§" + sub] = "A" + sub
            out.append((f"#### A{sub} {m.group(2)}", src))
            continue
        if line.startswith("#### ") and src == "manual":
            out.append((f"**{line[5:]}**", src))
            continue
        s = _STEP.match(line)
        if s and not (s.group(1) and re.match(r"^[A-Z]\.\d+$", s.group(1))):
            n += 1
            new = f"ATU.{n}" if phase == "topup" else f"A{sub}.{n}"
            if s.group(1) or inherited:
                idmap[s.group(1) or inherited] = new
            out.append((f"- [ ] {new} — {s.group(2)}", src, s.group(1)))
            continue
        out.append((line, src))
    return out, idmap


def build() -> dict:
    phases, changes = manual_phases(), load_changes()
    unknown = set(changes) - {k for k, _ in PHASES}
    if unknown:
        raise ChangeError(f"change file names unknown phase(s): {sorted(unknown)}")
    numbered, idmap = {}, {}
    for key, _ in PHASES:
        numbered[key], m = _number(key, _apply(phases[key], changes.get(key, []), key))
        idmap.update(m)

    known = manual_ids()

    def ref(mm):
        sect, ident = mm.group(1), mm.group(2)
        if ident.count(".") == 1 and not ident.startswith("TU."):
            if not sect or "§" + ident not in known:
                return mm.group(0)                # a bare x.y is a number; another report's § stays
            return idmap.get("§" + ident, f"Operating Manual §{ident}")
        if ident not in known:
            return mm.group(0)                    # not a manual step: another report's section
        return idmap.get(ident, f"Operating Manual §{ident}")

    def rewrite(text: str) -> str:
        """Rewrite manual references in plain text; links to other reports are left whole. An in-manual
        link becomes plain text when its target is mirrored here, else a link into the manual."""
        out, pos = [], 0
        for lk in _LINK.finditer(text):
            out.append(_REF.sub(ref, text[pos:lk.start()]))
            label, target = lk.group(1), lk.group(2)
            if target.startswith("#"):
                new = _REF.sub(ref, label)
                out.append(new if new.startswith("A") else f"[{new}](operating-manual.md{target})")
            else:
                out.append(lk.group(0))
            pos = lk.end()
        out.append(_REF.sub(ref, text[pos:]))
        return "".join(out).replace(" to Operating Manual §", " to §")

    blocks = {}
    for key, _ in PHASES:
        lines = []
        for item in numbered[key]:
            line, src = item[0], item[1]
            if src == "manual":
                if len(item) == 3:                         # a step: keep its new number, rewrite the text
                    head, _, text = line.partition(" — ")
                    line = f"{head} — {rewrite(text)}"
                elif not line.startswith("#### A"):
                    line = rewrite(line)
            lines.append(line)
        squashed = []
        for line in lines:
            if line == "" and (not squashed or squashed[-1] == ""):
                continue
            squashed.append(line)
        blocks[key] = "\n".join(squashed)
    return blocks


def _pat(key: str):
    return re.compile(r"(<!-- BEGIN altproc:" + key + r" -->\n)(.*?)(\n<!-- END altproc:" + key + r" -->)", re.DOTALL)


def run(write: bool) -> list:
    try:
        blocks = build()
    except ChangeError as e:
        return [str(e)]
    text = open(ALT, encoding="utf-8").read()
    errs = []
    for key, body in blocks.items():
        pat = _pat(key)
        if not pat.search(text):
            errs.append(f"alternative-process.md is missing the altproc:{key} block")
            continue
        if pat.search(text).group(2) != body:
            if write:
                text = pat.sub(lambda m, b=body: m.group(1) + b + m.group(3), text)
            else:
                errs.append(f"altproc:{key} is stale — run alt_procedure.py --inject")
    if write:
        open(ALT, "w", encoding="utf-8").write(text)
    return errs


if __name__ == "__main__":
    problems = run(write="--inject" in sys.argv)
    for p in problems:
        print("✗", p)
    if not problems:
        print("✓ Alternative Process procedure matches the Operating Manual + change file")
    sys.exit(1 if problems else 0)
