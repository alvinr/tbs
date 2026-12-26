# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""The live water.skp build, captured in-process for the 2D sheets (panel layout, spine views, IBC stacking)."""
import generate_corridor_water_panel as cwp

_W3D = None


def water_3d():
    """The live water.skp build, captured in-process: every named pipe run's waypoints, every
    flex jumper's end points, every in-line check / ball valve's center (3D mm, keyed "CV-2", "BV-01"),
    every P-clip on a standoff block (name, cx, cz, block face Yd, pipe Yd, vertical), and each run's color.  The 2D sheets read
    routes from here so they can't drift from the model."""
    global _W3D
    if _W3D is None:
        import tbs_draw as d
        runs, flex, checks, clips, colors = {}, [], {}, [], {}
        o_run, o_flex, o_cyl, o_clip, o_pvc = d.ruby_pipe_run, d.ruby_flex_run, d.ruby_cylinder, cwp.clip_on_block, cwp.pvc_run

        def run(name, wps, r, *a, **k):
            runs.setdefault(name, [tuple(map(float, q)) for q in wps])
            colors.setdefault(name, k.get("color", a[0] if a else None))
            return o_run(name, wps, r, *a, **k)

        def pvc(name, wps, r, *a, **k):                      # the whole line, before it is split at its 45° elbows
            runs.setdefault(name, [tuple(map(float, q)) for q in wps])
            return o_pvc(name, wps, r, *a, **k)

        def fl(name, wps, r, *a, **k):
            flex.append((name, [tuple(map(float, q)) for q in wps]))
            return o_flex(name, wps, r, *a, **k)

        def cyl(name, cx, cy, cz, rad, h, *a, **k):
            if (name.startswith(("CV-", "BV-")) or "one-way valve" in name) and "handle" not in name and "union nut" not in name:
                ax_ = k.get("axis", "z")
                c = [cx, cy, cz]
                c["xyz".index(ax_)] += h / 2
                checks["CV-1" if "one-way valve" in name else name.split(" ")[0]] = tuple(map(float, c))
            return o_cyl(name, cx, cy, cz, rad, h, *a, **k)

        def clip(nm, cx, cz, face_y, pipe_y, vertical, *a, **k):
            clips.append((nm, float(cx), float(cz), float(face_y), float(pipe_y), vertical))
            return o_clip(nm, cx, cz, face_y, pipe_y, vertical, *a, **k)

        d.ruby_pipe_run, d.ruby_flex_run, d.ruby_cylinder, cwp.clip_on_block, cwp.pvc_run = run, fl, cyl, clip, pvc
        try:
            import generate_pinhole_water_panel as pw
            ruby = pw.build()
        finally:
            d.ruby_pipe_run, d.ruby_flex_run, d.ruby_cylinder, cwp.clip_on_block, cwp.pvc_run = o_run, o_flex, o_cyl, o_clip, o_pvc
        runs = {n: w for n, w in runs.items() if f'grp.name = "{n}"' in ruby}    # emitted runs only
        _W3D = {"runs": runs, "flex": flex, "checks": checks, "clips": clips, "colors": colors}
    return _W3D
