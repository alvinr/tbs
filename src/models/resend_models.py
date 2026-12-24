#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Automated re-send of the SketchUp models — the ONE scripted .skp writer.

For each model, in focus-first order: open its .skp → confirm it is the active, unmodified doc → `--save --send`
(the generator's own send_model() title guard) → post-checks → model.save → Sketchfab push → manifest hash →
close. Stops at the first problem; never commits (commit the listed .skp + dependencies.yml afterwards).

    python3 src/models/resend_models.py --stale            # every model manifest.py --check flags
    python3 src/models/resend_models.py walkway water      # just these
    python3 src/models/resend_models.py --stale --dry-run  # print the plan, touch nothing
    python3 src/models/resend_models.py --push-only a b    # upload the SAVED .skp as-is: open → push → close
    flags: --no-push (skip Sketchfab)  --close (close each doc after it's pushed; default leaves them open)

SET-UP (once): close every SketchUp doc, then File > New — that blank doc is the ANCHOR that keeps a doc active
between models. Don't use SketchUp while this runs (it brings SketchUp to the front to move focus). By default every
re-sent doc stays OPEN (the next one opens while it is still active): a close hands focus on only some of the time,
and with no active doc the next open would crash SketchUp. Close them yourself afterwards.

Why it is shaped this way (SketchUp 26, macOS — 2026-12-14 PoC):
- open_file only takes focus once SketchUp is the frontmost app → `osascript … activate` after each open/close.
- switching to an ALREADY-open doc is unreliable → a target that is already open aborts the run.
- open_file while NO doc is active crashed SketchUp → the anchor doc, and a hard check before every open.
- export works only on the ACTIVE doc (push_sketchfab guards that) → every step re-asserts the active title.
- the first eval after an activate often drops the socket → a retried ping after each activate; a save/close
  whose reply was lost is judged by re-reading the state, never re-sent blindly.
- the old single-writer rule existed because two writers hit the same file; this script is the only writer, and
  it refuses a target with unsaved changes (someone else's work).
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src", "generators"))
from sketchup_client import SketchupError, send_ruby, sketchfab_enabled  # noqa: E402
import deps  # noqa: E402 — dependencies.yml registry

ORDER = ["film-plane-mechanism", "walkway", "lighttrap", "water", "ibc-stack", "electrical", "spraybar",
         "mini-tbs", "pinhole-disc-holder", "construction", "overview"]          # focus models first, aggregators last
POST = {"construction": [["src/models/check_interference.py", "--write"]],
        "film-plane-mechanism": [["src/models/check_film_plane_motion.py"]]}
ADVISORY = {"src/models/check_film_plane_motion.py"}                            # report, don't stop (frame × far-wall pairs at the parked pose)
NO_REGRESS = {"src/models/check_interference.py": "src/models/interference-report.txt"}   # stop only if a count got WORSE
LOST = "closed the connection with no response"


class Abort(RuntimeError):
    pass


def say(msg):
    print(msg, flush=True)


def query(code, timeout=60.0, tries=4):
    """A READ-ONLY eval, retried across dropped connections."""
    for k in range(tries):
        try:
            return send_ruby(code, timeout=timeout).strip().strip('"')
        except SketchupError as e:
            if LOST not in str(e) and "Could not connect" not in str(e) or k == tries - 1:
                raise
            time.sleep(1.5)


def act(code, timeout=300.0):
    """A MUTATING eval, sent once. Returns None if the reply was lost (the caller re-reads the state)."""
    try:
        return send_ruby(code, timeout=timeout).strip().strip('"')
    except SketchupError as e:
        if LOST in str(e):
            return None
        raise


def running_app():
    """The .app bundle of the SketchUp that is RUNNING — with several versions installed (2026 + 2027) a bare
    `tell application "SketchUp"` can wake the wrong one."""
    out = subprocess.run(["pgrep", "-fl", "SketchUp.app/Contents/MacOS/SketchUp$"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        path = line.split(" ", 1)[1] if " " in line else ""
        if path.endswith("SketchUp.app/Contents/MacOS/SketchUp"):
            return path[: -len("/Contents/MacOS/SketchUp")]
    raise Abort("SketchUp is not running")


def front():
    """Bring the running SketchUp to the front (moves focus to the newest/next window), then absorb the dropped reply."""
    subprocess.run(["open", "-a", running_app()], check=True, capture_output=True)
    time.sleep(1.0)
    query("1")


def active():
    """(title, path, modified) of the active doc, or None when no doc is active."""
    r = query('m = Sketchup.active_model; m ? [m.title, m.path, m.modified?].join("|") : "NONE"')
    if r == "NONE":
        return None
    t, p, mod = r.split("|")
    return t, p, mod == "true"


def wait_active(name, secs=120):
    end = time.time() + secs
    while time.time() < end:
        a = active()
        if a and a[0] == name:
            return a
        time.sleep(1.0)
    raise Abort(f"'{name}' never became the active doc (is it already open in another window? close it and re-run)")


def skp(name):
    return os.path.join(ROOT, "models", f"{name}.skp")


def _counts(text):
    """The `name=N` summary counts of an interference report (the allowlisted extras after a comma are dropped)."""
    import re
    out = {k.strip(): int(v) for k, v in re.findall(r"^([a-z][^=\n]*?)=(\d+)", text, re.M)}
    m = re.search(r"\binterferences=(\d+)", text)
    if m:
        out["interferences"] = int(m.group(1))
    return out


def no_regress(cmd, report):
    """Run a checker that rewrites `report`; stop only if any summary count rose vs the COMMITTED report
    (pre-existing findings are tracked separately — a re-send must not add new ones)."""
    old = subprocess.run(["git", "show", f"HEAD:{report}"], cwd=ROOT, capture_output=True, text=True).stdout
    run(cmd, advisory=True)
    new = open(os.path.join(ROOT, report), encoding="utf-8").read()
    before, after = _counts(old), _counts(new)
    worse = [f"{k} {before.get(k, 0)}→{v}" for k, v in after.items() if v > before.get(k, 0) and k not in ("pipes", "solids")]
    if worse:
        raise Abort(f"{report}: new findings vs the committed report — {', '.join(worse)}")
    say(f"      no new findings vs the committed report")


def run(cmd, advisory=False):
    p = subprocess.run([sys.executable] + cmd, cwd=ROOT, capture_output=True, text=True)
    tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-3:])
    say("      " + tail.replace("\n", "\n      "))
    if p.returncode and not advisory:
        raise Abort(f"{' '.join(cmd)} failed (exit {p.returncode})")


def preflight(names):
    a = active()
    if a is None:
        raise Abort("no SketchUp doc is active — open a blank doc (File > New) as the anchor first")
    if a[0] in names:
        raise Abort(f"'{a[0]}' (a target) is the active doc — close it, leave only a blank anchor doc, re-run")
    for n in names:
        if not os.path.exists(skp(n)):
            raise Abort(f"{skp(n)} does not exist")
    return a


def park_backup(name):
    """SketchUp's own backup (`<name>~.skp`, or `<name>.skb` from SketchUp 2027; git-ignored, rewritten on every save)
    makes it ask on open whether to use the 'newer' copy — a modal prompt that stalls the run. Move it aside (never
    delete) before opening."""
    import shutil, tempfile
    for bak, ext in ((os.path.join(ROOT, "models", f"{name}~.skp"), "skp"), (os.path.join(ROOT, "models", f"{name}.skb"), "skb")):
        if os.path.exists(bak):
            dst = os.path.join(tempfile.gettempdir(), "tbs-skp-backups")
            os.makedirs(dst, exist_ok=True)
            shutil.move(bak, os.path.join(dst, f"{name}~{int(time.time())}.{ext}"))


def resend(name, push=True, keep_open=False, done=None, push_only=False):
    entry = deps.ENTRIES[name]
    say(f"── {name}")
    park_backup(name)
    if active() is None:
        raise Abort("no active doc before open (would crash SketchUp) — the anchor was closed?")
    st = act(f"Sketchup.open_file({skp(name)!r}, with_status: true)")
    if st not in (None, "0", "1"):
        raise Abort(f"open_file({name}) returned {st}")
    front()
    _, _, mod = wait_active(name)
    if mod:
        raise Abort(f"'{name}' opened with unsaved changes — not mine to overwrite")
    say("   open ✓")
    if push_only:
        run(["src/models/push_sketchfab.py", name])
        if done is not None:
            done.append(name)
    else:
        _rebuild(name, entry, push, done)
    if keep_open:
        say("   left open")
        return
    _close(name)


def _rebuild(name, entry, push, done):
    run([entry["script"], "--save", "--send"])
    for cmd in POST.get(name, []):
        if cmd[0] in NO_REGRESS:
            no_regress(cmd, NO_REGRESS[cmd[0]])
        else:
            run(cmd, advisory=cmd[0] in ADVISORY)
    r = act(f'm = Sketchup.active_model; raise "active is #{{m.title}}" unless m.title == {name!r}; m.save ? "ok" : "fail"')
    a = active()
    if r == "fail" or not a or a[0] != name or a[2]:
        raise Abort(f"save of '{name}' did not take (reply {r!r}, state {a})")
    say("   saved ✓")
    if push:
        run(["src/models/push_sketchfab.py", name])
    run(["src/generators/manifest.py", "--update", name])
    if done is not None:
        done.append(name)                                   # saved + pushed + hashed — the close is housekeeping


def _close(name):
    front()
    wait_active(name, secs=20)
    act(f'm = Sketchup.active_model; raise "active is #{{m.title}}" unless m.title == {name!r}; '
        f'raise "unsaved" if m.modified?; m.close(false); "closed"')
    a = None
    for _ in range(5):                                      # a big model can take a few seconds to hand focus on
        front()
        a = active()
        if a is not None:
            break
        time.sleep(2.0)
    if a is None:
        raise Abort(f"closed '{name}' but no doc took focus — the next open would crash SketchUp; open a blank doc")
    if a[0] == name:
        raise Abort(f"'{name}' is still active after close")
    say(f"   closed ✓ (focus → {a[0] or 'untitled'})")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    push_only = "--push-only" in sys.argv
    push = "--no-push" not in sys.argv and sketchfab_enabled()
    if push_only and not push:
        sys.exit("--push-only: Sketchfab push is off here (--no-push, or tbs.sketchfab=off in this worktree)")
    if push_only:
        import manifest
        stale = sorted(set(args) & {n for n, _, _ in manifest.check()})
        if stale:
            sys.exit(f"--push-only: {stale} are stale vs source — re-send them first")
    if "--stale" in sys.argv:
        import manifest
        args += [n for n, _, _ in manifest.check()]
    models = {n for n, e in deps.ENTRIES.items() if e.get("kind") == "model"}
    bad = [a for a in args if a not in models]
    if bad or not args:
        sys.exit(f"usage: resend_models.py [--stale] [model ...]; unknown: {bad}; known: {sorted(models)}")
    names = sorted(set(args), key=lambda n: ORDER.index(n) if n in ORDER else len(ORDER))
    say("plan: " + " → ".join(names) + ("" if push else "  (no Sketchfab push)"))
    if "--dry-run" in sys.argv:
        return
    done = []
    try:
        anchor = preflight(names)
        say(f"anchor doc: '{anchor[0] or 'untitled'}'")
        for i, n in enumerate(names):                       # the LAST model stays open: never end a run with no active doc
            resend(n, push=push, keep_open="--close" not in sys.argv or i == len(names) - 1, done=done,
                   push_only=push_only)
    except (Abort, SketchupError) as e:
        say(f"\n✗ STOPPED: {e}")
    say(f"\ndone ({len(done)}/{len(names)}): {', '.join(done) or '-'}")
    if done and not push_only:
        say("commit: git add " + " ".join(f"models/{n}.skp" for n in done) + " src/generators/dependencies.yml"
            + (" src/models/interference-report.txt" if "construction" in done else ""))
    sys.exit(0 if len(done) == len(names) else 1)


if __name__ == "__main__":
    main()
