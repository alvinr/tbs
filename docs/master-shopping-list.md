<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# TBS-001 — Master Shopping List (BoM)

Every purchasable item for TBS-001, generated from the parts registry. Branded and catalog items
carry a cited SKU and price; fabrication, quote and commodity items are indicative until quoted.
All prices USD.

## 1. Summary — Estimated Total
<!-- BEGIN costing:master-summary -->
| Area | Low | High |
|------|-----|------|
| 1. Container & delivery | $2,300 | $4,300 |
| 2. Interior conversion (light-seal, paint, ventilation) | $205 | $255 |
| 3. Pinhole optics plate | $35 | $70 |
| 4. Film plane mechanism (4-corner U-channel + acetal skate + 304 cross-slide + U-joint, incl. wall-seat saddles) | $4,988 | $6,069 |
| 5. Print washing — water system (incl. IBC stacking frame) | $9,517 | $11,057 |
| 6. Electrical — power, circuits, wiring | $4,245 | $4,536 |
| 7. Housed revolving-door light lock (plastic-skin custom fabrication) | $5,164 | $5,871 |
| 7a. Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays + door frame) | $3,855 | $4,696 |
| 7b. Perimeter walkway (4 sections + drum-exit punch-out) | $2,840 | $3,829 |
| 7c. Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + cam latches + B2 bay + pull handle) | $3,109 | $3,174 |
| 7d. Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + TAP-01 trunk extension) | $323 | $335 |
| 8. Cooling & ventilation | $1,169 | $1,319 |
| 9. Printmaking chemistry — cyanotype, 50 prints (Low = Lean, High = Rich tier) | $1,090 | $2,660 |
| 10. Printmaking tools & consumables | $436 | $436 |
| 11. Safety & PPE | $162 | $162 |
| **TOTAL (base build + 50-print run)** | **~$39,438** | **~$48,769** |
<!-- END costing:master-summary -->

*Optional additions: lens plate (+$400–$1,500), self-haul transport (+$30,000–$40,000).*

*Line 9 (printmaking chemistry) is the **Mike Ware New Cyanotype** recipe (ferric ammonium oxalate sensitizer) with the corrected ~$300 substrate, re-summed into the TOTAL: **Low = Lean ⅓-Ware (~<!-- BEGIN costing:run-lean -->$1,090<!-- END costing:run-lean -->), High = Rich full-Ware (~<!-- BEGIN costing:run-rich -->$2,660<!-- END costing:run-rich -->)**, working default Standard ½-Ware (~<!-- BEGIN costing:run-standard -->$1,480<!-- END costing:run-standard -->). The tier is pinned by the [Sensitizer Trials](sensitizer-trials.md); the TOTAL spans that Lean–Rich range (<!-- BEGIN costing:run-lean -->$1,090<!-- END costing:run-lean -->–<!-- BEGIN costing:run-rich -->$2,660<!-- END costing:run-rich -->), narrowing once a tier is locked.*

---

## 2. Procurement BOM — by Material Type & Supplier

This is the consolidated **Bill of Materials** for the whole build: every purchasable item grouped
by **material type**, with quantities summed across all systems, followed by a **supplier
consolidation** table so you can place the fewest, largest orders. The *Systems* column shows where
each item is used; the full engineering detail for any item lives in that system's report. Costs are
indicative low–high estimates — get quotes before ordering. Printmaking tools (system
`print-tools`) and operator safety gear (`safety`) are under **tools-safety**; their SKUs are still
pending. The cyanotype recipe and per-print reagent basis are in the
[Chemistry Shopping List](chemistry-shopping-list.md).

### Cost by zone

Where each part lives in the container — the pinhole wall between the left and right walkways, the left (door) end up to the left walkway, the right (IBC) end up to the right walkway, the far (film-plane) wall up to the far walkway, and the center (tray + spray bar). The **Zones** column in the tables below tags every item; sort on it to pull one area's buy list, or run `python3 src/generators/parts.py --zone <zone>`.

<!-- BEGIN parts:zones -->
| Zone | Where | Line items | Est. cost |
|------|-------|-----------|-----------|
| pinhole-wall | along the pinhole wall, between the left + right walkways (EP, chem shelf, filter skid, optics) | 123 | $6,411–$7,076 |
| left | the door end, up to the left walkway (light trap, hinged panel, swing pivot) | 125 | $12,382–$14,135 |
| right | the IBC end, up to the right walkway (totes, frame, corridor plumbing) | 95 | $5,633–$6,400 |
| far-walkway | the film-plane wall, up to the far walkway | 82 | $5,288–$6,369 |
| center | the processing tray + spray bar, print tools + process consumables | 67 | $4,110–$5,006 |
| whole-container | the box itself, interior finishes, lighting, safety kit, common walkway parts | 49 | $6,352–$9,221 |
| **Total** | | **541** | **$40,176–$48,207** |
<!-- END parts:zones -->

<!-- BEGIN parts:master -->
### adhesives-finishes

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [3M Scotch-Weld DP8010 structural acrylic adhesive (1.52 fl oz / 45 mL cartridge)](https://www.mcmaster.com/7467A36/) (7467A36) | 14 ea | McMaster-Carr | lightlock, panel, tray | left, center | $1,068 |
| Anodize — front plate + ring (service) | 1 job | Pac-Nor Anodizing | front-board | pinhole-wall | $40–$80 |
| [Dielectric grease, marine-grade (terminal protection)](https://www.amazon.com/dp/B0D6R543V2) (B0D6R543V2) | 1 ea | Amazon | electrical | pinhole-wall | $9 |
| Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (2 cartridges, shared) | 121 bolt | McMaster-Carr | film, ibc-frame, swing, walkway | left, right, far-walkway, whole-container | $20–$30 |
| [Flat black aerosol, 12 oz — Rust-Oleum Stops Rust Protective Enamel 7776830 (light-trap weld touch-in)](https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-12-oz-Protective-Enamel-Flat-Black-Spray-Paint-7776830/100670370) (7776830) | 2 can | Local fab | lightlock | left | $14 |
| [Flat black enamel, 1 qt ×2 — Rust-Oleum Stops Rust Protective Enamel 7776502 (brush)](https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-1-Qt-Protective-Enamel-Flat-Black-Interior-Exterior-Paint-7776502/100186061) (7776502) | 2 qt | Local fab | panel | left | $37 |
| GRP grating edge-seal kit | 1 kit | Fibergrate | walkway | whole-container | $40–$60 |
| [Interior matte-black paint](https://www.homedepot.com/p/316173659) (PR31301) | 5 gal | Local fab | interior | whole-container | $125 |
| Loctite 243 medium-strength (removable) threadlocker, 10 mL | 1 bottle | McMaster-Carr | film | far-walkway | $8–$14 |
| Loctite retaining compounds 641 (medium) + 638 (high strength), 10 mL each | 2 bottle | McMaster-Carr | film | far-walkway | $30–$50 |
| [Magnet-receptive sheet, rubber + iron oxide, adhesive back, 0.03in × 24-3/8in (McMaster 1086N12)](https://www.mcmaster.com/1086N12/) (1086N12) | 4 ft | McMaster-Carr | clamp | far-walkway | $40 |
| Paintable seam sealer — one-part polyurethane, 10.1 fl oz cartridge | 1 ea | McMaster-Carr | panel | left | $10–$15 |
| [Ply edge sealer + lip fixings](https://www.homedepot.com/p/100162024) (250041H) | 1 lot | Local fab | shelf | pinhole-wall | $10 |
| [Primer + paint](https://www.homedepot.com/p/202056392) (7769830) | 1 lot | Local fab | ibc-frame | right | $30–$50 |
| [Primer + paint — walkway steel (Rust-Oleum Stops Rust, as the IBC frame)](https://www.homedepot.com/p/202056392) (7769830) | 1 lot | Local fab | walkway | whole-container | $30–$50 |
| Rust-inhibiting metal primer, 1 qt ×2 — Rust-Oleum Stops Rust Clean Metal Primer (brush) | 2 qt | Local fab | panel | left | $32–$44 |
| [Silicone bead sealant (black, UV-stable)](https://www.homedepot.com/p/331895623) (RDX1001bl) | 1 ea | Local fab | lightlock | left | $20 |
| Tef-Gel (or equivalent PTFE anti-galling / dielectric barrier compound), 1 oz tube | 1 ea | McMaster-Carr | lightlock | left | $18–$30 |
| [Thread seal tape (PTFE)](https://www.homedepot.com/p/202280392) (178523) | 1 5-pack | Local fab | water | right | $2 |
| [Titebond II Premium wood glue, 16 oz](https://www.homedepot.com/p/Titebond-II-16-oz-Premium-Wood-Glue-5004/100144210) (5004) | 1 16 oz | Local fab | panel | left | $9 |
| [West System G/flex 650-8 toughened epoxy (two 4 fl oz bottles)](https://www.aircraftspruce.com/catalog/cspages/gflex3.php) (650-8) | 1 ea | Aircraft Spruce | panel | left | $32–$36 |
| **adhesives-finishes subtotal** | | | | | **$1,624–$1,793** |

### aluminum

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| 1 × 1 × 1/8in 6061-T6 Al angle, 84in length — ORDER 2 (one per rolled rim ring, R374.5) | 2 ea | Steel service center | lightlock | left | $113 |
| [1"×1"×1/8" Al angle, 8 ft — corner-zone skin ribs](https://www.grainger.com/product/2EYP1) (2EYP1) | 3 ea | Grainger | panel | left | $37 |
| [1/2 × 1/2 × 1/8in 6063-T5 Al U-channel, 8 ft — rotating-drum opening-edge stiffeners (×2)](https://www.mcmaster.com/9001K428/) (9001K428) | 2 ea | McMaster-Carr | lightlock | left | $53 |
| 1×1×1/8in 6061-T6 Al angle — channel-support beams (×4) + rivets | 4 48in | Steel service center | lightlock | left | $258 |
| 5/16in (0.313in) 6061-T651 aluminum plate, 2 pieces 30 × 30in — 2 drum caps (Ø749) | 1 lot | Steel service center | lightlock | left | $885 |
| [6061 aluminum bar ¼ × 3½in, 3 ft — skate carriage plates (×4)](https://www.mcmaster.com/8975K612/) (8975K612) | 1 3 ft bar | McMaster-Carr | film | far-walkway | $39 |
| [6061 aluminum bar ¾ × 1in, 2 ft — J1 spacers (4 × 148mm, plain)](https://www.mcmaster.com/8975K14/) (8975K14) | 1 2 ft bar | McMaster-Carr | film | far-walkway | $24 |
| [6061 aluminum flat bar ¼ × 1in, 1 ft (McMaster 8975K596) — rack-back stop blocks (4 × 53.9mm, trimmed to 22mm)](https://www.mcmaster.com/8975K596/) (8975K596) | 1 1 ft bar | McMaster-Carr | film | far-walkway | $5 |
| [6061 aluminum square bar 2 × 2in, 1 ft (McMaster 9008K53) — skate guide brackets (4 × 16mm slices)](https://www.mcmaster.com/9008K53/) (9008K53) | 1 1 ft bar | McMaster-Carr | film | far-walkway | $56 |
| [6061-T6 AL round tube 1in OD × 0.065in wall (25.4 × 1.65mm), 4 ft](https://www.mcmaster.com/9056K75-9056K756/) (9056K756) | 1 4 ft | McMaster-Carr | spray | center | $28 |
| [6061-T6 AL sheet 3/16" (4.76mm) — carriage wings](https://www.metalsupermarkets.com/product/aluminum-sheet-6061/) (6061-sheet-12x20x0.1875) | 1 ea | Steel service center | spray | center | $125 |
| [6061-T6 Al U-channel depth rail 3×1½"×0.2" (76×38mm), 8 ft](https://www.grainger.com/product/795M51) (795M51) | 4 ea | Grainger | film | far-walkway | $328 |
| 6061-T6 aluminum angle, 1-1/2 × 1-1/2 × 1/8in, 8 ft — B2 bay-wall mouth-edge L-angles (×2) | 2 ea | Steel service center | panel | left | $40–$70 |
| [6061-T6 aluminum square bar ¼ × ¼in, 8 ft — rail lips (one stick per lip, 2 lips per rail)](https://www.mcmaster.com/9008K76/) (9008K76) | 8 8 ft bar | McMaster-Carr | film | far-walkway | $97 |
| 6061-T651 aluminum plate, 1-3/4 × 10 × 10in — upper bearing ring blank (Ø240) | 1 ea | Steel service center | lightlock | left | $150–$230 |
| [Aluminum angle 2"×2"×1/8" (6061-T6, plain) — 16 ft lengths](https://www.onlinemetals.com/en/buy/aluminum/2-x-2-x-0-125-aluminum-angle-6061-t6/pid/987) | 3 16 ft length | Steel service center | film | far-walkway | $528 |
| [Aluminum U-channel, 3/16in slot (McMaster 9001K936, 8 ft)](https://www.mcmaster.com/9001K936/) (9001K936) | 7 ea | McMaster-Carr | panel | left | $131 |
| Arm-to-stud adapter, turned 6061-T6 AL (anodized) | 1 ea | Local fab | spray | center | $12–$18 |
| [Eagle Al H-divider — opening-edge H-mullions (×4)](https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/) (SGN-113) | 4 12ft | Eagle Aluminum | lightlock | left | $152 |
| ICP-01 front-plate stock — 6061-T6 round bar Ø190×22 | 1 ea | Steel service center | front-board | pinhole-wall | $22 |
| ICP-03 retaining-ring stock — 6061-T6 | 1 ea | Steel service center | front-board | pinhole-wall | $8 |
| [Telescoping aluminum pool pole, 4–8 ft](https://www.amazon.com/dp/B0FHPSPD4T) (B0FHPSPD4T) | 1 ea | Amazon | spray | center | $15 |
| **aluminum subtotal** | | | | | **$3,105–$3,221** |

### bearings-motion

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [1-1/4" OD acetal load rollers — Delrin rod (cut ×8)](https://www.mcmaster.com/8576K232/) (8576K232) | 1 1 ft rod | McMaster-Carr | film | far-walkway | $11 |
| [1⅛" OD black Delrin keeper rollers — acetal rod, 1 ft (cut ×8)](https://www.mcmaster.com/8576K22/) (8576K22) | 1 1 ft rod | McMaster-Carr | film | far-walkway | $10 |
| [Acetal roller wheels ×4 (Delrin rod stock, Ø32×20, Ø10 bore)](https://www.mcmaster.com/8576K232/) (8576K232) | 1 1 ft rod | McMaster-Carr | spray | center | $11 |
| [Ball bearing 6001-2RS, 12mm bore × 28mm OD × 8mm wide, double sealed, 440C stainless (McMaster 4648K202) — skate guide rollers](https://www.mcmaster.com/4648K202/) (4648K202) | 10 ea | McMaster-Carr | film | far-walkway | $329 |
| [Ball joint rod end cover, neoprene, for ½in bore (Ø1.71 × 1.54in)](https://www.mcmaster.com/2435N203/) (2435N203) | 4 ea | McMaster-Carr | film | far-walkway | $44 |
| [Flange ball joint — igus igubal GFSM-10-AG-ES (4-hole flange, M10 stainless ball stud)](https://www.igus.com/product/igubal_GFSM?artnr=GFSM-10-AG-ES) (GFSM-10-AG-ES) | 1 ea | igus | spray | center | $27 |
| [iglide J flange bushing, Ø90 bore (JFM-9095-100)](https://www.igus.com/iglide-ibh/flange-bearings/product-details/iglide-j-m?artnr=JFM-9095-100) (JFM-9095-100) | 2 ea | igus | swing | left | $261 |
| [SKF 6215-2RS1/C3 sealed bearing (C3 internal clearance)](https://bearingsdirect.com/6215-2rs-ball-bearing-75x130x25-sealed-6215-2nse/) (6215-2RS) | 2 ea | Bearings Direct | lightlock | left | $121 |
| [Super-swivel ball joint rod end, ½-20 male shank, ½in bore, 65° swivel, PTFE-lined (zinc-plated alloy steel)](https://www.mcmaster.com/6960T25/) (6960T25) | 4 ea | McMaster-Carr | film | far-walkway | $95 |
| [Thrust ball bearing, 51118 (Ø90 bore, single-direction)](https://bearingsdirect.com/51118-thrust-ball-bearing-90x120x22-grooved-ubc-usbc/) (51118) | 1 ea | Bearings Direct | swing | left | $80 |
| **bearings-motion subtotal** | | | | | **$988** |

### chemistry-reagents

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Ferric ammonium oxalate](https://artcraftchemicals.com/products/ferric-ammonium-oxalate-part-1684?variant=42896857825527) | 14.5 kg | Artcraft Chemicals | chemistry | pinhole-wall | $931 |
| [Potassium ferricyanide](https://artcraftchemicals.com/products/potassium-ferricyanide-part-1275) | 4.8 kg | Artcraft Chemicals | chemistry | pinhole-wall | $245 |
| **chemistry-reagents subtotal** | | | | | **$1,176** |

### container

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| 20 ft ISO container — CW (cargo-worthy) grade | 1 ea | containermgt.com | container | whole-container | $2,000–$3,500 |
| **container subtotal** | | | | | **$2,000–$3,500** |

### ducting-ventilation

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [200mm 90° duct elbow](https://www.homedepot.com/p/100187427) (MF-90E8) | 1 ea | Local fab | ventilation | pinhole-wall | $15 |
| [200mm insulated flex duct](https://www.homedepot.com/p/314398619) (23-183-08-25) | 1 coil | Local fab | ventilation | pinhole-wall | $63 |
| [8in gasketed push-in coupling (flex duct end)](https://www.ecmdi.com/8-spiral-coupling-with-gasket-351924a/) (351924A) | 1 ea | ECMDI | ventilation | pinhole-wall | $10–$20 |
| 8in gasketed push-in end cap (cooler inlet closure) | 1 ea | ECMDI | ventilation | pinhole-wall | $10–$20 |
| [Evaporative cooler](https://www.homedepot.com/p/321429692) (MC18MT) | 1 ea | Local fab | ventilation | pinhole-wall | $109 |
| Fan adapter plate — 5mm aluminum on the duct mouth flange (Fan A + Fan B) | 2 ea | Steel service center | ventilation | whole-container | $30–$50 |
| Fan-A louvre box frame — 3mm 5052 aluminum hat section over the corrugated wall | 1 ea | Steel service center | ventilation | right | $20–$40 |
| Fan-B louvre adapter plate — 3mm 5052 aluminum, 320 × 290mm | 1 ea | Steel service center | ventilation | left | $10–$20 |
| [Hose clamp (cooler flex → push-in coupling)](https://www.mcmaster.com/4866N35/) (4866N35) | 1 ea | McMaster-Carr | ventilation | pinhole-wall | $7 |
| [Orion Fans OD172SAP-12HB 12V DC axial fan, 172×150×51mm](https://www.digikey.com/en/products/detail/orion-fans/OD172SAP-12HB/2621080) (OD172SAP-12HB) | 2 ea | Digi-Key | ventilation | whole-container | $234 |
| [Weather-resistant louvre with aluminum mesh filter, McMaster 5708N17 (Fan A + Fan B exterior vents)](https://www.mcmaster.com/5708N17/) (5708N17) | 2 ea | McMaster-Carr | ventilation | whole-container | $188 |
| **ducting-ventilation subtotal** | | | | | **$696–$766** |

### electrical-distribution

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [(+) DC busbar — Blue Sea 2301, 150A, 2 × 1/4in-20 studs + 10 × #8 screws](https://www.waytekwire.com/product/blue-sea-systems-2301-common-busbar) (2301) | 1 ea | Waytek Wire | electrical | pinhole-wall | $24 |
| [(−) DC busbar — Blue Sea 2303, 150A, 4 × 1/4in-20 studs](https://www.waytekwire.com/product/blue-sea-systems-2303-common-busbar) (2303) | 1 ea | Waytek Wire | electrical | pinhole-wall | $33 |
| [10mm split corrugated wire loom, drop runs](https://www.amazon.com/Split-Wire-Loom-Tubing-Polyethylene/dp/B017L3GWIW) (B017L3GWIW) | 10 m | Amazon | electrical | whole-container | $30 |
| [12 AWG tinned hook-up wire, black — 100ft (ALL 12V DC distribution)](https://www.waytekwire.com/product/wrt12-0-hook-up-wire-tinned-copper) (WRT12-0) | 3 spool | Waytek Wire | electrical | pinhole-wall | $39 |
| [12 AWG tinned hook-up wire, red — 100ft (ALL 12V DC distribution)](https://www.waytekwire.com/product/wrt12-2-hook-up-wire-tinned-copper) (WRT12-2) | 3 spool | Waytek Wire | electrical | pinhole-wall | $39 |
| [12–10 AWG ring terminal, #8 stud, nylon-insulated w/ brass sleeve — McMaster 7113K459 (25-pack)](https://www.mcmaster.com/7113K459/) (7113K459) | 1 25-pack | McMaster-Carr | electrical | pinhole-wall | $14 |
| [12–10 AWG ring terminal, 3/8in stud, nylon-insulated w/ brass sleeve — McMaster 7113K464 (25-pack, PV disconnect)](https://www.mcmaster.com/7113K464/) (7113K464) | 1 25-pack | McMaster-Carr | electrical | pinhole-wall | $16 |
| [14 AWG duplex marine wire](https://www.waytekwire.com/product/multi-conductor-marine-cable-mcb14-2) (MCB14-2) | 25 ft | Waytek Wire | water | right | $17 |
| [16 AWG coiled (retractile) cable, 2-cond](https://www.amazon.com/dp/B0GYFNXM9Z) (B0GYFNXM9Z) | 1 ea | Amazon | ventilation | left | $26 |
| [18/4 AWG CL2 alarm cable (~5–6mm OD), ~6m + 0.3m 18/2 jumper — relay coils ↔ pull switches](https://www.zoro.com/syston-cable-technology-184-fire-alarm-security-cable-100-stranded-copper-plenum-cmp-unshielded-low-voltage-use-50-ft-5703-50wh/i/G121723021/) (5703-50WH) | 1 lot | Zoro | electrical | whole-container | $10–$20 |
| [2/0 AWG battery wire, black, 10 ft — McMaster 6948K831](https://www.mcmaster.com/6948K831/) (6948K831) | 1 10 ft | McMaster-Carr | electrical | pinhole-wall | $73 |
| [2/0 AWG battery wire, red, 10 ft — McMaster 6948K851](https://www.mcmaster.com/6948K851/) (6948K851) | 1 10 ft | McMaster-Carr | electrical | pinhole-wall | $73 |
| [2/0 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K324](https://www.mcmaster.com/6926K324/) (6926K324) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $15 |
| [2/0 compression lug, 3/8in hole — McMaster 6926K56](https://www.mcmaster.com/6926K56/) (6926K56) | 4 ea | McMaster-Carr | electrical | pinhole-wall | $28 |
| [2/0 compression lug, 5/16in hole — McMaster 6926K325](https://www.mcmaster.com/6926K325/) (6926K325) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $16 |
| [200A main fuse (Blue Sea 5187) + single MRBF holder (5191)](https://powerwerx.com/blue-sea-5187-mrbf-terminal-fuse-200a) (5187-BSS + 5191-BSS) | 1 ea | Powerwerx | electrical | pinhole-wall | $65 |
| [4 AWG compression lug, #10 hole — McMaster 6926K309](https://www.mcmaster.com/6926K309/) (6926K309) | 1 ea | McMaster-Carr | electrical | pinhole-wall | $3 |
| [4 AWG ground wire, green/yellow, 20ft](https://www.automationdirect.com/adc/shopping/catalog/bulk_wire_-a-_cable/single_conductor_wire_-a-_cable/mtw4gyl-1) (MTW4GYL-1) | 1 lot | AutomationDirect | electrical | pinhole-wall | $52 |
| [4 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K51 (+ busbar → 5026 jumper)](https://www.mcmaster.com/6926K51/) (6926K51) | 1 ea | McMaster-Carr | electrical | pinhole-wall | $3 |
| [4 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K51 (bonding cable, both ends)](https://www.mcmaster.com/6926K51/) (6926K51) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $7 |
| [40×25mm PVC cable trunking, 5m](https://www.amazon.com/GenSDH-Raceway-Speaker-Concealer-Coffee-Width/dp/B0DK6GMHGL) (B0DK6GMHGL) | 2 ea | Amazon | electrical | whole-container | $148 |
| [6 AWG compression lug, #10 hole — McMaster 6926K306](https://www.mcmaster.com/6926K306/) (6926K306) | 1 ea | McMaster-Carr | electrical | pinhole-wall | $3 |
| [6 AWG compression lug, 5/16in hole — McMaster 6926K307](https://www.mcmaster.com/6926K307/) (6926K307) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $7 |
| [6 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K75](https://www.mcmaster.com/6926K75/) (6926K75) | 3 ea | McMaster-Carr | electrical | pinhole-wall | $9 |
| [8 AWG battery wire, black, 10 ft — McMaster 6948K891](https://www.mcmaster.com/6948K891/) (6948K891) | 1 10 ft | McMaster-Carr | electrical | pinhole-wall | $12 |
| [8 AWG battery wire, red, 10 ft — McMaster 6948K892](https://www.mcmaster.com/6948K892/) (6948K892) | 1 10 ft | McMaster-Carr | electrical | pinhole-wall | $12 |
| [8 AWG insulated wire ferrule, 0.71in pin — McMaster 7950K143 (10-pack)](https://www.mcmaster.com/7950K143/) (7950K143) | 1 10-pack | McMaster-Carr | electrical | pinhole-wall | $8 |
| [8 AWG ring terminal, 1/4in stud, nylon-insulated — McMaster 7113K444 (25-pack)](https://www.mcmaster.com/7113K444/) (7113K444) | 1 25-pack | McMaster-Carr | electrical | pinhole-wall | $16 |
| [8 AWG ring terminal, 3/8in stud, nylon-insulated — McMaster 7113K442 (25-pack)](https://www.mcmaster.com/7113K442/) (7113K442) | 1 25-pack | McMaster-Carr | electrical | pinhole-wall | $18 |
| [8 AWG ring terminal, 5/16in stud, nylon-insulated — McMaster 7113K443 (25-pack)](https://www.mcmaster.com/7113K443/) (7113K443) | 1 25-pack | McMaster-Carr | electrical | pinhole-wall | $18 |
| [Battery main disconnect — Blue Sea 6006 m-Series (300A)](https://offgridstores.com/products/blue-sea-6006-m-series-mini-battery-switch-single-circuit-on-off-red) (6006) | 1 ea | Off Grid Stores | electrical | pinhole-wall | $36 |
| [Battery terminal covers (pair), insulating boots](https://www.waytekwire.com/product/23501-straight-in-battery) (23501) | 1 pair | Waytek Wire | electrical | pinhole-wall | $3 |
| [Blade fuses — 15A (C1) + 10A (C2)](https://www.amazon.com/dp/B07WP5FWJJ) (B07WP5FWJJ) | 1 pack | Amazon | water | right | $8 |
| [Blue Sea 2715 busbar cover](https://www.waytekwire.com/product/blue-sea-systems-2715-common-busbar-cover) (2715) | 1 ea | Waytek Wire | electrical | pinhole-wall | $5 |
| [Blue Sea 5026 fuse block, 12-circuit ST-blade](https://offgridstores.com/products/blue-sea-5026-st-blade-fuse-block-w-cover-12-circuit-w-negative-bus) (5026) | 1 ea | Off Grid Stores | electrical | pinhole-wall | $59 |
| [Brady M210 wire label printer kit](https://www.digikey.com/en/products/detail/brady-corporation/M210-KIT/16643735) (M210-KIT) | 1 ea | Amazon | electrical | whole-container | $194 |
| [Cable grommets / glands — steel-shell penetrations](https://www.amazon.com/YUFANNET-Assortment-Grommets-Automotive-Electrical/dp/B09K5GNFHF) (B09K5GNFHF) | 1 lot | Amazon | electrical | pinhole-wall | $28 |
| [Cooler AC outlet — WR duplex receptacle + in-use cover](https://www.homedepot.com/p/202078774) (W5320-T0W) | 1 set | Local fab | electrical | pinhole-wall | $25 |
| [Copper link bar, contactor → MRBF — McMaster 8964K505 C110 1/8 × 3/4in, 1/2 ft](https://www.mcmaster.com/8964K505/) (8964K505) | 1 1/2 ft | McMaster-Carr | electrical | pinhole-wall | $7 |
| [Copper-bonded ground rod, 8ft × ⅝" + acorn clamp](https://www.homedepot.com/p/ERICO-5-8-in-x-8-ft-Copper-Ground-Rod-615880UPC/202195738) (615880UPC) | 1 lot | Local fab | electrical | pinhole-wall | $27 |
| [Deutsch DT 2-pin connectors (Amphenol AT2PS-CKIT)](https://www.waytekwire.com/product/amphenol-sine-systems-at2ps-ckit-2-pin) (AT2PS-CKIT) | 2 set | Waytek Wire | ventilation | whole-container | $8 |
| [Drain-pump switch box cable glands — McMaster 7310K53 M20 nylon cord grip, IP68](https://www.mcmaster.com/7310K53/) (7310K53) | 4 ea | McMaster-Carr | electrical | right | $18 |
| [Drain-pump switch enclosures (S-05 / S-03) — McMaster 3831N13 polycarbonate submersible box, IP68](https://www.mcmaster.com/3831N13/) (3831N13) | 2 ea | McMaster-Carr | electrical | right | $36 |
| [Drain-pump switches S-05 / S-03 — McMaster 8002K71 wet-location toggle, SPST On-Off maintained, IP68](https://www.mcmaster.com/8002K71-8002K43/) (8002K71) | 2 ea | McMaster-Carr | electrical | right | $36 |
| [External emergency cut-off — red E-stop push button](https://www.mcmaster.com/6741K41/) (6741K41) | 1 ea | McMaster-Carr | electrical | pinhole-wall | $48 |
| [HitLights 12V COB LED strip 4000K, 16.4ft reel (Circuit F, ×2)](https://hitlights.com/products/premium-12v-cob-led-strip-light-single-color-ul-listed-16-4ft-ip-20-white-pcb) (L2712V-40D3-1630-U) | 2 reel | HitLights | electrical | whole-container | $75–$85 |
| [Interior emergency cut-off — red E-stop push button (paralleled to exterior)](https://www.mcmaster.com/6741K41/) (6741K41) | 1 ea | McMaster-Carr | electrical | pinhole-wall | $48 |
| [Inverter DC protection — 40A ANL fuse + Blue Sea 5005 holder + Blue Sea 6006 disconnect (Circuit-E inverter feed)](https://powerwerx.com/blue-sea-5005-anl-fuse-block-cover) (5005-BSS + 6006) | 1 set | Powerwerx | electrical | pinhole-wall | $80 |
| [IP65 enclosure 290×190×140mm, stainless (fuse block + busbars, on the plywood)](https://www.amazon.com/dp/B08282SQPT) (B08282SQPT) | 1 ea | Amazon | electrical | pinhole-wall | $25 |
| [LED Profiles 981 slimline channel + diffuser, 8 ft (×6)](https://ledprofiles.com/collections/all-led-channels/products/slimline-ultra-low-profile-led-channel-981-series) (981ASL) | 6 8ft length | LED Profiles | electrical | whole-container | $162 |
| [LED strip connectors + 12V PWM dimmers (Circuits F + D)](https://www.superbrightleds.com/ldk-8a-12-24-volt-dc-single-color-led-dimmer) (LDK-8A) | 1 lot | Super Bright LEDs | electrical | whole-container | $32 |
| [Lighting relay — McMaster 9672K112 (12V, 40A SPST-NO, tab mount, partial surge suppression)](https://www.mcmaster.com/9672K112/) (9672K112) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $28 |
| [Master pump switch (Circuit C) — Blue Sea 6010 m-Series dual-circuit ON/OFF battery switch](https://powerwerx.com/bluesea-6010-dual-battery-switch) (6010-BSS) | 1 ea | Powerwerx | electrical | pinhole-wall | $46 |
| [MC4 bulkhead passthrough pairs, IP67 panel-mount](https://powerwerx.com/mc4-bulkhead-passthrough-solar-input) (MC4-Bulkhead) | 3 pair | Powerwerx | electrical | pinhole-wall | $9 |
| MC4 male/female connector pairs, 10 AWG (field-crimped) | 1 pack | Renogy | electrical | pinhole-wall | $10–$18 |
| [MPPT charge-line fuse — 60A ANL + holder](https://powerwerx.com/blue-sea-5005-anl-fuse-block-cover) (5005-BSS) | 1 ea | Powerwerx | electrical | pinhole-wall | $43 |
| [NEMA 5-15P weatherproof flanged inlet — male, shore power (flush power panel)](https://www.amazon.com/dp/B0CLDC8X5J) (B0CLDC8X5J) | 1 ea | Amazon | electrical | pinhole-wall | $10 |
| [PG-7 cord grip — McMaster 69915K47 (pull-switch boxes)](https://www.mcmaster.com/69915K47/) (69915K47) | 3 ea | McMaster-Carr | electrical | whole-container | $11 |
| [Pull-chain ceiling switch — McMaster 6969N11 (one per lighting relay coil)](https://www.mcmaster.com/6969N11/) (6969N11) | 2 ea | McMaster-Carr | electrical | whole-container | $19 |
| [Pull-switch box — McMaster 6515N11](https://www.mcmaster.com/6515N11/) (6515N11) | 2 ea | McMaster-Carr | electrical | whole-container | $30 |
| [Pump distribution block — Blue Sea 2312 Common 150A BusBar](https://powerwerx.com/blue-sea-2312-common-150a-busbar) (2312-BSS) | 2 ea | Powerwerx | electrical | right | $58 |
| [PV cable 10 AWG, 40 ft MC4-terminated (black) — Renogy RNG-EXTCB-40FT-10-US ×2](https://www.renogy.com/products/10awg-solar-extension-cable) (RNG-EXTCB-40FT-10-US) | 2 ea | Renogy | electrical | pinhole-wall | $80–$120 |
| [Relay socket with 5 wire leads — McMaster 8228K14](https://www.mcmaster.com/8228K14/) (8228K14) | 2 ea | McMaster-Carr | electrical | pinhole-wall | $25 |
| [Remote battery switch — Blue Sea ML-RBS 500A magnetic-latch (E-stop trip)](https://www.invertersupply.com/index.php?main_page=product_info&products_id=5288) (7700) | 1 ea | Inverter Supply | electrical | pinhole-wall | $264 |
| [SBL COB 12V red LED safelight strip, 5m reel (Circuit D)](https://www.superbrightleds.com/led-strips-and-bars/5m-rgb-single-color-cob-led-strip-light-cob-series-led-tape-light-ip20-24v-red-green-blue+color-red+volts-12~vdc) (STN-B-BRED-O12A-08F5M-12V) | 1 reel | Super Bright LEDs | electrical | whole-container | $90 |
| [Sealed wet-zone connectors — 6× Amphenol AT (Deutsch DT-compatible) 2-pin pairs (pump circuits)](https://www.waytekwire.com/product/amphenol-sine-systems-at04-2p-blu-2-way-connector) (AT04-2P-BLU / AT06-2S-BLU) | 1 lot | Waytek Wire | electrical | pinhole-wall | $42 |
| [Shore-charger output fuse — 20A ATO blade in the 5026's slot 10](https://www.waytekwire.com/item/47020/) (47020) | 1 ea | Waytek Wire | electrical | pinhole-wall | $0 |
| **electrical-distribution subtotal** | | | | | **$2,560–$2,628** |

### electrical-power

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Cooler inverter — Victron Phoenix 12/375 GFCI](https://www.invertersupply.com/index.php?main_page=product_info&products_id=200695) (PIN123750510) | 1 ea | Inverter Supply | ventilation | pinhole-wall | $133 |
| [In-line MC4 PV fuse holder + 15A fuse (per string)](https://www.homedepot.com/p/303158837) (RNG-CNCT-FUSE15) | 3 ea | Local fab | electrical | pinhole-wall | $24–$45 |
| [LiFePO4 battery, 100Ah 12V (Renogy Mini, self-heating)](https://www.renogy.com/collections/100ah-batteries) (RBT12100LFP-H-US) | 1 ea | Renogy | electrical | pinhole-wall | $357 |
| [PV array disconnect — Blue Sea 6006 DC battery switch (NEC 690.13)](https://www.waytekwire.com/product/blue-sea-systems-6006-m-series-battery-switch) (6006) | 1 ea | Waytek Wire | electrical | pinhole-wall | $34 |
| [Solar panel tilt mount kit, 50in (per panel) + ground base](https://www.renogy.com/collections/mounts-brackets/products/rv-tilt-mount-brackets) (RNG-MTS-TMB (50in)) | 3 ea | Renogy | electrical | pinhole-wall | $180–$270 |
| [Solar panel, 200W N-type monocrystalline 24V (Renogy RSP200DC)](https://renogy.com/products/200w-n-type-high-efficiency-solar-panel) (RSP200DC-US) | 3 ea | Renogy | electrical | pinhole-wall | $540 |
| Solar-panel transport stowage kit (rest rails, foam, chocks, straps) | 1 lot | Local fab | electrical | pinhole-wall | $71–$80 |
| [Victron Blue Smart IP65 12/15 shore backup charger](https://powerwerx.com/victron-bpc121531104r-bluesmart-ip65-1215) (BPC121531104R) | 1 ea | Powerwerx | electrical | pinhole-wall | $176 |
| [Victron SmartSolar MPPT 100/50 charge controller](https://powerwerx.com/victron-scc110050210-smartsolar-mppt-10050) (SCC110050210) | 1 ea | Powerwerx | electrical | pinhole-wall | $194 |
| **electrical-power subtotal** | | | | | **$1,708–$1,828** |

### fabric-textile

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Shade cloth — 70% (10×20 ft)](https://www.amazon.com/dp/B075J93DTJ) (B075J93DTJ) | 1 ea | Amazon | ventilation | pinhole-wall | $30 |
| **fabric-textile subtotal** | | | | | **$30** |

### fabrication-labor

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| CNC machining — front plate + retaining ring (service) | 1 job | Fictiv | front-board | pinhole-wall | $150–$350 |
| Delivery — short haul (<50 miles), tilt-bed | 1 job | Commercial tilt-bed hire | container | whole-container | $300–$800 |
| Fabrication (shear, brake, press well, punch) | 1 lot | Local fab | tray | center | $500–$900 |
| Fabrication — roll + weld 2 HDPE cylinders, roll rim-angle, fit metal caps/bearings | 1 lot | Local fab | lightlock | left | $800–$1,150 |
| Fit the drum lock — weld 2 receiver blocks, drill + tap the bottom cap, transfer-drill the blocks | 1 lot | Local fab | lightlock | left | $40–$90 |
| Hard anodize, MIL-A-8625 Type III (~50µm) — upper 6061 bearing ring | 1 lot | Local anodizer | lightlock | left | $75–$150 |
| J1 spacers — cut 4 + drill/tap (Sheet F4 View F) | 4 ea | Local fab | film | far-walkway | $40–$80 |
| Left-rail lift-out L brackets — cut 2 + trim + drill (Sheet F10) | 2 ea | Local fab | film | far-walkway | $30–$60 |
| Machine the pivot hub, thrust collar + post journal bands | 1 lot | Local machine shop | swing | left | $250–$500 |
| Rack-back stops — cut 4, drill/tap, bond UHMW, match-drill the webs (Sheet F2 Detail S) | 4 ea | Local fab | film | far-walkway | $32–$60 |
| Rail lips — cut 12, match-drill at assembly with the guides fitted, countersink, tap (Sheet F2 Detail L) | 12 ea | Local fab | film | far-walkway | $96–$180 |
| Roll + fit the housing rivet ring — roll leg-in to R395, cut 4 segments, weld to the axle beams | 1 lot | Local fab | lightlock | left | $60–$150 |
| Skate guide brackets — mill 4 C profiles, bore the pin holes, bond pins + guides (Sheet F3 Detail G) | 4 ea | Local fab | film | far-walkway | $100–$200 |
| TR rail-brake seat + spring cup + 2 discs — 304 fab (Sheet F3 View C) | 1 ea | Local fab | film | far-walkway | $20–$45 |
| Welding / fabrication | 1 lot | Local fab | door | left | $250–$420 |
| Welding / fabrication (frame assembly) | 1 lot | Local fab | ibc-frame | right | $688–$1,018 |
| X + Z cross-slide carriages — machine 8 + J2 weld (Sheet F5) | 8 ea | Local fab | film | far-walkway | $320–$640 |
| **fabrication-labor subtotal** | | | | | **$3,751–$6,793** |

### fasteners-hardware

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [M4×0.7 × 12 hex bolt, 304 SS — toggle-clamp base mount](https://www.mcmaster.com/91287A113/) (91287A113) | 24 ea | McMaster-Carr | film | far-walkway | $11 |
| [M6×1.0 × 16 hex bolt, 316 SS — tray seam lap joints](https://www.mcmaster.com/93635A210/) (93635A210) | 24 ea | McMaster-Carr | tray | center | $16 |
| [M6×1.0 × 20 hex bolt, 304 SS (A2-70)](https://www.mcmaster.com/91287A137/) (91287A137) | 20 ea | McMaster-Carr | electrical, spray | pinhole-wall, center | $18 |
| [M8×1.25 × 25 hex bolt, Grade 8.8 zinc — shelf hinge cleat](https://www.mcmaster.com/91280A534/) (91280A534) | 4 ea | McMaster-Carr | shelf | pinhole-wall | $19 |
| [M12×70 hex through-bolt, Grade 8.8 zinc, partial-thread](https://www.mcmaster.com/91280A732/) (91280A732) | 93 ea | McMaster-Carr | film, ibc-frame, walkway | right, far-walkway, whole-container | $176 |
| [M12×75 hex through-bolt, Grade 8.8 zinc, fully threaded](https://www.mcmaster.com/91280A010/) (91280A010) | 8 ea | McMaster-Carr | film | far-walkway | $23 |
| [M12×75 hex through-bolt, class 8.8 zinc, partially threaded (McMaster 91280A734, 10-pack) — WF3 combined corner plates](https://www.mcmaster.com/91280A734/) (91280A734) | 1 pack-10 | McMaster-Carr | walkway | whole-container | $18 |
| [M12×90 hex through-bolt, Grade 8.8 zinc, partially threaded (McMaster 91280A737, 10-pack)](https://www.mcmaster.com/91280A737/) (91280A737) | 2 pack-10 | McMaster-Carr | ibc-frame | right | $42 |
| [M6 flat washer, SS](https://www.mcmaster.com/93475A250/) (93475A250) | 8 ea | McMaster-Carr | electrical | pinhole-wall | $4 |
| [M8 flat washer, SS](https://www.mcmaster.com/98689A673/) (98689A673) | 4 ea | McMaster-Carr | shelf | pinhole-wall | $2 |
| [M12 flat washer, zinc](https://www.mcmaster.com/91166a290/) (91166A290) | 476 ea | McMaster-Carr | film, ibc-frame, walkway | right, far-walkway, whole-container | $52 |
| [M12 split lock washer, zinc](https://www.mcmaster.com/91202A246/) (91202A246) | 153 ea | McMaster-Carr | film, ibc-frame, swing, walkway | left, right, far-walkway, whole-container | $25 |
| [M4×0.7 hex nut, 304 SS](https://www.mcmaster.com/91828A231/) (91828A231) | 24 ea | McMaster-Carr | film | far-walkway | $7 |
| [M6×1.0 serrated flange nut, 18-8 SS](https://www.mcmaster.com/97400A101/) (97400A101) | 24 ea | McMaster-Carr | tray | center | $6 |
| [M6×1.0 nylon-insert locknut, 18-8 SS, 10mm × 6mm](https://www.mcmaster.com/93625A250/) (93625A250) | 36 ea | McMaster-Carr | electrical, film, spray | pinhole-wall, far-walkway, center | $11 |
| [M12 hex nut, plain](https://www.mcmaster.com/90591A181/) (90591A181) | 117 ea | McMaster-Carr | film, ibc-frame, walkway | right, far-walkway, whole-container | $41 |
| M5×0.8 × 16 hex head, 18-8 SS (100-pack) — cheek → wing | 1 pack-100 | McMaster-Carr | spray | center | $15 |
| [M5×0.8 × 55 hex head, 18-8 SS (McMaster 92314A657, 50-pack) — carriage cheek through-bolts](https://www.mcmaster.com/92314A657/) (92314A657) | 1 pack-50 | McMaster-Carr | spray | center | $16 |
| [M5×0.8 nylon-insert locknut, 18-8 SS (McMaster 93625A200, 100-pack) — carriage cheeks](https://www.mcmaster.com/93625A200/) (93625A200) | 1 pack-100 | McMaster-Carr | spray | center | $9 |
| [M5 flat washer, 18-8 SS, 5.3 × 10 × 1mm (McMaster 93475A240, 100-pack) — carriage cheeks](https://www.mcmaster.com/93475A240/) (93475A240) | 1 pack-100 | McMaster-Carr | spray | center | $4 |
| [M6 twist-resistant rivet nut, zinc yellow-chromate steel, 0.7–4.2mm grip (25-pack) — pull-handle feet + apron lip cleats](https://www.mcmaster.com/95105A183/) (95105A183) | 1 pack-25 | McMaster-Carr | lightlock | left | $10 |
| [M6 pronged tee-nut, zinc — every ply-mount machine-screw joint (#30) + SP1](https://www.mcmaster.com/98965A320/) (98965A320) | 2 pack-50 | McMaster-Carr | water | right | $31 |
| [Fixed left box → door-frame stile bolt — M8×60 Class 8.8 hex head (McMaster 91280A550, 25-pack, 10 used — near + far box)](https://www.mcmaster.com/91280A550/) (91280A550) | 1 pack-25 | McMaster-Carr | door | left | $13 |
| [M8×1.25 × 20 hex-drive flat head, black-oxide alloy steel (McMaster 91294A284, 50-pack) — F1 cap → stub](https://www.mcmaster.com/91294A284/) (91294A284) | 1 pack-50 | McMaster-Carr | lightlock | left | $14 |
| [M8×1.25 × 8 cup-point set screw, alloy steel (McMaster 91390A139, 100-pack) — stile end-plug locks](https://www.mcmaster.com/91390A139/) (91390A139) | 1 pack-100 | McMaster-Carr | lightlock | left | $17 |
| [M8×1.25 × 20 hex head, class 8.8 zinc (McMaster 91280A083, 50-pack) — H-mullion L-clip → support strip](https://www.mcmaster.com/91280A083/) (91280A083) | 1 pack-50 | McMaster-Carr | lightlock | left | $11 |
| [M8×1.25 nylon-insert locknut, zinc steel (McMaster 90576A815, 100-pack) — H-mullion L-clips](https://www.mcmaster.com/90576A815/) (90576A815) | 1 pack-100 | McMaster-Carr | lightlock | left | $12 |
| [M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270, 100-pack) — H-mullion L-clips](https://www.mcmaster.com/91166A270/) (91166A270) | 1 pack-100 | McMaster-Carr | lightlock | left | $3 |
| [M8 pronged tee-nut, zinc (shelf front-corner eye bolts)](https://www.mcmaster.com/98965A106/) (98965A106) | 1 pack-10 | McMaster-Carr | shelf | pinhole-wall | $6 |
| [M10×1.5 × 25 hex head, black-oxide 18-8 stainless, fully threaded (McMaster 92314A787, 10-pack) — upper end-retainer plate screw](https://www.mcmaster.com/92314A787/) (92314A787) | 1 pack-10 | McMaster-Carr | lightlock | left | $10 |
| [M10×1.5 × 35 hex-drive flat head, black-oxide alloy steel (McMaster 91294A334, 10-pack) — F4 stile → cap](https://www.mcmaster.com/91294A334/) (91294A334) | 1 pack-10 | McMaster-Carr | lightlock | left | $5 |
| [M10×1.5 × 45 hex-drive flat head, ISO 10642 class 10.9 black-oxide (McMaster 91294A336, 10-pack) — F3 lower steel collar → mount plate](https://www.mcmaster.com/91294A336/) (91294A336) | 1 pack-10 | McMaster-Carr | lightlock | left | $12 |
| [M10×1.5 × 50 hex-drive flat head, ISO 10642 class 10.9 black-oxide (McMaster 91294A337, 10-pack) — F2 upper Al ring → mount plate](https://www.mcmaster.com/91294A337/) (91294A337) | 1 pack-10 | McMaster-Carr | lightlock | left | $13 |
| [M12×1.75 nylon-insert locknut, zinc steel — McMaster 94645A230 (CJ, pack of 10)](https://www.mcmaster.com/94645A230/) (94645A230) | 4 ea | McMaster-Carr | ibc-frame | right | $10 |
| [#14 × 1in 410 SS self-drilling TEK screw (bonding cable → container body), 25-pack, 1 used](https://www.mcmaster.com/90822A620/) (90822A620) | 1 pack-25 | McMaster-Carr | electrical | pinhole-wall | $13 |
| [32× 1/4in × 3/4in flat-head thread-cutting screws, 410 SS (side-board bracket → post, SP2) — 2× 25-pack](https://www.mcmaster.com/92485A705/) (92485A705) | 32 ea | McMaster-Carr | water | right | $18 |
| [Nylon flat washer, 1/4in screw, 0.375in OD — loop-clamp tab spacer (McMaster 90295A218) — 25-pack](https://www.mcmaster.com/90295A218/) (90295A218) | 3 25-pack | McMaster-Carr | water | right | $18 |
| [64× conduit P-clips + PVC-trunk saddle straps](https://www.homedepot.com/p/100172548) (100172548) | 64 ea | Local fab | electrical | whole-container | $29–$51 |
| 6× rear-panel brackets, 60mm lengths of 1×1×3/16 steel angle (corridor panel → IBC uprights) | 6 ea | (cut from bracket-angle-stock) | water | right | $0 |
| [Corridor panel mount wood screws — #10 × 3/4in (RP1) + #10 × 2-1/2in (RP3)](https://www.mcmaster.com/90294A245/) (90294A245 + 90294A255) | 1 lot | McMaster-Carr | water | right | $20 |
| [#8 × 1in 316 stainless Phillips screws for plywood (McMaster 93360A245, 50-pack) — Shurflo 2088 feet → pump shirt](https://www.mcmaster.com/93360A245/) (93360A245) | 1 pack-50 | McMaster-Carr | water | right | $18 |
| [#8 18-8 stainless finishing (countersunk) washers (McMaster 90333A009, 100-pack) — under the pump-to-shirt screw heads (16)](https://www.mcmaster.com/90333A009/) (90333A009) | 1 pack-100 | McMaster-Carr | water | right | $7 |
| [M8 unthreaded spacer, 18-8 stainless, 16mm OD × 15mm × 8.4mm ID (McMaster 92871A844)](https://www.mcmaster.com/92871A844/) (92871A844) | 10 ea | McMaster-Carr | door | left | $59 |
| [M8 Class 8.8 steel washer, 16mm OD × 8.4mm ID × 1.6mm (McMaster 91455A130, 100-pack, 10 used)](https://www.mcmaster.com/91455A130/) (91455A130) | 1 pack-100 | McMaster-Carr | door | left | $9 |
| [M8 square weld nut, unfinished steel, 14mm wide × 6.5mm (McMaster 93975A740, 100-pack, 10 used)](https://www.mcmaster.com/93975A740/) (93975A740) | 1 pack-100 | McMaster-Carr | door | left | $18 |
| [M10×1.5 × 50 hex head, class 8.8 zinc (McMaster 91280A642, 25-pack) — door frame → container door opening](https://www.mcmaster.com/91280A642/) (91280A642) | 1 pack-25 | McMaster-Carr | door | left | $10 |
| [M10×1.5 twist-resistant rivet nut, zinc yellow-chromate steel, 3.8–7.9mm grip (McMaster 95105A207, 10-pack) — blind anchors in the container door-opening steel](https://www.mcmaster.com/95105A207/) (95105A207) | 2 pack-10 | McMaster-Carr | door | left | $23 |
| [M10 flat washer, zinc steel, 20mm OD (McMaster 91166A280, 100-pack) — door-frame anchors](https://www.mcmaster.com/91166A280/) (91166A280) | 1 pack-100 | McMaster-Carr | door | left | $6 |
| [Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube](https://www.mcmaster.com/7767T236/) (7767T236) | 4 ft | McMaster-Carr | film | far-walkway | $52 |
| [M6 × 60 pan-head machine screws, zinc — filter housings to ply tee-nuts](https://www.mcmaster.com/92005A450/) (92005A450) | 1 pack-50 | McMaster-Carr | water | pinhole-wall | $15 |
| [M6 oversized flat washer Ø18, zinc (McMaster 91100A150) — filter-housing machine screws](https://www.mcmaster.com/91100A150/) (91100A150) | 1 pack-100 | McMaster-Carr | water | pinhole-wall | $8 |
| [M4×0.7 flush-profile press-fit nut, 18-8 SS, for ≥2.32mm panel (PEM F-M4-2)](https://www.mcmaster.com/94674A603/) (94674A603) | 30 ea | McMaster-Carr | film | far-walkway | $19 |
| [M4×0.7 × 6 flat-head (90° countersunk) hex-drive screw, 18-8 SS — ACM → 6061 frame](https://www.mcmaster.com/92125A186/) (92125A186) | 30 ea | McMaster-Carr | film | far-walkway | $11 |
| [DIN 471 external retaining ring for Ø10 shaft, 1.4122 stainless — skate axle free end](https://www.mcmaster.com/90154A238/) (90154A238) | 16 ea | McMaster-Carr | film | far-walkway | $14 |
| [M6×1 × 12 flat-head (90° countersunk) hex-drive screw, 316 SS — axle → plate + Z bar → J1 spacer](https://www.mcmaster.com/93395A354/) (93395A354) | 28 ea | McMaster-Carr | film | far-walkway | $19 |
| [Acetal tube 5/8in OD × 3/8in ID, 2 ft — axle spacer sleeves (16, lathe: bore Ø10.1, turn OD Ø14)](https://www.mcmaster.com/1808T192/) (1808T192) | 1 2 ft tube | McMaster-Carr | film | far-walkway | $9 |
| [M10 small-OD washer (DIN 433 class), 316 SS, Ø10.5 × Ø18 × 1.6mm — under the axle circlip](https://www.mcmaster.com/98690A115/) (98690A115) | 16 ea | McMaster-Carr | film | far-walkway | $8 |
| [M8×1.25 × 12 flat-head (90° countersunk) hex-drive screw, 18-8 SS — rail ends → seats](https://www.mcmaster.com/92125A280/) (92125A280) | 16 ea | McMaster-Carr | film | far-walkway | $17 |
| [M4×0.7 × 8 flat-head (90° countersunk) hex-drive screw, 18-8 SS — seat angle → carriage plate](https://www.mcmaster.com/92125A188/) (92125A188) | 6 ea | McMaster-Carr | film | far-walkway | $9 |
| [M4×0.7 threaded rod, 18-8 SS, 300mm (McMaster 90024A221) — lengthened rail-brake spindles (2 × 40mm)](https://www.mcmaster.com/90024A221/) (90024A221) | 1 300mm rod | McMaster-Carr | film | far-walkway | $6 |
| [M6×1 × 25 flat-head (90° countersunk) hex-drive screw, 18-8 SS — lift-out L brackets → stubs](https://www.mcmaster.com/92125A242/) (92125A242) | 4 ea | McMaster-Carr | film | far-walkway | $9 |
| [McMaster 5128A63 low-profile hold-down toggle clamp (rail brake)](https://www.mcmaster.com/5128A63/) (5128A63) | 2 ea | McMaster-Carr | film | far-walkway | $26 |
| [M6×1 × 20 flat-head (90° countersunk) hex-drive screw, 18-8 SS — clevis base → gusset, 25-pack](https://www.mcmaster.com/92125A240/) (92125A240) | 1 pk | McMaster-Carr | film | far-walkway | $8 |
| [304 stainless rod Ø12mm, 1 ft (McMaster 1272T43) — guide-roller pins (8 × 20.5mm)](https://www.mcmaster.com/1272T43/) (1272T43) | 1 1 ft rod | McMaster-Carr | film | far-walkway | $32 |
| [M5×0.8 × 25 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A216) — guide bracket → plate → J1 spacer, 50-pack](https://www.mcmaster.com/92125A216/) (92125A216) | 1 pk | McMaster-Carr | film | far-walkway | $13 |
| [18-8 stainless shim washer 12mm ID × 18mm OD × 0.5mm, 25-pack — under each guide's inner ring](https://www.mcmaster.com/98089A344/) (98089A344) | 1 pk | McMaster-Carr | film | far-walkway | $9 |
| [M5×0.8 × 16 flat-head (90° countersunk) hex-drive screw, 18-8 SS — hanger plate → X-carriage boss, 50-pack](https://www.mcmaster.com/92125A212/) (92125A212) | 1 pk | McMaster-Carr | film | far-walkway | $10 |
| [M8×1.25 × 20 flat-head (90° countersunk) hex-drive screw, 18-8 SS — J1 carriage plate → J1 spacer, 25-pack](https://www.mcmaster.com/92125A284/) (92125A284) | 1 pk | McMaster-Carr | film | far-walkway | $19 |
| [M6×1.0 flush-profile press-fit nut, 18-8 SS, for ≥3.18mm panel (McMaster 94674A609, PEM F-M6-3, 10-pack) — J5 frame leg (16)](https://www.mcmaster.com/94674A609/) (94674A609) | 2 pack-10 | McMaster-Carr | film | far-walkway | $22 |
| [M6×1.0 × 10 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A234, 50-pack) — J5 corner gusset → frame (16)](https://www.mcmaster.com/92125A234/) (92125A234) | 1 pack-50 | McMaster-Carr | film | far-walkway | $11 |
| [Dowel pin Ø8 × 20mm, 18-8 stainless, +0.006/+0.015 oversize — left-rail lift-out location, 10-pack](https://www.mcmaster.com/91595A558/) (91595A558) | 1 10-pack | McMaster-Carr | film | far-walkway | $10 |
| [Plastic-head thumb screw M6 × 10, knob Ø38 — left-rail near + far ties, 10-pack](https://www.mcmaster.com/96016A501/) (96016A501) | 1 10-pack | McMaster-Carr | film | far-walkway | $10 |
| [Adjustable handle (clamping lever), nylon, 303 SS stud M6×1 × 16mm — X + Z slide locks (C2)](https://www.mcmaster.com/6267T43/) (6267T43) | 3 ea | McMaster-Carr | film | far-walkway | $35 |
| [M4×0.7 × 10 flat-head (90° countersunk) hex-drive screw, 18-8 SS — rack-back stop → rail web](https://www.mcmaster.com/92125A190/) (92125A190) | 8 ea | McMaster-Carr | film | far-walkway | $10 |
| [M3×0.5 × 10 flat-head (90° countersunk) hex-drive screw, 18-8 SS — rail lips → flanges, 100-pack](https://www.mcmaster.com/92125A130/) (92125A130) | 1 pk | McMaster-Carr | film | far-walkway | $9 |
| [Bungee cord, hook ends, ~10in — removable left-rail sections stowed on the far walkway](https://www.mcmaster.com/3891T13/) (3891T13) | 2 ea | McMaster-Carr | film | far-walkway | $3 |
| [½-13 × 2½in hex head screw, Grade 5 zinc-plated steel, 1¼in min thread — rod end → clevis (tilt axis), 10-pack](https://www.mcmaster.com/91247A722/) (91247A722) | 1 pk | McMaster-Carr | film | far-walkway | $13 |
| [½-20 thin hex jam nut, Grade 8 zinc-plated steel, ¾in wide × 5/16in — rod-end shank lock, 10-pack](https://www.mcmaster.com/92053A130/) (92053A130) | 1 pk | McMaster-Carr | film | far-walkway | $8 |
| [½-13 THIN nylon-insert locknut, 18-8 SS, ¾in wide × 5/16in — rod-end bolt, 10-pack](https://www.mcmaster.com/90101A252/) (90101A252) | 1 pk | McMaster-Carr | film | far-walkway | $7 |
| [Unthreaded spacer, zinc-plated low-carbon steel, ½in screw (0.508in ID) × 23/32in OD × ½in — boot spacers (cut to 3/16in), 10-pack](https://www.mcmaster.com/93441A473/) (93441A473) | 1 pk | McMaster-Carr | film | far-walkway | $11 |
| [Ø10mm 304 SS rod, −0.036/0 (h9), 1½ ft — skate axles (fab: tapped M6 one end, DIN 471 groove the other)](https://www.mcmaster.com/1272T41/) (1272T41) | 2 1.5 ft rod | McMaster-Carr | film | far-walkway | $53 |
| [Star knob DIN 6336, Ø32, M6×1 × 16mm 18-8 stud — TR rail brake](https://www.mcmaster.com/2907T56/) (2907T56) | 1 ea | McMaster-Carr | film | far-walkway | $3 |
| [Disc spring DIN 2093 (EN 16983) series C, 18 × 9.2 × 0.45mm, stainless 1.4310 (Belleville Springs S1892045) — TR brake force limit](https://www.bellevillesprings.com/products/s1892045/) (S1892045) | 1 pk | Belleville Springs | film | far-walkway | $6–$12 |
| [M6×1 × 8 set screw, flat tip, 18-8 SS, 3mm hex — cross-slide end stops, 25-pack](https://www.mcmaster.com/92605A127/) (92605A127) | 1 pk | McMaster-Carr | film | far-walkway | $5 |
| [Stainless hose clamp, 3/4in–1-3/4in (#20)](https://www.homedepot.com/p/202309386) (100592) | 16 ea | Local fab | water | right | $40 |
| [Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube](https://www.mcmaster.com/7767T236/) (7767T236) | 4 ft | McMaster-Carr | ibc-frame | right | $52 |
| [#12 × 3/4in 410 SS flanged hex-head drilling screw, #3 point (McMaster 90822A580, 50-pack) — front-bar cleats](https://www.mcmaster.com/90822A580/) (90822A580) | 1 pack-50 | McMaster-Carr | ibc-frame | right | $12 |
| [Weld-on D-ring, 3/8in rod (McMaster 3028T31)](https://www.mcmaster.com/3028t31/) (3028T31) | 8 ea | McMaster-Carr | ibc-frame | right | $40 |
| [Self-drilling screw, #14×3½″ 410 SS (sub-plate → cross-members)](https://www.mcmaster.com/90822A536/) (90822A536) | 12 ea | McMaster-Carr | ibc-frame | right | $19 |
| [M12×30 hex bolt, Gr.8.8 zinc (foot → sub-plate tapped hole)](https://www.mcmaster.com/91280A716/) (91280A716) | 8 ea | McMaster-Carr | ibc-frame | right | $12 |
| [2" (50mm) ratchet strap, 3,333 lb WLL](https://www.homedepot.com/p/331257450) (82827) | 4 ea | Local fab | ibc-frame | right | $68 |
| [Bearing retaining rings + upper end-retainer plate](https://www.mcmaster.com/90154A895/) (90154A895) | 1 lot | McMaster-Carr | lightlock | left | $19 |
| [Sanitary retractable spring plunger, M16×1.5, Ø8 pin, Ø35 knob (McMaster 97158A120) — drum lock](https://www.mcmaster.com/97158A120/) (97158A120) | 1 ea | McMaster-Carr | lightlock | left | $136 |
| [12" round pull handle — McMaster 1871A65](https://www.mcmaster.com/1871A65/) (1871A65) | 1 ea | McMaster-Carr | lightlock | left | $6 |
| [1/8" 18-8 SS blind rivets, grip 0.188–0.250in (McMaster 97525A425, 100-pack) — brush-holder flange → drum OD](https://www.mcmaster.com/97525A425/) (97525A425) | 1 pack-100 | McMaster-Carr | lightlock | left | $14 |
| [#4 18-8 SS flat washer, 0.125in ID × 0.312in OD × 0.017in (McMaster 92141A005, 100-pack) — holder-rivet backup washers](https://www.mcmaster.com/92141A005/) (92141A005) | 1 pack-100 | McMaster-Carr | lightlock | left | $3 |
| [1/8" 18-8 SS blind rivets — housing skin → rivet ring (100-pack)](https://www.mcmaster.com/97525A435/) (97525A435) | 1 pack-100 | McMaster-Carr | lightlock | left | $15 |
| [1/8" 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440, 50-pack ×3) — rim angle → cap, drum opening channels, H-mullions](https://www.mcmaster.com/97525A440/) (97525A440) | 3 pack-50 | McMaster-Carr | lightlock | left | $42 |
| [1/8" 18-8 SS blind rivets — shell→cap lap, support strips, H-mullion L-clips (100-pack)](https://www.mcmaster.com/97525A425/) (97525A425) | 1 pack-100 | McMaster-Carr | lightlock | left | $14 |
| Misc. conversion hardware (contingency buffer) | 1 lot | Local fab | interior | whole-container | $80–$130 |
| [Threaded encased ceramic disc magnet, 42mm OD × 9mm, M6 × 1 stud, powder-coated steel case (McMaster 5819K127)](https://www.mcmaster.com/5819K127/) (5819K127) | 86 ea | McMaster-Carr | clamp | far-walkway | $482 |
| [Two-arm knob, M6 × 1 female thread (McMaster 65035K26)](https://www.mcmaster.com/65035K26/) (65035K26) | 86 ea | McMaster-Carr | clamp | far-walkway | $155 |
| [#8 × 5/8in pan-head screw for particleboard, thread-forming (McMaster 91555A118, 100-pack) — apron-base brush holder](https://www.mcmaster.com/91555A118/) (91555A118) | 1 pack-100 | McMaster-Carr | panel | left | $10 |
| [Draw latch — apron pull-out strips (McMaster 1590A13, 10-pack — 8 used)](https://www.mcmaster.com/1590A13/) (1590A13) | 1 10-pack | McMaster-Carr | panel | left | $10 |
| [#6 × 5/8in rounded-head screw for plywood, Phillips/square drive (McMaster 91070A252, 50-pack) — 1590A13 draw latches](https://www.mcmaster.com/91070A252/) (91070A252) | 1 pack-50 | McMaster-Carr | panel | left | $7 |
| [Cam-buckle stow strap, 1in × 4ft, S-hook + loop (2-pack) — pull-out strips](https://www.globalindustrial.com/p/s-hook-loop-cam-tie-down-strap-1500-lb-capacity-1-x-4-pack-of-2?q=WBB3143311) (WBB3143311) | 1 2-pack | Global Industrial | panel | left | $20 |
| [M6 × 45 flat-head machine screws (ISO 10642, 90°), zinc — apron lip cleats B1](https://www.mcmaster.com/91420A444/) (91420A444) | 1 pack-50 | McMaster-Carr | panel | left | $10 |
| [Lift-and-turn tight-hold cam latch (McMaster 1619A74)](https://www.mcmaster.com/1619A74/) (1619A74) | 2 ea | McMaster-Carr | panel | left | $61 |
| Fan-B band fixings: 6 welded frame tabs + M8 bolts/tee-nuts + the 2×4 top cleat + screws + the Sheet 11 duct/louvre hardware | 1 lot | Local fab | panel | left | $25–$40 |
| [12" round pull handle — McMaster 1871A65 (same as the drum handle) + M6 screws into rivnuts, matte-black](https://www.mcmaster.com/1871A65/) (1871A65) | 1 ea | McMaster-Carr | panel | left | $6 |
| [M6 × 25 pan-head machine screws (ISO 7045 / ISO 7380 button), zinc — ply-mount joints](https://www.mcmaster.com/92005A430/) (92005A430) | 1 pack-50 | McMaster-Carr | water | pinhole-wall | $10 |
| [1/8" 18-8 SS blind rivets, grip 0.188–0.250in — HDPE surround + corner-skin ribs (100-pack ×4)](https://www.mcmaster.com/97525A425/) (97525A425) | 4 pack | McMaster-Carr | panel | left | $55 |
| #12 × 3/4in 18-8 pan-head wood screw + #12 flat washer — one per 3225T27 P-clip (~123) | 123 ea | Local fab | water | right | $30–$50 |
| [M6×25 SHCS 18-8 SS, 4× (plate → adapter)](https://www.mcmaster.com/91292A138/) (91292A138) | 4 ea | McMaster-Carr | front-board | pinhole-wall | $14 |
| [M6 flat washer, 18-8 SS, 4× (under the mount-bolt heads)](https://www.mcmaster.com/93475A250/) (93475A250) | 4 ea | McMaster-Carr | front-board | pinhole-wall | $2 |
| [M6 knurled thumb screws, 4× (retaining ring)](https://www.mcmaster.com/99607A293/) (99607A293) | 4 ea | McMaster-Carr | front-board | pinhole-wall | $35 |
| [Cushioned loop clamp, 7/8in ID (1/2in pipe), 304 SS / EPDM — 25-pack](https://www.mcmaster.com/3225T27/) (3225T27) | 5 25-pack | McMaster-Carr | water | right | $78 |
| [Cushioned loop clamp, 1-1/8in ID (3/4in pipe), 304 SS / EPDM — 5-pack](https://www.mcmaster.com/3225T251/) (3225T251) | 1 5-pack | McMaster-Carr | water | right | $10 |
| [1/2"–1 1/4" SS hose clamp (pump flex jumpers)](https://www.homedepot.com/p/Everbilt-1-2-1-1-4-in-Stainless-Steel-Hose-Clamp-10-Pack-671255E/202262870) (202262870) | 2 10-pack | Local fab | water | right | $36 |
| 16× steel L-brackets (side-panel pipe-run boards) + 4 skid standoff clamps | 1 lot | (cut from bracket-angle-stock) | water | right | $0 |
| [Ratchet straps, 25mm](https://www.homedepot.com/p/312994495) (FH0829) | 1 4-pack | Local fab | ventilation | pinhole-wall | $10 |
| [#12-24 × 2in flanged hex-head drilling screw, #5 point, coated 18-8 SS with hardened steel tip (McMaster 90420A612, 10-pack) — right-walkway beam locks (×4)](https://www.mcmaster.com/90420A612/) (90420A612) | 1 pack-10 | McMaster-Carr | walkway | right | $11 |
| [304 SS chain — 2 tension stays](https://www.mcmaster.com/3392T51-3392T512/) (3392T51) | 1 3ft | McMaster-Carr | shelf | pinhole-wall | $24 |
| [M8 galvanized steel eye bolt (McMaster 4843T13) — shelf front-corner chain anchor](https://www.mcmaster.com/4843T13/) (4843T13) | 2 ea | McMaster-Carr | shelf | pinhole-wall | $16 |
| [M6 × 20 pan-head machine screws (ISO 7045), zinc — shelf hinge leaf + both pull handles](https://www.mcmaster.com/92005A428/) (92005A428) | 1 pack-100 | McMaster-Carr | shelf | pinhole-wall | $18 |
| [Extra-clearance continuous (piano) hinge, 600 mm, SS](https://www.mcmaster.com/14835A33/) (14835A33) | 1 ea | McMaster-Carr | shelf | pinhole-wall | $56 |
| [304 SS quick-links](https://www.mcmaster.com/8947T25/) (8947T25) | 4 ea | McMaster-Carr | shelf | pinhole-wall | $12 |
| [M6 pronged tee-nut, zinc (chem-shelf ply attach)](https://www.mcmaster.com/98965A320/) (98965A320) | 6 ea | McMaster-Carr | shelf | pinhole-wall | $0 |
| [Transport latch — cam latch (reuse 1619A74)](https://www.mcmaster.com/1619A74/) (1619A74) | 1 ea | McMaster-Carr | shelf | pinhole-wall | $31 |
| [M8 galvanized steel eye bolt — chain wall anchor](https://www.mcmaster.com/4843T13/) (4843T13) | 2 ea | McMaster-Carr | shelf | pinhole-wall | $16 |
| [M6 × 8 pan-head machine screws (ISO 7045), zinc — shelf hinge wall leaf](https://www.mcmaster.com/92005A418/) (92005A418) | 1 pack-100 | McMaster-Carr | shelf | pinhole-wall | $15 |
| [M12×1.75 × 45 hex head, class 8.8 zinc (McMaster 91280A722) — pivot floor plate](https://www.mcmaster.com/91280A722/) (91280A722) | 1 pack-10 | McMaster-Carr | swing | left | $9 |
| [M12×1.75 × 40 hex head, class 8.8 zinc (McMaster 91280A720, 25-pack) — pivot roof plate](https://www.mcmaster.com/91280A720/) (91280A720) | 1 pack-25 | McMaster-Carr | swing | left | $22 |
| [M12×1.75 hex weld nut, steel (McMaster 93337A700, 25-pack) — pivot floor plate](https://www.mcmaster.com/93337A700/) (93337A700) | 1 pack-25 | McMaster-Carr | swing | left | $15 |
| [Weld-on D-ring (tie-down ring), 3028T31 — transport-stay panel end](https://www.mcmaster.com/3028t31/) (3028T31) | 2 ea | McMaster-Carr | swing | left | $10 |
| [Wall-anchor stay eye stock — 3/8 × 2-1/2in 304 SS flat bar, 1 ft (2 eyes)](https://www.mcmaster.com/8992K537/) (8992K537) | 1 1 ft bar | McMaster-Carr | swing | left | $39 |
| [Turnbuckle hook end, 3/4in-10 RH, 316 stainless (panel D-ring end)](https://www.mcmaster.com/3022T875/) (3022T875) | 2 ea | McMaster-Carr | swing | left | $121 |
| [Jam nut, 3/4in-10 (RH + LH), turnbuckle lock](https://www.mcmaster.com/2995T902/) (2995T902) | 4 ea | McMaster-Carr | swing | left | $23 |
| [Turnbuckle jaw end fitting, 3/4in-10 LH, 5/8in pin](https://www.mcmaster.com/3001T714/) (3001T714) | 2 ea | McMaster-Carr | swing | left | $75 |
| [Spacer washer, 5/8in bore × 1/4in thick steel](https://www.zoro.com/ampg-flat-washer-for-screw-size-58-in-steel-plain-finish-z9186/i/G8766646/) (Z9186) | 4 ea | Zoro | swing | left | $9 |
| [Turnbuckle, 3/4in-10, 12in take-up (body; stub ends replaced by jaws)](https://www.mcmaster.com/2996T533/) (2996T533) | 2 ea | McMaster-Carr | swing | left | $148 |
| [M16×2 × 90 hex head cap screw, class 8.8 zinc (Grainger 22TL84, 10-pack) — transport-stay wall anchors](https://www.grainger.com/product/22TL84) (22TL84) | 1 pack-10 | Grainger | swing | left | $34 |
| [M16 split lock washer, zinc steel (Grainger 22UK12, 25-pack) — transport-stay wall anchors](https://www.grainger.com/product/22UK12) (22UK12) | 1 pack-25 | Grainger | swing | left | $4 |
| [M16×2 hex nut, class 8 zinc (Grainger 22UK56, 25-pack) — transport-stay wall anchors](https://www.grainger.com/product/22UK56) (22UK56) | 1 pack-25 | Grainger | swing | left | $11 |
| [Stay-anchor crush sleeve stock — 1-3/8in OD × 1/4in wall DOM steel tube](https://www.mcmaster.com/7767T761/) (7767T761) | 1 ft | McMaster-Carr | swing | left | $36 |
| [M16 flat washer, zinc steel, 30mm OD (Grainger 25DK62, 25-pack) — transport-stay wall anchors](https://www.grainger.com/product/25DK62) (25DK62) | 1 pack-25 | Grainger | swing | left | $6 |
| Wall-stay 4-bolt anchor plates + D-ring welds (fab, ×2 stays) | 2 set | Local fab | swing | left | $30–$60 |
| [16× M6 × 25 flat-head (ISO 10642, 90°) hex-drive machine screws, zinc (side board → L-bracket landing leg, SP1)](https://www.mcmaster.com/91263A840/) (91263A840) | 1 pack-50 | McMaster-Carr | water | right | $7 |
| [Clamp-style shaft collar, 25mm/1" bore, SS](https://www.ruland.com/cl-16-st.html) (CL-16-ST) | 1 ea | Ruland | spray | center | $28–$33 |
| [M10×1.5 jam nut, SS — McMaster 90710A125 (pack of 25)](https://www.mcmaster.com/90710A125/) (90710A125) | 1 pack of 25 | McMaster-Carr | spray | center | $9 |
| [10mm × 60mm 304 SS axle pin (4-pack)](https://www.amazon.com/uxcell-Single-Hole-Clevis-Pins/dp/B0816MQ5T6) (B0816MQ5T6) | 1 pack | Amazon | spray | center | $5 |
| [Cotter pins, zinc-plated steel, 1/8 × 3/4in — McMaster 98338A175 (pack of 100)](https://www.mcmaster.com/98338A175/) (98338A175) | 1 100-pack | McMaster-Carr | spray | center | $5 |
| UV-black nylon cable ties, 11in (280mm), 50 lb — spray manifold to beam | 1 100-pack | Local fab | spray | center | $6–$10 |
| [Figure-8 end clamps, 3/4in poly](https://www.dripdepot.com/figure-8-tubing-end-clamp-size-three-quarter-inch) (1533) | 1 10-pack | DripDepot | spray | center | $4 |
| [Axle saddle clamps ×8 (304 SS 1/8 × 1/2in flat-bar stock, McMaster 8992K113, 2 ft)](https://www.mcmaster.com/8992K113/) (8992K113) | 1 2 ft bar | McMaster-Carr | spray | center | $8 |
| [#10 × 1in 18-8 SS self-drilling screws (25-pack)](https://www.mcmaster.com/90415A129/) (90415A129) | 1 25-pack | McMaster-Carr | spray | center | $6 |
| [Nylon zip ties, 8in (200mm)](https://www.harborfreight.com/8-inch-black-cable-ties-pack-of-100-34635.html) (34635) | 1 100-pack | Harbor Freight | spray | center | $3 |
| [Half-lap hold-down screws (M5×25 flat-head, 18-8 SS, McMaster 92125A216, 50-pack)](https://www.mcmaster.com/92125A216/) (92125A216) | 1 pack-50 | McMaster-Carr | ibc-frame | right | $13 |
| [M6 twist-resistant rivet nut, 0.7–4.2mm grip (McMaster 95105A183, 25-pack) — grating clip anchors](https://www.mcmaster.com/95105A183/) (95105A183) | 2 pack-25 | McMaster-Carr | walkway | whole-container | $20 |
| [M6 × 40 18-8 stainless hex head screw (McMaster 92314A673, 50-pack) — grating clip fixings (WF5)](https://www.mcmaster.com/92314A673/) (92314A673) | 1 pack-50 | McMaster-Carr | walkway | whole-container | $18 |
| [Self-drilling screw, #14×3½″ 410 SS (sub-plate → sill/cross-members)](https://www.mcmaster.com/90822A536/) (90822A536) | 20 ea | McMaster-Carr | walkway | left | $32 |
| [Grating clips](https://www.usplastic.com/catalog/item.aspx?sku=49307) (49307) | 36 ea | US Plastic Corp | walkway | whole-container | $406 |
| [M12×30 hex bolt, Gr.8.8 zinc (leg foot → sub-plate tapped hole)](https://www.mcmaster.com/91280A716/) (91280A716) | 20 ea | McMaster-Carr | walkway | left | $30 |
| [Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube](https://www.mcmaster.com/7767T236/) (7767T236) | 9 ft | McMaster-Carr | walkway | whole-container | $116 |
| **fasteners-hardware subtotal** | | | | | **$4,599–$4,752** |

### optics

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Pinhole carrier set — SS-302 shim on Ø80×5 6061 (Ø2.15 / Ø1.5 / Ø3.0)](https://lenoxlaser.com/) | 3 ea | Lenox Laser | front-board | pinhole-wall | $60–$120 |
| Ø80 lens board — Copal/Compur 0/1/3 (optional) | 1 ea | SK Grimes | front-board | pinhole-wall | $10–$30 |
| **optics subtotal** | | | | | **$70–$150** |

### plastics-sheet

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [1/8" black HDPE sheet (48×96)](https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705) (46684) | 4 sheet | US Plastic Corp | panel | left | $493 |
| [1/8" black HDPE sheet (48×96, ×2)](https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705) (46684) | 2 sheet | US Plastic Corp | panel | left | $247 |
| [1/8" black HDPE sheet — 48×96 (×2)](https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705) (46684) | 2 sheet | US Plastic Corp | lightlock | left | $247 |
| [3/16" UV-stab HDPE sheet, black — 48×96 (×2)](https://www.usplastic.com/catalog/item.aspx?itemid=136962&catid=705) (46685) | 2 sheet | US Plastic Corp | lightlock | left | $370 |
| Dibond ACM panel 3mm (black), 4×8 sheet | 4 sheet | Central Coast Plastics | film | far-walkway | $380 |
| [HDPE sheet 1/2in × 24 × 48in (gutter shims)](https://www.usplastic.com/catalog/item.aspx?itemid=31840) (42591) | 1 ea | US Plastic Corp | tray | center | $118 |
| [HDPE sheet, laminated to 1-1/4" (slope shims)](https://www.usplastic.com/catalog/item.aspx?itemid=31840) (46039+42591) | 1 lot | US Plastic Corp | tray | center | $296 |
| Molded GRP grating (American Grating, cut-to-size) | 1 lot | American Grating | walkway | whole-container | $830–$1,050 |
| [UHMW strip ⅛in × 6in × 1 ft, adhesive-ready (etched one side) — cross-slide pads](https://www.mcmaster.com/4196A14/) (4196A14) | 1 1 ft strip | McMaster-Carr | film | far-walkway | $11 |
| **plastics-sheet subtotal** | | | | | **$2,992–$3,212** |

### plumbing-fittings

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [1" PVC Sch-40 pressure pipe](https://www.homedepot.com/p/319692953) (22405) | 1 stick | Local fab | water | right | $9 |
| [1" PVC slip×MNPT male adapter](https://www.homedepot.com/p/203811640) (PVC021091000HD) | 4 ea | Local fab | water | right | $5 |
| [1/2" barbed coupling (pump flex jumpers)](https://www.homedepot.com/p/Rain-Bird-1-2-in-Barbed-Couplings-for-Drip-Tubing-Brown-20-Pack-BC50-20/318470443) (318470443) | 1 20-pack | Local fab | water | right | $12 |
| [1/2" FNPT × 1/2" hose barb (McMaster 48315K98)](https://www.mcmaster.com/48315K98/) (48315K98) | 8 ea | McMaster-Carr | water | right | $39 |
| [1/2" FPT 304SS foot valve with screen](https://www.usplastic.com/catalog/item.aspx?itemid=144696) (20155) | 1 ea | US Plastic Corp | tray | center | $24 |
| [1/2" ID reinforced braided PVC hose](https://www.usplastic.com/catalog/item.aspx?itemid=60703) (60703) | 5 length | US Plastic Corp | water | right | $30 |
| 1/2" ID × 3/4" OD reinforced braided PVC hose, 20 ft coil | 1 20ft coil | Local fab | spray | center | $20–$28 |
| [1/2" MNPT × 1/2" hose barb (McMaster 48315K91)](https://www.mcmaster.com/48315K91/) (48315K91) | 8 ea | McMaster-Carr | water | right | $13 |
| [1/2" NPT poppet check valve (SMC Series 685) — CV-1 (X1 fill) + CV-2 / CV-3 (waste legs into the IBC-4 merge)](https://www.usplastic.com/catalog/item.aspx?itemid=36847) (22210) | 3 ea | US Plastic Corp | water | right | $33 |
| [1/2" PVC Sch-40 pipe](https://www.homedepot.com/p/319692959) (30-05010HD) | 24 stick | Local fab | water | right | $115 |
| [1/2" PVC Sch-40 slip 90° elbow](https://www.homedepot.com/p/203812033) (PVC023000600HD) | 161 ea | Local fab | water | right | $119 |
| [1/2" PVC Sch-40 slip coupling](https://www.homedepot.com/p/203811331) (PVC021000600HD) | 4 ea | Local fab | water | right | $3 |
| [1/2" PVC Sch-40 slip tee](https://www.homedepot.com/p/203812195) (PVC024000600HD) | 10 ea | Local fab | water | right | $8 |
| [1/2" PVC slip×MNPT male adapter](https://www.homedepot.com/p/203811636) (PVC021090600HD) | 48 ea | Local fab | water | right | $38 |
| [1/2" PVC socket×FNPT female adapter](https://www.mcmaster.com/4880K81/) (4880K81) | 4 ea | McMaster-Carr | water | right | $3 |
| [1/2" PVC socket×MNPT male adapter (3W-DV-01)](https://www.mcmaster.com/4880K61/) (4880K61) | 3 ea | McMaster-Carr | water | right | $2 |
| [1/2" PVC union (serviceable break)](https://www.homedepot.com/p/317901071) (PVCU12F) | 2 ea | Local fab | water | right | $10 |
| [1/2"×1" NPT bushing reducer](https://www.homedepot.com/p/204836713) (PVC021121800HD) | 2 ea | Local fab | water | right | $6 |
| 1/2in × 1/2in barbed 90° elbow (supply hose → center-feed tee branch) | 1 ea | DripDepot | spray | center | $1–$3 |
| [1/4" MNPT sample spout (SV-01 / SV-02 sampling outlet)](https://www.mcmaster.com/9173K31/) (9173K31) | 2 ea | McMaster-Carr | water | right | $7 |
| [2" polypropylene camlock dust cap (fits the 2" male adapter)](https://www.mcmaster.com/5535K44/) (5535K44) | 3 ea | McMaster-Carr | water | right | $50 |
| [2" polypropylene camlock pairs (M+F)](https://www.usplastic.com/catalog/item.aspx?itemid=30754) (30754) | 4 pair | US Plastic Corp | water | right | $92 |
| [2in MNPT × 1/2in FNPT reducing bushing, PVC Sch80 (McMaster 4596K437)](https://www.mcmaster.com/4596K437/) (4596K437) | 11 ea | McMaster-Carr | water | right | $142 |
| [2in NPS low-profile pressure/vacuum relief vent, polypropylene, Viton O-ring, preset 1.0 psi (Cary 26BX34)](https://www.thecarycompany.com/pressure-relief-vent-26bx34) (26BX34) | 4 ea | The Cary Company | water | right | $611 |
| [2in straight pipe-thread (NPSL) plastic locknut](https://www.mcmaster.com/3185K117/) (3185K117) | 4 ea | McMaster-Carr | water | right | $44 |
| [3-way ball valve 1/2" FNPT, panel-mount body (SMC Series 639)](https://www.usplastic.com/catalog/item.aspx?itemid=83635) (22365) | 2 ea | US Plastic Corp | water | right | $51 |
| [3-way ball valve 1/2" FNPT, panel-mount body (SMC Series 639) — 3W-DV-01](https://www.usplastic.com/catalog/item.aspx?itemid=83635) (22365) | 1 ea | US Plastic Corp | water | pinhole-wall | $26 |
| [3/4 × 3/4 × 1/2in reducing barbed tee (flex hose → manifold center feed)](https://www.dripdepot.com/pvc-barbed-reducing-tee-left-three-quarter-inch-right-three-quarter-inch-center-half-inch) (14683) | 1 ea | DripDepot | spray | center | $2 |
| [3/4" LDPE irrigation poly pipe, 100 ft](https://www.dripdepot.com/polyethylene-tubing-size-three-quarter-inch-0-820-inch-inside-diameter-by-0-940-inch-od-length-100-feet) (3552) | 1 100ft roll | DripDepot | spray | center | $31 |
| [3/4" PVC Sch-40 pipe](https://www.homedepot.com/p/100348472) (PVC-04007-0600) | 1 stick | Local fab | water | right | $6 |
| [6in top fill cap with two 2in NPT ports, HDPE (Cary 26WA34)](https://www.thecarycompany.com/6-inch-blue-top-fill-port-cap-two-2-inch-npt-plugs-for-ibc-totes) (26WA34) | 4 ea | The Cary Company | water | right | $66 |
| [90° spray jets, barbed](https://www.homedepot.com/p/302581648) (110B) | 5 10-pack | Local fab | spray | center | $17 |
| [Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)](https://www.usplastic.com/catalog/item.aspx?itemid=36902) (22136) | 9 ea | US Plastic Corp | water | right | $185 |
| [Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)](https://www.usplastic.com/catalog/item.aspx?itemid=36902) (22136) | 1 ea | US Plastic Corp | water | right | $21 |
| [Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)](https://www.usplastic.com/catalog/item.aspx?itemid=36902) (22136) | 2 ea | US Plastic Corp | water | right | $41 |
| [Bulkhead fitting 2" NPT (polypropylene)](https://www.usplastic.com/catalog/item.aspx?itemid=32200) (32200) | 3 ea | US Plastic Corp | water | right | $63 |
| [IBC outlet cap, 2in NPS, PE with EPDM gasket + cable tie (Snyder GEM 34700795)](https://shop.snydernet.com/ibc-accessories/2-inch-nps-gem-cap-with-epdm-gasket-and-cable-tie-snyder-34700795.asp) (34700795) | 4 ea | Snyder Industries | water | right | $171 |
| [pH sample valve (SV-01) — McMaster 3525N13 in-line sampling valve](https://www.mcmaster.com/3525N13/) (3525N13) | 1 ea | McMaster-Carr | water | pinhole-wall | $13 |
| [pH sample valve (SV-02) — McMaster 3525N13 in-line sampling valve](https://www.mcmaster.com/3525N13/) (3525N13) | 1 ea | McMaster-Carr | water | pinhole-wall | $13 |
| [Tapered rubber plug for the ½in IBC-3 citric-acid dosing hole (McMaster 9277K33 high-temperature tapered plug)](https://www.mcmaster.com/9277K33/) (9277K33) | 1 10-pack | McMaster-Carr | water | right | $16 |
| X-port recess box — 3mm mild steel, welded into the sealed end wall | 1 ea | Steel service center | water | right | $30–$60 |
| **plumbing-fittings subtotal** | | | | | **$2,188–$2,228** |

### seals-gaskets

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Aquarium silicone sealant, 10 oz — tray seam beds + bead](https://www.countrymax.com/aqueon-silicone-clear-aquarium-sealant-10oz-bottle/) (015952) | 2 ea | CountryMax (Aqueon) | tray | center | $34–$50 |
| [Blended EPDM foam strip, 3/4in thick × 1-1/2in wide × 25 ft, adhesive back](https://www.mcmaster.com/8694K97/) (8694K97) | 4 25 ft roll | McMaster-Carr | panel | left | $233 |
| [Bolt-on aluminum holder for 1/8 × 1/8in-backing tight-seal brush, Style C straight flange, 4 ft (McMaster 8813T54) — apron-base brush](https://www.mcmaster.com/8813T54/) (8813T54) | 1 4 ft | McMaster-Carr | panel | left | $17 |
| [Center-channel aluminum holder for 5/16in strip brush (×4 lines)](https://www.mcmaster.com/8813T42-8813T426/) (8813T426) | 4 8ft | McMaster-Carr | lightlock | left | $141 |
| [Closed-cell EPDM foam gasket — axle-beam wall-penetration light-seals (×4)](https://www.mcmaster.com/8694K88/) (8694K88) | 1 25 ft roll | McMaster-Carr | lightlock | left | $29 |
| [Corrosion-resistant tight-seal strip brush, 1/8in SS backing, 1in overall, 0.008in black nylon, 7 ft (McMaster 74715T207) — apron-base brush](https://www.mcmaster.com/74715T207/) (74715T207) | 1 7 ft | McMaster-Carr | panel | left | $30 |
| [Drum-end light seal, base layer — 1/2in × 1in black closed-cell foam strip, adhesive back](https://www.mcmaster.com/93375K29/) (93375K29) | 2 10ft | McMaster-Carr | lightlock | left | $174 |
| [Drum-end light seal, face layer — 1/4in × 1in black closed-cell foam strip, adhesive back](https://www.mcmaster.com/93375K27/) (93375K27) | 2 10ft | McMaster-Carr | lightlock | left | $104 |
| [Neoprene light-seal washer (Ø82×Ø72×1.5) — cut from sheet](https://www.grainger.com/product/Rubber-Strip-Neoprene-398ZW9) (398ZW9) | 1 6x6 sheet | Grainger | front-board | pinhole-wall | $2 |
| [O-ring, black NBR 70A, 170mm ID × 2.5mm section (plate → adapter seal)](https://www.mcmaster.com/93125K132/) (93125K132) | 2 ea | McMaster-Carr | front-board | pinhole-wall | $11 |
| [Ribbed-wall flashing + silicone (power-panel box seal)](https://www.homedepot.com/p/302640122) (BUTYL-001) | 1 lot | Local fab | electrical | pinhole-wall | $15–$30 |
| [SBR rubber sheet ¼in × 36in, sold by the foot (McMaster 8634K14) — friction pads under the totes](https://www.mcmaster.com/8634K14/) (8634K14) | 2 ft | McMaster-Carr | ibc-frame | right | $64 |
| [Tight-seal strip brush, 5/16in backing, black nylon — running-gap light-seal wiper (×4 lines)](https://www.mcmaster.com/74405T126/) (74405T126) | 4 8ft | McMaster-Carr | lightlock | left | $116 |
| **seals-gaskets subtotal** | | | | | **$970–$1,001** |

### stainless-sheet

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| 304 SS sheet, 16 ga (0.0598in), 72 × 120in, 2B mill finish | 3 ea | Online Metals | tray | center | $1,050–$1,470 |
| **stainless-sheet subtotal** | | | | | **$1,050–$1,470** |

### steel-structural

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [1" EMT conduit, 10 ft](https://www.homedepot.com/p/304229415) (550210000) | 6 stick | Local fab | ventilation | pinhole-wall | $131 |
| 1.500 × 1.500 × 0.120in (38.1 × 38.1 × 3.05mm) SS RHS pull-handle stile (cap→cap), 76in length | 1 ea | Steel service center | lightlock | left | $100 |
| [1018 steel bar, 1 × 1-1/2in, 1 ft (McMaster 8910K838) — drum-lock receiver blocks (×2)](https://www.mcmaster.com/8910K838/) (8910K838) | 1 1 ft bar | McMaster-Carr | lightlock | left | $35 |
| [1045 steel round bar Ø5in × 6in long — BOTH drum stubs (upper stub+flange + plain lower stub)](https://www.mcmaster.com/8924K526/) (8924K526) | 1 ea | McMaster-Carr | lightlock | left | $138 |
| [12mm S355 carbon-steel plate — 4 wall-anchor plates 150 × 150mm (Online Metals)](https://www.onlinemetals.com/en/buy/carbon-steel/12mm-carbon-steel-plate-s355/pid/29484) | 1 lot | Online Metals | swing | left | $313 |
| 12mm steel plate, 150 × 100 cut | 4 ea | Steel service center | ibc-frame | right | $20–$40 |
| 1×1×1/8in A36 steel angle, 10 ft — housing rivet ring (4 rolled segments) | 1 10ft | Steel service center | lightlock | left | $53 |
| 2 × 1-1/2 × 0.120in mild-steel RHS, 36in — bottom axle beam (one 860mm cut) | 1 ea | Steel service center | swing | left | $82 |
| 2 × ¾ × 0.120in steel RHS, A500 (bulk 20–24 ft sticks) — front retaining bars | 2 ea | Steel service center | ibc-frame | right | $60–$90 |
| 2.000 × 1.000 × 0.120in mild-steel welded RHS — 180in STICK 2 (door-frame stile + leaf top rail) | 1 ea | Steel service center | door | left | $212 |
| 2.000 × 1.000 × 0.120in mild-steel welded RHS — 288in STICK 1 (door-frame top + threshold + stile) | 1 ea | Steel service center | door | left | $294 |
| 2.000 × 2.000 × 0.120in mild-steel SHS — 120in STICK 5 (drum-cage + leaf-frame shorts) | 1 ea | Steel service center | panel | left | $176 |
| 2.000 × 2.000 × 0.120in mild-steel SHS — 240in STICK ×4 (swing-leaf frame + drum cage, sticks 1–4) | 4 ea | Steel service center | panel | left | $1,219 |
| 2×1×0.120in steel tube — leaf top rail, on edge | 1 ea | Steel service center | panel | left | $0 |
| 2×2×0.120in steel SHS, A500 (bulk 20–24 ft sticks) — uprights + rings | 2 ea | Steel service center | ibc-frame | right | $60–$90 |
| 3.000 × 1.000 × 0.120in mild-steel structural RHS (welded) — door-frame top seal landing, 8 ft stick | 1 ea | Steel service center | door | left | $155 |
| 3.500in OD × 0.250in wall welded steel tube, 96in — fixed pivot post (1× 2,380mm) | 1 ea | Steel service center | swing | left | $368 |
| 304 flat-bar Z (tilt) + X (swing) cross-slides + UHMW pad + gib | 4 set | Steel service center | film | far-walkway | $316–$516 |
| [304 SS angle 1 × 1 × 1/8in, 1 ft — carriage cheeks (4 × 63.5mm)](https://www.mcmaster.com/8993K131/) (8993K131) | 1 1 ft | McMaster-Carr | spray | center | $12 |
| [304 SS square tube 1½×1½×0.062in, single 17ft4in *](https://www.metalsdepot.com/stainless-steel-products/304-stainless-steel-square-tube) | 1 ea | Metals Depot | spray | center | $183 |
| [304 SS tube 5/16in OD × 0.035in wall, 1 ft — cheek crush tubes (4 × 34.8mm)](https://www.mcmaster.com/8989K741/) (8989K741) | 1 1 ft | McMaster-Carr | spray | center | $5 |
| [304 stainless angle 1½ × 1½ × ⅛in, 1 ft — rail-brake seat angles (2 × 28mm, one leg trimmed to 16mm)](https://www.mcmaster.com/8993K151/) (8993K151) | 1 1 ft stick | McMaster-Carr | film | far-walkway | $15 |
| 304 stainless bar for the X + Z cross-slide carriages (Sheet F5) | 1 lot | Steel service center | film | far-walkway | $90–$150 |
| [304/304L square tube 2 × 2in × 0.18in wall (7 ga), 1 ft — corner clevises](https://www.mcmaster.com/89825K87/) (89825K87) | 1 1 ft tube | McMaster-Carr | film | far-walkway | $66 |
| [304/304L SS plate 3/8in × 6 × 12in — hanger plates (×4 + 2 spare)](https://www.mcmaster.com/8983K222/) (8983K222) | 1 plate | McMaster-Carr | film | far-walkway | $54 |
| [304/304L stainless angle 2 × 2 × ¼in, 1 ft — left-rail lift-out L brackets (2 × 73mm)](https://www.mcmaster.com/8993K69/) (8993K69) | 1 1 ft stick | McMaster-Carr | film | far-walkway | $36 |
| [360 brass flat bar ½ × ¼in, 2 ft — cross-slide gibs (4 × 60mm)](https://www.mcmaster.com/8954K411/) (8954K411) | 1 2 ft bar | McMaster-Carr | film | far-walkway | $19 |
| 4-1/2in OD × 1/2in wall DOM steel tube, 76in — moving pivot hub (Ø112 finished) | 1 ea | Steel service center | swing | left | $250–$420 |
| A36 hot-rolled steel sheet, 8 ga (0.164in ≈ 4.2mm), 24 × 96in — fixed left + far boxes, strike doublers (+ bridge-tab / stand-off offcuts) | 1 ea | Steel service center | door | left | $120–$220 |
| [A36 steel plate, 1 × 6 × 6in — pivot thrust collar blank (Ø150 × 25)](https://www.mcmaster.com/1388K511/) (1388K511) | 1 ea | McMaster-Carr | swing | left | $68 |
| A36 steel plate, 1-1/2 × 10 × 10in — lower bearing collar blank (Ø240) | 1 ea | Steel service center | lightlock | left | $70–$120 |
| Aperture dark slide / cap | 1 ea | Local fab | optics | pinhole-wall | $15–$30 |
| Baffle duct sheet metal (fans) | 1 lot | Local fab | ventilation | whole-container | $30 |
| [Bearing mount plates — low-carbon steel bar 1/2 × 10in × 3 ft (McMaster 7702N733), both Ø240 discs](https://www.mcmaster.com/7702N733/) (7702N733) | 1 ea | McMaster-Carr | lightlock | left | $209 |
| Cantilever bracket — standard (near/far) | 11 ea | Local fab | walkway | whole-container | $330–$550 |
| Cantilever bracket — widened (near) | 5 ea | Local fab | walkway | whole-container | $200–$350 |
| Combined corner plate (right corners) — interior + exterior pair | 4 ea | Local fab | walkway | right | $100–$160 |
| Cooler-inlet light-trap baffle box (fabricated) | 1 lot | Local fab | ventilation | pinhole-wall | $30–$60 |
| Corner gusset 304 SS (clevis mount) — ¼in flat L-plate | 4 ea | Steel service center | film | far-walkway | $100–$160 |
| Drum support cage, 2×2×0.120in steel SHS | 1 lot | Local fab | swing | left | $70–$120 |
| [EMT canopy base plates + ground stakes (×4)](https://www.homedepot.com/p/317889187) (PDB-F-1-4) | 1 4-pack | Local fab | ventilation | pinhole-wall | $16 |
| [EMT canopy corner pull elbows (×4)](https://www.homedepot.com/p/203776547) (94510) | 4 ea | Local fab | ventilation | pinhole-wall | $47 |
| [EMT canopy fittings (couplings, corner ells, connectors)](https://www.homedepot.com/p/100135091) (12210) | 8 ea | Local fab | ventilation | pinhole-wall | $12 |
| End-wall D-ring inside plate — A36 flat bar 7/8 × 1-1/2in | 2 ft | Steel service center | ibc-frame | right | $20–$36 |
| Fabricated recessed wall pan (face plate + pan walls + flange) + interior cover hood | 1 lot | Local fab | electrical | pinhole-wall | $70–$120 |
| Floor-anchor sub-plate (strongback) — steel 619×270×8mm A36, 8× M12 tapped | 1 ea | Steel service center | ibc-frame | right | $25–$50 |
| Floor-anchor sub-plate (strongback) — steel ~2,170×280×8mm A36 | 1 ea | Steel service center | walkway | left | $90–$180 |
| Floor-leg cantilever bracket (left walkway, ×5) | 5 ea | Metals Depot | walkway | left | $65–$105 |
| Front-bar L-cleat, 5/16in A36 plate (bar seat + front plate, BC-C/BC-W) | 16 ea | Steel service center | ibc-frame | right | $12–$40 |
| Hinge wall cleat, ¼in steel flat bar | 1 lot | Local fab | shelf | pinhole-wall | $10 |
| [Low-carbon steel bar 3/4 × 7 × 6in (McMaster 9143K797) — pivot floor + roof mount plates, ×2](https://www.mcmaster.com/9143K797/) (9143K797) | 2 ea | McMaster-Carr | swing | left | $109 |
| [Low-carbon steel bar, 2 × 3in, 1 ft (McMaster 8910K105) — 3 hub hinge-bracket blocks](https://www.mcmaster.com/8910K105/) (8910K105) | 1 1 ft bar | McMaster-Carr | swing | left | $100 |
| [Low-carbon steel square bar, 1-1/4in (31.75mm), 1 ft (McMaster 9143K22) — pull-handle stile end plugs (×2)](https://www.mcmaster.com/9143K22/) (9143K22) | 1 1 ft bar | McMaster-Carr | lightlock | left | $36 |
| Narrowed front bottom rail — A36 bar 20×35mm, 168mm | 1 ea | Steel service center | ibc-frame | right | $5–$10 |
| Pivot floor/roof mount plates + 3 hinge brackets — cut, drill, weld | 1 lot | Local fab | swing | left | $70–$120 |
| Reinforcing plate (exterior) | 16 ea | Local fab | walkway | whole-container | $144–$240 |
| Right walkway cantilever frame (long + end beams) | 1 lot | Metals Depot | walkway | right | $125–$153 |
| Right walkway center cantilever arms (solid bar) | 2 ea | Steel service center | ibc-frame | right | $91 |
| Shelf mount backing plates, 5/16in steel (welded, ×3) | 3 ea | Local fab | shelf | pinhole-wall | $18–$30 |
| Skate carriage plate (×4) — fab (cut, rip, drill) | 4 ea | Local fab | film | far-walkway | $96–$196 |
| Steel angle 1×1×3/16in, 60in — plywood mounting-bracket stock (rear-panel + side-board brackets) | 1 ea | Steel service center | water | right | $40 |
| Steel backing plate 60×154×8mm (end wall, exterior) | 4 ea | Steel service center | ibc-frame | right | $16–$28 |
| Steel backing plate 60×205×8mm | 8 ea | Steel service center | ibc-frame | right | $32–$56 |
| [Steel flat bar 25×3mm — ribbon support cross-brace](https://www.mcmaster.com/6775T373/) (6775T373) | 1 3ft bar | McMaster-Carr | water | pinhole-wall | $18 |
| Transition bearing plate | 2 ea | Local fab | walkway | whole-container | $5–$10 |
| Walkway-arm CJ crush sleeves | 4 ea | Local fab | ibc-frame | right | $0 |
| Walkway-arm end + backing plates (CJ) | 4 ea | Local fab | ibc-frame | right | $12–$24 |
| Wall cleat (left corners) | 2 ea | Local fab | walkway | right | $20–$35 |
| Wall-frame adapter plate + weld | 1 ea | Steel service center | optics | pinhole-wall | $20–$40 |
| Wall-hanger inside plate — 4mm steel, 60×205mm (the wall-end L-cleat welds to it, W5) | 8 ea | Local fab | ibc-frame | right | $60–$100 |
| Wall-seat saddle 10mm A36 plate (ICP-11) | 1 sheet | Steel service center | film | far-walkway | $68 |
| Wall-seat saddle 8mm A36 plate (ICP-11) | 1 sheet | Steel service center | film | far-walkway | $160 |
| **steel-structural subtotal** | | | | | **$7,416–$9,329** |

### substrate-fabric

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Unbleached muslin, 60" wide](https://www.fabricdirect.com/shop/craft-fabric/broadcloth-and-muslin-fabric/essence-60-medium-weight-muslin-fabric-unbleached-150-yard-roll/) | 3 roll | Fabric Direct | chemistry | far-walkway | $300 |
| **substrate-fabric subtotal** | | | | | **$300** |

### timber-ply

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| 15/32in (12mm) BC/ACX exterior sanded plywood, 4×8 sheet — fixed left ply | 1 sheet | Local fab | door | left | $35–$55 |
| [Corridor plumbing-panel ply (23/32" exterior)](https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747) (303564747) | 2 sheet | Local fab | water | right | $59 |
| [EP plywood set (18mm): backboard ~425×1,425mm + 2 side lips, fascia, MPPT cross-member, battery shelf](https://www.homedepot.com/p/302874373) (302874373) | 1 cut from the shelf sheet | shared (Plywood Cut Sheets) | electrical | pinhole-wall | $0 |
| [Fan B swinging mount band ply (from the SYP sheets A–C offcut; cooler base from the UV-white sheet D)](https://www.homedepot.com/p/303564747) (303564747) | 1 cut from the SYP sheets A–C | shared (Plywood Cut Sheets) | panel | left | $0 |
| [Pinhole-wall filter-skid backing ply (23/32" exterior)](https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747) (303564747) | 2 sheet | Local fab | water | pinhole-wall | $59 |
| [Pull-out corner apron — fixed full-width base + 2 removable corner strips + leaf lip battens (B1) + 2 strip battens (B2) (18mm ext ply, from the SYP sheets A–C offcut) + CSK wood screws](https://www.mcmaster.com/90031A201/) (90031A201) | 1 100-pack | McMaster-Carr | panel | left | $9 |
| [Pump-mount shirt ply (23/32" exterior)](https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747) (303564747) | 1 cut from the shared SYP sheets | shared (Plywood Cut Sheets) | water | right | $0 |
| [UV-coated white plywood (work surface)](https://www.homedepot.com/p/302874373) (BPI6WUV2I) | 1 4'×8' 18mm sheet | Local fab | shelf | pinhole-wall | $73 |
| **timber-ply subtotal** | | | | | **$234–$254** |

### tools-safety

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [6-mil black LDPE sheeting](https://www.homedepot.com/p/332821399) (59803) | 1 roll | Local fab | water | center | $55 |
| [Apera Instruments AI311 PH60 pH meter](https://www.amazon.com/dp/B01ENFOIQE) (B01ENFOIQE) | 1 ea | Amazon | water | center | $80 |
| [Chemical-resistant apron, full length](https://www.amazon.com/dp/B0DGGB21R7) (B0DGGB21R7) | 2 ea | Amazon | print-tools | center | $30 |
| [Chemical-resistant labels (GHS)](https://www.amazon.com/dp/B0BWFW5481) (B0BWFW5481) | 1 pack | Amazon | water | center | $24 |
| [Citric acid, food grade, 6 lb](https://www.amazon.com/dp/B0F1CKRT7G) (B0F1CKRT7G) | 2 bag | Amazon | water | center | $60 |
| Consumables restock — foam rollers, brushes, gloves | 1 session | Local fab | print-tools | center | $50 |
| [Digital scale, 1 g resolution, ≥2 kg](https://www.amazon.com/dp/B07FWSZ56T) (B07FWSZ56T) | 1 ea | Amazon | print-tools | center | $25 |
| [Digital thermometer-hygrometer](https://www.amazon.com/dp/B01H1R0K68) (B01H1R0K68) | 1 ea | Amazon | print-tools | center | $12 |
| [Digital timer](https://www.amazon.com/dp/B08P576W9F) (B08P576W9F) | 1 ea | Amazon | print-tools | center | $15 |
| [Fire extinguisher, ABC, 5 lb](https://www.homedepot.com/p/303567108) (FX340SC-2) | 1 ea | Local fab | safety | whole-container | $40 |
| [First aid kit, ANSI Class A](https://www.staples.com/product_24542379) (91324) | 1 ea | Staples | safety | whole-container | $35 |
| [Foam brush, 4in wide](https://www.homedepot.com/p/205034219) (4259) | 6 ea | Local fab | print-tools | center | $15 |
| [Foam roller, 18in wide](https://www.homedepot.com/p/204329821) (00R2320180) | 3 ea | Local fab | print-tools | center | $30 |
| [Folding step stool](https://www.homedepot.com/b/Tools-Ladders-Step-Stools/N-5yc1vZc5ts) (GLS-2CS-2) | 1 ea | Local fab | print-tools | center | $25 |
| Funnel + stirring rod set | 1 set | Amazon | print-tools | center | $8 |
| [Gaffer tape, black, 2in](https://www.amazon.com/dp/B00GZE3UJ8) (B00GZE3UJ8) | 1 roll | Amazon | print-tools | center | $15 |
| [GFCI outlet tester](https://www.homedepot.com/p/206517824) (RT210) | 1 ea | Local fab | safety | whole-container | $12 |
| [Hole punch for 1/4in barbed drip fittings (jet holes in the 3/4in poly manifold)](https://www.homedepot.com/p/Deluxe-Hole-Punch-16-035R/100201515) (16-035R) | 1 ea | Local fab | spray | center | $15 |
| [Insulated drinking water jug, 1 gal](https://www.amazon.com/dp/B0D53GX8J1) (B0D53GX8J1) | 2 ea | Amazon | safety | whole-container | $30 |
| [Joint cover installation tool (for the 2435N203 boots)](https://www.mcmaster.com/2435N401/) (2435N401) | 1 ea | McMaster-Carr | film | far-walkway | $39 |
| Manual dispensing gun for 3M Scotch-Weld 45/50 mL Duo-Pak cartridges, 10:1 plunger (DP8010) | 1 ea | McMaster-Carr | tray | center | $25–$40 |
| MC4 crimp tool + disconnect spanners | 1 kit | Amazon | electrical | pinhole-wall | $25–$40 |
| [Mixing jug, 2 L, graduated, HDPE/PP](https://www.amazon.com/dp/B08HNCWLQ7) (B08HNCWLQ7) | 3 ea | Amazon | print-tools | center | $24 |
| [Nitrile gloves, box of 100](https://www.amazon.com/dp/B0CMZ5VXMS) (B0CMZ5VXMS) | 2 box | Amazon | water | center | $30 |
| [Non-contact voltage tester](https://www.amazon.com/dp/B099SJ6469) (B099SJ6469) | 1 ea | Amazon | safety | whole-container | $25 |
| [Paint roller tray, 18in](https://www.homedepot.com/p/100670850) (MHT 18) | 2 ea | Local fab | print-tools | center | $10 |
| [Paper coffee filters, #4 cone (100-pack)](https://www.amazon.com/dp/B00KOAPUKQ) (B00KOAPUKQ) | 1 pack | Amazon | print-tools | center | $4 |
| [pH calibration solution set](https://www.amazon.com/dp/B09DCP4HNH) (B09DCP4HNH) | 1 set | Amazon | water | center | $8 |
| [pH test strips](https://www.amazon.com/dp/B07CZ1X7SB) (B07CZ1X7SB) | 1 pack | Amazon | print-tools | center | $10 |
| [Red LED safelight headlamp](https://www.amazon.com/dp/B0D6XXZMCG) (B0D6XXZMCG) | 2 ea | Amazon | print-tools | center | $30 |
| [Reflection gray scale, Kodak/Tiffen Q-13](https://www.bhphotovideo.com/c/product/26662-REG/Kodak_1527654_Color_Separation_Guide_and.html) (041771527655) | 1 ea | B&H | print-tools | center | $58 |
| Rivet nut installation tool, M6×1.0 (hand or wrench-drive) | 1 ea | McMaster-Carr | walkway | whole-container | $25–$45 |
| [Spirit level, 24in](https://www.homedepot.com/b/Tools-Measuring-Tools-Levels/N-5yc1vZc254) (00146) | 1 ea | Local fab | print-tools | center | $15 |
| [Spray bottle, 1 liter](https://www.amazon.com/dp/B07VKBVDLP) (B07VKBVDLP) | 2 ea | Amazon | print-tools | center | $15 |
| Static mixing nozzles for 3M 45/50 mL 10:1 Duo-Pak cartridges (pack) | 1 pack | McMaster-Carr | tray | center | $20–$40 |
| [Step tablet, 21-step transmission, calibrated (Stouffer T2115C)](https://www.stouffer.net/Productlist.htm) (T2115C) | 1 ea | Stouffer | print-tools | center | $24 |
| [Sunscreen SPF 50+, pump bottle](https://www.amazon.com/dp/B004CDV7EY) (B004CDV7EY) | 2 ea | Amazon | safety | whole-container | $20 |
| [UV-blocking safety glasses](https://www.amazon.com/dp/B08B78Z4SQ) (B08B78Z4SQ) | 2 pair | Amazon | print-tools | center | $20 |
| [Wrench-drive rivet nut installation tool, M10×1.5 (McMaster 96349A866)](https://www.mcmaster.com/96349A866/) (96349A866) | 1 ea | McMaster-Carr | door | left | $37 |
| **tools-safety subtotal** | | | | | **$1,040–$1,110** |

### water-equipment

| Item | Qty | Supplier | Systems | Zones | Est. cost |
|------|-----|----------|---------|-------|-----------|
| [Big Blue filter housing 4.5"×20" (separate)](https://www.amazon.com/dp/B0137680E6) (B0137680E6) | 3 ea | Amazon | water | pinhole-wall | $250 |
| [Big Blue housing mounting bracket kits (×3)](https://www.freshwatersystems.com/products/mounting-bracket-with-hardware-for-10-20-large-diameter-filter-housing?variant=13249745158187) (FM25W-KIT) | 3 ea | Fresh Water Systems | water | right | $36 |
| [CTO carbon block cartridge 4.5"×20"](https://www.amazon.com/dp/B07ZHPB6MB) (B07ZHPB6MB) | 2 ea | Amazon | water | pinhole-wall | $80 |
| [IBC tote (1,000 L caged)](https://www.repackify.com/buy-ibc-totes/california) | 4 ea | SoCal reconditioner | water | right | $600 |
| [KDF-55 heavy-metal cartridge 4.5"×20"](https://www.amazon.com/dp/B0DY1ZK47Z) (B0DY1ZK47Z) | 1 ea | Amazon | water | pinhole-wall | $80 |
| [MPP 5-micron sediment cartridge 4.5"×20"](https://www.amazon.com/dp/B0CJCVZ1L5) (B0CJCVZ1L5) | 2 ea | Amazon | water | pinhole-wall | $62 |
| Plywood offcut spacer blocks 25mm (filter skid) | 1 lot | offcuts | water | pinhole-wall | $0 |
| [SeaFlo accumulator (0.75 L)](https://www.amazon.com/dp/B01MUYL8F8) (SFAT-075-125-01) | 2 ea | Amazon | water | right | $72 |
| [Shurflo 2088-554-144 pump (×5 — P-01 Blue supply / P-02 Brown recycle-spray / P-03 waste evac / P-04 tray drain / P-05 Brown drain)](https://www.amazon.com/dp/B00C1M6B1C) (B00C1M6B1C) | 5 ea | Amazon | water | right | $500 |
| **water-equipment subtotal** | | | | | **$1,679** |

### Supplier consolidation (largest orders first)

| Supplier | Line items | Types | Est. cost |
|----------|-----------|-------|-----------|
| Local fab | 91 | adhesives-finishes, aluminum, ducting-ventilation, electrical-distribution, electrical-power, fabrication-labor, fasteners-hardware, plumbing-fittings, seals-gaskets, steel-structural, timber-ply, tools-safety | $6,345–$9,539 |
| McMaster-Carr | 257 | adhesives-finishes, aluminum, bearings-motion, ducting-ventilation, electrical-distribution, fasteners-hardware, plastics-sheet, plumbing-fittings, seals-gaskets, steel-structural, timber-ply, tools-safety | $9,036–$9,144 |
| Steel service center | 44 | aluminum, ducting-ventilation, plumbing-fittings, steel-structural | $6,544–$7,674 |
| containermgt.com | 1 | container | $2,000–$3,500 |
| US Plastic Corp | 17 | fasteners-hardware, plastics-sheet, plumbing-fittings | $2,743 |
| Amazon | 39 | adhesives-finishes, aluminum, electrical-distribution, fabric-textile, fasteners-hardware, tools-safety, water-equipment | $2,081–$2,096 |
| Online Metals | 2 | stainless-sheet, steel-structural | $1,363–$1,783 |
| Renogy | 5 | electrical-distribution, electrical-power | $1,167–$1,305 |
| Artcraft Chemicals | 2 | chemistry-reagents | $1,176 |
| American Grating | 1 | plastics-sheet | $830–$1,050 |
| Commercial tilt-bed hire | 1 | fabrication-labor | $300–$800 |
| The Cary Company | 2 | plumbing-fittings | $677 |
| Powerwerx | 8 | electrical-distribution, electrical-power | $671 |
| SoCal reconditioner | 1 | water-equipment | $600 |
| Local machine shop | 1 | fabrication-labor | $250–$500 |
| Metals Depot | 3 | steel-structural | $373–$441 |
| Grainger | 7 | aluminum, fasteners-hardware, seals-gaskets | $422 |
| Inverter Supply | 2 | electrical-distribution, electrical-power | $396 |
| Central Coast Plastics | 1 | plastics-sheet | $380 |
| Fictiv | 1 | fabrication-labor | $150–$350 |
| Fabric Direct | 1 | substrate-fabric | $300 |
| igus | 2 | bearings-motion | $288 |
| Waytek Wire | 11 | electrical-distribution, electrical-power | $243 |
| Digi-Key | 1 | ducting-ventilation | $234 |
| Bearings Direct | 2 | bearings-motion | $201 |
| Snyder Industries | 1 | plumbing-fittings | $171 |
| LED Profiles | 1 | electrical-distribution | $162 |
| Eagle Aluminum | 1 | aluminum | $152 |
| Local anodizer | 1 | fabrication-labor | $75–$150 |
| Super Bright LEDs | 2 | electrical-distribution | $122 |
| Lenox Laser | 1 | optics | $60–$120 |
| Off Grid Stores | 2 | electrical-distribution | $96 |
| HitLights | 1 | electrical-distribution | $75–$85 |
| Pac-Nor Anodizing | 1 | adhesives-finishes | $40–$80 |
| Fibergrate | 1 | adhesives-finishes | $40–$60 |
| B&H | 1 | tools-safety | $58 |
| AutomationDirect | 1 | electrical-distribution | $52 |
| CountryMax (Aqueon) | 1 | seals-gaskets | $34–$50 |
| ECMDI | 2 | ducting-ventilation | $20–$40 |
| DripDepot | 4 | fasteners-hardware, plumbing-fittings | $38–$40 |
| Fresh Water Systems | 1 | water-equipment | $36 |
| Aircraft Spruce | 1 | adhesives-finishes | $32–$36 |
| Staples | 1 | tools-safety | $35 |
| Ruland | 1 | fasteners-hardware | $28–$33 |
| SK Grimes | 1 | optics | $10–$30 |
| Zoro | 2 | electrical-distribution, fasteners-hardware | $19–$29 |
| Stouffer | 1 | tools-safety | $24 |
| Global Industrial | 1 | fasteners-hardware | $20 |
| Belleville Springs | 1 | fasteners-hardware | $6–$12 |
| Harbor Freight | 1 | fasteners-hardware | $3 |
| shared (Plywood Cut Sheets) | 3 | timber-ply | $0 |
| (cut from bracket-angle-stock) | 2 | fasteners-hardware | $0 |
| offcuts | 1 | water-equipment | $0 |
<!-- END parts:master -->

## 3. Supplier Directory

*Where to buy, for the suppliers that carry the most items in the Procurement BOM. Each BOM row links
its own product page; the **Supplier consolidation** table above gives every supplier's order total.*

| Supplier | Category | URL |
|---------|---------|-----|
| **[McMaster-Carr](https://www.mcmaster.com)** | Fasteners, hinges, latches, bearings, seals, stock tube and bar | Online, ships from LA |
| **[Home Depot](https://www.homedepot.com)** | Plywood, EMT, PVC, tee-nuts, cooler, general hardware | SoCal stores |
| **[Metal Supermarkets](https://www.metalsupermarkets.com)** | Structural steel and aluminum, cut to length | Anaheim · Van Nuys · San Diego |
| **[US Plastic Corp](https://www.usplastic.com)** | Ball and diverter valves, bulkheads, HDPE sheet | Online |
| **[Amazon](https://www.amazon.com)** | Pumps, filters, fittings, electrical, consumables | Online |
| **[Grainger](https://www.grainger.com)** | Banjo valves, depth-rail channel, U-joints, industrial supply | SoCal branches |
| **[Artcraft Chemicals](https://artcraftchemicals.com)** | Ferric ammonium oxalate, potassium ferricyanide | Online |
| **[Waytek Wire](https://www.waytekwire.com)** | Deutsch DT connectors, marine wire, PV disconnect | Online |
| **[Online Metals](https://www.onlinemetals.com)** | Stainless sheet, aluminum plate, angle and channel | Online |
| **[Powerwerx](https://powerwerx.com)** | Anderson Powerpole, Victron MPPT, MC4 passthroughs, ANL fuses | Online |
| **[Off Grid Stores](https://offgridstores.com)** | Solar panels, LiFePO4 battery, Blue Sea fuse block and disconnect | Online |
| **[Inverter Supply](https://www.invertersupply.com)** | Victron Phoenix inverter, Blue Sea ML-RBS battery switch | Online |
| **[Metals Depot](https://www.metalsdepot.com)** | Stainless square tube, aluminum angle | Online |
| **[Super Bright LEDs](https://www.superbrightleds.com)** | COB LED strip, connectors, dimmers | Online |
| **[Fabric Direct](https://www.fabricdirect.com)** | Unbleached cotton muslin, 60in | Online |
| **[Lenox Laser](https://lenoxlaser.com)** | Laser-drilled precision pinholes | Glen Arm, MD |

## 4. See Also
- [Electrical & Systems Report](electrical-report.md) — full wiring specification, circuit fuse ratings, solar architecture
- [Chemistry Shopping List](chemistry-shopping-list.md) — cyanotype reagent quantities, tiers and suppliers
- [Film Plane Mechanism Report](film-plane-mechanism-report.md) — engineering drawings for the 4-corner actuation system
- [Processing Water System](water-system-report.md) — three-circuit water system with filter skid design
- [Cost Breakdown](project-cost-breakdown.md) — full itemized build cost across three deployment scenarios
- [Funding Proposal](funding-proposal.md) — grant-ready budget summary at three funding levels
- [Operating Manual](operating-manual.md) — step-by-step single-operator workflow from chemistry prep to cleanup