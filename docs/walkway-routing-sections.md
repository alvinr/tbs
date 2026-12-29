<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Right Walkway — Pipe Routing Sections

The corridor plumbing threads a tight zone at the IBC end of the container, where the
**right walkway**, the **processing tray**, the **IBC restraint frame** and the **pump
column** all compete for space. The four lines that connect the plumbing corridor to the
pinhole‑wall filter skid — P‑02 → ACC‑02 (recycle spray), the Blue supply trunk → TAP‑01 and the
spray valves, the DV‑02 waste → IBC‑4, and the filtered return SV‑01 → DV‑01 — run together as a
flat **ribbon** in the dead space **under the right‑walkway grate**, in the clear channel between
the two walkway long beams. These **cross‑sections** walk from the pinhole wall across to the
plumbing corridor, so the routing envelope at each depth, and where the ribbon shares space with
structure, are visible.

These sections are the companion to the [Plumbing](plumbing-report.md) report; the pipe
positions are read off the 3D water model (`water.skp`) and drawn 1:1.

## 1. How to Read These

The five sections **B‑B through F‑F** are **longitudinal along the walkway**
(down the length of the container), cut at increasing depth — so together they scan
from the pinhole wall across to the plumbing corridor. (Sections
**G‑G / H‑H** below add the tray‑slope views.)

| Section | Cut (Yd) | What it shows |
|--------|---------|---------------|
| **B‑B** | ≈ 62 (near end) | the four ribbon lanes in the channel between the long beams, near their pinhole‑wall end |
| **C‑C** | ≈ 450 (mid‑tray) | the ribbon passing above the tray, under the grate — a sanctioned pass over the exclusion zone |
| **D‑D** | ≈ 1066 (near cantilever) | the ribbon stepping *over* the cantilever arm under its cover plate, and the foot under the tray |
| **E‑E** | corridor pump‑column bay | a faithful X–Z *elevation* of the whole corridor plumbing — every real pipe run, projected from the 3D model (captured live, so it can't drift) |
| **F‑F** | ≈ 1286 (far cantilever) | the far cantilever, mirroring D‑D (no line crosses it) |

## 2. Section B‑B — Near End of the Ribbon

![TBS-001 — Walkway Routing Section B-B: near-end ribbon under the right walkway](assets/walkway-sections-sheet1.png)

Cut near the **pinhole‑wall end of the ribbon (Yd ≈ 62)**. The four lanes run side‑by‑side on
a 34mm pitch, their crowns 3.6mm below the grate underside so that the elbows' hubs clear it, in the clear
channel between the two 2×1×0.120in (50.8 × 25.4mm) long beams, sitting **above the tray rim**.
A welded 25 × 3mm flat-bar cross‑brace between the beams carries the ribbon at each support station.
Off‑section each lane turns up the pinhole wall to its skid connection — the brown P‑02 line to
ACC‑02, the blue trunk to TAP‑01 and the spray valves, the gray waste from DV‑02, and the brown
filtered return from SV‑01.

## 3. Section C‑C — Midway (Pinhole Wall ↔ Corridor)

![TBS-001 — Walkway Routing Section C-C: midway, mid-tray](assets/walkway-sections-sheet2.png)

The same cut moved to mid‑tray depth, at a ribbon support station. The plane is
**inside the processing tray**, in the channel between the long beams. This is a **sanctioned
pass over the tray exclusion zone**: the ribbon runs above the tray rim, under the grate, clear
of the print and wash water, and never sits in the basin. The welded cross‑brace
carries it at this position.

## 4. Section D‑D — Through the Near Cantilever

![TBS-001 — Walkway Routing Section D-D: through the near cantilever](assets/walkway-sections-sheet3.png)

Cut through the **near cantilever**. The corridor restraint is the deep 4‑leg box:
its **front upright** and its **front foot (150 × 150) — extending
25 mm under the tray**. The walkway support (cantilever arm plus the hatched long
bearers) carries the deck.

The four lanes **step up over the arm** here, inside the depth of the grating. Each step is a pair of 45° elbows; the
view along a lane on the same sheet shows it from the side. The pipes pass 3.3mm over the arm and end just under the top
of the deck, and a stainless **cover plate** on rubber closes the opening above them. SV‑01's line and DV‑02's waste step down again past the
arm; P‑02's line and the Blue trunk stay level. No line threads the tray‑rim↔upright gap at this
plane. The lanes then turn into the corridor through the **open bay** (the outer
beam is omitted between the two cantilever arms, so there is no beam to cross); they appear in‑plane in E‑E.

## 5. Section E‑E — Corridor Plumbing Elevation

![TBS-001 — Walkway Routing Elevation E-E: corridor plumbing, pump-column bay](assets/walkway-sections-sheet4.png)

Unlike the thin cuts B‑B…D‑D, E‑E is a full **X–Z elevation of the corridor pump‑column bay** —
every real pipe run in the corridor, **projected from the 3D model looking +Yd**. The paths are
captured **live from the `water.skp` builders** at render time, so this sheet tracks the 3D model
automatically and cannot drift from it.

Reading it: a run that goes **into the page** (a pure‑Yd move — e.g. a riser stepping across to its
port lane) collapses to a point, so on the sheet a **vertical is a real Z rise and a horizontal a
real X run**. Where two runs cross, the rear one breaks flush at the front one's wall; the layering
(**blue in front, then brown, then gray waste**) is a drawing convention for legibility, **not** a
depth statement — true depth is the Yd the projection drops. The pump column (P‑01 · P‑04 · P‑05 ·
P‑03 + ACC‑01), the frame uprights and the rear panel are **ghosted context**; the bottom Yd‑rails
float on the **Z20.6 sub‑plate + foot‑plate stack** (front rail narrowed, top Z58.7; back rail full RHS,
top Z71.4). The IBC tote‑fill and draw lines, which belong to the IBC stack, are omitted here
— they are drawn in the [IBC‑stacking](ibc-stacking-report.md) plumbing views. The legend numbers every run.

## 6. Section F‑F — Through the Far Cantilever

![TBS-001 — Walkway Routing Section F-F: through the far cantilever](assets/walkway-sections-sheet5.png)

The mirror of D‑D on the far side of the corridor: the far cantilever arm and far
foot (again extending under the tray). The ribbon steps over the **near** arm only and has
turned into the corridor, so no line crosses this far cantilever; the nearest line is
the brown SV‑01 → DV‑01 filtered‑return lane.

## 7. Sections G‑G / H‑H — Tray Slope, Support & Spray‑Carriage Clearance

![TBS-001 — Walkway Routing Section G-G/H-H: tray drainage slope, folded-pan support, and spray-carriage clearance](assets/walkway-sections-sheet6.png)

These two sections make the tray's raised, sloped floor explicit (6× vertical exaggeration,
since the fall is ~1:200). **G‑G** is a longitudinal cut through the pickup well: the folded
304‑SS pan sits on a tapered HDPE shim ramp, highest at the far rim. At the near‑rim gutter the same
sheet turns down from the floor edge into the well, whose bottom rests on the container floor. There
is no lip or open edge there, so water runs down the riser face into the well and can't get underneath.
**H‑H** is an X–Z cut at the far rim (the high rim of the Yd slope) showing the level walkway grates over the
sloped pan and the shrunk spray‑carriage (Ø32 wheels + 1½in-square SS beam) with **~30 mm clearance**
under the left grate.

## 8. Clearances

Drawn 1:1 against `water.skp`, the sections show the clearances the plan views do not:

1. **Ribbon close under the grate, clear of the spray beam** — the lanes' crowns are 3.6mm below
   the grate underside, and their soffits 15 to 20mm above the tray rim. Riding that high keeps the whole over‑tray run
   **above the spray beam by at least 12 mm** (10 mm at the cross-braces) — the beam sweeps
   the full tray width and length, so the ribbon must clear it everywhere it is over the
   tray. The welded cross‑braces keep the lanes off the tray.
2. **The step over the near arm** — the pipes pass 3.3mm over the arm top, and the elbows' hubs lie on it. The cover above them
   stands 10.5mm over the deck, and the film plane passes over it (D‑D; walkway Sheet 9, Detail H).
3. **Open‑bay corridor entry** — a pipe at this height cannot pass *under* the outer long beam (carriage
   crown to the beam soffit leaves only 14 mm, less than the 21 mm pipe), so rather than notch a
   primary bending member the **outer beam is run in two simply‑supported segments** (wall combined
   plate → cantilever arm) and omitted over the ~170 mm open bay between the two cantilever
   arms (the IBC‑corridor crossing). Each line crosses that open bay with no beam to clear and enters the corridor, where the existing routing
   rises it to the pumps. The walkway grate is split at the two cantilever‑arm centers so its
   center section bridges the open bay; the short span carries a little flex, accepted over the
   low‑traffic corridor. No pinch remains at the tray‑rim↔upright gap.
4. **Front foot + M12 anchor under the tray basin** — the folded pan sits on the shim ramp, so the 12 mm front foot clears **~11 mm**
   *under* the pan (see G‑G).
5. **Cantilever‑arm reference** — the RWK cantilever arm clamps to the deep‑box front upright, so overview / ibc‑stack /
   walkway all reference the same upright.
6. **DV‑02 waste hops the back ring‑rail (E‑E)** — the waste → IBC‑4 line crosses the corridor at the floor to reach the
   rear merge. It stays low past the P‑02 → ACC‑02 recycle crossing, then lifts just before the back
   bottom, clearing both. The ribbon lanes enter inboard of the rail.

## 9. See Also

- [Plumbing](plumbing-report.md) §7.1 — the corridor plumbing panel and the four-line ribbon these sections cut through.
- [Walkway Report](walkway-report.md) §4 — the right-walkway cantilever rectangle the sections pass over.
- [Processing Tray & Spray Bar](processing-tray-and-spray-bar.md) — the tray slope + spray-carriage clearance (G‑G / H‑H).
- [Water System Report](water-system-report.md) — the Blue / Brown / Black circuit topology of the four ribbon lines.
