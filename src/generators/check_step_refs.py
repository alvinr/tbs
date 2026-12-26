# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_step_refs.py — a reference to an Operating Manual step still points at the step it was written for.

step_refs.json records, per file, the text of every manual step it refers to. When steps are renumbered, a reference left
behind lands on another step's text and the check fails, naming the number the old step has now.

  python3 src/generators/check_step_refs.py                   # check (exit 1 on a wrong or unread reference)
  python3 src/generators/check_step_refs.py --list            # every reference beside what its step says
  python3 src/generators/check_step_refs.py --read FILE ...   # record these files' references, once each has been read and is right
"""
import glob
import json
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(_HERE))
MANUAL = "docs/operating-manual.md"
LOCK = os.path.join(_HERE, "step_refs.json")
SKIP = {"docs/alternative-process.md", "docs/TODO.md", "docs/editorial-review-todo.md", "src/generators/check_step_refs.py"}   # generated, or dated records

_STEP = re.compile(r"^- \[ \] ((?:\d+\.\d+|TU)\.\d+) — (.*)$")
_REF = re.compile(r"(?<![\d.A-Za-z$])((?:\d\.\d{1,2}|TU)\.\d{1,2})(?![\d.]*\d)")
_ABOUT = re.compile(r"operating manual|\bmanual\b|\bsteps? \d", re.I)
_OTHER = re.compile(r"Sensitizer Trials[^.;)]*$")


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read().split("\n")


def _plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<!--.*?-->|[*`]|\((?:§|TU|\d)[^)]*\)|§?\d\.\d+\.\d+", "", text)).strip()


def steps():
    return {m[1]: _plain(m[2]) for m in map(_STEP.match, _read(MANUAL)) if m}


def refs(known):
    """{file: {step: [line numbers]}}"""
    files = [MANUAL] + [os.path.relpath(p, ROOT) for q in ("docs/*.md", "src/*/*.py", "src/*/*.txt") for p in sorted(glob.glob(os.path.join(ROOT, q)))]
    out = {}
    for path in dict.fromkeys(files):
        if path in SKIP:
            continue
        for n, line in enumerate(_read(path), 1):
            if path == MANUAL:
                m = _STEP.match(line)
                line = m[2] if m else line
            elif not _ABOUT.search(line):
                continue
            for m in _REF.finditer(line):
                if m[1] in known and not _OTHER.search(line[:m.start()]):
                    out.setdefault(path, {}).setdefault(m[1], []).append(n)
    return out


def problems():
    known = steps()
    now = refs(known)
    lock = json.load(open(LOCK, encoding="utf-8")) if os.path.exists(LOCK) else {}
    where = {}
    for k, v in known.items():
        where.setdefault(v, []).append(k)
    bad = []
    for path, found in now.items():
        for step, lines in found.items():
            was, at = lock.get(path, {}).get(step), f"{path}:{lines[0]}"
            if was is None:
                bad.append(f"{at} refers to step {step}, not read yet: it says “{known[step][:70]}”")
            elif was != known[step]:
                moved = f"that step is now {' / '.join(where[was])}" if was in where else "that step was reworded or removed"
                bad.append(f"{at} refers to step {step} for “{was[:60]}”; {moved}, and {step} says “{known[step][:60]}”")
    return bad


def main():
    known = steps()
    if "--list" in sys.argv:
        for path, found in refs(known).items():
            for step, lines in found.items():
                print(f"{path}:{','.join(map(str, lines))}  {step}  {known[step][:90]}")
        return 0
    if "--read" in sys.argv:
        lock = json.load(open(LOCK, encoding="utf-8")) if os.path.exists(LOCK) else {}
        now = refs(known)
        for path in sys.argv[sys.argv.index("--read") + 1:]:
            lock[path] = {s: known[s] for s in sorted(now.get(path, {}))}
            print(f"{path}: {len(lock[path])} step reference(s) recorded")
        with open(LOCK, "w", encoding="utf-8") as f:
            json.dump({k: v for k, v in sorted(lock.items()) if v}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        return 0
    bad = problems()
    print("\n".join(bad) if bad else "✓ every manual step reference points at the step it was written for")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
