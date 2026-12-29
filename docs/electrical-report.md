<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Electrical Report

<!-- brochure:skip -->
**Interactive 3D model** — the solar array, the panel internals (MPPT / fuse block / busbars / disconnects), the battery, the external power panel, the Circuit-E inverter, and the color-coded circuit runs out to each load. Drag to orbit, scroll to zoom.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 electrical system, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=electrical&amp;scene=Overview&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=electrical&amp;scene=Overview" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

This report specifies the complete electrical and environmental control systems for TBS-001: solar power architecture, battery bank, cooling, ventilation, interior lighting, and wiring. All systems run at 12V DC from a solar array with optional shore power backup, enabling fully off-grid operation.

The body of the report covers what the system is and why; the shop drawings for the fabricated external power panel are in [Appendix A](#appendix-a-fabrication-drawings).

See also: [Operating Manual](operating-manual.md) for step-by-step operational procedures.

---

## 2. System Overview
TBS-001 is designed for fully off-grid operation. All power comes from a solar array charging a LiFePO4 battery bank. Shore power (grid AC) is accommodated as an optional backup charging input only — the system operates identically without it.

All loads run at **12V DC** - the one exception is the dedicated Circuit-E cooler inverter — see §7.6.

---

**Sheet 7 — System Schematic (Symbol Diagram)**
The whole 12V DC system as a traditional symbol-based electrical schematic — every conductor traced from the PV array through the MPPT, battery, 200A MRBF, contactor K1, and main disconnect to the Blue Sea 5026 bus and the six load circuits (A–F), with the NC E-stop loop and shore charger shown explicitly.

![TBS-ELEC Sheet 7 — System Schematic (Symbol Diagram)](assets/electrical-sheet7.png)

**Sheet 1 — System One-Line Diagram**
Complete power flow from solar panels through controller, battery bank, fuse block, and out to each circuit. Wire gauges, fuse ratings, and component models labeled.

![TBS-ELEC Sheet 1 — System One-Line Diagram](assets/electrical-sheet1.png)

## 3. Power Budget
| Circuit | Device | Peak draw | Duty cycle |
|---------|--------|-----------|-----------|
| A | Ventilation fan — exhaust (6") | <!-- BEGIN energy:fan-w -->57.9<!-- END energy:fan-w -->W | Whenever someone is inside; off for the exposure |
| B | Ventilation fan — intake (6") | <!-- BEGIN energy:fan-w -->57.9<!-- END energy:fan-w -->W | Whenever someone is inside; off for the exposure |
| C1 | Water pumps — corridor **P-01/P-02/P-03/P-05** (12V DC; Shurflo 2088, one at a time) | <!-- BEGIN fact:pump_draw_w -->62<!-- END fact:pump_draw_w -->W (one pump) | Intermittent (~30 min/print) |
| C2 | Tray-drain pump **P-04** (12V DC Shurflo 2088) | <!-- BEGIN fact:pump_draw_w -->62<!-- END fact:pump_draw_w -->W | Intermittent — **may run with C1** (continuous-wash option, §7.3) |
| D | Safelight — interior + drum | <!-- BEGIN fact:safelight_w -->39<!-- END fact:safelight_w -->W | Loading, and from coming back in until the first wash; off for the exposure |
| E | Evaporative cooler — Hessaire MC18M (120V AC) via 12V→120V inverter | <!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus -->W on 12V bus | In a cooling month, whenever someone is inside and for the pre-cooling; off for the exposure |
| F | White LED strip ×4 (general lighting) | ~<!-- BEGIN fact:white_light_w -->91<!-- END fact:white_light_w -->W | Non-operational periods only |
| **Total peak (all on)** | | **<!-- BEGIN energy:peak-w -->463<!-- END energy:peak-w -->W** | Not all simultaneous |

> **Circuit E is the only 120V load the battery feeds.** The cooler is a commodity 120V AC swamp cooler driven by a dedicated 12V→120V pure-sine inverter; its <!-- BEGIN fact:evap_cooler_w_ac -->82<!-- END fact:evap_cooler_w_ac --> W AC draw is **<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus --> W on the 12 V battery bus** (÷0.88 inverter efficiency). See [§7.6 AC Isolation & Safety](#ac-safety) for the grounding/GFCI design.

### 3.1 Energy & Autonomy (summary)

*Consumption — the per-session itemization, the daily model, and the disconnected-endurance analysis — is covered in full by the **[Daily Consumption Report](daily-consumption-report.md)**. This report sizes the hardware; the headline figures only:*

- **Per session:** ~<!-- BEGIN energy:wh-session -->615<!-- END energy:wh-session --> Wh in a cooling month, dominated by the fans + evaporative cooler; the cooler runs only in months whose average high is above 22°C ([Daily Consumption §7](daily-consumption-report.md)).
- **Battery:** 1 × 100 Ah LiFePO4 = <!-- BEGIN energy:battery-wh-1pack -->1,200<!-- END energy:battery-wh-1pack --> Wh usable (standard build); busbar provisioned for a 2nd parallel pack (→ 200 Ah, no rewiring).
- **Solar:** 600 W array ≈ <!-- BEGIN energy:solar-wh-day -->2,965<!-- END energy:solar-wh-day --> Wh/day on an average Palm Springs day, ~<!-- BEGIN energy:solar-wh-day-min -->2,258<!-- END energy:solar-wh-day-min --> Wh/day in December (NLR [PVWatts v8](https://developer.nlr.gov/api/pvwatts/v8.json?api_key=DEMO_KEY&lat=33.83&lon=-116.55&system_capacity=0.6&azimuth=180&tilt=30&array_type=0&module_type=0&losses=14)) — **solar-positive in every month**, even at 4 prints a day.

**Sizing outcome:** a disconnected deployment is **clean-water limited, not power limited** (the fresh Blue supply caps it at ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints ≈ 5 days), so **one pack sustains a full print day on sun**. The 2nd pack is an optional cloudy-day resilience upgrade, not an endurance requirement — see §5.2.

## 4. Solar Array

| Parameter | Specification |
|-----------|--------------|
| Panels | 3 × Renogy RSP200DC 200W N-type monocrystalline, 24V-class (Vmp 31V, Voc 37.4V, Isc 6.85A; 1,262 × 764 × 30mm, 10.6kg) |
| Configuration | 3 panels in parallel (~31V, ~20.6A combined Isc) into the Victron MPPT 100/50 — the 24V-class panels keep the MPPT's start-up headroom over the battery in desert heat |
| Mounting | One Renogy 50in tilt-mount kit per panel on a ground base, 30° from horizontal; array right edge at X=2,350 (clear of the pinhole), running to the door end |
| Orientation | Due south (azimuth 180°) |
| Cable | 10 AWG PV cable, MC4 connectors: a + and a − cable for each panel, 4.3, 3.6 and 3.5m long, led round the pinhole side of the evaporative cooler and up the wall to the power panel |
| String fuses | 15A in-line MC4 fuse on each panel's + lead (the panel's max series fuse is 15A; 3 strings in parallel can back-feed a fault ~17A) — the strings stay separate to the wall on 3 MC4 bulkhead pairs |
| **PV disconnect** | **Blue Sea 6006 DC battery switch (300 A / 48 V DC — sized against the array's ~21 A / ~37 V, since the panels are 3× parallel 24V-class, not a high-voltage string), readily accessible at the power panel** — isolates the array from the MPPT for service/fault ([NEC 690.13](https://www.nfpa.org/codes-and-standards/nfpa-70-standard-development/70)). MC4 connectors are **not** load-break rated, and the external E-stop kills only the battery side — this kills the charge side |
| Wall entry | Via the external power-panel enclosure (§5.4) — the PV cables join the single sealed wall-bundle penetration |
| Cost | Panels, tilt-mount kits + ground bases, string fuses and the PV disconnect are priced in [§8 Parts List](#8-parts-list) |

**Siting:** the panels are ground-mounted on south-facing ground adjacent the container ([Operating Manual §1.5](operating-manual.md)). A 30° tilt is optimal at Palm Springs latitude (33°N) for the year-round average; a summer-only deployment gets higher peak output at 20°.

## 5. Charge Controller and Battery Bank

### 5.1 Charge Controller
| Parameter | Specification |
|-----------|--------------|
| Model | Victron SmartSolar MPPT 100/50 charge controller |
| Max PV input | 100V OC, 50A charge current |
| Battery voltage | 12V auto-detect |
| Communication | Bluetooth (Victron Connect app) |
| Mounting | Interior short wall, adjacent main panel |
| **Charge-line protection** | **60A ANL fuse at the battery end of the MPPT→battery lead, beside the contactor; 6 AWG conductor** |
| Approximate cost | <!-- BEGIN parts:cost:mppt-100-50 -->$194<!-- END parts:cost:mppt-100-50 --> + <!-- BEGIN parts:cost:mppt-charge-fuse -->$7<!-- END parts:cost:mppt-charge-fuse --> (charge fuse) + its ANL fuse block (<!-- BEGIN parts:cost:anl-fuse-block -->$73<!-- END parts:cost:anl-fuse-block --> for the two blocks, shared with the inverter feed) |

The SmartSolar has a built-in load output (30A) for direct low-power 12V loads. The main high-current loads connect via the Blue Sea fuse block (see Section 7).

The MPPT delivers up to 50A to the battery, so its battery lead carries far more than the array side — a **dedicated 60A fuse at its battery end** protects that conductor (the 200A main fuse is far too large to protect a charge-controller lead), and the conductor is upsized to 6 AWG to match. The lead joins the battery on the contactor's battery stud, so neither an E-stop nor switch 1 stops charging. The controller draws about 30mA from the battery at all times, 0.7Ah a day: before storing the camera for months without sun or shore power, make the panel dead ([§7.7](#panel-dead)).

### 5.2 Battery Bank
| Parameter | Specification |
|-----------|--------------|
| Chemistry | LiFePO4 (lithium iron phosphate) |
| Configuration | **1 × 100Ah 12V standard** (busbar provisioned for a 2nd in parallel → 200Ah; plug-in expansion, no rewiring) |
| Usable energy | **<!-- BEGIN fact:battery_usable_wh -->1,200<!-- END fact:battery_usable_wh --> Wh standard** (2,400 Wh with the optional 2nd pack) |
| Discharge temperature | −20°C to +60°C operating — suitable for the hot container interior |
| **Charge temperature** | **−30 to 55 °C — self-heating below 0 °C; the BMS blocks charging above 55 °C** (cell protection); this drives the thermal siting below |
| Cycle life | 5,000 cycles at 80% depth of discharge (0.5C, 25 °C) |
| BMS | Internal per-cell BMS |
| Selected pack | Renogy Mini 100Ah self-heating (RBT12100LFP-H), 229 × 138 × 213mm, 9.7 kg, IP65, 100 A continuous — at the EP column foot, the inverter beside it; the optional 2nd pack stacks above it on a ply shelf |
| Approximate cost | **<!-- BEGIN parts:cost:lifepo4-100ah -->$357<!-- END parts:cost:lifepo4-100ah --> (one unit)**; the optional 2nd pack adds +<!-- BEGIN costing:ca-lever-battery -->$375<!-- END costing:ca-lever-battery --> with its fuse |

**Thermal siting (required).** Because the BMS inhibits charging above 55 °C while a sun-exposed steel container can reach 60 °C interior, the pack is **mounted low (floor level, in the coolest stratified air), shaded from the sun-baked shell, and kept in the evaporative-cooler / ventilation airflow path** — so it stays inside the charge window during peak sun rather than locking out the solar charge. A commissioning temperature check confirms the bay stays < 55 °C under load (see [Electrical Safety §4 #4](electrical-safety-report.md)).

**One pack vs two — sizing rationale:** the standard build is **1 × 100 Ah** — a disconnected deployment is clean-water limited (not power limited) and the system is solar-positive, so one pack suffices (§3.1). The 2nd pack is a **resilience upgrade** (cloudy-day reserve + 4-print-day headroom), not an endurance requirement. It plugs onto the busbar via its **own terminal MRBF fuse** — each parallel pack fused at its own + post, so one pack's fault can't be back-fed by the other — and the 2/0 cable and main disconnect are already sized for 200 Ah, so it is added later without touching the wiring.

**Why LiFePO4 and not NMC or lead-acid:**
- LiFePO4 does not exhibit thermal runaway — safe in an enclosed steel container that may reach 60°C interior
- Full 100% depth of discharge usable (vs. 50% for lead-acid, 80% for NMC)
- 5,000-cycle life (80% depth of discharge) supports frequent deployments without degradation
- No outgassing — can be used in an enclosed space without ventilation dedicated to the battery

### 5.3 Shore Power Backup Charger
| Parameter | Specification |
|-----------|--------------|
| Model | Victron Blue Smart IP65 12/15 |
| Input | 100–240V AC, NEMA 5-15: its own plug goes into a covered outlet beside it on the electrical board (§7.6) |
| Output | 12V DC, 15A (180W) |
| Full charge time from flat | ~7 hours standard (100Ah ÷ 15A); ~14h with the 2nd pack |
| Inlet | NEMA 5-15P weatherproof flanged inlet (male) in external power panel (pinhole wall exterior) |
| **Output protection** | **20A ATO fuse in the battery-side fuse block** (Blue Sea 5045, §7.5) — the charger's red lead lands on that fuse's output screw, so the fuse sits at the end the battery feeds; the black lead on a 5026 negative-bus screw; factory leads cut to length, #8 ring terminals, no in-line holder |
| Cost | Charger and its 20A fuse are priced in [§8 Parts List](#8-parts-list) |

The charger is a top-up input: wherever shore power is available at a deployment site (campground hookup, venue power, generator) it recharges the battery bank overnight ([Operating Manual §1.5](operating-manual.md)).

### 5.4 External Power Panel
The solar PV inputs, shore power inlet, and the evaporative cooler's **120V AC output** are carried on a **recessed steel pan** welded into the pinhole wall, close to the electrical panel and battery bank inside. The face plate sits just inside the room, so every exterior device stays behind the wall's outer skin and the container keeps its ISO shipping envelope.

| Parameter | Specification |
|-----------|--------------|
| Box | Mild-steel recessed pan: 3mm face plate 17mm inside the wall's inner face, 47mm pan walls out to the skin, 30mm flange welded to the corrugation crests; a closed interior cover hood (open at the bottom for the cables) behind the face plate, on 4 M6 rods bolted through it: a cap nut on a bonded sealing washer outside, a washer + nyloc nut at the plate and at the hood |
| Solar inputs | 3 × MC4 bulkhead pairs (IP67) — surface-mounted, sealed to the face |
| Shore power | 1 × NEMA 5-15P inlet (male), [Leviton 5278-CWP](https://leviton.com/products/5278-cwp), on its side under its flip cover, with a one-gang box behind it (§7.6) |
| Solar joining | Inside the hood, 2 × [Blue Sea 2314](https://www.bluesea.com/products/2314/Common_100A_Mini_BusBar_-_5_Gang_with_Cover) covered busbars, 100A / 48V DC: three pigtails and one 10 AWG feed on each, + to the PV disconnect and − to the MPPT. The panels in parallel give 20.6A at 41V at most (−10°C) |
| Cooler output | 1 × NEMA 5-15R weatherproof duplex on its side + in-use (bubble) cover (Circuit E — fed from the interior inverter, GFCI at the inverter §7.6), with a one-gang box behind it. The cover comes off for transport and a foam-faced travel plate goes on |
| Emergency stop | 1 × exterior red E-stop push button, [McMaster 8382K265](https://www.mcmaster.com/8382K265/) (opens the battery contactor from outside, §7.5), with a label beside it: "battery fire: switch 2 off and shore cord out" |
| Wall seal | Flange welded to the crests; a 3mm steel closure, cut to the valley profile, welded into each valley the flange bridges at its outer edge; a [Sikaflex-1a](https://www.mcmaster.com/6937T93/) bead along every weld toe — all steel, **water-tight AND light-tight** |
| PV disconnect | **On the EP fascia** (Blue Sea 6006, switch 2 in the switch row) — *not* on this box |
| Location | Pinhole wall, X ≈ 1,528–1,868mm (between the cooler's light-trap box and the EP) |
| Approximate cost | <!-- BEGIN parts:cost:power-panel-box+power-panel-flashing -->$70–130<!-- END parts:cost:power-panel-box+power-panel-flashing --> (fab pan + hood <!-- BEGIN parts:cost:power-panel-box -->$70–120<!-- END parts:cost:power-panel-box --> + closures and sealant bead <!-- BEGIN parts:cost:power-panel-flashing -->$0–10<!-- END parts:cost:power-panel-flashing -->) |

All four interfaces are already weatherproof (MC4 IP67, WR shore inlet, WR duplex under an in-use cover, sealed E-stop operator), so they mount **exposed** in the recess — surface-mounted and gasket-sealed to the face plate, wired **from the interior side** inside the cover hood; no secondary IP enclosure is needed. In transport the deepest device (the E-stop's head, 44.5mm) stops 2.5mm inside the wall skin. The cooler outlet's cover is 78mm deep and stands about 31mm past the skin, so it is fitted only on site; the travel plate takes its place on the same two screws. The seal must be **light-tight as well as water-tight** (any perimeter gap or connector cavity fogs the print): the corrugated wall can't seat the flange flat, so it's **welded to the crests, with a steel closure welded into each valley it bridges and a polyurethane bead at the weld toes**, with an opaque face, gasketed opaque devices, and a light-baffle behind each socket cavity. Each device wires back to the EP — PV → the solar busbars → the **Blue Sea 6006 disconnect**, shore inlet → charger, cooler outlet → inverter (Circuit E), E-stop loop → contactor. The cooler is unplugged and stowed inside for transport.

![External Power Panel — Sheet 6: arrangement, wall section, wiring](assets/electrical-sheet6.png)

Sheet 6 gives the panel arrangement, the cross-section through the recessed pan, and the wiring. The face-plate cut layout and the pan, flange and hood cut list are Sheets 8 and 9 in [Appendix A](#appendix-a-fabrication-drawings).

## 6. Interior Lighting

### 6.1 Two-Circuit Lighting Design
TBS-001 requires two mutually exclusive lighting modes:

- **Safelight (Circuit D):** Red 12V **COB** LED strip (Super Bright LEDs, in 981 channels + frosted diffuser), ceiling-mounted running near→far wall (X=520 / 2270 / 4170) plus the inner drum face, each shortened to clear the optical cone. Used during loading and development when photosensitive material is present. Red is cyanotype-safe (the process responds only to UV/blue). One 5m reel cut across the runs, <!-- BEGIN fact:safelight_w -->39<!-- END fact:safelight_w -->W total (16.4ft × 2.4 W/ft per the [SBL COB2 cut sheet](https://www.superbrightleds.com/led-strips-and-bars/5m-rgb-single-color-cob-led-strip-light-cob-series-led-tape-light-ip20-24v-red-green-blue+color-red+volts-12~vdc); 3.3A — within the 5A fuse; on the single 12 AWG distribution gauge), dimmable, always available.
- **White light (Circuit F):** Four 12V COB LED strips (in aluminum channels + frosted diffusers) — two over the tray, plus two running the length of the IBC/plumbing corridor, one each side of the aisle, to light the plumbing panel — for setup, maintenance, cleaning, and any non-operational work. ~<!-- BEGIN fact:white_light_w -->91<!-- END fact:white_light_w -->W total. White light fogs the sensitizer, so Circuit F is off whenever photosensitive material is exposed.

Each circuit has its own pull-chain switch (§6.3); they are **not** interlocked, so keeping Circuit F off during the light-sensitive phases is a procedural control ([Operating Manual Phases 2–4](operating-manual.md)).

### 6.2 White LED Strip Specification
| Parameter | Specification |
|-----------|--------------|
| Type | 12V DC COB LED strip, 4000K neutral white (HitLights, 16.4 ft reels) |
| Runs | 4 ceiling runs in aluminum channels + frosted diffusers — two ~2,162mm over the tray (parallel to the drum-side red safelights) + two ~1,157mm along the IBC/plumbing corridor, one each side of the 270mm aisle |
| Power | ~<!-- BEGIN fact:white_light_w -->91<!-- END fact:white_light_w -->W (4.2 W/ft × <!-- BEGIN fact:white_led_run_m -->6.64<!-- END fact:white_led_run_m -->m) → ~<!-- BEGIN fact:white_light_a -->7.6<!-- END fact:white_light_a -->A |
| Luminous output | 426 lm/ft → ~<!-- BEGIN fact:white_light_lm -->9,300<!-- END fact:white_light_lm --> lm total |
| Illuminance | **~<!-- BEGIN fact:white_light_lux -->290<!-- END fact:white_light_lux --> lux maintained** work-plane average (lumens-to-area × CU ≈ 0.55 × LLF ≈ 0.80 — see below) |
| Mounting | Surface aluminum channels (LED Profiles 981) on the ceiling |
| Dimmable | Yes (inline 12V PWM dimmer) |
| Circuit | F (15A fuse, 12 AWG) — <!-- BEGIN fact:white_light_a -->7.6<!-- END fact:white_light_a -->A draw |
| Approximate cost | <!-- BEGIN parts:cost:led-strip -->$75–85<!-- END parts:cost:led-strip --> (2 reels) + <!-- BEGIN parts:cost:led-channel -->$162<!-- END parts:cost:led-channel --> (8 ft channel lengths) + <!-- BEGIN parts:cost:led-connectors+led-dimmer -->$32<!-- END parts:cost:led-connectors+led-dimmer --> connectors/dimmers |

The ~<!-- BEGIN fact:white_light_lm -->9,300<!-- END fact:white_light_lm --> lumens over the ~14 m² floor give a **~<!-- BEGIN fact:white_light_lux -->290<!-- END fact:white_light_lux --> lux maintained work-plane average** (the table's CU/LLF deration). The **matte-black interior** (0% sheen, [Container report](container-report.md)) kills the wall/ceiling bounce a normal room adds, yet the level still sits inside the **250–300 lux workshop target**. The COB-in-channel strip gives an even, glare-free, dimmable wash that runs cool. At ~<!-- BEGIN fact:white_light_a -->7.6<!-- END fact:white_light_a -->A, Circuit F would sit at a 10A fuse's 8.0A derate, so it runs on a **15A fuse and 12 AWG** (the single distribution gauge; the same 15A fuse as Circuit C).

### 6.3 Pull-Cord Switches and Lighting Relays
The two lighting circuits are relay-switched. Each circuit's fused output feeds a 12V relay screwed to the EP's MPPT cross-member beside the MPPT, and the relay carries the lighting current; a ceiling pull-chain switch only carries the relay coils (~0.15A each). Circuit F draws 8.8A, more than any pull-chain switch is rated for at 12V DC, so switching it directly is not an option.

| Parameter | Specification |
|-----------|--------------|
| Switches | 2× [McMaster 6969N11](https://www.mcmaster.com/6969N11/) pull-chain switch, one per circuit, each in its own [McMaster 6515N11](https://www.mcmaster.com/6515N11/) box held by its two ears on CD-welded M4 studs on a roof flat (washer + nut under each ear, no hole through the roof), cover down, chain through a hole drilled in the cover (Sheet 3 Detail A) |
| Relays | 2× [McMaster 9672K112](https://www.mcmaster.com/9672K112/) (12V coil 155mA, 40A SPST-NO, partial surge suppression, tab mount) in [8228K14](https://www.mcmaster.com/8228K14/) wire-lead sockets, sockets down on the front face of the MPPT cross-member: fuse output → 30, 87 → lights, 86 jumpered to 30, 85 → switch → negative bus |
| Relay fixing | Each relay's one tab (0.47in wide, Ø0.23in hole, 0.79in past the body end opposite the pins, per the [9672K112 drawing](https://www.mcmaster.com/9672K112/)) takes a #6 × 5/8in rounded-head plywood screw ([McMaster 91070A252](https://www.mcmaster.com/91070A252/)) into the 18mm ply, an M5 washer under the head. The socket is larger than the relay body and holds the tab about 5mm off the board, so 5 M5 washers pack it out |
| Loop wiring | One thin 18/4 AWG CL2 cable from the relays up the wall, under the top side rail behind the riser and along the ceiling trunk into the D switch box; a short jumper cut from the same 18/4 roll (2 of its 4 conductors) carries F's loop to the F box; each entry through a [McMaster 69915K47](https://www.mcmaster.com/69915K47/) PG-7 cord grip |
| Circuits | D — safelight (red); F — white light |
| Position | Pinhole wall, at the ceiling, reachable from the near walkway |

The switches are positioned near the electrical panel, accessible from the near walkway. Pull-cord length is set so the cord hangs at approximately 60 inches above the walkway deck — reachable without stretching.

## 7. Wiring Specification

### 7.1 Main Panel (Plywood Backboard + IP65 Enclosure)
An **18mm plywood backing panel** on the interior pinhole-wall face is the mounting surface for every component — cut from the chem-shelf UV-white sheet (sealed, wipeable; [Plywood Cut Sheets](plywood-cut-sheets.md) sheet E), not bought separately. Its bottom edge (and the right side lip) is notched over the Near 4 walkway cantilever's wall plate, so the plate bolts flat to the wall. The DC-distribution terminals (fuse block + busbars) sit in a small **IP65 enclosure** bolted to the plywood (splash/dust seal from the water system); the MPPT, main disconnect, battery, and inverter mount on the plywood outside it. It carries:

- **Solar charger (Victron MPPT)** — on its own forward cross-member, clear of the fuse-stack risers, upright with its terminals underneath. Victron asks for a surface that can't burn, 100mm of free air above and below, and guarded terminals ([manual](https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/installation.html)), so:
    - it sits on a 198 × 144mm sheet of 1/8in aluminum, cut from the left-over of Fan B's louver plate;
    - the fuse box below it and the fan converters above it each stand 100mm or more away. Keep that space empty;
    - a [WireBox-M](https://www.victronenergy.com/upload/documents/Quick-Install-Guide-MPPT-Wire-Box-M.pdf) covers the terminals. Fix its steel base to the charger before hanging it. The cover hangs 37mm into the space below, which leaves 63mm under it;
    - four #14 × 3/4in screws go through its slots and the sheet into the plywood;
    - a green 10 AWG wire runs from its ground screw to the bonding cable's screw on the container; the sheet is bonded through the charger's feet, bare metal to bare metal.
    - Facing it, the terminals are battery +, battery −, solar −, solar +, tightened to 1.6Nm. Connect the battery first, then the solar panels
- **PV array disconnect** — DC load-break isolator in the PV path (array → MPPT), wired in-line on the panel (NEC 690.13)
- Blue Sea 5026 12-circuit fuse block with busbars (6 used: A, B, C1, C2, D, F — Cct E's 40A is over the 5026's 30A per-circuit rating, so it has its own 5005 ANL branch)
- Battery positive and negative busbars, fed from the battery through a terminal-mount **200A MRBF fuse** (bolted straight onto the battery + post, turned toward the room, under a slot in the battery shelf so the fuse lifts out), a **remote battery contactor** (Blue Sea ML-RBS, tripped by **either the exterior power-panel E-stop or an interior E-stop on the EP face**, wired in parallel), and a **main disconnect switch** (Blue Sea m-Series 300A) — see §7.5
- **Battery-side fuses** — on the backboard beside and above the contactor, on two #8 or #10 × 1in screws each: the MPPT's **60A charge-line fuse** in its own block, and a 4-fuse block ([Blue Sea 5045](https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/dimensioned_drawing/5045.pdf)) with the shore charger's 20A, the contactor's 10A and the E-stops' 2A fuse. Both hang on the contactor's battery stud, upstream of what the E-stops cut (§7.5)
- **IP65 enclosure** — 4× M6×25 screws into tee-nuts in the backboard, with three Ø18 washers behind each corner; seal the four holes. One cable gland per cable: 10 in the floor, 11 in the top. Fit all 21 on the bench, in the empty box: a deep socket turns each body from outside while long-nose pliers hold its nut across two open flats inside. Then hang the box and, with the fascia and the MPPT cross-member still off, pull the cables in and tighten each cap with slim long-nose pliers (jaws under 5mm thick), the back row first. The two busbars stand upright, the (+) one on 20mm spacers so the 2/0 main feed runs straight up into it
- **2/0 battery cables** — no bend tighter than 78mm (5 × the cable's 15.5mm diameter; the maker of the [6948K851](https://www.mcmaster.com/6948K851/) wire publishes no limit). Crimp the main feed's second lug after its gland is on
- **Fascia switches** — each Blue Sea m-Series switch sits in a Ø67 hole in the fascia on four #10 × 1in screws; drill Ø3.2mm (1/8in) pilot holes, the hardwood size for a #10 wood screw ([Bob Vila pilot hole chart](https://www.bobvila.com/articles/pilot-holes/), [Engineering ToolBox](https://www.engineeringtoolbox.com/amp/wood-screws-holes-d_1519.html)), as only 3mm of plywood is left beside the hole. The main fuse blocks' #10 screws take the same pilot. The fascia laps the edge of the far side lip and butts against the splash wall beside the chemistry shelf, on four #8 × 2in wood screws: two from the room into the lip, two through the splash wall from under the shelf (Ø3mm pilots). Wire the switches first, then fit the fascia. To reach behind it, make the panel dead first and follow the steps in [§7.7](#panel-dead)
- **Fan switches** — two toggles ([McMaster 8002K71](https://www.mcmaster.com/8002K71/)), labeled FAN A and FAN B, on a 3mm steel plate over a window in the fascia below switch 4: <!-- BEGIN fact:fan_switch_reach_mm -->845<!-- END fact:fan_switch_reach_mm -->mm above the walkway deck and well apart from the red E-stop. Each one switches its converter by the converter's own remote terminals; the wires to it stay live, so take out the circuit's fuse before working on it
- **Fan converters** — both, with their 10A output fuses between them, on a second plywood cross-member at the top of the panel. The side lips run on past the backboard to carry it. Their terminals and voltage screws are <!-- BEGIN fact:fan_converter_reach_m -->1.57<!-- END fact:fan_converter_reach_m -->m above the deck; they are set once, with a meter, from a step if you need one
- **Battery contactor** — on an 18mm plywood block, 4× M6×25 into tee-nuts; the block takes 4× #8 × 1-1/4in screws from the back of the board
- **Fixings inside the IP65 enclosure** — the fuse block and both busbars mount on the box's removable back plate; nothing is screwed through the box wall. The busbars ([Blue Sea 2301](https://www.waytekwire.com/product/blue-sea-systems-2301-common-busbar) (+), [2303](https://www.waytekwire.com/product/blue-sea-systems-2303-common-busbar) (−)) take two zinc-plated M5 pan head screws each (ISO 7045; ×35 through the (+) bar's spacers, ×16 on the (−) bar) through the #10 mounting holes, 133.35mm apart, and the plate (drilled Ø5.5), with an M5 washer and nylon-insert locknut behind. Battery −, inverter − and charger − each have a stud of the (−) bar; the 5026 negative link and the bonding wire share its top stud
- **Battery straps and gear screws** — a 1in cam-buckle strap holds each battery pack to the backboard for transport; the inverter screws to the plywood through its feet (Sheet 5: positions, sizes and slots)
- **Interior E-stop** — the same button on a 3mm steel plate over a window in the EP fascia, wired side by side with the exterior one, so the contactor can also be tripped from inside the container (§7.5). The same label goes beside it
- **Circuit E inverter** — Victron Phoenix 12/375 (GFCI version) mounted on the EP plywood panel (below the fuse gear, above the battery), with a short fused DC feed and its own DC disconnect (§7.6). Converts 12V DC → 120V AC for the evaporative cooler only.

**Sheet 5 — Main Panel Layout**
Front elevation of the EP plywood panel (mirrors the 3D model), **reach-optimized so everything an operator uses is reachable without a stool**: bottom-to-top the stacked battery pair (low, set-and-forget) with the inverter beside it (terminals up), the 200A MRBF fuse on the battery + post, and the contactor and shore charger above, a single **fascia switch row** at chest height in start-up order, left to right facing the board (1 main disconnect · 2 PV disconnect · 3 Circuit-E disconnect · 4 Circuit-C master pump switch; shut down 4 → 1), with the interior E-stop alone below it and the two fan switches below switch 4, the Blue Sea 5026 fuse block + +/− busbars in the IP65 enclosure (also chest height), the solar charger above it (it has no display: its readings are in the VictronConnect phone app), and the two fan converters at the top (set once, no daily use). The internal feed one-line is **Battery(+) → 200A MRBF → contactor → main disconnect → (+) busbar → fuse stack → circuits** (and the PV-charge path through the MPPT). A fuse schedule lists each position's circuit, rating, wire gauge and load.

![TBS-ELEC Sheet 5 — Main Panel Layout + Fuse Schedule](assets/electrical-sheet5.png)

### 7.2 Circuit List
| Circuit | Device | Fuse | Wire gauge | Run length |
|---------|--------|------|-----------|-----------|
| A | Ventilation fan — exhaust (far end wall, high), through its own converter | 10A, and 10A after the converter | 12 AWG | ~2.5m |
| B | Ventilation fan — intake (panel-mounted, low), through its own converter | 10A, and 10A after the converter | 12 AWG | ~8m + flex connector |
| C1 | Water pumps — corridor **P-01/02/03/05** (one at a time, via the 2-pole master switch) | 15A | 14 AWG: 4-core boat cable shared with C2, then marine duplex to each pump | ~7m feed (~8m to P-03) |
| C2 | Tray-drain pump **P-04** (own feed off the 2-pole master switch) | 10A | 14 AWG (two cores of the same 4-core cable) | ~5m (EP → filter skid) |
| D | Safelight (3× ceiling strips + drum) | 5A | 12 AWG | ~15m (3 branches + drum) |
| E | Evaporative cooler **inverter** (12V DC input) — own 5005 40A ANL + 6006 disconnect off the (+) busbar | 40A | 8 AWG | ~1m (busbar → inverter) |
| E-AC | Inverter 120V AC out → panel cooler outlet | (GFCI at inverter) | 2ft cord to an inlet box, then 14/2 UF-B | ~1.7m |
| Shore AC | Shore inlet → shore charger's outlet | (GFCI at the site end) | 14/2 UF-B | ~1.3m |
| F | White LED strip ×4 (general lighting) | 15A | 12 AWG | ~14m feed (4 runs <!-- BEGIN fact:white_led_run_m -->6.64<!-- END fact:white_led_run_m -->m lit, <!-- BEGIN fact:white_light_a -->7.6<!-- END fact:white_light_a -->A) |
| — | Main battery fuse | 200A | 2/0 AWG | ~1.4m (battery → contactor → main disconnect → busbar) |
| — | PV array disconnect (load-break isolator) | — | 10 AWG | array → MPPT (at power panel) |
| — | MPPT charge-line fuse, at the contactor | 60A | 6 AWG | MPPT → fuse ~1.3m; fuse → contactor's battery stud ~0.25m, sleeved |
| — | Shore charger's fuse, in the battery-side block | 20A | Factory lead | charger → block ~0.35m |
| — | Contactor's own supply, in the battery-side block | 10A | Contactor's own wire | ~0.4m |
| — | E-stops, side by side, in the battery-side block | 2A | 14 AWG marine duplex | block → both buttons → contactor's OPEN wire, ~3m |

### 7.3 Wiring Construction

**Single distribution gauge — 12 AWG.** Every load circuit except the pumps (A, B, D, F) is wired in **one hook-up gauge, 12 AWG**, deliberately over-rated for the low-current circuits (fans, safelight) so the installer never has to decide which gauge goes where — one spool covers everything dry. The gauge is set by the 15 A circuit F, and the others simply carry it. The only exceptions are *specialized cables* (not gauge choices): Circuit **E**'s 40 A inverter DC feed is **8 AWG** (Victron's 6 mm² for ≤1.5 m); the battery main is **2/0** and the MPPT charge lead **6 AWG**; the pump feed (C1 and C2 together) is one **14 AWG 4-core round boat cable**, so a round gland can seal on it, the wet-zone pump branches and the E-stop loop use **14 AWG tinned marine duplex**, the Fan-B swing jumper is a **16 AWG silicone-flex** coiled lead (for the repeated swing), and the exterior cooler cord is **SJOOW** — each a distinct cable type for its job.

**Conduit:** All DC wiring in gray corrugated conduit (Panduit or equivalent). Route in flat-profile cable trunking on the inner face of the container's near (pinhole-wall) top side rail (40 × 25mm PVC trunking, UV-stabilized). The flat profile is the compelling choice here because its 40mm base fits the rail's 60mm face and lets **every ceiling circuit lie in a single duct** along it — a round conduit sized for the same bundle would protrude much further into the already-tight interior — and the open channel with a snap-on cover lets the cables lay in (and be added or re-routed) without fishing. At the Blue Sea 5026 each circuit lands on its own #8-32 output screw: the ceiling circuits (A, B, D, F) on the top-edge slots, C1, C2 and E on the bottom-edge slots, and every circuit's return on its own negative-bus screw. The block's negative stud links to the (−) busbar and a 4 AWG jumper from the (+) busbar feeds its + stud; the main feed and the Cct C pump feed rise in front of the block, never behind or through it (Sheet 5). From the EP, the ceiling circuits (A, B, C, D, F) leave the IP65 enclosure through cable glands in its top, cross the enclosure top back to the wall, and climb a vertical run of the same 40 × 25mm trunking fixed to the wall behind the MPPT; it stops just under the top side rail, and each circuit steps forward under the rail at its own height into the ceiling trunk (Sheet 3 Detail A). In the trunk they lie in three rows, so a branch to a light passes over or under the others: C1 and F on top, D under them, A and B at the bottom; no conductor spans free air. The PV feed from the MC4 inlet stays outside the enclosure: it crosses in front of that riser trunk and drops on the wall to the right of the enclosure to reach the PV disconnect (Sheet 5).

**Fixings — no hole through the wall or roof.** Every hole drilled through the pinhole wall or the roof is a light leak and a water leak, so nothing electrical is screwed through the sheet:

- **Ceiling trunk:** its base screwed to the top side rail's inner face with #12 410 stainless drilling screws at ~500mm centers, through the PVC into the rail's 3mm wall at mid-face; the tip ends in the closed tube's hollow, so no saddle straps are needed. The rail section is assumed (60 × 60 × 3mm) and is measured on arrival.
- **Cable clips on the wall or roof sheet:** a cushioned (EPDM-lined) zinc P-clip over an M5 × 16 capacitor-discharge (CD) weld stud on an inner flat of the wall corrugation or a roof flat, held by a serrated flange nut (Sheet 3 Detail B). Horizontal wall runs are clipped at every inner flat, 278mm apart, inside the 18in (450mm) conductor support spacing of [ABYC E-11](https://abycinc.org/). The wall riser above the EP backboard stands over a hollow of the wall, so its two studs are M5 × 40, welded to the bottom of the hollow, each through a 28mm acetal sleeve that carries the trunk's base (Sheet 3 Detail A).
- **Clips on plywood** (EP backboard, filter-skid ply, corridor panel): the same P-clip on a #14 sheet-metal screw.
- **EP backboard:** its back lies on the wall's inner flats, held by 8 M6 × 30 CD weld studs with Ø18 washers and nyloc nuts (positions on Sheet 5). The side lips are screwed from the board's back (8 × #8 × 2in each) before it is hung. The MPPT cross-member sits on four 50mm angle clips, the fan converters' cross-member above it on three, and the battery shelf on two angles, all with #14 screws through the steel into the ply. The gear on the board stands 18mm further into the room than the wall face.
- **Pull-switch boxes:** two CD-welded M4 studs per box, one through each ear, with a washer and nut. The cords are tugged, so the fixing is permanent.

CD stud welding discharges a capacitor through the stud tip and joins it in a few milliseconds, leaving little or no mark on the reverse of thin sheet ([stud welding](https://en.wikipedia.org/wiki/Stud_welding)). It is hot work: weld every stud (one day with a rented welder, test studs on scrap first) on bare metal before the interior black coat, and touch up the exterior paint over each stud. The stud positions depend on the measured corrugation: the inner-flat X positions along the pinhole wall and the roof flats over the pull switches.

**Connectors:**
- Interior connections: ring terminals, compression lugs and ferrules on the fuse block, busbars, switch and device studs — no in-line plug connectors
- Plug connectors: Deutsch DT-compatible 2-pin weatherproof connectors (IP67) on the Fan B flex cable, and sealed Amphenol AT pairs at each corridor pump (below). (The cooler is **120V AC** and terminates at the panel's GFCI-fed weatherproof outlet, **not** a DT connector — see Circuit E below and §7.6.)
- **Circuit B flex connector (panel-mounted intake fan):** Fan B is mounted low on the swinging hinged panel. The wire run from the fuse block routes along the ceiling trunking and down the pinhole wall to a box beside the panel, level with the fan. A coiled cable (16 AWG, 2-conductor) with Deutsch DT 2-pin connectors at each end runs from the box along the wall toward the door and out to the fan. Unplug it at the box before the panel swings to transport.
- **Lights on the panel's units:** the solar charger, the inverter, the shore charger and both fan converters have indicator lights that can't all be switched off, and the film faces them. Five black sheet-aluminum hoods hide them (Sheet 12): a pocket, open at the top, on the solar charger and each converter; a collar round the two on the inverter's upper end; and a screen in front of the shore charger. In straight lines the film sees none of them, square, tilted or swung. The pockets and the collar are taped on with [3M VHB 5952](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8651/3m-vhb-tape-595.pdf), good for 93°C long-term. None covers a unit's cooling space.
- **Circuits A and B (fans), each through its own converter:** the fans are rated 10–13.2V ([datasheet](https://www.mouser.com/datasheet/2/310/OD172SAP-1623536.pdf)) and the battery is charged at up to 14.6V, so an isolated Victron Orion-Tr 12/12-9 in each circuit holds the fan at 12.8V (9A continuous, 12.5A for 10 seconds, [datasheet](https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN.pdf); a fan runs at 4.2A). Order along the circuit: 10A fuse in the 5026, converter, 10A fuse in an in-line holder, fan cable. The converter's INPUT − and OUTPUT − are linked, so a short to the container's steel blows the output fuse. The switch sits on the converter's two remote terminals in place of the wire bridge it comes with ([manual](https://www.victronenergy.com/upload/documents/Manual-Orion-Tr-isolated-DC-DC-converters-EN-FR-NL-ES-IT-DE.pdf)) and carries only a signal. Both fans stay on the main fuse block, so an E-stop cuts them. Set each converter to 12.8V on a meter **before** its fan is connected. Allowing for the converter's ±0.2V and the cable, fan B gets about 12.1V and neither fan can see more than 13.0V (calculated). The converter's green light sits behind a black hood (Sheet 12).
- **Circuit E (evaporative cooler, via inverter):** The cooler is a 120V AC unit operating outside the container during sessions. The **DC side** is short: an 8 AWG feed (~1m) from the (+) busbar through its own 40A ANL fuse (Blue Sea 5005) and DC disconnect (Blue Sea 6006) — the switch third in the EP fascia switch row, the fuse on the backboard in the open slot just below the fascia (replaceable from the front) — to the wall-mounted inverter, with the − lead straight from the (−) busbar; the inverter end of each lead is a crimped ferrule in the inverter's screw-clamp terminal. The **AC side** is a short cord from the inverter's GFCI outlet to an inlet box above it, then a fixed cable up the electrical board to the external power panel, about 1.7m, and terminates at the panel's weatherproof GFCI-fed NEMA 5-15R outlet (in-use cover). Outside, the cooler's own cord plugs into the outlet; it is unplugged and stowed with the cooler for transport. Full grounding/GFCI design in §7.6.
- **Circuit C (water pumps P-01–P-05) — dual-fused, one 2-pole master switch.** The pump circuit splits into two independently-fused branches, both gated by a single **2-pole master pump switch on the EP** — a Blue Sea 6010 m-Series dual-circuit ON/OFF, the same body and red knob as the other fascia switches (switch 4 in the row) — one turn kills every pump (the single cutoff, upstream of everything), but each circuit carries only one pump, so nothing is uprated:
    - **C1 — corridor pumps** (15A fuse, two cores of the 14 AWG 4-core pump cable, which loses about 0.65V at one pump's <!-- BEGIN fact:pump_current_a -->5.2<!-- END fact:pump_current_a -->A): runs along the ceiling trunking to a **12V DC distribution block** (positive bus + shared negative bus) on the front face of the corridor panel's rear board, above the pump shirt and facing the corridor (reachable for service; its cables run down the shirt / rear-board gap), feeding each corridor pump via a short **14 AWG marine-duplex** branch (~0.5–1m; <!-- BEGIN fact:pump_current_a -->5.2<!-- END fact:pump_current_a -->A per pump). The four corridor pumps stack in a single column (bottom→top: **ACC-01** accumulator, **P-01** Blue fresh → spray bar, **P-02** Brown recycle → spray bar, **P-05** Brown drain-out → X3, **P-03** Waste drain-out → X4), one working at a time: the spray selector BV-05 picks P-01 or P-02 during a wash (the other dead-heads and its pressure switch holds it off), and the drain pumps P-05 / P-03 run only through their local switches **S-05 / S-03** (sealed 1-pole rockers on the corridor near-upper side board, beside BV-02 / BV-07), OFF except during a pump-out.
    - **C2 — tray-drain pump P-04** (10A fuse, the other two cores): in the same 4-core cable as C1 from the EP to the ceiling trunk above **P-04**, where its two cores leave the opened jacket, with no splice, and drop in split loom to P-04 on the Pinhole-Wall filter skid (tray-sump drain → filter skid).

    Putting P-04 on its own fuse (each branch ≤<!-- BEGIN fact:pump_current_a -->5.2<!-- END fact:pump_current_a -->A) removes the single-fuse limit, so the tray drain (C2) can run **concurrently** with a supply pump (C1) — headroom for a continuous flow-through wash — with no fuse at 100% of rating. The wash is run this way — a **continuous flow-through** cycle (supply + drain together, [Operating Manual §4.2](operating-manual.md)); P-04 then drains across the whole wash, which is the ~30 Wh/session the energy budget reflects. The supply pumps run on their **internal demand/pressure switches**. The drain pumps also have the local switches S-05 / S-03: with their suction valves closed during a wash they could not build pressure, so their pressure switches would never stop them, and the C1 fuse would carry three running pumps. The distribution block is in the wet zone — IP-rated, sealed, mounted above the spill line with drip loops (§7.5); the master switch is on the EP, clear of the wet zone.

**Sheet 4 — Plumbing-Panel Pump Power (Circuit C1 — corridor)**
Scale engineering elevation of the corridor-pump (C1) distribution on the plumbing panel (matches the panel-layout elevation in the [Plumbing Panel report §2.2](plumbing-report.md)): the switched 14 AWG / 15A C1 feed (from pole 1 of the **2-pole master pump switch on the EP** — Sheet 5) → 12V distribution block → a 14 AWG marine-duplex **curved-elbow** branch to each of the four column pumps (bottom→top ACC-01, P-01, P-02, P-05, P-03). The tray-drain P-04 is **not** on this panel — it is on its own fuse C2, fed separately from pole 2 of the master switch to the Pinhole-Wall filter skid. The EP master switch is the circuit cutoff; the drain-pump branches (P-05, P-03) also pass through the local switches S-05 / S-03 on the near-upper side board.

![TBS-ELEC Sheet 4 — Plumbing-Panel Pump Power (Circuit C1 — corridor)](assets/electrical-sheet4.png)

**Grounding:** the protective ground is **equipotential bonding, not a site earth electrode**. The container steel shell, the inverter and cooler chassis, the AC equipment-ground, and the DC negative are all **permanently bonded to one point** at the main panel (4 AWG green/yellow from the battery-negative busbar to a lug on bare steel of the pinhole wall, just above the backboard). The solar charger and the inverter each have their own green 10 AWG wire to that lug's screw. The inverter's starts at the ground lug on its upper end and runs up the right-hand edge of the backboard; Victron asks for [at least half the battery wire's cross-section](https://www.victronenergy.com/media/pg/Inverter_VE.Direct_120V_-_HW15/en/installation.html), and 10 AWG is 63% of the 8 AWG battery leads. This bonding is what clears a fault — any positive-to-metal or AC-line-to-metal fault becomes a low-impedance short back to that point that opens the fuse or trips the GFCI — and it works **on any surface**, so the system does not depend on a ground driven into the earth (the same way an RV, boat, or portable generator is grounded; see §7.6).

An **8-foot copper earth stake is optional, not a requirement** — its one practical benefit is **static dissipation**: a sun-baked steel box in a dry desert can build a static charge, and bleeding it to earth cuts nuisance zaps and settles less dust on drying prints. It is **not** lightning protection, and it is **not** part of the electrical-safety design (that's the bonding above). It is therefore a **soil-site option**: driven beside the power panel and clamped to the main-panel earth terminal; **on a hard surface (concrete, asphalt), or any deployment where static isn't a concern, it is omitted** — the bonding provides the full fault protection regardless. A convenient existing earth (building ground, grounded metal water pipe) serves in its place ([Operating Manual §1.5.25](operating-manual.md)). When the container is set **directly on bare soil** its own steel corner castings are in contact with earth and bleed static on their own — so even on soil the stake is only worth driving if the container is leveled up on **timber sleepers** ([Operating Manual §1.2.3](operating-manual.md)), which insulate the castings from the ground. Either way the inverter chassis, AC equipment-ground, and cooler ground tie to the same single point.

**Labelling:** Brady M210 wire labels at every terminal and every connector. Labels follow the circuit letter scheme (A–F; the pump circuit is dual-fused **C1**/**C2**) plus device description, and are part of the as-built record — they change with the wiring.

### 7.4 Container Wiring Layout
**Sheet 2 — Container Wiring Layout**
Top-down floor plan showing all component positions, conduit routes, penetrations, drum panel, and connection points.

![TBS-ELEC Sheet 2 — Container Wiring Layout](assets/electrical-sheet2.png)

**Sheet 3 — Pinhole Wall Interior Elevation**
Interior elevation of the pinhole wall face, looking from inside the container. Shows equipment mounting heights, the cable trunk on the top side rail, drop conduits to each device, pull-cord switch positions with cord lengths, and the ceiling LED strip runs. Detail A is a section through the ceiling corner at the EP riser (rail, trunk and its screws, the riser cables stepping under the rail, a pull-switch box, the filter-head clearance); Detail B is a cable P-clip on a CD-welded stud.

![TBS-ELEC Sheet 3 — Pinhole Wall Interior Elevation](assets/electrical-sheet3.png)

### 7.5 Circuit Protection & Electrical Safety

This is a 12 V DC (extra-low-voltage) system with two 120 V AC lines: the cooler's, from its
inverter (Circuit E), and the shore line to the charger (both §7.6); everywhere else the dominant electrical
hazard is **DC short-circuit / arc / fire**, not shock — see the dedicated
[Electrical Safety Report](electrical-safety-report.md) for the full hazard assessment.
The 120 V AC lines carry a genuine **shock** hazard, contained by the
isolation/GFCI/bonding design in §7.6. The following protective measures are part of the build:

- **Emergency cut-off — two E-stops (inside + outside)** — a magnetic-latch battery
  contactor (Blue Sea ML-RBS, 500 A) sits in the battery (+) feed, downstream of the MRBF
  fuse and upstream of the internal disconnect. A red push button on the external power panel and the same one on
  the EP face inside (both [McMaster 8382K265](https://www.mcmaster.com/8382K265/)) each open it.
    - **What a press cuts:** the (+) busbar and every circuit, the inverter included, whatever is charging.
    - **What stays live:** the battery side of the contactor and both charge wires. Solar and shore power go on
      charging the battery. In a battery fire, turn switch 2 off and pull the shore cord too; a label at each button says so.
    - **Wiring:** the contactor stays where it is and opens only when 12V is put on its orange wire
      ([maker's instructions](https://images.boatid.com/blue-sea-systems/items/pdf/7700-installation-instructions.pdf)).
      So the two buttons' push-to-make contacts stand side by side, and either press opens it. Their push-to-break contacts are not used.
      A 10A fuse feeds the contactor's red wire and a 2A fuse the buttons, both from the battery side. The black wire goes to
      the 5026's negative bus; insulate the brown and yellow wires.
    - **Wire:** 14 AWG marine duplex. The contactor asks for 16 AWG or thicker, the buttons switch under 0.1A, and the
      2A fuse is below the contacts' 2.5A rating at 24V DC.
    - **A broken wire does not show,** so both buttons get a test press at every setup ([Operating Manual §1.5](operating-manual.md)).
      The contactor needs 9 to 16V to open: if a fault pulls the battery lower than that, the main fuse is what protects.
    - **Reset:** find the cause, turn the button to release it, then push the contactor's knob in until it latches.
- **Battery main disconnect switch** (Blue Sea m-Series 300A) between the contactor and
  the distribution busbar — a manual isolator for the battery feed, one step of making the
  panel dead (§7.7) (the 200A fuse is overcurrent protection, not a switch).
- **PV array disconnect** — a Blue Sea 6006 DC battery switch (300 A / 48 V DC) on the array→MPPT
  line, on the EP fascia, cuts the solar feed, which an E-stop leaves charging the battery; MC4 connectors are not
  load-break rated (NEC 690.13).
- **Charge-line fuses at the battery end** — both charge wires join the battery on the contactor's battery stud, each through
  its own fuse there: 60A for the MPPT's 6 AWG wire, 20A for the shore charger's lead. The 200 A main fuse is too large to cover either.
  The stud carries two lugs: the 2/0 battery cable's and, under it, one 6 AWG lug to the 60A fuse's lower stud. From that stud a second 6 AWG
  wire feeds the 4-fuse block. Both short wires run in a sleeve, because an unfused wire may be no longer than 7in from the
  battery without one, or 40in with one ([Blue Sea Systems, on the ABYC rule](https://www.bluesea.com/support/articles/Circuit_Protection/99/DC_Main_Overcurrent_Protection_Requirements)).
  Torque the contactor's stud nuts to 15.8 N·m at most (its instructions).
- **Main fuse at the battery terminal** — a terminal-mount MRBF fuse on the battery + post
  (≤180 mm, per ABYC E-11) protects the main cable along its whole length. It bolts straight onto the post, so no
  battery + cable runs without a fuse.
- **Battery terminal covers** over both posts/busbar, so a dropped tool cannot bridge them.
- **Sealed wet-zone connections** — pump circuits in the IBC corridor / tray end use
  sealed Amphenol AT (DT-compatible) 2-pin pairs, one per pump, tinned marine-grade wire,
  and dielectric grease on terminals exposed to chemistry vapor.
- **Chafe protection** — grommets / cable glands at every steel-shell penetration; + and −
  conductors paired/sheathed.
- **Wet-zone wiring elevated** above the spill line, with drip loops and no connectors at
  the lowest points.
- **Equipotential bonding** — the IBC frame, walkways, and tray-adjacent metal are bonded
  to the battery-negative reference (6 AWG), in addition to the shell bond in §7.3, so any
  positive-to-metal fault clears cleanly through a fuse.

### 7.6 120V AC — Isolation & Safety {#ac-safety}

Two separate 120 V AC lines run inside the container, and nothing joins them:

- **Circuit E, the cooler.** A 12 V→120 V pure-sine inverter (**Victron Phoenix 12/375, GFCI
  version**) powers one outdoor, water-wetted evaporative cooler beside a grounded steel box.
- **The shore line.** Site power, when it is plugged in, from the inlet on the power panel to the
  shore charger on the electrical board (§5.3).

Lethal AC, a wet appliance and a conductive enclosure together are a real **shock** hazard,
contained by five code-anchored rules. They are written for Circuit E; what applies to the shore
line follows them.

1. **Single neutral-ground bond (one source).** The NEC permits exactly one
   neutral-to-ground bond in a system. The inverter is treated as a **separately derived
   source**: neutral is bonded to ground **at the inverter only** (the Phoenix GFCI version
   handles this internally) — no second bond downstream, which would either defeat the GFCI
   or cause nuisance trips. ([NEC single-bond principle](https://www.rvtravel.com/rv-electricity-bonded_floating_generators/))
2. **GFCI on the AC output — mandatory.** An outdoor, wet-location 120 V receptacle
   requires GFCI protection ([NEC 210.8](https://iaeimagazine.org/issue/january2020/nec-requirements-for-gfci-protection-section-210-8/)).
   The recommended inverter has a **built-in GFCI outlet**; the panel's cooler outlet is fed
   from it, protecting the operator handling a wet cooler.
3. **Equipotential bonding / effective fault path.** The container shell, inverter chassis,
   cooler chassis, AC equipment-grounding conductor, and DC negative all tie to the single
   ground point (§7.3/§7.5). Any AC line-to-metal fault then has a low-impedance return that
   trips the GFCI/breaker instantly, so the **steel shell can never become energized**
   ([NEC 250.110 / Art. 250 Part V](https://www.electricallicenserenewal.com/Electrical-Continuing-Education-Courses/NEC-Content.php?sectionID=870)).
4. **DC-side protection + positive isolation.** The inverter's 12V feed is fused off the
   (+) busbar on the backboard (40A ANL, 8 AWG, ~1 m) with a **dedicated DC disconnect**, so the entire AC
   subsystem is hard-isolated whenever the cooler is not running — which is most of the time.
   An E-stop cuts this feed too, because the inverter hangs on the (+) busbar. It does not replace the
   disconnect: the contactor closes again by hand with everything else on the busbar.
5. **Galvanic isolation vs. bonding — by design.** A transformer pure-sine inverter already
   isolates the AC live/neutral conductors from the 12V battery side; rules 1–3 deliberately
   bond only the **safety grounds** to one point. Isolation (of the current-carrying
   conductors) and single-point bonding (of the grounds) are complementary, not in conflict.

**How both lines are wired.** A flexible cord may not stand in for fixed wiring or be fastened to a building's surfaces
([NEC 400.12](https://www.ecmweb.com/national-electrical-code/qa/article/21216469/code-qa-where-can-you-not-use-flexible-cords-and-flexible-cables)), so both are fixed:

- **Cable:** 14/2 UF-B with ground, [allowed in wet and corrosive places](https://www.ecmweb.com/national-electrical-code/qa/article/21173416/code-qa-permitted-uses-of-uf-cable), clamped by a watertight connector into a
  one-gang PVC box at each end. The ground wire goes on every device and on the steel plate each one stands on.
- **Shore line:** from the box behind the shore inlet down the board's left side lip to an outlet box in front of the
  shore charger; the charger's own plug goes in there.
- **Cooler line:** the inverter has only a plug outlet, and with its DC terminals up that outlet faces down, 65mm above
  the walkway. A whole, uncut 2ft cord with a flat plug goes from it up to an inlet box on the board's right side lip.
  The box is open at the bottom, so nothing can drip into it, and its inlet stands on a 3mm steel plate
  (Sheet 9, piece 9). The fixed cable starts there and ends in the box behind the cooler outlet.
- **An electrician checks both lines** before either is first switched on
  ([Build Checkpoints](build-checkpoints.md)), including the solid wire in the inlets' wells: their
  maker lists stranded wire.

**The shore line.** Its neutral is joined to ground at the site's supply and nowhere in the container. The
inverter's GFCI does not cover it, and neither E-stop switches it: it is dead only when the shore cord is out.
It therefore starts with a GFCI on a short cord at the site's outlet, which covers the extension cord too ([Operating Manual §1.5](operating-manual.md)).

**No site earth required.** Circuit E's shock protection comes from the inverter's single neutral-ground bond + the GFCI + the equipotential bonding — the fault current returns through the *bonding* (rule 3), not through the earth — so the system is fully protected **on any surface, soil or concrete**, with no ground rod driven. The optional 8-ft earth stake (§7.3) only adds a supplementary site earth when the container sits on soil.

The AC branch is energized only during sessions: the inverter DC disconnect isolates it
otherwise, and the cooler cord unplugs from the in-use-covered GFCI outlet and stows inside
for transport ([Operating Manual §5.2, §5.5](operating-manual.md)). The
[Electrical Safety Report](electrical-safety-report.md) carries the full hazard assessment
including this AC branch.

### 7.7 Making the Main Panel Dead {#panel-dead}

Do this before opening the fuse box, taking the fascia off or tightening any terminal. Switch 1 or an E-stop kills the
(+) busbar and every circuit, but not the panel: the battery, the solar charger and the shore charger all feed the battery side of
the contactor, which stands open on the backboard.

| Live part | Fed by | Dead once |
|---|---|---|
| (+) busbar, fuse block, every circuit, and the stud of switch 1 joined to the busbar | The contactor, through switch 1 | Switch 1 is off, or the contactor is open |
| Battery side of the contactor: its stud, the 60A fuse, the battery-side fuse block and both charge wires | Battery; solar, through switch 2; shore charger | The main fuse is off, switch 2 is off and the shore cord is out |
| Switch 1's other stud and its cable from the contactor | The contactor | The contactor is locked off |
| Switch 2's panel-side stud and the joined solar cables in the power panel: up to 41V in daylight | Solar panels | The panels are unplugged outside |
| The wires to both E-stops and the contactor's own wires | Battery side of the contactor, through the 2A and 10A fuses | The same three |
| Shore charger's 120V side | Shore cord | The cord is out |
| Inverter and solar charger inputs | Their own stored charge | The meter reads 0V |
| Battery posts | Battery | **Never: keep them covered** |

1. Outside: unplug the **shore cord** from the power panel.
2. Inside: turn the fascia switches off in reverse order, **4, 3, 2, 1**.
3. Outside: unplug all six **solar leads** from the power panel. Only do this with switch 2 off: the plugs arc if pulled under load.
4. Turn the **contactor's knob** right to LOCK OFF and pass a cable tie through its hole
   ([maker's instructions](https://images.boatid.com/blue-sea-systems/items/pdf/7700-installation-instructions.pdf)).
5. With an insulated tool, undo the nut on the **main fuse**, lift the cable end and the fuse off, and cover the post and the
   cable end. Do the same at the second battery pack's fuse, if fitted.
6. Try the **meter** on the battery posts: it must read the battery's voltage.
7. Open the fuse box. **Check with the meter** from the (+) busbar to the (−) busbar, and to bare wall steel: 0V on both. Then from the 60A fuse's two studs and the battery-side fuse block's stud to the (−) busbar: 0V. If not, stop and find the source.
8. To take the fascia off: raise the chemistry shelf, hold the fascia, and take out its 4 screws (2 on its front, 2 through the splash wall, under the shelf). Unbolt the main feed at the (+) busbar, then bring the fascia about 90mm forward on its other cables.
9. Before touching anything behind it, **check with the meter** both studs of all four switches and the E-stop's terminals, each against the (−) busbar: 0V.
   Then try the meter on the battery posts once more.

To put it back: main feed tight, fascia and fuse box closed, main fuse and its cable on, cable tie off, the contactor's knob back to REMOTE,
solar leads in, then [Operating Manual §1.5](operating-manual.md) from step 1.5.7. Plug the shore cord in last.

## 8. Parts List

The full electrical **Bill of Materials** — lives in
the single-source parts registry, rendered as the
[**Master Shopping List, filtered to the electrical system**](master-shopping-list.md?system=electrical).
The powered cooling/ventilation
hardware the electrical system feeds — evaporative cooler, 12V→120V inverter, fans, shade canopy — is the
[ventilation slice](master-shopping-list.md?system=ventilation).

**Cost summary** (generated from the cost model):

| Subtotal | Est. cost |
|----------|-----------|
| **Electrical system total** (standard 1-pack build) | **~<!-- BEGIN costing:elec-system-total -->$5,284<!-- END costing:elec-system-total -->** |
| **Shade canopy** | **~<!-- BEGIN costing:elec-canopy-total -->$236<!-- END costing:elec-canopy-total -->** |
| **Cooling** (evap cooler + inverter + external cord) | **~<!-- BEGIN costing:elec-cooling-total -->$242<!-- END costing:elec-cooling-total -->** |
| **Systems grand total** | **~<!-- BEGIN costing:elec-grand-total -->$5,762<!-- END costing:elec-grand-total -->** |

*The electrical system total is the **standard 1-pack build** and equals the
[Master Shopping List](master-shopping-list.md?system=electrical) electrical subtotal (the authoritative
electrical BOM). The optional 2nd battery pack adds +<!-- BEGIN costing:ca-lever-battery -->$375<!-- END costing:ca-lever-battery --> (its own MRBF fuse). The total carries <!-- BEGIN parts:cost:estop-external+estop-internal+ml-rbs-contactor+battery-disconnect+mrbf-200a+mrbf-holder+pv-array-disconnect+mppt-charge-fuse+anl-fuse-block+shore-output-fuse+inverter-dc-protection+inverter-dc-disconnect+wet-zone-connectors+wet-zone-plug+wet-zone-wedge-p+wet-zone-wedge-s+wet-zone-pins+wet-zone-sockets+bonding-lug+cable-grommets+pump-switches+drain-pump-switches+pump-switch-enclosure+pump-switch-gland+pump-dist-block -->$899<!-- END parts:cost:estop-external+estop-internal+ml-rbs-contactor+battery-disconnect+mrbf-200a+mrbf-holder+pv-array-disconnect+mppt-charge-fuse+anl-fuse-block+shore-output-fuse+inverter-dc-protection+inverter-dc-disconnect+wet-zone-connectors+wet-zone-plug+wet-zone-wedge-p+wet-zone-wedge-s+wet-zone-pins+wet-zone-sockets+bonding-lug+cable-grommets+pump-switches+drain-pump-switches+pump-switch-enclosure+pump-switch-gland+pump-dist-block --> of
circuit-protection / wet-zone-sealing hardware per the [Electrical Safety Report](electrical-safety-report.md)
§5 (interior **+** exterior emergency cut-offs, battery contactor, disconnect switch, terminal-mount fuse,
PV array disconnect, MPPT charge-line + shore-charger fuses, **inverter DC fuse + disconnect**, sealed
connectors, bonding, grommets), plus Circuit-C pump-control hardware (master pump switch, drain-pump
switches S-05 / S-03, distribution block).*

## 9. Maintenance

The system is built for inspection rather than routine intervention: every connection is labeled and reachable from the EP or the trunking, the battery state of charge reads remotely over Bluetooth (Victron Connect), and the wear items are the connectors (Amphenol AT / Deutsch DT, MC4), the power-panel gasket, the pull-cord switches and the solar panel surfaces. The Circuit-E GFCI carries a periodic trip test ([Electrical Safety Report §7](electrical-safety-report.md)). The power-down order is [Operating Manual §5.3](operating-manual.md); the recurring inspection schedule is in the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 10. Source References

1. [Victron SmartSolar MPPT 100/50](https://www.victronenergy.com/solar-charge-controllers/smartsolar-100-30-100-50) — MPPT charge controller specifications.
2. [Victron Blue Smart IP65 12/15](https://www.victronenergy.com/chargers/blue-smart-ip65-charger) — Shore power backup charger specifications.
3. [Blue Sea 5026 ST Blade Fuse Block](https://www.bluesea.com/products/5026/ST_Blade_Fuse_Block_-_12_Circuits_with_Negative_Bus_and_Cover) — 12-circuit fuse block specifications.
4. [Renogy 12V 100Ah Self-Heating Mini LiFePO4 (RBT12100LFP-H)](https://www.renogy.com/collections/100ah-batteries) — selected battery pack specifications.
5. [Hinged Panel Report §3](hinged-panel-report.md) — revolving drum light lock (the drum-interior safelight).
6. [Hinged Panel Report](hinged-panel-report.md) — Panel construction, pivot, latch, and swing-mechanism specification.
7. [Water System Report](water-system-report.md) — Pump circuits and water system electrical integration.
8. [Equipment Layout Report](equipment-layout-report.md) — Component positions and shadow-free zone verification.
9. National Laboratory of the Rockies (NLR) [PVWatts v8](https://developer.nlr.gov/api/pvwatts/v8.json?api_key=DEMO_KEY&lat=33.83&lon=-116.55&system_capacity=0.6&azimuth=180&tilt=30&array_type=0&module_type=0&losses=14) — solar yield of the 600 W array (30° tilt, south, 14% losses) on NSRDB PSM V3 typical-year weather for Palm Springs.

---

## Appendix A. Fabrication Drawings

Shop drawings for the fabricated parts of the electrical system: the external power panel (§5.4), and the main panel's plywood boards, small plates, clips and light hoods. Every other component is purchased and placed per Sheets 2, 3 and 5.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| 8 | External power panel face plate | Front-face cut layout: every MC4 hole, the E-stop hole, the shore inlet's round hole with its six screw holes, the duplex cutout with its two, the solar busbars' screw holes and the hood-rod holes, each located X + Y from the lower-left datum |
| 9 | External power panel pan, flange + hood | Cut list for the face plate, flange, pan walls, hood pieces, the cooler outlet's travel plate and the plate for the inverter's inlet; section of the pan through the corrugated wall (flange welded to the crests, valley closures); tolerances, material and finish |
| 10 | Main panel boards, fuse box drilling and fixings | Fascia, contactor block, battery shelf, far side lip and fuse box back; the 21 gland holes in the fuse box's floor and top, each with its cable, gland size and place; sections of the box corner, the contactor's foot and a switch screw |
| 11 | Fan converters and fan switches | The two converters on their cross-member, the bare cross-member, the solar charger on its sheet, the tops of the two lips, the fan switch plate with a section, and one fan's circuit |
| 12 | Hoods over the units' lights | Where each hood goes; the three pockets, the inverter's collar and the shore charger's screen, with their sections and flat blanks |
| 13 | Backboard and side lips | Every hole and cut-out, each hole in a table with its drill, place and use |
| 14 | Fascia, cross-members and small parts | Every hole in the fascia and the two cross-members in a table; battery shelf underside, E-stop and fan switch plates, solar charger sheet, clip and shelf angles, dimensioned |

![External Power Panel — Sheet 8: face plate fabrication (dimensioned cut layout)](assets/electrical-sheet8.png)

![External Power Panel — Sheet 9: pan, flange + hood pieces (cut list) + wall section](assets/electrical-sheet9.png)

![TBS-001 Electrical — Sheet 10: Main Panel — Boards, Fuse Box Drilling and Fixings](assets/electrical-sheet10.png)

![TBS-001 Electrical — Sheet 11: Main Panel — Fan Converters and Fan Switches](assets/electrical-sheet11.png)

![TBS-001 Electrical — Sheet 12: Main Panel — Hoods over the Units' Lights](assets/electrical-sheet12.png)

![TBS-001 Electrical — Sheet 13: Main Panel — Backboard and Side Lips, Holes and Cut-Outs (fabrication)](assets/electrical-sheet13.png)

![TBS-001 Electrical — Sheet 14: Main Panel — Fascia, Cross-Members and Small Parts, Holes (fabrication)](assets/electrical-sheet14.png)
