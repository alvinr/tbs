# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""sheets.py — draws one system's sheets from its definition, and sets them beside today's.

    python sheets.py disc --out DIR [--only 1,3] [--compare]

A system is a <name>_sheets.py with SHEETS = {png name: function returning a Sheet} and GENERATOR, the script (or scripts) that
draws today's version. Prints every label fault. --compare also runs that script without letting it save, lists the text on
today's sheets that the new ones lack, and writes DIR/<name>.html with today's committed PNG beside each new sheet.
"""
import argparse
import html
import importlib
import os
import re
import runpy
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "..", "generators")
ASSETS = os.path.join(HERE, "..", "..", "docs", "assets")
sys.path[:0] = [os.path.join(HERE, "..", "models"), GEN]


def words(fig):
    """Every string on a figure."""
    import matplotlib.text as mt
    import tbs_drawing as td
    out = []
    for q in fig.findobj():
        if isinstance(q, td._NotesBlock):
            out += [n for n in q.notes if n.strip()]
        elif isinstance(q, mt.Text) and q.get_visible() and q.get_text().strip():
            out.append(q.get_text())
    return out


def draw(job):
    name, png, out = job
    t0 = time.time()
    s = importlib.import_module(name + "_sheets").SHEETS[png]()
    bad = s.save(os.path.join(out, png))
    return png, time.time() - t0, bad, words(s.fig)


def today(script):
    """{png name: strings} of the sheets a generator draws; nothing is written."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    got = {}
    Figure.savefig = lambda fig, path, *a, **k: got.__setitem__(os.path.basename(str(path)), words(fig))
    sys.argv = [script]
    stdout, sys.stdout = sys.stdout, open(os.devnull, "w")
    try:
        runpy.run_path(os.path.join(GEN, script), run_name="__main__")
    finally:
        sys.stdout = stdout
    return got


flat = lambda q: re.sub(r"\s+", " ", re.sub(r"^NOTE ", "", q)).strip()
tokens = lambda q: set(re.findall(r"[\wØ°½¼¾⅛⅜.×/#-]*[\w°½¼¾⅛⅜]", flat(q)))


def missing(old, new):
    """[(words, string)] of today's text that the new sheet does not have."""
    whole, have, out = " ".join(map(flat, new)), set().union(*map(tokens, new)), []
    for q in old:
        gone = set() if flat(q) in whole else tokens(q) - have
        if gone:
            out.append((sorted(gone), flat(q)))
    return out


def page(name, rows, out):
    esc, h = html.escape, []
    for k, (png, lack) in enumerate(rows):
        cells = "".join(f'<figure><figcaption>{c}</figcaption><a href="{p}"><img loading="lazy" src="{p}"></a></figure>' if os.path.exists(p) else f"<figure><figcaption>{c}: none</figcaption></figure>"
                        for c, p in (("Today", os.path.abspath(os.path.join(ASSETS, png))), ("Generated from the definition", os.path.abspath(os.path.join(out, png)))))
        note = "".join(f"<li>{esc(', '.join(w))} <small>{esc(q[:160])}</small></li>" for w, q in lack)
        h.append(f'<h2 id="s{k}">{png[:-4]}</h2><div class="p">{cells}</div>' + (f"<details><summary>Words on today's sheet that are not on the new one ({len(lack)})</summary><ul>{note}</ul></details>" if lack else ""))
    nav = "".join(f'<a href="#s{k}">{esc(re.sub(r".*sheet", "", p[:-4]))}</a>' for k, (p, _) in enumerate(rows))
    style = "body{font:15px system-ui;margin:16px}nav a{margin-right:10px}.p{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}figure{margin:0}img{width:100%;border:1px solid #bbb}h2{margin:28px 0 6px}"
    path = os.path.join(out, name + ".html")
    open(path, "w", encoding="utf-8").write(f"<!doctype html><meta charset='utf-8'><title>{name} sheets</title><style>{style}</style><h1>{name}: today and generated</h1><p>Click a sheet for full size.</p><nav>{nav}</nav>" + "".join(h))
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="parts of the PNG names, comma separated; a number means that sheet")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mod = importlib.import_module(a.system + "_sheets")
    pick = [f"sheet{q}." if q.isdigit() else q for q in a.only.split(",") if q]
    todo = [p for p in mod.SHEETS if not pick or any(q in p for q in pick)]
    scripts = [mod.GENERATOR] if isinstance(mod.GENERATOR, str) else mod.GENERATOR
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=1) as pool:
        old = [pool.submit(today, q) for q in scripts] if a.compare else []
        rows, new = [], {}
        for png, dt, bad, said in pool.map(draw, [(a.system, p, a.out) for p in todo]):
            new[png] = said
            print(f"{png}  {dt:.0f}s  {len(bad)} label faults")
            for q in bad:
                print("   ", q)
        was = {k: v for f in old for k, v in f.result().items()}
    if a.compare:
        for png in todo:
            lack = missing(was.get(png, []), new[png])
            rows.append((png, lack))
            print(f"{png}: {len(was.get(png, []))} strings today, {len(lack)} with words the new sheet lacks")
            for w, q in lack:
                print("   ", w, "|", q[:140])
        print(page(a.system, rows, a.out))


if __name__ == "__main__":
    main()
