#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Drawing-label number check: runs a diagram generator with draw_dim_h / draw_dim_v / leader hooked (nothing is
saved) and reports
  • DECIMALS — a dimension or leader label printing a length to more than one decimal (use tbs_drawing.fmt_mm /
    fmt_dia / fmt_stock — whole mm or x.5 for fabricated sizes, the inch size for purchased stock);
  • SPAN — a dimension whose label disagrees with the length it is drawn across by more than 0.6mm (a typed number
    that has drifted from the geometry). Views drawn at a scale other than 1:1 legitimately differ, so SPAN is
    advisory; DECIMALS is the gate.
    python3 src/generators/check_dims.py src/generators/generate_x.py [...]   # report; exit 1 on DECIMALS
"""
import json
import os
import re
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_RUNNER = r'''
import sys, os, runpy, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.figure as mf, matplotlib.pyplot as plt
mf.Figure.savefig = lambda self, *a, **k: None
plt.savefig = lambda *a, **k: None
_SCRIPT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(_SCRIPT))
import tbs_drawing as td
recs = []
def site():
    fr = sys._getframe(2)
    while fr:
        fn = fr.f_code.co_filename
        if fn == _SCRIPT:
            return fr.f_lineno
        fr = fr.f_back
    return 0
oh, ov, ol = td.draw_dim_h, td.draw_dim_v, td.leader
def h(ax, x1, x2, y, label, *a, **k):
    recs.append(("dim", float(abs(x2 - x1)), str(label), site())); return oh(ax, x1, x2, y, label, *a, **k)
def v(ax, x, y1, y2, label, *a, **k):
    recs.append(("dim", float(abs(y2 - y1)), str(label), site())); return ov(ax, x, y1, y2, label, *a, **k)
def l(ax, x1, y1, x2, y2, label, *a, **k):
    recs.append(("leader", None, str(label), site())); return ol(ax, x1, y1, x2, y2, label, *a, **k)
td.draw_dim_h, td.draw_dim_v, td.leader = h, v, l
script = _SCRIPT; sys.argv = [script]
try:
    runpy.run_path(script, run_name="__main__")
except SystemExit:
    pass
print("@@RECS@@" + json.dumps(recs))
'''
_TWO_DEC = re.compile(r"(Ø)?(?<![\d.])(\d+\.\d{2,})\s*(mm|in\b|m\b|°|%|kg|N\b|kN|MPa|W\b|A\b|V\b|lb|ft|s\b|bar)?")
_FIRST_MM = re.compile(r"^\s*~?≈?\s*(\d+(?:\.\d)?)\s*mm\b")


def scan(script: str) -> tuple[list[str], list[str]]:
    """(decimals problems, span warnings) for one generator."""
    script = os.path.abspath(script)
    out = subprocess.run([sys.executable, "-c", _RUNNER, script], capture_output=True, text=True, cwd=_HERE, timeout=600)
    m = re.search(r"@@RECS@@(.*)$", out.stdout, re.M)
    if not m:
        return [f"{os.path.basename(script)}: could not run ({(out.stderr or out.stdout).strip().splitlines()[-1:]})"], []
    name = os.path.basename(script)
    dec, span = [], []
    for kind, length, label, line in json.loads(m.group(1)):
        if re.search(r"\b(DIN|ISO|ANSI|ASME)\b", label):
            continue                              # a standard's own dimension (e.g. the DIN 471 groove 2.65) keeps its precision
        for dia, num, unit in _TWO_DEC.findall(label):
            if dia:
                if float(num) < 3:                # optical sizes (the Ø2.15 pinhole) keep their precision
                    continue
            elif unit != "mm" and not (kind == "dim" and not unit):
                continue                          # inch stock, angles, loads, metres… are not mm lengths
            dec.append(f"{name}:{line} {kind} label {label!r} prints {num} — use fmt_mm / fmt_dia / fmt_stock")
            break
        if kind == "dim" and length is not None:
            f = _FIRST_MM.match(label)
            if f and abs(float(f.group(1)) - length) > 0.6:
                span.append(f"{name}:{line} dim {label!r} drawn across {length:.2f}")
    return dec, span


def check(scripts: list[str]) -> tuple[list[str], list[str]]:
    dec, span = [], []
    for s in scripts:
        d, w = scan(s)
        dec += d
        span += w
    return dec, span


if __name__ == "__main__":
    d, w = check(sys.argv[1:])
    for x in d:
        print("  ✗ " + x)
    for x in w:
        print("  ~ " + x)
    print(f"{len(d)} DECIMALS problem(s), {len(w)} SPAN warning(s)")
    sys.exit(1 if d else 0)
